# Fluid Expansion IV update

<!-- tldr -->
**TL;DR** Four processing lines (cryogenic air, biorefinery, electronics chemistry, glass / ceramics / fibre), 5 chats; chat 1 (Cryogenic Air) is built: 8 fluids, the Air Prepurifier, the Noble Gas Adsorber and four new Cryogenic Air Separation Plant recipes. Plan: `memory/fluid-expansion-4-plan.md`.
- Code: `fluids4/` (holder `FluidExpansion4`, one sub-holder per chat: `fluids4/air/Air`), JEI `compat/jei/fluids4/FluidExpansion4JEI`. Generators `tools/fluids4/`: `fe4_fluids.py` table -> `gen_fe4_core.py` (writes `Fluids4.java`, lang, fluid / bucket tags), `gen_fe4_air.py` (chat 1 assets, recipes, lang, advancements `fluids4/`). Fluid textures come from `tools/fluids/gen_fluid_textures.py` (imports the FE4 table).
- Never hand-edit: `Fluids4.java`, the generators' files, advancements `fluids4/`.
- Bites hardest: no metal output; Thermal gate on Steel gas machines (Prepurifier has a Thermal Mechanism, Adsorber a Chemical Mechanism); machine-made fluids with no recipe go into `OWN_NATURAL_FLUIDS` in `tools/check_progression.py` (`dry_air`); never re-register a fluid id.
- **Start with**: "Chat 1 as built (Cryogenic Air)".
<!-- /tldr -->

## Chat 1 as built (Cryogenic Air, branch `fluids4-1`)
The plan said "build a Cryogenic Air Separation Plant"; one already existed (Grand Multiblock `air_separation_plant`, Titanium tier, recipes `cryo_air_separation` and `cryo_argon_trace` in `tools/multiblocks/gen_multiblocks.py`), and so did an Air Intake (Compressed Air). So chat 1 extends them instead of duplicating:
- **Fluids** (`fe4_fluids.py`): Dry Air, Crude Argon, Neon-Helium Mix, Krypton-Xenon Mix (gases), Liquid Argon / Neon / Krypton / Xenon (CRYO, in `#cryogenic`, no placeable block). Neon, Krypton, Xenon are FE2 fluids (`Fluids2`), Helium and Argon the F0 ones.
- **Air Prepurifier** (`air_prepurifier`) and **Noble Gas Adsorber** (`noble_gas_adsorber`): one block entity class `GasBedBlockEntity` (SmartBlockEntity, no rotation, `Kind` enum holds the splits), one block class `GasBedBlock`. Every 20 ticks: feed tank (4000 mB, fill-only) -> two product tanks (4000 mB, drain-only; each holds one gas, a mismatch is status BLOCKED). Prepurifier: Compressed Air 100 -> Dry Air 85 + Carbon Dioxide 5. Adsorber: Neon-Helium Mix 50 -> Neon 30 + Helium 20, Krypton-Xenon Mix 50 -> Krypton 32 + Xenon 18. Handler tanks: 0 feed, 1-2 products. Recipes (`recipe/crafting/fluids4/air/`): Prepurifier = 4 gated Steel plates + iron bars + 2 fluid pipes + tank + Thermal Mechanism; Adsorber = Prepurifier + Chemical Mechanism + plates + pipes + tank.
- **Plant recipes** (`recipe/grand_multiblock/air_separation_plant/fe4_*.json`, max 2 fluid outputs per recipe): `fractionation` Liquid Air 1000 -> Nitrogen 760 + Oxygen 210 (gases), `crude_argon_draw` 2000 -> Crude Argon 200 + Nitrogen 1400, `argon_polish` Crude Argon 500 -> Argon 450 + Nitrogen 40, `noble_gas_bleed` 4000 -> Neon-Helium Mix 120 + Krypton-Xenon Mix 80 (400 ticks).
- **Chilling** (`recipe/chilling/fluids4/`): Dry Air 1000 -> Liquid Air 250 (Frozen; plain Compressed Air gives 100), and Argon / Neon / Krypton / Xenon (cryogenic cold) -> the liquid twin.
- Display Source on both machines (`Earth.MACHINE_DISPLAY`), JEI info pages (`info.fluids4.*`), 4 advancements (`fluids4/`).
- **Not built (cut or moved):** Cold Plate boost on the Prepurifier (no kinetics, so none), Compressed twins (chat 5), Noble Gas Discharge Lamps (stretch; Neon Tubes already exist in FE2), Ponder (chat 5). Visuals, the machines in a real world and the new Plant recipes in game are unchecked.
