package com.more_recipes.even_more_recipes.zztest;

import com.more_recipes.even_more_recipes.util.BlockKit;
import com.more_recipes.even_more_recipes.util.device.KineticDevice;
import com.more_recipes.even_more_recipes.util.device.KineticDeviceBlock;
import com.more_recipes.even_more_recipes.workshop.machine.WorkshopMachines;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.MapColor;

/** Temporary: proves the twin template. */
public class ZzDevice extends KineticDevice {

    public static final BlockKit<KineticDeviceBlock<ZzDevice>, ZzDevice> KIT = BlockKit
        .block("zz_device", p -> new KineticDeviceBlock<>(p, ZzDevice.class, () -> ZzDevice.KIT.type()),
            WorkshopMachines.properties(MapColor.METAL))
        .<ZzDevice>entity(ZzDevice::new).stress(4).device().twins().tab();

    public ZzDevice(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
        parts.input("zz", 1000, fluid -> true);
    }

    public static void init() {}
}
