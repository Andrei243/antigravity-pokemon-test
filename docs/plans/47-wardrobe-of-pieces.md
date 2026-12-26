# Plan 47 · A wardrobe of pieces

Written 2026-11-12, before any session, at the user's request, from the Blender work of the same day (`.claude/skills/blender/SKILL.md`; `tools/BlenderAnim/blender/sculpts/hero.py` and `hero_outfits.py`).

**Goal**: the player dressed from pieces that are modelled once and coloured at the moment they are worn. A character is a body in parts, a hair cut and a garment in each slot, each a mesh of its own on one skeleton; a garment carries zones and no colour, so every colourway and every dye is the same mesh; a garment says which parts of the body it covers, and those are not drawn. The wardrobe, the boutique, the salon, the dye house and the introduction keep working as they do, on the same garments by the same ids, and saves keep loading with no version raised.

What a player notices: clothes with their own shapes (a cap that is a cap, a tee whose sleeves end on the arm), many more garments for the same work, and any garment in any colour.

## Where we are

- **The wardrobe today** (plan 11 · C9, C10; plan 43 · LF3): an `Outfit` (`Core/Outfit.cs`) is a garment id in each of five slots (`Hat`, `Top`, `Bottoms`, `Shoes`, `Bag`) and the salon's four parts (hair cut, hair colour, eyes, skin). `Data/clothes.json` has 39 garments, each a shape by flags (`hat: Beret|Cap`, `shortSleeves`, `coat`, `stripes`, `scarf`, `shorts`, `skirt`) with a `color` and an `accent`; a dyed garment is a garment of its own beside the plain one (`Wardrobe.Dye`). Only drawing reads an outfit: the look's name dressed (`PLAYER@red_cap.-.-.-.-`) keys the rig, its sprites and its mesh cache.
- **How a person is made today**: `CharacterModels` sculpts every look whole with the SDF kit, chibi (19 bones, four builds) or grown (26 bones, five builds, plan 30 · FM4), meshes it once and caches the mesh. A rig may already hold its clothes apart from its body (`CharacterRig.Clothes`, `ClothesShell`) and what it holds (`Held`). The face is not in the mesh: a patch of the head (`FacePatch`, `FaceUVs`, `FaceLayout`) takes textures the engine paints (`CharacterFaces`), which is where expressions, blinking and the speaking mouth (plan 26 · V6) come from. Field sprites are baked from the rig (`CharacterSprites`).
- **A third kit exists as a prototype on `main`** (not in the tree this plan was written in): `CharacterModels.Modelled.cs`, lofted surfaces by `PolyBuilder` on the grown frame and skeleton, the grown Teen hero only, behind `CharacterModels.Modelled` (`SHOTS_MODELLED=1`), with its own painted face (`ModelledFaces`). Style guide, "Modelled characters (prototype)".
- **No character is read from a file.** Model files are read for species only (`ModelOverrides` in `Graphics/ImportedModels.cs`).
- **What was tried in Blender on 2026-11-12** (drafts, nothing in the game): the boy hero on the chibi `Kid` frame's joints as 18 pieces in one `.glb` (7.8 MB): a body in six parts, eyes and face marks as pieces on the head, one hair cut, two hats, two tops, two bottoms, shoes, a bag, a scarf. Each piece is a node named `<slot>.<Shape>`, skinned to one armature, with extras `colours` (`zones` or `true`), `tint` (`skin`, `hair`, `eyes` or the garment's own) and `hides` (the body's parts it covers). A piece of zones has vertex colours that say how much of each zone a point is (red primary, green accent, blue white, none ink). `hero_outfits.py` read the file back as an engine would and rendered four outfits on one board with an arm raised and a knee bent. Checked: names, extras, one armature and exact zones survive the export and the import; garments follow the body in that pose with the covered parts left out.
- **What the draft is not**: it has no clips; its head alone is 25,010 vertices; it is one frame of nine (chibi Kid; not the girl, the other builds or the grown kit); a hat that covers the brow hides the fringe; its eyes are baked pieces, so as it stands it could not blink, change expression or speak.

## Design

### Pieces, zones and what is hidden

The three ideas are independent of how a piece's mesh is made, and are the plan's core:

1. **A piece a slot.** Body parts (`head`, `torso`, `arms`, `hands`, `legs`, `feet`), `hair.<HairCut>`, `hat.<Headwear>`, `top.<shape>`, `bottoms.<shape>`, `shoes.<shape>`, `bag.<shape>`, and `extra.<what>` for what a garment brings with it (a scarf). The names are the game's own words, so a row of `clothes.json` names its piece with one new field, `piece`, beside its `color` and `accent`.
2. **Zones, not colours.** A piece holds up to four zones (primary, accent, white, ink); the garment's `color` and `accent`, or the salon's skin, hair and eye colours, fill them when the rig is built. A dye stops being a second garment's mesh: it is the same piece with other colours. Stripes are the accent zone: a plain tee is a striped tee whose accent is its colour.
3. **A garment hides what it covers.** `hides` lists body parts; a part hidden by anything worn is not drawn, so nothing pokes through in any clip, and a garment needs no exact fit to the skin.

The rig keys stay as they are: an outfit's key already names every garment, so a rig assembled from pieces is cached and baked to sprites under the same name.

### The face stays the engine's

A head built from pieces keeps `FaceLayout`, `FacePatch` and `FaceUVs` exactly as a sculpted head has them, so `CharacterFaces` goes on painting expressions, blinks and the speaking mouth. The draft's baked `face.eyes` and `face.marks` pieces are dropped; the salon's eye colour stays a parameter of the painted face. WD1 verifies that a patch can be cut from a head that came from a piece (the modelled prototype on `main` already does it for its own head, by the skin's colour).

### Where a piece's mesh comes from (decision 1)

Two routes give the same pieces, zones and hiding:

- **(a) Pieces built in C#**, by the modelled kit on `main` (or the SDF kit) split into pieces. Everything the engine has today carries over (the frames of every build, the face, layered clothes, the cache); nothing new is shipped; Blender is where a shape is tried and looked at before it is written in C#.
- **(b) Pieces read from files** made in Blender (`sculpts/*.py`): a `.glb` a build, read by a new reader for people beside the species' one. Shapes are free of the kits' vocabularies, but each build needs its own file, the files are megabytes each, Blender becomes a tool every session that touches clothes needs, and the reader must rebuild what the kits give for nothing (a face patch, outline shells, eight-way sprites at 32 texels from a mesh of 100,000 vertices).

**Recommended: (a)**, with the hero's Blender file kept as the reference the C# pieces are judged against. It gets the new wardrobe into the game soonest and loses nothing a player has now. (b) remains open for single showpiece garments later; the format above is ready for it.

### Builds and fit

A garment must fit every build that may wear it: the chibi boy and girl (`Kid`), and the grown hero of the free-movement regions (plan 30). Under route (a) a piece is a function of the frame, as every part of the kits is, so one definition fits all builds. Under (b) it is a file a build. The player is the plan's scope; other people keep their whole sculpts until the user asks otherwise (decision 2).

### What must not move

Saved outfits and wardrobes, garment ids and prices, the boutique's stock, the salon's lists, the dye house, the introduction's sets, the Trainer Card's art, the bands' portraits and the field sprites of everyone who is not the player. An outfit with nothing chosen must draw the plain look (decision 3 says whether "as before, to the texel" or "in the new pieces").

## Decisions for the user

1. **Where a piece's mesh comes from**: (a) built in C# by the modelled kit, Blender as the sketchbook (recommended), or (b) read from Blender's files.
2. **Who is dressed from pieces**: the player only (recommended), or also the named cast, or everyone.
3. **The plain look**: the boy and the girl with nothing chosen stay exactly as they are drawn today (recommended: yes until WD3's gate, so no shot moves), or are redrawn in pieces at once.
4. **Which kit first**: the chibi player of Sinnoh to Unova (recommended, where most of the game is played), or the grown player of Kalos on.
5. **New garments**: how many shapes are wanted in the first set beyond today's (a hoodie with its hood, a skirt, a coat, boots, a second and third bag), and whether new slots are wanted (gloves, glasses, a neck slot for the scarf). A new slot is a field of `Outfit` and of the save, so it is asked here and not assumed.
**Said by the user on 2026-11-13**, before the five were answered: the grown characters are to be remade too, not only the chibi ones. So decision 4 is no longer either-or: both kits are in scope, WD5 is a session of the plan and not an afterthought, and WD1's prototype shows a grown hero beside the chibi one. Decisions 1, 2, 3 and 5 are still open.

## Sessions

Prefix `WD`. Sizes are sessions; `H` needs the harness, `U` waits for the user.

### WD1 · The prototype and its gate (1 session; H, U)
Style guide first ("A wardrobe of pieces": pieces, zones, hiding, the face). Then, behind a switch that is off (`CharacterModels.Pieces`), the chibi boy assembled from pieces by decision 1's route: body parts, one hair cut, today's Beret and Cap, jacket and tee, trousers and shorts, shoes, a bag; zones filled from `clothes.json`'s colours; `hides` obeyed; the face patch kept. A harness mode (`wardrobe`, not part of `all`) shoots the turntable of six outfits beside today's, the field sprites, a walk and a run, a talk with the mouth open and every expression. It prints vertices a rig and the time to build one. **Gate**: the user looks at the boards and says go, change or stop.

### WD2 · Every garment of today as a piece (1 to 2 sessions; H)
Each of the 39 rows of `clothes.json` names its piece; the girl's frame and her own clothes; dyes fill zones (a dyed id stays a valid id that resolves to the same piece and other colours, so saves load). `WardrobeScreen`, the boutique, the salon, the dye house and the introduction are driven through their own steps in the harness with the switch on. Tests: every garment has a piece, every piece's `hides` names body parts that exist, an outfit's rig is the same every build (cache key), no save version raised (`SaveCorpusTests`).

### WD3 · The switch thrown (1 session; H, U)
The player is drawn from pieces everywhere a rig is drawn: the field's sprites, battle, the Trainer Card, the bands, the photo modes. `diff` of the modes that show the player against the commit before, every moved shot looked at. **Gate**: the user's eye on the boards; a no leaves the switch off.

### WD4 · New shapes (1 to 2 sessions; H)
Decision 5's first set, each tried in Blender on the hero's file, approved from a board, then made a piece and a row of `clothes.json` with a price and a description (`ContentCheck`, `TextTool report`).

### WD5 · The grown player (1 session; H)
The same pieces on the grown frames of the free-movement regions, with plan 30's kit.

### WD6 · Optional, on the user's word
The cast or everyone from pieces (decision 2); new slots (decision 5); pieces read from files for showpieces (route b).

## Needs and gives

- **Needs**: nothing built later. Under route (a) it builds on the modelled prototype on `main`, so it starts from `main` and after whoever owns that prototype says it is steady. It touches `CharacterModels`, which plan 30 and plan 43 also touch: one of them at a time.
- **Gives**: plan 43 (the player's life) a salon and a dye house whose work is colours only; plan 46 a wardrobe a new region can add shapes to; the Blender skill a second kind of model to practise on.

## The user's answers of 2026-11-13, and what that session built

Asked in a session whose request was "remake the game's characters, chibi and grown, with the Blender skill", the user answered three questions, which settle decisions 1 and 2 otherwise than this plan recommended and overrule "The face stays the engine's":

1. **Route (b)**: the game reads the files made in Blender.
2. **Everyone, the whole vocabulary at once**: every build of both kits, every hair cut, hat, garment and thing held; not the player alone, and no gate between the pilot and the rest.
3. **The face is modelled in Blender**, a piece to a state, in place of the painted patch.

Decisions 3 to 5 were not asked. As built, decision 3 answers itself: with no file nothing moves, and with a file every look of that build is drawn from it.

**Built** (style guide, "Characters from files", is the format's reference):

- `Graphics/CharacterFiles.cs` (GPU-free): the reader (a file a build, pieces by node name, bones found on the engine's skeleton by name, extras `colours`, `tint`, `hides`), `Wanted` (the pieces a look wears), `FacePieces`, `Palette` and `Fill` (zones), `Assemble`, `HiddenBy`. `CharacterModels.Files.cs`: `BuildFromFile`, which `CharacterModels.Build` asks first and which answers only when the build's file holds every piece the look wears, and `FramesJson`, the engine's frames and skeletons for Blender's scripts. `CharacterRig.File` and `FaceState`: the modelled face's meshes, made the first time each is drawn. `GltfNode.Extras`.
- `tools/BlenderAnim/blender/peoplekit.py` (shapes in the game's axes, zones, lathes and rings), `people_frames.json` (held to the engine by `CharacterFilesTests`), `sculpts/people_chibi.py` (89 pieces a build: all four chibi builds) and `sculpts/people_grown.py` (the nine grown files), `tools/dev/people.sh`.
- The wardrobe needed nothing: an outfit already becomes a `CharacterStyle` (`CharacterStyle.Dressed`), and the pieces are chosen from the style. Garment ids, the boutique, the salon, the dye house, the introduction and saves are untouched. So WD2's "each row of `clothes.json` names its piece" is not needed while garments are shapes by flags; it comes back with WD4's new shapes.

**Not done, and the user's to decide**:

- **Where the files live: decided by the user on 2026-11-13, built at release.** No file is ever committed (`/assets/characters/` is git-ignored). The release workflow's `characters` job downloads Blender 4.5.10 LTS, runs `tools/dev/people.sh --strict` (which fails unless all thirteen files are made) and every zip ships them as `Assets/characters`, under the manifest `--verify` checks; the game reads that folder beside its executable after `overrides/characters` and `assets/characters`. **The job has never run**: it was written on the Windows machine and wants a first run by hand (`workflow_dispatch`, which makes a draft) before a tag relies on it. A developer builds them for a look with `tools/dev/people.sh <out dir>`, or into `assets/characters` at the repository's root to play with them (`tools/dev/people.sh --here`). The zips grow by the files' size, about 330 MB before compression: shrinking them (coarser hair, 16-bit positions) is still worth a session.
- **The look itself wants the user's eye**: boards of the chibi cast and the grown turntables beside today's were shown at the session's end; nothing is approved yet.
- WD4 (new shapes, new slots) and the pieces' own `clothes.json` field.
- **Measured** (`CHARACTER_FILES=<folder> dotnet test PokemonPlatinumTests --filter CharacterFilesTests` writes `sweep.txt` there): all 830 looks of the table in both kits are made from the twelve files their builds use, none falls back, the largest mesh is 40,798 vertices; a file is read in 50 to 150 ms and holds 25 to 33 MB, and nothing lets a file go once read (about 340 MB with every build in memory, which a crowd of every build would reach; freeing a build nobody stands in is owed).
- **Where the first pass is worse than the sculpts** (seen on the boards): the grown coats are closed, where the sculpt's stand open over the shirt; a grown coat over a skirt shows two tiers; the broad build's shoulders are boxy; hair is lumpier in both kits, Swept and Bun most; the swim bottoms' leg edge fights the thigh; the grown neck openings and the vest's V are a little stepped; the grown eyes are small.
- **Owed in the scripts**: `people_grown.py` calls `pp.k.build` itself to pass `band` and `wband`, which `People.piece` should take, and its `garment_body` reaches into the kit's parts to flatten a hem; hair's vertex counts (up to 17,000 for a long cut) are where a file's size would come down first.
- `--safe-mode` and `CharacterFiles.Enabled = false` draw everyone from the sculpting kits, which therefore stay.

## WD2 as built (2026-12-22)

The boards of WD1 were approved on 2026-12-14. Since route b the files held a piece for every garment already, so WD2
is what was wrong or missing when each of the 310 rows of `clothes.json` was put on both players and looked at beside
the kits' own. **Still no switch thrown: with no file, every picture is the one it was.**

- **A garment names its piece** (`CharacterFiles.PieceOf`): by its switches, or by a new optional field `piece` of its
  row where they can't say it. Three rows have it, `red_jacket`, `black_jacket` and `forest_hoodie` (`"Jacket"`, until
  WD4 has a hood). `CharacterStyle.TopPiece` carries it, and only the files read it. Before this the boy, whose own top
  is a jacket, wore **every** top as a long-sleeved zipped jacket, tees and stripes among them, and the girl wore the
  Red Jacket as a plain shirt.
- **A coat** is worn buttoned (the girl's way) or open over the shirt, a new piece `extra.Front` in both kits (the grown
  coats' "closed" of WD1). It falls to just over the knee as the kits' does, over any skirt, which is left out under it
  (the "two tiers", and a skirt that stood through the coat's waist), and clears the trousers' hips in the grown kit, where its
  front goes with the thigh under it (`follow_thighs`), so a running knee carries the cloth with it instead of standing
  out through it.
- **Mended in the scripts**: the chibi skirt was wholly in its shade colour with only its hem lit; the chibi Sad and
  Angry brows were each other's; the crown's locks made a pointed tent of five cuts in both kits and the back's locks
  hung apart over a bare nape; Long had dark holes behind; the fringe came out through caps and brims; the Afro and the
  Bun had nothing of their own under a hat and came through it (`hair.Afro.hat`, a low knot); the crowns of hats were
  faceted; a cap's button was in the peak's colour; the shoes stood up the leg like socks.
- **Shading**: a chibi rig made from a file is shaded as the kit's (`SoftenFace`, `SoftenHair`): half the face went brown
  seen from the side.
- **The harness's `wardrobe` mode** (not part of `all`; `tools/dev/people.sh <out dir>` first): `wd00` to `wd05`, one
  garment of each shape and every cut, bare and under a cap, on both players, the kits' row over the files'; `wd06` every
  dye; `wd07_*` six outfits walking, running, sitting and cheering; `wd08` the five expressions, a blink and a syllable.
  `WARDROBE_KIT=grown` shoots the same on the grown players (`wdg*`). It says `!!` for a look that fell back to the kits.
  The screens (the boutique, the wardrobe at home, the salon, the dye house, the introduction) are the `boutique`,
  `lifestyle` (`LIFESTYLE_PART=salon`) and `intro` modes run with the same out dir.
- **Tests** (`CharacterFilesTests`): every garment is a piece both scripts make, and what a piece hides is a part of the
  body; the same piece on both players; a dye is the same pieces in other colours; the coat's rules; and with
  `CHARACTER_FILES=<folder>` every garment and every cut, on both players in both kits, made from the built files the
  same twice. No save field, no version, no id changed.
- **Seen and left** (for WD3's gate or WD4): the grown Swept and Bun keep two ridges over the crown; the grown neck
  openings are a little stepped; the bag shows through long hair with both arms up; a grown sitter's
  coat is one barrel over both knees with a little of the thighs showing behind (as before); stripes are the garment's accent
  colour all the way down the sleeves, where the kits paint two bands (and lighten a dark top's); boots, sandals and
  satchels are still the one shoe and the one backpack, as the kits have them (WD4).
- **To build the files again**: a developer's `assets/characters` from before this day still works (an open coat only
  lacks its front) but has the old faults until `tools/dev/people.sh --here` is run.

## Clothing floors (2026-11-22)

The user's answers of 2026-11-22 ([ANSWERS-2026-11-22.md](decisions/ANSWERS-2026-11-22.md)) settle **decision 5**:
every garment it named (a hoodie with its hood, a skirt, a coat, boots, a second and a third bag), **no new slots**, and
"a lot more clothing", with **a new floor of clothes in each region's mall or department store**, in that region's look.
A docs-only session the same day wrote the list the answer asks to be shown first:
**[WD-clothing-floors.md](decisions/WD-clothing-floors.md)**. In brief: eleven floors (Veilstone's new 5F under its
rooftop, Celadon's 6F, Goldenrod's 7F and Lilycove's 6F by their lifts, a third floor of Shopping Mall Nine, an upper
floor of Lumiose's boutique, Royal Avenue's Megamart 2F, the standing boutiques of Motostoke and Mesagoza given doors,
Hisui's locked clothier opened, and Carpathia's capital store with plan 46 · CP24), about 30 garments a floor, **324
new rows** (70 in decision 5's six new shapes, 86 in shapes the kits already draw, 144 recolours, 24 in four regional
shapes: a flat cap, a uniform tie, an embroidered blouse, a fur hat). It adds a session **WD7** (three parts: the grid
stores, the drawn stores and the mall, the open regions), grows **WD4** to two sessions, and asks eleven questions,
each with a default. **Waiting on the user**: the list, the counts and the eleven questions; nothing of WD7 is built
before the answer.

## WD7a as built: the grid stores (2026-12-06)

- **Four floors**: `VeilstoneStoreWear` (between the fourth floor and the roof, by stairs and lift),
  `CeladonCity_DepartmentStore_6F`, `Goldenrod_DeptStore_7F` and `LilycoveCity_DepartmentStore_6F` (by their lifts).
  Each: a clerk (`wardrobe "veilstone"`, `"celadon"`, `"goldenrod"`, `"lilycove"`), a dyer, two shoppers, a directory
  sign. Floor names are the proposal's placeholders.
- **81 floor rows** of today's shapes (Veilstone 20, Celadon 20, Goldenrod 19, Lilycove 22). **Owed to WD4, 45 rows**:
  Veilstone 16 (3 hoodies with hoods, 3 parkas, 3 tall boots, 3 shoulder bags; 2 buttoned contest coats and 2 vests),
  Celadon 10 (8 of decision 5's shapes, the waist bag among them, and 2 jackets), Goldenrod 11 (6 of decision 5's; 3
  robes and 2 vests), Lilycove 8 (6 of decision 5's, the long skirt among them; 2 vests).
- **60 scattered garments** (`found` in `clothes.json`), 30 given and 30 found, 15 a region: **the placements below
  wait for the user's confirmation**.
- **New in the language**: `wardrobe give "<id>"` and `wardrobe find "<id>"`; a field ball may hold a script in place
  of an item. No save field and no version.
- **The home wardrobe is sorted** (the proposal's question 8, which its table puts in WD7a): headings by region and
  "FOUND", the shoulder buttons between them.
- **The sort**: the answers sheet calls it WD8; the proposal's table and question 8 put it in WD7a, where it is built.
- **Owed**: Romanian names and descriptions (17 · N6) and the new lines' Romanian; the signs' and lifts' Romanian is
  stale; the voices of the new lines (Kanto's are listed in `VoiceKantoTests.OwedTakes`) and of the lifts' changed
  lines; Celadon's woman who gives the Dance Skirt still says afterwards that the store has five floors.
- **Shots owed** (no GPU in this session):
- **Shots taken, wave 124** (`decisions/WAVE-124-SHOTS.md`): the four clothing floors, the lift question and the home wardrobe look right; still owed: a counter open on the wardrobe, the wardrobe with several regions, the new hats' turntables, a scattered garment's ball.
  - `interiors <dir> store`: `VeilstoneStoreWear`, `CeladonCity_DepartmentStore_6F`, `Goldenrod_DeptStore_7F`,
    `LilycoveCity_DepartmentStore_6F` (added to the mode's store list), and the Veilstone floors re-signed.
  - `interiors <dir> workd`: `in_w26_lift_floors` (the new question), `in_w28_lift_arrived`.
  - `boutique`: the home wardrobe's shots, now with headings where more than the free garments are owned.
  - New, with no mode yet: each floor's counter open on the wardrobe screen; the home wardrobe with clothes of several
    regions; turntables of the new hat kinds on both players (Beanie, Visor, Headband, Bandana, WideHat, Fedora,
    Cowboy, Bow), chibi and grown; a ball of a scattered garment in the field (deep snow on Route 217 above all).

### WD7a, second sitting: the floors made each their own (2026-12-16)

The user found Celadon's, Goldenrod's and Lilycove's floors the same room and Veilstone's the same but for its
escalators, with no clothes on show: "they should differ, I leave it to you to decide how".

- **A plan of its own to each floor**, within its store's other floors' rules (the back wall three rows deep; the lift
  where the store's lift stands on its other floors, as near as the room lets): Veilstone 22 by 15, its escalators and
  lift where they were, a ring of fittings round its stairwell; Celadon 14 by 16, tall like its fifth floor, the lift
  in the west of the back wall; Goldenrod 25 by 13, wide like its sixth, the lift in the east; Lilycove 18 by 12, the
  lift at the west end. The clerk, the dyer and both shoppers stand somewhere else on every floor, the clerk and the
  dyer each behind a counter of their own placing (a counter across the floor or along it).
- **A finish to each** (`HallStyle.StoreStone`, `StoreBright`, `StoreBrass`, `StoreSea`, the map's `hall`; the
  room stays `PokeMart`): Veilstone cool stone flags and a wood wainscot, Celadon white and mint tiles and green,
  Goldenrod honey parquet under brick walls with a brass rail, Lilycove white and pale blue tiles with a sea-blue
  lozenge under waves; the counters take the finish's colour (style guide, "Rooms", "The clothing floors").
- **Clothes on show**: five fittings at the end of `PropType` (`GarmentRail`, `Mannequin`, `HatStand`,
  `FoldedShelf`, `ShoeDisplay`), painted by `Graphics/StoreArt.cs` in each finish's wood, metal and eight cloths,
  blocking nothing by themselves; 15 to 22 of them to a floor.
- **The dyers' last lines** differ floor by floor (rewritten in place, so no line's key moved; English and Romanian).
- **Old saves**: no world version was raised. The clerks' and dyers' places behind the counters were laid over tiles
  nobody could stand on before (the old counters' pockets, walls, or ground the old 15 by 12 rooms didn't have), so
  every tile open in the old floors is open and reached from the lift today or taken by something (checked once
  against the old maps by script). A save on a taken tile, or beyond Celadon's narrower walls, is moved by
  `SaveData.PlaceOn`: the three imported lifts reach their floors by a script's warp, so no warp leads back in, and
  `PlaceOn` now falls back to `SaveData.SteppedInto`, the open tile the room's first way out is stepped into from
  (`AGameSavedOnATileTakenNowWakesWhereTheLiftIsReached`; before, such a save kept its tile, in a wall). A save on a
  tile where a shopper stands now wakes on the shopper's tile, as any save under a person does.
  The lifts put the player down inside each floor's own door (the three imported stores' lift scripts changed their
  tile; `TheLiftPutsThePlayerDownInsideTheFloorsDoor`).
- **Tests**: `EachFloorHasItsOwnPlanFinishAndClothesOnShow`, `TheFittingsWallsAndFloorsAreEachFinishsOwn`, the two
  above, the counters' test widened to a counter on any side; the fittings in BuildingTests' list of things that stand
  on the floor.
- **Still owed**: the voices of the four dyers' new last lines (stale until generated); the fittings carry no garment
  of the floor's own stock (they are dressed from the finish's cloths, not from `clothes.json`).

### The placements, for the user to confirm

**Sinnoh**

| Garment | Where |
|---|---|
| Meadow Bow | given by Lass (`lass_west`) at 170, 645 of `floaroma_town` |
| Old Fedora | given by Man (`pokemon_breeder_m_1`) at 491, 694 of `hearthome_city` |
| Miner's Beanie | given by Guitarist (`guitarist`) at 279, 749 of `oreburgh_city` |
| Leaf Headband | given by Trainer (`ace_trainer_f`) at 308, 552 of `eterna_city` |
| Honey Tee | given by Rancher (`rancher_1`) at 569, 659 of `solaceon_town` |
| Mud-Proof Shorts | given by Collector (`collector_1`) at 613, 836 of `pastoria_city` |
| Solar Sneakers | given by Pokémon Breeder (`pokemon_breeder_f`) at 848, 785 of `sunyshore_city` |
| Explorer's Backpack | given by Trainer (`ace_trainer_f`) at 454, 516 of `celestic_town` |
| Canal Shirt | a ball at 59, 732 of `canalave_city`, on paving |
| Antique Shirt | a ball at 77, 74 of `eterna_forest`, on grass |
| Snow Skirt | a ball at 304, 309 of `route_217`, on deep snow |
| Iron Trousers | a ball at 179, 588 of `fuego_ironworks_outside`, on path |
| Pedal Sneakers | a ball at 302, 700 of `route_206`, on path |
| Lake Tee | a ball at 721, 770 of `valor_lakefront`, on grass |
| Berry Backpack | a ball at 435, 724 of `route_208`, on grass |

**Kanto**

| Garment | Where |
|---|---|
| Bug Catcher's Hat | given by Boy (`bug_catcher`) at 81, 87 of `pewter_city` |
| Fisher's Cap | given by Sailor (`sailor`) at 295, 230 of `vermilion_city` |
| Warden's Shirt | given by Old Man (`old_man_1`) at 228, 320 of `fuchsia_city` |
| Slugger Tee | given by Man (`fat_man`) at 56, 206 of `viridian_city` |
| Dance Skirt | given by Woman (`woman_2`) at 198, 142 of `celadon_city` |
| Ember Runners | given by Old Man (`old_man_1`) at 71, 391 of `cinnabar_island` |
| Focus Headband | given by Man (`balding_man`) at 273, 63 of `cerulean_city` |
| Ranch Hat | a ball at 307, 323 of `route_15`, on path |
| Dusk Shirt | a ball at 398, 77 of `route_10`, on grass |
| Seafoam Tee | a ball at 215, 341 of `route_19`, on sand |
| Trail Shorts | a ball at 8, 31 of `viridian_forest`, on path |
| Moonlit Trousers | a ball at 258, 61 of `route_4`, on path |
| Downhill Sneakers | a ball at 144, 314 of `route_18`, on grass |
| Safari Backpack | a ball at 368, 276 of `route_13`, on flower grass |
| Intern Backpack | a ball at 334, 137 of `route_8`, on path |

**Johto**

| Garment | Where |
|---|---|
| Sprout Headband | given by Old Woman (`t22_gsoldwoman1`) at 479, 263 of `violet` |
| Apricorn Shirt | given by Woman (`t23_gswoman1`) at 411, 468 of `azalea` |
| Dancer's Bow | given by Boy (`t27_gsboy1`) at 381, 162 of `ecruteak` |
| Beacon Stripes | given by Sailor (`t26_seaman_2`) at 304, 266 of `olivine` |
| Whirl Tee | given by Girl (`t24_gsgirl1`) at 173, 371 of `cianwood` |
| Training Trousers | given by Man (`t30_gsfighter`) at 675, 181 of `blackthorn` |
| Frost Runners | given by Woman (`t30_gswoman3_2`) at 696, 157 of `blackthorn` |
| Harbour Backpack | given by Sailor (`t26_seaman_2_2`) at 276, 261 of `olivine` |
| Contest Straw Hat | a ball at 375, 292 of `route_35`, on path |
| Violet Beret | a ball at 469, 291 of `route_32`, on grass |
| Ilex Shirt | a ball at 21, 37 of `ilex_forest`, on cave floor |
| Mahogany Shorts | a ball at 529, 97 of `route_43`, on grass |
| Azalea Skirt | a ball at 467, 469 of `route_33`, on grass |
| Tuning Sneakers | a ball at 389, 216 of `route_37`, on path |
| Herbalist's Backpack | a ball at 553, 285 of `route_31`, on grass |

**Hoenn**

| Garment | Where |
|---|---|
| Stage Bow | given by Old Woman (`expert_f`) at 514, 107 of `lilycove_city` |
| Soot-Proof Beanie | given by Gentleman (`gentleman`) at 91, 15 of `fallarbor_town` |
| Seaside Tee | given by Man (`slateport_fat_man`) at 221, 271 of `slateport_city` |
| Pedal Tee | given by Boy (`rich_boy`) at 224, 150 of `mauville_city` |
| Canopy Shirt | given by Old Man (`old_man`) at 328, 10 of `fortree_city` |
| Diver Shorts | given by Old Man (`expert_m`) at 690, 134 of `mossdeep_city` |
| Tide Runners | given by Fisherman (`fisherman`) at 491, 274 of `pacifidlog_town` |
| Dust Rider Hat | a ball at 234, 24 of `route_111`, on rock |
| Angler's Sun Hat | a ball at 93, 253 of `route_102`, on grass |
| Encore Shirt | a ball at 142, 151 of `route_117`, on grass |
| Cinder Trousers | a ball at 163, 73 of `route_112`, on grass |
| Canopy Skirt | a ball at 42, 13 of `petalburg_woods`, on grass |
| Rush Sneakers | a ball at 215, 162 of `route_110`, on grass |
| Puzzling Backpack | a ball at 23, 227 of `route_104`, on path |
| Outback Backpack | a ball at 291, 42 of `route_119`, on grass |

## WD7b as built: the drawn stores and the mall (2026-12-06)

- **Four floors**, each with a clerk (`wardrobe "<key>"`), a dyer (`wardrobe dye "<key>"`), two shoppers (one at
  the clothier), garment rows (`Wardrobe` props) and a directory sign, open from the start (no flag):
  - `ShoppingMallNine_3F`, **"3F · Unova Style"** (`mall_nine`): a room of ours up a flight of stairs of ours in the
    mall's upper level, its north-east room (`overlays/shopping_mall.json`: an `exits` tile at 25, 3 and a
    `SideStairsUp` prop at 23, 3; back down to 25, 4). The proposal said "a second escalator": the mall's escalators
    are Black 2's own art, so a flight of the store kit's stairs stands in.
  - `LumioseCity_Boutique_2F`, **"Couture"** (`lumiose_couture`): up stairs at the boutique's west wall (1, 3 → 2F
    6, 3; back to 4, 3).
  - `RoyalAvenue_Megamart_2F`, **"2F · Island Wear"** (`megamart_wear`): up stairs at the Megamart's west wall (1, 4
    → 2F 10, 3; back to 4, 4).
  - `JubilifeVillage_Clothier` (`clothier`): Jubilife Village's warp 5 out of `locked` and given its `doors` row;
    the craftworks (4) and the photography studio (6) stay shut.
- **70 floor rows** of today's shapes (Mall Nine 19, Couture 19, Island Wear 18, the clothier 14), 68 of them from the proposal and two bags of our own beyond it (Castelia Satchel at Mall Nine, Bundle Wrap at the clothier), added so each floor sells every slot as `WardrobeTests` asks. **Owed to WD4, 34
  rows** of the proposal's 102 (68 built + 34 owed): Mall Nine 12 (its hoodies, buttoned coats and boots), Couture 11 (its long skirts and
  short tailored coats), Island Wear 6 (its totes and waist bags), the clothier 5 (its robes).
- **Headings**: `homes` gains `unova` (`mall_nine`) and `hisui` (`clothier`); `kalos` and `alola` gain the new floors.
  `ui.json`'s `outfits.group` gains `unova` and `hisui`.
- **60 scattered garments** (`found` unova, kalos, alola, hisui), 30 given and 30 found, 15 a region, all of today's
  shapes (none waits for WD4): **the placements below wait for the user's confirmation**. Hisui's three givers in the
  village (a weaver, a dyer, a cobbler) are people of ours added to its overlay; every other giver was there already.
  Unova's Route 20 has no ball (its chunks swap with the autumn).
- **No new language, save field or version**: the same `wardrobe give` and `wardrobe find` as WD7a, flags
  `FLAG_WD_GIFT_<ID>` and `FLAG_WD_FOUND_<ID>`.
- **Owed**: the Romanian of the 130 new rows' names and descriptions (17 · N6), of the new lines, signs and people,
  and of `outfits.group.unova` and `outfits.group.hisui` (`UNOVA`, `HISUI`); the voices of the new lines (the
  catalogue's report lists them).
- **Shots owed** (no GPU in this session; `ContentCheck --plan` pictures were looked at instead):
  - `kalos`: `LumioseCity_Boutique` with its stairs, `LumioseCity_Boutique_2F`; `alolarest`: `RoyalAvenue_Megamart`
    with its stairs (`wr31_megamart`), `RoyalAvenue_Megamart_2F`; `unova`: `ShoppingMallNine_1F`'s upper level with
    the stairs (`u170_mall_upper`), `ShoppingMallNine_3F`; Hisui: `JubilifeVillage_Clothier` and the village's open
    door.
  - New, with no mode yet: each floor's counter open on the wardrobe screen; the home wardrobe with the Unova and
    Hisui headings; a ball of a scattered garment in each of the four lands.

### The placements, for the user to confirm

**Unova**

| Garment | Where |
|---|---|
| Lookout Beret | given by Artist (`5`) of `aspertia_city` |
| Bell Tower Tee | given by Artist (`4`) of `floccesy_town` |
| Backstage Tee | given by Man (`5`) of `virbank_city` |
| Runway Bow | given by Pokéfan (`18`) of `nimbasa_city` |
| Dockside Cap | given by Backers (`9`) of `driftveil_city` |
| Flight Trousers | given by Ranger (`9`) of `mistralton_city` |
| Shallows Skirt | given by Lady (`12`) of `humilau_city` |
| Wading Shoes | given by Parasol Lady (`1`) of `icirrus_city` |
| Sprout Cap | a ball at 72, 689 of `unova_route_19` |
| Freight Backpack | a ball at 354, 436 of `unova_route_5` |
| Spark Tee | a ball at 141, 382 of `unova_route_6` |
| Drift Trousers | a ball at 116, 259 of `unova_route_7` |
| Curfew Shirt | a ball at 655, 179 of `lacunosa_town` |
| Bay Sneakers | a ball at 734, 309 of `undella_town` |
| Chasm Backpack | a ball at 701, 245 of `unova_route_13` |

**Kalos**

| Garment | Where |
|---|---|
| Painter's Beret | given by Painter (`painter`) of `santalune_city` |
| Aquarium Tee | given by Lady (`woman`) of `ambrette_town` |
| Shoreline Shorts | given by Swimmer (`swimmer`) of `cyllage_city` |
| Old Town Shirt | given by Woman (`woman`) of `camphrier_town` |
| Souvenir Cap | given by Tourist (`tourist`) of `lumiose_city` |
| Gardener's Hat | given by Gardener (`gardener`) of `coumarine_city` |
| Sundial Skirt | given by Girl (`girl`) of `anistar_city` |
| Flowerbed Bow | a ball at 365, 460 of `kalos_route_4` |
| Skater Sneakers | a ball at 264, 369 of `kalos_route_5` |
| Riverside Tee | a ball at 162, 398 of `kalos_route_7` |
| Menhir Trousers | a ball at 117, 265 of `kalos_route_10` |
| Swamp Shoes | a ball at 360, 265 of `kalos_route_14` |
| Hotel Backpack | a ball at 429, 210 of `kalos_route_15` |
| Quarry Backpack | a ball at 634, 284 of `kalos_route_18` |
| Miller's Beanie | a ball at 500, 207 of `dendemille_town` |

**Alola**

| Garment | Where |
|---|---|
| Malasada Tee | given by Tourist (`tourist`) of `hauoli_city` |
| Festival Headband | given by Vendor (`vendor`) of `iki_town` |
| Paniola Hat | given by Cowgirl (`cowgirl`) of `paniola_town` |
| Ringside Tee | given by Woman (`woman`) of `royal_avenue` |
| Jewel Skirt | given by Old Woman (`old_woman`) of `konikoni_city` |
| Bureau Visor | given by Woman (`woman`) of `heahea_city` |
| Garden Sandals | given by Tourist (`tourist`) of `malie_city` |
| Seafolk Shorts | given by Girl (`girl`) of `seafolk_village` |
| Gull Cap | a ball at 249, 164 of `alola_route_1` |
| Cliffside Tee | a ball at 318, 66 of `alola_route_3` |
| Pasture Trousers | a ball at 152, 269 of `akala_route_4` |
| Beach Slides | a ball at 266, 265 of `hano_beach` |
| Stargazer Backpack | a ball at 54, 290 of `ulaula_route_10` |
| Haina Backpack | a ball at 341, 238 of `haina_desert` |
| Poni Tee | a ball at 247, 163 of `poni_plains` |

**Hisui**

| Garment | Where |
|---|---|
| Farmer's Kerchief | given by Farmer (`farmer`) of `jubilife_village` |
| Corps Headband | given by Galaxy Team Member (`trainee`) of `jubilife_village` |
| Patched Shorts | given by Boy (`child`) of `jubilife_village` |
| Voyage Shirt | given by Old Woman (`villager`) of `jubilife_village` |
| Loom Skirt | given by the weaver (ours), 51, 36 of `jubilife_village` |
| Woad Shirt | given by the dyer (ours), 54, 41 of `jubilife_village` |
| Cobbler's Sandals | given by the cobbler (ours), 44, 35 of `jubilife_village` |
| Thatch Hat | a ball at 58, 37 of `jubilife_village` |
| Shore Sandals | a ball at 46, 75 of `prelude_beach` |
| Survey Pack | a ball at 47, 84 of `obsidian_base_camp` |
| Mire Trousers | a ball at 47, 83 of `crimson_base_camp` |
| Sea-Salt Kerchief | a ball at 47, 83 of `cobalt_base_camp` |
| Highland Shirt | a ball at 47, 83 of `coronet_base_camp` |
| Frost Pack | a ball at 47, 83 of `alabaster_base_camp` |
| Pilgrim Shirt | a ball at 19, 7 of `coronet_plaza` |

## WD7c as built, first sitting: the open lands' boutiques (2026-12-23)

**WD7c is two sessions' worth and is split**: this one is the two boutiques of today's shapes, the thirty scattered
garments and the garments' names in other languages; **the second sitting** is the two regional shapes, the **flat cap**
(Galar) and the **uniform shirt with its tie** (Paldea), each a new piece in both sculpting kits and both Blender
scripts, shown to the user from a board before a counter sells one.

- **Two boutiques** in the buildings that stood shut, each with a clerk (`wardrobe "motostoke"`, `"mesagoza"`), a dyer,
  two shoppers, a sign and clothes on show, open from the first arrival (no flag):
  - `Motostoke_Boutique`, **"Motostoke Outfitters"**: the door of `motostoke`'s "the boutique" (the marker and the door
    `motostoke_boutique_door`).
  - `Mesagoza_Boutique`, **"Mesagoza Boutique"**: the door of `mesagoza`'s "the boutique by the plaza"
    (`mesagoza_boutique_door`), whose building has BOUTIQUE over it now.
  Each has a plan and a finish of its own, as WD7a's floors do (`HallStyle.StoreWool`, `StoreClay`; style guide, "The
  clothing floors"). The lands were not baked again: a door, a marker, a person and a sign are no part of a bake.
- **36 floor rows** of today's shapes, 18 a shop. Of the proposal's 60, **owed to WD4, 18 rows**: Motostoke 9 (6 of
  decision 5's shapes: hoodies with hoods, parkas, tall boots; 3 buttoned coats), Mesagoza 9 (6 of decision 5's: tall
  boots, shoulder bags; 3 knit vests). **Owed to the second sitting, 12 rows**: 6 flat caps, 6 uniform shirts. (So 6 of
  the 36 are ours beyond the proposal, so that a shop with a third of its stock waiting is not a bare one.)
- **30 scattered garments** (`found` `galar`, `paldea`), 15 given and 15 found, none sold and none waiting for a shape:
  **the placements below wait for the user's confirmation**. Every giver was there already and keeps their own lines
  afterwards.
- **A ball on an open map is new** (`look` `ItemBall` on a person of a place's file, with a `script` and a `hiddenBy`):
  to the scripts it is the grid's item ball, and it is drawn as a monument of the map that goes with its flag
  (`OpenMonumentKind.ItemBall`; style guide, "Monuments", "Finds"), only within 70 m of the eye. Any later find of the
  open world's (an item's too: a script that says `find "<item>"`) is laid the same way.
- **The garments' names in other languages have a home** (question 10): `names.clothes.json` beside a language's other
  names, read by `LocalNames` and shown through `Garment.DisplayName` and `DisplayDescription` everywhere a garment is
  named (the counter, the wardrobe at home, the buy question, the dye house, the lines of a gift and a find).
  **Romanian has all 378 names and descriptions**, WD7a's and WD7b's among them; `RomanianLastNamesTests` holds it, so a
  new row of `clothes.json` needs its Romanian in the same session.
- **Tests**: `ClothingFloorTests` ("the open lands"), `RomanianLastNamesTests`. The harness: the scenario
  `tools/ShotHarness/scenarios/scn_open_boutiques.scn`.
- **Carpathia's store** (question 1's eleventh floor, 36 rows with the embroidered blouse and the fur hat) and its
  fifteen scattered garments are plan 46 · CP24's part, and no sitting of CP24 has built them: still owed.

### Every row that waits for a shape

| Where | WD4's new shapes | WD4's kit tops (`jacket`, `buttoned`, `vest`, `robe`) | Regional shapes |
|---|---|---|---|
| Veilstone | 12: hoodies, parkas, tall boots, shoulder bags | 4: buttoned coats, vests | |
| Celadon | 8, the waist bag among them | 2 jackets | |
| Goldenrod | 6 | 5: robes, vests | |
| Lilycove | 6, the long skirt among them | 2 vests | |
| Mall Nine | 12 with its buttoned coats: hoodies, boots | (counted beside) | |
| Couture | 11: long skirts, short tailored coats | | |
| Island Wear | 6: totes, waist bags | | |
| The clothier | | 5 robes | |
| Motostoke | 6: hoodies, parkas, tall boots | 3 buttoned coats | 6 flat caps (WD7c, second sitting) |
| Mesagoza | 6: tall boots, shoulder bags | 3 knit vests | 6 uniform shirts with a tie (WD7c, second sitting) |

**97 rows wait for WD4** (45 of WD7a's, 34 of WD7b's, 18 of WD7c's) and 12 for WD7c's second sitting.

### The placements, for the user to confirm

**Galar**

| Garment | Where |
|---|---|
| Shearer's Beanie | given by Farmhand (`postwick_farmhand`) of `postwick` |
| Letter Bag | given by Postman (`wedgehurst_postman`) of `wedgehurst` |
| Hedgerow Trousers | given by Gardener (`wedgehurst_gardener`) of `wedgehurst` |
| Harvest Hat | given by Farmer (`turffield_farmer`) of `turffield` |
| Quayside Stripes | given by Sailor (`hulbury_sailor`) of `hulbury` |
| Stow-on-Side Shoes | given by Hiker (`stow_backpacker`) of `stow_on_side` |
| Toadstool Skirt | given by Lady (`ballonlea_lady`) of `ballonlea` |
| Back Alley Tee | given by Old Lady (`spikemuth_old_lady`) of `spikemuth` |
| Lakeside Bow | a ball at 50, -214 of `galar_route_2`, by the lake |
| Barley Shorts | a ball at -58, -918 of `galar_route_4`, by the fields |
| Nursery Headband | a ball at -34, -984 of `galar_route_5`, behind the Nursery |
| Dust Storm Cap | a ball at -112, -1112 of `wild_area_dusty_bowl`, on sand |
| Watchtower Backpack | a ball at -94, -448 of `wild_area_watchtower_ruins`, at the tower's foot |
| Ruins Shirt | a ball at 120, -1350 of `galar_route_8`, on snow |
| Stone Arch Sneakers | a ball at -40, -534 of `wild_area_giants_seat`, by the arch |

**Paldea**

| Garment | Where |
|---|---|
| Line-Dried Shirt | given by Neighbour (`cabo_washerwoman`) of `cabo_poco` |
| Tide Pool Bandana | given by Fisherman (`cabo_fisherman`) of `cabo_poco` |
| Olive Picker's Hat | given by Farmer (`cortondo_farmer`) of `cortondo` |
| Sunflower Bow | given by Gardener (`artazon_gardener`) of `artazon` |
| Night Shift Trousers | given by Worker (`levincia_worker`) of `levincia` |
| Auction Stripes | given by Sailor (`porto_sailor`) of `porto_marinada` |
| Spirit Beanie | given by Old Woman (`montenevera_old_woman`) of `montenevera` |
| Pillar Sandals | a ball at -648, -304 of `alfornada`, among the pillars |
| Beachcomber Shorts | a ball at -68, -20 of `poco_path`, on the beach under the cliffs |
| Windmill Tee | a ball at 18, -250 of `south_province_area_one`, on grass |
| Orchard Backpack | a ball at 220, -310 of `south_province_area_three`, on grass |
| Mirage Sneakers | a ball at -452, -520 of `asado_desert`, on sand |
| Ore Dust Trousers | a ball at 448, -880 of `east_province_area_three`, on grass |
| Bamboo Grove Skirt | a ball at -106, -780 of `north_province_area_one`, on grass |
| Glacier Backpack | a ball at 200, -914 of `glaseado_mountain`, on snow |

## WD7c as built, second sitting: the two regional shapes, for the user to look at (2026-12-23)

The user's answer of 2026-12-01 (question 9 at its default) is "build them, each from a board first", so **the shapes
are built and nothing sells one**. Neither WD3 nor WD4 stands before them: they are drawn by the sculpting kits as
every garment is today, and made by both Blender scripts for the files; and since both kits have them, "the floors from
Kalos on sell the new shapes only once WD5 covers them" is met for these two.

- **The flat cap** (Galar; `Headwear.FlatCap`): a low soft crown drawn down over the front onto a short stiff peak;
  the crown in the garment's colour, the peak and the button on top in its accent. `hat.FlatCap` in the files.
- **The uniform's shirt** (Paldea; `Garment.Tie`, `CharacterStyle.Tie`): a shirt, long or short in the sleeve, with a
  white collar turned down to two points and a tie in the accent. `extra.Tie` in the files, on `top.Shirt` or
  `top.Tee` in the collar's place. The boy's own jacket, which the kits leave on him under every other top, is put off
  for it, or its zip would run through the tie. Style guide, "The regional shapes".
- **The twelve rows are written and wait**: `clothes.json`'s `proposed`, a list known by id and in nothing a counter, a
  script, the introduction or a wardrobe is made from (`ClothingDatabase.Proposed`;
  `ClothingFloorTests.TheRegionalShapesWaitForTheUsersWord`). Herringbone, Peat, Moorland, Oxblood, Harbour and Oatmeal
  Cap (2,400 to 2,800); Spring, Summer (short sleeves), Autumn and Winter Term Shirt, Night Class Shirt and Exam Day
  Shirt (2,800 to 3,400).
- **The boards**: the harness's `wardrobe` mode, `wd09` to `wd15` on the chibi players and, with
  `WARDROBE_KIT=grown`, `wdg09` to `wdg15` on the grown ones, who are the ones Galar and Paldea draw: each shape close
  up from four sides, the row above as the kit sculpts it and the row under it as the Blender files make it
  (`_09_shape_flat_cap`, `_10_shape_uniform`, `_11_shape_uniform_close`), all twelve rows in their colours
  (`_12_rows_flat_caps`, `_13_rows_uniforms`), in motion (`_14_uniform_*`) and as the field's sprites (`_15_field_*`).
  The files' rows want `tools/dev/people.sh <out dir> Kid Teen Teen-curved` first.

**The question for the user** (looking at those boards):

1. **The flat cap**: yes as it is, or what to change (its height, how far the peak shows, the peak in a darker shade)?
2. **The uniform's shirt with its tie**: yes as it is, or what to change (the white collar on every colour, the tie's
   length or width)?
3. **The twelve rows' names, colours and prices**: yes, or which to change?

**Answered 2026-12-23: yes, sell them**, with the Autumn Term Shirt recoloured from a tan that read as bare skin to
an olive (`#767c46`). The twelve rows are on `motostoke` and `mesagoza` (24 rows each) with their Romanian, and the
`proposed` list is gone. On the sculpting kits' grown girl the shirt's hem fades softly into a skirt; the files' figures,
which the game draws where they are built, end cleanly.
Carpathia's two regional shapes, the embroidered blouse and the fur hat, are plan 46 · CP24's and not touched.

## WD4, first session: tops and boots, for the user to look at (2026-12-24)

**The split.** The proposal counted a floor's owed rows and never wrote them, so what each of the 97 is was settled here,
from each floor's theme and what it lacks. **WD4 is split by slot**: this session is every top and the boots, **73 rows**;
the second is the two bags and the long skirt, **24 rows**.

| Counter | Owed | First session | Second session |
|---|---|---|---|
| Veilstone | 16 | 13: 3 hoodies, 3 parkas, 3 boots, 2 buttoned coats, 2 vests | 3 shoulder bags |
| Celadon | 10 | 7: 3 hoodies, 2 boots, 2 jackets | 2 waist bags, 1 shoulder bag |
| Goldenrod | 11 | 10: 3 hoodies, 2 boots, 3 robes, 2 vests | 1 shoulder bag |
| Lilycove | 8 | 5: 2 hoodies, 1 parka, 2 vests | 2 long skirts, 1 shoulder bag |
| Mall Nine | 12 | 12: 4 hoodies, 4 buttoned coats, 4 boots | |
| Couture | 11 | 6 short coats | 5 long skirts |
| Island Wear | 6 | | 6 totes and waist bags |
| The clothier | 5 | 5 robes | |
| Motostoke | 9 | 9: 2 hoodies, 2 parkas, 2 boots, 3 buttoned coats | |
| Mesagoza | 9 | 6: 3 boots, 3 vests | 3 shoulder bags |
| **All** | **97** | **73** | **24** |

- **The four fields** of shapes the kits had (`jacket`, `buttoned`, `vest`, `robe`: 28 rows) and **three modelled shapes**
  (`hood`, `shortCoat`, `boots`: 45 rows), in both sculpting kits and both Blender scripts; a hood on a short coat is the
  parka, a short coat with buttons the tailored coat. Style guide, "The new shapes"; `docs/data-files.md`, "Clothes".
- **The files' new pieces**: `top.Hoodie`, `top.ShortCoat`, `extra.Hood`, `extra.Cords`, `extra.Zip`, `extra.ShortButtons`,
  `shoes.Boots` and `bottoms.UnderSkirt` (what shows of a skirt under a short coat). `extra.Vest` and the grown `top.Robe` are
  made better for everyone who wears one: the vest's wedge is laid on it where it was cut out in steps, and it reaches the
  shirt's hem; the robe clears the trousers' hips and goes with a raised knee. Files built before this day lack them, so a look in one of these is sculpted by the kits until
  `tools/dev/people.sh --here` is run again; every other look is made from them as before.
- **Sold since the user's yes to the boards** (2026-12-24): the 73 rows are in `clothes.json`'s `garments` and on their
  counters, with their Romanian names, and the `proposed` list is gone. The rows left to build are the second session's
  (the shoulder bag, the waist bag or tote and the long skirt).
- **Rows sold before are what they were**: the Forest Hoodie is still a zipped jacket and the Black Boots still shoes.
- **One picture of a sold row moves, in the sculpting kits only**: the wardrobe's jackets (Red, Black, the Forest Hoodie) worn
  by the boy over a skirt end at the waist, where the jacket's lower half used to show through the skirt.
- **Seen and left, in the sculpting kits** (the files are clean of all of it): in a run a grown thigh comes out through the
  front of a parka, a long coat or a robe, as it did through the coats before; the vest is a painted panel, with a pale
  spot behind the grown neck; the chibi boy's legs are bare under a long coat, whatever trousers he wears. In both, someone
  sitting in a robe or a long coat is a barrel over the knees.
- **The boards**: the harness's `wardrobe` mode, `wd16` to `wd21` on the chibi players and `wdg16` to `wdg21` on the grown
  (`WARDROBE_KIT=grown`), the row above as the kit sculpts it and the row under it as the files make it: each shape from
  four sides (`_16_shape_*`), a hood under long hair and a backpack (`_17_hoods_behind`), boots with shorts, trousers, a
  skirt and a coat (`_18_boots_under`), all 73 rows in their colours by counter (`_19_rows_*`), in motion (`_20_*`) and as
  the field's sprites (`_21_field_*`).

**The questions for the user** (looking at those boards):

1. **Each shape, yes or what to change**: the hoodie, the parka, the short tailored coat, the boots, the buttoned coat, the
   vest, the robe, the jacket.
2. **The hood is always down** and **boots are always over the trouser leg**: right?
3. **The 73 rows' names, colours and prices**: yes, or which to change?
4. **The Forest Hoodie** (sold since the first boutique, and in the introduction's Trail Set) and the **Black Boots**: do they
   take the new shapes on the same yes, or stay as they are?

## WD4, second session: the bags and the long skirt, for the user to look at (2026-12-26)

- **Four shapes**, in both sculpting kits and both Blender scripts: the **shoulder bag**, the **waist bag**, the **tote** (the table's
  "totes and waist bags" are two things, so they are two shapes) and the **long skirt**. Style guide, "The bags and the long
  skirt"; `docs/data-files.md`, "Clothes".
- **The data**: a bag's row names its kind (`bag`: `Shoulder`, `Waist`, `Tote`; `BagKind`), as a hat's does, and its strap, belt or
  handles are its `accent` (`BagTrim`); a backpack's row may still name an accent, which it has never worn. A skirt's row says
  `longSkirt`, which is a skirt to everything that asks after one.
- **The files' new pieces**: `bag.Shoulder`, `bag.Waist`, `bag.Tote`, `bottoms.LongSkirt` and `bottoms.UnderLongSkirt` (what shows of
  one under a coat of either length). One strap must lie well over everything it is worn with, so it is drawn tight round the
  thickest of them (`people_wear.py`, `under`, `round`, `tape`, `hung`: what a later strap or belt is made with). The long
  skirt's cloth goes with the thighs above the knee and the shins below it, so a stride and a seat carry it, and the legs are left
  out under it as under a robe. Files built before this day lack the five pieces, so a look in one of them is sculpted by the kits
  until `tools/dev/people.sh --here` is run again; every other look is made from them as before.
- **The 24 rows are written and wait**: `clothes.json`'s `proposed` again, a list known by id and in nothing a counter, a script,
  the introduction or a wardrobe is made from (`ClothingFloorTests.TheBagsAndTheLongSkirtsWaitForTheUsersWord`), with their Romanian
  names and lines beside the rest already.

| Counter | Rows |
|---|---|
| Veilstone | Coronet, Marsh and Snowpoint Satchel (2,600 to 2,800) |
| Celadon | Cycling and Neon Waist Bag (2,400, 2,600), Celadon Satchel (3,200) |
| Goldenrod | Radio Satchel (3,600) |
| Lilycove | Tide and Dusk Long Skirt (3,800), Sailcloth Satchel (4,200) |
| Couture | Noir, Cream, Rouge, Midnight and Parterre Long Skirt (8,400 to 8,600) |
| Island Wear | Lagoon, Hibiscus and Woven Tote (2,200 to 2,400), Sunset, Reef and Palm Waist Bag (1,800) |
| Mesagoza | Academy, Plaza and Vineyard Satchel (4,400 to 4,600) |

- **Rows sold before are what they were**: the Castelia Satchel, the Bundle Wrap and the Letter Bag are still backpacks.
- **Seen and left, in the sculpting kits** (the files have none of it): someone sitting in a long skirt is a barrel over the
  knees, as in a robe, and someone running in one a wide tent; a grown leg comes out through a long coat over one, as it does through a robe, in the skirt's own colour (its legs are, so that a knee that
  comes through the skirt is more of it); the boy's own jacket ends at the waist over one. In the chibi files a run lifts a long skirt's
  side a little over a shirt's hem and leaves a crease in its front. In both: a girl's long hair hides a bag from
  behind, as it does a backpack's upper half.
- **The boards**: the harness's `wardrobe` mode, `wd22` to `wd27` on the chibi players and `wdg22` to `wdg27` on the grown
  (`WARDROBE_KIT=grown`), the row above as the kit sculpts it and the row under it as the files make it: each shape from four sides
  (`_22_shape_*`), each bag over what is thick under it (`_23_over_*`), the long skirt under each kind of top (`_24_long_skirt_under`),
  the 24 rows in their colours by counter (`_25_rows_*`), in motion (`_26_*`) and as the field's sprites (`_27_field_*`).

**The questions for the user** (looking at those boards):

1. **Each shape, yes or what to change**: the shoulder bag, the waist bag, the tote, the long skirt.
2. **The bags hang behind the left hip**, clear of the arm, so from the front the strap is most of what shows: right?
3. **The 24 rows' names, colours and prices**: yes, or which to change?
4. **The Castelia Satchel, the Bundle Wrap and the Letter Bag** (sold and given since WD7): do they take the shoulder bag's shape on
   the same yes, or stay backpacks?

**Answered 2026-12-26: yes, sell them** (the recommendation, with the bags' place as it is). The 24 rows are in `garments` and on
their counters, and the `proposed` list is gone. The Castelia Satchel, the Bundle Wrap and the Letter Bag stay backpacks:
that question was put with no recommendation, so it is still open.

## Status

- [~] Decisions 3 and 4 answered 2026-12-01 at their defaults (the plain look unchanged until WD3's gate; the chibi player first). Decisions 1 and 2 answered and the face decided (2026-11-13: route b, everyone, a modelled face); 5 answered 2026-11-22 (all six new garments, no new slots, a lot more clothing); 3 and 4 open
- [~] WD1 · The reader, the format and both kits' files built behind "no file, no change" (2026-11-13); the boards approved 2026-12-14; the files are built at release
- [x] WD2 · Every garment of today as a piece (2026-12-22; "WD2 as built"; the boards wait for the user's eye with WD3's gate)
- [x] The people's looks and motion (2026-12-24, on the user's word, "focus on their looks and their animations"; style guide, "Manners" and "Hair and clothes since 2026-12-24"): hair of clumps, tailored clothes, hands and shoes in both kits' files, a manner for each look, a new walk and run for the chibi kit, a guard on the battle's platform; every one of the table's 1,004 looks is made from the files, the largest mesh 46,855 vertices. Not touched: the faces (one shape and one resting look for all)
- [ ] WD3 · The switch thrown
- [~] WD4 · New shapes: the first session built (every top's shape and the boots, 73 of the 97 owed rows, 2026-12-24, sold since the user's yes). The second session built (the shoulder bag, the waist bag, the tote and the long skirt, the last 24 rows, 2026-12-26), **waiting for the user's look at its boards; nothing sells one**
- [ ] WD5 · The grown player
- [ ] WD6 · Optional
- [~] WD7 · The clothing floors: **WD7a built** (the grid stores, 2026-12-06; the floors made each their own in a second sitting, 2026-12-16; its 60 placements wait for the user), **WD7b built** (the drawn stores and the mall, 2026-12-06; its 60 placements wait for the user), **WD7c's first sitting built** (Motostoke's and Mesagoza's boutiques, the thirty garments over Galar and Paldea, the garments' names in Romanian, 2026-12-23; its 30 placements wait for the user), **WD7c's second sitting built** (the flat cap and the uniform shirt with its tie, sold in Motostoke and Mesagoza since the user's yes of 2026-12-23) (**answered 2026-12-01**: the eleven questions at their defaults, and about 15 more garments to every region scattered in its land as gifts and finds, [ANSWERS-2026-12-01.md](decisions/ANSWERS-2026-12-01.md); proposal written 2026-11-22, [WD-clothing-floors.md](decisions/WD-clothing-floors.md); its questions answered)

Built before the plan, as drafts (2026-11-12, uncommitted when this was written): `tools/BlenderAnim/blender/sculptkit.py` (a model built a piece at a time, zones, `cut`, decals on another piece), `sculpts/hero.py` (the 18 pieces and the file's format in its header) and `sculpts/hero_outfits.py` (the board).
