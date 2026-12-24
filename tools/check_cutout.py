#!/usr/bin/env python3
"""Finds blocks that draw see-through texture pixels solid black, because nothing puts them in a cutout render layer.

Usage (repo root):  python3 tools/check_cutout.py [--only s] [--changed] [--no-warn]

A block is drawn in the `solid` layer unless its model (or a parent) has a `render_type`, or client code calls
`ItemBlockRenderTypes.setRenderLayer`. In that layer fully transparent pixels come out black (torches, rails, nets, cog slots).

Errors:
  cutout-missing  a model named by a blockstate has a face that shows both drawn and fully transparent (alpha 0) pixels, and neither
                  the model nor its parents name a `render_type`
  cutout-glass    a face shows vanilla stained or tinted glass, but the model is not in the `minecraft:translucent` layer: solid
                  looking glass. Put the glass boxes last in the model: the inventory and Ponder do not sort faces
  cutout-empty    a face shows only fully transparent pixels, drawn as plain black or white (no `render_type`): wrong UVs (e.g. the candle texture, drawn in a 2 px strip only)
Fix: `"render_type": "minecraft:cutout"` in the model (in its generator); a full cube also needs `.noOcclusion()`. Blocks whose layer
is set in Java are listed in JAVA_LAYER below. If black is what the texture is meant to show, add it to tools/check_allow.json.
Warnings:
  cutout-skipped  Pillow or the Create / Minecraft jars are missing, so parents and textures cannot be read (build first)

Not seen: other half-transparent textures drawn opaque (honey, lamp lenses), models of partials and items.
"""

import functools
import glob
import io
import json
import os
import re
import sys
import zipfile

from _check_common import ASSETS, MOD, RES, ROOT, cli

NAME = "check_cutout"
PREFIXES = ("cutout-",)
TIERS = "bronze|cast_iron|steel|titanium|blazesteel|cryosteel|stainless_steel"
JAVA_LAYER = [
    # transport/client/TransportClient.registerRenderLayers
    re.compile(r"(%s)_(funnel|belt_funnel|tunnel|chute|filtered_chute)" % TIERS),
    re.compile(r"belt_merger|belt_splitter|chute_splitter|item_buffer_tunnel|overflow_funnel|stack_counter_sensor|vault_sorter"),
    # util/EncasedCasingClient.init, kinetic/client/KineticClient.registerVisuals
    re.compile(r"\w+_encased_(large_)?cogwheel"),
]


def find_jars():
    props = dict(re.findall(r"(?m)^(\w+) *= *(\S+)", (ROOT / "gradle.properties").read_text()))
    home = os.environ.get("GRADLE_USER_HOME") or os.path.expanduser("~/.gradle")
    create = "%s/caches/modules-2/files-2.1/com.simibubi.create/create-%s/%s/*/*.jar" % (home, props["minecraft_version"], props["create_version"])
    return (glob.glob(str(ROOT / "build/moddev/artifacts/*client-extra*.jar"))[:1],
            [j for j in glob.glob(create) if not j.endswith("-sources.jar")][:1])


class Assets:
    def __init__(self, ctx, jars):
        self.ctx, self.jars = ctx, [zipfile.ZipFile(j) for j in jars]
        self.model = functools.lru_cache(None)(self._model)
        self.alpha = functools.lru_cache(None)(self._alpha)

    def raw(self, ref, kind, suffix):
        space, _, path = ref.rpartition(":")
        name = "assets/%s/%s/%s%s" % (space or "minecraft", kind, path, suffix)
        if space == MOD:
            file = RES / name
            return file.read_bytes() if file.exists() else None
        for jar in self.jars:
            try:
                return jar.read(name)
            except KeyError:
                pass
        return None

    def _model(self, ref):
        """(textures, elements, render_type) with the parents folded in."""
        if ref.startswith(MOD + ":"):
            path = ASSETS / "models" / (ref.split(":", 1)[1] + ".json")
            data = self.ctx.load(path) if path.exists() else None
        else:
            raw = self.raw(ref, "models", ".json")
            data = json.loads(raw) if raw else None
        if not isinstance(data, dict):
            return {}, [], None
        textures, elements, layer = self.model(data["parent"]) if data.get("parent") else ({}, [], None)
        return {**textures, **data.get("textures", {})}, data.get("elements") or elements, data.get("render_type") or layer

    def _alpha(self, ref):
        from PIL import Image
        raw = self.raw(ref, "textures", ".png")
        if not raw:
            return None
        image = Image.open(io.BytesIO(raw)).convert("RGBA").getchannel("A")
        # Animated: the first frame.
        return image.crop((0, 0, image.width, min(image.width, image.height)))

    def problems(self, ref):
        """{finding id: the first texture that has it}."""
        textures, elements, layer = self.model(ref)
        found = {}
        for element in elements:
            for side, face in element.get("faces", {}).items():
                texture, hops = face["texture"], 0
                while texture and ("#" in texture or (":" not in texture and texture in textures)) and hops < 10:
                    texture, hops = textures.get(texture.lstrip("#")), hops + 1
                if texture and layer != "minecraft:translucent" and re.fullmatch(r"minecraft:block/(\w+_stained|tinted)_glass", texture):
                    found.setdefault("cutout-glass", texture)
                image = self.alpha(texture) if texture else None
                if image is None:
                    continue
                u1, v1, u2, v2 = face.get("uv") or default_uv(side, element["from"], element["to"])
                w, h = image.width / 16, image.height / 16
                box = (max(0, round(min(u1, u2) * w)), max(0, round(min(v1, v2) * h)),
                       min(image.width, round(max(u1, u2) * w)), min(image.height, round(max(v1, v2) * h)))
                if box[0] < box[2] and box[1] < box[3]:
                    empty = image.crop(box).histogram()[0]
                    if empty and not layer:
                        whole = empty == (box[2] - box[0]) * (box[3] - box[1])
                        found.setdefault("cutout-empty" if whole else "cutout-missing", texture)
        return found


def default_uv(side, a, b):
    (x1, y1, z1), (x2, y2, z2) = a, b
    return {"down": (x1, 16 - z2, x2, 16 - z1), "up": (x1, z1, x2, z2), "north": (16 - x2, 16 - y2, 16 - x1, 16 - y1),
            "south": (x1, 16 - y2, x2, 16 - y1), "west": (z1, 16 - y2, z2, 16 - y1), "east": (16 - z2, 16 - y2, 16 - z1, 16 - y1)}[side]


def run(ctx):
    minecraft, create = find_jars()
    try:
        import PIL  # noqa: F401
    except ImportError:
        ctx.warn("cutout-skipped", "Pillow is not installed: not checked")
        return
    if not minecraft or not create:
        ctx.warn("cutout-skipped", "the Create or Minecraft jar is not there yet (run a build first): not checked")
        return
    assets = Assets(ctx, minecraft + create)
    text = {"cutout-missing": "shows see-through pixels of %s as black: no render_type",
            "cutout-glass": "shows %s as solid: render_type is not minecraft:translucent",
            "cutout-empty": "has a face with only see-through pixels of %s: wrong UVs"}
    for path in sorted((ASSETS / "blockstates").glob("*.json")):
        java_layer = any(rx.fullmatch(path.stem) for rx in JAVA_LAYER)
        seen = set()
        for ref in sorted(set(re.findall(r'"model": *"([^"]+)"', ctx.json_text(path)))):
            for finding, texture in assets.problems(ref).items():
                if finding not in seen and not (java_layer and finding != "cutout-glass"):
                    seen.add(finding)
                    ctx.error(finding, "%s: model %s %s" % (path.stem, ref, text[finding] % texture), file=path, key=path.stem)


if __name__ == "__main__":
    sys.exit(cli(NAME, run))
