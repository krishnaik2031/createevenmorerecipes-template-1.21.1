# Sifting Industry update

<!-- tldr -->
**TL;DR** Sifting Industry extends the Workshop's Kinetic Sifter (machine notes: `workshop.md` "Kinetic Sifter + Compressed Kinetic Sifter"). Built so far: chat 1, six meshes; chat 2, mesh upkeep (Mesh Loom, coatings, Mesh Rack, Hand Sieve).
- **Ladder** (`MESHES` in `tools/workshop/gen_sifter_recipes.py`): string, netting, iron, bronze, cast_iron, steel, titanium, blazesteel, cryosteel.
- **Side-grades** (`SPECIALTY`, same file): coarse, fine, magnetic, silk. Not rungs: each reads one ladder column and keeps part of it.
- **Rules**: nuggets only, at most 4 per item (veridium gravel, washed, on Cryosteel is exactly 4.0); lava hot wash only on `LAVA_MESHES`.
- **Upkeep** (`workshop/meshes/`, generator `tools/sifting/gen_mesh_upkeep.py`): see "Mesh upkeep (chat 2)".
<!-- /tldr -->

## Meshes (chat 1)

Items in `Sifters` (all `MeshItem`, so Unbreaking, Mending and Trip Anvil repair work), trays in `SifterClient.trayFor`, tray textures and icons from `tools/workshop/gen_sifter.py`, recipes `recipe/crafting/<id>.json` (frame corners + plus-shaped wires).

| Mesh | Uses | Time | Metals | Crafted from (corners / wires) | Repair |
|---|---|---|---|---|---|
| Titanium | 10240 | 0.25 | x2.5 | gated Titanium Rods / Titanium Nuggets | Titanium Nugget |
| Cryosteel | 24576 | 0.15 | x3.2 | gated Cryosteel Rods / Cryosteel Wire | Cryosteel Wire |
| Coarse | 1024 | 0.35 | none | Andesite Alloy / flint | flint |
| Fine | 512 | 0.7 | none | Copper Sheets / Netting | Netting |
| Magnetic | 1536 | 0.5 | iron, nickel x2.5 | Iron Rods / Iron Nails, Electron Tube in the middle | Iron Nails |
| Silk | 384 | 1.0 | none | Golden Sheets / string | string |

- Ladder organics above Bronze are the Bronze value x `EXTEND` (cast iron 1.1, steel 1.2, titanium 1.3, blazesteel 1.4, cryosteel 1.6). Sherds: steel 0.3%, titanium 0.4%, blazesteel 0.5%, cryosteel 0.7%.
- Specialty profile keys: `access` (highest group minimum it works on: coarse/fine iron, magnetic/silk bronze), `column` (table column read), `keep`, `factor`, `metals` + `mult`, `sherds`. A (group, mesh) pair with no results gets no file.
- Coarse keeps `COARSE_ITEMS`; Fine keeps everything outside `MINERALS`; Silk keeps results worth at most `RARE_EV` (0.1) on the Iron Mesh column. None gives cobblestone or anything that crushes back into gravel.
- `red_rock_grit` washes on every mesh.
- JEI: `info.workshop.sifter_meshes_high` and `sifter_meshes_special` (hand-copied numbers). Advancements `workshop/titanium_mesh`, `cryosteel_mesh`, `specialty_mesh`.
- `gen_components.py` and `gen_smallparts.py` fail when a hand recipe consumes a component or Bits & Bobs part (why titanium uses nuggets).
- Not seen in a client.

## Mesh upkeep (chat 2)

Package `workshop/meshes/` (holder `MeshUpkeep`, client `client/MeshUpkeepClient`, JEI `compat/jei/MeshUpkeepInfo` + `WeavingCategory.createMeshWeaving`). `tools/sifting/gen_mesh_upkeep.py` owns `recipe/mesh_weaving/`, the three blocks' models, blockstates, loot, crafting recipes, `tags/item/hand_sieve_meshes`, advancements `workshop/{mesh_loom,coated_mesh,hand_sieve}` and lang; rerun it after changing a mesh crafting recipe or `HardwareRepairs`.

- **Mesh Loom** (`mesh_loom`, 4 SU/RPM, shaft below, 4 in / 4 out, arm point; `recipe type mesh_weaving`, `MeshWorkRecipe extends WeavingRecipe`). Four recipes per mesh: weave (crafting recipe minus 1 of each of its two commonest ingredients, 200 ticks), `repair_` (mesh + its `HardwareRepairs` part: +50% durability, twice the Trip Anvil, 80), `wax_` (mesh + 4 Honeycomb, 100), `gild_` (mesh + 4 Golden Sheets, 100). Upkeep is told apart from weaving by the result also being an ingredient; it keeps the fitted stack (enchantments, coating). Repair needs a damaged mesh, coating a mesh without that coating. Recipes are tried most ingredients first (Magnetic holds Iron's parts).
- **Coatings** (`MeshCoatings`, component `mesh_coating`, one per mesh, gold tooltip line): `waxed` skips 50% of wear; `gilded` multiplies chances below 1 by 1.25, except `no_chance_boost` (metal) results and tag results, so the 4 nugget cap holds.
- **Mesh Rack** (`mesh_rack`, 6 hooks, item handler on every side, comparator). A Sifter whose mesh breaks takes the same item from a rack on any of its 6 faces (`MeshRackBlockEntity.takeSpare`).
- **Hand Sieve** (`hand_sieve`, pre-Bronze, planks, sticks, string): mesh tag `hand_sieve_meshes` (string, netting, iron, coarse, fine), 6 empty-hand clicks per item, dry `sifting` recipes only, drops pop out above, mesh wear and coatings apply. No item handler.
- Not seen in a client.
