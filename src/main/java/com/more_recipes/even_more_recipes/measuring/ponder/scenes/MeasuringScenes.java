package com.more_recipes.even_more_recipes.measuring.ponder.scenes;

import com.more_recipes.even_more_recipes.measuring.InstrumentBlock;
import com.more_recipes.even_more_recipes.measuring.Measuring;
import com.more_recipes.even_more_recipes.measuring.panel.Panels;
import com.simibubi.create.foundation.ponder.CreateSceneBuilder;

import net.createmod.catnip.math.Pointing;
import net.createmod.ponder.api.PonderPalette;
import net.createmod.ponder.api.scene.SceneBuilder;
import net.createmod.ponder.api.scene.SceneBuildingUtil;
import net.createmod.ponder.api.scene.Selection;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.RedstoneLampBlock;

/** One scene per instrument ({@code measuring/instrument}) and per wall panel ({@code measuring/panel}). */
public final class MeasuringScenes {

    private MeasuringScenes() {}

    /** Shows the shaft line with {@code instrument} in the middle and returns its position. */
    private static BlockPos line(CreateSceneBuilder scene, SceneBuildingUtil util, Measuring.Instrument instrument) {
        scene.configureBasePlate(0, 0, 5);
        scene.world().showSection(util.select().layer(0), Direction.UP);
        BlockPos pos = util.grid().at(2, 1, 2);
        scene.world().setBlock(pos, instrument.block().get().defaultBlockState()
            .setValue(InstrumentBlock.AXIS, Direction.Axis.X), false);
        scene.idle(5);
        Selection shafts = util.select().fromTo(0, 1, 2, 4, 1, 2);
        scene.world().showSection(shafts, Direction.DOWN);
        scene.world().setKineticSpeed(shafts, 32);
        scene.idle(15);
        return pos;
    }

    /** The lamp beside the instrument, lit. */
    private static void lamp(CreateSceneBuilder scene, SceneBuildingUtil util) {
        BlockPos lampPos = util.grid().at(2, 1, 1);
        scene.world().showSection(util.select().position(lampPos), Direction.SOUTH);
        scene.idle(10);
        scene.world().modifyBlock(lampPos, state -> state.setValue(RedstoneLampBlock.LIT, true), false);
    }

    public static void tachometer(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("tachometer", "Reading Speed with the Tachometer");
        BlockPos pos = line(scene, util, Measuring.TACHOMETER);
        scene.overlay().showText(80).attachKeyFrame().placeNearTarget().pointAt(util.vector().topOf(pos))
            .text("The Tachometer sits on a shaft and shows its speed on a large dial.");
        scene.idle(90);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget()
            .pointAt(util.vector().blockSurface(pos, Direction.NORTH))
            .text("Click a face to set the full scale of the dial, from 16 to 256 RPM.");
        scene.idle(100);
        scene.markAsFinished();
    }

    public static void speedSwitch(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("speed_switch", "Switching on Speed");
        BlockPos pos = line(scene, util, Measuring.SPEED_SWITCH);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget().pointAt(util.vector().topOf(pos))
            .text("Set the two ends of an RPM band on the Speed Switch.");
        scene.idle(100);
        lamp(scene, util);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget().colored(PonderPalette.RED)
            .pointAt(util.vector().blockSurface(pos, Direction.NORTH))
            .text("While the shaft turns inside the band it gives a redstone signal.");
        scene.idle(100);
        scene.markAsFinished();
    }

    public static void stressSwitch(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("stress_switch", "Shedding Load with the Stress Switch");
        BlockPos pos = line(scene, util, Measuring.STRESS_SWITCH);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget().pointAt(util.vector().topOf(pos))
            .text("The Stress Switch watches the usage of the whole network.");
        scene.idle(100);
        lamp(scene, util);
        scene.overlay().showText(110).attachKeyFrame().placeNearTarget().colored(PonderPalette.RED)
            .pointAt(util.vector().blockSurface(pos, Direction.NORTH))
            .text("It turns on at the upper mark and only turns off again at the lower one, so the signal never flickers.");
        scene.idle(120);
        scene.markAsFinished();
    }

    public static void loadMeter(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("load_meter", "Checking Spare Stress with the Load Meter");
        BlockPos pos = line(scene, util, Measuring.LOAD_METER);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget().pointAt(util.vector().topOf(pos))
            .text("The Load Meter shows how much stress capacity is still free.");
        scene.idle(100);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget().colored(PonderPalette.MEDIUM)
            .pointAt(util.vector().blockSurface(pos, Direction.NORTH))
            .text("A comparator reads the free share of the capacity.");
        scene.idle(100);
        scene.markAsFinished();
    }

    public static void powerMeter(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("power_meter", "Metering Stress over Time");
        BlockPos pos = line(scene, util, Measuring.POWER_METER);
        scene.overlay().showText(100).attachKeyFrame().placeNearTarget().pointAt(util.vector().topOf(pos))
            .text("The Power Meter counts the stress used and offered, in SU-minutes.");
        scene.idle(110);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget()
            .pointAt(util.vector().blockSurface(pos, Direction.NORTH))
            .text("Sneak and click it with an empty hand to start over.");
        scene.idle(100);
        scene.markAsFinished();
    }

    public static void overstressAlarm(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("overstress_alarm", "Catching Overstress");
        BlockPos pos = line(scene, util, Measuring.OVERSTRESS_ALARM);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget().pointAt(util.vector().topOf(pos))
            .text("The Overstress Alarm waits for its network to be overloaded.");
        scene.idle(100);
        scene.world().setKineticSpeed(util.select().fromTo(0, 1, 2, 4, 1, 2), 0);
        scene.effects().indicateRedstone(pos);
        lamp(scene, util);
        scene.overlay().showText(110).attachKeyFrame().placeNearTarget().colored(PonderPalette.RED)
            .pointAt(util.vector().blockSurface(pos, Direction.NORTH))
            .text("Then it lights, rings, gives a redstone signal and remembers when it happened.");
        scene.idle(120);
        scene.markAsFinished();
    }

    /** Shows the wall with {@code count} of {@code panel} on it and returns the leftmost one's position. */
    private static BlockPos wall(CreateSceneBuilder scene, SceneBuildingUtil util, Panels.Panel panel, int count) {
        scene.configureBasePlate(0, 0, 5);
        scene.world().showSection(util.select().layer(0), Direction.UP);
        scene.idle(5);
        scene.world().showSection(util.select().fromTo(0, 1, 3, 4, 2, 3), Direction.DOWN);
        BlockPos pos = util.grid().at(count > 1 ? 3 : 2, 1, 2);
        for (int i = 0; i < count; i++) {
            scene.world().setBlock(pos.west(i), panel.block().get().defaultBlockState(), false);
            scene.world().showSection(util.select().position(pos.west(i)), Direction.SOUTH);
        }
        scene.idle(15);
        return pos;
    }

    private static void panelScene(SceneBuilder builder, SceneBuildingUtil util, Panels.Panel panel, int count,
                                   String title, String first, String second) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title(panel.item().getId().getPath(), title);
        BlockPos pos = wall(scene, util, panel, count);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget().pointAt(util.vector().topOf(pos))
            .text(first);
        scene.idle(100);
        scene.overlay().showControls(util.vector().blockSurface(pos, Direction.NORTH), Pointing.RIGHT, 60)
            .rightClick().withItem(new ItemStack(Panels.CALIBRATION_KEY.get()));
        scene.overlay().showText(100).attachKeyFrame().placeNearTarget().colored(PonderPalette.MEDIUM)
            .pointAt(util.vector().blockSurface(pos, Direction.NORTH)).text(second);
        scene.idle(110);
        scene.markAsFinished();
    }

    public static void peakHoldDial(SceneBuilder builder, SceneBuildingUtil util) {
        CreateSceneBuilder scene = new CreateSceneBuilder(builder);
        scene.title("peak_hold_dial", "Holding Peaks");
        BlockPos pos = wall(scene, util, Panels.PEAK_HOLD_DIAL, 1);
        scene.overlay().showText(90).attachKeyFrame().placeNearTarget().pointAt(util.vector().topOf(pos))
            .text("The Peak Hold Dial reads the signal of the block behind it.");
        scene.idle(100);
        scene.overlay().showText(100).attachKeyFrame().placeNearTarget().colored(PonderPalette.MEDIUM)
            .pointAt(util.vector().blockSurface(pos, Direction.NORTH))
            .text("Two marks keep the lowest and highest it has seen. An empty hand clears them.");
        scene.idle(110);
        scene.markAsFinished();
    }

    public static void instrumentPanel(SceneBuilder builder, SceneBuildingUtil util) {
        panelScene(builder, util, Panels.INSTRUMENT_PANEL, 1, "One Wall, Four Readings",
            "The Instrument Panel shows up to four readings at once.",
            "Pick up a source with the Calibration Key, then click a quarter of the panel.");
    }

    public static void bigDigitDisplay(SceneBuilder builder, SceneBuildingUtil util) {
        panelScene(builder, util, Panels.BIG_DIGIT_DISPLAY, 3, "Numbers Across the Room",
            "Big Digit Displays side by side join into one wide number.",
            "Link any one of them with the Calibration Key.");
    }

    public static void annunciator(SceneBuilder builder, SceneBuildingUtil util) {
        panelScene(builder, util, Panels.ANNUNCIATOR, 1, "Eight Warnings at a Glance",
            "The Annunciator has eight named lamps that light while their sources signal.",
            "Link each lamp with the Calibration Key. Sneak-click it to name it.");
    }

    public static void remoteDial(SceneBuilder builder, SceneBuildingUtil util) {
        panelScene(builder, util, Panels.REMOTE_DIAL, 1, "Reading from Afar",
            "The Remote Dial copies another instrument, however far away it is.",
            "Carry the source to it with the Calibration Key.");
    }
}
