# Industry V: scrapyard, sheet shop (and later boiler shop, balancing, composites)

Plan: `guide/plans/industry-v-plan.md` (4 chats; chat 1 built).

**TL;DR:** chat 1 is all table entries. No custom Java.

## Chat 1: scrapyard and sheet shop

Machines (`tools/tables/machines_table.py`, Steel metal; Compressed and Supercompressed, JEI, Ponder and advancements from the table):

| Machine | Type | Does |
|---|---|---|
| Log Splitter | `log_splitting` | any log (`#minecraft:logs_that_burn`) into 6 Firewood, 25% Bark, 25% Sawdust |
| Scrap Baler | `scrap_baling` | 9 Offcuts (iron, copper, gold, brass, cast iron, titanium) into a Scrap Bale |
| Alligator Shear (rows) | `shearing_stock` | a steel / galvanized / stainless plate into 2 strips |
| Plate Bending Rolls | `plate_bending` | 2 plates into a curved plate |
| Press Brake (rows) | `brake_forming` | 2 strips into Steel Channel, Galvanized Bracket or Stainless Trim |
| Phosphating Bath | `phosphating` | Steel Sheet + 100 mB Phosphoric Acid into a Phosphated Steel Plate (Chemical Mechanism gate) |

- **Scrap bales:** 4 bales heated-compact into 3 ingots (`recipes_table.py`): 36 offcuts = 3 ingots, the same 12:1 as loose offcuts. No metal gain. Strips, curved plates and folded parts never turn back into metal.
- **Items** (`items_table.py`): Firewood (furnace fuel, 250 ticks; `gen_items.py` gained a `"fuel"` option), strips, curved plates, channel, bracket, trim, Phosphated Steel Plate, bales. Tag `item/scrap` = all offcuts (hand-written `tags/item/scrap.json`) + bales.
- **Storage** (`storage_table.py`): Offcut Bin (only `#scrap`), Parts Bin (36, window), Sheet Metal Locker (27, window).
- **Decor** (`gen_decor.py`): Dark Steel Plating set, bars, railing, catwalk; Sheet Metal Duct, Duct Flange, Louvred Vent.
- Ponder scenes for the old Lost-Wax Bench, Bell Casting Pit and Centrifugal Caster are in `ponder_table.py`.
