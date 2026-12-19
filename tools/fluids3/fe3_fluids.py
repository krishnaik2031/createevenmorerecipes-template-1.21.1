"""Fluid Expansion III fluid table: the single source for fluids3/Fluids3.java (generated), lang, tags and textures.

Row = (id, Kind, tint RRGGBB, flags, temperature K or 0, light or -1, title, made by, used by). Flags as in ExpansionFluids.def
(P placeable, F flammable, C1/C2 corrosive, T toxic, H hot, Vn viscosity divisor). Edit here, then run tools/fluids3/gen_fe3_core.py.
Chat 1 (Earth Fluids) rows; later chats append their own rows (never reorder, never re-register an id).
Source of the numbers: guide/systems/fluid-expansion-3.md.
"""

FLUIDS = [
    # --- Water family ---
    ('rain_water', 'WATERY', '9CC4E4', '', 0, -1, 'Rain Water', 'Rain Catcher (only while it rains)', 'Water Treatment Tower (potable), any water recipe via pipes'),
    ('atmospheric_water', 'WATERY', 'B8E0F0', '', 0, -1, 'Atmospheric Water', 'Atmospheric Water Generator', 'Water Treatment Tower (potable)'),
    ('artesian_water', 'WATERY', 'A4D4F0', '', 0, -1, 'Artesian Water', 'Aquifer Well (fresh aquifer)', 'Water Treatment Tower (potable)'),
    ('hard_water', 'WATERY', 'C4CCC8', '', 0, -1, 'Hard Water', 'Aquifer Well (limestone aquifer)', 'Water Treatment Tower (softening)'),
    ('soft_water', 'WATERY', '98C8F0', '', 0, -1, 'Soft Water', 'Water Treatment Tower (softening hard water)', 'Water Treatment Tower (Boiler Feedwater, Chilled Water)'),
    ('boiler_feedwater', 'WATERY', 'B0DCF4', '', 0, -1, 'Boiler Feedwater', 'Water Treatment Tower (soft water, heated and polished)', 'steam power and Heat Pump (planned, chats 3)'),
    ('potable_water', 'WATERY', '88C8F8', '', 0, -1, 'Potable Water', 'Water Treatment Tower (filtered rain, atmospheric or artesian water)', 'drinking and brewing water'),
    ('warm_water', 'WATERY', '78B8E8', '', 305, -1, 'Warm Water', 'Aquifer Well (warm aquifer)', 'Spa Bath'),
    ('chilled_water', 'WATERY', '68C0F0', '', 278, -1, 'Chilled Water', 'Water Treatment Tower (soft water + Ice)', 'Heat Pump (planned, chat 3)'),
    ('condensate', 'WATERY', 'D8EEFA', '', 340, -1, 'Condensate', 'Water Treatment Tower (condensed Geothermal Steam)', 'Water Treatment Tower (Distilled Water)'),
    # --- Brines and mineral waters ---
    ('deep_brine', 'WATERY', '8EA898', 'C1', 0, -1, 'Deep Brine', 'Aquifer Well (brine aquifer)', 'Water Treatment Tower (Salt)'),
    ('spent_brine', 'WATERY', '7A8C88', 'C1', 0, -1, 'Spent Brine', 'Water Treatment Tower (flashed Geothermal Brine)', 'Water Treatment Tower (Salt, Distilled Water)'),
    ('mineral_concentrate', 'OILY', '9C9078', 'V2,C1', 0, -1, 'Mineral Concentrate', 'Water Treatment Tower (deep brine reject stream)', 'Water Treatment Tower (Salt, Sand)'),
    ('scale_slurry', 'OILY', 'D4D0C0', 'V2', 0, -1, 'Scale Slurry', 'Water Treatment Tower (hard water softening)', 'Water Treatment Tower (Calcite)'),
    ('sulfur_water', 'WATERY', 'D8D470', 'C1,T', 0, -1, 'Sulfur Water', 'Aquifer Well (sulfur aquifer)', 'Water Treatment Tower (Sulfur)'),
    ('carbonic_water', 'WATERY', 'C0E8E0', '', 0, -1, 'Carbonic Water', 'Aquifer Well (carbonic aquifer)', 'Water Treatment Tower (Carbon Dioxide, Soft Water)'),
    ('silica_sol', 'WATERY', 'E8E4DC', '', 0, -1, 'Silica Sol', 'Water Treatment Tower (flashed Geothermal Brine)', 'Water Treatment Tower (Glass)'),
    # --- Geothermal ---
    ('geothermal_brine', 'WATERY', 'A87050', 'C1', 450, -1, 'Geothermal Brine', 'Geothermal Well (liquid field)', 'Heat Exchanger (Heated, no other fuel), Water Treatment Tower'),
    ('geothermal_steam', 'GAS', 'E4ECF0', '', 400, -1, 'Geothermal Steam', 'Geothermal Well (dry steam field)', 'Water Treatment Tower (Condensate)'),
    ('fumarole_gas', 'GAS', 'C8C890', 'C1,T', 0, -1, 'Fumarole Gas', 'Geothermal Well (sour steam field)', 'Water Treatment Tower (Hydrogen Sulfide, Carbon Dioxide)'),
    ('hot_spring_water', 'WATERY', '6CC8D8', 'P', 330, -1, 'Hot Spring Water', 'Hot Spring (world feature)', 'Spa Bath, bucket'),
    ('thermal_mud', 'OILY', '7C6850', 'P,V4', 320, -1, 'Thermal Mud', 'Hot Spring (mud pot)', 'Spa Bath (mud pack)'),
]
