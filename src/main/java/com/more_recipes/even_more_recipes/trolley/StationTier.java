package com.more_recipes.even_more_recipes.trolley;

/** The faster Loading Stations: ticks between two working rounds and stacks moved per round (the plain station: 10 ticks, 1 stack). */
public enum StationTier {
    BRONZE(8, 2),
    STEEL(6, 4),
    TITANIUM(4, 8);

    public final int interval;
    public final int stacks;

    StationTier(int interval, int stacks) {
        this.interval = interval;
        this.stacks = stacks;
    }
}
