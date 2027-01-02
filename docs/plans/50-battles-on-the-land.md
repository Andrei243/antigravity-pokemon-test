# Plan 50 · Battles where they are met, in the open regions

Written 2026-12-26 at the user's request, before any session: "for these 3D zones the battle should be held on the very ground it is met on, with no move to another screen; prepare a plan so that everything is as it should be, since all the moves will have to be animated again for this system".

**Goal**: in the open regions (Paldea, Galar, Carpathia, the Isle of Armor, the Crown Tundra, Kitakami, the Terarium) a battle begins, is fought and ends on the land the player stands on: the camera swings round, the Pokémon come out onto the grass, the trainers stand where they stood, and when it is over the player walks on. No curtain, no stage, no second screen. Every move is seen doing what it does **on that ground**: a Tackle runs across the real distance, an Earthquake shakes the real hill, a Surf comes over the real meadow.

**What does not change**: the rules. A battle there is the same turn-based battle, to the event and to the roll (`BattleCore`, its log, the golden battles, both oracles, the recordings, the Vs. Recorder, link battles). This plan is the picture's alone, and that is what holds it: not one golden block may move.

**What it is not.** Plan 49 is battles in real time in the Lumiose era, on a widened stage. This plan is turn-based battles, in the open regions, on the land. The two share bodies that walk about in a battle (49 · LB4, being built as this is written), so this one starts from what LB4 leaves and never writes a second of anything it has.

## Where we are (read in the code, 2026-12-26)

- **A battle's picture** is `BattleRenderer`: it draws a `BattleStage` (one of `BattleArenas`' built sceneries), the Pokémon, the trainers, the balls and the effects. The foe stands at the origin, the player's Pokémon at (-6.7, 15.6), and the camera is always on the +Z side.
- **The sizes on the stage are a trick of the lens**: the foe is made to stand about 2.2 units tall and the player's own 1.2, because it is nearer the camera. On real land that trick is wrong at once: both must have one scale.
- **The open world's picture** is `OpenRenderer` (`OpenScene` in, a picture out), with its own camera (`OrbitCamera`), sky, three shadow maps, water, weather, grass, people and wild Pokémon. The two renderers share `RenderContext`, one 3D scene a frame.
- **The moves**: 926 moves, 36 Z-Moves, 20 Max Moves and 33 G-Max Moves, drawn by 904 recipes in 27 files (`MoveFx.*.cs`, 24 thousand lines). Almost all of them are written from where the two Pokémon stand and how big they are (`FxCtx.From`, `To`, `FromFeet`, `ToFeet`, `FromSize`, `ToSize`, out of `FxPlaces`), not from fixed places. That is the good news of the plan: **they can be moved onto the land without being written again**. What is tied to the old stage: about sixty uses of the world's fixed axes, the field's conditions (`BattleFieldFx`: flat rings on a flat platform), whatever lies on the ground at one height, `BattleStage`'s constants (some eighty uses in twelve files), and the camera's shots.
- **What the moves lack** for real land: the Pokémon itself hardly moves. A contact move is a short lunge on the spot (`BodyMotion`, `PokemonAnimation`: idle, physical, special, status, hit, faint, dodge...). Over nine or ten metres of grass that reads as nobody touching anybody. 298 moves are contact moves. This is what the user means by animating them again, and it is right.
- **Where the player stands** is already known to a battle (`OpenBattleGround`: the cover under the feet, land, sand, snow or water), and the wild Pokémon met is already a body on the map with a place of its own (`OpenWild`).

## Decisions for the user

**Answered 2026-12-27**, from IP0's pictures: all ten as recommended.

Each has a recommended answer first. IP0 is a prototype made so that 2, 3, 4 and 6 are answered from pictures and a short film.

1. **Turn-based or in real time.** *Recommended:* **turn-based**, exactly today's rules, menus and HP boxes over the land. Real time stays the Lumiose era's (plan 49). The alternative is real time here too, once plan 49 is played and liked; nothing in this plan stands in its way.
2. **How big the Pokémon are.** *Recommended:* **their size in the field**, which is their true size held between about 0.6 m and 5 m, so a Pikachu is small and a Wailord is large and neither is lost or fills the picture. The alternatives: the true size with no limits (a Joltik can't be seen), or all brought near one size, as on the stage. **Settled further by the user, 2026-12-27, from IP2's Wailord** (5 m tall, it filled the top of the picture behind the boxes): **for a very large Pokémon the camera goes further back; the limit stays 5 m.** Built in IP3.
3. **Where the player stands.** *Recommended:* **the trainer stays in the picture**, some metres behind and beside their Pokémon, and turns, points and throws the ball from there. The rules' player never moves from the spot; the picture's walks back a few steps and returns at the end.
4. **The way in.** *Recommended:* a wild Pokémon: **no curtain at all**, the camera swings round in under a second while the ball flies. A trainer: the same, with their line first. A Gym Leader, a rival, the League: **the band plays over the land** as now and opens on the same place. The alternative keeps the curtain and only opens on the land.
5. **Who else is about.** *Recommended:* **the world holds still for the rules** (nobody moves in the save or the recording) **and lives in the picture**: grass, birds, clouds and water go on, passers-by keep at a distance and turn to look, and wild Pokémon near the battle draw back. The alternative freezes everything.
6. **Who holds the camera.** *Recommended:* the battle's director films as it does today (over the shoulder at the menu, the attacker, the target, the critical hit), **and at the menu the player may turn it with the stick**. The alternative leaves it behind the player all the time.
7. **Where there is no room** (a narrow gorge, a stair, a tunnel). *Recommended:* the battle **slides to the nearest good ground** within some 15 m, seen as the two walking over; where there is none, today's stage, with its curtain. IP1 counts how often that is; if it is more than one place in fifty the finder is not good enough.
8. **Rooms.** *Recommended:* Gyms, stadiums, the League and houses keep today's stage in this plan (a hall is a stage already); battles inside the modelled rooms are a later question.
9. **An option.** *Recommended:* an options row, **BATTLES ON THE LAND** (On by default, Off for today's stage), as every other new way has one. It is also what a weak computer falls back to.
10. **Which moves first.** *Recommended:* in the order they are met: those the three regions' wild Pokémon and trainers use, then the rest by batches, then Max and Z.

## Design

### The ground a battle stands on (IP1, GPU-free)

`OpenWorld/BattleGround.cs`: from where the player and the foe stand, find the **battle's place**: a middle, a way (the line from the player's side to the foe's), a length (7 to 12 m by the sizes of the two; 6 to 13 m as built, IP0's measure) and the height of the land at every spot asked. It asks the collision mesh (`OpenGround.Footing`, rays), never the picture, and judges a spot by: the slope under each of the four places, no wall or tree or house within the clear width, no drop between them, the same water for all (all afloat, or none), and room for the camera behind. It turns the line in steps until one is good, then slides, then gives up. A battle at sea is on the water's surface; one with a flyer lets it hang. It is a pure function of the map and two places, so a test can ask it **ten thousand places in all seven maps** and print where it fails.

### One frame for the effects (IP2)

The moves are written in the stage's own space. So the battle keeps that space, and **one transform carries it onto the land**: turned to the battle's line, scaled by the real distance, set at its middle, and every point lifted by the land's height under it (`BattleFrame.ToWorld`). `FxPlaces` is filled with the real feet, heights and half widths; the emitted quads and ribbons pass through the frame on their way to `FxRenderer`. What is told by "toward the camera" asks the camera, no longer the +Z side. A move that is right on the stage is then right on a flat meadow without being touched, and what remains to be done for each is what a meadow adds.

### The picture (IP2)

`OpenRenderer` gains a guest: a battle hands it what to draw at each pass (shadows, mirror, scene, effects), so the Pokémon stand in the land's own light and throw the land's own shadows, are mirrored in its water and hidden by its hills. The player's look, the trainers and the wild Pokémon met are the ones already standing there, never second copies. A move that darkens the stage (`StageLight`, 162 of them) darkens the land and the sky by the same numbers. The boxes, menus and text are today's.

### The camera (IP3)

`BattleCamera`'s shots are worked out in the frame, then **let down onto the land**: never under the ground, never through a wall, a tree or a house (the same ray the orbit camera's arm uses), and nobody's body before the one looked at; where a shot has no room the director takes the next that has. The way in is one eased move from the orbit camera to the menu's shot, the way out the same back.

### The Pokémon really move (IP4): the heart of the work

A layer between the log and the picture, `BattleActor`: each Pokémon's body has a place, a way it faces and a gait, and a move is played as **acts** with the land under every foot:

| Way of moving | What is seen | Moves (about) |
|---|---|---|
| **Run and strike** | runs the real distance, strikes at the body's edge, springs or walks back to its place | contact moves on foot |
| **Leap and dive** | up over the ground and down on the foe, landing with dust, snow or a splash | Fly, Body Slam, High Jump Kick |
| **Burrow** | into the land and out under the foe, a ridge of earth running between | Dig, Phantom Force's shadow |
| **Shoot** | stands its ground, takes aim with the whole body, is pushed back by it | beams, streams, bolts |
| **Throw** | something leaves the body, crosses the real land and lies there afterwards | Rock Slide, Seed Bomb |
| **Call** | something comes over the land from outside: a wave, a wind, a rain of stones, a tremor | Surf, Earthquake, Blizzard |
| **Touch oneself or one's own** | a pose, a glow, a dance on the spot | the 287 status moves, for the most part |

Each species does it by its body plan (a biped runs, a serpent slides, a fish swims or flops, a floater glides), from the walk clip every sculpt already has and from the new clips this session adds (run, leap, land, recoil, dig in, throw). Hit, the target gives way along the blow and catches itself; fainting, it goes down where it stands, on that slope.

**What the land does back** is one small set used by every move: grass flattened and scorched, snow and sand thrown and marked, dust, mud, a splash and rings on water, leaves out of a tree struck, small stones. The marks fade in some twenty seconds and are the picture's alone.

### The moves, batch by batch (IP5 to IP10)

The tool comes first (IP4): a harness mode, `inplace`, that plays any move on **four grounds** (a meadow, a slope, snow, water) from the shots the player really sees and lays them on a sheet beside the stage's, with checks no eye is needed for: the blow lands when the body arrives, nothing under the ground, nothing left hanging over it, the quads under the cap, nobody outside the picture. A batch is about 150 moves; each move is looked at on its sheet, put into its way of moving, and mended where the land shows a fault. Signature moves and those with a body of their own (Outrage, Dragon Darts, Surging Strikes) are staged by hand.

### The rest of a battle (IP11, IP12)

What lies on the field (Spikes, Stealth Rock, Reflect, the terrains, Trick Room) follows the land. A battle's weather is the land's own weather, and one a move calls comes over the whole sky and leaves again. Terastallizing, Mega Evolution, Z-Moves. **Dynamax**: a giant of some 12 to 18 m really stands in the valley and is seen from far; it needs clear sky and a longer line, so the finder asks for more room and Galar's raids keep their den. Doubles, hordes, calls for help, a partner beside the player, trainers who step up and speak, a ball thrown over real grass that rolls down a real slope, a Pokémon that breaks free where it stood, running away (really running), a loss.

## Sessions

- **IP0 · The prototype (the gate).** Nothing of it in the game. In the harness: one wild meeting on a Paldea meadow, one on a hillside, one by water, one at night, drawn on the land with twelve moves (one of each way of moving above and five signature moves), the two sizes and the two cameras of decisions 2 and 6, and a film of half a minute. The time of a frame at 4K. **The user answers decisions 1 to 10 from it.**
- **IP1 · The ground a battle stands on.** The finder, its ten thousand places, a debug layer that draws it.
- **IP2 · The battle on the land's picture.** The frame, the guest of the open renderer, bodies, shadows, water, light, the boxes. Moves as they come through the frame. Behind a switch that only a tool sets.
- **IP3 · The camera and the ways in and out.** Shots on land, the swing in and out, the bands, the ball, running, a catch, a loss.
- **IP4 · The Pokémon really move.** `BattleActor`, the seven ways of moving, the new clips for every body plan, what the land does back, the `inplace` mode with its checks. (2 sittings)
- **IP5 to IP10 · Every move**, about 150 a session, in decision 10's order; Max, G-Max and Z-Moves last.
- **IP11 · What lasts and what is giant**: the field's conditions, weather, terrains, Tera, Mega, Dynamax.
- **IP12 · Every battle of the regions**: trainers, Leaders and rivals met outdoors, doubles, hordes, calls for help, staged battles, the scripts' battles, onlookers.
- **IP13 · Into the game**: the options row, each region's file, the playthrough bot and the fuzzer through whole regions, recordings and reports, the frame's budget, the changelog. On for Paldea first, then Galar, then Carpathia and the rest.

Fourteen sessions, about sixteen sittings. After IP3 there is something to play, with the moves as they are on the stage; each batch after it makes a part of them right.

IP1 needs nothing and can start at once. IP2 waits for plan 49 · LB4 to be merged (both change `BattleRenderer` and `BattleAnimator`). IP5 to IP10 can run two or three at a time, each in files of its own.

## Tests and guards

- The golden battles, both oracles, `RecordingTests` and the save corpus **unmoved in every session**: the picture never answers a question of the rules.
- The finder: ten thousand places in seven maps, the same answer twice, no place in water and on land at once.
- Every recipe through the frame on a flat land gives, to a hundredth, what it gives on the stage.
- Every move's checks from the `inplace` mode run without a window where they can (they are functions of time).
- The frame's time: the land alone at 4K was measured on 2026-12-26 at 9 to 11 ms in the busiest squares, with the picture sharp; a battle adds a handful of bodies and at most a few hundred quads. The aim is 13 ms at 4K, under the 60 Hz limit, and dynamic resolution (built) takes what a giant or a storm adds.

## Risks

- **Land is never flat.** Everything that lies or stands is asked of the finder and lifted by the land; the slope and the snow are on every sheet from the first batch.
- **Six hundred moves that look all right and three hundred that need hands.** The frame gives the first for little; the batches are for the second. If the prototype shows the frame isn't enough, the count of sessions is wrong and is told at once, at IP0.
- **Two things changing the battle's renderer at once** (plan 49). One after the other, never side by side.
- **The camera against a wall.** The finder asks for the camera's room too, and there is always the next shot.
- **It must not become the only way.** The stage stays whole for rooms, for other regions, for link battles and for the option.

## IP0 as built (2026-12-27)

The harness's mode `landproto` (`Modes/LandProto.cs`, `LandProtoStage.cs`, `LandProtoActs.cs`, `LandProtoFilm.cs`; not part of `all`). The one thing in the engine is `OpenRenderer.Guest` (`Graphics/OpenWorld/OpenGuest.cs`): whoever is put there is drawn in the first two shadow maps, the mirror and the scene, and adds effects and a light of its own; it is null in every game. The land, its light, its water, the player's rig, the Pokémon's models, the moves' recipes, the battle's engine and its boxes are the game's own, unchanged. Four places of Paldea are searched for by what they ask of the ground, never typed.

What it shows (`ip01` the sizes, `ip02` the trainer and the boxes, `ip04` who else is about, `ip05` the cameras, `ip06` today's stage beside it, `ip10` to `ip22` the twelve moves and Earthquake at four moments each, `ip23` a Tackle only carried over from the stage, `ip_film.mp4` a battle of the real engine from the walk to the walk).

What it found, for the sessions after it:

- **The frame is enough for the effects.** All thirteen recipes run unchanged through `LandGround` and land where they should, on the flat and on a slope of 20 in 100. It needs no scale: the recipes work from the bodies' places and sizes, so the battle's own space is in metres, turned and laid on the land. A point under 1.4 m follows the ground, a point above it the straight line between the two, or a beam bends over every hump. A flat ring is bent to the land.
- **The frame is not enough for the bodies.** `ip23` beside `ip10` is the plan's heart in one pair: carried over as it is, a Tackle bursts on the foe with its user six metres away. Of the twelve, only Swords Dance would pass without a body that moves.
- **The battle's clock needs a lead.** A blow lands 0.35 s into its cue; a run takes 1.0 to 1.2 s, and a move on the land is over in 1.6 to 2.9 s where the stage's takes 1.3. The prototype holds `BattleEngine.Update` while a body is on its way and nothing else changes: lines, HP and sounds then land with the body. IP4 builds that wait in; the options' battle speed must shorten it.
- **Streams thin out.** Flamethrower's flames are enough for the stage's short way and part into single sparks over eight metres: a stream's count goes with the distance. And Surf's little wave had to give way to one that comes over the land. Both are a family's fault, mended once for the family.
- **What the finder (IP1) must ask beside the slope**: crops, which are monuments with no solid (the first meadow found was a field of sunflowers higher than anyone); room for the camera on at least one side of the line (a cliff ten metres off pulled the side shot in until the attacker was outside it; the shot then looks from the other side); and by preference sun rather than a cliff's shadow.
- **The undergrowth hides small Pokémon**: a bush is taller than a Lechonk. It is the picture's alone, so none is drawn within 4.5 m of the line while a battle is there.
- **Distance**: 7 m is too far for two of 0.6 m; the line here is 6 m for the smallest and grows with the two.
- **The trainer** stands beside their Pokémon, half a step back: further behind, the message box covers them. In the film the player walks to that very spot, so nobody walks backwards.

Not shown: a Leader's band over the land, a double, a battle afloat, snow. Not measured: the frame at 4K.

## IP1 as built (2026-12-27)

`OpenWorld/BattleGround.cs` (GPU-free): `BattleGround.Find(map, BattleAsk)` gives a `BattleSearch`, its `Place` (a `BattlePlace`) or the `BattleFault` that says what was missing. Nothing in the game asks it yet.

- **What is asked** (`BattleAsk`): the two places, the two heights, whether the player is afloat, whether the foe has a trainer, the way to the sun (or none), who stands about and won't move, and more room for IP11's giants and IP12's doubles (`MoreRoom`). **What is given**: both Pokémon's feet, the player's and the foe's trainer's, the way, the length, the clear width, the side the menu's camera looks over, which sides have room for the side shots, the slide, the turn, the rise, sun or shadow, and the land's height anywhere near (`Height`), which is what IP2's frame lifts its points by.
- **How it looks.** It walks the land out from the player's feet over a grid of half a metre, stopped by what stops a walker, so a place lies on their own floor (in a cave, under a bridge) and can be walked to. The line as met is asked first, then turned by sixteenths and slid outward by rings of 1.5 m to 15 m; the line that costs least is the answer (a metre slid 0.12, half a turn 0.35, the slope, the shade 0.6), so the sun is gone to only when it is within a few steps.
- **What it refuses**: anything standing, a drop or the water's edge in the clear width (0.9 m and three tenths of the larger body either side, 1.2 to 2.4 m); no spot for the player beside their Pokémon; a rise over 40 in 100, 42 across, 55 underfoot; a hump of 0.8 m between the two; a low ceiling; no room for the menu's shot over either shoulder, or for the side shots on both sides. All on land (35 cm of water at most) or all on the water.
- **Crops and trees with no solid** are walked through on the way and never fought in. A monument with no solid inside its box is in the way unless its kind is in `BattleThings.OverheadOrFlat` (the Terarium's dome, courts, lanterns): a new flat or hanging kind is added there.
- **The line is 6 m** for the two smallest and 13 m for the largest (4.7 m and 1.15 times the two heights as drawn).

**How often there is no place** (`dotnet run --project tools/OpenWorldBake -- battles`: ten thousand meetings a map, nine in twenty in the zones' grass, as many on the other ground that can be come to, one in ten on the water, by area; and every trainer; seed 50 with a forenoon's sun, then seed 51 with none):

| Map | None, seed 50 | seed 51 | Where most of them are |
|---|---|---|---|
| Carpathia | 60 of 10,032 (0.6 %) | 0.5 % | the steep slopes of the doline and of Ocna Adâncă |
| Crown Tundra | 12 of 10,012 (0.1 %) | 0.1 % | the tunnel |
| Galar | 31 of 10,024 (0.3 %) | 0.3 % | Hammerlocke's and Hulbury's streets |
| Isle of Armor | 1 of 10,012 (0.0 %) | 0.0 % | |
| Kitakami | 21 of 10,012 (0.2 %) | 0.2 % | ledges and shores |
| Paldea | 49 of 10,013 (0.5 %) | 0.3 % | Mesagoza's and Cascarrafa's streets |
| Terarium | 22 of 10,014 (0.2 %) | 0.3 % | the Torchlit Labyrinth |

Decision 7's one in fifty is kept on every map with room to spare. Because the meetings are spread by area, a narrow street or cave is worse than its map. Of the 119 trainers two have no place, for want of the camera's room: `student_rosa` (Paldea) and `terarium_wren`. Between two and six meetings in ten are turned or slid, by 2 to 4 m where slid.

The layer `battle` (`layers battle`, `DebugLayer.Battle`) draws the answer where the player stands, with the nearest wild Pokémon within 12 m or a foe of a metre straight ahead; it is part of `all`, so `open80_layers_all` moved.

For the sessions after it: the rules' terrain stays the player's own tile's, whatever the slide (IP2 mustn't move it); a search sends 20 to 80 rays on the mean and 1,800 at most, and its time was not measured in the game (IP2: ask it as the camera begins to swing, once, never each frame); who stands about is only avoided where `Standing` names them (IP12); the undergrowth is not asked about, since IP2 leaves it out round the line.

## IP2 as built (2026-12-27)

A battle of the game's own engine, met in an open map, drawn on the land it was met on, from its first line to its last: `GameEngine.BattlesOnTheLand`, off in every game and turned on by the harness's mode `land` alone (`Modes/Land.cs`; `ld*`).

- **The frame** (`Graphics/BattleFrame.cs`, GPU-free). The battle's own space is the stage's own, not a new one: the two on the stage's line about the stage's middle, as near to one another as the land has them, at the platforms' height. So what a recipe writes along the stage's ways is right without being touched, and given the stage's two places on level ground the frame changes nothing. It turns, sets down and lifts; it scales nothing. Points up to 0.2 m follow the land, from 1.4 m the line between the two; flat marks at the ground are cut into pieces of 0.4 m and bent to it. Bodies, balls, dolls and effects go through the one transform.
- **The guest** (`BattleRenderer.Land.cs`, `IOpenGuest`): shadows, mirror, scene and effects as IP0 had them. New on the interface: `BodyLight` (a battle's weather falls on everybody), `Wash` (a move's light over the land, the trees, the water and the sky by the stage's own numbers, laid between them and the bodies, so no program of the open world changed) and `Clears` (undergrowth left undrawn, nothing taken from the stream).
- **The game's side** (`Core/GameEngine.BattleOnLand.cs`): where the two met is kept with the battle itself, so no other battle can be drawn there; the finder is asked once, as the battle is first drawn. The player is the open field's own rig, stood by their Pokémon and throwing from there; the foe's trainer is drawn there in place of their figure on the map, never beside it. The player's body stays where it was, and the shots print that it did.
- **The camera** is the menu's shot throughout, and one from the side for a tool (`OpenWorld/BattleShots.cs`). The finder asks for these very shots, so what it calls room is room for them. They now go up and down the slope with the line: on a hillside the player's own Pokémon had been under the message box.
- **The place by Paldea's League**: found (`league_front`, facing south; `ld50_05`). The camera stood 0.3 m from the League's solid, which is inside its porch: a building is drawn past its solid. A camera now keeps 1.6 m off a building (`BattleShots.OffAHouse`), in the finder and in the picture alike.
- **What takes its stage still**: doubles, hordes, calls for help, a partner, raids, a Battle Royal, a script's own wild battle (no map knows where that foe stood), a roamer, one on a rod, a sky battle, a star base's boss, a battle in real time, one suspended and taken up again, one watched. Photo mode is refused on the land (IP3).

IP1's survey asked again with these shots (`tools/OpenWorldBake -- battles`; seed 50 with a forenoon's sun, then seed 51): none in 0.7 and 0.7 % of Carpathia's places, 0.1 and 0.1 of the Crown Tundra's, 0.4 and 0.4 of Galar's, 0.0 and 0.0 of the Isle of Armor's, 0.2 and 0.2 of Kitakami's, 0.5 and 0.4 of Paldea's, 0.2 and 0.3 of the Terarium's: hardly more than IP1's table, for the room the camera now keeps off houses.

For the sessions after it:

- **IP3**: the curtain is still there, closing and opening round the land; the battle's director is not asked at all, so critical hits, faints and throws are seen from the menu's shot. The ball thrown at a wild Pokémon flies on the stage's arc, high for seven metres. Won, the Pokémon isn't drawn back into its ball.
- **IP4**: contact moves are a lunge of half the body's height, as told in IP0. The flicker of a body that is hit is still the stage's.
- **IP5 on**: streams are thin over the distance (Flamethrower), as IP0 found.
- **IP11**: a rain or a sandstorm a move calls is the stage's box of streaks over the battle with its light over the land; the land's own puts away at once, not eased. Trick Room's grid is hardly seen from the menu's shot. Dynamax and the Mega Evolutions run through but were not looked at, and the finder was asked for no more room for a giant.
- **IP12**: passers-by and wild Pokémon who would stand in the battle are left out of the picture; whoever is set on the map (`Standing`) the finder already keeps clear of.
- A very large foe (Wailord at 5 m tall) fills the top of the picture and stands behind the boxes: decision 2's upper bound may want to come down, or the camera go further back for it.

## IP3 as built (2026-12-27)

The camera has a director, the ways in and out have no curtain, and photo mode works on the land; all of it behind the same tool's switch (the harness's `land`, `ld60` to `ld78`; `Modes/LandWays.cs`).

- **What is filmed is the stage's director's word, from where is the land's** (`Graphics/LandDirector.cs`, GPU-free). `BattleCamera.Direct` is asked as Classic films, and only its kind and its cue are taken: the attacker, the cut to the target, a critical hit, a send-out, a ball, a faint, a trainer's line. For each there are a few ways round whoever it is of, in the order they are liked, kept to the menu camera's side of the line; each is let down onto the land and the first with four fifths of its way clear and nobody before it is taken (`BattleShots.First`), or the best there is, or the menu's. The camera is moved up to 5 m and cuts further off, by somebody's face or through a wall. An attacker is cut to: its shot is over in a quarter of a second.
- **The regions' manners (plan 45) are not on the land**: Paldea's and Galar's cycles at the menu would fight the player's hand. A question below.
- **The very large** (the user's decision): from 2.4 m on, whole at 3.2 m, the menu's camera goes back until the foe's head is under its own box, up to 11 m, which the finder asks room for with the rest of the shot. Pikachu against Wailord: 9 m. Up to 2.4 m nothing moved.
- **No curtain** (decision 4). The transition itself is the game's own: it takes the frames it always took, makes the battle at its middle and hands the field back at its end; only what is drawn over it is other. So **a battle takes the same time to the frame with the switch on or off**, and the switch can go on being nothing to the rules, a recording or a replay. On the way in the camera swings round the two in 0.9 s while the player and the foe (or its trainer) walk to their places, the finder being asked as the way begins. The models are asked for as the way begins too, but the battle still waits at its middle for any not made yet, as it always did behind the curtain: a species never met yet may hold the picture there for a moment, which no shot can show. On the way out (0.8 s) the player's Pokémon goes back into its ball, or the ball it was caught in comes to the hand, and the player walks back to where they stood as the camera goes home behind them. Where a house stands in the camera's way it is a cut.
- **The band** (a Leader's, the Elite Four's, a Champion's) and a legendary's way play over the land as they were and open on it; whoever has a band is seen face to face until their first Pokémon is out. The foe's trainer walks back to where they stood too. A loss closes to the dark, as does an evolution, and REDUCE MOTION keeps the curtain.
- **Decision 6**: the right stick turns the menu's camera all round the two and up and down, and so do the shoulders at the commands (the move cards have them for the mask and the tale); read by the window, never in a frame the rules are handed. Let go of once the player has chosen. The mouse is the menus' in a battle and turns nothing.
- **Running** is running: the line read, the player goes off past the camera, their Pokémon called back, and the foe looks after them and wanders off. The way out is then a cut, not a swing, since where they stood is half way to the foe.
- **The ball** goes from the hand to the foe in 0.8 s, half a metre over the straight way and no longer over a metre; it lies on the player's side of the foe wherever the camera has gone.
- **Photo mode**: the stage's own view, turned round the middle of the two (or whoever the shot is of), never under the land or in a wall, with its hour, its filter and its pose.

**The finder's survey asked again** with the longer shot (`tools/OpenWorldBake -- battles`, seed 50): none in 0.6 % of Carpathia's places, 0.1 of the Crown Tundra's, 0.6 of Galar's (0.4 before), 0.0 of the Isle of Armor's, 0.3 of Kitakami's, 0.5 of Paldea's, 0.4 of the Terarium's (0.2 before): far under one in fifty.

For the sessions after it:

- **IP4**: the attacker's shot and the cut to its target were made for a lunge on the spot. A body that runs the real way wants a camera that goes with it: a value of `ShotKind` and its ways in `LandDirector.Ways`.
- **IP5 on**: Stomp's foot and Stone Edge's stones, drawn for the stage's camera, look like nothing from the land's close shots; a mark that is a picture and not a burst must be turned to the camera.
- **IP11**: giants are filmed as anyone is, by their size; nobody has looked.
- **IP12**: a mount or a bike is got off at the way's middle, in full view and in one frame. Passers-by in the ground a battle keeps are gone from its first frame and back at its last.
- **IP13**: the wild Pokémon's first line still waits for a press before the ball is thrown, so the ball does not fly while the camera swings (decision 4's words); to have it so the line must be read on by itself, which changes what the rules' clock counts, and belongs with the option.

**Questions for the user**

1. **A rival's band.** Decision 4 names one, but rivals have none in the game: they are met as any trainer is, and on the land with a swing. *Recommended:* leave it so.
2. **The first line of a wild meeting** read on by itself after half a second, so that the ball flies as the camera comes round. *Recommended:* yes, with IP13's option.
3. **The regions' manners at the menu** (Paldea's and Galar's slow cycle of shots). *Recommended:* not on the land; the player's hand has the camera there.

Not looked at: a critical hit, the Elite Four's band, a legendary's way, riding or afloat on the way in, a region but Paldea. Not measured: the frame.

## IP4 as built (2026-12-28, both sittings but for what is listed)

A move on the land is played by a body that goes where it strikes; all of it behind the same tool's switch (the harness's new mode `inplace`, `Modes/InPlace.cs`).

- **The bodies** (`Graphics/BattleActor.cs`, GPU-free): told of a move as its line appears, it sets the user off on one of the seven ways and gives the two bodies at any moment (feet, turn, tip, squash, how deep, and the pose), a pure function of the battle's clock. The struck gives way along the blow and catches itself; nobody flickers. On the land it stands in for the stage's lunge, rush and hop. The effects are aimed at where the bodies are, and the grass parts round them there.
- **Which way** (`Graphics/MoveStaging.cs`): contact is a run, a ballistic or a physical one from afar a throw, one that takes in everybody a call, the rest a shot; some ninety moves by name (`Named`, `Calls`, `Throws`), which is where IP5 to IP10 put what they decide. Max and Z-Moves stand their ground until IP10.
- **The clips** (`PokemonAnimation.Land.cs`): run, crouch, leap, land, brace, dig, heave, reel, for every body plan. **The sculpts from Blender play them without being built again**: their bones carry the names of the skeletons they were sculpted on (`legL`, `hindR`, `seg3`), so the clip is laid over whichever of the file's own is playing. Limbs by other names (some fifty kinds over the 2,445 files: `trooper`, `bead`, `lowArm`) go with what they hang from.
- **The lead** (`BattleEngine.MoveLead`, `BattleEngine.Land.cs`): the line stands in the box and what it shows and what lands with it come 0 to 1.3 s later, together. It goes by the line's length, the two heights and the move alone. A press meanwhile is kept, and the line goes on as the blow lands. The hold ends at the blow, not when the body is home: a move that follows sooner waits for whoever is late. There is no option of a battle's speed beside SPEED UP, which shortens it as it does everything.
- **What the land does back** (`Graphics/LandTouch.cs`, `LandSolids.cs`): six grounds; marks, dust, blades, spray, stones that roll down the slope, clods, cracks, rings, a wind, leaves out of the trees near, and the wave over the land itself, which takes the place of the recipe's little one. Gone in 20 s.
- **The camera** goes with whoever goes there (`ShotKind.Chase`) and looks over the whole line for what comes over it (`Wide`). The stage's signature punch is not taken there, a critical hit's is.
- **Streams** have two to three times their pieces on the land (`FxPlaces.Fuller`; 1 on every stage), IP0's fault mended for the family.
- **The checks** (`Graphics/LandChecks.cs`): the damage lands with the blow, the runner is there, nobody jumps, nothing under the ground or left over it, the pieces under 533, whoever is filmed in the picture.

What is left of it, for the batches:

- **Several blows** (Fury Attack, Double Kick, Surging Strikes) are one act: the rules land them at one moment.
- **Reach** (Vine Whip, Power Whip, tentacles) runs up to its foe as any contact move does.
- **One strike for all**: a bite, a punch, a kick and a tail are the one physical clip of the stage. IP5 wants a blow by limb.
- **Signature moves** (Outrage, Dragon Darts, Flower Trick, Make It Rain) are not staged by hand yet; IP0's prototype has five of them to take over.
- **Fainting** still ends with the stage's sinking into the ground, after it went down on its slope.
- **Fly and Dig over two turns** go up and under with the stage's own leaving, and come back by the act's (seen: Dig and Bounce on their second turn, Dig by a foe in the film). A move aimed at whoever is under the ground goes to the empty place and misses there.
- **A bird that stands on the ground** (Staraptor) goes there with its wings folded: its sculpt's bones are turned, but a folded wing hardly opens by it.
- **Looks for the batches**: Dig's own brown clods on water, Bounce's burst of stars after the blow. Stones as large as Rock Slide's hide a small foe's legs.
- **IP13**: with the option on, a battle's clock is longer than with it off, so a recording must be played back under the option it was made with (recordings keep the options), and a game with no window asks no body and waits nothing: `GameEngine.LetTheBodiesLead` is where that is decided.

Fourteen moves were looked at on the four grounds, one Tackle by eight bodies, the traces and a film of half a minute; the checks held on the last run of each move changed. `demo` (87 shots), `battle` (46) and `dex` for six species with their built models are the same as before the session but for two that differ from run to run by themselves (`23h_battle_info_double`, known; `d01_intro_sweep`, the same in both builds when shot again). Not looked at: a trainer's battle, a very large foe struck, Max and Z-Moves, a switch in the middle (U-turn), any region but Paldea. Not measured: the frame.

**Questions for the user**

1. **How long a run takes** (0.5 to 1.1 s, and a second home while the next line is read). *Recommended:* as it is; SPEED UP shortens it.
2. **Lines wait for the blow**, so nobody can read past a hit before it lands. *Recommended:* yes.

## IP5 as built (2026-12-28): the first hundred and fifty moves

Decision 10's order counted (`inplace` with `INPLACE_PART=order`, into `il_order.txt`): 579 moves are met in the open regions, a zone counting once shared out among its rows, a trainer's Pokémon once each. The batch is its first 150, from Tackle (192) to Dragon Rush (15). Everything is still behind the tool's switch.

- **A batch is a table in a file of its own** (`Graphics/MoveStaging.Batch1.cs`; `LandStage`, `MoveStaging.Stages.cs`): `Batch2` to `Batch6` are declared already and called where they are written, so sessions side by side share no line. A row says a move's way, limb, blows, reach, pose, what it throws and what of its recipe is left out; what it leaves out is what the move's data says.
- **The blow by limb** (`LandBlow`, `PokemonAnimation.Blows.cs`; style guide): eleven, by body plan, with what a body has standing in for what it lacks. The stage's one physical clip is not played on the land, and the stage's picture of the same limb (the great fist of Superpower, a foot, a beak) is left out. A punch and a bite are told by the move's data, so the later batches have those already.
- **Several blows** are several: the user strikes as often as the rules say it landed, each blow with its own burst, sound and share of the HP (`MoveLeadTime.Between`), the foe jolted by each and thrown by the last; Rock Blast and Bullet Seed throw one thing for each. The rules, the log and the order of the lines are what they were. Six moves of one blow are seen to strike three to five times.
- **Reaching over the land** (`ActWay.Lash`): Power Whip's two vines go out from where its user stands. Vine Whip, tentacles and tongues are a row each when their batch comes.
- **On the spot** (`LandPose`): nine poses for the 47 status moves of the batch; Sand Attack scrapes the ground at its foe with its back to it, Tail Whip shows its tail. They keep nobody waiting.
- **Faults of families, mended once**: what a recipe draws about the foe before its runner is there; speed lines running ahead of a runner; strokes laid out across the stage's screen, which on the land were seen edge on; flat pictures of stones, ice and seeds where solid ones fly; cracks in water. Stone Edge is nine blades of rock out of the ground (`Thrown.Spikes`) where it was a row of paper stones, Smack Down one boulder, Rock Throw two stones from the hand, Hurricane a whirlwind that goes over the land, Leaf Storm and Ominous Wind winds full of what they are, a Dive on dry land a pool and not a burrow, and the six who go in their own fire, water or wind wear it all the way (`Wreathed`).
- **The harness** (`INPLACE_BATCH=IP5 INPLACE_BOARDS=1`, `INPLACE_FROM`): seven moves to a sheet, a row to each: three moments on the meadow, the blow on the other three grounds and on the stage. Moves the rules only refuse there (Last Resort, Belch, Sucker Punch, Counter…) are shown by hand.

**The batch**: Tackle, Covet, Crunch, Take Down, Round, Growl, Double-Edge, Earthquake, Stone Edge, Bounce, Rock Slide, Power Gem, Headbutt, Sucker Punch, Leer, Close Combat, Hyper Voice, Agility, Screech, Moonblast, Hydro Pump, Iron Head, Seed Bomb, Scary Face, Shadow Ball, Iron Defense, Bug Buzz, Play Rough, Power Whip, Peck, Psychic, Rock Blast, Discharge, Dive, Slam, Blizzard, Extrasensory, Water Gun, Psybeam, Swords Dance, Hurricane, Ominous Wind, Water Pulse, Muddy Water, Brave Bird, Thrash, Body Slam, Rain Dance, Bubble Beam, Hex, Icicle Crash, Curse, Toxic, Metal Sound, Leech Seed, Confuse Ray, Air Slash, Energy Ball, Bite, Feather Dance, Brick Break, Razor Leaf, Flail, Dig, Endeavor, Stealth Rock, Charm, Future Sight, Razor Shell, Ice Beam, Echoed Voice, Fly, Dazzling Gleam, Defense Curl, Giga Drain, Uproar, Bullet Seed, High Horsepower, Stun Spore, Swagger, Slash, Leaf Blade, Outrage, Calm Mind, Aqua Jet, Last Resort, Foul Play, Aqua Tail, Snarl, Nasty Plot, Boomburst, Recover, Wing Attack, Bug Bite, Horn Leech, Sandstorm, Pound, Sand Attack, Fury Attack, Absorb, Quick Attack, Flare Blitz, U-turn, Superpower, Taunt, Tail Whip, Poison Jab, Solar Beam, Rest, Psych Up, Smack Down, Amnesia, Earth Power, Iron Tail, Steel Wing, Reversal, Hammer Arm, Astonish, Will-O-Wisp, Liquidation, Rock Throw, Fury Cutter, Hone Claws, Safeguard, Cotton Guard, Pluck, Knock Off, Aurora Beam, Flamethrower, Splash, Belch, Dynamic Punch, Fake Tears, Heal Pulse, Flash Cannon, Powder Snow, Snowscape, Night Slash, Psyshock, Leaf Storm, X-Scissor, Fissure, Struggle Bug, Confusion, Yawn, Dragon Pulse, Ice Fang, Dark Pulse, Wave Crash, Dragon Rush.

**The next batch begins with**: Icy Wind, Assurance, Drill Peck, Hypnosis, Explosion, Counter, Giga Impact, Scratch, Sludge Bomb, Double Kick, Stomping Tantrum, Draining Kiss, Phantom Force, String Shot, Lock-On, Mist, Entrainment, Growth, Rapid Spin, Baby-Doll Eyes, Double Team, Zap Cannon, Charge, Petal Dance, Hyper Beam, Roost, Head Smash, Guillotine, Wood Hammer, Light Screen, Tailwind, Final Gambit, Dragon Dance, Ancient Power, Focus Energy, Megahorn, Mud-Slap, Double Shock, Belly Drum, Cross Poison, and goes on down `il_order.txt`; its fewest-met moves are met some eight times.

Left for the batches after it, beside what IP4 left:

- **A foe hit by something that lasts** (Fire Spin, Whirlpool, Wrap): `Funnel` and `Hold` are there for them, and no move of this batch used `Hold`.
- **A bird on the ground** still goes there with its wings folded, and strikes with them hardly opened.
- **Strands** (Aurora Beam, Dragon Pulse) end a little short of the foe at the moment of the blow, as on the stage.
- **Signature moves**: none of the regions' own is among the first 150.
- **Fainting** is still the stage's.
- **Splash** has a pose nobody sees in a battle: the rules' line for it shows no effect at all (on the stage neither), and the log is not this plan's to change.
- **Psybeam** is broad and jagged where it passes near the camera; Fissure is a dark pool on water.

Looked at: every move of the batch on the meadow, the hillside, the snow, the water and the stage, by Lycanroc, Lucario and Floatzel against Mudbray and Psyduck; those mended were shot again. The checks held on the last run of every move. Not looked at: the batch by birds, serpents and floaters, by a foe but in the film, a very large or very small user, any region but Paldea. Not measured: the frame.

**Question for the user**: Close Combat, Thrash, Outrage, Play Rough, Reversal and Flail strike three to five times to the eye while their damage lands with the first blow. *Recommended:* leave it so; the bar then drains while the blows go on.

## IP6 as built (2026-12-28): the second hundred and fifty moves

Ranks 151 to 300 of `il_order.txt`, from Icy Wind (met some fifteen times) to Dream Eater (five). Behind the tool's switch as before. The table is `Graphics/MoveStaging.Batch2.cs`, what it asks beside the first batch's is `LandStage.Batch2.cs`, and the bodies, the land and the effects have files of their own (`BattleActor.Batch2.cs`, `LandTouch.Batch2.cs`, `LandWhirl.cs`, `LandBlast.cs`).

- **Bodies that turn on their way**: Drill Peck and Drill Run turn four times about their own length, whoever stands upright flying at its foe head first; Rapid Spin and Gyro Ball turn four and six times about themselves. All of them go on through the blow and stop facing their foe.
- **A hold that holds** (Submission, Vital Throw, the first moves to use it): the foe is shaken where it stands for as long as it is held, and only then thrown, head over heels. IP5's hold let it fly at the first moment.
- **Through one's own shadow**: Shadow Sneak goes as Phantom Force does, and digs nothing.
- **A whirl that stays about its foe** (`Rooted`: Fire Spin, Sand Tomb), which IP5 left open: half as high again as whoever stands in it. Sand Tomb takes its foe in to nearly half its height and gives it back.
- **Out of the air and out of the ground**: Avalanche is fourteen lumps of snow in their own powder, Ancient Power six stones and Mud-Slap five clods from the hand; Bulldoze ploughs a ridge up to its foe where it was a row of paper stones.
- **A blast** (Explosion, Lava Plume) tears the land open about its user, with a dome of fire or a fountain of lava beside a recipe drawn for a platform, and is filmed over the whole line.
- **A wave has its move's colour** (`WaveTint`): Sludge Wave had been brown mud.
- **On the spot**: four poses more (melt, croon, twirl, flare); Whirlwind and Tailwind raise a wind over the land; the three terrains are laid over the whole field and seen from the side, where half of each had been turned about its user.
- **Left out because the body does it**: Heavy Slam's hexagon, the swirl of the drills, Baby-Doll Eyes' pair of eyes, which hung on its flank, and the row of discs under Wide Guard.
- **The harness**: moves the rules only refuse there, that end the battle or that need a partner are shown by hand (`Modes/InPlaceBatch2.cs`).

**The batch**: Icy Wind, Assurance, Drill Peck, Hypnosis, Explosion, Counter, Giga Impact, Scratch, Sludge Bomb, Double Kick, Stomping Tantrum, Draining Kiss, Phantom Force, String Shot, Lock-On, Mist, Entrainment, Growth, Rapid Spin, Baby-Doll Eyes, Double Team, Zap Cannon, Charge, Petal Dance, Hyper Beam, Roost, Head Smash, Guillotine, Wood Hammer, Light Screen, Tailwind, Final Gambit, Dragon Dance, Ancient Power, Focus Energy, Megahorn, Mud-Slap, Double Shock, Belly Drum, Cross Poison, Dragon Claw, Heavy Slam, Baton Pass, Aura Sphere, Ice Shard, Psycho Shift, Sheer Cold, Gust, Substitute, Overheat, Perish Song, Aerial Ace, Spark, Fire Blast, Mega Drain, Metal Claw, Acid, Shadow Claw, Volt Switch, Inferno, Disarming Voice, Pursuit, Stomp, High Jump Kick, Sweet Scent, Crabhammer, Air Cutter, Submission, Parting Shot, Acid Armor, Life Dew, Bulk Up, Feint, Sky Attack, Ember, Shed Tail, Fire Fang, Payback, Thunder Shock, Sunny Day, Bulldoze, Shell Smash, Grassy Terrain, Helping Hand, Guard Split, Stockpile, Avalanche, Gunk Shot, Protect, Flatter, Gyro Ball, Soak, Sludge Wave, Focus Punch, Sand Tomb, Wide Guard, Torment, Spite, Rock Polish, Misty Terrain, Copycat, Metal Burst, Mirror Coat, Memento, Supersonic, Psycho Cut, Magical Leaf, Ingrain, Glare, Incinerate, Acupressure, Drill Run, Shift Gear, Synthesis, Wish, Mimic, Thunder Wave, Wild Charge, Sing, Aurora Veil, Double Hit, Night Shade, Role Play, Shadow Sneak, Power Trip, Quiver Dance, Surf, Whirlwind, Stored Power, Lava Plume, Lunge, Meteor Mash, Coil, Electric Terrain, Roar, Thunder, Healing Wish, Super Fang, Strength, Mystical Fire, Vital Throw, Poison Powder, Aromatic Mist, Smokescreen, Fire Spin, Retaliate, Fling, Destiny Bond, Aqua Ring, Dream Eater.

**The next batch** (IP8; IP7 has ranks 301 to 450) begins at rank 451: Facade, Fiery Dance, Fire Punch, First Impression, Flip Turn, Magic Powder, Magical Torque, Noxious Torque, Quash, Raging Fury, Shell Trap, Surging Strikes, Tera Starstorm, Terrain Pulse, Wicked Blow, Wicked Torque, Fell Stinger, Vise Grip, Arm Thrust, Water Spout, Forest's Curse, Sludge, Zing Zap, Laser Focus, Snore, and goes on down `il_order.txt`.

Left for the batches after it, beside what IP5 left:

- **Moves whose line shows nothing**: Focus Energy, Destiny Bond, Ingrain and Aqua Ring, as Splash. The rules say their line with no `MoveShown`, so neither the stage nor the land shows the effect and the pose that are there for them; the harness shows them by hand. Substitute has an event of its own, the doll's.
- **Blades and voices that pass their foe** (Air Cutter, Psycho Cut) come out behind it as they do on the stage.
- **Meetings the rules decide** are still theirs: Explosion on the water was never let off against a Psyduck with Damp.
- **Whoever is let go of by Submission is on its feet at once**; nothing here has a clip for getting up.
- A second row of teeth, a jaw or claws painted by a recipe (Super Fang, Crabhammer's three strokes) stands over the limb that strikes, as in IP5's bites.

Looked at: every move of the batch but Substitute on the meadow, the hillside, the snow, the water and the stage, by Lycanroc, Lucario and Floatzel against Mudbray and Psyduck; those mended were shot again, and the checks held on the last run of each. Not looked at: the batch by birds, serpents, floaters or fish, by a very large or very small user, a foe's use of it but in the film, any region but Paldea. Not measured: the frame. After the merge with IP7 eight moves of each batch were shot again and held, and the stage is as it was: `demo`'s 87 shots to the pixel, and `battle`'s 46 but for the two that differ between two runs of one commit.

**Questions for the user**

1. **The four moves whose line shows nothing** (Focus Energy, Destiny Bond, Ingrain, Aqua Ring; and Splash). *Recommended:* let their lines show the move, on the stage as well, in a session of its own: it adds an event to the log and moves the golden battles, and nothing else.
2. **Explosion fills a third of the picture with fire and hides the trainer who stands beside it.** *Recommended:* leave it so; it is over in 0.8 s.

## IP7 as built (2026-12-28): the moves met third, 301 to 450

Built beside IP6 (151 to 300), from the same commit; the order was counted again and is IP5's. The batch runs from Bullet Punch (some five met) to Dual Chop (one): most of its moves are met on a handful of trainers. Everything is still behind the tool's switch. Its table is `Graphics/MoveStaging.Batch3.cs`, its tests `MoveStagesBatch3Tests.cs`, its words to the harness's lists `Modes/InPlaceBatch3.cs`.

- **Rolled up, and as a top** (`Rolls`, `Whirls`): Rollout, Flame Wheel and Aura Wheel turn over whole times on their way, the last two in a wheel of their own fire or sparks round the body; Ice Spinner whirls there, and Revelation Dance is danced before it shoots.
- **Thrown up** (`Lifts`; Waterfall, Dragon Tail), and **seized, lifted and thrown down** (`Toss`; Seismic Toss, Circle Throw, Storm Throw): there the user arrives first, and the blow, with its damage, is the foe's fall. The wait is still worked out from the line, the heights and the move alone. The camera leaves room over whoever goes up.
- **Held** (`LandBlow.Hold`, used here for the first time, and `Keeps`): Wrap, Bind, Jaw Lock, Lick and the two drills keep at their foe, which is pressed and shaken where it stands before it gives way.
- **A shape the body stands for** (`Own`): the paper jaws of the stage's bites, the great feathers of Dual Wingbeat, the snowflake of Ice Spinner are left out where the body does it.
- **Seen from the side** (`Wide`): what passes between the two (Trick, Switcheroo, Skill Swap, Guard Swap, Power Split, Pain Split, Strength Sap), what lies over both (Haze, the rooms), what is laid at the foe's feet (Spikes, Imprison) and what breaks out of its user (Self-Destruct, Night Daze, Parabolic Charge) had been filmed at one end only. Sticky Web lies about the foe here, and Hail and Gravity come down on both (`AtFoe`); on the stage the web still opens under its own user, which looks like an old slip.
- **Two poses more**: *guard* (Block, Endure, Quick Guard, King's Shield, Reflect) and *sway* (Metronome, Tickle, Attract, Play Nice, Tearful Look).
- **Solids**: an apple a metre across for Grav Apple, pins, and stones of lava for Eruption. **A whirlpool** stands about the foe; **a whip of fire** reaches it; Lick has a tongue of its own out of its user's mouth.

**The batch**: Bullet Punch, Play Nice, Frost Breath, Mega Kick, Gastro Acid, Harden, Endure, Twin Beam, Spit Up, Clangorous Soul, Ice Hammer, Horn Drill, Fury Swipes, Fairy Wind, Venom Drench, Venoshock, Worry Seed, Defog, Brutal Swing, Skill Swap, Infestation, Leech Life, Jaw Lock, Teleport, Spikes, Flame Wheel, Petal Blizzard, Tri Attack, Throat Chop, Dragon Breath, Aqua Cutter, Fillet Away, Brine, Fake Out, Poison Fang, Trick, Horn Attack, Eerie Impulse, Hyper Drill, Shock Wave, Triple Dive, Switcheroo, Howl, Low Kick, Freeze-Dry, Rollout, Zen Headbutt, Sticky Web, Swallow, Wrap, Charge Beam, Guard Swap, Leafage, Thunderbolt, Lick, Heat Crash, Hail, Branch Poke, Wonder Room, Low Sweep, Mean Look, Beat Up, Flame Charge, Grav Apple, Gravity, Ice Spinner, Overdrive, Skitter Smack, Electro Ball, Haze, Weather Ball, Nuzzle, Tickle, Work Up, Rock Tomb, Magic Room, Mud Shot, Bind, Topsy-Turvy, Pain Split, Pin Missile, Minimize, Simple Beam, Spore, Teeter Dance, Aura Wheel, Cotton Spore, Autotomize, Noble Roar, Revelation Dance, Quick Guard, Ice Punch, Reflect, Swift, Stuff Cheeks, Block, Psychic Fangs, Detect, Extreme Speed, Blaze Kick, Collision Course, Delta Horn, Electro Drift, King's Shield, Milk Drink, Rock Smash, Seismic Toss, Strength Sap, Tail Slap, Disable, Imprison, Crush Claw, Clear Smog, Sweet Kiss, Moonlight, Present, Metronome, Circle Throw, Icicle Spear, Whirlpool, False Swipe, Attract, Waterfall, Aromatherapy, Power Split, Heat Wave, Bonemerang, Power Trick, Dragon Tail, Eruption, Encore, Parabolic Charge, Fire Lash, Acrobatics, Dual Wingbeat, Revenge, Storm Throw, Soft-Boiled, Withdraw, Trick-or-Treat, Attack Order, Defend Order, Night Daze, Tearful Look, Axe Kick, Self-Destruct, Blazing Torque, Combat Torque, Cross Chop, Dual Chop.

Left for the batches after it, beside what IP4 and IP5 left:

- **Foes held for turns** (Wrap, Whirlpool, Infestation): what goes on after the move's own moment is the stage's (IP11).
- **Haze and Minimize** show no effect at all in a battle, as Splash (the rules' lines for them carry none; on the stage neither). Theirs were looked at by hand.
- **IP5's bites** (Crunch, Bite, Bug Bite, Ice Fang) still show the stage's paper jaws: one word (`Own = FxShape.Fang`) in its table would leave them out as here.
- **Frost Breath, Dragon Breath, Night Daze** pass large before the camera at the foe, as Psybeam does.
- **Two words for one thing since the merge with IP6**: IP6's `Whole` and this batch's `Wide` are both read as `Across` (seen from the side), and differ in one: a `Whole` effect on one's own side is turned about nobody, a `Wide` one about its user. IP6's `Without` is a list of what `Own` is one of. `Tosses` (IP6: over in the air once let go) is not `Toss` (seconds aloft before the blow).

Looked at: every move of the batch on the meadow, the hillside, the snow, the water and the stage, by Lycanroc, Lucario and Floatzel against Mudbray and Psyduck, the ten electric ones against a Lechonk; those mended were shot again. Every check held on the last run of each. Thirty or so that the rules refuse there were shown by hand, without their real line. `demo` (87 shots) and `battle` (46) were shot before and after: `demo` is the same to the pixel; two of `battle`, the known `23h_battle_info_double` and `60_trainer_intro_start`, differ between two runs of the commit before by as much. Not looked at: the batch by birds, serpents and floaters, by a foe but in the film, a very large or very small user, a throw of somebody much larger, any region but Paldea. Not measured: the frame.

**Questions for the user**

1. **Seismic Toss makes the lines wait a second longer** than a run does (1.05 s; the two other throws 0.6), since its damage is the fall. *Recommended:* yes.
2. **IP5's four bites without the paper jaws**, as this batch's. *Recommended:* yes.

## IP8 as built (2027-01-02): the last of the moves the regions meet, 451 to 579

Ranks 451 to 579 of `il_order.txt`, from Facade to Permafrost Lance: the 129 left that any open region meets, each once or hardly ever. Seventy-one of them are this game's own, learned past level 100, and have their type's template for a recipe: there the body and the land have to say what the move is. Behind the tool's switch as before. The table is `Graphics/MoveStaging.Batch4.cs`, its words `LandStage.Batch4.cs`, its bodies and its ground `BattleActor.Batch4.cs` and `LandTouch.Batch4.cs`, what it sends over the land `LandLances.cs`, its tests `MoveStagesBatch4Tests.cs`, its words to the harness's lists `Modes/InPlaceBatch4.cs`.

- **Seven lances** (`Lance`; Arc, Venom, Pyre, Magnet, Crystal, Permafrost, Sap): a spear longer than its user is tall grows in the hand, flies and stands in the foe for half a second: solid of crystal, ice or horn, a shaft of light for the other four. The template had sent a beam or a few paper stones.
- **An anchor on its chain** (`Anchor`; Anchor Shot) flies as a lance does and is fast in its foe; the stage's stood flat over it, its chain across the camera.
- **Taken home** (`Drains`; Soul Siphon, Caustic Drain, Sap Lance, Dew Kiss): motes go back from the foe to its user. **Poured down** (`Pours`; Ion Cascade, Starlight Chorus): a sheet of sparks, or of stars, out of the air.
- **Roots** (`Roots`; Root Snare): seven come up out of the ground about the foe and close over it.
- **A low cloud** (`Veils`; Dust Veil, Dread Aura, Grave Chill, Corrosive Haze, Hoarfrost, Whiteout Gale) rolls over the ground to the foe in place of the template's rings and beam; Haze and Hoarfrost leave the ground wet and white (`Lays`).
- **The ground opens**: a line from the one to the other with both its lips thrown up (`Rifts`, Fault Line), molten rock under the foe (`Vents`, Magma Vein), cracks where a heavy blow lands (`Cracks`: Mountain Breaker, Forge Hammer, Titan Tackle, Glacier Ram, Serpent Crash, Tectonic Rend, Zenith Plunge, Boulder Crush).
- **Stones**: one boulder hurled (Rock Wrecker), one brought down (`Rains`, Boulder Crush), each breaking on its foe (`Breaks`), seven that come down burning (`Burning`, Skyfall Stone); rivets for Rivet Shot, spines for Poison Sting.
- **Waves**: Abyssal Current's is nearly black, Miasma Torrent's is the purple of Sludge Wave. Maelstrom Crash takes its foe into a whirl as it gets there.
- **Zenith Plunge** goes 2 m higher than any other leap, and the camera further back for it (`Soars`).
- **Two poses**: *rise* (Cosmic Power, Updraft) and *plant* (Shore Up, Alloy Plating, Centered Stance, Monolith Pose).
- **Wrapped on the way** in more types: bubbles of poison, wisps of the dark, stars of Fairy.
- **Left out because the body does it**: Vise Grip's two bars of teeth, Fell Stinger's stings that flew ahead of it.
- Darting Sting is among the moves that are there before anybody has seen them set off, as Snapstep and Voltstep were.

**The batch**: Facade, Fiery Dance, Fire Punch, First Impression, Flip Turn, Magic Powder, Magical Torque, Noxious Torque, Quash, Raging Fury, Shell Trap, Surging Strikes, Tera Starstorm, Terrain Pulse, Wicked Blow, Wicked Torque, Fell Stinger, Vise Grip, Arm Thrust, Water Spout, Forest's Curse, Sludge, Zing Zap, Laser Focus, Snore, Sleep Powder, Cosmic Power, Transform, Psychic Terrain, Toxic Spikes, Purify, Slack Off, After You, Population Bomb, Rock Wrecker, Rage Powder, Follow Me, Breaking Swipe, Shore Up, Head Charge, Toxic Thread, Confide, Gear Grind, Pay Day, Poison Sting, Electroweb, Riptide Slam, Acid Spray, Burn Up, Power Swap, Tidal Ward, Poison Tail, Forge Hammer, Rivet Shot, Clairvoyance, Dust Veil, Crescent Kick, Dread Aura, Magic Coat, Solar Blade, Anchor Shot, Lovely Kiss, Thief, Rally Cry, Fault Line, Snapstep, Abyssal Current, Grave Chill, Astral Pulse, Moonlit Grace, Overcharge, Rending Fang, Corrosive Haze, Alloy Plating, Voltstep, Centered Stance, Titan Tackle, Soul Siphon, Mountain Breaker, Starlight Chorus, Mindbreak Wave, Hoarfrost, Kindle, Arc Lance, Pilfer Strike, Instruct, Phantom Lantern, Mind Blade, Maelstrom Crash, Spectral Claw, Miasma Torrent, Caustic Drain, Wyrm Dance, Glacier Ram, Ion Cascade, Tectonic Rend, Mega Punch, Venom Lance, Boulder Crush, Darting Sting, Updraft, Zenith Plunge, Sap Lance, Mandible Crush, Sketch, Magma Vein, Sunforge Blast, Dew Kiss, Umbral Pulse, Whiteout Gale, Monolith Pose, Root Snare, Molt Renewal, Cinder Stomp, Fey Strike, Scale Rend, Verdant Renewal, Pyre Lance, Swarm Chorus, Resonant Hymn, Jet Stream, Serpent Crash, Thornlash, Magnet Lance, Skyfall Stone, Talon Dive, Wyrmflare, Crystal Lance, Permafrost Lance.

No open region meets any other move: what is left is IP9's.

Left for the batches after it, beside what IP5 to IP7 left:

- **The three torques** ride in the recipe's own great wheel, which stands about the two at the blow, as IP7's two do.
- **Facade's and Mega Punch's stars** hide the blow for a tenth of a second, as on the stage.
- **Poison Tail's and Breaking Swipe's arcs** are the stage's, drawn on the far side of the foe while the tail comes from the near one.
- **Transform** is seen from the side, the whole line, with its user small in it; the shape it takes comes after its act, as on the stage.
- **The clouds** pass before the foe's feet and are gone within the pose: none of them lies there for the turns its lowered stat lasts (the rules have nothing of the kind to show).

Looked at: every move of the batch on the meadow, the hillside, the snow, the water and the stage, by Lycanroc, Lucario and Floatzel against Mudbray and Psyduck, the five electric ones against a Lechonk as well; those mended were shot again, and the checks held on the last run of each. Seventeen that the rules refuse there, or whose line shows nothing, were shown by hand, without their real line. `demo`'s 87 shots and `battle`'s 46 were shot before and after: `demo` is the same to the pixel, and `battle` but for `23h_battle_info_double`, which differs as much between two runs of the commit before; `60_trainer_intro_start`, which IP7 found to do so too, differed in one run of two. ContentCheck finds its three old Land findings and nothing else. Not looked at: the batch by birds, serpents, floaters or fish, by a very large or very small user, a foe's use of it, a film, any region but Paldea. Not measured: the frame. Its tests are written and compile; none has been run.

**Question for the user**: the lances, the boulder that breaks and the low clouds are the land's alone, and on the stage these seventy-one moves of our own still play their type's template. *Recommended:* leave the stage as it is until the land is in the game, and then see whether anybody misses them there.

## IP9 as built (2027-01-02): the first half of the moves nobody there knows

Built beside IP8 (ranks 451 to 579), from the same commit. The order was counted again and is IP5's: 579 moves. Of the game's moves 347 are none of them and no Max, G-Max or Z-Move; this batch is **the first 174 of those by number: from Karate Chop (2) to Light of Ruin (617)**. **IP10 begins at Origin Pulse (618)** and has the other 173, to Banner Howl (3107), beside the Max, G-Max and Z-Moves. Behind the tool's switch as before. The table is `Graphics/MoveStaging.Batch5.cs`; what it asks is in `LandStage.Batch5.cs`, `BattleActor.Batch5.cs`, `LandTouch.Batch5.cs` and `LandSolids.Batch5.cs`; its tests `MoveStagesBatch5Tests.cs`, its words to the harness `Modes/InPlaceBatch5.cs`.

- **Hurled over the land** (`Hurls`): solids of a move's own, out of the hand, along the ground or out of the sky: an egg, a berry, balls of steel, a ball of ice that rolls there, arrows of earth and diamonds that stand in the ground, burning stones, a block of ice. Their shapes are numbers 13 to 18 of `LandSolids` (9 to 12 are free).
- **The land torn open at the foe** (`Crater`), and **out of the ground under it** (`Heaves`: the pledges, Steam Eruption, Frenzy Plant, Land's Wrath), where the effect stays in the ground while its foe goes up.
- **Tripped** (Grass Knot), **held in the air** (Telekinesis), **risen** (Magnet Rise), **three furrows turned up** (Rototiller). Thousand Waves is a wave of sand.
- **Signature moves by hand**: Draco Meteor, Blast Burn, Frenzy Plant, Volt Tackle, V-create, Bolt Strike, Freeze Shock, Diamond Storm, Thousand Arrows, Thousand Waves, Land's Wrath, Steam Eruption, Magma Storm, Shadow Force and Judgment each do something to the land of their own.
- **Broad beams from the side** (Hydro Cannon, Aeroblast, Roar of Time, Light of Ruin, ten in all): the fault IP5 and IP7 left in Psybeam and the breaths, mended for these with one word (`Wide`), which would mend those too.
- **The harness**: `INPLACE_QUICK=1` plays a batch on the Low preset with every third frame drawn. Three sessions shared the card, and it was full: sheets of this batch are from it.

**The batch**: Karate Chop, Double Slap, Comet Punch, Thunder Punch, Razor Wind, Cut, Vine Whip, Jump Kick, Rolling Kick, Twineedle, Sonic Boom, Dragon Rage, Meditate, Rage, Barrier, Bide, Mirror Move, Egg Bomb, Smog, Bone Club, Clamp, Skull Bash, Spike Cannon, Constrict, Kinesis, Poison Gas, Barrage, Bubble, Dizzy Punch, Flash, Psywave, Hyper Fang, Sharpen, Conversion, Struggle, Triple Kick, Spider Web, Mind Reader, Nightmare, Conversion 2, Aeroblast, Mach Punch, Feint Attack, Octazooka, Foresight, Bone Rush, Sleep Talk, Heal Bell, Return, Frustration, Sacred Fire, Magnitude, Morning Sun, Hidden Power, Twister, Smelling Salts, Nature Power, Assist, Recycle, Refresh, Grudge, Snatch, Secret Power, Camouflage, Tail Glow, Luster Purge, Mist Ball, Mud Sport, Ice Ball, Needle Arm, Blast Burn, Hydro Cannon, Odor Sleuth, Silver Wind, Grass Whistle, Signal Beam, Shadow Punch, Sky Uppercut, Frenzy Plant, Volt Tackle, Water Sport, Doom Desire, Psycho Boost, Miracle Eye, Wake-Up Slap, Natural Gift, Embargo, Trump Card, Heal Block, Wring Out, Lucky Chant, Me First, Punishment, Heart Swap, Magnet Rise, Force Palm, Drain Punch, Vacuum Wave, Focus Blast, Thunder Fang, Mud Bomb, Mirror Shot, Rock Climb, Trick Room, Draco Meteor, Magnet Bomb, Captivate, Grass Knot, Chatter, Judgment, Heal Order, Roar of Time, Spacial Rend, Lunar Dance, Crush Grip, Magma Storm, Dark Void, Seed Flare, Shadow Force, Telekinesis, Flame Burst, Synchronoise, Chip Away, Ally Switch, Scald, Sky Drop, Reflect Type, Bestow, Water Pledge, Fire Pledge, Grass Pledge, Heart Stamp, Sacred Sword, Leaf Tornado, Steamroller, Psystrike, Searing Shot, Techno Blast, Relic Song, Secret Sword, Glaciate, Bolt Strike, Blue Flare, Freeze Shock, Ice Burn, V-create, Fusion Flare, Fusion Bolt, Flying Press, Mat Block, Rototiller, Ion Deluge, Crafty Shield, Flower Shield, Electrify, Fairy Lock, Diamond Storm, Steam Eruption, Hyperspace Hole, Water Shuriken, Spiky Shield, Powder, Geomancy, Magnetic Flux, Happy Hour, Celebrate, Hold Hands, Hold Back, Power-Up Punch, Oblivion Wing, Thousand Arrows, Thousand Waves, Land's Wrath, Light of Ruin.

Left for the batches after it, beside what IP4 to IP7 left:

- **Four moves more whose line shows nothing** (Grudge, Mud Sport, Water Sport, Magnet Rise), as Splash and IP6's four: the harness shows them by hand.
- **Sky Drop** comes down on its foe as Fly does; the turn before, in which it carries it up, is the stage's own leaving.
- **Beams that set off as their blow lands** (Light of Ruin) are at the foe a tenth of a second after it: their recipe has it so, and a stage doesn't show it.
- **Doom Desire's strike**, turns later, is the stage's (IP11).

Looked at: every move of the batch on the meadow, the hillside, the snow, the water and the stage, by Lycanroc, Lucario and Floatzel against Mudbray and Psyduck, the electric ones against a Lechonk; those mended were shot again, and then the whole batch once more with every frame held to the checks, and every check held. Some forty that the rules refuse there were shown by hand, without their real line. `demo` (87 shots) and `battle` (46) are the same to the pixel as before the session. Not looked at: the batch by birds, serpents, floaters or fish, by a foe, by a very large or very small user, any region but Paldea, a film. Not measured: the frame.

**Question for the user**: none of its own; the moves whose line shows nothing are IP6's first question, and four more wait for its answer.

## IP10 as built (2027-01-02): the last moves, and every Z-Move, Max Move and G-Max Move

Built beside IP11 from IP9's merge. The batch is **the 173 moves IP9 left, from Origin Pulse (618) to Banner Howl (3107), and the 89 of another kind: 36 Z-Moves, 20 Max Moves, 33 G-Max Moves**. With it every move of the game has a row. Behind the tool's switch as before. The table is `Graphics/MoveStaging.Batch6.cs` (the standard moves, then `ZMoves`, then `MaxMoves`); what it asks is in `LandStage.Batch6.cs`, `BattleActor.Batch6.cs`, `LandTouch.Batch6.cs`, `LandSolids.Batch6.cs` and `LandWonders.cs`; its tests `MoveStagesBatch6Tests.cs`, its words to the harness `Modes/InPlaceBatch6.cs`.

- **A Max or a Z-Move goes by its row** where `MoveStaging.WayOf` had them all stand their ground. The stage's set piece is played with it. Whoever uses a Max Move is a giant and is sent nowhere; a Z-Move's user goes itself where the move is a charge. A type's Z-Move and Max Move take their category from the move they were made of, so a row never asks it.
- **Weapons in the hand** (`Wields`): a sword, a hammer, a club, swung with the blow. **Volleys** (`Flies`): arrows, spines, scales, blades, and Dragon Darts' two small dragons, one to each blow. **Blades out of the ground** in a row to the foe (`Ranks`): rock, ice, steel.
- **A ball as large as somebody** (`Ball`), **a column** (`Spouts`), **a dome** (`Dome`), **dragons of light** (`Dragons`), **a foe battered in the air** (`Batters`).
- **Shapes of solids**: 9 to 12 and 28 to 32 (sword, hammer, club, dart, coin, steel blade, star, scale, ice blade); `LandSolids.Shapes` is 33.
- **Left out because the body or a solid does it**: Behemoth Blade's, Mighty Cleave's and Glaive Rush's swords, which stood upright over the foe, Gigaton Hammer's badge, Dragon Hammer's block, the axe's and the cudgel's handles that stood in the grass, the leek of Meteor Assault that flew past.
- **The harness**: a move shown by hand plays its Z or Max set piece; each of those has a battle of its own; `SHOTS_TIME_LIMIT` must be raised for a whole batch (half an hour otherwise).

**The batch**: Origin Pulse, Precipice Blades, Dragon Ascent, Hyperspace Fury, Baneful Bunker, Spirit Shackle, Darkest Lariat, Sparkling Aria, Floral Healing, Spotlight, Gear Up, Pollen Puff, Speed Swap, Smart Strike, Core Enforcer, Trop Kick, Beak Blast, Clanging Scales, Dragon Hammer, Fleur Cannon, Shadow Bone, Accelerock, Prismatic Laser, Spectral Thief, Sunsteel Strike, Moongeist Beam, Nature's Madness, Multi-Attack, Mind Blown, Plasma Fists, Photon Geyser, Zippy Zap, Splishy Splash, Floaty Fall, Pika Papow, Bouncy Bubble, Buzzy Buzz, Sizzly Slide, Glitzy Glow, Baddy Bad, Sappy Seed, Freezy Frost, Sparkly Swirl, Veevee Volley, Double Iron Bash, Dynamax Cannon, Snipe Shot, No Retreat, Tar Shot, Dragon Darts, Teatime, Octolock, Bolt Beak, Fishious Rend, Court Change, Body Press, Decorate, Drum Beating, Snap Trap, Pyro Ball, Behemoth Blade, Behemoth Bash, Apple Acid, Spirit Break, Strange Steam, Obstruct, False Surrender, Meteor Assault, Eternabeam, Steel Beam, Expanding Force, Steel Roller, Scale Shot, Meteor Beam, Shell Side Arm, Misty Explosion, Grassy Glide, Rising Voltage, Burning Jealousy, Lash Out, Poltergeist, Corrosive Gas, Coaching, Triple Axel, Scorching Sands, Jungle Healing, Thunder Cage, Dragon Energy, Freezing Glare, Fiery Wrath, Thunderous Kick, Glacial Lance, Astral Barrage, Eerie Spell, Dire Claw, Psyshield Bash, Power Shift, Stone Axe, Springtide Storm, Mystical Power, Chloroblast, Mountain Gale, Victory Dance, Headlong Rush, Barb Barrage, Esper Wing, Bitter Malice, Shelter, Triple Arrows, Infernal Parade, Ceaseless Edge, Bleakwind Storm, Wildbolt Storm, Sandsear Storm, Lunar Blessing, Take Heart, Tera Blast, Silk Trap, Last Respects, Lumina Crash, Order Up, Jet Punch, Spicy Extract, Spin Out, Glaive Rush, Revival Blessing, Salt Cure, Mortal Spin, Doodle, Kowtow Cleave, Flower Trick, Torch Song, Aqua Step, Raging Bull, Make It Rain, Psyblade, Hydro Steam, Ruination, Chilly Reception, Tidy Up, Pounce, Trailblaze, Chilling Water, Rage Fist, Armor Cannon, Bitter Blade, Gigaton Hammer, Comeuppance, Blood Moon, Matcha Gotcha, Syrup Bomb, Ivy Cudgel, Electro Shot, Fickle Beam, Burning Bulwark, Thunderclap, Mighty Cleave, Tachyon Cutter, Hard Press, Dragon Cheer, Alluring Voice, Temper Flare, Supercell Slam, Psychic Noise, Upper Hand, Malignant Chain, Ki Burst, Codru's Ambush, Smith's Hammer, Sun Seizure, Moon Howl, Hailstorm Rider, Banner Howl; and every Z-Move, Max Move and G-Max Move.

Left, for IP11 and after:

- **A giant's own Max Move** has not been seen: the harness's user is its own size. What comes down does so from 6 to 7 m over the foe and what is hurled leaves from over its user's head, so with IP11's giants the two are to be looked at together; the thin red line of a Max Move's crossing is as wide as its user is tall.
- **What a move leaves behind it** (Ceaseless Edge's splinters, Salt Cure, G-Max Wildfire's fire over four turns, a Max Move's weather) is the stage's or IP11's.
- **Sinister Arrow Raid's arrows** are Thousand Arrows' brown ones with wisps behind them.
- **Blows by several** (Triple Axel, Dragon Darts, Tachyon Cutter) play their recipe once, with the first.

Looked at: every move of the batch on the meadow, the hillside, the snow, the water and the stage, by Lycanroc, Lucario and Floatzel against Mudbray and Psyduck, nineteen electric ones against a Lechonk; those mended were shot again. The checks held on the last run of each. The one exception is a rule: Misty Explosion in the water, where the Psyduck's Damp keeps it from going off. Release build 0 errors, ContentCheck with its three old Land findings, `demo` and `battle` the same as before the batch but for `23h_battle_info_double`, which differs from run to run. Not looked at: the batch by birds, serpents, floaters or fish, by a foe, by a giant or a very small user, any region but Paldea, a film. Not measured: the frame. Its tests are written and compile; none has been run.

**Question for the user**: none of its own.

## IP11 as built (2027-01-02): what lasts and what is giant

Built beside IP10, from the same commit, in files of its own (`LandField`, `LandRelics`, `LandGiants`, `LandDirector.Giants`, `LandTouch.Last`, `BattleActor.Giants`, `BattleRenderer.LandLast`, `OpenRenderer.Guest`); what it changed in the shared ones is a line here and there, each marked IP11. Still behind the tool's switch. The numbers are the style guide's, "What lasts on the land" and "Giants on the land". No event was added to the battle's log, and no rule, save, hash or recording hears of any of it.

**What the shots before it showed** (the harness's new `landlast`): the stage's looks are hairs of light round a bare platform, and in grass half a metre high they were gone. Spikes, the web, Tailwind, Trick Room, Gravity, both later rooms and all four terrains could hardly be told from nothing; a called rain was a handful of streaks; a giant was 1.25 times its size, less than a metre for the small ones, with no call and no ball; a Mega Evolution and a hold were a speck seven metres off.

**What was built**

- **The field** is drawn by `LandField`, a look of its own for the land for each of the side's, the field's and the place's conditions, told by the same views the stage's are. What is hard is solid and throws a shadow (`LandRelics`). The stage's `BattleFieldFx` is untouched and is no longer asked on the land.
- **A weather a move calls** falls out of the open world's own sky: the guest says which and how much (`IOpenGuest.Called`), and how much of the land's own there still is (`OwnWeather`). The land's own now goes over a second, and comes back on the way out.
- **Giants** of 12 to 18 m that grow back from the line, behind their trainer, as large as there is room for (`LandGiants.Fit`); the finder prefers a line with room behind whoever may grow (`BattleAsk.OwnMayGrow`, `FoeMayGrow`, a cost and never a refusal), so `MoreRoom` is not asked for and the line stays as long as it was. Whoever strikes one runs on to its feet; **how long the line waits goes by its own size**, so a game with no window waits the same.
- **The trainer's call**, the swollen ball and the throw, on the land; the cracks, the dust and the storm over the giant's head.
- **The camera** low and looking up where there is a giant, holding the giant, the player and whoever is small, and going round or up until no wall is before them; and close on whoever Mega Evolves, Terastallizes or is held at a turn's end.
- **Doom Desire** tears the ground where it lands, two turns on, and Future Sight presses it. **A foe held** is whirled about, pressed and shaken again at each bite.

**What was not built, and why**

- **A whirl that goes on between the turns** about somebody held: no event says when a hold ends, and none was to be added. It is seen each time it bites.
- **Trees are not felled by a giant**: it stands among them, as they are the map's.
- **A giant against a large foe met with no band in the bag**: the finder asks as the two meet, so a Dynamax that comes any other way takes the room there is.
- **Afloat** a giant near a shore stands on the bank behind its trainer, and the trainer who calls is a head over the water, half under the message box.
- **A snowstorm's flakes** near the lens are the open world's own squares, as they are out walking.

**Looked at** on a meadow, a hillside, the snow and the water (the giants, a side's and the field's), the rest on the meadow. **Not run**: any test (`LandLastTests` is written and compiles), the baker's `battles` (a battle with nobody who may grow is asked as it was), any timing.

**For IP12**: two giants a side, or a raid's, have no place of their own yet: `LandGiants.MiddleOf` is the single battle's. **For whoever merges IP10**: its Max Moves fire from a giant at `places`, which stand where the giant does; a Max Move's blow on a small foe is unchanged.

**For the user**: are 12 to 18 m right, or are they to be larger still? At 18 m the camera stands some forty metres off at the menu, and the one who fights it is small in the picture.

## IP12 as built (2027-01-02): every battle of the regions

Everything met in an open map in turns now has the land, but for what is listed. Still behind the tool's switch; no event of the log, nothing under `Update`, the save, the hash or a recording hears of it. The numbers are the style guide's ("Several on a side", "A giant's Max Move", "Onlookers").

- **Several on a side** (doubles, two trainers, a partner, hordes, calls for help, triples, a crystal's raid). **A move between two of them is played as the move between two alone.** Each two that face one another or trade a move have a `LandPair` of their own: a line, a `BattleFrame`, a `BattleActor`, a `LandTouch` and the effects' places. So everything IP4 to IP11 wrote by side runs there unchanged, all nine hundred moves, and the picture is put together in the world. One against one is a single pair, which is the battle's own frame and bodies: 20 of 23 shots of `land` (`wild`, `change`, `ways`) came out the same to the pixel; the other three differ by the onlookers and by a send-out's wider shot, both below. `demo` (87 shots) and `battle` (46) didn't move at all.
- **Where they stand**: `OpenWorld/BattleRows.cs`, by their heights alone. The finder is asked for the rows (`BattleAsk.OwnRow`, `FoeRow`), widens its line by them, gives everybody a spot (`BattlePlace.Owns`, `Foes`, `Partner`, `FoeSecond`) and asks for the menu's shot that has them all in it (`BattleShots.MenuOfMany`).
- **The ways in and out** have no curtain for these either: each walks to their own place.
- **A script's wild battle** is met where that Pokémon stands on the map, or four steps before the player. A Titan keeps the size it has there (Orthworm had shrunk from 5 m to 2.5).
- **A roamer and one fought by LET'S GO's refusal** are met where they stood.
- **Onlookers** (`Graphics/LandOnlookers.cs`): who would stand in it draws back to its edge, where IP3 had them gone in a frame, and whoever is near turns to look.
- **A mount** got off waits behind the foe on the side the camera isn't; getting off is still one frame.
- **IP10 and IP11 seen together**: a giant's Max Move crossed the land as a thread and burst as a speck forty metres from the camera. It is now seen landing from behind whoever it lands on, the giant over them, as large as it was thrown. Fourteen of them were looked at, seven G-Max among them.
- **Two giants on a side** stand side by side (`LandGiant.Aside`).
- **A send-out's shot** had the legs of a trainer and a small ball: whoever throws is whole in it now, in singles too.

**The harness**: the mode `landevery` (`Modes/LandEvery.cs`; `EVERY_PART=max|wilds|trainers|script|raid|onlookers|met|giants`), with checks of its own. The baker's `battles` takes `--two` and `--horde`.

**How often several have no place** (`battles --places 2000 --seed 50 --sun`, two thousand a map; alone, then `--two`, then `--horde`):

| Map | One against one | Two against two | One against five |
|---|---|---|---|
| Carpathia | 0.4 % | 0.6 % | 1.8 % |
| Crown Tundra | 0.0 | 0.0 | 1.7 |
| Galar | 0.8 | 1.2 | 2.9 |
| Isle of Armor | 0.0 | 0.0 | 1.2 |
| Kitakami | 0.1 | 0.5 | 5.0 |
| Paldea | 0.4 | 0.5 | 2.0 |
| Terarium | 0.3 | 0.3 | 1.8 |

A double keeps decision 7's one in fifty everywhere. A horde doesn't in Galar and Kitakami (streets and ledges), and has its stage there; none is met in an open region today.

**What keeps its stage**: one on a rod (the player stands on land and the Pokémon is in the water: no line has both), a Max den's raid, a sky battle, a star base's boss, rotation battles and Battle Royals (none is met outdoors), a battle suspended and taken up again, one watched.

**Not looked at**: several on a side on a slope, in the snow or afloat; a tag battle through its own script (Mossui's two); a triple; a switch in the middle of a double; photo mode with several; any region but Paldea. **Not measured**: the frame, with five foes or four giants. **Not run**: any test (`LandManyTests`; `BattleOnLandTests`' rule of which battles stand there is turned round).

**For IP13**: what decides is `GameEngine.CanStandOnTheLand` and the two calls of `MeetingOnTheLand` in `GameEngine.Battles.cs`, which return at once with the switch off. Hordes and calls for help are met in no open region today, so the bot won't meet them. The bot's battles of several wait longer: each move waits for the blow before it. A curtain stands over nothing of these but a band and a loss.

**Question for the user**: should a Max den's raid stand on the land too? It would work as a crystal's does, the boss a giant of 12 to 18 m in the open. *Recommended:* leave the dens as they are: the fight is inside one.

## Status

- [x] The user's answers to decisions 1 to 10 (2026-12-27, all as recommended)
- [x] IP0 The prototype (the gate; built 2026-12-27, "IP0 as built"; the frame's time at 4K is still owed)
- [x] IP1 The ground a battle stands on (2026-12-27, "IP1 as built"; its tests are written and not run yet)
- [x] IP2 The battle on the land's picture (2026-12-27, "IP2 as built"; behind a tool's switch; its tests are written and not run yet)
- [x] IP3 The camera and the ways in and out (2026-12-27, "IP3 as built"; behind the tool's switch; its tests are written and not run yet)
- [x] IP4 The Pokémon really move (2026-12-28, "IP4 as built"; behind the tool's switch; its tests are written and not run yet)
- [x] IP5 The first 150 moves (2026-12-28, "IP5 as built"; behind the tool's switch; its tests are written and not run yet)
- [x] IP6 The second 150 moves (2026-12-28, "IP6 as built"; behind the tool's switch; its tests are written and not run yet)
- [x] IP7 The moves met third, 301 to 450 (2026-12-28, "IP7 as built"; behind the tool's switch; its tests are written and not run yet)
- [x] IP8 The last moves the regions meet, 451 to 579 (2027-01-02, "IP8 as built"; behind the tool's switch; its tests are written and not run yet)
- [x] IP9 The first half of the moves nobody in the open regions knows (2027-01-02, "IP9 as built"; behind the tool's switch; its tests are written and not run yet)
- [x] IP10 The other moves, Max, G-Max and Z-Moves (2027-01-02, "IP10 as built"; behind the tool's switch; its tests are written and not run yet)
- [x] IP11 What lasts and what is giant (2027-01-02)
- [x] IP12 Every battle of the regions (2027-01-02, "IP12 as built"; behind the tool's switch; its tests are written and not run yet)
- [ ] IP13 Into the game
