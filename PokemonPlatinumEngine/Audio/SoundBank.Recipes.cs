using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using static PokemonPlatinumEngine.Audio.SoundDesign;

namespace PokemonPlatinumEngine.Audio;

// The recipes: how each sound is made. Levels are the peak each is brought to (Finish); a menu's blip sits lowest,
// a blow in battle highest, so the mixer's sound bus needs no balancing of its own.
public static partial class SoundBank
{
    private static List<SoundEntry> Catalogue()
    {
        var list = new List<SoundEntry>();
        void Add(string name, SoundGroup group, string? original, string when) => list.Add(new SoundEntry(name, group, original, when));

        // ---- Menus
        Add("cursor", SoundGroup.Menu, "SEQ_SE_DP_SELECT", "The cursor moves in a menu or a list.");
        Add("select", SoundGroup.Menu, "SEQ_SE_DP_DECIDE", "A choice is made.");
        Add("cancel", SoundGroup.Menu, null, "A menu is backed out of, an answer is no.");
        Add("error", SoundGroup.Menu, "SEQ_SE_DP_BEEP", "A choice that can't be made: a move with no PP, a Pokémon that can't battle, an item that can't be used here, money short.");
        Add("menu_open", SoundGroup.Menu, "SEQ_SE_DP_WIN_OPEN", "The start menu opens.");
        Add("menu_close", SoundGroup.Menu, null, "The start menu closes.");
        Add("page", SoundGroup.Menu, "SEQ_SE_DP_MEKURU", "A page turns: the bag's pockets, a Pokédex entry's pages, the PC's boxes.");
        Add("text", SoundGroup.Menu, null, "The text box moves on to its next line.");

        // ---- The field
        Add("bump", SoundGroup.Field, "SEQ_SE_DP_WALL_HIT", "Walking into something.");
        Add("ledge", SoundGroup.Field, "SEQ_SE_DP_DANSA4", "Hopping down a ledge.");
        Add("grass", SoundGroup.Field, "SEQ_SE_DP_KUSA", "A step through very tall grass (the original makes no sound in ordinary tall grass).");
        Add("step_snow", SoundGroup.Field, "SEQ_SE_PL_YUKI", "A step in snow.");
        Add("step_puddle", SoundGroup.Field, "SEQ_SE_DP_FOOT3_0", "A step through a puddle.");
        Add("step_shallows", SoundGroup.Field, "SEQ_SE_DP_FOOT3_1", "A step through ankle-deep water.");
        Add("step_mud", SoundGroup.Field, "SEQ_SE_DP_MARSH_WALK", "A step in mud that isn't deep.");
        Add("foot_soft", SoundGroup.Field, null, "The player's foot on earth or sand, out in an open region.");
        Add("foot_grass", SoundGroup.Field, null, "The player's foot in grass, out in an open region.");
        Add("foot_hard", SoundGroup.Field, null, "The player's foot on stone, out in an open region.");
        Add("hoof_soft", SoundGroup.Field, null, "A hoof of the mount's on earth or grass.");
        Add("hoof_hard", SoundGroup.Field, null, "A hoof of the mount's on stone.");
        Add("door_open", SoundGroup.Field, "SEQ_SE_DP_DOOR_OPEN", "A door opens as the player steps up to it.");
        Add("door_close", SoundGroup.Field, "SEQ_SE_DP_DOOR_CLOSE2", "The door shuts behind the player who came out of it.");
        Add("door_slide", SoundGroup.Field, "SEQ_SE_DP_DOOR10", "Glass doors slide open (a Pokémon Center, a Mart).");
        Add("stairs", SoundGroup.Field, "SEQ_SE_DP_KAIDAN2", "Going up or down stairs, or through a way out that isn't a door.");
        Add("warp", SoundGroup.Field, "SEQ_SE_DP_TELE2", "A warp panel.");
        Add("exclaim", SoundGroup.Field, null, "The \"!\" over a trainer who has seen the player, or anyone a script surprises.");
        Add("surf", SoundGroup.Field, null, "A Pokémon is ridden out onto the water.");
        Add("dive", SoundGroup.Field, null, "Dive taken down under the sea, or back up from its floor: a plunge and a stream of bubbles (plan 21 · H5).");
        Add("bubbles", SoundGroup.Field, null, "A diver on the sea floor breathes out: three low bubbles, every 2.8 seconds (plan 21 · H5).");
        Add("grotto_enter", SoundGroup.Field, null, "Crawling into a Hidden Grotto or back out of it: branches pushed aside, a brush of leaves and a soft thud of earth (plan 22 · U11).");
        Add("grotto_rustle", SoundGroup.Field, null, "A Hidden Grotto near the player that may hold something: a quick rustle of leaves from its side, every 2.4 seconds while it is within five tiles (plan 22 · U11).");
        Add("bridge_walk", SoundGroup.Field, null, "A step on, along or off a plank bridge of Hoenn: a dry wooden knock and a short creak as the plank gives (Emerald's SE_BRIDGE_WALK; plan 21 · H6, part c).");
        Add("crossing_horn", SoundGroup.Field, null, "A ship or a ferry leaves for another region: two long, low blasts of its horn over the engine's throb, as the crossing's dark begins (plan 18 · W5).");
        Add("crossing_engine", SoundGroup.Field, null, "A plane leaves for another region: its engines spool up from a low rumble to a steady roar as the crossing's dark begins (plan 18 · W5).");
        Add("save", SoundGroup.Field, "SEQ_SE_DP_SAVE", "The game is saved.");
        Add("pc_on", SoundGroup.Field, "SEQ_SE_DP_PC_LOGIN", "A PC is switched on.");
        Add("pc_off", SoundGroup.Field, "SEQ_SE_DP_PC_LOGOFF", "A PC is switched off.");
        Add("vs_seeker", SoundGroup.Field, "SE_DP_VS_SEEKER_BEEP_sseq", "The Vs. Seeker is used: it searches for trainers who want a rematch.");
        Add("phone_ring", SoundGroup.Field, "SEQ_SE_GS_PHONE0", "The Pokégear's phone rings, or a call is placed (plan 20 · J3).");
        Add("phone_registered", SoundGroup.Field, "SEQ_ME_POKEGEAR_REGIST", "A number is registered in the Pokégear's phone (plan 20 · J3).");
        Add("heal", SoundGroup.Field, "SEQ_SE_DP_KAIFUKU", "A medicine used from the bag, HP restored in battle.");
        Add("levelup", SoundGroup.Menu, null, "A Pokédex completed, an evolution done: a bright arpeggio.");
        Add("bike_bell", SoundGroup.Field, "SEQ_SE_DP_JITENSYA", "Getting on the Bicycle (waits for the Bicycle, plan 02 · S2).");
        Add("gear", SoundGroup.Field, "SEQ_SE_DP_GEAR", "The Bicycle's gear changes (waits for the Bicycle, plan 02 · S2).");
        Add("boulder", SoundGroup.Field, null, "A boulder pushed with Strength (waits for plan 02 · S2).");
        Add("rock_smash", SoundGroup.Field, null, "A rock broken with Rock Smash (waits for plan 02 · S2).");
        Add("cut", SoundGroup.Field, "SEQ_SE_DP_FW015", "A tree cut down with Cut (waits for plan 02 · S2).");
        Add("fish_cast", SoundGroup.Field, null, "A rod cast (waits for fishing).");
        Add("fish_bite", SoundGroup.Field, "SEQ_SE_DP_FW104", "Something bites (waits for fishing).");
        Add("fish_reel", SoundGroup.Field, null, "The line reeled in (waits for fishing).");
        Add("shutter", SoundGroup.Menu, null, "The screenshot key takes a picture (plan 12 · Q16).");
        Add("poketch", SoundGroup.Field, "SEQ_SE_DP_POKETCH_003", "A Pokétch button (waits for the Pokétch).");
        Add("poketch_count", SoundGroup.Field, "SEQ_SE_DP_POKETCH_010", "The Pokétch's Counter counts one more.");
        Add("poketch_beep", SoundGroup.Field, "SEQ_SE_DP_BEEP", "The Pokétch's short beep for a button that can't be used now (the roulette or the kitchen timer at the wrong moment), and the link searcher done.");
        Add("coin_flip", SoundGroup.Field, "SEQ_SE_DP_DENSI09", "The Pokétch's coin is tossed.");
        Add("coin_land", SoundGroup.Field, "SEQ_SE_DP_DENSI10", "The Pokétch's coin lands.");
        Add("roulette_spin", SoundGroup.Field, "SEQ_SE_DP_POKETCH_011", "The Pokétch's roulette comes to rest.");
        Add("timer_alarm", SoundGroup.Field, "SEQ_SE_DP_DENSI11", "The Pokétch's kitchen timer runs out.");
        Add("dowsing_ping", SoundGroup.Field, "SEQ_SE_DP_POKETCH_009", "The Dowsing Machine's touch: a ring spreading over the screen.");
        Add("lift", SoundGroup.Field, "SEQ_SE_DP_ELEBETA", "A platform of the Canalave Gym sets off with the player on it.");
        Add("lift_stop", SoundGroup.Field, "SEQ_SE_DP_KI_GASYAN", "The platform comes to its end and locks in place.");
        Add("snowball", SoundGroup.Field, "SEQ_SE_DP_FW291", "A snowball of the Snowpoint Gym bursts as the player slides into it.");
        Add("gears", SoundGroup.Field, "SEQ_SE_DP_GAGAGA", "The Sunyshore Gym's gears grind round as the player steps on a button.");
        Add("thunder", SoundGroup.Field, "SEQ_SE_DP_T_KAMI2", "Thunder cracking close, just after a storm's lightning (two strikes of three).");
        Add("thunder_rumble", SoundGroup.Field, "SEQ_SE_DP_T_KAMI", "Thunder rolling from further off, a second after the lightning (one strike of three).");
        Add("effect_burst", SoundGroup.Field, null, "A story's scene throws out a burst of light (`effect burst`): the explosion at Lake Valor, a Pokémon of legend appearing.");
        Add("effect_beam", SoundGroup.Field, null, "A column of light stands on a tile (`effect beam`): the lake guardians' machines.");
        Add("effect_rift", SoundGroup.Field, null, "A rift tears open in the air (`effect rift`): Spear Pillar.");
        Add("effect_shadow", SoundGroup.Field, null, "A great shadow sweeps over the ground (`effect shadow`): Giratina's, in the Distortion World.");
        Add("effect_ripple", SoundGroup.Field, null, "The picture wavers (`effect ripple`): a weight in the air at Spear Pillar, an explosion felt far off.");
        Add("effect_sparkles", SoundGroup.Field, null, "Points of light rise round a tile (`effect sparkles`): the lake guardians set free and appearing.");
        Add("effect_geyser", SoundGroup.Field, null, "A column of water heaves up out of a tile (`effect geyser`, plan 29 · LS10): Kyogre rising from its pool.");
        Add("effect_eruption", SoundGroup.Field, null, "A column of magma heaves up out of a tile (`effect eruption`): Groudon rising from the magma.");
        Add("effect_stair", SoundGroup.Field, null, "A stair of light climbs away from a tile (`effect stair`): the Azure Flute played on Spear Pillar.");
        Add("effect_petals", SoundGroup.Field, null, "Petals are blown up round a tile (`effect petals`): Shaymin among the flowers.");
        Add("effect_mist", SoundGroup.Field, null, "A dark mist gathers low round a tile (`effect mist`): Darkrai's dream.");
        Add("machine_ball", SoundGroup.Field, "SEQ_SE_DP_BOWA", "A Poké Ball is laid on a Pokémon Center's machine (`anim heal`): one to each Pokémon of the team.");
        Add("lift_hum", SoundGroup.Field, "SEQ_SE_DP_ELEBETA2", "A lift's car between floors (`anim elevator`): one hum to each round of its indicator's lights.");
        Add("lift_ding", SoundGroup.Field, "SEQ_SE_DP_PINPON", "A lift arrives at its floor (`anim elevator`): two notes of a chime.");
        Add("varcolac_howl", SoundGroup.Field, null, "The vârcolac on the chapel's roof lifts its head to the moon over Cetatea Corbului (plan 46 · CP25).");
        Add("contest_appeal", SoundGroup.Field, null, "A Pokémon makes its appeal in a Hoenn contest (plan 21 · H11, part f): a rising run of chimes.");
        Add("contest_cheer", SoundGroup.Field, null, "The crowd of a Hoenn contest warms to an appeal: a burst of clapping and a whoop.");
        Add("contest_groan", SoundGroup.Field, null, "The crowd of a Hoenn contest cools: a falling murmur.");
        Add("contest_judge", SoundGroup.Field, null, "The judge of a Hoenn contest takes notice, or looks away: a short spoken \"hm!\".");
        Add("oar", SoundGroup.Field, null, "The salt cutter's oars go into the lake of Salina Ocnei and pull (plan 46 · CP22).");
        Add("tower_bell", SoundGroup.Field, null, "A bell of the delta's reed towers rings (plan 46 · CP19, Pavel's bell glide).");

        // ---- Battles
        Add("send_out", SoundGroup.Battle, "SEQ_SE_DP_BOWA4", "A ball opens and a Pokémon comes out.");
        Add("recall", SoundGroup.Battle, null, "A Pokémon is called back into its ball.");
        Add("shiny", SoundGroup.Battle, "SEQ_SE_DP_REAPOKE", "A shiny Pokémon sparkles as it comes out of its ball or appears (plan 09 · L1).");
        Add("run_away", SoundGroup.Battle, "SEQ_SE_DP_NIGERU", "Getting away from a wild Pokémon.");
        Add("ball_throw", SoundGroup.Battle, "SEQ_SE_DP_NAGERU", "A ball thrown.");
        Add("ball_shake", SoundGroup.Battle, "SEQ_SE_DP_KON", "Each wobble of a thrown ball.");
        Add("ball_click", SoundGroup.Battle, "SEQ_SE_DP_GETTING", "The ball clicks shut: caught.");
        Add("ball_break", SoundGroup.Battle, null, "The ball bursts open: the Pokémon broke free.");
        Add("ball_critical", SoundGroup.Battle, null, "A critical capture (plan 40 · GE5): the ball rattles in the air as it shuts, with a bright metal ring.");
        Add("live_dodge", SoundGroup.Battle, null, "A battle in real time (plan 49 · LB4): a Pokémon side-steps, with a short whoosh.");
        Add("live_ready", SoundGroup.Battle, null, "A battle in real time: a move of the player's Pokémon has come back.");
        Add("live_trainer_hit", SoundGroup.Battle, null, "A battle in real time: a wild Pokémon's move takes the player's trainer in.");
        Add("hit_normal", SoundGroup.Battle, "SEQ_SE_DP_KOUKA_M", "A hit lands.");
        Add("hit_super", SoundGroup.Battle, "SEQ_SE_DP_KOUKA_H", "A super-effective hit lands.");
        Add("hit_weak", SoundGroup.Battle, "SEQ_SE_DP_KOUKA_L", "A not very effective hit lands.");
        Add("stat_up", SoundGroup.Battle, null, "A stat rises.");
        Add("stat_down", SoundGroup.Battle, null, "A stat falls.");
        Add("status_poison", SoundGroup.Battle, null, "Poisoned, or badly poisoned.");
        Add("status_burn", SoundGroup.Battle, null, "Burned.");
        Add("status_paralysis", SoundGroup.Battle, null, "Paralysed.");
        Add("status_sleep", SoundGroup.Battle, null, "Fallen asleep.");
        Add("status_freeze", SoundGroup.Battle, null, "Frozen solid.");
        Add("status_confusion", SoundGroup.Battle, null, "Confused, and each turn it is confused.");
        Add("faint", SoundGroup.Battle, "SEQ_SE_DP_POKE_DEAD3", "A Pokémon faints.");
        Add("exp", SoundGroup.Battle, "SEQ_SE_DP_EXP", "The EXP bar fills.");
        Add("weather_rain", SoundGroup.Battle, null, "Rain begins over a battle, and each turn it goes on (plan 25 · Y1).");
        Add("weather_sun", SoundGroup.Battle, null, "The sunlight turns harsh over a battle, and each turn it stays strong.");
        Add("weather_sandstorm", SoundGroup.Battle, null, "A sandstorm kicks up over a battle, and each turn it rages.");
        Add("weather_hail", SoundGroup.Battle, null, "Hail begins over a battle, and each turn it goes on.");
        Add("weather_fog", SoundGroup.Battle, null, "A battle opens in deep fog, and each turn the fog stays.");
        Add("substitute_in", SoundGroup.Battle, null, "A Substitute's doll drops in front of its Pokémon.");
        Add("substitute_out", SoundGroup.Battle, null, "A Substitute's doll fades in a puff.");
        // The turn's moments (plan 25 · Y3): those of a condition play the condition's own sound
        Add("moment_infatuated", SoundGroup.Battle, null, "A Pokémon in love as it tries to move: hearts rising from it.");
        Add("moment_bag_item", SoundGroup.Battle, null, "An item from the bag used on a Pokémon on the field.");
        Add("moment_escape_item", SoundGroup.Battle, null, "A Poké Doll or a Fluffy Tail gets the player away: a puff of smoke.");
        Add("moment_held_item", SoundGroup.Battle, null, "A held item goes off: Leftovers, a berry eaten, a Focus Sash, a Quick Claw.");
        Add("moment_happy", SoundGroup.Battle, null, "The Great Marsh's Pokémon as bait lands by it.");
        Add("moment_eating", SoundGroup.Battle, null, "The Great Marsh's Pokémon eating the bait.");
        Add("moment_angry", SoundGroup.Battle, null, "The Great Marsh's Pokémon as mud hits it.");
        Add("moment_curse", SoundGroup.Battle, null, "A curse takes its quarter at the turn's end.");
        Add("moment_nightmare", SoundGroup.Battle, null, "A nightmare takes its quarter from a sleeper at the turn's end.");
        Add("moment_leech_seed", SoundGroup.Battle, null, "Leech Seed saps a Pokémon's health for the place the seed was sown from.");
        Add("moment_ingrain", SoundGroup.Battle, null, "Roots draw up a sixteenth at the turn's end (Ingrain).");
        Add("moment_bind", SoundGroup.Battle, null, "Bind or Wrap tightens at the turn's end.");
        Add("moment_fire_spin", SoundGroup.Battle, null, "Fire Spin or Magma Storm whirls round a Pokémon at the turn's end.");
        Add("moment_clamp", SoundGroup.Battle, null, "Clamp snaps shut at the turn's end.");
        Add("moment_whirlpool", SoundGroup.Battle, null, "Whirlpool turns under a Pokémon at the turn's end.");
        Add("moment_sand_tomb", SoundGroup.Battle, null, "Sand Tomb draws a Pokémon down at the turn's end.");
        // The later mechanics' set pieces (plan 25 · Y14): SoundBank.Later.cs
        AddLaterSounds(Add);

        // ---- A move's launch, one per type (the hit's sound comes as it lands)
        foreach (var type in Enum.GetValues<PokemonType>())
            Add("move_" + type.ToString().ToLowerInvariant(), SoundGroup.Move, null, $"A {type} move sets off.");
        // ---- A move's own, as it sets off (plan 25 · Y6 on): SoundBank.Moves.cs
        AddMoveSounds(Add);
        return list;
    }

    private static float[] Make(string name)
    {
        SoundDesign d;
        switch (name)
        {
            // ---------------------------------------------------------------- menus
            case "cursor":
                // A short, round blip: a quarter-width pulse with a sine under it
                d = new SoundDesign(0.045f);
                d.Tone(0, 0.045f, Wave.Pulse, N(91), N(91), 0.5f, 0.05f, 2.2f, duty: 0.25f);
                d.Tone(0, 0.045f, Wave.Sine, N(79), N(79), 0.5f, 0.05f, 2f);
                return Finish(d.S, 0.32f);
            case "select":
                // Two notes a fifth apart, the second brighter: "yes"
                d = new SoundDesign(0.12f);
                d.Tone(0, 0.06f, Wave.Pulse, N(84), N(84), 0.5f, 0.04f, 1.6f, duty: 0.25f);
                d.Tone(0.045f, 0.075f, Wave.Pulse, N(91), N(91), 0.55f, 0.04f, 2f, duty: 0.25f);
                d.Tone(0.045f, 0.075f, Wave.Sine, N(79), N(79), 0.3f, 0.04f, 2f);
                return Finish(d.S, 0.38f);
            case "cancel":
                // The same two notes falling, softer: "back"
                d = new SoundDesign(0.12f);
                d.Tone(0, 0.06f, Wave.Triangle, N(81), N(81), 0.6f, 0.04f, 1.6f);
                d.Tone(0.05f, 0.07f, Wave.Triangle, N(74), N(74), 0.6f, 0.04f, 2f);
                d.Tone(0.05f, 0.07f, Wave.Pulse, N(74), N(74), 0.15f, 0.04f, 2f, duty: 0.5f);
                return Finish(d.S, 0.38f);
            case "error":
                // Two low buzzes, a little out of tune with each other
                d = new SoundDesign(0.2f);
                for (int k = 0; k < 2; k++)
                {
                    d.Tone(k * 0.1f, 0.08f, Wave.Pulse, 156f, 156f, 0.4f, 0.04f, 0.6f, duty: 0.4f);
                    d.Tone(k * 0.1f, 0.08f, Wave.Pulse, 166f, 166f, 0.4f, 0.04f, 0.6f, duty: 0.4f);
                }
                return Finish(d.S, 0.4f);
            case "menu_open":
                // A quick rising sweep with a swish of air
                d = new SoundDesign(0.11f);
                d.Tone(0, 0.11f, Wave.Triangle, N(72), N(86), 0.6f, 0.1f, 1.4f);
                d.Tone(0, 0.11f, Wave.Sine, N(84), N(96), 0.25f, 0.1f, 1.8f);
                d.Noise(0, 0.08f, Filter.Band, 2000f, 5000f, 0.25f, 1.2f, 0.2f, 1.5f);
                return Finish(d.S, 0.34f);
            case "menu_close":
                d = new SoundDesign(0.1f);
                d.Tone(0, 0.1f, Wave.Triangle, N(86), N(74), 0.6f, 0.05f, 1.6f);
                d.Noise(0, 0.07f, Filter.Band, 4500f, 1800f, 0.25f, 1.2f, 0.1f, 1.5f);
                return Finish(d.S, 0.32f);
            case "page":
                // A sheet flicked over: a band of noise sweeping down, and the paper's snap
                d = new SoundDesign(0.12f);
                d.Noise(0, 0.11f, Filter.Band, 4200f, 1600f, 0.8f, 1.1f, 0.25f, 1.6f);
                d.Noise(0.07f, 0.02f, Filter.Band, 3000f, 3000f, 0.5f, 2.5f, 0.1f, 2.5f);
                return Finish(d.S, 0.32f);
            case "text":
                // The lightest tick there is: it comes with every line
                d = new SoundDesign(0.035f);
                d.Tone(0, 0.035f, Wave.Sine, N(96), N(96), 0.6f, 0.05f, 3f);
                d.Tone(0, 0.035f, Wave.Triangle, N(84), N(84), 0.4f, 0.05f, 3f);
                return Finish(d.S, 0.3f);

            // ---------------------------------------------------------------- the field
            case "bump":
                // A soft, low thud: a sine whose pitch drops quickly, its second harmonic for small speakers
                d = new SoundDesign(0.14f, 7);
                d.Tone(0, 0.14f, Wave.Sine, 255f, 105f, 0.7f, 0.03f, 3f);
                d.Tone(0, 0.1f, Wave.Sine, 510f, 210f, 0.25f, 0.04f, 3f);
                d.Noise(0, 0.05f, Filter.Low, 1400f, 600f, 0.5f, 0.7f, 0.08f, 3f);
                return Finish(d.S, 0.42f);
            case "ledge":
                // Up and over (a springy rise), then the landing
                d = new SoundDesign(0.32f);
                d.Tone(0, 0.12f, Wave.Pulse, N(67), N(79), 0.4f, 0.05f, 1.2f, duty: 0.25f);
                d.Tone(0, 0.12f, Wave.Sine, N(55), N(67), 0.4f, 0.05f, 1.2f);
                d.Thump(0.2f, 0.11f, 180f, 90f, 0.6f, 0.6f);
                return Finish(d.S, 0.38f);
            case "grass":
                // Blades brushing past: two quick bursts of fluttering noise
                d = new SoundDesign(0.16f, 0x2545F491u);
                d.Noise(0, 0.09f, Filter.Band, 3400f, 2600f, 0.8f, 0.9f, 0.15f, 1.2f, 45f, 0.6f);
                d.Noise(0.06f, 0.1f, Filter.Band, 2400f, 1800f, 0.6f, 0.9f, 0.15f, 1.5f, 38f, 0.6f);
                return Finish(d.S, 0.32f);
            case "step_snow":
                // Packed snow: a dull crunch of many small breaks
                d = new SoundDesign(0.13f, 0x51A7u);
                d.Noise(0, 0.12f, Filter.Low, 2400f, 900f, 0.5f, 0.8f, 0.15f, 1.6f);
                d.Crackle(0, 0.08f, 9, 2600f, 0.6f);
                return Finish(d.S, 0.3f);
            case "step_puddle":
                d = new SoundDesign(0.18f, 0x9u);
                d.Noise(0, 0.12f, Filter.Band, 1900f, 700f, 0.8f, 1.2f, 0.05f, 2f);
                d.Bubbles(0.02f, 0.1f, 2, 500f, 800f, 0.4f);
                return Finish(d.S, 0.32f);
            case "step_shallows":
                // Wading: a softer wash than a puddle, lower and longer
                d = new SoundDesign(0.2f, 0x33u);
                d.Noise(0, 0.18f, Filter.Low, 1600f, 500f, 0.7f, 0.8f, 0.2f, 1.4f);
                d.Bubbles(0.04f, 0.12f, 2, 350f, 550f, 0.3f);
                return Finish(d.S, 0.3f);
            case "step_mud":
                // A squelch: low noise and a sagging tone
                d = new SoundDesign(0.17f, 0x77u);
                d.Noise(0, 0.15f, Filter.Low, 900f, 300f, 0.7f, 1.6f, 0.2f, 1.3f);
                d.Tone(0, 0.15f, Wave.Sine, 220f, 110f, 0.4f, 0.2f, 1.6f, vibratoHz: 22f, vibratoDepth: 0.06f);
                return Finish(d.S, 0.32f);
            case "foot_soft":
                // A heel and then the sole on trodden earth: a dull pat with a little grit in it
                d = new SoundDesign(0.12f, 0xF007u);
                d.Thump(0, 0.05f, 150f, 80f, 0.45f, 0.1f);
                d.Noise(0.004f, 0.07f, Filter.Low, 1500f, 500f, 0.30f, 0.7f, 0.1f, 1.8f);
                d.Crackle(0.01f, 0.06f, 5, 2200f, 0.14f);
                return Finish(d.S, 0.15f);
            case "foot_grass":
                // The same foot among blades that brush it
                d = new SoundDesign(0.15f, 0xF6A5u);
                d.Thump(0, 0.045f, 130f, 75f, 0.30f, 0.05f);
                d.Noise(0, 0.11f, Filter.Band, 3000f, 2000f, 0.34f, 0.8f, 0.2f, 1.5f, 38f, 0.5f);
                return Finish(d.S, 0.14f);
            case "foot_hard":
                // A shoe on stone: a small dry tap and its scuff
                d = new SoundDesign(0.11f, 0xF0DDu);
                d.Noise(0, 0.014f, Filter.Band, 1900f, 1500f, 0.7f, 2.2f, 0.05f, 2f);
                d.Thump(0, 0.035f, 240f, 130f, 0.35f, 0.25f);
                d.Noise(0.02f, 0.06f, Filter.Band, 2600f, 2000f, 0.14f, 1f, 0.2f, 1.5f);
                return Finish(d.S, 0.16f);
            case "hoof_soft":
                // A hoof on turf or earth: a deep round thud, the ground giving under it
                d = new SoundDesign(0.2f, 0x400Fu);
                d.Thump(0, 0.11f, 125f, 52f, 0.95f, 0.12f);
                d.Noise(0, 0.05f, Filter.Low, 900f, 350f, 0.45f, 0.8f, 0.05f, 2f);
                d.Crackle(0.02f, 0.1f, 6, 1500f, 0.12f);
                return Finish(d.S, 0.30f);
            case "hoof_hard":
                // A shod hoof on stone: the hollow clop, two woody tones over a knock, with a ring of iron
                d = new SoundDesign(0.18f, 0x401Du);
                d.Noise(0, 0.01f, Filter.Band, 2300f, 1800f, 0.7f, 2.5f, 0.05f, 2f);
                d.Tone(0, 0.07f, Wave.Sine, 760f, 640f, 0.55f, 0.02f, 2.4f);
                d.Tone(0, 0.055f, Wave.Triangle, 1240f, 1080f, 0.22f, 0.02f, 2.6f);
                d.Thump(0, 0.05f, 210f, 110f, 0.4f, 0.1f);
                d.Bell(0.002f, 0.1f, 2900f, 1.41f, 0.6f, 0.05f);
                return Finish(d.S, 0.26f);
            case "door_open":
                // The latch clicks, the door swings in on its hinges
                d = new SoundDesign(0.34f, 0xD0u);
                d.Noise(0, 0.018f, Filter.Band, 2800f, 2800f, 0.9f, 4f, 0.1f, 2f);
                d.Noise(0.035f, 0.015f, Filter.Band, 2200f, 2200f, 0.6f, 4f, 0.1f, 2f);
                d.Noise(0.04f, 0.28f, Filter.Low, 800f, 400f, 0.4f, 0.7f, 0.3f, 1.3f);
                d.Tone(0.05f, 0.18f, Wave.Triangle, 300f, 380f, 0.12f, 0.4f, 1f, vibratoHz: 18f, vibratoDepth: 0.03f);
                return Finish(d.S, 0.38f);
            case "door_close":
                // The swing, then the door meets its frame and the latch catches
                d = new SoundDesign(0.3f, 0xDCu);
                d.Noise(0, 0.14f, Filter.Low, 500f, 900f, 0.35f, 0.7f, 0.4f, 0.8f);
                d.Thump(0.13f, 0.15f, 150f, 70f, 0.8f, 0.4f);
                d.Noise(0.15f, 0.015f, Filter.Band, 2600f, 2600f, 0.5f, 4f, 0.1f, 2f);
                return Finish(d.S, 0.4f);
            case "door_slide":
                // Glass doors on their runners: a smooth breath of air rising and falling, a soft chime as they part
                d = new SoundDesign(0.45f, 0x5Du);
                d.Noise(0, 0.42f, Filter.Band, 1300f, 2400f, 0.7f, 0.8f, 0.35f, 1.2f);
                d.Tone(0, 0.42f, Wave.Sine, 110f, 140f, 0.12f, 0.3f, 1.2f);
                d.Bell(0.02f, 0.3f, N(88), 2f, 1.2f, 0.12f);
                return Finish(d.S, 0.34f);
            case "stairs":
                // Three quick footfalls, each a little further away
                d = new SoundDesign(0.32f, 0x5Eu);
                for (int k = 0; k < 3; k++) d.Thump(k * 0.09f, 0.08f, 200f - 25f * k, 110f - 10f * k, 0.8f - 0.15f * k, 0.7f);
                return Finish(d.S, 0.38f);
            case "warp":
                // A sweep upward through a shimmer of high notes, echoing
                d = new SoundDesign(0.75f);
                d.Tone(0, 0.45f, Wave.Sine, 300f, 2400f, 0.5f, 0.2f, 1f);
                d.Notes(0.04f, 0.05f, 0.22f, Wave.Sine, Pitches(84, 88, 91, 96, 100, 103), 0.3f, 0.05f, 2f);
                d.Echo(0.11f, 0.35f);
                return Finish(d.S, 0.36f);
            case "exclaim":
                // Bright and sudden: two tones a fifth apart struck together over a quick upward flick
                d = new SoundDesign(0.22f);
                d.Tone(0, 0.03f, Wave.Pulse, N(76), N(88), 0.4f, 0.1f, 1f, duty: 0.25f);
                d.Tone(0.025f, 0.19f, Wave.Pulse, N(88), N(88), 0.45f, 0.03f, 1.8f, duty: 0.25f);
                d.Tone(0.025f, 0.19f, Wave.Pulse, N(95), N(95), 0.3f, 0.03f, 2f, duty: 0.125f);
                return Finish(d.S, 0.4f);
            case "surf":
                // The Pokémon takes the water: a splash, a rush of spray, bubbles
                d = new SoundDesign(0.6f, 0x5u);
                d.Noise(0, 0.55f, Filter.Low, 3500f, 700f, 0.8f, 0.8f, 0.05f, 1.4f);
                d.Noise(0, 0.25f, Filter.Band, 2500f, 1200f, 0.4f, 1.2f, 0.02f, 2f);
                d.Thump(0, 0.12f, 160f, 70f, 0.4f, 0f);
                d.Bubbles(0.1f, 0.4f, 6, 350f, 900f, 0.25f);
                return Finish(d.S, 0.4f);
            case "dive":
                // Under the water: a deep gulp of a plunge, the rush closing over it, and bubbles streaming up after
                d = new SoundDesign(0.9f, 0xD17Eu);
                d.Thump(0, 0.2f, 120f, 45f, 0.6f, 0.2f);
                d.Noise(0, 0.45f, Filter.Low, 1800f, 300f, 0.7f, 0.8f, 0.02f, 1.6f);
                d.Bubbles(0.12f, 0.75f, 12, 280f, 1100f, 0.3f);
                return Finish(d.S, 0.4f);
            case "bubbles":
                // A breath let out under the water: a soft low rush and three bubbles a tenth of a second apart, as the
                // field shows them (FieldLife.Bubbles)
                d = new SoundDesign(0.42f, 0xB0BBu);
                d.Noise(0, 0.32f, Filter.Low, 650f, 240f, 0.18f, 0.8f, 0.15f, 1.5f);
                d.Bubble(0.02f, 330f, 0.5f);
                d.Bubble(0.12f, 410f, 0.42f);
                d.Bubble(0.22f, 290f, 0.36f);
                return Finish(d.S, 0.36f);
            case "grotto_enter":
                // Branches pushed aside: a long brush of leaves falling away, a twig's snap and a soft thud of earth under it
                d = new SoundDesign(0.55f, 0x6A07u);
                d.Noise(0, 0.42f, Filter.Band, 3200f, 1400f, 0.55f, 1.2f, 0.06f, 1.6f, flutterHz: 14f, flutterDepth: 0.6f);
                d.Noise(0.12f, 0.03f, Filter.Band, 2600f, 2000f, 0.6f, 3f, 0.004f, 2.5f);
                d.Thump(0.3f, 0.16f, 140f, 70f, 0.5f, 0.45f);
                return Finish(d.S, 0.32f);
            case "grotto_rustle":
                // A quick rustle of leaves, two shakes close together, hushed and high
                d = new SoundDesign(0.4f, 0x6A11u);
                d.Noise(0, 0.14f, Filter.Band, 4200f, 3000f, 0.5f, 1.4f, 0.02f, 1.8f, flutterHz: 22f, flutterDepth: 0.7f);
                d.Noise(0.17f, 0.18f, Filter.Band, 3800f, 2600f, 0.42f, 1.4f, 0.02f, 1.8f, flutterHz: 18f, flutterDepth: 0.7f);
                return Finish(d.S, 0.3f);
            case "bridge_walk":
                // A plank that gives: a dry knock of wood, a low thud under it and a short creak that falls away
                d = new SoundDesign(0.2f, 0xB21D6Eu);
                d.Thump(0, 0.1f, 210f, 95f, 0.7f, 0.5f);
                d.Noise(0, 0.04f, Filter.Band, 1500f, 900f, 0.8f, 0.9f, 0.05f, 2f);
                d.Tone(0.02f, 0.15f, Wave.Triangle, N(62), N(57), 0.18f, 0.08f, 2.2f);
                return Finish(d.S, 0.34f);
            case "crossing_horn":
                // A ship's horn: two long blasts, each a low saw and a fifth over it, gathering and dying, over the
                // engine's slow throb under the whole
                d = new SoundDesign(2.8f, 0x5A11u);
                d.Noise(0, 2.8f, Filter.Low, 180f, 140f, 0.35f, 0.8f, 0.3f, 1.2f, flutterHz: 5f, flutterDepth: 0.5f);
                d.Tone(0.05f, 1.05f, Wave.Saw, 98f, 96f, 0.5f, 0.12f, 1.2f, vibratoHz: 4f, vibratoDepth: 0.004f);
                d.Tone(0.05f, 1.05f, Wave.Saw, 147f, 144f, 0.28f, 0.12f, 1.2f, vibratoHz: 4f, vibratoDepth: 0.004f);
                d.Tone(1.4f, 1.3f, Wave.Saw, 98f, 94f, 0.5f, 0.12f, 1.6f, vibratoHz: 4f, vibratoDepth: 0.004f);
                d.Tone(1.4f, 1.3f, Wave.Saw, 147f, 141f, 0.28f, 0.12f, 1.6f, vibratoHz: 4f, vibratoDepth: 0.004f);
                return Finish(d.S, 0.42f);
            case "crossing_engine":
                // A plane's engines: a rumble that swells, and a whine climbing over it to a steady pitch
                d = new SoundDesign(2.8f, 0xE461u);
                d.Noise(0, 2.8f, Filter.Low, 200f, 700f, 0.7f, 0.8f, 0.6f, 1.2f, flutterHz: 9f, flutterDepth: 0.25f);
                d.Noise(0.2f, 2.6f, Filter.Band, 900f, 2600f, 0.25f, 2f, 0.9f, 1f);
                d.Tone(0.1f, 2.7f, Wave.Sine, 320f, 1100f, 0.16f, 1.2f, 0.9f, vibratoHz: 7f, vibratoDepth: 0.006f);
                return Finish(d.S, 0.4f);
            case "thunder":
                // A crack that splits into a long, falling roll
                d = new SoundDesign(2.6f, 0x7A11u);
                d.Noise(0, 0.12f, Filter.High, 2400f, 900f, 0.8f, 0.7f, 0.02f, 2f);
                d.Crackle(0, 0.25f, 40, 1800f, 0.5f);
                d.Noise(0.03f, 2.5f, Filter.Low, 900f, 90f, 0.9f, 0.8f, 0.02f, 1.6f, flutterHz: 6f, flutterDepth: 0.5f);
                d.Noise(0.05f, 2.3f, Filter.Band, 260f, 70f, 0.6f, 0.9f, 0.05f, 1.4f, flutterHz: 3.5f, flutterDepth: 0.6f);
                return Finish(d.S, 0.6f);
            case "thunder_rumble":
                // No crack: a low roll that swells and fades a long way off
                d = new SoundDesign(3.2f, 0x7A12u);
                d.Noise(0, 3.2f, Filter.Low, 420f, 80f, 0.9f, 0.8f, 0.25f, 1.3f, flutterHz: 4.5f, flutterDepth: 0.55f);
                d.Noise(0.2f, 2.8f, Filter.Band, 160f, 60f, 0.5f, 0.9f, 0.3f, 1.2f, flutterHz: 2.2f, flutterDepth: 0.6f);
                return Finish(d.S, 0.45f);
            case "effect_burst":
                // A blast of light: a rush of air thrown outward, a deep knock under it, and a shimmer ringing after
                d = new SoundDesign(0.8f, 0xB0B5u);
                d.Noise(0, 0.5f, Filter.High, 5200f, 1400f, 0.7f, 0.8f, 0.01f, 2f);
                d.Thump(0, 0.3f, 130f, 45f, 0.8f, 0.4f);
                d.Bell(0.03f, 0.7f, N(91), 3.01f, 2.2f, 0.25f, 2.2f);
                d.Bell(0.06f, 0.65f, N(98), 2.01f, 1.6f, 0.18f, 2.4f);
                return Finish(d.S, 0.4f);
            case "effect_beam":
                // A column of light standing: a hum rising and settling with a slow waver, air rushing up inside it
                d = new SoundDesign(0.9f, 0xBEA3u);
                d.Tone(0, 0.88f, Wave.Sine, 220f, 330f, 0.4f, 0.25f, 0.8f, vibratoHz: 6f, vibratoDepth: 0.02f);
                d.Tone(0, 0.88f, Wave.Sine, 440f, 660f, 0.18f, 0.3f, 0.8f, vibratoHz: 6f, vibratoDepth: 0.02f);
                d.Noise(0, 0.86f, Filter.Band, 1800f, 4200f, 0.25f, 1.4f, 0.3f, 1f);
                return Finish(d.S, 0.36f);
            case "effect_rift":
                // The air tearing: noise climbing through a narrow band in fits, over a low growl
                d = new SoundDesign(0.9f, 0x41F7u);
                d.Noise(0, 0.88f, Filter.Band, 300f, 2600f, 0.7f, 2.5f, 0.2f, 1.2f, flutterHz: 11f, flutterDepth: 0.6f);
                d.Tone(0, 0.88f, Wave.Saw, 55f, 48f, 0.18f, 0.2f, 1.2f, vibratoHz: 5f, vibratoDepth: 0.05f);
                d.Crackle(0.2f, 0.6f, 14, 3200f, 0.25f);
                return Finish(d.S, 0.38f);
            case "effect_shadow":
                // Something vast passing over: a low rush of air that swells and dies, a deep note under it
                d = new SoundDesign(0.9f, 0x5AD0u);
                d.Noise(0, 0.88f, Filter.Low, 300f, 900f, 0.8f, 0.9f, 0.45f, 1.4f, flutterHz: 3f, flutterDepth: 0.4f);
                d.Tone(0, 0.88f, Wave.Sine, 62f, 52f, 0.35f, 0.45f, 1.3f);
                return Finish(d.S, 0.38f);
            case "effect_ripple":
                // The world wavering: two soft tones a little apart, each wobbling against the other
                d = new SoundDesign(0.8f, 0x2199u);
                d.Tone(0, 0.78f, Wave.Sine, N(67), N(67), 0.35f, 0.2f, 1f, vibratoHz: 7f, vibratoDepth: 0.03f);
                d.Tone(0.04f, 0.74f, Wave.Sine, N(74), N(74) * 0.98f, 0.25f, 0.25f, 1f, vibratoHz: 5f, vibratoDepth: 0.04f);
                d.Tone(0, 0.6f, Wave.Triangle, N(55), N(55), 0.12f, 0.3f, 1.2f, vibratoHz: 7f, vibratoDepth: 0.03f);
                return Finish(d.S, 0.36f);
            case "effect_sparkles":
                // Points of light: high bells struck here and there, rising, ringing out
                d = new SoundDesign(0.85f, 0x5BA2u);
                d.Bell(0, 0.4f, N(96), 3f, 1.4f, 0.3f);
                d.Bell(0.09f, 0.4f, N(100), 3f, 1.4f, 0.26f);
                d.Bell(0.2f, 0.4f, N(103), 3f, 1.4f, 0.28f);
                d.Bell(0.28f, 0.4f, N(98), 3f, 1.4f, 0.22f);
                d.Bell(0.38f, 0.4f, N(108), 3f, 1.4f, 0.24f);
                d.Bell(0.45f, 0.38f, N(105), 3f, 1.4f, 0.2f);
                return Finish(d.S, 0.36f);
            case "oar":
                // Wood knocking on its pin, a blade let into still water and drawn through it, drops off its end; the hall answers
                d = new SoundDesign(0.95f, 0x0A25u);
                d.Tone(0f, 0.05f, Wave.Triangle, 260f, 170f, 0.30f, 0.03f, 2f);
                d.Noise(0.05f, 0.40f, Filter.Band, 620f, 1150f, 0.34f, 1.3f, 0.25f, 1.4f);
                d.Tone(0.52f, 0.05f, Wave.Sine, 980f, 1420f, 0.13f, 0.05f, 2f);
                d.Tone(0.64f, 0.05f, Wave.Sine, 1180f, 1640f, 0.09f, 0.05f, 2f);
                d.Echo(0.17f, 0.30f);
                return Finish(d.S, 0.30f);
            case "tower_bell":
                // A brass bell in the open air, struck once and left to hum, a second stroke of its clapper under it
                d = new SoundDesign(2.2f, 0x7B31u);
                d.Noise(0, 0.03f, Filter.High, 3000f, 5000f, 0.16f);
                d.Bell(0, 2.1f, N(74), 2.76f, 2.2f, 0.5f, 2.2f);
                d.Bell(0, 1.5f, N(62), 1.5f, 0.9f, 0.3f, 1.8f);
                d.Bell(0.004f, 0.7f, N(93), 2.1f, 1.2f, 0.12f);
                d.Bell(0.62f, 1.4f, N(74), 2.76f, 1.5f, 0.2f, 2.2f);
                return Finish(d.S, 0.4f);
            case "effect_geyser":
                // Water heaving up: a deep surge of noise swelling out of a low thump, spray hissing as it falls
                d = new SoundDesign(0.95f, 0x6E15u);
                d.Thump(0, 0.35f, 90f, 40f, 0.7f, 0.5f);
                d.Noise(0, 0.75f, Filter.Low, 500f, 1500f, 0.8f, 0.9f, 0.15f, 1.3f, flutterHz: 5f, flutterDepth: 0.35f);
                d.Noise(0.5f, 0.42f, Filter.High, 3600f, 2000f, 0.4f, 0.8f, 0.05f, 1.6f);
                return Finish(d.S, 0.4f);
            case "effect_eruption":
                // Magma heaving up: a deeper surge with a rumble under it, crackling embers as it falls
                d = new SoundDesign(0.95f, 0xE7A1u);
                d.Thump(0, 0.4f, 70f, 32f, 0.8f, 0.5f);
                d.Noise(0, 0.75f, Filter.Low, 300f, 800f, 0.85f, 0.9f, 0.15f, 1.3f, flutterHz: 7f, flutterDepth: 0.45f);
                d.Crackle(0.5f, 0.42f, 26, 2400f, 0.35f);
                return Finish(d.S, 0.4f);
            case "effect_stair":
                // A stair of light: a bright tone climbing a step at a time, a shimmer on each step
                d = new SoundDesign(0.98f, 0x57A1u);
                for (int i = 0; i < 8; i++)
                    d.Bell(i * 0.06f, 0.5f, N(76 + 2 * i + (i > 3 ? 1 : 0)), 2.01f, 1.6f, 0.2f);
                d.Tone(0, 0.95f, Wave.Sine, 330f, 660f, 0.15f, 0.3f, 0.6f, vibratoHz: 5f, vibratoDepth: 0.015f);
                return Finish(d.S, 0.36f);
            case "effect_petals":
                // Petals blown up: a soft breath of air and a few light chimes, low and close
                d = new SoundDesign(0.95f, 0x9E7Au);
                d.Noise(0, 0.85f, Filter.Band, 1600f, 2600f, 0.35f, 1.2f, 0.2f, 1.2f, flutterHz: 4f, flutterDepth: 0.5f);
                d.Bell(0.1f, 0.4f, N(88), 2f, 1.2f, 0.16f);
                d.Bell(0.3f, 0.4f, N(91), 2f, 1.2f, 0.14f);
                d.Bell(0.5f, 0.4f, N(86), 2f, 1.2f, 0.12f);
                return Finish(d.S, 0.34f);
            case "effect_mist":
                // A dark mist gathering: a low breath of noise, slow to swell, with a hollow note wavering under it
                d = new SoundDesign(0.98f, 0x0D15u);
                d.Noise(0, 0.95f, Filter.Low, 380f, 260f, 0.6f, 0.8f, 0.5f, 1.2f, flutterHz: 2f, flutterDepth: 0.4f);
                d.Tone(0, 0.95f, Wave.Triangle, N(43), N(42), 0.2f, 0.5f, 1f, vibratoHz: 3f, vibratoDepth: 0.03f);
                return Finish(d.S, 0.36f);
            case "machine_ball":
                // A ball set down in its socket: a soft pop of air and a small round note under it
                d = new SoundDesign(0.2f, 0x0BA1u);
                d.Noise(0, 0.03f, Filter.Band, 1400f, 900f, 0.5f, 1.4f, 0.1f, 2.5f);
                d.Tone(0, 0.16f, Wave.Sine, N(79), N(76), 0.5f, 0.03f, 2.4f);
                d.Tone(0.01f, 0.12f, Wave.Triangle, N(91), N(88), 0.14f, 0.03f, 2.6f);
                return Finish(d.S, 0.34f);
            case "lift_hum":
                // A car between floors: half a second of a motor's even hum, swelling a little and easing, with the
                // faint rattle of its cables, made to follow itself round after round
                d = new SoundDesign(0.5f, 0x11F2u);
                d.Tone(0, 0.5f, Wave.Triangle, 92f, 96f, 0.42f, 0.3f, 0.7f, vibratoHz: 16f, vibratoDepth: 0.03f);
                d.Tone(0, 0.5f, Wave.Sine, 184f, 192f, 0.16f, 0.3f, 0.7f);
                d.Noise(0, 0.48f, Filter.Band, 700f, 760f, 0.14f, 1f, 0.3f, 0.8f, 22f, 0.35f);
                return Finish(d.S, 0.32f);
            case "lift_ding":
                // The floor reached: two notes of a chime, the second a third below the first
                d = new SoundDesign(0.62f);
                d.Bell(0, 0.34f, N(88), 2f, 1.3f, 0.4f);
                d.Bell(0.16f, 0.46f, N(84), 2f, 1.3f, 0.42f);
                return Finish(d.S, 0.36f);
            case "varcolac_howl":
                // A howl from far off: one hollow voice climbing, held with a waver and let fall, its echo off the crag
                d = new SoundDesign(0.98f, 0xA7C0u);
                d.Tone(0f, 0.22f, Wave.Triangle, 236f, 452f, 0.26f, 0.35f, 0.4f);
                d.Tone(0.2f, 0.6f, Wave.Triangle, 452f, 372f, 0.3f, 0.06f, 1.1f, 0.5f, 5.4f, 0.014f);
                d.Tone(0.2f, 0.6f, Wave.Sine, 906f, 742f, 0.07f, 0.1f, 1.4f, 0.5f, 5.4f, 0.014f);
                d.Noise(0f, 0.8f, Filter.Band, 520f, 760f, 0.05f, 1.6f, 0.3f, 1.2f);
                d.Echo(0.13f, 0.28f);
                return Finish(d.S, 0.34f);
            case "contest_appeal":
                // A rising run of four bell notes over a shimmer: the appeal made
                d = new SoundDesign(0.7f, 0xC0A1u);
                d.Bell(0, 0.3f, N(84), 3f, 1.1f, 0.3f);
                d.Bell(0.07f, 0.3f, N(88), 3f, 1.1f, 0.3f);
                d.Bell(0.14f, 0.3f, N(91), 3f, 1.1f, 0.3f);
                d.Bell(0.21f, 0.45f, N(96), 3f, 1.1f, 0.34f);
                d.Noise(0.05f, 0.5f, Filter.High, 6000f, 9000f, 0.06f, 0.7f, 0.1f, 2f);
                return Finish(d.S, 0.34f);
            case "contest_cheer":
                // A crowd's applause: a bed of soft noise clapping irregularly, a whoop gliding up over it
                d = new SoundDesign(0.98f, 0xC0A2u);
                d.Noise(0, 0.94f, Filter.Band, 1800f, 1500f, 0.22f, 0.9f, 0.1f, 1.6f, 13f, 0.6f);
                d.Crackle(0, 0.86f, 30, 2400f, 0.32f);
                d.Tone(0.12f, 0.42f, Wave.Triangle, 520f, 980f, 0.18f, 0.08f, 1.6f, 0.5f, 6f, 0.02f);
                return Finish(d.S, 0.4f);
            case "contest_groan":
                // The crowd let down: a low murmur sliding downward
                d = new SoundDesign(0.8f, 0xC0A3u);
                d.Noise(0, 0.75f, Filter.Band, 700f, 380f, 0.3f, 1.2f, 0.12f, 1.4f, 5f, 0.4f);
                d.Tone(0.04f, 0.6f, Wave.Triangle, 230f, 150f, 0.18f, 0.1f, 1.5f, 0.5f, 4f, 0.03f);
                return Finish(d.S, 0.32f);
            case "contest_judge":
                // A short spoken "hm!": a voiced buzz through two formants, the pitch falling a little
                d = new SoundDesign(0.32f, 0xC0A4u);
                d.Tone(0, 0.26f, Wave.Pulse, 170f, 140f, 0.2f, 0.03f, 1.8f, 0.3f);
                d.Noise(0, 0.26f, Filter.Band, 600f, 520f, 0.12f, 4f, 0.03f, 1.8f);
                d.Tone(0, 0.26f, Wave.Sine, 340f, 280f, 0.16f, 0.03f, 1.8f);
                return Finish(d.S, 0.3f);
            case "save":
                // A soft chime of three bells: written and kept
                d = new SoundDesign(0.75f);
                d.Bell(0, 0.5f, N(76), 2f, 1.5f, 0.4f);
                d.Bell(0.12f, 0.5f, N(83), 2f, 1.5f, 0.4f);
                d.Bell(0.24f, 0.5f, N(88), 2f, 1.8f, 0.45f);
                return Finish(d.S, 0.36f);
            case "pc_on":
                // It boots: a hum, then four notes climbing in square waves
                d = new SoundDesign(0.42f);
                d.Tone(0, 0.4f, Wave.Sine, 120f, 120f, 0.15f, 0.2f, 1f);
                d.Notes(0.04f, 0.06f, 0.09f, Wave.Pulse, Pitches(72, 79, 84, 88), 0.35f, 0.05f, 1.4f, 0.25f);
                return Finish(d.S, 0.36f);
            case "vs_seeker":
                // A radar's sweep: three quick pulses rising, then a long ping that fades
                d = new SoundDesign(0.9f);
                d.Notes(0, 0.07f, 0.06f, Wave.Pulse, Pitches(84, 88, 91), 0.32f, 0.03f, 1.6f, 0.25f);
                d.Bell(0.26f, 0.6f, N(96), 2f, 1.2f, 0.35f);
                return Finish(d.S, 0.34f);
            case "phone_ring":
                // The Pokégear rings: two short trills of a high pulse, a breath apart
                d = new SoundDesign(0.9f);
                d.Notes(0, 0.045f, 0.04f, Wave.Pulse, Pitches(88, 91, 88, 91, 88, 91), 0.3f, 0.01f, 1.2f, 0.25f);
                d.Notes(0.5f, 0.045f, 0.04f, Wave.Pulse, Pitches(88, 91, 88, 91, 88, 91), 0.3f, 0.01f, 1.2f, 0.25f);
                return Finish(d.S, 0.32f);
            case "phone_registered":
                // A number registered: a bright little rise and a bell
                d = new SoundDesign(0.7f);
                d.Notes(0, 0.08f, 0.07f, Wave.Pulse, Pitches(79, 84, 88), 0.3f, 0.02f, 1.4f, 0.25f);
                d.Bell(0.26f, 0.4f, N(91), 2.2f, 1f, 0.3f);
                return Finish(d.S, 0.34f);
            case "pc_off":
                d = new SoundDesign(0.36f);
                d.Notes(0, 0.06f, 0.09f, Wave.Pulse, Pitches(88, 84, 79), 0.35f, 0.05f, 1.4f, 0.25f);
                d.Tone(0.15f, 0.2f, Wave.Sine, 600f, 120f, 0.25f, 0.05f, 1.5f);
                return Finish(d.S, 0.34f);
            case "heal":
                // A shimmer climbing upward
                d = new SoundDesign(0.62f);
                d.Notes(0, 0.06f, 0.3f, Wave.Sine, Pitches(72, 76, 79, 84, 88), 0.4f, 0.05f, 2f);
                d.Bell(0.24f, 0.36f, N(96), 3f, 1f, 0.2f);
                return Finish(d.S, 0.4f);
            case "levelup":
                d = new SoundDesign(0.5f);
                d.Notes(0, 0.07f, 0.2f, Wave.Pulse, Pitches(72, 76, 79), 0.35f, 0.04f, 1.8f, 0.25f);
                d.Tone(0.21f, 0.29f, Wave.Pulse, N(84), N(84), 0.4f, 0.03f, 1.6f, duty: 0.25f);
                d.Bell(0.21f, 0.29f, N(84), 2f, 1f, 0.25f);
                return Finish(d.S, 0.42f);
            case "bike_bell":
                // Ring-ring: two strikes of a small bright bell
                d = new SoundDesign(0.55f);
                d.Bell(0, 0.3f, 2400f, 1.414f, 3f, 0.5f, 3f);
                d.Bell(0.13f, 0.42f, 2400f, 1.414f, 3f, 0.5f, 3f);
                return Finish(d.S, 0.36f);
            case "gear":
                // A lever's two clicks and the chain taking up
                d = new SoundDesign(0.18f, 0x6Eu);
                d.Noise(0, 0.015f, Filter.Band, 3200f, 3200f, 0.9f, 5f, 0.1f, 2f);
                d.Noise(0.06f, 0.015f, Filter.Band, 2600f, 2600f, 0.8f, 5f, 0.1f, 2f);
                d.Crackle(0.08f, 0.09f, 6, 1800f, 0.35f, even: true);
                return Finish(d.S, 0.34f);
            case "lift":
                // A motor winding up under a steel deck: a low hum that rises and a rattle of the cables
                d = new SoundDesign(0.7f, 0x11Fu);
                d.Tone(0, 0.68f, Wave.Triangle, 70f, 120f, 0.45f, 0.12f, 1.2f, vibratoHz: 24f, vibratoDepth: 0.04f);
                d.Tone(0, 0.68f, Wave.Sine, 140f, 240f, 0.2f, 0.12f, 1.4f);
                d.Noise(0, 0.66f, Filter.Band, 600f, 900f, 0.3f, 0.9f, 0.1f, 1.2f, 30f, 0.4f);
                return Finish(d.S, 0.36f);
            case "lift_stop":
                // Steel meets steel: a heavy clank and the catch dropping into place
                d = new SoundDesign(0.4f, 0x5A5u);
                d.Thump(0, 0.18f, 180f, 80f, 0.8f, 0.5f);
                d.Noise(0, 0.03f, Filter.Band, 3000f, 2400f, 0.7f, 4f, 0.05f, 2f);
                d.Bell(0.01f, 0.3f, 820f, 2.76f, 2.5f, 0.18f, 6f);
                d.Noise(0.12f, 0.015f, Filter.Band, 2600f, 2600f, 0.5f, 4f, 0.1f, 2f);
                return Finish(d.S, 0.4f);
            case "gears":
                // Great gears grinding round: a motor's low drone, the teeth catching one after another in an even
                // ratchet, and a ring of steel on steel over it
                d = new SoundDesign(0.62f, 0x6EA2u);
                d.Tone(0, 0.6f, Wave.Triangle, 56f, 64f, 0.4f, 0.06f, 1.4f, vibratoHz: 18f, vibratoDepth: 0.05f);
                d.Noise(0, 0.6f, Filter.Low, 420f, 300f, 0.45f, 1.1f, 0.05f, 1.2f, 18f, 0.6f);
                d.Crackle(0.02f, 0.54f, 10, 1500f, 0.5f, even: true);
                d.Crackle(0.05f, 0.54f, 10, 2600f, 0.25f, even: true);
                d.Bell(0.02f, 0.5f, 410f, 2.41f, 1.2f, 0.06f, 3f);
                return Finish(d.S, 0.38f);
            case "snowball":
                // Packed snow bursting: a soft muffled thud, a crunch that falls away, and icy bits pattering down
                d = new SoundDesign(0.5f, 0x5B0u);
                d.Thump(0, 0.14f, 120f, 60f, 0.6f, 0.3f);
                d.Noise(0, 0.22f, Filter.Band, 2600f, 700f, 0.8f, 1.1f, 0.005f, 2.2f);
                d.Noise(0.02f, 0.3f, Filter.Low, 1800f, 500f, 0.35f, 0.8f, 0.02f, 1.6f, 22f, 0.5f);
                d.Crackle(0.1f, 0.32f, 10, 3200f, 0.25f);
                return Finish(d.S, 0.4f);
            case "boulder":
                // A great weight dragged over stone: a rumble with a grinding stutter
                d = new SoundDesign(0.6f, 0xB0u);
                d.Noise(0, 0.58f, Filter.Low, 320f, 220f, 1f, 1.2f, 0.15f, 0.9f, 16f, 0.5f);
                d.Tone(0, 0.55f, Wave.Sine, 62f, 52f, 0.4f, 0.15f, 1f);
                d.Crackle(0.05f, 0.45f, 10, 900f, 0.2f);
                return Finish(d.S, 0.45f);
            case "rock_smash":
                // The rock cracks and falls in pieces
                d = new SoundDesign(0.5f, 0x5Au);
                d.Noise(0, 0.12f, Filter.Low, 4000f, 900f, 0.9f, 0.9f, 0.01f, 2.5f);
                d.Thump(0, 0.2f, 140f, 50f, 0.8f, 0.8f);
                d.Crackle(0.08f, 0.35f, 14, 2200f, 0.4f);
                return Finish(d.S, 0.46f);
            case "cut":
                // A blade's swish, then leaves falling
                d = new SoundDesign(0.35f, 0xC0u);
                d.Noise(0, 0.13f, Filter.Band, 1200f, 5200f, 0.9f, 2f, 0.6f, 1.5f);
                d.Noise(0.12f, 0.22f, Filter.Band, 3000f, 2200f, 0.35f, 0.9f, 0.2f, 1.5f, 34f, 0.6f);
                return Finish(d.S, 0.38f);
            case "fish_cast":
                // The rod's whip, and the lure dropping in
                d = new SoundDesign(0.45f, 0xF1u);
                d.Noise(0, 0.16f, Filter.Band, 700f, 3600f, 0.8f, 1.6f, 0.5f, 1.5f);
                d.Tone(0.33f, 0.07f, Wave.Sine, 650f, 230f, 0.5f, 0.05f, 2f);
                d.Noise(0.33f, 0.08f, Filter.Band, 1600f, 800f, 0.3f, 1.4f, 0.05f, 2f);
                return Finish(d.S, 0.36f);
            case "fish_bite":
                // A tug on the line: an urgent pair of notes
                d = new SoundDesign(0.2f);
                d.Tone(0, 0.08f, Wave.Pulse, N(81), N(81), 0.5f, 0.04f, 1.2f, duty: 0.25f);
                d.Tone(0.09f, 0.11f, Wave.Pulse, N(86), N(86), 0.5f, 0.04f, 1.6f, duty: 0.25f);
                return Finish(d.S, 0.38f);
            case "fish_reel":
                // The reel's ratchet speeding up
                d = new SoundDesign(0.45f, 0xEEu);
                for (int k = 0; k < 14; k++)
                {
                    float at = 0.42f * (1f - MathF.Pow(1f - k / 14f, 1.4f));
                    d.Noise(at, 0.012f, Filter.Band, 2400f + 60f * k, 2400f + 60f * k, 0.8f, 4f, 0.1f, 2f);
                }
                return Finish(d.S, 0.34f);
            case "shutter":
                // A camera's shutter: the blade's snap open and its click shut a moment after
                d = new SoundDesign(0.18f, 0x5Bu);
                d.Noise(0, 0.025f, Filter.Band, 3800f, 2600f, 0.9f, 3f, 0.005f, 2.5f);
                d.Noise(0.07f, 0.03f, Filter.Band, 2600f, 1800f, 0.8f, 3f, 0.005f, 2.5f);
                d.Thump(0.07f, 0.05f, 420f, 180f, 0.3f, 0.3f);
                return Finish(d.S, 0.32f);
            case "poketch":
                // A digital chirp from the watch on the wrist
                d = new SoundDesign(0.12f);
                d.Tone(0, 0.05f, Wave.Pulse, N(96), N(96), 0.4f, 0.03f, 0.8f, duty: 0.5f);
                d.Tone(0.055f, 0.06f, Wave.Pulse, N(100), N(100), 0.4f, 0.03f, 1.2f, duty: 0.5f);
                return Finish(d.S, 0.3f);

            case "poketch_count":
                // A short click up, higher than the button's chirp
                d = new SoundDesign(0.08f);
                d.Tone(0, 0.05f, Wave.Pulse, N(103), N(103), 0.4f, 0.02f, 1.0f, duty: 0.25f);
                return Finish(d.S, 0.34f);
            case "poketch_beep":
                d = new SoundDesign(0.14f);
                d.Tone(0, 0.12f, Wave.Pulse, N(93), N(93), 0.4f, 0.02f, 0.6f, duty: 0.5f);
                return Finish(d.S, 0.3f);
            case "coin_flip":
                // A rising run of blips: the coin spinning up
                d = new SoundDesign(0.3f);
                d.Notes(0, 0.04f, 0.035f, Wave.Pulse, new[] { N(84), N(88), N(91), N(96), N(100), N(103) }, 0.35f, 0.02f, 1.2f, 0.25f);
                return Finish(d.S, 0.3f);
            case "coin_land":
                d = new SoundDesign(0.22f);
                d.Tone(0, 0.08f, Wave.Pulse, N(91), N(91), 0.4f, 0.02f, 1.0f, duty: 0.5f);
                d.Tone(0.09f, 0.12f, Wave.Pulse, N(96), N(96), 0.4f, 0.02f, 1.4f, duty: 0.5f);
                return Finish(d.S, 0.3f);
            case "roulette_spin":
                // A falling and rising whirr of blips
                d = new SoundDesign(0.4f);
                for (int k = 0; k < 10; k++) d.Tone(k * 0.035f, 0.03f, Wave.Pulse, N(88 + (k % 4) * 3), N(88 + (k % 4) * 3), 0.3f, 0.02f, 1.0f, duty: 0.25f);
                return Finish(d.S, 0.3f);
            case "timer_alarm":
                // Two bursts of quick beeps, as a kitchen timer rings
                d = new SoundDesign(0.9f);
                for (int burst = 0; burst < 2; burst++)
                    for (int k = 0; k < 4; k++) d.Tone(burst * 0.45f + k * 0.08f, 0.05f, Wave.Pulse, N(100), N(100), 0.4f, 0.02f, 0.8f, duty: 0.5f);
                return Finish(d.S, 0.35f);
            case "dowsing_ping":
                // A soft sonar ping, falling away
                d = new SoundDesign(0.5f);
                d.Tone(0, 0.45f, Wave.Sine, N(96), N(91), 0.5f, 0.01f, 2.4f);
                d.Tone(0, 0.2f, Wave.Pulse, N(96), N(96), 0.15f, 0.01f, 2.0f, duty: 0.5f);
                return Finish(d.S, 0.3f);
            // ---------------------------------------------------------------- battles
            case "send_out":
                // The ball pops open in a puff of light: a burst of air, a rising tone, a sparkle
                d = new SoundDesign(0.5f, 0xB0Au);
                d.Noise(0, 0.3f, Filter.Low, 2500f, 600f, 0.7f, 0.9f, 0.02f, 1.8f);
                d.Tone(0, 0.18f, Wave.Sine, 280f, 900f, 0.5f, 0.05f, 1.4f);
                d.Bell(0.08f, 0.38f, N(96), 2.01f, 1.4f, 0.18f);
                d.Bell(0.14f, 0.34f, N(100), 2.01f, 1.4f, 0.14f);
                return Finish(d.S, 0.45f);
            case "shiny":
                // A run of bright bell notes climbing and falling back, as the stars burst (plan 09 · L1)
                d = new SoundDesign(0.75f, 0x5A1u);
                d.Bell(0.00f, 0.42f, N(100), 2.01f, 1.6f, 0.16f);
                d.Bell(0.07f, 0.42f, N(104), 2.01f, 1.6f, 0.15f);
                d.Bell(0.14f, 0.42f, N(107), 2.01f, 1.6f, 0.14f);
                d.Bell(0.24f, 0.46f, N(112), 2.01f, 1.6f, 0.13f);
                d.Bell(0.34f, 0.38f, N(107), 2.01f, 1.4f, 0.09f);
                return Finish(d.S, 0.4f);
            case "recall":
                // A beam of red light drawing in: a falling zap
                d = new SoundDesign(0.38f, 0xEC);
                d.Tone(0, 0.36f, Wave.Sine, 1100f, 260f, 0.5f, 0.08f, 1.2f);
                d.Tone(0, 0.36f, Wave.Pulse, 550f, 130f, 0.15f, 0.08f, 1.2f, duty: 0.25f);
                d.Noise(0, 0.3f, Filter.Band, 2600f, 700f, 0.25f, 1.4f, 0.1f, 1.2f);
                return Finish(d.S, 0.4f);
            case "run_away":
                // Quick footsteps hurrying off
                d = new SoundDesign(0.5f, 0x2Bu);
                for (int k = 0; k < 5; k++) d.Thump(k * 0.08f, 0.06f, 260f, 150f, 0.8f - 0.13f * k, 0.8f);
                d.Noise(0, 0.45f, Filter.Band, 900f, 2000f, 0.15f, 0.8f, 0.3f, 1.2f);
                return Finish(d.S, 0.38f);
            case "ball_throw":
                // The ball flies: a whoosh that passes by, rising and falling
                d = new SoundDesign(0.32f, 0x7Au);
                d.Noise(0, 0.3f, Filter.Band, 600f, 2400f, 0.9f, 1.4f, 0.55f, 1.4f);
                d.Tone(0.05f, 0.25f, Wave.Sine, 800f, 1300f, 0.15f, 0.5f, 1.5f);
                return Finish(d.S, 0.4f);
            case "ball_shake":
                // A wooden knock as the ball rocks over, and a smaller one as it rocks back
                d = new SoundDesign(0.2f, 0x5Bu);
                d.Tone(0, 0.07f, Wave.Sine, 820f, 700f, 0.7f, 0.02f, 4f);
                d.Noise(0, 0.02f, Filter.Band, 1600f, 1600f, 0.5f, 3f, 0.1f, 2f);
                d.Tone(0.1f, 0.06f, Wave.Sine, 760f, 660f, 0.4f, 0.02f, 4f);
                return Finish(d.S, 0.42f);
            case "ball_click":
                // Caught: the catch locks with two metal clicks and a small ping
                d = new SoundDesign(0.32f, 0xC1u);
                d.Noise(0, 0.014f, Filter.Band, 3600f, 3600f, 0.9f, 6f, 0.1f, 2f);
                d.Noise(0.05f, 0.014f, Filter.Band, 3000f, 3000f, 0.9f, 6f, 0.1f, 2f);
                d.Bell(0.06f, 0.26f, N(91), 3.5f, 1.2f, 0.35f);
                return Finish(d.S, 0.4f);
            case "ball_break":
                // The ball bursts open: a pop of air and light
                d = new SoundDesign(0.38f, 0xBBu);
                d.Noise(0, 0.25f, Filter.Low, 3500f, 700f, 0.8f, 0.9f, 0.01f, 2.2f);
                d.Tone(0, 0.12f, Wave.Sine, 200f, 650f, 0.5f, 0.05f, 1.6f);
                d.Bell(0.04f, 0.3f, N(93), 2.01f, 1f, 0.15f);
                return Finish(d.S, 0.45f);
            case "ball_critical":
                // A critical capture: a rising whistle as the ball shuts, two quick metal rattles in the air and a bright ring
                d = new SoundDesign(0.62f, 0xC417u);
                d.Tone(0, 0.18f, Wave.Sine, 900f, 2200f, 0.22f, 0.4f, 1.6f);
                d.Noise(0.12f, 0.016f, Filter.Band, 4200f, 4200f, 0.8f, 6f, 0.1f, 2f);
                d.Tone(0.12f, 0.06f, Wave.Sine, 1500f, 1350f, 0.35f, 0.02f, 4f);
                d.Noise(0.25f, 0.016f, Filter.Band, 3900f, 3900f, 0.8f, 6f, 0.1f, 2f);
                d.Tone(0.25f, 0.06f, Wave.Sine, 1450f, 1300f, 0.32f, 0.02f, 4f);
                d.Bell(0.3f, 0.3f, N(100), 3.5f, 1.4f, 0.3f);
                d.Bell(0.34f, 0.26f, N(107), 3.5f, 1.4f, 0.18f);
                return Finish(d.S, 0.42f);
            case "live_dodge":
                // A body gone past: air rushing by, up and away, over a soft push of the feet
                d = new SoundDesign(0.26f, 0x1D0Du);
                d.Noise(0, 0.22f, Filter.Band, 700f, 2600f, 0.75f, 1.4f, 0.35f, 1.8f);
                d.Tone(0, 0.05f, Wave.Sine, 150f, 90f, 0.35f, 0.02f, 3f);
                return Finish(d.S, 0.3f);
            case "live_ready":
                // A tick and a small bright note: it can be told again
                d = new SoundDesign(0.16f, 0x4EADu);
                d.Noise(0, 0.01f, Filter.Band, 3800f, 3800f, 0.5f, 6f, 0.1f, 2f);
                d.Bell(0.005f, 0.15f, N(93), 2.01f, 0.8f, 0.3f);
                return Finish(d.S, 0.36f);
            case "live_trainer_hit":
                // A dull knock with the breath gone out of it: a person's, not a Pokémon's
                d = new SoundDesign(0.24f, 0x7A17u);
                d.Tone(0, 0.2f, Wave.Sine, 130f, 48f, 0.85f, 0.02f, 2f);
                d.Noise(0, 0.08f, Filter.Low, 1400f, 500f, 0.6f, 0.8f, 0.02f, 2.5f);
                d.Noise(0.06f, 0.14f, Filter.Band, 1100f, 700f, 0.25f, 1.2f, 0.2f, 2f);
                return Finish(d.S, 0.45f);
            case "hit_normal":
                // A blow: a low body dropping and a slap of noise
                d = new SoundDesign(0.17f, 0xA511E9B3u);
                d.Tone(0, 0.16f, Wave.Sine, 170f, 60f, 0.8f, 0.02f, 2.2f);
                d.Noise(0, 0.1f, Filter.Low, 2400f, 700f, 0.7f, 0.8f, 0.02f, 2.5f);
                return Finish(d.S, 0.5f);
            case "hit_super":
                // The same blow doubled and heavier, with a crunch: it hurt
                d = new SoundDesign(0.3f, 0x5E5Eu);
                d.Tone(0, 0.28f, Wave.Sine, 150f, 42f, 0.8f, 0.02f, 2f);
                d.Tone(0, 0.18f, Wave.Pulse, 240f, 90f, 0.25f, 0.02f, 2.5f, duty: 0.3f);
                d.Noise(0, 0.2f, Filter.Low, 4200f, 800f, 0.8f, 0.9f, 0.01f, 2.2f);
                d.Noise(0.05f, 0.14f, Filter.Low, 2600f, 600f, 0.6f, 0.9f, 0.02f, 2.5f);
                d.Crackle(0.01f, 0.08f, 6, 2800f, 0.3f);
                return Finish(d.S, 0.55f);
            case "hit_weak":
                // A glancing tap: higher, shorter, quieter
                d = new SoundDesign(0.1f, 0x1Eu);
                d.Tone(0, 0.09f, Wave.Sine, 260f, 160f, 0.6f, 0.03f, 2.5f);
                d.Noise(0, 0.05f, Filter.Low, 1000f, 600f, 0.3f, 0.7f, 0.05f, 3f);
                return Finish(d.S, 0.4f);
            case "stat_up":
                // Three sweeps upward, each starting higher than the last
                d = new SoundDesign(0.52f);
                for (int k = 0; k < 3; k++)
                    d.Tone(k * 0.11f, 0.16f, Wave.Triangle, 400f * (1f + 0.25f * k), 1200f * (1f + 0.25f * k), 0.5f, 0.15f, 1.4f);
                d.Bell(0.3f, 0.22f, N(98), 2f, 1f, 0.15f);
                return Finish(d.S, 0.38f);
            case "stat_down":
                // Three sweeps downward, each starting lower
                d = new SoundDesign(0.5f);
                for (int k = 0; k < 3; k++)
                    d.Tone(k * 0.11f, 0.16f, Wave.Triangle, 1300f * (1f - 0.18f * k), 420f * (1f - 0.18f * k), 0.5f, 0.15f, 1.4f);
                return Finish(d.S, 0.38f);
            case "status_poison":
                // A sickly bubbling
                d = new SoundDesign(0.55f, 0x9050u);
                d.Noise(0, 0.5f, Filter.Low, 600f, 400f, 0.3f, 2.5f, 0.2f, 1.2f, 11f, 0.5f);
                d.Bubbles(0, 0.45f, 8, 260f, 640f, 0.5f);
                return Finish(d.S, 0.4f);
            case "status_burn":
                // Flames catch: a whoosh with crackling
                d = new SoundDesign(0.55f, 0xB012u);
                d.Noise(0, 0.5f, Filter.Band, 600f, 1800f, 0.8f, 0.7f, 0.35f, 1.3f);
                d.Crackle(0.05f, 0.45f, 18, 2600f, 0.5f);
                return Finish(d.S, 0.42f);
            case "status_paralysis":
                // A stuttering buzz of static
                d = new SoundDesign(0.48f, 0x9A2Au);
                for (int k = 0; k < 4; k++)
                {
                    float at = k * 0.11f;
                    d.Tone(at, 0.07f, Wave.Pulse, 95f, 95f, 0.35f, 0.05f, 0.7f, duty: 0.3f);
                    d.Tone(at, 0.07f, Wave.Saw, 191f, 187f, 0.2f, 0.05f, 0.7f);
                    d.Noise(at, 0.07f, Filter.Band, 3800f, 3000f, 0.5f, 1.5f, 0.05f, 1f, 70f, 0.8f);
                }
                return Finish(d.S, 0.4f);
            case "status_sleep":
                // Drowsy notes falling, wavering
                d = new SoundDesign(0.75f);
                var fall = Pitches(76, 72, 69);
                for (int k = 0; k < fall.Length; k++)
                    d.Tone(k * 0.2f, 0.32f, Wave.Triangle, fall[k], fall[k] * 0.97f, 0.5f, 0.2f, 1.6f, vibratoHz: 5f, vibratoDepth: 0.02f);
                return Finish(d.S, 0.36f);
            case "status_freeze":
                // Ice forming: bright tinkles over a cold hiss
                d = new SoundDesign(0.6f, 0x1CEu);
                d.Noise(0, 0.55f, Filter.High, 6000f, 4500f, 0.25f, 0.7f, 0.2f, 1.4f);
                var tinkles = Pitches(100, 103, 98, 105, 101);
                for (int k = 0; k < tinkles.Length; k++) d.Bell(k * 0.07f, 0.3f, tinkles[k], 3.7f, 1.6f, 0.3f, 3f);
                return Finish(d.S, 0.38f);
            case "status_confusion":
                // Birds circling: a wobbling tone and two chirps
                d = new SoundDesign(0.6f);
                d.Tone(0, 0.55f, Wave.Sine, 620f, 560f, 0.45f, 0.15f, 1.2f, vibratoHz: 8f, vibratoDepth: 0.2f);
                d.Tone(0.12f, 0.08f, Wave.Sine, 2400f, 3200f, 0.25f, 0.1f, 2f);
                d.Tone(0.32f, 0.08f, Wave.Sine, 2600f, 3400f, 0.25f, 0.1f, 2f);
                return Finish(d.S, 0.36f);
            case "faint":
                // A long slide down, wavering, and a soft fall at the end
                d = new SoundDesign(0.9f, 0xFAu);
                d.Tone(0, 0.75f, Wave.Pulse, 620f, 90f, 0.35f, 0.02f, 0.9f, duty: 0.25f, vibratoHz: 9f, vibratoDepth: 0.025f);
                d.Tone(0, 0.75f, Wave.Triangle, 620f, 90f, 0.4f, 0.02f, 0.9f, vibratoHz: 9f, vibratoDepth: 0.025f);
                d.Thump(0.7f, 0.18f, 110f, 55f, 0.5f, 0.4f);
                return Finish(d.S, 0.42f);
            case "exp":
                // Points flowing in: a pulse climbing in small steps, as the bar fills
                d = new SoundDesign(0.75f);
                for (int k = 0; k < 16; k++)
                {
                    float f = N(64 + k);
                    d.Tone(k * 0.045f, 0.05f, Wave.Pulse, f, f, 0.35f * (0.6f + 0.4f * k / 15f), 0.15f, 0.8f, duty: 0.25f);
                }
                return Finish(d.S, 0.32f);

            // ---------------------------------------------------------------- the weather and the doll in battle (plan 25 · Y1)
            case "weather_rain":
                // A shower sweeping in: a hiss that swells and passes, and drops pattering on top
                d = new SoundDesign(0.95f, 0x2A1Du);
                d.Noise(0, 0.92f, Filter.Band, 2200f, 3400f, 0.5f, 0.6f, 0.35f, 1.1f);
                d.Noise(0.05f, 0.85f, Filter.Low, 900f, 600f, 0.25f, 0.7f, 0.3f, 1.2f);
                d.Crackle(0.08f, 0.75f, 34, 3600f, 0.35f);
                return Finish(d.S, 0.38f);
            case "weather_sun":
                // Heat coming on: a warm chord swelling up, and a shimmer of light over it
                d = new SoundDesign(0.95f);
                foreach (var f in Pitches(60, 67, 72, 76))
                    d.Tone(0, 0.9f, Wave.Triangle, f * 0.98f, f, 0.22f, 0.45f, 1.1f, vibratoHz: 4f, vibratoDepth: 0.006f);
                d.Bell(0.3f, 0.6f, N(96), 3.01f, 1.4f, 0.16f, 2.2f);
                d.Bell(0.42f, 0.5f, N(100), 2.01f, 1.2f, 0.12f, 2.4f);
                return Finish(d.S, 0.36f);
            case "weather_sandstorm":
                // A gust: low wind rising and falling, gusting, with grains hissing in it
                d = new SoundDesign(0.95f, 0x5A4Du);
                d.Noise(0, 0.92f, Filter.Band, 380f, 900f, 0.6f, 1.2f, 0.4f, 1.2f, flutterHz: 5f, flutterDepth: 0.45f);
                d.Noise(0.1f, 0.8f, Filter.High, 5200f, 4200f, 0.2f, 0.7f, 0.35f, 1.3f);
                d.Crackle(0.15f, 0.7f, 22, 5200f, 0.25f);
                return Finish(d.S, 0.4f);
            case "weather_hail":
                // Hard little stones: sharp ticks and a few ringing off the ground, over a cold hiss
                d = new SoundDesign(0.85f, 0x4A11u);
                d.Noise(0, 0.8f, Filter.High, 6500f, 5000f, 0.2f, 0.7f, 0.2f, 1.3f);
                d.Crackle(0.02f, 0.75f, 28, 4200f, 0.6f);
                var stones = Pitches(96, 99, 94, 101);
                for (int k = 0; k < stones.Length; k++) d.Bell(0.08f + k * 0.15f, 0.2f, stones[k], 3.7f, 1.2f, 0.18f, 3f);
                return Finish(d.S, 0.4f);
            case "weather_fog":
                // Air thick and still: a hollow, wavering hum under a soft breath
                d = new SoundDesign(0.95f, 0xF06u);
                d.Tone(0, 0.92f, Wave.Sine, 196f, 185f, 0.4f, 0.4f, 1f, vibratoHz: 1.5f, vibratoDepth: 0.01f);
                d.Tone(0, 0.92f, Wave.Sine, 294f, 277f, 0.22f, 0.45f, 1f, vibratoHz: 1.1f, vibratoDepth: 0.012f);
                d.Noise(0, 0.9f, Filter.Low, 500f, 300f, 0.35f, 0.8f, 0.4f, 1f, flutterHz: 1.2f, flutterDepth: 0.4f);
                return Finish(d.S, 0.34f);
            case "substitute_in":
                // A soft pop as the Pokémon goes, then the doll's plush landing
                d = new SoundDesign(0.55f);
                d.Tone(0, 0.12f, Wave.Sine, 320f, 760f, 0.45f, 0.1f, 2f);
                d.Tone(0.03f, 0.1f, Wave.Triangle, 640f, 1500f, 0.2f, 0.1f, 2f);
                d.Thump(0.28f, 0.22f, 190f, 80f, 0.7f, 0.25f);
                d.Thump(0.43f, 0.1f, 160f, 90f, 0.3f, 0.15f);
                return Finish(d.S, 0.4f);
            case "substitute_out":
                // A puff of smoke and the doll gone: a breath falling away, and a little falling note
                d = new SoundDesign(0.55f, 0x5B07u);
                d.Noise(0, 0.45f, Filter.Band, 1600f, 380f, 0.6f, 0.8f, 0.04f, 1.4f);
                d.Tone(0.02f, 0.4f, Wave.Sine, 620f, 240f, 0.35f, 0.05f, 1.5f);
                return Finish(d.S, 0.38f);

            // ---------------------------------------------------------------- the turn's moments (plan 25 · Y3)
            // Each begins with its line; what bites does so a third of a second in, when the moment lands
            case "moment_infatuated":
                // Two soft bells a fifth apart over a note that wavers
                d = new SoundDesign(0.6f);
                d.Bell(0, 0.35f, N(84), 2f, 0.8f, 0.4f, 2f);
                d.Bell(0.14f, 0.42f, N(91), 2f, 0.8f, 0.4f, 2f);
                d.Tone(0, 0.55f, Wave.Sine, N(72), N(72), 0.2f, 0.3f, 1.2f, vibratoHz: 6f, vibratoDepth: 0.02f);
                return Finish(d.S, 0.36f);
            case "moment_bag_item":
                // A quick bright chime climbing: something good was used
                d = new SoundDesign(0.5f);
                var chime = Pitches(88, 93, 100);
                for (int k = 0; k < chime.Length; k++) d.Bell(k * 0.06f, 0.3f, chime[k], 2.01f, 1f, 0.35f, 2.5f);
                return Finish(d.S, 0.36f);
            case "moment_escape_item":
                // A puff: a breath of smoke falling away over a soft knock, and a little whistle off
                d = new SoundDesign(0.5f, 0xE5CAu);
                d.Noise(0, 0.42f, Filter.Band, 1800f, 500f, 0.7f, 0.8f, 0.03f, 1.5f);
                d.Thump(0, 0.16f, 200f, 90f, 0.5f, 0.3f);
                d.Tone(0.05f, 0.22f, Wave.Sine, 500f, 1100f, 0.2f, 0.2f, 1.6f);
                return Finish(d.S, 0.4f);
            case "moment_held_item":
                // A small ding and its answer: an item going off
                d = new SoundDesign(0.5f);
                d.Bell(0, 0.3f, N(91), 3.01f, 1.2f, 0.4f, 3f);
                d.Bell(0.09f, 0.4f, N(96), 3.01f, 1.2f, 0.4f, 2.6f);
                return Finish(d.S, 0.36f);
            case "moment_happy":
                // Three chirps hopping upward
                d = new SoundDesign(0.45f);
                var chirps = Pitches(84, 88, 91);
                for (int k = 0; k < chirps.Length; k++)
                {
                    d.Tone(k * 0.12f, 0.09f, Wave.Sine, chirps[k], chirps[k] * 1.25f, 0.5f, 0.1f, 1.6f);
                    d.Tone(k * 0.12f, 0.09f, Wave.Triangle, chirps[k] * 0.5f, chirps[k] * 0.62f, 0.2f, 0.1f, 1.6f);
                }
                return Finish(d.S, 0.36f);
            case "moment_eating":
                // Three bites: a crunch and its crumbs
                d = new SoundDesign(0.6f, 0xEA7u);
                for (int k = 0; k < 3; k++)
                {
                    d.Noise(k * 0.2f, 0.09f, Filter.Low, 1800f, 700f, 0.7f, 0.9f, 0.05f, 2f);
                    d.Crackle(k * 0.2f, 0.07f, 5, 2400f, 0.4f);
                    d.Thump(k * 0.2f, 0.08f, 220f, 150f, 0.3f, 0.2f);
                }
                return Finish(d.S, 0.38f);
            case "moment_angry":
                // Steam let off in three puffs over a low growl
                d = new SoundDesign(0.65f, 0xA26Du);
                for (int k = 0; k < 3; k++) d.Noise(k * 0.2f, 0.16f, Filter.Band, 3000f, 5200f, 0.7f, 0.9f, 0.05f, 1.3f);
                d.Tone(0, 0.6f, Wave.Saw, 110f, 98f, 0.25f, 0.1f, 1f, vibratoHz: 14f, vibratoDepth: 0.04f);
                return Finish(d.S, 0.4f);
            case "moment_curse":
                // Something comes down and is driven in, and a low moan after it
                d = new SoundDesign(0.85f, 0xC0A5u);
                d.Tone(0, 0.36f, Wave.Sine, 420f, 180f, 0.2f, 0.5f, 1f);
                d.Thump(0.33f, 0.2f, 150f, 55f, 0.8f, 0.5f);
                d.Tone(0.36f, 0.45f, Wave.Triangle, 175f, 160f, 0.35f, 0.1f, 1.4f, vibratoHz: 6f, vibratoDepth: 0.03f);
                d.Tone(0.36f, 0.45f, Wave.Sine, 262f, 233f, 0.2f, 0.1f, 1.5f);
                return Finish(d.S, 0.42f);
            case "moment_nightmare":
                // Two low notes that grate on each other, a whisper through them, and a cold bell as it bites
                d = new SoundDesign(0.8f, 0x417Eu);
                d.Tone(0, 0.75f, Wave.Sine, 147f, 139f, 0.4f, 0.3f, 1.1f, vibratoHz: 5f, vibratoDepth: 0.03f);
                d.Tone(0, 0.75f, Wave.Sine, 208f, 196f, 0.3f, 0.3f, 1.1f, vibratoHz: 7f, vibratoDepth: 0.04f);
                d.Noise(0.1f, 0.6f, Filter.Band, 900f, 400f, 0.25f, 1.5f, 0.4f, 1.2f, flutterHz: 9f, flutterDepth: 0.6f);
                d.Bell(0.33f, 0.3f, N(73), 1.41f, 2f, 0.2f, 2.5f);
                return Finish(d.S, 0.38f);
            case "moment_leech_seed":
                // Sap drawn out: a breath rising, and motes leaving one after another, each a little higher
                d = new SoundDesign(0.8f, 0x5EEDu);
                d.Noise(0, 0.7f, Filter.Band, 500f, 1800f, 0.35f, 1.4f, 0.5f, 1.2f);
                for (int k = 0; k < 6; k++)
                {
                    float sap = N(72 + 2 * k);
                    d.Tone(0.08f + k * 0.09f, 0.1f, Wave.Sine, sap, sap * 1.15f, 0.4f, 0.1f, 2f);
                }
                return Finish(d.S, 0.36f);
            case "moment_ingrain":
                // The ground creaks, something is drawn up through it, and a soft bell as it arrives
                d = new SoundDesign(0.75f, 0x2007u);
                d.Noise(0, 0.5f, Filter.Low, 300f, 700f, 0.5f, 1.2f, 0.3f, 1.2f, flutterHz: 12f, flutterDepth: 0.5f);
                d.Tone(0.05f, 0.6f, Wave.Triangle, N(55), N(62), 0.4f, 0.3f, 1.2f);
                d.Bell(0.33f, 0.35f, N(79), 2f, 0.8f, 0.25f, 2.5f);
                return Finish(d.S, 0.36f);
            case "moment_bind":
                // A grip tightening with a creak, held with a knock, and let go
                d = new SoundDesign(0.7f, 0xB1DDu);
                d.Tone(0, 0.36f, Wave.Saw, 140f, 300f, 0.35f, 0.2f, 0.8f, vibratoHz: 30f, vibratoDepth: 0.05f);
                d.Noise(0, 0.36f, Filter.Band, 700f, 1600f, 0.4f, 2f, 0.3f, 1f, flutterHz: 26f, flutterDepth: 0.7f);
                d.Thump(0.34f, 0.16f, 170f, 90f, 0.6f, 0.3f);
                d.Tone(0.4f, 0.25f, Wave.Saw, 300f, 170f, 0.2f, 0.05f, 1.5f);
                return Finish(d.S, 0.4f);
            case "moment_fire_spin":
                // Flames turning round and round: a roar that comes and goes, crackling
                d = new SoundDesign(0.85f, 0xF12Eu);
                d.Noise(0, 0.8f, Filter.Band, 500f, 1500f, 0.8f, 0.8f, 0.3f, 1.2f, flutterHz: 7f, flutterDepth: 0.5f);
                d.Crackle(0.05f, 0.7f, 22, 2600f, 0.45f);
                return Finish(d.S, 0.42f);
            case "moment_clamp":
                // A rush inward, and a shell snapping shut
                d = new SoundDesign(0.6f, 0xC1A3u);
                d.Noise(0.05f, 0.28f, Filter.Band, 600f, 2400f, 0.3f, 1f, 0.8f, 1f);
                d.Noise(0.33f, 0.03f, Filter.Band, 2600f, 2000f, 0.9f, 3f, 0.05f, 2.5f);
                d.Thump(0.33f, 0.18f, 240f, 90f, 0.8f, 0.5f);
                d.Bell(0.335f, 0.2f, N(70), 2.76f, 2.2f, 0.25f, 3f);
                return Finish(d.S, 0.45f);
            case "moment_whirlpool":
                // Water going round: a wash that swells and sinks, bubbling
                d = new SoundDesign(0.85f, 0x3A7Eu);
                d.Noise(0, 0.8f, Filter.Low, 700f, 1200f, 0.7f, 1f, 0.3f, 1.2f, flutterHz: 4f, flutterDepth: 0.5f);
                d.Bubbles(0.05f, 0.7f, 9, 240f, 620f, 0.4f);
                return Finish(d.S, 0.38f);
            case "moment_sand_tomb":
                // Sand sliding in and down: a hiss that sinks over a low rumble, grains ticking
                d = new SoundDesign(0.85f, 0x5A2Du);
                d.Noise(0, 0.8f, Filter.Band, 4200f, 1800f, 0.6f, 0.9f, 0.3f, 1.2f, flutterHz: 9f, flutterDepth: 0.35f);
                d.Noise(0, 0.7f, Filter.Low, 260f, 180f, 0.5f, 1f, 0.3f, 1.2f);
                d.Crackle(0.1f, 0.6f, 14, 4800f, 0.2f);
                return Finish(d.S, 0.38f);

            // ---------------------------------------------------------------- a move's launch, by type
            case "move_normal":
                d = new SoundDesign(0.3f, 0x401u);
                d.Noise(0, 0.22f, Filter.Band, 800f, 2200f, 0.8f, 1.2f, 0.5f, 1.4f);
                d.Tone(0, 0.2f, Wave.Sine, 220f, 330f, 0.25f, 0.4f, 1.5f);
                return Finish(d.S, 0.38f);
            case "move_fire":
                // A roar of flame
                d = new SoundDesign(0.65f, 0xF13Eu);
                d.Noise(0, 0.6f, Filter.Low, 700f, 2200f, 0.9f, 1.1f, 0.25f, 1.1f, 13f, 0.35f);
                d.Crackle(0.05f, 0.55f, 22, 2400f, 0.35f);
                d.Tone(0, 0.6f, Wave.Saw, 70f, 90f, 0.12f, 0.3f, 1.1f);
                return Finish(d.S, 0.42f);
            case "move_water":
                // A gush and its spray
                d = new SoundDesign(0.6f, 0x3A7Eu);
                d.Noise(0, 0.55f, Filter.Low, 1200f, 3200f, 0.8f, 0.9f, 0.2f, 1.2f, 9f, 0.3f);
                d.Bubbles(0.05f, 0.5f, 8, 400f, 1100f, 0.3f);
                return Finish(d.S, 0.4f);
            case "move_grass":
                // Leaves on a gust, and a green chime
                d = new SoundDesign(0.55f, 0x6A55u);
                d.Noise(0, 0.5f, Filter.Band, 2200f, 3600f, 0.7f, 1.2f, 0.3f, 1.3f, 28f, 0.7f);
                d.Bell(0.05f, 0.4f, N(84), 1.5f, 1.2f, 0.2f);
                d.Bell(0.15f, 0.35f, N(91), 1.5f, 1.2f, 0.15f);
                return Finish(d.S, 0.38f);
            case "move_electric":
                // A crackling zap
                d = new SoundDesign(0.5f, 0xE1Eu);
                d.Tone(0, 0.45f, Wave.Saw, 120f, 160f, 0.3f, 0.05f, 1.2f, vibratoHz: 60f, vibratoDepth: 0.15f);
                d.Tone(0, 0.45f, Wave.Pulse, 241f, 320f, 0.15f, 0.05f, 1.2f, duty: 0.2f);
                d.Noise(0, 0.45f, Filter.Band, 4000f, 2500f, 0.6f, 1.2f, 0.02f, 1.3f, 55f, 0.9f);
                d.Crackle(0, 0.45f, 16, 4200f, 0.4f);
                return Finish(d.S, 0.42f);
            case "move_ice":
                // A crystalline shimmer with a cold wind under it
                d = new SoundDesign(0.65f, 0x1CE2u);
                d.Noise(0, 0.6f, Filter.Band, 5200f, 3000f, 0.35f, 0.9f, 0.3f, 1.3f);
                var ice = Pitches(96, 103, 100, 108, 105, 98);
                for (int k = 0; k < ice.Length; k++) d.Bell(k * 0.06f, 0.32f, ice[k], 3.7f, 1.4f, 0.28f, 3f);
                return Finish(d.S, 0.38f);
            case "move_fighting":
                // A fist cutting the air
                d = new SoundDesign(0.25f, 0xF16u);
                d.Noise(0, 0.16f, Filter.Band, 500f, 1900f, 0.9f, 1.4f, 0.6f, 1.6f);
                d.Tone(0.02f, 0.14f, Wave.Sine, 180f, 320f, 0.3f, 0.6f, 1.6f);
                return Finish(d.S, 0.4f);
            case "move_poison":
                // A sludge's gurgle
                d = new SoundDesign(0.55f, 0x9051u);
                d.Noise(0, 0.5f, Filter.Low, 500f, 800f, 0.6f, 2.5f, 0.2f, 1.2f, 7f, 0.5f);
                d.Bubbles(0.02f, 0.48f, 9, 220f, 520f, 0.45f);
                return Finish(d.S, 0.4f);
            case "move_ground":
                // The earth rumbling
                d = new SoundDesign(0.7f, 0x6D0u);
                d.Noise(0, 0.68f, Filter.Low, 260f, 160f, 1f, 1.1f, 0.25f, 1.1f, 14f, 0.6f);
                d.Tone(0, 0.65f, Wave.Sine, 52f, 44f, 0.5f, 0.2f, 1.1f);
                d.Crackle(0.1f, 0.5f, 10, 1200f, 0.25f);
                return Finish(d.S, 0.46f);
            case "move_flying":
                // A gust of wind, swelling and passing
                d = new SoundDesign(0.6f, 0xF17u);
                d.Noise(0, 0.58f, Filter.Band, 450f, 1300f, 0.9f, 0.8f, 0.45f, 1.1f, 6f, 0.4f);
                d.Noise(0.1f, 0.4f, Filter.Band, 1200f, 600f, 0.4f, 1.2f, 0.4f, 1.2f);
                return Finish(d.S, 0.38f);
            case "move_psychic":
                // A wavering, beating tone that rises as it bends the air
                d = new SoundDesign(0.7f);
                d.Tone(0, 0.68f, Wave.Sine, 440f, 660f, 0.4f, 0.35f, 1.1f, vibratoHz: 6f, vibratoDepth: 0.03f);
                d.Tone(0, 0.68f, Wave.Sine, 446f, 669f, 0.4f, 0.35f, 1.1f, vibratoHz: 6.5f, vibratoDepth: 0.03f);
                d.Tone(0, 0.68f, Wave.Triangle, 880f, 1320f, 0.15f, 0.4f, 1.3f);
                return Finish(d.S, 0.36f);
            case "move_bug":
                // A buzz of wings
                d = new SoundDesign(0.5f, 0xB06u);
                d.Tone(0, 0.48f, Wave.Saw, 180f, 210f, 0.35f, 0.2f, 1.1f, vibratoHz: 30f, vibratoDepth: 0.06f);
                d.Tone(0, 0.48f, Wave.Pulse, 362f, 420f, 0.15f, 0.2f, 1.1f, duty: 0.2f, vibratoHz: 31f, vibratoDepth: 0.06f);
                return Finish(d.S, 0.36f);
            case "move_rock":
                // Stones grinding and tumbling
                d = new SoundDesign(0.5f, 0x50Cu);
                d.Noise(0, 0.45f, Filter.Low, 900f, 400f, 0.6f, 1f, 0.1f, 1.4f, 12f, 0.4f);
                d.Crackle(0, 0.45f, 16, 1500f, 0.6f);
                d.Thump(0.02f, 0.15f, 120f, 60f, 0.4f, 0.5f);
                return Finish(d.S, 0.44f);
            case "move_ghost":
                // An eerie voice swelling out of nothing and sliding away
                d = new SoundDesign(0.8f);
                d.Tone(0, 0.78f, Wave.Sine, 900f, 420f, 0.5f, 0.45f, 1.2f, vibratoHz: 7f, vibratoDepth: 0.05f);
                d.Tone(0, 0.78f, Wave.Triangle, 1350f, 630f, 0.15f, 0.5f, 1.2f, vibratoHz: 7f, vibratoDepth: 0.05f);
                d.Echo(0.13f, 0.3f);
                return Finish(d.S, 0.36f);
            case "move_dragon":
                // A deep, rough roar
                d = new SoundDesign(0.7f, 0xD8Au);
                d.Tone(0, 0.66f, Wave.Saw, 90f, 70f, 0.4f, 0.2f, 1.2f, vibratoHz: 24f, vibratoDepth: 0.05f);
                d.Tone(0, 0.66f, Wave.Saw, 135f, 104f, 0.25f, 0.2f, 1.2f, vibratoHz: 25f, vibratoDepth: 0.05f);
                d.Noise(0, 0.66f, Filter.Low, 1400f, 600f, 0.4f, 1.2f, 0.2f, 1.2f, 24f, 0.5f);
                return Finish(d.S, 0.42f);
            case "move_steel":
                // A metal clang
                d = new SoundDesign(0.65f, 0x57Eu);
                d.Bell(0, 0.62f, 620f, 1.41f, 4f, 0.5f, 2f);
                d.Bell(0, 0.5f, 1563f, 2.76f, 2f, 0.25f, 2.5f);
                d.Noise(0, 0.05f, Filter.High, 4000f, 4000f, 0.3f, 0.7f, 0.05f, 3f);
                return Finish(d.S, 0.4f);
            case "move_dark":
                // A low, menacing sweep
                d = new SoundDesign(0.6f, 0xDA2u);
                d.Tone(0, 0.58f, Wave.Pulse, 82f, 62f, 0.35f, 0.4f, 1.2f, duty: 0.35f);
                d.Noise(0, 0.58f, Filter.Band, 400f, 1100f, 0.5f, 1f, 0.55f, 1.4f);
                return Finish(d.S, 0.4f);
            case "move_fairy":
                // A twinkle, climbing
                d = new SoundDesign(0.62f);
                d.Notes(0, 0.055f, 0.3f, Wave.Sine, Pitches(91, 95, 98, 103, 107), 0.35f, 0.04f, 2f);
                d.Bell(0.2f, 0.4f, N(103), 2.01f, 1.4f, 0.2f);
                return Finish(d.S, 0.36f);
            case "move_sound":
                // Plan 46 · CP2: a struck note and its fifth beating outward, a short wobble on the tail
                d = new SoundDesign(0.62f, 0x50D0u);
                d.Notes(0, 0.08f, 0.4f, Wave.Triangle, Pitches(76, 83, 76, 83), 0.3f, 0.03f);
                d.Bell(0, 0.5f, N(76), 2.0f, 1.2f, 0.25f, 2.2f);
                return Finish(d.S, 0.38f);

            default:
                return MakeLaterSound(name) ?? MakeMoveSound(name) ?? throw new ArgumentOutOfRangeException(nameof(name), name, "not a sound of the bank");
        }
    }
}
