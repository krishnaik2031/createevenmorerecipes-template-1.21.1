# Measuring Blocks (instruments)

**TL;DR** Instruments in the spirit of Create's Speedometer and Stressometer (`measuring/`, holder `Measuring`). Chat 1 built the framework and six kinetic instruments. Plan: `guide/plans/measuring-blocks-plan.md`.

## Framework (reuse for later chats)

- `InstrumentBlock` (one class, one `BlockEntityType` per instrument): a casing on a shaft (`axis`, `lit`), zero stress, comparator, full redstone when the reading says `output`, empty-hand click forwarded to the block entity.
- `InstrumentBlockEntity`: every 5 ticks the subclass's `measure()` returns a `Reading` (dial 0..1 or `NaN`, readout digits with `\n` for two rows, comparator, lamp, output, text lines). Changed readings are synced; lines are serialised components, so goggles and the Display Link (`InstrumentDisplaySource`, one source for all) show the same text. `markers()` are a switch's dial marks, `onEmptyHandUse` a reset button. Uses the `capacity` / `stress` Create pushes into every member, so **no network walk**.
- `InstrumentRenderer` draws the shaft, then needle, marks and digits (vanilla font) on the four faces around the shaft (dial pivot 9 px up, 270 degree sweep). Partials `block/measuring/{needle,marker}`.
- `BandSetting` is a two-row value box (two thresholds in one behaviour); `InstrumentSlot` its place on the face. Single values reuse `kinetic/transmission/TransmissionSetting`.
- `tools/measuring/gen_measuring.py` writes textures, models, blockstates, loot, recipes, advancements (children of `kinetic/root`), the pickaxe tag and all lang. Ponder: `measuring/ponder` (all scenes share the structure `measuring/instrument` from `gen_ponder_structures.py`); JEI: `MeasuringInfo`.
- A new instrument: subclass, one line in `Measuring`, rows in the generator, a Ponder scene.

## Chat 1: kinetic instruments (built)

| Block | Reads | Comparator | Recipe (with Andesite Casing) |
| --- | --- | --- | --- |
| Tachometer | RPM needle; full scale 16 / 32 / 64 / 128 / 256 set on the face | needle x 15 | Speedometer + Andesite Mechanism + glass pane |
| Speed Switch | needle over 0..256; signal while RPM is inside the band (default 32..256), never when stopped | needle x 15 | Speedometer + Andesite Mechanism + redstone |
| Stress Switch | usage; on at 90%, off again at 70% (both settable; off >= on means no hysteresis); overstress = 100% | usage x 15 | Stressometer + Precision Mechanism + redstone |
| Load Meter | spare SU (0 while overstressed) in digits | spare share x 15 | Stressometer + Andesite Mechanism + glass pane |
| Power Meter | SU-minutes used (top) and offered (bottom), counted each second while loaded; sneak + empty hand resets | usage x 15 | Stressometer + Precision Mechanism + clock |
| Overstress Alarm | lamp, bell every 60 ticks and signal while overstressed; trip count, day and time of the last trip; empty hand clears | trips (max 15) | Stressometer + Andesite Mechanism + note block + redstone lamp |

- A stopped or overstressed shaft reads 0 RPM (`getSpeed()`, as Create's Speedometer).
- The Power Meter only counts while its chunk is loaded and it is on a network.
- Lang and JEI text quote the numbers above: change them together (generator `TEXT` / `JEI`).

## Not verified

The needle, digit placement and lamp looks, and the Ponder scenes, have not been seen in game.
