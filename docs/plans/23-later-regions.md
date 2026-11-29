# Plan 23 · The later regions: Kalos, Alola and Hisui

Written 2026-10-06, before any session.

**Goal**: the regions of the 3DS and Switch games on this game's tile grid, after Unova: Kalos with its free movement reduced to the four-way grid and Mega Evolution's home, Alola with trials instead of gyms and Ride Pokémon instead of HMs, Hisui as Sinnoh's past, a side region off the chain (optional, decision 9), and Legends: Z-A's Lumiose as a side era off Kalos, with its night league, the Z-A Royale; each on plan 18's framework and its decision on where a region without a decompilation comes from, each section starting with the decisions its region forces on the engine, each short and honest about what isn't known, because these are the furthest off. Galar and Paldea were part of this plan until 2026-11-04, when the user moved them to an open-world engine of their own: [plan 32](32-open-world-engine.md), [plan 33](33-galar.md) and [plan 34](34-paldea.md).

## Where we are

- **The chain** (`Data/RegionDatabase.cs`): `Kalos`, `Alola`, `Galar` and `Paldea` are `Region`s with `Generation` 6 to 9 and no `Start`, `Arrival` (the `MapSpot` a crossing sets the player down on) or `Maps`; the `links` from Sinnoh on are `Transport.Undecided`; there is no Hisui. `RegionTests.TestEachRegionLinksOnlyToTheNextGenerationAndTheLastToNothing` holds every link's `To` to the next generation and `Links.Count` to `All.Count - 1`, so a branch fails it. Plan 18 · W1 gives a region its file (`Data/regions/<id>.json`: professor, starters, badges, the `Gates` its field moves ask, the `Spawns` Fly and Teleport go to, dex), W2 badges per region, W3 the regional Pokédexes from PokeAPI (Hisui's 242 among them), W4 and W5 the crossing (a fresh journey: the party into the boxes, a starter from the new professor), and its decision 5 recommends a reader of the user's own dump, hash pinned, for Generation 5 on, naming Galar and Paldea's missing tile grid as this plan's question; its crossing table leaves the later links' airports to this plan.
- **Walking** is `FieldMovement.Step` over four `Direction`s (`Down, Up, Left, Right`), `TravelMode { OnFoot, Surfing, Cycling }`, `Pace`, `Walker(Mode, Height, Running, FastGear, Moves, Climbing)` and `FieldMoves { Surf, Waterfall, RockClimb, Flash }`. `MovesOf(party)` is the one source of those flags and `GameEngine` sets `player.Moves = FieldMovement.MovesOf(playerParty)`; water is `Obstacle.Water` for anyone not `Surfing`, a step of `StepLimit` (1.25) or more is `Obstacle.Cliff`. `CharacterSprites` bakes four facings (style guide, "Characters"). Plan 02 · S2 added the badge gates (`FieldMoveRules.BadgeFor`, Platinum's badges, asked by the party menu, and by the obstacles' common scripts with `if badge` after `if knows`), the obstacles as things of the map (`NPC.Obstacle`, hidden by local flags), Strength, Flash and Defog as story flags (`FieldMoveRules.StrengthFlag`, `FlashFlag`, `DefogFlag`), Fly (`UI/FlyScreen.cs`) and the Bicycle as an item (`Overworld/Bicycle.cs`, its gears on the run button).
- **Pokémon in the field**: none today. `GameEngine.MeetWildPokemon(Pokemon, BattleKind, cannotFlee)` (private) starts a wild battle from a Pokémon already made; plan 10 · F1 gives species their field sprites and F5 `FieldPokemon`, wandering and touched, behind `OptionRow.WildPokemon`, off by default.
- **Camera and weather**: `FieldCamera { Default, Cave, ZoomedIn, CoronetSouth }` per area (`Map.Camera`, `WorldMapBuilder.CameraOf`, `MapScene.ViewOf`; plan 01 · M6 added the fourth, for the outside of Mt. Coronet's south face), fixed pitches the shader's `SetUpright` depends on; plan 09 · L4's `CameraRig` zooms the lens only. Weather is one `FieldWeather` per area from its header (`MapArea.Weather`, `Map.WeatherAt`), and since plan 01 · M7 the five places whose header names Platinum's calendar instead take the day's from it (`sYearlyWeather`, imported as the world's `calendar.json`, `WorldCalendarFile`; `World.Calendar`, `MapArea.Calendar`, `MapArea.WeatherOn(day)`, `Weathers.CalendarDay`): Route 212's south and Route 213 among the open areas. The day is `GameClock.Today`, the computer's unless a tool fixes it (`GameClock.FixedDate`, which the harness sets; plan 06 · R10 added both for Pokérus), read through plan 15 · E3's `WallClock` once that exists; plan 06 · R14 puts the daily and weekly events on it.
- **The later mechanics**: plan 06 · R20 Mega Evolution, R21 Z-Moves, R22 Dynamax (Max Raid dens optional), R23 Terastallization (Tera Raids optional), R28 every item (`items.json` already holds the Beast, Feather, Wing, Jet, Leaden, Gigaton, Origin and Strange Balls as data; `Formulas.BallTenths` knows ten of Platinum's), R29 the later forms. Plan 06 · decision 2 brings each into Sinnoh's story if balanced, else after the Hall of Fame (`docs/mechanics/rulings.md`, "The later mechanics in the story"), and plan 02's chapters hold the proposed beats where each is handed over (the Key Stone with Maylene in S8, the Z-Ring at Celestic Town in S9, the Dynamax Band after the Distortion World in S12, the Tera Orb at the League's door in S14), so a player who crosses to Kalos normally holds all four already.
- **Forms**: `FormKind.Regional`; `PokemonModels.Regional.cs` hand-builds 54 regional forms (all 18 Alolan, all 20 Galarian, 12 of the 16 Hisuian, the 4 Paldean); the four left, Hisuian Sliggoo, Goodra, Avalugg and Decidueye, are forms of generated species and are generated from their own data. `EvolutionContext.Region` keeps an evolution to its region (`species.json` names Alola three times, Galar twice, Hisui seven), and `docs/mechanics/rulings.md` ("Evolution") records that none of those regions is built, so they are the species' own forms until one is.
- **Formats and pastimes already planned elsewhere**: plan 14 · B2 sky battles, B3 and B4 hordes, B5 SOS calls (`callsForHelp` in an area's overlay, "plan 23's Alola"), B8 the Dome's `Bracket`, B13 the Battle Royal (optional, "when plan 23's Alola is near"); plan 10 · F6 to F8 the camp, affection and curry (`Kitchen`, `Data/recipes.json`; its decision 4 names sandwiches as a second kitchen); plan 11 · C9 and C10 the player's `Outfit` and the `WardrobeScreen`; plan 15 · E1 and E2 the research record and the TASKS page, Legends: Arceus's own; plan 12 · Q12 the AUTO button; plan 13 · V3 the level cap by badge, Sinnoh's table only.
- **Headless battles and catching**: `BattleCore` plays with no screen (`CoreSetup.PlayerController` and `EnemyController`, `TrainerAi.Instance`), `CatchCalculator.Shakes(wild, ball, rng, turn, conditions)` and `BattleConditions` (`Terrain`, `Night`, `Weather`, `TrickRoom`) are GPU-free; `MoveData.Modern` (`MoveValues`: power, accuracy, PP, priority, type) is the one second set of a move's values, swapped in by `Ruleset.Use`.
- **World files**: `WorldChunkFile` (`Behaviours`, `Solid`, `Cover`, `Heights` as `HeightPlate`s, `Props`), `WorldAreaFile` (`Land`, `Water`, the three rods' tables since plan 02 · S2, `Warps`, `Objects`, `Signs`, `Triggers`, `Bike`, `Running`, `Fly`), `WorldMapEntry.Setting` (`MapSetting { Outdoors, Cave }`), and the calendar file beside them (`calendar.json`, plan 01 · M7: the weather of each calendar place for each day of a leap year); `Relief` welds steps under `WeldLimit` (0.75) and faces the rest. `tools/MapImporter` reads Platinum alone; plan 18 · W6 and W7 add the GBA reader beside `DecompMaps`, the pattern a dump reader follows.
- **Species**: plan 03's hand-built batches run in National order and stand in Kalos (`PokemonModels.Kalos1.cs`, Chespin to Slurpuff: 678 species hand-built, every one of Kanto, Johto, Hoenn and Unova among them); every species from Inkay on is generated (`PokemonGenomes.For`, `PokemonGenerator`), which plan 03 (D5's notes and its risks) calls generic. All 97 Mega forms are in the data (`species.json`), Legends: Z-A's 49 among them, and `PokemonModels.Megas.cs` sculpts every one whose species is hand-built (`PokemonModelTests` holds it), Z-A's among them: the Kalos batch brought Chesnaught's, Delphox's, Greninja's, Pyroar's, Floette's and both Meowstic's.
- **A game within the game**: plan 01 · M7's Safari Game in the Great Marsh is GPU-free state (`Models/SafariGame.cs`: `Active`, `Balls`, `Steps`), started and ended by scripts (`safari start`, `safari end`), asked by `if safari`, saved (`SaveData.Safari`, a `SafariSave`), its steps counted by `GameEngine.OnStep`, its battles of `BattleKind.Safari` while it is on, and its count shown over the field by `ModernUi.SafariCount` (the style guide's "Field menus and notices", "The Safari Game"). Night is `GameClock.IsNight` (Platinum's `TimeOfDay.Night` and `LateNight`); people wait for a flag with `ShownBy`, `Map.ApplyPresence` puts them on the map, and a trainer of the world watches by its `AreaObject.Sight`.

## Design

**One grid, four ways.** Every later region is a tile grid walked by `FieldMovement.Step`'s four directions. The free movement of X and Y and of the Switch games is not rebuilt: eight directions would leave `player_move.c`'s rules, which `FieldMovement` follows, and every sprite has four facings. What a region's movement adds is a `TravelMode` or a `FieldMoves` flag with a rule in `FieldMovement`, GPU-free and tested by walking a map built in the test; `Player.Advance` plays it out as it plays out surfing. A curved street is an octagon of stepped streets on the grid, and the user judges the first town of each region before the rest is laid (plan 01 · M4's decision 8: no picture of the original is kept).

**Field powers from two sources.** `FieldMoves` grows the later games' powers (`Cut`, `RockSmash` and `Strength`, which plan 02 · S2 asks in the obstacles' common scripts, `CutTree`, `Rock` and `Boulder`, with `if knows` and not through `FieldMoves`, so those scripts ask the region's grant beside the move; `Fly`, which opens S2's `FlyScreen` with no Pokémon of the party knowing it; then `Charge` for breakable rocks, `Climb` for any cliff, `Glide`, `Float` for a bike over water, `Jump`). A new `StoryState.Grants(region)` is a `FieldMoves` value per region (a new `SaveData.FieldGrants`, a dictionary by region id, empty in older saves) that scripts set with a new `grant <power>` command and ask with a new `granted <power>` question beside `knows` (an `Op` and a `Query`, parser, runner, both hosts, `ScriptTests.EveryCommand`, `docs/scripts.md`), and `GameEngine` sets `player.Moves = MovesOf(playerParty) | story.Grants(Here)` (`Here` is plan 18 · W1's). `usemove` names the Pokémon that knows the move; for a power that is granted and not known, the obstacle's script plays the ride's species (named with the power in the region's `Powers`) on the same cut-in band. The badge gates of plan 02 · S2 (`FieldMoveRules.BadgeFor`, the scripts' `if badge`) apply to the party's moves alone. Sinnoh grants nothing, so `MovesOf` keeps giving what it gives.

**Where a region's layout comes from.** *Decided for Kalos by the user on 2026-11-02: (b), hand-drawn.* There is no decompilation of X and Y and no dump is read: Kalos is drawn by hand on the four-direction grid, in its shape from public descriptions of the maps (the order and shape of the places at the level Serebii and Bulbapedia describe them), never copying a picture, a tile, a model, a line of text or a script's text. Z1 built the way to do it: `tools/MapDraw`, drawings of a character to a tile (`tools/MapDraw/kalos/*.txt`, placed by `layout.json`) written out as the chunks, the matrix and the habitats, the houses found at their doors (`buildingsAtDoors`), the rooms hand-made map files, the area files and overlays by hand; plan 16 · T9's editor is not built, and the drawings are text. The (a) below is what plan 23 had recommended, kept for the regions that come after if the user rules otherwise for them. Plan 18 · decision 5 (a): `tools/MapImporter/Dump/`, a reader of the user's own dump found by `--dump` and pinned by `Sources.DumpHash`, which plan 22 · U1 starts for the DS container (`DumpFiles.cs`, `Gen5Maps.cs`); the 3DS and Switch readers are two more files of that folder, sharing `WorldWriter`, and nothing of a dump is in the repository but the world files. Kalos and Alola's maps are 3D models over a collision grid, so the reader samples the walkable and the height at one tile per unit of that grid, writes `HeightPlate`s a tile wide (a step over `WeldLimit` is a face, under it a slope) and leaves `Cover` to a table per zone written by hand in the region's session, as plan 18 · W6's `GbaCover` does. Galar and Paldea are not on the grid: since 2026-11-04 they are hand-built on plan 32's open-world engine (decision 1). Nothing of this is known to work: the containers are documented by the community and not by a decompilation, and the fallback at every step is (b), hand-authored layouts in the region's shape with plan 16 · T9's editor, which plan 01 · decision 1 keeps for fixes alone and this plan would widen. Either way the rule holds: layouts and numbers, never a tile's graphics.

**A region's rules live in its file.** Plan 18 · W1's `Region` gains `Challenge` (`badges`, `trials`, `royale` or `none`: what the card shows and what plan 13 · V3's cap counts; not W1's `Gates`, the badge each field move asks for), `Dex` as a list (Kalos has three) and `Powers` (the grants its story hands out, in order, each with the species that carries it), and fills the `Arrival` it already has: where plan 18's plane sets the player down. None of these games has an airport the player walks through, so each region's first session names a spot of its own in the town where the original's story begins (the player's new home), confirming plan 18's crossing table and plan 22's departure from Mistralton. `GameEngine.Here` (plan 18 · W1) is who every rule here asks; a game that stays in Sinnoh never meets one, and Sinnoh's shots stay what they are.

**The later mechanics are at home.** The player arrives with the four key items from Sinnoh (plan 02's beats; plan 18's crossing keeps the bag), so this plan gives no mechanic and rebuilds none: each region's story keeps the original's scene where the original has it (the Tower of Mastery, the Z-Ring as the island challenge begins, the Dynamax Band from the professor, the Tera Orb at the academy), with the mechanic's rules R20 to R23's and the one-of-each rule of plan 06 · decision 3 unchanged. Its script gives the key item only to a bag without one (`if not item`), as a game whose Sinnoh beat moved to the post-game may have skipped it, and otherwise gives what the region adds (a Mega Stone, a trial's crystal, a Tera Shard). Where a region's own venue was optional in plan 06 (the dens, the raid crystals), this plan builds it here as that session's optional part.

**Wild Pokémon seen, by the area's own rule.** A new `MapArea.WildVisible` (from the area's header through the overlay) makes plan 10 · F5's `FieldPokemon` the area's way whatever `OptionRow.WildPokemon` says, because the Wild Area, Paldea, Hisui and Z-A's Wild Zones are played that way; Sinnoh's grass follows the option as F5 leaves it. A touch meets the Pokémon seen through `MeetWildPokemon`.

**Art and sound are ours.** A town's look is an `Architecture` of its own (`BuildingArt.Styles.cs`), a stadium a `BuildingKind`, a Noble's arena a `BattleArena`, each a row of the style guide's "Buildings", "Arenas (G8)" or "Areas (targets)" before the code; music is `Data/music/<region>/` by `MusicDirector.Resolve`'s roles (plan 05 · A6's way); every line is ours on the original's beats. Field Pokémon, weather and a stadium's crowd cost the frame: each session with one measures it with `profile` on High against 8 ms, and `Dice` and `FrameClock` keep two runs the same.

### Kalos
**Free movement and people who aren't chibi** (the user's decision of 2026-11-02): a separate plan, plan 30, takes free
movement and characters with realistic proportions; from Kalos on the characters are not chibi. Z1's tile layouts stay
valid under plan 30: free movement walks over the same tiles, blocked and open, the same heights and the same areas, so
nothing drawn here is redrawn for it. Z1 paints no new person at chibi scale where it can help it: Kalos's cast is on the
existing kit's `Adult` build at a height of 1.0 or more, and the style guide's "Characters" ("From Kalos on, not chibi")
lists what a figure that isn't chibi needs, which plan 30 builds (the kit is not rebuilt here).

**The gate opened (the user's decision of 2026-11-12)**: Kalos's file now says `"movement": { "directions": "Free",
"speed": "Analog", "modes": [ "Skates" ] }` and `"kit": "Grown"` (plan 30, "The gate opened"; rulings, "The gate opened:
Kalos free and grown"). The tile layouts drawn here are walked freely as they stand; the Gyms whose rooms name a puzzle
keep the grid's steps; the cast is FM10's grown twins and the outdoor camera `FieldCamera.Kalos`. Alola stays `Eight` and
chibi for now.

Decisions: four directions (the skates are a new `TravelMode.Skating`: `Pace.Fast`, a slide of one tile on stopping like ice's `Carries`, refused on stairs and grass, taken with a key as the Bicycle's gear is); Lumiose's ring as a grid octagon with its plazas where they stand; the Central, Coastal and Mountain dexes as three listings of plan 18 · W3's `Pokedex.Dexes`; Mega Evolution at home in Shalour's Tower of Mastery as plan 06 · R20 builds it (the Key Stone only to a bag without one, the Tower's own gift of a Lucario and its stone beside it); sky battles and hordes placed from plan 14 · B2 to B4 (the sky battles only if plan 14's decision 7 keeps B2); the boutiques as plan 11 · C10's `WardrobeScreen` with Lumiose's stock; Pokémon-Amie is the camp (plan 10 · F6, F7; rulings.md folds affection into friendship); the Friend Safari is optional, its species drawn from plan 07 · O7's friend list, or from the player's own trainer id without it. Kalos's first 36 species, Chespin to Slurpuff, are hand-built since plan 03's first Kalos batch; the other 36 are generated until the batches reach them.

- **Kalos's other four Gyms, its port and its HMs** (2026-11-08, a session after Kalos's last places; rulings, "Kalos's
  other four Gyms", "Kalos's port, the bay's islets, Waterfall and the other HMs" and "Lumiose's restaurants and five
  more of its doors"). **The Gyms**: Viola's web (`SantaluneWeb`: dew on two sets of strands, run from one to the other
  by a knot), Grant's wall (`CyllageWall`: grips only, up and sideways, ropes down), Korrina's rink (`ShalourRails`:
  ramps hopping the gaps, a lever throwing the points) and Ramos's tree (`CoumarinePoles`: tiers joined by one-way
  poles, one let down by a vine), each a `GymPuzzle` drawn by `GymPieces`, walked by the bot's `Reach` legs and its
  `StepOnAToggle` fallback, held by `KalosGymPuzzlesTests`. **The port**: Coumarine's quay and harbour (the professor
  with HM02 after the Plant Badge, a sailor), and south-west of it **Coumarine Bay**, two islets of tall grass reached
  only by Surf (`coumarine_bay`, a new area of twelve slots, water and rods); **Victory Road's lake** and the chamber
  past it (the road's water and rods); **Couriway's falls** (MapDraw's `|`, a waterfall into a pool shut in by cliffs)
  and **HM07** (Waterfall) from Shauna on Route 19; **HM01** from the palace's butler and **HM04** from Grant, with
  Route 6's hedge holding Kalos's first small tree and boulder. **Species**: X and Y's wild Pokémon in the drawn tables'
  second slots of a species held twice, the Moss Rock, Ice Rock and Magnetic Field named, **Ambrette's fossil
  laboratory** (an Old Amber given, any Fossil revived) and Lumiose's **Linking Cord** (below): `KalosSpeciesTests.Owed`
  115 → 7 (the Jaw and Sail Fossils' lines, which need items of the data, and the three mythicals). **Lumiose**: plan 37 ·
  FC5's four restaurants (doubles, triples, rotations and a paid table, dishes by `TURNS`, once a day) and five more
  doors (a grooming salon, the newspaper, a gallery, a television lobby, the Cercle des Échanges with the Linking Cord);
  thirteen doors stay shut. Tests `KalosGymPuzzlesTests`, `KalosPortAndHmsTests`, `LumioseRestaurantTests`. **Left**:
  the Jaw and Sail Fossils (two items of the data, the importer's), the Unknown Dungeon's water mouth, a monorail, the
  Friend Safari (no seam), Lumiose's thirteen other doors, and the places' own songs (plan 31).
- **Kalos's last species** (2026-11-09; rulings, "Kalos's last species: the two Fossils, the three mythicals, the
  village's water mouth and Lumiose's last doors"). **The Fossils**: the Jaw and Sail Fossils as items of the importer's
  overrides (9596, 9597), restored as Tyrunt and Amaura by every laboratory (`Fossils.All`), the Glittering Cave's fossil
  seeker giving one by choice and the other on a later visit (`glittering_cave.txt`). **The mythicals**, each a staged
  beat and a battle at 70 after the Hall of Fame: Diancie in Reflection Cave's north chamber to a Trainer with a Carbink,
  Hoopa through its ring in the Lost Hotel's gallery once the Mega Ring is upgraded, Volcanion in the steam at the foot of
  Couriway's falls. `KalosSpeciesTests.Owed` 7 → 0: every species of the three Pokédexes can be had in Kalos. **The
  Unknown Dungeon's water mouth**: the village's pond reaches the cliff and the mouth stands over a landing reached only
  by Surf. **Lumiose's last thirteen doors** on rooms of ours: the Battle Institute (a test of three battles a day, marked
  by its turns: `kalos_institute_*`, `FLAG_DAILY_KALOS_BATTLE_INSTITUTE`), the PR Video Studio, six cafés (Introversion,
  Ultimo, Woof, Soleil, Shutterbug, Kizahashi), a hat shop on the wardrobe screen (`lumiose_hats`), Coiffure Clips and three
  flats; no door of the city is shut now. No monorail (Coumarine is one level). Shots: the `kalos` mode's
  `KALOS_FROM=lastspecies` (`fc50` to `fc55`, plan 37 · FC5's owed shots; `wk600` to `wk616`; `wks400` to `wks430`), looked at.
  **Left**: the Friend Safari (no seam), and the places' own songs (plan 31).
- **Kalos finished** (2026-11-09; rulings, "Kalos finished: the Friend Safari, the League's second round, Parfum Palace,
  the bicycle shop and the places' songs"). **The Friend Safari** in Kiloude City, on plan 23's own decision for a game
  without a friend list: three grounds of the player's own, drawn from the trainer number (`Overworld/FriendSafari.cs`,
  three types and three species of each from a table of ours, at 30), the gate's guide naming their types
  (`{friendsafari:1}` to `{friendsafari:3}`) and the grounds' grass laid as the player arrives
  (`GameEngine.LayFriendSafari`); `WorldWalk` speaks across a counter. **The League's second round**: the Four and
  Diantha fight teams of ours (`kalos_<who>_rematch`) once the Hall of Fame is entered, the Château's Leaders' teams are
  Kalos's rematch teams, and `RematchParityTests` holds Kalos's rows (plan 41 · EG5's parity). **Parfum Palace's hall**
  behind Route 6's railings (the owner's Furfrou found, a Sun Stone), **the bicycle shop's Bicycle** once the power is
  back, **X and Y's last seven Mega Stones and mythicals' items** (the Gengarite, Ampharosite and Abomasite at the
  stones' hour, the Aerodactylite from Ambrette's laboratory, the Gardevoirite from Diantha, the Diancite and the Prison
  Bottle where Diancie and Hoopa stood: `ItemSourcesTests.Owed` names no item of X and Y's), and **the places' own songs**: eleven of ours in the modern sound and Kalos's own Team Flare themes (plan 31's
  instruments; every song in the music window, no clashes, no clicks). The research toast a battle raises is let go
  before the harness's legendary beats (the Battle Institute's Doublade had been told over Diancie's chamber). Tests
  `KalosFinishedTests`, `RematchParityTests`. **Deliberately left**, each with its reason in the rulings: the Friend
  Safari's other friends (plan 07 · O7), the palace's maze and fireworks, Pokémon-Amie and Super Training (plan 10's
  camp and plan 36's drills, no Kalos place of their own), Lumiose's online rooms (plan 07), the castle's scene inside,
  plan 41's circuit, case and gathering (EG4, EG7 to EG9, built for no region), `profile`'s Lumiose line and the
  skater's pose (plan 30). Shots: the `kalos` mode's `KALOS_FROM=finished` (`wk700` to `wk711`, `wks500` to `wks531`:
  the gate, its guide, the grounds and one of their Pokémon in battle, the palace's front and hall, its Furfrou and
  thanks, the bicycle shop, Malva's second round), looked at.
- **Parfum Palace's maze and fireworks, the castle's keeper at home** (2026-11-09, after Kalos finished; rulings, under
  that name). **The maze**: a map of its own behind the hall's back wall (`KalosRoute6_ParfumGarden`, clipped hedges
  round a fountain's plaza, a Max Ether at its far dead end), every path of it walked by `WorldWalk`. **The fireworks**:
  the owner by the fountain in the evening and at night once he has given his thanks, lighting them when asked (the
  scene effects' sparkles in waves and one burst under the bars; `FLAG_KALOS_PALACE_FIREWORKS`). **The castle**:
  Aubert's tour the first time the player comes in once he is home (`FLAG_KALOS_CASTLE_TOUR`) and the Leftovers once
  the Snorlax is woken. **Plan 40 · GE4 and GE5's Kalos row**: a designer in the Hotel Richissime's lobby who hands
  over the charms due and reads Kalos's three diplomas (`DiplomaTests.Designers`). Tests `KalosPalaceGardenTests`;
  shots the `kalos` mode's `KALOS_FROM=garden` (`wk720` to `wk723`, `wks540` to `wks560`), looked at. **Kalos is done**
  as far as plan 23 goes; what is not built belongs elsewhere, each named in the ruling: Pokémon-Amie (plan 10's camp,
  built and the same in every region), Super Training's hall (plan 36 · TR4), the Kalos Champion ribbon, circuit row,
  agency case and gathering (plan 41 · EG2, EG4, EG7, EG9), the skater's pose (plan 30's grown kit), the Friend
  Safari's other friends and the online rooms (plan 07), and `profile`'s Lumiose line (a quiet run on the Windows
  machine).
- **Kalos's training hall and Champion Ribbon** (2026-11-09, plan 36 · TR4 and plan 41 · EG2's ribbons; rulings, "The
  training halls of the other regions" and "The later regions' Champion ribbons"). **The hall**: a house of timber
  drawn in Laverre City south of the avenue's crossing (`tools/MapDraw/kalos/laverre_city.txt`, the door at 347, 217,
  warp 4 of the area), open from the first visit, on the hall's one plan (`LaverreCity_TrainingHall`: the head coach's
  drills, the clerk's two shelves, Tutor Odile and the club's Battle Points counter); a Bottle Cap of ours on Kiloude
  City's shore (542, 384). **The ribbon**: `RIBBON_KALOS_CHAMPION`, handed by Kalos's Hall of Fame scene
  (`RibbonRules.ChampionOf`). Tests `TrainingHallsTests`. **Still owed by plan 41, and why**: Kalos's row of
  `circuit.json` (EG4), its case at Looker's office (EG7, EG8) and Lysandre in the gathering (EG9) wait for those
  systems, which no region has yet: the hub (EG1) they stand in, the circuit, the agency and the fortress are each
  unbuilt, and a row written before its reader would be read by nothing. Kalos's part of each is one row once its
  session lands (plan 41's "Later regions add their rows"). (Since 2026-11-12 plan 41 · EG4, EG8 and EG9 have Kalos's
  rows: Diantha in `circuit.json`, the Borrowed Masterpiece as a provisional case, Lysandre in the gathering.)
- **Alola's species of ours in the wild** (2026-11-28, plan 03 · D15, design B): the 24 placeable species of Alola's batch
  in the overlays' `ours` of 11 late places, once Alola's Hall of Fame is entered (rulings, "Alola's and Galar's species of
  ours"). No teams beyond for Alola's League: they wait for the user.
- **Kalos's rows of the other plans' tables** (2026-11-12, a sweep of the tables "a new region adds its row" to; rulings,
  "Kalos's rows of the other plans' tables"). **Species of ours in the wild** (plan 03 · D15, design B, which waited for
  Kalos's maps): the 24 placeable species of Kalos's batch in the overlays' `ours` of its eleven latest grass places
  (Routes 18 to 21, the Pokémon Village, Frost Cavern, the Lost Hotel, Victory Road, Terminus Cave's depths, the Unknown
  Dungeon, Azure Bay) and on the water and the Super Rod of Azure Bay, Kiloude City, Victory Road and the Pokémon Village,
  each at its evolution level to four above, after Kalos's Hall of Fame; `OursSlotsTests.Placed` names Kalos. **The World
  Tournament** (plan 14 · B12): Kalos's section, `kalosLeaders` and `kalosChampion` on the rematch teams, both in the
  world's events, Diantha among the World Champions. **The bands** (plan 09 · L15): `SceneTransition.KalosBands`, the
  style guide's fifth table; `IntoBattleTests.KalosHasItsOwnThirteenBands`. **Romanian** (plan 17 · N6): every Kalos
  script, overlay and room line left untranslated (the castle's tour, the palace's garden and fireworks, the Château's
  guests, the designer, the Borrowed Masterpiece's clue people, and the gift runners of Kalos's Pokémon Centers).
  **The Kalos League's teams beyond (D15-T)**: built 2026-11-12 on the user's word (repeats allowed): Kalos's League has 26
  Pokémon against a batch of 24 placeable species, so two repeats, for this batch only (rulings, "The League's teams beyond"). Shots owed (the GPU is shared):
  a band of each kind (`gyms`-like `kwb_band_viola`, `kwb_band_diantha`), the tournament's Kalos events on its screen, and
  a species of ours met in Kalos's grass.
- **Finishing Kalos** (2026-11-12, the user's request "finish Kalos if it is not finished"). **Kalos's own festival**
  (plan 40 · GE9's owed row): the Solstice Serenade on 21 June in Lumiose's two parks south of the Prism Tower, four
  strings of lanterns lit into the night, two music stands of wrought iron (`FestivalMusicStand`, a card of Kalos's own;
  style guide, "Festivals"), a guitarist, a singer, a gentleman and a stall (`festival_serenade`), its gift a Throat Spray
  at a courier (rulings, "Kalos's own festival"); `FestivalTests`; shots `gift`'s `GIFTS_PART=festivals` `gf8e` to `gf8g`.
  **Viola's band**: her olive vest sank into her band and her pale gold hair into its light colour; her card is a soft
  lilac (`196,176,220`, the style guide's fifth table; `IntoBattleTests.KalosHasItsOwnThirteenBands`). **Free movement in
  Kalos** (plan 30, "The gate's owed, settled"): `fw30`, `fw33`, `fw36` to `fw39` shot in the `kalosgrown` mode
  (`KALOSGROWN_FROM=walk`), with lying people, map fishers, Route 17's Mamoswine ridden and a live body under a deck as
  grown figures (`kg60` to `kg69`); Kalos has no ledge and no ice tile, so `fw31` and `fw32` have nothing to show.
  **Still owed** then: the World Tournament's Kalos events and a species of ours met in Kalos's grass on the harness (shots
  only, the content is built and tested); `profile` with twelve live rigs and Lumiose's line on the Windows machine (the
  user's); the Friend Safari's other friends (plan 07); the user's look at the grown kit's Kalos and its gate.
- **Kalos's last owed** (2026-11-12, later; the user's "do all that is left for Kalos"). A sweep of every "Left" of this
  plan's Kalos bullets and the rulings found everything built since but two things of Kalos's own and the shots.
  **Lumiose's groomer** trims a Furfrou of the team into one of the nine trims for 500 dollars, the trim lasting five days
  on the team (`team trim`, `FormRules.Trim`, `TrimDaysPass`, `Pokemon.TrimDays` saved; rulings, "Lumiose's groomer and
  Furfrou's trims"), the last of plan 06 · R29b's left; `KalosGroomerTests`. **The owed shots**, the `kalos` mode's
  `KALOS_FROM=owed` (not part of the whole mode): the thirteen bands lit with their grown busts (`kwb_band_<name>`; four
  cards changed where a bust sank into its light colour, Grant's, Ramos's, Valerie's and Wikstrom's, and a Leader's name
  plate drawn over a grown bust's shoulder, which hid "Grant", "Olympia" and "Wulfric": style guide, the fifth table), a
  species of ours met from Route 18's own slots of ours after the Hall of Fame (`kwo01`: Coronafrill at 197; `kg50` was a
  hand-made battle on Route 2), and the groomer (`kwg01` to `kwg03`); the `venues` mode's `VENUES_FROM=kalos`: Kalos
  Leaders on the events' list (`vn40`), its bracket (`vn41`), Kalos's League opened with Diantha seated (`vn42`, `vn43`)
  and Beyond the League with Diantha's team beyond, Coronafrill, Signalmus and Faerieon (`vn45`, `vn46`; she went out in
  the headless matches both times, so no `vn44`/`vn47` of her on the stage). All looked at. And plan 30's grown details
  ("The gate's owed, settled", "Kalos's last owed"). **Left**, each another's or the user's: Cyllage's terraces are flat
  (the drawings have no heights, MapDraw's legend has no layer for them: a tool's work, not Kalos's content); the Friend
  Safari's other friends and Lumiose's online rooms (plan 07 · O7); `profile`'s Lumiose line and twelve live rigs (the
  user's Windows machine); the user's look at the grown Kalos.
### Alola
Decisions: four islands as four matrices of one world folder, joined by a ferry that is a warp with a scene (plan 18 · W5's `common.Crossing` within a region); trials replace gyms (`Region.Challenge = "trials"`: seven trials and four grand trials as story flags, the card showing the four stamps, the cap counting stamps); the Ride Pager is `Grants` (Tauros `Charge`, Lapras and Sharpedo `Surf`, Machamp `Strength`, Mudsdale `Climb`, Charizard `Fly`); totems are a trainer-like battle with a new `BattleConditions.TotemAura` (stat stages on entry) and `callsForHelp` set in their areas (plan 14 · B5's); Z-Moves at home as plan 06 · R21 builds them (the Z-Ring only to a bag without one, each trial's crystal as the original gives it); the three region-bound evolutions come alive; Ultra Beasts and Ultra Space are the post-game; the Battle Royal is plan 14 · B13 placed, if plan 14's decision 7 keeps it; the Rotom Dex, Poké Pelago and the Festival Plaza are left out.

**A decompilation of Pokémon Moon** (found by the user on 2026-10-24: [gradenGnostic/pokemoon](https://github.com/gradenGnostic/pokemoon)). By the overview's rule, a decompilation wherever one exists, Z5 looks at it first, before the dump reader of decision 5. What it was on 2026-10-24, read from its README: the European base release's ARM executable, about 16% of its functions in C (2,984 of 18,945; 298 matching exactly); no licence stated; and no game data: the README says retail resources stay outside it, supplied from the player's own copy. So unlike pret's GBA and DS projects and fuddlesworth/pokebw2 (Unova's, whose maps, events, encounters and trainers are files of the repository), it gives Alola's code (how a trial, a totem or a SOS call is worked out) but none of Alola's layouts, events, wild Pokémon or trainers. Z5 checks again what it holds then, and asks the user before anything is pinned: a licence must be given before it is fetched into a cache (plan 22 · U1 pinned pokebw2 under its GPL v3.0), and a reader that needs the player's own game files is decision 5's dump reader, whose rules hold (nothing of the game in the repository but numbers and layouts).

### Galar and Paldea
Moved on 2026-11-04 at the user's request to plans of their own, on an open-world engine instead of this plan's grid: [plan 32](32-open-world-engine.md) (the engine), [plan 33](33-galar.md) (Galar, the Isle of Armor and the Crown Tundra) and [plan 34](34-paldea.md) (Paldea, the Teal Mask, the Indigo Disk and Mochi Mayhem). The two decompilations of Sword this section recorded are in plan 33's "Where we are".

### Hisui
Optional since a second check (decision 9). Decisions: a side region reached from Sinnoh after its Hall of Fame (decision 3: the Celestic Town ruins, a scene of plan 02 · S15's post-game; Celestic Town is open since plan 01 · M7, and the ruins' cave, `celestic_town_cave`, is one of its warps locked until plan 02 opens it with its scene), so `RegionLink` gains `Kind { Next, Side }`, `LinkFrom` keeps giving the chain's link, a new `SideLinksFrom` the branches, and the link test counts chain links alone; Jubilife Village and five open areas as matrices of their own with `WildVisible`; catching from the field without a battle (a new `Overworld/FieldCatch.cs`, GPU-free: a throw at a `FieldPokemon`, the shakes from `CatchCalculator.Shakes` with the turn at 0 and Hisui's balls by the rows plan 06 · R28 gives them in `Formulas.BallTenths`, their reach and arc in the field this plan's, a throw from behind with a catch bonus of ours beside plan 10 · F5's back strike (`BattleConditions.Surprised`) for a battle it opens, a Pokémon that flees or turns to fight through `MeetWildPokemon`); strong and agile styles as a choice on a move (a new `BattleChoice.Style`, decision 4: Strong a quarter more power at priority −1, Agile three quarters at +1, each a PP more, refused by `WhyNot` outside Hisui and before the move is mastered, Platinum's action order kept); the research tasks of plan 15 · E1 and E2 gating the story by a rank summed from `Research.LevelOf`; Nobles as a field fight (a new `Overworld/NobleFight.cs`: the noble's charges along the arena's lanes as a function of time, balms thrown as `FieldCatch` throws, a stun opening a battle that can't catch); no gyms, no badges (`Challenge = "none"`).

### Lumiose (Legends: Z-A)
Decisions: a side era reached from Kalos after its Hall of Fame (decision 10), the second side link on Z17's `RegionLink.Kind.Side` (Z21 writes the branch if Hisui's Z17 hasn't, decision 9); a region of its own to the engine (`Data/regions/lumiose.json`, `Data/world/lumiose/`, `Data/music/lumiose/`), because its maps are Lumiose in another time and every map belongs to one region: Z2's Lumiose stays Kalos's, and no warp joins the two; the city laid from Z2's grid and changed by hand where Z-A changes it (decision 11); Hotel Z the player's home and the region's `Arrival`, Chikorita, Tepig and Totodile its starters, `lumiose-city` its dex (232 species, and `hyperspace`'s 132 with the expansion; both are in the pinned PokeAPI's `pokedexes.csv` that plan 18 · W3 reads), `Challenge = "royale"` (the card shows the rank, and plan 13 · V3's cap counts ranks), the party resting as plan 18 · W4's crossing has it; the twenty Wild Zones as areas with `WildVisible` (written in Z22, since Galar's Wild Area moved to plan 33's open world) and plan 10 · F10's alphas, their Pokémon caught from the field by Z18's `FieldCatch` where Hisui's sessions built it and met in battle through `MeetWildPokemon` otherwise; the Rogue Mega Evolutions as battles of a new `BattleKind.Rogue` on plan 06 · R20's rules (the foe enters Mega Evolved, as R20's Primal Reversion enters, with Z6's `TotemAura` stages, no running and no ball, and gives its stone when beaten), opened by a field phase on Z19's `NobleFight` where that exists; battles by the game's own turn order and `Ruleset`, for decision 4's reason (Z-A's real-time battles, cooldowns and changed move values are not rebuilt); the Z-A Royale as GPU-free state on the pattern of plan 01 · M7's Safari Game (a new `Models/Royale.cs`: twenty-six ranks from Z to A, points, the night's bonus card, a promotion ticket at each rank's threshold, kept in story variables, `VAR_ROYALE_RANK`, `VAR_ROYALE_POINTS` and `VAR_ROYALE_TICKET`, that scripts ask with `var`, and scored from the battle's log at `GameEngine.EndBattle`; its numbers are ours and `docs/mechanics/rulings.md` says so, since nothing of Z-A's can be read), its zones areas whose overlay marks them, its challengers people shown by `FLAG_ROYALE_NIGHT`, which the engine keeps equal to `GameClock.IsNight` while the player is in the era (decision 12), each night's teams drawn from a table of ours (`Data/world/lumiose/royale.json`, `TrainerRecord`'s shape, by rank) on a `BattleRandom` seeded by `GameClock.Today` and the rank, watching by their `Sight` and beaten for the night only; the Mega Dimension optional and last (decision 8). Many of the era's 232 species are Kalos's later ones and the Switch games', generated until plan 03's batches reach them.

## Sessions

Each session: the rule in a GPU-free class with its tests, the areas opened through the region's `world.json` with their overlays and scripts (`StoryTests` and `WorldWalk` as plan 02 and plan 01 use them), shots in `world`, `story` and `menus` with a prefix per region, and a `profile` line where something new is on screen.

### Kalos

### Z1 · Vaniville to Santalune, drawn by hand
- *Rewritten 2026-11-02 for the user's decision (b):* hand-drawn layouts in Kalos's shape from public descriptions of the maps (the order and shape of places, as Serebii and Bulbapedia describe them), never copying art, text or a script's text; no 3DS reader. ~~`tools/MapImporter/Dump/ThreeDs.cs` beside plan 22 · U1's `DumpFiles.cs`: the collision grid and heights to `WorldChunkFile`, zones to `WorldAreaFile`, the hash pinned as U1 pins Unova's;~~ `tools/MapDraw` (drawings of a character to a tile written as the world files) and `Data/world/kalos/world.json`; `Data/regions/kalos.json` (Sycamore, the Kanto starters as its second gift, the eight badges, three dexes, the `Arrival` in Vaniville Town for plan 22's plane); `TravelMode.Skating` in `FieldMovement` and `Player`, the skater's pose after the style guide's "Characters" gains it; Vaniville, Aquacorde, Route 2 and Santalune with its gym.
- Tests: `MapImportTests` builds a sampled grid byte by byte (a cliff's face, a slope, a bridge); the skates' pace, slide and refusals on a test map; `RegionTests` for Kalos's file. Shots: `wk01` to `wk06`, `lab`'s skating shot.
- **Done when** Santalune's gym is reached on skates from Vaniville and the user calls the first town recognisable.
- **Built so far** (2026-11-02, first part; the user judges the first town before the rest is drawn): `Data/regions/kalos.json` and Kalos's `RegionDatabase` entry (Generation 6; a new game in the bedroom of Vaniville Town's player's house, `VanivilleTown_PlayersHouse_2F` 4, 6; the `Arrival` before its door, Kalos 242, 722; Prof. Sycamore; Chespin, Fennekin and Froakie; the neighbour who is the rival, Serena beside the boy and Calem beside the girl; the eight badges; `kalos-central`; levels `[[2, 185], [68, 205], [76, 222]]` and caps `[12, 25, 32, 34, 37, 42, 48, 59, 68]`; `skates`), so Unova's plane now lands here; `TravelMode.Skating` (`FieldMovement.Coast`, `RefusesSkates`, `Overworld/SkateRules.cs`, the run button where the region skates and `FLAG_KALOS_ROLLER_SKATES` is set, `SkatingTests`); `tools/MapDraw` and Vaniville Town, Route 1 and Aquacorde Town drawn (`tools/MapDraw/kalos`), their ten rooms (`Data/maps/VanivilleTown_*`, `AquacordeTown_*`), two new `Architecture`s (`Hamlet`, `Canalside`; the style guide's rows), Kalos's cast in `characters.json` on the `Adult` build, two original songs (`Data/music/kalos/`), and the first chapter to the skates (`vaniville_town.txt`, `aquacorde_town.txt`, `VanivilleTown_PlayersHouse_1F.txt`, `common.KalosNewGame`; `VAR_KALOS_STORY`; Shauna's three teams in `Data/world/kalos/trainers.json`); `KalosTests` (the record, the drawings against the files, the legend, the areas, the start and the walk from the bedroom to every room and the café); the harness's `kalos` mode (`wk00` to `wk21`, `wks01` to `wks12`); rulings, "Kalos drawn by hand, its first chapter and its roller skates". **Second part** (2026-11-02, after the user accepted the first town): Route 2, Santalune Forest, Route 3 and Santalune City drawn (`kalos_route_2.txt`, `santalune_forest.txt`, `kalos_route_3.txt`, `santalune_city.txt`), their area files, overlays and wild tables (Kalos-Central species at levels 2 to 9), nine trainers of our own and Viola, Tierno and the neighbour's three teams (`Data/world/kalos/trainers.json`), seven rooms (`SantaluneCity_PokemonCenter_1F` with the Mart's counter inside, `SantaluneCity_Gym` with no puzzle, four houses), Viola's look (`characters.json`), the story to the Bug Badge (`kalos_route_2.txt`, `santalune_forest.txt`, `kalos_route_3.txt`, `santalune_city.txt`, `SantaluneCity_Gym.txt`; `common.KalosSantalune`; `VAR_KALOS_STORY` 5 to 9), Kalos's Town Map (`Data/world/kalos/townmap.json`) with Fly to Vaniville and Santalune (spawn 2), the Romanian of its map's words; `KalosTests` (the places, the wild Pokémon, the buildings, the rooms, the Town Map and the walk to Viola), the harness's `kalos` mode (`wk30` to `wk48`, `wks13` to `wks24`); rulings, the same section. The places reuse Kalos's two songs until plan 31. **Left**: the skater's pose; `lab`'s skating shot; the Central, Coastal and Mountain dexes as three listings (the data has all three's numbers; only `kalos-central` is the region's, since a region names one dex and three would need `Pokedex.Dexes`, the text keys and the area page to know a region of several); the Gym's web puzzle.

### Z2 · Lumiose and central Kalos
- Lumiose's octagon with its five plazas, the Prism Tower, the boutique (plan 11 · C10's screen with its stock), the cafés as rooms; Routes 4 to 7, Camphrier, Cyllage and its gym; `Architecture.Lumiose` and `Cyllage`, each a row of the style guide's "Buildings" first; the Kalos music roles.
- Tests: `WorldWalk` through every plaza and gate; the boutique sells and the outfit saves. Shots: `wk10` to `wk18`, `menus` `28e_boutique_lumiose`; `profile`'s Lumiose line.
- **Done when** the city is walked round its ring in both directions and `profile` holds 8 ms on its busiest plaza.
- **Built so far** (2026-11-02, first part): Route 4 (the Parterre Way, a formal garden of fountains, flower beds and tall grass, `kalos_route_4.txt`) and Lumiose City (an octagon of three rings and six avenues round the Prism Tower, five plazas and the south square, thirty-six blocks found at their doors, `lumiose_city.txt`), their area files, overlays and wild Pokémon (Route 4: Kalos-Central garden species at 7 to 9), three trainers of ours and Sycamore's team (`kalos_sycamore_1`, the class Pokémon Professor); `Architecture.Lumiose` and `PropType.PrismTower` (the style guide's rows); five rooms (`LumioseCity_PokemonCenter_1F` with the Mart's counter, `LumioseCity_SycamoreLab`, `LumioseCity_LysandreCafe`, `LumioseCity_Cafe`, `LumioseCity_SouthHouse`; the other 31 doors locked); Sina, Dexio and Lysandre's looks; the story on `VAR_KALOS_STORY` 9 to 12 (the assistants at the south gate, the professor's battle and Kanto's first three, Lysandre's café; `lumiose_city.txt`, `LumioseCity_SycamoreLab.txt`, `LumioseCity_LysandreCafe.txt`, `common.KalosLumiose`); Kalos's objectives 509 to 511 with "nothing presses" moved to 599; the Town Map's blocks and Fly to Lumiose (spawn 3); plan 31 · MU3's songs pointed at Routes 2 to 4, the forest, Santalune, its rooms and Gym (Lumiose plays Santalune's until plan 31 writes its own); `KalosTests` (the places, the tower, the rooms, the Town Map, and the walk up Route 4 and round all three rings to every plaza and room), the harness's `kalos` mode (`wk50` to `wk73`, `wks25` to `wks29`); rulings, "Lumiose City and Route 4, drawn by hand". **Second part** (2026-11-03): the road west out of Lumiose's Vert gate opened after Lysandre's café (`VAR_KALOS_LUMIOSE_ROADS` 1; the north, east and south roads still turn the player back); Route 5 (the Skaters' Lane), Camphrier Town, Route 6 (the Palace Avenue, to the palace's shut gate), Route 7 (the Riverbank Walk, its Snorlax between the rocks), Route 8's northern stretch (the Cliff Coast Path, shut south of Route 7's way in by a rockfall) and Cyllage City on three terraces drawn (`kalos_route_5.txt` to `kalos_route_8.txt`, `camphrier_town.txt`, `cyllage_city.txt`), their area files, overlays and wild tables (Kalos-Central's and, on the coast, Kalos-Coastal's species at 9 to 15), ten trainers of ours, two Gym hikers, Tierno's second team, the neighbour's three Cyllage teams and Grant's (`kalos_grant_1`, Amaura and Tyrunt at 25); `Architecture.Cyllage` (the style guide's row; Camphrier is `OldTimber`); fifteen rooms (Lumiose's boutique on the wardrobe screen with `clothes.json`'s `lumiose` stock, a stone shop and two houses; Camphrier's Pokémon Center, castle and three houses; Cyllage's Pokémon Center, Gym, bicycle shop and three houses); Grant's look; the story on `VAR_KALOS_STORY` 12 to 18 (Tierno on Route 5, the castle's keeper, the palace butler's Poké Flute, Snorlax woken, the neighbour in Cyllage, Grant and the Cliff Badge; `kalos_route_5.txt`, `camphrier_town.txt`, `kalos_route_6.txt`, `kalos_route_7.txt`, `cyllage_city.txt`, `CyllageCity_Gym.txt`); Kalos's objectives 512 to 517; the Town Map's blocks and Fly to Camphrier (spawn 4) and Cyllage (spawn 5); the Prism Tower redrawn as a short stepped tower of pale steel and lit glass that stands whole in the picture (style guide, "Props"); `KalosTests` (the places, the tables, the rooms, the Snorlax's gap, the boutique's stock, the walk from the bedroom through Camphrier to Grant and the objectives), the harness's `kalos` mode (`wk74` to `wk105`, `wks30` to `wks41`; `KALOS_FROM=central` runs this part alone); rulings, "Central Kalos, drawn by hand: Route 5 to Cyllage City". **Left of Z2**: the castle's own scene inside (its keeper meets the player in the street instead), the palace itself (Parfum Palace's grounds and owner) and the Connecting Cave between Route 7 and Route 8 (Z3's, with Ambrette and the rest of Route 8); the Cyllage Gym's climbing wall and Cyllage's road north (Route 10, Z3); the bicycle shop's bicycle; Lumiose's north, east and south roads and the rest of its shut doors, the hotels and the Gym in the tower (Z4); the cafés beyond these two; the river's and the sea's water tables (nobody surfs yet); Lumiose's, Camphrier's and Cyllage's own songs and the rest of Kalos's music roles (plan 31); `profile`'s Lumiose line (needs the Windows machine's quiet run); `menus`' `28e_boutique_lumiose` (the boutique is shot in `kalos` as `wks30_boutique_lumiose`); the drawings have no heights, so Cyllage's terraces are flat ground with cliff tiles between.

### Z3 · Shalour, the coast and the Tower of Mastery
- Routes 8 to 12, Ambrette, Geosenge, Shalour and the Tower's scene (plan 06 · R20's rules; the Key Stone only to a bag without one, the Lucario and its stone), Coumarine; sky trainers (if plan 14's decision 7 keeps B2) and hordes placed from their tables (plan 14 · B2 to B4); the Friend Safari (optional).
- Tests: the Tower's script gives the Key Stone only to a bag without one and its Lucario once; with B2, a sky trainer refuses a grounded party. Shots: `wk20` to `wk28`, a Mega in a Kalos battle.
- **Done when** a Lucario Mega Evolves in a harness battle after the Tower's scene.
- **Built so far** (2026-11-03, first part): Cyllage's road north opened; Route 10 (the Menhir Trail, two lines of standing stones), Geosenge Town (a ring of stones, its Pokémon Center and two houses), Route 11 (the Miroir Way, east and north) and Shalour City (its Pokémon Center, Gym, two houses and the Tower of Mastery on the shore) drawn (`kalos_route_10.txt`, `geosenge_town.txt`, `kalos_route_11.txt`, `shalour_city.txt`), their area files, overlays and wild tables (Kalos-Coastal's species at 17 to 21), six trainers of ours and Korrina's two teams (`kalos_korrina_1` for the Rumble Badge; `kalos_korrina_tower`, a Mega Lucario with the trainer's own Key Stone); eight rooms (`GeosengeTown_PokemonCenter_1F`, two Geosenge houses, `ShalourCity_PokemonCenter_1F`, `ShalourCity_Gym`, `ShalourCity_TowerOfMastery`, two Shalour houses); Korrina's and Gurkinn's looks; the tower a `BuildingKind.Tower`; the story on `VAR_KALOS_STORY` 18 to 22 (Trevor in Geosenge, the tower's first visit, the Rumble Badge, the Key Stone only to a bag without one, Korrina's Mega Lucario and a Lucario holding its Lucarionite once; `geosenge_town.txt`, `ShalourCity_TowerOfMastery.txt`, `ShalourCity_Gym.txt`); Kalos's objectives 518 to 521; the Town Map's blocks and Fly to Geosenge (spawn 6) and Shalour (spawn 7); `KalosTests` (the places, the tables, the rooms, the walk to the tower and Korrina, the objectives, the tower's gifts once and the Lucario Mega Evolving with the stone it gave, on the battle's rules); rulings, "Route 10 to Shalour City and the Key Stone, drawn by hand". No harness shots were taken (three GPU agents were busy): a later session adds to the `kalos` mode the four places by day and after dark (`wk106` on: Route 10's stones, Geosenge's ring, Route 11, Shalour's square and tower), the eight rooms, and the story (`wks42` on: Trevor, the tower's first visit, Korrina's battle and Badge, the Key Stone, Korrina's Mega Lucario in battle as it Mega Evolves, the Lucario received), and a battle of the player's Lucario Mega Evolving, which is this session's "done when". **Left of Z3**: Reflection Cave between Route 11 and Shalour (a cave map; no drawn region has one yet), the Connecting Cave, Route 8's south, Ambrette Town, Route 9 and the Glittering Cave, Route 12 and Coumarine City; the Gym's rails; hordes and sky trainers; the rooms' and places' songs (plan 31).

- **Second part** (2026-11-03): the first part's owed shots taken (the `kalos` mode's `KalosCoast`, `KALOS_FROM=coast`: `wk106` on the four places by day and after dark and the eight rooms, `wks42` on the story from Trevor to the Lucario received, `wkm01` on the player's own Lucario Mega Evolving in a battle, which is Z3's "done when": `Mega Lucario` stands on the player's platform after the Key Stone's flash); their faults fixed (Trevor's trigger moved north so he is in the picture when the scene starts, the harness's tower scenes aimed at Gurkinn's tile). **Caves in the hand-drawn tool**: `layout.json`'s `maps` (`MapDrawing`, own matrix, rock fill) and the legend's `c`, `r`, `M` and `m` (`docs/mechanics/rulings.md`, "The coast road, two caves and Coumarine City"). Built: Route 8's rockfall gone and its path on south (`kalos_route_8_south.txt`, three trainers and an item), **Ambrette Town** (`ambrette_town.txt`: Pokémon Center, west house, aquarium, cottage, a pier; spawn 8), **Route 9** (four trainers, the Glittering Cave mouth), **Glittering Cave** and **Reflection Cave** (maps of their own, `GlitteringCave` and `ReflectionCave`, matrices 2 and 1; two trainers and two or three items each; Reflection Cave's mouth off Route 11), **Route 12** (the Blossom Road, three trainers) and **Coumarine City** (Pokémon Center, two houses and a shut Gym; spawn 9): eleven and three more trainers of ours (`kalos_*` in `trainers.json`), four rooms and three rooms, `KalosTests` (the caves' mouths and ways out, the walk to every chamber of both caves, Ambrette's and Coumarine's doors, Route 12's species), the town map's blocks and Fly (the Romanian texts of its lines too), goldens accepted (levels). **Left of Z3**: Coumarine's Gym and Leader (Kalos's fourth Badge; the shut door waits for it), the Connecting Cave (Route 7 and Route 8 already join in the open: decision, rulings), the fossil laboratory (no Kalos fossil among the items), the Gym's rails in Shalour, hordes and sky trainers (plan 14), the Friend Safari, the new places' songs and a cave song (plan 31), the sea's water tables (nobody surfs yet).

### Z4 · The mountain, Team Flare and the League
- Lumiose's second half, Laverre, Dendemille, Anistar, Couriway, Snowbelle, the Flare labs, the Pokémon Village, Victory Road and the League; `KalosHallOfFame`; the three dexes' diplomas; the link to Alola confirmed in `RegionDatabase` (plan 18 · W4's `Transport.Plane`, its departure map a room of ours in Lumiose City, since Kalos has no airport in the original).
- Tests: every chapter's script to its end headless; the Hall of Fame opens the crossing. Shots: `wk30` to `wk40`, `st40_kalos_crossing`.
- **Done when** a Kalos game is played from Vaniville to the Hall of Fame by the playthrough tests and the attendant takes the player on.
- **Built so far** (2026-11-07): Kalos drawn on to its Hall of Fame (`docs/mechanics/rulings.md`, "The mountain, Team Flare and the League, drawn by hand"). Z3's Coumarine Gym (Ramos, the Plant Badge; `CoumarineCity_Gym`); Route 13's badlands from Coumarine's north edge to Route 5 with the Power Plant (`KalosPowerPlant`: two grunts and Aliana, the power back, `VAR_KALOS_LUMIOSE_ROADS` 2 opening Lumiose's north gate); Clemont's Gym in the Prism Tower (`LumioseCity_PrismTowerGym`, by the lift operator at the tower's south foot); Route 14's marsh and the neighbour; Laverre City (Valerie, the Fairy Badge); Routes 15 and 17 through Dendemille Town (Route 17 under snow, walked not ridden) to Anistar City (Olympia, the Psychic Badge, Lysandre's broadcast); Lysandre's laboratory under his café (`LumioseCity_LysandreLabs`, reached through the waiter) and Team Flare's base under Geosenge's ring of stones (`GeosengeTown_FlareHQ`: grunts, Celosia, Bryony, Lysandre again and Xerneas at 50); Route 18 south from Anistar (a ruling: X and Y's leaves Geosenge) to Couriway Town, Route 19 to Snowbelle City (Wulfric, the Iceberg Badge), Route 20's winding woods, the Pokémon Village, Route 21 with the neighbour's last battle and Victory Road's guard, **Victory Road** (a cave of its own, matrix 3, with two mouths: the legend's new `u` and `n`), and the Pokémon League (a hall of four doors in any order and the Champion's in the middle, Malva, Siebold, Wikstrom, Drasna and Diantha with her Mega Gardevoir) and Kalos's Hall of Fame (`KalosLeague_HallOfFame.txt`: `KalosHallOfFame`, home, the credits); `VAR_KALOS_STORY` 22 to 31, objectives 522 to 530; spawns 10 to 15 and the Town Map's blocks; 25 rooms, 16 areas, about seventy trainers of ours and the cast's looks; the flight to Alola confirmed in Lumiose's Pokémon Center (where Z5 put it). `KalosTests` hold the places, the tables, the rooms, the walk from the bedroom to the League's Hall of Fame, the objectives, the gates and every chapter played headless from Ramos to the Hall of Fame and the flight on. **Left**: the playthrough bot's itinerary from Vaniville to the Hall of Fame (the "done when"; the headless chapter test plays the scripts, not the field), the three dexes' listings and diplomas, Route 16, the Lost Hotel, Frost Cavern, Terminus Cave, Kiloude City, AZ and the post-game, the Gyms' puzzles (Clemont's quiz, Valerie's, Olympia's and Wulfric's floors), the Mamoswine ride, hordes and sky trainers, and every new place's own song (plan 31).
- **The loose ends** (2026-11-07, afterwards; rulings, "Kalos's loose ends: the three Pokédexes, the whole playthrough, Route 16 to Kiloude City"): **the three regional Pokédexes** (a region file's `dexes`: Kalos-Central, Kalos-Coastal and Kalos-Mountain, all given on entering the region, each listed in the Pokédex with its own diploma, counted once each on the Trainer Card); **the bot's whole way** (`Itineraries.KalosMiddleChapters` and `KalosWhole`: the opening, Z1 to Z3 and the last chapters in one itinerary, played from the bedroom in Vaniville to the Hall of Fame by `PlaythroughTests.AKalosGamePlaysWholeFromTheBedroomInVanivilleToTheHallOfFame`); **the optional places**, drawn by hand with `tools/MapDraw`: Route 16 (north-east out of Lumiose, whose north-east gate now opens with the power) with the Lost Hotel at its head, Frost Cavern off Route 17's snow, Terminus Cave off Route 13's badlands (three caves of their own, matrices 4 to 6), Kiloude City on the sea west of Couriway Town (a Pokémon Center and two houses, a pier, Fly spawn 16), and AZ on its landing after the Hall of Fame (his story, a battle and three Rare Candies); fifteen trainers of ours and AZ, four wild tables of twelve slots, twelve items; `KalosLooseEndsTests`, the harness's `kalos` mode (`KALOS_FROM=loose`: `wk300` to `wk325`, `wks100`). **Still left**: the Gyms' puzzle pieces (Clemont's quiz, Valerie's, Olympia's and Wulfric's floors), the Mamoswine ride, the Poké Ball Factory, the Battle Château, Parfum Palace's inside, Lumiose's east and south-east gates, hordes and sky trainers, and every new place's own song (plan 31).

### Z4b · Kalos after its Hall of Fame
*Written 2026-11-07 (wave 92), after Z4's loose ends had drawn Kiloude City and put AZ on its landing.* The post-game of X
and Y as it is publicly described (the order of its events, its places and its levels, never a picture, a line or a
script's text), drawn with `tools/MapDraw` and written in our own words, Kalos's movement left on `Eight`. Its count is
`VAR_KALOS_POSTGAME` (0 the Hall of Fame entered, 1 the TMV pass, 2 the neighbour beaten in Kiloude, 3 the Mega Ring
upgraded), and Looker's episode's `VAR_KALOS_LOOKER` (0 to 7).
- **Home and the last two gates.** The Hall of Fame's scene opens Lumiose City's east and south-east gates
  (`VAR_KALOS_LUMIOSE_ROADS` 3; Lumiose's arrival gives it to a save already past the Hall of Fame) and sends the player
  home, where Mom says the professor waits at Lumiose Station. The east gate leads onto the station's square (a piece
  drawn east of the city, Lumiose's own area) and **Lumiose Station** (`LumioseCity_Station`): Sina and Dexio, then the
  professor with the TMV pass (a flag, `FLAG_KALOS_TMV_PASS`: the data has no item of that name) and the TMV's barrier,
  whose attendant rides the player to Kiloude City and Kiloude's back. The south-east gate leads down a shore road to
  **Azure Bay** (a new area, `azure_bay`) and over its sandbar to **Sea Spirit's Den** (a cave of its own).
- **Kiloude's neighbour.** The rival waits on Kiloude's northern hill once the pass is had, battles (X and Y's last team,
  a little stronger), gives the Absolite the first time and battles again once a day (`FLAG_DAILY_KALOS_RIVAL_KILOUDE`).
- **The sundial and the Mega Stones.** The professor waits by Anistar's sundial once the neighbour is beaten and upgrades
  the Mega Ring (`FLAG_KALOS_MEGA_RING_UPGRADED`); from then on X and Y's fourteen post-game stones lie where X and Y
  hide them (Cyllage's Gym, Reflection Cave, Victory Road, Couriway Town, Santalune Forest, Route 16, Glittering Cave, the
  castle in Camphrier, Laverre City, Frost Cavern; the Banettite in the Lost Hotel, since the Chamber of Emptiness isn't
  drawn), both versions' stones at the same place, at any hour (X and Y's one hour of the evening is not kept).
- **The bird by the starter.** As the player first steps out of the house after the Hall of Fame the bird of their first
  Pokémon's choice crosses Vaniville's sky (Articuno for Chespin, Zapdos for Fennekin, Moltres for Froakie) and roams
  Kalos's grass at 70 (three roaming slots of Kalos's own, `roamer start … kalos`, its level by `LevelHere`). Once it has
  fled a dozen times it settles in Sea Spirit's Den (its state 4, `Roamers.Resting`), where it waits to be battled.
- **Terminus Cave's depths and Zygarde.** A worker stands in the passage at the head of Terminus Cave's great hall until
  the Hall of Fame; beyond it the depths (a cave of its own, matrix 7) go down three chambers to the last basement, where
  Zygarde sleeps (70).
- **The Unknown Dungeon and Mewtwo.** A cave mouth at the head of the Pokémon Village, the village's Pokémon gathered
  before it until the Hall of Fame; inside (matrix 8), strong wild Pokémon and Mewtwo at the end (70), then the Mewtwonite
  X and Y (both: the game has no versions) after it is beaten or caught.
- **Looker's episode** (once the Mega Ring is upgraded; Looker's Bureau near Rouge Plaza, `LumioseCity_LookerBureau`): the
  tickets hidden in the city, the back alley's children and Emma with her Espurr, the gang at Lumiose Station, the
  museum's thief and the alleys' sting with the butler at the bureau, Malva at the hotel (`LumioseCity_HotelRichissime`)
  and Lysandre's old laboratory with its scientists and Essentia three times under Xerosic's control, Looker's farewell at
  the museum (`LumioseCity_Museum`) and the café, and Essentia's rematch on Tuesdays, Thursdays and Saturdays.
- Objectives 531 to 534 (the station, Kiloude, the sundial, Looker's Bureau) before 599; the stones, the bird and the two
  legendaries ask nothing of the story.
- Tests: `KalosPostGameTests` (the places, mouths and ways out, the walk from the bedroom reaching every new place and
  chamber, the guards and the gates by the story, the station's ride both ways, the rival's daily battle and the Absolite
  once, the Mega Ring's stones, the bird by each starter and its rest after a dozen flights, Zygarde and Mewtwo with the
  stones once, Looker's episode played headless to its end and the epilogue's days); `KalosSpeciesTests` if cheap
  (plan 40 · GE1's check for Kalos's three Pokédexes). Shots: the `kalos` mode's `KalosPostGame`
  (`KALOS_FROM=postgame`: `wk400` on, the places by day and after dark, `wks200` on, the scenes).
- **Done when** a Champion of Kalos takes the TMV to Kiloude, beats the neighbour, has the Mega Ring upgraded, meets
  Zygarde, Mewtwo and the resting bird, and plays Looker's episode to its end, headless, with the places shot.
- **Built** (2026-11-07, wave 92; rulings, "Kalos after its Hall of Fame"): all of the above. Drawn with `tools/MapDraw`:
  the station's square east of Lumiose (`lumiose_station.txt`, Lumiose's own area, with the station's sign), Azure Bay
  south-east of it (`azure_bay.txt`, a new area: its road, meadow, beach and sandbar, two trainers, two items, twelve
  shore species at 58 to 61) and three caves of their own: Terminus Cave's depths (matrix 7, three chambers, three
  trainers, three items, 60 to 63, Zygarde), the Unknown Dungeon (matrix 8, its mouth cut into the Pokémon Village's
  head, three items, 64 to 66, Mewtwo) and Sea Spirit's Den (matrix 9, on the bay's island, the three birds' place);
  Terminus Cave's narrow way north opened past its worker. Four rooms: `LumioseCity_Station` (a new door off the
  square), `LumioseCity_LookerBureau`, `LumioseCity_Museum` and `LumioseCity_HotelRichissime` (Lumiose's doors 23, 2
  and 19, opened by the Mega Ring and the Hall of Fame), and the laboratory's post-game people. Twenty-six trainers of
  ours in Kalos's `trainers.json` (the neighbour's three Kiloude teams, the bay's, the depths', the park's four
  children, the station's gang, the three suspects, the butler, Malva's, two scientists and Essentia's four) and the
  looks of Emma, Essentia, Xerosic and the gang (the classes Lumiose Gang, Suspect, Butler and Agent, with their
  Romanian). The scripts on `VAR_KALOS_POSTGAME` 0 to 3 and `VAR_KALOS_LOOKER` 0 to 7 (`LumioseCity_Station.txt`,
  `LumioseCity_LookerBureau.txt`, `LumioseCity_Museum.txt`, `LumioseCity_HotelRichissime.txt`, `anistar_city.txt`,
  `terminus_cave.txt`, `terminus_cave_depths.txt`, `pokemon_village.txt`, `unknown_dungeon.txt`,
  `sea_spirits_den.txt`, and Lumiose's, Kiloude's, Vaniville's, the café's, the laboratory's, the Hall of Fame's and
  Mom's), Looker's cases counted where they have several parts (`VAR_KALOS_LOOKER_TICKETS`, `VAR_KALOS_ALLEY`,
  `VAR_KALOS_STING`). The bird's three roaming slots of Kalos's own (`Roamers`: `KalosRoutes`, `Resting` once
  `RestsAfter` flights are counted in `FledVariable`; `roamer start … kalos`), and every script's roamer met at the
  region's level (`LevelHere`). The fourteen post-game stones as item balls shown by `FLAG_KALOS_MEGA_RING_UPGRADED`.
  Objectives 531 to 534. Tests: `KalosPostGameTests` (the places, mouths and ways out, `WorldWalk` reaching every new
  place, chamber and stone, the gates by the story, the TMV both ways, the neighbour once and daily with the Absolite
  once, the sundial and the stones, the bird by each starter, its rest after twelve flights and its battle in the den,
  Zygarde and Mewtwo once with both Mewtwonites, Looker's episode played headless to its end and Essentia's days, the
  objectives, the roamer's region word), `KalosSpeciesTests` (plan 40 · GE1's check for the three Pokédexes' 457
  species, the owed ones named with their owners, Kalos in `docs/mechanics/species-owed.md`); the tests that count
  the roamers, the objectives and the item balls take Z4b's in, and the Kalos playthrough heals in the League's hall
  between the Four (Z4b's trainers had moved the dice and the bot, worn by three of the Four, lost to the fourth). Shots:
  the `kalos` mode's `KalosPostGame` (`KALOS_FROM=postgame`: `wk400` to `wk430`, `wk440` to `wk442` after dark, `wks200`
  to `wks235`), looked at. **Left**: the Battle Maison, the Friend Safari, Kalos's water (surfing and the rods), the
  Kanto starter's stone, the Chamber of Emptiness, the Poké Ball Factory, the Battle Château, Lumiose's other shut
  doors, a station building in Kiloude, the stones' evening hour, the 143 species `KalosSpeciesTests` lists as owed,
  and every new place's own song (plan 31).
- **Kalos's Gyms, its water and the Mamoswine ride** (2026-11-08; rulings, "Kalos's Gyms, its water and the Mamoswine
  ride"): the Prism Tower's three quiz gates (`ElectricGate` things, `FLAG_KALOS_PRISM_GATE_1` to `_3`), Valerie's
  doll's house and Olympia's pads of light joined by warp panels, Wulfric's turntables (`SnowbelleTurntables`, a new
  `GymPuzzle`, drawn by `GymPieces.BuildSnowbelle`); water and rod tables for twelve places (the coasts, the rivers and
  lakes, Azure Bay and Kiloude at post-game levels), the Old Rod (Ambrette's aquarium), Good Rod (Coumarine's east
  house), Super Rod (Couriway) and HM03 (Gurkinn); Route 17 drifted in three bands (`TileBehavior.SnowDrift`, MapDraw's
  `%`) and ridden on a Mamoswine the route lends (`RidePager.LentRides`, four standing on it); sixteen routes' hordes in
  `hordes.json` and five Sky Trainers; the bot's itinerary through the gates, panels, turntables and drifts;
  `KalosGymsAndWaterTests`. **Left**: Santalune's, Cyllage's, Shalour's and Coumarine's puzzle pieces, Coumarine's port,
  Waterfall and the other HMs, and the places' own songs (plan 31 has written none for them).
- **Kalos's last places** (2026-11-08, a session after wave 92 beside another of Kalos's; rulings, "Kalos's last places:
  the stone shop, the Battle Maison, the Chamber of Emptiness and the rest"). Drawn with `tools/MapDraw`: the **Chamber
  of Emptiness** (matrix 20, a cave off Santalune City's north-west corner; the Banettite moved there from the Lost
  Hotel, and Yveltal at 70 after the Hall of Fame, X and Y's other version's legendary), **Kiloude Station** and the
  **Battle Maison** (two buildings on Kiloude's street; the train runs between the two stations' rooms; the Maison is a
  round of seven single battles on the venues' frame, `venue ... maison`, against FC1's later sets by the rounds won,
  with a prize counter, `frontier prize maison`, over the new `Data/facility-prizes.json`), the **Poké Ball Factory** on
  Laverre City's east side (open with the Fairy Badge: three grunts and the president's Master Ball), the **Battle
  Château** on Route 7 (the day's guests by `random`, Kalos's Leaders by the weekday after the Hall of Fame, eight titles
  of ours), and two of **Lumiose's shut doors** opened on a Herboriste and a Poké Ball boutique. The **stone shop** sells
  every evolution stone and its owner gives the Kanto Pokémon's Mega Stone after the Hall of Fame. The **stones'
  evening hour**: `Story/ClockFlags.cs` keeps `FLAG_KALOS_STONES_GLINT` by the hour (20:00 to 20:59, with the Mega Ring
  upgraded), which the fourteen stones' balls are shown by. Rooms `KiloudeCity_Station`, `KiloudeCity_BattleMaison`,
  `KiloudeCity_BattleMaisonHall`, `LaverreCity_PokeBallFactory`, `KalosRoute7_BattleChateau`, `LumioseCity_Herboriste`,
  `LumioseCity_BallBoutique`; seventeen trainers of ours in Kalos's `trainers.json` (`kalos_flare_grunt_factory_*`,
  `kalos_chateau_*`). `KalosSpeciesTests.Owed` 143 → 115 (the stones' twenty-three, Weavile by the Maison's Razor Claw,
  Yveltal, and Trubbish, Garbodor and Rotom out of three shaking bins in the Lost Hotel), its owed items 21 → 4; `ItemSourcesTests.Owed` loses the Kanto starters' stones, the Sachet, the Whipped
  Dream, three weather rocks and the Thick Club. Tests `KalosLastPlacesTests`; shots the `kalos` mode's
  `KALOS_FROM=lastplaces` (`wk500` to `wk520`, `wks300` to `wks313`), looked at. **Left**: the Friend Safari (no seam:
  plan 07 · O7's friend list doesn't exist), the Maison's other three rooms, hosts, hard rooms and a round put down (plan
  37 · FC2), the Château's levels by the title and other regions' guests (FC4), Lumiose's restaurants (FC5) and its other
  shut doors, and the new places' own songs (plan 31).

### Alola

### Z5 · The four islands, the Ride Pager and the ferry
- `Data/world/alola/` with four matrices and Aether Paradise; `Data/regions/alola.json` (Kukui, Rowlet, Litten and Popplio, `Challenge = "trials"`, the stamps, the `Powers` list, the `Arrival` at the player's new home on Melemele); `StoryState.Grants`, `SaveData.FieldGrants`, the `grant` command and the `granted` question, the ride's species on `usemove`'s band, `FieldMoves.Charge` and `Climb`, the rider drawn on its Pokémon as a surfer is (the style guide's "Characters" first), with `Strength` as plan 02 · S2 leaves it (a story flag, `FieldMoveRules.StrengthFlag`, that `common.Boulder` sets and `KeepFieldMovesInForce` turns into `Player.PushesBoulders`) and the obstacles' scripts asking the grant; the ferry's scene; Melemele's towns and Routes 1 to 3.
- Tests: a grant opens a rock that no party move opens; a save without `FieldGrants` loads empty; the ferry warps between matrices in `WorldWalk`. Shots: `wa01` to `wa08`, `lab` with a Tauros charge.
- **Done when** the player rides Tauros through a rock on Melemele with no Pokémon that knows Rock Smash.
- **Built so far** (2026-11-04, first part): Melemele drawn by hand (Route 1 with the new home and the lab, Iki Town, the
  Mahalo Trail, Hau'oli City's west end), nine rooms, the chapter from Mom to Hau'oli City (`AlolaTests`), the airline's
  attendant in Lumiose's Pokémon Center; rulings, "Alola's first chapter, drawn by hand".
- **Second part** (2026-11-07; rulings, "The rest of Melemele, the Ride Pager and Akala as far as Brooklet Hill"; the
  facts researched online from Serebii's and Bulbapedia's pages of each place, its exits, trainers, wild Pokémon and the
  story's order, never their pictures or words): **the rest of Melemele** (Hau'oli's east end and marina, Route 2 with
  its Pokémon Center and berry fields, Route 3 over its gorge, Melemele Meadow, the shore to Ten Carat Hill behind a
  cracked rock, and Verdant Cavern and Ten Carat Hill as maps of their own, matrices 1 and 2); **the Ride Pager**
  (`Overworld/RidePager.cs`: a ride is a story flag that grants its field move in Alola whatever the options' helpers
  row says, the ride's species seen doing it; Tauros Rock Smash, Lapras Surf, Charizard Fly, Machamp Strength; Stoutland a
  flag alone); **the ferry** (a sailor at each pier's end, after the professor's boat); **Akala as far as Brooklet Hill**
  (matrix 3, `Akala`: Heahea City, Route 4, Paniola Town, Paniola Ranch, Route 5's south half and Brooklet Hill), drawn
  with MapDraw's new `MapDrawing.Areas` (a map of its own with several areas); the story from the marina to Lana's
  trial (`VAR_ALOLA_STORY` 8 to 18: Team Skull and Ilima, the festival and the Z-Ring, Ilima's trial and the Normalium Z,
  the meadow, Hau on Route 3, Hala's grand trial with the stamp, the Fightinium Z and Tauros, the boat, Hau in Paniola,
  Mallow and Stoutland, Gladion, Lana's trial with Lapras and the Waterium Z); nine rooms (four Pokémon Centers, five houses and shops); a road song for Akala (`alola/route4`); five looks (Ilima, a Team
  Skull grunt, Mallow, Lana, Gladion) and three classes; 36 trainers of ours; objectives 607 to 617;
  `AlolaIslandsTests` (the walk to every new place, the spawns, the Ride Pager's grants, Tauros breaking the rock with
  no knower, and the story headless). **Z5's "done when" holds headless** (`TaurosChargesTheRockBeforeTenCaratHill…`):
  the rock gives way to a Tauros with no team member that knows Rock Smash, but as a helper's move from the rock's
  question, not ridden (below). **Shots owed** (none taken: three agents had the GPU): the `alola` mode gains, after
  `wa25`, `wa30` to `wa37` Hau'oli's east end and marina, Route 2 by the Pokémon Center and before Verdant Cavern, Route
  3's bridge, Melemele Meadow, the shore before Ten Carat Hill, inside Ten Carat Hill and Verdant Cavern (by day; Route 2
  and the meadow after dark as `wa38`, `wa39`), `wa40` to `wa47` Heahea's plaza and pier, Route 4, Paniola Town, the
  ranch's paddocks, Route 5's Pokémon Center and Brooklet Hill's two lakes, the new rooms `wa50` to `wa63`, and the story
  `was30` on (the marina's grunts and Ilima, the festival's stage and the Z-Ring, the three dens and the totem
  Gumshoos, the meadow, Hau on Route 3, Hala's grand trial and its stamp, a Tauros's cut-in breaking the rock, the boat's
  fade, Hau in Paniola with a Z-Move in battle, Mallow, Gladion, Lapras carrying the player across Brooklet Hill and
  the totem Wishiwashi schooling); `tools/dev/shots.sh <dir> alola` takes them once the mode has them, and the profile's
  line for Hau'oli. **Left of Z5**: Ula'ula and Poni (Z7), Aether Paradise, the rider drawn on its Pokémon and the
  rides' own travel modes, the Town Map with an island to a tab, the rest of each island listed in the rulings' "Left".

#### The engine for Alola (2026-11-07, the user's question: does Alola need an adapted engine?)
- **What plan 30 already gives.** Eight directions on the grid (FM1, FM2: Alola's file says `Eight`, as Kalos's does);
  continuous movement over the same grid behind the region's record (FM7 to FM9: `Overworld/FreeMovement.cs`,
  `Player.SteerFreely`, the stick, the save's offset, the bot and the fuzzer free), proven on test regions and switched
  on for no region (the user's gate, untouched here); the `freemove` harness mode's three looks and two cameras (Platinum's
  59° beside a 50° Kalos camera). Every Alola drawing is a grid drawing, so switching Alola's file to `Free` later
  redraws nothing: `FieldMovement.Step` stays the only wall.
- **The camera.** Sun and Moon's field camera is no camera the player turns: it follows from a fixed yaw at a lower,
  nearer angle than Platinum's, and a place or a scene changes its framing (closer in towns, wider on routes, a few
  scripted angles in scenes and interiors). So **Alola needs no orbiting camera**; it needs (a) a camera of the region's
  own, a row of `MapScene.ViewOf` like plan 30's decision 3 `FieldCamera.Kalos` (about 50°, a wider, nearer lens), which
  is plan 30 · FM6's and should be judged there with the grown cast, and (b) per-area framing, which the area files'
  `camera` field and the camera kit (`CameraRig`: zoom, pans, paths, bars) already give scenes. **A yaw that turns**
  (scripted or free) is the large part, and is a proposal only: the upright straightening in the shared vertex shader
  (`SetUpright`, `WorldRenderer.Straighten`) assumes a camera looking north; field sprites are baked at fixed facings
  seen from the south (a yaw would remap facings and bake more); `WorldRenderer.VisibleRects` and the chunks' streaming
  cull an axis-aligned trapezoid; the pixel ground is baked in whole texels on the grid's axes (a turned view would show
  the texel grid shimmering diagonally); houses are painted for a southern view (their backs are plain); and steering
  would need to be relative to the camera. Recommended: none of it for Alola; if the user wants turned angles in scenes,
  a session of its own after plan 30 · FM3 (live rigs make facings free) that generalises the straightening to any yaw
  and culls by the frustum.
- **The Ride Pager.** Built now as grants (small and safe). Proposed, a session each: (1) **riding**: a
  `TravelMode.Riding` with the ride's species, the player drawn on its field sprite as a surfer is on `Player.Carrier`
  (the style guide's "Characters" first), a pace of its own, called from a menu of the pager (the key item, a pager
  screen, `common.Ride`); (2) **the rides' own moves on the field**: Tauros charging breaks a cracked rock it runs into
  (`FieldMovement.Step` answering `CrackedRock` for a charging walker), Stoutland sniffs hidden items out (`Map.HiddenItems`
  near the player marked), Sharpedo's jet breaks rocks in the water, Mudsdale's gallop crosses a new rocky ground
  (`TileBehavior` at the enum's end, refused on foot), Machamp's shove is Strength; (3) Charizard's Fly is today's Fly.
- **Trials and totems.** Scripts and flags, as built here; the engine's part is Z6's: `BattleConditions.TotemAura` (stat
  stages on entry, a line, the aura drawn: a field of `CoreSetup` and the Vs. Recorder's file), a `wildbattle` word
  that asks for an SOS battle (plan 14 · B5's format, `MeetWildPokemon(… sos: true)`) and one that refuses the ball
  (a totem can't be caught): both small. Z-Moves are built (plan 06 · R21) and work from these scripts' items now.
- **Islands.** Four matrices of one region: the Town Map (`townmap.json`, one grid) and the habitats (one grid) know only
  Melemele; an island to a tab, as Fly's region tabs (plan 18 · W9), is a session of its own.

### Z6 · Melemele and Akala: trials, totems and Z-Moves
- The trial scripts of Melemele and Akala, `BattleConditions.TotemAura` (its aura a line of the style guide's "Stage" first), `callsForHelp` in the totems' areas (plan 14 · B5), the Z-Ring's scene as the island challenge begins (plan 06 · R21; the ring only to a bag without one) and each trial's crystal, the grand trials and their stamps on the card (plan 18 · W2's region row), the cap by stamps (plan 13 · V3's table for Alola).
- Tests: a totem enters with its stages and calls an ally; a trial's flag sets its stamp; a trial gives its crystal once and a Z-Move is refused without it. Shots: `wa10` to `wa20`, `ft22_totem_aura`, `28f_card_alola_stamps`.
- **Done when** the Totem Gumshoos calls for help and the Normalium Z is used in the harness's battle after it.
- **Built** (2026-11-07; rulings, "The rest of Akala: trials, totems and Olivia's grand trial"): **totems**
  (`BattleConditions.TotemAura`, `Battle/Sim/BattleCore.Totem.cs`, the event `TotemAuraRaised`, `wildbattle … totem
  <stats> [stages] [ally "<species>"]`, `IScriptHost.TotemBattle`): the aura's stat stages on entry with a line of ours,
  an SOS battle whose first call is always made and answered (the named ally or the totem's own line), no ball, no
  running, and the battle won once the totem falls; a field of the Vs. Recorder's file; its look (`MoveFx.Totem.cs`,
  six gold wisps, style guide "Stage", "A totem's aura"). Verdant Cavern's Gumshoos and Brooklet Hill's Wishiwashi now
  fight as totems, and the four trial sites' overlays say `callsForHelp`. The Z-Ring only to a bag without one.
  **Stamps**: `RegionFile.Challenge` (`"trials"`), the card's STAMPS and the four island stamps' looks; the cap by stamps
  was already Alola's `caps`. **The rest of Akala** drawn with MapDraw (Route 6, Royal Avenue, Route 8, the Lush Jungle,
  Route 7, Wela Volcano Park, Diglett's Tunnel as matrix 20, Route 9, Konikoni City, Memorial Hill, the Akala Outskirts,
  Hano Beach), eight rooms, three spawns (20 to 22), Kiawe's, Olivia's and Wicke's looks, 22 trainers of ours with
  Olivia's team (`alola_olivia_1`), and the story on `VAR_ALOLA_AKALA` 0 to 8 (Royal Avenue, the motel, Kiawe's trial
  and the Firium Z, Mallow's and the Grassium Z, Olivia, the Ruins of Life, the grand trial with Akala's stamp, the
  Rockium Z and Machamp, the Hano Grand Resort; `FLAG_ALOLA_AKALA_DONE`), objectives 618 to 625. Tests: `TotemTests`
  (the aura's stages, the first call and its named ally, the ball refused, the battle won with the ally standing, the
  record file, the script's word, a Z-Move refused without its crystal or ring) and `AlolaAkalaTrialsTests` (every new
  place and room walked to, the spawns, the stamps and the cap by them, each totem fought as one and its crystal given
  once, and the story from Royal Avenue to the resort headless). **Shots**: the harness's `akala` mode (not part of `all`;
  `wz` in place of the plan's `wa10` to `wa20`, which Z5 took): the places by day `wz01` to `wz12`, two after dark,
  the rooms `wz20` to `wz27`, the card's stamps `wz40`, and the totem Gumshoos through Verdant Cavern's own script
  (`wz29` to `wz35`: its aura, its first call answered by a Gumshoos, and Breakneck Blitz from a Litten holding the
  Normalium Z), which is the "done when". **Left**: the rulings' "Left"; the totem drawn at its kind's own size.

### Z7 · Ula'ula, Poni and the Aether Foundation
- Ula'ula and Poni with their trials, Aether Paradise, Team Skull's town, the Altar, the League on Mount Lanakila, `AlolaHallOfFame`; the region-bound evolutions in `EvolutionContext.Region` (Raichu, Exeggutor, Marowak) alive; the Ultra Beasts placed as plan 03 · D12 asks; `rulings.md`'s Alolan line amended.
- Tests: a Pikachu evolves into its Alolan form in Alola and its Kanto form in Sinnoh; every chapter headless. Shots: `wa30` to `wa44`.
- **Done when** an Alola game runs from Iki Town to the Hall of Fame and a Kanto Pikachu brought over becomes an Alolan Raichu.
- **Built so far** (2026-11-07; rulings, "Ula'ula, Poni, Aether Paradise and the League"; facts researched online as Z5's, never their pictures or words): the ferry from Heahea City (once the Akala stamp is held) to **Aether Paradise** (matrix 12) and its tour; **Ula'ula** (`Ulaula`, matrix 10: Malie City, Routes 10, 12, 13 and 16, Mount Hokulani, Tapu Village, the foot of Mount Lanakila, Po Town) with Sophocles' trial in Hokulani Observatory, Acerola's in the old Thrifty Megamart, Team Skull's manor and Nanu's grand trial in the Shady House; the rescue; **Poni** (`Poni`, matrix 11: Seafolk Village, Poni Wilds, Poni Breakers, Exeggutor Island) with Dulse's trial in Vast Poni Canyon, Hapu's grand trial and the Altar of the Sunne and Moone; **Mount Lanakila** and **the League** (Hala, Olivia, Acerola, Kahili, Kukui, `AlolaHallOfFame`); `VAR_ALOLA_STORY` 40 to 54, objectives 650 to 662, `FLAG_ALOLA_RIDE_MACHAMP` and `RidePager.MudsdaleFlag`; 31 rooms, about fifty trainers of ours, eleven looks; spawns 30 to 33; `AlolaUlaulaTests` (every place reached by `WorldWalk`, the League's doors one at a time, the story headless from the Akala stamp to the Hall of Fame, the Alolan evolutions). **Shots owed** (the GPU was not used): the `alola` mode gains `wa60` on: Malie City, Route 10, Mount Hokulani and its observatory, Tapu Village, Po Town, Aether Paradise, Seafolk Village, Poni Wilds, Poni Breakers, Exeggutor Island, the four caves and the League's rooms. **Left**: the Ultra Beasts (Z8), Ula'ula's and Poni's places on a Town Map and the Pokédex's area page, the rider drawn, the songs of the new places, and what the rulings' "Left" lists. The matrices 4 to 9, `VAR_ALOLA_STORY` 19 to 39 and the objective ids 618 to 649 are Z6's.

### Alola's loose ends (wave 91)
- **Built** (2026-11-07; rulings, "Alola's loose ends"): Z7's three trials fight their totems as Z6's (Togedemaru with a
  Charjabug, Mimikyu with a Haunter, Kommo-o with a Hakamo-o; Vast Poni Canyon `callsForHelp`); Tapu Fini's and
  Solgaleo's meetings stand behind a staged beat (bars, a pan, a zoom, a geyser or a burst: the suite fix's, kept), so `LegendaryScenesTests` holds
  them with no `StillBare` entry; **Alola's Town Map** (`world/alola/townmap.json`): the four islands laid on one grid of 30
  by 27 by the file's new `islands` (`RegionMap.Overworlds`, `CellOn`; the picture painted over the four maps, the
  habitats' grid the same through MapDraw's `island`), 209 blocks, Fly to the twelve Pokémon Centers and the player's
  house, Aether Paradise shown at Heahea City, the Pokédex's AREA page lighting every island (and `originalalola`'s
  words, the ALOLA tag and its diploma); **the Ride Pager on land** (the key item from Hala, `common.RidePager`, the
  script's `ride`, `TravelMode.Riding` at a run's pace with the rider drawn on the ride's field sprite, a ride ended
  indoors, Tauros's charge breaking a cracked rock it runs into through `common.TaurosCharge`). Tests: `AlolaTownMapTests`,
  `AlolaRideTests`, the three totems in `AlolaUlaulaTests`. Shots: the harness's `alolaends` mode (`wl00` to `wl17`).
  Chosen over Z5's proposal: one grid, not an island to a tab (the rulings say why). **Left**: Hapu's Mudsdale, Sharpedo
  and Stoutland's search, the rough ground, a ride's song, the Fossil Restoration Center, Moon's totems, Malie Garden,
  Routes 14, 15 and 17, the owed `wa30` on shots of Z5 and the `wu` and `wz` shots' review, and Z8.

### The rest of the islands (the wave after the loose ends)
- **Built** (2026-11-08; rulings, "The rest of the islands: Hapu, the guardians' ruins, the last routes and the shut
  doors"; facts researched online as Z5's): on Ula'ula, Malie Garden, Routes 14, 15 (the Aether House) and 17 (the
  police station), Ula'ula Meadow and Haina Desert with the Ruins of Abundance; on Melemele, Seaward Cave (matrix 40)
  from the meadow to Kala'e Bay, and the Ruins of Conflict; on Akala, the Fossil Restoration Center (Route 8). Every door
  Z5 and Z6 left shut but the Battle Royal Dome's: Hau'oli's city hall, police station and apparel shop, the two motels,
  Heahea's tourist bureau, hotel and laboratory, Konikoni's restaurant, Paniola's nursery and Kiawe's house, Royal
  Avenue's Megamart and boutique, Route 9's police station (19 rooms in all). Hapu's beats on Route 12 (Mudsdale) and
  before the Ruins of Abundance (`VAR_ALOLA_HAPU`); after the Hall of Fame Tapu Koko, Lele and Bulu battled in their
  ruins, the second totems (Raticate, Araquanid, Salazzle, Vikavolt) and Gladion's Type: Null; objectives 663 to 667;
  18 trainers of ours; `AlolaSpeciesTests` (plan 40 · GE1's check for Alola) and `AlolaRestTests`. Shots: the harness's
  `alolarest` mode (`wr01` on). **Left**: Z8 (the dome, Ultra Space, the Battle Tree), the rough ground and Sharpedo,
  Poni's plains, grove, coast, meadow and gauntlet with Resolution Cave, Blush Mountain, Route 11, the Elite Four's
  rematches, the new places' own songs, and what the species check owes.

### Z8 · After the League: Ultra Space and the Battle Royal (optional)
- Ultra Space's worlds as cave-set matrices, the Ultra Beast hunt, the Battle Tree's door, the Battle Royal from plan 14 · B13 in Royal Avenue if plan 14's decision 7 keeps B13; the link to Galar (`Transport.Plane`, its departure map a room of ours in Hau'oli City).
- Tests: the hunt's script; with B13, a Royal in the harness. Shots: `wa50` to `wa56`.
- **Done when** every Ultra Beast can be caught and, with B13, the Royal plays.
- **Built** (2026-11-08; rulings, "Ultra Space and the Battle Royal Dome"; facts from public descriptions, never the
  games' pictures or words): **the post-League story** on Ultra Sun and Ultra Moon's beats with people of ours, the
  Lightseekers Veyra and Oskin of Ultra Megalopolis (`VAR_ALOLA_ULTRA` 0 to 4, objectives 690 to 693): their visit at
  the player's house after the credits (ten Beast Balls, a Poipole), the Ultra Wormhole opened over the Altar's dais and
  read there to choose a world, the seven Ultra Beasts each met after a staged beat at 60 in a **world of Ultra Space
  drawn by hand** (`tools/MapDraw/alola`, matrices 60 to 67: the Ultra Deep Sea, Jungle, Desert, Plant, Crater, Forest
  and Ruin) and back until caught, **Ultra Megalopolis** and **Necrozma** atop Megalo Tower (a room of ours) at 65, the
  light given back, and Blacephalon and Stakataka drawn by it; **the Battle Royal Dome** open to the Champion: the Masked
  Royal's show with Hau and Gladion, then four ranks (Normal to Master) each opened by a first place, Battle Points for
  first; **the title defended** in the Champion's room against Hau, Gladion or Hapu, recorded again in the Hall of Fame
  without the credits. A song of ours, `alola/ultra_space`. Tests: `AlolaUltraSpaceTests` (every world walked from its
  wormhole to its beast, every Ultra Beast reachable, the hunt headless from the visit to Necrozma, a beast not caught
  back again, the dome's door, its show and its ranks, a Master Rank Royal fought to a placing by the core, the title
  defended against each of the three). Shots: the harness's `ultraspace` mode (`wa50` to `wa57`). **Left**: the Ultra
  Warp Ride and its other regions' legendaries, Lunala and the N-Solarizer and N-Lunarizer, the Battle Tree, the link
  to Galar (`Transport.Undecided`; plan 33's engine), Poni's plains and grove (the wave after Ultra Space's).

### Poni's last places, Blush Mountain and Route 11 (the wave after Ultra Space)
- **Built** (2026-11-08; rulings, "Poni's last places, Blush Mountain, Route 11 and the rides of the rough ground and the
  sea"; facts from public descriptions, never the games' pictures or words): on Poni (matrix 11), after the League, **Poni
  Grove** (its way in kept by a ranger until the Hall of Fame; Stakataka and Blacephalon moved here from Z8's Altar and
  Ultra Megalopolis), **Poni Plains**, **Poni Gauntlet** up to the **Battle Tree**'s shut doors, **Poni Meadow** (the
  Sensu Oricorio and their nectar) and **Poni Coast** (the Super Rod's fisherman, an islet behind a rock in the sea); **Resolution
  Cave** (matrix 70) with Zygarde at 60 at its bottom; on Ula'ula, **Route 11** (Route 10 to Route 12) and **Blush
  Mountain** north of Route 12. **Rough ground** (`TileBehavior.RoughGround`, 0xBE; `x` in a drawing) crossed only on
  Mudsdale's back (`Walker.Steed`), across Blush Mountain's foot, the Gauntlet and the coast; **Sharpedo** on the water
  (`RidePager.WaterRides`, Grimsley on Route 15, `Player.SetJet`, `Pace.Fastest`) ramming the rocks of the sea
  (`common.SeaRock`). The Elite Four's rematch teams on every climb after the Hall of Fame (`alola_<who>_rematch`); the
  Altar keeper's Cosmog after the League (Cosmoem by night is Lunala). Wild tables for the eight places (and Mount
  Lanakila's three rarest slots), the owed items and the three places of evolution: `AlolaSpeciesTests` owes Magearna and
  Marshadow alone, and its `OwedNeeds` nothing. Ula'ula Meadow's `"form": "Oricorio"` removed (the Baile Style is the
  species' own). Area files 500 to 507, 24 trainers of ours and four rematch teams. Tests: `AlolaPoniTests`. Shots: the harness's
  `alolaponi` mode (`wp01` to `wp19`), looked at. **Left**: the Battle Tree, the Zygarde Cube and cells, the power plant's
  inside, Sharpedo's currents, Stoutland's buried items, the Secluded Shore, Big Wave Beach, Hau'oli Cemetery, Island Scan,
  the mythicals and the new places' own songs.

### The Battle Tree, the power plant, Zygarde's cells and the rest of the islands (the wave after Poni's last places)
- **Built** (2026-11-09; rulings, "The Battle Tree, the power plant, Zygarde's cells and the rest of the islands"; facts from
  public descriptions, never the games' pictures or words): **the Battle Tree's inside** on plan 37 · FC2's frame
  (`Models/Facilities/BattleTree.cs`, `facility tree …`, a row of `FacilityPlaces`; `PoniGauntlet_BattleTree` and its hall),
  single and double streaks at 50 with two Tree Masters of ours (`tree_master_*`, Z-Crystals and a Z-Ring) at the 20th and,
  in the Super rooms, the 50th, and a prize counter (`frontier prize tree`); **the geothermal power plant** inside Blush
  Mountain (`BlushMountain_PowerPlant`); **Hau'oli Cemetery** east of Route 2 with its ghost girl's three night visits, **Big
  Wave Beach** west of Route 1's woods and **the Secluded Shore** below Route 11 (area files 540 to 542 on matrices 0 and 10;
  no new matrix); **the Zygarde Cube** from Dexio and Sina on Route 16 and Sun and Moon's **hundred cells and cores**
  (`NPC.ZygardeCellType`, `common.ZygardeCell`), put together at ten, fifty and a hundred (`givepokemon` now takes a form's
  name); **Stoutland's Search** and fifteen **buried items** (`Overworld/StoutlandSearch.cs`, `HiddenItem.Buried`); **the
  Island Scan** in Heahea's laboratory, once a day, Sun and Moon's 28 Pokémon by island and day at their places; four songs of
  ours (`alola/tree`, `cemetery`, `beach`, `power_plant`); eight trainers of ours and four Tree Master teams. Tests:
  `AlolaLastIslandsTests`. Shots: the harness's `alolalast` mode (`wt01` on). **Left**: the Battle Tree's Multi room, Mantine
  Surf, Sharpedo's currents, the Ultra Warp Ride, the cells by day and night, Magearna and Marshadow (plan 29 · LS11's
  proposals), the link to Galar.

### Sharpedo's currents, Mantine Surf and the rest of the odds and ends (the wave after the Battle Tree)
- **Built** (2026-11-09; rulings, "Sharpedo's currents, Mantine Surf, the day and night cells, the Cores' moves, the widow's
  Spooky Plate and the Battle Tree's Multi room"; facts from public descriptions, never the games' pictures or words): **strong
  currents** (the GBA's `CurrentWest` and kin, drawn in MapDraw as `<`, `>`, `A`, `V`) that carry a Lapras's rider on and that a
  **Sharpedo Jet crosses** (`RidePager.StemsCurrents`), in the gap of a reef off the Secluded Shore that holds an islet with a
  Rare Candy; **Mantine Surf**, the Ride Pager's second water ride (registered by Big Wave Beach's surfer, a run's pace, no wild
  Pokémon met from its back) and **the beach's course** of four gates of buoys ridden in order for a Big Pearl and, the third
  time, a Star Piece (the built-in `RAMMING` told Sharpedo's ramming from any ride); **twelve cells by day or by night only**
  (`ClockFlags.Daylight`, `Nightfall`, none before the Cube is had); **each Core's own Cube move** (`FormChanges.CoreMoves`);
  the **old woman and her Machamp** of Hau'oli Cemetery and **the Spooky Plate**; and **the Battle Tree's Multi room**
  (`BattleTree` gains the `multi` way: two entered, a partner of ours with two, two trainers with two each, no host or Super
  room, `StreakChallenge.Partner`, `facility tree partner`). Tests: `AlolaOddsAndEndsTests`. Shots owed (no GPU): the
  `alolalast` mode's `wt20` on. **Not built**: the Ultra Warp Ride (its legendaries of every earlier region would each need their
  species given a way and their own beat) and the link to Galar (the chain already holds `Transport.Plane` from Alola to Galar;
  Galar has no region file or maps until plan 33). **Left**: the Multi room's partner choice and scouting, Magearna and
  Marshadow (plan 29 · LS11), a Mantine that does tricks, the new places' own songs.
  (This entry stood among Alola's decisions until 2026-11-12, when it was moved here, in the order the sessions came.)

### Alola finished (Alola's last session)
- **Built** (2026-11-09; rulings, "Alola finished: the Ultra Warp Ride, the mythicals, the owed crystals, the tree's
  scouting, the island Pokédexes and the last shut doors"; this entry was written on 2026-11-12 from the rulings, since the
  session recorded itself there alone): **the Ultra Warp Ride** from the Altar's wormhole once Necrozma has been met, its four
  lights to four worlds of the wilds drawn by hand (matrices 71 to 74) and both versions' legendaries met there by colour at
  60, each with a beat of its own; **Magearna** (Hokulani Observatory), **Marshadow** (Hau'oli Cemetery, the Marshadium Z),
  **Zeraora** (the power plant) and **Meltan** (the old Thrifty Megamart, 400 Meltan Candy) after the Hall of Fame, on plan
  29 · LS11's proposals; **the items Alola owed** (the partners' crystals and three Mega Stones from Kukui, a crystal carver
  in Heahea's tourist bureau, the Solganium and Lunalium Z from the Altar's keeper, the Ultranecrozium Z and the N-Solarizer
  and N-Lunarizer from Veyra); **the Battle Tree's scouting** (a partner chosen from the trainers beaten); **the four island
  Pokédexes** with their diplomas; **Ultra Megalopolis's four houses**; **the plane to Galar** from Hau'oli's Pokémon Center
  once Alola's Hall of Fame is entered (plan 33 · GL1's attendant); and beside it the Battle Tree's and the power plant's
  outsides, the strong current drawn moving, Resolution Cave lit and six songs of ours. Tests: `AlolaFinishTests`;
  `AlolaSpeciesTests.Owed`, `OwedNeeds` and `ItemSourcesTests.Owed` hold nothing of Alola. **Not built, and why** (the
  rulings): a Mantine that does tricks (plan 42 · PS7), a friend in the Multi room over a link (plan 07), Poké Pelago,
  Pokémon Refresh and the Festival Plaza (left out by Alola's decisions; plans 35 and 41 hold their places).

### Melemele's last door and Z5's shots (2026-11-12)
- **Built** (rulings, "Hau'oli City's Trainers' School"): **the Trainers' School**, Z5's first part's last Melemele place
  left unbuilt: a building of Hau'oli City's street (`hauoli_city.txt`, its door warp 8 of the area) and a classroom of ours
  (`HauoliCity_TrainersSchool`) whose four pupils battle once each and whose teacher battles once all four are beaten and
  gives three Quick Balls (`FLAG_ALOLA_SCHOOL_*`; five trainers of ours at 7 to 10). **The `melemele` mode** for the shots
  Z5's second part owed (Z5 named them `wa30` to `wa63`, but `ultraspace` took `wa50` on, so they are `wm01` to `wm29`):
  the rest of Melemele and Akala to Brooklet Hill by day, Route 2 and the meadow after dark, and the part's ten rooms; every
  spot is found from an area, a person or a door and printed, never a typed tile. Tests: `AlolaTrainersSchoolTests`.
  **Z5 ticked**: its "done when" (Tauros ridden through Ten Carat Hill's rock with no Pokémon that knows Rock Smash) is
  held by `AlolaRideTests.TaurosRunIntoTheCrackedRockBreaksItWithNoQuestion`, and everything its "Left" named is built by
  the waves after it but what stays owed below. **Still owed**, none of it a reason to keep Z5 open: the user's look at
  Melemele and at every Alola shot (the GPU was shared by eight agents: of the `melemele` mode only a few shots were taken
  and looked at: `wm02`, `wm08`, `wm11`, `wm19` and `wm30`; the school reads well inside and stands as a plain house of
  the street outside, and `wm02` shows Hau'oli's sea as three rows of water before the island's forest fill, which a
  later look at the drawing should widen; the rest of `wm01` to `wm30` are owed); Z5's story shots (`was30` on: the marina's grunts, the festival, the
  totem Gumshoos, Hala's grand trial, the boat, Lapras across Brooklet Hill, the totem Wishiwashi), which the chapter's
  headless tests stand for and `wz29` to `wz35` and `wl10` to `wl17` partly show; the profile's line for Hau'oli (timed
  only on a quiet machine); Sandy Cave on Melemele (Sun and Moon's small beach cave, not drawn; drawn since, below); and a
  Mantine that does tricks (plan 42 · PS7). The Ride Pager was built as story flags (`Overworld/RidePager.cs`) rather than the plan's
  `StoryState.Grants` and `SaveData.FieldGrants`: the same rule with no save field, which the rulings record.

### Sandy Cave, the islands' sea and Z5's story shots (2026-11-12, the session after)
- **Built** (rulings, "Sandy Cave and Melemele's sea"): **Sandy Cave** (`tools/MapDraw/alola/sandy_cave.txt`, matrix 41,
  `SandyCave`), its mouth on a rock off Big Wave Beach's south-west end reached by sea, Zubat and Psyduck, TM24 behind a
  Strength boulder and a Pearl; **the sea** below Melemele's south coast and Kala'e Bay (`melemele_sea.txt`) and off
  Heahea City's pier and Hano's and Konikoni's beaches (`akala_sea.txt`, `akala_sea_south.txt`), where the island's woods
  had filled the coast's chunks a few rows off the shore (`wm02`; Heahea's pier ended in woods, `wm11`), inside chunks
  already drawn so no chunk was renumbered; the areas' rectangles reach over their new water. **Z5's story shots**, the
  `alolastory` mode (`Modes/AlolaStory.cs`, not part of `all`): `was30` to `was42` from the marina to the totem
  Wishiwashi, each scene started by its own trigger or person; the totem Gumshoos stays `akala`'s `wz29` on. Looking at
  them found four things, fixed: the Team Skull grunts named "Grunt" read "Team Skull Grunt Grunt wants to battle!" (ten
  of Alola's trainers given names of ours), and the festival, the grand trial, Hau in Paniola, Mallow, Gladion and Lillie
  spoke from five to eleven tiles off the picture (each scene now walks the player up to them first). The `melemele`
  mode has `wm31` to `wm34` (the cave's mouth, Hau'oli's beach, the cave inside and its boulder). Tests:
  `AlolaLastIslandsTests.SandyCave…`, `MelemelesSouthCoast…`.
- **Seen and left**: the six houses of Z5's second part (Route 2's berry house, Hau'oli's east house, Ilima's house, the
  malasada shop, Heahea's and Paniola's houses) are one plan furnished alike, a kitchen and a table each; Brooklet Hill's
  battles from its beaches are fought on the sand stage, the engine's rule for a beach's tile (`BattleArena.Sand`), so the
  splashing Wishiwashi and the totem are met on dunes; Sandy Cave's mouth stands in a flat shelf of rock rather than a
  cliff; the battles by Hau'oli's marina and in Iki Town are fought on the meadow stage (the paving's area names no
  `City` background); a surfer still meets the woods where the drawn chunks end (z 192 below Melemele, x 127 and 480 at
  its sides, z 288 and 352 on Akala), which only new chunk rows (every later chunk renumbered) or an engine rule for an
  island's undrawn edge would change. Each is a look for the user, not a fault of the rules.
- **The seen-and-left looks settled** (2026-11-12, after the flip; plan 30, "Alola free and grown", "Paid"): the six
  houses are furnished each its own way (the berry farmer's plants, shelves and a television, Ilima's wardrobe and
  clock, the malasada shop's two stoves, a Heahea family's pictures, the rancher's crates); Hau'oli City's overlay names
  the city stage, so its streets' and marina's battles are on the street; Brooklet Hill's beaches stay sand and Iki
  Town the meadow (rulings, "Alola free and grown", "Built to a grown body"). Alola's buildings are built to the grown
  numbers and the lei arch is larger. Still left: the surfer's woods at the drawn chunks' edges.
- **Flipped on 2026-11-12, later** (the user's decision; plan 30, "Alola free and grown"; rulings, "Alola free and
  grown"): `alola.json` says `"directions": "Free", "speed": "Analog"`, `"modes": [ "Ride" ]` and `"kit": "Grown"`;
  Alola's outdoors take a camera of their own, `FieldCamera.Alola` (46°, 22°, 500 units; style guide, "Alola's
  camera"); the 41 looks below have grown twins (`AlolaCastGrownTests`); a Tauros steered freely into the cracked rock
  hands the edge to the grid's step (`FreeMovement.Classify`), so its charge breaks it as on the grid; the player rides
  astride live in the grown kit. What was written before the flip follows, as it stood:
- **What flipping Alola to Free and grown would need** (looked at, not done; the user decides; plan 30, "The gate
  opened"): `Data/regions/alola.json`'s `movement` to `"directions": "Free", "speed": "Analog"` (keeping `"modes": [
  "Ride" ]`) and `"kit": "Grown"`, as Kalos's two words; `WorldMapBuilder.GrownCamera` would then give Alola Kalos's
  camera, where "The engine for Alola" asks a row of its own. **No Alola look has a grown twin** in `characters.json`'s
  `grown` block (held against Alola's overlays' people by a script on 2026-11-12; the rooms' people not counted): Hau,
  Kukui, Hala, Lillie, Ilima, Mallow, Lana, Kiawe, Acerola, Olivia, Nanu, Hapu, Gladion, Plumeria, Lusamine, Wicke,
  Dulse, the Skull grunt, Veyra and Oskin, and the generic looks Alola uses that Kalos didn't (both swimmers, both
  breeders, the middle-aged woman, the dragon tamer, the ruin maniac, the ranger); an `AlolaCastGrownTests` on `KalosCastGrownTests`' pattern
  would list them mechanically, and `RegionMovementTests`, `KalosGateTests` (its crossing into Alola) and
  `FieldScaleTests` assert Alola is the grid's today. **One rule breaks under free movement**: a Tauros charging the
  cracked rock before Ten Carat Hill sets `ranInto` only in the grid's `TryStep`, and free movement treats the rock as a
  solid edge (`FreeMovement.Classify`), so `ChargeThroughRock` never fires; the rough ground, the currents, the Mantine
  course's gates, Lapras and Machamp go through `FieldMovement.Step` and should hold. A grown rider (Alola's own mode)
  is still the chibi sprite, plan 30's owed visual.

### Galar and Paldea

Z9 to Z16 moved to [plan 33](33-galar.md) (GL1 to GL9) and [plan 34](34-paldea.md) (PD1 to PD12) on 2026-11-04; their numbers are not reused.

### Hisui

A second check, by both a fit and a value lens, judged these four sessions not worth their cost: Hisui is a second, different game (open areas, catching without a battle, battle styles, research ranks, Nobles) with no decompilation to import a layout or a number from, its styles go against `docs/mechanics/rulings.md`'s "No battle styles", and its branch is one `RegionTests` forbade; Z17 to Z20 stayed, optional, for decision 9. The user answered on 2026-11-07: build it (`decisions/USER-DECISIONS-2026-11-07.md`), and Z17 was built on 2026-11-09. On 2026-11-22 the user said it again for the rest ([ANSWERS-2026-11-22.md](decisions/ANSWERS-2026-11-22.md), "Optional builds, now wanted": "Hisui: build it"), so **Z18 to Z20 are no longer optional**: they are in the order of work (the overview's "The waves to come").

### Z17 · A side region: the branch and Jubilife Village (optional: a second check judged it low value)
- `RegionLink.Kind { Next, Side }`, `SideLinksFrom`, `Region.Side` (left out of the chain's order), the link test counting chain links alone and a new test for a side link's rules (reached after its root's Hall of Fame, returned from by the same way, the party resting as plan 18 · W4's crossing has it); `Data/regions/hisui.json` (Laventon, Rowlet, Cyndaquil and Oshawott, `Challenge = "none"`, the research rank, the `Arrival` in Jubilife Village); the Celestic ruins' scene in Sinnoh's post-game script (plan 02 · S15's, through `celestic_town_cave`, the warp of Celestic Town that plan 01 · M7 left locked), and the README's "Regions" paragraph given the branch (both the link's code and the README's paragraph are Z21's if the Lumiose era comes first); Jubilife Village as a town of its own (an `Architecture` row of the style guide's "Buildings" first) with the Galaxy Hall and the pastures as the boxes.
- Tests: `RegionTests` with the branch; the ruins' scene headless. Shots: `wh01` to `wh06`, `st41_hisui_crossing`.
- **Done when** a Sinnoh Champion reaches the village from Celestic Town and comes back.

#### Z17 as built (2026-11-09)
Built on the user's word of 2026-11-07 ("build it"); `docs/mechanics/rulings.md`, "Hisui's first steps", has every ruling, and the README's "Regions" the branch.
- **The branch**: `Region.Side`, `LinkKind { Next, Side }` on `RegionLink.Kind`, `RegionDatabase.SideLinksFrom` and `SideLinkInto`; `LinkFrom`, `RegionChain.LinkFrom` and a pack's joining (`With`) go by the chain's links alone, and a side region is refused by the harbours (`LinksFrom`), Fly (`Crossing.CanFly`) and the rematch ladder (`RematchLevels.Furthest`). Hisui stands after Paldea in `All`, Generation 8. The link has no attendant: `Transport.Undecided`, vessel `rift`, departure `CelesticTownCave`.
- **The ruins' scene**: `celestic_town_cave.Painting`'s label `Light` after `SinnohHallOfFame` (a question, sparkles, `common.HisuiNewGame` for an older Champion, `travel to` the beach or, once Hisui's story has reached the village, Galaxy Hall's door); the way back is `prelude_beach.Stone` at 48,76 (`travel to "CelesticTownCave" 9 3`, for a Champion alone: `CROSSED_IN`).
- **The region**: `Data/regions/hisui.json` (Laventon, Rowlet, Cyndaquil and Oshawott, `challenge` "none", no badges, the `hisui` dex, rivals Akari and Rei, one spawn at Galaxy Hall, `levels` [[2, 62], [75, 104]]); its research rank is Z19's. `Data/world/hisui/` (two areas, `jubilife_village` and `prelude_beach`, on `JubilifeVillage`, matrix 0, three chunks by three, drawn by `tools/MapDraw/hisui`), `Architecture.Hisuian` (its row of the style guide's "Buildings"), four rooms (`JubilifeVillage_GalaxyHall`, `_Quarters`, `_Wallflower`, `_GeneralStore`), three doors `locked` (the craftworks, the clothier, the photography studio), seven looks of ours (`laventon`, `kamado`, `cyllene`, `beni`, `akari`, `rei`, `galaxy_member`).
- **The chapter**: `VAR_HISUI_STORY` 0 to 7 (`prelude_beach.txt`, `jubilife_village.txt`, the three rooms' scripts), `common.HisuiNewGame`, objectives 900 to 906 and 999 (`hisuiTrial`). The pastures' keeper is the boxes (`pc`).
- **Tests**: `HisuiTests` (nine), `HisuiSpeciesTests` (three: `Given` is the professor's three and their evolutions, the rest of the 242 and every item and place the evolutions ask owed to Z18 to Z20), `RegionTests` changed for the branch, `HarbourTests` passing side regions by, `RoomPlanTests` taking Hisui's rooms as drawn to their own scale, `RematchParityTests` owing Hisui's to Z19 and Z20.
- **Shots owed** (no harness run this session: the GPU agents were at their limit): `wh01` Prelude Beach with the stone and the professor, `wh02` the three run off along the sand, `wh03` Jubilife Village from the south gate, `wh04` Floaro Main Street and Galaxy Hall, `wh05` Canala Avenue and the pastures, `wh06` the village after dark; the four rooms; `st41_hisui_crossing` (the painting's light, the dark and the beach). The maps were looked at with `ContentCheck --plan`.
- **Left for later sessions**: Hisui's own songs (Sinnoh's Jubilife City and Sandgem Town stand in), the craftworks', clothier's and studio's rooms, the Arc Phone and the uniform (Z18's trial), and the user's look at the village.

### Z18 · The open areas and catching from the field (a second check judged it low value; wanted by the user since 2026-11-22)
- The Obsidian Fieldlands and the Crimson Mirelands as matrices with `WildVisible`, the base camps as warps, their alphas as rows of the areas' tables (plan 10 · F10's `WildEncounterEntry.Alpha`); `Overworld/FieldCatch.cs` (the throw, the shakes, the throw from behind, a Pokémon that flees or fights), the Hisuian balls' reach and arc in the field on the rows plan 06 · R28 gives them in `BallTenths` (the Feather family's long reach, the Heavy family's short throw), the Strange Ball on a Pokémon brought in; the throw's arc and the ball's flashes drawn by `FieldLife` and `BattleBall` with the style guide's "Life" line first.
- Tests: a throw's odds equal a battle's at turn 0 for the same ball; a throw from behind's bonus; a Pokémon that fails its catch turns to a battle through `MeetWildPokemon`; a Gigaton Ball at a distance. Shots: `wh10` to `wh16`, `l82_field_catch`, `l83_field_catch_flees`.
- **Done when** a Bidoof is caught from the field in the harness and the catch registers as a battle's would.

#### Z18 as built, first part (2026-11-28)
Built on the user's "Hisui: build it" of 2026-11-22; `docs/mechanics/rulings.md`, "Catching from the field", has every ruling.
- **The frame: the grid.** A region is grid or open whole (`RegionFile.FieldKind`), Z17 drew Hisui on the grid and plan 32's decision 8 left Hisui here; an open Fieldlands would have wanted `Data/world3d/hisui`, a bake and navmesh, the orbit camera beside a grid village and a grid-to-open crossing no region has. On the grid, plan 10 · F5's `FieldPokemon`, F10's alphas and EX6's `wildVisible` were there, and Z22's Wild Zones are grid areas too. The throw's rules (`Overworld/FieldCatch.cs`) take a distance and a facing, nothing of tiles.
- **The Obsidian Fieldlands** (`tools/MapDraw/hisui/obsidian_fieldlands.txt`, matrix 1, map `ObsidianFieldlands`, 3 chunks by 3, chunks 9 to 17): meadows of tall grass, the river and its bridge, the pond, the north-east rocks; the **Fieldlands Camp** an area of its own (`obsidian_base_camp`) fenced in the south. The base camp is reached as a warp of the people's: the front gate's guards (`jubilife_village.FrontGate`) and the camp's warden (`obsidian_base_camp.Warden`) `warp` between the two, as Legends: Arceus departs by talking to the gate. Twelve land slots and five water slots of Sinnoh's species at 3 to 7, two alphas (Ponyta, Geodude, 14 to 16) from the start (`alphas.fromStart`, `MapArea.AlphasFromStart`). Overlays' new `wildVisible` and `fieldCatch` (`MapArea.WildVisible` is written by an overlay here, not by Z22).
- **Catching from the field**: `FieldCatch.Throw` (the battle's `CatchCalculator.Throw` at turn 0, with `unaware` doubling the species' rate from behind, a parameter no battle passes), `ReachOf` (5, the Feather family 7/8/10, the Heavy family 3), `Escape` (fights under 35, runs under 70, else stays; an alpha fights), `FieldThrowShow` (the arc, the flash, the wobbles, the click or burst, a short ball's bounce, the cues). `GameEngine.FieldCatch.cs`: the Let's Go key on the grid where `fieldCatch` holds, the first wild in sight straight ahead within 10 tiles, the ball in hand (`BallInHand`), the field held while the throw plays (`KeepTheThrow`), `KeepTheFieldCatch` registering as a battle's catch (Pokédex, research, ball, met, mark, team or boxes, id, counters including the new `fieldCaught`, the board, the outbreak, the streak, an autosave; no EXP and no materials), a fight through `MeetSeen`. `FieldLife.ThrowQuads` and atlas blocks 36 and 38 draw it (style guide, "Life", "A ball thrown from the field"). `{key:letsgo}` is a prompt placeholder and a script line's too (`DialogueManager.Prepare` fills them).
- **The entry trial**: `VAR_HISUI_STORY` 8 (set at the camp, ten Poké Balls, three to catch: `FIELD_CAUGHT`, a built-in of the scripts, against `VAR_HISUI_TRIAL_TO`) and 9 (passed: `FLAG_HISUI_SURVEY_CORPS`, five Feather Balls and three Heavy Balls); objectives 907 `hisuiTrial`, 908 `hisuiCatch`, 999 `hisuiExplore`. No story or save version moved: a game saved by Z17 with the trial waiting had stored objective 999, which is now the Survey Corps' own, and the village's and the quarters' arrival scripts put `hisuiTrial` back at story 7.
- **Tests**: `FieldCatchTests` (a throw's odds equal a battle's at turn 0 for five balls over 200 seeds each; from behind; a Gigaton Ball at a distance falls short and draws nothing; the escapes; the show as a function of time; a Bidoof caught from the field in the Fieldlands registering as a battle's catch); `HisuiTests` (the new areas, the walk, the chapter on through the trial); `HisuiSpeciesTests.Given` gains the Fieldlands' 29. `FieldCatchTests` also has an alpha that breaks free met in the field's own wild battle. **Shots**: the harness's `hisuifield` mode (`Modes/HisuiField.cs`, not part of `all`): `wh09` the gate's guard, through the gate into the camp's scene `wh10`, `wh11` to `wh18`, `l82_field_catch`, `l83_field_catch_flees` and back through the warden `wh19`, all looked at (the ball rests on tall grass's blades so the grass doesn't hide it). BattleCore untouched; `CatchCalculator.Throw` gained a default-off `unaware`. **Owed**: the frame cost of the Fieldlands' Pokémon in sight (plan 23's risk line), not timed by this session; the user's look at the Fieldlands; in the harness's game begun in Hisui the rival speaks as Barry (a new game by the harness's `StartNewGame()` keeps Sinnoh's rival name; Z17's scenes show the same).
- **Left for Z18's second part** (built: "Z18 as built, second part", below): the Crimson Mirelands (a matrix of its own beside the Fieldlands, its camp, its tables); the Fieldlands' second camp and the way between camps (Legends: Arceus's fast travel); a Pokémon thrown at a wild one to battle it; the Strange Ball on a Pokémon brought in (R28b's ruling stands: it catches as a Poké Ball); the throw's aiming at a Pokémon off the straight line; Hisui's own songs (Route 201 stands in); the Fieldlands' area page on the Town Map (Hisui has no `townmap.json` yet).

#### Z18 as built, second part (2026-11-28)
`docs/mechanics/rulings.md`, "Catching from the field", "The second part", has every ruling.
- **The camps dressed**: two props of ours at `PropType`'s end, `CampTent` (two tiles by two) and `Campfire` (one tile, four frames, glowing after dark), both blocking (`Prop.IsSolid`), drawn by `Graphics/Landmarks.Hisui.cs` (style guide, "Props"); each camp's overlay lays four tents, the fire beside the keeper and crates by the south fence.
- **The Crimson Mirelands** (`tools/MapDraw/hisui/crimson_mirelands.txt`, matrix 2, map `CrimsonMirelands`, chunks 18 to 26; areas `crimson_mirelands` and `crimson_base_camp`, the Mirelands Camp, laid as the Fieldlands Camp is so the scripts share its tiles): mud flats (a new drawing character, `q`: marsh cover and `TileBehavior.Mud`), long grass, a lake in the north-east, paths north and across; twelve land and five water slots of the Hisui Pokédex's species at 10 to 16 and two alphas from the start (Hippopotas, Stunky). Listed in `RegionDatabase`'s Hisui maps, `world.json`, `PokemonTests.CheckArrivals`' scripts-only maps.
- **Opening and travel**: the professor's first word after the trial (`FLAG_HISUI_MIRELANDS_OPEN`; objectives 909 `hisuiMirelandsWord`, 910 `hisuiMirelands`), the gate's guards' `choose`, the Mirelands Camp's first arrival (`crimson_base_camp.txt`, `FLAG_HISUI_CAMP_CRIMSON`, its scout) and each warden's `choose` of the village and every other camp reached ("a second camp" read as the Mirelands' own; a later camp is a row). New lines were appended to the scripts' ends so earlier translations keep their numbers.
- **The hand, the thrown Pokémon and the aim**: the shoulders turn the hand through the throwable balls and then the team's first Pokémon (`GameEngine.FieldCatch.cs`: `HandChoices`, `TurnTheHand`, `HoldsPokemon`; the panel `ModernUi.FieldHand`, style guide "Field menus and notices", "In hand"; prompts `{key:pageleft}`, `{key:pageright}`); the Pokémon in hand is sent at a wild one within `FieldCatch.SendReach` (5) and the two battle through `MeetSeen`, BattleCore untouched; `FieldCatch.Aim` and `LineIsClear` pick the target straight ahead first, else the nearest within the cone, and the ball flies on the true line.
- **The Strange Ball**: `Models/StrangeBall.cs`, a look through `BattleBall.NameFor` alone (a Pokémon whose `Region` is Hisui, seen outside Hisui; `StrangeBall.Here` set by the engine each frame), its look a row of `BattleBall.LookOf`; `Pokemon.Ball` never changes.
- **Hisui's songs**: `Data/music/hisui/` (`jubilife_village`, also the beach's, `obsidian_fieldlands`, `crimson_mirelands`, `base_camp`), the DS sound, rendered with `MusicRender` (no clashes, inside the music window, day and night). The user's ear is owed.
- **Hisui's Town Map**: `Data/world/hisui/townmap.json`, six by six, the Fieldlands at 0,0, the village (the region's own overworld) at 0,3, the Mirelands at 3,1; `RegionMap` lets a file's `islands` lay its `map` elsewhere than 0,0, and MapDraw's `layout.json` takes an `island` for the overworld so the habitats share the grid. No Fly places.
- **Tests**: `FieldCatchTests` (the aim, an off-line throw landing on the line, the hand turned and the lead sent to battle and too far, the Strange Ball), `HisuiTests` (the Mirelands' areas and the chapter on to the Mirelands Camp and the wardens both ways), `HisuiTownMapTests` (the grid, the blocks, the picture and the area page), `HisuiSpeciesTests.Given` gains the Mirelands' 21. **Shots**: `hisuifield` goes on with `whm00` to `whm12` (the professor's word, the gate's question, the scout, the two camps dressed, the marsh, the hand, an off-line throw, the lead sent, the map).
- **Left**: the Fieldlands' own second camp (Legends: Arceus's Heights Camp) as a row of the wardens' choice; a first move for a battle begun from behind (Legends: Arceus's; it would want `BattleCore`); the hand as a wheel with the other items; the user's ear on the songs and look at the Mirelands.

### Z19 · Styles, research and the Nobles (a second check judged it low value; wanted by the user since 2026-11-22)
- `BattleChoice.Style` with its rule in `BattleCore` and its refusals in `WhyNot`, mastery kept on the Pokémon's move (a new `Move.Mastered`, saved), the move menu's third row (the style guide's "Battle panels" first); rulings.md's Stantler row amended for Hisui, where the agile style is played; the research rank from plan 15 · E1's levels gating the story's flags; `Overworld/NobleFight.cs` and Kleavor's fight in the Fieldlands, its charges drawn after the style guide's "Life" gains them.
- Tests: a Strong move's power and order, an Agile's, each a PP more, refused in Sinnoh and before mastery, a replay with styles; the rank's thresholds; the Noble's charges as a function of time and a stun opening the battle. Shots: `23f_battle_styles`, `wh20_noble_charge`, `wh21_noble_stunned`.
- **Done when** Kleavor is calmed in the harness and the style's numbers hold in `BattleUniqueTests`.

#### Z19 as built (2026-11-28)

- **Wave 121's shots pass (2026-11-29)**: the Grandtree Arena has its great tree (`PropType.GrandTree`, in a notch of the forest's edge north of Kleavor) and two roped posts at its mouth (`ArenaPost`), both laid by the Fieldlands' overlay since they stand outside the arena's own tiles; and a calmed Noble that would hide the player through the closing words walks aside (`NobleFight.StepsAside`), which normal play could reach, since a Noble charges toward and past the player. Z20's arenas were not touched.
Built on the user's "Hisui: build it" of 2026-11-22; `docs/mechanics/rulings.md`, "Battle styles, the research rank and the Nobles", has every ruling. Done: Kleavor is calmed in the harness and the styles' numbers hold in `BattleUniqueTests`.
- **Battle styles** (`Battle/Sim/BattleCore.Styles.cs`): `BattleChoice.Style` (`MoveStyle { None, Strong, Agile }`), refused by `WhyNotStyle` beside the mask's check in `WhyNot`: a battle whose conditions don't offer them (`BattleConditions.Styles`, set by `GameEngine.BattleConditionsHere` where `Here` is Hisui), rules without `Ruleset.BattleStyles` (the modern rules have it), a move not mastered, Struggle, a held move, a later mechanic beside it, a Dynamaxed Pokémon, too few PP. Strong: 13 tenths of the power through `MoveUse.Boost` (both damage formulas read it, the oracle untouched) and `Act.Lags`; agile: 7 tenths and `Act.MovesFirst`, set after the items' and abilities' say (`StyleInTheOrder`), no roll more; each a PP more, paid in `ExecuteMove` where the Z-Move's change is (`UseInStyle`), its line with a `StyleUsed` event. Kept by `BattleRecord.Styles` (a replay under the other is refused), the Vs. Recorder's file (`RecordedConditions.Styles`, `RecordedChoice.Style`, both written only when set). The trainer AI chooses none. Golden battles unchanged.
- **Mastery** (`Models/Mastery.cs`): a level-up move ten levels past its level; `Move.Mastered`, saved (`SavedMoveData.Mastered`, written only when set) and copied by `Clone` and `CopyStateFrom`; asked of the team as each battle in Hisui begins (`MakeTheBattle`). Transform's and Mimic's putting back drop it for the battle's moves and the next battle in Hisui gives it back.
- **On screen**: `BattleEngine.Styles.cs` and `UI/ModernUi.Styles.cs`: in a battle that offers the styles the item button is the STYLE button (no later mechanic is offered there), none to STRONG to AGILE; the cards of moves that can't be styled are greyed while one is armed (`CardName`), a mastered move's card has a gold diamond (style guide, "Battle panels", "The STYLE button").
- **The research rank** (`Models/HisuiRank.cs`): the Hisui Pokédex's research points against ten thresholds (12 for rank 2), saved nowhere; scripts read `HISUI_RANK` (both hosts; `ScriptWalk.Givens` gives it).
- **The Noble Kleavor**: the Grandtree Arena (`obsidian_grandtree`, an area of the Fieldlands' matrix drawn in its north-west, no wild Pokémon in sight; no new map), Kleavor and its warden (Warden Ilka, look `warden`, ours) in its overlay. The professor's word at the Fieldlands Camp once the Mirelands are open and the rank is 2 (`FLAG_HISUI_KLEAVOR_WORD`, objectives 911 `hisuiKleavorWord`, 912 `hisuiKleavor`; new lines appended at the Laventon script's end), the warden's `noble "Kleavor"` (`Op.Noble`, both hosts, `StopsAHurry`), `Overworld/NobleFight.cs` (GPU-free: watching, a wind-up with its line, a charge, recovery, strikes, balms, a stun, `AfterBattle`, an `Autopilot` and `Dodge` the tests and the harness share, its draws on its own seeded generator), `Core/GameEngine.Noble.cs` (the Let's Go key throws or sends the lead at a stunned Noble, a staged wild battle at level 18 that can't be run from, its end running the place's `Calmed` or `DrivenBack`; no autosave or SAVE AND QUIT while a fight is on, and the warden begins nothing new mid-fight; the stun's battle at level 18 mapped by `LevelHere`; put down three tiles outside its clearing, on another map or a battle lost), `FieldLife.Noble.cs` (its rings, line, dust, stars and the balm) and `ModernUi.NobleGauge` (style guide, "Life", "A Noble's frenzy", and "Field menus and notices"). Calmed gives the Black Augurite and hides it by `FLAG_HISUI_KLEAVOR_CALMED`.
- **Tests**: `BattleUniqueTests` (the styles' power, order, PP, refusals, a replay and mastery: `BattleUniqueTests.Styles.cs`), `NobleFightTests` (the charges as a function of time, three strikes, balms to a stun and the stun opening the battle, a miss, the autopilot calming it the same way from the same seed, the rank), `HisuiTests` (the chapter on to the word, the warden and the end scripts), `ScriptTests.EveryCommand`, Golden's `scripts.txt` (the arena's two new blocks). **Shots**: the harness's `hisuinoble` mode (`Modes/HisuiNoble.cs`, not part of `all`): `wh19k` the word, `wh19m` the arena, `wh20_noble_charge` (the line laid), `wh20b` charging, `wh20c` a balm in flight, `wh21_noble_stunned`, `23e` the stun's battle, `23f_battle_styles` (STRONG armed), `23g` AGILE, `23h` a strong move's line, `wh22` calmed, `wh22b` the clearing afterwards.
- **Left**: the trainer AI's styles; a pointer hit-test for the STYLE button (the mouse can't arm it); Legends: Arceus's way of a style moving the user's later turns; Seeds of Mastery; the rank's promotions, Merit Points and research money at Galaxy Hall; a grand tree of our own in the arena (a prop); the other Nobles (Z20); the user's look at the arena and the fight.
- **Shots looked at (2026-11-29, wave 120's shots pass)**: `hisuinoble` run whole, with `wh23_town_map_grandtree` added (Hisui's Town Map on the Grandtree Arena's block). Fixed: the stunned Noble's stars wheeled at its chest (their 2.8 tiles weren't stretched as an upright sprite is), and the Town Map cut the cursor's outer corners at the picture's edge. Seen and left: the arena has no great tree of its own (above); `whm12` itself was not run. Also: `wh19m` shows the warden and the clearing's grass, with nothing that reads as an arena and no Kleavor in the frame; in `wh22` the calmed Kleavor, a tile south of where the harness puts the player, covers them through the warden's lines (the harness moves the player by hand, so whether play can end so was not checked).

### Z20 · Hisui's forms and the story's end (a second check judged it low value; wanted by the user since 2026-11-22)
- The four Hisuian forms not yet sculpted (Sliggoo, Goodra, Avalugg, Decidueye; Samurott, Lilligant, Zorua, Zoroark and Braviary came with plan 03's Unova batches, and plan 03's Kalos and Alola batches bring these four if they come first) in `PokemonModels.Regional.cs` with the seven evolutions `species.json` keeps to Hisui alive; the Cobalt Coastlands, the Coronet Highlands and the Alabaster Icelands with their Nobles; the Temple of Sinnoh and the end; Arceus optional.
- Tests: every form hand-built and distinct (`PokemonModelTests`); a Quilava becomes a Hisuian Typhlosion in Hisui and Johto's elsewhere; every chapter headless. Shots: `dex` of the four, `wh30` to `wh44`.
- **Done when** a Hisui game runs from the village to the temple and every Hisuian form stands in its own sculpt.

#### Z20 as built, first part (2026-11-29)
`docs/mechanics/rulings.md`, "Battle styles, the research rank and the Nobles", "Z20's Nobles and the Cobalt Coastlands", has every ruling.
- **The forms were already there**: Sliggoo, Goodra, Avalugg and Decidueye's Hisuian forms came with plan 03's Kalos and Alola batches (`PokemonModels.Regional.cs`), so every Hisuian form stands in its own sculpt; the seven evolutions `species.json` keeps to Hisui already followed `EvolutionContext.Region` (`RegionOfMap`, so a new Hisui map must be in `RegionDatabase`'s Hisui maps). `EvolutionTests.TestTheSevenEvolutionsKeptToHisuiHappenThereAndTheirOwnWayElsewhere` holds them (a Quilava becomes a Hisuian Typhlosion in Hisui and Johto's elsewhere; a Sun Stone's Petilil) and that every Hisuian form is in `PokemonModels.Forms`.
- **A Noble of a form, at its own level**: `NobleFight.Levels` (Kleavor 18, Lilligant 30, Arcanine 36, Electrode 46, Avalugg 56, ours) and `GameEngine.NobleFoe`, which makes a form's Noble with `Pokemon.InForm`; `noble "Lilligant-Hisui"` names the form the body stands as. No new command, event, prop or behaviour.
- **The Noble Lilligant**: the Brava Arena (`crimson_brava`, a flower-ringed clearing drawn into the Mirelands' north-west), Warden Mareth (look `warden`); the professor's word once Kleavor is calmed and the rank is 3 (`FLAG_HISUI_LILLIGANT_WORD`), calmed for a Sun Stone (`FLAG_HISUI_LILLIGANT_CALMED`).
- **The Cobalt Coastlands** (`tools/MapDraw/hisui/cobalt_coastlands.txt`, matrix 3, map `CobaltCoastlands`, chunks 27 to 35): meadows and tall grass in the west, a tide pool, the beach and the sea down the east side, the Coastlands Camp (`cobalt_base_camp`, laid as the other camps so the scripts share its tiles) and Firespit Island (`cobalt_firespit`) off the north-east shore by a bridge. Twelve land and five water slots at 22 to 27 (Growlithe and Qwilfish in their Hisuian forms), two alphas from the start (Machoke, Gastrodon). The professor's word once Lilligant is calmed and the rank is 4 (`FLAG_HISUI_COASTLANDS_OPEN`), the gate's and every warden's `choose` gain a row (appended labels, so translations keep their numbers), the camp's first arrival (`FLAG_HISUI_CAMP_COBALT`) tells of Arcanine, and Warden Tamsin's Arcanine is calmed for a Fire Stone (`FLAG_HISUI_ARCANINE_CALMED`). Objectives 913 to 917. Hisui's Town Map grows to nine columns (the Coastlands at 6,1).
- **The Peat Block** (Ursaluna): the Mirelands Camp's scout gives one (`FLAG_HISUI_GOT_PEAT_BLOCK`); `ItemSourcesTests` owes Hisui nothing.
- **Tests**: `HisuiTests` (the chapter on through Lilligant, the Coastlands and Arcanine; a Noble of a form at its own level), `HisuiTownMapTests` (the Coastlands on the grid), `HisuiSpeciesTests.Given` gains the Coastlands' and Ursaluna, `EvolutionTests`. **Shots**: the harness's `hisuicoast` mode (`Modes/HisuiCoast.cs`, not part of `all`): `wh30` to `wh44`.
- **Left for Z20's second part**: the Coronet Highlands with the Noble Electrode and the Alabaster Icelands with the Noble Avalugg (their levels are in `NobleFight.Levels` already), the Temple of Sinnoh and the end, Arceus (optional); the Coastlands' own song (the Fieldlands' stands in); Basculegion, Sneasler, Overqwil and Enamorus still owed (`docs/mechanics/species-owed.md`).

### Lumiose (Legends: Z-A)

Off the chain, after Kalos's Hall of Fame (decision 10): Z21 to Z24 need Z1 to Z4 and plan 18 · W1 to W5, and can run any time after Z4, before Alola or after Paldea.

### Z21 · A side era: Lumiose City and Hotel Z
- The side link from Kalos, opened by `KalosHallOfFame`: Z17's `RegionLink.Kind { Next, Side }`, `SideLinksFrom`, `Region.Side`, the link test counting chain links alone and the README's "Regions" given the branch, written here if Z17 hasn't come first (decision 9); its departure a room of ours in Z2's Lumiose, its scene plan 18 · W5's `common.Crossing` with our own lines. `Data/regions/lumiose.json` (Chikorita, Tepig and Totodile, `Challenge = "royale"`, the `lumiose-city` dex, the `Arrival` in Hotel Z, the `Heroes` the era's two, of whom the one the player isn't is the player's partner, as plan 18 · decision 7 draws a region's heroes). `Data/world/lumiose/` from Z2's world files, changed by hand with plan 16 · T9's editor where Z-A changes the city (decision 11): the districts, the hotel, the fenced ground the Wild Zones will take; an `Architecture` of its own for the rebuilt streets, its row of the style guide's "Buildings" first; the era's music roles in `Data/music/lumiose/`.
- Tests: `RegionTests` with the side link off Kalos (and Sinnoh's, if Z17 is built): reached only after `KalosHallOfFame`, left and returned to the same way, the party resting as plan 18 · W4's crossing has it; every map of the era in the era's region and none of Z2's; `WorldWalk` from the hotel through every district and round the ring. Shots: `wz01` to `wz08`; `profile`'s line on the busiest street.
- **Done when** a Kalos Champion reaches Hotel Z, walks the city round in both directions and comes back to Kalos, and the user judges the city recognisable as Z-A's.

### Z22 · The Wild Zones and the Rogue Mega Evolutions
- The twenty Wild Zones as areas with `MapArea.WildVisible` (written here, since Galar's Wild Area moved to plan 33's open world), fenced by props of ours in `Landmarks` (a row of the style guide's "Props" first) and opened one by one by the story's flags, their tables from the dump where it can be read and ours otherwise, their alphas on plan 10 · F10's `WildEncounterEntry.Alpha`; a Pokémon of a zone caught from the field with Z18's `FieldCatch` where it exists, and met in battle through `MeetWildPokemon` otherwise (decision 9). `BattleKind.Rogue` in `BattleSetup.cs`, its rules in `BattleCore.Special.cs` beside the other kinds (the foe Mega Evolved on entry, Z6's `TotemAura`, written here if Alola hasn't come first, a ball and running refused in `WhyNot`), the style guide's "Stage" gaining the rogue's aura first; a new word on `wildbattle`, `wildbattle "Absol" 60 rogue` (the parser's and the runner's cases, both hosts, `ScriptTests.EveryCommand`, `docs/scripts.md`), and the stone given by the script once the battle is won; a field phase on Z19's `NobleFight` before the battle where that exists.
- Tests: a Wild Zone shows its Pokémon with `OptionRow.WildPokemon` off; a rogue enters Mega Evolved with its stages, refuses a ball and running, and replays from its record; its stone is given once. Shots: `wz10` to `wz16`, `wz20_rogue_mega_entry`, `wz21_rogue_mega_won`; `profile` in the busiest zone.
- **Done when** a Rogue Mega Absol is beaten in the harness with the Absolite in the bag afterwards, and the busiest Wild Zone holds 8 ms on High.

### Z23 · The Z-A Royale: zones by night, points and ranks
- `Models/Royale.cs` (GPU-free; its rank, points and ticket in story variables, so saved with the story, and the night's beaten saved beside them as plan 01 · M7 saves the Safari Game in `SaveData.Safari`): points per win by the challenger's tier, the night's bonus card (a new `RoyaleCard`: a win with one type, a win with no hit taken, a win within three turns) scored from the battle's log (`Royale.Score(log, card)`), the ticket at each rank's threshold, the night's beaten; `GameEngine` keeping `FLAG_ROYALE_NIGHT` equal to `GameClock.IsNight` in the era, beside `KeepFieldMovesInForce`, and `RefreshPresence` showing the zones' challengers by it; the night's draw from `Data/world/lumiose/royale.json` (teams of our choosing from the era's dex, in `TrainerRecord`'s shape) given with `TrainerDatabase.Fill`, the challengers' ids (`royale_` and a number) handed to the `Royale` at `EndBattle` instead of `story.Defeat`; the zone's panel over the field (rank, points, the card), a count like `ModernUi.SafariCount`, the style guide's "Field menus and notices" gaining it first beside "The Safari Game"; the promotion matches as scripts of the era's files, each rank's named challenger a person of ours, the prize per rank given with `give`; `docs/mechanics/rulings.md` gains the Royale's numbers.
- Tests (`RoyaleTests`): each rank's threshold; a card scored from a `CoreScenario` battle's log; the night's draw the same for one day and different the next; a challenger beaten tonight back tomorrow and never in `StoryState.DefeatedTrainers`; nobody in a zone by day; a save round-trips the rank and the points. Shots: `wz30_royale_zone_night`, `wz31_royale_challenge`, `wz32_royale_panel`, `wz33_royale_promotion`.
- **Done when** the player climbs from rank Z to Y on a fixed night in the harness, and a second run meets the same challengers.

### Z24 · The era's story, rank A and the Mega Dimension (optional)
- The story's chapters as scripts of the era's files (the side missions among them, our own lines on the original's beats), the rest of the Rogue Megas, the climb to rank A and the end, which sets `LumioseHallOfFame`, and the way back to Kalos; the Mega Dimension (optional, decision 8) as matrices of their own, with the `hyperspace` dex and its Megas on plan 06 · R20's rules.
- Tests: every chapter headless; rank A and the end set the flag. Shots: `wz40` to `wz52`.
- **Done when** a game of the era runs from Hotel Z to rank A and its end, and the player returns to Kalos.

## Risks

- **The readers may not be possible.** No decompilation documents the 3DS or Switch containers as Platinum's does; a session that can't read a dump within its first day falls back to hand-authored layouts in the region's shape (decision 1's (b)) and says so in the plan.
- **A grid reading of a 3D city may not be the place.** Lumiose's ring, Hau'oli's beach: the user judges each region's first town before the rest, as plan 01 · M4 did, and a region whose first town fails stops there.
- **Generated species.** Kalos from Inkay on, Alola, Galar and Paldea (and much of the Lumiose era's dex) are played with generated models until plan 03's batches reach them; a region's plan may ask for its batch first (plan 03 · decision 3's order), and this is the real cost of the later regions.
- **Field Pokémon and weather on screen** are new per-pixel and per-model costs: Z18 and Z22 measure before they are called done and drop the crowd, the far Pokémon or the second mist layer if the frame goes over.
- **The level curve.** Plan 18 · decision 2 (a) lands the player with none; the fixed levels of each region's leaders then play as the original's, with plan 13 · V3's cap table a row per region.
- **The Lumiose era has no source of its own**: no decompilation, and a Switch game's city with no grid. It leans on Z2's Lumiose (decision 11), so if Z2's city fails the user's judgement, Z21 to Z24 stop with it; the Royale's numbers and the Wild Zones' tables are ours where nothing can be read, and `rulings.md` says which.
- **These plans are far off** and will be rewritten when their time comes, after Unova; what is fixed here is the decisions each region forces on the engine, not its sessions' contents.

## Needs and gives

- **Needs** plan 18 (W1 to W5 and decision 5; every session), plan 22 · U1's dump reader as the family's first and its U2 for the events' shape, plan 10 · F1 and F5 (Z18) and F10's alphas (Z18), plan 14 · B2 to B5 and B13 (Z3, Z6, Z8; B2 and B13 only as plan 14's decision 7 keeps them), plan 06 · R20, R21, R28 and R29 (the homes; R28's Hisuian balls for Z18), plan 02 · S8, S9, S12 and S14 for the four key items the player brings and S15 for the Celestic ruins' scene (Z17), `GameClock.Today` and plan 01 · M7's calendar (both done; Z23), plan 11 · C10 (Z2), plan 15 · E1 (Z19), plan 13 · V3's cap table shape (Z6, Z23), plan 02 · S2's obstacles and flags (done; Z5), plan 03's batches for the species and D12's placing of the legendaries, plan 09 · L4 only if a region's scene wants a path (none is planned). The Lumiose era (Z21 to Z24) needs Z1 to Z4 (Kalos, its Hall of Fame and Z2's city), plan 18 · W1 to W5 (the region record, the `lumiose-city` dex through W3, the crossing), Z17's side link, `WildVisible` (its own) and Z6's `TotemAura` or its own, Z18 and Z19 only if Hisui is kept (decision 9), plan 06 · R20 (Mega Evolution and Primal Reversion), plan 10 · F5 and F10, plan 16 · T9's editor (decision 11), and plan 01 · M7's Safari Game (done) as the Royale's pattern.
- **Gives** plan 14 · B5 the area that sets `callsForHelp` and B13 its venue; plan 06 · R20 and R21 their homes, and R20 a game for Legends: Z-A's 49 Megas; plan 03 · D12 a region to meet the Alolan and Hisuian forms in; plan 18 the later links' arrivals and a second side link; plan 02 · S15 the Celestic ruins' post-game scene; rulings.md the lines on region-bound evolutions, styles and field catching amended, and the Royale's numbers.

## Decisions for the user

0. **Kalos's layouts** (answered 2026-11-02): hand-drawn, plan 18 · decision 5's (b), from public descriptions of the maps; the free movement of X and Y and people who aren't chibi go to a plan of their own, plan 30, under which Z1's tile layouts stay valid.
1. **Galar and Paldea on the grid.** *Answered 2026-11-04:* neither is on the grid. Both are hand-built, taking inspiration from the original games, on an open-world engine of their own (plans 32, 33 and 34). What this decision had recommended: (a) sampled from the dump at a tile per two metres, landmarks placed where they stand, the user judging the first town. The alternatives: (b) hand-drawn in the region's shape with plan 16 · T9's editor; (c) the chain ends at Alola.
2. **Eight directions.** *Recommended:* no; four directions everywhere, the skates and the ride as `TravelMode`s with their own pace and rules. The alternative, eight-direction movement as an option, needs four more facings of every sprite and new rules beside `player_move.c`'s.
   *Answered 2026-11-02:* the user wants free movement and grown-up (not chibi) characters from Kalos on; [plan 30](30-free-movement.md) builds both, chosen per region in its file, and the Z sessions take them from there. The same day the user asked for a richer sound for these regions' music: [plan 31](finished/31-later-music.md) builds it, and each region's music roles are written on it once its decision 1 is answered.
3. **Hisui's place.** *Recommended:* a side region off Sinnoh, reached from the Celestic ruins after Sinnoh's Hall of Fame, with `RegionLink.Kind`; this adds a branch to the README's "Regions" decision, a chain in generation order. The alternative is a tenth chain link after Paldea, which puts Sinnoh's past last. (Decision 9 asks whether to keep Hisui at all.)
4. **Hisui's battles.** *Recommended:* the game's turn order with the styles as a choice on the move. The alternative rebuilds Legends: Arceus's action order as a second core, which nothing else uses.
5. **Order.** *Recommended:* the chain's (Kalos first), with Hisui whenever the user wants it, since it hangs off Sinnoh, and the Lumiose era any time after Z4. The alternative starts with Hisui for its hand-built forms.
6. **The Wild Area's Pokémon.** *Moved 2026-11-04 to plan 32 · decision 7 (in an open map every wild Pokémon is seen) and plan 33 · decision 3 (rustling grass).* What it had recommended: the area's own rule (`WildVisible`), whatever the option says, because it is how Galar is played; the option keeps governing Sinnoh's grass. The alternative follows the option everywhere.
7. **Sandwiches.** *Moved 2026-11-04 to plan 34 · decision 4.* What it had recommended: a second section of `recipes.json` on the one `Kitchen`, amending plan 10 · decision 4. The alternative keeps curry alone and Paldea's picnic cooks it.
8. **Expansions.** *Recommended:* optional, last in each region (Ultra Space, the Isle of Armor and the Crown Tundra, Kitakami and Blueberry, the Lumiose era's Mega Dimension), built only if the region's story is played through. The alternative plans them as sessions of their own now.
9. **Whether to keep Hisui.** A second check, by both a fit and a value lens, judged Z17 to Z20 not worth their sessions: a second, different game with no decompilation to import from, styles that `docs/mechanics/rulings.md` answers with "No battle styles", and forms and balls that plan 03 and plan 06 · R28 bring anyway. *Recommended:* leave them out of the order of work and keep them in the plan, optional, for the user to ask for after Paldea. The Lumiose era shares their mechanism, the side region off the chain, so dropping Hisui moves it to Z21, which writes Z17's `RegionLink.Kind`, `SideLinksFrom`, `Region.Side`, the link test counting chain links alone and the README's branch for a link off Kalos instead; and the era loses what Hisui would have lent it: Z22's Rogue Megas are battles without Z19's field phase on `NobleFight`, and the Wild Zones' Pokémon are met in battle through `MeetWildPokemon`, not caught from the field with Z18's `FieldCatch`. Plan 15 · E1 and E2 lose only Z19's use of their research levels. The alternative keeps Hisui as decisions 3 and 5 have it: whichever of Z17 and Z21 comes first writes the side link, and the era uses Z18's throw and Z19's field phase once they exist.
   *Answered*: the alternative. On 2026-11-07 the user said to build Hisui (Z17 was built on 2026-11-09 and wrote the side link), and on 2026-11-22 ([ANSWERS-2026-11-22.md](decisions/ANSWERS-2026-11-22.md)) "Hisui: build it" again, so Z18 to Z20 are wanted sessions, no longer optional. So the Lumiose era uses Z18's `FieldCatch` and Z19's `NobleFight` where they are built before Z22.
10. **Legends: Z-A's place.** *Recommended:* the side era of Z21 to Z24, after Kalos's Hall of Fame, its city laid from Z2's, so the 49 Megas of Z-A that plan 06 · R20 counts have a game of their own. The alternative is the Royale alone, a night league in Jubilife City after Sinnoh's Hall of Fame (Z23's rules on Sinnoh's maps: zones of its streets, challengers shown by night), one session that needs nothing of Kalos but adds people Platinum never had to Jubilife's overlay; or both.
11. **The era's city.** *Recommended:* Z2's Lumiose copied into the era's world folder and changed by hand where Z-A changes it (the Wild Zones' fences, the hotel, the rebuilt streets) with plan 16 · T9's editor, judged by the user as Z2's is. The alternative samples Z-A's own city from the user's dump with a Switch reader of the user's dump at a tile per two metres (none is planned, since Galar is hand-built on plan 32's engine): the rebuilt city's own streets.
12. **The Royale's night.** *Recommended:* the computer's night, as every night of the game is (`GameClock.IsNight`), with the options' fixed time of day for a player who wants the Royale by day. The alternative is Z-A's own: a clock of the era that a bench or the hotel's bed moves on, a second clock beside `GameClock` that the light, the encounter tables and the evolutions would read while the player is in the era.

## Status

- [x] Z1 Vaniville to Santalune, drawn by hand (first part 2026-11-02: Vaniville, Route 1 and Aquacorde, the skates and the chapter to them; second part 2026-11-02: Route 2, Santalune Forest, Route 3, Santalune City and its Gym, the Bug Badge, Kalos's Town Map; the user accepted the town the same day, the three dexes came with Z4's loose ends and Viola's web with Kalos's other Gyms; closed 2026-11-09 with Kalos finished: the skater's pose is plan 30's grown kit and `lab`'s skating shot waits for it)
- [x] Z2 Lumiose and central Kalos (2026-11-02 and 2026-11-03; closed 2026-11-09 with Kalos finished: every door of Lumiose open, its ring walked both ways by `KalosTests`, the palace's hall and the bicycle shop's Bicycle; `profile`'s Lumiose line waits for a quiet run on the Windows machine)
- [x] Z3 Shalour, the coast and the Tower of Mastery (first part 2026-11-03: Route 10, Geosenge, Route 11, Shalour, the Rumble Badge, the Key Stone and the Lucario; second part 2026-11-03: the harness shots with a Lucario Mega Evolving, caves in the hand-drawn tool, Reflection and Glittering Caves, Route 8's south, Ambrette, Routes 9 and 12, Coumarine City; left then, see Z3's second part: Coumarine's Gym, the Connecting Cave, the fossil lab, hordes and sky trainers, songs; all built or ruled on since: Coumarine's Gym with Z4, the Connecting Cave a ruling (Routes 7 and 8 join in the open), the fossil laboratory and the hordes and sky trainers with Kalos's Gyms and port, the songs with Kalos finished)
- [x] Z4 The mountain, Team Flare and the League (2026-11-07: Coumarine's Gym, Route 13 and the Power Plant, the Prism Tower's Gym, Routes 14 to 21 but 16, Laverre, Dendemille, Anistar, Couriway, Snowbelle, the Pokémon Village, Lysandre's laboratory, Team Flare's base and Xerneas, Victory Road, the League and Kalos's Hall of Fame, every chapter played headless, and the playthrough bot's way from Coumarine City to the Hall of Fame (`Itineraries.KalosLastChapters`); then, afterwards, the bot's way from Vaniville whole, the three dexes and Route 16, the Lost Hotel, Frost Cavern, Terminus Cave, Kiloude City and AZ; and on 2026-11-08 four Gyms' puzzles, Kalos's water and the Mamoswine ride; the other four Gyms' pieces on 2026-11-08 and the places' own songs, the League's second round and the Friend Safari on 2026-11-09, "Kalos finished"; on 2026-11-12 Kalos's rows of the other plans' tables: its species of ours in the wild, its World Tournament events, its bands and the last Romanian; the League's teams beyond wait for the user, since 26 slots meet 24 species)
- [x] Z5 The four islands, the Ride Pager and the ferry (first part 2026-11-04: Melemele drawn by hand as Kalos is, since the Moon decompilation holds no maps and states no licence and no dump is read (the user may rule otherwise); Route 1 with the new home and the lab, Iki Town, the Mahalo Trail, Hau'oli City's west end and nine rooms, the chapter from Mom to Hau'oli headless (`AlolaTests`), the attendant in Lumiose's Pokémon Center, shots `wa01` to `wa25`; second part 2026-11-07: the rest of Melemele, the Ride Pager's grants (`Overworld/RidePager.cs`), the ferry and Akala from Heahea City to Lana's trial at Brooklet Hill, the story to `VAR_ALOLA_STORY` 18 headless (`AlolaIslandsTests`), "The engine for Alola" under Z5; shots owed, listed there; left: the rest of Akala, Ula'ula, Poni and Aether Paradise, the user's look at Melemele; the rider drawn, the rides' own travel mode and the Town Map, on one grid rather than a tab to an island, were wave 91's, "Alola's loose ends"; ticked 2026-11-12 with Melemele's last door, the Trainers' School, and the `melemele` mode for the shots its second part owed, under "Melemele's last door and Z5's shots": the done when held while ridden, every later place built; still owed: the user's look; the story's shots `was30` on and Sandy Cave were done the same day, "Sandy Cave, the islands' sea and Z5's story shots")
- [x] Z4b Kalos after its Hall of Fame (written and built 2026-11-07, wave 92)
- [x] Z6 Melemele and Akala: trials, totems and Z-Moves (2026-11-07: totems with their aura, first call and no ball; the trial sites calling for help; Alola's stamps; the rest of Akala drawn, Kiawe's and Mallow's trials, Olivia's grand trial and the Hano Grand Resort, headless; the harness's `akala` mode shoots the places, the rooms, the card and the totem Gumshoos calling an ally before the Normalium Z's Breakneck Blitz, which is the "done when"; left: the rulings' "Left")
- [x] Z7 Ula'ula, Poni and the Aether Foundation (2026-11-07: Ula'ula, Poni, Aether Paradise, four caves and the League drawn by hand, the story from the Akala stamp to the Hall of Fame headless, `docs/mechanics/rulings.md`, "Ula'ula, Poni, Aether Paradise and the League"; the walk from Iki Town needs Z6's Akala between Brooklet Hill and the stamp; shots owed; left: the Ultra Beasts; the islands' Town Map, the three trials' totems and Tapu Fini's and Solgaleo's beats were wave 91's, "Alola's loose ends")
- [x] Z8 After the League: Ultra Space and the Battle Royal (optional) (2026-11-08: the Lightseekers, the Ultra Wormhole, the seven worlds and their Ultra Beasts, Ultra Megalopolis and Necrozma, Blacephalon and Stakataka, the Battle Royal Dome's show and four ranks, the title defended; left: the Ultra Warp Ride, Lunala, the Battle Tree, the link to Galar)
- Z9 to Z16 moved to plans 33 and 34 (2026-11-04)
- [x] Z17 A side region: the branch and Jubilife Village (2026-11-09: built on the user's word of 2026-11-07; the branch off Sinnoh through Celestic Town's ruins and back by Prelude Beach's stone, Jubilife Village and Prelude Beach drawn by hand, four rooms, the chapter from the beach to the quarters headless; shots owed, listed in "Z17 as built")
- [ ] Z18 The open areas and catching from the field (wanted: the user's "Hisui: build it" of 2026-11-22, decision 9) (2026-11-28: first part built, on the grid: the Obsidian Fieldlands, the Fieldlands Camp, `FieldCatch` and the entry trial, "Z18 as built, first part"; second part built the same day: the Crimson Mirelands and travel between camps, the hand and a Pokémon sent to battle, aiming off the line, the Strange Ball, Hisui's songs and Town Map, "Z18 as built, second part"; the Fieldlands' own second camp and the user's ear left)
- [x] Z19 Styles, research and the Nobles (wanted since 2026-11-22, decision 9) (2026-11-28: the strong and agile styles on mastered moves in Hisui's battles, the Survey Corps' rank from the research, the Noble Kleavor calmed in the Grandtree Arena; "Z19 as built")
- [ ] Z20 Hisui's forms and the story's end (wanted since 2026-11-22, decision 9) (2026-11-29: first part built: the forms checked, the Nobles Lilligant and Arcanine, the Cobalt Coastlands and their camp, the Peat Block, "Z20 as built, first part"; the Highlands, the Icelands, the temple and the end left)
- [ ] Z21 A side era: Lumiose City and Hotel Z
- [ ] Z22 The Wild Zones and the Rogue Mega Evolutions
- [ ] Z23 The Z-A Royale: zones by night, points and ranks
- [ ] Z24 The era's story, rank A and the Mega Dimension (optional)
