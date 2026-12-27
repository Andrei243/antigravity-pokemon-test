# Plan 49 · Battles in real time for the Lumiose era

Written 2026-12-15, before any session, on the user's answer B2 of 2026-12-14 (`decisions/ANSWERS-2026-12-14.md`: "real-time battles in the Lumiose era: changed. Yes, plan them."). It replaces the default that stood since the study of what else to add (`studies/what-else-to-add-study.md`, question 1) and the user's decisions of 2026-11-07 (`decisions/USER-DECISIONS-2026-11-07.md`, "keep turn-based"), which this answer supersedes; plan 23's line that Z-A's battles "are not rebuilt" (its Lumiose decisions and Z22) now points here.

**Goal**: in the Lumiose era (plan 23 · Z21 to Z24), battles are fought in real time, as Legends: Z-A fights them: the trainer and the Pokémon move about, each move has a range and comes back after a cooldown instead of costing a turn, a move can be dodged by standing out of its way, a Pokémon can be switched at any moment, and a Mega Evolution is fed by a gauge. Everything else in the game stays turn-based.

**What is ours.** Nothing of Legends: Z-A is read: no table, number, line or picture. The rules below are our own, written for this game's battlers, moves and data; where Z-A's shape is followed (cooldowns, ranges, a gauge), the numbers are ours and `docs/mechanics/rulings.md` says so, as it does for the Royale (Z23) and the Wild Zones (Z22).

## Where we are

- **The rules are one turn-based core.** `Battle/Sim/BattleCore` is asked for choices (`Request`), answered (`Submit` of `BattleChoice`s), and works each answer out to the next question at once, writing a log (`BattleLog.cs`) that the face (`BattleEngine`) plays. A seed and the answers are the whole battle (`BattleRecord`, `Replay`, the Vs. Recorder's file). A move runs in the original's order (`ExecuteMove`, `Perform`, `Strike`, `StrikeOnce`, `AfterStrike`, all private iterators), and the end of a turn (`BattleCore.Turn.cs`) counts everything that lasts: screens, weather, Taunt, Encore, sleep, Future Sight, a terrain, Trick Room.
- **What counts in turns is everywhere.** `Volatiles` and `FieldState` hold counters ended by the turn's end; the trainer AI (`Battle/Sim/Ai`) scores a turn's choices; `Battler.Turn` is what a Pokémon took this turn (Counter, Revenge, Assurance). The damage itself (`DamageCalculator.Calculate`, both formulas, the oracle's 3,000 scenarios) knows nothing of turns and can be called by anything that has two `Battler`s and a `Move`.
- **There is a fight on a clock already, in the field.** Hisui's Nobles and the Lumiose era's rogues are `Overworld/NobleFight.cs` (plan 23 · Z19, Z22): GPU-free, a pure function of its seed and the player's input frame by frame, a Noble's wind-up, charge along a laid line, strikes within a reach of its path, balms thrown and a stun that opens a turn-based battle. The Pokéathlon's events (plan 15 · E6) are another: thirty frames a second, rivals thinking on the event's own seed, an autopilot for tests.
- **The Lumiose era** is a grid region that moves freely (`RegionFile.Movement` `Free`, plan 30 · FM7 to FM9), its people grown and live (the grown kit), the stick steering by the camera (plan 32's decision 17, the user's answer B1). Its battles today: wild Pokémon of twenty Wild Zones met by touch (`MeetWildPokemon`, plan 10 · F5's field Pokémon, F10's alphas), caught from the field by Z18's `FieldCatch`; the Rogue Megas (`BattleKind.Rogue`, a Titan's aura, first a `NobleFight` of balms as a stand-in for Z-A's real-time rogue fights); the Royale's challengers by night and its bonus card "a win within three turns" (`RoyaleCard`, `Royale.Score(log, turns, card)`), the judge's promotions Y to W; Z24's story, rank A and the Mega Dimension still to be written.
- **The battle's face** draws two platforms on a stage (`BattleStage`, `BattleArenas`), each Pokémon where its place stands (`FxPlaces`, `BattlePlaces`), its effects from place to place (`MoveFx`, placed for the camera director's shots, `BattleCamera`), the menus of `BattleHUD` and `ModernUi.Battle`. Nothing in it moves a Pokémon across the stage but a lunge, a dodge's step aside (plan 25 · Y5) and a body's motion (Y16).
- **Mastery exists.** `Move.Mastered` (Hisui's styles, plan 23 · Z18) says a Pokémon has mastered a move; nothing outside Hisui reads it.

## Decisions for the user

**Answered on 2026-12-24, after LB0** (decisions 1 to 5 and the two choices of look): 1, the widened battle stage; 2, the driver of its
own over the core; 3, **not the beat: everything is counted in seconds**, so each rule that counts in turns gets a time of its own
(the alternative below; LB1 writes the table of times and the beat is gone from the design, the face and decision 8 included); 4, every
move the era's Pokémon learn; 5, no accuracy roll. The wind-up's look is the **filling glow** and the camera is the **high** one.
Decisions 6 to 12: **approved as recommended**, the same day
(8 timed in seconds, as 3 has it).

Each has a recommended answer first. Session LB0 is a prototype made so that questions 1 to 5 are answered from pictures and a played battle, not from this text, as plan 30 · FM0 and plan 32 · OW0 were.

1. **Where a real-time battle is fought.** *Recommended:* **(a) on the battle stage, widened into an arena of the place's own ground** (a disc of about fourteen metres, the stage's sky and scenery round it), entered through the way into a battle the game has today (`SceneTransition`), the trainer and the Pokémon moving on it. Everything the battle's face has (the models, the effects, the stages, the HP boxes, the sounds) is kept. (b) In the field itself, with no transition, as Z-A has it: the city's street is the arena and the Pokémon models are drawn live on the grid map at battle scale. (b) is the look of the original and the larger build (the grid's renderer draws no battle model and its camera is steep); it is offered as LB7, after (a) has been played.
2. **What a real-time battle is, beside the core.** *Recommended:* **(a) a driver of its own on the clock, over the core's battlers and its one way of carrying out a move.** `Battle/Live/LiveBattle.cs` (GPU-free) owns the clock (thirty ticks a second), where everyone stands, the ranges, the cooldowns and the dodges; when a move lands it hands the move to the core's resolution, taken out of `ExecuteMove` into an entry point the turn-based course also calls, so every move effect, ability and item written for plans 06, 14 and 25 runs as it does in a turn; whatever the core counts in turns is counted in **seconds**, each rule its own (decision 3). (b) A second, smaller rules engine with its own short list of effects and no abilities, as Z-A has: fewer rules to bend, but a second damage path beside the oracle's and most of the game's moves thrown away. (c) Keep the turn-based core and put a gauge on each side that fills with time (an "active time" battle), the Pokémon still on their platforms: the cheapest, but no positioning, no range and no dodge, so not what the answer asked for.
3. **What a turn becomes.** *Answered: no beat; each rule has seconds of its own ("The table of times", below; the numbers are in the rulings). What was recommended and not taken:* **a beat of 1.5 seconds of the battle's clock**, on which the end of a turn runs (weather and its damage, poison and burn, Leftovers, screens and Taunt and Encore counted down, a terrain's heal), and by which everything counted in turns is counted (sleep's turns, Future Sight's two, Trick Room's five). A move's own `Battler.Turn` record (what it took this turn, for Counter and Revenge) is what it took in the last beat. The alternative is each rule given a time in seconds of its own, a table of hundreds of rows to tune.
4. **Which moves a real-time battle has.** *Recommended:* **every move the era's Pokémon learn** (the `lumiose-city` dex's 232 species and `hyperspace`'s 132: their learnsets by level, machine, tutor and Egg) gets a live row in `Data/live-moves.json` (ours, hand-written, strict): its **shape** (a strike in front of the user, a line, a circle round a point, round the user, the user alone), its **reach**, its **wind-up**, its **travel** and its **cooldown**, the first four from a rule over the move's data (`MoveFlags.Contact`, `MoveTarget`, power, category) and the cooldown from its power, with rows written by hand where the rule is wrong. A move with no row is refused in a real-time battle (greyed, as a sky battle greys the grounded moves, `WhyNotMove`), so a Pokémon brought from another region keeps the moves the era has. The alternative is a row for every move of the game (over nine hundred), or only the era's level-up moves.
5. **Accuracy and dodging.** *Recommended:* **a move hits what stands in its shape when it lands, and nothing else**: no accuracy roll, so a move with an accuracy under 100 has a longer wind-up or a narrower shape instead (the rule of decision 4), and accuracy and evasion stages widen or narrow the shape (Double Team's stage, Sand Attack's, a Bright Powder). A Pokémon told to dodge (a button) side-steps with a short time in which nothing hits it and a cooldown of its own; the trainer dodges by walking. Critical hits and the damage roll stay the battle's generator's. The alternative keeps the accuracy roll as well, so a well-aimed move can still miss.
6. **PP and the bag.** *Recommended:* **no PP is spent in a real-time battle** (the cooldown is the cost; a move's PP stay as they were, for a turn-based battle elsewhere), and **the bag stops the clock** while it is open, as the evolution's and the summary's screens stop a battle's playback today: a player chooses a Potion without being hit for it. The alternative spends PP as well, and keeps the clock running under the bag as Z-A does.
7. **Switching and the player's own body.** *Recommended:* **a Pokémon is switched at any moment** with a short recall (half a second, the clock running), and **the trainer can be hit** by a wild Pokémon's move whose shape takes them in: the screen's edge reddens, and a third hit within a few seconds stuns the player's Pokémon for a moment (never a loss of the battle by the trainer's body). The alternative keeps the trainer out of every move's reach.
8. **Conditions on the clock.** *Recommended:* each condition gets a rule of time of ours: **asleep becomes drowsy** (cooldowns half as long again, the Pokémon slower; it wakes after its own seconds or on a hit), **paralysis slows** its movement by half and stops it in fits (the fit is a roll every so many seconds, its own), **frozen** stops it until its roll thaws it or a Fire move does, **burn and poison** bite each at their own pace (2 and 3 seconds), **confusion** sends its moves off at an angle now and then; abilities and items keep their hooks and go by the table's seconds, with a list in the rulings of those that do nothing on the clock (Run Away). The alternative is Z-A's way of having no abilities at all in the era.
9. **Mega Evolution in a real-time battle.** *Recommended:* **a Mega gauge** under the Key Stone: landing moves fills it, full it lets the player Mega Evolve (`BattleChoice.Mega` on the next move), the Mega lasts while the gauge drains and the Pokémon returns to its form when it is empty, and recalling a Mega stops its gauge; and **a stronger move from the gauge**: a mastered move (`Move.Mastered`, set in the era as Hisui sets it, by level after learning) may be spent from a share of the gauge for a quarter more power or a longer effect, our version of the original's idea, never its numbers. Plan 06 · R20's once-a-battle Mega Evolution stays the rule of every turn-based battle. The alternative keeps R20's rule in the era too, with no gauge.
10. **Who it is for.** *Recommended:* **the region's file decides** (`RegionFile.Battle`: `Turns`, the default, or `Live`; the Lumiose era `Live`), and **an options row** (BATTLES: `As the era` or `Turn-based`) lets a player fight the era turn-based, as plan 30's MOVEMENT row lets a player walk the grid, because a battle on the clock asks quick hands and plan 12's accessibility rows have none for it; a row of `GameSettings` at the end of the settings, before Help. With `Turn-based` the era's battles are today's, card and all. The alternative is no row.
11. **What stays turn-based, always.** *Recommended:* every other region; the Battle Frontier and every facility of plans 06, 14 and 37 (a Frontier battle in the era is turn-based too); link battles, VERSUS and the online server (plans 07, 28); the Vs. Recorder's turn-based file; the golden battles and both damage oracles; Platinum's rules (a real-time battle exists only under the modern rules); a double, triple or rotation battle and any format the driver lacks. The alternative is a real-time Frontier facility of the era's own, a later plan's question.
12. **The era's content already built.** *Recommended:* the **Royale's card** "a win within three turns" becomes "a win within twenty seconds" in a real-time battle (`RoyaleCard`'s rule asked of the battle's kind); the **Rogue Megas** are fought in real time from the first blow, and the balm phase (`NobleFight`, Z22's stand-in) is kept for the turn-based row of decision 10 only; the **promotions** and the **Wild Zones** go through the driver by the region's file with nothing of their own changed; **Z24** is written as planned on today's battles and needs nothing from this plan, since its scripts start battles through `wildbattle` and `battle`, which the region's file sends to the driver once LB5 is built.

## Design

### The driver (LB1)

`Battle/Live/LiveBattle.cs` (GPU-free, no clock but its own ticks, no `Dice`): made from a `BattleSetup` like a turn-based battle (two sides, the rules, the generator, the conditions) and a `LiveArena` (a disc of the place's ground, its radius, any blocks the stage stands on it). It steps by `Step(LiveInput)`: one tick of a thirtieth of a second, the player's stick and presses for it (move the trainer, lock a target, move 1 to 4, dodge, switch, bag, Mega), so **a seed and the ticks' inputs are the whole battle**, as a seed and the answers are a turn-based one.

- **Bodies** are circles on the arena's plane in centimetres (a whole number, so a tick is exact everywhere): the trainer, each Pokémon out, its radius from the species' size. The player's Pokémon follows its trainer and closes to the reach of the move it was told to use; the trainer walks by the stick. Nothing of `FreeMovement` is reused (it walks tiles); the arena has no tiles.
- **A move** is told, then winds up (its shape laid on the ground, which is what a dodge reads), then travels (a projectile's flight, a beam's sweep, nothing for a strike), then lands: everyone in its shape at that tick is hit, the core resolves the move against each (the resolution entry point, decision 2), its log lines are written as the turn-based ones are, and its cooldown begins.
- **The table of times** (decision 3, `Battle/Live/LiveTimes.cs`): every rule that goes by turns is a value of `Timed` with the seconds of one of its counts. A rule's time starts as its thing appears (`BattleCore.RunningNow`) and is the thing's own; when it is up, that step of the core's end of a turn runs and no other (each asks `Due`, always true in turns). What the rules note with the turn it happened on is noted with the tick, and "this turn", "the turn before" and "five turns" are read through the rule's seconds (`FieldState.JustNow`, `JustBefore`, `TurnsSince`, `Ahead`).
- **The log is the turn-based log's events**, plus a few of the clock's own at the end of `BattleLog.cs`: `Moved` (who stands where, every few ticks, for the face), `WindingUp` (a move's shape, its place, its time), `Landed`, `Dodged`, `Cooldown`. The face plays it as it plays a turn's log, so every cue, moment, condition's look and sound of plans 09 and 25 plays by itself.
- **Chance** is the battle's generator alone (`BattleRandom`, kinds of `RollKind`): the damage roll, critical hits, a condition's fits, the mind's choices. No roll is made for accuracy (decision 5).
- **The record** is the seed and the ticks' inputs: `LiveRecord`, a file of its own beside the Vs. Recorder's (`BattleRecordFile` gains a `Live` section of a new format version; a turn-based file reads as it did).

### The resolution entry point (LB1)

The one change to the core: the part of `ExecuteMove` from "X used Y!" to what follows its hits is taken out into `BattleCore.Resolve(user, move, targets, MoveUse)`, which `ExecuteMove` then calls, so the turn-based course is the same to the event. **The golden battles, both oracles and the scripts' corpus must not move** (`battles-platinum.txt`, `battles-modern.txt`, `OracleTests`, `OracleGen4Tests`): that is how the change is held. The driver calls `Resolve` with the targets its shape found, never the core's own `ResolveTargets`.

### The mind (LB3)

`Battle/Live/LiveMind.cs`: a wild Pokémon closes, keeps to its best move's reach, uses what is off cooldown by a score (the trainer AI's damage estimate, `AiThinking`'s 40ths chart, reused), and dodges a wound-up move whose shape it stands in now and then (more often with a higher level, a trainer's class, an alpha); a trainer's Pokémon switches when the chart tells it to, as the turn-based AI's switching routine does. Every choice is a roll of `RollKind.AiChoice` on the battle's generator. A shy wild Pokémon flees when hurt (a battle the player ends by its flight, as Z18's field Pokémon flee).

### The face (LB4)

- **The arena** is `BattleStage` widened (decision 1 (a)): the place's ground and scenery from `BattleArenas`, the two platforms gone, a ring of its own at the edge.
- **The camera** follows behind the player's trainer at the battle's scale (a `ShotKind` of the director's, the stick turning it as the field's does, the target lock framing both), so **every move's effect is looked at from that camera** before LB4 is done: `MoveFx` is placed for the director's shots and an effect that reads only from the overview is fixed there, as plan 25 · Y4 did for the shots it added.
- **The HUD** (style guide first, a section "A battle in real time"): the four moves round a button each with their cooldown as a ring, the target's HP over its head, the player's Pokémon's HP and the Mega gauge in a corner, the wind-up's shape on the ground in the move's type colour, the screen's edge reddening for the trainer's hits. No text box during the fight: the log's lines go to a short feed in a corner, three lines at most, each fading.
- **Input**: new `GameAction`s at the enum's end (`LiveTarget`, `LiveMove1` to `LiveMove4`, `LiveDodge`), bound in every preset; the face buttons are moves only while the target is held, so `InputBindings.MayShare` lets them share with Confirm and Cancel (plan 12 · Q4's rules; `PadInputTests` holds both).
- **Sounds**: a move's own `use_<key>` at its wind-up and its landing sound at the hit (plan 25's), a dodge's whoosh and the cooldown's tick are new rows of `docs/sound-effects.md`.

### Into the era (LB5)

`RegionFile.Battle` (decision 10) read by `GameEngine.StartWildBattle`, `StartTrainerBattle` and the script's `wildbattle` and `battle`, which start a `LiveBattle` in place of a `BattleEngine` where the region and the options say `Live` and the format is a single; the options' BATTLES row; the Royale's card read by the battle's kind (decision 12); the Rogue Megas fought live (the balm phase kept for the turn-based row); the Mega gauge and the moves spent from it (decision 9); `Move.Mastered` set in the era by level as Hisui sets it.

## Sessions

### LB0 · The prototype (the gate)
- In the harness only, nothing of it in the game, as FM0 and OW0 were: a real-time battle on a widened stage with the era's Chikorita against a wild Pikachu, both driven by a first mind; three looks of a wind-up's shape on the ground (a flat band in the type's colour, a ring of marks, a glow that fills), the follow camera at two heights, the HUD's cooldown rings, the trainer hit; shots of each (`lb00` to `lb09`) and a headless run of a minute printing every tick's positions and the log.
- **Done when** the user has looked at the shots and answered decisions 1 to 5 (and the look of the wind-up) from them. **Nothing after LB0 starts before the user's answer.**

### LB0 as built (2026-12-24)

The harness's `liveproto` mode (`tools/ShotHarness/Modes/LiveProto.cs`, `LiveProtoSim.cs`, `LiveProtoScene.cs`; nothing in the engine). `liveproto minute` is the run alone, with no window and no game made; `liveproto film` also writes the first half minute as two films, one to a camera height, the wind-up's look changing every ten seconds.

- **The fight** (`LiveProtoSim`, GPU-free, whole centimetres, thirty ticks a second, one `BattleRandom`): Chikorita and a wild Pikachu at level 38 with four moves each, the trainer walked by a mind of its own, on a disc fourteen metres **across**. A seed is the whole minute (played twice, the same to the character). When one faints the next bout begins two and a half seconds later, so a minute is several short battles.
- **A move's row** is worked out from its data by a first rule (contact a strike; one foe or both a line; a status move or one that never misses a circle; every other Pokémon a ring round the user), with one row by hand (Thunder). Cooldown: a second and a half and a thirtieth more a point of power; six seconds for a status move.
- **Left out**: every effect of a move but its damage and Poison Powder's poison, abilities, items, switching, the bag, the Mega gauge. The damage is `DamageCalculator.Calculate` called straight, so **decision 2 is not tried by this**: taking `Resolve` out of the core is LB1's.
- **The picture**: a square of the era's city all round the disc (the City stage has scenery on one side only, and a camera that turns sees all four), everybody at their own height, the moves' own effects started so that their impact is the landing. An effect never knows ahead whether it will hit: a burst or a puff is chosen at the landing tick, as the game would have to.

The minute that was shot is seed 71's: 50 moves told, 37 landed, 5 dodged, 4 walked out of, the trainer hit 5 times and stunned once, five bouts of 7.5 to 11 s. What two hundred seeds say (`LIVEPROTO_SCAN=1`, 1,033 bouts):

1. **A beat of 1.5 s is near a turn**: 0.77 moves of each Pokémon to a beat, where a turn has one. At these cooldowns a turn is about 1.9 s.
2. **A battle is short**: 8.5 s on average (3.4 to 15.5), five or six beats. That is a turn-based battle's number of turns, over in under ten seconds; longer cooldowns or a share taken off the damage is what lengthens it, a number for LB2.
3. **What bites on the beat bites fast in seconds**: poison takes an eighth each beat, so all of a Pokémon in twelve seconds.
4. **A shape has to be read off the move's own look too**: the rule makes Thunderbolt a line, and its effect (plan 25) is a bolt falling out of the sky. LB2's hand rows are found by looking at each move beside its shape.
5. **The wind-up's length and the shape do what accuracy did**: with no accuracy roll, Quick Attack (0.2 s) landed 98 times in a hundred, Discharge's wide ring 84, Tackle 83, Thunderbolt 79, Thunder and Poison Powder (over 1.3 s) 70, Razor Leaf 66 and Magical Leaf 63 (both at the quicker Pikachu). Magical Leaf, which never misses in a turn, is the one missed most: LB2 gives such moves a shape that follows.
6. **From the low camera the trainer covers their own Pokémon** when they stand in a line, and a circle on the ground is a thin ellipse; from the high one both read, at the price of the sky and the city.
7. **A Pikachu at its own 0.4 m is small** from either camera at six metres.

### LB1 · The driver and the resolution entry point
- `Battle/Live/` (`LiveBattle`, `LiveArena`, `LiveInput`, `LiveRecord`), the table of times, `BattleCore.Resolve` taken out of `ExecuteMove`, the clock's events at the end of `BattleLog.cs`.
- Tests (`LiveBattleTests`): the same seed and ticks give the same log; the golden battles and both oracles unchanged; a move lands on who stands in its shape and on nobody who stepped out; each rule by its own seconds (a burn's bite, a poison's, Reflect's fifteen); a switch in the middle of a wind-up; a record played back to the same log.
- **Done when** a headless battle of a minute plays twice to the same log and the turn-based corpus has not moved.

### LB1 as built (2026-12-24)

- **`BattleCore.Resolve`** (`BattleCore.Moves.cs`): the tail of `ExecuteMove` taken out word for word, with the move as chosen handed beside the use. What can stop a move, its PP, its targets and what it becomes (a Z-Move, a Max Move, a style) stay in `ExecuteMove`; what its user remembers of it is `RememberTheMove`, which both ways call. The golden battles, both oracles and the battle tests didn't move.
- **`BattleCore.Live.cs`** is all the driver asks of the rules: `OpenLive`, `LiveUse` (a move lands), `LiveAct` (the bag, a run), `LiveSwitch`, `LiveSendIn`, `RunningNow` and `RunDue` (what goes by its own time), `LiveRefusalOf`. A core opened this way takes no `Start`, asks nothing and has no `BattleRecord`.
- **`Battle/Live/`**: `LiveBattle` (the driver, `Step(LiveInput)` a tick), `LiveArena` (a disc and the blocks on it), `LiveMove` (a move's shape and times by LB0's rule), `LiveTimes` (the table), `LiveInput`, `ILiveMind` (whoever thinks for the other side; LB3 writes it, the tests have small ones), `LiveRecord`. It is made from a `CoreSetup`, not a `BattleSetup`: turning one into the other with the copies the screen needs is the face's (LB4).
- **The log** gained `Moved`, `WindingUp`, `WindUpBroken`, `Landed`, `Dodged`, `Cooldown` and `TrainerStruck` at the end of `BattleLog.cs`, all standing by themselves.
- **Left to their sessions**: the record's file (LB6; `LiveRecord` lives in memory, and `BattleRecordFile` is as it was), the Mega press and its gauge (LB5: `LiveInput` has none yet), conditions beyond the least (LB2). The rulings' "Battles in real time" lists what is refused meanwhile.
- **For LB2 to look at first**: the times are set against the prototype's short bouts and by no whole battle yet; poison, screens and weather want judging once two minds fight (LB3), and what lengthens a battle (LB0's second finding) moves them all.

### LB2 · The moves' live table, conditions and abilities on the clock
- `Data/live-moves.json` (strict, with its schema) for every move the era's species learn, the rule that writes a first row and the hand rows; conditions on the clock (decision 8); abilities and items by the table's seconds with the rulings' list of exceptions; `ContentCheck` holding the table (a move of the era's learnsets with no row is a finding).
- Tests: every move of the era's learnsets has a row; each shape's reach and each condition's rule; a sample of abilities (Speed Boost by its seconds, Intimidate on entry, Levitate against a Ground circle).

### LB2 as built (2026-12-26)

- **The table**: `Data/live-moves.json`, 717 rows (`LiveMoves`): the rule's, and 253 by hand, each with its `why`. `LiveMovesTests` rewrites the rule's under `GOLDEN=accept` and leaves the hand's; `ContentCheck` names a move of the era with no row. A row has three things decision 4 didn't: `gathers` (a turn spent getting ready, before the shape is laid), `follows` and `carries`.
- **LB0's findings met**: 4, the hand rows for what falls or rises were found by reading where each move's effect is drawn before it lands (its quads between user and target, over the target, or round the user) beside the rule's shape; 5, what never misses goes after its target; the wind-up is still what accuracy was.
- **Conditions** are decision 8's: drowsy, fits (paralysis and love, `Timed.Fit` and `Timed.Love`), a freeze that thawing moves go through, confusion that sends a move astray. Sleep's seconds went from 1.5 to 3 a count, since it no longer stops anything.
- **What stood for a roll or the order**: `HitRateOf` (taken out of `Hits`) is the shape's width, `CannotMiss` makes it follow, `LiveHaste` is the wind-up; Pressure, Spite and a Grudge are cooldowns. What stops a move already chosen is `KeptBack` (taken out of `CanMove`) and breaks the wind-up. The golden battles and both oracles didn't move.
- **Every move of the era works**: those that call another settle it as they are told, Bide and Sky Drop have clock forms, the knockouts cost time in place of a roll. Only moves with no row are refused.
- **The numbers to judge** are all in `LiveTimes.cs` (`LiveTimes`, `LiveNumbers`); `LiveNumbers.CooldownShare` alone lengthens or shortens every battle. The rulings list them.
- **How long a battle is with this table**, by the tests' stand-in minds (a ready move drawn at random, two of the city's Pokémon with what they know by level, two hundred battles a level): on average 9.1 s at level 15, 8.6 at 30, 8.5 at 50 and 6.6 at 80, one in ten over in 2 to 3 s and one in ten past 13.5 to 17.6, with some eleven landings a battle, half to three quarters of them on the foe. That is LB0's finding still (8.5 s); whether it is too short is for the user on LB3's battles, and `CooldownShare` is the first thing to move.
- **Owed**: to LB3, whole battles by two minds to judge them by (nothing here was tuned on one), and a mind that reads `Gathers`, `Follows` and a knockout's four seconds; to LB4, each move looked at from its camera beside its shape, the body of whoever a move `carries` drawn going, a shape that follows drawn following (`WindingUp.Follows`, `Laid`).

**Confirmed by the user on 2026-12-26**: the one-hit knockouts always land at an equal or higher level, for their four seconds of wind-up and thirty away; confusion never hurts its own Pokémon; sleep slows rather than stops, a hit wakes, and a turn of it is three seconds; Sky Drop carries nobody.

### LB3 · The mind
- `LiveMind` for wild Pokémon, alphas and trainers (decision 2's AI reuse); its dodges and switches; a wild Pokémon's flight.
- Tests: two minds fight a hundred seeded battles headless and every battle ends; an alpha dodges more than a level-5 Pokémon; a trainer switches out of a bad matchup.

### LB3 as built (2026-12-26)

- **`Battle/Live/LiveMind.cs`**: `LiveMind` (the other side's `ILiveMind`), `LiveTemper` (how well a Pokémon is led: wild, alpha or Rogue Mega, a trainer's, a Leader's and their like) and `LivePilot`, the same mind for the player's side, given out as `LiveInput` with dice of its own, so its battles' records replay. The rulings, "The minds (LB3)", have its rules; its numbers are at the end of `LiveNumbers`.
- **What it asks of the turn-based AI**: `AiThinking`'s routines, damage and chart for each move, and `TrainerAi.SwitchOnTheClock` (its switching routine, asked on a new foe and after each hit; after twenty seconds of getting nowhere another is sent anyway). In `AiThinking` a turn is read through the table of times on the clock and PP isn't asked for; turns are as they were (golden battles and both oracles unmoved).
- **It reads `Gathers`, `Follows` and a knockout's four seconds** in what a move is worth, and in how it gets out of one.
- **A wild Pokémon's flight** is an order (`LiveOrder.Flee`) the driver carries out only at the arena's edge, so it can still be held, felled or caught. Who is shy is `open-wild.json`'s.
- **How long battles are**: about 6 to 8 s for one against one, 22 to 29 for three against three; half of those at level 50 and over are done in about four seconds, before cooldowns matter. The rulings' "How long a battle is" has the table and what was tried: longer cooldowns don't touch the short ones, a share of damage does. Nothing was retuned.
- **For the user**: whether battles are too short (the number to move is a damage share of about 60 in a hundred, to be added); and what ends a battle neither side can win, now that no PP runs out (one in 2,400: the last of each side with nothing that touches the other).
- **Left out**: a trainer's bag on the clock (no trainer of the era has anything in it) and the Mega press (LB5's). To LB6: `LivePilot` is there for the bot.

### LB4 · The face (2 sessions)
- The arena, the follow camera, the HUD (style guide's section first), the input actions, the feed of lines, the sounds; every move of the era's learnsets looked at from the follow camera (the harness's new `live` mode, not part of `all`, boards of moves as `moves` makes them, `lv*`).
- **Done when** a battle is played to its end in the harness's window by the autopilot and its shots read at the follow camera.

### LB4 as built, the first session (2026-12-26)

- **The split**: this session built the face whole, and the second looks at every move from its camera. The plan's bullet had both.
- **The face is `BattleEngine` itself** (`BattleEngine.Live.cs`), as a link battle's and a recording's are, made by `BattleSetup.Live` (`LiveTerms`). So the copies of the Pokémon, the cases that show an event, the Pokédex, EXP, levels and everything `EndBattle` reads are a battle of turns' own, and LB5 has only to hand the terms over. Nothing in the game does (a test holds it).
- **The clock**: the frame's time plays ticks, at most six a frame; a press is kept until the next tick and is that tick's alone. The clock waits 2.2 s as the battle opens and while a ball is thrown; the last picture stays 2.6 s. `LiveHands` plays the player's hands in place of the keys.
- **`Battle/Live/LiveView.cs` and `LiveCamera.cs`** (GPU-free) are what is seen: places between two ticks, shapes, rings, the feed, the camera. They read the driver and change nothing: the same hands at three frame rates give one log.
- **A move's effect begins before its landing** and learns what it came to as it lands; what lands on nobody is a puff. Damage is shown in the tick it is dealt.
- **The arena** is all round for every kind of ground (`LiveArenas.cs`), not the city's alone, since a trainer or a wild Pokémon of the era can be met on several.
- **Added to the design**: a red line round the foe's shapes; a body struck is lit and never flickers away; heights drawn in past two metres; the camera goes back for a tall foe.
- **Moves are told with or without the foe held**, as the driver has it, where the plan had the face buttons moves only while it is held.
- **Input**: `LiveTarget` (F, left trigger), `LiveMove1` to `4` (1 to 4, the face buttons), `LiveDodge` (Space, right trigger); the shoulders turn the camera. They are in `InputManager.NotReadYet` and the three sounds in `SoundBank.NotHeardYet`, which keeps them off the Controls page, the help and the jukebox: **LB5 empties both**. The stick is turned by the camera in `Program.Main` (`OpenStickYaw`), as in an open map.
- **The harness's `live` mode**: a wild battle and a trainer's of three played to their ends by `LivePilot`, every arena, what lies on the field, and `live moves`, the boards.

**Owed to the second session**: the boards of all 717 moves looked at beside their shapes (`live moves`, 72 boards), with whatever has to move (a first twenty were looked at: Fly's user is still high in the air as its blow lands, Dig's user isn't seen at the landing, Swift leaves no mark where it lands, and Aura Sphere gathers beside its user and not before it); the menus the driver already takes and no key reaches (calling a Pokémon back, the bag with the clock stopped, running), and the catch drawn on the arena (a ball thrown stops the clock and isn't drawn); a photo in a battle in real time (refused meanwhile). Until then a fallen Pokémon of the player's is followed by the next of the team after five seconds.

### LB4 as built, the second session (2026-12-27)

- **Every move looked at**: `live moves` makes sixty boards of twelve moves at three moments each, and names those whose user is out of sight or whose effect isn't in their shape. All 717 were looked at once, before the mends (three readers on the boards, the worst of what they named checked again after); the hits on Psychic moves were first shot at an immune foe and then at another. What was wrong was wrong in kinds, and is mended by kind in the live renderer; no recipe of plan 25's was touched.
  - *Effects were laid along the arena's own ways*, which mean nothing once the fight has turned. Each is played as on a battle of turns' stage and turned to the line between the two (`PlayAlong`); marks about one body are turned to the camera (`CarryMarks`).
  - *What is held before its user* stood beside it (Aura Sphere, Energy Ball, Mirror Coat, Barrier and thirty more): `HeldBefore`.
  - *Whoever goes up, under or out of sight* (Fly, Bounce, Dig, Dive, Phantom Force, Sky Drop) came back only as its move landed. It crosses unseen and is seen coming back over the last 0.35 s, beside whoever stands on its mark.
  - *A pale burst on a body lit white* (Swift, Psycho Cut) was no mark: every blow adds a ring on the ground and six sparks in its type's dark tone.
- **What stops the clock**: Menu opens the commands (FIGHT ON, BAG, POKéMON, RUN), T or the left stick pressed the team, B or the right stick pressed the bag: `LiveTeam` and `LiveBag`, in `NotReadYet` with the other six. The panels are a battle of turns' own; only `Commit` and `Refuse` go another way. With nobody out a pill counts the five seconds.
- **The catch**: the ball from the trainer's hand to its rest, the camera going up to it, the clock standing. What follows a throw in the log waits for the ball (`toTell`): it had been told at once.
- **A photo** begins from the live camera.
- **The user's two rulings of 2026-12-26**: damage at six tenths, and Struggle for two that can't hurt each other ("Damage at six tenths" and "Two that can't hurt each other" in the rulings).
- **No test was run**, on the user's word. To run: `LiveBattleTests`, `LiveFaceTests`, `LiveMovesTests`, `PadInputTests`, `ControlsPageTests`, `TextTests`, `ScriptTranslationTests`, `RecordingTests`, `BattlePhotoModeTests` and its like, the golden battles and both oracles (none should move), and `LIVE_LENGTHS` to write the rulings' table of lengths again.
- **Owed** (named by the readers, shot again on the last build, 2026-12-27, and left; every attack among them lands and is marked, so these are blemishes of single recipes seen from behind):
  - *Bows of light that bulge to the right of the lane or the target*, since the recipe turns them for a foe on the right: Heat Wave, Bug Buzz, Secret Sword, Thousand Waves, Wave Crash, Poison Tail, Dual Chop, Razor Shell.
  - *Things that come in from the side and not from the user*: Megahorn, Brave Bird, Foul Play, Smelling Salts, Sucker Punch, Punishment, Lick, Last Respects, Hyperspace Hole, Gigaton Hammer, Switcheroo, Meteor Assault's leek; Stone Axe's head, lifted out of the ground, is parted from its shaft.
  - *Moves on their user's side drawn about the foe or the wrong place*: Life Dew, Mud Sport and Water Sport's drops, Fairy Lock, Nature Power; Rototiller's furrows run from behind its user, Aurora Veil lies aslant, Sticky Web and Stealth Rock are laid at the user's feet, Hail falls on the user.
  - *The user hidden for a moment*: Rock Climb, Bulldoze, Shift Gear, King's Shield, Eruption, Water Spout; the target by Hyper Fang, Super Fang and Eerie Spell.
  - *Faint on pale ground*: Light Screen, Iron Defense, Refresh, Mist, Splash, Perish Song.
  - *Nothing seen on its way*: moves of ours that have only their type's template, in turns as here: Venom Lance, Boulder Crush, Rivet Shot, Mind Blade, Skyfall Stone.
  - Belch was shot as the Struggle it becomes with no berry eaten; its own look was not seen.

### LB5 · Into the era
- First, `InputManager.NotReadYet` and `SoundBank.NotHeardYet` are emptied: the eight actions come onto the Controls page, the help and into the key fuzzer, the three sounds into the jukebox.
- Decisions 9, 10 and 12: the region's file, the options row, the Wild Zones, the Royale's card, the rogues live, the promotions, the Mega gauge and the moves spent from it, mastery set by level.
- Tests (headless): a Wild Zone's Pokémon touched starts a live battle, a caught one is in the box; a Royale night scored with the live card; the rogue Absol fought live gives its stone; with the row on `Turn-based` every one of them is today's battle.
- **Done when** the harness plays the era from Hotel Z through zone 1 and its rogue in real time.

### LB5 as built (2026-12-27)

- **One gate**: `GameEngine.MakeTheBattle`, which every battle of the field and of a script goes through, hands over the `LiveTerms` where `BattlesHere` is `Live` and `BattleSetup.KeptInTurns` has nothing against it; the core refuses by the same reasons (`BattleCore.KeptOffTheClock`). The rulings, "Where one is fought", have the list.
- **`RegionFile.Battle`** (`"Live"` in `lumiose.json`), the options' BATTLES row (last before HELP, on the BATTLE tab), `REAL_TIME` for scripts, `TurnsTaken` for whoever counts turns outside a battle.
- **The Absol's field fight** is left out in real time and kept for the row; the **Royale's card** is twenty seconds, on the panel too.
- **The gauge** (`Battle/Live/LiveGauge.cs`) with the Mega Evolution that drains it and moves at full force; **mastery** by level as such a battle is made; the rulings' "The Mega gauge" has its numbers. A Mega Evolution stops the clock while it plays, a rogue's before the fight begins.
- **Disobedience and locked hearts**, which the rulings had left to this session.
- **The keys**: both waiting lists are empty, so the nine actions are on the Controls page and the help, and the three sounds in the jukebox. The gauge is a ninth action, `LiveGauge` (G). The pad had no button free for it: it took the right stick's press from the bag, which on a pad is now on MENU's panel alone.
- **The tools**: the harness sets the row to turns for every mode and `liveera` puts it back; the playthrough bot plays such a battle by `LivePilot`. The key fuzzer's stream has the new actions in it, so its seeds play other games than before.
- **No test was run**, on the user's word, and nothing was timed. To run: `LiveEraTests`, `LiveBattleTests`, `LiveFaceTests`, `LiveMovesTests`, `RoyaleTests`, `ZaWildZoneTests`, `RogueMegaTests`, `MegaEvolutionTests`, `BadgeStepTests`, `PlaythroughBotTests`, `FieldFuzzTests`, `RecordingTests`, the options' row tests (`PadInputTests`, `JukeboxTests`, `AspectLayoutTests`, `CoopTests`, `PackScreenTests`, `StreamKitTests`), `ControlsPageTests`, `TextTests`, `ScriptTests`, `StoryTests`, `ScriptTranslationTests`, `SceneSkipTests`, and what must not move: the golden battles, both oracles, the golden scripts. `LIVE_LENGTHS` still owes the rulings' table of lengths at six tenths of the damage.

### LB6 · The record, the tools and the budgets
- The Vs. Recorder's live section and its replay; the playthrough bot and the key fuzzer through live battles (`Autoplayer` answers the driver as it answers `Suggest()`), `RecordingTests` with a live battle; `profile`'s scene of a live battle (the floor judged on a quiet machine); `BudgetTests`' line for a tick.

### LB7 · In the street (optional)
- Decision 1 (b): the fight in the field itself with no transition, the city's street the arena, the models drawn live on the grid map. Only if the user asks for it once LB5 has been played.

## Risks

- **The resolution entry point is the core's heart.** Taking `Resolve` out of `ExecuteMove` touches the path every turn-based battle runs; the golden battles and the oracles are the guard, and LB1 is not done while one block moves.
- **A turn is load-bearing in hundreds of rules.** Each has a time of its own in the table (LB1), which makes the numbers many and the tuning LB2's and LB3's, once whole battles can be fought by two minds; a rule the clock has no way of reading is refused in a live battle rather than half kept.
- **The effects were placed for other cameras.** Plan 25's 467 moves (and the later moves' boards) were judged from the director's shots; the follow camera may need many to be moved, which LB4's board of the era's learnsets finds.
- **Quick hands.** A battle on the clock shuts out players a turn-based battle doesn't: decision 10's row is the answer, and the bag stops the clock (decision 6).
- **The harness and the bot.** Every tool that reads a battle by its menus (`ToMainMenu`, `Confirm`, the bot's `Suggest()`) needs a way through a battle with no menu; LB6 gives it, and until then the harness's Lumiose modes fight the era turn-based (the row set by the harness).
- **Size.** About nine sessions with the gate; the largest single feature of the sweep, as the study said.

## Needs and gives

- **Needs** plan 23 · Z21 to Z23 (the era, its zones and the Royale: built), plan 30's free movement and the grown kit in the era (built), plan 32's decision 17 (the stick by the camera, the user's answer B1, built 2026-12-15), plan 06 · R20 (Mega Evolution) and R19 (the modern rules), plan 25 (the moves' looks and sounds), plan 12 · Q4 (the actions and the pad), plan 16 · T19 (recorded play).
- **Gives** plan 23 · Z24 its battles in real time once LB5 is built (Z24 does not wait for it); the rulings a section "Battles in real time" with every number of ours; the style guide a section "A battle in real time".

## Status

- [x] LB0 The prototype (the gate): built and answered 2026-12-24 ("LB0 as built"; "Decisions for the user")
- [x] LB1 The driver and the resolution entry point (2026-12-24, "LB1 as built")
- [x] LB2 The moves' live table, conditions and abilities on the clock (2026-12-26, "LB2 as built"; owed: the shapes on LB4's camera)
- [x] LB3 The mind (2026-12-26, "LB3 as built"; for the user: how long a battle is, and a battle neither side can win)
- [x] LB4 The face (2 sessions: 2026-12-26 and 2026-12-27, "LB4 as built", the first and the second session; its tests are written and not yet run)
- [x] LB5 Into the era (2026-12-27, "LB5 as built"; its tests are written and not yet run)
- [ ] LB6 The record, the tools and the budgets
- [ ] LB7 In the street (optional)

**Confirmed by the user, 2026-12-27:** LB4's second session's choices as built (what the 60% covers, when Struggle comes, every menu stopping the clock, the five seconds after a faint, RUN on the menu alone and no PP items).
