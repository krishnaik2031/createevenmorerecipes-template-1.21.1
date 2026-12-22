# Fast Travel

<!-- tldr -->
**TL;DR** Faster ways to move players (plan memory `fast-travel-plan`, 36 features, 6 build chats + polish/audit). Chat 1 built **rider seats** on the trolleys' Overhead Rails, chat 2 **ziplines** (cables between anchors); ropeways, minecart lines, launchers and personal flight are later chats.
- **Code**: `travel/` (holder `Travel`), generator `tools/travel/gen_travel_chat1.py` (assets, recipes, tags, advancements, lang), JEI `compat/jei/TravelInfo`.
- **A rider is not a trolley**: it is the entity `rider_seat` (`RiderSeatEntity`) on a route fixed at launch. Server and client both advance it, `lerpTo` is ignored, so there are no movement packets. Routes come from `RiderRoutes` (own BFS over connected rail parts: switch filters, signals and terminals are ignored; no line in-flight limit).
- **Sable**: a route never leaves its sub-level (adjacency only); positions and dismount spots go through `SableCompat`. Not tested on a live sub-level.
- **Numbers** live in `SeatTier` and `BoardingStationBlockEntity.CAPACITY`, copied by hand into the generator's lang text.
- **Ziplines** (`travel/zip/`, holder `Ziplines`, generator `gen_travel_chat2.py`): ride entity `zipline_ride` on a `CableRoute` fixed at launch; curve and costs in `CableMath`, speeds in `CableRoute`.
<!-- /tldr -->

## Chat 1: rider seats
- **Seats** (`RiderSeatItem`, stack 1, tag `item/rider_seats`): Trolley Seat 1 block/tick (Frontier: Andesite Mechanism, 2 iron sheets, leather, chain), Express Seat 2 (Trolley Seat + 2 gated Steel plates + Thermal Mechanism), Titanium Seat 4 (Express Seat + 2 gated Titanium plates + Thermal Mechanism).
- **Speed** (`Rides.speed`): min(seat, slowest rail on the route), Frontier speed when the route has no rail. A running Drive Wheel gives |RPM|/64 up to that; with none, the trolleys' gravity rule (no climb, one drop per 8 parts, 0.3).
- **Riding**: click a rail with a seat = free ride the way you look (straight on, else the closest branch; stops at a Boarding Station, dead end or 512 parts). Click a Boarding Station (empty hand or seat) = `DestinationScreen` (`RiderPackets`: server sends up to 64 stations, client answers; server rechecks reach, path, seat, speed). Seat used: hand, then inventory, then the station's stock (borrowed). Sneak gets off early: the seat returns to the rider (a borrowed one to its origin station). Arrival: a safe spot up to 5 blocks below the station; borrowed seats stay at the destination. A broken rail ahead ends the ride.
- **Boarding Station** (`boarding_station`, a lane-2 rail part; trolleys pass): name = Package Filter address on top (else its position), stock of 8 seats (sneak-click with a seat stores, sneak empty hand takes), goggles, drops its seats when broken.
- **Rider Call Button** (`rider_call_button`, any face): pressed next to a station with no spare seat, sends an empty seat from the nearest station that has one and can reach it.
- **Departure Board**: the display source `departure_board` on the station (name, seats, last destination, reachable stations with distance); no new block.
- Recipes `recipe/crafting/travel/`; advancements `kinetic/rider_trolleys` (child of `overhead_line`), `kinetic/express_riders`.
- **Tested** with a temporary game test (deleted): a gravity route between two stations, ride with a held seat (dismounted, seat returned), then a call that moved a stocked seat to the other station. Not tested: a Drive Wheel line, free ride, sneak dismount, logout mid-ride, the picker screen, the seat renderer, models and textures (never seen in a client), Sable, Display Link.

## Chat 2: ziplines
- **Cable Anchor** (`cable_anchor`, any face): up to 4 links, stored at both ends as offsets (`CableAnchorBlockEntity`). Cable items link two anchors by clicking one then the other; 1 cable per 8 blocks of span; refused across a Sable sub-level, when blocked, too long or full. Sneak empty hand (or breaking an anchor) cuts and refunds at that anchor.
- **Cables**: `rope_cable` (span 32, rides up to 1 block/tick) and `steel_zip_cable` (span 96, up to 1.5; gated Steel plates). The id `steel_cable` is already a Steelworks block.
- **Riding** (`ZiplinePulleyItem` / `PoweredPulleyItem` on an anchor): takes the rideable cable closest to the look direction, then carries on (16 spans max) without turning back. Gravity needs a drop of 1 in 32, speed 0.3 + 2 x slope. `motorised_winch` beside the destination anchor: |RPM|/64 up to 2 from 16 RPM, any slope, stress 4. `powered_pulley`: at least 0.5 anywhere; a Copper Backtank pays (100 rides) instead of durability. Sneak drops off.
- **Arrival Brake** (`arrival_brake` beside the last anchor): slows the last 6 blocks, sets the rider down, redstone pulse (10 ticks). Without one, a ride faster than 0.6 throws the rider on.
- **Package Runner** (`package_runner` beside an anchor): every 20 ticks sends its waiting package (slot 0, insert only) along the first cable that runs away from it, to the next runner (slot 1, extract only) or drops it at the end. Redstone holds it. Only loaded spans.
- A ride ends early when the next span's cable is gone or a full block is where the rider's body is.
- Anchor and runner blocks pass clicks with a held item through to the item (`SKIP_DEFAULT_BLOCK_INTERACTION`).
- Recipes `recipe/crafting/travel/`; advancements `kinetic/ziplines`, `kinetic/parcel_lines`.
- **Tested** with a temporary game test (deleted): linking by clicking, downhill / uphill route rules, a ride to a brake, a parcel between two runners, cutting. Not tested: winch, momentum throw, multi-span rides, cable and ride renderers, models and textures (never seen in a client), Sable.
