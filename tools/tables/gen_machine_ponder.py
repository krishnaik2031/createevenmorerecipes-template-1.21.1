#!/usr/bin/env python3
"""Standard machine Ponder scenes from one entry each (ponder_table.py; machines_table.py machines are included).

    python3 tools/tables/gen_machine_ponder.py

Writes workshop/ponder/scenes/GeneratedMachineScenes.java: one full scene method per machine (tools/gen_ponder_lang.py reads the
texts from the source, so they cannot come from a shared helper) plus their registration. When that file changed it also runs
gen_ponder_structures.py and gen_ponder_lang.py, which write the structures and the texts.
"""

import json
import subprocess
import sys
from types import SimpleNamespace

from tables_common import g, names, parse
from ponder_scenes import all_scenes
import ponder_power

JAVA = g.JAVA / "workshop/ponder/scenes/GeneratedMachineScenes.java"


def q(text):
    return json.dumps(text, ensure_ascii=False)


def camel(name):
    head, *rest = name.split("_")
    return head + "".join(w.capitalize() for w in rest)


def stack(spec):
    count, _, name = parse(spec)
    return 'item("%s", %d)' % (g.ref(name), count)


def fluid(spec):
    return 'fluid("%s", %d)' % (g.ref(spec[0]), spec[1])


def text(at, words, ticks=None, colour=None):
    ticks = ticks or max(60, 20 + len(words) * 4 // 5)
    colour = "\n            .colored(PonderPalette.%s)" % colour if colour else ""
    return """        scene.overlay().showText(%d)
            .attachKeyFrame()
            .placeNearTarget()%s
            .pointAt(%s)
            .text(%s);
        scene.idle(%d);
""" % (ticks, colour, at, q(words), ticks + 10)


def scene(s, blocks):
    uid, top, heat = s["id"], "util.vector().topOf(machinePos)", s.get("heat")
    y = 2 if heat else 1

    def shown(x, z):
        """A fluid tank, with the casing it stands on in a heated scene."""
        return "util.select().fromTo(%d, 1, %d, %d, %d, %d)" % (x, z, x, y, z)
    name = blocks["block.%s.%s" % (g.MOD, uid)]
    out = """    public static void %s(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("%s", %s);
        scene.configureBasePlate(0, 0, 5);
        scene.world().showSection(util.select().layer(0), Direction.UP);

        BlockPos machinePos = util.grid().at(1, @Y@, 2);
        Selection kinetics = util.select().position(1, @M@, 2).add(util.select().position(machinePos));

        scene.idle(10);
@H@        scene.world().showSection(util.select().position(machinePos), Direction.DOWN);
        scene.idle(10);
@T@        scene.world().setKineticSpeed(kinetics, 32);
""".replace("@Y@", str(y)).replace("@M@", "3" if heat else "0").replace("@H@", """        scene.world().showSection(util.select().position(1, 1, 2), Direction.DOWN);
        scene.idle(5);
""" if heat else "").replace("@T@", """        scene.world().showSection(util.select().position(1, 3, 2), Direction.DOWN);
        scene.idle(10);
""" if heat else "") % (camel(uid), uid, q(s["title"])) + text(top, s["intro"])
    if heat:
        out += "\n" + text("util.vector().blockSurface(util.grid().at(1, 1, 2), Direction.WEST)",
                           "The Extreme Blaze Burner below gives Ultra heat. Without it the machine waits." if heat == "ultra" else
                           "The Blaze Burner below gives the heat. Without enough of it the machine waits.")
    if s.get("cold"):
        out += """
        scene.world().showSection(util.select().position(0, %d, 2), Direction.EAST);
        scene.idle(10);
""" % y + text("util.vector().topOf(0, %d, 2)" % y, "A Cold Plate on any side gives the cold. Recipes say how cold it must be.")
    for key, var, z, pipe_z, side, words in (
            ("fluid", "supplyPos", 4, 3, "NORTH", "Pipe the fluid in from any side but %s." % ("the top" if heat else "the bottom")),
            ("second_fluid", "secondPos", 0, 1, "SOUTH", "The second fluid has a tank of its own inside.")):
        if not s.get(key):
            continue
        out += """
        BlockPos %s = util.grid().at(1, %d, %d);
        scene.world().showSection(%s, Direction.DOWN);
        WorkshopSceneKit.tank(scene, %s, %s);
        scene.idle(5);
        scene.world().showSection(util.select().position(1, %d, %d), Direction.%s);
        scene.idle(10);
""" % (var, y, z, shown(1, z), var, fluid(s[key]), y, pipe_z, side)
        if key == "fluid":
            out += "        WorkshopSceneKit.setInputFluid(scene, machinePos, %s);\n" % fluid(s[key])
        out += text("util.vector().centerOf(1, %d, %d)" % (y, pipe_z), words)
    if s["item"]:
        out += """
        scene.overlay().showControls(%s, Pointing.DOWN, 40).rightClick().withItem(%s);
        scene.idle(10);
        WorkshopSceneKit.input(scene, machinePos, 0, %s);
        WorkshopSceneKit.machineState(scene, machinePos, State.RUNNING);
""" % (top, stack(s["item"]), stack(s["item"])) + text(top, "Click it with items, %sor feed it with belts, funnels and arms." % ("" if heat else "drop them on top, "))
    else:
        out += "        WorkshopSceneKit.machineState(scene, machinePos, State.RUNNING);\n        scene.idle(20);\n"
    if s["result"]:
        out += """
        WorkshopSceneKit.output(scene, machinePos, 0, %s);
        scene.overlay().showControls(util.vector().blockSurface(machinePos, Direction.WEST), Pointing.LEFT, 40).withItem(%s);
        scene.idle(10);
""" % (stack(s["result"]), stack(s["result"])) + text("util.vector().blockSurface(machinePos, Direction.WEST)",
                                                        "Take the results with an empty hand, or pull them out with funnels and arms.")
    if s["fluid_result"]:
        out += """
        BlockPos drainPos = util.grid().at(3, %d, 2);
        scene.world().showSection(util.select().position(2, %d, 2), Direction.WEST);
        scene.idle(5);
        scene.world().showSection(%s, Direction.DOWN);
        scene.idle(10);
        WorkshopSceneKit.tank(scene, drainPos, %s);
""" % (y, y, shown(3, 2), fluid(s["fluid_result"])) + text("util.vector().centerOf(2, %d, 2)" % y, "The fluid it makes waits in a tank inside: pipe it out.")
    out += "\n" + text(top, "Recipe times are counted at 16 RPM: faster shafts work faster. It needs %g stress units per RPM." % s["stress"],
                       colour="FAST")
    for words in s.get("extra") or ():
        out += "\n" + text(top, words)
    compressed = "compressed_" + uid
    if s.get("compressed") is not False:
        if "block.%s.%s" % (g.MOD, compressed) not in blocks:
            sys.exit("%s has no Compressed version: set \"compressed\": False" % uid)
        out += """
        scene.world().setBlock(machinePos, block("%s").defaultBlockState(), true);
        scene.world().setKineticSpeed(kinetics, 32);
        WorkshopSceneKit.machineState(scene, machinePos, State.RUNNING);
        scene.idle(10);
""" % g.ref(compressed) + text(top, s.get("compressed") or "The Compressed %s works twice as fast on bigger batches, for 8x the stress." % name)
    return out + "        scene.markAsFinished();\n    }\n"


def java(scenes):
    others = ponder_power.scenes(SimpleNamespace(q=q, text=text, stack=stack, fluid=fluid, ref=g.ref))
    if not scenes and not others:
        return """package com.more_recipes.even_more_recipes.workshop.ponder.scenes;

import net.createmod.ponder.api.registration.PonderSceneRegistrationHelper;
import net.minecraft.resources.ResourceLocation;

/** Generated by tools/tables/gen_machine_ponder.py: never edit by hand, see tools/tables/ponder_table.py. */
public final class GeneratedMachineScenes {

    /** Every machine with a scene here, for the Workshop tag. */
    public static final String[] ITEMS = {};

    private GeneratedMachineScenes() {}

    public static void register(PonderSceneRegistrationHelper<ResourceLocation> helper, ResourceLocation tag) {}
}
"""
    blocks, ids, boards = names(), [], []
    for s in scenes:
        if "block.%s.%s" % (g.MOD, s["id"]) not in blocks:
            sys.exit("%s: no such block (its name is not in en_us.json)" % s["id"])
        mine = [s["id"]] + (["compressed_" + s["id"]] if s.get("compressed") is not False else [])
        ids += mine
        boards.append("        helper.forComponents(%s)\n            .addStoryBoard(\"%s\", GeneratedMachineScenes::%s, "
                      "AllCreatePonderTags.KINETIC_APPLIANCES, tag);" % (", ".join('id("%s")' % i for i in mine), s["id"], camel(s["id"])))
    for method, mine, structure, category, _ in others:
        if set(mine) & set(ids):
            sys.exit("%s has two Ponder entries" % structure)
        ids += mine
        boards.append("        helper.forComponents(%s)\n            .addStoryBoard(\"%s\", GeneratedMachineScenes::%s, "
                      "AllCreatePonderTags.%s, tag);" % (", ".join('id("%s")' % i for i in mine), structure, method, category))
    methods = "\n".join([scene(s, blocks) for s in scenes] + [o[4] for o in others])
    helpers = ""
    if "item(" in methods:
        helpers += """
    private static ItemStack item(String id, int count) {
        return new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.parse(id)), count);
    }
"""
    if "fluid(\"" in methods:
        helpers += """
    private static FluidStack fluid(String id, int amount) {
        return new FluidStack(BuiltInRegistries.FLUID.get(ResourceLocation.parse(id)), amount);
    }
"""
    if "block(\"" in methods:
        helpers += """
    private static Block block(String id) {
        return BuiltInRegistries.BLOCK.get(ResourceLocation.parse(id));
    }
"""
    pick = [("ItemStack item(", "net.minecraft.world.item.ItemStack"), ("Block block(", "net.minecraft.world.level.block.Block"),
            ("FluidStack fluid(", "net.neoforged.neoforge.fluids.FluidStack")]
    late = [name for mark, name in pick if mark in helpers]
    pointing = "import net.createmod.catnip.math.Pointing;\n" if "Pointing." in methods else ""
    state = "import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachineBlockEntity.State;\n" if "State." in methods else ""
    late = [name for mark, name in (("BlockStateProperties.", "net.minecraft.world.level.block.state.properties.BlockStateProperties"),
                                    ("EntityType.", "net.minecraft.world.entity.EntityType"),
                                    ("Zombie ", "net.minecraft.world.entity.monster.Zombie")) if mark in methods] + late
    registries = "import net.minecraft.core.registries.BuiltInRegistries;\n" if helpers else ""
    return """package com.more_recipes.even_more_recipes.workshop.ponder.scenes;

import com.more_recipes.even_more_recipes.kinetic.ponder.KineticPonder;
%simport com.simibubi.create.foundation.ponder.CreateSceneBuilder;
import com.simibubi.create.infrastructure.ponder.AllCreatePonderTags;

%simport net.createmod.ponder.api.PonderPalette;
import net.createmod.ponder.api.registration.PonderSceneRegistrationHelper;
import net.createmod.ponder.api.scene.SceneBuilder;
import net.createmod.ponder.api.scene.SceneBuildingUtil;
import net.createmod.ponder.api.scene.Selection;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
%simport net.minecraft.resources.ResourceLocation;
%s
/** Generated by tools/tables/gen_machine_ponder.py: never edit by hand, see tools/tables/ponder_table.py. */
public final class GeneratedMachineScenes {

    /** Every machine with a scene here, for the Workshop tag. */
    public static final String[] ITEMS = {
%s
    };

    private GeneratedMachineScenes() {}

    public static void register(PonderSceneRegistrationHelper<ResourceLocation> helper, ResourceLocation tag) {
%s
    }

    private static ResourceLocation id(String path) {
        return KineticPonder.id(path);
    }
%s
%s}
""" % (state, pointing, registries, "".join("import %s;\n" % i for i in late), "\n".join('        "%s",' % i for i in ids), "\n".join(boards),
       helpers, methods)


def main():
    scenes = all_scenes()
    source = java(scenes)
    before = JAVA.read_text(encoding="utf-8") if JAVA.exists() else None
    if source != before:
        JAVA.write_text(source, encoding="utf-8")
        for script in ("gen_ponder_structures.py", "gen_ponder_lang.py"):
            subprocess.run([sys.executable, str(g.TOOLS / script)], check=True)
    print("%d machine scenes, %d generator and sensor blocks" % (len(scenes), len(ponder_power.scene_ids())))


if __name__ == "__main__":
    main()
