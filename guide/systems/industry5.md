# Industry V: scrapyard, sheet shop (and later boiler shop, balancing, composites)

Plan: `guide/plans/industry-v-plan.md` (4 chats; chats 1-3 built).

**TL;DR:** chat 1 is all table entries; chat 2 adds custom Java only for the line shaft, drop pulleys and beacons; chat 3 only for the turbine rotors.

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

## Chat 2: boiler shop and steelwork

Mostly table entries. Hand-written: `industry5/` (Line Shaft, Drop Pulley, Warning Beacons) and `tools/industry5/gen_industry5.py` (their assets, recipes, lang, advancement and the riveted decor textures; run it before `gen_decor.py`).

| Feature | Where | Notes |
|---|---|---|
| Riveting Press | `machines_table.py`, type `press_riveting` | rod into 4 Steel Rivets, curved plates into a Boiler Shell, 2 plates into a Dished End, all into a Boiler Drum |
| Riveting Hammer | `gear_table.py` | turns steel / armour / weathering plating into riveted forms in place. The plan's "Rivet Gun" already existed (hardware glue gun), so this is a new tool |
| Boiler Shop | `multiblocks_table.py` (5x4x5, Steel) | bulk rivets, shells, ends, drums; 7 Steel Fluid Tanks from 7 Cast Iron tanks, a drum and one Thermal Mechanism |
| Decor | `gen_decor.py` | Riveted Steel Plate set, Riveted Steel Column, Riveted Box Beam, Work Light, Wall Work Light |
| Welder and Rigger armour | `armor_sets_table.py` | Welder: fire 60%, no blindness or darkness. Rigger: fall 80%, jump boost, knockback resistance |
| Line Shaft | `industry5/LineShaftBlock` | a shaft in a hanger bearing, plain `KineticBlockEntity` |
| Drop Pulley | `industry5/DropPulleyBlockEntity` | two in one column, 2 to 6 apart, same axis, only replaceable blocks between: linked at ratio 1 through `addPropagationLocations`. Each looks along its own column once a second (no area scan, Sable-safe). The upper one draws the belt |
| Warning Beacons | `industry5/WarningBeaconBlock` | amber and red; flash on scheduled ticks while powered |

Ponder: the press from the table, the pulleys in `scenes_table.py` (`line_shaft_drop`).

## Chat 3: balancing and precision

| Feature | Where | Notes |
|---|---|---|
| Balancing Machine, Wheel Press, Surface Grinder, Calibration Bench | `machines_table.py` (Steel) | `balancing` (min 64 RPM), `wheel_pressing` (heated), `surface_grinding` (water; wheel comes back 90%), `calibrating` (gauge block comes back 95%) |
| Rotors (Steel +25% / 2 h, Titanium +40% / 4 h, Carbon Steel +60% / 6 h) | `industry5/RotorItem`, `Rotors`; unbalanced ones in `items_table.py` | durability = seconds of running |
| Turbine hook | `industry5/RotorHost` + `RotorSlot` | Gas, Steam, Compound, Hydro, Binary-Cycle, Boil-Off (every tier). `TankGeneratorBlockEntity.takesRotor()` is false for Redox and Salinity |
| Vibration Monitor | `sensors_table.py`, reading `VIBRATION` | 0 no rotor, 1-14 wear, 15 worn out |
| Balanced kits | `upgrades_table.py` | precision bearing (stress 0.45), balanced flywheel, balanced spindle (speed 2), calibrated gearset (speed 2.6) |

- **Wear loop:** a worn out rotor becomes the unbalanced rotor of its metal, still in the turbine and giving nothing; rebalancing costs only Balance Weights. No metal gain: rotors never turn back into plates.
- Click a balanced rotor on a turbine to fit (the old one is returned), sneak with an empty hand to remove; it drops when the turbine breaks. `SteamTurbineBlock` is not a `KineticBlock`, so it calls `IBE.onRemove` itself.
- A turbine saves its rotor under `Rotor`; goggles show the life left.
- Ponder: machines from the table, `fitting_a_rotor` in `scenes_table.py` (the monitor has `"ponder": False`).
