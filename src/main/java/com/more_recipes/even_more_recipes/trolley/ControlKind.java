package com.more_recipes.even_more_recipes.trolley;

/** What a {@link RailControlBlock} does to the trolleys that run through it. */
public enum ControlKind {
    /** Holds a trolley while powered, and keeps trolleys {@value Trolleys#HEADWAY} ticks apart. */
    SIGNAL,
    /** Powered: adds {@value Trolleys#BOOST} blocks per tick to a passing trolley (up to the rail's cap). */
    BOOSTER,
    /** Slows a passing trolley to {@value Trolleys#BRAKE_SPEED} blocks per tick; redstone releases it. */
    BRAKE,
    /** Counts the trolleys and gives a redstone pulse for each. */
    DETECTOR,
    /** Reads how full a passing trolley is: comparator output for {@value Trolleys#FILL_HOLD} ticks, holds nothing. */
    FILL
}
