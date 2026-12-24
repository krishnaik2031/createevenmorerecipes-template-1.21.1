# Away Factory

<!-- tldr -->
**TL;DR** A Factory Ledger measures a factory while it is loaded and pays its work out of the real docked inputs after its chunks were away (plan `away-factory`, 18 features, 3 chats). Chat 1 built the core.
- **Code**: `awayfactory/` (holder `AwayFactory`), client outline `awayfactory/client/SurveyToolClient`, generator `tools/awayfactory/gen_away_factory.py` (assets, two block tags, all lang), recipes in `tools/tables/recipes_table.py`.
- **Recipes decide what, measuring only how fast**: `RecipeSolver` runs again at every payout; `FactoryMachines` says which recipes the machines present can run and how fast at most; `Payout` is one calculation.
- **Clock**: `AwayClock` counts per Ledger, only while the owner is online and no chunk of the area ticks.
- **Numbers**: `LedgerTier` (speed, longest trip, area, docks) and `FactoryLedgerBlockEntity` (window, settle time); the lang text copies them (`TIER` in the generator).
- **Not on moving structures**: `SableCompat.onSubLevel` refuses.
<!-- /tldr -->

## Chat 1: core
- **Factory Ledger** (`factory_ledger`, Brass tier, needs a Precision Mechanism): 50% speed, up to 2 h per trip, area up to 32 blocks a side, 8 docks. Placed by hand = owned (a fake player or a schematic gives no owner, so it refuses). Empty hand starts a measurement.
- **Input / Output Dock** (`factory_input_dock`, `factory_output_dock`): plates, `FACING` points at the storage. Allowed storages: tag `dockable_storage` (chests, barrels, shulker boxes, Create's and our vaults). Machines, postboxes and packagers are left out on purpose: they move items on their own (a postbox also fills while unloaded).
- **Factory Survey Tool**: click a Ledger to pick it, docks to link or unlink, two other blocks for the corners, sneak-click drops the first corner. It uses `onItemUseFirst`, so chests do not open. Any change of area or docks throws the measurement away and gives the Ledger a new id.
- **Measuring** (`FactoryLedgerBlockEntity.measure`): 4 windows of 1800 ticks, storages compared every 5 ticks. Input Docks count what leaves, Output Docks what arrives; stacks with data of their own are ignored. Needs every chunk ticking and the same machines at the end of every window; unloading in the middle starts over.
- **Payout** (`checkPayout`): after all chunks ticked for 100 ticks, when at least 600 away ticks are due. Machines that still differ after 600 ticks count as changed. Stamps are written before items move.

## Rules against cheating (later chats must keep them)
- **Clock**: `AwayClock` (SavedData) adds 20 ticks a second per Ledger if the owner is online and `ServerLevel.shouldTickBlocksAt(chunk)` is false for every chunk of the area. A half-loaded factory gets nothing. It differs from the plan (one counter per owner) because only a counter per Ledger can leave out half-loaded time.
- **No double pay**: the count only grows; Ledger and docks store up to which count they were paid, and the newest stamp wins. After a crash the side that was not saved therefore never pays again.
- **Copies**: docks and Ledgers save their own position (`Own`) and start unlinked when it differs (moved, cloned); schematics never get the data (`writeSafe`).
- **One dock per storage** (`DockStorage.otherDock` looks around the whole vault or both chest halves), **one Ledger per area** (`AwayClock.overlapping`), dock and whole storage inside the area.
- **Machines**: `FactoryMachines.scan` reads the block entities of the area; the signature is block + RPM + count of every recipe machine, basin, burner and everything with a stress impact.
- **Recipe check** (`RecipeSolver`): from the items that left the Input Docks it works outwards (16 recipes deep) over all recipes the machines can run, keeping the cheapest way per item or fluid. No chain passes the same thing twice, so growth recipes never look free. Average yields for chances and sequenced assembly; tools that stay are free; water is endless; items made from water alone are not paid. By-products of a run are used before more is made; the cheapest of three orders counts. The price is `max(measured, recipes)` per input, and an output without a chain pays nothing.
- **Speed**: slowest window / average window, and at most what the machines could run (`Machine.rate`, generous upper bounds; `WorkshopMachineBlockEntity.maxRunsPerTick` for ours). Machines without a known time (fans, Grand Multiblocks, the kettle family) have no bound.
- **Payout**: inputs rounded up and taken first, outputs rounded down, cut to what the inputs give and to what fits (all items together).

## Limits and notes
- Known hole (accepted in the plan): hand-feeding can raise the measured speed up to the machines' bound; it still costs real inputs.
- `ProductionRecipes.typesFor` returns every recipe type of the mod for a machine of ours it does not know, so such a machine explains more recipes than it runs. Add new machines without a shaft to `MACHINES` in the generator (tag `away_factory_machines`); a Workshop-based or shaft-driven machine needs nothing.
- Lava and other fluids pumped in from outside are not explained until Fluid Docks (chat 2). Fuel that comes out of an Input Dock is charged as measured, but a fuel dock is not demanded yet (chat 2). Factories without inputs pay nothing until the renewables list (chat 2).
- Cost: no scan per tick. The clock looks at up to 9 chunks per Ledger a second; the solver ran 5-20 ms with Create's machines and about 0.2 s with every machine type of the mod at once, only at the end of a measurement and at a payout.
- **Tested** with a temporary game test (deleted): honest payout, no second payout, stale save after a crash, reload, trip limit, missing input, full output, fake output, hand-fed yield, no input or output, changed RPM, dismantled machine, copied dock, two docks on one storage, a dock of another Ledger, overlapping areas, the clock with away / half-loaded / loaded factories and an offline owner; solver runs for crushing, washing with by-products, brass and Precision Mechanisms, and 9 nuggets per raw iron at most with every machine present.
- Not tested: a real trip by a player, vaults (only barrels were docked), a Sable structure, the outline in the hand.
