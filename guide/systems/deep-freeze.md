# Deep Freeze

**TL;DR** More cryo machines, items and blocks around the cold system (Cold Plate, `ColdLevel` NONE/CHILLED/FROZEN/CRYOGENIC/ABSOLUTE, Cryo Works, Cryo Forge; see `cryosteel.md`), gated by three new mechanisms: **Chilled < Frozen < Ice**, with the Cryo Mechanism (Absolute, Cryosteel) staying on top. Package `deepfreeze/` (holder `DeepFreeze`, client `deepfreeze/client/` later), JEI `compat/jei/DeepFreezeJEI`, generator `tools/deepfreeze/gen_deepfreeze.py` (new Cryo Works machines are rows in `tools/industry4/gen_industry4.py`, group CRYO), advancements `advancement/deepfreeze/` (children of `cryosteel/root`). Planned in 7 chats; this file lists what is built.

## Chat 1: the cold gate (built)
- Items `chilled_mechanism`, `frozen_mechanism`, `ice_mechanism` (+ `incomplete_*` `SequencedAssemblyItem`s), registered by loading `DeepFreeze`, in the creative tab (`DeepFreeze.tabItems`). Textures `textures/item/deepfreeze/`: the Thermal Mechanism recoloured (grey metal only, brass/copper accents stay) with three ramps, teal / blue / glacial white; the Cryo Mechanism keeps the Cryosteel ice ramp.
- Recipes (`recipe/sequenced_assembly/deepfreeze/`, 1 loop, from `gen_deepfreeze.py`), each on the one before, so every cold item inherits the Thermal gate:
  - **Chilled** on a Thermal Mechanism: deploy Packed Ice (first step, no other Thermal-based route opens with it), fill 100 mB Coolant, deploy a Steel Bolt (`gated/bolts/steel`), press.
  - **Frozen** on a Chilled Mechanism: fill 100 mB Chilled Brine, deploy Frost Quartz, deploy Rime Dust, press.
  - **Ice** on a Frozen Mechanism: fill 100 mB Liquid Nitrogen, deploy Blue Ice, Rime Dust and a Hardened Steel Plate (`gated/plates/hardened_steel`), press.
  - The Cryo Mechanism's recipe is unchanged (on a Thermal Mechanism). None of the four has a Mechanism Fabricator or crafting recipe.
- Mechanism use per level (default, each chat adjusts): **Chilled** = CHILLED-level items (Ice Chest, Frost Sensor, Cold Manifold, Flash Freezer, Cryo Grenade); **Frozen** = FROZEN-level (Crystallizer, Deposition Chamber, Frozen Foods machines, Frost Armor, Cryosteel Saber, Compressed Cold Plate); **Ice** = Cryogenic-level and top (Cryo Launcher, Superconducting Magnet, Cryo-Treated Die / End Mill, Foundry and Hall controllers, Boil-Off Turbine, Magnetic Collector); the Cryo Mechanism is still required where a recipe already needs Absolute / Cryosteel.
- Advancements `deepfreeze/chilled_mechanism` (child of `cryosteel/root`) -> `frozen_mechanism` -> `ice_mechanism` (goal). JEI info pages `info.deepfreeze.{chilled,frozen,ice}_mechanism` (numbers copied from the recipes above: change both together).

## The cold gate checks
- `tools/gates.json` `cold`: `ladder` (id + base item per rung), `top` (the Cryo Mechanism and its base), `gated_item_patterns` (regex -> lowest rung a recipe for that item must hold; **each Deep Freeze chat appends its items here**, empty after chat 1).
- `check_gates.py`: **gate-cold-ladder** (error) a cold mechanism not made by exactly one `create:sequenced_assembly` on its base item (also catches crafting / Fabricator recipes); **gate-cold** (warning) a recipe for a pattern-listed item with no mechanism of at least its rung and no cold-gated input.
- `check_progression.py`: a `cold_mechanism` rank family (Chilled 1 < Frozen 2 < Ice 3 < Cryo 4: nothing steps down) and gate-bypass step 5 (blocking Thermal / Chilled / Frozen Mechanism must leave everything above unreachable).
- `check_assembly_routes.py` keeps the first steps unique (Chilled = Packed Ice, Frozen and Ice are on their own bases).
