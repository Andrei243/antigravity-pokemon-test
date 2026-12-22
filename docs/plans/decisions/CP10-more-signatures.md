# Plan 46 · CP10: more signature moves and abilities, the proposal

Written 2026-12-15 for the user's answer B8 of 2026-12-14 ("CP10's 14 signature moves and abilities: changed. Propose more, for the user to approve."). **Nothing here is built.** Answer each entry with **yes**, **no** or a change; the session that builds them takes only what is answered yes (or changed), and an entry left unanswered waits.

Plan 46 asked for "about 20 signature moves and 15 abilities". CP10 built the fourteen [the first proposals](CP-proposals-starters-legendaries.md) named (seven moves, ids 3101 to 3107, and seven abilities, 3101 to 3107: [CP10 as built](../46-carpathia.md)), and left the rest for the user to name, since no species brief names more. This file proposes **fourteen moves and eight abilities**, so that with what is built there would be 21 moves and 15 abilities.

## How to read this

- **Who gets one**: first the species that have no signature and stand at the top of the Pokédex (the three Fates, the seven mythicals, the Știmel line's last stage), whose abilities today are stand-ins CP3 gave them by rule (the Fates' Levitate is kept: they float); then four last stages whose brief is one strong picture (the bell tower, the drummer, the Endless Column, the strigoi). Built today: the three starters' last stages (a move and a hidden ability each) and the four legendaries (Solzmeu, Lunacolac, Furtunaur, Stindrac).
- **Names**: none is a move, an ability, an item or a species of the data, compared without case, spaces or punctuation (all twenty-two checked against `moves.json`, `abilities.json`, `items.json` and `species.json` on 2026-12-15), and none is longer than 16 letters. Four are their own species' categories, on purpose: *Night Dance* (Ielele, the Night Dance Pokémon), *Endless Column* (Coloanfinit), *Forest Mother* (Mumapadura) and *Restless* (Strigoias's line). Romanian names come with the build, for the user's review (`docs/localisation-review-ro.md`), as CP10's did.
- **Numbers**: a move's row as `moves.json` carries it (type, category, power, accuracy, PP, priority, target). Moves ids would go on from **3108**, abilities from **3108**.
- **Machinery**: what the engine already runs it with. Most are an existing effect of the core's table (named as `moves.json` names it) or data fields alone; an ability names the class or hook it reuses. Where a little code is needed it says so; nothing needs a system of its own.
- **Learned**: a starter's last stage learns its move at 38 and a box legendary at 64 (CP10). A last stage proposed here learns it two levels after it evolves, as the starters do; the Fates and the mythicals at 64, as the legendaries (question 1).
- **Look and sound**: each plays its type's template and sound until a Y-style batch of plan 25 gives it its own, as CP10's seven do.

## The moves

### 1. Spinning Thread · Ursivia (the spinner)
- **Psychic**, special, 80, 100%, 10 PP, one foe.
- **Does**: the golden thread binds the target: it can't switch out or flee while the user stays on the field.
- **Machinery**: Spirit Shackle's effect (`SpiritShackle`), on a special Psychic move.
- **Why**: the spinner begins a life's thread and ties it; of the three Fates she is the one who binds, as the brief's floating loops of thread show.
- **Learned**: 64. **Your answer**: ____

### 2. Measured Thread · Ursifira (the measurer)
- **Psychic**, special, — (fixed damage), 90%, 10 PP, one foe.
- **Does**: measures the target's life and takes half of what is left of its HP.
- **Machinery**: Ruination's effect (`Ruination`, Super Fang's family on a special move).
- **Why**: the measurer holds the thread taut and knots it at its length; a share of a life, not a blow.
- **Learned**: 64. **Your answer**: ____

### 3. Silver Shears · Ursimora (the cutter)
- **Ghost**, physical, 65, 100%, 10 PP, one foe.
- **Does**: power doubles against a target at half its HP or less.
- **Machinery**: Brine's effect (`DoublePowerWhenBelowHalf`), on a Ghost move; Ursimora is the only Fate whose Attack matches her Sp. Atk.
- **Why**: the shears cut a thread already worn thin. Calm, as the brief says, not cruel: it finishes, it doesn't maim.
- **Learned**: 64. **Your answer**: ____

### 4. Night Dance · Ielele (the night fairies)
- **Fairy**, special, 90, 100%, 10 PP, one foe; a **dance** (Dancer copies it).
- **Does**: 20% to leave the target confused.
- **Machinery**: data fields alone (`confuseChancePercent`, the `Dance` flag), as Psybeam and Fiery Dance are.
- **Why**: the Iele's round dance bewitches whoever watches it; the confusion is the tale's madness, mild in battle.
- **Learned**: 64. **Your answer**: ____

### 5. Moss Shroud · Mumapadura (the forest mother)
- **Grass**, special, 90, 85%, 10 PP, one foe.
- **Does**: moss and roots wrap the target: four or five turns it can't switch out and loses an eighth of its HP each turn.
- **Machinery**: the binding hits' effect (`BindHit`: Wrap, Whirlpool, Magma Storm), on a stronger, less sure move, as Magma Storm is.
- **Why**: Muma Pădurii keeps whoever strays into her wood; her tale already holds the foes' switches, and this is the same hold as a move.
- **Learned**: 64. **Your answer**: ____

### 6. Golden Song · Maiastra (the wonder bird)
- **Sound**, special, 85, 100%, 10 PP, one foe; a **sound** move.
- **Does**: the user restores half the damage it deals.
- **Machinery**: data fields alone (`drainPercent` 50, the `Sound` flag).
- **Why**: the wonder bird's song heals as it enchants. With her ability (Wonder Song, below) the same song also cures her side.
- **Learned**: 64. **Your answer**: ____

### 7. Dusk Gallop · Murgila (the brother of dusk)
- **Dark**, physical, 90, 100%, 10 PP, one foe; makes contact.
- **Does**: 20% to burn the target.
- **Machinery**: data fields alone (`inflictStatus` Burn, `statusChancePercent` 20).
- **Why**: the elder brother gallops the evening in with the last red light along his back like embers; the burn is the sunset's glow. Murgila's Attack is its strongest stat.
- **Learned**: 64. **Your answer**: ____

### 8. Dead of Night · Miezila (the brother of midnight)
- **Dark**, special, 65, 100%, 10 PP, one foe.
- **Does**: power doubles against a target with a status condition.
- **Machinery**: Hex's effect (`Hex`), on a Dark move.
- **Why**: midnight weighs on whoever is already weakened, asleep above all; the middle brother never opens his eyes and needs no strength of his own (his Sp. Def is his great stat).
- **Learned**: 64. **Your answer**: ____

### 9. Daybreak · Zorila (the brother of dawn)
- **Fire**, special, 60, 100%, 10 PP, priority **+1**, one foe.
- **Does**: strikes before others, as dawn comes before anything else wakes.
- **Machinery**: data fields alone (`priority` 1), as Quick Attack.
- **Why**: the youngest brother is quick and light; first light is the first thing of the day (question 7 asks about its power).
- **Learned**: 64. **Your answer**: ____

### 10. Ember Feast · Nazdravan (the horse that eats embers)
- **Fire**, status, —, —, 5 PP, the user.
- **Does**: restores half the user's HP and raises its Speed a stage.
- **Machinery**: data fields alone (`healPercent` 50, `targetStatChange` Speed +1 with `statChangeTargetSelf`), as R31's heals with a stat are.
- **Why**: in the fairy tale the hero's horse eats glowing embers and grows strong and winged; the move is the meal.
- **Learned**: 64. **Your answer**: ____

### 11. Still Waters · Stimalaur (the spirit of the waters)
- **Water**, special, 90, 100%, 10 PP, one foe.
- **Does**: 30% to lower the target's Speed a stage.
- **Machinery**: data fields alone (`targetStatChange` Speed −1, `statChangeChancePercent` 30).
- **Why**: the *știma apelor* keeps the glacial lakes still; whoever it strikes is slowed as in cold water. The pseudo-legendary of the region, the only one without a move of its own.
- **Learned**: 57 (it evolves at 55). **Your answer**: ____

### 12. Tower Toll · Clopotitan (the bell tower)
- **Steel**, special, — (by weight), 100%, 10 PP, one foe; a **sound** move.
- **Does**: the heavier the user is than the target, the stronger the toll (40 to 120).
- **Machinery**: Heavy Slam's effect (`HeavySlam`), on a special move with the `Sound` flag, so it rings through a Substitute and Soundproof stops it.
- **Why**: the great bronze bell is the tower's heart, and a heavy bell tolls loudest. Clopotitan weighs 480 kg and has Heavy Metal; its Attack is low, so the toll is special.
- **Learned**: 42 (it evolves at 40). **Your answer**: ____

### 13. Drum Roll · Tobosar (the drummer)
- **Sound**, physical, 25, 100%, 10 PP, one foe; a **sound** and a **punching** move.
- **Does**: strikes two to five times.
- **Machinery**: the multi-hit effect (`MultiHit`, Bullet Seed's), with the `Sound` and `Punch` flags (Iron Fist and Punk Rock both raise it, Technician too).
- **Why**: the mallet fists beat the drum belly; each blow is a ring of sound. The only physical Sound move of ours.
- **Learned**: 35 (it evolves at 33). **Your answer**: ____

### 14. Endless Column · Coloanfinit (the Endless Column)
- **Steel**, special, 40, 95%, 20 PP, one foe.
- **Does**: power doubles each turn it is used in a row, up to 160.
- **Machinery**: Fury Cutter's effect (`DoublePowerEachTurn`), on a special Steel move.
- **Why**: Brâncuși's column of stacked beads rises without end; each turn adds a bead.
- **Learned**: 44 (it evolves at 42). **Your answer**: ____

## The abilities

Each replaces the stand-in CP3 put in its place: the mythicals' only ability (Dancer, Natural Cure, Healer, Pressure, Flame Body), and Strigoion's hidden Infiltrator.

### A. Moonlit Ring · Ielele (in place of Dancer)
- **Does**: a Pokémon that touches it with a move is confused 30% of the time.
- **Machinery**: the contact family of Static and Poison Point (`ContactStatus`), with a confusion where they give a status; a small class, since `ContactStatus` hands out conditions and confusion is a passing one (`Confuse`).
- **Why**: whoever steps into the Iele's ring of trampled glowing grass loses their wits.
- **Your answer**: ____

### B. Forest Mother · Mumapadura (in place of Natural Cure)
- **Does**: as she comes in, she tells Muma Pădurii's tale over the field for its turns (the grass heals a sixteenth, foes can't switch), where Tales are played and none is told.
- **Machinery**: Eclipse's hook (`TellTaleFromAbility`), with the tale `mumapadurii` in place of `varcolac`; nothing under Platinum's rules, under a run with no later mechanics or while a tale holds the field.
- **Note**: a tale told this way is her side's, so whoever of her side is bound to the tale wakes into its Tale Form (`WakeToTheTale`): Mumapadura comes in in her Tale Form every time (`tales.json` binds Mumapadura-Tale to it), and so does a Codrulynx or a Hribarde beside her, bound to the same tale. Question 8 asks whether that is wanted.
- **Why**: she is the forest mother of the tale itself; as Lunacolac brings the Vârcolac's night, she brings her own wood.
- **Your answer**: ____

### C. Wonder Song · Maiastra (in place of Healer)
- **Does**: when it uses a sound move, its side is cured of status, as Heal Bell cures it.
- **Machinery**: the after-attacking hook (`AfterAttacking`), calling Heal Bell's cure (`CurePartyStatus`); a few lines in the core to reach it from an ability.
- **Why**: the wonder bird's song heals; with Golden Song it heals her and cures her side in the same breath.
- **Your answer**: ____

### D. Nightfall · Murgila (in place of Pressure)
- **Does**: as it comes in, every foe's raised stat stages fall back to nought (lowered ones stay).
- **Machinery**: the entry hook (`OnEntry`), as Curious Medicine; a small variant of the core's `ClearStages` (which clears a Pokémon's stages both ways, as Curious Medicine does its allies') that clears only the raised ones, on the foes.
- **Why**: the brother of dusk pulls the dark behind him and the day's gains are gone.
- **Your answer**: ____

### E. Hush · Miezila (in place of Pressure)
- **Does**: while it is on the field, no Pokémon can use a sound move (its own side's included).
- **Machinery**: Damp's rule (a field-wide refusal while its holder stands), with Throat Chop's refusal of sound moves (`ThroatChopped`, the line "can't use it") asked of the field instead of one Pokémon.
- **Why**: everything round the brother of midnight is hushed, a ring of dark, still air. In a region with a Sound type it is the one answer to it (question 3).
- **Your answer**: ____

### F. Morning Star · Zorila (in place of Pressure)
- **Does**: as it comes in, its side's lowered stat stages rise back to nought (raised ones stay).
- **Machinery**: as Nightfall, the same small variant of `ClearStages` turned on its own side's lowered stages.
- **Why**: the brother of dawn opens the day: what the night took is given back. With Nightfall the brothers are a pair, one taking the foes' gains, the other mending its own side's losses.
- **Your answer**: ____

### G. Ember Eater · Nazdravan (in place of Flame Body)
- **Does**: Fire moves heal it a quarter of its HP instead of hurting it.
- **Machinery**: Water Absorb's class for another type (`AbsorbType(PokemonType.Fire)`), a line of the ability table.
- **Why**: the horse eats embers. No ability of the games heals from fire (Flash Fire strengthens, Well-Baked Body raises Defense).
- **Your answer**: ____

### H. Restless · Strigoion (in place of its hidden Infiltrator)
- **Does**: once a battle, a hit that would make it faint leaves it with 1 HP, from any HP (Sturdy needs full HP).
- **Machinery**: the endure hook (`EnduresHit`), as Focus Sash's rule but once a battle, kept in a battler's flag.
- **Why**: the strigoi is the dead who won't rest; it gets up once more.
- **Your answer**: ____

## Not proposed

Other last stages with a strong picture and no signature, for the user to name if wanted: Calusar (the ritual dancer), Doinatoare (the lament singer), Mioritar (the flock guardian), Pricolici (the werewolf), Babadochia (Baba Dochia), Cetatoare (the citadel), Orologiu (the clock), Poartaur (the Gate of the Kiss) and Oupictat (the painted egg).

## Questions

1. **Levels**: the Fates and the mythicals learn theirs at 64, as the box legendaries. *Default*: 64.
2. **The mythicals' stand-ins go**: Ielele lose Dancer (so Night Dance is copied by others' Dancer but they copy nothing). *Default*: yes, replaced; no hidden ability added.
3. **Hush stops the Sound type's moves on both sides**, the region's own type among them, as Damp stops every explosion. *Default*: both sides, as Damp.
4. **Ember Eater makes Nazdravan immune to Fire**, a type it already resists. *Default*: as written.
5. **Measured Thread** is fixed damage (half of what is left) on a special move, so it ignores the Fate's own Sp. Atk. *Default*: as written.
6. **Restless** is once a battle, not once a switch-in. *Default*: once a battle.
7. **Daybreak** at 60 with +1 priority on a Pokémon of 127 Sp. Atk and 135 Speed. *Default*: 60 (Fire is resisted by much); 50 if the user finds it too strong.
8. **Forest Mother wakes Mumapadura into her Tale Form** as she comes in (and a Codrulynx or Hribarde of her side), since the tale it tells is her side's, as Eclipse's is Lunacolac's. *Default*: as the hook does, every time; the other way is a tale told with nobody woken, a flag of the hook.

## Your answers

- Moves 1 to 14: ____
- Abilities A to H: ____
- Questions 1 to 8: ____
