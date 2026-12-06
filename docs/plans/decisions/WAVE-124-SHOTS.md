# Wave 124's shots pass (2026-12-06)

Taken on the Windows machine (GPU shared) from main 118dca60b, looked at one by one. Key PNGs are copied to
`G:\Temp\w124\key` (not in the repository). No code or data was changed: nothing here was a cheap fix of mine, and the
Carpathia terrain and Lumiose are being edited in other worktrees.

## 47 · WD7a, the clothing floors (`interiors store`, `interiors workd`, `boutique`)

| Shot | Seen | Verdict |
|---|---|---|
| `in_store_08_VeilstoneStoreWear` | a floor with two clerks' L-counters, three wardrobes in each back corner, two tables, plants, the lift in the back wall, the stairs block | ok |
| `in_store_09/10/11` Celadon 6F, Goldenrod 7F, Lilycove 6F | read as proper rooms of the same plan: counters, wardrobes, tables, one lift door | ok, but all three are the same picture (same plan, same clerks, same props): a finding for variety, not a fault |
| `in_store_02..06` the re-signed Veilstone floors | unchanged plans, nothing wrong | ok |
| `in_w26_lift_floors` | Veilstone's lift question lists ROOFTOP, 5F, 4F, 3F, LOWER FLOORS, NEVER MIND: the clothing floor is the "5F" and the roof is its own entry, which matches the script (`Fifth floor: Sinnoh Wear`) | ok |
| `in_w25`, `in_w28` | lift doors and the roof on arrival | ok |
| `bq14_home_wardrobe` | the home wardrobe with a SINNOH heading under "Your Own Hat" / "No Hat", Q/E Region in the key hints | ok for one region |
| `bq08_tops` | the boutique's tops, prices, the Winter Coat tried on | ok |

Not shot (no mode yet, still owed): each floor's counter open on the wardrobe screen; the home wardrobe with clothes of
several regions and a FOUND heading (the `boutique` mode owns only Sinnoh's); turntables of the new hat kinds; a scattered
garment's ball in the field.

## 23 · Z22, Lumiose's Wild Zones (`wildzones`, names `wz10` to `wz21`; the `lumiose` mode's wz10 and wz20 are others)

| Shot | Seen | Verdict |
|---|---|---|
| `wz10_zone1_gate` | two black posts with a green lamp and yellow hazard bands standing in a fence line on a paved street, a fenced field of grass beyond, a Pokémon in it | reads as a gate |
| `wz11_zone1_inside` | the player in long grass inside the fence, three Pokémon in sight, the fence and posts behind | ok |
| `wz12_zone2_keeper` | a keeper in dark uniform stood at the posts, plaza with fountain | ok |
| `wz14_zone3_open` | the fenced field, grass uniform | **finding**: a house roof in the foreground covers the left post from this camera, and no wild Pokémon is in sight (0) |
| `wz16_zone1_gate_night` | lit windows, the posts' lamps yellow at night | good |
| `wz20_rogue_mega_entry` | Mega Absol on its platform with six crimson flame wisps and violet motes drifting round it; line "Foe Absol burns with a rogue's crimson aura!" | the aura reads but is faint at this size; the HP box says "Absol", not the Mega's name (the box shows the species; ok by the rules) |
| `wz20b_rogue_mega_menu` | the same at the menu | ok |

The user's question (do the posts and the aura look right) can be answered: the posts yes; the aura is subtle, fewer or
larger wisps would make it read at the overview camera.

## 46 · CP20, the plateau's towns (a scenario of `at3 Carpathia <marker>`)

All before the other agents' terrain reshape; they agree with the plan's own list.

| Shot | Seen | Verdict |
|---|---|---|
| `scn_w124_route9_west`, `_middle`, `_east` | a straight sandy path in a long grass valley between two sheer grey banded walls as high as the picture; the east end opens to Chipeana's roofs | the walls are the known fault (reshape owed). **New**: at `_east` a hard-edged dark rectangle lies over the grass and the path stops against it: a shadow-cascade or lighting boundary on the ground, not a terrain shape |
| `scn_w124_chipeana_square`, `_n` | a very large bare paved disc with a lone tree, the GYM hall (long low roof, GYM sign over its glazed door), houses far apart; at the right edge a second hard dark rectangle | square wide and bare (known); the rectangle again |
| `scn_w124_chipeana_center` | the Pokémon Center from its door: red roof, ball sign, blue glass | good; the sand path ends a few tiles short of the door |
| `scn_w124_chipeana_gym` | the Gym's door in a long hall with a brown roof | reads, plain |
| `scn_w124_plateau_top`, `_great_face` | a high meadow, banded grey wall behind, moss-topped rounded pillars standing in a row | the faces read as rounded green posts, not carved (known) |
| `scn_w124_ochisoara_square`, `_east` | the village square with houses, a tree and a person | **not seen**: the market, its clock tower and the stalls of I-1 are out of frame from these markers; a view of them is owed (the markers have no market place of their own) |

## Faults left (for the owners)

1. Carpathia: a hard-edged dark rectangle on the ground at Route 9 east and Chipeana's square (probably the shadow map's
   reach or a cascade border); look at it when the terrain agents have merged (46 · CP20).
2. Carpathia's mountains, stone faces and bare square: known, owned by the plateau reshape.
3. Ochișoara's market is unshot; give it a marker (`market_square`) and a shot.
4. Lumiose's zone 3 post hidden by a roof and no Pokémon in sight at `wz14`; the rogue's aura is faint (23 · Z22).
5. The three far floors (Celadon, Goldenrod, Lilycove) are one plan: vary props or clerks if the user minds (47 · WD7a).
