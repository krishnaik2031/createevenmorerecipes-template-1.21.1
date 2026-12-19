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

## Mixins
`createevenmorerecipes.mixins.json`; `mixin/` common, `mixin/client/` client-only. They use MixinExtras (`@WrapOperation`, `@WrapMethod`, `@ModifyReturnValue`, `@ModifyExpressionValue`, `@Local`) with `remap = false`. `defaultRequire` is 1, so a wrong target crashes on class load. Verify descriptors with `javap -c -p` against the Create jar in `~/.gradle/caches/modules-2/files-2.1/com.simibubi.create/`; a sources jar is cached next to it. Don't put helper classes in the mixin package (Mixin refuses to load them). Inner-class targets use `@Mixin(targets = "...Outer$Inner")`; to read a protected superclass field, the mixin can extend the target's superclass.

## JEI
`compat/jei/`: `CreateEvenMoreRecipesJEI` builds this mod's own categories with Create's `CreateRecipeCategory.Builder` (title lang key `createevenmorerecipes.recipe.<id>`). It also adds our machines as catalysts on Create's categories. Per-system categories and info pages are listed in each system guide.
