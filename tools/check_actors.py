#!/usr/bin/env python3
"""Checks the contraption actors (blocks with a MovementBehaviour) and Super Glue lookups, standard library only.

Usage (repo root):  python3 tools/check_actors.py [--only s] [--changed] [--no-warn]

Written after a review of the Bits & Bobs Fastener Deployer found bugs that all had a mechanical signature.

Errors:
  actor-unsupportive  a block registered in `MovementBehaviour.REGISTRY` whose class has a facing (`FACING`, a directional
                      superclass) but that no `BlockMovementChecks.registerNotSupportiveCheck` names. Create's contraption
                      assembly (`Contraption.moveBlock`) pulls the block in front of the working face into the contraption and the
                      piston then pushes it, so the actor never meets it. Register a check like `SteelActors` does for its drill and
                      saw (Create's own AttachedActorBlock subclasses are already covered: their classes are not flagged).
  actor-placement     such a block's `getStateForPlacement` uses `getNearestLookingDirection()` without `.getOpposite()` (and
                      without `getClickedFace()`): the working face then points INTO the block that was clicked, the opposite of what
                      Create's own actors do.
  glue-lookup-range   `getEntitiesOfClass(SuperGlueEntity.class, ...)` with a box not inflated by at least 16: an entity is
                      found through the chunk section of its position, so a big glue box whose centre is further away is missed
                      (`SuperGlueEntity.isGlued` inflates by 16 for this reason; prefer calling it).
Warnings:
  actor-state         a MovementBehaviour that writes `context.data` for an actor block with no block entity: that data lives
                      in the contraption's MovementContext and is gone after the contraption is disassembled (Create's Deployer
                      keeps its inventory in the block entity data). Fine for per-trip state; a bug for anything that should
                      survive (credit, counters). Allow a deliberate one in tools/check_allow.json.
"""

import re
import sys

from _check_common import cli

NAME = "check_actors"
PREFIXES = ("actor-", "glue-")

REGISTER = re.compile(r"MovementBehaviour\.REGISTRY\.register\(\s*([A-Za-z0-9_.]+?)\s*(?:\.get\(\))?\s*,\s*(?:new\s+(\w+)\s*\(|(\w+))")
FACING_CLASS = re.compile(r"\bFACING\b|extends\s+(?:\w*Directional\w*|HorizontalDirectionalBlock)\b|DirectionalBlock")
# Create's own attached-actor classes: its `isNotSupportive` fallback already covers every subclass.
ATTACHED = re.compile(r"extends\s+(?:AttachedActorBlock|PloughBlock|HarvesterBlock)\b")
ENTITY_BLOCK = re.compile(r"\bIBE<|EntityBlock|getBlockEntityType|newBlockEntity")


def by_class(files):
    """{simple class name: (path, text)}."""
    return {path.rsplit("/", 1)[-1][:-5]: (path, text) for path, text in files.items()}


def run(ctx):
    files = ctx.java_files()
    classes = by_class(files)
    java = "\n".join(files.values())
    not_supportive = "\n".join(
        text[m.start():m.start() + 700] for text in files.values() for m in re.finditer(r"registerNotSupportiveCheck", text))
    holder_types = {m.group(2): m.group(1) for m in re.finditer(r"DeferredBlock<(\w+)>\s+(\w+)\b", java)}

    seen = set()
    for path, text in files.items():
        for m in REGISTER.finditer(text):
            holder = m.group(1).rsplit(".", 1)[-1]
            behaviour = m.group(2)
            if holder in seen or holder not in holder_types:
                continue
            seen.add(holder)
            block_class = holder_types[holder]
            block_path, block_text = classes.get(block_class, (None, ""))
            if not block_path:
                continue
            if FACING_CLASS.search(block_text) and not ATTACHED.search(block_text):
                if not re.search(r"\b%s\b" % re.escape(holder), not_supportive):
                    ctx.error("actor-unsupportive",
                              "%s (%s) is a contraption actor with a facing but no registerNotSupportiveCheck names it: the "
                              "block in front of its working face is pulled into the contraption" % (holder, block_class),
                              file=block_path, key="%s.%s" % (block_class, holder))
                for pm in re.finditer(r"getNearestLookingDirection\(\)(\.getOpposite\(\))?", block_text):
                    if not pm.group(1) and "getClickedFace" not in block_text:
                        ctx.error("actor-placement",
                                  "%s places its working face along the looking direction (INTO the clicked block): use "
                                  "getNearestLookingDirection().getOpposite() or getClickedFace()" % block_class,
                                  file=block_path, key="%s.placement" % block_class)
                        break
            if behaviour and behaviour in classes:
                bpath, btext = classes[behaviour]
                if re.search(r"context\.data\.put|data\.put(?:Int|Long|Boolean|String|Double|Float)\(", btext) \
                        and not ENTITY_BLOCK.search(block_text):
                    ctx.warn("actor-state",
                             "%s keeps state in context.data, which is lost when the contraption disassembles (%s has no "
                             "block entity)" % (behaviour, block_class), file=bpath, key="%s.state" % behaviour)

    for path, text in files.items():
        for m in re.finditer(r"getEntitiesOfClass\(\s*SuperGlueEntity\.class\s*,([^;]*);", text):
            args = m.group(1)
            inflate = re.search(r"inflate\(\s*([0-9.]+)", args)
            if not inflate or float(inflate.group(1)) < 16:
                line = text.count("\n", 0, m.start()) + 1
                ctx.error("glue-lookup-range",
                          "getEntitiesOfClass(SuperGlueEntity...) with a search box inflated by less than 16 misses big glue "
                          "boxes: call SuperGlueEntity.isGlued or inflate(16)", file=path, key="%s:%d" % (path, line))


if __name__ == "__main__":
    sys.exit(cli(NAME, run))
