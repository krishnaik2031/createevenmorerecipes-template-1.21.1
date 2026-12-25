"""
Freight Office contracts and voucher exchange offers, one entry each: run tools/tables/gen_contracts.py after editing.

A CONTRACTS entry is a dict:
  id          "mason_guild"
  title       "Mason's Guild"
  level       1 to 5 (the reputation level that sees it)
  items       ["64x minecraft:bricks", "32x #minecraft:stone_bricks"]   (specs: tables_common.py; a bare id is ours)
  fluids      [("minecraft:water", 8000)]                              (items, fluids or both)
  vouchers, reputation
Optional: weight (default 1: how often it is offered)

An EXCHANGE entry: {"id": "clock", "item": "minecraft:clock", "count": 1, "cost": 5, "level": 2}. Vanilla comforts and decoration
only: no metal and nothing gated (checked).

The contracts and offers that shipped with Supply Chain are written by tools/supply/gen_supply_chat6.py, not from here.
"""

CONTRACTS = [
]

EXCHANGE = [
]
