package com.more_recipes.even_more_recipes.travel;

/** The rider seats and their top speed in blocks per tick; the route's slowest Overhead Rail caps it as well. */
public enum SeatTier {
    TROLLEY("trolley_seat", 1.0f, 1),
    EXPRESS("express_seat", 2.0f, 1),
    TITANIUM("titanium_seat", 4.0f, 1),
    TANDEM("tandem_seat", 1.5f, 2);

    public final String id;
    public final float speed;

    /** Riders it carries. */
    public final int riders;

    SeatTier(String id, float speed, int riders) {
        this.id = id;
        this.speed = speed;
        this.riders = riders;
    }
}
