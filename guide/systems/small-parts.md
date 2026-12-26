# Small Parts

More ways to get Create's basic parts, on machines and recipes that already exist. Plan: `guide/plans/small-parts-plan.md`.
No new blocks or items in chat 1. Rows are in `tools/tables/recipes_table.py` ("Small Parts chat 1") unless noted.

## Chat 1 routes

| Part | Route | Numbers |
|---|---|---|
| Shaft | Basin compacting: stripped log + iron nugget (never wood alone) | 6, the Saw's cost per shaft |
| Cogwheel / Large | Compacting: 4 shafts + 4 / 8 planks + iron nugget | 10 / 8 |
| Andesite Alloy | Heated mixing: diorite, granite, tuff, cobbled deepslate, basalt or blackstone + iron or zinc nugget | 1 |
| Andesite Alloy | Heated mixing: 8 andesite + 70 mB molten iron or zinc | 8 |
| Electron Tube | Glassworks (heated): glass + 2 polished rose quartz + 90 mB molten iron | 2 |
| Electron Tube | Vacuum Sealer: glass pane + polished rose quartz + iron sheet + copper wire | 2 |
| Rose Quartz | Heated mixing: 2 quartz (or 125 mB molten quartz) + 12 redstone | 3 |
| Rose Quartz | Heated compacting: quartz block + 3 redstone blocks | 5 |
| Belt Connector | Crafting, 3x2 of rubber / leather / hemp cloth | 4 / 3 / 3 |
| Super Glue | Spout: iron sheet + 250 mB hide glue; heated mixing: sheet + iron nugget + 250 mB pine pitch | 1 |
| Propeller, Brass Hand | Stamping Press (Plate Die) and Extruder (`gen_fabrication_recipes.py`) | 1.5x / 2x |
| Whisk | Extruder only (7 ingredients a unit do not fit the Stamping Press's stack of 9) | 2x |
| Iron / Copper / Golden Sheet | Casting Conveyor: Slag Mold + 90 mB molten metal | 1, no gain |
| Brass Sheet | Heated compacting: 90 mB molten copper + 90 mB molten zinc | 2, as Create mixes brass |
| Shaft, Cogwheel, Large Cogwheel, Electron Tube | Bulk Mechanical Crafting | 40 / 10 / 5 / 10, about 1.25x |

There is no iron wire item, so the tube recipes use iron sheets or molten iron (and copper wire in the Vacuum Sealer).

## Limits

- No route makes a part cheaper in metal than the cheapest route before it by more than the 2.5x cap; the molten alloy
  batch is 70 mB (not 60) so a 75% salvage never returns more than went in.
- Propeller, whisk and brass hand crafting costs are in `tools/fabrication/part_costs.py` (`CRAFT`).
