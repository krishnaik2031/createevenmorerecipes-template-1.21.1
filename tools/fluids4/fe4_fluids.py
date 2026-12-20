"""Fluid Expansion IV fluid table: the single source for fluids4/Fluids4.java (generated), lang, tags and textures.

Row = (id, Kind, tint RRGGBB, flags, temperature K or 0, light or -1, title, made by, used by). Flags as in tools/fluids3/fe3_fluids.py.
Edit here, then run tools/fluids4/gen_fe4_core.py. Later chats append their own rows (never reorder, never re-register an id).
Source of the numbers: guide/systems/fluid-expansion-4.md.
"""

FLUIDS = [
    # --- Chat 1: Cryogenic Air ---
    ('dry_air', 'GAS', 'D8EAF4', '', 0, -1, 'Dry Air', 'Air Prepurifier (Compressed Air)', 'Chilling (Liquid Air)'),
    ('crude_argon', 'GAS', 'C0C8E8', '', 0, -1, 'Crude Argon', 'Cryogenic Air Separation Plant (Liquid Air)', 'Cryogenic Air Separation Plant (Argon)'),
    ('neon_helium_mix', 'GAS', 'F0A090', '', 0, -1, 'Neon-Helium Mix', 'Cryogenic Air Separation Plant (Liquid Air, noble gas bleed)', 'Noble Gas Adsorber (Neon, Helium)'),
    ('krypton_xenon_mix', 'GAS', 'B898E0', '', 0, -1, 'Krypton-Xenon Mix', 'Cryogenic Air Separation Plant (Liquid Air, noble gas bleed)', 'Noble Gas Adsorber (Krypton, Xenon)'),
    ('liquid_argon', 'CRYO', 'B8C8F8', '', 87, -1, 'Liquid Argon', 'Chilling (Argon, cold: cryogenic)', 'Cold Plate (Cryogenic coolant)'),
    ('liquid_neon', 'CRYO', 'F8A078', '', 27, -1, 'Liquid Neon', 'Chilling (Neon, cold: cryogenic)', 'Cold Plate (Cryogenic coolant)'),
    ('liquid_krypton', 'CRYO', 'C0A8F0', '', 120, -1, 'Liquid Krypton', 'Chilling (Krypton, cold: cryogenic)', 'Cold Plate (Cryogenic coolant)'),
    ('liquid_xenon', 'CRYO', '9078D8', '', 165, -1, 'Liquid Xenon', 'Chilling (Xenon, cold: cryogenic)', 'Cold Plate (Cryogenic coolant)'),
]
