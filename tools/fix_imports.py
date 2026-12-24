#!/usr/bin/env python3
"""Adds the missing imports to Java files, so new classes can be written without an import block (standard library only).

    python3 tools/fix_imports.py                 every new or changed .java file (git)
    python3 tools/fix_imports.py <file> ...      only these
    python3 tools/fix_imports.py --selftest [N]  accuracy: strips the imports of every Nth file in memory and compares

Where a name comes from: how the rest of the mod imports it, then our own classes, then the jars of the Gradle cache and
the JDK. It never removes or changes an import, never touches a class of the same package or java.lang, and leaves a type
inherited from a superclass (`Properties` in a block class) alone. Of `import static`, only fields of
CreateEvenMoreRecipes (BLOCKS, ITEMS, BLOCK_ENTITY_TYPES, ...) are added. A name it is not sure of is printed: `guess`
(added, check it) or `UNRESOLVED` (not added; exit code 1). Compile afterwards: `python3 tools/build_quiet.py`.
"""

import collections
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JAVA = ROOT / "src/main/java"
HOLDER = "com.more_recipes.even_more_recipes.CreateEvenMoreRecipes"
IMPORT = re.compile(r"^import (static )?([\w.]+)\.(\w+|\*);[^\n]*$", re.M)
NOISE = re.compile(r'"""(?:\\.|[^\\])*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'|//[^\n]*|/\*.*?\*/', re.S)
NAME = re.compile(r"(?<![\w.])([A-Z]\w*)(?:\s*\.\s*(\w+))?")
DECLARED = re.compile(r"\b(?:class|interface|enum|record)\s+([A-Z]\w*)")
TYPE_PARAM = re.compile(r"[<,]\s*([A-Z]\w*)\s+extends\b|(?:class|interface|record)\s+\w+\s*<([^>{(]*)>|static\s+<([^>(]*)>")
SUPERS = re.compile(r"\b(?:extends|implements|new)\s+([^{;()]*)")
JDK = ("java.lang", "java.util", "java.util.function", "java.util.stream", "java.util.concurrent", "java.util.concurrent.atomic",
       "java.util.regex", "java.io", "java.nio.file", "java.nio.charset", "java.math", "java.time", "java.lang.reflect")
PREFER = ("net.minecraft.", "com.simibubi.create.", "net.createmod.", "net.neoforged.", "mezz.jei.api.")
GROUPS = ("static", "java", "javax", "org", "com")


class Source:
    """What one Java file declares, imports and mentions."""

    def __init__(self, path, text):
        self.text = text
        self.package = re.search(r"^package ([\w.]+);", text, re.M).group(1)
        self.imports, self.statics, self.wildcard = {}, {}, False
        for m in IMPORT.finditer(text):
            if m.group(3) == "*":
                self.wildcard = True
            else:
                (self.statics if m.group(1) else self.imports)[m.group(3)] = m.group(2)
        code = NOISE.sub(" ", IMPORT.sub("", text))
        self.declared = set(DECLARED.findall(code)) | {path.stem}
        for groups in TYPE_PARAM.findall(code):
            for part in groups:
                self.declared.update(re.findall(r"(?:^|,)\s*([A-Z]\w*)", part))
        self.names = collections.defaultdict(set)  # name -> members used on it
        for name, member in NAME.findall(code):
            self.names[name].add(member)
        self.names = {n: m - {""} for n, m in self.names.items()
                      if n not in self.declared and not (n.isupper() and re.search(r"\b%s\s*(?:=[^=]|,\s*$|;)" % n, code, re.M))}
        self.supers = {w for s in SUPERS.findall(code) for w in re.findall(r"[A-Z]\w*", s)}


class Index:
    def __init__(self):
        self.sources = {p: Source(p, p.read_text(encoding="utf-8")) for p in JAVA.rglob("*.java")}
        self.uses = collections.defaultdict(collections.Counter)      # name -> {owner: files importing it}
        self.members = collections.defaultdict(collections.Counter)   # (owner, name) -> members used
        self.own = collections.defaultdict(set)                       # name -> packages of our top-level classes
        self.static = {}
        for path, s in self.sources.items():
            self.own[path.stem].add(s.package)
            for name, owner in s.imports.items():
                self.uses[name][owner] += 1
                self.members[owner, name].update(s.names.get(name, ()))
            for name, owner in s.statics.items():
                if owner == HOLDER and name.isupper():
                    self.static[name] = owner
        self.implicit = collections.defaultdict(list)                 # name -> superclasses of files that need no import
        for path, s in self.sources.items():
            for name in s.names:
                if name not in s.imports and name not in s.statics and s.package not in self.own.get(name, ()):
                    self.implicit[name].append((path, s.supers))
        self._jars = None

    def jars(self):
        """Simple class name -> full names, from the Minecraft jar of the build and the Gradle cache."""
        if self._jars is None:
            self._jars = collections.defaultdict(set)
            files = list((ROOT / "build/moddev/artifacts").glob("*-merged.jar"))
            files += [j for j in (Path.home() / ".gradle/caches/modules-2/files-2.1").glob("*/*/*/*/*.jar")
                      if not j.name.endswith(("-sources.jar", "-javadoc.jar"))]
            for jar in files:
                try:
                    with zipfile.ZipFile(jar) as z:
                        entries = z.namelist()
                except (OSError, zipfile.BadZipFile):
                    continue
                for e in entries:
                    if e.endswith(".class") and not e.startswith("META-INF") and not re.search(r"\$\d", e):
                        full = e[:-6].replace("/", ".").replace("$", ".")
                        self._jars[full.rsplit(".", 1)[-1]].add(full.rsplit(".", 1)[0])
        return self._jars

    def outside(self, name):
        """Owners of a class no file of ours imports yet: JDK packages, else the jars (best known library first; resolve()
        calls the result a guess when another jar has a class of that name)."""
        out = subprocess.run(["javap", *("%s.%s" % (p, name) for p in JDK)], capture_output=True, text=True).stdout
        found = [p for p in JDK if re.search(r"\b%s\.%s\b[^;]*\{" % (re.escape(p), name), out)]
        if found:
            return found[:1]
        owners = sorted(self.jars().get(name, ()))
        for prefix in PREFER:
            best = [o for o in owners if (o + ".").startswith(prefix)]
            if best:
                top = [o for o in best if o.rsplit(".", 1)[-1][0].islower()]
                return top or best
        return owners

    def resolve(self, path, s, name, lookup=True):
        """(owner or None, note): note None = sure or nothing to do, "guess" or "unresolved"."""
        if s.package in self.own.get(name, ()):
            return None, None
        if name in self.static:
            return "static " + self.static[name], None
        implicit = [sup for p, sup in self.implicit.get(name, ()) if p != path]
        inherited = any(sup & s.supers for sup in implicit)
        options = collections.Counter(self.uses.get(name, {}))
        if name in s.imports and self.sources.get(path) is s:
            options -= collections.Counter({s.imports[name]: 1})  # self-test: do not learn from the file itself
        for package in self.own.get(name, ()):
            options[package] += 1
        if not options:
            if name.isupper() or len(implicit) >= 20 or inherited or not lookup:
                return None, None if name.isupper() or implicit or lookup else "unresolved"
            owners = self.outside(name)
            if owners == ["java.lang"]:
                return None, None
            if len(owners) != 1:
                return None, "unresolved: " + (", ".join(owners[:4]) or "no such class")
            namesakes = [o for o in self.jars().get(name, ()) if o != owners[0]] if not owners[0].startswith("java.") else []
            return owners[0], "guess" if namesakes else None
        if inherited:
            return None, None
        used, total = s.names[name], sum(options.values())
        ranked = options.most_common()
        if len(ranked) > 1 and used:  # Axis.YP or Axis.Z: the members tell which one it is
            fit = [(sum(1 for u in used if self.members[o, name][u]), n, o) for o, n in ranked]
            best = max(f[0] for f in fit)
            if best and sum(f[0] == best for f in fit) == 1:
                return next(o for f, _, o in fit if f == best), None
        owner, count = ranked[0]
        near = [o for o, _ in ranked if o == s.package or o.startswith(s.package + ".") or s.package.startswith(o + ".")]
        if len(ranked) > 1 and (count < 0.95 * total or total < 20):
            return (near[0] if len(near) == 1 else owner), "guess"
        # A nested type (Item.Properties, Foo.Status) that other files inherit without importing, or few files use
        if owner.rsplit(".", 1)[-1][0].isupper() and (implicit or total < 4 or len(ranked) > 1):
            return owner, "guess"
        if lookup and total < 4 and owner not in self.own.get(name, ()) and any(
                o != owner and (o + ".").startswith(PREFER) for o in self.jars().get(name, ())):
            return owner, "guess"  # hardly used in the mod, and another library has a class of that name
        return owner, None


def group(line):
    body = line[7:]
    first = body.split(" ")[0].split(".")[0]
    return GROUPS.index(first) if first in GROUPS else len(GROUPS)


def insert(text, lines):
    """`text` with the import lines added in the mod's order: static, java, javax, org, com, the rest."""
    lines = sorted(set(lines), key=lambda l: (group(l), l.rstrip(";")))
    old = [m.group(0) for m in IMPORT.finditer(text)]
    if not old:
        blocks = [[l for l in lines if group(l) == g] for g in range(len(GROUPS) + 1)]
        block = "\n\n".join("\n".join(b) for b in blocks if b)
        return re.sub(r"^(package [\w.]+;)\n*", lambda m: m.group(1) + "\n\n" + block + "\n\n", text, count=1, flags=re.M)
    rows = text.split("\n")
    for line in lines:
        at = [(i, r) for i, r in enumerate(rows) if IMPORT.match(r)]
        same = [(i, r) for i, r in at if group(r) == group(line)]
        if same:
            later = [i for i, r in same if r.rstrip(";") > line.rstrip(";")]
            rows.insert(later[0] if later else same[-1][0] + 1, line)
        else:
            before = [i for i, r in at if group(r) < group(line)]
            if before:
                rows[before[-1] + 1:before[-1] + 1] = ["", line]
            else:
                rows[at[0][0]:at[0][0]] = [line, ""]
    return "\n".join(rows)


def missing(index, path, s, lookup=True):
    add, notes = [], []
    for name in sorted(s.names):
        if name in s.imports or name in s.statics:
            continue
        owner, note = index.resolve(path, s, name, lookup)
        if owner:
            add.append("import %s.%s;" % (owner, name))
        if note:
            notes.append((name, owner, note))
    return add, notes


def selftest(index, step):
    good = bad = lost = extra = guesses = 0
    wrong = collections.Counter()
    for path, s in list(index.sources.items())[::step]:
        if s.wildcard:
            continue
        for name in s.names:
            real = s.imports.get(name)
            if name in s.statics:
                continue
            owner, note = index.resolve(path, s, name, lookup=False)
            if owner and owner.startswith("static "):
                continue
            guesses += note == "guess"
            if real and owner == real:
                good += 1
            elif real and owner:
                bad += 1
                wrong["%s: %s, not %s" % (name, owner, real)] += note != "guess"
            elif real:
                lost += 1
            elif owner:
                extra += 1
                wrong["%s: added %s, none needed" % (name, owner)] += note != "guess"
    total = good + bad + lost
    print("%d imports: %.2f%% right, %d wrong, %d left for the jar lookup, %d added needlessly, %d flagged as guesses"
          % (total, 100.0 * good / max(total, 1), bad, lost, extra, guesses))
    for text, n in wrong.most_common(12):
        if n:
            print("  silent x%d  %s" % (n, text))


def changed():
    out = subprocess.run(["git", "status", "--porcelain", "-uall", "--", "src/main/java"], cwd=ROOT, capture_output=True, text=True).stdout
    return [ROOT / l[3:].split(" -> ")[-1] for l in out.splitlines() if l.endswith(".java") and "D" not in l[:2]]


def main(argv):
    if argv[:1] == ["--selftest"]:
        selftest(Index(), int(argv[1]) if len(argv) > 1 else 1)
        return 0
    if any(a.startswith("-") for a in argv):
        print(__doc__)
        return 2
    paths = [Path(a).resolve() for a in argv] or changed()
    if not paths:
        print("No changed Java files.")
        return 0
    index, failed, total = Index(), False, 0
    for path in paths:
        s = index.sources.get(path)
        if s is None:
            print("%s: not a Java file under src/main/java" % path)
            failed = True
            continue
        if s.wildcard:
            print("%s: skipped, it has a wildcard import" % path.name)
            continue
        add, notes = missing(index, path, s)
        if add:
            path.write_text(insert(s.text, add), encoding="utf-8")
            total += len(add)
            print("%s: +%d" % (path.name, len(add)))
        for name, owner, note in notes:
            if note == "guess":
                print("  guess: %s -> %s" % (name, owner))
            else:
                failed = True
                print("  UNRESOLVED %s (%s)" % (name, note))
    print("%d import(s) added to %d file(s) checked" % (total, len(paths)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
