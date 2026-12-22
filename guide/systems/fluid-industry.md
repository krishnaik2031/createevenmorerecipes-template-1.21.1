# Fluid and Industry update

<!-- tldr -->
**TL;DR** One fluid and industry line per metal (Bronze, Cast Iron, Steel, Titanium, Carbon Steel), 10 chats (plan memory `fluid-industry-plan`). Chat 1 (Bronze plumbing) built.
- **Code**: `fluidindustry/<stage>/`, client `fluidindustry/client/`, Ponder `fluidindustry/ponder/`, JEI `compat/jei/FluidIndustryJEI`.
- **Generated**: textures, models, blockstates, loot, recipes, advancements, lang by `tools/fluidindustry/gen_chat1.py`; Ponder structures `tools/ponder/fluid_industry_plumbing.py`.
- **Rules**: every Bronze block's recipe has a Thermal Mechanism; numbers in the lang text are hand-copied from the block entities.
<!-- /tldr -->

## Bronze plumbing (chat 1)

Holder `fluidindustry/plumbing/BronzePlumbing`. Fluid `silt_water` (sealed bucket, not placeable); recipe type `straining` (`StrainingRecipe`: one fluid in, at most one fluid and four chance items out; `processing_time` is at 32 RPM).

- **`river_intake` / `compressed_river_intake`**: biome `#minecraft:is_river` or `#c:is_swamp` and water below or beside; 100 / 400 mB of Silt Water every 20 ticks into a 4000 / 32000 mB drain-only tank. No power. `check_progression.py` lists `silt_water` as a natural fluid.
- **`strainer` / `compressed_strainer`**: shaft from below, 4 su/RPM (x8 Compressed), Compressed 2x speed and 8x tanks (4000 mB in and out), four item slots. Run speed scales with RPM. A blocked run retries every 10 ticks. Recipe `straining/silt_water`: 500 Silt Water -> 450 water, sand 50%, clay ball 40%, River Silt 30%. No metal comes out.
- **`flow_regulator`**: `facing` = outlet, `powered` = shut. 1000 mB buffer; sides other than the outlet accept at most the dialled 1-200 mB per tick (default 20), the outlet drains, and each tick it pushes into a handler on the outlet. It never pulls.
- **`hand_transfer_pump`**: no block entity; right-click moves up to 250 mB from the back handler to the outlet handler.
- **`safety_shower`**: water only, 4000 mB; every 10 ticks washes living things up to 3 blocks below that burn or have a harmful effect (fire out, harmful effects removed, 250 mB each). Entity positions go through `SableCompat`.
- **`drip_feeder`**: `facing` = the machine; 4000 mB; moves the dialled 10-1000 mB (default 50) into it every 20 ticks. `powered` stops that and each rising edge gives one dose.

Advancements `fluid_industry/` (5). Ponder `fluid_industry/straining` and `fluid_industry/dosing`. No Supercompressed twins (listed in `check_supercompressed.py`).

## Testing

A headless game test (temporary, `guide/testing.md`) confirmed the strainer run, the regulator cap, the regulator -> feeder -> tank chain and the shower. Not tested: the River Intake biome check, the Hand Transfer Pump, a Drip Feeder redstone pulse, anything on a Sable sub-level. Nothing has been seen in a client.
