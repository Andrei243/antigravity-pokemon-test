# Voice coverage

Written by `dotnet run --project tools/VoiceTool -- catalogue` (plan 26 · V1); `VoiceTests` fails when this is not what the files give. Do not edit by hand.

A **line** is one string a character says in a text box (a script's `say` and the question of an `ask` or `choose`, a person's `dialog`, `before` and `after`, the introduction's professor), under the key plan 17 · N4 gave it. **Spoken** lines have a spoken text (the line with the names the player types left out, which `Data/voice/lines.json` holds); **shown only** lines have none yet, because a placeholder cannot be left out gracefully, and show their text alone until one is written by hand. No audio exists yet: V3 to V5 make it, V2 plays it.

## Lines by kind

| Kind | Lines | Spoken | Shown only | With variants | Written by hand |
|---|---|---|---|---|---|
| battle | 140 | 137 | 3 | 0 | 0 |
| The introduction (`intro:`) | 192 | 192 | 0 | 0 | 0 |
| People of the hand-made maps (`map:`) | 1989 | 1924 | 65 | 1 | 0 |
| Scripts (`script:`) | 16236 | 15616 | 620 | 18 | 36 |
| People of the world (`world:`) | 8131 | 8091 | 40 | 4 | 0 |
| **All** | 26688 | 25960 | 728 | 23 | 36 |

## Not voiced, by decision

Plan 26's decision 7: the game's own voice, a question's answers, signs and a Pokémon's cry.

| What | Lines |
|---|---|
| a Pokémon's cry | 271 |
| a question's answers | 1419 |
| a sign | 1825 |
| a thing's words | 81 |
| the game's own voice (speaker none) | 341 |
| the game's own voice (text) | 3183 |

## The cast

- Named characters: 1416 voices (9 provisional: added for a name nobody has cast yet, with nothing said about how they sound).
- Designed for Kokoro-82M (a `design`: a blend of its voices, a speed and a pitch): 1406 voices.
- Archetypes in use: 258, with 779 voices to cast (V5).
- Lines whose voice is the person spoken to, decided as the talk starts (`@self`): 511.

## Lines by voice

The voices with twenty lines or more; archetypes are summed over their voices.

| Voice | Lines | Shown only |
|---|---|---|
| `look:gentleman (any)` | 1245 | 54 |
| `rival` | 674 | 21 |
| `look:clerk (any)` | 660 | 17 |
| `look:grunt (any)` | 612 | 0 |
| `look:lady (any)` | 601 | 10 |
| `look:lass (any)` | 587 | 22 |
| `look:youngster (any)` | 531 | 32 |
| `@self` | 511 | 71 |
| `look:receptionist (any)` | 400 | 44 |
| `look:attendant (any)` | 352 | 15 |
| `look:scientist (any)` | 342 | 14 |
| `look:nurse (any)` | 297 | 2 |
| `look:gym_guide (any)` | 289 | 1 |
| `looker` | 248 | 1 |
| `class:ace_trainer (any)` | 218 | 0 |
| `class:hiker (any)` | 202 | 0 |
| `look:sailor (any)` | 198 | 0 |
| `look:old_man (any)` | 184 | 4 |
| `cynthia` | 179 | 1 |
| `mom` | 177 | 4 |
| `class:fisherman (any)` | 176 | 0 |
| `look:man (any)` | 164 | 9 |
| `class:youngster (any)` | 162 | 0 |
| `rowan` | 158 | 6 |
| `class:lass (any)` | 154 | 0 |
| `class:picnicker (any)` | 140 | 0 |
| `look:woman (any)` | 138 | 14 |
| `class:black_belt (any)` | 132 | 0 |
| `class:team_rocket (any)` | 132 | 0 |
| `kieran` | 131 | 6 |
| `look:fisherman (any)` | 131 | 4 |
| `class:psychic (any)` | 130 | 0 |
| `look:boy (any)` | 128 | 4 |
| `class:swimmer_m (any)` | 126 | 0 |
| `assistant` | 122 | 3 |
| `look:guard (any)` | 121 | 0 |
| `look:old_woman (any)` | 121 | 5 |
| `black_belt` | 115 | 14 |
| `look:hiker (any)` | 109 | 2 |
| `class:swimmer_f (any)` | 106 | 0 |
| `bianca` | 103 | 3 |
| `prof_oak` | 103 | 2 |
| `class:cooltrainer (any)` | 102 | 0 |
| `cyrus` | 100 | 8 |
| `look:worker (any)` | 97 | 0 |
| `ace_trainer` | 96 | 0 |
| `class:swimmer (any)` | 92 | 0 |
| `gift_runner` | 92 | 0 |
| `steven` | 91 | 1 |
| `class:bug_catcher (any)` | 90 | 0 |
| `class:bird_keeper (any)` | 88 | 0 |
| `class:galactic (any)` | 84 | 0 |
| `class:twins (any)` | 84 | 0 |
| `look:aqua_grunt (any)` | 83 | 3 |
| `beauty` | 82 | 6 |
| `class:camper (any)` | 82 | 0 |
| `kanto_rival` | 79 | 0 |
| `mustard` | 79 | 1 |
| `prof_laventon` | 79 | 2 |
| `arven` | 77 | 0 |
| `waitress` | 76 | 0 |
| `look:girl (any)` | 75 | 0 |
| `class:veteran (any)` | 74 | 0 |
| `prof_kukui` | 73 | 1 |
| `stall_keeper` | 73 | 12 |
| `class:gym_trainer (any)` | 72 | 0 |
| `class:pokémon_ranger (any)` | 70 | 0 |
| `hop` | 70 | 0 |
| `prof_juniper` | 69 | 0 |
| `class:backpacker (any)` | 68 | 0 |
| `class:biker (any)` | 68 | 0 |
| `class:sailor (any)` | 68 | 0 |
| `lance` | 68 | 0 |
| `artist` | 66 | 1 |
| `class:scientist (any)` | 66 | 0 |
| `class:worker (any)` | 66 | 0 |
| `collector` | 64 | 0 |
| `archie` | 62 | 3 |
| `underground_man` | 62 | 0 |
| `class:battle_girl (any)` | 60 | 0 |
| `class:beauty (any)` | 60 | 0 |
| `carmine` | 59 | 0 |
| `cheren` | 59 | 1 |
| `prof_elm` | 59 | 1 |
| `professor_lupescu` | 59 | 1 |
| `officer` | 57 | 5 |
| `royale_judge` | 57 | 0 |
| `elder` | 56 | 0 |
| `crasher_wake` | 55 | 0 |
| `maxie` | 55 | 1 |
| `school_kid` | 54 | 0 |
| `bill` | 53 | 0 |
| `owner` | 53 | 5 |
| `class:gentleman (any)` | 50 | 0 |
| `class:young_couple (any)` | 50 | 0 |
| `drayden` | 50 | 0 |
| `clair` | 49 | 4 |
| `depot_agent` | 49 | 3 |
| `look:lockwork_agent_m (any)` | 49 | 0 |
| `volkner` | 49 | 1 |
| `wallace` | 49 | 2 |
| `scott` | 48 | 0 |
| `look:pokefan_m (any)` | 47 | 0 |
| `maid` | 47 | 4 |
| `nemona` | 47 | 0 |
| `prof_birch` | 47 | 4 |
| `buck` | 46 | 1 |
| `jasmine` | 46 | 0 |
| `maylene` | 46 | 1 |
| `prof_sycamore` | 45 | 1 |
| `roark` | 45 | 0 |
| `class:team_aqua (any)` | 44 | 0 |
| `class:team_magma (any)` | 44 | 0 |
| `gardenia` | 44 | 0 |
| `look:artist (any)` | 44 | 0 |
| `riley` | 44 | 1 |
| `backers` | 43 | 0 |
| `flint` | 43 | 1 |
| `look:clown (any)` | 43 | 0 |
| `mystery` | 43 | 4 |
| `class:bird_keeper_gs (any)` | 42 | 0 |
| `class:ruin_maniac (any)` | 42 | 0 |
| `look:blackbelt (any)` | 42 | 1 |
| `look:pokefan_f (any)` | 42 | 0 |
| `waiter` | 42 | 0 |
| `leon` | 41 | 1 |
| `look:ranger_f (any)` | 41 | 0 |
| `policeman` | 41 | 0 |
| `rood` | 41 | 0 |
| `breeder` | 40 | 8 |
| `candice` | 40 | 0 |
| `class:pokémon_breeder (any)` | 40 | 0 |
| `director` | 40 | 1 |
| `iris` | 40 | 0 |
| `jupiter` | 40 | 0 |
| `look:host (any)` | 40 | 16 |
| `look:lockwork_agent_f (any)` | 40 | 0 |
| `look:twin (any)` | 40 | 0 |
| `colress` | 39 | 1 |
| `hau` | 39 | 2 |
| `lacey` | 38 | 0 |
| `roughneck` | 38 | 0 |
| `wally` | 38 | 0 |
| `zephyrine` | 38 | 0 |
| `baoba` | 37 | 0 |
| `byron` | 37 | 0 |
| `class:ninja_boy (any)` | 36 | 0 |
| `director_clavell` | 36 | 0 |
| `look:battle_girl (any)` | 36 | 2 |
| `look:magma_grunt (any)` | 36 | 0 |
| `look:trainer (any)` | 36 | 0 |
| `mars` | 36 | 0 |
| `president` | 36 | 0 |
| `kurt` | 35 | 6 |
| `move_deleter` | 35 | 5 |
| `class:school_kid (any)` | 34 | 0 |
| `class:super_nerd (any)` | 34 | 0 |
| `clay` | 34 | 3 |
| `look:expert_m (any)` | 34 | 0 |
| `mr_briney` | 34 | 1 |
| `professor_sorescu` | 34 | 0 |
| `psychic` | 34 | 1 |
| `saturn` | 34 | 0 |
| `socialite` | 34 | 0 |
| `backer` | 33 | 0 |
| `norman` | 33 | 0 |
| `ruxandra` | 33 | 0 |
| `alder` | 32 | 1 |
| `briar` | 32 | 1 |
| `class:ace_trainer_m (any)` | 32 | 0 |
| `class:channeler (any)` | 32 | 0 |
| `giovanni` | 32 | 2 |
| `zinzolin` | 32 | 0 |
| `honey` | 31 | 5 |
| `kimono_girl` | 31 | 0 |
| `lemnaru` | 31 | 0 |
| `look:linebacker (any)` | 31 | 0 |
| `look:middle_aged_woman (any)` | 31 | 0 |
| `lt_surge` | 31 | 0 |
| `marley` | 31 | 1 |
| `snacksworth` | 31 | 0 |
| `brock` | 30 | 0 |
| `class:dragon_tamer (any)` | 30 | 0 |
| `class:school_kid_m (any)` | 30 | 0 |
| `class:skier (any)` | 30 | 0 |
| `fantina` | 30 | 0 |
| `florist` | 30 | 0 |
| `head_coach` | 30 | 1 |
| `lillie` | 30 | 0 |
| `peony` | 30 | 0 |
| `referee` | 30 | 8 |
| `roxie` | 30 | 1 |
| `sabrina` | 30 | 0 |
| `team_star_grunt` | 30 | 0 |
| `celio` | 29 | 0 |
| `chairman` | 29 | 0 |
| `erika` | 29 | 0 |
| `hala` | 29 | 0 |
| `little_boy` | 29 | 0 |
| `look:aide (any)` | 29 | 4 |
| `marlon` | 29 | 0 |
| `misty` | 29 | 0 |
| `captain` | 28 | 0 |
| `class:aroma_lady (any)` | 28 | 0 |
| `class:triathlete (any)` | 28 | 0 |
| `ione` | 28 | 7 |
| `blaine` | 27 | 0 |
| `penny` | 27 | 0 |
| `sailor_eldritch` | 27 | 0 |
| `trick_master` | 27 | 0 |
| `blue` | 26 | 0 |
| `cheryl` | 26 | 1 |
| `class:guitarist (any)` | 26 | 0 |
| `class:lady (any)` | 26 | 0 |
| `class:preschooler (any)` | 26 | 0 |
| `class:stiller (any)` | 26 | 0 |
| `look:butler (any)` | 26 | 0 |
| `look:pokemon_breeder_f (any)` | 26 | 0 |
| `lottery_clerk` | 26 | 2 |
| `n` | 26 | 0 |
| `shadow_triad` | 26 | 7 |
| `captain_stern` | 25 | 0 |
| `day_care_lady` | 25 | 3 |
| `dyer` | 25 | 0 |
| `emma` | 25 | 0 |
| `gate_guard` | 25 | 0 |
| `ghetsis` | 25 | 0 |
| `look:striker (any)` | 25 | 0 |
| `park_attendant` | 25 | 1 |
| `prof_magnolia` | 25 | 0 |
| `assistant_2` | 24 | 1 |
| `class:ace_trainer_f (any)` | 24 | 0 |
| `class:cyclist (any)` | 24 | 0 |
| `class:juggler (any)` | 24 | 0 |
| `class:pokefan (any)` | 24 | 0 |
| `class:psychic_m (any)` | 24 | 0 |
| `class:team_plasma_grunt (any)` | 24 | 0 |
| `cook` | 24 | 0 |
| `curator` | 24 | 0 |
| `cyrano` | 24 | 1 |
| `korrina` | 24 | 0 |
| `look:camper (any)` | 24 | 0 |
| `look:guitarist (any)` | 24 | 0 |
| `lysandre` | 24 | 1 |
| `pavel` | 24 | 1 |
| `veteran` | 24 | 0 |
| `wattson` | 24 | 0 |
| `whitney` | 24 | 0 |
| `cowgirl` | 23 | 0 |
| `cup_clerk` | 23 | 0 |
| `eusine` | 23 | 0 |
| `fishing_guru` | 23 | 3 |
| `hapu` | 23 | 2 |
| `look:ace_trainer_f (any)` | 23 | 1 |
| `look:bug_catcher (any)` | 23 | 0 |
| `look:little_girl (any)` | 23 | 4 |
| `look:plasma_grunt (any)` | 23 | 0 |
| `look:pokemon_breeder_m (any)` | 23 | 0 |
| `mira` | 23 | 5 |
| `quiz_lady` | 23 | 0 |
| `skyla` | 23 | 1 |
| `traveller` | 23 | 0 |
| `valet` | 23 | 5 |
| `vasile` | 23 | 0 |
| `viorica` | 23 | 0 |
| `class:parasol_lady (any)` | 22 | 0 |
| `class:poke_maniac (any)` | 22 | 0 |
| `class:pokemaniac (any)` | 22 | 0 |
| `class:sis_and_bro (any)` | 22 | 0 |
| `fan` | 22 | 0 |
| `look:ninja_boy (any)` | 22 | 0 |
| `look:rich_boy (any)` | 22 | 0 |
| `nicoleta` | 22 | 0 |
| `nursery_aide` | 22 | 0 |
| `rika` | 22 | 0 |
| `schoolboy` | 22 | 0 |
| `shauna` | 22 | 1 |
| `sonia` | 22 | 0 |
| `tierno` | 22 | 0 |
| `tourist` | 22 | 0 |
| `veyra` | 22 | 0 |
| `cooltrainer` | 21 | 6 |
| `juan` | 21 | 0 |
| `look:announcer (any)` | 21 | 12 |
| `look:school_kid_f (any)` | 21 | 0 |
| `manager` | 21 | 0 |
| `station_attendant` | 21 | 0 |
| `umbrescu` | 21 | 0 |
| `zone_keeper` | 21 | 0 |
| `bugsy` | 20 | 0 |
| `camp_warden` | 20 | 0 |
| `chuck` | 20 | 0 |
| `class:collector (any)` | 20 | 0 |
| `class:double_team (any)` | 20 | 0 |
| `class:pkmn_ranger (any)` | 20 | 0 |
| `class:tuber (any)` | 20 | 0 |
| `costel` | 20 | 1 |
| `gladion` | 20 | 4 |
| `morty` | 20 | 0 |

## Casting problems

None: every speaker of every script has a cast entry.
