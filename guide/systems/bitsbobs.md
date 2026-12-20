# Bits & Bobs update (v1.0.80, chat 1 of 4)

<!-- tldr -->
**TL;DR** Small parts (washers, screws, studs, staples, ...) in eight metals that ONLY new machines make. Chat 1 built the foundation (13 forms x 8 metals = 104 items, tags, cost reference, generators) and four machines: Washer Punch, Cold Header, Thread Roller, Wire Former. The forms are MACHINE-ONLY: no crafting-table, Trip Hammer, Stamping Press, Extruder, Hobber, Die Caster, Sand Caster or Coil Winder route, and nothing consumes them yet.
- **Code**: package `bitsbobs/` (holder `BitsBobs`, one shared `BitsMachineBlock` / `BitsMachineBlockEntity` / `BitsRecipe` for all four machines, `BitsPartItem`; client `bitsbobs/client/BitsBobsClient`; JEI `compat/jei/BitsMachineCategory` + `BitsBobsJEI`). Hooked with ONE line per method into `fabrication/Fabrication`, `FabricationClient`, `FabricationJEI` (so no shared mod file changed).
- **Generated, never hand-edit**: `recipe/{punching,cold_heading,thread_rolling,wire_forming}/`, tags `c:<form>/<metal>`, `c:<form>`, `gated/<form>/<metal>`, `bits_bobs_parts` (`tools/smallparts/gen_smallparts.py`); the 104 part icons + item models (`gen_smallparts_textures.py`); machine models / blockstates / loot (`gen_smallparts_assets.py`); every Bits & Bobs lang key (`gen_smallparts_lang.py`). One table drives all: `tools/smallparts/forms.py`.
- **Rules that bite**: no infinite metal (the generator FAILS if any recipe of another type takes a part or its tags: `ALLOWED_CONSUMERS`), 2.5x cap (targets: Punch 1.5, Header 1.75, Roller and Former 2.0), Thermal gate (Thread Roller, Wire Former), Frontier (Washer Punch: Andesite Mechanism, no Bronze/Steel/Thermal), gated tags for the six gated metals.
- **Gotchas**: `part_costs.REFERENCE` (filled from `forms.py`) is only the baseline of these parts; their recipes are NOT in `ROUTE_DIRS` / `yields.json` yet; Stainless and Carbon Steel are not metals of `part_costs` (the generator prices its own recipes); the plan's parallel Logistics II chats touch lang, tags and `mod_version`: lang is one block via `lang_add.py`, do not bump `mod_version` until merge.
- **Start with**: "Design", "Machines", "Adding a metal or form".
<!-- /tldr -->

## Design

- **Forms (13)**: Washer, Lock Washer, Shim, Circlip (Washer Punch); Screw, Hex Nut, Blind Rivet, Ferrule (Cold Header); Stud, Threaded Rod (Thread Roller); Staple, Cotter Pin, Hook and Eye (Wire Former). **Metals (8)**: Iron, Brass, Bronze, Cast Iron, Steel, Stainless Steel, Titanium, Carbon Steel. Item id `<metal>_<form>` (`steel_lock_washer`), tag `c:<plural>/<metal>` (`c:lock_washers/steel`), gated tag for Bronze, Cast Iron, Steel, Stainless, Titanium, Carbon Steel; every part is in `createevenmorerecipes:bits_bobs_parts`, which is nested in `hardware_parts` (so the Hardware Satchel takes them).
- **Yield ladder**: a form's `baseline` (reference nuggets one piece would cost by hand, `forms.py`) x pieces per run / 9 nuggets of stock <= the machine's target. Pieces per run = `floor(target x 9 / baseline)`, e.g. Washer 27, Lock Washer 18, Screw 21, Stud 18, Threaded Rod 9, Staple 36. Washer Punch eats one sheet, the others one ingot; `processing_time` 40 / 60 / 80 / 60 ticks at 16 RPM.
- **Reference costs**: `part_costs.REFERENCE` maps every part id to its baseline vector (stand-in for a hand route; used by `baseline` / `raw_cost` only when there is no crafting or hammering recipe).

## Machines

Workshop base (`WorkshopMachineBlockEntity`), shaft from below, one `BitsMachineBlockEntity` class for all four, each with its own block entity type and recipe type (`WorkshopRecipeType`). 2 input slots, 6 output slots, a **filter** on top (picks the product by the recipe's first result; none = first by recipe id). Stress per RPM: Washer Punch 4, Cold Header 8, Thread Roller 8, Wire Former 6 (`BitsBobs.stressOf`).

| Machine | Recipe type | Crafting (`recipe/crafting/bitsbobs/`) | Tier |
|---|---|---|---|
| Washer Punch | `punching` | Iron Plates, Andesite Mechanism, Iron Gears, Andesite Casing, Piston | Frontier |
| Cold Header | `cold_heading` | Brass Plates, Precision Mechanism, Brass Gears, Brass Casing, Mechanical Press | Brass |
| Thread Roller | `thread_rolling` | gated Bronze gears / plates / rods, Thermal Mechanism, Copper Casing | Bronze (Thermal gate) |
| Wire Former | `wire_forming` | gated Bronze plates / bushings, Thermal Mechanism, Copper Casing | Bronze (Thermal gate) |

Assets: no new block textures (Create casings + this mod's sheet blocks); each model has a spinning rotor partial (`models/block/bitsbobs/<id>/rotor.json`, `SpinningPartRenderer`). Display Links bind to the Fabrication machine source (the filter line shows the filter). Advancements `fabrication/<machine id>` (place it), children of `fabrication/root`; every machine is in `fabrication_items`, the Washer Punch also in `frontier_items`. JEI: one category per machine (`BitsMachineCategory`, ids `punching`, ...) and an info page `createevenmorerecipes.info.bitsbobs.<machine id>`.

## Adding a metal or form

Metal: a row in `forms.METALS` (+ `BitsBobs.METAL_IDS`, `check_gated_tags.py` METALS if gated), then rerun `gen_smallparts.py`, `gen_smallparts_textures.py`, `gen_smallparts_lang.py`. Form: a row in `forms.FORMS` (+ `BitsBobs.FORMS`, the machine's table, `check_gated_tags.py` FORMS), same reruns. Run order after a merge with other work: `gen_hardware_recipes.py` (chains Fabrication, salvage, Fabrication), then the four `gen_smallparts*.py`, then `gen_guide_toc.py`; expect `git status` clean.

## Testing

A temporary game test (deleted) put a `create:creative_motor` (facing UP) under each machine, inserted one stock item into slot 0 of the item handler and polled the handler: Washer Punch + iron sheet -> 18 Iron Circlips (unfiltered, the first recipe by id), Thread Roller + stainless ingot -> 18 Stainless Steel Studs, Wire Former + titanium ingot -> 36 Titanium Cotter Pins. The permanent smoke tests cover registration, loot, tabs and recipe usability of all 104 parts.

## Not checked in game

Rendering of the four machines and the 104 icons has never been looked at in a client; the rotors spin about the shaft axis (Y).
