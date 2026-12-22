package com.more_recipes.even_more_recipes.travel.launch;

/** Numbers of the two Launch Cannons; copied by hand into tools/travel/gen_travel_chat5.py's lang text. */
public enum CannonTier {
    STANDARD(96, 1.5, 8),
    COMPRESSED(384, 3, 16);

    public static final float MIN_RPM = 16;
    public static final float RPM_PER_SPEED = 64;

    /** Blocks, straight line. */
    public final double range;
    /** Blocks per tick along the ground. */
    public final double maxSpeed;
    public final double stress;

    CannonTier(double range, double maxSpeed, double stress) {
        this.range = range;
        this.maxSpeed = maxSpeed;
        this.stress = stress;
    }

    public double speed(float rpm) {
        return Math.min(maxSpeed, Math.max(0.5, Math.abs(rpm) / RPM_PER_SPEED));
    }
}
