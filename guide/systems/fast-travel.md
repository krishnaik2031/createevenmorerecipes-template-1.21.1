# Fast Travel

<!-- tldr -->
**TL;DR** Faster ways to move players (plan memory `fast-travel-plan`, 36 features, 6 build chats + polish/audit). Chat 1 built **rider seats** on the trolleys' Overhead Rails; ziplines, ropeways, minecart lines, launchers and personal flight are later chats.
- **Code**: `travel/` (holder `Travel`), generator `tools/travel/gen_travel_chat1.py` (assets, recipes, tags, advancements, lang), JEI `compat/jei/TravelInfo`.
- **A rider is not a trolley**: it is the entity `rider_seat` (`RiderSeatEntity`) on a route fixed at launch. Server and client both advance it, `lerpTo` is ignored, so there are no movement packets. Routes come from `RiderRoutes` (own BFS over connected rail parts: switch filters, signals and terminals are ignored; no line in-flight limit).
- **Sable**: a route never leaves its sub-level (adjacency only); positions and dismount spots go through `SableCompat`. Not tested on a live sub-level.
- **Numbers** live in `SeatTier` and `BoardingStationBlockEntity.CAPACITY`, copied by hand into the generator's lang text.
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
