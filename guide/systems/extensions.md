# Extensions update

<!-- tldr -->
**TL;DR** "Extension" blocks bolt onto the side of a host machine, take shaft input on the back and make the host work faster; the RPM tier sets the boost and the stress cost. One framework (`extension/`) serves the Encased Fan (the original Fan Extension, moved onto it with ids unchanged) and, from chat 1, the Mechanical Press, Mixer, Millstone, Deployer and Saw/Drill, each in a base and a Thermal tier.
- **Code**: `extension/` (`ExtensionKind` host + face rules, `ExtensionBlock`, `ExtensionBlockEntity`, holder `Extensions`, `ExtensionDisplaySource`); `fan_extension/` (`FanExtensionBlock(Entity)`, `FanBoost`) and `thermal/fan/ThermalFanExtensionBlock` are thin subclasses. Host side: `maintenance/BuffState` (`extFactor`), `MachineBuffs` (`offerExtension`, `releaseExtension`, `product`, goggles).
- **Generated (never hand-edit)**: textures, models, blockstates, item models, loot, crafting recipes, pickaxe tag entries and the lang block of the 10 new blocks: `tools/extensions/gen_extensions.py`. Fan Extension assets stay hand-written.
- **Cross-system rules**: Thermal gate (every base extension = host + Brass Casing + Thermal Mechanism; Thermal tier = base + Thermal Mechanism + Forged Bronze Sheet Block); hand-copied numbers (lang texts in the generator, goggles); Sable (attachment is block-local); no infinite metal (an extension only changes speed).
- **Gotchas**: non-fan boosts go through the host's `BuffState`, not the speed mixins, so every existing Lubrication/Cooling hook already applies it, and the factor multiplies inside the Maintenance speed cap (4x, 6x with Heat Sinks); a Compressed machine's own `SPEED_MULTIPLIER` (its `getKineticSpeed`) sits outside that cap; Parallel row machines refuse extensions; the client needs the factor (the press head animation runs on both sides), so it is synced in `CemrExt`.
- **Start with**: "Rules and numbers", "How the boost reaches the host", "Host faces", "As built".
<!-- /tldr -->

## Rules and numbers

- **Stages by RPM**: below 128, 128 to 255, 256 and up (stages 1 / 2 / 3).
- **Boost** (non-fan hosts, multiplies the host's speed factor): 1.5x / 2x / 3x; **Thermal tier** x1.5: 2.25x / 3x / 4.5x. **Fan hosts** (unchanged): 2x / 4x / 6x, Thermal 3x / 6x / 9x (`FanBoost`, not the speed factor).
- **Stress per RPM**: 2 / 4 / 6 for the base tier, 4 / 8 / 12 Thermal (the Fan Extension's numbers), re-read when the stage changes (`onSpeedChanged`).
- **Inside the cap**: the extension is one more factor in `MachineBuffs.product`, so Lubrication x Cooling x Overdrive x Extension is clamped to the machine cap (`BASE_CAP` 4, up to `MAX_CAP` 6 with Heat Sinks, Governor, Cryo Coolant). Extensions are the no-upkeep option next to the consumable buffs and keep Heat Sinks relevant.
- **Best offer wins, no stacking**: two extensions on one host: the larger counts.
- **Comparator**: 0 when stopped or not attached, else 5 / 10 / 15 by stage. **Display Source** (`extension`): Show everything / boost / status. **Goggles**: stage line, host and boost, "counts inside the machine's speed cap"; the host's goggles show "Extension: xN speed".
- **Crafting**: base = host + Brass Casing + Thermal Mechanism (shapeless, `recipe/crafting/extensions/`; the Saw and Drill Extension has one recipe per host); Thermal = base + Thermal Mechanism + Forged Bronze Sheet Block. No Andesite entry tier.

## How the boost reaches the host

`ExtensionBlockEntity` (server) calls `refreshHost()` on every `EXTENSION_REFRESH_TICKS` (20, staggered by position), on a speed change and on a neighbour change. It looks up the host once (`ExtensionKind.hostAt`), then `MachineBuffs.offerExtension(host, sourcePos, boost())`. The host's `BuffState` (allocated on the first offer) holds `extFactor`, `extUntil` (offer valid for 60 ticks) and `extSource`. `MachineBuffs.serverTick` clears an expired offer; the extension's `remove()` (broken or picked up, not a chunk unload) withdraws it at once. The client is only synced when the factor changes (`sendData`); `CemrExt` is written by `BuffState.write` and read by the SmartBlockEntity mixin even when no channel is active. No per-tick scan anywhere.

## Host faces

`ExtensionKind.acceptsFace` (the same question at placement and in the block entity): a face is refused when it carries a shaft (`IRotate.hasShaftTowards`), is the working face, or the host is a `RoutedMachine` (Parallel / Routed / Compressed Parallel row machines: their row parts occupy the sides; documented limit). Per host: Press and Mixer refuse the underside; Millstone only takes its four sides; Deployer and Saw/Drill refuse their FACING (pole / working end). Placement picks the clicked host first, then any host touching the spot; sneaking uses Create's directional placement. Compressed Press / Mixer / Millstone / Deployer, the Hydrostatic Press and the Steel Saw / Drill count as hosts through their Create base classes.

## As built

- **Chat 1 (6 features)**: framework + Fan Extension refactor (Thermal Fan Extension no longer has its own block-entity class; `ThermalFanExtensionBlockEntity` removed, same registry ids), Press, Mixer, Millstone, Deployer, Saw and Drill Extensions, base + Thermal each. Block ids `press_extension`, `mixer_extension`, `millstone_extension`, `deployer_extension`, `cutter_extension` and `thermal_*`. Tested with a temporary game test (deleted): Press 1.5x and Thermal 2.25x at 16 RPM, the offer withdrawn on break, face rules for Press / Millstone / Deployer / Drill, Fan 2x and Thermal Fan 3x unchanged.
- **Still to do (chats 2 and 3)**: Crushing Wheel, Mechanical Arm, Pump, Burner Bellows, Mechanical Crafter and Workshop Machine Extensions; Compressed Extension, Extension Clutch, Extension Gauge, Ponder, JEI info pages, advancements.
