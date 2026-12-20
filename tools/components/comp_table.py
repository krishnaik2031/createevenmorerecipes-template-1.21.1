#!/usr/bin/env python3
"""Small Items (components): the one table every `tools/components/` script reads (stdlib only; importable with
`sys.path.insert(0, ".../tools/components"); import comp_table`).

A PART is a small component item (Resistor, Diode, ...) that ONLY a component machine makes. A machine = a row of MACHINES;
a part = a row of PARTS (id, name, kind, machine, recipe). Chat 1 builds the Component Assembler (passive parts) and the
Precision Assembler (active parts); later chats add rows (and Java ids in `components/Components`). Keep `Components.java`
(MACHINE_IDS, PART_IDS) in step with this file.

Recipe inputs: `item:ns:id`-style strings are written as ("item", "ns:id", count) / ("tag", "ns:tag", count); a repeated entry in the
JSON is a count (Create's processing JSON). A machine has FOUR input slots, so a recipe holds at most four different inputs.
`time` is in ticks at 16 RPM.
"""

MOD = "createevenmorerecipes"

# machine id, recipe type, name, stress per RPM, tier note
MACHINES = [
    dict(id="component_assembler", type="component_assembly", name="Component Assembler", stress=6, time_note="passive parts",
         casing="create:block/brass_casing", plate=MOD + ":block/copper_sheet_block", rotor="spool"),
    dict(id="precision_assembler", type="precision_assembly", name="Precision Assembler", stress=10, time_note="active parts",
         casing="create:block/copper_casing", plate=MOD + ":block/stainless_steel_sheet_block", rotor="carousel"),
    # chat 2: Thermal-gated (its crafting recipe holds a Thermal Mechanism); makes the fluid and heat parts
    dict(id="vacuum_sealer", type="vacuum_sealing", name="Vacuum Sealer", stress=8, time_note="fluid and heat parts",
         casing="create:block/railway_casing", plate=MOD + ":block/iron_sheet_block", rotor="rollers"),
]

KINDS = {"passive": "Passive parts", "active": "Active parts", "mechanical": "Mechanical parts", "drive": "Drive parts",
         "fluid": "Fluid and heat parts"}


def it(item, count=1):
    return ("item", item, count)


def tg(tag, count=1):
    return ("tag", tag, count)


# id, name, kind, machine, ingredients, count produced per run, time (ticks at 16 RPM), look (hint for the icon script)
PARTS = [
    # ---- passive parts (Component Assembler)
    dict(id="resistor", name="Resistor", kind="passive", machine="component_assembler", count=8, time=40,
         inputs=[it(MOD + ":carbon_black"), it("minecraft:clay_ball"), it(MOD + ":copper_wire", 2)],
         blurb="A carbon-and-clay body with a colour code, for limiting current."),
    dict(id="capacitor", name="Capacitor", kind="passive", machine="component_assembler", count=4, time=60,
         inputs=[it("create:copper_sheet", 2), it("minecraft:paper"), it(MOD + ":copper_wire")],
         blurb="Two foils and a paper dielectric rolled into a can, for holding charge."),
    dict(id="inductor_coil", name="Inductor Coil", kind="passive", machine="component_assembler", count=4, time=60,
         inputs=[it(MOD + ":copper_wire", 3), it("minecraft:iron_nugget")],
         blurb="Copper wire wound round an iron core, for smoothing a current."),
    dict(id="ferrite_magnet", name="Ferrite Magnet", kind="passive", machine="component_assembler", count=4, time=60,
         inputs=[it("minecraft:iron_nugget", 2), it("minecraft:clay_ball"), it("minecraft:redstone")],
         blurb="A fired iron-oxide ceramic magnet, for relays and pickups."),
    dict(id="fuse", name="Fuse", kind="passive", machine="component_assembler", count=4, time=40,
         inputs=[it(MOD + ":glass_tube"), it(MOD + ":copper_wire", 2)],
         blurb="A glass tube with a thin wire that burns out first, for protecting a circuit."),
    dict(id="bare_pcb", name="Bare PCB", kind="passive", machine="component_assembler", count=4, time=80,
         inputs=[it(MOD + ":bakelite_sheet"), it("create:copper_sheet")],
         blurb="A bakelite board with printed copper tracks, waiting for its parts."),
    # ---- active parts (Precision Assembler)
    dict(id="diode", name="Diode", kind="active", machine="precision_assembler", count=8, time=60,
         inputs=[it(MOD + ":silicon_wafer"), it(MOD + ":copper_wire", 2)],
         blurb="A silicon junction that lets current through one way only."),
    dict(id="transistor", name="Transistor", kind="active", machine="precision_assembler", count=4, time=80,
         inputs=[it(MOD + ":silicon_wafer"), it(MOD + ":gold_wire", 2), it(MOD + ":rubber")],
         blurb="A three-legged silicon switch, for amplifying and switching."),
    dict(id="led", name="LED", kind="active", machine="precision_assembler", count=6, time=80,
         inputs=[it(MOD + ":silicon_wafer"), it(MOD + ":gold_wire"), it("minecraft:glowstone_dust")],
         blurb="A silicon diode that glows when current flows."),
    dict(id="piezo_element", name="Piezo Element", kind="active", machine="precision_assembler", count=4, time=80,
         inputs=[it("minecraft:quartz", 2), it(MOD + ":gold_wire")],
         blurb="A quartz disc that turns a squeeze into a spark and a spark into a buzz."),
    dict(id="relay", name="Relay", kind="active", machine="precision_assembler", count=2, time=100,
         inputs=[it(MOD + ":inductor_coil"), it(MOD + ":iron_spring"), it("minecraft:redstone"), it("minecraft:iron_nugget", 2)],
         blurb="A coil, a spring and a pair of contacts: a switch worked by a current."),
    dict(id="circuit_board", name="Circuit Board", kind="active", machine="precision_assembler", count=1, time=120,
         inputs=[it(MOD + ":bare_pcb"), it(MOD + ":resistor", 2), it(MOD + ":capacitor", 2), it(MOD + ":transistor", 2)],
         blurb="A Bare PCB populated with resistors, capacitors and transistors."),
    # ---- mechanical parts (Component Assembler; iron and brass only, so they stay Frontier-safe)
    dict(id="escapement", name="Escapement", kind="mechanical", machine="component_assembler", count=2, time=80,
         inputs=[it("create:brass_sheet"), it(MOD + ":iron_spring"), it("minecraft:iron_nugget", 2)],
         blurb="An anchor and a spring that let a wheel advance one tooth at a time."),
    dict(id="cam", name="Cam", kind="mechanical", machine="component_assembler", count=4, time=60,
         inputs=[it("create:iron_sheet"), it(MOD + ":iron_rod")],
         blurb="An eccentric lobe on a rod that turns a spin into a push."),
    dict(id="ratchet", name="Ratchet", kind="mechanical", machine="component_assembler", count=2, time=60,
         inputs=[it("create:iron_sheet"), it(MOD + ":iron_spring"), it("minecraft:iron_nugget", 2)],
         blurb="A toothed wheel and a sprung pawl that only let it turn one way."),
    dict(id="governor_weight", name="Governor Weight", kind="mechanical", machine="component_assembler", count=4, time=60,
         inputs=[it("create:brass_sheet", 2), it(MOD + ":iron_rod")],
         blurb="A brass bob that swings outwards as a shaft spins faster."),
    dict(id="clutch_plate", name="Clutch Plate", kind="mechanical", machine="component_assembler", count=4, time=60,
         inputs=[it("create:brass_sheet"), it(MOD + ":rubber"), it("minecraft:iron_nugget", 2)],
         blurb="A brass disc faced with rubber, for slipping a drive gently into gear."),
    # ---- drive parts (Precision Assembler)
    dict(id="planetary_gear_set", name="Planetary Gear Set", kind="drive", machine="precision_assembler", count=1, time=120,
         inputs=[it(MOD + ":brass_gear", 2), it(MOD + ":iron_gear"), it(MOD + ":iron_rod")],
         blurb="A sun gear, planets and a ring in one compact stack, for a big reduction."),
    dict(id="servo_motor", name="Servo Motor", kind="drive", machine="precision_assembler", count=1, time=160,
         inputs=[it(MOD + ":inductor_coil", 2), it(MOD + ":ferrite_magnet", 2), it(MOD + ":circuit_board"),
                 it(MOD + ":planetary_gear_set")],
         blurb="A small motor with a circuit board and a gearbox, for turning to an exact angle."),
    dict(id="stepper_motor", name="Stepper Motor", kind="drive", machine="precision_assembler", count=2, time=140,
         inputs=[it(MOD + ":inductor_coil", 3), it(MOD + ":ferrite_magnet", 2), it(MOD + ":ratchet"), it(MOD + ":diode", 2)],
         blurb="A motor that turns in fixed steps, one pulse at a time."),
    # ---- fluid and heat parts (Vacuum Sealer)
    dict(id="check_valve", name="Check Valve", kind="fluid", machine="vacuum_sealer", count=2, time=60,
         inputs=[it("create:brass_sheet"), it(MOD + ":iron_spring"), it(MOD + ":rubber")],
         blurb="A sprung flap that lets a fluid pass one way only."),
    dict(id="diaphragm", name="Diaphragm", kind="fluid", machine="vacuum_sealer", count=4, time=60,
         inputs=[it(MOD + ":rubberised_canvas"), it(MOD + ":rubber")],
         blurb="A flexible sealed membrane that moves with pressure."),
    dict(id="nozzle_tip", name="Nozzle Tip", kind="fluid", machine="vacuum_sealer", count=4, time=60,
         inputs=[it("create:brass_sheet"), it(MOD + ":glass_tube")],
         blurb="A drilled brass tip that shapes a jet of fluid."),
    dict(id="impeller", name="Impeller", kind="fluid", machine="vacuum_sealer", count=2, time=80,
         inputs=[it("create:brass_sheet", 2), it(MOD + ":iron_rod"), it(MOD + ":rubber")],
         blurb="A vaned wheel that throws fluid outwards as it spins."),
    dict(id="filter_element", name="Filter Element", kind="fluid", machine="vacuum_sealer", count=2, time=60,
         inputs=[it(MOD + ":iron_mesh"), it(MOD + ":synthetic_fibre", 2), it("minecraft:paper")],
         blurb="Mesh, fibre and paper pleated into a cartridge that strains out grit."),
    dict(id="heating_element", name="Heating Element", kind="fluid", machine="vacuum_sealer", count=2, time=80,
         inputs=[tg(MOD + ":gated/wires/nichrome", 3), it("minecraft:clay_ball"), it("minecraft:iron_nugget")],
         blurb="Nichrome wire wound on a ceramic former, for turning current into heat."),
    dict(id="pressure_sensor", name="Pressure Sensor", kind="fluid", machine="vacuum_sealer", count=2, time=100,
         inputs=[it(MOD + ":piezo_element"), it(MOD + ":diaphragm"), it("create:brass_sheet"), it(MOD + ":copper_wire", 2)],
         blurb="A diaphragm pressing on a piezo element, so a squeeze becomes a signal."),
]

MACHINE_IDS = [m["id"] for m in MACHINES]
PART_IDS = [p["id"] for p in PARTS]


def machine(mid):
    return next(m for m in MACHINES if m["id"] == mid)


def parts_of(mid):
    return [p for p in PARTS if p["machine"] == mid]


def ingredient_json(entry):
    """One table entry -> the list of JSON ingredients (a repeated entry is a count)."""
    kind, ident, count = entry
    return [{kind: ident} for _ in range(count)]
