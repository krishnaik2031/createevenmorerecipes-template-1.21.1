# Gas Expansion

**TL;DR** Pressure levels (a recipe condition beside heat and cold), three Pressure Boosters, the Gas Dehydrator and the light gases (Methane, Ethane, Propane, Butane). Plan: memory `gas-expansion-plan` (10 chats + polish); chat 1 built. Code `gasworks/` (holder `Gasworks`, hooked from `FluidExpansion`; client `gasworks/client/GasworksClient`; JEI `compat/jei/fluids/GasworksJEI`). Generator `tools/gasworks/gen_gas_pressure.py`. No mixins.

## Pressure

- `gasworks/pressure/PressureLevel`: `NONE < PRESSURISED < HIGH < EXTREME`; a higher level does every lower one. Append only (NBT / network use the ordinal).
- `PressureBoosterBlock` (kinetic, vertical shaft, blockstate `active`): Bronze 32 RPM / Pressurised / 8 SU per RPM, Steel 64 / High / 16, Titanium 128 / Extreme / 32. One BE type for all three. `active` follows the speed (0 when overstressed). Numbers are hand-copied into lang (tooltips, `info.gasworks.pressure_booster`).
- A machine reads the best ACTIVE booster on its **4 horizontal sides** (`PressureLevel.around`), never above or below. `ChemCore` looks every 10 ticks (so every `ChemRecipe` machine supports it); the Distillation Column looks with its heat scan.
- Recipe field `"pressure": "pressurised" | "high" | "extreme"` on `ChemRecipe` kinds and `distilling` (not on Workshop-base or other recipe types).
- Choice: both pick the satisfied recipe needing the most (`DistillingRecipe.rank()` = heat/cold and vacuum first, then pressure); if none is satisfied, the one needing the least waits (`NEEDS_PRESSURE` on chem machines; "Needs X pressure" on the Column).

## Gases and recipes

- Fluids (in `ExpansionFluids`, textured by `gen_fluid_textures.py`): `methane`, `ethane`, `propane`, `butane`, `dry_natural_gas`; all flammable gases, in the `gases`, `flare_fuels` and `lamp_gases` tags. They are not engine / turbine / Heat Exchanger fuels yet (chat 2).
- Column, 1000 mB, lightest on top (Butane L1, Propane L2, Ethane L3, Methane L4), mB in that order: `natural_gas` (Pressurised) 35/70/130/600; `dry_natural_gas` Pressurised 40/80/150/680, High 50/90/160/700 (160 t), Extreme the same + 5 Helium at L6 (120 t); `petroleum_gas` (Pressurised) Butane 350, Propane 450, Ethane 150 (L1-3).
- **Gas Dehydrator** (`gas_drying`, a `ChemRecipe.Kind`; Zeolite Catalyst worn): Natural Gas 1000 -> Dry 950 + Water 50 (Heated, 200 t; or High pressure, no heat, 140 t); Biogas 1000 -> Methane 550 + CO2 200 (Heated).
- Sinks: Propane / Butane 3000 -> LPG 1000 (Gas Compressor); Methane 1500 -> Liquid Methane 500 (Cryo Chiller, cryogenic).
- Crafting: Bronze Booster holds a Thermal Mechanism; Steel, Titanium and the Dehydrator a Chemical Mechanism.

## Testing

Temporary game test: a Creative Motor facing down on top of a booster sets the speed (`generatedSpeed.setValue`). Not yet seen in a client: booster models, shaft, gauges, JEI text placement.
