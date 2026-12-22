# Supply Chain

Fluids, tracking, factories and contracts on top of Create's logistics (plan `guide/plans/supply-chain-plan.md`). Code: `supply/`; generator `tools/supply/gen_supply_chat1.py`; lang, recipes, models, loot, tags and the `kinetic/fluid_network` advancement come from it.

## Fluid stock (chat 1)

### The stand-in
- A fluid in a network summary is a `fluid_stock` item (`FluidStockItem`, component `stock_fluid`, stack size 1, never obtainable, in `HIDDEN_FROM_TABS`) whose count is **mB**. `InventorySummary` keys by item and components, so it sits beside items. `FluidStock.of / is / fluid / totals / format`.
- Anything that walks a summary as items must skip or special-case stand-ins (`getTotalCount` includes their mB): Network Monitor totals, Stock Catalog and Network Gateways skip them; `CanisterStock.amountOf / fluids` count them with the canisters.
- Rendered by `FluidStockRenderer` (model `builtin/entity`): the fluid's still sprite, tinted.

### Blocks
| Block | id | What |
| --- | --- | --- |
| Fluid Stock Link | `fluid_stock_link` | a `RankedLinkBlock` (rank 0) with BE `FluidStockLinkBlockEntity extends PackagerLinkBlockEntity`; only works on a Fluid Packager; offers the tank behind it |
| Fluid Marker (item) | `fluid_marker` | right-click a tank, or with a container in the other hand; sneak in air clears |
| Dispensing Tap | `dispensing_tap` | fills the held container straight from the network's tanks (same dimension, no packages) |
| Tank Farm Board | `tank_farm_board` | totals per fluid: goggles (8 rows), chat on right-click, Display Source `tank_farm`, comparator = fill of all tanks; re-read every 20 ticks |

- Recipes (Brass level): link = Stock Link + Fluid Pipe + Logistics Mechanism; marker = paper + electron tube; tap = Copper Casing + Fluid Pipe + Electron Tube + Logistics Mechanism; board = Copper Casing + Display Board + Electron Tube + Logistics Mechanism.
- Tap and Board extend `NetworkBlockEntity` (network from the item's `Freq`, tuned by clicking a link with the item). `NetworkTanks` lists the tanks behind a network's Fluid Stock Links, each once.

### How an order runs
- The link overrides `fetchSummaryFromPackager` and `processRequest`, so **no mixin into Create's stock network**. Link Filter / Reserve / Gate / Quota plates therefore do nothing on a Fluid Stock Link.
- `processRequest` plans min(asked, tank, capacity of the buffered empty canisters). `FluidPackagerBlockEntity.attemptToSend` hands such a queue to `FluidPacking.send`: it fills empties (the last partly, so the amount is exact), at most 9 a package, and writes the same order fragment data as Create. No empties = the request is dropped.
- With a Fluid Stock Link attached, the packager's `TankTarget` reports no `IdentifiedInventory` (Create would otherwise keep only one link per tank and could drop the fluid). The link dedupes the tank itself (lowest `linkId` of the network reports it).
- Promises: a link whose tank level rises tells the network's promise queue (`lazyTick`); unpacking canisters into a tank tells the restocker gauges on that block (`FluidGauge.arrived`).

### Factory Gauge fluid mode (`FluidGauge`, `FactoryPanelBehaviourFluidMixin`)
- A marker put in the filter becomes the stand-in. The gauge shows and compares **buckets**; orders and promises are mB.
- Restocker: on a Fluid Packager or Tank Port; level = that tank; one order is at most `RESTOCK_CAP` = 16 B.
- Recipe mode: inputs are buckets; a fluid output is promised in mB and fulfilled by the link's rising tank.

### Stock Keeper (`mixin/client/StockKeeperFluidMixin`)
- Amounts draw as `12.5B`; click 1 B, Ctrl 10 B, Shift 16 B; scroll 1 B, Ctrl 10 B. Search finds the fluid's name.

### Tested (chat 1)
- Temporary game test (deleted): water 7,000 mB beside 40 iron on one network; a mixed order packed exactly 2,500 mB; Tank Port unpacked it; restocker gauge filled the tank to 4,000+ mB and cleared its promise; tap filled a bucket.
- Not seen in a client: stand-in icon, Stock Keeper counts and clicks, the three block models, goggles, Display Link.
