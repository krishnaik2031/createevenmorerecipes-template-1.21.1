package com.more_recipes.even_more_recipes.travel;

/** The rider seats and their top speed in blocks per tick; the route's slowest Overhead Rail caps it as well. */
public enum SeatTier {
    TROLLEY("trolley_seat", 1.0f),
    EXPRESS("express_seat", 2.0f),
    TITANIUM("titanium_seat", 4.0f);

    public final String id;
    public final float speed;

    SeatTier(String id, float speed) {
        this.id = id;
        this.speed = speed;
    }
}
