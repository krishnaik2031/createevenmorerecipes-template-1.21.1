#!/usr/bin/env python3
"""Writes Gemworks' lang keys (names, tooltips, JEI titles and info pages, machine messages) into en_us.json through
tools/lang_add.py. Numbers are read from gemworks_table.py, so the text follows the table; rerun after changing it.

Usage (repo root): python3 tools/gemworks/gen_gemworks_lang.py
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gemworks_table as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MOD = T.MOD
BLOCKS = ("graphite_block", "hpht_press", "cvd_reactor")


def build():
    lang = {}
    for ident, name in T.NAMES.items():
        kind = "block" if ident in BLOCKS else "item"
        lang["%s.%s.%s" % (kind, MOD, ident)] = name
    lang["fluid_type.%s.cvd_feed_gas" % MOD] = "CVD Feed Gas"

    def tip(ident, text, kind="item", extra=None):
        lang["%s.%s.%s.tooltip.summary" % (kind, MOD, ident)] = text
        for i, (cond, behave) in enumerate(extra or [], 1):
            lang["%s.%s.%s.tooltip.condition%d" % (kind, MOD, ident, i)] = cond
            lang["%s.%s.%s.tooltip.behaviour%d" % (kind, MOD, ident, i)] = behave

    tip("graphite", "Carbon in a dense bar: the feed of the _HPHT Press_. Pressed from _Coke_, _Petroleum Coke_ or _Carbon Black_ in a "
        "_superheated_ Basin, or cracked out of _Liquid Methane_.")
    tip("graphite_block", "Nine _Graphite_, stored.", "block")
    tip("industrial_diamond_grit", "A hard _abrasive_ from the HPHT Press. It sets the _Diamond Seed Plate_ and the "
        "_Diamond Sandpaper_. It is not a gem and nothing turns back into it.")
    tip("diamond_seed_plate", "A _Silicon Wafer_ set with grit: the seed the _CVD Reactor_ grows a diamond on. Used up by the run.")
    tip("lab_rough_diamond", "A lab-grown rough diamond. _Polish_ it with sandpaper (by hand or in a Deployer) into a _Diamond_. "
        "The ore line's Autoclave does not take it.")
    tip("flawless_lab_rough_diamond", "A flawless lab-grown rough diamond. Polish it into _%d Diamonds_." % T.FLAWLESS_LAB_ROUGH_DIAMONDS)
    tip("diamond_sandpaper", "A _Sand Paper_ with _eight times_ the uses (%d). Polishes by hand or in a _Deployer_ like Create's."
        % T.SANDPAPER_USES)

    tip("hpht_press", "Squeezes _graphite_ and a _solvent metal nugget_ between two anvils into _Industrial Diamond Grit_.", "block", [
        ("When powered from the top, with a heater directly below",
         "Runs at _%d RPM_ or more for _10 SU_ per RPM. It needs a _Heated_ burner below; a run without enough heat waits "
         "and uses nothing." % 32),
        ("When it is fed",
         "Funnels, chutes and belts put _graphite_ and a _nugget_ in and take the grit out. The nugget is used up."),
    ])
    tip("cvd_reactor", "A glass vessel where _CVD Feed Gas_ settles on a _Diamond Seed Plate_ and grows a _Lab Rough Diamond_.", "block", [
        ("When powered from the top, with a heater directly below",
         "Runs at _16 RPM_ or more for _6 SU_ per RPM. Growing a diamond needs a _Superheated_ burner below."),
        ("When it is fed",
         "Pipes fill the _2,000 mB_ tank (feed gas only); funnels and chutes put the plate in and take the diamonds out. "
         "Each run uses _%d mB_ and a plate, and now and then (%d%%) grows a _flawless_ diamond too." % (
             T.CVD_GAS_MB, round(T.CVD_FLAWLESS_CHANCE * 100))),
    ])

    lang["createevenmorerecipes.recipe.hpht_pressing"] = "HPHT Pressing"
    lang["createevenmorerecipes.recipe.cvd_growing"] = "CVD Growing"
    lang["createevenmorerecipes.gemworks.needs_heat"] = "Needs more heat"
    lang["createevenmorerecipes.gemworks.needs_ultra"] = "Needs Ultra heat"

    info = "createevenmorerecipes.info.gemworks."
    lang[info + "graphite"] = ("Graphite is the lab diamond line's carbon: %d Coke, %d Petroleum Coke or %d Carbon Black in a "
                               "superheated Basin make one bar, and %d mB of Liquid Methane in a superheated Mixer makes one too. "
                               "Nine bars are a Block of Graphite." % (T.GRAPHITE_FROM_COKE[0], T.GRAPHITE_FROM_PETCOKE[0],
                                                                       T.GRAPHITE_FROM_CARBON_BLACK[0], T.GRAPHITE_FROM_METHANE_MB))
    lang[info + "grit"] = ("Industrial Diamond Grit comes from the HPHT Press and is only an abrasive: 4 of it and a Silicon Wafer "
                           "make a Diamond Seed Plate, 3 of it a Diamond Sandpaper. No gem is ever ground back into it.")
    lang[info + "seed_plate"] = ("A Diamond Seed Plate is crafted from %d Industrial Diamond Grit and a Silicon Wafer. The CVD "
                                 "Reactor uses one up per run." % T.SEED_PLATE_GRIT)
    lang[info + "lab_rough_diamond"] = ("The CVD Reactor grows a Lab Rough Diamond from every Seed Plate and %d mB of CVD Feed Gas, "
                                        "and %d%% of the runs add a Flawless one. Polishing with sandpaper gives %d Diamond (%d for "
                                        "the flawless one). They are not ore-line gems: the Autoclave's Grow recipes do not take them."
                                        % (T.CVD_GAS_MB, round(T.CVD_FLAWLESS_CHANCE * 100), T.LAB_ROUGH_DIAMONDS,
                                           T.FLAWLESS_LAB_ROUGH_DIAMONDS))
    lang[info + "diamond_sandpaper"] = ("A sandpaper with 8 times the durability of Create's: %d uses instead of 8. It works wherever "
                                        "sandpaper does (by hand, in a Deployer). Craft it from a Sand Paper, a Paper and %d grit."
                                        % (T.SANDPAPER_USES, T.SANDPAPER_GRIT))
    lang[info + "hpht_press"] = ("The HPHT Press is turned from above (%d RPM or more, 10 SU per RPM) on a Heated burner. Graphite and a "
                                 "solvent nugget become grit: 2 Graphite + an Iron Nugget give 2, 2 Graphite + an Invar Nugget give 3 "
                                 "(%d ticks at 16 RPM). The nugget is used up." % (32, T.HPHT_TIME))
    lang[info + "cvd_reactor"] = ("The CVD Reactor is turned from above (16 RPM or more, 6 SU per RPM) on a Superheated burner. "
                                  "A Seed Plate in %d mB of CVD Feed Gas grows a Lab Rough Diamond in %d ticks at 16 RPM, and "
                                  "now and then a Flawless one. Mix the gas from %d mB of Liquid Methane and %d mB of Liquid Hydrogen "
                                  "(1,000 mB)." % (T.CVD_GAS_MB, T.CVD_TIME, T.FEED_GAS_METHANE_MB, T.FEED_GAS_HYDROGEN_MB))
    # Lang text goes through String.format: a literal percent sign is written %%.
    return {k: v.replace("%", "%%") for k, v in lang.items()}


def main():
    lang = build()
    subprocess.run([sys.executable, str(ROOT / "tools/lang_add.py"), "-f", "-"], input=json.dumps(lang).encode(),
                   cwd=ROOT, check=True)
    print("%d Gemworks lang keys." % len(lang))


if __name__ == "__main__":
    main()
