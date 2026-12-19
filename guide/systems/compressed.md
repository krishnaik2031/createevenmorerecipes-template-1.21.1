# Compressed machines

Compressed Spout/Item Drain, compressed kinetic machines, the Supercompressed tier above them and Ultra Glue. Moved verbatim from CLAUDE.md's "Cross-file systems" section; keep it up to date when changing these systems.

## Compressed Spout / Item Drain

**Compressed Spout / Item Drain** (`compressed_spout/`, `compressed_drain/`): subclass Create's block entities. `addBehaviours` (which runs inside the super constructor, so fields it sets must have no initialiser) raises the capacity of Create's `SmartFluidTankBehaviour` and, for the drain, swaps in a `DirectBeltInputBehaviour` that accepts a whole stack. Whole-stack processing overrides `whenItemHeld` / `continueProcessing`, calling Create's per-item `FillingBySpout` / `GenericItemEmptying` in a loop. `compat/jei/` adds them as catalysts to Create's JEI categories.

## Compressed kinetic machines

**Compressed kinetic machines** (`compressed_kinetics/`): a tier above Create's machines.
- Material ladder (the sheet block in each recipe): generators (Water Wheel, Windmill Bearing) Iron; early processing (Millstone, Press, Spout, Item Drain) Bronze; mid (Mixer, Deployer, Crushing Wheel, Centrifuge) Steel; logistics (Packager, Frogport) Brass; Compressed Parallel Blazesteel. The Compressed fluid set keeps Copper because Copper is its material tier. The Bronze- and Steel-graded machines (Millstone, Press, Spout, Item Drain, Mixer, Deployer, Crushing Wheel) also take a Thermal Mechanism; the Compressed Centrifuge gets it through its Centrifuge.
- Processing machines (Millstone, Press, Mixer, Deployer, Crushing Wheel) use 8x the stress, run faster (`SPEED_MULTIPLIER` in each block entity), and work on whole stacks (press/mixer: up to `BasinBatches.BATCHES` basin recipes per cycle).
- Generators (Water Wheel, Windmill Bearing) spin at Create's speed with `CAPACITY_MULTIPLIER` (4x) the stress capacity. They reuse Create's block entity classes under our own types.
- Mixins: `BeltDeployerCallbacksMixin` sends belt deploys of any `CompressedMachine` (see Compressed Parallel machines) to `BulkDeploying.activate`. `CrushingWheelControllerBlockEntityMixin` rolls boosted bonus-output chances. `ContraptionMixin` treats our windmill bearing like Create's when a contraption moves it.
- Compressed Crushing Wheels place their own invisible controller block, `compressed_crushing_wheel_controller`.
- `CompressedArmPoints` registers Mechanical Arm interaction types for our blocks, because Create's types match its own blocks by name.
- Recoloured moving parts are partials in `CompressedKineticPartials`, drawn by our own renderer/visual copies. The Deployer and Windmill Bearing use Create's renderers, so their moving parts keep Create's colours.

## Ultra Glue

**Ultra Glue**: a plain `SuperGlueItem` registered with 20x Create's durability (99). Create's glue code mostly tests `instanceof SuperGlueItem`, so it works unchanged. The two places that test `AllItems.SUPER_GLUE.isIn` (off-hand glue on block place, sticky chassis sides) are widened by `SuperGlueHandlerMixin` and `AbstractChassisBlockMixin`. Schematic requirements still name Super Glue.

## Fluid Expansion Compressed machines (F10a)

Compressed Fermentation Vat, Dip Tank, Pyrolysis Retort, Chemical Reactor, Electrolyzer and Polymerizer (`fluids/<machine>/`, Bronze / Cast Iron / Steel graded sheet block plus Thermal or Chemical Mechanism). 2x speed, 8x tanks, 8x stress on the kinetic ones, up to 16 runs on the Retort, Reactor and Electrolyzer. Details and numbers in `guide/systems/fluid-expansion.md` ("Machine tiers (F10)"); assets from `tools/fluids/gen_compressed_fluids.py`.

## Supercompressed tier (update in progress: chat 1 of 4-5 built)

A third tier: the upgrade of a Compressed machine that has no further tier of its own. Plan and split in the memory file `supercompressed-plan`; chat 1 (this section) holds the foundation and the kinetic pilot.

- **Ladder** (by the sheet block of the Compressed recipe): Bronze-graded Compressed machines upgrade with **Titanium** Sheet Blocks, Steel-graded ones with **Blazesteel** Sheet Blocks. Cast Iron-graded ones wait for a new metal, Fortified Steel (optional chat 5; `CAST_IRON` in `tools/check_supercompressed.py`). Not upgraded: the tiered fluid sets, and the Press / Mixer / Deployer / Trip Hammer (they have the Compressed Parallel line) and the Steam Hammer (`NO_CHANGE` there).
- **Stats, relative to the Compressed machine** (`CompressionTier.SUPER_*`): 4x stress, 4x tanks, 2x slots, 1.5x speed, 2x batch. A stat that a machine cannot show stays out of its tooltip (the Millstone's single input stack caps its batch at 64, so it only gets the speed and stress).
- **Built (chat 1)**, all in `supercompressed/`, each a subclass of the Compressed block / block entity under its own `BlockEntityType` (`Supercompressed` holds the registry and the hooks: `init`, `commonSetup`, `registerCapabilities`, `tabItems`; client side `supercompressed/client/SupercompressedClient`): Millstone (6x Create's speed, 32x stress), Spout (40,000 mB, fills 1.5x faster), Item Drain (64,000 mB, 1.5x faster), Crushing Wheel (3x speed, 32x stress, bonus-output chances close 3/4 of the way to 100% instead of 1/2). Spout and Drain get their speed by taking one extra tick off Create's timer every other tick (never the last 6); the Millstone and the controller use the `speedMultiplier()` hooks of the Compressed classes.
- **Foundation:** `compressed_kinetics/CompressionTier` (NONE / COMPRESSED / SUPER, the factors, `displayName`, `addGoggleLine`) and `CompressedMachine.compressionTier()` (default from `isCompressed()`). `isCompressed()` stays true for Supercompressed machines, so every mixin that tests it keeps working. The Compressed Millstone, Spout, Item Drain and Crushing Wheel block entities now implement `CompressedMachine` and show a "Tier: ..." goggles line (`CompressedCrushingWheelBlockEntity` is new for that). Machines still to come add the line the same way.
- **Crushing Wheel pairs:** `CompressedCrushingWheelBlock` and its controller take their partner block from `wheelBlock()` / `controllerBlock()`, so a Supercompressed wheel pairs only with another Supercompressed wheel through its own invisible `supercompressed_crushing_wheel_controller`. `CrushingWheelControllerBlockEntityMixin` reads the controller's `boostChances` (instance method, `chanceShare()` 1/2 or 3/4).
- **Generator** `tools/supercompressed/gen_supercompressed.py` (needs Pillow; add a machine to `MACHINES`, rerun): blockstate, block and item models (renamed copies of the Compressed ones), recoloured textures `textures/block/supercompressed/<line>/` (copper-red pixels mapped by brightness onto the line's metal ramp; greys and glass stay), loot table, crafting recipe (Compressed machine in the centre, four sheet blocks of the line's metal, the mechanism of the Compressed recipe, so the Thermal gate is kept), `mineable/pickaxe` entries, the `kinetic/supercompressed_machines` advancement and the lang block. The tooltip numbers are copied from the Java constants: change them together.
- **Check:** `tools/check_supercompressed.py` (in `check_all`) fails when a Bronze/Steel-graded Compressed machine has no Supercompressed sibling and is not in its `PENDING` / `NO_CHANGE` / `CAST_IRON` list, when a listed machine already has one, or when a Supercompressed recipe is not (Compressed machine + four sheet blocks of the right line + the same mechanism). Delete a name from `PENDING` when its sibling lands.
- **Also done in chat 1:** JEI catalysts for the four machines. Left for the later chats: Mechanical Arm points (`CompressedArmPoints`), JEI info page, Ponder tier-ladder scene, extras.
