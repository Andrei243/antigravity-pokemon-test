# B3 · What the Moon decompilation could give Alola

Written 2026-12-15 for the user's answer B3 of 2026-12-14 ("Alola drawn by hand: changed. Look into the Moon decompilation."). Plan 23 · Z5 drew Alola by hand because the one Moon decompilation known on 2026-10-24 held no maps; this note looks again, at everything public, and says what an importer could read from it. Nothing was cloned or fetched into a cache: each project's README, licence and dates were read on GitHub.

## The short answer

**Nothing can be read today.** No public project publishes Alola's layouts, events, wild Pokémon or trainers as text that could be pinned, as pret's projects do for Platinum, HeartGold, FireRed and Emerald and fuddlesworth/pokebw2 does for Black 2. There are now five decompilation projects of the Sun and Moon family (two of Moon, three of the Ultra games). All of them are code, or less than code, and each says the game's files stay on the player's own machine. The one thing that reads Alola's data is a tool, pk3DS, which needs the player's own copy of the game. *Recommended:* the default stands and Alola stays drawn by hand. Alola is already whole that way (plan 23 · Z5 to Z8 and the waves after them), so a reader would now buy very little.

## How it was looked for

- **pret's own list** (30 repositories, read 2026-12-15): Game Boy, Game Boy Advance, DS, N64, GameCube and Wii projects. No 3DS project.
- **GitHub's search** for decompilations of Moon, Sun, Ultra Sun and Ultra Moon, and for Sun and Moon's map, zone and collision data. The searches for map data found no repository at all.
- **Each repository's own README, licence and last push**, read from GitHub, not from search snippets.

## What there is

| Project | Game | What it holds | Game data in it | Licence | How far | Last push |
|---|---|---|---|---|---|---|
| [gradenGnostic/pokemoon](https://github.com/gradenGnostic/pokemoon) (the one plan 23 found) | Moon, European base release 1.0 | C and C++ of the executable, symbols, notes, and a PC runtime (SDL2) that reads the game's resources from the player's own extracted copy by their ids | none: "It does not contain retail game binaries or assets" | none stated | 2,984 of 18,945 functions in source (15.75%), 298 of them exact | 2026-10-03 |
| [Mewtwocoder1/Pokemon-Moon-Decomp](https://github.com/Mewtwocoder1/Pokemon-Moon-Decomp) | Moon base release | the whole executable rebuilt byte for byte from assembly, C and C++; notes on its data fields, exports, save records and Festival Plaza | none: the dump is kept local | none stated | about 26% of functions in matching C or C++, the rest still assembly; its README says it leaned heavily on an AI agent | 2026-12-14 (made 2026-12-01) |
| [ShiromiyaG/Solstice](https://github.com/ShiromiyaG/Solstice) | Ultra Sun and Ultra Moon, USA 1.2 | matching C++ source, the function table, the classes and their virtual tables | none: "No assets, no assembly, no bytes or tables of the game" | CC0 1.0 (its tools MIT) | a work in progress, given only as a picture | 2026-11-14 (made 2026-11-12) |
| [tylergraydev/UltraSunnyMoon](https://github.com/tylergraydev/UltraSunnyMoon) | Ultra Sun | analysis and rebuild tooling; a rebuilt image plays as far as moving about the bedroom | none | none stated | no share claimed | 2026-10-13 |
| SakuraiTsubaki's Sun and Ultra Sun workspaces | Sun, Ultra Sun | empty templates, no target chosen | none | "Other" | not begun | 2026-09-18 |
| flowering09/pokeultramoon | Ultra Moon | empty, archived | none | none | not begun | 2022-11 |
| [kwsch/pk3DS](https://github.com/kwsch/pk3DS) | every 3DS game, these included | a ROM editor and randomiser that reads and writes the player's own dump: wild encounters (its Sun and Moon editor), trainers, the species' data, learnsets, evolutions, marts, and an overworld script editor for generation 7 | none: a tool | GPL v3 (its sources' headers) | mature | 2026-02-27 |

## Against the questions that decide it

1. **Is there data as text that could be pinned?** No. Solstice says outright that it holds no tables of the game, and the two Moon projects keep every game file outside the repository. A pinned commit of any of them gives code and nothing to place on a map.
2. **Is there only a tool that needs the player's own copy?** Yes: pk3DS, and the decompilations' own tooling. A reader of the player's own dump is plan 23's decision 5, and that is the user's to decide. If it were wanted, the overview's rule would hold: nothing of the game in the repository but numbers and layouts, read on the player's machine. B3 asked for a look, not for a dump reader, so none is proposed here.
3. **Does anything give walkability on a grid?** Nothing found does. Sun and Moon's fields are 3D, and no project or document found describes a tile grid for them. A reader would have to work out what is walked from the fields' geometry. That runs into the rule that the importers write no vertex, and it would need a ruling beyond plan 22 · U2's for Black 2. There each tile's class came from the repository's own grids, and the models were read only to name the texture over a tile. Here even walking would come from geometry.
4. **Which version?** The two Moon projects are the base game. Alola as built follows the Ultra games: Ultra Megalopolis, Necrozma atop Megalo Tower, the Battle Royal Dome, Ultra Space. Of the projects with code, only Solstice covers those games.
5. **What would a reader still buy?** Little. Every island, the Battle Tree, Poni's last places and Ultra Space are drawn and played. What a decompilation could give later is **rules**: how an SOS chain, a totem's aura, a trial's numbers or the Island Scan are worked out, once that code is readable C, read the way plan 06 reads Platinum's. It could give **tables** (encounters, trainers) only if a project ever publishes them as files.

## What would change the answer

- A project publishes Alola's maps, events, encounters or trainers as text files, under a licence. Plan 23 · Z5's rule then holds: the licence first, and the user asked before anything is pinned, as plan 22 · U1 pinned pokebw2 under its GPL v3.0.
- The user wants Alola's rules checked against code as it becomes readable. That would be a session of plan 06's kind, reading Solstice's C++ for the Ultra games, CC0. It is not proposed until the code it would read is there.
- The user wants a reader of their own dump (plan 23's decision 5). Then the geometry question above comes first.

## For the user

*Recommended:* keep Alola drawn by hand, and look again only when a project publishes data. The alternative is plan 23's decision 5, a reader of your own copy of the game, with the geometry ruling it would need.

Your answer: ____
