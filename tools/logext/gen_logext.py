#!/usr/bin/env python3
"""Generates the Logistics Extensions update's blocks (guide/systems/logistics-extensions.md).

Chat 1 builds the framework and the vault extensions: Vault Stack I / II / III, Vault Filter, Vault Lock, Vault Magnet
I / II / III and Vault Ledger (package `logext/`, holder `LogExt`).

Usage (repo root, needs Pillow):

    python3 tools/logext/gen_logext.py

Writes, for every block in BLOCKS:
  * textures/block/logext/<id>_front.png (a framed plate with the family's symbol; the Lock has an `_on` face too);
  * models/block/logext/block.json (the 3-deep plate, host to the north) and one child model per block, blockstates
    (facing, plus powered for the Lock), item models (the front texture as a flat icon);
  * loot tables, crafting recipes (`recipe/crafting/logext/`), the `advancement/logext/` tab, the mineable/pickaxe
    entries (through tools/tag_add.py) and the lang block (through tools/lang_add.py).
Everything is deterministic: a rerun leaves `git status` clean. The numbers in the lang texts (stack x2 / x4 / x8, magnet
radius 3 / 5 / 8, scan every 10 ticks, 8 items, ledger 8 rows every 20 ticks) are copied from VaultStackBlockEntity,
VaultMagnetBlockEntity and VaultLedgerBlockEntity: change them together. Later chats of the update add their blocks to
BLOCKS here.
"""

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS = ROOT / "src/main/resources/assets/createevenmorerecipes"
DATA = ROOT / "src/main/resources/data"
MOD = "createevenmorerecipes"

# ---------------------------------------------------------------------------------------------------------------------
# Blocks: id, family (symbol), display name, tier (0 = none, 1-3 pips), frame colours dark -> light
# ---------------------------------------------------------------------------------------------------------------------

IRON = [(0x4a, 0x4f, 0x55), (0x72, 0x79, 0x80), (0x9a, 0xa2, 0xaa), (0xc6, 0xcd, 0xd3)]
STEEL = [(0x2c, 0x42, 0x5e), (0x45, 0x66, 0x8f), (0x62, 0x8a, 0xbf), (0x8c, 0xb2, 0xdf)]
TITAN = [(0x14, 0x4f, 0x4a), (0x1f, 0x7d, 0x74), (0x35, 0xb0, 0xa3), (0x6b, 0xdc, 0xcf)]
BRASS = [(0x6b, 0x4f, 0x12), (0x9c, 0x7a, 0x22), (0xd1, 0xa9, 0x3a), (0xec, 0xca, 0x58)]
RED = [(0x5a, 0x1a, 0x14), (0x8a, 0x2a, 0x20), (0xc0, 0x42, 0x34), (0xe8, 0x70, 0x5a)]
LEDGER = [(0x2a, 0x40, 0x3a), (0x3f, 0x62, 0x58), (0x5c, 0x8c, 0x7e), (0x86, 0xb8, 0xa8)]

BLOCKS = [
    ("vault_stack_i", "stack", "Vault Stack I", 1, IRON),
    ("vault_stack_ii", "stack", "Vault Stack II", 2, STEEL),
    ("vault_stack_iii", "stack", "Vault Stack III", 3, TITAN),
    ("vault_filter", "filter", "Vault Filter", 0, BRASS),
    ("vault_lock", "lock", "Vault Lock", 0, RED),
    ("vault_magnet_i", "magnet", "Vault Magnet I", 1, IRON),
    ("vault_magnet_ii", "magnet", "Vault Magnet II", 2, STEEL),
    ("vault_magnet_iii", "magnet", "Vault Magnet III", 3, TITAN),
    ("vault_ledger", "ledger", "Vault Ledger", 0, LEDGER),
]

PANEL = (0x1c, 0x24, 0x28)
ICON = (0xe6, 0xf0, 0xf2)
ICON_ON = (0x9a, 0xf0, 0x9a)
ICON_OFF = (0xff, 0xa0, 0x90)

SYMBOLS = {
    "stack": ["...##...", "..####..", "...##...", "########", "........", "########", "........", "########"],
    "filter": ["########", "########", ".######.", "..####..", "...##...", "...##...", "...##...", "...##..."],
    "lock_closed": ["..####..", ".##..##.", ".##..##.", "########", "########", "###..###", "########", "########"],
    "lock_open": ["..####..", ".##..##.", ".##.....", ".##.....", "########", "###..###", "###..###", "########"],
    "magnet": [".######.", "########", "##....##", "##....##", "##....##", "##....##", "##....##", "##....##"],
    "ledger": ["#.######", "........", "#.######", "........", "#.####..", "........", "#.######", "........"],
}


def texture(symbol, tier, frame, icon=ICON):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    px = img.load()
    for y in range(16):
        for x in range(16):
            edge = min(x, y, 15 - x, 15 - y)
            if edge == 0:
                c = frame[0]
            elif edge == 1:
                c = frame[3] if (x + y) < 15 else frame[1]
            elif edge == 2:
                c = frame[2] if (x + y) < 15 else frame[1]
            else:
                c = PANEL
            px[x, y] = c + (255,)
    for r, row in enumerate(SYMBOLS[symbol]):
        for c, ch in enumerate(row):
            if ch == "#":
                px[4 + c, 3 + r] = icon + (255,)
    # tier pips under the symbol
    for i in range(tier):
        px[6 + i * 2 - (tier - 1), 12] = frame[3] + (255,)
        px[6 + i * 2 - (tier - 1) + 1, 12] = frame[3] + (255,)
    for x, y in ((1, 1), (14, 1), (1, 14), (14, 14)):
        px[x, y] = frame[0] + (255,)
    return img


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def item(i):
    return {"item": i}


def tag(t):
    return {"tag": t}


# ---------------------------------------------------------------------------------------------------------------------
# Assets
# ---------------------------------------------------------------------------------------------------------------------

def write_assets():
    write_json(ASSETS / "models/block/logext/block.json", {
        "parent": "block/block",
        "render_type": "minecraft:cutout",
        "textures": {"side": "create:block/brass_casing", "front": "create:block/brass_casing",
                     "particle": "create:block/brass_casing"},
        "elements": [{
            "name": "Plate (host to the north, 3 deep)",
            "from": [0, 0, 0], "to": [16, 16, 3],
            "faces": {
                "north": {"uv": [0, 0, 16, 16], "texture": "#side", "cullface": "north"},
                "south": {"uv": [0, 0, 16, 16], "texture": "#front"},
                "east": {"uv": [13, 0, 16, 16], "texture": "#side"},
                "west": {"uv": [0, 0, 3, 16], "texture": "#side"},
                "up": {"uv": [0, 0, 16, 3], "texture": "#side"},
                "down": {"uv": [0, 13, 16, 16], "texture": "#side"},
            },
        }],
    })
    rot = {"north": {}, "east": {"y": 90}, "south": {"y": 180}, "west": {"y": 270}, "up": {"x": 270}, "down": {"x": 90}}
    for bid, family, _, tier, frame in BLOCKS:
        tex_dir = ASSETS / "textures/block/logext"
        tex_dir.mkdir(parents=True, exist_ok=True)

        def model(name, face):
            write_json(ASSETS / ("models/block/logext/%s.json" % name), {
                "parent": "%s:block/logext/block" % MOD,
                "textures": {"front": "%s:block/logext/%s" % (MOD, face), "side": "create:block/brass_casing",
                             "particle": "create:block/brass_casing"},
            })

        if family == "lock":
            texture("lock_open", tier, frame, ICON_ON).save(tex_dir / (bid + "_front.png"))
            texture("lock_closed", tier, frame, ICON_OFF).save(tex_dir / (bid + "_on_front.png"))
            model(bid, bid + "_front")
            model(bid + "_on", bid + "_on_front")
            variants = {}
            for f, r in rot.items():
                variants["facing=%s,powered=false" % f] = dict({"model": "%s:block/logext/%s" % (MOD, bid)}, **r)
                variants["facing=%s,powered=true" % f] = dict({"model": "%s:block/logext/%s_on" % (MOD, bid)}, **r)
            write_json(ASSETS / ("blockstates/%s.json" % bid), {"variants": variants})
        else:
            texture(family, tier, frame).save(tex_dir / (bid + "_front.png"))
            model(bid, bid + "_front")
            write_json(ASSETS / ("blockstates/%s.json" % bid), {"variants": {
                "facing=%s" % f: dict({"model": "%s:block/logext/%s" % (MOD, bid)}, **r) for f, r in rot.items()}})
        write_json(ASSETS / ("models/item/%s.json" % bid), {
            "parent": "minecraft:item/generated",
            "textures": {"layer0": "%s:block/logext/%s_front" % (MOD, bid)},
        })
        write_json(DATA / MOD / ("loot_table/blocks/%s.json" % bid), {
            "type": "minecraft:block",
            "pools": [{"rolls": 1.0, "bonus_rolls": 0.0,
                       "entries": [{"type": "minecraft:item", "name": "%s:%s" % (MOD, bid)}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
            "random_sequence": "%s:blocks/%s" % (MOD, bid),
        })


# ---------------------------------------------------------------------------------------------------------------------
# Recipes (Logistics Mechanism gate; the higher tiers add gated plates, which carry the Thermal gate)
# ---------------------------------------------------------------------------------------------------------------------

def write_recipes():
    folder = DATA / MOD / "recipe/crafting/logext"
    mech = item("%s:logistics_mechanism" % MOD)
    casing = item("create:brass_casing")
    steel = tag("%s:gated/plates/steel" % MOD)
    titan = tag("%s:gated/plates/titanium" % MOD)

    def shapeless(bid, ingredients, category="misc"):
        write_json(folder / ("%s.json" % bid), {
            "type": "minecraft:crafting_shapeless", "category": category,
            "ingredients": ingredients,
            "result": {"id": "%s:%s" % (MOD, bid), "count": 1},
        })

    def own(bid):
        return item("%s:%s" % (MOD, bid))

    shapeless("vault_stack_i", [mech, casing, item("minecraft:barrel")])
    shapeless("vault_stack_ii", [own("vault_stack_i"), mech, steel, steel])
    shapeless("vault_stack_iii", [own("vault_stack_ii"), mech, titan, titan])
    shapeless("vault_filter", [mech, casing, item("create:filter")])
    shapeless("vault_lock", [mech, casing, item("minecraft:iron_bars"), item("minecraft:redstone")], "redstone")
    shapeless("vault_magnet_i", [mech, casing, item("minecraft:ender_pearl"), item("minecraft:iron_ingot")])
    shapeless("vault_magnet_ii", [own("vault_magnet_i"), mech, steel, steel, item("minecraft:ender_pearl")])
    shapeless("vault_magnet_iii", [own("vault_magnet_ii"), mech, titan, titan, item("minecraft:ender_eye")])
    shapeless("vault_ledger", [mech, casing, item("minecraft:comparator"), item("create:electron_tube")], "redstone")


# ---------------------------------------------------------------------------------------------------------------------
# Advancements (tab `logext`; all watch the inventory)
# ---------------------------------------------------------------------------------------------------------------------

def write_advancements():
    folder = DATA / MOD / "advancement/logext"

    def adv(name, icon, parent, items, frame="task", background=None):
        data = {"display": {
            "icon": {"id": icon},
            "title": {"translate": "advancements.%s.logext.%s.title" % (MOD, name)},
            "description": {"translate": "advancements.%s.logext.%s.description" % (MOD, name)},
            "frame": frame, "show_toast": True, "announce_to_chat": parent is not None, "hidden": False}}
        if background:
            data["display"]["background"] = background
        if parent:
            data["parent"] = "%s:logext/%s" % (MOD, parent)
        data["criteria"] = {"has_item": {"trigger": "minecraft:inventory_changed",
                                         "conditions": {"items": [{"items": items}]}}}
        data["requirements"] = [["has_item"]]
        write_json(folder / ("%s.json" % name), data)

    allitems = ["%s:%s" % (MOD, b[0]) for b in BLOCKS]
    adv("root", "%s:vault_stack_i" % MOD, None, allitems, background="minecraft:textures/block/terracotta.png")
    adv("stack", "%s:vault_stack_iii" % MOD, "root", ["%s:vault_stack_iii" % MOD], frame="goal")
    adv("lock", "%s:vault_lock" % MOD, "root", ["%s:vault_lock" % MOD])
    adv("magnet", "%s:vault_magnet_iii" % MOD, "root", ["%s:vault_magnet_ii" % MOD, "%s:vault_magnet_iii" % MOD], frame="goal")
    adv("ledger", "%s:vault_ledger" % MOD, "root", ["%s:vault_ledger" % MOD])


# ---------------------------------------------------------------------------------------------------------------------
# Tags and lang
# ---------------------------------------------------------------------------------------------------------------------

def write_tags():
    ids = ["%s:%s" % (MOD, b[0]) for b in BLOCKS]
    subprocess.run([sys.executable, str(ROOT / "tools/tag_add.py"), "mineable/pickaxe"] + ids, check=True,
                   stdout=subprocess.DEVNULL)


TEXTS = {
    "stack": ("Bolts onto a _vault_ and makes every slot of it hold _%s_ times as many items.",
              "Any vault, on any block of the multiblock: Create's own and every metal vault",
              "Slots hold _x%s_ of the item's stack size (%s of a 64-stack). Items that do not stack stay single. "
              "Several Vault Stacks on one vault: the best one counts. Taking the extension off keeps what is inside, "
              "but the vault takes no more until it is under the normal size again."),
    "filter": ("Bolts onto a _vault_ and keeps unwanted items out. Put an item or a filter in the ghost slot.",
               "Any vault, on any block of the multiblock",
               "The vault only takes in what the filter lets through: an item, a Filter or an Attribute Filter. An empty "
               "filter takes everything; several Vault Filters add up. Items already inside stay."),
    "lock": ("Bolts onto a _vault_ and, while it is _powered_, stops anything coming out of it.",
             "Any vault, on any block of the multiblock",
             "While powered, hoppers, chutes, Packagers, Stock Keepers and arms find the vault empty. Inserting still works. "
             "Any powered Vault Lock locks the whole multiblock."),
    "magnet": ("Bolts onto a _vault_ and pulls the _items lying around_ it straight into the vault.",
               "Any vault, on any block of the multiblock",
               "Every _10_ ticks it takes up to _8_ item entities within _%s_ blocks of the plate (nearest first). "
               "The vault's own rules apply: a Vault Filter keeps unwanted items on the ground, a full vault leaves the rest."),
    "ledger": ("Bolts onto a _vault_ and counts what it holds: a comparator signal and a Display Link list.",
               "Any vault, on any block of the multiblock",
               "Adds up the vault once a second and keeps the _8_ biggest item kinds. Comparator: how full the vault is "
               "(counting a Vault Stack's bigger slots). A Display Link shows the counts, goggles list them."),
}


def write_lang():
    lang = {}
    for bid, family, name, tier, _ in BLOCKS:
        k = "block.%s.%s" % (MOD, bid)
        summary, where, behaviour = TEXTS[family]
        lang[k] = name
        if family == "stack":
            mult = 2 ** tier
            lang[k + ".tooltip.summary"] = summary % mult
            lang[k + ".tooltip.behaviour1"] = behaviour % (mult, 64 * mult)
        elif family == "magnet":
            radius = (3, 5, 8)[tier - 1]
            lang[k + ".tooltip.summary"] = summary
            lang[k + ".tooltip.behaviour1"] = behaviour % radius
        else:
            lang[k + ".tooltip.summary"] = summary
            lang[k + ".tooltip.behaviour1"] = behaviour
        lang[k + ".tooltip.condition1"] = where
        if family == "magnet":
            lang[k + ".tooltip.condition2"] = "Sable"
            lang[k + ".tooltip.behaviour2"] = "Works on a Sable sub-level too: the search follows the moving vault."
    lang.update({
        "createevenmorerecipes.logext.on": "On: %s",
        "createevenmorerecipes.logext.not_attached": "Not attached: needs %s",
        "createevenmorerecipes.logext.host.vault": "a vault (any metal, any block of the multiblock)",
        "createevenmorerecipes.logext.host.link": "a Stock Link",
        "createevenmorerecipes.logext.host.gauge": "a Factory Gauge",
        "createevenmorerecipes.logext.display.idle": "Not attached",
        "createevenmorerecipes.logext.display.on": "On: %s",
        "createevenmorerecipes.logext.stack.goggles": "Slots hold x%s as many items",
        "createevenmorerecipes.logext.stack.beaten": "A better Vault Stack counts: x%s",
        "createevenmorerecipes.logext.stack.readout": "Slots x%s",
        "createevenmorerecipes.logext.filter.any": "Takes everything in (empty filter)",
        "createevenmorerecipes.logext.filter.item": "Takes in: %s",
        "createevenmorerecipes.logext.lock.locked": "Locked: nothing comes out",
        "createevenmorerecipes.logext.lock.open": "Open",
        "createevenmorerecipes.logext.magnet.goggles": "Range %s blocks, up to %s items every %s s",
        "createevenmorerecipes.logext.magnet.range": "Range %s blocks",
        "createevenmorerecipes.logext.ledger.full": "Vault %s%% full",
        "createevenmorerecipes.logext.ledger.empty": "Nothing inside",
        "createevenmorerecipes.display_source.logext": "Logistics Extension",
        "createevenmorerecipes.display_source.vault_ledger": "Vault Ledger",
        # JEI info pages
        "createevenmorerecipes.info.logext.general1": "A Logistics Extension is a thin plate you bolt onto a vault, a Stock Link or a Factory Gauge. "
            "It changes what the host does and needs no shaft and no stress. Place it against the host; it works from the moment it touches it.",
        "createevenmorerecipes.info.logext.general2": "Made with a Logistics Mechanism and a Brass Casing; the second and third tiers add Steel or Titanium plates. "
            "Goggles show the host and the extension's reading, and a Display Link can read it.",
        "createevenmorerecipes.info.logext.vault_stack": "A Vault Stack makes every slot of the vault hold 2x / 4x / 8x the item's stack size (Stack I / II / III), "
            "so 128 / 256 / 512 of a 64-stack. Items that do not stack stay single. Several on one vault: the best counts.",
        "createevenmorerecipes.info.logext.vault_filter": "A Vault Filter has a ghost slot: the vault only takes in what it lets through (items, Filters, Attribute Filters). "
            "Empty means everything; several Vault Filters add up. Items already inside stay.",
        "createevenmorerecipes.info.logext.vault_lock": "While a Vault Lock is powered, nothing can be taken out of the vault: hoppers, chutes, Packagers and arms see it empty. "
            "Inserting still works. It fits any vault, Create's own and the metal ones.",
        "createevenmorerecipes.info.logext.vault_magnet": "A Vault Magnet takes the items lying within 3 / 5 / 8 blocks (Magnet I / II / III) straight into the vault, "
            "up to 8 items every 10 ticks, nearest first. A Vault Filter keeps unwanted items on the ground.",
        "createevenmorerecipes.info.logext.vault_ledger": "A Vault Ledger adds the vault up once a second: comparator signal = how full it is, a Display Link lists the 8 biggest item kinds, "
            "goggles show them too.",
        # Advancements
        "advancements.createevenmorerecipes.logext.root.title": "Logistics Extensions",
        "advancements.createevenmorerecipes.logext.root.description": "Bolt a plate onto a vault and change what it does",
        "advancements.createevenmorerecipes.logext.stack.title": "Deep Pockets",
        "advancements.createevenmorerecipes.logext.stack.description": "Build a Vault Stack III: every slot holds eight times as much",
        "advancements.createevenmorerecipes.logext.lock.title": "Keyholder",
        "advancements.createevenmorerecipes.logext.lock.description": "Build a Vault Lock and keep a vault shut with a redstone signal",
        "advancements.createevenmorerecipes.logext.magnet.title": "Spring Cleaning",
        "advancements.createevenmorerecipes.logext.magnet.description": "Build a Vault Magnet II and let the vault tidy the floor",
        "advancements.createevenmorerecipes.logext.ledger.title": "Counting the Stock",
        "advancements.createevenmorerecipes.logext.ledger.description": "Build a Vault Ledger and read what the vault holds",
    })
    subprocess.run([sys.executable, str(ROOT / "tools/lang_add.py"), "-f", "-"], input=json.dumps(lang), text=True,
                   check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    write_assets()
    write_recipes()
    write_advancements()
    write_tags()
    write_lang()
    print("Logistics Extensions: %d blocks written" % len(BLOCKS))
