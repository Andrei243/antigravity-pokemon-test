// Screenshot harness: runs the game in a hidden 1920x1080 window, drives it into known states and saves PNGs of
// the virtual screen, so graphics changes can be checked without playing.
//
//   dotnet run --project tools/ShotHarness -- <output dir> [all|field|lineup|battle|doubles|demo|arenas|flow|menus|evolution|look|title|intro|terrain|buildings|lab|life|world|times|sheets|pokemon] [before dir]
//   dotnet run --project tools/ShotHarness -- <output dir> area <key>      one shot of an area of the imported world, by its key (twinleaf_town)
//   dotnet run --project tools/ShotHarness -- <output dir> cities [key ...]   the buildings of every town of Sinnoh, from the importer's last full run
//   dotnet run --project tools/ShotHarness -- <output dir> dex [--back] [species ...]   boards of every species' 3D model, sixty to a page (--back: from behind)
//   dotnet run --project tools/ShotHarness -- <output dir> export [species ...]   species' models as .glb files, to edit and drop into overrides/models
//   dotnet run --project tools/ShotHarness -- <output dir> profile            where a frame goes: the heavy scenes timed, then taken apart pass by pass
//   dotnet run --project tools/ShotHarness -- <output dir> opening            the first chapter's scenes, played by its own scripts
//   dotnet run --project tools/ShotHarness -- <output dir> bicycle            the player on a bicycle: the sprites large, ridden the four ways in Sinnoh, the Cycling Road, a ramp, water, Hoenn's two, Kalos and Alola (BICYCLE_PART=sheets,sinnoh,road,hoenn,kalos,alola); not part of all
//   dotnet run --project tools/ShotHarness -- <output dir> encounters         wild Pokémon beyond the tables: the Poké Radar, a honey tree, poison, swarms, a roamer, Feebas
//   dotnet run --project tools/ShotHarness -- <output dir> berries            berry patches in each stage, a patch picked, and the Lottery Corner
//   dotnet run --project tools/ShotHarness -- <output dir> poffins            the Poffin House's pot at each stage, the Poffin Case, a Poffin fed, the condition
//   dotnet run --project tools/ShotHarness -- <output dir> daycare            the Day Care and its couple, an Egg found, on the team and hatching, Cynthia's Egg
//   dotnet run --project tools/ShotHarness -- <output dir> contests           a Super Contest from the counter to the ribbon: the dressing-up, the dance, the acting, the results; a practice round
//   dotnet run --project tools/ShotHarness -- <output dir> capsules           Seals and ribbons: the Seal Case's house, the market's stall, the Ball Capsules, their burst in battle, the ribbons' page, the Fashion Case
//   dotnet run --project tools/ShotHarness -- <output dir> eterna             the third chapter's second half: Eterna City, Team Galactic's building, the Bicycle
//   dotnet run --project tools/ShotHarness -- <output dir> veilstone          the fifth chapter: Veilstone's warehouse and HM02, Pastoria's bomb, the chase to Valor Lakefront
//   dotnet run --project tools/ShotHarness -- <output dir> celestic           the sixth chapter: the Psyduck and the Old Charm, Celestic's ruins, Cyrus and HM03, the sea, the rival in Canalave
//   dotnet run --project tools/ShotHarness -- <output dir> distortion         the Distortion World's floors and the north's last landmarks (the end of `world`)
//   dotnet run --project tools/ShotHarness -- <output dir> league [room ...]  the Pokémon League's rooms: the guard, the lifts, the Elite Four, Cynthia, the Hall of Fame
//   dotnet run --project tools/ShotHarness -- <output dir> lakes              the seventh chapter: Riley and Iron Island, Canalave's library and the explosion, Saturn at Lake Valor, Mars at Lake Verity, the way north
//   dotnet run --project tools/ShotHarness -- <output dir> battlezone [Map,x,y[,night] ...]   the Battle Zone's towns and routes and Route 224 (the end of `world`); given places, a shot of each instead
//   dotnet run --project tools/ShotHarness -- <output dir> snowpoint          the eighth chapter's first half: the rival at Acuity Lakefront, Snowpoint City, Maylene, Candice's Badge, Rock Climb, Jupiter at Lake Acuity
//   dotnet run --project tools/ShotHarness -- <output dir> headquarters       the eighth chapter's second half: the Storage Key, the warehouse's door, Team Galactic's headquarters floor by floor, Cyrus, Saturn and the lakes' Pokémon set free
//   dotnet run --project tools/ShotHarness -- <output dir> underground        the Underground: the way down, a wall dug through, every trap, a Sphere buried, the hikers, the secret base and its decorating, a flag brought home
//   dotnet run --project tools/ShotHarness -- <output dir> pillar             the ninth chapter: the climb through Mt. Coronet, Spear Pillar, the torn pillar, the Distortion World floor by floor, Giratina, Sendoff Spring
//   dotnet run --project tools/ShotHarness -- <output dir> pastimes [part ...]  fossils, the Game Corner, the Villa and Pal Park (museum, corner, villa, park): a Fossil revived, a slot machine through a win and the bonus game, the Villa furnished and visited, a Catching Show
//   dotnet run --project tools/ShotHarness -- <output dir> sunyshore          the tenth chapter: the professor's lab, the lakes' three caverns, Flint in Sunyshore City, the Vista Lighthouse and its lift, Volkner, the Beacon Badge, the rival and Jasmine on the beach
//   dotnet run --project tools/ShotHarness -- <output dir> tower              the Battle Tower: its lobby and counters, a team entered and turned away, the lift, a streak of seven, the Tower Tycoon, a partner out of the Battle Salon, the Exchange Service Corner
//   dotnet run --project tools/ShotHarness -- <output dir> factory            the Battle Factory: its lobby and counter, the staff's hint, the six rentals and a summary, the three chosen, a battle, a trade, the round's Battle Points, a challenge put down, the Factory Head
//   dotnet run --project tools/ShotHarness -- <output dir> champion           the eleventh chapter: Victory Road, the rival before the League's door, the Hall of Fame's scene, the team's entry, the credits, home
//   dotnet run --project tools/ShotHarness -- <output dir> interiors [town ...] [work] [workb] [workc]   the rooms of plan 01 · M11 a town at a time: a shot of each from its way in, a sheet per town, and a few of them at work
//   dotnet run --project tools/ShotHarness -- <output dir> postgame           after the Hall of Fame, part a: the professor's rating, Professor Oak and the National Pokédex, the Poké Radar's lesson, Pal Park's lobby, the ship, the Fight Area's tag battle, Route 227, Marley, Lucian
//   dotnet run --project tools/ShotHarness -- <output dir> hall               the Battle Hall: its lobby and counter, the record keeper, one Pokémon entered, the stage, the board of types, a battle, the round's Battle Points, a challenge put down, two of a kind, the Hall Matron
//   dotnet run --project tools/ShotHarness -- <output dir> castle             the Battle Castle: its lobby and counter, three entered, the valet's room and his two counters, the throne room, a battle and its Castle Points, the round's Battle Points, a challenge put down, a battle passed, the Castle Valet
//   dotnet run --project tools/ShotHarness -- <output dir> legends            after the Hall of Fame, part b: Stark Mountain with Mars, Jupiter, Buck and Charon's arrest, Heatran, a rematch at the League, Snowpoint Temple and Regigigas, the sailor's son, Fullmoon Island, Cresselia and the Lunar Wing
//   dotnet run --project tools/ShotHarness -- <output dir> arcade             the Battle Arcade: its lobby and counter, three entered, the corridor, the game room, the game board counting down, running and stopped, its events one after another, a battle under one, the round's Battle Points, a challenge put down, the bonuses, the Arcade Star
//   dotnet run --project tools/ShotHarness -- <output dir> townmap            the map of the region: the Town Map out of the bag, a town, a route, a landmark, the way come, the map from near, the hidden places, Fly's mode, a wall's map, the Pokédex's area page
//   dotnet run --project tools/ShotHarness -- <output dir> explore             the field beyond the tables (plan 38, not part of "all"; EXPLORE_PART=unova runs one part): EX10, Unova's Town Map, Fly tab and Pokédex area page (ex00*), EX1, a day's outbreak, its crowd of ten, its battle and Hoenn's Surskit (EXPLORE_PART=outbreaks: ex01 to ex03), EX9, the Floccesy Reserve (EXPLORE_PART=reserve: ex90 to ex94)
//   dotnet run --project tools/ShotHarness -- <output dir> epilogue           after the Hall of Fame, part c: Rotom in the Old Chateau's television, the elder's book, Dialga's and Palkia's pillars, the Battleground with its guests and their rematches, Cynthia before the ruins' painting
//   dotnet run --project tools/ShotHarness -- <output dir> amity              Amity Square's walk: the gate, the counter's check for a team that may not and one that may, a Pokémon let out and the walk with it through every turn, its mood, a find, the ruins' huts, the man of the park, the goodbye, every species behind the player, a game saved on a walk taken up again
//   dotnet run --project tools/ShotHarness -- <output dir> saves              no shots: saves of today's game (a new game, past the first chapter, surfing, on a bridge, a Safari Game, the girl) into <output dir>/saves, for the tests' corpus
//   dotnet run --project tools/ShotHarness -- <output dir> crash [thread]     the crash handler at work: an exception thrown on purpose in the game's own guarded loop (or on another thread, which ends the run), the report, the crash save and the log it leaves in <output dir>, the next start's notice on the title
//   dotnet run --project tools/ShotHarness -- <output dir> formats            the formats of the later games (plan 14): an inverse battle from the Fight Area's scientist, his offer refused and taken, the battle's opening line and hints, a resisted hit, an immunity and a weakness turned round, a win, the next day, a loss
//   dotnet run --project tools/ShotHarness -- <output dir> ways               the ways to play (plan 13): the level cap and the line a battle says when it holds a Pokémon back, Roark under Normal and under Challenge
//   dotnet run --project tools/ShotHarness -- <output dir> fulldex            the game with every species in it: the start's steps, the National Pokédex walked whole, the boxes full, a save of it all, forty battles, with the memory and what is held after each
//   dotnet run --project tools/ShotHarness -- <output dir> stage              plan 42 · PS1: props worn on a species of each body plan (sh04_body_<plan>); not part of `all`
//   dotnet run --project tools/ShotHarness -- <output dir> live lengths|records   plan 49 · LB6, no window: the table of how long such a battle is, and battles recorded and played again
//   dotnet run --project tools/ShotHarness -- <output dir> live [moves [move ...]]   plan 49 · LB4: a battle in real time through the game's own face, its arenas, and boards of the era's moves from its camera; not part of `all`
//   dotnet run --project tools/ShotHarness -- <output dir> skips              no shots: four of the story's scenes played and then skipped by the hold (plan 12 · Q20), with what each way left told side by side
//   dotnet run --project tools/ShotHarness -- <output dir> play [minutes] [seed] [--keys] [--past-opening]   the playthrough bot (plan 16 · T7) from the bedroom, a shot at each first arrival and play.md; --keys the key fuzzer
//   dotnet run --project tools/ShotHarness -- <output dir> run <file.scn> [...]   scenarios (plan 16 · T17), each a written file of lines played on a game afresh; serve keeps the engine warm and plays every file written into <output dir>/inbox; scenarios plays the kept ones
//   dotnet run --project tools/ShotHarness -- <output dir> replay <folder> [every <s>] [from <s>]   a player's report (F8, or a crash's) played back: rp_<seconds>, rp_end, each with state.json
//   dotnet run --project tools/ShotHarness -- <output dir> icon               the game's icon (plan 16 · T2): icon_<size>.png and icon.ico, written into PokemonPlatinumEngine/Assets too
//   dotnet run --project tools/ShotHarness -- <output dir> warm               no shots: the meshes a first start asks for into <output dir>/cache/models, which a release ships
//   dotnet run --project tools/ShotHarness -- <dir> diff <other dir>        two runs' shots compared pixel by pixel (exits 1 if any differ)
//   dotnet run --project tools/ShotHarness -- <dir> ab <before> <after> <before again>   three runs of `profile` compared (tools/dev/ab.sh)
//   dotnet run --project tools/ShotHarness -- <dir> contact [prefix]          every shot of a run on sheets of twenty
//   dotnet run --project tools/ShotHarness -- <dir> crop <shot> <x> <y> <width> <height> <scale> [other dir ...]   a rectangle of a shot, enlarged
//
// Two runs draw the same pictures (the game's chance is seeded and its clock counted in frames), so `diff` shows
// exactly what a change did. This file keeps the arguments, the window, the seeds and the order of `all`; Harness.cs
// holds the game and the helpers, and Modes/ a file for each mode. The harness reaches the engine through its Driver
// (GameEngine.Drive) and its internal classes directly (InternalsVisibleTo), never by reflection. The output directory
// becomes the working directory and the folder the game keeps its saves in (SavePaths, below), so nothing of a
// player's is ever read or written: not a save beside the game, and not the user's own folder for the game.

string startDir = Environment.CurrentDirectory;
string outDir = Path.GetFullPath(args.Length > 0 ? args[0] : "shots");
string mode = args.Length > 1 ? args[1] : "all";

if (mode != "crop" && mode != "ab")
{
    Directory.CreateDirectory(outDir);
    Environment.CurrentDirectory = outDir;
}

// The tools that read the shots of earlier runs start no game
if (mode == "contact") { Compare.Contact(args, outDir); return; }
if (mode == "crop") { Compare.Crop(args, startDir); return; }
if (mode == "diff") { Compare.Diff(args, outDir, startDir); return; }
if (mode == "ab") { Timings.Ab(args, startDir); return; }

// Plan 49 · LB0: the prototype fight's minute alone, with no window and no game
if (mode == "liveproto" && args.Contains("minute")) { Harness.LiveMinute(outDir); return; }
// Plan 49 · LB6: how long battles in real time are, and whether their recordings play again, as bare
if (mode == "live" && args.Length > 2 && Harness.LiveTool(outDir, args[2])) return;

// Whatever the game writes (a slot's save, the options, a crash's files) goes into the output folder and nowhere
// else (plan 12 · Q2). The folder is named outright; a portable.txt in it says the same to anything that asks the
// machine; and before a game is made the game's own rules are asked where they would keep the saves of a game
// started here, which only decides and touches nothing: anywhere but this folder, and the run stops
File.WriteAllText(Path.Combine(outDir, SavePaths.PortableMarker), "The screenshot harness keeps what the game writes in this folder.\n");
SavePaths.Current = SavePaths.In(outDir);
string asked = SavePaths.Resolve(SaveEnvironment.Here()).Folder;
if (!string.Equals(Path.TrimEndingDirectorySeparator(asked), Path.TrimEndingDirectorySeparator(outDir), OperatingSystem.IsWindows() ? StringComparison.OrdinalIgnoreCase : StringComparison.Ordinal))
{
    Console.Error.WriteLine($"!! the game would keep its saves in {asked}, not in the output folder {outDir}: nothing was started");
    Environment.Exit(4);
}

Raylib.SetTraceLogLevel(TraceLogLevel.Warning);
Raylib.SetConfigFlags(ConfigFlags.HiddenWindow);
// SHOTS_WINDOW=3840x2160 makes the hidden window that size: the game then draws as it does full screen on a 4K
// display (FXAA on the high preset, the screen shown one to one), which is what the timings should be read at
var windowSize = (Environment.GetEnvironmentVariable("SHOTS_WINDOW") ?? "1920x1080").Split('x');
Raylib.InitWindow(int.Parse(windowSize[0]), int.Parse(windowSize[1]), "shots");

// A player's report played back (plan 16 · T20, Replay.cs): before the seeds and clocks below, which are the harness's and not the recording's
if (mode == "replay") { Replay.Run(args, outDir, startDir); Raylib.CloseWindow(); return; }

// Two runs draw the same pictures: the game's chance is seeded, the clock its small motions keep time by is the
// harness's own count of frames, and the day is fixed (the weather calendar and Pokérus's days follow the date): the
// first of June, when it rains on Route 212's south and Route 213 is clear, at noon on the wall clock (the hour of
// a game whose options follow the clock, the Hall of Fame's moment)
Dice.Seed(20261004);
FrameClock.Fixed = 0;
GameClock.FixedDate = new DateTime(2026, 6, 1);
WallClock.Fixed = new DateTime(2026, 6, 1, 12, 0, 0);

// What a release is built with (plan 16 · T2, Modes/Release.cs): the icon and the shipped mesh cache, made before any game is
if (mode == "icon") { ReleaseModes.Icon(outDir, startDir); Raylib.CloseWindow(); return; }
if (mode == "warm") { ReleaseModes.Warm(outDir); Raylib.CloseWindow(); return; }

var h = new Harness(args, mode, outDir, startDir);

// The modes, in the order `all` runs them (those that test `mode ==` are not part of `all`)
if (h.Run("field")) h.FieldMode();
if (h.Run("lineup")) h.LineupMode();
if (h.Run("battle")) h.BattleMode();
if (h.Run("doubles")) h.DoublesMode();
if (h.Run("demo")) h.DemoMode();
if (h.Run("arenas")) h.ArenasMode();
if (h.Run("flow")) h.FlowMode();
if (h.Run("menus")) h.MenusMode();
if (h.Run("evolution")) h.EvolutionMode();
if (h.Run("look")) h.LookMode();
if (h.Run("intro")) h.IntroMode();
if (h.Run("title")) h.TitleMode();
if (h.Run("terrain")) h.TerrainMode();
if (h.Run("buildings")) h.BuildingsMode();
if (mode == "rooms") h.RoomsMode();
if (mode == "gyms") h.GymsMode();
if (mode == "voices") h.VoicesMode();
if (mode == "area") h.AreaMode();
if (mode == "cities") h.CitiesMode();
if (h.Run("life")) h.LifeMode();
if (h.Run("lab")) h.LabMode();
if (h.Run("world")) h.WorldMode();
if (mode == "distortion") h.DistortionMode();
if (mode == "profile") h.ProfileMode();
if (h.Run("times")) h.TimesMode();
if (h.Run("pokemon")) h.PokemonMode();
if (mode == "dex") h.DexMode();
if (mode == "fulldex") h.FullDexMode();
if (mode == "stage") h.StageMode();
if (mode == "cabinets") h.CabinetsMode();
if (mode == "rides") h.RidesMode();
if (mode == "linkrooms") h.LinkRoomsMode();
if (mode == "versus") h.VersusMode();
if (mode == "link") h.LinkMode();
if (mode == "clips") h.ClipsMode();
if (mode == "moves") h.MovesMode();
if (mode == "later") h.LaterMode();
if (mode == "giants") h.GiantsMode();
if (mode == "camera") h.CameraMode();
if (mode == "conditions") h.ConditionsMode();
if (h.Run("sheets")) h.SheetsMode();
if (h.Run("story")) h.StoryMode();
if (mode == "fieldmoves") h.FieldMovesMode();
if (mode == "encounters") h.EncountersMode();
if (mode == "berries") h.BerriesMode();
if (mode == "poffins") h.PoffinsMode();
if (mode == "poketch") h.PoketchMode();
if (mode == "jubilife") h.JubilifeMode();
if (mode == "windworks") h.WindworksMode();
if (mode == "eterna") h.EternaMode();
if (mode == "veilstone") h.VeilstoneMode();
if (mode == "celestic") h.CelesticMode();
if (mode == "opening") h.OpeningMode();
if (mode == "boutique") h.BoutiqueMode();
// Plan 47 · WD2: every garment of the wardrobe, the kits' beside the people's files' (not part of all)
if (mode == "wardrobe") h.WardrobeMode();
if (mode == "daycare") h.DayCareMode();
if (mode == "cast") h.CastMode();
if (mode == "motion") h.MotionMode();
if (mode == "export") h.ExportMode();
if (mode == "contests") h.SuperContestsMode();
if (mode == "capsules") h.CapsulesMode();
if (mode == "league") h.LeagueMode();
if (mode == "lakes") h.LakesMode();
if (mode == "battlezone") h.BattleZoneMode();
if (mode == "snowpoint") h.SnowpointMode();
if (mode == "headquarters") h.HeadquartersMode();
if (mode == "underground") h.UndergroundMode();
if (mode == "pillar") h.PillarMode();
if (mode == "pastimes") h.PastimesMode();
if (mode == "interiors") h.InteriorsMode();
if (mode == "sunyshore") h.SunyshoreMode();
if (mode == "tower") h.TowerMode();
if (mode == "factory") h.FactoryMode();
if (mode == "champion") h.ChampionMode();
if (mode == "postgame") h.PostgameMode();
if (mode == "hall") h.HallMode();
if (mode == "castle") h.CastleMode();
if (mode == "legends") h.LegendsMode();
if (mode == "arcade") h.ArcadeMode();
if (mode == "townmap") h.RegionMapMode();
if (mode == "aspect") h.AspectMode();
if (mode == "explore") h.ExploreMode();
if (mode == "epilogue") h.EpilogueMode();
if (mode == "amity") h.AmityMode();
if (mode == "companions") h.CompanionsMode();
if (mode == "saves") h.SavesMode();
if (mode == "home") h.HomeMode();
if (mode == "crash") h.CrashMode();
if (mode == "formats") h.FormatsMode();
if (mode == "staged") h.StagedMode();
if (mode == "ways") h.WaysMode();
if (mode == "kanto") h.KantoMode();
if (mode == "johto") h.JohtoMode();
if (mode == "hoenn") h.HoennMode();
if (mode == "unova") h.UnovaMode();
if (mode == "kalos") h.KalosMode();
// Plan 30: what Kalos's gate left owed, grown and free (not part of all)
if (mode == "kalosgrown") h.KalosGrownMode();
// Plan 33 · GL5, its second session: Galar's places on the open world, a marker each (not part of all)
if (mode == "galar") h.GalarMode();
// Plan 34 · PD1, its second session: Paldea's first places and chapter on the open world (not part of all)
if (mode == "paldea") h.PaldeaMode();
// A shots pass (2026-11-12): the last waves' places with few shots or none (not part of all)
if (mode == "leftovers") h.LeftoversMode();
// Plan 23 · Z21: the Lumiose era's city, Hotel Z and its rooms (not part of all)
if (mode == "lumiose") h.LumioseEraMode();
// Plan 23 · Z22: the Lumiose era's first four Wild Zones and its Rogue Mega Absol (not part of all)
if (mode == "wildzones") h.LumioseZonesMode();
if (mode == "royale") h.LumioseRoyaleMode();
// Plan 23 · Z24: the Lumiose era's story, the Rogue Megas, the last promotion and the era's end (not part of all)
if (mode == "zastory") h.LumioseStoryMode();
if (mode == "alola") h.AlolaMode();
if (mode == "ulaula") h.UlaulaMode();
// Plan 23 · Z6: the rest of Akala and a totem's battle
if (mode == "akala") h.AlolaAkalaMode();
if (mode == "alolaends") h.AlolaLooseEndsMode();
// Plan 23 · Z18: Hisui's Obsidian Fieldlands and a ball thrown from the field (not part of all)
if (mode == "hisuifield") h.HisuiFieldMode();
if (mode == "hisuinoble") h.HisuiNobleMode();
if (mode == "hisuicoast") h.HisuiCoastMode();
// Plan 23 · Z20, second part: the Coronet Highlands, the Alabaster Icelands, the temple and the two staged lead-ins (not part of all)
if (mode == "hisuipeaks") h.HisuiPeaksMode();
if (mode == "alolarest") h.AlolaRestMode();
// Plan 23, the wave after Ultra Space: Poni's last places, Blush Mountain, Route 11 and the rides
if (mode == "alolaponi") h.AlolaPoniMode();
if (mode == "alolalast") h.AlolaLastMode();
if (mode == "melemele") h.MelemeleMode();
if (mode == "alolastory") h.AlolaStoryMode();
// Plan 23 · Z8: Alola after its Hall of Fame, Ultra Space and the Battle Royal Dome
if (mode == "ultraspace") h.AlolaUltraSpaceMode();
// Plan 37 · FC2: the streak house in Kiloude City's Battle Maison
if (mode == "streakhouse") h.StreakHouseMode();
if (mode == "freemove") h.FreeMoveMode();
// Plan 30's free movement and grown kit (FM4's turntables first)
if (mode == "freewalk") h.FreeWalkMode();
if (mode == "openproto") h.OpenPrototypeMode();
// Plan 49 · LB0: the prototype of battles in real time, nothing of it in the game (not part of all)
if (mode == "liveproto") h.LiveProtoMode();
// Plan 50 · IP0: the prototype of battles on the open regions' land, nothing of it in the game (not part of all)
if (mode == "landproto") h.LandProtoMode();
// Plan 50 · IP2: battles drawn on the land they were met on, by the game itself behind a switch only this mode turns on (not part of all)
if (mode == "land") h.LandMode();
// Plan 50 · IP11: what lasts and what is giant, looked at on the land (not part of all)
if (mode == "landlast") h.LandLastMode();
// Plan 50 · IP12: every kind of battle the open regions have, and a giant's own Max Moves, looked at on the land (not part of all)
if (mode == "landevery") h.LandEveryMode();
// Plan 50 · IP4: moves played by bodies that really move, on four grounds beside today's stage, with their checks (not part of all)
if (mode == "inplace") h.InPlaceMode(args.Skip(2).ToArray());
// Plan 49 · LB4: a battle in real time through the game's own face, its arenas and boards of moves from its camera (not part of all)
if (mode == "live") h.LiveMode();
// Plan 49 · LB5: the Lumiose era fought in real time, its gauge and the pages that name its keys (not part of all)
if (mode == "liveera") h.LiveEraMode();
// Plan 32 · OW8: the open world's renderer I, the game's own, on the open test world
if (mode == "open") h.OpenMode();
// Plan 46 · CP17: Carpathia's seven ways of building and the castle on its crag, on a lab world of their own (not part of all)
if (mode == "carpathia") h.CarpathiaMode();
// Plan 46 · CP18: Carpathia's home village, Vatra Nucului, for the user's judgement (not part of all)
if (mode == "vatra") h.VatraMode();
// Plan 46 · CP24, the second sitting: the arch's beam, the crescent and Lavinia's choir screen (not part of all)
if (mode == "capital") h.CapitalMode();
if (mode == "ochisoara") h.OchisoaraMode();
// Plan 46 · CP24, its third sitting: the plain east of the capital, Routes 12 and 13 and Fierbătoarea (not part of all)
if (mode == "plain") h.PlainMode();
// plan 46, Route 10: the castle's pass (not part of all)
if (mode == "castlepass") h.CastlePassMode();
// Plan 46 · CP21: the Leaders' trials in Carpathia's open field, played by their autopilots (not part of all)
if (mode == "trials") h.CarpathiaTrialsMode();
// Plan 46 · CP26: the rooms of the League in Voioasa's palace, the five's bands and the rival's song (not part of all)
if (mode == "palace") h.PalaceMode();
// Plan 46: the bands of Carpathia's eight Gym Leaders, each on its own Leader (not part of all)
if (mode == "carpathiabands") h.CarpathiaBandsMode();
if (mode == "openseasons") h.OpenSeasonsMode();
if (mode == "beats") h.LegendBeatsMode();
if (mode == "seasons") h.SeasonsMode();
if (mode == "pokegear") h.PokegearMode();
if (mode == "skips") h.SkipsMode();
if (mode == "contest") h.BugContestMode();
if (mode == "athlon") h.AthlonMode();
// Plan 36: training (TR1, the drills' rules and effort on SKILLS)
if (mode == "training") h.TrainingMode();
if (mode == "hoenncontest") h.HoennContestMode();
if (mode == "hoenntents") h.HoennTentsMode();
if (mode == "play") h.PlayMode();
if (mode == "budgets") h.BudgetsMode();
if (mode == "run") h.RunScenariosMode();
if (mode == "serve") h.ServeMode();
if (mode == "scenarios") h.ScenariosMode();
if (mode == "venues") h.VenuesMode();
if (mode == "journey") h.JourneyMode();
if (mode == "layers") h.LayersMode();
if (mode == "relief") h.ReliefMode();
if (mode == "bicycle") h.BicycleMode();
if (mode == "machines") h.StreamedMachinesMode();
if (mode == "soak") h.SoakMode();
if (mode == "chunks") h.ChunksMode();
if (mode == "pointer") h.PointerMode();
if (mode == "levelling") h.LevellingMode();
if (mode == "photo") h.PhotoMode();
if (mode == "jobs") h.JobsMode();
if (mode == "globallink") h.GlobalLinkMode();
if (mode == "crafting") h.CraftingMode();
if (mode == "tales") h.TalesMode();
if (mode == "masks") h.MasksMode();
if (mode == "hearts") h.HeartsMode();
if (mode == "bonding") h.BondingMode();
if (mode == "gifts") h.GiftsMode();
if (mode == "lifestyle") h.LifestyleMode();
if (mode == "tour") h.TourMode();
if (mode == "delve") h.DelveMode();
if (mode == "loop") h.LoopMode();
if (mode == "kitwalk") h.KitWalkMode();
if (mode == "steady") h.SteadyMode();
if (mode == "reel") h.ReelMode();
// The open regions' little map at places of theirs (2027-01-02), not part of `all`
if (mode == "minimap") h.MiniMapMode();
if (mode == "regions") h.RegionsMode();
if (mode == "wildlife") h.WildlifeMode();
if (mode == "travel") h.TravellersMode();

h.Close();
Raylib.CloseWindow();
