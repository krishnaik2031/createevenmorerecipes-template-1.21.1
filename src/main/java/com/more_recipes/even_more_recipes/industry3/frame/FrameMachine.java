package com.more_recipes.even_more_recipes.industry3.frame;

import java.util.List;

/**
 * One expandable multiblock of Industry III: its controller, its two segment kinds (a BODY that adds throughput and a
 * SPECIAL that unlocks the key recipes) and its shape. Every kind has a block per {@link FrameTier} (Steel, Compressed, Cast Iron).
 */
public record FrameMachine(String id, String name, FrameShape shape, String bodyName, String specialName, String info) {

    /** Most runs of a recipe in one cycle without a Cast Iron segment (see {@link FrameTier#maxRuns()}). */
    public static final int MAX_RUNS = 64;

    public static final List<FrameMachine> ALL = List.of(
        new FrameMachine("coke_battery", "Coke Battery", FrameShape.LINE, "Coke Chamber", "Quench Car",
            "Extends the 3x3x3 Coke Oven idea into a line of chambers."),
        new FrameMachine("cracking_tower", "Cracking Tower", FrameShape.TOWER, "Reactor Section", "Catalyst Bed",
            "Stacked reactor sections break heavy oil into light fractions."),
        new FrameMachine("reverb_smelter", "Reverberatory Smelter", FrameShape.HALL, "Hearth", "Flux Hopper",
            "A wide hearth that smelts bulk charge into molten metal and slag."),
        new FrameMachine("float_glass_line", "Float Glass Line", FrameShape.LINE, "Tin Bath", "Annealing Lehr",
            "Molten glass floats along a tin bath into flat glass."),
        new FrameMachine("tunnel_kiln", "Tunnel Kiln", FrameShape.LINE, "Kiln Car", "Glaze Chamber",
            "A long kiln that fires clay goods in bulk."),
        new FrameMachine("evaporation_hall", "Evaporation Hall", FrameShape.HALL, "Brine Pan", "Solar Roof",
            "Shallow pans that evaporate brine into salt and minerals."),
        new FrameMachine("recovery_boiler", "Recovery Boiler", FrameShape.TOWER, "Furnace Drum", "Superheater",
            "A tall boiler that burns waste liquors and recovers their chemicals."),
        new FrameMachine("scrubber_tower", "Scrubber Tower", FrameShape.TOWER, "Packed Bed", "Mist Eliminator",
            "Washes waste gas into clean gas and recovered chemicals."),
        new FrameMachine("rotary_calciner", "Rotary Calciner", FrameShape.LINE, "Drum Section", "Burner Hood",
            "A long drum that roasts minerals into oxides."),
        new FrameMachine("pickling_line", "Pickling Line", FrameShape.LINE, "Acid Bath", "Rinse Tank",
            "A line of baths that descales and finishes metal."),
        new FrameMachine("sintering_hall", "Sintering Hall", FrameShape.HALL, "Sinter Strand", "Ignition Hood",
            "A wide strand that fuses fines into lumps."),
        new FrameMachine("fermentation_hall", "Fermentation Hall", FrameShape.HALL, "Fermenting Vat", "Aeration Rack",
            "Rows of vats that turn plant matter into alcohols and acids."),
        new FrameMachine("spray_dryer_tower", "Spray Dryer Tower", FrameShape.TOWER, "Drying Stage", "Atomizer Nozzle",
            "Sprays liquids into hot air so they fall as dry powders and pellets."),
        new FrameMachine("paper_mill_line", "Paper Mill Line", FrameShape.LINE, "Press Section", "Steam Dryer Can",
            "Cooks plant fibre into pulp, then presses and dries it into paper."),
        new FrameMachine("hydroponics_hall", "Hydroponics Hall", FrameShape.HALL, "Grow Bench", "Grow Lamp Rack",
            "Rows of benches that grow crops on fertilizer water, with no soil."),
        new FrameMachine("water_treatment_tower", "Water Treatment Tower", FrameShape.TOWER, "Treatment Stage", "Dosing Chamber",
            "Softens, filters, disinfects and condenses groundwater, rain, brine and geothermal steam."),
        // Fluid Expansion III chat 2 (Exotic Chemistry): syngas and synthetic fuels.
        new FrameMachine("gasifier", "Gasifier", FrameShape.TOWER, "Gasifier Shaft", "Oxygen Tuyere",
            "Cooks coal, coke, charcoal, wood and heavy residues with steam into Syngas."),
        new FrameMachine("fischer_tropsch_reactor", "Fischer-Tropsch Reactor", FrameShape.LINE, "Catalyst Tube Bundle", "Slurry Bed",
            "Grows Syngas, Producer Gas or Wood Gas over a hot catalyst into Synthetic Crude and water."));

    public static FrameMachine byId(String id) {
        for (FrameMachine machine : ALL)
            if (machine.id.equals(id))
                return machine;
        return null;
    }

    public String controllerId() {
        return id + "_controller";
    }

    public String bodyId(FrameTier tier) {
        return tier.prefix() + id + "_body";
    }

    public String specialId(FrameTier tier) {
        return tier.prefix() + id + "_special";
    }

    public String bodyId(boolean compressed) {
        return bodyId(compressed ? FrameTier.COMPRESSED : FrameTier.STEEL);
    }

    public String specialId(boolean compressed) {
        return specialId(compressed ? FrameTier.COMPRESSED : FrameTier.STEEL);
    }
}
