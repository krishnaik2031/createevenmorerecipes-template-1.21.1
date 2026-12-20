# Small Items: components (chats 1-5 planned; chat 1 built)

<!-- tldr -->
**TL;DR** Small component items (Resistor, Capacitor, Diode, Transistor, Circuit Board, ...) that ONLY component machines make, and the machines. They are REQUIRED parts of NEW recipes only (new machines, gadgets, upgrades); existing recipes are not rewritten. Chat 1 built the framework, the Component Assembler (passive parts: Resistor, Capacitor, Inductor Coil, Ferrite Magnet, Fuse, Bare PCB) and the Precision Assembler (active parts: Diode, Transistor, LED, Piezo Element, Relay, Circuit Board).
- **Code**: package `components/` (holder `Components`, `ComponentMachineBlock`, `ComponentPartItem`; client `components/client/ComponentsClient`; JEI `compat/jei/ComponentsJEI`, `ComponentMachineCategory`, `ComponentCatalogCategory`). A component machine IS a Bits & Bobs machine: it reuses `BitsMachineBlockEntity` (filter on top, shaft from below) and `BitsRecipe`, with its own block entity type and recipe type. Hooked with one line per method into `fabrication/Fabrication`, `FabricationClient`, `FabricationJEI`.
- **Generated, never hand-edit**: one table `tools/components/comp_table.py` drives `gen_components.py` (recipes `recipe/{component_assembly,precision_assembly}/`, machine crafting `recipe/crafting/components/`, tags `components`, `components/<kind>`, `components_items`, advancements `components/*`), `gen_components_assets.py` (12 icons + item models, the two machines' models / blockstates / loot) and `gen_components_lang.py` (every lang key). Run in that order after a change to the table; expect `git status` clean.
- **Rules that bite**: parts are MACHINE-ONLY and return no metal (`gen_components.py` FAILS if a recipe outside `ALLOWED_CONSUMERS` or the two machine types takes a part or the `components` tags: later chats add their crafting dir there); a machine has FOUR input slots, so a recipe holds at most four different inputs and 16 items; Thermal gate (the Precision Assembler's crafting recipe holds a Thermal Mechanism; `tools/gates.json` lists it); the Component Assembler is Frontier-safe (Precision Mechanism, no Bronze / Cast Iron / Steel / Blazesteel / Thermal Mechanism); metal inputs would use `gated/` tags (none yet).
- **Start with**: "Design", "Machines", "Adding a part or machine".
<!-- /tldr -->

## Design

- **Gate = the machine that makes the part.** Component Assembler (Brass, `component_assembly`, 6 SU per RPM), Precision Assembler (Thermal, `precision_assembly`, 10 SU per RPM). Planned: Vacuum Sealer (Thermal, chat 2), Optics Bench (Titanium, chat 3).
- **Tags**: `createevenmorerecipes:components` (nests `components/passive`, `components/active`, later kinds) is nested in `hardware_parts`, so the Hardware satchel takes the parts and the "Used in" tooltip (`hardware/client/PartUsageTooltips`) lists their uses. `components_items` (machines + parts) triggers the advancement root `components/root`.
- **Ids**: `<part>` plain (`resistor`, `diode`); ids already taken by blocks: `thermocouple`, `capacitor_bank`, `piezo_generator`, `superconductor_winder` (name the sensor item Thermopile); `o_ring`, `grommet` are Bits & Bobs soft parts (chat 2 reuses them, never a second id); `quartz_oscillator` exists (chat 3 stretch item ties into it).
- **Inputs** (Frontier / Brass level for the Component Assembler, wafers and gold wire for the Precision Assembler): Resistor 1 Carbon Black + 1 Clay Ball + 2 Copper Wire -> 8; Capacitor 2 Copper Sheets + Paper + Copper Wire -> 4; Inductor Coil 3 Copper Wire + Iron Nugget -> 4; Ferrite Magnet 2 Iron Nuggets + Clay + Redstone -> 4; Fuse Glass Tube + 2 Copper Wire -> 4; Bare PCB Bakelite Sheet + Copper Sheet -> 4; Diode Silicon Wafer + 2 Copper Wire -> 8; Transistor Silicon Wafer + 2 Gold Wire + Rubber -> 4; LED Silicon Wafer + Gold Wire + Glowstone Dust -> 6; Piezo Element 2 Quartz + Gold Wire -> 4; Relay Inductor Coil + Iron Spring + Redstone + 2 Iron Nuggets -> 2; Circuit Board Bare PCB + 2 Resistors + 2 Capacitors + 2 Transistors -> 1. The table is the truth (`comp_table.PARTS`); the lang info pages are generated from it.

## Machines

Same as a Bits & Bobs machine (`guide/systems/bitsbobs.md` "Machines"): Workshop base, shaft from below, a filter on top picks the product by the recipe's first result (none = first by recipe id). Layout `Components.LAYOUT` = 4 input slots, 4 output slots (the Bits machines have 2 / 6). Stress is in `Components.stressOf`; `processing_time` is at 16 RPM.

| Machine | Recipe type | Crafting (`recipe/crafting/components/`) | Tier |
|---|---|---|---|
| Component Assembler | `component_assembly` | Brass Plates, Precision Mechanism, Copper Wire, Brass Casing, Mechanical Press | Brass (Frontier-safe) |
| Precision Assembler | `precision_assembly` | Resistor, Capacitor, Inductor Coil, Fuse, Ferrite Magnet, Thermal Mechanism, 2 Precision Mechanisms, Brass Casing | Thermal |

Assets: no new block textures (Create casings + this mod's sheet blocks), each model has a spinning rotor partial (`models/block/components/<id>/rotor.json`, `SpinningPartRenderer`). Display Links bind to the Fabrication machine source. Advancements `components/*` (root, one per machine, `passive_set` goal, `circuit_board` goal). JEI: one category per machine (`ComponentMachineCategory`, ids `component_assembly`, `precision_assembly`), the "Component Catalog" (one page per kind, built from `Components.PARTS`, no JSON) and an info page `createevenmorerecipes.info.components.<machine id>`.

## Adding a part or machine

Part: a row in `comp_table.PARTS` (+ a `Part` in `Components.PARTS`, an icon function in `gen_components_assets.ICONS`, a catalog title key if it is a new kind), then rerun `gen_components.py`, `gen_components_assets.py`, `gen_components_lang.py`. Machine: a row in `comp_table.MACHINES` (+ `Components.MACHINE_IDS` and the `machine(...)` line, the JEI line in `ComponentsJEI`, a `gates.json` pattern if Thermal-gated, a `tag_add.py mineable/pickaxe` entry), its crafting recipe in `gen_components.crafting()`.

## Not checked in game

Item icons and machine models were generated but never seen in game; the machines were not run with a motor (a temporary game test would put a `create:creative_motor` under each).
