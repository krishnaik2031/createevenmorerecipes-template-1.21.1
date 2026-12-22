package com.more_recipes.even_more_recipes.travel.rope;

/** The four ropeway carriers. Speeds in blocks per tick; numbers are copied into the lang text by the generator. */
public enum CarrierTier {
    CHAIRLIFT("chairlift", 0.5f, 1, false),
    GONDOLA("gondola", 0.6f, 4, false),
    CARGO_BUCKET("cargo_bucket", 0.75f, 0, false),
    EXPRESS("express_gondola", 1.5f, 4, true);

    public static final float MIN_RPM = 16;
    public static final float RPM_PER_SPEED = 64;

    public final String id;
    public final float maxSpeed;
    public final int seats;
    public final boolean steelOnly;

    CarrierTier(String id, float maxSpeed, int seats, boolean steelOnly) {
        this.id = id;
        this.maxSpeed = maxSpeed;
        this.seats = seats;
        this.steelOnly = steelOnly;
    }

    public float speed(float rpm) {
        float abs = Math.abs(rpm);
        return abs < MIN_RPM ? 0 : Math.min(maxSpeed, abs / RPM_PER_SPEED);
    }
}
