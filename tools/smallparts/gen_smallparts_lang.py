#!/usr/bin/env python3
"""Bits & Bobs lang (stdlib): every `en_us.json` key of the update as ONE block, written through tools/lang_add.py (an
existing key is replaced in place, so a rerun changes nothing). Owner of: the part names `item.createevenmorerecipes.<metal>_<form>`,
the machines' names and tooltips, the JEI titles / time line / info pages, the "Made in" tooltip and the advancements.
Edit the text HERE (the numbers quoted are copied by hand from `bitsbobs/BitsBobs.java` and `forms.py`: stress per RPM,
yield targets); a later chat appends its rows.

Run from the repo root:  python3 tools/smallparts/gen_smallparts_lang.py
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forms  # noqa: E402

ROOT = HERE.parent.parent
M = "createevenmorerecipes"

MACHINE_TEXT = {
    "washer_punch": dict(
        summary="Punches _washers_, _lock washers_, _shims_ and _circlips_ out of sheet metal, about _1.5x_ what a hand route would give.",
        cond="When turned from below (_4 SU_ per RPM)",
        beh="Feed it _sheets_ of iron, brass, bronze, cast iron, steel, stainless steel, titanium or carbon steel. Set the _filter_ on top to pick the part.",
        adv_title="Punch Line", adv_desc="Place a Washer Punch. Every bolt needs a washer, and now you can make a pile of them",
        info="The Washer Punch is the first machine of the Bits & Bobs update, and needs only an Andesite Mechanism. It punches a metal sheet into a batch of washers, lock washers, shims or circlips, in eight metals (iron, brass, bronze, cast iron, steel, stainless steel, titanium, carbon steel) at about 1.5 times the yield of a hand route. One metal makes several parts: set the filter on top to pick the part, or the first match by recipe id runs. Turn it from below (4 SU per RPM); the batch sizes are on the recipe pages. These parts are machine-only: nothing else makes them, and nothing turns them back into metal."),
    "cold_header": dict(
        summary="Cold-forms _screws_, _hex nuts_, _blind rivets_ and _ferrules_ from ingots, about _1.75x_ a hand route.",
        cond="When turned from below (_8 SU_ per RPM)",
        beh="Feed it _ingots_ of any of the eight Bits & Bobs metals. Set the _filter_ on top to pick the part.",
        adv_title="Head Start", adv_desc="Place a Cold Header. Screws and nuts by the dozen from a single ingot",
        info="The Cold Header squeezes an ingot through its heading die into screws, hex nuts, blind rivets or ferrules at about 1.75 times a hand route, in eight metals. It needs a Precision Mechanism to build, so it is the Brass tier. Set the filter on top to pick the part. Turn it from below (8 SU per RPM). The parts are machine-only: nothing else makes them, and nothing turns them back into metal."),
    "thread_roller": dict(
        summary="Rolls _studs_ and _threaded rod_ from ingots at _2x_ a hand route.",
        cond="When turned from below (_8 SU_ per RPM)",
        beh="Feed it _ingots_ of any of the eight Bits & Bobs metals. Set the _filter_ on top to pick the part.",
        adv_title="Thread the Needle", adv_desc="Place a Thread Roller. Rolled threads are stronger than cut ones, and quicker too",
        info="The Thread Roller rolls a thread into an ingot's worth of metal, making studs or threaded rod at twice the yield of a hand route, in eight metals. It is the Bronze tier and needs a Thermal Mechanism to build. Set the filter on top to pick the part. Turn it from below (8 SU per RPM). The parts are machine-only: nothing else makes them, and nothing turns them back into metal."),
    "wire_former": dict(
        summary="Bends _staples_, _cotter pins_ and _hooks and eyes_ out of ingots at _2x_ a hand route.",
        cond="When turned from below (_6 SU_ per RPM)",
        beh="Feed it _ingots_ of any of the eight Bits & Bobs metals. Set the _filter_ on top to pick the part.",
        adv_title="Bent Out of Shape", adv_desc="Place a Wire Former. Wire goes in, tiny useful loops come out",
        info="The Wire Former draws an ingot into wire and bends it into staples, cotter pins or hooks and eyes at twice the yield of a hand route, in eight metals. It is the Bronze tier and needs a Thermal Mechanism to build. Set the filter on top to pick the part. Turn it from below (6 SU per RPM). The parts are machine-only: nothing else makes them, and nothing turns them back into metal."),
}
TITLES = {"punching": "Punching", "cold_heading": "Cold Heading", "thread_rolling": "Thread Rolling", "wire_forming": "Wire Forming"}


def main():
    kv = []
    for form in forms.FORMS:
        for metal in forms.METALS:
            kv.append(("item.%s.%s" % (M, forms.part_id(metal, form)), forms.part_name(metal, form)))
    for machine in forms.MACHINES:
        mid, t = machine["id"], MACHINE_TEXT[machine["id"]]
        kv += [("block.%s.%s" % (M, mid), machine["name"]),
               ("block.%s.%s.tooltip.summary" % (M, mid), t["summary"]),
               ("block.%s.%s.tooltip.condition1" % (M, mid), t["cond"]),
               ("block.%s.%s.tooltip.behaviour1" % (M, mid), t["beh"]),
               ("%s.recipe.%s" % (M, machine["type"]), TITLES[machine["type"]]),
               ("%s.info.bitsbobs.%s" % (M, mid), t["info"]),
               ("advancements.%s.fabrication.%s.title" % (M, mid), t["adv_title"]),
               ("advancements.%s.fabrication.%s.description" % (M, mid), t["adv_desc"])]
    kv += [("%s.bitsbobs.made_in" % M, "Made in a %s"),
           ("%s.bitsbobs.jei_time" % M, "%s s per run at 16 RPM, %s s at 32")]
    cmd = [sys.executable, str(ROOT / "tools/lang_add.py")] + ["%s=%s" % (k, v) for k, v in kv]
    out = subprocess.run(cmd, capture_output=True, text=True)
    print(out.stdout.strip().splitlines()[-1] if out.stdout.strip() else out.stderr.strip())
    return out.returncode


if __name__ == "__main__":
    sys.exit(main())
