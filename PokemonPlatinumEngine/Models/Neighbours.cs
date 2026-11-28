using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary>Someone a neighbour may be: who they are, how they look and which layout furnishes their home.</summary>
public sealed class NeighbourPerson
{
    [DataRequired] public string Id { get; set; } = "";
    [DataRequired] public string Name { get; set; } = "";
    /// <summary>A look of <c>characters.json</c>.</summary>
    [DataRequired] public string Look { get; set; } = "";
    [DataRequired] public int Layout { get; set; }
}

/// <summary>A kind of spot's lines of species: each a line's stages, <c>"Golbat@22"</c> from level 22.</summary>
public sealed class NeighbourKind
{
    [DataRequired] public SecretBaseKind Kind { get; set; }
    [DataRequired] public List<List<string>> Lines { get; set; } = new();
}

/// <summary>A rank of the player's home: the flags that reach it and the pieces it lets stand.</summary>
public sealed class HomeRank
{
    [DataRequired] public int Flags { get; set; }
    [DataRequired] public int Pieces { get; set; }
}

/// <summary>What <c>neighbours.json</c> holds.</summary>
public sealed class NeighboursFile
{
    [DataRequired] public List<NeighbourPerson> People { get; set; } = new();
    [DataRequired] public List<List<string>> Layouts { get; set; } = new();
    [DataRequired] public List<NeighbourKind> Kinds { get; set; } = new();
    /// <summary>A team's level by the region's Badges, nought to eight, in the region's own game's levels.</summary>
    [DataRequired] public List<int> Levels { get; set; } = new();
    /// <summary>A team's level once the region's Hall of Fame is entered.</summary>
    [DataRequired] public int Champion { get; set; }
    [DataRequired] public List<HomeRank> Ranks { get; set; } = new();
}

/// <summary>The neighbours' table, read strictly from <c>Data/neighbours.json</c> once. GPU-free.</summary>
public static class NeighbourDatabase
{
    public const string FileName = "neighbours.json";

    private static readonly Lazy<NeighboursFile> file = new(() => GameDataFiles.Load<NeighboursFile>(FileName, strict: true));

    public static NeighboursFile File => file.Value;

    public static NeighbourPerson? Get(string? id) => File.People.FirstOrDefault(p => string.Equals(p.Id, id, StringComparison.OrdinalIgnoreCase));
}

/// <summary>A spot of a region's maps where a home may be opened: its map, tile and the base's id there.</summary>
public readonly record struct HomeSpot(string Map, int X, int Y, int Id);

/// <summary>A neighbour of a day: who, whose region, at which spot.</summary>
public sealed record Neighbour(NeighbourPerson Person, string Region, HomeSpot Spot, int Day)
{
    /// <summary>The id their battle goes by, which no trainer of the data has.</summary>
    public string TrainerId => Neighbours.TrainerIdOf(Person.Id);

    /// <summary>Their room: the spot's own (<see cref="SecretBaseLayouts.Of"/>).</summary>
    public SecretBaseLayout Room => SecretBaseLayouts.Of(Spot.Id)!;
}

/// <summary>A decoration standing in a neighbour's home, by its kind and corner.</summary>
public readonly record struct NeighbourPiece(int Decoration, int X, int Y);

/// <summary>
/// The neighbours (plan 43 · LF8; <c>docs/mechanics/rulings.md</c>, "Neighbours"), on the pattern of the Underground's
/// <see cref="Underground.Diggers"/>: by the day's number up to three neighbours' homes stand in a region at spots the
/// player's home isn't at, each a person of ours in the spot's room with a team of ours at the region's levels. Everything
/// is a stable hash of the day, the region and the player's number (<see cref="SplitMix"/>), never a draw of
/// <see cref="Dice"/>, so a day is the same however often it is asked. No drawing, no input.
/// </summary>
public static class Neighbours
{
    /// <summary>The most neighbours a region has on a day.</summary>
    public const int Most = 3;

    /// <summary>What a neighbour's trainer id begins with.</summary>
    public const string TrainerPrefix = "neighbour_";

    /// <summary>The trainer class a neighbour battles as (<c>classes.Neighbour</c> in <c>ui.json</c>).</summary>
    public const string TrainerClass = "Neighbour";

    public static string TrainerIdOf(string person) => TrainerPrefix + person;

    /// <summary>
    /// The day's neighbours of a region: its spots shuffled by the day, and the first <see cref="Most"/> of them that
    /// aren't <paramref name="taken"/> (the player's home, a friend's base), each given another person of the table.
    /// A spot being taken moves nobody else: the next spot of the day's order stands in.
    /// </summary>
    public static IReadOnlyList<Neighbour> Today(int day, string region, int salt, IEnumerable<HomeSpot> spots, Func<HomeSpot, bool>? taken = null)
    {
        var order = new SplitMix(SplitMix.Mix(SplitMix.Fnv(region.ToLowerInvariant()) ^ (uint)salt, (uint)day, 0x4E31u));
        var places = Shuffled(spots.Where(s => SecretBaseLayouts.Of(s.Id) != null)
            .OrderBy(s => s.Map, StringComparer.Ordinal).ThenBy(s => s.Y).ThenBy(s => s.X), order);
        var people = Shuffled(NeighbourDatabase.File.People, order);
        return places.Where(s => taken?.Invoke(s) != true).Take(Math.Min(Most, people.Count))
            .Select((s, i) => new Neighbour(people[i], region, s, day)).ToList();
    }

    private static List<T> Shuffled<T>(IEnumerable<T> items, SplitMix mix)
    {
        var list = items.ToList();
        for (int i = list.Count - 1; i > 0; i--)
        {
            int j = mix.Int(i + 1);
            (list[i], list[j]) = (list[j], list[i]);
        }
        return list;
    }

    private static uint SeedOf(Neighbour n, uint salt) => SplitMix.Mix(SplitMix.Fnv(n.Person.Id + "@" + n.Region), (uint)n.Day, salt);

    /// <summary>The level of a neighbour's team in the region's own game's levels, by its Badges and Hall of Fame.</summary>
    public static int LevelFor(int badges, bool champion) =>
        champion ? NeighbourDatabase.File.Champion : NeighbourDatabase.File.Levels[Math.Clamp(badges, 0, NeighbourDatabase.File.Levels.Count - 1)];

    /// <summary>How many a neighbour brings: two to begin with, three from three Badges, four from six and for a Champion.</summary>
    public static int TeamSize(int badges, bool champion) => champion || badges >= 6 ? 4 : badges >= 3 ? 3 : 2;

    /// <summary>The stage of a line a level has come to.</summary>
    public static string StageAt(IReadOnlyList<string> line, int level)
    {
        string stage = line[0].Split('@')[0];
        foreach (var entry in line.Skip(1))
        {
            var parts = entry.Split('@');
            if (parts.Length == 2 && int.TryParse(parts[1], out int from) && level >= from) stage = parts[0];
        }
        return stage;
    }

    /// <summary>
    /// A neighbour's team as a record of the data would keep it, in the region's own game's levels: lines of the spot's
    /// kind, no line twice, each at the stage its level has come to, the last one a level higher.
    /// </summary>
    public static TrainerRecord RecordOf(Neighbour n, int badges, bool champion)
    {
        var mix = new SplitMix(SeedOf(n, 0x7EA3u));
        var kind = NeighbourDatabase.File.Kinds.First(k => k.Kind == n.Room.Kind);
        var lines = Shuffled(kind.Lines, mix);
        int size = Math.Min(TeamSize(badges, champion), lines.Count), level = LevelFor(badges, champion);
        var party = new List<TrainerPokemonRecord>();
        for (int i = 0; i < size; i++)
        {
            int at = i == size - 1 ? level + 1 : level;
            party.Add(new TrainerPokemonRecord { Species = StageAt(lines[i], at), Level = at, IvScale = 100, Personality = mix.Next() });
        }
        return new TrainerRecord
        {
            Id = n.TrainerId,
            Name = n.Person.Name,
            Class = TrainerClass,
            Ai = new List<string> { "Basic", "EvalAttack", "Expert" },
            PrizeMoney = level * 40,
            Party = party
        };
    }

    /// <summary>The trainer a neighbour battles as, their team made afresh (the battle's levels are the region's: <c>GameEngine.LevelHere</c>).</summary>
    public static Trainer TrainerOf(Neighbour n, int badges, bool champion)
    {
        var trainer = new Trainer { Id = n.TrainerId, Name = n.Person.Name, Look = n.Person.Look };
        TrainerDatabase.Fill(trainer, RecordOf(n, badges, champion));
        return trainer;
    }

    /// <summary>
    /// A neighbour's home furnished: first where they stand (the open floor nearest their PC), then the layout of theirs,
    /// each decoration set down by rule where it fits, in an order of the day's, never on a tile kept clear nor on one
    /// another, and never parting one tile kept clear from another. One that fits nowhere is left out.
    /// </summary>
    public static ((int X, int Y)? Owner, IReadOnlyList<NeighbourPiece> Pieces) Furnish(
        Neighbour n, BaseFloor floor, Func<int, int, bool> solid)
    {
        // (some rooms have floor nothing walks to: they stand only where the door's way leads)
        var walked = new HashSet<(int X, int Y)>();
        var queue = new Queue<(int X, int Y)>();
        if (floor.KeptClear.Count > 0 && walked.Add(floor.KeptClear[^1])) queue.Enqueue(floor.KeptClear[^1]);
        while (queue.Count > 0)
        {
            var (cx, cy) = queue.Dequeue();
            foreach (var next in new[] { (cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1) })
                if (floor.Floor.Contains(next) && walked.Add(next)) queue.Enqueue(next);
        }
        var owner = RecordMix.OwnerTile(floor, n.Room, (x, y) => !walked.Contains((x, y)) || solid(x, y));
        var kept = new HashSet<(int X, int Y)>(floor.KeptClear);
        if (owner is { } at) kept.Add(at);
        var clear = new BaseFloor { Floor = floor.Floor, Wall = floor.Wall, KeptClear = kept.Where(walked.Contains).OrderBy(t => t.Y).ThenBy(t => t.X).ToList(), Start = floor.Start };
        var mix = new SplitMix(SeedOf(n, 0xF0F0u));
        var tiles = floor.Floor.Concat(floor.Wall).OrderBy(t => t.Item2).ThenBy(t => t.Item1).ToList();
        var pieces = new List<NeighbourPiece>();
        var placed = new List<RoomPiece>();
        var covered = new HashSet<(int, int)>();
        var layout = NeighbourDatabase.File.Layouts[n.Person.Layout % NeighbourDatabase.File.Layouts.Count];
        foreach (var name in layout)
        {
            if (DecorationDatabase.Get(DecorationDatabase.IdOf(name)) is not { } d) continue;
            var (w, depth) = d.Footprint;
            foreach (var (x, y) in Shuffled(tiles, mix))
            {
                var cells = new List<(int X, int Y)>();
                for (int dy = 0; dy < depth; dy++)
                    for (int dx = 0; dx < w; dx++) cells.Add((x + dx, y + dy));
                if (!clear.Fits(d, x, y) || cells.Any(c => covered.Contains(c) || kept.Contains(c))) continue;
                if (!Bedrooms.StillJoined(clear, placed, d, x, y)) continue;
                pieces.Add(new NeighbourPiece(d.Id, x, y));
                placed.Add(new RoomPiece { Kind = d.Id, Name = d.Name, X = x, Y = y, Width = w, Depth = depth });
                covered.UnionWith(cells.Select(c => (c.X, c.Y)));
                break;
            }
        }
        return (owner, pieces);
    }

    // ------------------------------------------------------------------ the home's rank

    /// <summary>The home's rank for the flags taken, 1 to 4.</summary>
    public static int RankOf(int flags) => Math.Max(1, NeighbourDatabase.File.Ranks.Count(r => flags >= r.Flags));

    /// <summary>How many decorations may stand in the home with the flags taken: its rank's.</summary>
    public static int PiecesAt(int flags) => NeighbourDatabase.File.Ranks[RankOf(flags) - 1].Pieces;

    /// <summary>The most pieces any rank lets stand.</summary>
    public const int MostPieces = 30;

    /// <summary>The flags still wanted for the next rank; nought at the last.</summary>
    public static int ToNextRank(int flags)
    {
        int rank = RankOf(flags);
        return rank >= NeighbourDatabase.File.Ranks.Count ? 0 : NeighbourDatabase.File.Ranks[rank].Flags - flags;
    }
}

/// <summary>A visit to a neighbour's home under way, as a save inside it keeps it: whose, at which spot, and the tile the door leads back to.</summary>
public sealed class NeighbourVisit
{
    public string Person { get; set; } = "";
    public string Region { get; set; } = "";
    public string Map { get; set; } = "";
    public int X { get; set; }
    public int Y { get; set; }
    public int Id { get; set; }
    public int OutX { get; set; }
    public int OutY { get; set; }
    public int Day { get; set; }

    /// <summary>The neighbour visited; null where the table or the spot's id no longer knows them.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public Neighbour? Neighbour => NeighbourDatabase.Get(Person) is { } p && SecretBaseLayouts.Of(Id) != null
        ? new Neighbour(p, Region, new HomeSpot(Map, X, Y, Id), Day) : null;
}

/// <summary>What the save keeps of the neighbours (<c>SaveData.HomeFlags</c>, null while empty, so no save version was raised).</summary>
public sealed class HomeFlagsSave
{
    public int Flags { get; set; }
    public int Day { get; set; }
    public List<string>? Taken { get; set; }
    public NeighbourVisit? Visiting { get; set; }
}

/// <summary>
/// The flags taken from the neighbours and what they make of the home (plan 43 · LF8): a win takes a neighbour's flag,
/// once a day for each, and the flags taken raise the home's rank, which lets more pieces stand. Plain data, GPU-free.
/// </summary>
public sealed class HomeFlagsState
{
    private readonly HashSet<string> taken = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>The flags ever taken.</summary>
    public int Flags { get; private set; }

    private int day = -1;

    /// <summary>The visit under way, in a neighbour's room.</summary>
    public NeighbourVisit? Visiting { get; set; }

    private static string KeyOf(Neighbour n) => n.Region + ":" + n.Person.Id;

    /// <summary>Whether a neighbour's flag has been taken on a day.</summary>
    public bool TakenOn(Neighbour n, int onDay) => day == onDay && taken.Contains(KeyOf(n));

    /// <summary>A neighbour's flag taken on a day: false where it was taken that day already.</summary>
    public bool Take(Neighbour n, int onDay)
    {
        if (day != onDay)
        {
            taken.Clear();
            day = onDay;
        }
        if (!taken.Add(KeyOf(n))) return false;
        Flags++;
        return true;
    }

    public int Rank => Neighbours.RankOf(Flags);

    public int Pieces => Neighbours.PiecesAt(Flags);

    public void Clear()
    {
        Flags = 0;
        day = -1;
        taken.Clear();
        Visiting = null;
    }

    public HomeFlagsSave? ToSave() => Flags == 0 && Visiting == null ? null : new HomeFlagsSave
    {
        Flags = Flags,
        Day = Math.Max(0, day),
        Taken = taken.Count > 0 ? taken.OrderBy(t => t, StringComparer.Ordinal).ToList() : null,
        Visiting = Visiting
    };

    public void Load(HomeFlagsSave? save)
    {
        Clear();
        if (save == null) return;
        Flags = Math.Max(0, save.Flags);
        day = save.Day;
        foreach (var t in save.Taken ?? new List<string>()) taken.Add(t);
        Visiting = save.Visiting?.Neighbour != null ? save.Visiting : null;
    }
}
