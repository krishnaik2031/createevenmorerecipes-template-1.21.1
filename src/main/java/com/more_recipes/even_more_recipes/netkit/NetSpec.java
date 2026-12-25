package com.more_recipes.even_more_recipes.netkit;

/** A network of conduits and ports: what it carries, how much and how far. */
public record NetSpec(Carries carries, int rate, int reach) {

    public enum Carries {
        ITEMS, FLUID, REDSTONE
    }
}
