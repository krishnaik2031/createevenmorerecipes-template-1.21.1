package com.more_recipes.even_more_recipes.logext.ponder.scenes;

import com.simibubi.create.foundation.ponder.CreateSceneBuilder;
import net.createmod.ponder.api.scene.SceneBuilder;
import net.createmod.ponder.api.scene.SceneBuildingUtil;
import net.createmod.ponder.api.scene.Selection;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;

/** The Away Factory: docks, survey, measuring and the trip. */
public final class AwayScenes {
    private AwayScenes() {}

    public static void ledger(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("away_factory/ledger", "The Away Factory");
        scene.configureBasePlate(0, 0, 7);
        scene.showBasePlate();

        BlockPos mill = util.grid().at(3, 1, 2);
        BlockPos input = util.grid().at(2, 1, 2);
        BlockPos output = util.grid().at(4, 1, 2);
        BlockPos ledger = util.grid().at(3, 1, 4);

        scene.idle(5);
        scene.world().showSection(util.select().position(mill), Direction.DOWN);
        scene.idle(10);
        scene.overlay().showText(90)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(mill))
            .text("Machines stop when their chunks unload. A Factory Ledger pays for that time afterwards.");
        scene.idle(100);

        Selection storages = util.select().position(1, 1, 2).add(util.select().position(5, 1, 2));
        scene.world().showSection(storages, Direction.DOWN);
        scene.world().showSection(util.select().position(input).add(util.select().position(output)), Direction.DOWN);
        scene.idle(15);
        scene.overlay().showText(100)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(input))
            .text("An Input Dock and an Output Dock sit on the storage the factory takes from and fills.");
        scene.idle(110);

        scene.world().showSection(util.select().position(ledger), Direction.NORTH);
        scene.idle(10);
        scene.overlay().showText(110)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(ledger))
            .text("Place the Ledger by hand. With the Survey Tool, click it, then two corners around the factory, then each dock.");
        scene.idle(120);

        scene.overlay().showText(100)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().centerOf(ledger))
            .text("An empty hand starts measuring. Keep the factory loaded and running for 6 minutes.");
        scene.idle(110);

        scene.overlay().showText(120)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().topOf(output))
            .text("Once you were away, it takes real inputs and fills the outputs, at part of the measured speed. Only recipes of your machines count.");
        scene.idle(130);

        scene.overlay().showText(100)
            .attachKeyFrame()
            .placeNearTarget()
            .pointAt(util.vector().centerOf(ledger))
            .text("Upgrades lengthen trips or raise the speed. A comparator or Display Link can read the Ledger.");
        scene.idle(110);
        scene.markAsFinished();
    }
}
