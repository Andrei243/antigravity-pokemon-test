# Still open after the bug hunt of 2026-12-05

What the hunt ([bug-hunt-2026-12-05.md](bug-hunt-2026-12-05.md)) and the work that followed it left unsolved, gathered
in one place on 2026-12-06. Everything not listed here that the report marks as a finding carries a line beginning
**Mended** or **Not a bug** under it. The first four parts are in the words of the agent that made the second pass over
the report's leads (twelve mended, each with a failing test first; a second agent then tried to refute every fix, and
the one serious fault it found was put right); the rest is from the day's graphics and model work (the report's
section 9). A third pass on 2026-12-12 mended sixteen more (the online protocol's three, the six field-movement
leads, four of 4.6's and three of the review's points); they have Mended lines in the report and are gone from here. Its
own run also found two failures on main that later commits had brought (the report's section 6); both are mended
now. A fourth pass on 2026-12-13 mended seven more (a shape shown on its own line, the Sitrus and Enigma Berries on
a giant, the log's writes off a frame's path, the PACKS order, the fuzz test's last check and the photo tour's
blink), and read Platinum's Heal Block, which needs no mend; they too are gone from here. A fifth pass the same day
mended five more (a Repeat Ball at an SOS ally replayed, the field sprites let go, Heal Block and held items under
the modern rules, the bag's own line for an Egg and the data archive's count test); gone from here as well. A sixth
pass the same day mended two more (abilities' heals under a modern Heal Block, and the `amity` mode's two runs that
differed), gone from here too. A seventh pass the same day finished the modern Heal Block with its moves: every move
the later games flag as a heal is kept back (drains included), never as a Z-Move or a Max Move, and G-Max Finale,
Floral Healing and Pollen Puff on an ally ask the healed one's own block (section 4's G-Max Finale point with it).
An eighth pass the same day mended what the seventh had read and left: under a modern Heal Block a healing move
called by Sleep Talk, Metronome, Assist or Copycat is drawn and stopped as it starts, as Showdown's is; and it gave
section 4's two points their tests, so that section is empty. A ninth pass on 2026-12-14 mended section 2's 1.9
lead (the receipts a save by hand dropped) after following the title's reading order end to end, and two holes that
reading found (a move refused after it had finished another left the title a stale copy; a move ignored a battle
suspended beside either save). A tenth pass the same day mended two more places of section 1.1's family, where a
Pokémon was dropped with no room left for it (a recruit brought home from a hollow, and a starter chosen by a
Champion who crossed in with six), and ran the fuzzers on a new seed: nothing found but the open world's walk falling
just short of its own "went places" heuristic (17 squares of 4 m where 17.6 were asked, with the field free 98% of
the time), which is the test's threshold, not the game. An eleventh pass the same day swept the rules for sentences that go round the
string table and mended four that showed English in a Romanian game (a trap's hint and the Alert Trap's call, the
Egg Watch, an Egg's giver, and Piatra Steagului's line on Carpathia's Town Map, whose missing Romanian had kept a
test red on main); the report's 4.9. A twelfth pass the same day mended 4.9's leftovers and the wider fault behind
them: where a Pokémon was met never showed a room's name in another language, and a trade, a stroll and a hatching
had no lines of their own on some of the three screens (the report's 4.10), and found two test classes that left the
modern rules in force for the tests after them (4.11).
A thirteenth pass the same day ran the fuzzers on new seeds (the field's 29, the keys' 47, five minutes each): the
open world's walk stopped in the gallery, which the bot went round with a Pokédex entry for ever (the report's 4.12,
the bot's fault, not the game's), and reading the Z-A Royale's card found its "in three turns" met by a win in the
fourth (4.13). Both are mended.
A fourteenth pass on 2026-12-15 carried out the user's rulings of the decisions sheet of 2026-12-14 on the four
leads that waited for them (A1 to A4): section 1 below was empty after it.
A fifteenth pass on 2026-12-22 read areas the first hunt had not (the minigames' models, the Underground, the later
Frontier venues, secret bases, the phone, Apricorns, berries, `Player.cs`, and the small features built since) and
mended twelve, among them a save that could never be played on (a game saved on a slab of the Blackthorn Gym) and six
Pokémon lost for good (moved between saves and thrown away by Pal Park): the report's 4.14 to 4.24. One question for the user came of it, section 1's.
A sixteenth pass the same day, with three agents reading, mended some thirty more, most of them out in the open regions,
whose frame had left out what the grid's does (a scene skipped there froze the game), and one that no roamer could be caught by: it fled before a ball was thrown: the report's 4.25 to 4.35. Four
questions came of it, section 1's.
A seventeenth pass on 2026-12-23, with four agents reading, mended some thirty-five more, seven of which could lock a save or a
region's story for good (a loss in the Lumiose era, Grant and Milo beaten late, the Battle Zone's roads, the Lunar Wing, Furtunaur's
second fight, a contest with nothing to show): the report's 4.36 to 4.44. Three questions and section 2's list came of it.
An eighteenth pass on 2027-01-02, with four agents reading what had been built since (battles in real time, the open regions' trials,
fishing and swimmers, the Crown Tundra, Kitakami to Mochi Mayhem), mended some forty more, among them every catch forgetting where it was
met, four chapters that a run's rules stopped for good and a crater with no way out: the report's 4.45 to 4.52. One question came of it.

## 1. Wants your ruling or your acceptance

Each of these was read and is true; what the game should do is yours to say.

One from the eighteenth pass (2027-01-02):

- **Kubfu in a run of one type.** A run that isn't Fighting can't carry the cub Mustard entrusts, so the towers stay shut and the Isle of
  Armor's story stops there. May a one-type run carry Kubfu, as it may its starter? (Recommended: yes, until it is an Urshifu.)

Three from the seventeenth pass (2026-12-23):

- **One starter for the whole journey.** A game keeps the last starter chosen (rulings, "One choice of starter, the last made"),
  so a Champion of Sinnoh who then chose Bulbasaur is given all three of Rowan's, meets the rival's Turtwig team at the Survival
  Area, and can be left with no partner against Ingo and Emmet. A starter kept for each region would mend it. Yes?
- **The Trainer Hill and the Trainer Tower under a Nuzlocke.** They are climbed with your own Pokémon and nobody who falls there is
  buried; the lobby heals them. Buried, or safe?
- **Two of a species at the Leaders' round and Nimbasa's Battle Institute.** Every other desk refuses two of a species or two
  holding the same item; these two never check. Meant?

Four from the sixteenth pass (2026-12-22):

- **How fast a locked heart opens at the camp.** A pat and a meal lower it by 6 each on every visit, so opening and closing the
  camp a dozen times empties it in minutes, where the rulings expect about two hours. Once a day each would hold them to it.
- **A Nuzlocke at the Global Link.** The trade board and HOME refuse a run that holds its Pokémon; the Global Link's counter
  refuses only one that has ended.
- **Leads that fall in a raid under a Nuzlocke** are buried only at the next battle's end, so a Pokémon Center in between
  saves them; the raid's script says "Everyone's Pokémon are safe". Buried, or safe?
- **Raids and the randomiser.** A randomised run meets a den's and a crystal's own species, unlike every other meeting.

The fifteenth pass's question, whom a traded Pokémon obeys in a region crossed into, was ruled
on that day: a Champion of any region is obeyed everywhere, and the side regions' levels climb with the journey (rulings,
"Levels climb with each region"). The three that stood here before the fourteenth pass (2026-12-15) were ruled on in the decisions sheet of 2026-12-14 and mended by those rulings: a one-type run boxes an Egg of another type as it is given and the Bug-Catching Contest's catch of another type (2.11, A1 and A2), a door crossed with a trigger is gone through once the trigger's scene ends with the player still in it (2.11, A3; no place of today lays one over the other), and the chunks are drawn in the order of their places (4.8, A4; two shots of 358 moved, by a few pixels each).

## 2. Real, read, and more than the pass had time for

- section 5 (all four: GivePokemon, fly/teleport/escape, defeat, a trade in HeadlessScriptHost). Only `defeat` was read (it is as the lead says; the headless host has only the one map a test hands it). The mend moves rules out of the game's host into something both hosts call and rewrites scripts.txt: a session of its own.


- **Six machines on Unova's ground** go by Black 2's numbers, as its Leaders' did (the report's 4.50): the Giant Chasm's TM03 should be
  Psyshock (TM133), Mistralton City's TM58 Sky Drop (TM290), the Plasma Frigate's TM67 Retaliate (TM272), Route 18's TM19 Telekinesis
  (TM300), Victory Road's TM01 Hone Claws (TM297) and Wellspring Cave's TM47 Low Sweep (TM124). The area files are the importer's, and Black
  2's source is not on this machine: the importer's item table wants the same change and a run of `--game black2 --data`.
- **A streak of the Battle Hall belongs to the species it was begun with**, so a Pokémon that evolves while it rests can't go on with it.
  Platinum's own rule; left.
- **`begin` at the streak house and the Battle Tree saves nothing**, as the five facilities' desks do.
- **People who go on telling what is over** (the eighteenth pass, each read and true, none of it in the way of anything): Kitakami Hall's
  keeper counts three masks after they are stolen; Carmine stands in Mossui Town's square and in Blueberry's club room at once, still
  waiting for her brother; Briar stays in the community center; the shop "shuts at seven" and is open all through Mochi's night; the
  Crown Tundra's scientist, smith, turnip man and mayor speak as on the first day, and Peony of a king who may have been let go; and the
  list of what to do next speaks of Loyalty Plaza before Kieran has been spoken to a second time.
- **Nicoleta's skiff** never asks whether it still floats: whether a beach within reach of the course can be sailed up is not known.
- **The navigation mesh drops over a rim the body can't climb** (found 2027-01-02 by the whole-game run of Galar, red since the land was made
  wild on 2026-12-25): a link down (`NavBake.Open`) looks at the knee's and the head's height and at where it lands, never at the ground between,
  so it leads over a low lip of rock whose near face is steeper than 40°, which the body slides back off. Route 3's is at (-81, 20.6, -762), on the
  way to the Galar Mine. **A player walks round it** (walked with the game's own capsule); only what follows the mesh stops there: the bot, which then gives up fifty-seven legs
  (`PlaythroughGalarTests`, two of its three). The mend is one check along the link, and the mesh of every open region baked again.
- **Caves are roughened into roofs that were already thin** (`CaveRock`, since 2026-12-28): it eats the rock outward from every tunnel, the
  roof included, by a share of what is there. `ContentTests.TheGamesOwnFilesPass` names Carpathia's tunnel under the crest (21 cm of rock),
  the Crown Tundra's Roaring-Sea Caves (34 cm) and the Terarium's Chargestone Cavern (36 cm), each under a square metre, and six tests of
  the baker's own lab fail on the same (`OpenWorldPlacesTests`, `OpenWorldBakeTests`, `OpenWorldPrototypeTests`, `OpenWorldCapsuleTests`: a
  roof of 5 cm, faces turned the wrong way). Read from the code, not traced by turning it off. `TerrainWorld.Carved` could leave half a metre over every carve; then a
  bake of the regions.

## 3. Not reached, or could not be read

Leads of the report that nobody has checked a second time yet.

- 8.5: the five of Unova (Dreamyard ball 3, Route 22 ball 14, Route 11 person 4, Lacunosa person 4, Virbank person 3). Black 2's source is not among the importer's caches on this machine.

## 4. Small points the review of the fixes raised

*Closed 2026-12-13, the eighth pass: the engine's half of the 1.9 trade fix and Toxic Debris in a Battle Royal each
have a test now (the report's Mended lines name them).*

## 5. Not verified

- *Settled 2026-12-06: the whole suite passed on commit 986e18be8, the second pass included (29,018 tests, none failed), in a run of wave 123.*
- **The new grouping of the link tests has not been through a whole run.** Another whole run on the same tree
  (`986e18be8`) the same day passed 29,016 of 29,018 in 1 h 16 m. Its two failures were tests of
  `Online.GlobalLinkTests` that could not reach their localhost server within their wait about three minutes into
  the run, as one or two of that class did at the same point in three of the four whole runs before it (section 6
  of the report has the stamps); by themselves they pass. The five classes that start that server now run after
  everything that runs side by side, one test at a time (the collection `Online server`), and passed so beside 274
  other tests. Only the next whole run can say whether that ends the timeouts.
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

- **Places with no name in Romanian** (the report's 4.10): 228 names of the grid regions' areas have none, in `places` or in the area's own file (Unova 71, Alola 56, Hoenn 30, the Lumiose era 25, Hisui 18, Kalos 16, Johto 10, Sinnoh 3, the hub 1), so a met line with them stays English, and by reading the code their signs too. Galar, Paldea and Carpathia were not counted. A translation's work for a session of its own, not a fault.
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
