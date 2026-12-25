# Fluid Expansion V

<!-- tldr -->
**TL;DR** Plan `guide/plans/fluid-expansion-5-plan.md`. Chat 1 (Clean water) built: four table machines, flocculant, two pipe devices, water dial and tank alarms, Drinking Fountain and Water Cooler, crystal decor. Water reuses FE III's `hard_water`, `soft_water`, `potable_water`; no new drinking or softened fluid.
<!-- /tldr -->

## Chat 1: Clean water
- **Machines** (`machines_table.py`): Membrane Press (`membrane_pressing`: 2-3 Membranes per bushing), Ion Exchange Column (`ion_exchange`: softens hard water, desalts brackish water; resin comes out as Spent Resin and is regenerated with salt), Salt Crystallizer (`salt_crystallizing`, heated: salt plus Halite, Rose Salt and Epsom Salt crystals; named so because `crystallizing` is Deep Freeze's), Flocculator (`flocculating`: silt water, greywater, sewage, brackish water with Flocculant).
- **Items / fluid**: Alum (clay + sulfur + water, heated) mixes into Flocculant. Ion Exchange Resin from PVC resin + sulfur.
- **Pipe devices**: Chlorinator (Soft Water -> Potable Water, stops on signal), UV Steriliser (2 mB Rain Water -> 1 mB Potable, runs on signal).
- **Redstone**: Water Level Dial (wall, alarm at 3 or less), Low Tank Alarm (0-3), Full Tank Alarm (13+).
- **Custom** (`water/`): `Water5`, `FountainBlock`, `FountainBlockEntity` (`SmartDevice`, 2000 mB, 250 mB a sip; Potable = Regeneration 6 s, Soft = Absorption 30 s, Chilled = Fire Resistance 20 s, Mineral = Speed + Haste 30 s, plain water puts out fire; a Cooler beside a Cold Plate at Chilled or colder doubles). Assets: `tools/fluids5/gen_fountains.py`.
- **Decor**: Halite / Rose Salt / Epsom Salt block sets and two salt lamps (`gen_decor.py`).
- No metal comes out of any water recipe.

## Not done / not seen
- Running machines, Ponder scenes, JEI pages and the drink effects have not been seen in game.
- Compressed twins for the Fountain and Cooler are not made.
