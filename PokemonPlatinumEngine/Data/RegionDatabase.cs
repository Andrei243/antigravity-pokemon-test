using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Data;

/// <summary>A place on a map where the player is put down, facing a direction.</summary>
public sealed record MapSpot(string Map, int X, int Y, Direction Facing = Direction.Down);

/// <summary>How the player crosses from one region to the next.</summary>
public enum Transport
{
    /// <summary>Not chosen yet: each later link gets its own way of travelling when its region is built.</summary>
    Undecided,
    Boat,
    /// <summary>By air (plan 18 · W4, part b): the later regions' links, Unova's to Kalos and on, once their plans name a departure.</summary>
    Plane
}

/// <summary>
/// One region of the world, from one generation. Regions are separate worlds with their own maps and story; the
/// player starts in the first one and reaches each of the others by finishing the story of the one before it.
/// </summary>
public sealed class Region
{
    public required string Id { get; init; }
    public required string Name { get; init; }
    public required int Generation { get; init; }

    /// <summary>Where a new game in this region begins; null while the region has no maps yet.</summary>
    public MapSpot? Start { get; init; }

    /// <summary>Where the player lands on arriving from the previous region; the start when not set.</summary>
    public MapSpot? Arrival { get; init; }

    /// <summary>Every map (outdoor and indoor) that belongs to this region.</summary>
    public IReadOnlyList<string> Maps { get; init; } = Array.Empty<string>();

    /// <summary>
    /// The open maps of the region (plan 32; plan 33 · GL1): its <c>Data/world3d/&lt;folder&gt;/world.json</c>'s maps,
    /// none for a region whose file says nothing of an open field. They are no maps of <see cref="Maps"/>, which are grid
    /// maps of <c>MapDatabase</c>: a grid room's way out may lead to one.
    /// </summary>
    public IReadOnlyList<string> OpenMaps => OpenWorld.OpenRegions.NamesOf(Id);

    /// <summary>
    /// A side region off the chain (plan 23 · Z17: Hisui, Sinnoh's past): reached by a <see cref="LinkKind.Side"/> link
    /// from its root after the root's Hall of Fame, and left the same way. It is no step of the journey: no harbour sails
    /// to it, Fly neither lands there nor leaves it for another region, a pack's region never joins after it, and its Hall
    /// of Fame moves no other region's rematches. It stands after the chain in <see cref="RegionDatabase.All"/>.
    /// </summary>
    public bool Side { get; init; }

    /// <summary>
    /// The hub (plan 41 · EG1): the one side region that harbours sail to and Fly reaches, unlike a branch (Hisui) whose
    /// own way in and out is its only one.
    /// </summary>
    public bool IsHub => string.Equals(Id, RegionDatabase.Hub, StringComparison.OrdinalIgnoreCase);

    /// <summary>
    /// Whether the rules underfoot here are another region's (plan 41 · EG1): a side region with no story of its own (the
    /// hub) has no Badges, levels or cap, and borrows the furthest finished region's (<c>GameEngine.RulesHere</c>). A
    /// side region with a story (Hisui) keeps its own.
    /// </summary>
    public bool BorrowsRules => Side && !HasStory;

    /// <summary>The story flag set when the player enters this region's Hall of Fame, which ends its story.</summary>
    public string StoryCompleteFlag => $"{Id}HallOfFame";

    /// <summary>
    /// The story flag set when the player first stands in this region (plan 18 · W8): by a new game begun here, by every
    /// crossing into it, and for the region an older save is in as it loads. <c>StoryState.HasEntered</c> also counts a
    /// badge of the region or its Hall of Fame, so a save from before the flag needs nothing more.
    /// </summary>
    public string EnteredFlag => $"{Id}Entered";

    /// <summary>True once the region has maps to play in.</summary>
    public bool IsBuilt => Start != null;

    public MapSpot? ArrivalSpot => Arrival ?? Start;

    /// <summary>
    /// The region's harbour (plan 18 · W8): the tile beside its departure's attendant where every way back into the
    /// region lands, facing the attendant. Null for a region with no departure yet, whose returns land on its arrival.
    /// </summary>
    public MapSpot? Harbour { get; init; }

    /// <summary>Where a return to the region lands: its <see cref="Harbour"/>, or its arrival where it has none.</summary>
    public MapSpot? HarbourSpot => Harbour ?? ArrivalSpot;

    /// <summary>What the region's file holds (plan 18 · W1); null for a region with no file yet.</summary>
    public RegionFile? File { get; init; }

    /// <summary>The pack that adds this region (plan 16 · T14), by its name; null for a region of the game's own.</summary>
    public string? Pack { get; init; }

    /// <summary>The folder of the region's world and music; its lower-cased id when it has no file.</summary>
    public string Folder => File?.Folder is { Length: > 0 } f ? f : Id.ToLowerInvariant();

    /// <summary>The catalogue of models its world's props are looked up in (see <see cref="WorldModels.Catalogue"/>).</summary>
    public string Models => File?.Models is { Length: > 0 } m ? m : Folder;

    /// <summary>The region's overworld map, where Fly, Teleport and a way out noted for Dig land.</summary>
    public string? OverworldMap => File?.Map is { Length: > 0 } m ? m : null;

    /// <summary>Whether a new game here begins with the region's story rather than a Pokémon and a few items.</summary>
    public bool HasStory => File?.HasStory ?? false;

    /// <summary>Whether the region's places change with the seasons (plan 22 · U2: Unova's alone).</summary>
    public bool HasSeasons => File?.HasSeasons ?? false;

    /// <summary>Whether the region's people get about on roller skates (plan 23 · Z1: Kalos's).</summary>
    public bool Skates => File?.Skates ?? false;

    /// <summary>
    /// How the player moves here (plan 30 · FM1): the file's <c>movement</c>, or the four-way grid's
    /// (<see cref="RegionMovement.Grid"/>) where it says nothing, as Sinnoh to Unova do. Asked through
    /// <c>GameEngine.MovementHere</c>, which lays a place's record and the options' MOVEMENT row over it.
    /// </summary>
    public RegionMovement Movement => File?.Movement ?? RegionMovement.Grid;

    /// <summary>
    /// The name of the manner its battles are filmed in (plan 45 · BC1): the file's <c>battleCamera</c>, null where it
    /// names none (Sinnoh's). <c>Graphics.CameraManners.For</c> reads it beside the options' BATTLE CAMERA row.
    /// </summary>
    public string? BattleCamera => File?.BattleCamera;

    /// <summary>How its battles are fought (plan 49 · LB5): the file's <c>battle</c>, in turns where it says nothing. Asked through <c>GameEngine.BattlesHere</c>, which lays the options' BATTLES row over it.</summary>
    public RegionBattles Battle => File?.Battle ?? RegionBattles.Turns;

    /// <summary>The body kit the region's people are drawn in (plan 30); chibi where the file says nothing.</summary>
    public CharacterKit Kit => File?.Kit ?? CharacterKit.Chibi;

    /// <summary>
    /// What the region's outdoors are walked on (plan 32 · OW1): the file's <c>field</c>, or the grid where there is no
    /// file or it says nothing, as every region from Sinnoh to Alola. Asked through <c>GameEngine.Here</c>.
    /// </summary>
    public FieldKind Field => File?.FieldKind ?? FieldKind.Grid;

    /// <summary>The name the introduction offers for the rival; null where the region's rival is its other hero.</summary>
    public string? Rival => File?.Rival;

    /// <summary>
    /// The rival's name for a player of this look: the name the introduction offers, or where the rival is the hero
    /// the player isn't, that hero's (Hoenn's May for the boy, Brendan for the girl; plan 21 · H2). Null for neither.
    /// </summary>
    public string? RivalFor(Core.PlayerLook look) =>
        Rival ?? (look == Core.PlayerLook.Girl ? File?.Rivals?.Girl : File?.Rivals?.Boy);

    /// <summary>The three Pokémon of the professor's briefcase, in the order they are shown.</summary>
    public IReadOnlyList<string> Starters => (IReadOnlyList<string>?)File?.Starters ?? Array.Empty<string>();

    /// <summary>The names of the region's badges, in the order of its Trainer Card (plan 18 · W2).</summary>
    public IReadOnlyList<string> BadgeNames => (IReadOnlyList<string>?)File?.Badges ?? Array.Empty<string>();

    /// <summary>
    /// The badges' names as the game the story is in has them (plan 33 · GL5): the other version's
    /// (<see cref="RegionFile.VersionBadges"/>) where its variable says so, else <see cref="BadgeNames"/>. Only the names
    /// change; the badges are kept by their places.
    /// </summary>
    public IReadOnlyList<string> BadgeNamesIn(StoryState story) =>
        File?.VersionBadges is { } other && other.Badges.Count == BadgeNames.Count && story.Var(other.Variable) == other.Value
            ? other.Badges : BadgeNames;

    /// <summary>The badge each field move asks for here, by the move's name (<c>Cut</c>, <c>RockSmash</c>) to the badge's (plan 18 · W2).</summary>
    public IReadOnlyDictionary<string, string> Gates => (IReadOnlyDictionary<string, string>?)File?.Gates ?? new Dictionary<string, string>();

    /// <summary>The regional Pokédex the region plays by, a PokeAPI identifier (<c>extended-sinnoh</c>, <c>kanto</c>); null for a region with no file (plan 18 · W3).</summary>
    public string? Dex => File?.Dex is { Length: > 0 } d ? d : null;

    /// <summary>Every regional Pokédex the region plays by (plan 23 · Z4: Kalos has three), <see cref="Dex"/> first; empty for a region with none.</summary>
    public IReadOnlyList<string> Dexes =>
        File?.Dexes is { Count: > 0 } many ? many : Dex is { } one ? new[] { one } : Array.Empty<string>();

    /// <summary>The further Pokédexes the story hands over here (<see cref="RegionFile.LaterDexes"/>, plan 33 · GL8).</summary>
    public IReadOnlyList<RegionLaterDex> LaterDexes => (IReadOnlyList<RegionLaterDex>?)File?.LaterDexes ?? Array.Empty<RegionLaterDex>();

    /// <summary><see cref="Dexes"/> and then the further ones: every Pokédex that is this region's.</summary>
    public IEnumerable<string> AllDexes => Dexes.Concat(LaterDexes.Select(d => d.Dex));

    /// <summary>The rule that opens the National Pokédex here, read from the file (plan 18 · W3); the Hall of Fame alone for a region that names none.</summary>
    public NationalUnlock NationalUnlock => NationalUnlock.Parse(File?.NationalUnlock);

    public RegionHeroes Heroes => File?.Heroes ?? new RegionHeroes();

    public RegionProfessor? Professor => File?.Professor;

    /// <summary>
    /// The region's levels for a team that crossed into it (plan 18 · W4; the file's <c>levels</c>): what its wild
    /// Pokémon, trainers and gifts are met at in a game begun in another region. Null where the file maps none.
    /// </summary>
    public LevelMapping? Levels
    {
        get
        {
            if (!levelsRead)
            {
                levels = LevelMapping.From(File?.Levels);
                levelsRead = true;
            }
            return levels;
        }
    }

    private LevelMapping? levels;
    private bool levelsRead;

    /// <summary>The starter the rival takes when the player takes this one: the next in the briefcase, round (grass is answered with fire).</summary>
    public string RivalStarterFor(string playerStarter)
    {
        var list = Starters;
        if (list.Count == 0) return playerStarter;
        int i = -1;
        for (int k = 0; k < list.Count; k++) if (list[k] == playerStarter) i = k;
        return list[(Math.Max(i, 0) + 1) % list.Count];
    }
}

/// <summary>Whether a link is a step of the journey or a branch off it (plan 23 · Z17).</summary>
public enum LinkKind
{
    /// <summary>The chain's way on, from a region to the next (<see cref="RegionDatabase.LinkFrom"/>).</summary>
    Next,

    /// <summary>
    /// A branch to a side region (<see cref="Region.Side"/>; <see cref="RegionDatabase.SideLinksFrom"/>), open once the
    /// root's Hall of Fame is entered and taken by a scene of the root's own (Celestic Town's ruins for Hisui), not an attendant.
    /// </summary>
    Side,

    /// <summary>
    /// The hub's own harbour (plan 41 · EG1): the one link that leaves the hub, whose vessel and departure its attendant
    /// sails to every region entered (<see cref="RegionDatabase.HarbourLinkOf"/>, <see cref="RegionDatabase.LinksFrom"/>).
    /// The ways into the hub are made from each finished region's own harbour and are no links of the table.
    /// </summary>
    Hub
}

/// <summary>The way from one region to the next, open once the first region's story is finished.</summary>
public sealed class RegionLink
{
    public required string From { get; init; }
    public required string To { get; init; }
    public required Transport Transport { get; init; }

    /// <summary>A step of the chain, or a branch to a side region (plan 23 · Z17).</summary>
    public LinkKind Kind { get; init; } = LinkKind.Next;

    /// <summary>The map in <see cref="From"/> where the attendant who takes the player across stands.</summary>
    public string? DepartureMap { get; init; }

    /// <summary>
    /// What the attendant calls the way across, our own word (plan 18 · W4, part b: <c>ship</c>, <c>ferry</c>, <c>plane</c>);
    /// when the link names none, the transport's own (a boat's ship, a plane's plane), and "way" while it is undecided.
    /// </summary>
    public string? Vessel { get; init; }

    /// <summary>
    /// Who takes the player across, for a link a pack's region names (plan 16 · T14): laid onto <see cref="DepartureMap"/>
    /// as the maps load (<c>MapDatabase</c>). Null for the game's own links, whose attendants stand in the region's files.
    /// </summary>
    public MapFile.NpcRecord? Attendant { get; init; }

    /// <summary>The word the attendant's lines use for the way across.</summary>
    public string VesselWord => Vessel is { Length: > 0 } v ? v : Transport switch
    {
        Transport.Boat => "ship",
        Transport.Plane => "plane",
        _ => "way"
    };
}

/// <summary>What happens when the player asks to travel along a link.</summary>
public enum TravelCheck
{
    /// <summary>The player can go now.</summary>
    Ready,

    /// <summary>The region the link leaves from hasn't had its story finished yet.</summary>
    StoryUnfinished,

    /// <summary>The story is finished, but the next region has no maps yet.</summary>
    DestinationNotBuilt
}

/// <summary>
/// The regions in the order the journey takes them (plan 18 · W10, the user's answer of 2026-10-12): Sinnoh first,
/// where every new game begins, then the others in generation order, Kanto, Johto, Hoenn, Unova and so on to Paldea,
/// each reached from the one before by finishing its story (Carpathia, our own tenth, after Paldea since plan 46 · CP18). Nothing leads back from the last, and nothing is asked
/// about where to begin.
/// </summary>
public static class RegionDatabase
{
    public const string Kanto = "Kanto";
    public const string Johto = "Johto";
    public const string Hoenn = "Hoenn";
    public const string Sinnoh = "Sinnoh";
    public const string Unova = "Unova";
    public const string Kalos = "Kalos";
    public const string Alola = "Alola";
    public const string Galar = "Galar";
    public const string Paldea = "Paldea";

    /// <summary>The tenth region, of our own (plan 46): Romania's Carpathians, plains and delta, after Paldea in the chain.</summary>
    public const string Carpathia = "Carpathia";

    /// <summary>Sinnoh's past, a side region off the chain (plan 23 · Z17), reached through Celestic Town's ruins.</summary>
    public const string Hisui = "Hisui";

    /// <summary>Lumiose City in another time, a side era off Kalos (plan 23 · Z21), reached from Lumiose Station after Kalos's Hall of Fame.</summary>
    public const string Lumiose = "Lumiose";

    /// <summary>
    /// The hub (plan 41 · EG1), a small region of our own off the chain between the regions: opened by the second Hall of
    /// Fame (<see cref="HubOpen"/>), sailed to from every finished region's harbour and flown to once entered, with no
    /// story, Pokédex, Badges or levels of its own (<see cref="Region.BorrowsRules"/>). "Hub" is the plan's working word.
    /// </summary>
    public const string Hub = "Hub";

    /// <summary>How many Halls of Fame of the chain open the hub (plan 41, decision 2: the second, when there are two regions to tie).</summary>
    public const int HallsOfFameForTheHub = 2;

    /// <summary>
    /// Whether the hub is open (plan 41 · EG1, decision 2): once the Halls of Fame of two regions of the chain are entered.
    /// A side region's (Hisui's) counts for nothing, as it moves no rematch either.
    /// </summary>
    public static bool HubOpen(StoryState story) =>
        Get(Hub) is { IsBuilt: true } && All.Count(r => !r.Side && story.Has(r.StoryCompleteFlag)) >= HallsOfFameForTheHub;

    private static readonly Region[] regions =
    {
        new()
        {
            Id = Sinnoh, Name = "Sinnoh", Generation = 4, File = RegionFiles.Load(Sinnoh),
            // In the player's room upstairs at home in Twinleaf Town, facing the television, as in Platinum (plan 02 · S4)
            Start = new MapSpot("PlayerHouse2F", 4, 6, Direction.Up),
            // Its harbour (plan 18 · W8): on Canalave's pier, beside the captain who waits there once its Hall of Fame is entered
            Harbour = new MapSpot("Sinnoh", 44, 751, Direction.Right),
            Maps = new[]
            {
                // Plan 35 · BN5: the pasture every PC of the region leads to (a copy of one plan)
                "SinnohPasture",
                // The imported world: the overworld, and the places that are matrices of their own
                "Sinnoh", "LakeVerity", "OreburghGate1F", "OreburghGateB1F", "OreburghMineB1F", "OreburghMineB2F", "RavagedPath", "FloaromaMeadow",
                // Plan 01 · M6: Eterna Forest, the caves of the centre, Amity Square and the Solaceon Ruins' rooms
                "EternaForest", "WaywardCave1F", "WaywardCaveB1F", "MtCoronet1FSouth", "AmitySquare",
                "SolaceonRuinsRoom1", "SolaceonRuinsRoom1NorthwestDeadEnd", "SolaceonRuinsRoom1SoutheastDeadEnd",
                "SolaceonRuinsRoom2", "SolaceonRuinsRoom2NortheastDeadEnd", "SolaceonRuinsRoom2SoutheastDeadEnd",
                "SolaceonRuinsRoom3", "SolaceonRuinsRoom3NorthwestDeadEnd", "SolaceonRuinsRoom3SouthwestDeadEnd",
                "SolaceonRuinsRoom4", "SolaceonRuinsRoom4SoutheastDeadEnd", "SolaceonRuinsRoom5",
                "SolaceonRuinsRoom5SoutheastDeadEnd", "SolaceonRuinsRoom5SouthwestDeadEnd", "SolaceonRuinsRoom6",
                "SolaceonRuinsRoom6NorthwestDeadEnd", "SolaceonRuinsRoom6SoutheastDeadEnd", "SolaceonRuinsRoom7",
                // Plan 01 · M7: the east and the sea
                "RuinManiacCave", "LakeValor", "GreatMarsh", "TrophyGarden",
                "IronIsland1F", "IronIslandB1FLeft", "IronIslandB1FRight", "IronIslandB2FRight", "IronIslandB2FLeft", "IronIslandB3F",
                // Plan 01 · M8: Mt. Coronet's north and summit, Spear Pillar and Lake Acuity
                "MtCoronet1FNorthRoom1", "MtCoronet1FNorthRoom2", "MtCoronet1FTunnelRoom", "MtCoronetB1F", "MtCoronet2F", "MtCoronet3F",
                "MtCoronetOutsideSouth", "MtCoronetOutsideNorth", "MtCoronet4FRooms1And2", "MtCoronet4FRoom3", "MtCoronet5F", "MtCoronet6F",
                "SpearPillar", "LakeAcuity",
                // Plan 01 · M8: Victory Road
                "VictoryRoad1F", "VictoryRoad2F", "VictoryRoadB1F",
                // Plan 01 · M8, part 2: Sendoff Spring and Turnback Cave
                "SendoffSpring", "TurnbackCaveEntrance", "TurnbackCavePillarRoom", "TurnbackCaveGiratinaRoom",
                "TurnbackCavePillar1Room1", "TurnbackCavePillar1Room2", "TurnbackCavePillar1Room3", "TurnbackCavePillar1Room4", "TurnbackCavePillar1Room5", "TurnbackCavePillar1Room6", "TurnbackCavePillar2Room1", "TurnbackCavePillar2Room2", "TurnbackCavePillar2Room3", "TurnbackCavePillar2Room4", "TurnbackCavePillar2Room5", "TurnbackCavePillar2Room6", "TurnbackCavePillar3Room1", "TurnbackCavePillar3Room2", "TurnbackCavePillar3Room3", "TurnbackCavePillar3Room4", "TurnbackCavePillar3Room5", "TurnbackCavePillar3Room6",
                // Plan 01 · M8, part 2: the Distortion World, a floor to a map, and the room Turnback Cave's portal leads to
                "DistortionWorld1F", "DistortionWorldB1F", "DistortionWorldB2F", "DistortionWorldB3F", "DistortionWorldB4F",
                "DistortionWorldB5F", "DistortionWorldB6F", "DistortionWorldB7F", "DistortionWorldGiratinaRoom", "DistortionWorldTurnbackCaveRoom",
                // Plan 01 · M9, part 1: the Gyms rebuilt to the original's plans, with their puzzles
                "EternaGym", "HearthomeGym", "HearthomeGymRoom1", "HearthomeGymRoom2", "HearthomeGymLeaderRoom", "VeilstoneGym", "PastoriaGym", "CanalaveGym", "SnowpointGym",
                "SunyshoreGym", "SunyshoreGymRoom2", "SunyshoreGymRoom3",
                // The rooms of the first chapters (made by hand until plan 01 · M11 laid them out again, but for the houses and the lab)
                "PlayerHouse", "PlayerHouse2F", "RivalHouse", "RivalHouse2F", "PokemonCenter", "PokeMart", "RowanLab",
                "JubilifePokemonCenter", "JubilifePokeMart", "JubilifeBoutique", "JubilifeTV1F", "TrainersSchool", "PoketchCompany",
                "OreburghPokemonCenter", "OreburghPokeMart", "OreburghGym", "FloaromaPokemonCenter", "FloaromaPokeMart",
                "EternaPokemonCenter", "EternaPokeMart", "HearthomePokemonCenter", "HearthomePokeMart", "SolaceonPokemonCenter", "SolaceonPokeMart",
                "VeilstonePokemonCenter", "PastoriaPokemonCenter", "PastoriaPokeMart", "CelesticPokemonCenter", "CanalavePokemonCenter", "CanalavePokeMart",
                "SnowpointPokemonCenter", "SnowpointPokeMart",
                "SunyshorePokemonCenter", "SunyshorePokeMart", "PokemonLeagueSouthPokemonCenter", "PokemonLeagueNorthPokemonCenter",
                // Rebuilt to the original's plans, so its people stand where the original's do: three houses of the
                // in-game trades (plan 06 · R12) and the Valley Windworks' hall (plan 02 · S6)
                "OreburghNorthHouse1F", "EternaCondominiums1F", "SnowpointWestHouse", "ValleyWindworksBuilding",
                // Eterna City's rooms of plan 02 · S6: the cycle shop, the Underground Man's house and Team Galactic's building
                "EternaCycleShop", "EternaUndergroundManHouse",
                "TeamGalacticEternaBuilding1F", "TeamGalacticEternaBuilding2F", "TeamGalacticEternaBuilding3F", "TeamGalacticEternaBuilding4F",
                // Hearthome's rooms of plan 02 · S7: the Contest Hall's lobby and the gate to Route 209
                "ContestHallLobby", "Route209GateToHearthomeCity",
                // Route 209's Lost Tower, its five floors of graves (plan 02 · S7)
                "LostTower1F", "LostTower2F", "LostTower3F", "LostTower4F", "LostTower5F",
                // Hearthome's Poffin House and Pokémon Fan Club (plan 06 · R14c)
                "PoffinHouse", "HearthomeFanClub",
                // Veilstone City's Galactic warehouse, where HM02 lies (plan 02 · S8)
                "VeilstoneGalacticWarehouse",
                // Solaceon Town's Pokémon Day Care, rebuilt to the original's plan (plan 06 · R15)
                "PokemonDayCare",
                // Plan 06 · R17b: the house of the Seal Case in Solaceon Town, the Sunyshore Market, Julia's house and
                // Dr. Footstep's on Route 213, rebuilt to the original's plans
                "SolaceonTownEastHouse", "SunyshoreMarket", "SunyshoreCityNortheastHouse", "FootstepHouse",
                // Plan 02 · S9: the cave of Celestic Town's ruins and the Fuego Ironworks' floor (matrices of the
                // imported world), and the elder's house in Celestic Town, rebuilt to the original's plan
                "CelesticTownCave", "FuegoIronworksBuilding", "CelesticTownNorthHouse",
                // Plan 01 · M9, part 2d: the League's rooms on the original's plans, from the door behind the guard to the Hall of Fame
                "PokemonLeagueElevatorToAaronRoom", "PokemonLeagueAaronRoom", "PokemonLeagueElevatorToBerthaRoom", "PokemonLeagueBerthaRoom",
                "PokemonLeagueElevatorToFlintRoom", "PokemonLeagueFlintRoom", "PokemonLeagueElevatorToLucianRoom", "PokemonLeagueLucianRoom",
                "PokemonLeagueElevatorToChampionRoom", "PokemonLeagueChampionRoom", "PokemonLeagueHallwayToHallOfFame", "PokemonLeagueHallOfFame",
                // Plan 02 · S10: Lake Valor drained, Valor Cavern and Lake Verity as Team Galactic holds it (matrices
                // of the imported world), and the Canalave Library's three floors, rebuilt to the original's plans
                "LakeValorDrained", "ValorCavern", "LakeVerityGalactic", "CanalaveLibrary1F", "CanalaveLibrary2F", "CanalaveLibrary3F",
                // Plan 01 · M10, part a: Victory Road's back rooms (matrices of the imported world), and the Pokémon Centers
                // and Marts of the Battle Zone's three towns
                "VictoryRoad1FRoom1", "VictoryRoad1FRoom2", "VictoryRoad1FRoom3",
                "FightAreaPokemonCenter", "FightAreaPokeMart", "SurvivalAreaPokemonCenter", "SurvivalAreaPokeMart", "ResortAreaPokemonCenter",
                // Plan 02 · S11, part a: Lake Acuity as Team Galactic leaves it (a matrix of the imported world)
                "LakeAcuityGalactic",
                // Plan 02 · S11, part b: Team Galactic's headquarters in Veilstone City, floor by floor on the original's plans
                "GalacticHQ1F", "GalacticHQ2F", "GalacticHQ3F", "GalacticHQ4F", "GalacticHQB1F", "GalacticHQB2F",
                "GalacticHQHall", "GalacticHQLaboratory", "GalacticHQControlRoom",
                // Plan 06 · R16a: the Underground (a matrix of the imported world, come to by the Explorer Kit alone)
                "Underground",
                // Plan 01 · M10, part b: Stark Mountain's rooms, Snowpoint Temple's floors, the islands' forests and the
                // Battle Frontier (matrices of the imported world), and the Ribbon Syndicate's ground floor
                "StarkMountainRoom1", "StarkMountainRoom2", "StarkMountainRoom3",
                "SnowpointTemple1F", "SnowpointTempleB1F", "SnowpointTempleB2F", "SnowpointTempleB3F", "SnowpointTempleB4F", "SnowpointTempleB5F",
                "FullmoonIslandForest", "NewmoonIslandForest", "BattleFrontier", "ResortAreaRibbonSyndicate1F",
                // Plan 02 · S12: Spear Pillar as the Distortion World tears it (a matrix of the imported world)
                "SpearPillarDistorted",
                // Plan 06 · R16b: the Mining Museum, the Game Corner with its prize exchange and the Coin Case's house, the
                // Villa, and Pal Park's lobby and grounds
                "OreburghMiningMuseum", "VeilstoneGameCorner", "VeilstonePrizeExchange", "VeilstoneSoutheastHouse", "ResortAreaVilla",
                "PalParkLobby", "PalPark",
                // Plan 01 · M11, part a: the rooms of the south-west and the centre, on the original's plans
                "TwinleafTownNortheastHouse", "TwinleafTownSouthwestHouse",
                "SandgemTownCounterpartHouse1F", "SandgemTownCounterpartHouse2F", "SandgemTownHouse",
                "JubilifeCityCondominiums1F", "JubilifeCityCondominiums2F", "JubilifeCitySouthHouse1F", "JubilifeCitySouthHouse2F",
                "OreburghCityNorthwestHouse1F", "OreburghCityNorthwestHouse2F", "OreburghNorthHouse2F", "OreburghCityWestHouse",
                "OreburghCityMiddleHouse", "OreburghCityEastHouse1F", "OreburghCityEastHouse2F", "OreburghCitySouthHouse",
                "FlowerShop", "FloaromaTownSoutheastHouse", "FloaromaTownMiddleHouse", "FloaromaMeadowHouse", "Route205House",
                "EternaCitySouthHouse", "EternaCityEastHouse", "EternaCityHerbShop", "EternaCondominiums2F", "EternaCondominiums3F",
                "Route208House", "HearthomeCityNorthwestHouse", "HearthomeCitySoutheastHouse1F", "HearthomeCitySoutheastHouse2F",
                "ForeignBuilding", "HearthomeCityNortheastHouse1F", "HearthomeCityNortheastHouse2F",
                "SolaceonTownNortheastHouse", "SolaceonTownPokemonNewsPress", "SolaceonTownNorthHouse",
                "OldChateau", "OldChateauDiningArea", "OldChateauWestRoom", "OldChateauEastRoom", "OldChateauCorridor",
                "OldChateauBackWestRoom", "OldChateauBackMiddleWestRoom", "OldChateauBackMiddleRoom", "OldChateauBackMiddleEastRoom",
                "OldChateauBackEastRoom",
                // Plan 02 · S13: Verity Cavern and Acuity Cavern (matrices of the imported world), and the Vista
                // Lighthouse's gallery and lift, rebuilt to the original's plans
                "VerityCavern", "AcuityCavern", "VistaLighthouse", "VistaLighthouseElevator",
                // Plan 06 · R18a: the Battle Tower's lobby, lift, corridors, battle rooms and Battle Salon
                "BattleTower", "BattleTowerElevator", "BattleTowerCorridor", "BattleTowerBattleRoom",
                "BattleTowerCorridorMulti", "BattleTowerMultiBattleRoom", "BattleTowerBattleSalon",
                // Plan 01 · M11, part b: the rooms of the east and the sea, on the original's plans
                "CafeCabin", "VeilstoneCitySouthwestHouse", "VeilstoneCityNorthwestHouse", "VeilstoneCityNortheastHouse",
                "SevenStarsRestaurant", "GrandLakeValorLakefrontEastHouse", "GrandLakeValorLakefrontWestHouse",
                "GrandLakeRoute213Lobby", "GrandLakeRoute213EastHouse", "GrandLakeRoute213NorthwestHouse", "GrandLakeRoute213NortheastHouse",
                "PastoriaCityMiddleHouse", "PastoriaCityNorthHouse", "PastoriaCityNortheastHouse", "PastoriaCitySouthwestHouse",
                "PastoriaCityObservatoryGate1F", "PastoriaCityObservatoryGate2F",
                "PokemonMansion", "PokemonMansionMaidsRoomWest", "PokemonMansionMaidsRoomMiddle", "PokemonMansionMaidsRoomEast",
                "PokemonMansionOffice", "Route221House",
                "CanalaveCitySoutheastHouse", "CanalaveCitySailorEldritchHouse", "CanalaveCityWestHouse", "IronIslandHouse",
                // Plan 06 · R18b: the Battle Factory's lobby, corridor and battle room
                "BattleFactory", "BattleFactoryCorridor", "BattleFactoryBattleRoom",
                // Plan 01 · M11, part c: the rooms of the north and of the Battle Zone, on the original's plans
                "CelesticTownNorthwestHouse", "CelesticTownNortheastHouse", "CelesticTownSouthwestHouse",
                "Route216House", "Route217WestHouse", "Route217NortheastHouse", "Route222EastHouse", "Route222WestHouse",
                "SunyshoreCityWestHouse", "SunyshoreCityNorthwestHouse", "SunyshoreCityEastHouse",
                // Plan 39 · CR1: the craftswoman's workshop behind Sunyshore City's door 8, a map of ours
                "SunyshoreWorkshop",
                // Plan 39 · CR8: the workshop's berry garden behind its back door, a map of ours
                "SunyshoreGarden",
                // Plan 36 · TR2: the training hall, a map of ours standing for Sunyshore City's unused door 7
                "SunyshoreTrainingHall",
                // Plan 44 · SD3: Lockwork's cell behind the Fight Area quay's containers, a room of ours
                "LockworkCellSinnoh",
                "FightAreaMiddleHouse", "FightAreaSouthHouse", "Route225House", "SurvivalAreaSouthHouse",
                "Route226House", "Route227House", "Route228SouthHouse", "ResortAreaHouse",
                "ResortAreaRibbonSyndicate2F", "ResortAreaRibbonSyndicateElevator",
                // Plan 06 · R18c: the Battle Hall's lobby, passage and stage, and the Battle Castle's lobby, valet's room and throne room
                "BattleHall", "BattleHallCorridor", "BattleHallStage",
                "BattleCastle", "BattleCastleCorridor", "BattleCastleBattleRoom",
                // Plan 01 · M11, part d: the gate houses, on the original's plans
                "Route218GateToJubilifeCity", "Route218GateToCanalaveCity", "Route208GateToHearthomeCity", "Route215GateToVeilstoneCity",
                "Route213GateToPastoriaCity", "Route222GateToSunyshoreCity", "Route228GateToRoute226",
                "Route212GateToHearthomeCity", "Route225GateToFightArea", "Route214GateToVeilstoneCity",
                "Route206CyclingRoadNorthGate", "Route206CyclingRoadSouthGate",
                "HearthomeCityWestGateToAmitySquare", "HearthomeCityEastGateToAmitySquare", "BattleFrontierGateToFightArea",
                // Plan 01 · M11, part d: the tutors' and the two move men's houses
                "Route210GrandmaWilmaHouse", "Route212House", "PastoriaCityEastHouse", "CanalaveCityEastHouse",
                "SnowpointCityEastHouse", "SurvivalAreaNorthHouse", "Route228NorthHouse",
                // Plan 01 · M11, part d: Veilstone's Department Store and its lift
                "VeilstoneStore1F", "VeilstoneStore2F", "VeilstoneStore3F", "VeilstoneStore4F", "VeilstoneStore5F", "VeilstoneStoreB1F",
                "VeilstoneStoreElevator",
                // Plan 47 · WD7a: the clothing floor between the fourth floor and the roof (a room of ours)
                "VeilstoneStoreWear",
                // Plan 01 · M11, part d: the Global Terminal's three floors
                "GlobalTerminal1F", "GlobalTerminal2F", "GlobalTerminal3F",
                // Plan 01 · M11, part d: the viewing gallery over Pal Park's lobby
                "PalParkGallery",
                // Plan 01 · M11, part d: the floor above and the floor below each Pokémon Center, on the original's plans
                "CanalavePokemonCenter2F", "CanalavePokemonCenterB1F", "CelesticPokemonCenter2F",
                "CelesticPokemonCenterB1F", "EternaPokemonCenter2F", "EternaPokemonCenterB1F", "FightAreaPokemonCenter2F",
                "FightAreaPokemonCenterB1F", "FloaromaPokemonCenter2F", "FloaromaPokemonCenterB1F",
                "HearthomePokemonCenter2F", "HearthomePokemonCenterB1F", "JubilifePokemonCenter2F",
                "JubilifePokemonCenterB1F", "OreburghPokemonCenter2F", "OreburghPokemonCenterB1F",
                "PastoriaPokemonCenter2F", "PastoriaPokemonCenterB1F", "PokemonCenter2F", "PokemonCenterB1F",
                "PokemonLeagueNorthPokemonCenter2F", "PokemonLeagueNorthPokemonCenterB1F",
                "PokemonLeagueSouthPokemonCenter2F", "PokemonLeagueSouthPokemonCenterB1F", "ResortAreaPokemonCenter2F",
                "ResortAreaPokemonCenterB1F", "SnowpointPokemonCenter2F", "SnowpointPokemonCenterB1F",
                "SolaceonPokemonCenter2F", "SolaceonPokemonCenterB1F", "SunyshorePokemonCenter2F",
                "SunyshorePokemonCenterB1F", "SurvivalAreaPokemonCenter2F", "SurvivalAreaPokemonCenterB1F",
                "VeilstonePokemonCenter2F", "VeilstonePokemonCenterB1F",
                // Plan 06 · R18d: the Battle Arcade's lobby, corridor and game room
                "BattleArcade", "BattleArcadeCorridor", "BattleArcadeBattleRoom",
                // Plan 02 · S15, part c: the Battleground in the Survival Area, on the original's plan, and Spear Pillar
                // with Dialga's rift and with Palkia's
                "Battleground", "SpearPillarDialga", "SpearPillarPalkia",
                // Plan 29 · LS11a: the Hall of Origin and the Harbor Inn
                "HallOfOrigin", "CanalaveHarborInn",
                // Plan 01 · M11, the last rooms: the floors over the Pokétch Company's, on the original's plans
                "PoketchCompany2F", "PoketchCompany3F",
                // Plan 14 · B8: the Battle Frontier's annex, its lobby and the Battle Dome's hall (maps of ours)
                "BattleFrontierAnnex", "BattleDome",
                // Plan 37 · FC7: the cups' stadium off the annex's lobby (a map of ours)
                "BattleFrontierStadium",
                // Plan 14 · B9: the Battle Palace's and the Battle Arena's halls in the annex (maps of ours)
                "BattlePalace", "BattleArena",
                // Plan 14 · B10: the Battle Pike's hall of doors and its room, and the Battle Pyramid's floor (maps of ours)
                "BattlePike", "BattlePikeRoom", "BattlePyramidFloor",
                // Plan 44 · SD8: the delve's floor, laid afresh from a run's seed (a map of ours)
                "DelveFloor",
                // Plan 14 · B11: the World Tournament's hall in the annex (a map of ours)
                "WorldTournamentHall",
                // Plan 14 · B15: the Masters' Hall off the annex's lobby (a map of ours)
                "MastersHall",
            }.Concat(Models.Underground.Hideaways.MapNames).ToArray()
        },
        new()
        {
            Id = Kanto, Name = "Kanto", Generation = 1, File = RegionFiles.Load(Kanto),
            // FireRed's Kanto, read by the GBA reader (plan 19 · K1). A new game begun there wakes in the player's room
            // upstairs, as FireRed's does (plan 19 · K3: the original's warp to the bedroom's 6, 6), with nothing; a
            // Champion come across from Sinnoh steps out before the player's house in Pallet Town, on the overworld
            Start = new MapSpot("PalletTown_PlayersHouse_2F", 6, 6, Direction.Up),
            Arrival = new MapSpot("Kanto", 66, 268, Direction.Down),
            // Its harbour (plan 18 · W8): on Vermilion City's quay, before the captain
            Harbour = new MapSpot("Kanto", 301, 229, Direction.Down),
            Maps = new[]
            {
                // Plan 35 · BN5: the pasture every PC of the region leads to (a copy of one plan)
                "KantoPasture",
                "Kanto",
                // Plan 44 · SD3: Lockwork's cell at Vermilion City's harbour, a room of ours
                "LockworkCellKanto",
                // Plan 47 · WD7a: the department store's clothing floor (a room of ours, reached by its lift)
                "CeladonCity_DepartmentStore_6F",
                // Plan 19 · K1: Pallet Town's rooms and Viridian City's, each a matrix of the import built from its layout
                "PalletTown_PlayersHouse_1F", "PalletTown_PlayersHouse_2F", "PalletTown_RivalsHouse", "PalletTown_ProfessorOaksLab",
                "ViridianCity_House", "ViridianCity_Gym", "ViridianCity_School", "ViridianCity_Mart",
                "ViridianCity_PokemonCenter_1F", "ViridianCity_PokemonCenter_2F",
                // Plan 19 · K2: Viridian Forest, Route 2's rooms and Route 22's gate
                "ViridianForest", "Route2_ViridianForest_SouthEntrance", "Route2_House", "Route2_EastBuilding",
                "Route2_ViridianForest_NorthEntrance", "Route22_NorthEntrance",
                // Plan 19 · K3: Pewter City's rooms
                "PewterCity_Museum_1F", "PewterCity_Museum_2F", "PewterCity_Gym", "PewterCity_Mart", "PewterCity_House1",
                "PewterCity_PokemonCenter_1F", "PewterCity_PokemonCenter_2F", "PewterCity_House2",
                // Plan 19 · K4: Mt. Moon, Route 4's Pokémon Center, Cerulean City's rooms and Bill's Sea Cottage
                "MtMoon_1F", "MtMoon_B1F", "MtMoon_B2F", "Route4_PokemonCenter_1F", "Route4_PokemonCenter_2F",
                "CeruleanCity_House1", "CeruleanCity_House2", "CeruleanCity_House3", "CeruleanCity_PokemonCenter_1F",
                "CeruleanCity_PokemonCenter_2F", "CeruleanCity_Gym", "CeruleanCity_BikeShop", "CeruleanCity_Mart",
                "CeruleanCity_House4", "CeruleanCity_House5", "Route25_SeaCottage",
                // Plan 19 · K4, part b: Vermilion City's rooms, the Underground Path, Route 11's gate, the S.S. Anne
                // and Diglett's Cave
                "VermilionCity_House1", "VermilionCity_PokemonCenter_1F", "VermilionCity_PokemonCenter_2F",
                "VermilionCity_PokemonFanClub", "VermilionCity_House2", "VermilionCity_Mart", "VermilionCity_Gym",
                "VermilionCity_House3", "UndergroundPath_NorthEntrance", "UndergroundPath_NorthSouthTunnel",
                "UndergroundPath_SouthEntrance", "Route11_EastEntrance_1F", "Route11_EastEntrance_2F",
                "SSAnne_Exterior", "SSAnne_1F_Corridor", "SSAnne_2F_Corridor", "SSAnne_3F_Corridor", "SSAnne_B1F_Corridor",
                "SSAnne_Deck", "SSAnne_Kitchen", "SSAnne_CaptainsOffice", "SSAnne_1F_Room1", "SSAnne_1F_Room2",
                "SSAnne_1F_Room3", "SSAnne_1F_Room4", "SSAnne_1F_Room5", "SSAnne_1F_Room7", "SSAnne_1F_Room6",
                "SSAnne_2F_Room1", "SSAnne_2F_Room2", "SSAnne_2F_Room3", "SSAnne_2F_Room4", "SSAnne_2F_Room5",
                "SSAnne_2F_Room6", "SSAnne_B1F_Room1", "SSAnne_B1F_Room2", "SSAnne_B1F_Room3", "SSAnne_B1F_Room4",
                "SSAnne_B1F_Room5", "DiglettsCave_NorthEntrance", "DiglettsCave_B1F", "DiglettsCave_SouthEntrance",
                // Plan 19 · K5, part a: Route 10's Pokémon Center, Rock Tunnel, Lavender Town's rooms, the Pokémon Tower,
                // the Underground Path between Routes 7 and 8 and the gates of Routes 7 and 8
                "Route10_PokemonCenter_1F", "Route10_PokemonCenter_2F", "RockTunnel_1F", "RockTunnel_B1F",
                "LavenderTown_PokemonCenter_1F", "LavenderTown_PokemonCenter_2F", "LavenderTown_VolunteerPokemonHouse",
                "LavenderTown_House1", "LavenderTown_House2", "LavenderTown_Mart", "PokemonTower_1F", "PokemonTower_2F",
                "PokemonTower_3F", "PokemonTower_4F", "PokemonTower_5F", "PokemonTower_6F", "PokemonTower_7F",
                "UndergroundPath_WestEntrance", "UndergroundPath_EastWestTunnel", "UndergroundPath_EastEntrance",
                "Route7_EastEntrance", "Route8_WestEntrance",
                // Plan 19 · K5, part b: Celadon City's rooms, the Rocket Hideout, Routes 16's and 12's rooms, Saffron
                // City's rooms, Silph Co. and the gates of Routes 5 and 6
                "CeladonCity_Condominiums_1F", "CeladonCity_Condominiums_2F", "CeladonCity_Condominiums_3F",
                "CeladonCity_Condominiums_Roof", "CeladonCity_Condominiums_RoofRoom", "CeladonCity_DepartmentStore_1F",
                "CeladonCity_DepartmentStore_2F", "CeladonCity_DepartmentStore_3F", "CeladonCity_DepartmentStore_4F",
                "CeladonCity_DepartmentStore_5F", "CeladonCity_DepartmentStore_Elevator", "CeladonCity_DepartmentStore_Roof",
                "CeladonCity_GameCorner", "CeladonCity_GameCorner_PrizeRoom", "CeladonCity_Gym", "CeladonCity_Hotel",
                "CeladonCity_House1", "CeladonCity_PokemonCenter_1F", "CeladonCity_PokemonCenter_2F", "CeladonCity_Restaurant",
                "RocketHideout_B1F", "RocketHideout_B2F", "RocketHideout_B3F", "RocketHideout_B4F", "RocketHideout_Elevator",
                "Route16_House", "Route16_NorthEntrance_1F", "Route16_NorthEntrance_2F", "Route12_FishingHouse",
                "Route12_NorthEntrance_1F", "Route12_NorthEntrance_2F", "SaffronCity_CopycatsHouse_1F",
                "SaffronCity_CopycatsHouse_2F", "SaffronCity_Dojo", "SaffronCity_Gym", "SaffronCity_House", "SaffronCity_Mart",
                "SaffronCity_MrPsychicsHouse", "SaffronCity_PokemonCenter_1F", "SaffronCity_PokemonCenter_2F",
                "SaffronCity_PokemonTrainerFanClub", "SilphCo_1F", "SilphCo_2F", "SilphCo_3F", "SilphCo_4F", "SilphCo_5F",
                "SilphCo_6F", "SilphCo_7F", "SilphCo_8F", "SilphCo_9F", "SilphCo_10F", "SilphCo_11F", "SilphCo_Elevator",
                "Route5_SouthEntrance", "Route6_NorthEntrance",
                // Plan 19 · K6, part a: the gates of Routes 15 and 18, Fuchsia City's rooms and the Safari Zone
                "Route15_WestEntrance_1F", "Route15_WestEntrance_2F", "Route18_EastEntrance_1F", "Route18_EastEntrance_2F",
                "FuchsiaCity_SafariZone_Entrance", "FuchsiaCity_Mart", "FuchsiaCity_SafariZone_Office", "FuchsiaCity_Gym",
                "FuchsiaCity_House1", "FuchsiaCity_PokemonCenter_1F", "FuchsiaCity_PokemonCenter_2F",
                "FuchsiaCity_WardensHouse", "FuchsiaCity_House2", "FuchsiaCity_House3",
                "SafariZone_Center", "SafariZone_East", "SafariZone_North", "SafariZone_West", "SafariZone_Center_RestHouse",
                "SafariZone_East_RestHouse", "SafariZone_North_RestHouse", "SafariZone_West_RestHouse", "SafariZone_SecretHouse",
                // Plan 19 · K6, part b: the Seafoam Islands, the Power Plant, Cinnabar Island's rooms and the Pokémon Mansion
                "SeafoamIslands_1F", "SeafoamIslands_B1F", "SeafoamIslands_B2F", "SeafoamIslands_B3F", "SeafoamIslands_B4F",
                "PowerPlant", "CinnabarIsland_Gym", "CinnabarIsland_PokemonLab_Entrance", "CinnabarIsland_PokemonLab_Lounge",
                "CinnabarIsland_PokemonLab_ResearchRoom", "CinnabarIsland_PokemonLab_ExperimentRoom",
                "CinnabarIsland_PokemonCenter_1F", "CinnabarIsland_PokemonCenter_2F", "CinnabarIsland_Mart",
                "PokemonMansion_1F", "PokemonMansion_2F", "PokemonMansion_3F", "PokemonMansion_B1F",
                // Plan 19 · K7: Victory Road, the Indigo Plateau's Pokémon Center, the Pokémon League's rooms, and One
                // Island with its rooms
                "VictoryRoad_1F", "VictoryRoad_2F", "VictoryRoad_3F", "IndigoPlateau_PokemonCenter_1F",
                "IndigoPlateau_PokemonCenter_2F", "PokemonLeague_LoreleisRoom", "PokemonLeague_BrunosRoom",
                "PokemonLeague_AgathasRoom", "PokemonLeague_LancesRoom", "PokemonLeague_ChampionsRoom",
                "PokemonLeague_HallOfFame", "OneIsland", "OneIsland_PokemonCenter_1F", "OneIsland_PokemonCenter_2F",
                "OneIsland_House1", "OneIsland_House2", "OneIsland_Harbor",
                // Plan 19 · K9, part a: the Ember Spa, Mt. Ember, Two Island and Three Island with their rooms
                "OneIsland_KindleRoad_EmberSpa", "MtEmber_Exterior", "MtEmber_SummitPath_1F", "MtEmber_SummitPath_2F",
                "MtEmber_SummitPath_3F", "MtEmber_Summit", "MtEmber_RubyPath_1F", "MtEmber_RubyPath_B1F",
                "MtEmber_RubyPath_B2F", "MtEmber_RubyPath_B3F", "MtEmber_RubyPath_B4F", "MtEmber_RubyPath_B5F",
                "MtEmber_RubyPath_B1F_Stairs", "MtEmber_RubyPath_B2F_Stairs", "TwoIsland", "TwoIsland_JoyfulGameCorner",
                "TwoIsland_House", "TwoIsland_PokemonCenter_1F", "TwoIsland_PokemonCenter_2F", "TwoIsland_Harbor",
                "TwoIsland_CapeBrink_House", "ThreeIsland", "ThreeIsland_BerryForest", "ThreeIsland_DunsparceTunnel",
                "ThreeIsland_House1", "ThreeIsland_PokemonCenter_1F", "ThreeIsland_PokemonCenter_2F", "ThreeIsland_Mart",
                "ThreeIsland_House2", "ThreeIsland_House3", "ThreeIsland_House4", "ThreeIsland_House5", "ThreeIsland_Harbor",
                // Plan 19 · K9, part b: Four to Seven Island with their rooms and caves, and Cerulean Cave
                "FourIsland", "FourIsland_IcefallCave_Entrance", "FourIsland_IcefallCave_1F", "FourIsland_IcefallCave_B1F",
                "FourIsland_IcefallCave_Back", "FourIsland_PokemonDayCare", "FourIsland_PokemonCenter_1F", "FourIsland_PokemonCenter_2F",
                "FourIsland_House1", "FourIsland_LoreleisHouse", "FourIsland_Harbor", "FourIsland_House2", "FourIsland_Mart",
                "FiveIsland", "FiveIsland_RocketWarehouse", "FiveIsland_LostCave_Entrance", "FiveIsland_LostCave_Room1",
                "FiveIsland_LostCave_Room2", "FiveIsland_LostCave_Room3", "FiveIsland_LostCave_Room4", "FiveIsland_LostCave_Room5",
                "FiveIsland_LostCave_Room6", "FiveIsland_LostCave_Room7", "FiveIsland_LostCave_Room8", "FiveIsland_LostCave_Room9",
                "FiveIsland_LostCave_Room10", "FiveIsland_LostCave_Room11", "FiveIsland_LostCave_Room12", "FiveIsland_LostCave_Room13",
                "FiveIsland_LostCave_Room14", "FiveIsland_PokemonCenter_1F", "FiveIsland_PokemonCenter_2F", "FiveIsland_Harbor",
                "FiveIsland_House1", "FiveIsland_House2", "FiveIsland_ResortGorgeous_House", "SixIsland", "SixIsland_DottedHole_1F",
                "SixIsland_DottedHole_B1F", "SixIsland_DottedHole_B2F", "SixIsland_DottedHole_B3F", "SixIsland_DottedHole_B4F",
                "SixIsland_DottedHole_SapphireRoom", "SixIsland_PatternBush", "SixIsland_AlteringCave", "SixIsland_PokemonCenter_1F",
                "SixIsland_PokemonCenter_2F", "SixIsland_Harbor", "SixIsland_House", "SixIsland_Mart", "SixIsland_WaterPath_House1",
                "SixIsland_WaterPath_House2", "SevenIsland", "SevenIsland_TanobyRuins_MoneanChamber", "SevenIsland_TanobyRuins_LiptooChamber",
                "SevenIsland_TanobyRuins_WeepthChamber", "SevenIsland_TanobyRuins_DilfordChamber", "SevenIsland_TanobyRuins_ScufibChamber",
                "SevenIsland_TanobyRuins_RixyChamber", "SevenIsland_TanobyRuins_ViapoisChamber", "SevenIsland_SevaultCanyon_TanobyKey",
                "SevenIsland_House_Room1", "SevenIsland_Mart", "SevenIsland_PokemonCenter_1F", "SevenIsland_PokemonCenter_2F",
                "SevenIsland_Harbor", "SevenIsland_SevaultCanyon_House", "CeruleanCave_1F", "CeruleanCave_2F", "CeruleanCave_B1F",
                // Plan 37 · FC6: the Trainer Tower's lobby, its floor laid for each of the eight, and its roof (rooms of ours)
                "TrainerTowerLobby", "TrainerTowerFloor", "TrainerTowerRoof",
            }
        },
        new()
        {
            Id = Johto, Name = "Johto", Generation = 2, File = RegionFiles.Load(Johto),
            // HeartGold's Johto, read by the second DS reader (plan 20 · J2). A new game begun there wakes in the
            // player's room upstairs in New Bark Town with nothing, as HeartGold's does (plan 20 · J4, the chapter); a
            // Champion of Kanto who sails on stands before the player's house (plan 20's decision 1), on the region's
            // own overworld, Johto and Kanto on one grid
            Start = new MapSpot("NewBark_PlayersHouse_2F", 4, 9, Direction.Up),
            Arrival = new MapSpot("Johto", 695, 397, Direction.Down),
            // Its harbour (plan 18 · W8): in Olivine's port hall, before the sailor at the quay's door
            Harbour = new MapSpot("Olivine_PortHall", 7, 8, Direction.Down),
            Maps = new[]
            {
                // Plan 35 · BN5: the pasture every PC of the region leads to (a copy of one plan)
                "JohtoPasture",
                "Johto",
                // Plan 44 · SD3: Lockwork's cell at Olivine's port, a room of ours
                "LockworkCellJohto",
                // Plan 47 · WD7a: the department store's clothing floor (a room of ours, reached by its lift)
                "Goldenrod_DeptStore_7F",
                // Plan 20 · J2: New Bark Town's rooms, Route 29's gate house, Cherrygrove City's rooms and Routes 30 and 31's
                "NewBark_PlayersHouse_1F", "NewBark_PlayersHouse_2F", "NewBark_RivalsHouse_1F", "NewBark_RivalsHouse_2F",
                "NewBark_ElmsLab", "NewBark_ElmsHouse", "NewBark_SouthwestHouse", "Route29_Route46Gate",
                "Cherrygrove_PokemonCenter_1F", "Cherrygrove_PokemonCenter_B1F", "Cherrygrove_Mart", "Cherrygrove_GuideGentsHouse",
                "Cherrygrove_SouthwestHouse", "Cherrygrove_SoutheastHouse",
                "Route30_ApricornHouse", "Route30_MrPokemonsHouse", "Route31_VioletGate",
                // and Violet City's
                "Violet_PokemonCenter_1F", "Violet_PokemonCenter_B1F", "Violet_Mart", "Violet_PokemonSchool",
                "Violet_NorthwestHouse", "Violet_TradeHouse", "Violet_Route36Gate",
                // Plan 20 · J2, part b: Violet's Gym, Sprout Tower, Route 32's Pokémon Center and gate house
                "Violet_Gym", "SproutTower_1F", "SproutTower_2F", "SproutTower_3F",
                "Route32_PokemonCenter_1F", "Route32_PokemonCenter_B1F", "Route32_RuinsOfAlphGate",
                // Plan 20 · J5: the Ruins of Alph's research centre, chambers and gate house to Route 36, Union Cave,
                // Azalea Town's rooms and its gate house to Ilex Forest
                "RuinsOfAlph_ResearchCenter", "RuinsOfAlph_SouthwestChamber", "RuinsOfAlph_NorthwestChamber",
                "RuinsOfAlph_NortheastChamber", "RuinsOfAlph_SoutheastChamber", "Route36_RuinsOfAlphGate",
                "UnionCave_1F", "UnionCave_B1F", "UnionCave_B2F",
                "Azalea_PokemonCenter_1F", "Azalea_PokemonCenter_B1F", "Azalea_Mart", "Azalea_KurtsHouse",
                "Azalea_CharcoalKiln", "Azalea_IlexForestGate",
                // Plan 20 · J5, part b: Ilex Forest, Route 34, Goldenrod City, Routes 35 to 37, the National Park and Ecruteak City
                "IlexForest", "Route34_IlexForestGate", "Route34_DayCare", "Goldenrod_PokemonCenter_1F",
                "Goldenrod_PokemonCenter_B1F", "Goldenrod_FlowerShop", "Goldenrod_BikeShop", "Goldenrod_BillsHouse",
                "Goldenrod_NameRatersHouse", "Goldenrod_FriendshipHouse", "Goldenrod_NortheastHouse", "Goldenrod_Gym",
                "Goldenrod_GameCorner", "Goldenrod_DeptStore_1F", "Goldenrod_DeptStore_2F", "Goldenrod_DeptStore_3F",
                "Goldenrod_DeptStore_4F", "Goldenrod_DeptStore_5F", "Goldenrod_DeptStore_6F", "Goldenrod_RadioTower_1F",
                "Goldenrod_Underground", "Route35_GoldenrodGate", "Route35_NationalParkGate", "NationalPark",
                "Route36_NationalParkGate", "Ecruteak_PokemonCenter_1F", "Ecruteak_PokemonCenter_B1F", "Ecruteak_Mart",
                "Ecruteak_DanceTheater", "Ecruteak_SouthwestHouse", "Ecruteak_DowsingHouse", "Ecruteak_BellTowerGate",
                "BurnedTower_1F", "BurnedTower_B1F",
                // Plan 20 · J7: the Slowpoke Well, the Azalea and Ecruteak Gyms and the Department Store's lift
                "SlowpokeWell_Entrance", "SlowpokeWell_B1F", "SlowpokeWell_B2F", "Azalea_GymEntrance", "Azalea_Gym",
                "Ecruteak_Gym", "Goldenrod_DeptStore_Elevator",
                // Plan 20 · J8: the west and the sea
                "Route38_EcruteakGate", "Route39_MoomooFarmHouse", "Route39_MoomooFarmStable", "Olivine_PokemonCenter_1F",
                "Olivine_PokemonCenter_B1F", "Olivine_Mart", "Olivine_Cafe", "Olivine_Gym", "Olivine_NorthHouse",
                "Olivine_NortheastHouse", "Olivine_NorthwestHouse", "Olivine_PortHall", "OlivineLighthouse_1F",
                "OlivineLighthouse_2F", "OlivineLighthouse_3F", "OlivineLighthouse_4F", "OlivineLighthouse_5F",
                "OlivineLighthouse_Ledge", "OlivineLighthouse_LightRoom", "Route40_FrontierGate", "Cianwood_PokemonCenter_1F",
                "Cianwood_PokemonCenter_B1F", "Cianwood_Gym", "Cianwood_Pharmacy", "Cianwood_KirksHouse", "Cianwood_CentralHouse",
                "Cianwood_NorthHouse", "Cianwood_PhotoStudio", "WhirlIslands_1F", "WhirlIslands_B1F", "WhirlIslands_B2F",
                // Plan 20 · J9: the lighthouse's lift
                "OlivineLighthouse_Elevator",
                // Plan 20 · J8, part b, and J9, part b: Route 47's gate, Cliff Cave and the Safari Zone with its gate
                "CliffEdgeGate", "CliffCave", "SafariZoneGate_PokemonCenter_1F", "SafariZoneGate_PokemonCenter_B1F",
                "SafariZone_Gate", "SafariZone",
                // Plan 20 · J10, part a: the north, from Route 42's gate to the Dragon's Den and the Dark Cave
                "Route42_EcruteakGate", "MtMortar_1F", "MtMortar_1F_Back", "MtMortar_2F", "MtMortar_B1F",
                "Mahogany_PokemonCenter_1F", "Mahogany_PokemonCenter_B1F", "Mahogany_SouvenirShop", "Mahogany_EastHouse",
                "Mahogany_Gym", "Mahogany_Gym_2", "Mahogany_Gym_3", "Route43_MahoganyGate", "Route43_Gate",
                "LakeOfRage_HiddenPowerHouse", "LakeOfRage_FishingGuruHouse",
                "IcePath_1F", "IcePath_B1F", "IcePath_B2F", "IcePath_B3F",
                "Blackthorn_PokemonCenter_1F", "Blackthorn_PokemonCenter_B1F", "Blackthorn_Mart", "Blackthorn_Gym",
                "Blackthorn_WestHouse", "Blackthorn_EastHouse", "Blackthorn_MoveTutorHouse",
                "DragonsDen_Entrance", "DragonsDen", "DragonsDen_Shrine", "DarkCave_Route31Side", "DarkCave_Route45Side",
                // Plan 20 · J10, part b: Routes 26 and 27, Tohjo Falls, the League's gate, Victory Road and the Plateau
                "Route26_NorthHouse", "Route26_WeekSiblingsHouse", "Route27_House", "TohjoFalls", "TohjoFalls_HiddenRoom",
                "Route22_LeagueReceptionGate", "IndigoVictoryRoad_1F", "IndigoVictoryRoad_2F", "IndigoVictoryRoad_3F",
                "IndigoLeague_PokemonCenter_1F", "IndigoLeague_PokemonCenter_B1F", "IndigoLeague_WillRoom",
                "IndigoLeague_KogaRoom", "IndigoLeague_BrunoRoom", "IndigoLeague_KarenRoom", "IndigoLeague_LanceRoom",
                "IndigoLeague_HallOfFame",
                // Plan 20 · J13: the Pokéathlon Dome's square west of Route 35's gate house, and its lobby
                "PokeathlonDome", "PokeathlonDome_1F", "PokeathlonDome_2FEntrance", "PokeathlonDome_2F",
                "PokeathlonDome_B1F_Solidarity", "PokeathlonDome_B1F_Trust", "PokeathlonDome_B1F_Potential",
                "PokeathlonDome_B1F_Friendship",
                // Plan 20 · J11, part a: the Team Rocket Hideout under Mahogany's souvenir shop
                "TeamRocketHQ_B1F", "TeamRocketHQ_B2F", "TeamRocketHQ_B3F",
                // Plan 20 · J11, part b: Goldenrod's takeover, the Radio Tower's upper floors and the ways under the city
                "Goldenrod_RadioTower_2F", "Goldenrod_RadioTower_3F", "Goldenrod_RadioTower_4F", "Goldenrod_RadioTower_5F",
                "Goldenrod_RadioTower_ObservationDeck", "Goldenrod_RadioTower_Elevator", "Goldenrod_Underground_B1F",
                "Goldenrod_Underground_B2F", "Goldenrod_Underground_Warehouse", "Goldenrod_DeptStore_Basement",
                // Plan 20 · J15: Route 28's house, Mt. Silver's Pokémon Center and the cave to the summit
                "Route28_House", "MtSilver_PokemonCenter_1F", "MtSilver_PokemonCenter_B1F", "MtSilverCave_1F", "MtSilverCave_UpperMountainside", "MtSilverCave_LowerMountainside", "MtSilverCave_ExpertBeltChamber", "MtSilverCave_MoltresChamber", "MtSilverCave_2F", "MtSilverCave_3F", "MtSilverCave_Summit",
                // Plan 20 · J15, part b: the S.S. Aqua's voyage and Vermilion City's rooms
                "SSAqua_OlivinePort", "SSAqua_1F", "SSAqua_VermilionPort", "Vermilion_PortHall", "Vermilion_PokemonCenter_1F", "Vermilion_PokemonCenter_B1F", "Vermilion_Mart", "Vermilion_FishingGuruHouse", "Vermilion_FanClub", "Vermilion_CentralHouse", "Vermilion_SouthHouse", "Vermilion_Gym",
                // Plan 20 · J15, part c: the Magnet Train's stations, Route 6's gate and Saffron City's rooms
                "Goldenrod_MagnetTrainStation", "Saffron_MagnetTrainStation", "Route6_SaffronGate", "Saffron_PokemonCenter_1F", "Saffron_PokemonCenter_2F", "Saffron_Mart", "Saffron_FightingDojo", "Saffron_MrPsychicHouse", "Saffron_CopycatHouse_1F", "Saffron_CopycatHouse_2F", "Saffron_Gym",
                // Plan 20 · J15, part d: Routes 7 and 8's gates, Celadon City's rooms and Gym, Lavender Town's rooms
                "Route7_SaffronGate", "Route8_SaffronGate", "Celadon_PokemonCenter_1F", "Celadon_PokemonCenter_B1F", "Celadon_DeptStore_1F", "Celadon_Condominiums_1F", "Celadon_Restaurant", "Celadon_Gym",
                "Lavender_PokemonCenter_1F", "Lavender_PokemonCenter_B1F", "Lavender_Mart", "Lavender_NameRater", "Lavender_SouthwestHouse", "Lavender_VolunteerHouse", "Lavender_HouseOfMemories",
                // Plan 20 · J15, part e: Route 5's gate and house, Cerulean City's rooms and Gym, Route 25's Sea Cottage
                "Route5_SaffronGate", "Route5_House", "Cerulean_PokemonCenter_1F", "Cerulean_PokemonCenter_B1F", "Cerulean_Mart", "Cerulean_NorthHouse",
                "Cerulean_EastHouse", "Cerulean_WestHouse", "Cerulean_BikeManiacHouse", "Cerulean_Gym", "CeruleanCape_SeaCottage",
                // Plan 20 · J15, part f: Mt. Moon, its square and shop, Route 3's Pokémon Center, Pewter City's rooms and Gym, Viridian City's rooms, Route 2's and Viridian Forest
                "MountMoon", "MountMoon_SquareEntrance", "MountMoon_Square", "MountMoon_SquareShop", "Route3_PokemonCenter_1F", "Route3_PokemonCenter_B1F",
                "Pewter_Museum", "Pewter_NortheastHouse", "Pewter_Gym", "Pewter_Mart", "Pewter_PokemonCenter_1F", "Pewter_PokemonCenter_B1F", "Pewter_SouthwestHouse",
                "Viridian_PokemonCenter_1F", "Viridian_PokemonCenter_B1F", "Viridian_Mart", "Viridian_NortheastHouse", "Viridian_TrainerHouse_1F",
                "Route2_ForestSouthGate", "Route2_ForestNorthGate", "Route2_SoutheastGate", "Route2_RoadHouse", "Viridian_Forest",
                // Plan 20 · J15, part g: Viridian's gate to Route 1, Pallet Town's rooms, Cinnabar Island's Pokémon Center, the Seafoam Islands' first floor and Blaine's Gym
                "Viridian_Route1Gate", "Pallet_RedsHouse_1F", "Pallet_RedsHouse_2F", "Pallet_BluesHouse_1F", "Pallet_BluesHouse_2F", "Pallet_OaksLab",
                "Cinnabar_PokemonCenter_1F", "Cinnabar_PokemonCenter_B1F", "Seafoam_1F", "Seafoam_Gym",
                // Plan 20 · J15, part h: Route 19's and Route 15's gates, Fuchsia City's rooms and Janine's Gym, Viridian's Gym and Route 12's house
                "Route19_FuchsiaGate", "Route15_FuchsiaGate", "Fuchsia_PokemonCenter_1F", "Fuchsia_PokemonCenter_B1F", "Fuchsia_Mart",
                "Fuchsia_Gym", "Fuchsia_SouthwestHouse", "Fuchsia_WardensHouse", "Viridian_Gym", "Route12_FishingBrotherHouse",
                // Plan 20 · J15, part i: the gate between Routes 11 and 12, Diglett's Cave, the Cycling Road's two gates and Route 16's house
                "Route11_Route12Gate", "Diglett_Cave", "Route16_CyclingGate", "Route16_EastHouse", "Route18_CyclingGate",
                // Plan 20 · J11, part d: the Bell Tower's corridor, Bellchime Trail and the tower's floors
                "Ecruteak_BellTowerCorridor", "BellchimeTrail", "BellTower_1F", "BellTower_2F", "BellTower_3F", "BellTower_4F",
                "BellTower_5F", "BellTower_6F", "BellTower_7F", "BellTower_8F", "BellTower_9F", "BellTower_10F", "BellTower_Roof",
                "WhirlIslands_B3F", "WhirlIslands_LugiaCave",
                // Plan 20 · J15, part j: Route 10's Pokémon Center and Power Plant, and Rock Tunnel's two floors
                "Route10North_PokemonCenter_1F", "Route10North_PokemonCenter_B1F", "Route10_PowerPlant", "Rock_Tunnel_1F", "Rock_Tunnel_B1F",
                // Plan 20 · J15, part k: Celadon City's Department Store, Condominiums, Game Corner and Prize Corner
                "Celadon_DeptStore_2F", "Celadon_DeptStore_3F", "Celadon_DeptStore_4F", "Celadon_DeptStore_5F", "Celadon_DeptStore_Roof",
                "Celadon_DeptStore_Elevator", "Celadon_Condominiums_2F", "Celadon_Condominiums_3F", "Celadon_Condominiums_Roof",
                "Celadon_Condominiums_RoofRoom", "Celadon_Condominiums_LeftElevator", "Celadon_Condominiums_RightElevator",
                "Celadon_GameCorner", "Celadon_PrizeCorner",
                // Plan 20 · J15, part l: the Underground Path with its two gates, and Silph Co.'s lobby
                "Route5_UndergroundGate", "Route5_UndergroundPath", "Route6_UndergroundGate", "Saffron_SilphCo",
                // Plan 20 · J15, part m: the Seafoam Islands' four lower floors
                "Seafoam_B1F", "Seafoam_B2F", "Seafoam_B3F", "Seafoam_B4F",
                // Plan 20 · J15, part n: the Kanto Radio Tower, Silph Co.'s lift and Rotom's room
                "Lavender_RadioTower", "Saffron_SilphCo_Elevator", "Saffron_SilphCo_RotomRoom",
                // Plan 20 · J15, part o: Cerulean Cave, the Trainer House's hall, Pal Park's gate and the S.S. Aqua's rooms
                "Cerulean_Cave_1F", "Cerulean_Cave_2F", "Cerulean_Cave_B1F", "Viridian_TrainerHouse_B1F", "Fuchsia_PalParkGate",
                "SSAqua_CaptainRoom", "SSAqua_1F_SoutheastRooms", "SSAqua_1F_SouthwestRooms", "SSAqua_1F_NortheastRooms",
                "SSAqua_1F_NorthwestRooms", "SSAqua_B1F",
                // Johto's leftovers: the Embedded Tower's three rooms behind Route 47's hole in the cliff
                "EmbeddedTower_GroudonRoom", "EmbeddedTower_KyogreRoom", "EmbeddedTower_RayquazaRoom",
                // Plan 20 · J5's leftovers: the Ruins of Alph's hall
                "RuinsOfAlph_HallEntrance", "RuinsOfAlph_UndergroundHall",
                // Plan 20 · J5's last leftover: the chambers' second rooms behind their back walls
                "RuinsOfAlph_NortheastItemRoom", "RuinsOfAlph_SoutheastItemRoom",
                "RuinsOfAlph_NorthwestItemRoom", "RuinsOfAlph_SouthwestItemRoom",
            }
        },
        new()
        {
            Id = Hoenn, Name = "Hoenn", Generation = 3, File = RegionFiles.Load(Hoenn),
            // Emerald's Hoenn, read by the GBA reader (plan 21 · H1). A new game begun there steps out of the moving van
            // beside the west house of Littleroot Town with nothing (plan 21 · H2: Emerald's dynamic warp out of the
            // truck, 3, 10 of the town), and the van's ride is the town's arrival; a Champion come across stands before
            // the family's door, Emerald's spot for a white-out at home
            Start = new MapSpot("Hoenn", 123, 292, Direction.Right),
            Arrival = new MapSpot("Hoenn", 125, 291, Direction.Down),
            // Its harbour (plan 18 · W8): on the quay of Lilycove City's harbour, before the captain
            Harbour = new MapSpot("LilycoveCity_Harbor", 7, 11, Direction.Up),
            Maps = new[]
            {
                // Plan 35 · BN5: the pasture every PC of the region leads to (a copy of one plan)
                "HoennPasture",
                "Hoenn",
                // Plan 44 · SD4: Lockwork's cell at Lilycove City's harbour, a room of ours
                "LockworkCellHoenn",
                // Plan 47 · WD7a: the department store's clothing floor (a room of ours, reached by its lift)
                "LilycoveCity_DepartmentStore_6F",
                // Plan 21 · H1: Littleroot Town's rooms, Oldale Town's and Petalburg City's, each a matrix of the import
                // built from its layout
                "LittlerootTown_BrendansHouse_1F", "LittlerootTown_BrendansHouse_2F", "LittlerootTown_MaysHouse_1F",
                "LittlerootTown_MaysHouse_2F", "LittlerootTown_ProfessorBirchsLab",
                "OldaleTown_House1", "OldaleTown_House2", "OldaleTown_PokemonCenter_1F", "OldaleTown_PokemonCenter_2F", "OldaleTown_Mart",
                "PetalburgCity_WallysHouse", "PetalburgCity_House1", "PetalburgCity_House2",
                "PetalburgCity_PokemonCenter_1F", "PetalburgCity_PokemonCenter_2F", "PetalburgCity_Mart",
                // Plan 21 · H2: Petalburg's Gym, its hall at the door
                "PetalburgCity_Gym",
                // Plan 21 · H2, part b: Petalburg Woods, Rusturf Tunnel, and the rooms of Route 104, Rustboro City and
                // Route 116
                "PetalburgWoods", "RusturfTunnel",
                "RustboroCity_DevonCorp_1F", "RustboroCity_DevonCorp_2F", "RustboroCity_DevonCorp_3F", "RustboroCity_Gym",
                "RustboroCity_PokemonSchool", "RustboroCity_PokemonCenter_1F", "RustboroCity_PokemonCenter_2F", "RustboroCity_Mart",
                "RustboroCity_Flat1_1F", "RustboroCity_Flat1_2F", "RustboroCity_House1", "RustboroCity_CuttersHouse",
                "RustboroCity_House2", "RustboroCity_Flat2_1F", "RustboroCity_Flat2_2F", "RustboroCity_Flat2_3F",
                "RustboroCity_House3", "Route104_MrBrineysHouse", "Route104_PrettyPetalFlowerShop", "Route116_TunnelersRestHouse",
                // Plan 21 · H3: Dewford Town's rooms, Granite Cave, Route 109's seashore house and Slateport City's rooms
                "DewfordTown_House1", "DewfordTown_PokemonCenter_1F", "DewfordTown_PokemonCenter_2F", "DewfordTown_Gym",
                "DewfordTown_Hall", "DewfordTown_House2", "GraniteCave_1F", "GraniteCave_B1F", "GraniteCave_B2F",
                "GraniteCave_StevensRoom", "Route109_SeashoreHouse", "SlateportCity_SternsShipyard_1F",
                "SlateportCity_SternsShipyard_2F", "SlateportCity_BattleTentLobby", "SlateportCity_BattleTentCorridor", "SlateportCity_BattleTentBattleRoom", "SlateportCity_NameRatersHouse",
                "SlateportCity_PokemonFanClub", "SlateportCity_OceanicMuseum_1F", "SlateportCity_OceanicMuseum_2F",
                "SlateportCity_Harbor", "SlateportCity_House", "SlateportCity_PokemonCenter_1F",
                "SlateportCity_PokemonCenter_2F", "SlateportCity_Mart",
                // Plan 21 · H3, part b: the rooms of Route 110, Mauville City, Route 117 and Verdanturf Town
                "Route110_SeasideCyclingRoadSouthEntrance", "Route110_SeasideCyclingRoadNorthEntrance",
                "Route110_TrickHouseEntrance", "Route110_TrickHouseEnd", "Route110_TrickHousePuzzle1",
                // Plan 21 · H12, part j: the Trick House's later puzzles
                "Route110_TrickHousePuzzle2", "Route110_TrickHousePuzzle3", "Route110_TrickHousePuzzle4",
                "Route110_TrickHousePuzzle5", "Route110_TrickHousePuzzle6", "Route110_TrickHousePuzzle7",
                "Route110_TrickHousePuzzle8",
                "MauvilleCity_Gym", "MauvilleCity_BikeShop", "MauvilleCity_House1", "MauvilleCity_House2",
                "MauvilleCity_PokemonCenter_1F", "MauvilleCity_PokemonCenter_2F", "MauvilleCity_Mart",
                "Route117_PokemonDayCare", "VerdanturfTown_BattleTentLobby", "VerdanturfTown_BattleTentCorridor", "VerdanturfTown_BattleTentBattleRoom", "VerdanturfTown_Mart",
                "VerdanturfTown_PokemonCenter_1F", "VerdanturfTown_PokemonCenter_2F", "VerdanturfTown_WandasHouse",
                "VerdanturfTown_FriendshipRatersHouse", "VerdanturfTown_House",
                // Plan 21 · H3, part c, and H4, part a: Mauville's Game Corner, Fiery Path, Meteor Falls' first room and the rooms
                // of Routes 111 to 114 and Fallarbor Town
                "MauvilleCity_GameCorner", "FieryPath", "MeteorFalls_1F_1R", "Route111_WinstrateFamilysHouse",
                "Route111_OldLadysRestStop", "Route112_CableCarStation", "Route113_GlassWorkshop", "Route114_FossilManiacsHouse",
                "Route114_FossilManiacsTunnel", "Route114_LanettesHouse", "FallarborTown_Mart", "FallarborTown_BattleTentLobby", "FallarborTown_BattleTentCorridor", "FallarborTown_BattleTentBattleRoom",
                "FallarborTown_PokemonCenter_1F", "FallarborTown_PokemonCenter_2F", "FallarborTown_CozmosHouse",
                "FallarborTown_MoveRelearnersHouse",
                // Plan 21 · H4, part b: Meteor Falls' other rooms, Mt. Chimney, Jagged Pass, Lavaridge Town's rooms and
                // the Mirage Tower
                "MeteorFalls_1F_2R", "MeteorFalls_B1F_1R", "MeteorFalls_B1F_2R", "MtChimney", "MtChimney_CableCarStation",
                "JaggedPass", "LavaridgeTown_HerbShop", "LavaridgeTown_Gym_1F", "LavaridgeTown_Gym_B1F", "LavaridgeTown_House",
                "LavaridgeTown_Mart", "LavaridgeTown_PokemonCenter_1F", "LavaridgeTown_PokemonCenter_2F",
                "MirageTower_1F", "MirageTower_2F", "MirageTower_3F", "MirageTower_4F",
                // Plan 21 · H5: the sea floor under Routes 124, 126, 127 and 128 (Emerald's matrix of their underwater
                // maps), laid tile for tile under the sea it is dived to from
                "HoennUnderwater",
                // Plan 21 · H6, part a: Route 119's house and Weather Institute, Fortree City's rooms and Winona's Gym
                "Route119_House", "Route119_WeatherInstitute_1F", "Route119_WeatherInstitute_2F", "FortreeCity_House1",
                "FortreeCity_Gym", "FortreeCity_PokemonCenter_1F", "FortreeCity_PokemonCenter_2F", "FortreeCity_Mart",
                "FortreeCity_House2", "FortreeCity_House3", "FortreeCity_House4", "FortreeCity_House5",
                // Plan 21 · H6, part b: Route 121's gate, the Safari Zone and its rest house, the Ancient Tomb and the
                // Scorched Slab
                "Route121_SafariZoneEntrance", "HoennSafariZone", "HoennSafariZone_RestHouse", "AncientTomb", "ScorchedSlab",
                // Plan 21 · H7, part a: Lilycove City's rooms, Route 123's Berry Master's house and Mt. Pyre
                "LilycoveCity_PokemonCenter_1F", "LilycoveCity_PokemonCenter_2F", "LilycoveCity_DepartmentStore_1F",
                "LilycoveCity_DepartmentStore_2F", "LilycoveCity_DepartmentStore_3F", "LilycoveCity_DepartmentStore_4F",
                "LilycoveCity_DepartmentStore_5F", "LilycoveCity_DepartmentStoreRooftop", "LilycoveCity_CoveLilyMotel_1F",
                "LilycoveCity_CoveLilyMotel_2F", "LilycoveCity_LilycoveMuseum_1F", "LilycoveCity_LilycoveMuseum_2F",
                "LilycoveCity_PokemonTrainerFanClub", "LilycoveCity_MoveDeletersHouse", "LilycoveCity_House1", "LilycoveCity_House2",
                "LilycoveCity_House3", "LilycoveCity_House4", "Route123_BerryMastersHouse", "MtPyre_1F", "MtPyre_2F", "MtPyre_3F",
                "MtPyre_4F", "MtPyre_5F", "MtPyre_6F", "MtPyre_Exterior", "MtPyre_Summit",
                // Plan 21 · H7, part b: Team Magma's and Team Aqua's hideouts
                "MagmaHideout_1F", "MagmaHideout_2F_1R", "MagmaHideout_2F_2R", "MagmaHideout_2F_3R", "MagmaHideout_3F_1R",
                "MagmaHideout_3F_2R", "MagmaHideout_3F_3R", "MagmaHideout_4F", "AquaHideout_1F", "AquaHideout_B1F", "AquaHideout_B2F",
                // Plan 21 · H8, part a: Mossdeep City's rooms and the treasure hunter's house on Route 124
                "MossdeepCity_Gym", "MossdeepCity_House1", "MossdeepCity_House2", "MossdeepCity_House3", "MossdeepCity_House4",
                "MossdeepCity_PokemonCenter_1F", "MossdeepCity_PokemonCenter_2F", "MossdeepCity_Mart", "MossdeepCity_StevensHouse",
                "MossdeepCity_SpaceCenter_1F", "MossdeepCity_SpaceCenter_2F", "Route124_DivingTreasureHuntersHouse",
                // Plan 21 · H8, part b: the Seafloor Cavern with the pool under the sea that leads into it, Sootopolis
                // City with the floor under it and its rooms, and the Cave of Origin
                "Underwater_SeafloorCavern", "SeafloorCavern_Entrance", "SeafloorCavern_Room1", "SeafloorCavern_Room2",
                "SeafloorCavern_Room3", "SeafloorCavern_Room4", "SeafloorCavern_Room5", "SeafloorCavern_Room6",
                "SeafloorCavern_Room7", "SeafloorCavern_Room8", "SeafloorCavern_Room9",
                "SootopolisCity", "Underwater_SootopolisCity", "SootopolisCity_PokemonCenter_1F", "SootopolisCity_PokemonCenter_2F",
                "SootopolisCity_Mart", "SootopolisCity_House1", "SootopolisCity_House2", "SootopolisCity_House3",
                "SootopolisCity_House4", "SootopolisCity_House5", "SootopolisCity_House6", "SootopolisCity_House7",
                "SootopolisCity_LotadAndSeedotHouse", "CaveOfOrigin_Entrance", "CaveOfOrigin_1F", "CaveOfOrigin_B1F",
                // Plan 21 · H8, part c: Juan's Gym, Pacifidlog Town's rooms and Sky Pillar
                "SootopolisCity_Gym_1F", "SootopolisCity_Gym_B1F",
                "PacifidlogTown_PokemonCenter_1F", "PacifidlogTown_PokemonCenter_2F", "PacifidlogTown_House1",
                "PacifidlogTown_House2", "PacifidlogTown_House3", "PacifidlogTown_House4", "PacifidlogTown_House5",
                "SkyPillar_Outside", "SkyPillar_Entrance", "SkyPillar_1F", "SkyPillar_2F", "SkyPillar_3F", "SkyPillar_4F",
                "SkyPillar_5F", "SkyPillar_Top",
                // Plan 21 · H8, part d: Shoal Cave and its tide
                "ShoalCave_LowTideEntranceRoom", "ShoalCave_LowTideInnerRoom", "ShoalCave_LowTideStairsRoom",
                "ShoalCave_LowTideLowerRoom", "ShoalCave_LowTideIceRoom",
                // Plan 21 · H9: Ever Grande City's rooms, Victory Road and the Pokémon League
                "EverGrandeCity_PokemonCenter_1F", "EverGrandeCity_PokemonCenter_2F", "EverGrandeCity_PokemonLeague_1F",
                "EverGrandeCity_PokemonLeague_2F", "EverGrandeCity_Hall5", "EverGrandeCity_SidneysRoom", "EverGrandeCity_Hall1",
                "EverGrandeCity_PhoebesRoom", "EverGrandeCity_Hall2", "EverGrandeCity_GlaciasRoom", "EverGrandeCity_Hall3",
                "EverGrandeCity_DrakesRoom", "EverGrandeCity_Hall4", "EverGrandeCity_ChampionsRoom", "EverGrandeCity_HallOfFame",
                "HoennVictoryRoad_1F", "HoennVictoryRoad_B1F", "HoennVictoryRoad_B2F",
                // Plan 21 · H9, part b: Lilycove City's harbour, where the ship on to Unova sails from
                "LilycoveCity_Harbor",
                // Plan 21 · H10: the secret bases' twenty-four rooms (Models/SecretBase.cs)
                "SecretBase_RedCave1", "SecretBase_BrownCave1", "SecretBase_BlueCave1", "SecretBase_YellowCave1", "SecretBase_Tree1", "SecretBase_Shrub1",
                "SecretBase_RedCave2", "SecretBase_BrownCave2", "SecretBase_BlueCave2", "SecretBase_YellowCave2", "SecretBase_Tree2", "SecretBase_Shrub2",
                "SecretBase_RedCave3", "SecretBase_BrownCave3", "SecretBase_BlueCave3", "SecretBase_YellowCave3", "SecretBase_Tree3", "SecretBase_Shrub3",
                "SecretBase_RedCave4", "SecretBase_BrownCave4", "SecretBase_BlueCave4", "SecretBase_YellowCave4", "SecretBase_Tree4", "SecretBase_Shrub4",
                // Plan 21 · H11: Lilycove City's Contest Lobby and Contest Hall
                "LilycoveCity_ContestLobby", "LilycoveCity_ContestHall",
                // Plan 21 · H12, part a: the Regis and Southern Island
                "Underwater_Route134", "Underwater_SealedChamber", "SealedChamber_OuterRoom", "SealedChamber_InnerRoom", "DesertRuins", "IslandCave",
                "SouthernIsland_Exterior", "SouthernIsland_Interior",
                // Plan 21 · H12, part b: the Battle Frontier island and the rooms of its grounds
                "HoennBattleFrontier", "BattleFrontier_ReceptionGate", "BattleFrontier_PokemonCenter_1F", "BattleFrontier_PokemonCenter_2F",
                "BattleFrontier_Mart", "BattleFrontier_ExchangeServiceCorner", "BattleFrontier_ScottsHouse", "BattleFrontier_RankingHall",
                "BattleFrontier_Lounge1", "BattleFrontier_Lounge2", "BattleFrontier_Lounge3", "BattleFrontier_Lounge4", "BattleFrontier_Lounge5",
                "BattleFrontier_Lounge6", "BattleFrontier_Lounge7", "BattleFrontier_Lounge8",
                // Plan 21 · H12, part c: Steven's cave
                "MeteorFalls_StevensCave",
                // Plan 21 · H12, part d: New Mauville and the Desert Underpass
                "NewMauville_Entrance", "NewMauville_Inside", "DesertUnderpass",
                // Plan 21, part l: the Trainer Hill on Route 111 (rooms of ours: the lobby, the floor laid by the climb, the roof)
                "TrainerHillLobby", "TrainerHillFloor", "TrainerHillRoof",
                // Plan 21 · H12, part e: the Marine Cave, Terra Cave and the sea floors of Routes 105, 125 and 129
                "Underwater_Route129", "Underwater_Route105", "Underwater_Route125", "Underwater_MarineCave",
                "MarineCave_Entrance", "MarineCave_End", "TerraCave_Entrance", "TerraCave_End",
                // Plan 21 · H12, part k: the Department Store's lift and Altering Cave
                "LilycoveCity_DepartmentStoreElevator", "AlteringCave",
                // Plan 21 · H12, part f: Birth Island and Navel Rock
                "BirthIsland_Harbor", "BirthIsland_Exterior", "NavelRock_Harbor", "NavelRock_Exterior", "NavelRock_Entrance", "NavelRock_B1F",
                "NavelRock_Fork", "NavelRock_Up1", "NavelRock_Up2", "NavelRock_Up3", "NavelRock_Up4", "NavelRock_Top",
                "NavelRock_Down01", "NavelRock_Down02", "NavelRock_Down03", "NavelRock_Down04", "NavelRock_Down05", "NavelRock_Down06",
                "NavelRock_Down07", "NavelRock_Down08", "NavelRock_Down09", "NavelRock_Down10", "NavelRock_Down11", "NavelRock_Bottom",
                // Plan 21 · H12, part g: Faraway Island and the S.S. Tidal
                "FarawayIsland_Entrance", "FarawayIsland_Interior", "SSTidalCorridor", "SSTidalLowerDeck", "SSTidalRooms",
                // Plan 21 · H12, part i: the Abandoned Ship, Artisan Cave and the last rooms of three towns
                "AbandonedShip_Deck", "AbandonedShip_Corridors_1F", "AbandonedShip_Rooms_1F", "AbandonedShip_Corridors_B1F",
                "AbandonedShip_Rooms_B1F", "AbandonedShip_Rooms2_B1F", "AbandonedShip_Underwater1", "AbandonedShip_Room_B1F",
                "AbandonedShip_Rooms2_1F", "AbandonedShip_CaptainsOffice", "AbandonedShip_Underwater2",
                "AbandonedShip_HiddenFloorCorridors", "AbandonedShip_HiddenFloorRooms", "ArtisanCave_1F", "ArtisanCave_B1F",
                "FortreeCity_DecorationShop", "MossdeepCity_GameCorner_1F",
                "SootopolisCity_MysteryEventsHouse_1F",
                // Plan 21 · H12, part n: the two basements
                "MossdeepCity_GameCorner_B1F", "SootopolisCity_MysteryEventsHouse_B1F",
            }
        },
        new()
        {
            Id = Unova, Name = "Unova", Generation = 5, File = RegionFiles.Load(Unova),
            // Black 2's Unova, read by the third DS reader (plan 22 · U2). A new game begun there wakes in the player's
            // house in Aspertia City (its story is plan 22 · U4's); a Champion come across stands before the house's door
            Start = new MapSpot("AspertiaCity_PlayersHouse", 14, 5, Direction.Down),
            Arrival = new MapSpot("Unova", 47, 762, Direction.Down),
            // Its harbour (plan 18 · W8): before the airline's attendant in the east wing of Mistralton City's cargo hall
            Harbour = new MapSpot("MistraltonCity_CargoHall", 23, 16, Direction.Up),
            Maps = new[]
            {
                // Plan 35 · BN5: the pasture every PC of the region leads to (a copy of one plan)
                "UnovaPasture",
                // Plan 38 · EX9: the Floccesy Reserve and its gate, maps of ours
                "UnovaReserve_Gate", "UnovaReserve",
                "Unova",
                // Plan 22 · U2: Aspertia City's rooms, its gate to Route 19, its school and the Gym behind it, Floccesy
                // Town's rooms and the ranch's field, each a matrix of the import
                "AspertiaCity_PlayersHouse", "AspertiaCity_House1_1F", "AspertiaCity_House1_2F", "AspertiaCity_House2_1F",
                "AspertiaCity_House2_2F", "AspertiaCity_House3_1F", "AspertiaCity_House3_2F", "AspertiaCity_TrainerSchool",
                "AspertiaCity_Gym", "AspertiaCity_PokemonCenter", "AspertiaGate",
                "FloccesyTown_AldersHouse", "FloccesyTown_House1", "FloccesyTown_House2", "FloccesyTown_PokemonCenter",
                "FloccesyRanch", "CaveOfBeing", "AbyssalRuins",
                // Plan 22 · U5, part b: Virbank City's gate, rooms, ship terminal and club, the gate to Pokéstar Studios
                // and the Virbank Complex
                "VirbankGate", "VirbankCity_House1", "VirbankCity_House2", "VirbankCity_House3", "VirbankCity_Terminal",
                "VirbankCity_Gym", "VirbankCity_GymStage", "VirbankCity_PokemonCenter", "PokestarGate", "PokestarStudios", "PokestarStudios_Building", "PokestarStudios_Theater", "NimbasaCity_GridironField", "NimbasaCity_BaseballField", "NimbasaCity_FootballField", "NimbasaCity_TennisCourt", "NimbasaCity_BasketballCourt", "VirbankComplex",
                // Plan 22 · U5, part c: Castelia City, its avenue a map of ours (Data/maps/CasteliaCity.json, Black 2's
                // standing on rails), its piers, streets, plaza and rooms the import's, the gate to Route 4 and the sewers
                // Plan 44 · SD4: Lockwork's head office, a tower of ours off Castelia's avenue
                "LockworkTower1F", "LockworkTower2F",
                "CasteliaCity", "CasteliaCity_PrimePier", "CasteliaCity_ThumbPier", "CasteliaCity_CasteliaStreet",
                "CasteliaCity_ModeStreet", "CasteliaCity_NarrowStreet", "CasteliaCity_GymStreet", "CasteliaCity_Plaza",
                "CasteliaCity_NorthStreet", "CasteliaCity_PokemonCenter", "CasteliaCity_Gym",
                "CasteliaGate", "CasteliaSewers",
                // Plan 22 · U6: Route 4's houses of flats, Join Avenue, the Desert Resort's gate and the desert, and
                // Nimbasa City's Pokémon Center, amusement park and Gym
                "Route4_House1_1F", "Route4_House1_2F", "Route4_RestHouse", "Route4_House2_1F", "Route4_House2_2F",
                "Route4_House3_1F", "Route4_House3_2F", "Route4_House4_1F", "Route4_House4_2F", "JoinAvenue",
                "DesertResortGate", "DesertResort", "NimbasaCity_PokemonCenter", "NimbasaCity_AmusementPark", "NimbasaCity_Gym",
                // Plan 22 · U6, part b: Nimbasa City's other rooms, its gate to Route 5, Route 5's trailer, the Driftveil
                // Drawbridge, Driftveil City's rooms and Clay's Gym (a map of ours, Data/maps/DriftveilCity_Gym.json)
                "NimbasaCity_BigStadium", "NimbasaCity_BigStadiumStands", "NimbasaCity_SmallCourt", "NimbasaCity_SmallCourtStands",
                "NimbasaCity_House1_1F", "NimbasaCity_House1_2F", "NimbasaCity_House2_1F", "NimbasaCity_House2_2F",
                "NimbasaCity_BattleInstitute", "MusicalTheater", "NimbasaCity_RollerCoaster", "NimbasaGate_Route5", "Route5_Trailer",
                "DriftveilDrawbridge", "DriftveilCity_PokemonCenter", "DriftveilCity_House1", "DriftveilCity_House2",
                "DriftveilCity_House3", "DriftveilCity_House4", "DriftveilCity_PlasmaHouse", "DriftveilCity_Market",
                "DriftveilCity_TournamentGate", "DriftveilCity_GymLobby", "DriftveilCity_Gym",
                // Plan 22 · U6, part c: the gate to Route 16, the Lostlorn Forest, the Gear Station (a map of ours,
                // Data/maps/GearStation.json) and Anville Town at the end of its line, the Relic Passage, the Relic
                // Castle and its buried halls, and the Plasma Frigate's deck
                "NimbasaGate_Route16", "LostlornForest", "GearStation", "AnvilleTown", "AnvilleTown_House1",
                "AnvilleTown_House2", "AnvilleTown_House3", "RelicPassage_East", "RelicPassage", "RelicPassage_West",
                "RelicCastle", "RelicCastle_B1F", "RelicCastle_Ruins1", "RelicCastle_Ruins2", "RelicCastle_Ruins3",
                "RelicCastle_Ruins4", "RelicCastle_Ruins5", "RelicCastle_Depths", "PlasmaFrigate",
                // Plan 22 · U6, part d: a car of the Battle Subway (a map of ours, Data/maps/BattleSubwayTrain.json)
                "BattleSubwayTrain",
                // and the Pokémon World Tournament's hall (a map of ours, Data/maps/PokemonWorldTournament.json)
                "PokemonWorldTournament",
                // Plan 22 · U7, part a: Route 6's Season Research Lab and house, Mistralton Cave, Chargestone Cave's three
                // floors, Mistralton City's rooms and Gym, Route 7's houses and the Celestial Tower
                "Route6_SeasonLab", "Route6_House", "MistraltonCave", "ChargestoneCave",
                "ChargestoneCave_Heart", "ChargestoneCave_Depths", "MistraltonCity_PokemonCenter", "MistraltonCity_Greenhouse",
                "MistraltonCity_CargoHall", "MistraltonCity_House", "MistraltonCity_Gym", "Route7_House1", "Route7_House2", "LentimasTown_PokemonCenter", "LentimasTown_House1", "LentimasTown_House2",
                "CelestialTower_1F", "CelestialTower_2F", "CelestialTower_3F", "CelestialTower_4F", "CelestialTower_Summit",
                // Plan 22 · U7, part b: the Strange House's six rooms, Reversal Mountain's six floors, Undella Town's Pokémon
                // Center, two houses and gate, the two houses of Route 13 and Lacunosa Town's four houses and Pokémon Center
                "StrangeHouse_Hall", "StrangeHouse_Library1", "StrangeHouse_Rooms", "StrangeHouse_Library2", "StrangeHouse_Attic",
                "StrangeHouse_Cellar", "ReversalMountain_1", "ReversalMountain_2", "ReversalMountain_3", "ReversalMountain_4",
                "ReversalMountain_5", "ReversalMountain_6", "UndellaTown_PokemonCenter", "UndellaTown_House1", "UndellaTown_House2",
                "UndellaGate", "Route13_House1", "Route13_House2", "LacunosaTown_House1", "LacunosaTown_House2",
                "LacunosaTown_House3", "LacunosaTown_House4", "LacunosaTown_PokemonCenter",
                // Plan 22 · U8, part a: the gate houses either side of the Village Bridge and Opelucid City, the bridge, Route 11's hut,
                // Opelucid City's five houses of two floors, Pokémon Center and Gym, and Route 9's mall
                "VillageBridgeGate_West", "VillageBridgeGate_East", "OpelucidGate_East", "OpelucidGate_West", "VillageBridge", "Route11_Hut", "OpelucidCity_DraydensHouse_1F", "OpelucidCity_DraydensHouse_2F", "OpelucidCity_TripleHouse_1F", "OpelucidCity_TripleHouse_2F", "OpelucidCity_MusicalHouse_1F", "OpelucidCity_MusicalHouse_2F", "OpelucidCity_TradeHouse_1F", "OpelucidCity_TradeHouse_2F", "OpelucidCity_OldHouse_1F", "OpelucidCity_OldHouse_2F", "OpelucidCity_PokemonCenter", "OpelucidCity_Gym", "ShoppingMallNine_1F", "ShoppingMallNine_2F", "ShoppingMallNine_3F",
                // Plan 22 · U8, part b: the Marine Tube (a map of ours, Data/maps/MarineTube.json) between its gates, Humilau City's
                // rooms and Gym, the Seaside Cave and five rooms of the Plasma Frigate
                "MarineTubeGate_Undella", "MarineTube", "MarineTubeGate_Humilau", "HumilauCity_House1", "HumilauCity_House2", "HumilauCity_House3", "HumilauCity_House4", "HumilauCity_House5", "HumilauCity_PokemonCenter", "HumilauCity_Gym", "SeasideCave_1F", "SeasideCave_B1F", "PlasmaFrigate_Hold", "PlasmaFrigate_Stern", "PlasmaFrigate_Bridge", "PlasmaFrigate_Cabins", "PlasmaFrigate_Cabin",
                // Plan 22 · U9, part a: the Giant Chasm's cave, crater (twice), passage and cavern, and the Frigate's ramp hall
                "GiantChasm_Cave", "GiantChasm_Crater", "GiantChasm_CraterFrigate", "GiantChasm_Passage", "GiantChasm_Cavern", "PlasmaFrigate_Ramp",
                // Plan 22 · U9, part b: Route 23's rooms, Victory Road's foot, floors and Pokémon Center, and the League's plaza and Pokémon Center
                "Route23_House1", "Route23_House2", "UnovaVictoryRoad", "UnovaVictoryRoad_PokemonCenter", "UnovaVictoryRoad_Ruins", "UnovaVictoryRoad_Grove", "UnovaVictoryRoad_Falls", "UnovaVictoryRoad_Cave", "UnovaVictoryRoad_Pool", "UnovaVictoryRoad_Summit", "UnovaVictoryRoad_Hollow", "UnovaVictoryRoad_Tunnel", "UnovaVictoryRoad_CastleWay", "NsCastle_Hall", "NsCastle_NsRoom", "NsCastle_Corridor", "NsCastle_ThroneRoom", "UnovaPokemonLeague", "UnovaPokemonLeague_PokemonCenter",
                // Plan 22 · U9, part c: the League's hall, the Elite Four's rooms, the way down, the Champion's room and the Hall of Fame
                "UnovaPokemonLeague_Hall", "UnovaPokemonLeague_ShauntalsRoom", "UnovaPokemonLeague_GrimsleysRoom", "UnovaPokemonLeague_MarshalsRoom", "UnovaPokemonLeague_CaitlinsRoom", "UnovaPokemonLeague_Descent", "UnovaPokemonLeague_ChampionsRoom", "UnovaPokemonLeague_HallOfFame",
                // Plan 22 · U10, part b: the caves of the old roads off the open ones
                "MistraltonCave_2F", "GuidanceChamber", "ClayTunnel_1", "ClayTunnel_2", "ClayTunnel_3", "UndergroundRuins", "UndergroundRuins_Sun", "UndergroundRuins_Moon", "RockPeakChamber", "IcebergChamber", "IronChamber",
                // Plan 22 · U10, part c: the P2 Laboratory's hall; U11: the Hidden Grotto every grotto's mouth leads into
                "P2Laboratory", "HiddenGrotto",
                // Plan 22 · U10, part d: the Abundant Shrine off Route 14
                "AbundantShrine",
                // Plan 22 · U10, part e: Twist Mountain, Icirrus City's rooms, the Moor, the Tubeline Bridge and the Dragonspiral Tower
                "TwistMountain_1", "TwistMountain_2", "TwistMountain_3", "TwistMountain_4", "TwistMountain_5", "TwistMountain_6", "TwistMountain_Chamber",
                "IcirrusCity_Gym", "IcirrusCity_House1", "IcirrusCity_House2", "IcirrusCity_FanClub", "IcirrusCity_PokemonCenter",
                "MoorOfIcirrus", "TubelineBridge", "TubelineBridgeGate_West", "TubelineBridgeGate_East",
                "DragonspiralTower_1F", "DragonspiralTower_2F", "DragonspiralTower_3F", "DragonspiralTower_4F", "DragonspiralTower_5F", "DragonspiralTower_Top",
                // Plan 22 · U10, part f: the Skyarrow Bridge to Nuvema Town
                "SkyarrowBridge_WestEnd", "SkyarrowGate_Pinwheel", "SkyarrowGate_Castelia", "SkyarrowBridge", "PinwheelForest_Inside", "NacreneGate", "NacreneCity_PokemonCenter", "NacreneCity_Museum", "NacreneCity_Museum2F", "NacreneCity_Museum3", "NacreneCity_Room5", "NacreneCity_Warehouse1", "NacreneCity_Warehouse2", "NacreneCity_Warehouse3", "NacreneCity_Room9", "NacreneCity_Room10", "Route3_House", "Route3_DayCare", "WellspringCave_1F", "WellspringCave_B1F", "StriatonCity_PokemonCenter", "StriatonCity_Room2", "StriatonCity_House1_1F", "StriatonCity_Room4", "StriatonCity_House2_1F", "StriatonCity_House2_2F", "StriatonCity_House3_1F", "StriatonCity_Room8", "StriatonCity_Room9", "Dreamyard", "Dreamyard_Basement", "AccumulaGate", "AccumulaTown_PokemonCenter", "AccumulaTown_House1_1F", "AccumulaTown_House1_2F", "AccumulaTown_House2_1F", "AccumulaTown_House2_2F", "AccumulaTown_House3_1F", "AccumulaTown_Room7", "AccumulaTown_Room8", "NuvemaTown_Room2", "NuvemaTown_Room3", "NuvemaTown_Room4", "NuvemaTown_Room5", "NuvemaTown_Room6", "NuvemaTown_Room7", "NuvemaTown_Lab", "Route1Gate",
                // Plan 22 · U10, part g: Black City, Route 15 and the Marvelous Bridge
                "BlackGate_Route14", "BlackGate_Route15", "BlackCity", "BlackCity_Room2", "BlackCity_Room5", "BlackCity_PokemonCenter", "Route15_House", "MarvelousBridge", "MarvelousBridgeGate_West", "MarvelousBridgeGate_East",
                // Plan 22 · U10, part h: the Nature Preserve, reached by the Cargo Service's plane
                "NaturePreserve",
            }
        },
        new()
        {
            Id = Kalos, Name = "Kalos", Generation = 6, File = RegionFiles.Load(Kalos),
            // Kalos drawn by hand on the tile grid (plan 23 · Z1; tools/MapDraw/kalos). A new game begun there wakes in
            // the player's room in Vaniville Town; a Champion come across stands before the house's door
            Start = new MapSpot("VanivilleTown_PlayersHouse_2F", 4, 6, Direction.Down),
            Arrival = new MapSpot("Kalos", 242, 722, Direction.Down),
            // Where a return from Alola lands: beside the airline attendant of Lumiose City's Pokémon Center (plan 18 · W8)
            Harbour = new MapSpot("LumioseCity_PokemonCenter_1F", 12, 10, Direction.Right),
            Maps = new[]
            {
                "Kalos",
                // Plan 23 · Z1: Vaniville Town's rooms and Aquacorde Town's, hand-made map files (Data/maps)
                "VanivilleTown_PlayersHouse_1F", "VanivilleTown_PlayersHouse_2F", "VanivilleTown_NeighboursHouse",
                "VanivilleTown_NorthwestHouse", "VanivilleTown_NortheastHouse", "VanivilleTown_EastHouse",
                "AquacordeTown_WestHouse", "AquacordeTown_SouthwestHouse", "AquacordeTown_EastHouse", "AquacordeTown_SoutheastHouse",
                // Plan 23 · Z1, second part: Santalune City's rooms
                "SantaluneCity_PokemonCenter_1F", "SantaluneCity_Gym", "SantaluneCity_NorthwestHouse", "SantaluneCity_EastHouse",
                "SantaluneCity_SouthwestHouse", "SantaluneCity_SoutheastHouse",
                // Plan 23 · Z2: Lumiose City's rooms
                "LumioseCity_PokemonCenter_1F", "LumioseCity_SycamoreLab", "LumioseCity_LysandreCafe", "LumioseCity_Cafe",
                "LumioseCity_SouthHouse",
                // Plan 23 · Z2, second part: Lumiose's boutique, stone shop and two more houses, and the rooms of Camphrier
                // Town and Cyllage City
                "LumioseCity_Boutique", "LumioseCity_Boutique_2F", "LumioseCity_StoneEmporium", "LumioseCity_SouthwestHouse", "LumioseCity_SoutheastHouse",
                "CamphrierTown_PokemonCenter_1F", "CamphrierTown_Castle", "CamphrierTown_NorthwestHouse",
                "CamphrierTown_SouthwestHouse", "CamphrierTown_SoutheastHouse",
                "CyllageCity_PokemonCenter_1F", "CyllageCity_Gym", "CyllageCity_NorthHouse", "CyllageCity_WestHouse",
                "CyllageCity_BikeShop", "CyllageCity_SouthwestHouse",
                // Plan 23 · Z3, first part: the rooms of Geosenge Town and Shalour City, its Gym and its Tower of Mastery
                "GeosengeTown_PokemonCenter_1F", "GeosengeTown_NorthwestHouse", "GeosengeTown_EastHouse",
                "ShalourCity_PokemonCenter_1F", "ShalourCity_Gym", "ShalourCity_TowerOfMastery",
                "ShalourCity_SouthwestHouse", "ShalourCity_SoutheastHouse",
                // Plan 23 · Z3, second part: the two caves, maps of their own (tools/MapDraw's layout "maps"), and Ambrette Town's rooms
                "ReflectionCave", "GlitteringCave",
                "AmbretteTown_PokemonCenter_1F", "AmbretteTown_WestHouse", "AmbretteTown_Aquarium", "AmbretteTown_Cottage", "AmbretteTown_FossilLab",
                "CoumarineCity_PokemonCenter_1F", "CoumarineCity_GardenHouse", "CoumarineCity_EastHouse",
                // Plan 23 · Z4: Coumarine's Gym, the Power Plant, the Prism Tower's Gym, Lysandre's laboratory, Team Flare's
                // base under Geosenge Town, the rooms of Laverre City, Dendemille Town, Anistar City, Couriway Town and
                // Snowbelle City, Victory Road (a map of its own) and the Pokémon League's rooms
                "CoumarineCity_Gym", "KalosPowerPlant", "LumioseCity_PrismTowerGym", "LumioseCity_LysandreLabs", "GeosengeTown_FlareHQ",
                "LaverreCity_Gym", "LaverreCity_PokemonCenter_1F", "LaverreCity_House",
                "DendemilleTown_PokemonCenter_1F", "DendemilleTown_House",
                "AnistarCity_Gym", "AnistarCity_PokemonCenter_1F", "AnistarCity_House",
                "CouriwayTown_PokemonCenter_1F", "CouriwayTown_House",
                "SnowbelleCity_Gym", "SnowbelleCity_PokemonCenter_1F", "SnowbelleCity_House",
                "KalosVictoryRoad",
                "KalosLeague_Hall", "KalosLeague_MalvaRoom", "KalosLeague_SieboldRoom", "KalosLeague_WikstromRoom", "KalosLeague_DrasnaRoom",
                "KalosLeague_ChampionRoom", "KalosLeague_HallOfFame",
                // Plan 23 · Z4, the loose ends: the Lost Hotel, Frost Cavern and Terminus Cave (maps of their own) and Kiloude City's rooms
                "LostHotel", "FrostCavern", "TerminusCave",
                "KiloudeCity_PokemonCenter_1F", "KiloudeCity_NorthHouse", "KiloudeCity_SeaHouse",
                // Plan 23 · Z4b, after the Hall of Fame: Terminus Cave's depths, the Unknown Dungeon and Sea Spirit's Den
                // (maps of their own), Lumiose Station and the three rooms of Looker's episode
                "TerminusCaveDepths", "UnknownDungeon", "SeaSpiritsDen",
                "LumioseCity_Station", "LumioseCity_LookerBureau", "LumioseCity_Museum", "LumioseCity_HotelRichissime",
                // Plan 23, Kalos's last places: the Chamber of Emptiness (a map of its own), Kiloude's station and Battle
                // Maison, the Poké Ball Factory in Laverre City, the Battle Château on Route 7 and Lumiose's last shops
                "ChamberOfEmptiness", "KiloudeCity_Station", "KiloudeCity_BattleMaison", "KiloudeCity_BattleMaisonHall",
                "LaverreCity_PokeBallFactory", "KalosRoute7_BattleChateau", "LumioseCity_Herboriste", "LumioseCity_BallBoutique",
                // Plan 37 · FC5: Lumiose's four restaurants and the five rooms opened beside them
                "LumioseCity_BistroDeux", "LumioseCity_TableATrois", "LumioseCity_Carrousel", "LumioseCity_GrandeTable",
                "LumioseCity_GroomingSalon", "LumioseCity_Gazette", "LumioseCity_Gallery", "LumioseCity_TelevisionLobby",
                "LumioseCity_TradeSociety",
                // Plan 42 · PS6: the Lumiose Arcade, reached from the station
                "LumioseCity_Arcade",
                // Plan 23, Kalos's last species: Lumiose's last thirteen doors
                "LumioseCity_BattleInstitute", "LumioseCity_PrStudio", "LumioseCity_CafeIntroversion", "LumioseCity_CafeUltimo",
                "LumioseCity_HatShop", "LumioseCity_CafeWoof", "LumioseCity_CafeSoleil", "LumioseCity_ShutterbugCafe",
                "LumioseCity_CafeKizahashi", "LumioseCity_CoiffureClips", "LumioseCity_VertApartment", "LumioseCity_PainterHouse",
                "LumioseCity_OldCoupleHouse",
                // Plan 23, Kalos finished: the Friend Safari's gate in Kiloude City and its grounds
                "KiloudeCity_FriendSafari", "KiloudeCity_FriendSafariGrounds",
                // and Parfum Palace's hall at the head of Route 6
                "KalosRoute6_ParfumPalace",
                // Plan 23, after Kalos finished: the palace's garden maze behind its hall
                "KalosRoute6_ParfumGarden",
                // Plan 36 · TR4: Kalos's training hall in Laverre City, a map of ours on the hall's one plan
                "LaverreCity_TrainingHall",
            }
        },
        new()
        {
            Id = Alola, Name = "Alola", Generation = 7, File = RegionFiles.Load(Alola),
            // Alola drawn by hand on the tile grid (plan 23 · Z5; tools/MapDraw/alola), Melemele Island first. A new game
            // begun there wakes in the player's new home on Route 1; a Champion come across stands before its door
            Start = new MapSpot("AlolaRoute1_PlayersHouse", 6, 6, Direction.Down),
            Arrival = new MapSpot("Melemele", 238, 158, Direction.Down),
            // Where a return from Galar lands: beside the airline attendant of Hau'oli City's Pokémon Center (plan 18 · W8;
            // the departure plan 33 · GL1 opened)
            Harbour = new MapSpot("HauoliCity_PokemonCenter_1F", 12, 10, Direction.Right),
            Maps = new[]
            {
                "Melemele",
                // Plan 23 · Z5, first part: the player's house and Professor Kukui's laboratory on Route 1, Iki Town's four
                // houses and the west end of Hau'oli City, hand-made map files (Data/maps)
                "AlolaRoute1_PlayersHouse", "AlolaRoute1_KukuiLab",
                "IkiTown_HalasHouse", "IkiTown_NortheastHouse", "IkiTown_SouthwestHouse", "IkiTown_SoutheastHouse",
                "HauoliCity_PokemonCenter_1F", "HauoliCity_WestHouse", "HauoliCity_EastHouse",
                // Plan 23 · Z5, second part: the rest of Melemele (its two caves, maps of the imported kind, and the
                // rooms of Hau'oli's east end and Route 2) and Akala Island, a map of its own, with its rooms
                "TenCaratHill", "VerdantCavern", "Akala",
                "HauoliCity_MalasadaShop", "HauoliCity_IlimasHouse",
                "AlolaRoute2_PokemonCenter_1F", "AlolaRoute2_BerryFieldsHouse",
                "HeaheaCity_PokemonCenter_1F", "HeaheaCity_House",
                "PaniolaTown_PokemonCenter_1F", "PaniolaTown_House",
                "AkalaRoute5_PokemonCenter_1F",
                // Plan 23 · Z7: Ula'ula Island, Poni Island, Aether Paradise and the four caves (maps of the imported kind),
                // and the rooms of Malie City, Tapu Village, Po Town, Seafolk Village, Aether Paradise and the League
                "Ulaula", "Poni", "AetherParadise", "AncientPoniPath", "VastPoniCanyon", "PoniAltar", "MountLanakila",
                "MalieCity_PokemonCenter_1F", "MalieCity_Library", "MalieCity_Hall", "MalieCity_House", "MalieCity_TeaHouse",
                "HokulaniObservatory", "TapuVillage_PokemonCenter_1F", "TapuVillage_House", "TapuVillage_RanchHouse",
                "TapuVillage_Stables", "ThriftyMegamart", "ShadyHouse", "SkullManor", "PoTown_HouseA", "PoTown_HouseB",
                "PoTown_HouseC", "SeafolkVillage_PokemonCenter_1F", "SeafolkVillage_HouseA", "SeafolkVillage_HouseB",
                "SeafolkVillage_HouseC", "SeafolkVillage_HouseD", "AetherParadise_PokemonCenter_1F", "AetherParadise_House",
                "AetherParadise_Office", "AlolaLeague_Lobby", "AlolaLeague_HalaRoom", "AlolaLeague_OliviaRoom",
                "AlolaLeague_AcerolaRoom", "AlolaLeague_KahiliRoom", "AlolaLeague_KukuiRoom", "AlolaLeague_HallOfFame",
                // Plan 23 · Z6: the rest of Akala's rooms, and Diglett's Tunnel, a cave map of its own
                "DiglettsTunnel",
                "RoyalAvenue_PokemonCenter_1F", "RoyalAvenue_House", "AkalaRoute8_PokemonCenter_1F",
                "KonikoniCity_PokemonCenter_1F", "KonikoniCity_OliviasShop", "KonikoniCity_House",
                "AkalaOutskirts_RuinsOfLife", "HanoGrandResort",
                // Plan 23, the wave after the loose ends: Seaward Cave (a cave map of its own), the doors Z5 and Z6 left
                // shut, the Fossil Restoration Center, the three guardians' ruins and Ula'ula's last rooms
                "SeawardCave",
                "HauoliCity_CityHall", "HauoliCity_PoliceStation", "HauoliCity_ApparelShop", "AlolaRoute2_Motel",
                "MahaloTrail_RuinsOfConflict", "HeaheaCity_TouristBureau", "HeaheaCity_Hotel", "HeaheaCity_ResearchLab",
                "KonikoniCity_Restaurant", "PaniolaRanch_Nursery", "PaniolaTown_KiawesHouse", "RoyalAvenue_Megamart", "RoyalAvenue_Megamart_2F",
                "RoyalAvenue_Shop", "AkalaRoute8_Motel", "AkalaRoute8_FossilCenter", "AkalaRoute9_PoliceStation",
                "UlaulaRoute15_AetherHouse", "UlaulaRoute17_PoliceStation", "HainaDesert_RuinsOfAbundance",
                // Plan 23, Melemele's last door: Hau'oli City's Trainers' School
                "HauoliCity_TrainersSchool",
                // Plan 23, Melemele's last places: Sandy Cave off Big Wave Beach, a cave map of its own
                "SandyCave",
                // Plan 23 · Z8: Ultra Space's worlds (maps of the drawn kind, behind the Altar's wormhole), Megalo Tower's
                // top and the Battle Royal Dome
                "UltraDeepSea", "UltraJungle", "UltraDesert", "UltraPlant", "UltraCrater", "UltraForest", "UltraRuin",
                "UltraMegalopolis", "MegaloTower", "RoyalAvenue_BattleRoyalDome",
                // Plan 23, Alola finished: the Ultra Warp Ride's four worlds of the wilds
                "UltraWildsWater", "UltraWildsField", "UltraWildsCliff", "UltraWildsCave",
                // and Ultra Megalopolis's four houses
                "UltraMegalopolis_LampHouse", "UltraMegalopolis_VeyrasHome", "UltraMegalopolis_Archive", "UltraMegalopolis_Workshop",
                // The wave after Ultra Space: Resolution Cave, a cave map of its own under Poni Meadow
                "ResolutionCave",
                // Plan 23, the Battle Tree's inside and the rest of the islands: the Battle Tree's lobby and hall at the head of
                // Poni Gauntlet, and the geothermal power plant at the top of Blush Mountain
                "PoniGauntlet_BattleTree", "PoniGauntlet_BattleTreeHall", "BlushMountain_PowerPlant",
            }
        },
        new()
        {
            Id = Galar, Name = "Galar", Generation = 8, File = RegionFiles.Load(Galar),
            // Galar on the open world's engine (plan 33 · GL1; plan 32): its outdoors are the open map "Galar"
            // (Data/world3d/galar, Region.OpenMaps), and these its grid rooms behind their doors. A new game begun
            // there wakes in the player's room in Postwick; a Champion come across from Alola is inside the house's door
            Start = new MapSpot("Postwick_PlayersHouse_2F", 4, 6, Direction.Down),
            Arrival = new MapSpot("Postwick_PlayersHouse_1F", 6, 10, Direction.Up),
            // Where a return to Galar lands (plan 33 · GL7): beside the airline's attendant in Wyndon Airfield's lounge,
            // whose plane flies back to every region entered once Galar's Hall of Fame is set (plan 18 · W8)
            Harbour = new MapSpot("Wyndon_Airfield", 6, 4, Direction.Right),
            Maps = new[]
            {
                // Plan 33 · GL1: Postwick's two houses, Wedgehurst's station, Pokémon Center, research lab and house, and
                // Professor Magnolia's house at the end of Route 2
                "Postwick_PlayersHouse_1F", "Postwick_PlayersHouse_2F", "Postwick_HopsHouse",
                "Wedgehurst_Station", "Wedgehurst_PokemonCenter", "Wedgehurst_ResearchLab", "Wedgehurst_House",
                "Route2_MagnoliasHouse",
                // Plan 33 · GL4: Motostoke's Pokémon Center, hotel, stadium and its pitch, the Galar Mine, and Turffield's
                // Pokémon Center, stadium, mission field and pitch
                "Motostoke_PokemonCenter", "Motostoke_Hotel", "Motostoke_Stadium", "Motostoke_StadiumPitch", "GalarMine",
                "Turffield_PokemonCenter", "Turffield_Stadium", "Turffield_StadiumMission", "Turffield_StadiumPitch",
                // Plan 33 · GL4, its second session: Hulbury's Pokémon Center, stadium, mission and pitch, Galar Mine
                // No. 2, and Kabu's mission in Motostoke's stadium
                "Hulbury_PokemonCenter", "Hulbury_Stadium", "Hulbury_StadiumMission", "Hulbury_StadiumPitch", "GalarMine2",
                "Motostoke_StadiumMission",
                // Plan 33 · GL5, its first session: the doors GL4 owed (the Pokémon Nursery, Hulbury's seafood restaurant
                // and lighthouse); Hammerlocke's Pokémon Center and the vault; Stow-on-Side's Pokémon Center, stadium,
                // mission and pitch; Glimwood Tangle; Ballonlea's Pokémon Center, stadium, mission and pitch
                "Route5_Nursery", "Hulbury_Restaurant", "Hulbury_Lighthouse",
                "Hammerlocke_PokemonCenter", "Hammerlocke_Vault",
                "StowOnSide_PokemonCenter", "StowOnSide_Stadium", "StowOnSide_StadiumMission", "StowOnSide_StadiumPitch",
                "GlimwoodTangle",
                "Ballonlea_PokemonCenter", "Ballonlea_Stadium", "Ballonlea_StadiumMission", "Ballonlea_StadiumPitch",
                // Plan 33 · GL5, its second session: Circhester's Pokémon Center, stadium, mission and pitch, Spikemuth's
                // Pokémon Center, and Hammerlocke's stadium, mission and pitch
                "Circhester_PokemonCenter", "Circhester_Stadium", "Circhester_StadiumMission", "Circhester_StadiumPitch",
                "Spikemuth_PokemonCenter",
                "Hammerlocke_Stadium", "Hammerlocke_StadiumMission", "Hammerlocke_StadiumPitch",
                // Plan 33 · GL6: Wyndon's Pokémon Center, stadium and its pitch, and Rose Tower's lobby and Energy Plant
                "Wyndon_PokemonCenter", "Wyndon_Stadium", "Wyndon_StadiumPitch", "Wyndon_RoseTower", "Wyndon_EnergyPlant",
                // Plan 33 · GL7: the airfield's lounge by Wyndon's station, where the plane on to Paldea leaves
                "Wyndon_Airfield",
                // Plan 33 · GL8: the Isle of Armor's station and the Master Dojo, on Galar's second open map, "IsleOfArmor"
                // (Data/world3d/isle_of_armor)
                "ArmorStation", "MasterDojo",
                // (GL8's second session: the insides of the Towers of Two Fists)
                "TowerOfDarkness", "TowerOfWaters",
                // Plan 47 · WD7c: Motostoke's boutique, a room of ours (the clothing floor of Galar)
                "Motostoke_Boutique",
                // Plan 33 · GL9: the Crown Tundra's station, Peony's lodge and the mayor's house, on Galar's third open map,
                // "CrownTundra" (Data/world3d/crown_tundra)
                "CrownTundraStation", "Freezington_PeonysLodge", "Freezington_MayorsHouse",
                // (GL9's second session: the halls of the four temples and the Max Lair's upper station)
                "RockPeakRuins", "IcebergRuins", "IronRuins", "SplitDecisionRuins", "MaxLair",
            }
        },
        new()
        {
            Id = Paldea, Name = "Paldea", Generation = 9, File = RegionFiles.Load(Paldea),
            // Paldea on the open world's engine (plan 34 · PD1; plan 32), as Galar is: its outdoors are the open map
            // "Paldea" (Data/world3d/paldea, Region.OpenMaps), and these its grid rooms behind their doors. A new game begun
            // there wakes in the player's room in Cabo Poco; a Champion come across from Galar is inside the house's door
            Start = new MapSpot("CaboPoco_PlayersHouse_2F", 4, 6, Direction.Down),
            Arrival = new MapSpot("CaboPoco_PlayersHouse_1F", 6, 10, Direction.Up),
            // Where a return to Paldea lands (plan 18 · W8): inside the door of Los Platos's Pokémon Center, the first
            // Pokémon Center of the road north; Paldea has no airport of the original's (the rulings' "Paldea's first chapter")
            Harbour = new MapSpot("LosPlatos_PokemonCenter", 8, 12, Direction.Up),
            Maps = new[]
            {
                // Plan 34 · PD1: the player's house and the president's in Cabo Poco, Inlet Grotto under the cliffs, Los
                // Platos's Pokémon Center and the academy's entrance hall at the top of Mesagoza's stairs
                "CaboPoco_PlayersHouse_1F", "CaboPoco_PlayersHouse_2F", "CaboPoco_NemonasHouse", "InletGrotto",
                "LosPlatos_PokemonCenter", "Mesagoza_AcademyHall",
                // Plan 34 · PD3: the South and East Provinces' three Pokémon Centers and their three gyms, each a lobby
                // and the test behind it with its leader at the end
                "Cortondo_PokemonCenter", "Cortondo_Gym", "Cortondo_GymTest",
                "Artazon_PokemonCenter", "Artazon_Gym", "Artazon_GymTest",
                "Levincia_PokemonCenter", "Levincia_Gym", "Levincia_GymTest",
                // Plan 34 · PD6, its first session: the West Province's three Pokémon Centers, Cascarrafa's and Medali's
                // gyms with their halls, and Medali's Treasure Eatery, where Larry's test is ordered
                "Cascarrafa_PokemonCenter", "Cascarrafa_Gym", "Cascarrafa_GymTest",
                "PortoMarinada_PokemonCenter",
                "Medali_PokemonCenter", "Medali_Gym", "Medali_GymTest", "Medali_TreasureEatery",
                // Plan 34 · PD6, its second session: the last three gyms' towns, each a Pokémon Center, a gym and its hall
                // (Montenevera's concert hall, Alfornada's studio, Glaseado's hall at the mountain's top)
                "Montenevera_PokemonCenter", "Montenevera_Gym", "Montenevera_GymTest",
                "Alfornada_PokemonCenter", "Alfornada_Gym", "Alfornada_GymTest",
                "Glaseado_PokemonCenter", "Glaseado_Gym", "Glaseado_GymTest",
                // Plan 34 · PD8, its first session: the Pokémon League by Mesagoza's south wall, its lobby (Rika's
                // interview) and the battle court of the Elite Four, Geeta and Nemona
                "PaldeaLeague_Lobby", "PaldeaLeague_Court",
                // Plan 34 · PD8, its second session: the Zero Gate's hall on the crater's rim, Area Zero down the crater
                // with its four research stations (a cave-set grid map), and the Zero Lab at its bottom
                "AreaZero_Gate", "AreaZero", "AreaZero_ZeroLab",
                // Plan 34 · PD9: the academy's battle court, where the Academy Ace Tournament is fought after the Way Home
                "Mesagoza_AceCourt",
                // Plan 34 · PD10: Mossui Town's community centre, shop and the grandparents' house, on Paldea's second open map,
                // "Kitakami" (Data/world3d/kitakami)
                "Kitakami_CommunityCenter", "Kitakami_Shop", "Kitakami_GrandparentsHouse",
                // Plan 34 · PD11: Blueberry Academy under the sea, whose lift comes up on Paldea's third open map, "Terarium" (Data/world3d/terarium)
                "Blueberry_EntranceHall", "Blueberry_Classroom", "Blueberry_LeagueClub",
                // ... its second session: the match hall, and the Underdepths under Area Zero's lab with Terapagos's hall at their end
                "Blueberry_MatchHall", "AreaZero_Underdepths", "AreaZero_CrystalHall",
                // Plan 47 · WD7c: Mesagoza's boutique by the plaza, a room of ours (the clothing floor of Paldea)
                "Mesagoza_Boutique",
            }
        },
        new()
        {
            Id = Carpathia, Name = "Carpathia", Generation = 10, File = RegionFiles.Load(Carpathia),
            // Carpathia on the open world's engine (plan 46 · CP18; plan 32), as Galar and Paldea are: its outdoors are the
            // open map "Carpathia" (Data/world3d/carpathia), and these its grid rooms behind their doors. A new game begun
            // there wakes in the player's room in Vatra Nucului on the evening of the sezatoare. A Champion come across
            // from Paldea lands in Pescarusa's Pokémon Center on the coast (since plan 46 · CP19's second sitting; an
            // Arrival must be a grid room's tile), whose OnEnter sends them out onto the quay, where Doina rides them in
            // to the village (Pescarusa_PokemonCenter.txt, pescarusa.txt)
            Start = new MapSpot("VatraNucului_PlayersHouse_2F", 4, 6, Direction.Down),
            Arrival = new MapSpot("Pescarusa_PokemonCenter", 8, 12, Direction.Up),
            // Where a return to Carpathia lands (plan 18 · W8): since plan 46 · CP19, Pescărușa's Pokémon Center on the
            // coast, the port the ships put in at (Paldea's harbour is Los Platos's Pokémon Center the same way)
            Harbour = new MapSpot("Pescarusa_PokemonCenter", 8, 12, Direction.Up),
            Maps = new[]
            {
                // Plan 46 · CP18: Vatra Nucului's rooms, the player's house on its two floors, Bunica Floarea's house where
                // the sezatoare is held, the rival's family's farmhouse on the hill, a neighbour's house and the
                // fisherman's hut on the bank
                "VatraNucului_PlayersHouse_1F", "VatraNucului_PlayersHouse_2F", "VatraNucului_FloareasHouse",
                "VatraNucului_Farmhouse", "VatraNucului_NeighboursHouse", "VatraNucului_FishermansHut",
                // (CP18's second sitting) Ochișoara's lab, Pokémon Center and clockmaker's, and Plaiul Soarelui's observatory
                "Ochisoara_DoinasLab", "Ochisoara_PokemonCenter", "Ochisoara_Clockmaker", "PlaiulSoarelui_Observatory",
                // (CP19) Pescărușa's Pokémon Center, its gym and its old casino; Plaureni's gym
                "Pescarusa_PokemonCenter", "Pescarusa_Gym", "Pescarusa_Casino", "Plaureni_Gym",
                // (CP20) Chipeana's Pokémon Center and its gym
                "Chipeana_PokemonCenter", "Chipeana_Gym",
                // (CP21) Colțul Vântului's Pokémon Center and its gym
                "ColtulVantului_PokemonCenter", "ColtulVantului_Gym",
                // (CP22) Ocna Adâncă's Pokémon Center, and Brumari's with its gym
                "OcnaAdanca_PokemonCenter", "Brumari_PokemonCenter", "Brumari_Gym",
            // (CP23) Șindrilești's Pokémon Center and its gym
            "Sindrilesti_PokemonCenter", "Sindrilesti_Gym",
            // (CP24) Voioasa's Pokémon Center and its gym in the opera
            "Voioasa_PokemonCenter", "Voioasa_Gym",
            // (CP25) Cetatea Corbului's Pokémon Center, the Ghost gym in the castle's chapel and Team Zenith's keep on its
            // three floors and roof
            "CetateaCorbului_PokemonCenter", "CetateaCorbului_Gym", "CetateaCorbului_Keep1F", "CetateaCorbului_Keep2F",
            "CetateaCorbului_Keep3F", "CetateaCorbului_KeepRoof",
            // the castle's dark halls, where Ecaterina's candle is carried
            "CetateaCorbului_Halls",
            // (CP25b) the crest of the ridge, beyond the tunnel's bore
            "CreastaFurtunii",
            // (CP26) the League in Voioasa's palace: its hall, the Elite Four's four rooms one after another, the throne
            // room and the Hall of Fame
            "Voioasa_PalaceHall", "Voioasa_PalaceNightRoom", "Voioasa_PalaceCalusRoom", "Voioasa_PalaceMeadowRoom",
            "Voioasa_PalaceMudRoom", "Voioasa_PalaceThroneRoom", "Voioasa_PalaceHallOfFame",
            }
        },
        // Side regions stand after the chain (plan 23 · Z17)
        new()
        {
            Id = Hisui, Name = "Hisui", Generation = 8, Side = true, File = RegionFiles.Load(Hisui),
            // Hisui drawn by hand on the tile grid (plan 23 · Z17; tools/MapDraw/hisui). A new game begun there, and a Champion
            // of Sinnoh the first time through Celestic Town's ruins, wakes on Prelude Beach beside the stone that is the way
            // back; a return lands in Jubilife Village before Galaxy Hall's door
            Start = new MapSpot("JubilifeVillage", 48, 77, Direction.Up),
            Arrival = new MapSpot("JubilifeVillage", 47, 21, Direction.Down),
            Maps = new[]
            {
                "JubilifeVillage",
                // Plan 23 · Z17: Galaxy Hall, the player's quarters, the Wallflower and the general store, hand-made map files
                "JubilifeVillage_GalaxyHall", "JubilifeVillage_Quarters", "JubilifeVillage_Wallflower", "JubilifeVillage_GeneralStore", "JubilifeVillage_Clothier",
                // Plan 23 · Z18: the first open area, a matrix of its own
                "ObsidianFieldlands",
                // Plan 23 · Z18, second part: the Crimson Mirelands, a matrix of its own
                "CrimsonMirelands",
                // Plan 23 · Z20: the Cobalt Coastlands, a matrix of its own
                "CobaltCoastlands",
                // Plan 23 · Z20, second part: the Coronet Highlands and the Alabaster Icelands, matrices of their own
                "CoronetHighlands",
                "AlabasterIcelands",
            }
        },
        new()
        {
            Id = Lumiose, Name = "Lumiose", Generation = 9, Side = true, File = RegionFiles.Load(Lumiose),
            // Lumiose City in another time (plan 23 · Z21; tools/MapDraw/lumiose, Z2's city copied and changed by hand). A
            // new game begun there, and a Kalos Champion off the night train from Lumiose Station, comes in at Hotel Z's
            // lobby, the era's home; a return lands there too
            Start = new MapSpot("LumioseZA_HotelZ", 6, 9, Direction.Up),
            Arrival = new MapSpot("LumioseZA_HotelZ", 6, 9, Direction.Up),
            Maps = new[]
            {
                "LumioseZA",
                // Plan 23 · Z21: Hotel Z's lobby and the player's room upstairs, and the city's Pokémon Center, hand-made map files
                "LumioseZA_HotelZ", "LumioseZA_HotelZRoom", "LumioseZA_PokemonCenter",
            }
        },
        new()
        {
            Id = Hub, Name = "Wayhaven", Generation = 0, Side = true, File = RegionFiles.Load(Hub),
            // The hub drawn by hand (plan 41 · EG1; tools/MapDraw/hub). No new game begins here (--region refuses it): the
            // start is its first landing, on the quay before the harbour hall, and every return lands in the hall beside
            // its attendant
            Start = new MapSpot("Hub", 42, 42, Direction.Up),
            Harbour = new MapSpot("Hub_HarbourHall", 3, 4, Direction.Up),
            Maps = new[]
            {
                "Hub",
                // Plan 41 · EG1: the harbour hall and the Pokémon Center with its floor above and below, hand-made map files (Data/maps)
                "Hub_HarbourHall", "Hub_PokemonCenter", "Hub_PokemonCenter2F", "Hub_PokemonCenterB1F",
                // Plan 41 · EG2, EG4, EG7: the Laurel Gallery, the Laurel Court and the Open Door Agency
                "Hub_HallOfChampions", "Hub_Arena", "Hub_Office",
                // Plan 41 · EG9: Grayfall Keep on the islet, reached by Looker's boat
                "Hub_Keep",
                // Plan 41 · EG3: Pennant Hall
                "Hub_Plaza",
            }
        }
    };

    private static readonly RegionLink[] links =
    {
        // Sinnoh first: the way on from its Hall of Fame, by ship from Canalave's pier, where W8 makes Sinnoh's harbour.
        // Its captain stands at the end of the pier beside Sailor Eldritch once the Hall of Fame is entered (plan 18 · W4,
        // part b: Canalave's overlay, common.Attendant on the map of Sinnoh); plan 18 · W5 gives the crossing its scene.
        new() { From = Sinnoh, To = Kanto, Transport = Transport.Boat, Vessel = "ship", DepartureMap = "Sinnoh" },
        // As in HeartGold and SoulSilver, but the other way round: the ship sails from Vermilion to Olivine.
        // Its captain stands on the quay in Vermilion City (plan 19 · K8: Vermilion's overlay, common.Attendant on the map of Kanto).
        new() { From = Kanto, To = Johto, Transport = Transport.Boat, Vessel = "ship", DepartureMap = "Kanto" },
        // From Johto by sea too: its sailor stands before the quay in Olivine's port hall (plan 20 · J12: the hall's overlay,
        // common.Attendant), where HeartGold's S.S. Aqua leaves from; a ferry, as plan 18's table has it
        new() { From = Johto, To = Hoenn, Transport = Transport.Boat, Vessel = "ferry", DepartureMap = "Olivine_PortHall" },
        // From Hoenn by sea as well: the captain stands on the quay of Lilycove City's harbour once Hoenn's Hall of Fame is
        // entered (plan 21 · H9, part b: the harbour's overlay, common.Attendant), where Emerald's ferries leave from
        new() { From = Hoenn, To = Unova, Transport = Transport.Boat, Vessel = "ship", DepartureMap = "LilycoveCity_Harbor" },
        // The later regions by air, as the table proposes; their plans (23) name where they leave from
        // From Unova by air: the airline's attendant stands in the east wing of Mistralton City's cargo hall once Unova's Hall of
        // Fame is entered (plan 22 · U9, part c: the hall's overlay, common.Attendant)
        new() { From = Unova, To = Kalos, Transport = Transport.Plane, Vessel = "plane", DepartureMap = "MistraltonCity_CargoHall" },
        // From Kalos by air (plan 23 · Z5, first part; confirmed by Z4, which keeps the departure where Z5 put it, Kalos having no
        // airport in the original): the airline's attendant stands in Lumiose City's Pokémon Center once Kalos's Hall of Fame
        // is entered (KalosLeague_HallOfFame.txt sets KalosHallOfFame; common.Attendant)
        new() { From = Kalos, To = Alola, Transport = Transport.Plane, Vessel = "plane", DepartureMap = "LumioseCity_PokemonCenter_1F" },
        // From Alola by air (plan 23 · Z8's link, built with plan 33 · GL1 once Galar had maps): the airline's attendant
        // stands in Hau'oli City's Pokémon Center once Alola's Hall of Fame is entered, as Lumiose City's does for Kalos
        new() { From = Alola, To = Galar, Transport = Transport.Plane, Vessel = "plane", DepartureMap = "HauoliCity_PokemonCenter_1F" },
        // From Galar by air (plan 33 · GL7): the airline's attendant in the airfield's lounge by Wyndon's station, shown by
        // GalarHallOfFame; the plane lands in Paldea since plan 34 · PD1 gave it maps
        new() { From = Galar, To = Paldea, Transport = Transport.Plane, Vessel = "plane", DepartureMap = "Wyndon_Airfield" },
        // From Paldea by sea (plan 46 · CP18): the ship's sailor in Los Platos's Pokémon Center, Paldea's harbour where a
        // return lands, once Paldea's Hall of Fame is entered (the room's own person, shown by PaldeaHallOfFame); the
        // chapters land it on Pescărușa's quay, CP19's, so until that stands it lands inside the player's house
        new() { From = Paldea, To = Carpathia, Transport = Transport.Boat, Vessel = "ship", DepartureMap = "LosPlatos_PokemonCenter" },
        // The branches (plan 23 · Z17, decision 3): Hisui off Sinnoh, through the light at the heart of the ancient painting
        // in Celestic Town's ruins once Sinnoh's Hall of Fame is entered (celestic_town_cave.txt's Painting, `travel to`),
        // and back by the stone on Prelude Beach (prelude_beach.txt's Stone). No attendant: the scene is the way
        new() { From = Sinnoh, To = Hisui, Kind = LinkKind.Side, Transport = Transport.Undecided, Vessel = "rift", DepartureMap = "CelesticTownCave" },
        // The Lumiose era off Kalos (plan 23 · Z21, decision 10): the night train from a platform of Lumiose Station once
        // Kalos's Hall of Fame is entered (LumioseCity_Station.txt's Conductor, `travel to`), and back by the same train from
        // Hotel Z's lobby (LumioseZA_HotelZ.txt's Bellhop). No attendant: the scene is the way
        new() { From = Kalos, To = Lumiose, Kind = LinkKind.Side, Transport = Transport.Undecided, Vessel = "train", DepartureMap = "LumioseCity_Station" },
        // The hub's own harbour (plan 41 · EG1): its attendant in the harbour hall sails to every region entered, asking no
        // Hall of Fame of the hub (LinksFrom); it names the hub at both ends. The way in is every finished region's own
        // harbour, on that harbour's vessel, once the hub is open
        new() { From = Hub, To = Hub, Kind = LinkKind.Hub, Transport = Transport.Boat, Vessel = "ship", DepartureMap = "Hub_HarbourHall" }
    };

    // The chain as the packs in use make it (plan 16 · T14): worked out again whenever DataLayers.Use puts other packs
    // in use, and with none it is the arrays above, the very same objects
    private static (IReadOnlyList<DataLayer> Packs, RegionChain Chain)? current;
    private static readonly object chaining = new();

    /// <summary>The chain of the packs in use now (<see cref="DataLayers.Packs"/>): the game's own regions and links with none.</summary>
    public static RegionChain Chain
    {
        get
        {
            var packs = DataLayers.Packs;
            var c = current;
            if (c is { } known && ReferenceEquals(known.Packs, packs)) return known.Chain;
            lock (chaining)
            {
                if (current is { } again && ReferenceEquals(again.Packs, packs)) return again.Chain;
                var chain = With(packs);
                foreach (string problem in chain.Problems) Core.Diagnostics.Log.Warn($"A pack's region: {problem}");
                current = (packs, chain);
                return chain;
            }
        }
    }

    /// <summary>
    /// The chain with the regions these packs add joined to it (plan 16 · T14; docs/packs.md, "A region of your own"):
    /// a region file a pack carries whose id no region of the game's has is a region of its own, made from what its
    /// file says (its name, start, arrival and maps). One whose file names the last region with maps in <c>after</c>
    /// joins the chain right after it, the way from that region to the next going on from the new one instead; one
    /// that names another, or none, is a region whose maps are its own and that nothing sails to, and it is said in
    /// <see cref="RegionChain.Problems"/>. With no pack the chain is the game's own.
    /// </summary>
    public static RegionChain With(IReadOnlyList<DataLayer> packs)
    {
        var problems = new List<string>();
        if (packs.Count == 0) return new RegionChain(regions, links, problems);
        var chain = new List<Region>(regions);
        var ways = new List<RegionLink>(links);
        var loose = new List<Region>();
        foreach (var layer in packs)
            foreach (var (file, path) in PackRegionFiles(layer, problems))
            {
                string id = file.Id is { Length: > 0 } named ? named : System.IO.Path.GetFileNameWithoutExtension(path);
                if (chain.Concat(loose).Any(r => string.Equals(r.Id, id, StringComparison.OrdinalIgnoreCase)))
                {
                    if (file.After != null || file.Maps != null || file.Start != null)
                        problems.Add($"{path}: the region {id} is there already; a pack adds a region of a new name.");
                    continue;
                }
                var region = new Region
                {
                    Id = id,
                    Name = file.Name is { Length: > 0 } name ? name : id,
                    Generation = file.Generation ?? 0,
                    File = file,
                    Pack = layer.Pack?.Name,
                    Start = file.Start?.ToSpot(),
                    Arrival = file.Arrival?.ToSpot(),
                    Maps = (IReadOnlyList<string>?)file.Maps ?? Array.Empty<string>()
                };
                // The last region with maps: where a new region may join
                // (a side region is no step of the journey, and nothing joins after it: plan 23 · Z17)
                int last = chain.FindLastIndex(r => r.IsBuilt && !r.Side);
                if (file.After == null)
                {
                    problems.Add($"{path}: {id} names no region in \"after\", so nothing sails to it.");
                    loose.Add(region);
                    continue;
                }
                if (last < 0 || !string.Equals(chain[last].Id, file.After, StringComparison.OrdinalIgnoreCase))
                {
                    problems.Add($"{path}: {id} joins after {file.After}, but a region joins only after the last with maps, {(last < 0 ? "none" : chain[last].Id)}.");
                    loose.Add(region);
                    continue;
                }
                chain.Insert(last + 1, region);
                string before = chain[last].Id;
                var onward = ways.FirstOrDefault(l => l.Kind == LinkKind.Next && string.Equals(l.From, before, StringComparison.OrdinalIgnoreCase));
                int at = onward == null ? ways.Count : ways.IndexOf(onward);
                if (onward != null) ways.RemoveAt(at);
                var into = file.Link ?? new RegionLinkFile();
                ways.Insert(at, new RegionLink
                {
                    From = before, To = id, Transport = into.Transport, Vessel = into.Vessel,
                    DepartureMap = into.DepartureMap, Attendant = into.Attendant
                });
                // The way on that left the region before now leaves this one, with nobody to take it yet
                if (onward != null)
                    ways.Insert(at + 1, new RegionLink { From = id, To = onward.To, Transport = onward.Transport, Vessel = onward.Vessel });
            }
        chain.AddRange(loose);
        return new RegionChain(chain, ways, problems);
    }

    /// <summary>The region files a pack carries that are no game region's own (a pack's copy of one replaces the game's file instead).</summary>
    private static IEnumerable<(RegionFile File, string Path)> PackRegionFiles(DataLayer layer, List<string> problems)
    {
        string folder = System.IO.Path.Combine(layer.Root, "regions");
        if (!System.IO.Directory.Exists(folder)) yield break;
        foreach (string path in System.IO.Directory.GetFiles(folder, "*.json").OrderBy(p => p, StringComparer.Ordinal))
        {
            string name = System.IO.Path.GetFileNameWithoutExtension(path);
            if (regions.Any(r => string.Equals(r.Id, name, StringComparison.OrdinalIgnoreCase))) continue;
            RegionFile? file = null;
            try
            {
                file = GameDataFiles.Deserialize<RegionFile>(System.IO.File.ReadAllText(path));
            }
            catch (System.Text.Json.JsonException e)
            {
                problems.Add($"{path}: it can't be read ({e.Message}).");
            }
            if (file != null) yield return (file, path);
        }
    }

    /// <summary>Every region, in the order of the journey: Sinnoh, then generation order from Kanto, and a pack's after the last with maps.</summary>
    public static IReadOnlyList<Region> All => Chain.Regions;

    public static IReadOnlyList<RegionLink> Links => Chain.Links;

    /// <summary>The region every new game starts in: the chain's first, Sinnoh. Only a switch or a tool names another (<c>GameEngine.NewGameRegion</c>).</summary>
    public static Region First => regions[0];

    public static Region? Get(string id) => Chain.Get(id);

    /// <summary>The region a map belongs to, or null for a map no region lists.</summary>
    public static Region? RegionOfMap(string mapName) => Chain.RegionOfMap(mapName);

    /// <summary>The way on from a region to the next one, or null for the last region (and for a side region, which has none).</summary>
    public static RegionLink? LinkFrom(string regionId) => Chain.LinkFrom(regionId);

    /// <summary>
    /// The branches from a region to its side regions (plan 23 · Z17: Sinnoh's to Hisui), each open once the region's
    /// Hall of Fame is entered (<see cref="CheckTravel"/>) and taken by a scene of its own, never by its attendant.
    /// </summary>
    public static IReadOnlyList<RegionLink> SideLinksFrom(string regionId) =>
        Chain.Links.Where(l => l.Kind == LinkKind.Side && string.Equals(l.From, regionId, StringComparison.OrdinalIgnoreCase)).ToList();

    /// <summary>The branch that leads into a side region, or null for a region of the chain (plan 23 · Z17).</summary>
    public static RegionLink? SideLinkInto(string regionId) =>
        Chain.Links.FirstOrDefault(l => l.Kind == LinkKind.Side && string.Equals(l.To, regionId, StringComparison.OrdinalIgnoreCase));

    /// <summary>
    /// Every way a region's harbour sails now (plan 18 · W8, decision 9 (a), answered 2026-11-03): nothing before the
    /// region's Hall of Fame; after it the way on first (where the next region is built), then a way back to every other
    /// region the player has entered (<see cref="StoryState.HasEntered"/>) and that has maps, in the chain's order. A way
    /// back is the harbour's own vessel (its link's transport, vessel and departure) to the other region. Nobody leaves a
    /// region before its Hall of Fame, so every way back lands in a region whose story is over or still ahead of the player.
    /// </summary>
    public static IReadOnlyList<RegionLink> LinksFrom(Region region, StoryState story)
    {
        var ways = new List<RegionLink>();
        // The hub's own harbour (plan 41 · EG1) sails to every region of the chain entered, with no Hall of Fame asked
        if (region.IsHub)
        {
            if (HarbourLinkOf(region.Id) is not { } own) return ways;
            foreach (var other in All)
                if (other.IsBuilt && !other.Side && story.HasEntered(other.Id))
                    ways.Add(new RegionLink { From = region.Id, To = other.Id, Transport = own.Transport, Vessel = own.Vessel, DepartureMap = own.DepartureMap });
            return ways;
        }
        if (!story.Has(region.StoryCompleteFlag) || HarbourLinkOf(region.Id) is not { } onward) return ways;
        if (Get(onward.To) is { IsBuilt: true }) ways.Add(onward);
        foreach (var other in All)
        {
            if (other == region || !other.IsBuilt || other.Side || ways.Any(w => string.Equals(w.To, other.Id, StringComparison.OrdinalIgnoreCase))) continue;
            if (!story.HasEntered(other.Id)) continue;
            ways.Add(new RegionLink
            {
                From = region.Id, To = other.Id, Transport = onward.Transport, Vessel = onward.Vessel, DepartureMap = onward.DepartureMap
            });
        }
        // The hub after the regions entered, on this harbour's own vessel, once two Halls of Fame have opened it (plan 41 · EG1)
        if (!region.Side && HubOpen(story) && Get(Hub) is { } hub)
            ways.Add(new RegionLink { From = region.Id, To = hub.Id, Transport = onward.Transport, Vessel = onward.Vessel, DepartureMap = onward.DepartureMap });
        return ways;
    }

    /// <summary>
    /// The link whose vessel and departure a region's harbour uses: the chain's way on, or the hub's own (plan 41 · EG1),
    /// or for the chain's last region (plan 46 · CP26: Carpathia) the way it was come into turned round: the same vessel
    /// back to the region before, from the last region's own harbour (<see cref="Region.HarbourSpot"/>). Null for a
    /// region with no harbour (a branch).
    /// </summary>
    public static RegionLink? HarbourLinkOf(string regionId) =>
        LinkFrom(regionId) ?? Links.FirstOrDefault(l => l.Kind == LinkKind.Hub && string.Equals(l.From, regionId, StringComparison.OrdinalIgnoreCase))
        ?? HarbourOfTheLast(regionId);

    /// <summary>The last region's harbour (plan 46 · CP26): the link into it turned round, sailing from its own harbour.</summary>
    private static RegionLink? HarbourOfTheLast(string regionId)
    {
        if (Get(regionId) is not { IsBuilt: true, Side: false, HarbourSpot: { } harbour } region) return null;
        if (Links.FirstOrDefault(l => l.Kind == LinkKind.Next && string.Equals(l.To, region.Id, StringComparison.OrdinalIgnoreCase)) is not { } into) return null;
        return new RegionLink { From = region.Id, To = into.From, Transport = into.Transport, Vessel = into.Vessel, DepartureMap = harbour.Map };
    }

    /// <summary>The most answers a harbour's question shows besides STAY before it asks in two steps (the field's <c>ChoiceBox</c> holds six).</summary>
    public const int HarbourAnswers = 5;

    /// <summary>
    /// Where a crossing along a link lands (plan 18 · W8): a region already entered on its <see cref="Region.Harbour"/>
    /// (a return), and one never entered on its arrival, as W4's first crossing did.
    /// </summary>
    public static MapSpot LandingOf(Region to, StoryState story) => story.HasEntered(to.Id) ? to.HarbourSpot! : to.ArrivalSpot!;

    /// <summary>What the attendant of a harbour with more than one way says before asking where (plan 18 · W8).</summary>
    public static List<string> HarbourLines(Region from, IReadOnlyList<RegionLink> ways)
    {
        var onward = ways[0];
        string vessel = Core.Text.Of($"attendant.vessel.{onward.VesselWord}");
        // The hub crowns nobody: its harbour only says where it sails (plan 41 · EG1)
        if (from.IsHub) return new() { Core.Text.Of("attendant.hubHarbour", ("vessel", vessel)) };
        return new() { Core.Text.Of("attendant.harbour", ("from", from.Name), ("vessel", vessel)) };
    }

    /// <summary>Whether the player may take a link now, given what they have done.</summary>
    public static TravelCheck CheckTravel(RegionLink link, StoryState progress)
    {
        var from = Get(link.From)!;
        // The hub has no story to finish: its harbour sails as soon as it is stood in (plan 41 · EG1)
        if (!from.IsHub && !progress.Has(from.StoryCompleteFlag)) return TravelCheck.StoryUnfinished;
        return Get(link.To)!.IsBuilt ? TravelCheck.Ready : TravelCheck.DestinationNotBuilt;
    }

    /// <summary>What the person who takes the player across says, for each outcome of <see cref="CheckTravel"/>.</summary>
    /// <summary>
    /// The sound the dark of a crossing opens with (plan 18 · W5): a plane's engine, or a ship's horn for whatever sails
    /// (a ship, a ferry, and a way still undecided).
    /// </summary>
    public static string CrossingSound(RegionLink link) => link.VesselWord == "plane" ? "crossing_engine" : "crossing_horn";

    /// <summary>The one line said over the dark of a crossing (plan 18 · W5), by the vessel, naming where it goes.</summary>
    public static string VoyageLine(RegionLink link)
    {
        string word = link.VesselWord;
        return Core.Text.Of($"crossing.voyage.{word}", ("to", Get(link.To)!.Name));
    }

    public static List<string> AttendantLines(RegionLink link, TravelCheck check)
    {
        // The string table's attendant words (plan 17), the vessel's word among them
        string from = Get(link.From)!.Name;
        string to = Get(link.To)!.Name;
        string word = link.VesselWord;
        string vessel = Core.Text.Of($"attendant.vessel.{word}");
        return check switch
        {
            TravelCheck.StoryUnfinished => new()
            {
                Core.Text.Of("attendant.goes", ("vessel", vessel), ("to", to)),
                Core.Text.Of("attendant.championsOnly", ("from", from))
            },
            TravelCheck.DestinationNotBuilt => new()
            {
                Core.Text.Of("attendant.congratulations", ("from", from)),
                Core.Text.Of("attendant.notReady", ("vessel", vessel), ("to", to))
            },
            _ => new()
            {
                Core.Text.Of("attendant.ready", ("from", from), ("vessel", vessel), ("to", to)),
                // Under option B the whole team crosses (plan 18 · W4, part b), and the attendant says so before anyone agrees
                Core.Text.Of("attendant.welcome")
            }
        };
    }
}

/// <summary>
/// The regions and the ways between them as one set (plan 16 · T14): the game's own, or those with the regions packs
/// add joined in (<see cref="RegionDatabase.With"/>), and what was wrong with a pack's region file.
/// </summary>
public sealed class RegionChain
{
    public RegionChain(IReadOnlyList<Region> regions, IReadOnlyList<RegionLink> links, IReadOnlyList<string> problems)
    {
        Regions = regions;
        Links = links;
        Problems = problems;
    }

    public IReadOnlyList<Region> Regions { get; }
    public IReadOnlyList<RegionLink> Links { get; }

    /// <summary>A line for each region file a pack carries that couldn't be joined to the chain, and why.</summary>
    public IReadOnlyList<string> Problems { get; }

    public Region? Get(string id) =>
        Regions.FirstOrDefault(r => string.Equals(r.Id, id, StringComparison.OrdinalIgnoreCase));

    public Region? RegionOfMap(string mapName) =>
        // A place of the day in the sky is laid on its region's own map as it is landed on (plan 38 · EX7, part b)
        Overworld.SkyPlaces.RegionOfMap(mapName) is { } sky ? Regions.FirstOrDefault(r => string.Equals(r.Id, sky, StringComparison.OrdinalIgnoreCase))
            : Regions.FirstOrDefault(r => r.Maps.Contains(mapName, StringComparer.OrdinalIgnoreCase));

    public RegionLink? LinkFrom(string regionId) =>
        Links.FirstOrDefault(l => l.Kind == LinkKind.Next && string.Equals(l.From, regionId, StringComparison.OrdinalIgnoreCase));

    /// <summary>The regions packs add, in the chain's order.</summary>
    public IEnumerable<Region> OfPacks => Regions.Where(r => r.Pack != null);
}
