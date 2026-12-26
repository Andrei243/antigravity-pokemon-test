using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Story;

/// <summary>
/// One thing the story asks of the player next (plan 12 · Q14): a name (the key of its line in <c>ui.json</c>, under
/// <c>objectives</c>), the region whose story it belongs to, a number that is what <c>VAR_OBJECTIVE</c> holds when a
/// script sets it, and, for a region whose chapters leave flags to follow, what says it is done.
/// </summary>
/// <param name="Done">
/// Whether the story has got past it; null for an objective a script sets by <c>objective</c> and nothing else.
/// Only ever a flag, a variable or a badge, so it never goes back to false once the story has moved on.
/// </param>
public sealed record Objective(int Id, string Name, string Region, Func<StoryState, bool>? Done)
{
    /// <summary>The key of its line in the table of words.</summary>
    public string Key => $"objectives.{Name}";
}

/// <summary>
/// "What to do next" (plan 12 · Q14; GPU-free). Each region's story is a list of objectives in the order it is played.
/// <para>
/// Sinnoh's are <i>derived</i>: the current one is the first whose <see cref="Objective.Done"/> the story has not
/// yet satisfied, worked out from the flags, variables and badges the chapters already set (S4 to S14 and the time
/// after the Hall of Fame), so the save gains no field and an older save needs no migration, as for the requests
/// of Q21. A region whose chapters set no such flags writes its objective with the script command
/// <c>objective &lt;name&gt;</c>, which stores its number in <see cref="Variable"/>; that is saved as any variable is.
/// A stored objective further along than the derived one wins, so a script can always move things on.
/// </para>
/// A new chapter adds its objectives here, in order, with their lines in <c>ui.json</c> (<c>objectives.*</c>), and
/// either gives each a <see cref="Objective.Done"/> or ends its scenes with <c>objective</c>.
/// </summary>
public static class Objectives
{
    /// <summary>The story variable a script's <c>objective</c> sets: the number of the objective (0 for none).</summary>
    public const string Variable = "VAR_OBJECTIVE";

    private static Objective S(int id, string name, Func<StoryState, bool>? done) => new(id, name, RegionDatabase.Sinnoh, done);

    private static Func<StoryState, bool> F(string flag) => s => s.Has(flag);

    private static Func<StoryState, bool> Badge(string name) => s => s.HasBadge(RegionDatabase.Sinnoh, name);

    /// <summary>Every objective of every region, in the order each region's story is played. Sinnoh's ids are 1 to 99.</summary>
    public static IReadOnlyList<Objective> All { get; } = new Objective[]
    {
        // Plan 02 · S4: the opening
        S(1, "downstairs", F("FLAG_TALKED_TO_MOM")),
        S(2, "rivalHome", F("FLAG_RIVAL_LEFT_HOME")),
        S(3, "route201", s => s.PlayerStarter != null),
        S(4, "shoes", F(StoryState.RunningShoesFlag)),
        S(5, "lake", s => s.Var("VAR_VISITED_LAKE_VERITY_WITH_RIVAL") >= 1),
        S(6, "lab", F(StoryState.PokedexFlag)),
        S(7, "parcel", F("FLAG_RECEIVED_PARCEL")),
        // S5: Jubilife and Roark
        S(8, "school", F("FLAG_TALKED_TO_TRAINERS_SCHOOL_RIVAL")),
        S(9, "poketch", F("FLAG_RECEIVED_POKETCH")),
        S(10, "roark", Badge("Coal")),
        // S6: the Windworks and Eterna
        S(11, "worksKey", F("FLAG_OBTAINED_FLOAROMA_MEADOW_WORKS_KEY")),
        S(12, "forest", F("FLAG_TRAVELED_WITH_CHERYL")),
        S(13, "gardenia", Badge("Forest")),
        S(14, "galacticBuilding", F("FLAG_TEAM_GALACTIC_LEFT_ETERNA_BUILDING")),
        S(15, "bicycle", F("FLAG_RECEIVED_BICYCLE")),
        // S7 to S8: Hearthome, Veilstone and Pastoria
        S(16, "fantina", Badge("Relic")),
        S(17, "maylene", Badge("Cobble")),
        S(18, "wake", Badge("Fen")),
        // S9 to S10: Celestic Town, Canalave, Iron Island and the lakes
        S(19, "oldCharm", F("FLAG_DELIVERED_OLD_CHARM")),
        S(20, "ironIsland", F("FLAG_RECEIVED_RIOLU_EGG_FROM_RILEY")),
        S(21, "byron", Badge("Mine")),
        S(22, "lakes", F("FLAG_DEFEATED_COMMANDER_SATURN_VALOR_CAVERN")),
        // S11: Snowpoint City and Team Galactic's headquarters
        S(23, "candice", Badge("Icicle")),
        S(24, "storageKey", F("FLAG_USED_STORAGE_KEY")),
        S(25, "headquarters", F("FLAG_DEFEATED_GALACTIC_HQ_CONTROL_ROOM_SATURN")),
        // S12: Mt. Coronet, Spear Pillar and the Distortion World
        S(26, "coronet", F("FLAG_RECEIVED_MT_CORONET_2F_BLACK_FLUTE")),
        S(27, "spearPillar", F("FLAG_GALACTIC_LEFT_LAKE_VALOR")),
        // S13: Sunyshore City
        S(28, "volkner", Badge("Beacon")),
        S(29, "beach", F("FLAG_RECEIVED_SUNYSHORE_CITY_HM07")),
        // S14: the Pokémon League
        S(30, "victoryRoad", F("FLAG_FIRST_ARRIVAL_POKEMON_LEAGUE")),
        S(31, "leagueGuard", F("FLAG_POKEMON_LEAGUE_DOOR_GUARD_MOVED_AWAY")),
        S(32, "champion", F(StoryMigration.GameCompletedFlag)),
        // S15: after the Hall of Fame
        S(33, "afterwards", F("FLAG_ARRESTED_CHARON_STARK_MOUNTAIN")),
        // Nothing presses any more
        S(34, "free", null),
    }
    .Concat(Kanto).Concat(Johto).Concat(Hoenn).Concat(Unova).Concat(Kalos).Concat(Alola).Concat(Galar).Concat(Paldea).Concat(Carpathia).Concat(Hisui).Concat(Lumiose).ToArray();

    // The later regions (plan 12 · Q14, their part). Each has a block of a hundred numbers of its own, its derived
    // conditions read from what only its own chapters set (its badges, its own flags and counts, never a flag another
    // region's game sets too, such as FLAG_HAS_POKEDEX), and its chapters' scenes end with `objective <next>` besides.
    // An objective of the opening is also done once anything after it is (a Champion who crossed in may come to a
    // region past a scene its own new game plays); a badge and a beat between badges are done by themselves alone,
    // so a Gym won out of turn leaves the one before it to do, as in Sinnoh.

    private static Func<StoryState, bool> RegionBadge(string region, string name) => s => s.HasBadge(region, name);

    private static Func<StoryState, bool> AtLeast(string variable, int value) => s => s.Var(variable) >= value;
    private static Func<StoryState, bool> CarpathiaBadges(int count) => s => s.BadgeCount(RegionDatabase.Carpathia) >= count;

    /// <summary>
    /// A region's list: (number, name, done, opening). An opening objective is also done once any objective after it
    /// in the region is; the last, with nothing to say it is done, is the region's "nothing presses".
    /// </summary>
    private static Objective[] Region(string region, params (int Id, string Name, Func<StoryState, bool>? Done, bool Opening)[] entries)
    {
        var own = entries.Select(e => e.Done).ToArray();
        var list = new Objective[entries.Length];
        for (int i = 0; i < entries.Length; i++)
        {
            var e = entries[i];
            Func<StoryState, bool>? done = e.Done;
            if (e.Opening && done != null)
            {
                int from = i + 1;
                var self = done;
                done = s => self(s) || own.Skip(from).Any(d => d != null && d(s));
            }
            list[i] = new Objective(e.Id, e.Name, region, done);
        }
        return list;
    }

    private static Objective[] Kanto => Region(RegionDatabase.Kanto,
        // Plan 19 · K3 to K5: Pallet Town, Oak's lab and the Parcel (FireRed's scene counts)
        (100, "kantoSetOut", AtLeast("VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB", 1), true),
        (101, "kantoStarter", AtLeast("VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB", 3), true),
        (102, "kantoRivalLab", AtLeast("VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB", 4), true),
        (103, "kantoParcel", AtLeast("VAR_MAP_SCENE_VIRIDIAN_CITY_MART", 1), true),
        (104, "kantoParcelHome", AtLeast("VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB", 6), true),
        // The Gyms, and what stands between them
        (105, "kantoBrock", RegionBadge(RegionDatabase.Kanto, "Boulder"), false),
        (106, "kantoMisty", RegionBadge(RegionDatabase.Kanto, "Cascade"), false),
        (107, "kantoBill", F("FLAG_GOT_SS_TICKET"), false),
        (108, "kantoSurge", RegionBadge(RegionDatabase.Kanto, "Thunder"), false),
        (109, "kantoErika", RegionBadge(RegionDatabase.Kanto, "Rainbow"), false),
        (110, "kantoHideout", F("FLAG_DEFEATED_ROCKET_HIDEOUT_GIOVANNI"), false),
        (111, "kantoTower", F("FLAG_RESCUED_MR_FUJI"), false),
        (112, "kantoKoga", RegionBadge(RegionDatabase.Kanto, "Soul"), false),
        (113, "kantoSilph", AtLeast("VAR_MAP_SCENE_SILPH_CO_11F", 1), false),
        (114, "kantoSabrina", RegionBadge(RegionDatabase.Kanto, "Marsh"), false),
        (115, "kantoBlaine", RegionBadge(RegionDatabase.Kanto, "Volcano"), false),
        (116, "kantoGiovanni", RegionBadge(RegionDatabase.Kanto, "Earth"), false),
        (117, "kantoLeague", F("KantoHallOfFame"), false),
        // Plan 19 · K9: the Sevii Islands
        (118, "kantoSevii", F("FLAG_SYS_CAN_LINK_WITH_RS"), false),
        (119, "kantoFree", null, false));

    private static Objective[] Johto => Region(RegionDatabase.Johto,
        // Plan 20 · J4: New Bark Town, Elm's errand and the Egg
        (200, "johtoMom", F("FLAG_GOT_POKEGEAR"), true),
        (201, "johtoElm", F("FLAG_GOT_STARTER"), true),
        (202, "johtoMrPokemon", F("FLAG_GOT_MYSTERY_EGG"), true),
        (203, "johtoBackToElm", F("FLAG_GAVE_MYSTERY_EGG_TO_ELM"), true),
        // J4 to J12: the Gyms, the Rockets and the League
        (204, "johtoFalkner", RegionBadge(RegionDatabase.Johto, "Zephyr"), false),
        (205, "johtoBugsy", RegionBadge(RegionDatabase.Johto, "Hive"), false),
        (206, "johtoWhitney", RegionBadge(RegionDatabase.Johto, "Plain"), false),
        (207, "johtoMorty", RegionBadge(RegionDatabase.Johto, "Fog"), false),
        (208, "johtoChuck", RegionBadge(RegionDatabase.Johto, "Storm"), false),
        (209, "johtoJasmine", RegionBadge(RegionDatabase.Johto, "Mineral"), false),
        (210, "johtoMahogany", F("FLAG_ROCKET_HIDEOUT_CLEARED"), false),
        (211, "johtoPryce", RegionBadge(RegionDatabase.Johto, "Glacier"), false),
        (212, "johtoRadioTower", AtLeast("VAR_SCENE_ROCKET_TAKEOVER", 5), false),
        (213, "johtoClair", RegionBadge(RegionDatabase.Johto, "Rising"), false),
        (214, "johtoLeague", F("JohtoHallOfFame"), false),
        // J15: HeartGold's Kanto, its Badges Kanto's own
        (215, "johtoKanto", s => s.BadgeCount(RegionDatabase.Kanto) >= 8, false),
        (216, "johtoFree", null, false));

    private static Objective[] Hoenn => Region(RegionDatabase.Hoenn,
        // Plan 21 · H2: Littleroot Town, the professor on Route 101 and the rival
        (300, "hoennNeighbours", F("FLAG_MET_RIVAL_MOM"), true),
        (301, "hoennBirch", F("FLAG_RESCUED_BIRCH"), true),
        (302, "hoennRival", F("FLAG_DEFEATED_RIVAL_ROUTE103"), true),
        (303, "hoennPokedex", AtLeast("VAR_BIRCH_LAB_STATE", 5), true),
        // H2 to H9: the Gyms and the League
        (304, "hoennRoxanne", RegionBadge(RegionDatabase.Hoenn, "Stone"), false),
        (305, "hoennDevon", F("FLAG_RECEIVED_POKENAV"), false),
        (306, "hoennBrawly", RegionBadge(RegionDatabase.Hoenn, "Knuckle"), false),
        (307, "hoennWattson", RegionBadge(RegionDatabase.Hoenn, "Dynamo"), false),
        (308, "hoennFlannery", RegionBadge(RegionDatabase.Hoenn, "Heat"), false),
        (309, "hoennNorman", RegionBadge(RegionDatabase.Hoenn, "Balance"), false),
        (310, "hoennWinona", RegionBadge(RegionDatabase.Hoenn, "Feather"), false),
        (311, "hoennTateLiza", RegionBadge(RegionDatabase.Hoenn, "Mind"), false),
        (312, "hoennJuan", RegionBadge(RegionDatabase.Hoenn, "Rain"), false),
        (313, "hoennLeague", F("HoennHallOfFame"), false),
        (314, "hoennFree", null, false));

    private static Objective[] Unova => Region(RegionDatabase.Unova,
        // Plan 22 · U5: Aspertia City (VAR_UNOVA_ASPERTIA, aspertia_city.txt's count)
        (400, "unovaHugh", AtLeast("VAR_UNOVA_ASPERTIA", 1), true),
        (401, "unovaOutlook", AtLeast("VAR_UNOVA_ASPERTIA", 5), true),
        (402, "unovaCenter", AtLeast("VAR_UNOVA_ASPERTIA", 6), true),
        // U5 to U9: the Gyms, the Giant Chasm and the League
        (403, "unovaCheren", RegionBadge(RegionDatabase.Unova, "Basic"), false),
        (404, "unovaRoxie", RegionBadge(RegionDatabase.Unova, "Toxic"), false),
        (405, "unovaBurgh", RegionBadge(RegionDatabase.Unova, "Insect"), false),
        (406, "unovaElesa", RegionBadge(RegionDatabase.Unova, "Bolt"), false),
        (407, "unovaClay", RegionBadge(RegionDatabase.Unova, "Quake"), false),
        (408, "unovaSkyla", RegionBadge(RegionDatabase.Unova, "Jet"), false),
        (409, "unovaDrayden", RegionBadge(RegionDatabase.Unova, "Legend"), false),
        (410, "unovaMarlon", RegionBadge(RegionDatabase.Unova, "Wave"), false),
        (411, "unovaChasm", AtLeast("VAR_UNOVA_CHASM", 4), false),
        (412, "unovaLeague", F("UnovaHallOfFame"), false),
        (413, "unovaFree", null, false));

    private static Objective[] Kalos => Region(RegionDatabase.Kalos,
        // Plan 23 · Z1: VAR_KALOS_STORY, vaniville_town.txt's count, to the Bug Badge
        (500, "kalosDownstairs", AtLeast("VAR_KALOS_STORY", 1), true),
        (501, "kalosDoor", AtLeast("VAR_KALOS_STORY", 2), true),
        (502, "kalosAquacorde", AtLeast("VAR_KALOS_STORY", 3), true),
        (503, "kalosHome", AtLeast("VAR_KALOS_STORY", 4), true),
        (504, "kalosRoute2", AtLeast("VAR_KALOS_STORY", 5), true),
        (505, "kalosForest", AtLeast("VAR_KALOS_STORY", 6), true),
        (506, "kalosRoute3", AtLeast("VAR_KALOS_STORY", 7), true),
        (507, "kalosSantalune", AtLeast("VAR_KALOS_STORY", 8), true),
        (508, "kalosViola", s => s.Var("VAR_KALOS_STORY") >= 9 || s.HasBadge(RegionDatabase.Kalos, "Bug"), false),
        // Plan 23 · Z2: Route 4 to Lumiose City, the professor's laboratory and Lysandre's café. 509 was "nothing presses"
        // until Z2: a save that stored it after Viola now stores the road on to Lumiose, which is what it meant
        (509, "kalosRoute4", AtLeast("VAR_KALOS_STORY", 10), false),
        (510, "kalosLab", AtLeast("VAR_KALOS_STORY", 11), false),
        (511, "kalosLysandre", AtLeast("VAR_KALOS_STORY", 12), false),
        // Plan 23 · Z2, second part: west to Camphrier Town, the palace's flute, the Snorlax on Route 7, the neighbour in
        // Cyllage City and Grant's Cliff Badge
        (512, "kalosRoute5", AtLeast("VAR_KALOS_STORY", 13), false),
        (513, "kalosCamphrier", AtLeast("VAR_KALOS_STORY", 14), false),
        (514, "kalosPalace", AtLeast("VAR_KALOS_STORY", 15), false),
        (515, "kalosSnorlax", AtLeast("VAR_KALOS_STORY", 16), false),
        (516, "kalosCyllage", AtLeast("VAR_KALOS_STORY", 17), false),
        (517, "kalosGrant", s => s.Var("VAR_KALOS_STORY") >= 18 || s.HasBadge(RegionDatabase.Kalos, "Cliff"), false),
        // Plan 23 · Z3, first part: north up Route 10 to Geosenge Town, on to Shalour City's tower, Korrina's Rumble Badge
        // and the Key Stone
        (518, "kalosRoute10", AtLeast("VAR_KALOS_STORY", 19), false),
        (519, "kalosShalour", AtLeast("VAR_KALOS_STORY", 20), false),
        (520, "kalosKorrina", s => s.Var("VAR_KALOS_STORY") >= 21 || s.HasBadge(RegionDatabase.Kalos, "Rumble"), false),
        (521, "kalosMastery", AtLeast("VAR_KALOS_STORY", 22), false),
        // Plan 23 · Z4: Ramos's Plant Badge, the Power Plant, Clemont's Voltage Badge, Valerie's Fairy Badge, Olympia's
        // Psychic Badge, Lysandre's laboratory, Team Flare's base under Geosenge Town, Wulfric's Iceberg Badge and the League
        (522, "kalosRamos", s => s.Var("VAR_KALOS_STORY") >= 23 || s.HasBadge(RegionDatabase.Kalos, "Plant"), false),
        (523, "kalosPowerPlant", AtLeast("VAR_KALOS_STORY", 24), false),
        (524, "kalosClemont", s => s.Var("VAR_KALOS_STORY") >= 25 || s.HasBadge(RegionDatabase.Kalos, "Voltage"), false),
        (525, "kalosValerie", s => s.Var("VAR_KALOS_STORY") >= 26 || s.HasBadge(RegionDatabase.Kalos, "Fairy"), false),
        (526, "kalosOlympia", s => s.Var("VAR_KALOS_STORY") >= 27 || s.HasBadge(RegionDatabase.Kalos, "Psychic"), false),
        (527, "kalosLabs", AtLeast("VAR_KALOS_STORY", 28), false),
        (528, "kalosFlareHQ", AtLeast("VAR_KALOS_STORY", 29), false),
        (529, "kalosWulfric", s => s.Var("VAR_KALOS_STORY") >= 30 || s.HasBadge(RegionDatabase.Kalos, "Iceberg"), false),
        (530, "kalosLeague", s => s.Var("VAR_KALOS_STORY") >= 31 || s.Has("KalosHallOfFame"), false),
        // Plan 23 · Z4b, after the Hall of Fame: the professor at Lumiose Station and the TMV pass, the neighbour in Kiloude
        // City, the Mega Ring upgraded by Anistar's sundial, and Looker's episode to its end (VAR_KALOS_POSTGAME,
        // VAR_KALOS_LOOKER); the legendaries, the bird and the stones ask nothing of the story
        (531, "kalosStation", AtLeast("VAR_KALOS_POSTGAME", 1), false),
        (532, "kalosKiloude", AtLeast("VAR_KALOS_POSTGAME", 2), false),
        (533, "kalosSundial", AtLeast("VAR_KALOS_POSTGAME", 3), false),
        (534, "kalosLooker", AtLeast("VAR_KALOS_LOOKER", 7), false),
        // What comes after that (the flight to Alola, the rest of the post-game) leaves nothing pressing
        (599, "kalosFree", null, false));
    private static Objective[] Alola => Region(RegionDatabase.Alola,
        // Plan 23 · Z5: VAR_ALOLA_STORY, alola_route_1.txt's count, from the new home to Hau'oli City
        (600, "alolaMom", AtLeast("VAR_ALOLA_STORY", 1), true),
        (601, "alolaDoor", AtLeast("VAR_ALOLA_STORY", 2), true),
        (602, "alolaIkiTown", AtLeast("VAR_ALOLA_STORY", 3), true),
        (603, "alolaTrail", AtLeast("VAR_ALOLA_STORY", 4), true),
        (604, "alolaKahuna", AtLeast("VAR_ALOLA_STORY", 5), true),
        (605, "alolaLab", AtLeast("VAR_ALOLA_STORY", 6), true),
        (606, "alolaHauoli", AtLeast("VAR_ALOLA_STORY", 7), true),
        // Plan 23 · Z5, second part: the marina, the festival, Ilima's trial, the meadow, Hau on Route 3, Hala's grand
        // trial and the boat to Akala
        (607, "alolaMarina", AtLeast("VAR_ALOLA_STORY", 8), false),
        (608, "alolaFestival", AtLeast("VAR_ALOLA_STORY", 9), false),
        (609, "alolaVerdant", AtLeast("VAR_ALOLA_STORY", 10), false),
        (610, "alolaMeadow", AtLeast("VAR_ALOLA_STORY", 11), false),
        (611, "alolaHau3", AtLeast("VAR_ALOLA_STORY", 12), false),
        (612, "alolaGrandTrial", s => s.Var("VAR_ALOLA_STORY") >= 13 || s.HasBadge(RegionDatabase.Alola, "Melemele"), false),
        (613, "alolaSail", AtLeast("VAR_ALOLA_STORY", 14), false),
        // Akala: Route 4 to Paniola Town, the ranch, Route 5 and Lana's trial at Brooklet Hill
        (614, "alolaPaniola", AtLeast("VAR_ALOLA_STORY", 15), false),
        (615, "alolaRanch", AtLeast("VAR_ALOLA_STORY", 16), false),
        (616, "alolaRoute5", AtLeast("VAR_ALOLA_STORY", 17), false),
        (617, "alolaBrooklet", AtLeast("VAR_ALOLA_STORY", 18), false),
        // Plan 23 · Z6: the rest of Akala, on a count of its own, VAR_ALOLA_AKALA (royal_avenue.txt's header): Royal
        // Avenue, the motel on Route 8, Kiawe's trial, Mallow's, Konikoni City, the Ruins of Life, Olivia's grand trial
        // and the Hano Grand Resort
        (618, "alolaRoyal", AtLeast("VAR_ALOLA_AKALA", 1), false),
        (619, "alolaMotel", AtLeast("VAR_ALOLA_AKALA", 2), false),
        (620, "alolaWela", AtLeast("VAR_ALOLA_AKALA", 3), false),
        (621, "alolaJungle", AtLeast("VAR_ALOLA_AKALA", 4), false),
        (622, "alolaKonikoni", AtLeast("VAR_ALOLA_AKALA", 5), false),
        (623, "alolaRuins", AtLeast("VAR_ALOLA_AKALA", 6), false),
        (624, "alolaOlivia", s => s.Var("VAR_ALOLA_AKALA") >= 7 || s.HasBadge(RegionDatabase.Alola, "Akala"), false),
        (625, "alolaHano", AtLeast("VAR_ALOLA_AKALA", 8), false),
        // Plan 23 · Z7: the Aether tour, Ula'ula's trials and grand trial, the rescue, Poni's trial and grand trial, the
        // Altar and the League (VAR_ALOLA_STORY 40 to 54)
        (650, "alolaAether", AtLeast("VAR_ALOLA_STORY", 41), false),
        (651, "alolaMalie", AtLeast("VAR_ALOLA_STORY", 42), false),
        (652, "alolaHokulani", AtLeast("VAR_ALOLA_STORY", 43), false),
        (653, "alolaTapu", AtLeast("VAR_ALOLA_STORY", 44), false),
        (654, "alolaMegamart", AtLeast("VAR_ALOLA_STORY", 45), false),
        (655, "alolaPoTown", AtLeast("VAR_ALOLA_STORY", 46), false),
        (656, "alolaNanu", s => s.Var("VAR_ALOLA_STORY") >= 47 || s.HasBadge(RegionDatabase.Alola, "UlaUla"), false),
        (657, "alolaRescue", AtLeast("VAR_ALOLA_STORY", 48), false),
        (658, "alolaPoni", AtLeast("VAR_ALOLA_STORY", 49), false),
        (659, "alolaDulse", AtLeast("VAR_ALOLA_STORY", 50), false),
        (660, "alolaHapu", s => s.Var("VAR_ALOLA_STORY") >= 51 || s.HasBadge(RegionDatabase.Alola, "Poni"), false),
        (661, "alolaAltar", AtLeast("VAR_ALOLA_STORY", 52), false),
        (662, "alolaLanakila", s => s.Var("VAR_ALOLA_STORY") >= 54 || s.Has("AlolaHallOfFame"), false),
        // Plan 23, the wave after the loose ends: after the Hall of Fame, the four guardians in their ruins and the totems
        // of the trials that came back (flags their scripts set once, never cleared)
        (663, "alolaTapuKoko", F("FLAG_ALOLA_TAPU_KOKO_DONE"), false),
        (664, "alolaTapuLele", F("FLAG_ALOLA_TAPU_LELE_DONE"), false),
        (665, "alolaTapuBulu", F("FLAG_ALOLA_TAPU_BULU_DONE"), false),
        (666, "alolaTapuFini", F("FLAG_ALOLA_TAPU_FINI_DONE"), false),
        (667, "alolaTotems", s => s.Has("FLAG_ALOLA_TOTEM_RATICATE_DONE") && s.Has("FLAG_ALOLA_TOTEM_ARAQUANID_DONE")
            && s.Has("FLAG_ALOLA_TOTEM_SALAZZLE_DONE") && s.Has("FLAG_ALOLA_TOTEM_VIKAVOLT_DONE"), false),
        // Plan 23 · Z8, after the Hall of Fame: the Lightseekers at the Altar, the seven Ultra Beasts in their worlds,
        // Necrozma at the top of Megalo Tower (VAR_ALOLA_ULTRA), and the Battle Royal Dome's first show. Its ids stand at
        // the end of Alola's block, clear of any session that adds to the story before them
        (690, "alolaUltraAltar", AtLeast("VAR_ALOLA_ULTRA", 2), false),
        (691, "alolaUltraHunt", AtLeast("VAR_ALOLA_ULTRA", 3), false),
        (692, "alolaMegalopolis", AtLeast("VAR_ALOLA_ULTRA", 4), false),
        (693, "alolaRoyalDome", s => s.Has("FLAG_ALOLA_ROYAL_SHOW_DONE"), false),
        (699, "alolaFree", null, false));
    private static Objective[] Hisui => Region(RegionDatabase.Hisui,
        // Plan 23 · Z17: VAR_HISUI_STORY, prelude_beach.txt's count, from Prelude Beach to a night in the quarters (a block
        // of a hundred after Galar's and Paldea's, which keep 700 and 800 for their own)
        (900, "hisuiLaventon", AtLeast("VAR_HISUI_STORY", 1), true),
        (901, "hisuiGather", AtLeast("VAR_HISUI_STORY", 2), true),
        (902, "hisuiPartner", AtLeast("VAR_HISUI_STORY", 3), true),
        (903, "hisuiVillage", AtLeast("VAR_HISUI_STORY", 4), true),
        (904, "hisuiWallflower", AtLeast("VAR_HISUI_STORY", 5), true),
        (905, "hisuiHall", AtLeast("VAR_HISUI_STORY", 6), true),
        (906, "hisuiQuarters", AtLeast("VAR_HISUI_STORY", 7), true),
        // Plan 23 · Z18: the entry trial in the Obsidian Fieldlands, through the front gate (8: the trial begun at the base camp,
        // 9: three caught from the field and the trial passed)
        (907, "hisuiTrial", AtLeast("VAR_HISUI_STORY", 8), true),
        (908, "hisuiCatch", AtLeast("VAR_HISUI_STORY", 9), true),
        // Plan 23 · Z18, second part: the professor's word of the Crimson Mirelands at the Fieldlands Camp, and the Mirelands
        // Camp reached through the front gate
        (909, "hisuiMirelandsWord", s => s.Has("FLAG_HISUI_MIRELANDS_OPEN"), true),
        (910, "hisuiMirelands", s => s.Has("FLAG_HISUI_CAMP_CRIMSON"), true),
        // Plan 23 · Z19: the research rank raised to 2 and the professor's word of the Noble Kleavor, then Kleavor calmed in the
        // Grandtree Arena
        (911, "hisuiKleavorWord", s => s.Has("FLAG_HISUI_KLEAVOR_WORD"), true),
        (912, "hisuiKleavor", s => s.Has("FLAG_HISUI_KLEAVOR_CALMED"), true),
        // Plan 23 · Z20: the rank raised to 3 and the word of the Noble Lilligant, Lilligant calmed in the Brava Arena, the rank
        // raised to 4 and the word of the Cobalt Coastlands, the Coastlands Camp reached, Arcanine calmed on Firespit Island
        (913, "hisuiLilligantWord", s => s.Has("FLAG_HISUI_LILLIGANT_WORD"), true),
        (914, "hisuiLilligant", s => s.Has("FLAG_HISUI_LILLIGANT_CALMED"), true),
        (915, "hisuiCoastlandsWord", s => s.Has("FLAG_HISUI_COASTLANDS_OPEN"), true),
        (916, "hisuiCoastlands", s => s.Has("FLAG_HISUI_CAMP_COBALT"), true),
        (917, "hisuiArcanine", s => s.Has("FLAG_HISUI_ARCANINE_CALMED"), true),
        // Plan 23 · Z20, second part: the rank raised to 5 and the word of the Coronet Highlands, the Highlands Camp reached,
        // Electrode calmed in the Sacred Plaza; the rank raised to 6 and the word of the Alabaster Icelands, the Icelands Camp
        // reached, Avalugg calmed in the Icepeak Arena; the lord of the rift met at the Temple of Sinnoh and the story ended
        (918, "hisuiHighlandsWord", s => s.Has("FLAG_HISUI_HIGHLANDS_OPEN"), true),
        (919, "hisuiHighlands", s => s.Has("FLAG_HISUI_CAMP_CORONET"), true),
        (920, "hisuiElectrode", s => s.Has("FLAG_HISUI_ELECTRODE_CALMED"), true),
        (921, "hisuiIcelandsWord", s => s.Has("FLAG_HISUI_ICELANDS_OPEN"), true),
        (922, "hisuiIcelands", s => s.Has("FLAG_HISUI_CAMP_ALABASTER"), true),
        (923, "hisuiAvalugg", s => s.Has("FLAG_HISUI_AVALUGG_CALMED"), true),
        (924, "hisuiTemple", s => s.Has("HisuiHallOfFame"), true),
        (999, "hisuiExplore", null, false));

    // Galar (plan 33 · GL1): the first chapter, Postwick to the train at Wedgehurst Station, by VAR_GALAR_STORY
    // (postwick.txt's header has its count). Its ids are the 700s; a later chapter adds its own before galarFree
    private static Objective[] Galar => Region(RegionDatabase.Galar,
        (700, "galarDownstairs", AtLeast("VAR_GALAR_STORY", 1), true),
        (701, "galarHop", AtLeast("VAR_GALAR_STORY", 2), true),
        (702, "galarStation", AtLeast("VAR_GALAR_STORY", 3), true),
        (703, "galarGate", AtLeast("VAR_GALAR_STORY", 4), true),
        (704, "galarWooloo", AtLeast("VAR_GALAR_STORY", 5), true),
        (705, "galarMum", AtLeast("VAR_GALAR_STORY", 6), true),
        (706, "galarWedgehurst", AtLeast("VAR_GALAR_STORY", 7), true),
        (707, "galarMagnolia", AtLeast("VAR_GALAR_STORY", 8), true),
        (708, "galarGarden", AtLeast("VAR_GALAR_STORY", 9), true),
        (709, "galarLake", AtLeast("VAR_GALAR_STORY", 10), true),
        (710, "galarTrain", AtLeast("VAR_GALAR_STORY", 11), true),
        // Plan 33 · GL2: off the train at the Wild Area, north on foot to Motostoke's steps (GL4 sets 13 there)
        (711, "galarWildArea", AtLeast("VAR_GALAR_STORY", 13), true),
        // Plan 33 · GL4: Motostoke, the registration, the hotel, the ceremony, Route 3 and the Galar Mine, and Milo's badge
        (712, "galarRegister", AtLeast("VAR_GALAR_STORY", 15), true),
        (713, "galarHotel", AtLeast("VAR_GALAR_STORY", 16), true),
        (714, "galarCeremony", AtLeast("VAR_GALAR_STORY", 17), true),
        (715, "galarTurffield", AtLeast("VAR_GALAR_STORY", 18), true),
        (716, "galarMilo", AtLeast("VAR_GALAR_STORY", 19), true),
        // Plan 33 · GL4, its second session: Hop on Route 5, Nessa, Galar Mine No. 2, Marnie and Kabu
        (717, "galarRoute5", AtLeast("VAR_GALAR_STORY", 20), true),
        (718, "galarNessa", AtLeast("VAR_GALAR_STORY", 21), true),
        (719, "galarMineTwo", AtLeast("VAR_GALAR_STORY", 22), true),
        (720, "galarMarnie", AtLeast("VAR_GALAR_STORY", 23), true),
        (721, "galarKabu", AtLeast("VAR_GALAR_STORY", 24), true),
        // Plan 33 · GL5, its first session: Hammerlocke, the vault, Hop on Route 6, Stow-on-Side's badge, the mural, Opal
        (722, "galarHammerlocke", AtLeast("VAR_GALAR_STORY", 25), true),
        (723, "galarVault", AtLeast("VAR_GALAR_STORY", 26), true),
        (724, "galarRoute6", AtLeast("VAR_GALAR_STORY", 27), true),
        (725, "galarStow", AtLeast("VAR_GALAR_STORY", 28), true),
        (726, "galarMural", AtLeast("VAR_GALAR_STORY", 29), true),
        (727, "galarOpal", AtLeast("VAR_GALAR_STORY", 30), true),
        // Plan 33 · GL5, its second session: Circhester and its badge, the bike's water kit, Spikemuth and Piers, Raihan
        (728, "galarCirchester", AtLeast("VAR_GALAR_STORY", 31), true),
        (729, "galarSixth", AtLeast("VAR_GALAR_STORY", 32), true),
        (730, "galarBike", AtLeast("VAR_GALAR_STORY", 33), true),
        (731, "galarSpikemuth", AtLeast("VAR_GALAR_STORY", 34), true),
        (732, "galarPiers", AtLeast("VAR_GALAR_STORY", 35), true),
        (733, "galarRaihan", AtLeast("VAR_GALAR_STORY", 36), true),
        // Plan 33 · GL6: Wyndon, the Champion Cup's Semifinals, the Darkest Day (the stadium's lobby, the Weald's altar,
        // Rose Tower, the Energy Plant), the Finals and Leon
        (734, "galarWyndon", AtLeast("VAR_GALAR_STORY", 37), true),
        (735, "galarSemifinal", AtLeast("VAR_GALAR_STORY", 38), true),
        (736, "galarHopCup", AtLeast("VAR_GALAR_STORY", 39), true),
        (737, "galarLobby", AtLeast("VAR_GALAR_STORY", 40), true),
        (738, "galarAltar", AtLeast("VAR_GALAR_STORY", 41), true),
        (739, "galarRoseTower", AtLeast("VAR_GALAR_STORY", 42), true),
        (740, "galarEnergyPlant", AtLeast("VAR_GALAR_STORY", 43), true),
        (741, "galarFinals", AtLeast("VAR_GALAR_STORY", 44), true),
        (742, "galarRaihanCup", AtLeast("VAR_GALAR_STORY", 45), true),
        (743, "galarLeon", s => s.Var("VAR_GALAR_STORY") >= 46 || s.Has("GalarHallOfFame"), false),
        // Plan 33 · GL7: after the Hall of Fame, the version's legendary in the Weald and Leon's rematch in the Battle Tower
        (744, "galarWeald", AtLeast("VAR_GALAR_STORY", 47), false),
        (745, "galarLeonTower", s => s.Has("FLAG_GALAR_LEON_TOWER_WON"), false),
        // Plan 33 · GL7, part b: Sordward and Shielbert, Shielbert at Motostoke's stadium and Sordward at Hammerlocke's
        (746, "galarShielbert", s => s.Has("FLAG_GALAR_SHIELBERT_BEATEN"), false),
        (747, "galarSordward", s => s.Has("FLAG_GALAR_SORDWARD_BEATEN"), false),
        // Plan 33 · GL8: the Isle of Armor by VAR_GALAR_ARMOR (armor_fields_of_honor.txt's header): the train from Wedgehurst,
        // the version's rival outside the isle's station, the Master Dojo
        (748, "galarArmorTrain", AtLeast("VAR_GALAR_ARMOR", 1), false),
        (749, "galarArmorRival", AtLeast("VAR_GALAR_ARMOR", 2), false),
        (750, "galarArmorDojo", AtLeast("VAR_GALAR_ARMOR", 3), false),
        // (GL8's second session: the three trials, Kubfu, the towers, the honey and Mustard's last battle)
        (751, "galarArmorTrials", AtLeast("VAR_GALAR_ARMOR", 4), false),
        (752, "galarArmorSlowpoke", AtLeast("VAR_GALAR_ARMOR", 5), false),
        (753, "galarArmorMushrooms", AtLeast("VAR_GALAR_ARMOR", 7), false),
        (754, "galarArmorMatch", AtLeast("VAR_GALAR_ARMOR", 8), false),
        (755, "galarArmorSights", AtLeast("VAR_GALAR_ARMOR", 9), false),
        (756, "galarArmorTowers", AtLeast("VAR_GALAR_ARMOR", 11), false),
        (757, "galarArmorHoney", AtLeast("VAR_GALAR_ARMOR", 13), false),
        (758, "galarArmorMustard", AtLeast("VAR_GALAR_ARMOR", 15), false),
        // Plan 33 · GL9: the Crown Tundra by VAR_GALAR_TUNDRA (tundra_slippery_slope.txt's header): the train from Wedgehurst,
        // Peony before its station, his lodge in Freezington
        (759, "galarTundraTrain", AtLeast("VAR_GALAR_TUNDRA", 1), false),
        (760, "galarTundraPeony", AtLeast("VAR_GALAR_TUNDRA", 2), false),
        (761, "galarTundraLodge", AtLeast("VAR_GALAR_TUNDRA", 3), false),
        // (GL9's second session: the king by VAR_GALAR_CALYREX (tundra_freezington.txt's header), the four temples' titans, the
        // three birds and the three swords, each done by what never clears once it's done)
        (762, "galarTundraCrown", AtLeast("VAR_GALAR_CALYREX", 2), false),
        (763, "galarTundraKing", AtLeast("VAR_GALAR_CALYREX", 3), false),
        (764, "galarTundraSeeds", AtLeast("VAR_GALAR_CALYREX", 4), false),
        (765, "galarTundraSteed", AtLeast("VAR_GALAR_CALYREX", 5), false),
        (766, "galarTundraReins", AtLeast("VAR_GALAR_CALYREX", 6), false),
        (767, "galarTundraShrine", AtLeast("VAR_GALAR_CALYREX", 7), false),
        (768, "galarTundraTree", s => s.Has("FLAG_GALAR_BIRDS_PARTED"), false),
        (769, "galarTundraBirds", s => s.Has("FLAG_GALAR_ARTICUNO_DONE") && s.Has("FLAG_GALAR_ZAPDOS_DONE") && s.Has("FLAG_GALAR_MOLTRES_DONE"), false),
        (770, "galarTundraTitans", s => s.Has("FLAG_GALAR_TUNDRA_REGIROCK") && s.Has("FLAG_GALAR_TUNDRA_REGICE") && s.Has("FLAG_GALAR_TUNDRA_REGISTEEL"), false),
        (771, "galarTundraSplit", s => s.Has("FLAG_GALAR_TUNDRA_REGIELEKI") || s.Has("FLAG_GALAR_TUNDRA_REGIDRAGO"), false),
        (799, "galarFree", null, false));

    // Paldea (plan 34 · PD1): the first chapter, Cabo Poco to the academy's door in Mesagoza, by VAR_PALDEA_STORY
    // (cabo_poco.txt's header has its count). Its ids are the 800s; a later chapter adds its own before paldeaFree
    private static Objective[] Paldea => Region(RegionDatabase.Paldea,
        (800, "paldeaDownstairs", AtLeast("VAR_PALDEA_STORY", 1), true),
        (801, "paldeaTerrace", AtLeast("VAR_PALDEA_STORY", 2), true),
        (802, "paldeaBeach", AtLeast("VAR_PALDEA_STORY", 3), true),
        (803, "paldeaGrotto", AtLeast("VAR_PALDEA_STORY", 4), true),
        (804, "paldeaLighthouse", AtLeast("VAR_PALDEA_STORY", 5), true),
        (805, "paldeaMesagoza", AtLeast("VAR_PALDEA_STORY", 6), true),
        (806, "paldeaAcademy", AtLeast("VAR_PALDEA_STORY", 7), true),
        // Plan 34 · PD3: the first three gyms in the academy's suggested order, each done by its own badge alone, so a
        // badge won out of order is done where it stands and the line names the first of the three still to win
        (807, "paldeaKaty", RegionBadge(RegionDatabase.Paldea, "Bug"), false),
        (808, "paldeaBrassius", RegionBadge(RegionDatabase.Paldea, "Grass"), false),
        (809, "paldeaIono", RegionBadge(RegionDatabase.Paldea, "Electric"), false),
        // The Path of Legends (plan 34 · PD4) by VAR_PALDEA_LEGENDS, stony_cliff.txt's count: Arven at the lighthouse,
        // then the Titan Klawf at the Stony Cliff
        (810, "paldeaArven", AtLeast("VAR_PALDEA_LEGENDS", 1), false),
        (811, "paldeaKlawf", AtLeast("VAR_PALDEA_LEGENDS", 3), false),
        // PD4's second session: the other four Titans, each beaten twice, and Arven's battle back at the lighthouse
        (812, "paldeaBombirdier", AtLeast("VAR_PALDEA_LEGENDS", 5), false),
        (813, "paldeaOrthworm", AtLeast("VAR_PALDEA_LEGENDS", 7), false),
        (814, "paldeaQuaking", AtLeast("VAR_PALDEA_LEGENDS", 9), false),
        (815, "paldeaFalseDragon", AtLeast("VAR_PALDEA_LEGENDS", 11), false),
        (816, "paldeaArvenBattle", AtLeast("VAR_PALDEA_LEGENDS", 12), false),
        // The West Province's two gyms (plan 34 · PD6, its first session), each done by its own badge, after the Path of
        // Legends in the list as the first three gyms come before it. Their ids stand at 830, clear of Starfall Street's
        // (plan 34 · PD5), which a session beside this one builds
        (830, "paldeaKofu", RegionBadge(RegionDatabase.Paldea, "Water"), false),
        (831, "paldeaLarry", RegionBadge(RegionDatabase.Paldea, "Normal"), false),
        // The last three gyms (plan 34 · PD6, its second session), in the academy's order: Montenevera's in the snow,
        // Alfornada's beyond its cavern, and Glaseado's at the top of the mountain
        (832, "paldeaRyme", RegionBadge(RegionDatabase.Paldea, "Ghost"), false),
        (833, "paldeaTulip", RegionBadge(RegionDatabase.Paldea, "Psychic"), false),
        (834, "paldeaGrusha", RegionBadge(RegionDatabase.Paldea, "Ice"), false),
        // The Pokémon League (plan 34 · PD8, its first session): the interview, the Elite Four, Geeta and Nemona, done by
        // the Hall of Fame
        (835, "paldeaLeague", F("PaldeaHallOfFame"), false),
        // Area Zero and the Way Home (plan 34 · PD8, its second session): the Zero Gate opened with the friends, the
        // crater's four stations, the Zero Lab, the professor's AI, and home
        (836, "paldeaAreaZero", F("FLAG_PALDEA_WAY_HOME"), false),
        // Starfall Street (plan 34 · PD5) by VAR_PALDEA_STARFALL, starfall_street.txt's count: Cassiopeia's first call,
        // then each of the five bases by its boss beaten (the 850s, kept apart from the gyms' ids PD6 adds)
        (850, "paldeaStarfall", AtLeast("VAR_PALDEA_STARFALL", 1), false),
        (851, "paldeaGiacomo", F("FLAG_PALDEA_STAR_GIACOMO_BEATEN"), false),
        (852, "paldeaMela", F("FLAG_PALDEA_STAR_MELA_BEATEN"), false),
        (853, "paldeaAtticus", F("FLAG_PALDEA_STAR_ATTICUS_BEATEN"), false),
        (854, "paldeaOrtega", F("FLAG_PALDEA_STAR_ORTEGA_BEATEN"), false),
        (855, "paldeaEri", F("FLAG_PALDEA_STAR_ERI_BEATEN"), false),
        // Kitakami (plan 34 · PD10) by VAR_PALDEA_KITAKAMI, kitakami_mossui_town.txt's count: Briar's trip from the academy's hall,
        // Carmine at the head of the bus road, the community centre, Kieran in the square
        (860, "paldeaKitakamiTrip", AtLeast("VAR_PALDEA_KITAKAMI", 1), false),
        (861, "paldeaKitakamiCarmine", AtLeast("VAR_PALDEA_KITAKAMI", 2), false),
        (862, "paldeaKitakamiCenter", AtLeast("VAR_PALDEA_KITAKAMI", 3), false),
        (863, "paldeaKitakamiKieran", AtLeast("VAR_PALDEA_KITAKAMI", 4), false),
        // (PD10's second session: the boards, the festival, the masks and the ogre)
        (864, "paldeaKitakamiBoards", AtLeast("VAR_PALDEA_KITAKAMI", 7), false),
        (865, "paldeaKitakamiFestival", AtLeast("VAR_PALDEA_KITAKAMI", 8), false),
        (866, "paldeaKitakamiHouse", AtLeast("VAR_PALDEA_KITAKAMI", 9), false),
        (867, "paldeaKitakamiPool", AtLeast("VAR_PALDEA_KITAKAMI", 10), false),
        (868, "paldeaKitakamiMask", AtLeast("VAR_PALDEA_KITAKAMI", 11), false),
        (869, "paldeaKitakamiStones", AtLeast("VAR_PALDEA_KITAKAMI", 12), false),
        (870, "paldeaKitakamiRobbery", AtLeast("VAR_PALDEA_KITAKAMI", 13), false),
        (871, "paldeaKitakamiThree", AtLeast("VAR_PALDEA_KITAKAMI", 14), false),
        (872, "paldeaKitakamiDen", AtLeast("VAR_PALDEA_KITAKAMI", 15), false),
        (873, "paldeaKitakamiOgerpon", AtLeast("VAR_PALDEA_KITAKAMI", 16), false),
        // Blueberry Academy (plan 34 · PD11) by VAR_PALDEA_BLUEBERRY, terarium_central_plaza.txt's count: the invitation in the academy's
        // hall, the welcome under the sea, the Terarium shown, the League's club room, its four, and the Champion told
        (880, "paldeaBlueberryInvite", AtLeast("VAR_PALDEA_BLUEBERRY", 1), false),
        (881, "paldeaBlueberryWelcome", AtLeast("VAR_PALDEA_BLUEBERRY", 2), false),
        (882, "paldeaBlueberryTour", AtLeast("VAR_PALDEA_BLUEBERRY", 3), false),
        (883, "paldeaBlueberryClub", AtLeast("VAR_PALDEA_BLUEBERRY", 4), false),
        (884, "paldeaBlueberryFour", AtLeast("VAR_PALDEA_BLUEBERRY", 5), false),
        (885, "paldeaBlueberryKieran", AtLeast("VAR_PALDEA_BLUEBERRY", 6), false),
        // (its second session: the match, Briar's disk, the way down and Terapagos)
        (886, "paldeaBlueberryMatch", AtLeast("VAR_PALDEA_BLUEBERRY", 7), false),
        (887, "paldeaBlueberryBriar", AtLeast("VAR_PALDEA_BLUEBERRY", 8), false),
        (888, "paldeaBlueberryUnderdepths", AtLeast("VAR_PALDEA_BLUEBERRY", 9), false),
        (889, "paldeaBlueberryTerapagos", AtLeast("VAR_PALDEA_BLUEBERRY", 11), false),
        // Mochi Mayhem (plan 34 · PD12) by VAR_PALDEA_MOCHI, Kitakami_Shop.txt's count: the plush, home, the grandparents' house, the
        // square, the community center and its remote control, Nemona gone, the well, the plaza
        (890, "paldeaMochiPlush", AtLeast("VAR_PALDEA_MOCHI", 1), false),
        (891, "paldeaMochiHome", AtLeast("VAR_PALDEA_MOCHI", 3), false),
        (892, "paldeaMochiHouse", AtLeast("VAR_PALDEA_MOCHI", 5), false),
        (893, "paldeaMochiSquare", AtLeast("VAR_PALDEA_MOCHI", 6), false),
        (894, "paldeaMochiCenter", AtLeast("VAR_PALDEA_MOCHI", 7), false),
        (895, "paldeaMochiRemote", AtLeast("VAR_PALDEA_MOCHI", 8), false),
        (896, "paldeaMochiNemona", AtLeast("VAR_PALDEA_MOCHI", 10), false),
        (897, "paldeaMochiWell", AtLeast("VAR_PALDEA_MOCHI", 11), false),
        (898, "paldeaMochiPlaza", AtLeast("VAR_PALDEA_MOCHI", 14), false),
        (899, "paldeaFree", null, false));

    // Carpathia (plan 46 · CP18): the prologue in Vatra Nucului, the evening of the tales to the pony lent, by
    // VAR_CARPATHIA_STORY (vatra_nucului.txt's header has its count). Its ids are the 1000s; CP18's second sitting adds
    // Doina's lab, Mara's lesson, the observatory and Costel's map; later sessions (the gyms) add theirs before carpathiaFree
    private static Objective[] Carpathia => Region(RegionDatabase.Carpathia,
        (1000, "carpathiaDownstairs", AtLeast("VAR_CARPATHIA_STORY", 1), true),
        (1001, "carpathiaChest", AtLeast("VAR_CARPATHIA_STORY", 2), true),
        (1002, "carpathiaWalnut", AtLeast("VAR_CARPATHIA_STORY", 3), true),
        (1003, "carpathiaMorning", AtLeast("VAR_CARPATHIA_STORY", 4), true),
        (1004, "carpathiaFarm", AtLeast("VAR_CARPATHIA_STORY", 5), true),
        (1005, "carpathiaGorge", AtLeast("VAR_CARPATHIA_STORY", 6), true),
        (1006, "carpathiaLesson", AtLeast("VAR_CARPATHIA_STORY", 7), true),
        (1007, "carpathiaObservatory", AtLeast("VAR_CARPATHIA_STORY", 8), true),
        (1008, "carpathiaMap", AtLeast("VAR_CARPATHIA_STORY", 9), true),
        // Plan 46 · CP20: the gyms by how many of Carpathia's badges are held, since the leaders may be beaten in any order,
        // and between them the chapters' I-1 (the clocks bought at Ochișoara's market, VAR_CARPATHIA_MARKET) and I-3 (the
        // zburător's way at the stone faces, VAR_CARPATHIA_ZBURATOR)
        (1010, "carpathiaFirstBadge", CarpathiaBadges(1), false),
        (1011, "carpathiaMarket", AtLeast("VAR_CARPATHIA_MARKET", 1), false),
        (1012, "carpathiaSecondBadge", CarpathiaBadges(2), false),
        (1013, "carpathiaStoneFaces", AtLeast("VAR_CARPATHIA_ZBURATOR", 1), false),
        (1014, "carpathiaThirdBadge", CarpathiaBadges(3), false),
        // Plan 46 · CP21: the chapters' I-2 (Făt-Frumos' tale at the observatory's stall, with a badge) and I-4 (the rival on
        // the pony road, with two)
        (1015, "carpathiaFatFrumos", s => s.Has("FLAG_TALE_FATFRUMOS"), false),
        (1016, "carpathiaPonyRoad", s => s.Has("FLAG_CARPATHIA_RIVAL_ROAD_2"), false),
        // Plan 46 · CP22: the fourth badge (Viorica Ghețaru's at Brumari is one), the Uriași's tale at the giant's bone in
        // the ice cave, a fifth badge, and the chapters' II-3 (Zamfira at the salt lake under Ocna Adâncă)
        (1017, "carpathiaFourthBadge", CarpathiaBadges(4), false),
        (1018, "carpathiaUriasi", s => s.Has("FLAG_TALE_URIASI"), false),
        (1019, "carpathiaFifthBadge", CarpathiaBadges(5), false),
        (1020, "carpathiaSaltMine", s => s.Has("FLAG_CARPATHIA_ZAMFIRA_BEATEN"), false),
        // (plan 46 · CP23) The wooden north: Toma's Grass gym in Șindrilești, his tale at the carved gate, and I-5 at Zugrava
        (1021, "carpathiaSixthBadge", CarpathiaBadges(6), false),
        (1022, "carpathiaMumaPadurii", s => s.Has("FLAG_TALE_MUMAPADURII"), false),
        (1023, "carpathiaBlankWall", s => s.Has("FLAG_CARPATHIA_TEODOR_BEATEN"), false),
        // (plan 46 · CP24) The capital: II-4, the second sun at the arch (six badges), and Lavinia's tale on the opera's stage
        (1024, "carpathiaSecondSun", s => s.Has("FLAG_CARPATHIA_SECOND_SUN_DONE"), false),
        (1025, "carpathiaMiorita", s => s.Has("FLAG_TALE_MIORITA"), false),
        // (CP25) The castle on the crag: Team Zenith's keep and the Stilling machine, and the Ghost gym's tale
        (1026, "carpathiaStronghold", s => s.Has("FLAG_CARPATHIA_STRONGHOLD_DONE"), false),
        (1027, "carpathiaVarcolac", s => s.Has("FLAG_TALE_VARCOLAC"), false),
        // (CP25b) The ridge, the chapters' Act III by VAR_CARPATHIA_RIDGE (CreastaFurtunii.txt's header has its count): the
        // rival at the foot, Teodor on the bend, Zamfira at the tunnel, the crest, Furtunaur, the dawn and the two labs
        (1028, "carpathiaRidgeFoot", AtLeast("VAR_CARPATHIA_RIDGE", 1), false),
        (1029, "carpathiaRidgeBend", AtLeast("VAR_CARPATHIA_RIDGE", 2), false),
        (1030, "carpathiaRidgeTunnel", AtLeast("VAR_CARPATHIA_RIDGE", 3), false),
        (1031, "carpathiaRidgeCrest", AtLeast("VAR_CARPATHIA_RIDGE", 4), false),
        (1032, "carpathiaRidgeCatch", AtLeast("VAR_CARPATHIA_RIDGE", 5), false),
        (1033, "carpathiaRidgeDawn", AtLeast("VAR_CARPATHIA_RIDGE", 6), false),
        (1034, "carpathiaRidgeLabs", AtLeast("VAR_CARPATHIA_RIDGE", 7), false),
        // (CP26) The League in Voioasa's palace, done by the Hall of Fame, and the chapters' L-5, the morning after at home
        (1035, "carpathiaLeague", s => s.Has("CarpathiaHallOfFame"), false),
        (1036, "carpathiaHome", s => s.Has("FLAG_CARPATHIA_HOME_AFTER_LEAGUE"), false),
        (1099, "carpathiaFree", null, false));

    // The Lumiose era (plan 23 · Z21): Hotel Z's welcome by VAR_ZA_STORY (LumioseZA_HotelZ.txt's header has its count).
    // Its ids are the 1100s; the Wild Zones, the Royale and the story (Z22 to Z24) add theirs before zaExplore
    private static Objective[] Lumiose => Region(RegionDatabase.Lumiose,
        (1100, "zaWelcome", AtLeast("VAR_ZA_STORY", 1), true),
        // Plan 23 · Z24: the Royale and the era's chapters, each set by its script (`objective`), never derived: the welcome
        // stores zaExplore (1199), which a later script's `objective` replaces, since the stored number is the one shown
        (1101, "zaRoyale", null, false),
        (1102, "zaMalamar", null, false),
        (1103, "zaClimb", null, false),
        (1104, "zaStarmie", null, false),
        (1105, "zaVictreebel", null, false),
        (1106, "zaDragonite", null, false),
        (1107, "zaRankA", null, false),
        (1198, "zaFree", null, false),
        (1199, "zaExplore", null, false));

    private static readonly Dictionary<string, Objective> ByName = All.ToDictionary(o => o.Name, StringComparer.Ordinal);

    /// <summary>An objective by its name, as <c>objective &lt;name&gt;</c> writes it; null for a name there is none of.</summary>
    public static Objective? Find(string name) => ByName.GetValueOrDefault(name);

    /// <summary>An objective by the number a story variable holds; null for none.</summary>
    public static Objective? ById(int id) => id > 0 ? All.FirstOrDefault(o => o.Id == id) : null;

    /// <summary>
    /// The objective the story is at in a region: the first of the region's derived ones not yet done, or the one a
    /// script stored if that is further along; null in a region with neither.
    /// </summary>
    public static Objective? Current(StoryState story, string region)
    {
        Objective? derived = null;
        foreach (var o in All)
        {
            if (!string.Equals(o.Region, region, StringComparison.OrdinalIgnoreCase)) continue;
            if (o.Done == null || !o.Done(story)) { derived = o; break; }
        }
        var stored = ById(story.Var(Variable));
        if (stored != null && !string.Equals(stored.Region, region, StringComparison.OrdinalIgnoreCase)) stored = null;
        if (derived == null) return stored;
        return stored != null && stored.Id > derived.Id ? stored : derived;
    }

    /// <summary>
    /// The line that says what to do next, with the player's and the rival's names in, in the language chosen; empty
    /// where the region has none yet.
    /// </summary>
    public static string Line(StoryState story, string region) =>
        Current(story, region) is { } o ? PlayerIdentity.Fill(Text.Of(o.Key)) : "";

    /// <summary>
    /// The objective's line as a voice says it (plan 26: the nurse's reminder), in the language in force: the rival's name,
    /// which the player types, said as "your rival" (the user's ruling of 2026-12-02; the language's <c>voiceWords</c>,
    /// a possessive first where the language has a form of its own for it), the player's dropped where it goes gracefully;
    /// null where a name cannot be, and the line is then shown only.
    /// </summary>
    public static string? Spoken(Objective o)
    {
        string line = Text.Of(o.Key);
        if (line.Contains("{rival}", StringComparison.Ordinal))
        {
            line = line.Replace(Text.Of("voiceWords.rivalOfPattern"), Text.Of("voiceWords.rivalOf"), StringComparison.Ordinal)
                .Replace("{rival}", Text.Of("voiceWords.rival"), StringComparison.Ordinal);
            // A sentence that began with the name begins with its capital
            line = System.Text.RegularExpressions.Regex.Replace(line, @"(^|[.!?]\s+)(\p{Ll})", m => m.Groups[1].Value + char.ToUpperInvariant(m.Groups[2].Value[0]));
        }
        return SpokenText.Make(line, _ => null).Spoken;
    }

    /// <summary>The same for a save, in the region it was made in.</summary>
    public static string Line(SaveData save)
    {
        var story = new StoryState();
        story.Restore(save.ToStory());
        return Line(story, save.RegionId);
    }
}
