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
MACHINE_TEXT.update({
    "gear_shaper": dict(
        summary="Cuts _bevel gears_, _worm gears_, _helical gears_, _racks_ and _sprockets_ from ingots at _2x_ a hand route.",
        cond="When turned from below (_12 SU_ per RPM)",
        beh="Feed it _ingots_ of any of the eight Bits & Bobs metals. Set the _filter_ on top to pick the part.",
        adv_title="Cog in the Machine", adv_desc="Place a Gear Shaper. Teeth cut true, by the dozen",
        info="The Gear Shaper cuts an ingot into a batch of bevel gears, worm gears, helical gears, racks or sprockets at about twice the yield of a hand route, in eight metals. It is the Steel tier and needs a Thermal Mechanism to build, along with steel gears, hex nuts and screws from the Cold Header. Set the filter on top to pick the part. Turn it from below (12 SU per RPM). The parts are machine-only: nothing else makes them, and nothing turns them back into metal."),
    "ring_roller": dict(
        summary="Rolls _piston rings_ and _collars_ from ingots at _2.25x_ a hand route.",
        cond="When turned from below (_10 SU_ per RPM)",
        beh="Feed it _ingots_ of any of the eight Bits & Bobs metals. Set the _filter_ on top to pick the part.",
        adv_title="Ring Leader", adv_desc="Place a Ring Roller. Round and round it goes, and a ring comes out",
        info="The Ring Roller rolls an ingot into a batch of piston rings or collars at about 2.25 times the yield of a hand route, in eight metals. It is a Cast Iron machine and needs a Thermal Mechanism to build, along with cast iron studs. Set the filter on top to pick the part. Turn it from below (10 SU per RPM). The parts are machine-only: nothing else makes them, and nothing turns them back into metal."),
    "bearing_assembler": dict(
        summary="Builds _roller bearings_ and _thrust bearings_ from ingots at _2x_ a hand route.",
        cond="When turned from below (_12 SU_ per RPM)",
        beh="Feed it _ingots_ of any of the eight Bits & Bobs metals. Set the _filter_ on top to pick the part.",
        adv_title="Smooth Operator", adv_desc="Place a Bearing Assembler. Less friction, more everything",
        info="The Bearing Assembler turns an ingot into a batch of roller bearings or thrust bearings at about twice the yield of a hand route, in eight metals. It is the Steel tier and needs a Thermal Mechanism to build, along with steel washers and circlips. Set the filter on top to pick the part. Turn it from below (12 SU per RPM). The parts are machine-only: nothing else makes them, and nothing turns them back into metal."),
})
TITLES = {"punching": "Punching", "cold_heading": "Cold Heading", "thread_rolling": "Thread Rolling", "wire_forming": "Wire Forming",
          "gear_shaping": "Gear Shaping", "ring_rolling": "Ring Rolling", "bearing_assembly": "Bearing Assembly"}

# Machine Upgrades (Roller Bearing Kit 0.60 stress, Worm Gearset 1.75 speed / 1.05 stress, Seal Kit): numbers in `bitsbobs/BitsBobs`.
UPGRADE_TEXT = {
    "roller_bearing_kit": ("Roller Bearing Kit",
        "A caged ring of rollers that makes a machine _run lighter_.",
        "Fits to the machine: it needs _40%% less stress_ at the same RPM. It does not change what the machine makes. A machine holds one upgrade (two on a Compressed one), one of each kind: it takes the place of a bearing kit.",
        "A Roller Bearing Kit is a bearing upgrade, fitted by right-clicking a Workshop machine. It cuts the machine's stress by 40%%, a little better than the Fortified Steel kit (38%%) and not quite the Titanium kit (45%%). It is made from a Steel Bearing Kit and steel roller and thrust bearings, so it needs the Bearing Assembler. Sneak and right-click with an empty hand to take it back."),
    "worm_gearset": ("Worm Gearset",
        "A worm-driven gearset that makes a machine _work faster_ without much extra load.",
        "Fits to the machine: it works _75%% faster_ at the same RPM, for only _5%% more stress_. It does not change what the machine makes. A machine holds one upgrade (two on a Compressed one), one of each kind: it takes the place of a gearset.",
        "A Worm Gearset is a gearset upgrade, fitted by right-clicking a Workshop machine. The machine works 75%% faster at the same RPM, for only 5%% more stress: faster than the Steel Gearset (50%%) and far lighter than the Hardened one. It is made from a Steel Gearset and steel worm and helical gears from the Gear Shaper. Sneak and right-click with an empty hand to take it back."),
    "seal_kit": ("Seal Kit",
        "A rubber seal with steel rings that lets a machine _rest for free_.",
        "Fits to the machine: while the machine has _nothing to do_ (no recipe in it) it counts as _no stress_ on the network, and it counts in full again the moment it starts working. A machine holds one upgrade (two on a Compressed one), one of each kind.",
        "A Seal Kit is fitted by right-clicking a Workshop machine. While the machine has no recipe in it, the network counts none of its stress; when it starts a recipe it counts in full again, so a network can overstress when idle machines start together. A stalled machine (output full) still counts as working. It is made from steel piston rings and collars, so it needs the Ring Roller. The Seal Kit is its own kind of upgrade, so a Compressed machine (two slots) can hold it together with a bearing kit or a gearset. Sneak and right-click with an empty hand to take it back."),
}

# Sprocket Chain Drives (ranges / links / stress from forms.SPROCKET_DRIVES, copied into the text below)
SPROCKET_TEXT = dict(
    summary="A toothed wheel on a shaft that passes rotation to other sprockets along a _chain_.",
    cond1="When right-clicked with a _chain_, then another sprocket",
    beh1="Links the two with chains (one per two blocks) if they turn on the _same axis_, sit in a _straight line_ and are within range: _%s blocks_, %s links per sprocket, _%s SU_ per RPM. Rotation passes at the same speed and direction.",
    cond2="When sneaking, with an empty hand",
    beh2="Cuts the newest link and gives the chains back.",
    info="A Sprocket Chain Drive is a wheel on a shaft. Click it with a vanilla chain and then another sprocket that turns on the same axis, in a straight line from it, and the two are linked: they turn at the same speed in the same direction, and the stress adds up on one network. A link costs one chain per two blocks of distance (rounded up), given back when it is cut (sneak and right-click with an empty hand) or a sprocket is broken. Tiers: Steel reaches 8 blocks with 2 links per sprocket (2 SU per RPM), Titanium 16 blocks with 3 links (1.5 SU), Carbon Steel 32 blocks with 4 links (1 SU). A link takes the shorter range of its two sprockets. The Rope Drive Pulley links two pulleys end to end along their shafts; a chain links shafts side by side.",
)
SPROCKET_ADV = dict(title="Chain Reaction", desc="Place a Sprocket Chain Drive. Two shafts, side by side, turning as one")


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
    for drive in forms.SPROCKET_DRIVES:
        did, t = drive["id"], SPROCKET_TEXT
        kv += [("block.%s.%s" % (M, did), drive["name"]),
               ("block.%s.%s.tooltip.summary" % (M, did), t["summary"]),
               ("block.%s.%s.tooltip.condition1" % (M, did), t["cond1"]),
               ("block.%s.%s.tooltip.behaviour1" % (M, did), t["beh1"] % (drive["range"], drive["links"], drive["stress"])),
               ("block.%s.%s.tooltip.condition2" % (M, did), t["cond2"]),
               ("block.%s.%s.tooltip.behaviour2" % (M, did), t["beh2"])]
    kv += [("%s.info.bitsbobs.sprocket_chain_drive" % M, SPROCKET_TEXT["info"]),
           ("advancements.%s.fabrication.sprocket_chain_drive.title" % M, SPROCKET_ADV["title"]),
           ("advancements.%s.fabrication.sprocket_chain_drive.description" % M, SPROCKET_ADV["desc"]),
           ("%s.sprocket.goggles" % M, "Chain links: %s / %s (range %s blocks)"),
           ("%s.sprocket.first" % M, "First sprocket marked: click the second one with the chain"),
           ("%s.sprocket.cancelled" % M, "Linking cancelled"),
           ("%s.sprocket.lost" % M, "A sprocket is gone: start again"),
           ("%s.sprocket.axis" % M, "The sprockets must turn on the same axis"),
           ("%s.sprocket.aligned" % M, "The sprockets must be in a straight line, side by side (not along the shaft)"),
           ("%s.sprocket.too_close" % M, "The sprockets are too close: they need at least 2 blocks between their centres"),
           ("%s.sprocket.too_far" % M, "Too far: the longest link is %s blocks"),
           ("%s.sprocket.already" % M, "These two are already linked"),
           ("%s.sprocket.full" % M, "A sprocket has no free link left"),
           ("%s.sprocket.need_chain" % M, "You need %s chains for this link"),
           ("%s.sprocket.linked" % M, "Linked over %s blocks"),
           ("%s.sprocket.cut" % M, "Link cut"),
           ("%s.upgrade.goggles.seal" % M, "free while idle"),
           ("%s.info.hardware.upgrade.seal" % M, UPGRADE_TEXT["seal_kit"][3])]
    for uid, (name, summary, behaviour, info) in UPGRADE_TEXT.items():
        kv += [("item.%s.%s" % (M, uid), name),
               ("item.%s.%s.tooltip.summary" % (M, uid), summary),
               ("item.%s.%s.tooltip.condition1" % (M, uid), "When right-clicked on a Workshop machine"),
               ("item.%s.%s.tooltip.behaviour1" % (M, uid), behaviour),
               ("%s.info.bitsbobs.%s" % (M, uid), info)]
    kv += [("%s.bitsbobs.made_in" % M, "Made in a %s"),
           ("%s.bitsbobs.jei_time" % M, "%s s per run at 16 RPM, %s s at 32")]
    cmd = [sys.executable, str(ROOT / "tools/lang_add.py")] + ["%s=%s" % (k, v) for k, v in kv]
    out = subprocess.run(cmd, capture_output=True, text=True)
    print(out.stdout.strip().splitlines()[-1] if out.stdout.strip() else out.stderr.strip())
    return out.returncode


if __name__ == "__main__":
    sys.exit(main())
