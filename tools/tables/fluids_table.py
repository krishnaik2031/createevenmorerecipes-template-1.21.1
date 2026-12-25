"""New fluids, one line each: run tools/tables/gen_fluids.py after editing. A line gives the fluid (still, flowing, tinted), its bucket and
art, names, hazard tags, the JEI page and, if wanted, its recipes.

(id, KIND, "RRGGBB", flags, {extra})
  KIND     WATERY OILY MOLTEN CRYO, or GAS (no bucket)
  flags    comma list, "" for none: P placeable (a block in the world) - F flammable - C1 C2 C3 corrosive (mild, strong, superacid) -
           T toxic - H hot - Vn viscosity divisor - Kn temperature in kelvin - Ln light level. Tags follow from them.
  extra    made, used (required): how it is made and what it is for, for JEI ("Made by: ... Used by: ...")
           name      shown name (default: the id in words)
           tags      more fluid tags it joins: ["c:fuels"] (a bare tag is ours)
           bottle    (empty item, full item, mB): filled by a Spout, emptied by an Item Drain
           recipes   lines as in recipes_table.py

Example:
  ("brine_wash", "WATERY", "9FC4CF", "C1", {"made": "Mixing water and salt.", "used": "Washing hides.",
   "recipes": [("mixing", "brine_wash", ["minecraft:sugar", ("minecraft:water", 250)], ("brine_wash", 250))]}),

A Create Item Drain and Spout already handle the bucket. New item for a bottle: items_table.py. Molten metals with moulds and casting,
and fluids with their own behaviour, stay hand-written (guide/systems/fluids-and-metals.md).
"""

FLUIDS = [
    ("flocculant", "WATERY", "C9C08A", "", {
        "made": "Mixing Alum into water.", "used": "The Flocculator, to clear silt water, greywater, sewage and brackish water.",
        "recipes": [("mixing", "flocculant", ["alum", ("minecraft:water", 250)], ("flocculant", 250))]}),
    ("blended_crude", "OILY", "3A2410", "F,V4", {
        "made": "Mixing matched crudes in a Crude Assay Lab.",
        "used": "Feeds the Petroleum Complex or a Distillation Column, which get more out of it than out of plain crude."}),
    ("heavy_marine_diesel", "OILY", "1E2A18", "F,V3", {
        "made": "Mixing 750 mB Bunker Fuel with 250 mB Diesel, heated.",
        "used": "The richest fuel of the Combustion Engine, also carried in a Jerrycan and sold at a Filling Station.",
        "tags": ["jerrycan_fuels", "c:fuels"],
        "recipes": [("mixing", "heavy_marine_diesel",
                     [("bunker_fuel", 750), ("diesel", 250)], ("heavy_marine_diesel", 1000), {"heat": "heated"})]}),
]
