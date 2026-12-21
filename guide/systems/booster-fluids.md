# Booster Fluids update (spec + as built)

<!-- tldr -->
**TL;DR** A late-game booster tier on top of Lubrication and Maintenance: the **Hyper** buff channel (speed that lifts the hard ceiling past x6, up to x8), the pipe-fed **Booster Injector** (+ Compressed) that takes any booster fluid, and (later chats) signature machine / fluid pairs. Package `booster/` (holder `Boosters`, `BoosterFluids`, `BoosterAdvancements`, client `booster/client/BoosterClient`); the channel, grades and ceiling live in `maintenance/`. Generator `tools/booster/gen_booster.py`. Plan: memory `booster-fluids-plan` (6 chats, 26 features).
- **Built:** chat 1 (Hyper foundation), chat 2 (signature fluids A).
- **Rules:** boosters change speed, wear, stress, fuel or chance on non-metal recipes only, never output (no infinite metal); Thermal gate (the Injector holds a Thermal Mechanism and gated Steel; the Cryo Mechanism makes it Hyper-capable); Cryosteel gate (no recipe consumes a Cryosteel Blend); gated metal tags only; hand-copied numbers go into lang, JEI and this file together.
- **Gotchas:** Hyper never needs a new buff system: it is `BuffChannel.HYPER` in `MachineBuffs`. One shared block entity class (`BuffAttachmentBlockEntity`) serves Jackets, Nozzles, Lances and Injectors; the Injector is the one with a null channel.

## Chat 1: Hyper foundation (built)

- **Hyper channel** (`BuffChannel.HYPER`, 36,000 ticks max, dark aqua): accepted by every `Lubrications.isMachine` machine. Its grade multiplies speed (`MachineBuffs.product`) and its `capBonus` does two things: it adds to the cap sum like Cryo Coolant, and while the grade is active it lifts the **hard ceiling** from `MAX_CAP` 6 to `6 + capBonus`, never past `HYPER_CAP` 8. `cap = min(ceiling, 4 + best Heat Sink + every active grade's capBonus + Prismatic)`. So Hyper pays off on a machine that already has raisers (Heat Sink, Governor, Cryo Coolant); Compressed tiers, Gearsets and Extensions stay outside the cap as before. Cached like the rest (20 ticks, `capCache`).
- **Grades** (`BuffGrades`, fluids only, 1 mB per N ticks): **Liquid Helium** x1.25 speed, ceiling +1 (x7), 1 mB / 40 ticks (6 mB per 12 s grant), gives back Helium gas 4:1 (`BuffReturns`); **Superfluid Coolant** (new) x1.5 speed, ceiling +2 (x8), 1 mB / 30 ticks (8 mB per grant), gives back Spent Coolant 1:1. Hyper does not count for Fully Serviced. Goggles line "Hyper: <grade> x1.25 speed, ceiling +1"; particle `REVERSE_PORTAL`. Decision: no stress surcharge (Maintenance's rule is "pure bonus").
- **Superfluid Coolant** (`BoosterFluids`, bucketless slurry 0xC8F4FF, lang `fluid_type`): hand-written recipe `chilling/booster/superfluid_coolant`: Supercooled Frost Quartz + 1,000 mB Liquid Neon -> 1,000 mB at `cold: absolute` (a Liquid Helium Cold Plate beside the Cryo Chiller). Chilling takes one fluid, so the plan's "Liquid Helium + Liquid Neon" became Neon + the plate's helium.
- **Booster Injector** (`booster_injector`, facing like the Coolant Jacket; `booster_injector_be`) and **Compressed Booster Injector** (full block, all six faces): `BuffAttachmentBlockEntity` with `channel == null` ("booster mode"). Tank 2,000 mB (Compressed 16,000), return tank 2,000 (16,000), grant rules exactly the Jacket's (every 20 ticks staggered, 12 s per grant, top-up when under 5 s left). `BuffGrades.isBooster(grade)` decides what it accepts: every Hyper grade plus Cryo Coolant, Liquid Nitrogen, Synthetic Cutting Fluid and Liquid Oxygen; it feeds the channel of the fluid it holds (`channel()`). Chats 2-3 add their signature fluids to that set. Display Source `buff_attachment` shared; comparator = fluid level; the nearest player within 12 blocks gets `booster_hyper` when a Hyper grade is applied.
- **Recipes** (`gen_booster.py`): Injector `crafting/booster/booster_injector`: 2 gated Steel plates, Thermal Mechanism, 2 Fluid Pipes, Cryo Mechanism, Ceramic Nozzle. Compressed: 2 gated Titanium gears, Thermal Mechanism, 4 Titanium Sheet Blocks, the Injector, Ceramic Nozzle (Titanium sheets, so `check_supercompressed` sees no candidate: no Supercompressed twin is needed).
- **Assets / data** (`gen_booster.py`, never hand-edit): textures `block/booster/`, models, blockstates, item models, loot tables, both crafting recipes, advancement tab `advancement/booster/` (`root`, `injector`, `compressed_injector`, `hyper` challenge via `BoosterAdvancements.HYPER`). Hand-written: the chilling recipe, lang (`lang_add.py`), pickaxe tag entries.
- **JEI:** `MaintenanceJEI` page `info.maintenance.hyper` on both Injectors and both Hyper fluids; `MachineBuffsCategory` lists the Hyper grades (extra line "Lifts the hard speed ceiling from x6 to xN") and the Injectors as catalysts; `speed_cap` and `attachment` texts mention Hyper.
- **Tested** (temporary game test, deleted): a Millstone with a Steel Heat Sink + Cryo Coolant + Governor has cap 6 without Hyper, 7 with Liquid Helium, 8 with Superfluid Coolant (Superfluid replaces Helium), 6 again after `clear`; an Injector filled with Liquid Helium (lava refused) on a Millstone driven by a Creative Motor gave it the Hyper grade, drained the tank and returned Helium gas.
- **Not seen in a client:** the Injector models / textures, the Hyper goggles line and particles, the JEI pages.

## Chat 2: Signature fluids A (built)

All five go through the Booster Injector (`BuffGrades.isBooster` now lists them) and the shared Maintenance framework; no new block, no mixin, no new recipe except Perfluoro Oil.

| Pair | Channel / grade | Effect | Lasts | Gives back |
|---|---|---|---|---|
| Hydraulic Fluid | `ASSIST` | x1.5 speed on strokes | 1 mB / 30 ticks | Spent Oil 0.5 |
| Synthetic Hydraulic Fluid | `ASSIST` | x2 speed on strokes | 1 mB / 45 ticks | Spent Oil 0.5 |
| Silicone Oil | `DAMPING` (first fluid grade) | stress x0.5 (generators x1.5 capacity), better than Rubber Isolator x0.6; Arms, Pumps, Fans and every other `Lubrications.isMachine` machine | 1 mB / 40 ticks | nothing |
| Liquid Argon | `CUTTING` | tool wear x0.1 (+ the Cutting x1.15 on cutting machines) | 1 mB / 90 ticks | Argon gas 2:1 (Chiller makes 0.4 liquid per gas, so the loop loses) |
| Hydrogen Peroxide | `CATALYSIS` | x1.25 speed | 1 mB / 30 ticks | Water 1:1 |
| Fluorosulfuric Acid | `CATALYSIS` | x1.5 speed | 1 mB / 40 ticks | Spent Superacid 1:1 |
| Perfluoro Oil (new) | `Lubricant.PERFLUORO_OIL` (Lubrication, not a Maintenance channel) | x2.5, Trip Hammer x3.25 | 1 mB / 90 ticks | Spent Oil (oiler rule) |

- **Hydraulic Assist** (`BuffChannel.ASSIST`, 36,000 ticks max): accepted by `MachineBuffs.isHydraulicMachine` = marker `HydraulicMachine` (Trip Hammer, Stamping Presses incl. Parallel) or Create's `MechanicalPressBlockEntity`. Multiplied in `MachineBuffs.product`, so it reaches `hammerFactor`, the Press mixin and the Stamping Press; it stops at the cap and counts toward nothing else.
- **Catalysis** (`BuffChannel.CATALYSIS`): accepted by marker `ChemicalMachine`, on Autoclave, Centrifuge, Reactor (their `Lubrications.speedFactor`), Flotation Cell (new `* MachineBuffs.speedFactor(this)` and a goggles line) and every `ChemMachine` (`ChemMachine extends ChemicalMachine`: `ChemKineticBlockEntity` and `ChemMachineBlockEntity` multiply their rate by `MachineBuffs.speedFactor(this)`: Hydrotreater, Polymerizer, Reformer, Desalter, Catalytic Cracker, Blending Tank, Steam Cracker, Prilling Tower, Coker, Amine Treater, Chem Row). Output never changes. Particles: Catalysis `WITCH`, Assist `CRIT`.
- **Perfluoro Oil**: slurry in `BoosterFluids`, tinted by `BoosterClient`. Recipe `reacting/booster/perfluoro_oil` needs a Titanium Chemical Reactor, so the Fluid Expansion III PTFE chain (Tetrafluoroethylene) gates it. The Central Lubricator's network-stress job takes it like Gear Oil. Not a Booster Injector fluid (it is a Lubrication grade; oilers, Oil Cans and tanks feed it).
- **Advancements** (`advancement/booster/`, generated): `assist`, `catalysis`, `shield`, all awarded by `BoosterAdvancements.granted` when an Injector within 12 blocks of a player gives the grade.
- **JEI:** info pages `info.maintenance.assist` / `catalysis` on the fluids, `damping` / `cutting` texts extended, `info.lubrication.perfluoro_oil`; `MachineBuffsCategory` lists the new grades and the Perfluoro lubricant with a machine-family line.
- **Tested** (temporary game test, deleted): see the chat's report in the plan memory.
- **Not seen in a client:** the new particles, goggles lines, JEI cards.

## Later chats (planned, see the plan memory)

3 Burst and nature fluids (Afterburner, Ozone, Liquid Experience / Light, Booster Cell); 4 Booster Bay and cap raisers (Titanium / Cryosteel Heat Sink, Cryo Governor); 5 Twins and decor; 6 Polish (Ponder, JEI, audit).
