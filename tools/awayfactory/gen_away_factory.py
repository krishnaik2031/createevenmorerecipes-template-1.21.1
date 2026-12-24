#!/usr/bin/env python3
"""Generates the Away Factory's assets and data (never hand-edit them): Factory Ledger, Input Dock, Output Dock and Factory Survey
Tool: textures, models, blockstates, loot tables, the block tags `dockable_storage` (what a dock may stand on) and
`away_factory_machines` (machines without a shaft that count as machines), tooltips, JEI info pages and all `away.*` lang keys.
The recipes are lines in tools/tables/recipes_table.py.

Usage (from the repo root, needs Pillow and the Create jar in the Gradle cache):  python3 tools/awayfactory/gen_away_factory.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import genlib as g  # noqa: E402

BRASS, BRASS_DARK, BRASS_LIGHT = (214, 160, 72), (138, 94, 38), (246, 208, 120)
PAGE, INK, SCREEN = (238, 226, 196), (92, 70, 52), (44, 40, 50)
GREEN, ORANGE, TEAL = (111, 207, 111), (240, 138, 75), (110, 200, 210)
ROTATIONS = {"north": {}, "east": {"y": 90}, "south": {"y": 180}, "west": {"y": 270}, "up": {"x": 270}, "down": {"x": 90}}
TIER = {"speed": 50, "hours": 2, "edge": 32, "docks": 8}     # LedgerTier.BRASS

VAULTS = ["blazesteel_vault", "bronze_vault", "cast_iron_vault", "cryosteel_vault", "stainless_steel_vault", "steel_vault",
          "titanium_cryo_vault", "titanium_vault"]
MACHINES = """acid_etcher compressed_acid_etcher parallel_acid_etcher routed_acid_etcher supercompressed_acid_etcher bessemer_converter
    steel_crucible compressed_steel_crucible cupola_furnace dip_tank compressed_dip_tank parallel_dip_tank routed_dip_tank
    supercompressed_dip_tank distillation_controller evaporation_pan fermentation_vat compressed_fermentation_vat
    parallel_fermentation_vat routed_fermentation_vat supercompressed_fermentation_vat flotation_cell compressed_flotation_cell
    supercompressed_flotation_cell galvanizing_vat glass_tank_furnace compressed_glass_tank_furnace
    supercompressed_glass_tank_furnace lye_leacher mercury_still compressed_mercury_still parallel_mercury_still
    routed_mercury_still supercompressed_mercury_still pot_still cast_iron_pot_still compressed_pot_still supercompressed_pot_still
    calloy_pot_still pottery_kiln compressed_pottery_kiln supercompressed_pottery_kiln calloy_pottery_kiln pyrolysis_retort
    compressed_pyrolysis_retort supercompressed_pyrolysis_retort settling_tank sluice_box compressed_sluice_box
    supercompressed_sluice_box solar_pan compressed_solar_pan supercompressed_solar_pan stabilizing_bath
    compressed_stabilizing_bath parallel_stabilizing_bath routed_stabilizing_bath supercompressed_stabilizing_bath vulcanizer
    cooking_range coke_oven_controller compressed_coke_oven_controller supercompressed_coke_oven_controller alloy_hearth
    compressed_alloy_hearth tempering_bath compressed_tempering_bath inline_fluid_mixer""".split()


def ledger():
    front = g.plate(BRASS, 1)
    g.rect(front, 2, 3, 14, 13, BRASS_DARK)
    g.rect(front, 3, 4, 13, 12, PAGE)                    # an open book
    g.rect(front, 8, 4, 9, 12, (204, 188, 150))
    for y, left, right in ((5, 7, 12), (7, 6, 11), (9, 7, 12)):
        g.rect(front, 4, y, left, y + 1, INK)
        g.rect(front, 10, y, right, y + 1, INK)
    g.rect(front, 4, 11, 6, 12, GREEN)
    g.rect(front, 10, 11, 12, 12, ORANGE)
    g.save_texture("block/factory_ledger/front", front)
    top = g.plate(BRASS, 2)
    g.rect(top, 4, 4, 12, 12, SCREEN)                    # the clock on top
    g.rect(top, 5, 5, 11, 11, PAGE)
    g.rect(top, 7, 6, 8, 9, INK)
    g.rect(top, 7, 8, 10, 9, INK)
    g.save_texture("block/factory_ledger/top", top)
    g.write_json(g.ASSETS / "models/block/factory_ledger/block.json", {
        "parent": "minecraft:block/orientable_with_bottom",
        "textures": {"front": g.ref("block/factory_ledger/front"), "top": g.ref("block/factory_ledger/top"),
                     "side": "create:block/brass_casing", "bottom": "create:block/brass_casing"}})
    g.facing_blockstate("factory_ledger")
    g.block_item("factory_ledger")
    g.loot("factory_ledger")


def dock(name, colour, inward):
    face = g.plate(BRASS, 3)
    g.rect(face, 4, 4, 12, 12, SCREEN)
    tip, step = (10, -1) if inward else (5, 1)           # the arrow points into the machine line or back out of it
    for n in range(4):
        y = tip + step * n
        g.rect(face, 7 - n if n < 3 else 7, y, 9 + n if n < 3 else 9, y + 1, colour)
    g.rect(face, 7, min(tip, tip + step * 5), 9, max(tip, tip + step * 5) + 1, colour)
    g.save_texture("block/%s/front" % name, face)

    def box(start, end, front):
        faces = {side: {"texture": "#side"} for side in ("north", "east", "west", "up", "down")}
        faces["south"] = {"texture": front, "uv": [start[0], 16 - end[1], end[0], 16 - start[1]]}
        return {"from": start, "to": end, "faces": faces}
    g.write_json(g.ASSETS / ("models/block/%s/block.json" % name), {
        "parent": "minecraft:block/block",
        "textures": {"side": "create:block/brass_casing", "front": g.ref("block/%s/front" % name), "particle": "create:block/brass_casing"},
        "elements": [box([1, 1, 0], [15, 15, 3], "#front"), box([3, 3, 3], [13, 13, 5], "#front")]})
    g.write_json(g.ASSETS / ("blockstates/%s.json" % name), {"variants": {
        "facing=%s" % side: dict({"model": g.ref("block/%s/block" % name)}, **turn) for side, turn in ROTATIONS.items()}})
    g.write_json(g.ASSETS / ("models/item/%s.json" % name), {          # turned round: the default view shows the plain back
        "parent": g.ref("block/%s/block" % name),
        "display": {"gui": {"rotation": [30, 45, 0], "translation": [2, 0, 0], "scale": [0.75, 0.75, 0.75]},
                    "fixed": {"rotation": [0, 180, 0], "scale": [0.75, 0.75, 0.75]}}})
    g.loot(name)


def survey_tool():
    img = g.pixels([
        "................", "..........bbbb..", ".........bttttb.", ".........bttttb.", ".........bttttb.", "..........bbbb..",
        ".........db.....", "........db......", ".......db.......", "......db........", ".....gd.........", "....gg..........",
        "...gg...........", "..gg............", ".gg.............", "................"],
        {"b": BRASS, "t": TEAL, "d": BRASS_DARK, "g": INK})
    g.save_texture("item/factory_survey_tool", img)
    g.flat_item("factory_survey_tool")


def lang():
    away = "createevenmorerecipes.away."
    block = "block.createevenmorerecipes."
    keys = {
        block + "factory_ledger": "Factory Ledger",
        block + "factory_input_dock": "Factory Input Dock",
        block + "factory_output_dock": "Factory Output Dock",
        "item.createevenmorerecipes.factory_survey_tool": "Factory Survey Tool",
    }
    keys.update(g.tooltip(
        block + "factory_ledger", "Measures a _factory_ while you are there and pays for its work after its chunks were _unloaded_.",
        ("When used with an empty Hand", "_Measures_ for 6 minutes what leaves the Input Docks and what reaches the Output Docks."),
        ("When you come back", "Pays _%(speed)s%%%%_ of the measured speed for up to _%(hours)s hours_, out of _real inputs_." % TIER)))
    keys.update(g.tooltip(
        block + "factory_input_dock", "Tells a _Factory Ledger_ which storage a factory _takes from_.",
        ("When placed on a Chest, Barrel or Vault", "Everything the factory uses is taken from there, also for the time you were away.")))
    keys.update(g.tooltip(
        block + "factory_output_dock", "Tells a _Factory Ledger_ which storage a factory _fills_.",
        ("When placed on a Chest, Barrel or Vault", "What was made while you were away is put there, as far as it _fits_.")))
    keys.update(g.tooltip(
        "item.createevenmorerecipes.factory_survey_tool", "Sets up a _Factory Ledger_ and shows its area.",
        ("When used on a Factory Ledger", "_Picks_ it."),
        ("When used on a Dock", "_Links_ it to the picked Ledger, or unlinks it."),
        ("When used on two other Blocks", "Sets the two _corners_ of the factory's area. _Sneak_ to drop the first corner.")))
    keys.update(g.info("factory_ledger",
        "Pays for a factory's work while its chunks are unloaded. Set the area (up to %(edge)s blocks a side) and link up to "
        "%(docks)s docks with the Factory Survey Tool, let the factory run, then use the Ledger with an empty hand: it measures "
        "for 6 minutes, and the slowest of four parts counts. When you come back it pays %(speed)s%%%% of that speed for up to "
        "%(hours)s hours per trip. Only recipes that the machines in the area can run are paid, the inputs are taken from the "
        "docked storages, and nothing is paid once they are empty or the outputs are full. Time counts only while the player "
        "who placed the Ledger is in the game and no chunk of the factory is loaded. If machines or their speeds changed, "
        "measure again. Outputs that need a pumped-in fluid other than water, or no inputs at all, are not paid." % TIER))
    for name, what in (("input", "takes its materials from"), ("output", "puts its products into")):
        keys.update(g.info("factory_%s_dock" % name,
            "Marks the storage a factory %s for a Factory Ledger: a chest, barrel, shulker box or any vault. Place it on the "
            "storage and link it with the Factory Survey Tool. One storage takes one dock, and dock and storage must lie "
            "inside the Ledger's area. A dock that is moved or printed from a schematic starts unlinked." % what))
    keys.update(g.info("factory_survey_tool",
        "Use it on a Factory Ledger to pick it, on docks to link or unlink them, and on two other blocks to set the corners of "
        "the factory's area. While held it shows the area, the Input Docks in green and the Output Docks in orange."))
    texts = {
        "dock.unlinked": "Not linked to a Factory Ledger",
        "dock.linked": "Linked to the Ledger at %s",
        "tool.ledger": "Factory Ledger picked",
        "tool.no_ledger": "Pick a Factory Ledger first",
        "tool.corner": "First corner set",
        "tool.corner_cleared": "First corner dropped",
        "tool.area": "Area set: measure the factory next",
        "tool.too_big": "Too big: at most %s blocks a side",
        "tool.ledger_outside": "The Ledger must be inside the area",
        "tool.dock_added": "Dock linked (%s of %s)",
        "tool.dock_removed": "Dock unlinked",
        "tool.dock_taken": "This dock belongs to another Ledger",
        "tool.docks_full": "This Ledger has all %s docks already",
        "measuring_started": "Measuring: keep the factory running for %s minutes",
        "goggles.owner": "Owner: %s",
        "goggles.docks": "Docks: %s of %s",
        "goggles.no_area": "Set an area with the Factory Survey Tool",
        "goggles.not_measured": "Use with an empty hand to measure",
        "goggles.measuring": "Measuring: %s%%",
        "goggles.ready": "Pays %s%% speed for up to %s h away",
        "goggles.takes": "Takes per hour at full speed:",
        "goggles.makes": "Makes per hour at full speed:",
        "goggles.rate": "%sx %s",
        "goggles.last": "Last payout: %s items for %s min away",
        "problem.none": "All is well",
        "problem.no_owner": "No owner: break it and place it by hand",
        "problem.moving": "Does not work on moving structures",
        "problem.no_area": "No area set",
        "problem.no_docks": "Needs an Input Dock and an Output Dock",
        "problem.dock_lost": "A linked dock is missing",
        "problem.no_storage": "A dock needs a chest, barrel or vault behind it",
        "problem.outside": "A dock or its storage is outside the area",
        "problem.shared": "Another dock is on the same storage",
        "problem.overlap": "The area overlaps another Ledger's",
        "problem.no_machines": "No running machines in the area",
        "problem.not_loaded": "Part of the area is not loaded",
        "problem.machines_changed": "The machines or their speeds changed: measure again",
        "problem.no_input": "Nothing left the Input Docks",
        "problem.no_output": "Nothing reached the Output Docks",
        "problem.irregular": "The factory stood still for part of the time",
        "problem.no_recipe": "No recipe here makes these outputs from the docked inputs",
        "problem.out_of_input": "Ran out of inputs while you were away",
        "problem.output_full": "The outputs were full while you were away",
    }
    keys.update({away + key: text for key, text in texts.items()})
    g.lang(keys)


def main():
    ledger()
    dock("factory_input_dock", GREEN, False)
    dock("factory_output_dock", ORANGE, True)
    survey_tool()
    g.write_json(g.DATA / "tags/block/dockable_storage.json", {"values": [
        {"id": "#c:chests", "required": False}, {"id": "#c:barrels", "required": False}, "#minecraft:shulker_boxes",
        "create:item_vault", *map(g.ref, VAULTS)]})
    g.own_tag("block/away_factory_machines", MACHINES)
    g.tag("minecraft:block/mineable/pickaxe", ["factory_ledger", "factory_input_dock", "factory_output_dock"])
    lang()


if __name__ == "__main__":
    main()
