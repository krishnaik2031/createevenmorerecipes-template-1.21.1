# Architecture (full text)

Moved verbatim from CLAUDE.md (GEMINI.md points here too), which keep the extension pattern and the mixin warnings. Read it before touching registration, client setup, renderers, mixins or JEI.

## Registration
Plain `DeferredRegister` (not Registrate) in `CreateEvenMoreRecipes.java`: blocks, items, block entity types, creative tab entries (Create's base tab). Things Create does through Registrate `onRegister` hooks must be done by hand in `commonSetup` inside `enqueueWork`: `BlockStressValues.IMPACTS/CAPACITIES/RPM`, `BoilerHeater.REGISTRY`, `MountedFluidStorageType.REGISTRY`, `MovementBehaviour.REGISTRY`, `DisplaySource.BY_BLOCK`, `EncasingRegistry.addVariant`, and `TooltipModifier.REGISTRY` (registered for every item, as Create's Registrate does: Create's "Hold [Shift]" item description, read from `<description id>.tooltip.summary` / `.conditionN` / `.behaviourN` lang keys, then the kinetic stats). Capabilities are registered via `RegisterCapabilitiesEvent`.

## Client
`CreateEvenMoreRecipesClient.java`, `@Mod(dist = CLIENT)`:
- Block entity renderers in `EntityRenderersEvent.RegisterRenderers`.
- Flywheel visuals via `SimpleBlockEntityVisualizer` in `FMLClientSetupEvent`. Kinetic renderers return early when Flywheel is active, so moving parts need a visual.
- Baked-model wrappers (connected textures, pipe attachments, tank CT model) through `CreateClient.MODEL_SWAPPER.getCustomBlockModels()`. Multiple functions registered for one block are chained.
- `PartialModel`s and sprite shifts are created in static holders (`*Partials.init()`) called from the client constructor, because they must exist before models/atlases load.

## Pattern for extending Create blocks
Subclass Create's block, give it **its own `BlockEntityType`** (often reusing Create's BE class, e.g. `FluidPipeBlockEntity`, `SmartFluidPipeBlockEntity`). The distinct type is what keeps behaviour separate: Create's `ConnectivityHandler` only merges tanks of the same BE type, renderers are per type, and mixins test `instanceof` on our subclasses. Override Create methods that hard-code `AllBlocks.X` / `AllBlockEntityTypes.X` where they are overridable. Where they aren't, use a mixin.

## Shared bases and kits (from `/optimize efficiency`, `tools/dup_find.py`)
Copy-pasted families were folded into helpers; each machine still keeps **its own `BlockEntityType`** (see above). Reach for these before copying a sibling:
- `revolution/ManualMachine` (interface: `insertFromPlayer` / `extractToPlayer`, plus static `insert` / `extract` click bodies) and `ManualMachineBlock<BE>` (horizontal kinetic block: shafts on the facing axis, forwards clicks, takes the BE class and a lazy `BlockEntityType` supplier). The 11 hand-fed Revolution machines extend it; Indexing Table, Optical Scanner and Producer Gasifier call the statics. Rotary Kiln adds its own shaft side and scan hook.
- `parallel/LaneRules`: master position, master lost, break-with-master and pick-block of a parallel machine's lane block. Each `...LaneBlock` (it must extend its machine's own block) holds one `LANE` built from its `ROW` / `POSITIVE` properties (or a row-axis function) and its master class.
- `util/ItemStackLists.takeAll(inv, player)`: empty-hand click that hands a handler's stacks to the player (about 30 blocks).
- `util/EncasedCasingClient.init(bus, texPrefix, blocks..., BEs...)`: connected textures, model swaps, renderers, visuals and connectivity of a metal casing; each `...Client.init` only names its blocks and texture prefix (`textures/block/<prefix>_casing`, `<prefix>_encased_cogwheel_side`).
- `util/MetalDecorSet<S, C>`: casing, encased shaft/cogwheels, plating, grating, catwalk, bars, door and lamp of Fortified, Titanium and Carbon Steel (id, map colour, hardness, own encased classes); the `...Decor` classes keep their constant names as aliases.
- `util/FanProcessingKit<R, T>`: recipe type, serializer, fan type and `IRecipeTypeInfo` of the six Encased Fan processing types (Drying, Freezing, Weathering, Growing, Sanding, Sweetening); only the catalyst tag and extras stay in the class.
- `util/MetalCasingKit<S, C>(id, mapColor, shaftFactory, cogwheelFactory)`: casing plus encased shaft, cogwheel and large cogwheel (blocks, items, three block entity types) of Cast Iron, Bronze, Calloy and Galvanized; each `...Casing` class keeps its constant names as aliases and its own `commonSetup` / `tabItems`. `MetalDecorSet` is the same plus decor.
- `parallel/routing/MasterRoutedMachine<M>`: `route` / `setRoute` of a lane block entity whose routes live on its master (10 Parallel/Row machines: Coil Winder, Amalgamator, Stabilizing Bath, Charge Infuser, Chem Row, Electrolyzer, Dip Row, Fermentation Row, Reactor, Kettle). The BE gives `master()`, `routes()` and `routeCount()`. The Cinnabar Retort keeps its own (it saves with `setChanged` + `sendData`).
- `util/ThreeTankFluidHandler(input, outputA, outputB, isRecipeFluid)`: the outside fluid view of a 1-in/2-out machine (fill only the recipe fluid or the one inside; drain the outputs first, a stuck input last). Seven machines (Crucible, Autoclave, Centrifuge, Flotation Cell, Settling Tank, Pot Still, Frame Controller) build it in their constructor after the tanks exist.
- `util/ControllerLookup.of(this, isController(), controller, X.class)`: the body of `getControllerBE()` of the 8 connected-tank block entities (Horton, Dewar, Thermal Store, Large Cask, Steel Silo, Bucket Elevator, Gasometer, Water Tower).
- `util/DisplayModes.addModeInput(builder, isFirstLine, KEY, "all", "status", ...)`: the "Mode" scroll input of a Display Source (lang keys `KEY + "mode." + option`, title `KEY + "mode"`); about 35 sources use it. Sources with other keys (Smart Pump `show`, Network Monitor) keep their own code.
- `util/SyncedItemHandler(size, this)`: item handler that does `setChanged(); sendData();` on change (Revolution machines, Baghouse, Induction Furnace...).
- Looked at and left: lane/parallel block overrides (each extends a different machine block), the `Parallel*BlockEntity` stress/lane code (helper would save about nothing), Caster/Extruder/Sand Caster/Pressure Forge clients (renderer + visual, cannot be checked headless), the `registerTag` blocks of the 32 `*PonderTags` classes (a `PonderTagKit.register` would save about 70 lines, but `tools/gen_ponder_lang.py` reads `registerTag(X)` / `.title(...)` / `.description(...)` from them and the result is client-only), the `getMax*Count` overrides of the 18 processing recipes (they hold only different numbers).
- `tools/dup_find.py` lists what is still duplicated (`~N duplicated lines` header); `check_bus` counts a call through a kit variable as a call of its method.

## Mixins
`createevenmorerecipes.mixins.json`; `mixin/` common, `mixin/client/` client-only. They use MixinExtras (`@WrapOperation`, `@WrapMethod`, `@ModifyReturnValue`, `@ModifyExpressionValue`, `@Local`) with `remap = false`. `defaultRequire` is 1, so a wrong target crashes on class load. Verify descriptors with `javap -c -p` against the Create jar in `~/.gradle/caches/modules-2/files-2.1/com.simibubi.create/`; a sources jar is cached next to it. Don't put helper classes in the mixin package (Mixin refuses to load them). Inner-class targets use `@Mixin(targets = "...Outer$Inner")`; to read a protected superclass field, the mixin can extend the target's superclass.

## JEI
`compat/jei/`: `CreateEvenMoreRecipesJEI` builds this mod's own categories with Create's `CreateRecipeCategory.Builder` (title lang key `createevenmorerecipes.recipe.<id>`). It also adds our machines as catalysts on Create's categories. Per-system categories and info pages are listed in each system guide.
