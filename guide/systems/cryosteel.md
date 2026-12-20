# Cryosteel

**TL;DR** Cryosteel is the metal above Blazesteel (grade 9, Blazesteel is 8), the cold mirror of Blazesteel. Package `cryosteel/` (holder `Cryosteel`), JEI `compat/jei/CryosteelJEI`, generator `tools/cryosteel/gen_cryosteel.py`, advancements `advancement/cryosteel/` (root `cryosteel/root`). Part set: `UtilityMetal.CRYOSTEEL`. Gate: only the **Cryo Forge** (a Grand Multiblock at **Absolute** cold) may consume a Cryosteel Blend. Plan: memory `cryosteel-plan` (5 chats); built: chat 1 (foundation + gate).

## Metal and part set
- `UtilityMetal.CRYOSTEEL` (colour `0xFFA8DCF0`, hardness 8, resistance 12, `MapColor.ICE`): ingot, nugget, sheet, rod, gear, bolts, spring, wire, bushing, offcuts, sheet block, bolt keg, rod bundle, gear/spring crates, wire spool, their `c:` and `gated/<form>/cryosteel` tags, part recipes (pressing, Trip Hammer, packing) and the info text all come from `tools/alloys/gen_alloy_{assets,recipes,polish}.py` (ice ramp in the METALS list). `check_gated_tags.py` knows `cryosteel`: recipe inputs use the `gated/` tags.
- **Molten Cryosteel** (`Cryosteel.MOLTEN_CRYOSTEEL`, `OreProcessing.molten`, tint `0xFF9ED2EC`): ingot remelt in a superheated Mixer (90 mB, `recipe/mixing/cryosteel/cryosteel_remelt.json`), casts in the Slag Molds (ingot 90, nugget 10, sheet 90, sheet block 810 mB; `recipe/compacting/cryosteel/`). Melting the ingot is allowed: the gate is on the Blend.
- Tier: Blazesteel < Cryosteel. Nothing turns Cryosteel back into Blazesteel, and Cryosteel never enters the ore line or sifting.

## Absolute cold
- `ColdLevel.ABSOLUTE` is appended after CRYOGENIC (ordinals unchanged; NBT, network and the Cold Plate blockstate use name/ordinal). **Liquid Helium** in a Cold Plate now gives ABSOLUTE (it gave CRYOGENIC before; ABSOLUTE satisfies every lower level, so old helium setups keep working); it still boils off into Helium gas 1:4. Liquid Nitrogen stays CRYOGENIC.
- `cold_plate` blockstate `cold=absolute` (texture/model from `tools/fluids/gen_f1_blocks.py`, violet-white vents, heavy frost). Lang `createevenmorerecipes.cold.absolute` (from `gen_cryosteel.py`), `fluids3.water.awg.cold.absolute` (Atmospheric Water Generator, 3x like Cryogenic, `gen_fe3_water.py`).
- Equality tests were changed to `satisfies(CRYOGENIC)`: the Cold Plate particles, `FanBoosters` (a Cryogenic-or-colder plate boosts Bulk Freezing); `AtmosphericWaterGeneratorBlockEntity.coldBoost` maps ABSOLUTE to 3x.
- Recipes may ask `"cold": "absolute"` (chilling, distilling: the codecs are `StringRepresentable.fromEnum`).

## Cryo Core line (`recipe/<type>/cryosteel/`, all from `gen_cryosteel.py`)
1. Crushing Wheels: Blue Ice -> 2 Rime Dust + 50% a third.
2. Cryo Chiller, `cold: absolute` (a Liquid Helium Cold Plate beside it): Frost Quartz (the quartz type) + 100 mB Liquid Nitrogen -> Supercooled Frost Quartz (200 ticks). The Chiller holds one item per recipe, so the Rime Dust goes into the next steps.
3. Sequenced Assembly on a Blazesteel Sheet (`gated/plates/blazesteel`), 3 loops of deploy Supercooled Frost Quartz / deploy Rime Dust / fill 250 mB Liquid Helium / press -> Cryo Core (6% Rime Dust, 4% Blazesteel Sheet back).
4. Mixer, no heat: 4 Blazesteel Ingots (`gated/ingots/blazesteel`) + 2 Rime Dust + 2 Frost Quartz + 1 Cryo Core + 500 mB Liquid Nitrogen -> **Cryosteel Blend**.
5. **Cryo Mechanism** (the Cryosteel gate item for chats 2-5): Sequenced Assembly on a Thermal Mechanism, deploy Cryosteel Sheet, Cryosteel Bolts, Rime Dust, fill 100 mB Liquid Helium, press (1 loop). (The Chemical Mechanism is made the same way, on a Thermal Mechanism; neither has a Mechanism Fabricator recipe.)
- Textures `textures/item/cryosteel/` are recoloured from the Blazesteel / Thermal Mechanism items (ice ramp; helium ramp for the Supercooled Frost Quartz and the Cryo Core; the mechanism keeps its non-grey accents).

## Cryo Forge (Grand Multiblock)
- `MultiblockDef.CRYO_FORGE` (appended last): Blazesteel tier, 5x4x5, wall `cryo_forge_casing` (2 Blazesteel plates + 2 Blue Ice -> 4), kinetic (stress 96), base time 240, no heat. Controller recipe from the generic `gen_multiblocks.py` loop (wall, Blazesteel Sheet Block, Thermal Mechanism). `WALL_IDS` has 30, 34 structures; it joins the `multiblocks/blazesteel` advancement.
- **Cold:** `MultiblockDef.coldRequirement()` (ABSOLUTE for the forge, NONE for the rest). The controller caches `readCold()` on lazy tick: the best `ColdLevel.around` of the controller and of every Heat Input Hatch (no area scan). Without it the state is `NEEDS_COLD` (appended to `State`; NBT `NeedsCold`, `Cold`), goggles line "Cold: ...". The controller and the hatches (Heat Input role only) implement `ColdDemander`: `coldDemand()` is ABSOLUTE only while formed, not paused or stalled and with a recipe, so the plate drains helium only while the forge works.
- Recipes (`recipe/grand_multiblock/cryo_forge/`, from `gen_multiblocks.py`): 4 Blends + 1000 mB Liquid Nitrogen -> 16 Cryosteel Ingots (240) or 16 Sheets (320), both boiling off 2000 mB Nitrogen; 3240 mB Molten Cryosteel + 500 mB Liquid Nitrogen -> 4 Sheet Blocks (200), 1000 mB Nitrogen. One Blend holds 4 Blazesteel Ingots and gives 4 Cryosteel: strictly 1:1.

## Checks
- `tools/gates.json` `cryosteel` + `check_gates.py` **gate-cryosteel**: a Cryosteel Blend consumed by anything but a `grand_multiblock` recipe with `machine: cryo_forge` (smelting, blasting, melting, freezing, chilling, any other structure) is an error.
- `check_progression.py`: a `cryosteel` rank family (Blend 8, molten/ingot/nugget/sheet 9) catches a recipe turning Cryosteel back into a Blend; gate bypass 1b: with the Cryo Forge recipes removed, Cryosteel Ingot / Sheet / Sheet Block / Molten Cryosteel must be unreachable.

## JEI, advancements, lang
- JEI info (`CryosteelJEI`, text from `gen_cryosteel.py`): `info.cryosteel.{cryosteel,cryo_core,blend,cryo_mechanism,cryo_forge,absolute_cold}` (the last one on the Cold Plate). The numbers are copied from the recipes above: update both together. The Grand Multiblock page `info.gm.cryo_forge` is the summary in `gen_multiblocks.py`.
- Advancements `advancement/cryosteel/`: root (Rime Dust) -> supercooled -> cryo_core -> blend -> cryo_forge -> cryosteel (goal) -> cryo_mechanism (challenge).
- Hand-copied text that changed with Liquid Helium -> ABSOLUTE: Cold Plate tooltip (`gen_fe3_power.py`), `info.fluids.helium` (`gen_oilworks_core.py`), `info.fluids.liquid_helium` (`fe2_fluids.py`; both are `setdefault` generators, so the keys were also set with `lang_add.py`), Ponder `fluids2/noble_neon` text.

## Not done / not verified
- Not checked in a client: textures, the forge forming with a real helium plate, the plate draining only while it works, goggles.
- No Ponder yet (chat 5). Chats 2-5 add the Cryosteel tiers on every ladder, the Cryo Works machines, upgrades and decor.
