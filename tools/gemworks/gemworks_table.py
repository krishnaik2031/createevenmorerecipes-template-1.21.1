"""Gemworks (lab gems) table: the single source of ids, numbers and lang for the generators in tools/gemworks/.

Every number quoted in lang, JEI info pages, Ponder or the guide (yields, times, mB, odds) is read from here by the
generators and hand-copied into the lang text: change a number here, then fix the lang text and `guide/systems/gemworks.md`.
Chat 1 (Lab Diamond) fills the diamond line; later chats append their gems.
"""

MOD = "createevenmorerecipes"

# ---- Numbers (ticks are at 16 RPM, the Workshop scale) ---------------------------------------------------------------

GRAPHITE_FROM_COKE = (3, "coke")            # 3 Coke -> 1 Graphite, superheated Basin
GRAPHITE_FROM_PETCOKE = (2, "petroleum_coke")
GRAPHITE_FROM_CARBON_BLACK = (3, "carbon_black")
GRAPHITE_FROM_METHANE_MB = 500              # mixing, superheated: 500 mB Liquid Methane -> 1 Graphite

HPHT_TIME = 600
HPHT_RUNS = (
    # (name, solvent nugget ingredient, graphite in, grit out)
    ("iron_solvent", {"tag": "c:nuggets/iron"}, 2, 2),
    ("invar_solvent", {"tag": "createevenmorerecipes:gated/nuggets/invar"}, 2, 3),
)

SEED_PLATE_GRIT = 4                         # 4 grit + 1 Silicon Wafer -> 1 Seed Plate

CVD_TIME = 1200
CVD_GAS_MB = 250
CVD_FLAWLESS_CHANCE = 0.06                  # extra flawless rough diamond per run
FEED_GAS_METHANE_MB = 100                   # mixing: 100 mB Liquid Methane + 900 mB Liquid Hydrogen -> 1000 mB CVD Feed Gas
FEED_GAS_HYDROGEN_MB = 900

LAB_ROUGH_DIAMONDS = 1                      # polish: Lab Rough Diamond -> 1 Diamond
FLAWLESS_LAB_ROUGH_DIAMONDS = 2             # polish: Flawless Lab Rough Diamond -> 2 Diamonds (the ore line's flawless gives 3)
SANDPAPER_GRIT = 3                          # Diamond Sandpaper: Sand Paper + Paper + 3 grit
SANDPAPER_USES = 64                         # Create's has 8 (Gemworks.DIAMOND_SANDPAPER_DURABILITY must match)

# Items that only this system's recipes may make (rule check in gen_gemworks_recipes.py).
LAB_ITEMS = ("graphite", "graphite_block", "industrial_diamond_grit", "diamond_seed_plate", "lab_rough_diamond",
             "flawless_lab_rough_diamond", "diamond_sandpaper")
# Recipe types that may consume a lab rough gem (polishing now; Lapidary faceting in chat 3).
LAB_ROUGH_CONSUMERS = ("create:sandpaper_polishing",)

# ---- Lang (item / block names are `item.<MOD>.<id>`; tooltip summaries use _underscores_ for highlights) --------------

NAMES = {
    "graphite": "Graphite",
    "graphite_block": "Block of Graphite",
    "industrial_diamond_grit": "Industrial Diamond Grit",
    "diamond_seed_plate": "Diamond Seed Plate",
    "lab_rough_diamond": "Lab Rough Diamond",
    "flawless_lab_rough_diamond": "Flawless Lab Rough Diamond",
    "diamond_sandpaper": "Diamond Sandpaper",
    "hpht_press": "HPHT Press",
    "cvd_reactor": "CVD Reactor",
}
