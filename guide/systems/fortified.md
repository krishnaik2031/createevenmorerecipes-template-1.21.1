# Fortified Steel

The main-line metal between Steel (grade 3-4) and Titanium (grade 6), grade 5 of the Supercompressed ladder. Plan: Supercompressed chat 5 (memory `supercompressed-plan`), three sequential chats: **5a** (metal + route, built, v1.0.69), 5b (parts, decor, Bearing Kit + Gearset, Ponder), 5c (the 8 Cast Iron Supercompressed machines).

## Metal and route
- `UtilityMetal.FORTIFIED_STEEL` (colour `0xFF3E7A7A`, teal nitrided steel, hardness 6.5, resistance 8): the full utility part set (ingot, nugget, sheet, rod, gear, bolts, spring, wire, bushing, offcuts, sheet block, bolt keg, rod bundle, gear/spring crates, wire spool), their `c:` and `gated/<form>/fortified_steel` tags and part recipes come from `tools/alloys/gen_alloy_{assets,recipes,polish}.py` (ramp, METALS list, info text). `check_gated_tags.py` knows `fortified_steel`: recipe inputs and Java checks use the `gated/` tags.
- **One route, 1:1:** `recipe/tempering/fortified_steel_ingot.json` (written by `gen_alloy_recipes.py`): 1 Steel Ingot (`gated/ingots/steel`) + 1 Salt + 250 mB Ammonia in a Tempering Bath (also the Compressed one), 140 ticks, gives 1 Fortified Steel Ingot. Gas nitriding. Steel is already Thermal-gated, so the recipe inherits the gate. Nothing turns Fortified Steel back into Steel or any lower step, and `gated/ingots/steel` must never list it (the no-infinite-metal rule).
- **Molten Fortified Steel** (`fortified/Fortified.MOLTEN_FORTIFIED_STEEL`, `OreProcessing.molten`, tint `0xFF5E9C98`): ingot remelt in a superheated Mixer (90 mB, `recipe/mixing/fortified/`), casts in the Slag Molds (ingot 90, nugget 10, sheet 90, sheet block 810 mB; `recipe/compacting/fortified/`). Written by `tools/fortified/gen_fortified.py`, which also writes `advancement/fortified/` (root, sheet block), the fluid name and the JEI info page lang (`info.fortified.fortified_steel`; `compat/jei/FortifiedJEI`).
- Titanium is not gated behind it: the branch is optional.

## Not built yet (5b / 5c)
Fortified-only parts, decor (casing, plating, catwalk), Bearing Kit / Gearset, Ponder; the Cast Iron Supercompressed machines (generator `LINE["cast_iron"] = "fortified_steel"` in `tools/supercompressed/`, empty `CAST_IRON` in `tools/check_supercompressed.py`). Visuals never checked in a client.
