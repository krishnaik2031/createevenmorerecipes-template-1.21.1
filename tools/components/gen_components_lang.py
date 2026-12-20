#!/usr/bin/env python3
"""Small Items (components), chat 1: every lang key (through tools/lang_add.py; en_us.json is never edited by hand).

Run from the repo root:  python3 tools/components/gen_components_lang.py   (a rerun changes nothing)
Keys: item names, the machines' names / tooltips / JEI info pages, the JEI category titles, the "Made in" tooltip, the
catalog page titles and the advancements. Numbers (batch sizes, times, stress) come from `comp_table.py`, so they cannot drift.
Run `tools/gen_ponder_lang.py` last after lang-writing generators (a Ponder scene comes in chat 5).
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import comp_table as T  # noqa: E402

ROOT = HERE.parent.parent
M = T.MOD


def names(kind):
    return ", ".join(p["name"] + "s" for p in T.PARTS if p["kind"] == kind)


def batches(mid):
    return "; ".join("%d %s%s" % (p["count"], p["name"], "" if p["count"] == 1 else "s") for p in T.parts_of(mid))


MACHINE_TEXT = {
    "component_assembler": dict(
        summary="Assembles the _passive parts_ of electronics: resistors, capacitors, coils, ferrite magnets, fuses and bare circuit boards.",
        cond="When turned from below (_%d SU_ per RPM)" % T.machine("component_assembler")["stress"],
        beh="Feed it wire, clay, carbon black, copper sheets and the like in its _four input slots_. Set the _filter_ on top to pick the part.",
        adv_title="Parts Department", adv_desc="Place a Component Assembler. Every circuit starts with resistors and capacitors",
        info="The Component Assembler is the first machine of the Small Items update. It is a Brass machine (a Precision Mechanism, brass plates and a Mechanical Press) and has four input slots, so a recipe can take up to four different inputs. It makes the passive parts: per run, %s. One input makes several parts, so set the filter on top to pick the part, or the first match by recipe id runs. Turn it from below (%d SU per RPM); the times are on the recipe pages. The parts are machine-only: nothing else makes them, and nothing turns them back into metal. They go into new machines and gadgets, starting with the Precision Assembler." % (
            batches("component_assembler"), T.machine("component_assembler")["stress"])),
    "precision_assembler": dict(
        summary="Assembles the _active parts_: diodes, transistors, LEDs, piezo elements, relays and finished circuit boards.",
        cond="When turned from below (_%d SU_ per RPM)" % T.machine("precision_assembler")["stress"],
        beh="Feed it silicon wafers, gold wire and parts from the Component Assembler in its _four input slots_. Set the _filter_ on top to pick the part.",
        adv_title="Fine Assembly", adv_desc="Place a Precision Assembler. Silicon, gold wire and a steady hand",
        info="The Precision Assembler makes the active parts: per run, %s. It is a Thermal machine: it needs a Thermal Mechanism to build, along with a Resistor, Capacitor, Inductor Coil, Fuse and Ferrite Magnet from the Component Assembler. The semiconductors are cut from Silicon Wafers; the Relay takes an Inductor Coil and an Iron Spring made elsewhere, and the Circuit Board takes a Bare PCB, 2 Resistors, 2 Capacitors and 2 Transistors. It has four input slots; set the filter on top to pick the part. Turn it from below (%d SU per RPM). The parts are machine-only: nothing else makes them, and nothing turns them back into metal." % (
            batches("precision_assembler"), T.machine("precision_assembler")["stress"])),
}

ADV = {
    "root": ("Small Parts, Big Machines", "Obtain a component or a component machine"),
    "passive_set": ("Passive Income", "Obtain every passive part: resistor, capacitor, inductor coil, ferrite magnet, fuse and bare PCB"),
    "circuit_board": ("Populated", "Obtain a Circuit Board: a bare PCB with resistors, capacitors and transistors on it"),
}


def main():
    kv = []
    for part in T.PARTS:
        kv.append(("item.%s.%s" % (M, part["id"]), part["name"]))
        kv.append(("item.%s.%s.tooltip.summary" % (M, part["id"]), part["blurb"]))
    for machine in T.MACHINES:
        mid, t = machine["id"], MACHINE_TEXT[machine["id"]]
        kv += [("block.%s.%s" % (M, mid), machine["name"]),
               ("block.%s.%s.tooltip.summary" % (M, mid), t["summary"]),
               ("block.%s.%s.tooltip.condition1" % (M, mid), t["cond"]),
               ("block.%s.%s.tooltip.behaviour1" % (M, mid), t["beh"]),
               ("%s.recipe.%s" % (M, machine["type"]), machine["name"]),
               ("%s.info.components.%s" % (M, mid), t["info"]),
               ("advancements.%s.components.%s.title" % (M, mid), t["adv_title"]),
               ("advancements.%s.components.%s.description" % (M, mid), t["adv_desc"])]
    for aid, (title, desc) in ADV.items():
        kv += [("advancements.%s.components.%s.title" % (M, aid), title),
               ("advancements.%s.components.%s.description" % (M, aid), desc)]
    kv += [("%s.components.made_in" % M, "Made in a %s"),
           ("%s.recipe.component_catalog" % M, "Component Catalog"),
           ("%s.components.catalog.passive" % M, "Passive parts"),
           ("%s.components.catalog.active" % M, "Active parts")]
    cmd = [sys.executable, str(ROOT / "tools/lang_add.py")] + ["%s=%s" % (k, v) for k, v in kv]
    out = subprocess.run(cmd, capture_output=True, text=True)
    print(out.stdout.strip().splitlines()[-1] if out.stdout.strip() else out.stderr.strip())
    return out.returncode


if __name__ == "__main__":
    sys.exit(main())
