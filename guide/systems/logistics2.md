# Logistics II

New logistics machines that plug into Create's package, Stock Link and chain conveyor systems (not more gauge tiers or faster packagers). Planned as 5 chats; this file grows with each. Existing systems: `logistics.md` (nodes, gauges, Compressed Packager/Frogport, Advanced logistics), `network.md` (Network tier). Generator: `tools/logistics2/gen_logistics2_chat1.py`.

| Chat | Content | State |
| :--- | :--- | :--- |
| 1 (v1.0.78) | Priority Link, Reserve Link, Stock Sensor, Switch Node, Balancer Node, Sorting Manifold | built |
| 2 | Address Relabeler, Package Scanner, Parcel Locker, Order Slip / Reader / Remote | planned |
| 3 | Fluid Packager and Unpacker (Canister packages), Tank Level Gauge, Network Monitor / Dispatch Core canister modes | planned |
| 4 | Pneumatic Package Tubes (Tube, Junction, Port, Booster; Cargo Tube) | planned |
| 5 | Network Gateway, Package Cannon + Landing Net (stretch) | planned |

## Chat 1

Gating: no Thermal gate involved (nothing Steel, Bronze or Cast Iron). Priority Link and Stock Sensor use the Logistics Mechanism, the Balancer Node too; the Reserve Link, Sorting Manifold and Switch Node are made of Create parts.

### Priority Link / Reserve Link (`logistics2/link/`)
- `RankedLinkBlock` is Create's `PackagerLinkBlock` with its own `BlockEntityType` (reusing `PackagerLinkBlockEntity`, so `LogisticallyLinkedBehaviour` works unchanged) and a `LinkRank` (-1 Priority, +1 Reserve). Items are `LogisticallyLinkedBlockItem`, tuned like a Stock Link.
- Create already asks links in order: `LogisticallyLinkedBehaviour.getAllPresent(freq, true)` sorts by `redstonePower`. `LogisticallyLinkedBehaviourMixin` wraps that `Stream.sorted` so the rank comes first and Create's comparator breaks ties.
- `findPackagersForRequest` groups links on one inventory and picks a random one: `LogisticsManagerMixin` wraps that `List.get` (ordinal 0) with `LinkRanking.pick`, which stays random but only among the best-ranked links of the group (all equal rank: Create's own pick).
- Stock Link checks in Create: `PackagerBlockEntity` (`getLinkPos`, `flashLink`, `submitNewArrivals`) are widened by `PackagerBlockEntityLinkMixin` (a `BlockEntry.has` wrap, `entry == AllBlocks.STOCK_LINK`); `PackagerBlockMixin` lets the items be placed against a packager that has no link yet. Models: copies of Create's four composite models with recoloured textures (`textures/block/<id>/`).

### Stock Sensor (`logistics2/sensor/`)
- Horizontal block tuned by `Freq` (Network Monitor pattern). Settings through Create value boxes: item filter (top), threshold (front; 24 steps from 1 to 16,384, `STEPS`), mode (back): Fill (0-15 in proportion, 15 at the threshold), Low (15 below), High (15 at or above). Empty filter counts everything.
- Reads `LogisticsManager.getSummaryOfNetwork(network, false)` (Create caches it for 20 ticks) on `lazyTick` (20) and straight after a setting changes: no other cost. The `signal` lives in the block entity (`getSignal` / `getAnalogOutputSignal` read it); the `powered` blockstate (signal > 0) only swaps the lens model and gives light 5.
- `StockSensorDisplaySource`: the stock as a number (a `NumericSingleLineDisplaySource`, bound in `Logistics2.commonSetup`). Goggles show stock / threshold / signal.

### Sorting Manifold (`logistics2/manifold/`)
- A block with a `SidedFilteringBehaviour` (a filter per face, six faces). Its item handler (capability on every side and null) stores nothing: `insertItem` routes straight into the neighbour's handler through `ItemHandlerHelper.insertItemStacked`. A face with a matching filter first (in direction order); an item no filter matches goes to a face without a filter; an item with a matching face that is full is refused (never overflows). The input face is never an output. Recursion depth is capped at 6 (rings of manifolds).
- No ticker. Belts, chutes, funnels and hoppers feed it like any inventory.

### Switch Node / Balancer Node (`logistics_node/`)
Both are Logistics Nodes: `AddressFilter` gained `role` (NODE / SWITCH / BALANCER, never stored on items; the item type says it, like Smart) and `invert` (Switch only, stored on the item). New items `switch_logistics_node` and `balancer_node` (`LogisticsNodes.SWITCH_ITEM`, `BALANCER_ITEM`); a new one starts in block mode with nothing blocked (`orPassAll`) so it passes everything until set up; the screen of a Switch has an invert toggle.
- Switch: `LogisticsNodes.linkOpen` = redstone at either end's conveyor (`level.hasNeighborSignal`) != `invert`. Closed: `firstExit` skips the link (packages loop on the conveyor until it opens) and `advertisedTable` advertises nothing, so Create's `advertiseTo` removes the routes across the link. `tickSwitches` (hooked into `ChainConveyorBlockEntityMixin`'s tick, every 2 ticks) flags `routingTable.changed` when a switch toggles, so routes change at once instead of after the 100-tick timeout. State is runtime only (`NodeHolder.createevenmorerecipes$switchStates`).
- Balancer: verified that Create's `ChainConveyorRoutingTable.insert` keeps ONE route per port and drops equal-cost ties, so there is nothing to round-robin in the table. Instead, when a package's best exit is a Balancer link, `balance` takes every Balancer link of the conveyor that allows the package and whose far conveyor has a route for it that is not back over the link (`canSendOn`), sorts them, and picks by a per-conveyor turn counter stored per package (`TURNS`, a `WeakHashMap` on the `ItemStack`, so a looping package keeps its link). Crates (heavy lane) are never balanced.
- Mixins: only `ChainConveyorBlockEntityMixin` (one new line in the tick hook + the `switchStates` field).

### Tested
A temporary game test (deleted; 4 tests passed): manifold routing (match, overflow, input face, full output refuses), link order priority < plain < reserve in `getAllPresent`, Switch (closed / powered / inverted / far end) and Balancer (4/4 alternation, only-one-can-send, a package keeps its link) through `LogisticsNodes.exitFor` on four linked Chain Conveyors, sensor modes. Not tested in a client: models and textures (never checked by eye), the Switch screen's toggle, the live request path of the links (`findPackagersForRequest` was only verified to apply and load).
