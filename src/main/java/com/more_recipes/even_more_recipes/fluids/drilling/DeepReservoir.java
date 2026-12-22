package com.more_recipes.even_more_recipes.fluids.drilling;

import com.more_recipes.even_more_recipes.fluids.crude.OilDeposit;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

/**
 * Oil Expansion chat 1: the deep oil under one chunk and how far a well has been drilled there. {@code capacityBuckets} 0
 * means no deep reservoir ({@code drilled} is still kept: a well can be drilled into a shallow deposit). {@code depth} is
 * in metres, {@code pressureBar} in bar (only shown for now).
 */
public record DeepReservoir(int capacityBuckets, long remainingMb, int depth, int pressureBar, boolean sour, float richness,
                            int drilled) {

    public static final DeepReservoir NONE = new DeepReservoir(0, 0, 0, 0, false, 1f, 0);

    public static final Codec<DeepReservoir> CODEC = RecordCodecBuilder.create(i -> i.group(
        Codec.INT.fieldOf("capacity").forGetter(DeepReservoir::capacityBuckets),
        Codec.LONG.fieldOf("remaining").forGetter(DeepReservoir::remainingMb),
        Codec.INT.fieldOf("depth").forGetter(DeepReservoir::depth),
        Codec.INT.fieldOf("pressure").forGetter(DeepReservoir::pressureBar),
        Codec.BOOL.fieldOf("sour").forGetter(DeepReservoir::sour),
        Codec.FLOAT.fieldOf("richness").forGetter(DeepReservoir::richness),
        Codec.INT.optionalFieldOf("drilled", 0).forGetter(DeepReservoir::drilled)).apply(i, DeepReservoir::new));

    public boolean exists() {
        return capacityBuckets > 0;
    }

    /** True once a well reaches the reservoir. */
    public boolean accessible() {
        return exists() && drilled >= depth;
    }

    public DeepReservoir withRemaining(long remaining) {
        return new DeepReservoir(capacityBuckets, remaining, depth, pressureBar, sour, richness, drilled);
    }

    public DeepReservoir withDrilled(int metres) {
        return new DeepReservoir(capacityBuckets, remainingMb, depth, pressureBar, sour, richness, metres);
    }

    /** The reservoir in the form the Pumpjack and the goggles use. */
    public OilDeposit asDeposit() {
        return new OilDeposit(capacityBuckets, remainingMb, sour, richness);
    }
}
