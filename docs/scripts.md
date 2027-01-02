# Scripts

The story is written as scripts (plan 02 · S1): what a person does when spoken to, what happens when the player
steps onto certain tiles or arrives somewhere. They are text files in `PokemonPlatinumEngine/Data/scripts/`, read
by `Story/ScriptParser.cs`, kept in `Story/ScriptLibrary.cs` and carried out by `Story/ScriptRunner.cs`. The
dialogue in them is our own, written on the original's beats (see the project rules in `CLAUDE.md`).

## Files

One file per place, named for it:

| File | Whose scripts |
|---|---|
| `<area key>.txt` (`jubilife_city.txt`) | An open area of the imported world |
| `<map name>.txt` (`PokemonCenter.txt`) | A hand-made map |
| `common.txt` | What every place shares: the nurse, the clerk, a PC, a signboard, a trainer's challenge |

A script's name is looked for in the file of the place first and in `common.txt` second, so a place can have
its own `Sign`. `file.Name` names a script of another file outright. `StoryTests` holds every file to a place
that exists, every script to something that starts it, and plays each to its end on every way through it.

## What starts a script

- **Talking to someone.** Their own script when they have one (`"script"` in a map file's NPC record or in an
  overlay's person); otherwise the common one for what they are (`FieldScripts.For`): `Nurse`, `Clerk`, `PC`,
  `Briefcase`, `Attendant`, `Trainer`, or `Talk` for someone who only has lines. A trainer who spots the player
  walks up and then runs the same script.
- **Picking an item up.** An item lying in its ball is someone of the map (`npcType` "ItemBall") and runs
  `ItemBall` when spoken to; something hidden in the ground runs `HiddenItem` when the player looks at its tile
  and it hasn't been found. Both are two lines long: `setflag own`, `find own`.
- **Talking to a Pokémon.** A Pokémon standing in the field (`npcType` "Pokemon", plan 10 · F1: the mine's
  Machop) runs its own script, or `Pokemon`: `cry own`, then `sayown`.
- **Reading a signboard.** `Sign`, or the script the sign names (`"script"` on a map file's signboard,
  `signScripts` in an overlay).
- **Stepping onto a trigger.** A rectangle of tiles with a script and, usually, a story variable and the value it
  waits for. It fires only while the variable has that value, so the script it starts moves the variable on. A
  map file lists its own (`triggers`); an overlay gives the original's triggers their scripts by number
  (`triggers`: the tiles, the variable and the value stay the import's).
- **Arriving.** A file's `OnEnter` runs when the player comes to its place by a door, a warp, a loaded save, or
  by walking across the border of its area. It runs every time, so it asks a variable or a flag before it does
  anything. It may carry the player on by itself: the Vista Lighthouse's lift is a room whose arrival walks its
  rider in, rides and warps them to the other end (plan 02 · S13).
- **Behind the warp's fade** (plan 21 · H8, part d; Emerald's `MAP_SCRIPT_ON_TRANSITION`). A file's `OnTransition`
  runs to its end at once as the player comes to its place by a door, a warp or a loaded save, while the picture is
  still shut and before `OnEnter`; it runs on a host that shows nothing, so it may only set flags and variables (and
  ask the clock), and the chunks the story swaps for what it set (`world.json`'s `swaps`) are laid before the place's
  first frame. Shoal Cave's entrance room reads its tide so (`tide`).
- **Facing an obstacle or the water** (plan 02 · S2). A thin tree, a cracked rock and a boulder are things of the
  map (`npcType` `CutTree`, `CrackedRock`, `StrengthBoulder`) and run `CutTree`, `Rock` and `Boulder` when the
  player faces one and presses the button. The tile ahead starts one too, as the original's
  `Field_TileBehaviorToScript` does: a rock face along its grain runs `RockFace`, a waterfall faced from the water
  `Waterfall`, and deep water at the player's feet `Water`, which the field offers only to someone who may surf
  (the move and the Fen Badge).
- **Looking at furniture** (plan 08 · P8). A television, a bookshelf, a bin and a map on a wall with nothing of
  their own to say run `Television`, `Bookshelf`, `TrashCan` and `TownMap` (`FieldScripts.ForFurniture`): a
  room's prop that covers the tile ahead (`Television`, `Bookshelf`, `TrashCan`), from any side, or else the
  tile's behaviour (`Television`, the three bookshelves, `TrashCan`, `TownMap`: the imported games' rooms), read
  as the GBA games read it, a bin from any side and the rest only from the south, facing north. A signboard, a
  tile script (an overlay's `read`, a room file's `tileScripts`) or a hidden item on the tile goes first, so a
  television with a programme of the room's own keeps it (the player's living room, Rotom's room).
- **A boulder pushed onto a pit** (plan 02 · S12). A tile an overlay lists under `pits` takes a pushed boulder whatever
  the tile is (`FieldMovement.CanPush`), and as the boulder comes to rest there the pit's script starts with the
  boulder as its subject (`self`): it says where the boulder has gone (the Distortion World's fifth and sixth
  floors). Something read on a tile where nothing shows is an overlay's `readAt`, as a door or a statue is its
  `read`.
- **A field move chosen from the party menu.** The menu checks the move where the player stands
  (`FieldMoveRules.Check`: the place, the badge, a partner, what is in force already) and then runs `Use` and the
  move's name (`UseCut`, `UseFly`, `UseSweetScent`), for the Pokémon chosen. Cut, Rock Smash and Strength act on the
  obstacle in front, which is whose script it is (its `own` flag is the obstacle's). Fly's map is chosen before
  `UseFly` runs.
- **An item used from the bag or the item button.** An Escape Rope runs `EscapeRope` and Honey `UseHoney`; the
  Bicycle, the rods and the Poké Radar are the game's own, with no script.
- **Wild Pokémon** (plan 06 · R13). A honey tree faced from the south runs `HoneyTree` (it has no person of its own:
  the tree is a prop, found by its place, `HoneyTrees.Faced`); poison that leaves a Pokémon with one hit point in
  the field runs `PoisonSurvived`. `SwarmNews` is the assistant's sister's, for when her house is built.
- **The Underground** (plan 06 · R16a). The game starts four scripts of `underground.txt` itself: `Wall` when the
  player faces a wall that holds something and presses the button, `BasePC` and `DiggerPC` at the PC of the
  player's own base and of another digger's, and `GoUp` from the last tab of the bag below ground. The hikers'
  are their own (`HikerGoods`, `HikerTraps`, `HikerTreasures`), and Roark's welcome is the place's `OnEnter`.
- **The Villa and Pal Park** (plan 06 · R16b). Looking at a piece of the Villa's furniture runs its `Look…` script
  of `ResortAreaVilla.txt` (`LookTable`, which is the catalogue's order form, `LookPiano`, `LookPokemonBustSilver`:
  the piece's flag in words, `GameEngine.VillaLookScript`), and the sixth Pokémon caught in a Catching Show runs
  `CaughtAll` of `pal_park.txt`.
- **A gate onto the Cycling Road on foot.** A warp marked for riders only (`"cyclistsOnly": true` on a warp of a
  map file: the doors onto the road of the Cycling Road's two gate houses, plan 01 · M11, part d) runs
  `CyclistsOnly` instead of being taken. Inside the gates a row of the lane turns a walker back before the door is
  ever reached (the rooms' own triggers, which ask the built-in variable `CYCLING`).
- **Waking up after a lost battle** (plan 06 · R10). The player comes round in the Pokémon Center last gone into,
  in front of the nurse, who runs `BlackOutCenter`, or at home before any, beside Mom, who runs `BlackOutHome`.
  Both heal the team.
- **A new game.** `common.NewGame` runs once, with no screen: it may set flags and variables and nothing else.
  It is also run for a save from before the story was kept (`Story/StoryMigration.cs`).

While a script runs the player's keys do nothing, trainers don't look and no wild Pokémon appears.

## The language

One command to a line. `#` starts a remark. Texts are in double quotes (`\"` for a quote inside one, `\n` for a
line break). Names are bare words, or quoted where they have spaces.

```
script Clown1
  if flag FLAG_RECEIVED_COUPON_1 goto Done
  say "Ta-da! Welcome to the Pokétch campaign! Here's my question..."
  ask "When a Pokémon wins a battle, does it grow stronger for it?"
  if no goto Wrong
  sound "levelup"
  say "Yes! Exactly right!"
  setflag FLAG_RECEIVED_COUPON_1
  give "Coupon 1"
  end
label Wrong
  sound "bump"
  say "Bzzt! Not this time."
  end
label Done
  say "Battle, win, grow stronger."
  end
```

`script Name` opens a script; it runs to its last line, to `end`, or (when another script called it) to `return`.
`label Name` marks a place in a script for `goto`.

**People** are `player`, `self` (whoever the script belongs to: the person spoken to, the trainer who came up),
`pair` (the second of two trainers who saw the player at once and came up together, in `common.TrainerPair`),
or a person's name: their id in the area's file (`clown_1`, `looker`) or in the map file, or failing that their
displayed name. A script's names mean the people of its own place: `clown_1` in `jubilife_city.txt` is
Jubilife's, and nobody of another area is found. Someone a flag has taken off the map is still found.

### What is said

| Command | |
|---|---|
| `say "..." ["..."]` | Lines in the text box, under the current speaker's name. Lines one after another are one talk: the box stays open between them. |
| `text "..."` | The same with no name on the box: the game's own voice. |
| `sayown` | The lines the script was started with: a person's `dialog`, a signboard's text. |
| `broadcast` | A television's programme (plan 08 · P8; `Story/Broadcasts.cs`), said as one talk under the current speaker: one of the programmes on (the time check always; the Pokédex Report with a Pokédex; the trainer survey with a Pokémon; the Lottery Corner's number in Sinnoh; the Hall of Fame's news once a team has entered it), drawn on the script's die (`random`'s), its lines made of what is true of the game (`IScriptHost.Broadcast`, `BroadcastFacts`) in `ui.json`'s words (`broadcast.*`). Nothing is set. Plan 08 · P9's interview (Jubilife Street Talk: the answer given to Jubilife City's reporters, `StoryState.InterviewPhrase`) is among the programmes once an interview has been given. |
| `broadcast interview` | The programme named (`Broadcasts.Names`: `clock`, `pokedex`, `survey`, `lottery`, `halloffame`, `interview`, `gabbyandty`, `safarifanclub`, `contestlady`), with no die drawn, where it is on; where it isn't, whichever the die picks, as `broadcast` does. A television says the interview this way the first time it is looked at after one was given (`FLAG_JUBILIFE_TV_INTERVIEW_ON_AIR`, which the reporters set and `common.Television` and `PlayerHouse.TV` clear). |
| `request poketch 2` | A request's step taken where no flag of the original marks it (plan 12 · Q21; `Story/Requests.cs`): stores the step's number in `VAR_REQUEST_<ID>` (here `VAR_REQUEST_POKETCH`), the id being one `Requests.All` lists (an id that isn't one is a parse error), and the request's step asks that variable (`var VAR_REQUEST_POKETCH >= 2`). A request whose steps the original's flags already mark needs none (the Pokétch campaign's coupons). Nothing is said or shown. Never stops a hurry. |
| `tip cutTree` | A trainer tip raised (plan 12 · Q23; `Models/Tips.cs`): the id is one `Tips.All` lists (an id that isn't one is a parse error). The game's host waits for the next quiet moment (the script ended, the field the player's) and shows the tip's card once in a game, while the options' TIPS row holds; a host with no screen notes it (`HeadlessScriptHost.TipsRaised`). Nothing waits for it and a skipped scene keeps it. `common.txt` raises the obstacles' tips in their `Cannot` labels, and the nurse's, the PC's and the clerk's. |
| `objective roark` | What to do next (plan 12 · Q14; `Story/Objectives.cs`): stores the objective's number in `VAR_OBJECTIVE`, the name being one `Objectives.All` lists (a name that isn't one is a parse error). Sinnoh's objectives are derived from the flags, variables and badges its chapters already set, so its scripts need no `objective`; a region whose chapters leave nothing to derive one from ends each scene with the objective that follows. Nothing is said or shown; `{objective}` says the line for the region the player is in, with `{player}` and `{rival}` filled in (empty where there is none), and `if objective` asks whether there is one to say. Never stops a hurry. |
| `phrase INTERVIEW` | A phrase of two words the player chooses (plan 08 · P9; style guide, "Phrases"): the picker over the field (`PhraseScreen`, `GameState.Phrases`), on the phrase kept under that name, and the script waits. The words are the Pokémon seen, the team's moves, the types and our own lists (`PhraseGroups`); what is chosen is kept in the story under the name (`StoryState.Phrases`, saved as `SaveData.StoryPhrases`), each word by its key (`feelings:happy`). `RESULT` is 1 when a phrase was given and 0 when the picker was backed out of, the phrase left as it was. Never skipped: a scene in a hurry stops before it. `HeadlessScriptHost.PhraseChoice` is the phrase a test gives (null backs out). |
| `trainerline before` / `after` | The trainer's own line before the battle, or once beaten. `RESULT` is 1 if there was a line to say, 0 if not. |
| `trainerline before pair` | The same for the second of two trainers who came together (`pair`, below), under their own title. |
| `speaker "Name"` / `speaker <id> "Name"` / `none` / `self` | Who the following `say` lines are said by. A script starts with `self`. A bare id before the name (`speaker rowan "Prof. Rowan"`) is the voice of `Data/voice/cast.json` that speaks the lines (plan 26 · V1), so the shown name stays free to change; without one the cast is found by the display name. An id the cast lacks is a finding of `ScriptLibrary.Problems`. |
| `ask "..."` | A question with Yes and No beside it. Then `if yes` / `if no`. The cancel button answers no. |
| `choose "question" "A" "B" ...` | A question with up to six answers. `RESULT` is the place of the one picked, from 0. The cancel button picks the last, so the way out goes last. |

A line may hold `{player}`, `{assistant}` and `{rival}` (who they are is filled in as it is shown, a speaker's
name too), `{self}`, `{lead}` (the first Pokémon of the team), `{starter}`, `{rivalstarter}` and
`{assistantstarter}` (the one of the three neither child took), `{item}` (the last item given or taken),
`{money}`, `{result}` and `{var:NAME}`; `{member:NAME}` is the nickname of the team's Pokémon at the place the
variable gives (from 0), and `{swarm}` and `{swarmplace}` the species of the day's swarm and where it is,
`{trophygarden}` the Trophy Garden's newest (plan 06 · R13), `{marsh:1}` to `{marsh:6}` the Pokémon the day has brought to that area of the Great Marsh (the Sinnoh Pokédex's list; plan 01 · M11, part b: the observatory's binoculars), `{friendsafari:1}` to `{friendsafari:3}` the type of one of the player's three grounds of Kalos's Friend Safari, drawn from the trainer number alone (plan 23, Kalos finished; `Overworld/FriendSafari.cs`), `{ticket}` the Lottery Corner's number of the day, `{luckynumber}` the week's lucky number of Johto's radio (plan 42 · PS3) and
`{winner}` the Pokémon whose ID number the last `lottery draw` matched (plan 06 · R14a), `{berry}`, `{yield}` and
`{mulch}` what the patch of soil the script belongs to holds, as the last `berry` command left them, and (plan 06 ·
R15) `{daycare:0}` and `{daycare:1}` the Pokémon in each place of the Day Care, `{level:N}` the level its steps there
have brought it to, `{grown:N}` the levels it has grown and `{fee:N}` what taking it back costs, `{left}` the Pokémon
last left there and `{taken}` the one last taken back, and (plan 01 · M11, part c) `{size}` the size of the Pokémon
last measured with `team size` and `{record}` the record it was held against, in centimetres, and (plan 14 · B14)
`{chosen}` the Pokémon the last `choosepokemon` chose, by its nickname, and (plan 14 · B15) `{master}` the title of its
species' master ("Bidoof Master"), (plan 19 · K9, part c)
`{species:NAME}` the species whose National Pokédex number the variable holds, and (plan 08 · P9) `{phrase:NAME}` the
phrase kept under that name (`phrase NAME`), as the chosen language says its words.

### Where a script goes

| Command | |
|---|---|
| `goto Label` | |
| `call Script` | Carries another script out and comes back after its `return` or its last line. |
| `return` | Back to the script that called this one; ends a script nobody called. |
| `end` | Ends everything, whoever called. |
| `if [not] <question> <command>` | Carries the command out when the answer is yes. Any one command may follow, most often `goto`. |
| `scene "Name"`, `endscene` | Mark a scene that may be skipped, from its first line to where it has been played to its end (plan 12 · Q20). "Scenes that may be skipped", below, has both. |
| `random seen` | A species the Pokédex has seen, drawn on the game's own chance (plan 19 · K9, part c; FireRed's `SampleResortGorgeousMon`): `RESULT` is its National Pokédex number, and 0 where the Pokédex has seen none. A test says which it has seen (`HeadlessScriptHost.PokedexSeen`) and rolls for the draw. |
| `random 26` | A die of that many sides (one or more), rolled on the game's own chance: `RESULT` is 0 to one less than its sides (the original's `GetRandom`; plan 01 · M11, part a: the flower shop's berry of the day, the Berry Master's, the Old Chateau's ghosts). A test rolls for it (`HeadlessScriptHost.Rolls`, and 0 once they run out). |

What an `if` can ask:

| Question | |
|---|---|
| `flag FLAG_X` | The flag is set. |
| `var VAR_X == 2`, `var VAR_X >= VAR_Y` | A variable against a number or another variable (`==`, `!=`, `<`, `<=`, `>`, `>=`). The game's own may be read too: `RESULT`, `PLAYER_X`, `PLAYER_Y`, `MONEY`, `PARTY_COUNT`, `BADGE_COUNT`, `GREETINGS` (the people spoken to, `greetings clear` below), `SEEN` (the species of the Sinnoh Pokédex seen), `LEAD_FRIENDSHIP` (the friendship of the first Pokémon of the team, 0 with none: the fan club's woman, plan 06 · R14c), `TURNS` (the turns of every battle this script has fought, added up as the original counts them: a battle's last turn is not one, so a battle won at once is none; the original's `VAR_TOTAL_TURNS_LAST_BATTLE`, for the Pokémon Mansion's maids) and `SAFARI_CAUGHT` (the Pokémon caught in the Safari Game under way, or in the last one until the next begins: `GetCurrentSafariGameCaughtNum`; both plan 01 · M11, part b) and `CYCLING` (1 while the player rides the Bicycle, else 0: the original's `CheckPlayerOnBike`, which the Cycling Road's gate keepers ask; plan 01 · M11, part d) and `RIDING` (1 while the player rides a Ride Pager's Pokémon on land or on the water, else 0; plan 23, wave 91) and `RAMMING` (1 while the ride rams the rocks of the sea, Sharpedo's alone, else 0; plan 23, Mantine Surf) and `CAUGHT` (the species caught, every one the Pokédex has: the original's `GetPokedexCount`, which Oak's aides in Kanto ask; plan 19 · K3) and `FIELD_CAUGHT` (the Pokémon caught from the field with a thrown ball, no battle: plan 23 · Z18's `Overworld/FieldCatch.cs`, which Hisui's entry trial counts; the counter `fieldCaught`, 0 for a host with none) and `HISUI_RANK` (the Survey Corps' rank in Hisui, 1 to 10, read from the Pokédex's research by `Models/HisuiRank.cs`: the professor's word of the Noble Kleavor waits for 2; plan 23 · Z19; 1 for a host with none) and `DIPLOMAS` (how many Pokédexes' diplomas the player holds, `Pokedex.Diplomas`, 0 for a host with no Pokédex: the designers count them; plan 40 · GE4), and, plan 21 · H6, part c, `FAINTED` (the Pokémon of the team that are no Eggs and lie fainted: Gabby and Ty ask whether one was lost in the battle), `LEAD_SPECIES` and `SECOND_SPECIES` (the National Pokédex number of the first and the second Pokémon of the team that are no Eggs and can still fight, 0 for none: what the pair note to quote in their segment), and `CROSSED_IN` (1 where the script plays in a region the game didn't begin in, else 0: a region's opening asks it before `namerival`, plan 18 · W5), and `PASSWORD` (where tonight's word of Buena's Password stands among her three, 0 to 2, `Models/BuenasPassword.cs`: a `choose` whose answers are `{password:1}` to `{password:3}` is right when `RESULT` equals it; `{bluecard}` says the Blue Card's points; plan 20, Johto's leftovers), and `TODAY` (the day as a number, the days since 1 January 2000 as `ApricornBox.DayOf` counts them, `IScriptHost.Day`: `setvar VAR_X TODAY` then `addvar VAR_X 100` keeps a day a hundred days on; plan 46 · CP27), and `REAL_TIME` (1 where battles are fought in real time, else 0: the region's `battle` under the options' BATTLES row, `IScriptHost.RealTimeBattles`; the Rogue Mega Absol's script leaves its field fight out by it; plan 49 · LB5). |
| `yes`, `no` | The answer to the last `ask`. |
| `result == 1` | What the last question, battle, handing-over or taking came to. |
| `won`, `lost` | The last battle. |
| `badge coal`, `badges >= 3` | The badges of the region the player is in (plan 18 · W2): a badge by its name in that region's file (`coal` in Sinnoh, `boulder` in Kanto), and how many of that region's are won. A name no region has is a mistake the parser tells; one the place's own region hasn't, `ScriptLibrary.Problems` tells. `badges of kanto >= 8` counts another region's by its name (plan 20 · J15: Mt. Silver's guard asks Kanto's beside Johto's), and `badge thunder of kanto` one badge of another region (plan 20 · J15, part b). |
| `movebadge "Cut"` | The Badge a field move needs outside battle in the region the player is in is won, or that region asks none (plan 19 · K4, part b; `FieldMoveRules.BadgeFor`, the region's `gates`): the Forest Badge for Cut in Sinnoh, the Cascade Badge in Kanto. The common scripts of the obstacles ask this, never a Badge by its name. |
| `item "Potion"`, `item "Coupon 1" >= 3` | The bag holds it (that many). |
| `party < 6`, `has "Starly"`, `knows "Cut"` | The team's size, a species on it, a move one of them knows. |
| `owns "Kubfu"` | A species the player has, wherever it is kept: the team, the PC, the Day Care, a Poké Job, the Stroll Counter, set aside by a contest or for want of a place (`IScriptHost.Owns`; never an Egg). For a Pokémon a story can't go on without: the Master Dojo has another cub for whoever has lost theirs. |
| `granted "Cut"` | A wild helper does this field move now (plan 12 · Q18): the options' Field move helpers row on for the rules, the region's Badge for the move held and the HM in the bag; false for Flash, Teleport, Dig and the rest, and with the row off. Asked beside `knows` by the obstacles' scripts, and `usemove` falls back to the helper when it is true and nobody on the team knows the move. |
| `has "Geodude" met "Safari Zone"` | A species on the team that was met at that place (plan 20 · J8, part b: the original's `CheckSafariZoneChallengeCompleted`, for Warden Baoba's tests). The place is the name the Pokémon keeps of where it was met (`Pokemon.MetLocation`), which is the area's name as it is shown. |
| `has var VAR_X` | A species on the team by the National Pokédex number a variable holds (plan 19 · K9, part c: Selphy wishes for a species she has heard of, `random seen`, and then asks whether one has been brought). Nothing is on the team for a variable that holds no species. |
| `defeated self`, `defeated "trainer_id"` | The trainer has been beaten. |
| `taken "item_id"` | An item on the ground has been picked up. |
| `starter "Piplup"` | The species the player took from the briefcase. |
| `money >= 500`, `facing left`, `boy`, `girl` | |
| `modern` | The game is played by the modern rules (plan 15 · E3; `IScriptHost.Modern`, the rules in force; a `HeadlessScriptHost` says no unless a test sets it). `common.PC` asks it before it offers POKé JOBS, so a game by Platinum's rules keeps Platinum's PC. |
| `phrase NAME "group:word" "group:word"` | The phrase kept under `NAME` (`phrase NAME`, plan 08 · P9) is exactly these two words, given by key so every language asks alike (`feelings:great`, `pokemon:Latias`; plan 21 · H12, part k: the Berry Master's wife's five sayings). A key that names no word of the picker is an error. |
| `diploma Johto`, `diploma National`, `diploma Ours` | The player holds that Pokédex's diploma (plan 40 · GE4; `Pokedex.HoldsDiplomaOf`, `Pokedex.DiplomaDexes`): a region by its name (every Pokédex it has, so `Kalos` asks all three), `National`, `Ours` (the Pokédex of the species of our own), or a Pokédex by its identifier (`kalos-coastal`). A name that is none of them is a parse error; false for a host with no Pokédex. The Pokédex hands the paper out itself; a designer only reads it. |
| `caught "Mewtwo"` | The Pokédex holds that species caught (plan 40 · GE6; `Pokedex.IsCaught` by its National number); false for a host with no Pokédex. Not the built-in `CAUGHT`, which is how many species are caught. `common.LegendariesCaughtBefore` asks it to mark the legendaries an older save caught before their meetings set a caught flag of their own. |
| `mirage` | Mirage Island stands off Route 130 today for this team (plan 21 · H12, part h; Emerald's `IsMirageIslandPresent`, `Overworld/MirageIsland.cs`): the low half of a team member's personality, an Egg's included, is the upper half of the day's number (`SpecialEncounters.DailyNumber`). `common.HoennMirageIsland` and Pacifidlog's old man ask it. |
| `titled` | The master of the species of the Pokémon the last `choosepokemon` chose is beaten already (plan 14 · B15, the Masters' Hall; `Models/MasterTitles.cs`): its title is the player's. False with nobody chosen or an Egg. |
| `friendship >= 200` | The friendship of the first of the team that is no Egg (plan 09 · L9; the original's `GetFirstNonEggInParty` and `GetPartyMonFriendship`), 0 to 255; false with no such Pokémon. Dr. Footstep reads his steps with it. |
| `poketch` | The player has the Pokétch. |
| `poketchapp MemoPad` | The app is on the Pokétch (the original's `CheckPoketchAppRegistered`). |
| `pokerus` | A Pokémon of the team carries Pokérus now (the nurse's script asks it). |
| `safari` | A Safari Game is under way (the Great Marsh, Kanto's Safari Zone or Johto's). |
| `region "Kanto"` | The player is in that region (plan 19 · K6): for a common script two regions share, such as where a Safari Game that runs out sends the player back to. |
| `subject "pushable_boulder_2"` | Whoever the script belongs to is that one of its place, by their id in the area's file (plan 19 · K6, part b): for a script many share that does something of each's own, as the Seafoam Islands' holes do with the boulder that fell, each of which shows a boulder of its own on the floor below. |
| `partner` | Someone travels with the player (`partner`, below). |
| `rematch self` | The trainer is waiting for a rematch the Vs. Seeker found (plan 06 · R12). |
| `time morning` | The time of day now: `morning`, `day`, `twilight`, `night` or `latenight` (`GameClock`, plan 06 · R14a). |
| `weekday friday` | The day of the week today. |
| `objective` | The story has a line to say of what to do next in the player's region and the options' WHAT TO DO NEXT row allows it (plan 12 · Q14; `IScriptHost.ShowsObjectives`, `Objectives.Current`): asked before a line that says `{objective}`, as `common.NextHint` does. |
| `rule nocatching "Furtunaur"` | The run leaves no way to catch that species once a scene has been fought for it (`RunRules.NeverCatches`): no catching at all, a Monotype whose type isn't on it, or a Nuzlocke under the gifts clause, where the meeting just had was its one chance A species or a form by its name (`"Articuno-Galar"`): the ball goes by the types of the one that is met. Where the script has just fought that `wildbattle`, it is asked of whoever was really there, which in a randomised run is another species. |
| `rule nocenter` | The run chosen at NEW GAME has that rule on (plan 13 · V5; `IScriptHost.Rules`, `RunRules.Has`): `nuzlocke`, `monotype`, `solo` (a team smaller than six), `noitems`, `nocenter`, `nocatching`, `norunning`, `set`, `shinyodds`, `challenge`, `easy`, `levelcap`, `nolatermechanics` (plan 06 · R30), `nopowers`, `remix` or `pair` (a team of two at most, which can't have three along). False under Normal, which has none, so a script that asks changes nothing for a game played as Platinum's; `common.Nurse` declines with a line of our own under `nocenter`. |
| `nationaldex` | The National Pokédex is the player's (plan 02 · S14; the original's `GetNationalDexEnabled`): the Hall of Fame's script, Mom and the assistant ask it, and whoever the original keeps for the National Pokédex (the assistant's grandfather, Bebe, Mr. Backlot, Byron, Pal Park's workers; plan 02 · S15, part a). The professor's lab gives it (`nationaldex`, "After the Hall of Fame", below). |

### What the story remembers

| Command | |
|---|---|
| `setflag FLAG_X`, `clearflag FLAG_X` | Flags are named `FLAG_` and capitals, after the original's where it has one. |
| `setflag own`, `clearflag own` | The script's own flag: the one that hides whoever it belongs to (an item's ball), or that says a hidden item has been found. Setting it is what makes the ball gone for good. |
| `setvar VAR_X 2`, `addvar VAR_X 1` | Variables likewise (`VAR_`). One never set is 0. |
| `setvar VAR_X VAR_Y`, `setvar VAR_X RESULT` | A variable takes another's value as it is now, or one of the game's own (plan 02 · S15, part c; the original's `SetVar` takes either): the Battleground keeps the day's draw so (`random 8`, then `setvar VAR_BATTLEGROUND_TRAINER_1 RESULT`). |

A flag named `FLAG_MAP_LOCAL_...` lasts only while the player stays in its place, as the original's local flags
do: it is cleared whenever the player comes to another area or through a warp (`StoryState.ClearLocal`). An
obstacle's flag is one of these, made its area's own (`FLAG_MAP_LOCAL_HIDE_OBSTACLE_1_ETERNA_CITY`), so a tree
that was cut grows back once the player has gone. So are three of the game's own: `FLAG_STRENGTH_ACTIVE` (cleared
on leaving any place), `FLAG_FLASH_ACTIVE` and `FLAG_DEFOG_ACTIVE` (cleared on going anywhere that isn't a cave).

### Giving and taking

| Command | |
|---|---|
| `give "Potion" [3]` | Into the bag, with the item fanfare and the lines that say so ("received", and where it was put; a TM or an HM also says the move it holds). |
| `find "Potion" [3]` | The same for something picked up: "found". |
| `give own`, `find own`, `additem own` | The script's own item and how many: what lies in the ball, or in the ground, that started it. |
| `additem "Potion" [3]` | Into the bag without a word. |
| `take "Coupon 1" [3]` | Out of the bag: all of them or none. `RESULT` is 1 if they were taken. |
| `givepokemon "Starly" 4` | Onto the team, or to the PC when the team is full. `RESULT` is 1 or 2. The words and the fanfare are the script's. A form's name gives the Pokémon in that form (plan 23, the Zygarde Cube: `givepokemon "Zygarde-10" 50`), never swapped by a randomised run. |
| `givepokemon "Castform" 25 holding "Mystic Water"` | The same with an item in its hand (plan 21 · H6: the Weather Institute's Castform, as Emerald gives it). |
| `givepokemon "Dratini" 15 knowing "Extreme Speed"` | The same with a move in the place of its first (plan 20 · J11, part c: the Dragon Shrine's Dratini, as HeartGold's `SetMonMove` puts it); `holding` and `knowing` may both be given, in either order. A move the data doesn't have is a problem of the library's. |
| `givepokemon "Bulbasaur" 10 gigantamax` | The same with the Gigantamax Factor (plan 33 · GL8: Honey's gift). |
| `givebadge coal` | Gives a badge of the region the player is in, by its name in that region's file (plan 18 · W2), with its fanfare; `givebadge thunder of kanto` gives another region's (plan 20 · J15, part b: HeartGold's Kanto Gyms, Johto's maps, give Kanto's Badges). |
| `givemoney 500`, `takemoney 500` | `takemoney` takes all of it or nothing; `RESULT` says which. Either may name a variable in place of the amount (`givemoney VAR_JOHTO_MOM_SAVINGS`, plan 43 · LF7), its value as it is then; `givemoney` with one leaves in `RESULT` what the purse had no room for (nought when it all fitted), which whoever kept the sum goes on keeping. |
| `heal` | The whole team. |
| `seen "Dialga"` | The Pokédex has the species as seen, without a word and without a battle (plan 02 · S12; the original's `SetSpeciesSeen`, for a Pokémon a scene shows: Dialga and Palkia at Spear Pillar). |
| `greetings clear` | The count of people spoken to starts again from nought (plan 08 · P12; the original's `ClearSpiritombCounter`). The built-in variable `GREETINGS` is the count: everyone spoken to since, each once (`StoryState.Greeted`, saved). |

### Battles

| Command | |
|---|---|
| `battle self [canlose]` | A trainer battle with someone of the map who is a trainer. Won, the script goes on (and they are beaten for good, prize money paid). Lost, the script ends there and the player wakes up in the last Pokémon Center (at home before any), unless `canlose`: then the team is healed and the script goes on with `if lost`. With no Pokémon able to fight (`IScriptHost.CanBattle`), no battle starts: a line says so and the script ends there. |
| `battle self and other` | Two trainers of the map at once, each with a team of their own, in a double battle. Won, both are beaten. Whoever is battled again once beaten (the Seven Stars Restaurant's couples on another day, plan 01 · M11, part b) brings their team afresh from Platinum's data, as the original builds a trainer's team for every battle. |
| `battle grandmother as "paldea_mochi_grandmother" and grandfather as "paldea_mochi_grandfather" with "paldea_mochi_kieran_1"` | The same where neither is a trainer of the map (plan 34 · PD12): an `as` right after the second one's name is the team of theirs, and anywhere else in the line it is the first's. |
| `battle self with cheryl`, `battle self with "cheryl_eterna_forest"` | A tag battle: someone of the map who is a trainer, or a trainer of Platinum's data by id, battles beside the player, with a team of their own and their own mind. The player loses when their own team is down, whatever the partner has left. The words after the first trainer come in any order (`battle a and b with c canlose`). |
| `battle self and pair with partner` | Two trainers who came together, side by side (plan 02 · S6): against the player's two Pokémon, or beside whoever travels with the player (`partner`), who brings a fresh team of their own from Platinum's data, as the original builds it for every battle. Nobody travelling, `with partner` adds no one. |
| `battle self rematch` | A rematch the Vs. Seeker found (plan 06 · R12): the trainer brings the team of the highest level of their row the story has unlocked and not yet beaten (`VsSeeker.RematchTeam`), for this battle only, and stops waiting. |
| `battle self first` | The game's first battle (the rival's on Route 201): no critical hits, as in Platinum. |
| `battle rival as "rival_route_201_turtwig"` | Someone of the map fights with a team of Platinum's data, and is that trainer from then on (who they think like, their items, their prize money): the rival, whose team hangs on the player's starter (plan 02 · S4). A trainer of the `Rival` class is called `{rival}`. |
| `battle self as "scientist_ingram" inverse canlose` | An inverse battle (plan 14 · B1; `docs/mechanics/rulings.md`, "Formats of the later games"): the type chart is turned round for the whole battle, what a type resisted or took nothing from hurting it and what it feared barely touching it. The word goes with the others in any order, and reaches the battle with its conditions as it is made (`BattleTerms`, `BattleConditions.Inverse`): nothing turns a running battle round. It is no part of Platinum, so only a person of our own says it (the Fight Area's scientist). Someone battled `as` a team of the table is called by that team's name and class in the battle and beats that id when beaten: a person of ours has a team of ours, in `Data/our-trainers.json` (plan 14 · B14; `docs/data-files.md`, "Trainers of our own"), which `as` finds as it finds Platinum's. |
| `battle self as "galar_tower_waters_1" alone canlose` | The Pokémon chosen last (`choosepokemon "Kubfu"`, `team pick "Kubfu"`) fights by itself with the bag closed to both sides, as a Master Trainer's battle is (plan 33 · GL8, the Towers of Two Fists; `BattleTerms.Alone`). With nobody chosen, or the one chosen fainted or gone from the team, there is no battle and `RESULT` is 255. |
| `master self [canlose]` | A Master Trainer's battle (plan 14 · B14; `docs/mechanics/rulings.md`, "Master Trainers"): the person fights as the master of the species of the Pokémon the last `choosepokemon "Species"` chose (`master_bidoof`, `Data/master-trainers.json`, its one Pokémon at level 75), one-on-one: the player's side is that Pokémon alone, the team's own, so the EXP, the levels and the hurts it takes stay with it, and nothing may be used from the bag by either side (`BattleTerms.NoBattleItems`). No prize is paid. With nobody chosen, or the one chosen fainted, no battle is fought and `RESULT` is 255. Won, `master_<species>` is beaten for good (`if defeated "master_bidoof"`), which is what a title is; lost under `canlose`, the team is healed and it may be tried again. Won, it is also a title of the Masters' Hall (plan 14 · B15, `Models/MasterTitles.cs`): the latest title becomes this species' (`VAR_MASTER_TITLE_LATEST`, its National Pokédex number, which the Trainer Card's front shows), and `{number}` is how many titles are held. A master battled bare `choosepokemon` (no species named) is the master of whatever species was chosen. |
| `royal a "royal_a" b "royal_b" c "royal_c" [canlose]` | A Battle Royal (plan 14 · B13; `docs/mechanics/rulings.md`, "The Battle Royal"): three different people of the map, each named with the trainer of the data they battle as (as `battle … as` makes one person that trainer), fight the player and one another, every one for themselves. The outcome is `won` for first place and neither won nor lost for any other placing; nothing is given or taken (no EXP, no prize, nobody whites out, nobody counted beaten). The Battle Frontier annex's Royal corner is its one use. |
| `wildbattle "Starly" 2` | A wild Pokémon put in the player's way. `RESULT`: 1 won, 0 lost, 2 fled, 3 caught. Like `battle`, it waits for a Pokémon able to fight. |
| `wildbattle "Giratina" 47 nofleeing` | One that can't be run from (the story's legendaries). |
| `wildbattle "Gyarados" 30 shiny` | A shiny one (plan 20 · J11: the Lake of Rage's red Gyarados), made of a shiny personality drawn for the player's trainer number as the original's does; `nofleeing` and `shiny` go in either order. |
| `wildbattle "Latios" 50 holding "Soul Dew"` | A wild Pokémon that holds an item (plan 21 · H12, part a: Southern Island's eon Pokémon, Emerald's `seteventmon`); one caught keeps it. The options go in any order. |
| `wildbattle "Wishiwashi" 20 totem defense [2] [ally "Alomomola"]` | A trial's totem (plan 23 · Z6; `IScriptHost.TotemBattle`, `BattleConditions.TotemAura`): it can't be run from, is fought as an SOS battle, takes the aura's stat stages as the battle opens (each named stat, `attack`, `defense`, `spattack`, `spdefense`, `speed`, `accuracy`, `evasion` or `all` for the five, by the stages given, one when none), calls on its first action and is always answered (by the `ally` named, else its own line), can't be caught, and the battle is won once it falls. A headless host writes `totembattle <species> <level> <stats>+<stages> [ally <species>] <outcome>`. |
| `wildbattle "Klawf" 16 titan defense [2]` | A Titan of Paldea's Path of Legends (plan 34 · PD4): a totem's aura (its stats and stages as `totem`'s) fought alone, as a single battle in which nobody is called, with lines of its own; it can't be run from or caught, and the battle is won once it falls. It names no `ally`. A headless host writes `titanbattle <species> <level> <stats>+<stages> <outcome>`. |
| `wildbattle "Absol" 60 rogue [attack [2]]` | A Rogue Mega Evolution of the Lumiose era (plan 23 · Z22; rulings, "Rogue Mega Evolutions"): the wild Pokémon is given its species' own Mega Stone (the first in the items' order; a species with two names one with `holding`, and a species with none is the script's mistake), Mega Evolves as the battle opens with no Key Stone asked, and is fought alone under a Titan's aura, every stat by one stage unless the line names stats and stages as `totem`'s do. It can't be caught or run from and is never randomised; it takes no `ally`, `totem`, `titan`, `shiny`, `canlose` or staged term. The stone is not left to the player: the script gives it once it is won (`if result == 1`). Under rules with no Mega Evolution it is fought as it stands. A headless host writes `roguebattle <species> <level> holding <item> <stats>+<stages> <outcome>`. |
| `wildbattle "Zacian" 70 hidelevel untouchable passive endafter 3`, `battle self hidelevel canlose` | A staged battle (`docs/mechanics/rulings.md`, "Staged battles"; `BattleTerms`): four words, each by itself, in any order with the line's others. `hidelevel` draws the foe's level as ??? (and lets a `wildbattle`'s level stand above 100, to 260); `untouchable` makes every move aimed at the foe fail with "It can't be touched!"; `passive` has the foe choose nothing ("It only watches..." once a turn); `endafter N` (1 to 99) ends the battle once N turns are played, the foe leaving, as a flight (`RESULT` 2, `if fled`). Any of them makes the battle give no EXP, prize or find, take no money, refuse every ball and tell the Pokédex nothing; the bag is open. A staged `wildbattle` can't be run from unless the line says `mayrun`. A headless host writes the words after the battle's own (`wildbattle Zacian 70 nofleeing hidelevel untouchable passive endafter 3 Fled`). |
| `wildbattle "Zacian" 70 hidelevel canlose` | A `wildbattle` that may be lost: the team is healed and the script goes on with `if lost`, as `battle … canlose`. |
| `wildbattle "Solzmeu" 70 watch 2 fleeafter 3`, `wildbattle "Furtunaur" 56 nofleeing hp 33` | A wary meeting and a foe met worn (plan 46 · CP25b; `docs/mechanics/rulings.md`, "Staged battles", its last point): `watch N`, the wild side chooses nothing for its first N turns; `fleeafter N`, it runs at the end of the Nth turn and every one after unless held; `hp 33`, it is met with 33 hundredths of its HP. None makes the battle staged: it is caught and rewarded as any wild battle. |
| `wildbattle "Calyrex-Ice" 80 nofleeing` | A fused form met wild (plan 33 · GL9) has its partner in it, five levels under it, and the move the two of them learn, so that once caught the fusion's item parts them (`FormChanges.MeetFused`). |
| `wildbattle "Giratina-Origin" 47` | A form's name in place of its species': the Pokémon is met in that form (plan 02 · S12), and one caught keeps it only as the form's own rule lets it (Giratina's by the Griseous Orb, `FormRules.ByHeldItem`). |
| `defeat "lass_caroline"` | A trainer of Platinum's data counts as beaten without a battle, in this game and every save of it, and whoever carries that trainer on any map stops wanting to battle: a Leader's script does it for the trainers of the Gym once the Badge is won (the original's `SetTrainerFlag`, plan 01 · M9). |
| `catchinglesson "Bidoof" 2` | The assistant shows how a Pokémon is caught: their own starter at level 5 and twenty Poké Balls, nothing chosen by the player, no critical hit and no miss, and a ball that can't fail. What is caught is the assistant's. `RESULT` is 3. |
| `catchinglesson "Ralts" 5 by "Wally" "Zigzagoon" 7` | The same lesson shown by someone else, with a Pokémon of their own at that level (5 if none is given): plan 21 · H2's Wally, with his father's Zigzagoon. |

### People and the field

| Command | |
|---|---|
| `face <who> up` / `face <who> <whom>` | Turns someone a way, or to look at someone. |
| `walk <who> up 2 left 3 [fast]` | Walks them there and waits. The player takes their own steps (stairs, ledges); other people go where they are sent. |
| `move <who> ...` | Starts the same walk and goes on at once. `waitmoves` waits for everyone still walking. |
| `walk <who> onspot down 2 back up [fast]` | Two more words of a walk's (plan 11 · C11), each before a direction: `onspot` takes that direction's steps on the spot, turned that way with the legs walking and the tile the same (the original's `WalkOnSpot`); `back` takes them with the facing kept, a step back when the way is behind (the original's `LockDir` … `UnlockDir`). The player's are their own: a step back that can't be taken is given up as a walk into a wall is. They go with `move` too. |
| `emote <who> exclaim [0.9]` | A bubble over their head for that long: `exclaim`, `question`, `dots`, `note`, `heart`, `sleep`, `sweat`. |
| `act <who> wave [times]` | A gesture played once, or that many times in a row (up to 9), and waited for to its end as a walk is (plan 11 · C11; style guide, "Characters", "Animation"): `wave`, `nod`, `cheer`, `surprised`, `bow`, `shrug`, `point`, `laugh`, or `jump`, a jump on the spot (the hop's clip where they stand; the original's `JumpOnSpot`, which no script of Platinum's uses). A trainer's start under the "!" goes before it. Coming to another place ends it. |
| `mood <who> happy` | The face they hold from now on (plan 11 · C11): `neutral`, `happy`, `surprised`, `sad` or `angry`, over whatever they do, until a script changes it or the place is come to again. |
| `pose <who> sit` | How they are set (plan 11 · C7): `sit` on a seat, `sitground`, `lie` or `stand`, at once and whatever is under them, until the place is come to again; nothing is waited for. Someone a scene leaves alone on a bench, a chair, a sofa or a cushion sits by themselves, and on a bed lies; the player stands up again with their next step. A sitter keeps the seat's facing when spoken to. |
| `hide <who>`, `show <who>` | Off the map or back on it at once, until the map is come to again. Who is there from one visit to the next is decided by the flags (`hiddenBy`, `shownBy`), so a script that sends someone away for good sets their flag as well. |
| `place <who> X Y [down]` | Puts them on a tile. |
| `warp "Map" X Y [up]` | Through a fade to a tile of another map. |
| `fade out [0.4]`, `fade in` | The field to black and back. Text shows over the black. A script that ends in the dark is brought back. |
| `wait 0.5` | |
| `waitvoice` | Waits for the last line's voice to finish speaking (plan 26 · V2), for a scene timed to speech. Nothing to wait for with the voices off, with no pack, for a line that has no take, or in a hurry, where no voice is heard. |
| `camera pan X Y [0.8]`, `camera release [0.6]`, `camera shake [0.5]` | Sends the camera to look at a tile, brings it back, shakes the picture. A pan and a release are waited for (a shake goes on under whatever comes next), and the release brings back everything the camera kit was told as well. |
| `camera zoom 1.5 [0.8]`, `camera follow <who> [0.8]`, `camera path X Y X Y … [4]`, `letterbox on\|off [0.4]`, `slowmo 0.25 [2]` | The camera kit (plan 09 · L4): the lens, a camera kept on someone, a path through tiles at a pace, the cinema bars, the field slowed for a time. "The camera kit", below, has each. |
| `effect burst X Y [seconds] [wait\|hold]`, `effect shadow X Y [2] [right] [wait\|hold]`, `effect stop X Y` | A scene effect on a tile (plan 09 · L11; style guide, "Life", "Scene effects"), with its sound: `burst` (light thrown out, a white flash over the picture), `beam` (a column of light), `rift` (a tear in the air), `shadow` (a dark shape crossing the ground the way it is sent, east if none is given; only a shadow is sent a way), `ripple` (the picture wavering), `sparkles`, and plan 29 · LS10's `geyser` and `eruption` (a column of water or magma heaving up in front of the tile and falling back), `stair` (a stair of light climbing away north and up), `petals` and `mist` (a dark mist lying low round the tile). It plays its own length (0.6, 1.5, 3, 2, 1.2, 1.5, 1.6, 1.6, 3, 1.5 and 3 s) or the time given under whatever comes next; `wait` waits for it to end, `hold` plays it until `effect stop` on its tile (a held one is given no time). Coming to another place clears every effect. In an open map (plan 46 · CP27) only what an effect does to the whole picture is seen, a burst's flash and a ripple's waver, so the tile given there is any tile; its sound is heard in the middle. |
| `effect beam at <marker> [seconds] [wait\|hold]`, `effect stop at <marker>` | A scene effect lit at a marker of an open map (plan 46 · CP24, its second sitting): any kind but `shadow`, drawn by the open renderer with the grid's own cells at 3 m to a tile (`OpenRenderer.EffectMetresPerTile`), a standing piece turned to the eye and a flat one on the ground, with its flash, ripple and sound; `wait`, `hold`, a skip and a place's change as for a tile's. `effect stop at` lets every effect held at the marker go. The marker must be one of the place's open map (`ScriptLibrary.OpenProblems`); a grid place has no markers, and a host with no open map can't. |
| `anim heal`, `anim pc on\|off`, `anim elevator up\|down [4]`, `anim halloffame`, `anim boat west\|east`, `anim lift`, `shake <who> [8]`, `flicker <who> [6]` | The original's set pieces (plan 09 · L12): a Pokémon Center's machine, a PC's screen, a lift's ride, the Hall of Fame's machine, and someone shaken or flickering where they stand. Each is waited for. "The original's set pieces", below, has each. |

### Sound

| Command | |
|---|---|
| `music "sinnoh/jubilife"`, `music area`, `music stop` | A song, the place's own theme again, silence. |
| `fanfare heal` / `item` / `pokemon` / `levelup` / `keyitem` / `tm` / `badge` / `evolution` | `give` and `find` play the fanfare of the item's kind themselves (a TM's, a key item's, or the item's), and `givebadge` the badge's. |
| `sound "select"` | One of the game's sound effects (`AudioManager.SoundNames`; [`sound-effects.md`](sound-effects.md) lists them). |
| `cry "Shinx"`, `cry "Giratina-Origin"`, `cry own` | A Pokémon met in the field cries: a species, or a form by its name, with the original's field echo (`CryMode.FieldEvent`). `cry own` is the cry of the Pokémon the script belongs to (a Pokémon standing in the field, `NPC.Species`; plan 10 · F1). |

### The screens that exist

`starter` (the briefcase's three; `RESULT` is the one taken, 0 to 2), `chooseitem berries` and `chooseitem mulch` (the bag, at the pocket of berries or of items, to choose a berry that grows or a mulch: `RESULT` 1 and the item is the script's last, or 0 when none was chosen; plan 06 · R14a), `chooseitem gift` (the same at the pocket of items, any item but a key item, a TM or an HM: plan 21 · H11, part c's Lilycove Lady), `choosepokemon` (the party, to choose one of the team: `RESULT` is its place, from 0, or 255 when none was chosen; plan 06 · R12; `{chosen}` names it in a line), `choosepokemon "Bidoof"` (the same, only a Bidoof may be chosen: every other card is greyed NOT ABLE, an Egg too, and a choice the species refuses leaves `RESULT` 255; plan 14 · B14, for `master`), `pc halloffame` (the PC's Hall of Fame), `jobs` (the Poké Jobs board: the boxes' Pokémon sent on jobs while the game is shut, plan 15 · E3; `common.PC` offers it after `if modern`), `shop` (a Mart's counter: BUY, SELL and SEE YA!; `shop "jubilife"` opens a town's own counter of `marts.json`, and a bare `shop` the clerk's own `mart` or else the common counter by the badges), `pc`, `wardrobe` (the player's clothes, slot by slot, changed for nothing: the bedroom's wardrobe; plan 11 · C10; `wardrobe "jubilife"` is a boutique of `clothes.json`, whose stock is tried on and bought with a yes), `travel` (the way to the
next region: the attendant says how things stand; `RESULT` is 0 where no way leads on from here, 2 once the region's Hall of Fame is entered and the next region is built, and 1 before; 3 where the region's harbour sails to more than one region (plan 18 · W8: on, and back to every region entered, `RegionDatabase.LinksFrom`), when the attendant says one line and `common.Crossing` asks `travel where` (the regions' names, the way on first, and STAY last; `RESULT` 1 with one chosen, 0 for STAY, and 2 for OTHER REGIONS beyond five ways, when `travel others` asks for the rest), and `travel go` crosses to the region chosen; a region already entered is landed in on its harbour (`Region.Harbour`), one never entered on its arrival; `travel go` is the crossing itself, written over a script's black screen: the field's music stops, the vessel is heard (`crossing_horn`, or `crossing_engine` for a plane), its one line is said (`crossing.voyage.*`), and as the line is put away the player crosses with the whole team (plan 18 · W4, part b: `Models/Crossing.cs`) onto the next region's `ArrivalSpot`, through the arrival's own fade, with its music and name sign; the script goes on there, and lifts its dark with `fade in`. Where no way leads on now `travel go` does nothing. `common.Crossing` is the question, the dark and the arrival, which `common.Attendant` calls on 2 (plan 18 · W5). The headless host crosses too, at `travel go`. `travel to "BattleFrontier" 47 51 up` crosses by no vessel onto a tile of another region's map (plan 20 · J13, part d: Route 40's guide and the Johto guide on the Battle Frontier's grounds), through the same crossing (`GameEngine.CrossTo`: the whole team, the region's Pokédex, rival, music and name sign) under the arrival's own fade, written over the script's black screen like `travel go`; a map of the region the player is in is a plain warp), `namerival` (plan 18 · W4, part b: the introduction's keyboard over the field for the rival of the region the script plays in, on the name they have now; OK with nothing typed takes the region's own rival's, and B only deletes a letter, so `RESULT` is always 1; from then on `{rival}` in that region names them and the save keeps the name for the region, `SaveData.RivalNames`. A region crossed into asks this in its own opening; the headless host names the rival `RivalNameGiven`, or the region's own), `townmap` (a map on a wall, plan 08 · P8: the Town Map's screen in its wall mode, `TownMapMode.Wall`, back to the field when put away; `RESULT` is 1 when it opened, 0 where the region has no `townmap.json`), and the Poffin House's pot (`poffin cook`, below).

### The trainer tools

Plan 06 · R12.

| Command | |
|---|---|
| `trade kazza` | One of the original's trades with people of the game (`Models/NpcTrades.cs`): the Pokémon last chosen with `choosepokemon` goes, the trade's own comes, with its nickname, its trainer and its held item, and is met in a trade. `RESULT` is 1 when the one chosen was the species the trade asks for, and nothing changes hands otherwise. (Data/trades.json since plan 40 · GE2: every region's own trades, a person each; `wantsGender` makes a trade ask for a female or a male.) A traded Pokémon from a person never evolves by the trade (the original's `ScrCmd_TradeWithNpc` asks no evolution). A GBA game's trade gives each of the five conditions its own number and a sheen (`NpcTrade.Conditions`, `Sheen`: Fortree's `pluses`, plan 21 · H6, part b); Platinum's give all five one. |
| `halloffame` | The team enters the Hall of Fame (`Models/HallOfFame.cs`): the entry is written, and every Pokémon of the team that is no Egg wears the Sinnoh Champ Ribbon. The scene of it is `halloffame show` ("The Hall of Fame's end", below). |

### Poffins

Plan 06 · R14c. Poffins are kept in the Poffin Case (`Models/PoffinCase.cs`, a hundred of them, saved), cooked at the
Poffin House's pot (`UI/PoffinCookingScreen.cs`) and given to Pokémon from the case (the bag's OPEN), all by the
original's rules (`Models/Poffins.cs`, `Models/PoffinPot.cs`). One command, as the original's `CheckCanCookPoffin`,
`OpenPoffinCooking`, `CheckHasEmptyPoffinCaseSlot` and `GivePoffin` are four.

| Command | What it does |
|---|---|
| `poffin check` | `RESULT` is 0 when the player can cook: 1 when the bag holds no berry, 2 when the case is full (the original's `CheckCanCookPoffin`). Whether the player has the case at all is the script's to ask (`if item "Poffin Case"`). |
| `poffin cook` | The cooking: the bag opens on its berries, the berry chosen goes into the pot, the three stages are stirred, the Poffin goes into the case, and "Cook another?" opens the bag again, until the player stops (backing out of the bag, or NO). The script waits for all of it. |
| `poffin room` | `RESULT` is 1 while the case has room for another Poffin, 0 when it is full. |
| `poffin give 60 30 30 30 30 40` | A Poffin of these five flavours (spicy, dry, sweet, bitter, sour) and this smoothness goes into the case without a word, made as the pot makes one (`Poffins.Make`: its kind, Mild from 50). `RESULT` is its kind's number in the original's list (`PoffinType`), or 65535 when the case was full. The words and the fanfare are the script's. |

### The Day Care and Eggs

Plan 06 · R15. Solaceon Town's Day Care is `Models/DayCare.cs` (two places, their steps, the Egg the couple find,
the egg cycle under way; saved) and the rules of Eggs `Models/Breeding.cs`, both by the original's
`src/overlay005/daycare.c`. One command for the Day Care, as the original's dozen day-care commands, and two for Eggs.
The couple's scripts are `common.DayCareMan` and `common.DayCareLady`.

| Command | What it does |
|---|---|
| `daycare state` | `RESULT` is the Day Care's state (`GetDaycareState`): 0 empty, 1 an Egg waiting, 2 one Pokémon, 3 two. |
| `daycare check` | Whether the player may leave a Pokémon at all: `RESULT` 1 when only one Pokémon of the team isn't an Egg (`CountPartyNonEggs`), 2 when the team's Pokémon able to fight and the boxes' come to two (`CountAliveMonsAndBoxMons`), else 0. |
| `daycare leave` | Leaves the Pokémon last chosen with `choosepokemon` in the first free place (`StorePartyMonIntoDaycare`), and it cries; `{left}` names it. `RESULT` 0 when it was left, 1 when none was chosen, 2 when it is an Egg, 3 when it is the last that can fight, 4 when the Day Care is full. |
| `daycare take 0` | Gives the Pokémon in a place back for its fee, grown by its steps (`MoveMonToPartyFromDaycareSlot`), and it cries; `{taken}` names it. `RESULT` 0 when it was taken back, 1 when the player is short of the fee, 2 when the team is full, 3 when nobody is there. |
| `daycare grown 0` | `RESULT` is the levels the Pokémon in a place has grown (`BufferDaycareGainedLevelsBySlot`). |
| `daycare egg` | The Egg the couple found goes onto the team, received from the Day-Care Couple (`GiveEggFromDaycare`). `RESULT` 1, or 0 with no Egg or no room. The words and the fanfare are the script's. |
| `daycare keep` | The Egg turned down: the couple keep it, and nobody sees it again (`ResetDaycarePersonalityAndStepCounter`). |
| `daycare compatibility` | `RESULT` is how well the two get on (`GetDaycareCompatibilityLevel`): 0 very well, 1 well, 2 not much, 3 not at all. |
| `giveegg "Togepi"` | An Egg of a species onto the team (`GiveEgg`: Cynthia's Togepi, Riley's Riolu), received from the script's speaker. `RESULT` 1, or 0 when the team is full and nothing was given. The words and the fanfare are the script's. |
| `hatch` | The team's first Egg with no cycles left hatches in its scene (`HatchEgg`; `UI/HatchScreen.cs`) and goes into the Pokédex; the script waits for it. `RESULT` 0 when no Egg is ready. The field runs `common.HatchEgg` when an egg cycle finds one. |

### Gyms

Plan 01 · M9. A Gym's puzzle is the room's own (`puzzle` in its map file, `GymPuzzle`): the Hearthome Gym's doors are chosen, the Veilstone Gym's bags and tyres and the Sunyshore Gym's gears laid out as the player comes in, and a bag is kicked by facing it and pressing the button, all with no script. What a script does to a puzzle is here.

| Command | What it does |
|---|---|
| `pressbutton blue` | The Pastoria Gym's water sets off for the level of a button's colour, `blue` (four tiles), `green` (two) or `orange` (nought), and the script waits while it moves (the original's `PressPastoriaGymButton`; `PastoriaWater`). The room's coordinate events run it as the player steps on a button. |
| `gearbutton normal` | Every gear of the Sunyshore Gym's room turns together, each its own way: `normal` a quarter on, `reverse` a quarter back, `double` a half on, and the script waits while they turn (the original's `PressSunyshoreGymButton`; `SunyshoreGears`). The room's coordinate events run it as the player steps on the button on a gear's hub, every time. |
| `rotatetiles yellow` | Everyone standing on the Mossdeep Gym's arrows of a colour (`yellow`, `blue`, `green`, `purple` or `red`), trainers and statues alike, steps once the way their arrow points, keeping their facing, and turns a quarter anticlockwise; the script waits for the steps as for a walk (plan 21 · H8; Emerald's `moverotatingtileobjects` and `turnrotatingtileobjects`, `MossdeepTiles`). Where they stand lasts until the room is come to again. The room's coordinate events run it as the player steps on a floor switch, every time. Nothing in a room without the puzzle. |
| `flowerclock` | Turns the Eterna Gym's flower clock on to its next time (`VAR_ETERNA_GYM_FLOWER_CLOCK_STATE`, the original's `AdvanceEternaGymClock`; `EternaClock`) and waits while its hands turn and a fountain drains, the camera on them; `camera release` brings it back. `RESULT` is 0 where the clock is at its last time already, 1 when it turned, 2 when a fountain drained too. |
| `platformlift` | The platform of the room's shaft sets off for the top with the player on it, and the script waits while it rises (plan 01 · M9, part 2d; the original's `TriggerPlatformLift`; `LeagueLift`). `RESULT` is 1 when it set off, 0 where it stands at the top already (a League platform never comes down) or the room has none. A passage's coordinate event runs it as the player steps onto the platform's middle; the Champion's room's scene runs it once Cynthia is beaten. |
| `platformlift check` | `RESULT` is 1 when the platform stood at the foot of its shaft as the player came in, 0 when at the top (`CheckPlatformLiftNotUsedWhenEnteredMap`): a passage's `OnEnter` asks, and leaves its trigger dead for a platform that has been ridden. |

### Field moves and key items

Plan 02 · S2. These do what a move or an item does; whether it may be used is the script's to ask first
(`if knows "Cut"`, `if badge forest`), or the party menu's, which has asked before a `Use...` script runs.

| Command | What it does |
|---|---|
| `usemove "Cut"` | "{user} used Cut!", then the move's cut-in (the Pokémon on a band across the screen, with its cry). As the band closes, the obstacle the script belongs to gives way (Cut and Rock Smash). `{user}` in a line is the Pokémon that used it: the one chosen in the party menu, or the first of the team who knows the move. The move must be a field move. |
| `surf` | The player rides out onto the water ahead and the script waits for the step. `RESULT` is 0 where there is no water to ride out on. |
| `climb` | Up or down the waterfall or rock face ahead, to its end. `RESULT` 0 where there is none. |
| `dive` | Down from the dark water under a surfer to the same tile of the sea floor below, or up from the sea floor to the same tile of the sea above, behind a fade with the dive's sound (plan 21 · H5; `FieldMovement.CanDive` and `CanSurface`). Never hurried: a skipped scene stops before it. `RESULT` 0 where neither way is open, and nothing happens. |
| `fly` | Through a fade to the town chosen on Fly's map, in front of its Pokémon Center (or the player's house in Twinleaf Town). |
| `teleport` | Through a fade to the town of the Pokémon Center last gone into. |
| `escape` | Through a fade out of the caves, to where the player went into them (Dig, an Escape Rope). |
| `sweetscent` | Draws out a wild Pokémon of the place where the player stands, on land or water, and battles it. `RESULT` is 0 when nothing lives there. |
| `smashencounter` | After a rock is smashed: where the place keeps Pokémon under its rocks (Hoenn's areas, Emerald's `rock_smash_mons` and rate; plan 21 · H4), one may come out, and it is battled. `RESULT` is 1 when one did, 0 when the rock hid nothing (always, in Platinum's places). | The older name `rocksmash` is the same command; HeartGold's table (plan 20 · J9) counts its rate in a hundred and its rock is the tile ahead, 90 and 10 for its two slots.
| `headbutt` | After Headbutt is used on the tree in front (plan 38 · EX4): the tree shakes, and where an area of Johto lists the tree (HeartGold's trees, `WorldAreaFile.Headbutt`) a Pokémon of its table may fall out and is battled (`Overworld/HeadbuttTrees.cs`). `RESULT` is 1 when one did, 0 when nothing fell (always, outside Johto and for a tree no area lists). | Which table a tree gives follows from the trainer number and the tree's number with no draw; only the shake draws (rulings, "Headbutt trees"). `common.HeadbuttTree` and `common.UseHeadbutt` use it.
| `poketch on` | Gives the player the Pokétch. |
| `poketchapp PartyStatus` | Puts an app on it, by its name in the original's list (`PoketchApp`). |
| `safari start`, `safari end` | Starts the Great Marsh's Safari Game (30 Safari Balls, 500 steps; the fee is the script's own `takemoney`) or ends it (plan 01 · M7). While one is on, every wild Pokémon is met in a Safari battle, and its last step or ball runs `common.SafariTimeUp` or `common.SafariOutOfBalls`. `safari start 600` is a game of another number of steps (plan 19 · K6: FireRed's Safari Zone in Fuchsia City), and the two common scripts send a player of Kanto back to its entrance. `safari start endless` is HeartGold's game (plan 20 · J8, part b): thirty balls and no steps, over when the last ball is thrown or the player walks out; the panel over the field shows the balls alone, and the common scripts send a player of Johto back inside the Safari Zone's gate. Emerald's is `safari start 500` at Route 121's gate (plan 21 · H6, part b), and the common scripts send a player of Hoenn back to that gate's door with `VAR_SAFARI_ZONE_STATE` 1, which its arrival walks out past the counter. |
| `safari objects`, `safari objects 4` | The Johto Safari Zone's Area Customizer (plan 38 · EX8): the area numbered (from 1) or, with no number, numbered by the script's RESULT from 0, in the machine's order (Plains, Meadow, Savannah, Peak, Rocky Beach, Wetland, Forest, Swamp, Marshland, Wasteland, Mountain, Desert; `SafariObjects.AreaKeys`) opened on the shared decorating screen to set the Owner's objects down, and the script waits for the screen. RESULT is then 1, or 0 where the number names no area (backing out of a `choose`). What is left standing is kept and laid out in the zone as the screen closes; a host with no screen notes the area (`HeadlessScriptHost.Arranged`). Who may use it is the script's to ask (`if var VAR_UNK_4057 >= 6`). |
| `safari reserve`, `safari reserve 2` | Unova's Floccesy Reserve (plan 38 · EX9): the ground numbered (from 1) or, with no number, by the script's RESULT from 0, in the ranger's order (Meadow, Woods, Crags; `UnovaReserve.Grounds`), arranged on the same screen as `safari objects`, the script waiting for it. RESULT is 1, or 0 where the number names no ground. The reserve's game itself is `safari start 500`, whose common ends send a player of Unova back to its gate with `VAR_UNOVA_RESERVE` 2. |
| `bugcontest open`, `on`, `start`, `balls`, `caught`, `keep`, `release`, `judge`, `results`, `prize`, `end` | The National Park's Bug-Catching Contest (plan 15 · E5; `Models/BugCatchingContest.cs`, HeartGold's rules). `open` is 1 on a contest day (Tuesday, Thursday, Saturday), `on` 1 while a contest is under way and not yet judged. `start` sets the team aside but for its first Pokémon able to fight, gives twenty Sport Balls and twenty minutes, draws the five others and shows them in the park (`FLAG_BUG_CONTESTANT_<NAME>`) with the park's own people kept away (`FLAG_BUG_CONTEST_UNDER_WAY`); RESULT 0 for a team with nobody able. While one is on, a wild Pokémon of the park's grass is the contest's table's, BAG is the Sport Ball, a catch is the contest's, a second runs `common.BugContestSwap`, the last ball `common.BugContestOutOfBalls` and the twenty minutes `common.BugContestTimeUp`. `balls` is the Sport Balls left, `caught` 1 while a Pokémon is kept (`{bugmon}`); `keep` keeps the one just caught (`{bugnew}`) in its place and `release` lets it go. `judge` judges the six by HeartGold's score (RESULT the place, 0 first to 3 none of the three; `{score}`, `{prize}`), `results` opens the board, `prize` gives the prize as `give` does, and `end` gives the team back with the catch (RESULT 1 on the team, 2 in the PC, 0 nothing caught) and sends the others home. |
| `athlon able`, `athlon open`, `athlon points` | The Pokéathlon (plan 15 · E6; `Models/Athlon.cs`). `able` is 1 when the team has three that may compete (no Eggs). `open` opens the Pokéathlon's screen on the courses and waits: a course chosen, three of the team, its three events and the scoreboard, which records the course and earns its points; RESULT is the player's place (1 to 4), or 0 when the screen was left before a course began. Never in a hurry: a scene stops before it. `points` is the Athlete Points held. `HeadlessScriptHost.AthlonPlace` and `AthlonScore` say what a test's course comes to. `athlon records` opens the records board (each course's best score and medal) and `athlon shop` the Athlete Shop (the shop's screen with the dome's stock, paid in Athlete Points), each waited out (plan 15 · E8). `athlon earned shoes|clothes|flag|pokegear|ball|statue` is 1 where that honour of the halls under the lobby is earned (`AthlonRecords.Has`; the rulings' "The Pokéathlon", the bonuses), which the halls' signs ask. |
| `tide` | Shoal Cave's tide (plan 21 · H8, part d; Emerald's `UpdateShoalTideFlag`, `Overworld/ShoalTide.cs`): when the player has just come in from outdoors (`IScriptHost.CameInFromOutdoors`: the place left was open country and no cave), `FLAG_SYS_SHOAL_TIDE` is set if the tide is high at the hour (`IScriptHost.Hour`: from midnight to three, nine to three and nine to midnight) and cleared if it is low; coming from inside, it is left as it was, so the tide never turns under someone in the cave. The entrance room's `OnTransition` runs it, and `world.json`'s swaps lay the high tide's chunks over the two upper rooms while the flag is set. Nothing to see: a hurry passes it. `HeadlessScriptHost.Hour` and `CameInFromOutdoors` say what a test's clock and arrival are. |
| `ride "Tauros"`, `ride off` | On the back of one of the Ride Pager's Pokémon on land (plan 23, wave 91: Tauros, Stoutland, Mudsdale, `RidePager.LandRides`), or off it: `TravelMode.Riding`, at a run's pace, the player drawn sitting on its field sprite. Refused where the place offers no riding (the region's `movement.modes` lists `Ride`: Alola's), where the ride's flag isn't set, indoors, on the water, on the Bicycle or mid-step. `RESULT` 1 where it happened, else 0; the built-in `RIDING` is 1 while the player rides. A headless host writes `ride Tauros`, `ride off` or `ride refused Tauros`. `common.RidePager` (the key item) asks which to call, and a charging Tauros runs `common.TaurosCharge` on a cracked rock it runs into. |
| `bicycle on`, `bicycle off` | Puts the player on the Bicycle or takes them off it, with the riding song (plan 19 · K6: FireRed's `ForcePlayerOntoBike`, which Kanto's Cycling Road does to whoever comes onto it through its gates); nothing on the water. |
| `partner cheryl "cheryl_eterna_forest"` | Someone of the map travels with the player (plan 02 · S6; `Follower`): they walk a step behind, onto each tile the player leaves, and are never in the player's way (walking back into them swaps the two round). While they do, the team is healed after every battle that isn't lost, every Pokémon met in the grass comes with a second and the partner battles beside the player, two trainers who see the player at once come together for a tag battle, the Bicycle, the rods, an Escape Rope and the field moves that leave the place can't be used, and losing leaves them behind. The player gets off the Bicycle. Saved. |
| `partner off` | They stop, where they stand. |
| `turnback` | Aims the doors of the Turnback Cave room the player has just come into, as the original's `InitTurnbackCave` does (plan 01 · M8; `TurnbackCave`): the door they came in by leads back to the entrance, the other three on, to Giratina's room once `VAR_TURNBACK_CAVE_PILLARS_SEEN` is 3, to the entrance once `VAR_TURNBACK_CAVE_ROOMS_VISITED` is 30, and otherwise to a pillar's room one time in four or to one of the next pillar's six rooms. The room's own `OnEnter` keeps the counts and calls it. |

### Wild Pokémon

Plan 06 · R13. What the game remembers of its wild Pokémon beyond the tables (`Models/SpecialEncounters.cs`).

| Command | What it does |
|---|---|
| `honeytree status` | `RESULT` is the honey tree the player faces: 1 bare (no honey, or its day is over), 2 slathered but nothing has come yet, 3 something waits (`HoneyTrees.Status`). |
| `honeytree slather` | A day of honey on the tree faced, and what it will draw (`HoneyTrees.Slather`). The Honey is the script's own `take`. |
| `honeytree battle` | Battles whatever came to the tree faced, which takes the honey with it. A battle lost ends the script. |
| `swarms on` | Swarms begin (`SpecialEncounter_EnableSwarms`): from now on one place of a region's list has one each day (Sinnoh's 22, Johto's 20: HeartGold's table, where each place is met in the grass, on the water or on a line; plan 20 · J13, part c). `{swarm}` and `{swarmplace}` follow the region the script runs in. |
| `trophygarden` | Mr. Backlot brings one more Pokémon to the Trophy Garden (`TrophyGarden_AddNewMon`); `{trophygarden}` names it. |
| `roamer start "Mesprit" [kanto\|kalos]` | Sets a roaming Pokémon loose (`RoamingPokemon_ActivateSlot`): Mesprit, Cresselia, Darkrai, Moltres, Zapdos or Articuno, made afresh at its level and full HP, somewhere at random; Raikou or Entei (plan 20 · J7, HeartGold's two) roam Johto's routes instead, Latias or Latios Hoenn's; with `kanto`, Raikou, Entei or Suicune is FireRed's beast at level 50 on Kanto's routes (plan 29 · LS9), a slot of its own with its variable `VAR_ROAMING_KANTO_<SPECIES>_STATE`; with `kalos`, Articuno, Zapdos or Moltres is X and Y's bird at level 70 on Kalos's routes (plan 23 · Z4b), with its variable `VAR_ROAMING_KALOS_<SPECIES>_STATE`, which says 4 (`Roamers.Resting`) once it has fled twelve times and settled (its count `VAR_ROAMING_KALOS_<SPECIES>_FLED`). The level is the host's `LevelHere` of the slot's, so a roamer set loose in a region crossed into is met at its levels. |
| `lottery draw` | The Lottery Corner's draw (plan 06 · R14a; `Models/Lottery.cs`): `RESULT` is how many of the day's ticket's digits, from the right, match the ID number of the original trainer of a Pokémon on the team or in the boxes, at best (0 to 5); `{winner}` names it. |
| `berry status` | The patch of soil the script belongs to (plan 06 · R14a; `Overworld/BerryPatches.cs`): `RESULT` is its stage, 0 bare, 1 planted, 2 sprouted, 3 growing, 4 in flower, 5 in fruit; `{berry}` and `{yield}` say what grows and how many. |
| `berry mulched` | `RESULT` 1 when mulch is laid on the patch, and `{mulch}` names it. |
| `berry berries` | `RESULT` 1 when the bag holds a berry that grows; `berry mulches` the same for a mulch. |
| `berry mulch` | Lays the item last chosen with `chooseitem mulch` on the bare patch, taken from the bag. |
| `berry plant` | Plants the berry last chosen with `chooseitem berries`, taken from the bag: wet soil, the best rating, growing at once. |
| `berry water` | Waters the patch to the full. |
| `berry pick` | Picks what is in fruit into the bag, leaving bare soil with no mulch; `RESULT` is how many. |
| `berry pot` | Plan 39 · CR5, Johto's Berry Pots (`common.BerryPots`): the pot `RESULT` names (0 to 3, from a `choose`) is the patch the `berry` words after it tend, in place of the soil the script belongs to. |
| `berry crossed` | Plan 39 · CR5: `RESULT` 1 when the last `berry pick` held one of its cross, and `{crossed}` names the berry; 0 otherwise. With the crafting kit in the bag, `berry plant` notes a cross on it and on every soil of the eight tiles round it (or the pots beside it) growing a berry of a pair of `recipes.json`'s `crosses`, and `berry pick` of a noted patch draws once, before it is picked bare, for one of its fruit to be the cross. |
| `apricorn tree` | The Apricorn tree the script belongs to (plan 20 · J6; `Models/Apricorns.cs`, `common.ApricornTree`): `RESULT` is 0 bare (picked today), 1 with its fruit on, 2 with its fruit on and the Box full of that colour; `{apricorn}` names the colour ("Red Apricorn") and `{ball}` the ball it becomes. |
| `apricorn pick` | Takes the tree's Apricorn into the Apricorn Box: `RESULT` 1, or 0 where it is bare or the Box is full of that colour; `{apricorns}` is how many of the colour the Box holds now. A tree bears one a calendar day. |
| `apricorn box` | Opens the Apricorn Box (`UI/ApricornBoxScreen.cs`) and waits for it to be put away. |
| `apricorn held` | `RESULT` is how many colours of Apricorn the Box holds, 0 for none. |
| `apricorn count red` | `RESULT` and `{apricorns}` are how many Apricorns of the colour (`red`, `blue`, `yellow`, `green`, `pink`, `white`, `black`) the Box holds; `{apricorn}` and `{ball}` name it and its ball. |
| `apricorn order red` | Kurt's order (plan 20 · J6): takes every Apricorn of the colour out of the Box to be made into balls, ready from the next calendar day. `RESULT` and `{apricorns}` are how many; 0, and nothing taken, with none of the colour or an order already in hand. |
| `apricorn status` | `RESULT` is 0 with no order in hand, 1 with Kurt at work, 2 with the balls ready to collect; `{apricorn}`, `{apricorns}` and `{ball}` name the order's colour, count and ball. |
| `apricorn collect` | Hands over a finished order into the bag, silently: `RESULT` and `{apricorns}` how many (0 if none is ready), `{ball}` and `{item}` the ball. |
| `photo take` | Cameron's photograph (plan 20, part q; `Models/PhotoAlbum.cs`, `common.Cameron`): puts a photograph of the player and the team's first Pokémon that is no Egg, at the area of the person the script belongs to and today, at the album's end. `RESULT` 1, or 0 with the album full (36) or a host that keeps no album. |
| `photo album` | Opens the photo album (`UI/PhotoAlbumScreen.cs`, Cianwood City's studio) and waits for it to be put away. |
| `photo count` | `RESULT` is how many photographs the album holds. |
| `photo book` | Opens the player's photo book (plan 43 · LF4; `UI/PhotoBookScreen.cs`, `Models/PhotoBook.cs`) and waits for it to be put away. |
| `photo studio` | The photo studio opened over the field (plan 43 · LF5; `UI/StudioScreen.cs`, `Data/photo-studio.json`) and the script waits for it to be left: backdrop, pose, face, a Pokémon of the team and its side, stickers of Seals owned and a frame; TAKE keeps the picture in the photo book with its composition. The studio's gift frame is set by the photographer's own script (`FLAG_PHOTO_STUDIO_FRAME_GIVEN`). |
| `photo booked` | `RESULT` is how many photographs the photo book holds. |
| `photo spot "<id>"` | A photo spot's plate read (plan 43 · LF4; `Data/photo-spots.json`): photo mode opens on the spot's view with POSE and FACE alone and the script waits; `RESULT` 1 once a photograph is taken (kept in the photo book), 0 if left without one or nothing opened (a full book). With no window a record with no picture is kept at once. |
| `wardrobe salon` | The salon's chair (plan 43 · LF3; `UI/SalonScreen.cs`): the cut, the hair's colour, the eyes and the skin, each paid at the chair; waits until it is left. |
| `wardrobe dye "<boutique>"` | A boutique's dye house (plan 43 · LF3): a garment owned, a dye of `clothes.json`, the fee and the dye's berry from the bag; waits until it is left. |
| `wardrobe give "<id>"`, `wardrobe find "<id>"` | A garment of `clothes.json` handed over or picked up (plan 47 · WD7a): into the wardrobe, with a fanfare and two lines; no screen. The script keeps its own flag, so it happens once. A ball of the field may hold such a script in place of an item (`npcType` `ItemBall` with a `script` and a `hiddenBy`), and so may one of an open map's place (a person whose `look` is `ItemBall`, with the same two; plan 47 · WD7c). |
| `globallink check` | The Global Link counter (plan 07 · O7): `RESULT` 1 when the options name an online server (`OnlineServer` in `settings.json`), else 0. The headless host says 0 unless a test sets `OnlineServerSet`. |
| `globallink` | Opens the Global Link counter (`UI/GlobalLinkScreen.cs` over `Online/GlobalLinkSession.cs`, plan 07 · O5): the friend code, a link code made or typed, and a trade room whose trades are written into the slot before the server is told. Waits for it to be left. |
| `lottery boxed` | `RESULT` is 1 when the last draw's winner is in the boxes, 0 when on the team (which wins a tie). |
| `lottery weekly` | Johto's lucky number draw (plan 42 · PS3): as `lottery draw` with the week's ticket (`Lottery.WeeklyTicket`, today and the trainer number), which `{luckynumber}` says; `lottery boxed` and `{winner}` follow it. A `FLAG_WEEKLY_` flag goes when a new week begins. |
| `survivepoison VAR_X` | The team's Pokémon at the place the variable gives comes through the poison if it is down to one hit point: cured, `RESULT` 1; otherwise 0. |

### The Super Contests

Plan 06 · R17a. A Super Contest is held by `Models/SuperContests/` (the contest, its dance, its acting; `docs/mechanics/rulings.md`, "Super Contests") on `UI/SuperContestScreen.cs`; the Fashion Case (`FashionCase`, saved) holds the accessories a Pokémon is dressed up with. One command, as the original's `NewContest`, `OpenPartyMenuForContest`, `RunContestApplication`, `EndContest`, `CheckPlayerMonHasRibbon` and `GetFirstTimeVictoryAccessory` are six, and one for `Common_GiveAccessory`.

| Command | What it does |
|---|---|
| `supercontest rank normal` | The rank to be entered: `normal`, `great`, `ultra` or `master`. `RESULT` is left alone (so a menu's answer can pick it line by line). |
| `supercontest category cool` | The contest: `cool`, `beauty`, `cute`, `smart` or `tough`. |
| `supercontest mode official` | What is held: `official` (a whole contest, for a ribbon) or one round for practice, `visual`, `dance` or `acting` (at the Normal Rank whatever rank is set). |
| `supercontest check` | Whether the Pokémon last chosen with `choosepokemon` (its place is `RESULT`) may enter (`CheckContestEligibility`): `RESULT` 0 it may, and it is the one `enter` enters; 1 none was chosen; 2 an Egg or fainted; 3 it lacks the ribbon of the rank before; 4 it knows fewer than two moves. |
| `supercontest enter` | Holds the contest for the Pokémon checked, and the script waits for it. `RESULT` is the player's place, 0 for the winner (in a practice round, how many did better). A win has already given the ribbon, the friendship and the accessory. |
| `supercontest ribbon` | `RESULT` 1 when that win gave a ribbon the Pokémon hadn't; `{ribbon}` names it. |
| `supercontest prize` | `RESULT` 1 when that win put its accessory in the Fashion Case; `{accessory}` names it. |
| `supercontest photo` | The photograph in the frame of the contest last named with `supercontest category` (plan 06 · R17b; `ContestPhotoHasData`): `RESULT` 1 and the photograph is shown, the script waiting until it is closed, or 0 for an empty frame. |
| `supercontest fashioncase` | What comes with the Fashion Case (plan 06 · R17b; the original's Jubilife City scene): five draws among the six fluffs, five among the six feathers and moustaches after them, and three backdrops (the first, and two different ones of the eight after it). Without a word; the item is the script's to `give`. |
| `giveaccessory "Glitter Powder" [2]` | An accessory (`contests.json`'s names) into the Fashion Case, with the item fanfare and the lines that say so. `RESULT` 1, or 0 and not a word when the case has no room for it (nine of a kind, one of the kinds that come alone). |

`{contestant}` is the Pokémon checked for the contest, `{ribbon}` the ribbon the last contest gave, `{accessory}` the accessory last given or won.

### Hoenn's contests and the Berry Blender

Plan 21 · H11. Hoenn's contest is a different game from the Super Contest: `Models/Contest/AppealRound.cs` (four Pokémon, five rounds of four appeals; `docs/mechanics/rulings.md`, "Hoenn's contests and Pokéblocks") on `UI/AppealScreen.cs`. `appeals` is the commands of `contest_hall.inc` in one; `pokeblock` those of `berry_blender.inc` and the Pokéblock Case.

| Command | What it does |
|---|---|
| `appeals rank normal` | The rank to be entered: `normal`, `super`, `hyper` or `master`. `RESULT` is left alone. |
| `appeals category cool` | The contest: `cool`, `beauty`, `cute`, `smart` or `tough`. |
| `appeals check` | Whether the Pokémon last chosen with `choosepokemon` (its place is `RESULT`) may enter (`GetContestEntryEligibility`): `RESULT` 0 it may; 1 none was chosen; 2 an Egg or fainted; 3 it lacks the ribbon of the rank before; 4 it may, having won this rank already. 0 and 4 are the Pokémon `enter` enters. |
| `appeals enter` | Holds the contest for the Pokémon checked, and the script waits for it. `RESULT` is the player's place, 0 for the winner; a win at the Master Rank sets `FLAG_HOENN_CONTEST_MASTER_<QUALITY>`. A win has already given its ribbon, and the contest is counted and hung on the Contest Hall's wall. |
| `appeals ribbon` | `RESULT` 1 when that win gave a ribbon the Pokémon hadn't; `{ribbon}` names it. |
| `appeals prize` | `RESULT` 1 when a Luxury Ball is due: a win of a Master Rank the Pokémon had won already. The script gives it. |
| `appeals painter` | `RESULT` 1 when the painter comes: a Master Rank win of 800 points or more. |
| `appeals hang` | The painter takes the picture to the Lilycove Museum (`FLAG_<QUALITY>_PAINTING_MADE`); `RESULT` 1 when the Artist Ribbon went with it (once for a Pokémon), `{ribbon}`. |
| `appeals records [won]` | The contests entered (or won) in all. |
| `appeals winner 1` | The Contest Hall's wall at a place, 1 to 6, the newest first: `RESULT` 1 when a winner hangs there, `{wall}` the trainer and `{wallmon}` the Pokémon. |
| `appeals painting cool` | Plan 21 · H11, part b. The museum's painting of a quality (`cool`, `beauty`, `cute`, `smart`, `tough`): `RESULT` 1 when one hangs, `{wall}` the trainer and `{wallmon}` the Pokémon. |
| `appeals paintings` | `RESULT` how many of the museum's five paintings hang (`CountPlayerMuseumPaintings`). |
| `appeals view cool` | Looks at the painting of a quality in a screen of its own and waits for it (`ScriptScreen.ContestPainting`; the Fashion Case's viewer on a painting): `RESULT` 1 when one hangs and was shown, 0 with the frame empty and nothing shown. |
| `pokeblock taste` | `RESULT` 1 when the first of the team's nature likes a flavour, and `{taste}` is the colour of Pokéblock of it (Mossdeep's black belt, `GetPokeblockNameByMonNature`); 0 for the five natures with no taste. |
| `pokeblock blend 2` | The Berry Blender with so many others (1 to 3) at the drum: the bag chooses the player's berry, the blender plays and the script waits; `RESULT` 1 when a Pokéblock went into the case, 0 when the player backed out or the case was full. |
| `pokeblock count` | How many Pokéblocks the Pokéblock Case holds. |
| `pokeblock feeder` | Hoenn's Safari Zone's feeders (plan 21 · H11, part d; `Models/PokeblockFeeders.cs`, Emerald's `GetPokeblockFeederInFront`): `RESULT` 1 when a Pokéblock already lies on the feeder before the player, with `{feeder}` its name; else 0. |
| `pokeblock place` | Asks which of the case's Pokéblocks to set down on the feeder before the player and sets it there for a hundred steps of the Safari Game (`SafariZoneActivatePokeblockFeeder`), taking it out of the case; `RESULT` 1 with `{feeder}` its name, 0 when the player backed out, had none, or all ten of the zone's places are taken. Stops a hurry. |
| `pokeblock lady` | Lilycove's Contest Lady (plan 21 · H12, part n; `Models/ContestLady.cs`): asks which of the case's Pokéblocks to give her Pokémon, takes it out of the case and judges it by the condition in `VAR_HOENN_CONTEST_LADY` (1 to 5), counting a good one or another; `RESULT` 0 backed out, 1 not its flavour, 2 its flavour. |
| `pokeblock full` | `RESULT` 1 when the case can take no more (forty). |

`{contestant}` is the Pokémon checked, `{ribbon}` the ribbon last given. A menu that leads back to a menu is hundreds of ways for the tests that play every way through a script: the receptionist's explanations end the talk.

### The Lilycove Lady

Plan 21 · H11, part c; `docs/mechanics/rulings.md`, "The Lilycove Lady". Emerald's Favor Lady in Lilycove's Pokémon Center
(`Models/LilycoveLady.cs`, `lilycove_city_pokemon_center_1f.txt`): what she remembers is the story's own variables
(`VAR_HOENN_FAVOR_LADY`, `_BEST`, `_GIVEN`).

| Command | What it does |
|---|---|
| `favorlady which` | The kind of thing she wants, 0 to 5 (slippery, roundish, whamish, shiny, sticky, pointy), drawn on the script's die the first time she is asked. |
| `favorlady give` | Takes the item last chosen with `chooseitem gift` out of the bag and counts it: `RESULT` 0 when it isn't of her kind, 1 when it is, 2 when it is the fifth of her kind or the one she wants most, which earns the favour's prize. |
| `favorlady new` | A new favour drawn and the count put back to nought, once the prize is given (`RESULT` the new favour). |
| `cyclingroad finish` | The Seaside Cycling Road's run judged (plan 21 · H12, part k; Emerald's `FinishCyclingRoadChallenge`): the frames and collisions the game counted since `VAR_CYCLING_CHALLENGE_STATE` 1 began a run, kept as the last run and as the best where faster; `RESULT` Emerald's mark, 0 to 10; the run's state goes to 3. `{cycling:TIME}`, `{cycling:COLLISIONS}`, `{cycling:BEST_TIME}` and `{cycling:BEST_COLLISIONS}` say them. The built-in `BIKE` is the bicycle ridden (1 the Acro Bike, 2 the Mach Bike, 3 Platinum's, 0 on foot). |
| `cyclingroad record` | `RESULT` 1 when a best run is kept, 0 when none is. |

### Ball Capsules, Seals and ribbons

Plan 06 · R17b; `docs/mechanics/rulings.md`, "Ball Capsules, Seals and ribbons". The Seal Case (`SealCase`, saved) holds
the Seals and the twelve Ball Capsules; a Pokémon's ribbons are on the Pokémon. A ribbon's command is about the first
of the team that is no Egg, as the original's givers all are.

| Command | What it does |
|---|---|
| `seal give "Heart Seal A" [3]` | So many of a Seal (its name, or the original's constant, `HEART_SEAL_A`) into the Seal Case, without a word: `RESULT` 1, or 0 and none given where that would pass ninety-nine of the kind. `{seal}` and `{seals}` say which and how many. |
| `seal first` | The five Seals that come with the Seal Case (a Heart, two Stars, a Foamy and a Song Seal, each drawn). `RESULT` is how many went in. |
| `seal unown` | The Seals Solaceon Town's boy gives for the team's first Unown, ten of its shape's letter: `RESULT` 0 with no Unown; 1 given, with `{wearer}` the Unown and `{seal}`, `{seals}` what it brought; 2 for the shape he was shown last this visit, or a kind that is full. |
| `seal count` | `RESULT` is how many kinds of Seal the player has. |
| `seal capsules` | Opens the Ball Capsules, and the script waits until the screen is closed. |
| `seal shop` | Opens the Seal merchant's stall with the day's seven Seals, and the script waits. |
| `ribbon has RIBBON_FOOTPRINT` | `RESULT` 1 when the first of the team that is no Egg has the ribbon (the original's constant, or `today` for the ribbon of this day of the week, or `offer` for the one the Ribbon Syndicate offers it next). `{wearer}` names the Pokémon and `{ribbon}` the ribbon. |
| `ribbon give RIBBON_FOOTPRINT` | Puts the ribbon on that Pokémon, without a word: `RESULT` 1 when it hadn't it. `today` and `offer` as above. |
| `ribbon count` | `RESULT` is how many different ribbons the team shows between them (`CountPartyRibbons`). |
| `ribbon offer` | `RESULT` is the price of the ribbon the Syndicate offers that Pokémon next (10000, 100000, 999999), 0 once it has all three; `{ribbon}` names it. |
| `ribbon effort` | `RESULT` 1 when that Pokémon's effort values are full (510). |
| `ribbon feeling` | How Dr. Footstep reads that Pokémon's friendship, `RESULT` 1 to 5 (5 at 255). |

`{seal}` is the Seal last given and `{seals}` how many of it, `{wearer}` the Pokémon the last `ribbon` command or
`seal unown` was about, and `{ribbon}` the ribbon the last `ribbon` command named (the last contest's until one does).
`halloffame` gives every Pokémon of the team that is no Egg the Sinnoh Champ Ribbon as it records the team.

### The Underground

Plan 06 · R16a; `docs/mechanics/rulings.md`, "The Underground". What the player has below ground is the
`UndergroundState` (saved): the bag's Spheres, traps, goods and treasures, the base and its PC, the records.

| Command | What it does |
|---|---|
| `underground give trap "Bubble Trap"` | A trap into the bag below ground, without a word: `RESULT` 1, or 0 with forty already. The name is the trap's own, or the original's constant (`TRAP_BUBBLE`). |
| `underground give sphere red [12]` | A Sphere of a kind (`prism`, `pale`, `red`, `blue`, `green`) and a size (1 if left out) into the bag below ground: `RESULT` 1, or 0 with forty already. |
| `underground give good "Plain Table"` | A good into the PC of the player's base (whether there is a base yet or not): `RESULT` 1, or 0 with two hundred there. |
| `underground room` | `RESULT` 1 while the base's PC has room for another good. |
| `underground flags` | `RESULT` is how many flags the player has brought home. |
| `underground down` | Down through the ground where the player stands, as the Explorer Kit goes: `RESULT` 0 where it can't be used. |
| `underground up` | Back up to where the player went down. |
| `underground mine` | Opens the game of the wall ahead, and the script waits until it is over: `RESULT` 0 if the wall holds nothing. |
| `underground hiker` | Opens the trade of the hiker whose script this is, and the script waits. |
| `underground pc` | Opens the lists of the player's base's PC, and the script waits. |
| `underground bag` | Opens the bag below ground, and the script waits. |
| `underground cantake` | `RESULT` 1 when the flag of the digger whose base the player is in can be taken: no flag is being carried, and theirs wasn't taken today. |
| `underground takeflag` | Takes it: `RESULT` 1 when it was taken. |
| `underground home` | Puts a flag being carried up on the player's own PC: `RESULT` 0 with none carried, 1 put up, 2 put up and the base's own flag bettered by it. |

`{thing}` is what the last `underground give` gave, and `{digger}` the digger whose base the player is in, whose
flag is carried, or whose was last brought home.

### Hoenn's secret bases

Plan 21 · H10; `docs/mechanics/rulings.md`, "Secret bases". The player has one base at a time (`SecretBaseSave`, saved)
and a decoration PC (`StoredDecoration`s, saved). The game starts `common.SecretBaseSpot` when a spot is faced and
`common.SecretBasePC` when a base's PC is; Secret Power from the party menu runs `common.UseSecretPower`.

| Command | What it does |
|---|---|
| `openbase` | The spot in front becomes the player's base (the one before emptied, everything in it back in the PC) and the player goes in, to stand before its PC: `RESULT` 0 with no spot in front. A warp: the script goes on in the room. |
| `openbase check` | `RESULT` 0 with no spot in front, 1 at a spot while the player has no base, 2 at the player's own base, 3 at another spot while the player has a base elsewhere, 4 at a friend's base mixed in at the record desk (plan 40 · GE10), where the player's own is not. Nothing to see: a hurry passes it. |
| `openbase kind` | `RESULT` is the kind of the spot in front, in Emerald's order: 1 a red cave's indent, 2 a brown, 3 a blue, 4 a yellow, 5 a tree, 6 a shrub; 0 for none. |
| `openbase enter` | Into the player's base, inside its door. |
| `openbase visit` | Into the friend's base at the spot in front (plan 40 · GE10), inside its door: laid out with what stood in it and its owner standing by the PC, a friend's trainer battled as the friends' hall's are, the door leading back to the spot. `RESULT` 0 with none there. |
| `openbase pc` | Opens the decorating over the base's floor (the shared `DecorationScreen`), and the script waits: `RESULT` 0 outside the player's own base. |
| `openbase packup` | Everything in the base back into the PC, the base given up, and the player out to where its spot is faced from. |
| `openbase move` | Plan 43 · LF7: the home's door moved to the spot faced, in any region with spots; the room and everything in it as they were, and the player into it. |
| `openbase movein` | Plan 43 · LF7, at the home's PC: the home takes the room the spot its door stands at would make, the room left keeping its layout for when it is come back to. `RESULT` 0 where the door's room is the home's own already. |
| `openbase bedroom` | Plan 43 · LF7, at the computer of the player's bedroom at home in any region: the shared decorating over the room's floor from the decoration PC, twelve pieces at most, each region's room a layout of its own, and the script waits. The tiles the room's scenes and steps need stay clear, and nothing may shut a way off. `RESULT` 0 outside a bedroom. |
| `openbase give "Red Brick"` | A decoration into the PC, without a word: `RESULT` 1, or 0 with no room for its kind (ten desks, chairs, plants, posters and cushions, thirty ornaments and mats, forty dolls). `{thing}` names it. |
| `openbase buy "Red Brick"` | As a decoration shop does: `RESULT` 1 bought (its price taken, the decoration in the PC), 0 short of money, 2 no room for its kind. `{thing}` names it. |
| `openbase trade "Kiss Poster" 16` | As the Battle Frontier island's decoration clerks do (plan 21's leftovers): for that many Battle Points. `RESULT` 1 traded, 0 short of points, 2 no room for its kind; `{thing}` and `{price}`. |
| `openbase room "Red Brick"` | `RESULT` 1 while the PC has room for one more of the decoration's kind. |

A decoration is named by `decorations.json`'s name (`Red Brick`) or its constant (`DECOR_RED_BRICK`).

### Fossils, the Game Corner, the Villa and Pal Park

Plan 06 · R16b; `docs/mechanics/rulings.md`, "Fossils, the Game Corner, the Villa and Pal Park". The Coin Case's
coins and the Catching Show are the game's `Pastimes` (saved); the Villa's furniture and visitors are the story's
own flags and variables (`FLAG_VILLA_FURNITURE_…`, `VAR_RESORT_VILLA_VISITOR`).

| Command | What it does |
|---|---|
| `fossil count` | `RESULT` is how many Fossils the bag holds, of whatever kind. |
| `fossil choose` | Picks the Fossil to revive, asking which when the bag holds more than one kind: `RESULT` 1, or 0 with none chosen. `{item}` names it and `{thing}` what it was. |
| `fossil revive` | Takes the Fossil chosen and remembers its species (`VAR_REVIVED_POKEMON_SPECIES`): `RESULT` 0 if it couldn't. |
| `fossil ready` | `RESULT` 1 while a revived Pokémon waits to be collected; `{thing}` names it. |
| `fossil give`, `fossil give 5` | Hands it over at level 20, or at the level given (plan 19 · K6, part b: Cinnabar Island's lab, as FireRed's, at 5): `RESULT` 1 into the team, 2 into a box, 0 with none waiting. |
| `gamecorner coins` | `RESULT` is what the Coin Case holds. `{coins}` in a line says it. |
| `gamecorner room 500` | `RESULT` 1 when that many more fit (the case holds 50,000). |
| `gamecorner add 50`, `gamecorner take 50` | Puts coins in or takes them out, all or none: `RESULT` 1 when it did. |
| `gamecorner slots 3` | Sits the player at a machine of that number (0 to 11: its mood is the day's deal for it) and waits until they get up. |
| `gamecorner reels 3` | Sits the player at one of Mauville's machines (plan 21 · H12, part n; `Models/ReelMachine.cs`): Emerald's own, with its bias, Pikachu's gauge and Reel Time, its luck the day's for its number (0 to 11), and waits until they get up. |
| `gamecorner prize`, `gamecorner prize mauville` | Asks which of the exchange's prizes (Veilstone's, or Mauville's five TMs: plan 21 · H3, part c): `RESULT` 1, or 0 for none. `{item}`, `{price}` in coins, and `{thing}` the move a TM holds. |
| `gamecorner buy` | Exchanges coins for the prize chosen: `RESULT` 1, or 0 with too few. |
| `gamecorner hiddenpower` | Reads the Hidden Power of the Pokémon `RESULT` names (after `choosepokemon`): `RESULT` 0 with none chosen, 1 when it knows the move, 2 when it doesn't, 3 for an Egg; `{thing}` is the type. |
| `gamecorner wheel 3` | Sits the player at one of Mauville's roulette tables (plan 21 · H12, part o; `Models/RouletteWheel.cs`, `RouletteScreen`, `GameState.RouletteTable`), whose wager is that many Coins a ball (1 the left table, 3 the right): the Coin Case's coins go to the table, the board, the wheel and its ball are played on the table's own screen, and what is left comes back as the player gets up; the script waits. It replaces part k's `gamecorner roulette`, `wager` and `spin`. |
| `gamecorner wheel 6`, `gamecorner streak` | The right table on its service day (plan 21's leftovers; `RouletteWheel.ServiceDayBet`, every Saturday here): six Coins a ball, so every hit pays twice the usual. `streak` is `RESULT` 1 when the sitting just ended beat the most roulette wins in a row (`VAR_HOENN_ROULETTE_WINS_IN_A_ROW`, written as a sitting ends), told once, and `{number}` the most. |
| `gamecorner cointrick` | The Coin Case's clown tosses his coin: `RESULT` 0 or 1, the hand it is in. |
| `gamecorner cabinet match`, `picture`, `pinball` | Sits the player at an arcade cabinet (plan 42 · PS6, PS10): the next stage of the match-three, the next picture of a species seen, or a game of the pinball table; the script waits, and `RESULT` is 1 as it opens. What it wins goes into the Coin Case as it closes. |
| `villa catalogue` | Asks which piece of what the catalogue lists now: `RESULT` 1 for one to order, 2 for one already in the room, 0 for none. `{thing}` names it and `{price}` is its price. |
| `villa choose "Table"` | Names a piece without asking, with the same `RESULT`. |
| `villa is "Piano"` | `RESULT` 1 when that is the piece last chosen. |
| `villa buy` | Pays for the piece chosen, and it is the player's: `RESULT` 0 with too little money. |
| `villa furnish` | Stands what is owned in the room, each piece in its place. |
| `villa owned` | `RESULT` is how many pieces are owned. |
| `palpark check` | `RESULT` 0 when a Catching Show can begin, 1 when the boxes haven't six free places, 2 when six Pokémon don't wait in the park. With nothing waiting, or another day's six, it first lets the day's six visitors come of the species Sinnoh has no other way to, by a fixed rotation by the date (plan 03 · D12a, `PalParkState.Welcome`). |
| `palpark start` | Lets the six loose and hands over six Park Balls: `RESULT` 0 if it couldn't. |
| `palpark go` | Starts the show's clock. |
| `palpark active` | `RESULT` 1 while a show is on. |
| `palpark caught` | `RESULT` is how many of the six are caught. |
| `palpark points catching` | Stops the clock; `RESULT` and `{number}` are a part of the score (`catching`, `time`, `type`) or all of it (`total`). |
| `palpark record` | `RESULT` 1 when the total beats `VAR_CATCHING_SHOW_RECORD`, which then keeps it. |
| `palpark prize` | Hands over the berry the score earns. |
| `palpark store` | Sends the six to the PC boxes, as Pokémon met at Pal Park. |
| `palpark end` | Ends the show and keeps nothing of it: the six go on waiting in the park. |

### The Battle Frontier and the Battle Tower

Plan 06 · R18a; `docs/mechanics/rulings.md`, "The Battle Frontier's frame and the Battle Tower". `frontier` is what
every facility shares (the records are the game's `FrontierRecords`, saved; the prints are the story's own
`VAR_BATTLE_<FACILITY>_PRINT_STATE`), and `tower` a Battle Tower challenge, which lives between its scripts as
`IScriptHost.Tower` and is never saved but when it is put down (`tower pause`).

| Command | What it does |
|---|---|
| `frontier points` | `RESULT` is the Battle Points held. `{points}` in a line says them. |
| `frontier give 3` | Adds Battle Points (9,999 at most): `RESULT` is what is held afterwards. |
| `frontier prize items`, `frontier prize machines`, `frontier prize training`, `frontier prize tera`, `frontier prize maison` | Asks which of a booth's prizes at the Exchange Service Corner, with the points shown: `RESULT` 1, or 0 for none. `{item}`, `{price}` in Battle Points, and `{thing}` the move a TM holds. `training` is the training club's list (plan 36 · TR3, `Data/training.json`'s `battlePoints`: the Bottle Caps, the Ability Capsule and Patch, the mints) and `tera` its Tera Shards (TR5, `teraShards`: the clerk offers them once a Tera Orb is held); `maison` Kiloude City's Battle Maison's (plan 23's Kalos, `Data/facility-prizes.json`: a later place's counter by its word). |
| `frontier buy` | Trades Battle Points for the prize chosen: `RESULT` 1, or 0 with too few. |
| `frontier records tower` | Opens a facility's board of records (`tower`, `factory`, `hall`, `castle`, `arcade`) and waits until it is closed. |
| `frontier print tower` | Hands over the commemorative print that waits at a facility: `RESULT` 0 for none, 1 the silver one, 2 the gold one. The fifth gold print sets `FLAG_OBTAINED_ALL_BATTLE_FRONTIER_GOLD_PRINTS`. |
| `frontier judge` | Reads the potential of the Pokémon `RESULT` names (after `choosepokemon`): `RESULT` 0 with none chosen, 3 for an Egg, else 1; `{wearer}` names it and `{thing}` its best stat. |
| `frontier judged total`, `frontier judged best` | `RESULT` is the six IVs added up, or the highest of them. |
| `frontier save` | Saves the game where the player stands, as a counter does before a challenge goes up. |
| `frontier prints` | `RESULT` is how many of the five facilities have handed over a print, silver or gold (plan 21 · H12, part f: what Lilycove's ferry desk gives the event islands' passes for). |
| `frontier printed tower` | `RESULT` is the print the facility named (`tower`, `factory`, `hall`, `castle`, `arcade`) has handed over: 0 none, 1 silver, 2 gold (plan 21 · H12, part g: Scott's shields for the Tower's). |
| `tower begin single` | Starts a challenge (`single`, `double`, `multi`): a streak still running in that mode is taken up. |
| `tower enough`, `tower enough 2` | `RESULT` 1 when the team holds enough Pokémon that could go in together (the challenge's own number, or the one given). `{number}` is how many are needed and `{banned}` the banned species the Pokédex has seen. |
| `tower choose` | Opens the team for the challenge's Pokémon to be entered: `RESULT` 1, or 0 when backed out of. |
| `tower check` | `RESULT` 0 when those entered may go in together, 1 for two of a species, 2 for two holding the same item. |
| `tower enter` | Takes the Tower's generator up and draws the set's trainers. |
| `tower active`, `tower mode` | `RESULT` 1 while a challenge is under way; its mode (0 single, 1 double, 2 multi; -1 with none). |
| `tower next` | `RESULT` and `{number}` are the number of the trainer to come, from 1. |
| `tower opponent` | Makes the next trainer's team (or the next two trainers') and has whoever stands as `opponent` and `opponent_2` in the room take their looks. `{foe}` names them. |
| `tower battle` | The battle, with the Pokémon entered as the Frontier's rules have them: `RESULT` 1 won, 0 lost. A battle lost doesn't end the script. |
| `tower won` | Counts the win: `RESULT` 1 once seven are beaten. `tower sevens` asks that again. |
| `tower streak` | `RESULT` and `{number}` are the streak as it stands. |
| `tower palmer` | Who comes next: `RESULT` 0, or 1 for the Tower Tycoon with the silver print at stake, 2 with the gold. |
| `tower brain` | Counts a Frontier Brain met. |
| `tower beat silver`, `tower beat gold` | Notes the Tower Tycoon beaten in this challenge and moves the print's variable on. `tower beaten` asks it back (0, 1, 2). |
| `tower finish won`, `tower finish lost` | Writes the records: the streak, the room and the Trainer Card's score for seven won, the streak's end for a loss or a challenge given up. |
| `tower points` | Hands over the Battle Points earned, with the points shown: `RESULT` and `{number}`. |
| `tower pause` | Puts the challenge down where it stands. `tower paused` is 1 while one waits. |
| `tower resume` | Takes it up again: `RESULT` 0 when none waits or its Pokémon are no longer as they were, which ends it. |
| `tower forfeit` | Ends a challenge that was walked out on, and its streak. |
| `tower end` | Lets go of the challenge. |
| `tower ribbon palmer`, `tower ribbon streak` | Gives the Pokémon entered the ribbon due: `RESULT` 1 when any was given. |
| `tower trophy` | Sends the trophy due to the secret base's PC: `RESULT` 0 for none, 1 to 3 as given (`{thing}`, and `{number}` the streak it is for), 4 with no room. `tower waiting` says whether one is due. |
| `tower salon` | Lets into the Battle Salon whoever the story has had the player meet (clears their hiding flags). |
| `tower partners` | Gives the Battle Salon's five their teams for this challenge. |
| `tower tells 2` | Fills `{ally:0}`, `{allymove:0}`, `{ally:1}` and `{allymove:1}` with what a partner brings (0 Cheryl, 1 Mira, 2 Riley, 3 Marley, 4 Buck). |
| `tower partner 2` | Chooses that partner. `tower partnered` is who was chosen (-1 for nobody), and has whoever stands as `partner` in the room take their look. |
| `tower door` | `RESULT` 0 to 3: which of the corridor's four doors the attendant leads to. |

`{partner}` names whoever battles beside the player, once chosen.

### What a room's people ask of the team

Plan 01 · M11, part b: one command, `team`, for what the people of the houses of the east ask of the team and do for
it, each after one command of the original's. Part c (the north and the Battle Zone) added `first`, `nature` and `size`.

| Command | What it does |
|---|---|
| `team befriend 3` | The Pokémon `RESULT` names (after `choosepokemon`) grows friendlier by so much, as the original's `IncreasePartyMonFriendship` counts it: half as much again with a Soothe Bell, then one more out of a Luxury Ball, never past 255. `RESULT` stays the Pokémon's place, so a line can go on naming it (`{member:RESULT}`); it is 254 for an Egg, which nothing changes, and 255 with none chosen. The Massage Girl's three points. |
| `team level VAR_DAILY_RANDOM_LEVEL` | `RESULT` is the place of the first of the team (no Egg) at the level the variable holds, or 255 with none: the original's loop of `GetPartyMonLevel` in Route 221's house. |
| `team combee` | `RESULT` 0 with no Combee on the team, 1 with one sex, 2 with both; an Egg is none (`CheckPartyCombeeGenderCount`). |
| `team condition cool` | `RESULT` is a contest condition of the first of the team that is no Egg: `cool`, `beauty`, `cute`, `smart` or `tough`, 0 to 255, 0 with nobody (`GetFirstNonEggInParty`, `GetPartyMonContestStat`). The Scarf Guy's five scarves. |
| `team massage room` | `RESULT` 1 while the Fashion Case has room for any of the Massage Girl's sixteen accessories (Pretty Dewdrop to Glitter Powder, `ScriptRunner.MassageAccessories`). |
| `team massage` | One of the sixteen goes into the Fashion Case, drawn by the script's die among those it still has room for (`TryGetRandomMassageGirlAccessory`), with the item fanfare and the lines `giveaccessory` says. `RESULT` 1, or 0 and not a word with room for none. `{accessory}` names it. |
| `team first` | `RESULT` is the place of the first of the team that is no Egg, or 255 with none (`GetFirstNonEggInParty`): the Ribbon Syndicate's spa treats that one (`team befriend` after it). |
| `team nature serious` | `RESULT` is the place of the first of the team, no Egg, of that nature, or 255 with none (`FindPartySlotWithNature`): the inventor of Sunyshore City, who gives a Pokétch app for the sight of one. |
| `team size "Remoraid"` | The Pokémon `RESULT` names (after `choosepokemon`) is measured against the size record (`CalcSizeContestResult`; `Models/SizeContest.cs`): `RESULT` 0 smaller, 1 the same, 2 larger, and 3 where it isn't that species (an Egg is none, and so is nobody chosen). `{size}` is its size and `{record}` the record's, as that species. The record is the story's `VAR_SIZE_CONTEST_RECORD`, and until one is kept the original's first (33,280). |
| `team size keep` | The Pokémon last measured is the record from now on (`UpdateSizeContestRecord`). |
| `team size "Heracross" VAR_HERACROSS_SIZE_RECORD`, `team size keep VAR_HERACROSS_SIZE_RECORD` | The same, against a record of the measurer's own (plan 19 · K9, part c: Kanto's two measurers each keep theirs, FireRed's `VAR_HERACROSS_SIZE_RECORD` and `VAR_MAGIKARP_SIZE_RECORD`). A variable of its own holds nothing until a Pokémon is kept, so the first one shown is larger than the record, as in FireRed. |
| `team record "Heracross" VAR_HERACROSS_SIZE_RECORD` | `{record}` is what that record comes to as that species, with nothing measured (FireRed's `GetHeracrossSizeRecordInfo`, for the chart on the measurer's wall); `RESULT` is 1 where a record is kept and 0 where none is yet. The variable may be left out for the story's own. |
| `team deoxys "Deoxys-Speed"` | Every Deoxys of the team, no Egg, takes that forme (`"Deoxys"` is its Normal Forme); `RESULT` is how many changed (plan 06 · R29; `ChangeDeoxysForm`, Veilstone City's four meteorites). |
| `team ends "Wailord" "Relicanth"` | `RESULT` 1 when the first place of the team holds the first species and the last place the second, 0 otherwise (plan 21 · H12, part a; Emerald's `CheckRelicanthWailord`, the Sealed Chamber's riddle). Eggs and fainted Pokémon count as they stand; a team of one is never so. |
| `team rotom heat` | The first Rotom of the team, no Egg, goes into an appliance: `heat`, `wash`, `frost`, `fan` or `mow`, or `plain` back into its own form (plan 20 · J15, part n: Silph Co.'s Rotom room, HeartGold's `scr_seq_T11R0702`). It takes the appliance's form and move as the Rotom Catalog's page does (`FormChanges.SendRotomInto`, plan 06 · R29's rule): the move of the appliance it leaves is given up for the new one, and back in its own form it gives the old one up (Thunder Shock if it would know none). `RESULT` 255 with no Rotom, 0 where it is in that appliance already (nothing changes), 1 when it changed and knows the appliance's move, 2 when it changed but the move didn't fit (four moves and no appliance's move to give up: nothing is forgotten). |
| `team holds "Adamant Orb"` | `RESULT` 1 when anyone of the team holds the item, 0 when nobody does; an Egg holds nothing (plan 02 · S15, part c; `CheckPartyHasHeldItem`). Mt. Coronet's sixth floor asks it of the Adamant and the Lustrous Orb beside `if item`, which asks the bag. |
| `team fliers` | `RESULT` is how many of the team may take part in a Sky Battle and can still fight (plan 14 · B2; `SkyBattles.CanFly`: a Flying type or a Pokémon with Levitate, never an Egg nor one of X and Y's exceptions), 0 for none. A sky trainer asks it before offering, since the game itself turns a team with no flier away with no battle. |
| `team pick "Kubfu"` | The first Pokémon of the team of that species that isn't an Egg or fainted is the one chosen, with no screen (plan 33 · GL8): `RESULT` its place, or 255 with none. |
| `team evolve "Scroll of Darkness"` | The one chosen evolves by an item of the bag, which is used up (plan 33 · GL8; `IScriptHost.Evolve`): the evolution's scene plays and the script waits. `RESULT` 1, or 0 and nothing done where the item does nothing for it or isn't held. |
| `team lead ice` | `RESULT` 1 when the first of the team that is no Egg is of that type, 0 when it isn't (plan 33 · GL9: the Crown Tundra's temple of ice). |
| `team soup check`, `team soup` | A bowl of Max Soup for the one chosen (plan 33 · GL8; `Models/MaxSoup.cs`): three Max Mushrooms of the bag turn its Gigantamax Factor round, and an Urshifu's bowl takes a Max Honey too. `RESULT`: 1 it gains the Factor, 2 it loses it, 0 nobody chosen, 3 a kind with no Gigantamax form, 4 an Urshifu with no honey for it, 5 too few mushrooms. `check` only asks. |
| `team trim heart VAR_KALOS_GROOM_SLOT` | The Furfrou at the place the variable holds (as `choosepokemon "Furfrou"` gave it) takes a trim: `heart`, `star`, `diamond`, `debutante`, `matron`, `dandy`, `lareine`, `kabuki` or `pharaoh` (plan 23, "Finishing Kalos"; `FormRules.Trim`), lasting five days on the team (`Pokemon.TrimDays`, `FormRules.TrimDaysPass`; in a box it grows out at once). `RESULT` 0 where that is no Furfrou (or an Egg, or nobody), 1 trimmed, 2 in that trim already, its five days begun again. Lumiose's groomer. |

### The Battle Factory

Plan 06 · R18b; `docs/mechanics/rulings.md`, "The Battle Factory". A challenge lives between its scripts as
`IScriptHost.Factory` and is never saved but when it is put down (`factory pause`); what the Factory shares with the
other facilities (Battle Points, the board, the print, the save) is `frontier`'s, above. Its draws are made on the
game's own chance, as the original's are.

| Command | What it does |
|---|---|
| `factory begin single 50` | Starts a challenge: `single` or `double`, at Level `50` or the `open` level. A streak still running that way is taken up with its trades. The story's `VAR_BATTLE_FACTORY_CHALLENGE_TYPE` and `VAR_BATTLE_FACTORY_CHALLENGE_LEVEL` keep its kind. |
| `factory enter` | Draws the round's trainers, the six rentals on offer and the first trainer's three (a challenge taken up again keeps what it had), and counts a challenge begun. |
| `factory pause`, `factory resume` | Puts the challenge down between two battles, and takes it up again: `RESULT` 1, or 0 when none waits. `factory paused` is 1 while one is put down. |
| `factory forfeit` | Ends the streak of a challenge that was walked out on (the game closed in the middle of it). |
| `factory end`, `factory active` | Lets go of the challenge; `RESULT` 1 while one is under way. |
| `factory way`, `factory level` | `RESULT` 0 for a Single challenge and 1 for a Double one (-1 with none); 0 for Level 50 and 1 for the Open Level. |
| `factory battles`, `factory next` | The battles won in the round, and the number of the one to come: `RESULT` and `{number}`. |
| `factory hint` | What the staff tell of the trainer to come, by the round: `RESULT` 0 three species (`{hint:0}` to `{hint:2}`), 1 two, 2 a species and its first move (`{hint:0}`, `{hint:1}`), 3 a move, 4 a type, 5 no type in common. |
| `factory rent` | Opens the six on offer for three to be chosen in their order, and waits: `RESULT` 1 once they are. The taking counts as one trade. |
| `factory draw` | Draws the next trainer's three, clear of the three in hand and of the three just beaten. |
| `factory trade` | Offers one of the beaten trainer's three for one in hand, and waits: `RESULT` 1 when a trade was made (`{hint:0}` what was given up, `{hint:1}` what was taken), 0 when not. |
| `factory stand` | Has the trainer to come stand ready with the three drawn. |
| `factory head`, `factory announce` | Who the next battle is against (0, 1 the Factory Head for the silver print, 2 for the gold one); and 1 the one time he is to be announced. |
| `factory odds` | `RESULT` and `{number}`: 10 to 99, the chance the Factory Head's machine comes up with (a roll of `random 90`, and ten). |
| `factory opponent` | Stands the trainer of this place of the round in the battle room as `opponent`, with the look of their class. `{foe}` names them. |
| `factory battle` | The battle, with the three in hand, whole: `RESULT` 1 won, 0 lost. A Double challenge puts two out. |
| `factory won` | Counts the win: `RESULT` 1 once the round's seven are beaten. `factory streak` is the streak as it stands. |
| `factory brain`, `factory beat silver`, `factory beat gold` | Counts the Factory Head met; notes him beaten, so that the print waits in the lobby. |
| `factory finish won`, `factory finish lost` | Writes the records: the streak runs on to the next round, or ends where it stands. |
| `factory points` | Hands over the Battle Points a round earned: `RESULT` and `{number}`. |
| `factory beaten` | Who was beaten in this challenge: 0 nobody, 1 the Factory Head for the silver print, 2 for the gold one. |

`{rental:0}`, `{rental:1}` and `{rental:2}` name the three rentals in hand.

### The Hall of Fame's end

Plan 02 · S14. What the Hall of Fame's script does once the team is recorded (`halloffame`, above), as the original's `ClearGame` does it: the scene of the team's entry, the save, the credits.

| Command | What it does |
|---|---|
| `halloffame show` | The scene of the team's entry (`UI/HallOfFameCeremony.cs`; the original's `FieldTask_StartHallOfFame`): each Pokémon of the team in turn with who it is, whose it was and where it was met, then the Champion among them all. The script waits until the picture has closed. |
| `save` | Writes the game to its save where the player stands, with no question and no panel (the original saves so before its credits). `RESULT` is 1 when it was written, 0 when it couldn't be. The words and the sound are the script's. |
| `credits` | The credits (`UI/CreditsScreen.cs`, `Data/credits.json`): the script waits until they have rolled and the last card has been dismissed. |

### After the Hall of Fame

Plan 02 · S15, part a.

| Command | What it does |
|---|---|
| `nationaldex` | The Pokédex becomes the National one (`Pokedex.UnlockNational`; the original's `SetNationalDexEnabled`), as Professor Oak makes it in the professor's lab. It asks nothing and shows nothing: the words and the fanfare are the script's, and so is the question of whether it may be given (`RowanLab.Rowan` asks `flag FLAG_GAME_COMPLETED` and `var SEEN >= 210`, which a test holds to `Pokedex.CanUnlockNational`). `if nationaldex` holds from then on. The PC grows with it, from Platinum's eighteen boxes to a hundred (`PcBoxes.Grow`, plan 03 · D13), which Professor Oak's line after it says. |

`LEAGUE_VICTORIES` is one more of the game's own variables (`if var LEAGUE_VICTORIES >= 20`): the times a team has entered the Hall of Fame (the original's `GetLeagueVictories`), by which the rival in the Survival Area brings the stronger of his two teams.

A Gym Leader a scene battles is named by the script, as in their Gym (`battle volkner as "leader_volkner_fight_area" and flint with "rival_fight_area_turtwig"`: the first of the two by a team of the table, the second a trainer of the map, the partner the rival's team for the player's starter), never made a trainer of the map: the class brings no eye theme.

### The Battle Hall

Plan 06 · R18c; `docs/mechanics/rulings.md`, "The Battle Hall and the Battle Castle". A challenge lives between its
scripts as `IScriptHost.Hall` and is never saved but when it is put down (`hall pause`); what the Hall shares with
the other facilities (Battle Points, the board, the print, the save) is `frontier`'s, above. Its draws are made on
the game's own chance, as the original's are. A whole round is one arrival script of the stage, which loops.

| Command | What it does |
|---|---|
| `hall enough single`, `hall enough double` | `RESULT` 1 when the team holds a Pokémon of level 30 or more that may go in, or two of one species. `{banned}` is the banned species the Pokédex has seen. |
| `hall choose single`, `hall choose double` | Opens the team for the one to be chosen, or the two, and waits: `RESULT` 1, 0 when backed out of, 2 for two of different species. `{entrant}` names the species. |
| `hall streak single` | `RESULT` 0 with no streak running that way, 1 with one of the species chosen, 2 with another species' (`{thing}` names it), which `hall drop single` lets go of. |
| `hall begin single`, `hall begin double` | Starts a challenge with the Pokémon chosen. A streak still running that way is taken up with every type's rank. The story's `VAR_BATTLE_HALL_CHALLENGE_TYPE` keeps its kind. |
| `hall enter` | Counts a challenge begun. |
| `hall pause`, `hall resume` | Puts the challenge down between two battles, and takes it up again: `RESULT` 1, or 0 when none waits or its Pokémon is no longer in its place (which ends the streak). `hall paused` is 1 while one is put down. |
| `hall forfeit` | Ends the streak of a challenge that was walked out on (the game closed in the middle of it). |
| `hall end`, `hall active`, `hall way` | Lets go of the challenge; `RESULT` 1 while one is under way; 0 for a Single challenge and 1 for a Double one (-1 with none). |
| `hall battles`, `hall next`, `hall nth` | The battles won in the round, the number in the round of the one to come, and its number in the streak: `RESULT` and `{number}`. `hall round` is the rounds the streak has come through (0 with no challenge). |
| `hall board` | Opens the board of types and waits; the opponent is drawn for the type chosen. `{type}` names it and `{rank}` the rank it stands at, 1 to 10. |
| `hall argenta` | Who the battle to come is against: 0, 1 the Hall Matron for the silver print, 2 for the gold one. |
| `hall opponent` | Stands the trainer drawn on the stage as `opponent`, with the look of their class. `{foe}` names them. |
| `hall battle` | The battle, with the Pokémon entered, whole and at its own level: `RESULT` 1 won, 0 lost. A Double challenge puts both out against the same Pokémon twice. |
| `hall won` | Counts the win and raises the type's rank: `RESULT` 1 once the round's ten are beaten. `hall rank` is the wins over the type last chosen, 0 to 10 (`{rank}`). |
| `hall brain`, `hall beat silver`, `hall beat gold` | Counts the Hall Matron met; notes her beaten, so that the print waits in the lobby. |
| `hall finish won`, `hall finish lost` | Writes the records, and the species' own record: the streak runs on to the next round, or ends where it stands. `RESULT` 1 when the species' record moved. |
| `hall points` | Hands over the Battle Points a round earned: `RESULT` and `{number}`. |
| `hall beaten` | Who was beaten in this challenge: 0 nobody, 1 the Hall Matron for the silver print, 2 for the gold one. |
| `hall keeper` | The record keeper's count of every species' Single record: `RESULT` 0 nothing won yet, 1 a mark passed and its Battle Points handed over, 2 the next still to come, 3 every mark passed. `hall told total`, `passed`, `coming` and `points` are what was counted (`RESULT` and `{number}`). The story's `VAR_BATTLE_HALL_NEXT_TOTAL_RECORD_MILESTONE` keeps the next mark. |
| `hall fan`, `hall fanstage` | Which of ten things the fan says, by the species with a record (0 to 9), and how near the counter the fan stands (0 to 2). |
| `hall visitors`, `hall species` | How many well-known visitors may turn up, by the Single records added up (0, 1, 2 or 4); and the species with a record (`RESULT` and `{number}`). |

### The Battle Castle

Plan 06 · R18c. A challenge lives between its scripts as `IScriptHost.Castle`; its three are copies the challenge
carries from battle to battle, so `castle battle` is fought on them as they stand.

| Command | What it does |
|---|---|
| `castle enough` | `RESULT` 1 when the team holds three Pokémon of different species that may go in (what they hold doesn't matter: it is kept at the door). `{banned}` as above. |
| `castle choose`, `castle check` | Opens the team for three to be chosen, and waits: `RESULT` 1, or 0 when backed out of. Then 1 when two of them are of one species. |
| `castle begin single`, `castle begin double` | Starts a challenge with the three chosen: copies at level 50 or under, holding nothing, and ten Castle Points for the round. A streak still running that way is taken up with its Castle Points and its counters' ranks. Say it only once the save is agreed to. |
| `castle enter` | Draws the round's trainers and the first one's three (a challenge taken up again keeps what it had), and counts a challenge begun. |
| `castle pause`, `castle resume`, `castle paused`, `castle forfeit`, `castle end`, `castle active`, `castle way` | As the Hall's: a challenge put down keeps the three's HP, PP and what they hold. |
| `castle battles`, `castle next`, `castle nth`, `castle round` | As the Hall's. |
| `castle heard` | `RESULT` 1 once the valet has explained why items are kept at the door; asking tells it heard. |
| `castle cp` | The Castle Points held: `RESULT`, `{number}` and `{cp}`. They stand over the field until the script ends. |
| `castle self`, `castle foe` | Opens the valet's counter for one's own three (healing, rentals, the ranks) or the one about the trainer to come (who they are, their levels, their stats and moves), and waits. |
| `castle passable`, `castle pass` | `RESULT` 1 where a battle may be passed (from the fourth round, never the Castle Valet's); and passes it for fifty Castle Points: `RESULT` 1, or 0 with too few. |
| `castle draw` | Draws the next trainer's three. |
| `castle darach`, `castle announce` | Who the battle to come is against (0, 1 the Castle Valet for the silver print, 2 for the gold one); and 1 the one time he is to be announced. |
| `castle fainted` | `RESULT` 1 when one of the three fainted in the battle just won (it was revived with a single HP). |
| `castle opponent` | Stands the trainer drawn in the throne room as `opponent`. `{foe}` names them. |
| `castle battle` | The battle, with the three as they stand: `RESULT` 1 won, 0 lost. |
| `castle won` | Counts the win and earns its Castle Points: `RESULT` and `{number}` are what was earned. `castle done` is 1 once the round's seven are through. |
| `castle brain`, `castle beat silver`, `castle beat gold` | Counts the Castle Valet met; notes him beaten, so that the print waits in the lobby. |
| `castle finish won`, `castle finish lost`, `castle points`, `castle beaten` | As the Hall's: the records, the Battle Points a round earned, and who was beaten. |


### The move tutors and the Move Deleter

Plan 01 · M11, part d. The three who teach moves for Shards (Route 212's, Snowpoint City's and the Survival Area's),
Grandma Wilma on Route 210, the old man of Route 228 and Canalave's Move Deleter do what the original's do, by
`Models/MoveTutors.cs` (the original's table of tutor moves and their prices, the species' own lists of what they
can be taught, and the two scripts that ask a type or a species and full friendship). One command, `tutor`, each word
on the original's script command; all are for the Pokémon `RESULT` names after `choosepokemon`, `{wearer}` names it,
`{thing}` the move and `{forgotten}` the move given up for it.

| Command | What it does |
|---|---|
| `tutor moves "route_212"` | Asks which of the place's moves the Pokémon is to be taught, of those on its species' list that it doesn't know, each with its price in Shards (`ShowMoveTutorMoveSelectionMenu`). `RESULT` 1 one was picked, 0 none, 2 the tutor has nothing for it, 3 an Egg, 4 nobody chosen. The places are `route_212`, `snowpoint_city` and `survival_area`, by the species' Platinum list (`tutorMoves`), and `training_hall` (plan 36 · TR9: a training hall's tutor, the later games' tutors' moves no machine teaches, by its `laterTutorMoves`); any other is told as the file is read. |
| `tutor afford`, `tutor pay` | `RESULT` 1 when the bag holds the Shards the move picked costs (`CheckCanAffordMove`); `pay` takes them, all or none (`PayShardCost`). |
| `tutor special dracometeor`, `tutor special ultimate` | The checks of the two tutors of one move each: a Dragon type for Draco Meteor; one of the twelve starters of Kanto to Sinnoh fully grown for Blast Burn, Hydro Cannon or Frenzy Plant, whichever is its own. `RESULT` 0 it may learn, 1 nobody chosen, 2 an Egg, 3 it can't, 4 it knows the move, 5 its friendship is under 255. |
| `tutor frontier left`, `tutor frontier right`, `tutor spend` | The Battle Frontier island's Lounge 7 tutors (plan 21's leftovers; `MoveTutors.FrontierLounge`): which of the side's ten moves the chosen Pokémon is to be taught, each with its price in Battle Points (`RESULT` as `moves`, and 5 for a move that costs more points than are held; `{price}` its points); `spend` takes the points once the move is learned. |
| `tutor once "Mega Punch"` | A tutor of Kanto's who teaches one move, free (plan 19 · K5; `MoveTutors.Kanto`, our own table of who may learn it): the answer for the Pokémon `RESULT` names, as `special`'s (0 it may learn, 1 nobody chosen, 2 an Egg, 3 it can't, 4 it knows the move); `learn` then teaches it. The script keeps the tutor to once a game with the move's flag (`FLAG_TUTOR_MEGA_PUNCH`). The table serves every region's tutor of one move: Hoenn's Sleep Talk in Fortree City (plan 21 · H6, part b) keeps Emerald's flag, `FLAG_MOVE_TUTOR_TAUGHT_SLEEP_TALK`. |
| `tutor dragons` | `RESULT` 1 when anyone of the team is a Dragon type (Grandma Wilma's first look). |
| `tutor learn` | Teaches the move settled on by `moves` or `special` (`MoveTeaching.Learn`): at once to a Pokémon with room (`RESULT` 1); one that knows four is asked which is to go (`RESULT` 3 learned in its place, 0 given up, 2 an HM's move was picked, which stays, and nothing is learned). |
| `tutor forget` | The Move Deleter's question: which of the Pokémon's moves is to be forgotten. `RESULT` 1 one was picked (`{thing}`), 0 none, 2 it knows only one, 3 an Egg, 4 nobody chosen. |
| `tutor delete` | Takes the move picked away for good, an HM's too (`ForgetMove`). `RESULT` 1, or 0 with none picked. |

| `tutor remember` | The Move Relearner's question (plan 20 · J13, part c; the list the party menu's REMEMBER shows, `Relearning.MovesFor`): which of the moves its species learns by level, at or below its own, that it has let slip is the Pokémon `RESULT` names to be taught. `RESULT` 1 one was picked (`{thing}`; `tutor learn` then teaches it, asking which move is to go when it knows four), 0 none, 2 it has none to remember, 3 an Egg, 4 nobody chosen. The script takes the Heart Scale itself once `learn` has answered 1 or 3. |

Pastoria's and Blackthorn's Move Relearner (`common.MoveRelearner`) is that command and a Heart Scale; Eterna's Name Rater
says what it does and changes nothing: its rule is plan 13 · V4's naming prompt.

### The Battle Arcade

Plan 06 · R18d; `docs/mechanics/rulings.md`, "The Battle Arcade". A challenge lives between its scripts as
`IScriptHost.Arcade`; its three are copies holding nothing that the challenge carries from game to game, and so are
the trainer's. A whole round is one arrival script of the game room, which loops: the board, what it did, the
battle, the question.

| Command | What it does |
|---|---|
| `arcade enough` | `RESULT` 1 when the team holds three Pokémon of different species that may go in (what they hold doesn't matter: the board takes it for the challenge). `{banned}` as above. |
| `arcade choose`, `arcade check` | Opens the team for three to be chosen, and waits: `RESULT` 1, or 0 when backed out of. Then 1 when two of them are of one species. |
| `arcade begin single`, `arcade begin double` | Starts a challenge with the three chosen: copies at level 50 or under, holding nothing. A streak still running that way is taken up. Say it only once the save is agreed to. The story's `VAR_BATTLE_ARCADE_CHALLENGE_TYPE` keeps its kind. |
| `arcade enter` | Draws the round's trainers and the first one's three (a challenge taken up again keeps what it had), and counts a challenge begun. |
| `arcade pause`, `arcade resume`, `arcade paused`, `arcade forfeit`, `arcade end`, `arcade active`, `arcade way` | As the Hall's: a challenge put down keeps the game it had come to, the cursor's speed and whether it jumps, the round's trainers, the next one's three and what the board has given the challenger's three to hold. |
| `arcade battles`, `arcade next`, `arcade nth`, `arcade round` | As the Hall's: the games of the round through, the one to come, its number in the streak, and the rounds the streak has come through. |
| `arcade draw`, `arcade opponent` | Draws the next trainer's three; stands the trainer drawn in the game room as `opponent`. `{foe}` names them. |
| `arcade board` | Brings up the game board and waits while it is played, then carries out the event its cursor stopped on: `RESULT` is the event's number (0 to 31, the original's `ARCADE_EFFECT_...`), `{event}` its name, `{struck}` whose Pokémon it fell on (the trainer's name, or the player's) and `{item}` what it gave to hold. |
| `arcade event`, `arcade side`, `arcade immune` | That number again; whom the event fell on (0 the trainer, 1 the challenger, 2 the battle or the board, 3 a bonus); and 1 when everyone it fell on was kept from it (a type or an ability that a status can't touch). |
| `arcade free` | Hands over the Battle Points the event gives outright: `RESULT` and `{number}`, 1 or 3 (0 for any other event). |
| `arcade skip` | Counts a battle the board passed as won, with nothing fought. |
| `arcade battle` | The battle, with both threes as the board left them (each other's when it swapped them), under the weather or the Trick Room it set: `RESULT` 1 won, 0 lost. Afterwards the battle is scored for the next board, what the board gave to hold is kept, a level it raised is taken back and both threes are made well. |
| `arcade won`, `arcade done` | Counts the win; 1 once the round's seven are through. |
| `arcade dahlia`, `arcade announce` | Who the battle to come is against (0, 1 the Arcade Star for the silver print, 2 for the gold one); and 1 the one time she is to be announced. |
| `arcade brain`, `arcade beat silver`, `arcade beat gold` | Counts the Arcade Star met; notes her beaten, so that the print waits in the lobby. |
| `arcade finish won`, `arcade finish lost`, `arcade points`, `arcade beaten` | As the Hall's: the records, the Battle Points a round earned, and who was beaten. |

### The Battle Subway

Plan 22 · U6, part d; `docs/mechanics/rulings.md`, "Unova's second chapter, part d". The smallest honest version of plan 06 ·
R18's machinery (`Models/Frontier/BattleSubway.cs`): the Frontier's rules for who may go in and for how a team is made, with
no host state, since a run is the story's own variables (`VAR_UNOVA_SUBWAY_STATE`, `_TRAIN`, `_WINS`, `_SEED`, `_SLOT_0` to
`_3` and `_BEST_SINGLE`, `_DOUBLE` and `_MULTI`): a game saved in the car comes back to the same battle. The three desks of
the Gear Station (`GearStation.txt`) begin a run and take the player down to the car (`BattleSubwayTrain.txt`, whose arrival
script loops, one car after another). The Single Train takes three Pokémon, the Double Train four, the Multi Train two beside
a partner of the Subway's own; they go in as copies at level 50 or under, and the trainers are the Frontier's own table's, drawn
by the Tower's rooms, with the Subway Bosses at the 21st battle (Ingo) and the 49th (Emmet; in the Multi Train the two together).

| Command | What it does |
|---|---|
| `subway enough` | `RESULT` 1 when the team holds as many Pokémon as the train takes (three before a run is begun) that could go in together. `{number}` how many, `{banned}` the species of the banlist the Pokédex has seen. |
| `subway begin single`, `subway begin double`, `subway begin multi` | Starts a run: the train kept, no battle won, no Pokémon chosen yet. |
| `subway begin supersingle`, `subway begin superdouble`, `subway begin supermulti` | Starts a run on a Super train (plan 22 · U11): its trainers from three rooms further on, its Boss at the 49th car alone, its sets paid from 6 Battle Points up. |
| `subway opened single`, `subway opened double`, `subway opened multi`, `subway super` | `RESULT` 1 once that line's Super train is open (its best streak 21 or more: the Boss at the 21st car beaten); 1 while the run under way is on a Super train. |
| `subway choose`, `subway check` | Opens the team for the train's number to be chosen, and waits: `RESULT` 1, or 0 when backed out of. Then 0, or 1 for two of one species and 2 for two holding the same item. |
| `subway active`, `subway mode`, `subway end` | `RESULT` 1 while a run is under way; its line (0 single, 1 double, 2 multi, a Super train's too); lets go of it, the streak and the Pokémon chosen. |
| `subway next`, `subway boss` | The number of the battle to come (`{number}`); 0, or 1 when Ingo waits at it and 2 when Emmet does. |
| `subway opponent` | Makes the trainers of the car ready, or the Bosses, and stands the trainers of the Frontier's table in the room as `opponent` and `opponent_2`. `{foe}` names them. |
| `subway battle` | The battle with the Pokémon chosen, as copies (`RESULT` 1 won, 0 lost). The Multi Train's partner is drawn on the run's seed, the same two Pokémon every car. |
| `subway won`, `subway streak`, `subway best` | Counts the win (`RESULT` 1 once a set of seven is through); the streak as it stands and the longest of the run's train (`{number}`). |
| `subway finish won`, `subway finish lost`, `subway points` | Writes the best streak of the train and its latest run's; hands over the Battle Points of the sets cleared (3 for the first, one more for each set after it, up to 10; `RESULT` and `{number}`). |
| `subway pause`, `subway paused`, `subway resume` | Plan 22 · U11: puts the run down between two sets (kept as it stands; `subway active` is 0 meanwhile); `RESULT` 1 while one is put down, `{number}` the car it goes on from; takes it up again, `RESULT` 1, or 0 where the Pokémon entered are no longer on the team or no longer fit to go in together (the run is then the script's to end). |
| `subway records` | Opens the Battle Subway's records' board (`FrontierBoard.ForSubway`: each train's longest and latest streak, the Super trains once open) and waits. |
| `subway friends`, `subway partner staff`, `subway partner cheren`, `subway partner bianca`, `subway partner again` | `RESULT` how many friends may ride a Multi line (Cheren and Bianca once Unova's Hall of Fame is entered, 0 before); who rides beside the player (the Subway's own staff, or a friend, kept in `VAR_UNOVA_SUBWAY_PARTNER`; one not yet offered is the staff), and the car's `partner` dressed as them; `again` dresses the one kept. A friend brings the two of the highest level of their team that share no species or item with the two entered, at level 50. |
| `subway beaten`, `subway print` | U11's leftovers: the Subway Boss of the car just won against leaves the Subway's own print waiting (`SubwayRiders.Beaten`, `VAR_UNOVA_SUBWAY_PRINT_STATE` 0 to 4 as the Frontier's: silver for Ingo's first defeat, gold for Emmet's after it), `RESULT` 0 none, 1 silver, 2 gold; a desk hands over the print that waits (`RESULT` the same). |
| `subway prize`, `subway buy` | The Gear Station's counter: asks which of its prizes (`Data/subway.json`'s, ours), with the Battle Points shown, `RESULT` 1 or 0 for none, `{item}` and `{price}`; then trades the Frontier's Battle Points for it (`RESULT` 1, or 0 with too few). |
| `blacktower enough`, `blacktower begin`, `blacktower choose`, `blacktower check`, `blacktower active` | Black City's Black Tower (plan 22 · U10, the last part; `Models/Frontier/BlackTower.cs`): `RESULT` 1 when the team holds three that could go in together (`{number}`, `{banned}`); starts a climb; has the three chosen (`RESULT` 1, or 0 when backed out of); 0, or 1 for two of a species and 2 for two holding the same item; 1 while a climb is under way. A climb is the story's own variables (`VAR_UNOVA_BLACK_TOWER_*`). |
| `blacktower next`, `blacktower area`, `blacktower top`, `blacktower opponent`, `blacktower battle`, `blacktower won` | The battle to come and its area (1 to 5, `{number}`); 1 when Benga waits at it (the fifteenth, after Unova's Hall of Fame); makes the battle's trainer ready (a Frontier trainer of the Tower's room of the area, dressed as the Subway's riders, or Benga at level 50) and stands them as `opponent` (`{foe}`); fights them with the three as copies at Level 50 (`RESULT` 1 won, 0 lost); counts the win (`RESULT` 1 once an area is cleared, 2 once the top is, `{number}` the area). |
| `blacktower finish`, `blacktower best`, `blacktower cleared` | Ends the climb, keeps the most areas cleared and hands over a Battle Point an area and ten for the top (`RESULT` and `{number}`); the records. |
| `galartower enough`, `begin`, `choose`, `check`, `active` | Galar's Battle Tower ladder in Rose Tower (plan 33 · GL7, part b; `Models/Frontier/GalarTower.cs`; rulings, "Galar's Battle Tower ladder"), as `blacktower`'s: three that may go in, a run begun, the three chosen and checked, a run under way. The ladder is the story's `VAR_GALAR_TOWER_*`. |
| `galartower rank`, `wins`, `leon`, `opponent`, `battle` | The rank from 1 and the wins at it (`RESULT` and `{number}`); 1 when Leon waits at the battle to come (the Master Rank's third win); the battle's trainer made ready (`{foe}`); fought with the three at Level 50 (`RESULT` 1 won, 0 lost). |
| `galartower won`, `lost`, `finish`, `beaten` | A win counted (`RESULT` 1 the rank rose, 2 Leon beaten; `{number}` the rank); a loss counted (from Rank 5 a win taken back); the run ended with its Battle Points handed over (`RESULT` and `{number}`); how often Leon has been beaten there. |

### The friends' hall

Plan 13 · V23; `docs/mechanics/rulings.md`, "The friends' hall". The trainers of the files in `trainers/` beside the save (plan
13 · V22) stand in Jubilife City's Pokémon Center upstairs as the room is come to (`Models/FriendsHall.cs`, laid out by the
game, never by a script), each running `common.FriendsHallTrainer` when spoken to. The command is said of the person the script
was started with; anyone else is no friend's trainer and has nothing to battle.

| Command | What it does |
|---|---|
| `friend beaten` | `RESULT` 1 when the friend was beaten today (`GameClock.Today`), or the person is no friend's trainer; 0 otherwise. |
| `friend before`, `friend after` | Says the line their file chose to say before the battle, or after it (`friends.line.N` of the table), under their name. |
| `friend battle` | The battle at level 50: copies of the player's team but its Eggs, and of the friend's own team made from their file, under the Frontier's battle rules (nothing won, paid, learnt or used up) and every routine of the trainer AI. `RESULT` 1 won, 0 lost; a win beats them for the day and counts as a trainer beaten. |

### Max Raid dens

Plan 33 · GL3 (`Story/ScriptRunner.Raids.cs`, `Models/Raids.cs`; `docs/mechanics/rulings.md`, "Max Raid dens"). A den is a
trigger of an open place whose script names its den of `Data/world/galar/dens.json` and calls `common.GalarDen`.

| Command | What it does |
|---|---|
| `raid den "rolling_1"` | Looks into the den: what it holds today (`Raids.Today`, drawn by the day's number, the den's id and `VAR_GALAR_VERSION`, among the rows Galar's badges allow) is written into `VAR_GALAR_RAID_STARS`, `VAR_GALAR_RAID_SPECIES` (its National number, said by `{species:…}`) and `VAR_GALAR_RAID_LEVEL`; `RESULT` is 1 where its beam is lit and its boss isn't felled today, else 0. Nothing is drawn from the dice. |
| `raid watts` | The den's light's Watts, once a day (`FLAG_DAILY_GALAR_DEN_<ID>_WATTS`), added to `VAR_GALAR_WATTS`; `RESULT` is how many, 0 where none are given. |
| `raid fight` | The raid (`BattleFormat.Raid`): the boss at its level beside three raiders who answer the den's call (`Raids.Allies`), and the script waits. A loss goes on (`if won`, `if lost`); a win sets the den quiet for the day (`FLAG_DAILY_GALAR_DEN_<ID>_DONE`). Stops a hurry. |
| `raid catch "Great Ball"` | A ball of the bag thrown at the felled boss: `RESULT` 1 caught (the Pokémon given, in that ball), 0 it got away (on the host's own die, `Raids.CatchChance`), 2 no such ball in the bag. |
| `raid wish` | A Wishing Piece of the bag thrown into the den looked into (plan 33 · GL3, second session): `RESULT` 1 its beam lit for the day (`FLAG_DAILY_GALAR_DEN_<ID>_WISHED`, the piece taken, the den looked into again so its three variables say what now waits), 0 no piece in the bag, 2 its beam lit already. `common.GalarDen` offers it at a quiet den; the Watt trader sells the piece for 3,000 W. |
| `raid boss "Eternatus-Eternamax" 60 stars 5 cannotfail with "galar_raid_hop_a" "galar_raid_zacian" "galar_raid_zamazenta"` | A raid the story brings (plan 33 · GL6, the Darkest Day's end): the species or form named at its level (1 to 100) and stars (1 to 5), its three raiders trainers of the data (each a team of one), and the script waits. `tera Stellar` (any Tera Type) before `with` makes it a Tera Raid (plan 34 · PD11: Terapagos): the boss Terastallizes in place of its Dynamax, against the crystals' clock unless it can't be failed, and `raid catch` afterwards never fails. With `cannotfail` the raiders' side is never blown out (`RaidTerms.CannotFail`); without it a loss goes on as `raid fight`'s. No den is looked into: `raid catch` afterwards throws at the species itself (not the form) at the same level and stars. Stops a hurry. |
| `raid crystal "area_two_1"` | Plan 34 · PD7: looks into one of Paldea's Tera crystals (`Data/world/paldea/crystals.json`): what it holds today (`Raids.CrystalToday`, drawn by the day's number, the crystal's id and `VAR_PALDEA_VERSION`, among the stars Paldea's badges allow) is written into `VAR_PALDEA_RAID_STARS`, `VAR_PALDEA_RAID_SPECIES` and `VAR_PALDEA_RAID_LEVEL`, and `{type}` says its Tera Type in the language chosen; `RESULT` is 1 where its light stands today and its boss isn't felled today (`FLAG_DAILY_PALDEA_CRYSTAL_<ID>_DONE`), else 0. After it `raid fight` is a Tera Raid beside three of the academy's students, `raid catch` never fails and keeps the Tera Type, and `raid wish` answers 0. A crystal is a trigger `crystal_<id>` whose script calls `common.TeraCrystal`. |
| `raid shards` | After a crystal's raid (plan 34 · PD7): the boss's Tera Shards of its Tera Type into the bag, once (`Raids.ShardsOf` by its stars); `RESULT` is how many and `{item}` the shard, 0 after a den's raid or a second asking. |

### Dynamax Adventures

Plan 33 · GL9: `adventure`, a way down the Crown Tundra's Max Lair (`Models/DynamaxAdventures.cs`, `Data/world/galar/adventures.json`;
`docs/mechanics/rulings.md`, "The Max Lair"). One script plays it from the desk to the haul; it lives as long as that script and is never
saved. Every draw is on the script's own generator (`IScriptHost.Chance`), and only `fight` stops a hurry.

| Command | What it does |
|---|---|
| `adventure legend` | The legend at the bottom today, by the day's number and the adventures begun: its National number into `VAR_GALAR_LAIR_LEGEND` (said by `{species:…}`). |
| `adventure begin`, `adventure begin peonia` | A way down begins: that legend, three others with their Pokémon (Peonia the first of them), and three offered, into `VAR_GALAR_LAIR_OFFER_1` to `_3`. |
| `adventure take 2` | That one is lent to the player; `VAR_GALAR_LAIR_BEGUN` counts the adventure. |
| `adventure next` | On to the next choice: `RESULT` 2 for two dens, whose lights' types are `{lair:1}` and `{lair:2}`, 1 for the legend's alone, 0 where the way down is over. |
| `adventure enter 1` | A den is chosen: its Pokémon into `VAR_GALAR_LAIR_BOSS`. |
| `adventure fight` | Its raid, by the Frontier's rules (`IScriptHost.AdventureBattle`): `RESULT` 1 and `if won`, the Pokémon caught as it was met; 0 and `if lost`, the way down over. A headless host writes `adventurebattle <lent> <boss> <level> <n> stars with … <outcome>`. |
| `adventure swap`, `adventure rest` | The one just caught takes the place of the one in hand; half its HP back, and its PP and condition whole. |
| `adventure ore` | The Dynite Ore earned, added to `VAR_GALAR_DYNITE`: `RESULT` how many. |
| `adventure haul`, `adventure keep` | The one caught last, then the one before it, a step each time it's asked (`VAR_GALAR_LAIR_HAUL`; `RESULT` 0 when there are no more), and the one named given to the player; a legend kept sets `FLAG_GALAR_LAIR_<LEGEND>`. |
| `adventure end` | The adventure is put away. |

### Locked hearts

Plan 44 · SD2; `docs/mechanics/rulings.md`, "Locked hearts". Lockwork's locked Pokémon, one command, `heart`.

| Command | What it does |
|---|---|
| `heart has` | `RESULT` 1 when the Reclaimer is in the bag, else 0. |
| `heart give` | Puts the Reclaimer in the bag once and sets `FLAG_GOT_RECLAIMER`: `RESULT` 1, or 0 and nothing given when it is held already; `{item}` names it. The text and the fanfare are the script's. |
| `heart spring` | The spring's rite: every locked heart of the team is lowered by the spring's share, once a day. `RESULT` 1 when it was, 2 when the rite was done today already, 0 with no locked heart in the team. |
| `heart open` | Opens every heart of the team whose gauge has emptied, its scene played (the game opens them by itself once the field is free; this is for a scene that wants it now). `RESULT` how many. |
| `heart locked` | `RESULT` how many of the team are locked. |
| `heart count`, `heart missed`, `heart opened` | `RESULT` how many locks have been reclaimed, missed (knocked out, so the courier carries them) and opened since the game began. |
| `heart courier` | Plan 44 · SD4, the courier in Lockwork's tower: builds the team of the person spoken to from the first six locks missed (each as the trainer of ours whose team it was in has it), for the script's `battle self` after it. `RESULT` how many he carries, 0 with none missed. |

### The photo tour

Plan 44 · SD5; style guide, "The photo tour". The tour's one command, `tour`; a course is an id of `Data/photo-tour.json`
(`reed_river`), and an id no course has is a finding of `ScriptLibrary.Problems`.

| Command | What it does |
|---|---|
| `tour ride "<course>"` | A ride on the course (`GameState.PhotoTour`, `PhotoTourScreen`): the script waits until the judged panel is left and hears the ride's total in `RESULT` (`{result}`), its photographs judged into the report; 0 with no ride (the course not open yet). A game with no window plays the ride at once by the autopilot. It stops a scene's hurry. |
| `tour open "<course>"` | `RESULT` 1 when the report's total has opened the course, else 0. |
| `tour points` | `RESULT` the report's total: each species' best photograph on each course, summed. |
| `tour report` | The report on its screen (`GameState.TourReport`, `TourReportScreen`; plan 44 · SD6): a page to each course, its species' best photographs and the chosen one's print. The script waits until it is left; a game with no window shows nothing. It stops a scene's hurry. |
| `tour reward` | The next of the guide's rewards (`photo-tour.json`'s `rewards`) that the report's total has earned, handed over as `give` hands an item (its fanfare and its two lines; asked of the randomiser), `RESULT` 1 and `{item}` naming it; nothing due, `RESULT` 0. A guide with more to give asks again. |

### The delve

Plan 44 · SD8, SD9 (`Models/Delve/`, `Core/GameEngine.Delve.cs`; rulings, "The delve"). A hollow is named by its key in `Data/hollows.json` (`brinecave`, `rootwood`, `heartpeak`, `old_tower`).

| Command | What it does |
|---|---|
| `delve go "<hollow>"` | The team's first two who may go down (no Egg, nobody fainted or locked) go down the hollow as copies (`GameState.Delve`, `DelveScreen`); the script waits until the run is over and settled at the camp (the bag's finds kept, the recruits home, the board's requests done) and hears `RESULT` 1 cleared, 2 fallen, 3 escaped by the rope, 0 when nobody went (the hollow not open at the camp's rank, or no two to send). A game with no window plays the run at once by the plain policy. It stops a scene's hurry. |
| `delve open "<hollow>"` | `RESULT` 1 when the camp's rank has opened the hollow, else 0. |
| `delve able` | `RESULT` 1 when two of the team may go down, else 0. |
| `delve board` | The day's three requests on the camp's board (`GameState.DelveBoard`); the script waits until it is put down. Nothing in a game with no window. It stops a scene's hurry. |
| `delve rank` | `RESULT` the camp's rank: the hollows cleared. |
| `delve reward` | The next prize the board's requests have earned, handed over as `give` hands an item (its fanfare, its two lines), `RESULT` 1; nothing waiting, 0. |

### The loop catch

Plan 44 · SD10 (`Models/LoopCatch.cs`, `Core/GameEngine.Loop.cs`; rulings, "The loop catch"). The warden's one command, `loop`; a task is an id of `Data/loop-catch.json`.

| Command | What it does |
|---|---|
| `loop go "<task>"` | A try at the task (`GameState.Loop`, `LoopScreen`): its Pokémon is calmed by three loops drawn round it. The script waits until the screen is left and hears `RESULT` 1 when it was calmed, else 0 (it slipped away, or the try was given up). Nothing of the player's is touched, and what a task pays is the script's own `give`. A game with no window plays the try at once by the autopilot (a test has it fail with `HeadlessScriptHost.LoopSlips`). It stops a scene's hurry. |
| `choir go` | Lavinia's choir (plan 46 · CP24, its second sitting; `GameState.Choir`, `ChoirScreen`, `Models/ChoirSong.cs`): a song of 32 beats at 96 a minute, every eighth a rest, with 28 entries of three voices (low on left, middle on up, high on right), each brought in within its beat's window (widened by a timing assist; sung for the player under Automatic). The script waits until the screen is left and hears `RESULT` 1 when 21 entries or more were brought in on time, else 0. Nothing of the player's is touched. A game with no window sings it at once by the autopilot (a test has it fail with `HeadlessScriptHost.ChoirFalters`). It stops a scene's hurry. |
| `calus go` | Toma's căluș (plan 46 · CP23; `GameState.Calus`, `CalusScreen`, `Models/CalusDance.cs`): a figure of 24 steps danced on the stick's four ways at 120 beats a minute, each within its beat's window (doubled under a timing assist; danced for the player under Automatic, since the trial is set against nobody). The script waits until the screen is left and hears `RESULT` 1 when 18 steps or more were danced, else 0 (fewer, or the dance given up or never begun). Nothing of the player's is touched. A game with no window dances it at once by the autopilot (a test has it fail with `HeadlessScriptHost.CalusStumbles`). It stops a scene's hurry. |

### Treats

Plan 35 · BN3; `docs/mechanics/rulings.md`, "Care". The bakers' one command, `treat`; the confectioners sell with `shop "treats"`.
A flavour is `spicy`, `dry`, `sweet`, `bitter` or `sour`, a berry's flavour its strongest; `most` (or nothing) is the flavour
the bag has most berries of, three at least.

| Command | What it does |
|---|---|
| `treat can [most\|spicy\|dry\|sweet\|bitter\|sour\|mixed]` | `RESULT` 1 when a bake could be made: three berries of the flavour, or for `mixed` one of each of the five; else 0. |
| `treat bake [most\|spicy\|dry\|sweet\|bitter\|sour\|mixed]` | Takes the berries (the most plentiful kind first) and puts the treat in the bag: a grade-2 treat of the flavour, or the Rainbow Loaf for `mixed`. `RESULT` 1 and `{item}` naming it, or 0 and nothing taken. |

### The pasture

Plan 35 · BN5 and BN6; `docs/mechanics/rulings.md`, "The pasture". `if pasture` holds where the region the player stands in has
a pasture (its region file's `pasture`) and the game is played by the modern rules: `common.PC` asks it first. One command,
`pasture`; each act answers `RESULT`, and some name `{thing}` or `{item}`. The acts after `count` are of the Pokémon the script
belongs to (a body of the herd or of one away on a job); with nobody they answer 0.

| Command | What it does |
|---|---|
| `pasture enter` | Notes the tile the player stands on and the way they face, and warps them to the pasture's gate. `RESULT` 1, or 0 where there is none. |
| `pasture leave` | Warps the player back to the tile the visit began on, facing as they did. `RESULT` 1, or 0 outside a visit. |
| `pasture box [-1\|1]` | The box shown in the meadow (`RESULT` and `{number}` its number from 1, `{thing}` its name); with -1 or 1 the box before or after it is shown, the PC's own box follows, and the herd is laid afresh. |
| `pasture pick` | Opens the PC's boxes to pick the box that grazes (the boxes' screen with only the box to change; A takes the box shown, B none); the script waits for it, and a box taken is shown in the meadow with the herd laid afresh. `RESULT` 1, or 0 outside a visit. |
| `pasture picked` | Whether the last `pasture pick` took a box: `RESULT` 1 and `{thing}` its name, or 0. |
| `pasture count` | `RESULT` and `{number}` how many of the box walk the meadow. |
| `pasture mood` | Its mood shown in a bubble: `RESULT` 0 (glum) to 4 (elated), `{thing}` the word. |
| `pasture find` | What it holds today, once a day: `RESULT` 1 and `{item}` with it put in the bag, or 0. |
| `pasture pet` | A pat: `RESULT` 1 when it counted for friendship today, 2 when it only lifted the mood. |
| `pasture feed` | The item last chosen (`chooseitem meal`) eaten: `RESULT` 1 and `{item}`, 0 too full, 2 nothing to eat. |
| `pasture care` | Opens the care close-up on it and waits; the field comes back as it closes. |
| `pasture take` | Into the team: `RESULT` 1 taken, 2 the team full, 3 the run's rules refuse it, 4 an Egg. |
| `pasture job` | One away on a job, at its work: `RESULT` and `{number}` the whole hours it has left (0 once due back), `{thing}` its job's word; of the nursery's basket or the cave's cart, the one of that job due back first. |

`chooseitem meal` opens the bag on its berries and treats.

### The Stroll Counter

Plan 35 · BN7; `docs/mechanics/rulings.md`, "The Stroll Counter". `common.PC` asks about it first where the counter is in
the bag. One command, `stroll`; each act answers `RESULT`, and some name `{thing}` or `{number}`.

| Line | What it does |
| --- | --- |
| `stroll back` | Whatever the counter met goes to the boxes and whatever it found to the bag; its own Pokémon comes back into the boxes paid for its strides. `RESULT` 1, `{thing}` its name and `{number}` its strides, or 0 when nothing rode in it; 3 (and `{thing}`) with the boxes full, when nothing leaves the counter. Its own Pokémon goes first; what it met that finds no place stays in the counter. |
| `stroll caught` | How many Pokémon the last `stroll back` sent to the boxes: `RESULT` and `{number}`. |
| `stroll found` | How many things the last `stroll back` put in the bag: `RESULT` and `{number}`. |
| `stroll pick` | Opens the PC's boxes to pick a Pokémon (the boxes' screen over the box's places alone; A on a Pokémon takes it, B none); the script waits for it. `RESULT` 1, or 0 with something already in the counter. |
| `stroll put` | The Pokémon picked into the counter, out of its box: `RESULT` 1 and `{thing}` its name, 2 refused (an Egg, a locked heart), 0 none picked. |

### The crafting kit

Plan 39 · CR1; `docs/mechanics/rulings.md`, "Materials, crafting and cooking". The kit is a key item of ours (`Crafting Kit`,
`fieldUse` `CraftingKit`) that holds the pouch of materials (`Models/Materials.cs`, 999 of a kind at most, saved as
`SaveData.Crafting`). A material is named by its id (`softFluff`) or its English name (`"Soft Fluff"`) and a name the table
(`Data/materials.json`) lacks is a mistake of the file. One command, `craft`; later sessions of plan 39 add words to it and never
another command. `{material}` says the last material named, in the language chosen, and `{materials}` how many.

| Command | What it does |
|---|---|
| `craft has` | `RESULT` 1 when the kit is in the bag, else 0. |
| `craft give kit` | Puts the kit in the bag once and sets `FLAG_GOT_CRAFTING_KIT`: `RESULT` 1, or 0 and nothing given when it is held already; `{item}` names it. The text and the fanfare are the script's. |
| `craft give "Soft Fluff" 3` | Adds to the pouch, silently: `RESULT` and `{materials}` are how many fitted (the pouch stops at 999 of a kind). |
| `craft take "Soft Fluff" 3` | Takes exactly that many out: `RESULT` 1, or 0 and nothing taken with fewer. |
| `craft count "Soft Fluff"` | `RESULT` and `{materials}` are how many the pouch holds. |
| `craft open` | Looks into the kit (`UI/CraftingScreen.cs`) and waits for it to be put away. |
| `craft tm` | Plan 39 · CR4, from a PC: looks into the kit on its TMs tab (the TM maker) and waits for it to be put away; `RESULT` 1, or 0 and nothing opened without the kit in the bag. `common.PC`'s modern branch offers it as TM MAKER once the kit is held. |
| `craft tradable` | Plan 39 · CR3, the workshop's apprentice: `RESULT` 1 when the pouch holds three of some type's common material whose rare one isn't full (the one held most of, the table's order breaking a tie), and `{material}` names it and `{materials}` says 3; else 0. |
| `craft trade` | Trades three of that material for one of its type's rare: `RESULT` 1 and `{material}` names the rare one, or 0 and nothing traded. |
| `craft pantry` | Plan 39 · CR6, the workshop's counter: looks into the kit on its PANTRY tab, which sells the pot's goods into the pouch for money, and waits for it to be put away; `RESULT` 1, or 0 and nothing opened without the kit in the bag. |
| `craft deli` | Plan 34 · PD7, Mesagoza's deli: the same PANTRY screen for a Paldean picnic's sandwiches, with no kit needed; `RESULT` 1 (0 only where the host keeps no pouch). |
| `craft cram empty`, `craft cram add`, `craft cram go` | Plan 33 · GL8, the Master Dojo's cram-o-matic (`Models/CramOMatic.cs`), with no kit needed: emptied (what was in it goes back into the bag); the item the last `chooseitem` chose dropped in (`RESULT` how many are in it, 0 where none was chosen); and worked with four in it (`RESULT` 1 and `{item}` what came out, on the script's die; 0 with fewer). |
| `craft crosses` | Plan 39 · CR8, the workshop garden's keeper: looks into the kit on its CROSSES tab (the table of what crosses, and those found) and waits for it to be put away; `RESULT` 1, or 0 and nothing opened without the kit in the bag. |
| `craft meal "beanHotpot" [plain\|good\|great\|superb]` | Plan 39 · CR6 (CR7's waiters): the team eats a dish of `recipes.json`'s `kitchen` there and then, at the grade named (great when none is): HP back by the grade's share, conditions cured, and the dish's power started for the grade's level and length (a type's encounters of the Normal type, there being no berry); nobody's friendship rises, which is the camp's. `RESULT` 1 when it started a power. A dish the table lacks is a mistake of the file. |
| `craft gather` | Plan 39 · CR2, a gathering spot's `common.Gather`: the spot the script belongs to gives one of its kind's finds into the pouch, once a calendar day, `{material}` and `{materials}` naming it; `RESULT` 1, or 0 when it has been picked today, and 0 with nothing drawn without the kit in the bag. |
| `craft cleared tree`, `craft cleared rock` | Plan 39 · CR2: after a tree is cut or a rock smashed, with the kit in the bag, one time in three a piece of timber or quarry stone goes into the pouch (`RESULT` 1, `{material}` and `{materials}` naming it); without the kit nothing is drawn. |
| `craft learn "mask_bear"`, `craft knows "mask_bear"` | Plan 46 · CP13: a pattern of the kit, which a recipe of `recipes.json`'s `kit` waits for (the winter masks' four, `mask_bear`, `mask_goat`, `mask_horse`, `mask_stag`): `learn` teaches it once, with or without the kit in the bag (`RESULT` 1 when new, 0 when known already), silently, the lines and the fanfare being the script's; `knows` asks it (`RESULT` 1 or 0). A recipe with a pattern is listed and made only once it is learned. A pattern no recipe names is a mistake of the line. |

### The training hall

Plan 36 · TR2; `docs/mechanics/rulings.md`, "The training hall". A hall's people run common scripts (`common.TrainingCoach`,
`common.TrainingClerk`; TR5 and TR8 add the keeper and the teacher), so a region's hall is a room, a way in and its people.
One command, `train`; later sessions of plan 36 add words to it (`peak`, `tera`) and `power`, never another for the drills.
`drill` and `reset` act on the Pokémon the last `choosepokemon` chose. TR9 adds no word: the clerk's second shelf, the
later machines, is a `shop` (`training_hall_machines`), and `common.TrainingTutor`, the hall's tutor of the later games'
moves, is `tutor moves "training_hall"` and the shard tutors' other words.

| Command | What it does |
|---|---|
| `train open` | `RESULT` 1 once a Hall of Fame of any region has been entered (the hall's Champion's things: the stall, peak training, the teacher, the keeper), else 0. |
| `train drill` | Opens the drill screen (`UI/TrainingScreen.cs`) on the Pokémon chosen and waits for it: `RESULT` the grade won and one (1 bronze, 2 silver, 3 gold), 0 when the screen was left before a drill or nobody fit was chosen (none, or an Egg). The effort and the records are the screen's. |
| `train reset all` | Takes the chosen Pokémon's effort in all six stats to nought and reckons its stats at once: `RESULT` 1, or 0 when it had none. |
| `train reset attack` | The same for one stat: `hp`, `attack`, `defense`, `spatk`, `spdef` or `speed`. |
| `train prize` | Hands over the first prize the drills' records have earned and the coach hasn't (`Data/training.json`'s `drillPrizes`: each stat's first gold its vitamin, then every tenth gold a Bottle Cap and every fiftieth a Gold Bottle Cap once a Hall of Fame is entered) into the bag: `RESULT` 1 and `{item}` names it, or 0 when nothing is owed. The text and the fanfare are the script's; a loop hands over all of it. |
| `train peak check` | Whether the chosen Pokémon may take peak training (plan 36 · TR3, `Models/HyperTraining.cs`): `RESULT` 1 ready, 0 nobody chosen or an Egg, 2 under level 50, 3 every stat's IV 31 or at its peak already, 4 neither a Bottle Cap nor a Gold Bottle Cap in the bag. |
| `train peak` | Asks which stat of the chosen Pokémon shall reach its peak: each stat it may take, with the judge's word for its IV, where a Bottle Cap is held, and ALL SIX where a Gold Bottle Cap is, then NEVER MIND. The answer takes one cap from the bag and trains: `RESULT` 1 for one stat (`{thing}` names it), 2 for all six, 0 when nothing was trained. |
| `train tera check` | Whether the chosen Pokémon's Tera Type may be changed (plan 36 · TR5, `Models/TeraChange.cs`): `RESULT` 1 ready, 0 nobody chosen or an Egg, 2 Ogerpon's or Terapagos's own, 3 no type it hasn't with fifty shards of it in the bag. |
| `train tera` | Asks which Tera Type the chosen Pokémon shall take: each type it may, with the shards held of it, then NEVER MIND. The answer takes fifty shards and changes it: `RESULT` 1 (`{thing}` names the type, `{item}` the shard), 0 when nothing changed. |
| `power level` | The level a training hall's teacher teaches powers at now (plan 36 · TR8): `RESULT` 0 with no Hall of Fame entered, 1 with one, 2 with two or three, 3 with four or more. |
| `power learn` | Teaches the kinds of the host's region (`Data/powers.json`'s `teachers`) at that level, each kept where it was higher: `RESULT` how many were learned or raised, `{thing}` their names and `{number}` the level; 0 when nothing changed. |
| `power grant exp 2 10` | Puts a power in force (a kind of `Models/Powers.cs`'s `PowerKind`, a level of 1 to 3, minutes of play) through the one door, `PowerState.Grant`: `RESULT` 1, or 0 where the host keeps no powers. |

### Join Avenue

Plan 22 · U11; `docs/mechanics/rulings.md`, "Join Avenue's growth". The avenue's growth (`Models/JoinAvenue.cs`) is the
story's own variables (`VAR_UNOVA_JOIN_AVENUE_VISITORS`) and flags (`FLAG_UNOVA_JOIN_AVENUE_MANAGER`, set by the owner's
script; the day's `FLAG_DAILY_UNOVA_JOIN_AVENUE_VISITORS`).

| Command | What it does |
|---|---|
| `joinavenue visit` | On the first coming of a day, once the player manages the avenue, the day's visitors come (two more than the rank). `RESULT` and `{number}` how many came, 0 for none. |
| `joinavenue rank`, `joinavenue visitors`, `joinavenue next` | `RESULT` and `{number}`: the avenue's rank (1 to 10, one more for every ten visitors), every visitor it has had, the visitors still wanted for the next rank (0 at the top). |
| `joinavenue shop market`, `flowers`, `cafe`, `stones`, `vitamins`, `antiques` | Opens that shop with its stock at the shop's own level (`JoinAvenue.StockOf`, lists of `marts.json`: the market's second from level 2 and third from 4, the flowers', the café's from 2, the antiques' from 3) and waits, `RESULT` 1, noting the money in hand for `tally`; 0 where the shop isn't open (the stones from rank 7, the vitamins from rank 9, the antiques once a visitor has opened it). |
| `joinavenue open raffle`, `dojo`, `salon`, `nursery`, `antiques`, `stones`, `vitamins` | `RESULT` 1 once that shop is open (`JoinAvenue.IsOpen`: the five of `JoinAvenue.Invited` once their `FLAG_UNOVA_JOIN_AVENUE_<SHOP>_OPEN` is set, the shop girls' at ranks 7 and 9), else 0; `{number}` the rank it opened at before invitations. |
| `joinavenue dojo hp`, `attack`, `defense`, `speed`, `spatk`, `spdef` | Trains the Pokémon `RESULT` names (after `choosepokemon`) in that stat (`JoinAvenue.Train`: 4 effort a level of the dojo, 20 at level 5, cut to the rules' cap of a stat and to 510): `RESULT` and `{number}` the effort gained, 0 when it can gain no more there, 254 for an Egg, 255 with none chosen; `{wearer}` names it. The fee is the script's (`takemoney`, between `till` and `tally dojo`). |
| `joinavenue salon` | Grooms the Pokémon `RESULT` names (`JoinAvenue.Groom`: 10 friendship at level 1 of the salon, five more a level, never past 255): `RESULT` the friendship gained, with the dojo's codes. |
| `joinavenue nursery` | Once a day (`FLAG_DAILY_UNOVA_JOIN_AVENUE_NURSERY`) every Egg of the team is brought on by `JoinAvenue.NurseryCycles` (2 up to rank 4, one more a rank, never under one cycle): `RESULT` how many, 0 with none or once warmed today. |
| `joinavenue raffle` | Once a day (`FLAG_DAILY_UNOVA_JOIN_AVENUE_RAFFLE`) a ticket drawn on the game's own chance gives its prize (`JoinAvenue.RafflePrize`, the raffle's level, by what the whole avenue has spent, moving the draw up six a level), with the item fanfare and the lines `give` says: `RESULT` 1, 0 once drawn today; `{item}`. A test rolls for it. |
| `joinavenue visitor 1`, `2`, `3` | The passer-by standing at that place (`JoinAvenue.VisitorAt`, by the avenue's visitors so far, never by chance) greets the player: the line is `ui.json`'s `joinAvenue.visitor.N.greeting`, said under its `name`. `RESULT` is which of the sixteen. |
| `joinavenue invite 1`, `2`, `3` | The offer of the passer-by standing there (`JoinAvenue.Offer`): `RESULT` 0 where the shop they would open is open already, 9 where the avenue's rank has no room for another (`JoinAvenue.RoomAt`: one invited shop at rank 1, one more a rank), else 1 to 5, the shop of `JoinAvenue.Invited` (raffle, dojo, salon, nursery, antiques) they would open; `{number}` the room at the rank. The script opens it with `setflag FLAG_UNOVA_JOIN_AVENUE_<SHOP>_OPEN`. |
| `joinavenue till`, `joinavenue tally market`, `flowers`, `cafe`, `stones`, `vitamins`, `antiques`, `dojo`, `salon` | `till` notes the money in hand (as `shop` does); `tally` adds what the money fell by since to that shop's own spending (`VAR_UNOVA_JOIN_AVENUE_SPENT_<SHOP>`; a sale that leaves more in hand adds nothing): `RESULT` and `{number}` what was added. |
| `joinavenue level market` … `salon`, `raffle` | `RESULT` and `{number}`: the shop's level, 1 to 5, by the money spent in it (`JoinAvenue.LevelOf`: goods $5,000, $15,000, $30,000, $60,000; the dojo and the salon $2,000, $5,000, $10,000, $20,000; the raffle by the whole avenue's spending, $10,000, $30,000, $60,000, $100,000). |

### The Trainer Hill

Plan 21, part l; `docs/mechanics/rulings.md`, "The Trainer Hill". A climb of Emerald's Trainer Hill on Route 111
(`Models/Frontier/TrainerHill.cs`), kept in the story's own variables (`VAR_HOENN_TRAINER_HILL_*`), so nothing new is
saved. A floor is laid on the one map `TrainerHillFloor` from those variables by a script's warp to it
(`GameEngine.MapNamed`); its two trainers are people of the map (`hill_trainer_1`, `hill_trainer_2`) whose script is the
floor's `Trainer`. `{hill:TIME}` is the climb's time, `{hill:BEST}` the challenge's best and `{hill:BEST_NORMAL}`,
`{hill:BEST_VARIETY}`, `{hill:BEST_UNIQUE}`, `{hill:BEST_EXPERT}` each challenge's; `{hill:MIXED_NORMAL}` and its kin the
fastest climb of that challenge among the records mixed in from other saves (plan 40 · GE10), with whose it is.

| Command | What it does |
|---|---|
| `trainerhill begin normal`, `variety`, `unique`, `expert` | Starts a climb of that challenge: the first floor next, no trainer beaten, the clock running from the play time. |
| `trainerhill active`, `trainerhill mode`, `trainerhill floor` | `RESULT` the climb's state (0 none, 1 climbing, 2 lost, 3 at the roof), its challenge (0 to 3), its floor (1 to 4, 5 the roof; `{number}`). |
| `trainerhill laid` | `RESULT` 1 when the floor's trainers stand on the map, 0 on a floor a loaded game came back to (a warp to the floor lays it again). |
| `trainerhill opponent` | `RESULT` 1 when whoever the script belongs to is a trainer of the floor not yet beaten (`{foe}`). |
| `trainerhill fight` | Their battle, a battle of the Frontier's on the player's own team at the team's highest level, beside the floor's other trainer when that one too sees the player and is not yet beaten (`RESULT` 1 won, 0 lost). |
| `trainerhill lost`, `trainerhill end` | Marks the climb lost; lets go of it. |
| `trainerhill climb`, `trainerhill down` | The stairs up (`RESULT` 1 at the roof, where the clock stops); the stairs down (`RESULT` the floor come to, 0 the lobby). |
| `trainerhill prize`, `trainerhill record` | Hands over Emerald's prize for the time (`RESULT` 0 given, 2 given already); holds the time against the challenge's best (`RESULT` 0 a new record, kept; 1 not; 2 held already). |
| `trainerhill mixed` | `RESULT` and `{number}`: how many of the records mixed in from other saves have climbed the Hill at all (plan 21's leftovers). |

### The Hidden Grottoes

Plan 22 · U11; `docs/mechanics/rulings.md`, "The Hidden Grottoes". A grotto's mouth (`npcType` `GrottoHollow`) runs
`common.GrottoMouth`, which takes the player into Black 2's one grotto room (`HiddenGrotto`, `hidden_grotto.txt`); what each
grotto holds is `Models/HiddenGrotto.cs` over `Data/world/unova/grottoes.json`, kept in the story's own variables
(`VAR_UNOVA_GROTTO`, `VAR_UNOVA_GROTTO_<n>`, `VAR_UNOVA_GROTTO_<n>_STEPS`).

| Command | What it does |
|---|---|
| `grotto mouth` | The grotto whose mouth the script's person stands as becomes the one gone into (`RESULT` 1, or 0 for no grotto). |
| `grotto which` | `RESULT` the number of the grotto gone into (0 for none): the way out puts the player before its mouth. |
| `grotto visit` | The grotto as it is come to: full the first time, refilled by a roll for every 256 steps walked since it was emptied. `RESULT` 0 empty, 1 a Pokémon (`{foe}` its species, and the person `grotto_mon` of the place stood as it), 2 an item (`{item}`). |
| `grotto battle` | Its Pokémon met with its species' hidden ability, as a `wildbattle` (its `RESULT`); the grotto is empty whatever comes of it. |
| `grotto take` | Its item handed over with the found lines, and the grotto empty. |

### The Battle Dome and its bracket

Plan 14 · B8; `docs/mechanics/rulings.md`, "The Battle Dome". Emerald's tournament in the Battle Frontier's annex
(`Models/Frontier/BattleDome.cs` over `Models/Frontier/Bracket.cs`): three Pokémon entered at the desk
(`BattleFrontierAnnex.txt`) go in as copies at level 50 or under; fifteen trainers of the Frontier's table are drawn by the
Tower's rooms for the tournaments won in a row and shuffled with the player into a bracket of sixteen; before each match the
player sees the opponent's three and sends two in; the other matches of the round are fought headless by the battle's core.
The tournament lives between the desk and the hall (`BattleDome.txt`, whose arrival script loops round by round) as the host's
`Dome`, and is not saved: a game closed in the hall loses it, and the next one begun ends the streak.

| Command | What it does |
|---|---|
| `bracket enough` | `RESULT` 1 when the team holds three Pokémon that could go in together. `{number}` three, `{banned}` the species of the banlist the Pokédex has seen. |
| `bracket choose`, `bracket check` | Opens the team for three to be chosen, and waits: `RESULT` 1, or 0 when backed out of. Then 0, or 1 for two of one species and 2 for two holding the same item. |
| `bracket begin` | Draws the tournament (its fifteen trainers, their teams and the bracket) with the three chosen; a tournament left unfinished before it ends the streak first. |
| `bracket active`, `bracket round` | `RESULT` 1 while a tournament is under way; the round to come, 0 to 3 (3 the final), `{number}` 1 to 4. |
| `bracket show` | Opens the bracket to be looked at (the screen `Bracket`), and waits. |
| `bracket opponent` | Stands the round's opponent in the room as `opponent`, with their look; `{foe}` names them. |
| `bracket pick` | Opens the bracket on the opponent's card beside the player's three for two to be sent in, and waits; a host that answers nothing sends the first two. |
| `bracket battle` | The match: the two sent in as copies against the two of the opponent's three that do best against the player's (`RESULT` 1 won, 0 lost). |
| `bracket won`, `bracket lost` | Decides the player's match and fights every other match of the round headless; `won` is `RESULT` 1 when that was the final. |
| `bracket finish won`, `bracket finish lost`, `bracket points` | Writes the record (a win lengthens the streak of tournaments, a loss ends it; `RESULT` and `{number}` the streak); hands over the Battle Points a tournament won earns (3, one more for each won in a row before it, up to 10). |
| `bracket streak`, `bracket best`, `bracket end` | The tournaments won in a row and the most ever (`{number}`); lets go of the tournament. |
| `bracket brain` | `RESULT` 1 when the one the player meets in this round is the Dome Ace, Tucker, who sits in the other half of a tournament he comes to (after four won in a row, nine and every fifth after) and wins every match but the player's (`EmeraldBrains`). |

### The Battle Palace and the Battle Arena

Plan 14 · B9; `docs/mechanics/rulings.md`, "The Battle Palace" and "The Battle Arena". A round of seven trainers in either
venue of the annex (`Models/Frontier/BattleVenue.cs`): three Pokémon entered at the venue's desk (`BattleFrontierAnnex.txt`,
`PalaceDesk` and `ArenaDesk`) go in as copies at level 50 or under, made whole for every battle; seven trainers of the
Frontier's table are met one after another, three against three, under the venue's rules (the Palace's Pokémon choose by their
natures; the Arena's bouts are judged after three turns). The round lives between the desk and the hall (`BattlePalace.txt`,
`BattleArena.txt`, whose arrival scripts loop battle by battle) as the host's `Venue`, and is not saved.

| Command | What it does |
|---|---|
| `venue enough`, `venue choose`, `venue check` | As `bracket`'s: three that could go in together (`{banned}`), the team opened for three to be chosen and waited on, two of a species (1) or the same item (2). |
| `venue begin palace`, `venue begin arena` | Draws the round's seven trainers and their teams with the three chosen; a round left unfinished before it ends that venue's streak first. (Kiloude City's Battle Maison, a third venue in plan 23's first build, is `facility house` since plan 37 · FC2, below.) |
| `venue active`, `venue next` | `RESULT` 1 while a round is under way; the battle to come, 0 to 6, `{number}` 1 to 7. |
| `venue opponent` | Stands the battle's trainer in the room as `opponent`, with their look; `{foe}` names them. |
| `venue fight` | The battle, three copies against the trainer's three under the venue's rules (`RESULT` 1 won, 0 lost). |
| `venue won` | Counts the win: the streak lengthens and the next trainer is to come; `RESULT` 1 when it was the seventh. |
| `venue finish won`, `venue finish lost`, `venue points` | Writes the venue's record (a round won counts, a loss ends the streak; `RESULT` and `{number}` the streak); hands over the Battle Points a round won earns (3, one more for each round won in a row before it, up to 10). |
| `venue streak palace`, `venue best arena`, `venue end` | A venue's battles won in a row and the most ever (`{number}`); lets go of the round. |
| `venue brain` | `RESULT` 1 when the battle to come is the venue's Brain: Spenser, the Palace Maven, at the 21st battle won in a row, the 42nd and every 21st after; Greta, the Arena Tycoon, at the 28th, the 56th and every 28th after (`EmeraldBrains`; the round's seventh). |
| `venue nature` | The Frontier island's nature girl (plan 21's leftovers): for the Pokémon `RESULT` names after `choosepokemon`, `RESULT` the group of moves it leans to in the Palace with more than half its HP (0 attacking, 1 looking after itself, 2 working on the foe), `{thing}` what it does with half or less (`ui.json`'s `palaceLean`); 3 an Egg, 4 nobody chosen. |
| `venue tent verdanturf`, `venue tent fallarbor`, `venue tent slateport` | Hoenn's Battle Tents (plan 21 · H3's last part; rulings, "Hoenn's Battle Tents"): a round of three trainers on the Palace's, the Arena's or the Factory's rules (`BattleVenueChallenge.BeginTent`), met at the highest level of the three chosen and never under thirty as the region maps it (Slateport's at thirty, on rentals, with no three chosen); `{number}` the trainers' level. A tent keeps no streak and earns no Battle Points: `won` is 1 on the third win, `finish` writes nothing, `points` is 0. |
| `venue rent`, `venue trade`, `venue length` | Slateport's six rentals on the Factory's own screen, three to be chosen (`RESULT` 1 once three are rented); after a win, one of the three for one of the trainer just beaten (`RESULT` 1 when one was swapped); the round's length (7, or a tent's 3). |

### The later games' battle places

Plan 37 · FC2; `docs/mechanics/rulings.md`, "The later games' battle places". One command for every place of plan 37,
`facility <place> <word> [what]`, each place a word (`house`, the streak house in Kiloude City's Battle Maison:
`KiloudeCity_BattleMaison.txt`, `KiloudeCity_BattleMaisonHall.txt`) and each later place more words of the same command,
never a command of its own. A challenge (`Models/Facilities/StreakChallenge.cs`) is an endless streak a battle at a time:
those entered go in as copies at the room's level, whole every battle, against trainers of the later sets of the tiers the
streak has reached, or the room's host. It lives between the desk and the battle room as the host's `Facility` (a game
closed in the middle of one finds none, and the next begun ends the streak); one put down (`pause`) is kept in the records
and saved with them.

| Command | What it does |
|---|---|
| `facility house way single`, `... way double`, `... way triple`, `... way rotation` | Chooses the room (the normal one); `facility house hard hard` (or `hard normal`) its hard room. |
| `facility house hardopen`, `facility house size` | `RESULT` 1 once the way's hard room is open (its host beaten); how many go in (3, 4, 6 or 4; `{number}`). |
| `facility house enough`, `... choose`, `... check` | As `venue`'s, for the room's count: that many who could go in together (`{number}`, `{banned}`), the team opened for them to be chosen and waited on, two of a species (1) or the same item (2). |
| `facility house begin` | Begins the challenge with those chosen; a challenge walked out on ends the room's streak first. `RESULT` and `{number}` the streak it begins from. |
| `facility house paused`, `facility house resume` | `RESULT` 1 when a challenge put down waits in any room of the place (that room is chosen); takes it up again (`RESULT` 0 when the team no longer holds the same Pokémon in the same places, which ends the streak; `{number}` the streak). |
| `facility house streak`, `... best`, `... latest`, `... board` | The chosen room's battles won in a row, the most ever and the last streak's (`{number}`); the place's records' board, waited on. |
| `facility house active`, `... next`, `... host` | `RESULT` 1 while a challenge of the place is under way (its room is chosen); the battle to come (`{number}`, from 1); `RESULT` 1 when it is the host's. |
| `facility house opponent`, `facility house battle` | Stands the battle's trainer in the room as `opponent` (`{foe}`); the battle in the room's format (`RESULT` 1 won, 0 lost). |
| `facility tree way multi`, `facility tree partner` | The Battle Tree's Multi room (plan 23: two entered, two trainers against the player and a partner of ours): `opponent` then stands the pair as `opponent` and `opponent_2` (`{foe}` names both, `RESULT` 2) and the battle is a double with a partner; `partner` stands the room's partner as `partner` (`{partner}`, `RESULT` 1, 0 in a room with none). |
| `facility tree scouted`, `facility tree scout`, `facility tree pick [n]`, `facility tree picked` | The Battle Tree's scouting (plan 23, Alola finished): a trainer beaten in its single or double room is kept as a partner the Multi room may be fought beside (ten at most, the most recent kept). `scouted` is how many (`{number}`); `scout` names the next, the most recent first, for `{partner}` (`RESULT` its number from 1, 0 past the last); `pick` chooses the one `scout` last named, `pick n` the nth and `pick 0` the tree's own partner; `picked` is which is chosen. The choice holds for every Multi challenge begun or taken up after it. |
| `facility tree cast`, `facility tree partnercast` | The partners' tree's famous trainers (plan 37 · FC3, `Data/tree-cast.json`): the number in the cast, from 1 (0 for anyone else), of the trainer of the battle to come and of the Multi room's partner, which the hall turns into their line (`setvar VAR_ALOLA_TREE_CAST RESULT`, `call CastLine`). A member of the cast stands in the way at every tenth battle of a Super room and a Champion at its 50th, once their region's Hall of Fame is set; beaten, they are scouted like the rest. |
| `facility titles member`, `... level`, `... visitor`, `... dress`, `... visit` | The house of titles on Kalos's Route 7 (plan 37 · FC4, `Models/Facilities/TitlesHouse.cs`): `member` battles the member spoken to with three of the later sets at the title's level over the highest of the team (that level is `level`'s `{number}`), drawn by the day's seed (`VAR_KALOS_CHATEAU_SEED`), never relevelled (`RESULT` 1 won, 0 lost; a win adds its points to `VAR_KALOS_CHATEAU_POINTS`, `{number}`); `visitor` draws the day's visitor of another finished region into `VAR_KALOS_CHATEAU_VISITOR` (`RESULT` 1, 0 for none); `dress` stands them as the hall's `opponent` (`{foe}`); `visit` battles them with their own team at the journey's post-game level under an id of the house's own, so their region's trainer is never beaten by it. |
| `facility trainertower challenge single`, `... double`, `... knockout`, `... mixed` | FireRed's Trainer Tower on Seven Island (plan 37 · FC6, `Models/Frontier/TrainerTower.cs`): begins a climb of that challenge with its clock running. `climbing` is the climb's state (0 none, 1 climbing, 2 lost, 3 at the roof); `floor` the floor (`{number}`, 9 the roof); `kind` its kind (0 single, 1 double, 2 knockout); `opponent` stands the battle's trainers as `opponent` and `opponent_2` (`{foe}`, `RESULT` how many); `fight` their battle on the player's own team (`RESULT` 1 won, 0 lost); `cleared` 1 once the floor is beaten; `lost` marks the climb lost; `climb` takes the stairs (`RESULT` 1 at the roof); `prize` the challenge's prize, once (`RESULT` 0 given, 2 given before); `record` the time held against the best (0 a new best, 1 not, 2 held already); `end` lets the climb go. `{tower:TIME}`, `{tower:BEST}` and `{tower:BEST_SINGLE}` and its kin say the times. |
| `facility stadium cup crest` (`sprout`, `spark`, `pebble`, `summit`), `... choose`, `... cupcheck`, `... rent`, `... cupbegin`, `... cupnext`, `... cupbattle`, `... cupwon`, `... cupprize`, `... cupend` | The cups' stadium off the annex's lobby (plan 37 · FC7, `Data/cups.json`): chooses a cup; has three of the team chosen (`RESULT` 1, 0 when backed out of); why they may not enter (0 they may, else a `CupRefusal`); lends three rentals instead; begins the run of eight; stands the battle to come's trainer (`{foe}`, `{number}`); fights it (`RESULT` 1 won); counts the win (`RESULT` 1 at the eighth); hands over the cup's points (`{number}`) and the first time its prize (`RESULT` 1, `{item}`); ends the run. |
| `facility stadium region Sinnoh` (and the rest), `... roundbegin`, `... roundnext`, `... roundbattle`, `... roundwon`, `... roundend` | The Leaders' round (plan 37 · FC7): chooses a region (`RESULT` 1 when its Hall of Fame opens it); begins with the three chosen; stands the next trainer (`{foe}`, `{number}`); fights them at 100 (`RESULT` 1 won); counts it (`RESULT` 1 when the round is cleared, kept in `VAR_ANNEX_ROUND_CLEARED_<REGION>`); ends it. |
| `facility sparring way fire` (any type), and the frame's words | The sparring room (plan 37 · FC7): a streak room whose ways are the types; `check` is 3 when one of those chosen is not of the room's type. |
| `facility institute test single`, `... test double`, `... choose [ladder]`, `... testbegin`, `... testnext`, `... testbattle`, `... testleft`, `... testscore`, `... testend` | Nimbasa's Battle Institute's test (plan 37 · FC8): the format; those going in chosen (three, or four in a double; `choose ladder` the ladder's season's count); begins the five; stands the battle to come's trainer (`{foe}`, `{number}`); fights and scores it (`RESULT` 1 won; `{number}` the score); the battles left; the total (`{number}`, `RESULT` its rank 0 to 5); keeps the best of the format (`RESULT` 1 a new best; `{number}` its place on the board). |
| `facility institute season`, `... band`, `... ladderformat`, `... laddernext`, `... ladderbattle` | The ladder (plan 37 · FC8): brings the season to the game's month (`RESULT` the Battle Points the season gone paid, handed over; `{number}` the rating); the rating's band (`RESULT` 0 to 4); the season's format (1 single, 2 double); draws and stands the next opponent (`{foe}`, `{number}` their rating); fights them (`RESULT` 1 won; `{number}` the rating after). |
| `facility house won`, `... points`, `... opened`, `... trophy` | Counts the win (`RESULT` 1 when it was the host's; `{number}` the streak); hands over its Battle Points (`{number}`); `RESULT` 1 when it opened the hard room; `RESULT` 1 when it won the hard room's trophy, which it keeps in the story (`VAR_KALOS_HOUSE_TROPHY_<WAY>`). |
| `facility house pause`, `facility house finish won`, `facility house finish lost`, `facility house end` | Puts the challenge down (the script saves with `frontier save`); ends it and its streak, kept as the latest (`{number}`); lets it go. |

### The Battle Pike and the Battle Pyramid

Plan 14 · B10; `docs/mechanics/rulings.md`, "The Battle Pike" and "The Battle Pyramid". Two more venues of the annex, entered at
their desks (`BattleFrontierAnnex.txt`, `PikeDesk` and `PyramidDesk`) with three Pokémon that go in as copies at level 50 and stay
as the round leaves them. The Pike's round (`Models/Frontier/BattlePike.cs`) is fourteen rooms, each behind one of three doors
(`BattlePike.txt`: the hall's arrival gives the hint, its doors' triggers choose; `BattlePikeRoom.txt`: the room's arrival plays
what is behind the door, its doorway north passes it). The Pyramid's (`Models/Frontier/BattlePyramid.cs`) is seven dark floors,
each a map made from the round's seed (`BattlePyramidFloor.txt`: its arrival, its trainers, its wild Pokémon, its finds, its
stairs). Both live as the host's `Pike` and `Pyramid` and are not saved.

| Command | What it does |
|---|---|
| `pike enough`, `pike choose`, `pike check`, `pike begin` | As `venue`'s: three that could go in together, the team opened, two of a species (1) or the same item (2); the round begun (a round left unfinished ends the streak first). |
| `pike active`, `pike hint`, `pike hintdoor` | 1 while a round is under way; the hint for the room to come, drawn once a room (0 nostalgia, 1 whispering, 2 Pokémon, 3 people, 4 the Pike Queen; `{number}` the room, 1 to 14); the door it is of (0 left, 1 middle, 2 right). |
| `pike door 0`, `pike door 1`, `pike door 2` | Chooses that door: the room behind it is drawn and made ready; `RESULT` its kind. |
| `pike room`, `pike opponents`, `pike fight` | The room's kind (0 a trainer, 1 a full rest, 2 a visitor, 3 a strange power, 4 a rest for some, 5 a wild Pokémon, 6 a hard trainer, 7 two trainers, 8 the Pike Queen; 255 none); stands its trainers as `opponent` and `opponent_2` (`{foe}`); its battle on the three as they are (`RESULT` 1 won, 2 run from, 0 lost). |
| `pike queen`, `pike status`, `pike giver`, `pike healed`, `pike lost` | Which of her teams the Pike Queen brings to the room (0, 1, 2); the condition a strange power gave (its number, 0 none; `{foe}` the Pokémon, `{number}` how many); 1 for the Kirlia, 2 the Dusclops; how many a rest healed (`{number}`); 1 when all three have fainted. |
| `pike passed`, `pike finish won`, `pike finish lost`, `pike points`, `pike streak`, `pike best`, `pike end` | Passes the room (`RESULT` 1 when it was the fourteenth); as `venue`'s: the record, the Battle Points, the rooms passed in a row and the most ever, the round let go. |
| `pyramid enough`, `pyramid choose`, `pyramid check`, `pyramid begin` | As `pike`'s; `begin` also draws the seven floors' seeds. |
| `pyramid active`, `pyramid enter`, `pyramid arrive`, `pyramid floor` | 1 while a round is under way; lays the floor the player is on, which a `warp "BattlePyramidFloor"` then goes to; puts the player on its way in; the floor, 1 to 7 (`{number}`). |
| `pyramid opponent`, `pyramid fight` | 1 when whoever the script belongs to is a trainer of the floor not yet beaten (`{foe}`); their battle, or where the script belongs to nobody of the floor the Pyramid King's (`RESULT` 1 won, 0 lost). |
| `pyramid wild`, `pyramid light`, `pyramid find` | The battle of the wild Pokémon met (1 won, 2 run from, 0 lost); widens the light after a battle won; uses the script's own find on the three (`{item}`, `{entrant}`; 0 when nobody needed it). |
| `pyramid lost`, `pyramid climb`, `pyramid king` | 1 when all three have fainted; climbs the stairs (`RESULT` 1 once the seventh is climbed, `{number}` the floor come to); which of his teams the King brings to the top (0, 1, 2). |
| `pyramid finish won`, `pyramid finish lost`, `pyramid points`, `pyramid streak`, `pyramid best`, `pyramid end` | As `pike`'s, the streak in floors. |

A place's own `HiddenItem` script stands in for the common one when something hidden there is found (the Pyramid's finds).

### The World Tournament

Plan 14 · B11; `docs/mechanics/rulings.md`, "The World Tournament". Black 2's Pokémon World Tournament in the Battle
Frontier's annex (`Models/Tournament.cs` over `Models/Frontier/Bracket.cs`, the events in `Data/tournaments.json`): an event
chosen at the desk (`BattleFrontierAnnex.txt`, `TournamentDesk`), three Pokémon entered under the species and item clauses and
copied at exactly level 50, up or down (`Battle/Sim/LevelScaling.cs`), seven of the event's trainers seated with the player in a
bracket of eight, matches of three against three, and the other matches of a round fought headless by the battle's core. The
tournament lives between the desk and the hall (`WorldTournamentHall.txt`, whose arrival script loops round by round) as the
host's `Tournament`; nothing of it is saved but the record (`FrontierRecords.Tournament`) and the Battle Points.

| Command | What it does |
|---|---|
| `tournament events` | Opens the events (the screen `Tournament`, the counter `events`) and waits: `RESULT` the event chosen counted from 1 (Sinnoh's Leaders 1, the Champion's event 2), or 0 when backed out of or not open yet. |
| `tournament enough`, `tournament choose`, `tournament check` | As `bracket`'s: three that could go in together; the three chosen on the team's screen (`RESULT` 1, or 0); the clauses (0, 1 two of one species, 2 two holding one item). |
| `tournament begin`, `tournament titles` | Seats the event's eight and draws the bracket with the three chosen; every title won (`RESULT` and `{number}`). |
| `tournament active`, `tournament round` | `RESULT` 1 while a tournament is under way; the round to come, 0 to 2 (2 the final), `{number}` 1 to 3. |
| `tournament show`, `tournament opponent` | Opens the bracket to be looked at (the counter `bracket`) and waits; stands the round's opponent in the room as `opponent` in their own look, `{foe}` naming them. |
| `tournament battle` | The match: the three at level 50 against the opponent's three at level 50, the tournament's own songs, nothing paid or gained (`RESULT` 1 won, 0 lost). |
| `tournament won`, `tournament lost` | Decides the player's match and fights every other match of the round headless; `won` is `RESULT` 1 when that was the final. |
| `tournament finish won`, `tournament finish lost`, `tournament points`, `tournament end` | Writes the record (a title for a win); hands over the event's Battle Points for a title (`RESULT` and `{number}`); lets go of the tournament. |
| `tournament rental` | Plan 14 · B12: `RESULT` 1 when the event chosen is the rental event, whose three are lent as it begins (`tournament choose` then opens nothing and is 1); `tournament check` is also 3 when a type bracket's three are not each of one of its types. |

### Amity Square's walk

Plan 06 · R16c; `docs/mechanics/rulings.md`, "Amity Square's walk". The rules are `Overworld/AmitySquare.cs`, and what
the walk remembers is the story's own variables under the original's names (`VAR_FOLLOWER_MON_ACTIVE`, `_PARTY_ID`,
`_SPECIES`, the three of the next find, `VAR_AMITY_SQUARE_STEP_COUNT`, `VAR_AMITY_SQUARE_GIFT_ID`, and our own
`VAR_AMITY_SQUARE_GIFT_MAN_PLACE`), so a script may ask them. The Pokémon out of its ball is the square's
`follower_mon`, off the map behind `FLAG_HIDE_AMITY_SQUARE_FOLLOWER_MON` until it walks; it follows the player by
itself, also on a walk a script sends the player on, and is behind them wherever `place player` puts them. `{walker}`
names the Pokémon last asked about, or the one that walks along.

| Command | What it does |
|---|---|
| `amity arrive` | Draws the day's gift of the man of the park and where he stands (`AmitySquare_OnTransition`: a die of sixteen, then one of five); `RESULT` is his place, 0 to 4. |
| `amity may` | `RESULT` 1 when the team has one of the species the square lets in, four more of them with the National Pokédex (`AmitySquare_CheckPartyHasSpecies`), and the asking starts from the team's first place. |
| `amity next` | The next Pokémon of the team that may walk, an Egg never: `RESULT` 1 and `{walker}` names it, or 0 with none left. |
| `amity walk` | The one last named is out of its ball: `follower_mon` takes its looks and its name and walks behind the player from here, its steps counted from nought and its first find decided (three dice). The script waits while its model is made. |
| `amity leave` | It follows nobody any more (the script takes it off the map by its flag). |
| `amity walker`, `amity grown` | `RESULT` 1 while a Pokémon walks along, which `{walker}` names; and 1 when it is one of the six starters grown up, who have moods of their own. |
| `amity find` | Speaking to it: `RESULT` 0 with fewer than two hundred steps since the last find or nowhere to put what it has, 1 a berry, 2 an accessory, which `{thing}` names. The count starts again and the next find is decided. |
| `amity gift` | What the man offers today: `RESULT` 0 five of a berry, 1 an accessory; `{thing}` names it. |
| `amity take`, `amity give` | What was found, or offered, goes into the bag or the Fashion Case with the item's fanfare and the lines `give` and `giveaccessory` say: `RESULT` 0 when the Fashion Case has no room for it. |

### The camera kit

Plan 09 · L4; style guide, "Story scenes", "The camera kit". The rules are `Overworld/CameraRig.cs`: where the field's
camera looks, its lens, the cinema bars and the field's pace as one state, over whatever camera the place has (the
open country's, a cave's, a room's). Every move eases out of where it is and into where it goes. A move of the
camera's own is waited for, as a pan always was; ended in `nowait` it goes on under whatever comes next, which is how
two are played at once (a path written `nowait`, and the zoom after it). The bars and slow motion never hold the
script up.

| Command | What it does |
|---|---|
| `camera pan X Y [0.8] [nowait]` | The camera looks at a tile's middle instead of the player, and stays. From a spot it was sent to already it eases on from there. |
| `camera follow <who> [0.8] [nowait]` | The camera gets onto someone's feet over that time and keeps on them wherever they walk. `camera follow player` brings it back to the player and leaves the lens, the bars and the pace as they are. |
| `camera path X Y [X Y …] [4] [nowait]` | The camera travels through the middles of up to eight tiles, from where it looks now, and stays at the last. The number left over after the pairs is its pace in tiles a second (0.25 to 16, 4 unless given), which it gathers over half a second and loses over the last half second. The script waits as long as the path takes. |
| `camera zoom 1.5 [0.8] [nowait]` | The lens alone, to a factor of 0.5 to 4: 1 is the place's own, 2 shows everything twice as large, 0.5 twice as much ground. The pitch and the distance don't change, so nothing leans. In a room, which is seen whole, a zoom in lets the camera look where it is sent as far as the zoom leaves room. |
| `letterbox on [0.4]`, `letterbox off [0.4]` | The cinema bars slide in or away (120 units at the top and the bottom): over the field and a script's black screen, under the text box. |
| `slowmo 0.25 [2]` | The field runs at that share of its pace (0.1 to 1) for that many seconds (2 unless given) and is back by itself; `slowmo 1` ends it now. It slows people's steps and gestures, the player's, life, weather and a scene's effects; never the camera, the bars, the text, a bubble, a fade or the script's own waits, so `wait 2` is two seconds at any pace. |
| `lighting 21`, `lighting clock` | The field's light held as at that hour of the day (0 to 23.99) for a scene, or given back to the clock (plan 20, part w: the night aboard the S.S. Aqua). Only the picture is held, a battle's begun under it too: `if time`, the wild Pokémon, the radio and the day's events go by the clock as ever. It lasts until the player next goes somewhere (a warp, a door, a white-out, a new game or a loaded one), so give it after the scene's `warp`; in a hurry it is held at once as when played. |
| `starraid begin "giacomo"` | A raid on a Team Star base's gate begins (plan 34 · PD5; `Models/StarRaids.cs`): in an open map with the base's `<base>_yard` marker, the crew's Pokémon stand round it and the player's first three are sent at them by Let's Go against the clock. The script goes on at once and should end; the game starts the base's `<Base>RaidWon` or `<Base>RaidLost` of `starfall_street.txt` as the raid ends. The five bases are `giacomo`, `mela`, `atticus`, `ortega` and `eri`. A host with no field notes it (`starraid giacomo`). |
| `camera release [0.6] [nowait]` | Everything back over that time: the camera to the player, the lens to the place's own, the bars away, time to its pace. A script that ends, however it ends, releases what it left; so does a battle lost. |

A reveal, as a chapter writes it: the bars come in while the camera drifts up to the altar, the lens closes on what
appears there, and the moment itself is slowed.

```
script Reveal
  letterbox on
  camera path 31 26 31 23 1.5 nowait
  say "Everything is ready."
  camera zoom 1.4 2 nowait
  effect rift 29 21 2
  wait 0.8
  slowmo 0.3 1.5
  effect burst 29 21
  show dialga
  wait 1.5
  say "At last."
  camera release 1.0
  end
```

### The original's set pieces

Plan 09 · L12; style guide, "Rooms", "Machines at work", and "Life", "Set pieces". Where the original's scripts call a
set piece by name, ours call ours. The rules are `Overworld/SetPieces.cs`: what each piece shows is a function of the
time since its line, on the field's own clock. The counts are the original's; the timing, the art and the sounds are
ours. Every one of them is waited for, by the runner itself, for as long as it takes, and takes no time at all where
the place has nothing to play it on (a room with no machine, someone who isn't on the map), so no script is ever left
waiting on one. Coming to another place ends them all.

| Command | The original's | What it does |
|---|---|---|
| `anim heal` | `PlayPokecenterHealingAnimation` | The healing machine of the room the player is in: a Poké Ball is laid on its tray for each Pokémon of the team that is no Egg (the original counts with `CountPartyNonEggs`), one every 0.35 s, then all of them are lit for the 3.6 s the heal's fanfare sounds, which the machine plays itself; then the tray is empty again. It heals nobody: `heal` does. In a room with no machine there is the fanfare alone, and nothing to wait for. |
| `anim pc on`, `anim pc off` | `PlayPCBootUpAnimation`, `PlayPCShutDownAnimation` | The screen of the PC before the player (the nearest that is used) comes on, with the PC's sound, and stays on; `off` puts out the one that is on, with its sound. 0.4 s and 0.3 s. The PC's own screen (`pc`) plays neither sound: a script that opens it switches it on first and off afterwards, as `common.PC` does. |
| `anim elevator up`, `anim elevator down [4]` | `PlayElevatorAnimation` | A lift's ride in the car the player stands in: the indicator's arrow runs the way it goes, the car hums and shudders, and a chime says it has arrived. The number is how many times it hums (1 to 12; four unless given, as in six of the original's seven scripts, the Battle Tower's having three), half a second each, and the arrival takes half a second more. It moves nobody: the script's own `warp` does. |
| `anim boat west\|east`, `anim lift` | ours (plan 46 · CP22) | Salina Ocnei's on Carpathia's open map, and nothing anywhere else: the salt cutter's boat rowed over the lake with the player aboard (20 s; the script puts the player down on the far shore itself), and the old lift climbing with two Stillers in it until it jams (7.5 s). |
| `anim halloffame` | `PlayHallOfFameHealingAnimation` | The Hall of Fame's machine: a ball is set in a socket for each of the team, an Egg's too (`GetPartyCount`), one every 0.35 s, and all of them are lit for 3.6 s to the machine's chime. The balls stay in their sockets until the room is left. |
| `shake <who> [8]` | `ShakeObject` | Someone is shaken where they stand: drawn three texels to either side by turns, so many times over (eight unless given, the original's count for Regigigas; 1 to 32), 0.13 s each. Their tile doesn't change. |
| `flicker <who> [6]` | `FlickerObject` | Someone flickers: unseen, then seen, changing so many times in all (six unless given, the original's count for Cresselia; 1 to 32) a fifth of a second apart, and seen again once it is over. They stay on the map throughout: a script that means them gone says `hide` afterwards, and sets their flag. |
| `photograph` | `CameronPhoto` | A photograph (plan 20 · J13: Clair's in the Dragon's Den): the next frame drawn is written into the player's screenshots folder as the screenshot key writes it, with its shutter and the toast that names the file. Put it after the line before it is put away and before a `wait`, so the picture is of the field. A host with no screen takes none, and a scene skipped takes none. HeartGold's photo album is not built. |

The original's one-off pieces (the lake guardians' machines, the Vista Lighthouse's binoculars, Giratina's shadow over
the Distortion World) are their chapters' own scenes, written with `effect` and the camera kit.

### Scenes that may be skipped

Plan 12 · Q20; style guide, "Field menus and notices", "A scene skipped". A scene is a stretch of a script that takes
the field from the player for a while to show something: people walking, the camera, effects, a long talk, a boss's
speech before a battle. A person who says two lines is not one. Two commands mark it, and nothing else about the
script changes:

| Command | What it does |
|---|---|
| `scene "Name"` | A scene begins. The name is the scene's own in its file (one to forty letters, digits, spaces, hyphens, apostrophes and underscores; quoted, or a bare word), and with the file it is the scene's key in a save: `route_201.The professor`. |
| `endscene` | The scene has been played to its end. That is what makes it **seen**: by the game it was played in (`StoryState.ScenesSeen`, kept in the save) and by this machine (`GameSettings.ScenesSeen`, kept with the options, so a second game knows it). |

```
script OnEnter
  if var VAR_LAKE_ACUITY_STATE != 1 end
  scene "Lake Acuity"
  camera pan 16 45 1.0
  ...
  setvar VAR_LAKE_ACUITY_STATE 2
  endscene
  end
```

**Where the two lines go.** `scene` goes after the questions of the story that lead the scene (`if var … end`, `if flag …
goto Done`), so that a way through the script which never plays the scene never begins it; `endscene` goes after the
last thing the scene sets, before the `end` (or the `return`) of every way out of it. A scene with two ways out has an
`endscene` on each. Neither may be guarded by an `if`: jump to a label and begin the scene there. A scene's battle, its
question and its warp are inside it: the scene goes on in the room it warped to, and after its battle. What it
`call`s is inside it too, so a script called from a scene marks none of its own, and one that ends the whole script
(`end`, as a talk that is also started by itself does) is called after the `endscene`.

**What ends a scene.** Its `endscene`, seen. Or, unseen: the script's `end` on some other way out, a battle lost that
the script couldn't go on from, the `return` of a called script that began it, the game stopping a script that went
wrong, another script started in its place. A scene begun again while it is open (a jump back over its first line, as
a question asked until it hears yes makes) goes on as it was.

**What the files are held to** (`ScriptLibrary.Problems`, so the content check and `StoryTests` both tell it): a scene
left open (no `endscene` below it in its script before another scene begins), an `endscene` with no scene above it, a
scene inside a scene (written out, or begun by a script the scene calls), and two scenes of one name in one place's
file.

**Skipping.** The options' "Skip scenes" says what the player may skip: nothing (`Off`, unless chosen), the scenes this
game or this machine has seen (`Seen`), or any (`Any`). While a scene that may be skipped runs, the menu button held
for a second puts the runner in a **hurry** (`ScriptRunner.Hurry`) until the scene's `endscene`, or until something
that waits for the player. In a hurry:

- nothing is waited for: a `wait`, a walk, a camera's move, an effect, a set piece;
- **a walk is still walked**, unseen: whoever a scene sends walking takes their own steps (the player the player's, so
  a ledge is hopped and a wall, or someone standing in the way, is given up at), in the time the scene gives them.
  The time a hurry doesn't wait (a `wait`, a bubble's seconds, a camera's move, a fade, a gesture, a set piece) passes
  for whoever is walking (`IScriptHost.Elapse`), and where the scene waits for its walks (`walk`, `waitmoves`) everyone
  walks to the end together (`Arrive`). So someone sent ahead with `move` before a `wait` is as far ahead when the
  player's `walk` begins as when the scene is played, and everyone ends on the tile, and facing the way, a played
  scene leaves them. Lines take no time in a hurry: a scene must not count on how long its text is read, played either;
- what is only said, shown or heard is dropped: every `say` and `text` (and the lines `give` and `find` say) unread, a
  bubble, a gesture, a sound, a fanfare, a cry, a shake, an effect that passes, slow motion;
- what leaves something behind is ended at once in the state it leaves: a `warp` arrives, and the place come to runs
  its `OnEnter` when the script is over, as ever; a `fade` is black or gone; the camera is where it was sent, at its
  lens, with the bars in or away; an effect that is held is lit; a PC's screen is on or dark and the Hall of Fame's
  balls lie in their sockets; a change of music is kept;
- **every flag, variable, item, Pokémon, `hide`, `show` and `place` happens exactly as when the scene is played.**

The hurry **stops** before anything that waits for the player or that can't be ended at once, which is then carried out
at the scene's own pace: `ask` and `choose`; a battle (`battle`, `wildbattle`, `catchinglesson`, `sweetscent`, `smashencounter`, `headbutt`,
`honeytree battle`, `master`); a screen (`starter`, `shop`, `pc`, `wardrobe`, `travel`, `namerival`, `choosepokemon`, `chooseitem`, `halloffame
show`, `credits`, `hatch`, `poffin cook`, `supercontest enter` and `photo`, `seal capsules` and `shop`, and everything of
`fossil`, `gamecorner`, `villa`, `palpark`, `frontier`, `tower`, `factory`, `hall`, `castle`, `arcade`, `tutor`, `amity`
and of the Underground's tunnels); `save`; a field move (`usemove`, `surf`, `climb`, `fly`, `teleport`, `escape`); and a
puzzle's pieces on the move (`flowerclock`, `pressbutton`, `gearbutton`, `platformlift`, `rotatetiles`). `ScriptRunner.StopsAHurry`
names every command one way or the other, and throws for one it hasn't been told of. After the answer, the battle or
the screen the scene goes on at its own pace, and the button held again skips on. A scene skipped to its `endscene`
counts as seen.

Outside a scene nothing can be skipped, and with the row off nothing is read or drawn. A test plays a script both
ways with `ScriptRunner.Impatient` (someone who holds the button the whole time), and `HeadlessScriptHost` notes what a
hurry dropped (`Unread`, `Dropped`) and tells as a problem anything it reached that it should have stopped before.

### The charms

Plan 40 · GE5; `docs/mechanics/rulings.md`, "The charms, critical captures and EXP for a catch". Which charm a Pokédex
filled earns is `Data/charms.json` (`Models/Charms.cs`), read from the player's Pokédex itself (`IScriptHost.Pokedex`;
a host with none has nothing due): each regional Pokédex the player has that is seen whole, or whose diploma they hold,
earns the next of the Oval, Exp., Catching and Mark Charms, whichever region's it is, but a Pokédex with a charm of its
own (`charms.json`'s `own`: the Carpathian Pokédex's Spindle Charm, plan 46 · CP27) earns that instead, and the National
Pokédex caught whole the Shiny Charm. A charm in the bag has been given, so nothing else is kept. Any region's designer hands over
what is due: Sinnoh's game director (`GrandLakeValorLakefrontWestHouse.Director`), FireRed's in Celadon Mansion
(`celadon_city_condominiums_3f.Designer`), HeartGold's in Johto's Celadon (`celadon_condominiums_3f.Director`) and
Emerald's in the Cove Lily Motel (`lilycove_city_cove_lily_motel_2f.Designer`) and, since plan 40 · GE4, Unova's, a person of
ours in Castelia City's Pokémon Center (`castelia_city_pokemon_center.Designer`). With nothing due each reads the diplomas
the Pokédex has handed out (`if diploma Ours`, then his own region's, then `if var DIPLOMAS >= 3`, then `> 0`) in lines
that stand after the charm lines of his script, so the numbers of the lines a translation file keeps do not move.

| Command | What it does |
|---|---|
| `charm due` | `RESULT` is how many charms are earned and not in the bag (0 with none), and `{item}` names the first of them. |
| `charm give` | The first charm due goes into the bag as `give` puts an item there (its fanfare, "received" and the Key Items pocket): `RESULT` 1. With nothing due nothing is given or said, `RESULT` 0. A designer with more to give asks `charm due` again and goes round (`if var RESULT > 0 goto Give`). |

```
script Designer
  face self player
  charm due
  if var RESULT > 0 goto Charms
  sayown
  end
label Charms
  say "Every page filled in! This charm is for players who see it through."
label Give
  charm give
  charm due
  if var RESULT > 0 goto Give
  end
```

### The Tales

Plan 46 · CP12; `docs/mechanics/rulings.md`, "The Tales". A tale is learned in the world (an elder, a painted wall, a
carved gate, a festival), never bought, and is kept by the story's own flag `FLAG_TALE_<ID>` (`TaleTable.FlagOf`), so
nothing new is saved. The id is a tale of `Data/tales.json`, checked as the script is read. A battle offers only the
tales learned, and only with the Book of Tales in the bag.

| Command | What it does |
|---|---|
| `tale learn "zmeu"` | Writes the tale into the Book: its flag is set, the key item's fanfare plays and two lines say so, `RESULT` 1. A tale already learned changes and says nothing, `RESULT` 0. Skipped as an item given is: the lines and the fanfare are dropped. |
| `tale has "zmeu"` | `RESULT` is 1 when the tale is learned, 0 when it isn't. |

```
script Elder
  face self player
  tale has "zmeu"
  if var RESULT > 0 goto Told
  say "Sit, child. I'll tell you how the Zmeu stole the sun."
  tale learn "zmeu"
  end
label Told
  say "Tell it well when your turn comes."
  end
```

### Records mixed between one's own saves

Plan 40 · GE10 (`Models/RecordMix.cs`): the record desk upstairs in every Pokémon Center (`common.RecordDesk`) mixes the
game's records with the player's other save slots, which are read and never written; a damaged slot and the game in play
give nothing. Each other game gives its trainer (stood in the friends' hall after the folder's files), its Hoenn secret
base (visited at its spot with `openbase visit`, listed by the base PC's REGISTRY) and its interview (on television).

| Command | What it does |
|---|---|
| `records mix` | Mixes with the other saves: `RESULT` is how many were mixed (0 with none), and `{thing}` names their players ("Ann and Bo"). |
| `records count` | `RESULT` is how many records the game keeps (at most eight, one to a game), and `{thing}` names whose. |
| `records bases` | `RESULT` is how many friends' secret bases are registered (one to a spot), and `{thing}` names whose. |

### The gift box and the trade board

Plan 40 · GE7 and GE8 (`Models/GiftBox.cs`, `Data/gifts.json`, `scripts/gifts.txt`; `Models/TradeBoard.cs`). A Gift Runner (`common.Courier`) and a trade desk (`common.TradeDesk`) are the scripts that use them.

| Command | What it does |
|---|---|
| `gift due` | `RESULT` (and `{number}`) is how many gifts wait now: terms held, not taken, nothing keeping them back. |
| `gift waiting` | `RESULT` is how many gifts hold and are not taken but wait for room on the team or for a run's rules. |
| `gift open` | The box's screen (`ScriptScreen.GiftBox`; the script waits): `RESULT` 1 with a gift chosen, 2 for TELL WORDS, 0 backed out of. |
| `gift give` | The gift chosen (the first due where none was) is noted taken and its script of `gifts.txt` is called as `call` calls (it ends in `return`): `RESULT` 1, or 0 with none due. |
| `gift words NAME` | The phrase kept under `NAME` (`phrase NAME` first) is told to the box: every gift of those two words, in either order, waits from then on. `RESULT` is how many it called up. |
| `gift backdrop "Lantern"` | A backdrop into the Fashion Case with the item fanfare and its two lines; `RESULT` 0, and nothing said, for one the case holds already. |
| `givepokemon "Pichu" 10 … in "Cherish Ball" ribbon RIBBON_GIFT_DAY from "the Gift Desk"` | An event Pokémon's own words, after `holding` and `knowing`: its ball, a ribbon on it, and who sent it as its first trainer. |
| `giveegg "Gible" in "Cherish Ball" ribbon RIBBON_CHAMPION_HEARTH from "the Laurel Gallery"` | A gift's Egg in its ball with its ribbon; `from` is who it was met from (hatched, it is the player's own). |
| `trade board open` | The region's trade board (`ScriptScreen.TradeBoard`; the script waits): `RESULT` the request chosen, 1 to 3, 4 for a blind trade, 0 backed out of. |
| `trade board 2`, `trade blind` | The Pokémon `choosepokemon` chose last sent to request 2 (or blind), the one received through the game's own way in, its trade evolution played: `RESULT` 1 done, 0 not the species or level asked, 2 met already, 3 an Egg or the last able to fight, 4 a run that holds its Pokémon, 5 no blind trade left today, 6 a locked heart (said in its own words). |

A gift's script is started by nothing but `gift give`, so `gifts.txt` is the one file besides `common` and `phone` that is no place's. A festival's flag (`FLAG_FESTIVAL_<ID>`, plan 40 · GE9, `Data/festivals.json`) is kept by the clock, never by a script; a script may ask it.
### The stage show

Plan 42 · PS1, PS2 (`Models/StageShow/`, `Data/show-props.json`, `Data/stage-shows.json`; `docs/mechanics/rulings.md`, "The stage show"). Nimbasa's theatre (`musical_theater.txt`) is where they are used.

| Command | What it does |
|---|---|
| `stageshow trunk` | The theatre owner's gift of the Prop Trunk and a first handful of Props (`ShowRecords.FirstHandful`), once: `RESULT` 1 (and `{number}` how many Props), 0 when it was given already. The words and the fanfare are the script's. |
| `stageshow has` | `RESULT` 1 once the trunk has been given. |
| `stageshow dress` | The dressing room (`ScriptScreen.DressingRoom`; the script waits): `RESULT` 1 when a dressing was kept, 0 otherwise (and 0 at once with no trunk). |
| `stageshow perform` | A show on the stage (`ScriptScreen.StageShow`; the script waits): `RESULT` the player's place, 1 to 4, or 0 backed out of. A fan of the lobby waits with a Prop afterwards. |
| `stageshow fan fan_1` | The Prop that fan (`fan_1`, `fan_4`, `fan_18`, the lobby's persons 1, 4 and 18) waits with goes into the trunk: `RESULT` 1 and `{thing}` its name, 0 when they wait with none, 2 when the trunk holds nine of it already (they go on waiting). |

The card-flip tables (plan 42 · PS3) are words of `gamecorner`: `gamecorner cards` seats the player at a table (the script waits; the coins come back to the case), `gamecorner prize goldenrod` asks from Goldenrod's list (HeartGold's TMs and held items), and `gamecorner pokemon` asks which of Goldenrod's three Pokémon (`RESULT` 1 to 3, 0 none; `{thing}` and `{price}`), whose price `gamecorner pay` takes (`RESULT` 0 with too few coins).

### The cafés and the travelling folk

Plan 43 · LF9 (`Models/Cafes.cs`, `Models/TravellingFolk.cs`, `Data/cafes.json`, `Story/ScriptRunner.Cafes.cs`). A café's id must be one of `cafes.json`'s. The six cafés' counters are each place's own `Barista` script (the Café Cabin, Celadon City's restaurant, the Olivine Café, the Sky Stand on Lilycove's roof, Join Avenue's café and Café Lumière in Lumiose City), and each place's `OnEnter` says `folk here "<id>"` and calls `common.FolkSeat`, which turns the answer into the five `FLAG_FOLK_<WHO>_HERE` flags; the five folk stand on one seat of every café, each shown by their flag, and speak through `common.FolkSinger`, `FolkStoryteller`, `FolkSwapper`, `FolkChatterer` and `FolkCollector`.

| Command | What it does |
|---|---|
| `cafe menu "cabin"` | Asks which of the café's three drinks, each with its price: `RESULT` 1 to 3, or 0 for none. `{thing}` names it and `{price}` its price. |
| `cafe order "cabin"` | Pays for the drink chosen: `RESULT` 0 short of money (nothing paid), 1 paid with the card stamped already today, 2 paid and stamped (the lead's friendship raised a little, `FriendshipEvent.Cafe`), 3 the tenth stamp, its gift due. `{number}` the card's stamps. |
| `cafe sip "cabin"` | Says the drink's line (`cafe.sip.<id>`, the lead named). |
| `cafe gift "cabin"` | The tenth stamp's gift handed over with the item fanfare and its two lines: `RESULT` 1, 2 with no room for the kettle in the decoration PC (nothing given), 0 with none due. Once a card's. `{thing}` names it. |
| `cafe card "cabin"` | The café's card on its screen (`ScriptScreen.CafeCard`); the script waits until it is put away. Nothing is shown in a game with no window. |
| `cafe orders "cabin"` | The café of orders (plan 42 · PS10; `ScriptScreen.CafeOrders`, `Models/CafeOrders.cs`): a shift behind the counter, played on its own screen while the script waits. `RESULT` 1 worked to its end, its tips paid as money and named by `{number}`; 0 left before it began or given up. A script offers it once a day with a `FLAG_DAILY_…` flag of its own. |
| `folk here "cabin"` | Who of the five sits in the café this week (`TravellingFolk.Seating`, a stable hash of the week's number, Monday to Sunday): `RESULT` 1 the singer, 2 the storyteller, 3 the swapper, 4 the chatterer, 5 the word-collector, 0 nobody. |
| `folk sing` | The phrase `SONG` sung (`phrase SONG` asks for it first) to the tune its two words' keys choose (FNV-1a, one of five songs of `Data/music/common/folk_*.mml`), which goes on playing (`music area` brings the place's own back): `RESULT` the tune, 1 to 5, or 0 with no whole phrase. `{thing}` the tune's name. |
| `folk tell` | The tale of the player, a line to each chapter whose mark the counters, the Badges, the Halls of Fame and the medals have passed (`IScriptHost.TaleFacts`): `RESULT` the chapters past the opening. |
| `folk swap` | Asks which of the week's three decorations of ours and then which of the decoration PC's own to give for it: `RESULT` 1 swapped (`{thing}` names what came), 2 not, 0 with nothing in the PC, 3 swapped already this week (`VAR_FOLK_SWAP_WEEK`). |
| `folk chat` | Chatters with the last phrase the player gave, whatever it was for (`StoryState.LastPhrase`, `LAST`): `RESULT` 1, or 0 with none given. |
| `folk teach` | Teaches the next six of the Roadside Sayings, the phrase picker's ninth group, once a day (`VAR_FOLK_WORDS_TAUGHT`, `VAR_FOLK_WORDS_DAY`): `RESULT` and `{number}` how many, 0 with today's lesson given, -1 with every word taught. |

### The neighbours

Plan 43 · LF8 (`Models/Neighbours.cs`, `Data/neighbours.json`, `Story/ScriptRunner.Neighbours.cs`), said of a neighbour in their home (`common.Neighbour`). Of anyone else nothing is said and nothing is won. A neighbour's spot faced is `openbase check` 5, and `openbase visit` goes in.

| Command | What it does |
|---|---|
| `neighbour greet`, `neighbour beaten`, `neighbour again` | Says their line under their name (`neighbourLines.greet.<id>` and its kin): at first, once beaten, and once their flag is won for the day. |
| `neighbour taken` | `RESULT` 1 where their flag has been taken today (or the script's subject is no neighbour). |
| `neighbour battle` | Their battle, a trainer's like any other, which may be lost at no cost: `RESULT` 1 won, 0 lost. The team is whole again before it. |
| `neighbour take` | Their flag taken, once a day, and taken down from over their PC: `RESULT` the home's new rank (2 to 4) where this flag raised it, else 0; `{thing}` their name, `{price}` the pieces the home holds. |

### The film desk

Plan 43 · LF10 (`UI/FilmDeskScreen.cs`; rulings, "The film desk"). The desk cuts a film from a recording of the Vs. Recorder's folder and is waited for like any screen; it changes nothing of the game or the story.

| Command | What it does |
|---|---|
| `film` | Opens the film desk over the field and waits until it is left: `RESULT` the films kept this visit (0 with none, and with a host that has no desk). |
| `notes "doina"` | Opens a professor's notes over the field (plan 46 · CP27; `Models/ProfessorsNotes.cs`, `UI/NotesScreen.cs`) and waits until they are put down: `RESULT` 1 when the reader turned to the last page, 0 otherwise. The name is one `ProfessorsNotes.Who` knows (`doina`, `ilie`). |
| `noble "Kleavor"` | Begins a frenzied Noble's fight in the field with the Noble of that species standing in the place (plan 23 · Z19, `Overworld/NobleFight.cs`): `RESULT` 1, or 0 where none stands here. The script should end there: the engine plays the fight once the field is the player's, and its end runs the place's own `Calmed` (calmed) or `DrivenBack` (driven back, out of balms), the Noble the script's subject. A host with no field notes the species (`HeadlessScriptHost.NobleFights`). |

### The rides

Plan 42 · PS7 (`Models/Rides/TrickSurf.cs`, `Data/surf-courses.json`; `docs/mechanics/rulings.md`, "Trick surfing"). Words of `ride` (`Op.Ride`), told from the Ride Pager's `ride "Tauros"` and `ride off` (`Op.RidePokemon`) by the word after it; Hau'oli's surf hut (`hauoli_city.SurfHut`) says them. A course's id must be one of `surf-courses.json`'s.

| Command | What it does |
|---|---|
| `ride surf "hauoli"` | The course ridden on its screen (`ScriptScreen.Ride`; the script waits): `RESULT` the player's place, 1 to 4, or 0 backed out of at the briefing; `{number}` the Battle Points it paid (a first place pays by its score's band, `SurfCourse.PayFor`; anything else nothing), which are the Frontier's already. |
| `ride runs "hauoli"` | `RESULT` the times the course has been ridden. |
| `ride best "hauoli"` | `RESULT` and `{number}` the course's best score. |

| `ride race "blossom"` | The riding race (plan 42 · PS8, `Data/race-tracks.json`) on its screen, the script waiting: `RESULT` -1 where no Pokémon of the team is of a riding size and able (`IScriptHost.RaceMount`; nothing opens), 0 backed out of at the briefing, otherwise the player's place, 1 to 4; `{number}` the Battle Points it paid (`RaceTrack.PayFor`, by place), which are the Frontier's already. The screen is told the track as `race:<id>`. |
| `ride raceruns "blossom"` | `RESULT` the times the track has been raced. |
| `ride racebest "blossom"` | `RESULT` and `{number}` the track's best score (10,000 less the finishing frame, or for one not home its way along in five thousandths). |

The Blossom Road's stable (`kalos_route_12.RaceStable`) says them.

| Command | What it does |
|---|---|
| `ride rope "joyful"` | The skipping game of a link room (plan 42 · PS9; `joyful` or `mossdeep`, `Models/LinkRooms/LinkGames.cs`) on its screen, the script waiting: `RESULT` -1 where no Pokémon of the team is able (`IScriptHost.RopeJumper`; nothing opens), 0 backed out of at the briefing, 1 played with no prize, 2 to 4 for the first to the third prize of berries; `{number}` the score. The script hands the berries over itself with `give`. The screen is told the game as `link:rope:<room>`. |
| `ride berries "mossdeep"` | The berry race, the same way (the counter lends a Dodrio, so `RESULT` is never -1). |
| `ride roperuns` / `ride berryruns` | `RESULT` the times the game has been played, in either room. |
| `ride ropebest` / `ride berrybest` | `RESULT` and `{number}` the game's best score. |
| `ride ropeturns` | `RESULT` and `{number}` the most turns of the rope cleared in one run. |

The two rooms' guides offer them (`two_island_joyful_game_corner.InfoMan`, from the room's scene value 4; `mossdeep_city_game_corner_1f.Attendant`), and their record boards read the bests (`JumpBoard`, `BerryBoard`).

### The film studio

Plan 42 · PS4 (`Models/Studio/StudioFilms.cs`, `Data/studio-films/`; `docs/mechanics/rulings.md`, "The film studio"). Director Wren speaks it at the studio building on Pokéstar Studios' lot behind Virbank's gate (`pokestar_studios_3.txt`'s `StudioDesk`), the usher at the lot's theater (`pokestar_studios_4.txt`'s `Premiere`), and his first desk in Jubilife TV's lobby (`JubilifeTV1F.txt`) still shoots the first two films for a game that hasn't come to Unova.

| Command | What it does |
|---|---|
| `studio shoot "emptySeat"` | A take of the film on its own battle (the cast lent, the foe, the fixed rolls, the beats; no EXP, money, bag or Pokédex, and nothing of the player's team): the script waits, and `RESULT` is the take's stars, 1 to 5 (0 with no studio or a film not open yet). The take is kept in the studio's records; a lost take is an ending, never a white-out. |
| `studio open "gildedHour"` | `RESULT` 1 when the studio's rank opens the film. |
| `studio stars "emptySeat"` | `RESULT` the film's best stars, 0 never shot. |
| `studio rank` | `RESULT` the studio's rank, every film's best stars summed. |
| `studio premiere "emptySeat"` | The film's best take shown again in the lot's theatre (plan 42 · PS4, part b): its Vs. Recorder file (kept in `replays/studio/`, never on the Vs. Recorder's own list) watched with the take's own lines said again, its ending, the crowd and the box office; the script waits, and `RESULT` is the box office in tickets (0 where no take of the film has been kept). |

### The Laurel Gallery and the Laurel Circuit

Plan 41 · EG2 and EG4 (`docs/mechanics/rulings.md`, "The Laurel Gallery" and "The Laurel Circuit"; `Models/LaurelGallery.cs`,
`Models/ChampionsCircuit.cs`). The gallery's plinths each read `halloffame look <region>`; the circuit's desk and the
Laurel Court's herald speak `circuit`. A host that keeps no circuit (`IScriptHost.Circuit`) answers 0 to every `circuit`.

| Command | What it does |
|---|---|
| `halloffame look Kanto`, `halloffame look earlier`, `halloffame look Circuit` | The Hall of Fame's record opened on one region's teams (its first kept however many came after), on the teams from before a team's region was kept, or on the Laurel Circuit's finals. |
| `circuit begin` | Begins a circuit where one may be (two regions of the chain finished, none under way): `RESULT` 1, else 0. |
| `circuit running`, `circuit ready` | `RESULT` 1 while one is under way; 1 once every finished region is stamped. |
| `circuit level`, `circuit stamps`, `circuit regions`, `circuit count` | `RESULT` is the circuit's one level, the regions stamped, the regions finished, the circuits won. |
| `circuit final Sinnoh`, `circuit stamped Sinnoh` | `RESULT` 1 when the region's Champion stands in the final under way (`Data/circuit.json`, a finished region's row), or when the region is stamped. |
| `circuit won` | The final won: the circuit is over and counted, the team kept for the circuit's plinth; `RESULT` is the circuits won. |

### The agency's cases

Plan 41 · EG7 (`docs/mechanics/rulings.md`, "The agency's cases"; `Story/Cases.cs`). A case's clues are flags its places'
scripts set (`FLAG_CASE_<ID>_CLUE_<KEY>`), its deductions asked at Looker's desk.

| Command | What it does |
|---|---|
| `deduce sinnoh 1` | The case's deduction asked as the field's question (`cases.<id>.deduce.<n>` of `ui.json`), the clues found as its answers in the case's order and LET ME THINK last (backing out answers it): `RESULT` 1 for the clue that answers, 0 for any other. |
### Pennant Hall and the Week's Work

Plan 41 · EG3 and EG6; `docs/mechanics/rulings.md`, "Pennant Hall, the hub's plaza" and "The Week's Work". `plaza` is
the hub's plaza (`Models/Plaza.cs`, the host's `Plaza`), `missions` its board (`Models/MissionBoard.cs`, the host's
`Missions`); a host that keeps neither does nothing and hears 0. `{pennants}` is the pennants held.

| Command | What it does |
|---|---|
| `plaza open` | The hall opened to its manager (it is saved from now on); `RESULT` the rank. |
| `plaza rank`, `plaza next`, `plaza pitches` | `RESULT` and `{number}`: the rank, the pennants still to earn for the next (0 at the top), the pitches at the rank. |
| `plaza coins` | `RESULT` the pennants held; they stand over the field until the script ends. |
| `plaza pitch N` | Asks which stall stands at pitch N: the stalls offered, LEAVE IT EMPTY, AS IT IS. `RESULT` 1 changed (the hall furnished afresh), 0 left as it was, 2 for a pitch the rank hasn't; `{thing}` the stall. |
| `plaza give N`, `plaza spend N` | Pennants paid in or spent; `give`'s `RESULT` is 1 when the hall had been opened (by its manager or by pennants paid before) and 0 the first time (the pennants are paid all the same, and keep the hall from then on), `spend`'s 1, or 0 when there aren't N to spend (nothing is spent). |
| `plaza guests` | The day's guests drawn on the first coming of a day; `RESULT` and `{number}` how many stand today. |
| `plaza stall` | Said of a keeper (`keeper_N`): `RESULT` the place in `plaza.json`'s list of the stall at their pitch, 0 for none; `{thing}` its name. |
| `plaza shop` | Said of a keeper: their stall's goods on the shop's screen at the hall's rank, paid in pennants; waits. |
| `plaza greet` | Said of a guest (`guest_N`): their first word of the day, `RESULT` and `{number}` the pennants it gave, 0 once greeted today; `{foe}` their name. |
| `plaza battle` | Said of a guest: their battle of the day, their team lifted to the furthest finished region's post-game level on a copy. `RESULT` 1 won (and paid, `{number}`), 0 lost, 2 already beaten today, 3 for no guest. |
| `missions read` | The board read: a new week drawn anew from the regions finished; `RESULT` how many missions it posts. |
| `missions open` | The board read and its screen opened; waits, `RESULT` the pennants it paid out. |
| `missions begin N` | The board's Nth mission begun where it is timed and no other runs; `RESULT` 1, else 0. |
| `missions waiting` | `RESULT` and `{number}` how many rewards wait to be claimed. |
| `missions claim` | Every reward waiting taken: its pennants to Pennant Hall, its items to the bag; `RESULT` and `{number}` the pennants. |

```
script Guest
  face self player
  plaza greet
  if result == 0 goto Again
  say "Here, a few pennants for the stalls."
label Again
  ask "Fancy a battle?"
  if no end
  plaza battle
  if result == 1 say "What a battle!"
  end
```

### The open world's places

Plan 32 · OW5. An open map (Galar's and Paldea's outdoors, plan 32; the open test world, `tools/OpenWorldBake/worlds/lab`)
is walked in millimetres, not tiles, so its scripts name **markers**: named places with a way of facing, written in its
places' files (`Data/world3d/<region>/places/<key>.json`, `docs/data-files.md`, "Open worlds"). A place's scripts are
`scripts/<key>.txt`, its area's key, as an overlay's are; where two areas hold a spot (a cave under a hill) the later
in `world.json`'s list is its place. A trigger's script runs once as the capsule's middle crosses into its volume, while
the story is at its variable's value (as a grid trigger's step onto its tile), and a place's `OnEnter` runs as the player
comes out of a door or a `warpto` onto one of its markers.

| Command | What it does |
|---|---|
| `walkto <who> <marker> [fast]` | Walks them to a marker of the open map and waits, as `walk` does: the capsule steered at a full tilt (a run with `fast`) by the same rules as the stick, sliding along what is in its way, until it is within 10 cm of the marker, where it is put on it facing the marker's way. The player walks straight at it; someone of the map (OW6) walks the navigation mesh's path to it, round what is in the way, and straight where there is no mesh or no path. A walk that comes no nearer for three quarters of a second is given up where it stands. In a hurry the walk is taken to its end unseen and ends on the marker the same way. |
| `placeat <who> <marker>` | Puts them on a marker, facing its way. What they stand in is not crossed into: no trigger runs. |
| `faceto <who> <marker\|who>` | Turns them toward a marker, the player or someone of the map (`player` turns nobody toward themselves). |
| `warpto "<open map>" <marker>` | Through a fade to a marker of an open map, from a grid map or an open one; in a hurry at once. The place's `OnEnter` follows. |
| `camera look <marker> [0.8] [nowait]` | Sends the open map's orbit camera to look at a marker (plan 32 · OW8): over the line's seconds the point it looks at goes from over the player to a metre over the marker and the camera turns round behind the player, away from it; waited for as a pan is, and there at once in a hurry. It holds there until the script ends, `camera release` or `camera follow player`, and comes home over 0.8 s (the camera keeps the way it was turned). `camera zoom` narrows or widens the orbit camera's lens, and `letterbox` and `slowmo` work in an open map as on the grid. |

`<who>` is `player` or someone of the open map by the name its place's file gives them (`people`, plan 32 · OW6;
`docs/data-files.md`, "Open worlds"): a name of nobody there is a script gone wrong in the game, and a problem
`HeadlessScriptHost` names when it is given the map (with none it writes down whoever it is told of: `OnMarker`,
`FacingToward`). Someone of an open map spoken to runs their own `script`, or what they are: a trainer `common.Trainer`,
anyone with lines `common.Talk`; a trainer whose cone sees the player walks up and runs `common.Trainer` (two who see the
player at once, `common.TrainerPair`), as the grid's do. In a file of an open map's place the
tile forms (`walk`, `move`, `place`, `camera pan`, `camera path`) are a problem, and so is a marker the map lacks; in a
file of a grid place the open forms are; and anywhere `warp` to an open map (it is gone to by `warpto`) and `warpto` to
no open map's marker are. `ScriptLibrary.OpenProblems` and `tools/ContentCheck` name each with its file and line.

A door into a grid room is no command: it is a volume of the place's file, crossed into as a trigger is, and the room's
way back out is an ordinary warp whose `targetMap` is the open map's name (its tile is passed over); it lands on the
`out` marker of the door of that map that leads into the room (the one nearest the way out, where two do).

```
script Cavern
  scene "Meeting"
  walkto player cavern_middle
  faceto player cavern_east
  camera look cavern_east
  say "Something moves at the far end of the cavern."
  endscene
  end
```

## The Pokégear's phone

Plan 20 · J3. Johto's Pokégear keeps its numbers in the story, a flag of ours to each (`FLAG_PHONE_CONTACT_JOEY`,
`Models/Pokegear.cs`), so a script may ask `if flag FLAG_PHONE_CONTACT_JOEY` and the test of flags asked about counts
`addcontact` as setting it.

| Command | What it does |
|---|---|
| `addcontact joey` | Registers a contact of the phone book (`Data/world/johto/phone.json`, by its id) in the Pokégear (the original's `RegisterPhoneNumber`): the host plays the jingle and says so over the field (dropped while a scene is skipped). `RESULT` is 1 for a number new to the phone and 0 for one it had. `ScriptLibrary.Problems` names a contact the book doesn't have. The travel phone's books (plan 43 · LF6: `Data/world/unova/phone.json`, `kalos/phone.json`, ids carrying the region's name, `unova_bianca`) are registered the same way, and the word over the field says the phone. |

A call is a script of `phone.txt`, the contact's id with each word's first letter up (`prof_elm`: `ProfElm`; one with
no script of their own plays `Nobody`), started by the game over the field when the player rings from the Pokégear or
a contact rings on a step. Before it starts the game sets `VAR_PHONE_CALL`, one of the game's own variables
(`Pokegear.KeptByTheGame`): 0 the player rang, 1 the contact rang to talk, 2 a trainer on their day and hour now asks
for a rematch (and from then on waits on their map, spinning, until fought: `battle self rematch`, as the Vs. Seeker's
do), 3 a rematch asked for is still waiting. A trainer who gives a number is a script of their place's file that
battles as `common.Trainer` does and, beaten, asks (`route_30.txt`'s `Joey`).

Hoenn's PokéNav (plan 21 · H2, part b; `Models/PokeNav.cs`) keeps the numbers of its Match Call the same way, by the
same flags: `addcontact` registers a contact of Hoenn's book too (`Data/world/hoenn/phone.json`, written by hand: Mom,
Mr. Stone and the rival so far), whose call is a script of `phone.txt` in the same way (`hoenn_mom`: `HoennMom`). The
PokéNav itself is a flag (`FLAG_SYS_POKENAV_GET`, Emerald's own), and its Match Call page another
(`FLAG_HAS_MATCH_CALL`): a script sets them. Nobody of Hoenn rings on their own yet, and no trainer of Hoenn is in the
book: their rematches by Match Call are a later session's.

## The Ruins of Alph's panels

Plan 20 · J5. A chamber's stone panel is a screen of its own (`UI/AlphPuzzleScreen.cs`, on `Models/AlphPuzzle.cs`).

| Command | What it does |
|---|---|
| `puzzle kabuto` | Opens the panel of that name (`kabuto`, `omanyte`, `aerodactyl`, `hooh`: `AlphPuzzle.Pictures`) and waits until it is left. `RESULT` is 1 when the picture was put back together and 0 when the panel was left as it was; nothing is kept of a panel left half done. Never skipped: a scene in a hurry stops before it. `HeadlessScriptHost.PuzzleSolved` says which a test wants. `ScriptLibrary.Problems` names a panel there isn't. |

## Who is on the map

A person can carry a flag that takes them off the map while it is set (`hiddenBy`) or one they wait for
(`shownBy`). The world's people take the original's own `hiddenBy` from the area file unless their overlay
entry says otherwise (`"hiddenBy": ""` keeps someone whatever the flag). Whoever is off the map is in
`Map.Absent` instead of `Map.NPCs`: not drawn, not in the way, not looking for a battle. The game puts everyone
where the flags have them whenever a flag changes.

People who appear later in the story are hidden at the start, as in the original: the chapter that brings them
sets their flag in `common.NewGame` and clears it in their scene.

## Translating a script

The lines of a script are English, in the file; another language is a sibling file (`Data/text/<tag>/scripts/<file>.json`, `docs/data-files.md`, "Translating the scripts, the overlays and the rooms"). The parser numbers the lines that speak (`Instruction.TextIndex`, counted from nought in the order they are written: `say`, `text`, `ask`, `choose` with its answers, a `speaker` with a name; a line an `if` guards is numbered where it is written), and the runner asks `Text.Line(script, index, k, lines)` for the k-th string of the instruction before it fills the placeholders in. So:

- **A new line goes anywhere**, but rewording one makes its translations stale (they fall back to English and the report says so); inserting one between two others shifts the index of every later one, which the report shows as stale lines up to the end of the script. Add lines at the end of a script when it is easy to.
- **Write a placeholder as the English does** in every language (`{player}`, `{rival}`, `{var:VAR_X}`): a translation may use only those its English line has.
- `sayown` says a person's or a sign's own lines, found by the place and the id the overlay or map file gives them; a person with no id is found by the tile they begin on (`12,3`).
- The questions' Yes and No, and the lines the runner says for itself (a thing found, a prize list, a tutor's question), are the interface's: `ui.json`, section `scriptLines` and `found`.
- `dotnet run --project tools/TextTool -- extract <tag>` writes a language's skeleton, `-- report <tag> --lines` says what is missing.

## Trying a script without the game

`HeadlessScriptHost` is a game with no screen: messages are confirmed as they come (and kept in `Transcript`),
questions take the answers a test queued, battles come out as the test says, walks put people where they end
and note anything they walked into (`Problems`).

```csharp
var host = new HeadlessScriptHost { Map = map };
host.Answers.Enqueue(1);                      // "No" to the first question
var runner = new ScriptRunner(ScriptLibrary.Default, host);
runner.Start(ScriptLibrary.Default.Find("Clown1", "jubilife_city")!, clown);
runner.RunToEnd();
Assert.False(host.Story.Has("FLAG_RECEIVED_COUPON_1"));
```

A chapter's "story walk" test (plan 02) is this, script after script, on a copy of the chapter's maps.

In the game itself, `GameEngine.StartScript(name, subject)` starts one over the field, and the screenshot
harness's `story` mode shows them at work.
