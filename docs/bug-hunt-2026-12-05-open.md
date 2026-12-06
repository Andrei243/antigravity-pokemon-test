# Still open after the bug hunt of 2026-12-05

What the hunt ([bug-hunt-2026-12-05.md](bug-hunt-2026-12-05.md)) and the work that followed it left unsolved, gathered
in one place on 2026-12-06. Everything not listed here that the report marks as a finding carries a line beginning
**Mended** or **Not a bug** under it. The first four parts are in the words of the agent that made the second pass over
the report's leads (twelve mended, each with a failing test first; a second agent then tried to refute every fix, and
the one serious fault it found was put right); the rest is from the day's graphics and model work (the report's
section 9).

## 1. Wants your ruling or your acceptance

Each of these was read and is true; what the game should do is yours to say.

- 2.11: giveegg and the Bug-Catching Contest's end put a Pokemon on the team without asking a one-type run. Read and true; whether an Egg of another type is boxed at once (where it can never hatch) or rides until it hatches, and whether the contest's catch goes as a battle's catch does, is the user's to decide.
- 2.11: an open map's trigger and door crossed in one tick. Read and true (the scene runs, the door does nothing until left and re-entered); what should happen after the scene is a decision. Whether any place lays a trigger over a door was not looked up.
- 4.8, the tie between chunks at one depth: the mend (sorting chunks by place) moves pixels in other shots and can only be judged with the harness's shots on the Windows machine; no shots were run in this pass.

## 2. Real, read, and more than the pass had time for

- 1.9: BuildSave drops SaveData.Receipts. Loses six Pokemon only if a move is cut between its 2nd and 3rd write AND the receiving save is damaged in both copies. Carrying receipts through the running game risks putting the six back twice unless CONTINUE is shown never to apply a save read before Resolve or a title-side move; that needs the title's reading order followed end to end.
- 2.11: a Repeat Ball thrown at an SOS ally replays otherwise. Read and real (the record keeps 'already caught' only for the opening species; it reaches a suspended battle too). Needs the SOS allies' table read at the opening and a field of the record file.
- section 3's end: no held item asks after Heal Block before it heals (berries, Leftovers, Shell Bell). Wants Platinum's side read from the decompilation, a Ruleset flag and every healing item looked at; may move modern golden battles.
- section 3's end, remainder: a Sitrus Berry thrown at a Dynamaxed Pokemon (BattleCore.Unique.cs:567) still reckons by the raised HP; needs a Fling-at-a-giant test first.
- section 5 (all four: GivePokemon, fly/teleport/escape, defeat, a trade in HeadlessScriptHost). Only `defeat` was read (it is as the lead says; the headless host has only the one map a test hands it). The mend moves rules out of the game's host into something both hosts call and rewrites scripts.txt: a session of its own.

## 3. Not reached, or could not be read

Leads of the report that nobody has checked a second time yet.

- 8.5: the five of Unova (Dreamyard ball 3, Route 22 ball 14, Route 11 person 4, Lacunosa person 4, Virbank person 3). Black 2's source is not among the importer's caches on this machine.
- 2.11: a Reshaped event reading the rules' Pokemon a turn ahead (BattleEngine.cs:1112-1124).
- 2.11: the online protocol's `v` that is no whole number, a null list, and the client's missing limit on a message's size.
- 2.11: the six field-movement leads (waterfall onto someone, a wanderer into a freely moving player, a scripted walk over ice, a boulder onto a follower's tile, people sent home onto a taken tile, a boulder put back under the player past an area's border).
- 4.6: seven leads (a second voice cut inside 30 ms; a failed model build remembered for the session; field sprites never let go; the log after a failed roll and its flush under the lock; the photo tour's Pokemon blinking out; a song's repeat count with no top; the compressor keeping a NaN). The cry in a pinch was already mended with the performance work.

## 4. Small points the review of the fixes raised

None of these makes a fix wrong; each is a gap or a rough edge the reviewer named and nobody closed.

- **2.11 lead (the online check's half): Tale forms still pass the form check** (PokemonPlatinumEngine/Online/PokemonCheck.cs:54): The check refuses FormKind.Battle, Mega, Primal, Gigantamax and MegaDynamax, but not FormKind.Tale, which Enums.cs and BattleCore.Tales.cs describe as taken while a tale is told and put back as the tale ends or with the battle: battle-only as well (32 forms in species.json). No regression (they passed before), only an incomplete list. *Suggested:* Add FormKind.Tale to the refused kinds, with a case in the test.
- **2.11 lead: the PACKS screen keeps an absent pack's on/off but not its place in the order** (PokemonPlatinumEngine/UI/PacksScreen.cs:75-76 and :125; PokemonPlatinumTests/PackScreenTests.cs, AChoiceMadeForAPackThatIsNotFoundNowIsKept): Choices for packs not found are appended after the rows, so an absent pack that was first in the order comes back last once anything is changed on the screen while it is away; load order decides which pack's file wins. The test pins this ('beta, alpha, gamma' from a chosen order of gamma, beta, alpha). Not a regression: before the fix the pack was forgotten and also came back last, and turned on. *Suggested:* Optional: write the absent choices back at the positions they had in the options' list rather than at the end.
- **2.11 lead: an Egg still counts as a knower in two places the fix didn't reach** (PokemonPlatinumEngine/Core/GameEngine.Scripts.cs:739; PokemonPlatinumEngine/Models/PcBoxes.cs:272-275; PokemonPlatinumEngine/UI/BagScreen.cs:722-727): GameEngine.KeepFieldMovesInForce picks the surf carrier's look after a save is loaded on water with FirstOrDefault(p => p.Moves.Any(Surf)), Egg included (cosmetic), and PcBoxes.WhetherToRelease counts an Egg among the 'others' that know Surf, Rock Climb or Waterfall, so the last real knower can be released while an Egg knows the move. Both need an Egg that knows such a move, which under the modern rules is close to never. Also, the bag's refusal of an Egg plays no error sound and says 'An Egg can't be chosen.' (the report admits the wording is a stand-in). *Suggested:* Add !p.IsEgg to both searches (the PC's after checking the original's box application), and an error sound to the bag's refusal.
- **1.9 lead: the data archive's count test and the write path** (PokemonPlatinumEngine/Data/DataArchive.cs:191-196 and :215-240; PokemonPlatinumTests/DataArchiveTests.cs): AnArchiveWhoseCountIsNonsenseIsMadeAgain damages the count after the checksum, so it passes because the checksum fails; the new 'count < 0 || count > all.Length' guard is only reached when the checksum matches and is never exercised. Separately, Write now lays the whole body (index and every packed file) into a MemoryStream before writing so the header can carry the checksum, where it used to stream to the file: a transient extra copy of the archive in memory on the background write after a first start or a data change. Neither is a fault; the start-up cost of the checksum is one pass over the file and was not measured, as the report says. *Suggested:* None needed; the guard could be dropped or the comment could say the checksum is what the test holds.
- **1.9 lead: the engine's own half of the trade fix has no test, and its memory is the process's** (PokemonPlatinumEngine/Core/GameEngine.GlobalLink.cs:59-90; PokemonPlatinumEngine/Core/GameEngine.cs:1207-1208): Only OnlineClient.Apply's rule is tested, with a fake keeper; GameEngine's SaveKeeper.EnsureSaved, tradeNotSaved and its clearing in WriteSave are unexercised (the report says so). The flag is not saved and not cleared on loading a game, which is harmless today since a running game has no way back to the title and a fresh process starts from a save that holds the given Pokemon. WriteSave also refuses for a run that has ended, in which case the receipt is never acknowledged, which matches the ruling ('stays open on the server'). *Suggested:* Optional: a headless test that makes the slot unwritable, applies a receipt twice and then lets the write through.
- **2.11 lead: Toxic Debris in a Battle Royal now lays spikes on the side its holder shares** (PokemonPlatinumEngine/Battle/Effects/LaterAbilityEffects.cs:335-341): Before, a rival of the same side hitting the holder scattered nothing. Now AreFoes is true for any other place, so the spikes go round attacker.Side, which in a Royal's two-side layout is also the holder's own side and the third rival's. It follows Showdown's free-for-all rule as far as shared sides allow and is recorded in rulings.md, and Stone Axe already behaves this way; noted because it is a change of behaviour with no test of its own. *Suggested:* None needed unless the user would rather a rival's hit scatter nothing, as before.

## 5. Not verified

- *Settled 2026-12-06: the whole suite passed on commit 986e18be8, the second pass included (29,018 tests, none failed).*
- **The whole test suite has not been run since the tree of the report's section 3.** That run was 28,973 of 28,974
  (the one failure a network test that timed out beside other work and passes by itself). The open world's
  graphics, the ten reworked models and the second pass over the leads were each held only by the tests of the
  classes they touch (218 tests round the second pass's fixes passed just before it was committed). The last
  filters the second pass ran, in its own words: On the final tree (dotnet test PokemonPlatinumTests --no-build, filters by FullyQualifiedName~): (1) Battle|Golden|SlotMigrationTests|DataArchiveTests|OnlineTradeTests|OnlineProtocolTests|GlobalLinkTests|HomeTests|NoRoomTests|SmallRulesTests|BagAndShopTests|LaterRulesTests|CompanionHereTests|PackScreenTests|ApricornTests|PokedexTests|FieldMove|ArchitectureTests|TextTests|OracleTests|OracleGen4Tests|CoverageTests|MigrationTests|TrainerSightTests|Breeding: Passed 2798, Failed 0 (10 m 57 s). (2) After a last comment-only edit to a test and a rebuild: ScriptTests|SmallRulesTests|FieldMove|ScriptTranslationTests: Passed 253, Failed 0. Earlier per-batch runs: 132/132 (1.9's classes), 489/489 (the battle batch with ~Golden), 135/135 (the third batch with ArchitectureTests and TextTests). Every new test was first seen failing for its own reason (7, 12 and 4 failures in the three batches) before its fix. dotnet build PokemonPlatinum.sln (tools, harness and server included) succeeded once all engine changes were in; dotnet build PokemonPlatinumTests succeeded last. The whole suite was not run.
- **Only Infernape's battle clips were looked at in the game.** The other eight reworked species were judged on
  Blender's turntable and shot on the Pokédex board from the front and from behind; how each moves in a battle was
  seen by its sculptor on clip sheets at most.
- **The grown people's raised arms** (a wave, a cheer, a throw) were not looked at with the new shoulders.
- **No frame was timed after the cover border's wider band** (a constant of the ground's program, so none was owed)
  **or after the second pass's fixes** (none of them is in a frame's path but the data archive's checksum at
  start-up, whose cost was not measured).

## 6. Graphics and models

- **The path's edge in the open world is still cut in steps a metre or two long.** The softer border hides the
  half-metre steps; the long ones come from the baker laying a road's cover a vertex at a time. Smoothing them is a
  change to the baker and a bake of every open region again (some 300 MB of baked files).
- **A painted area of deep grass still shows a faint ruled edge** where its drifts leave it deep. The same cure.
- **Grass tufts end 22 m from the player.** The ground beyond wears their shade now; drawing tufts further costs
  triangles in every pass, and Mesagoza's plaza has a fifth of a millisecond to spare.
- **Carpathia's houses have no chimney in their kit**, so Vatra Nucului's roofs don't smoke.
- **Nothing lives over water, in a cave or on the grid's routes** (dragonflies over a pond, a bat under rock, a
  butterfly over Route 201's flowers).
- **Kricketot's antennae**: the reworked model's curls are small and turned forward and read as prongs from the
  front; the old script's open spirals belong on the new body.
- **The grown people**: adults and elders read younger than they should with the young's large eye; the engine's
  own numbers for a grown head (`rig.Face`'s radius, the bubbles' height) and the built-in sculpt a look falls
  back to still go by the old, smaller head.
- **Infernape's Mega form and its Mega Dynamax form** (`infernapemega.py`, `infernapemegammax.py`) are copies of
  the old sculpt and keep the old body and crown.
- **Small things the judges named in models they accepted**: Infernape's fur is a deeper orange than Chimchar's
  and Monferno's, its cheek tufts are blunter and a little orange bleeds into the white at its collar and shins;
  Monferno's flame is flat, in one orange and leans to one side; Chimchar's limbs are thicker than the design's;
  Starly has a raised dark ring round its neck; Turtwig's twig is short; Shinx's board `across` is 0.89, just
  inside the limit.
- **The rest of the first routes and the open regions' first Pokémon were not reworked**: Abra, Zubat, Geodude,
  Machop, Psyduck, Budew, Buneary, Wurmple and its line, Shellos, Cherubi, Drifloon, Pachirisu, Buizel, Onix,
  Cranidos, Ponyta, Magikarp, the other starters' evolutions (Grotle, Torterra, Prinplup, Empoleon), Staravia,
  Luxio, Bibarel, Kricketune, and the starters and first routes of Paldea, Galar and Carpathia. The way to do them
  is in `.claude/skills/blender/SKILL.md`, "What the rework of the first models taught".
- **The day's graphics code was not reviewed by a second reader** (the open world's life, the ground program's
  grass, the ground bake's patches): it is held by its tests, its shots and its timings alone.

## 7. Housekeeping

- CLAUDE.md was left alone (an agent's task can't authorise changing it); its 'What the bug hunt of 2026-12-05 settled' list could gain a line for the rules above. The merge, push and E:/F: sync of the relayed request are not this step: nothing was committed, pushed or touched outside this worktree.
- **The files the new models and people replaced are kept only in the session's scratch folder**
  (`G:/Temp/claude/s/135225408274/scratchpad/sculpt`: `backup-main-built-models`, `backup-main-characters`,
  `backup-E-main`), which a cleanup or a restart may clear. The old models can also be had again by building the
  scripts of the commit before the rework.

## Ruled out in the second pass

So that nobody traces them again:

- **8.5: the two trainers of Hoenn's Victory Road 1F under a deck (woman_5_2 and man_3_3: Katelynn and Quincy)**: Emerald's own data at the importer's pinned commit puts them there. map.json gives both elevation 3; the layout's map.bin shows the bridge running east-west on rows 17-18 with its ends at elevation 4, over a north-south passage of elevation 3 through columns 29-33, the crossing tiles carrying 15 ('keep your own'). The pair stand on those tiles at 3: on the passage's floor under the bridge, in the original too.
- **1.9 lead, the Pasture part of SlotMoves.Held**: PastureSave holds no Pokemon: the pasture shows a box of the PC, which Held already counts.
- **1.9 lead, the SlotMoves.Finish half of 'Receipts are not carried forward'**: Finish reads a save whole and writes it whole, receipts included. Only BuildSave drops them (that half is in left).
