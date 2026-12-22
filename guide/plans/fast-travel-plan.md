---
name: fast-travel-plan
description: "Fast Travel plan, 2026-12-21: 36 features, 6 build chats + polish/audit; rider trolleys, ziplines, ropeways, minecart rails, launchers, gliders/jetpacks; chats 1-3 DONE (v1.0.256), next chat 4 Sonnet low"
metadata:
  node_type: memory
  type: project
  chat_topic: FastTravel
  originSessionId: 810afc36-0df7-499a-8579-35cf89e997a9
  modified: 2026-12-22T04:47:17.269Z
---

Planned 2026-12-21 (`/plan-update Transportation, like faster ways to get to places`). Approved as presented ("save").

## User decisions (2026-12-21)
- Focus: lines and rails, plus air and launchers. NOT picked: ground vehicles / roads, instant travel (teleport).
- No new vehicles (infrastructure and wearables only).
- About 36 features: 6 build chats, then polish + audit (chat 7).

## Already exists (build on it, don't redo)
- Create: players ride chain conveyors with a wrench; Weighted Ejector launches players; belts carry players.
- Ours: Overhead Trolleys (`guide/systems/trolley.md`, items/packages only, flights not entities), Zipline Pulley + Grappling Hook (`homestead/traversal/`, pulley is only a velocity hop on Rope / Rope Bridge), Spring Boots, Spring Launch Pad (`SpringBumperBlock`, "Titanium Spring Launch Pad"), Parachute (slow falling), Handcar, Wheelbarrow, Rolled Asphalt (1.5x walk).

## Features and chats (sequential, each merged via /finish before the next)
1. **Rider trolleys (Sonnet medium; riding needs a new entity path):** (1) Trolley Seat, ride the Overhead Rail; (2) Boarding Station with destination picker (trolley addresses); (3) Express Seat (Steel); (4) Titanium Seat; (5) Rider Call Button; (6) Departure Board (display source). Basic seat pre-Bronze; faster seats follow `RailTier`.
   - DONE 2026-12-22, merged as v1.0.242 (`guide/systems/fast-travel.md`, package `travel/`, generator `tools/travel/gen_travel_chat1.py`). Deviations: seats have own speeds 1/2/4 capped by the rail (no minTier); riders use their own entity and BFS, not the tube engine. Never seen in a client; free ride, sneak dismount, picker screen, Sable untested. Game test note: `FakePlayer` cannot mount and the mock server player throws on TaCZ login; use a `new ServerPlayer` with the fake player's connection.
2. **Ziplines (Sonnet medium, new cable system):** (7) Cable Anchor + cable between any two points; (8) existing Zipline Pulley rides it; (9) Motorised Winch (uphill); (10) Powered Pulley; (11) Arrival Brake; (12) Package Runner (parcels down a line). Rope cable early, steel cable for long spans.
   - DONE 2026-12-22, merged as v1.0.248 (`travel/zip/`, `gen_travel_chat2.py`; guide section "Chat 2: ziplines"). Deviations: steel item is `steel_zip_cable` (`steel_cable` is a Steelworks block); anchors take 4 links, so ropeways can reuse `CableMath`/`CableRoute`. New holder classes must be loaded from `Travel.init` (`Ziplines.init`). Unseen in a client; winch, momentum throw, multi-span, Sable untested.
3. **Ropeways (Sonnet medium, moving loop on the chat 2 cable):** (13) Drive Station; (14) Support Tower; (15) Chairlift; (16) Gondola (several riders); (17) Cargo Bucket; (18) Express Gondola (Titanium). Brass (Precision Mechanism), express is Thermal. DONE 2026-12-22, v1.0.256 (towers-only lines; cars are drawn, not entities, until ridden).
4. **Minecart lines (Sonnet low, single blocks):** (19) Steel Speed Rail; (20) Titanium Express Rail; (21) Station Stop (holds, then relaunches); (22) Brake Rail; (23) Cart Dispenser; (24) Cart Catcher. VERIFY first: a NeoForge hook lets a rail raise the minecart speed cap. No Steel or above in pre-Bronze recipes.
5. **Launchers (Sonnet medium, aimed flight paths):** (25) Launch Cannon (aimed, safe landing); (26) Launch Marker; (27) Compressed Launch Cannon; (28) Landing Net; (29) Angled Launch Pad; (30) Updraft Vent. Cannons Fire gated.
6. **Personal flight (Sonnet medium, flight controls):** (31) Canvas Glider; (32) Steel Glider; (33) Jetpack (burns our fuels); (34) Titanium Jetpack; (35) Glider Booster; (36) Fuelling Stand. Jetpacks Combustion gated. VERIFY first: a glider item can use elytra flight without a mixin; if not, the chat may need Opus.
7. **Polish + audit (Sonnet low):** Ponder scenes, advancements, decor for stations and towers, Sable run, bug pass.

## Extras to fold in per chat
- Own recipes, lang and JEI info in each build chat; Ponder waits for chat 7.
- Sable: cables, cannons and stations work within one sub-level and refuse to link across two; position checks through `SableCompat`.
- Performance: riders follow a precomputed path, no per-tick area scans.
- Stretch cuts if a chat runs long: 12, 17, 23, 35.

**Why:** the user wants faster ways to get places; trolleys could not carry players and the zipline pulley was only a hop.
