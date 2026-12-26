using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>A move's row of <c>Data/live-moves.json</c>: how it goes in a battle on the clock. Lengths are centimetres, times seconds.</summary>
public sealed class LiveMoveRow
{
    /// <summary>The move, as <c>moves.json</c> names it.</summary>
    [DataRequired] public string Move { get; set; } = "";
    [DataRequired] public LiveShape Shape { get; set; }

    /// <summary>How far it reaches past its user: a band's length, how far off a circle may be laid.</summary>
    public int Reach { get; set; }

    /// <summary>Half a band's width, a circle's or a ring's radius.</summary>
    public int Half { get; set; }

    /// <summary>What it takes to get ready before its shape is laid (Fly's way up, Solar Beam's light).</summary>
    public double Gathers { get; set; }
    [DataRequired] public double WindUp { get; set; }
    public double Travel { get; set; }
    [DataRequired] public double Cooldown { get; set; }

    /// <summary>Its shape goes after its target until it lands, so walking doesn't get out of it and a side-step does.</summary>
    public bool Follows { get; set; }

    /// <summary>Its user goes with it: down the band, or to the circle.</summary>
    public bool Carries { get; set; }

    /// <summary>Why the row was written by hand; a row without it is the rule's (<see cref="LiveMoves.ByTheRule"/>) and is rewritten with it.</summary>
    public string? Why { get; set; }
}

/// <summary>What <c>Data/live-moves.json</c> holds.</summary>
public sealed class LiveMovesFile
{
    [DataRequired] public List<LiveMoveRow> Moves { get; set; } = new();
}

/// <summary>
/// The moves of a battle on the clock (plan 49 · LB2, decision 4): a row for every move the era's Pokémon learn, read
/// from <c>Data/live-moves.json</c>. A move with no row is refused there. The rule writes a first row from the move's own
/// data; the rows it gets wrong are written by hand and say why. The numbers are ours (<see cref="LiveNumbers"/>). GPU-free.
/// </summary>
public static class LiveMoves
{
    public const string FileName = "live-moves.json";

    /// <summary>The Pokédexes of the era that fights on the clock: Lumiose City's and the Hyperspace's.</summary>
    public static readonly string[] Dexes = { "lumiose-city", "hyperspace" };

    private static Dictionary<string, LiveMove>? table;
    private static Dictionary<string, LiveMove> Table => table ??=
        GameDataFiles.Load<LiveMovesFile>(FileName, strict: true).Moves.ToDictionary(r => r.Move, Of, StringComparer.OrdinalIgnoreCase);

    /// <summary>Whether a move may be told on the clock. Struggle may, being nobody's to learn.</summary>
    public static bool Has(MoveData move) => move == BattleCore.StruggleData || Table.ContainsKey(move.Name);

    /// <summary>How a move goes on the clock: its row's, or the rule's for one that is only ever called by another (Metronome) or is Struggle.</summary>
    public static LiveMove For(MoveData move) => Table.TryGetValue(move.Name, out var row) ? row : Of(ByTheRule(move));

    /// <summary>A row in the clock's ticks.</summary>
    public static LiveMove Of(LiveMoveRow row) => new(row.Shape, row.Reach, row.Half, LiveTimes.Ticks(row.WindUp), row.Travel > 0 ? LiveTimes.Ticks(row.Travel) : 0,
        LiveTimes.Ticks(row.Cooldown * LiveNumbers.CooldownShare / 100), row.Gathers > 0 ? LiveTimes.Ticks(row.Gathers) : 0, row.Follows, row.Carries);

    // ---------------------------------------------------------------- which moves

    /// <summary>
    /// Every move the era's Pokémon can know: of each species of its two Pokédexes and of its forms, by level under the
    /// modern rules, by machine, tutor and Egg, and what it kept from whom it evolved from. In the names' order.
    /// </summary>
    public static IReadOnlyList<MoveData> OfTheEra()
    {
        var everyone = PokemonDatabase.Everyone().Select(s => s.Under(Ruleset.Modern)).ToList();
        var names = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var species in everyone.Where(s => s.DexNumbers != null && Dexes.Any(s.DexNumbers.ContainsKey)))
        {
            names.UnionWith(Legality.Learnable(species, everyone, machine => ItemDatabase.Get(machine)?.TeachesMove));
            foreach (var form in species.Forms ?? new())
                foreach (var learnt in form.Learnset ?? new()) names.Add(learnt.MoveName);
        }
        return names.Where(MoveDatabase.Has).Select(n => MoveDatabase.Get(n).Under(Ruleset.Modern)).OrderBy(m => m.Name, StringComparer.Ordinal).ToList();
    }

    // ---------------------------------------------------------------- the rule

    /// <summary>
    /// The row a move's own data gives it. A touch is a strike; a move at both foes that does damage a wide band, one that
    /// doesn't a ring round its user; everybody else a ring; one that only gives something, or never misses, a circle where the
    /// foe stands; the rest a band. What never misses goes after its target. What would miss now and then winds up longer
    /// (decision 5), a quick move half as long, a slow one half as long again, and what hits harder is longer away.
    /// </summary>
    public static LiveMoveRow ByTheRule(MoveData move)
    {
        bool status = move.Category == MoveCategory.Status, sure = move.Accuracy == 0 && !status;
        var (shape, size) = !LiveShapes.IsAimed(move.Target) ? (LiveShape.Self, LiveNumbers.Self)
            : move.Target == MoveTarget.AllOthers ? (LiveShape.Round, LiveNumbers.Round)
            : move.Flags.HasFlag(MoveFlags.Contact) ? (LiveShape.Strike, LiveNumbers.Strike)
            : move.Target == MoveTarget.AllFoes ? status ? (LiveShape.Round, LiveNumbers.Round) : (LiveShape.Line, LiveNumbers.Fan)
            : status ? (LiveShape.Circle, LiveNumbers.Circle)
            : (LiveShape.Line, LiveNumbers.Line);

        double windUp = size.WindUp;
        if (move.Accuracy is > 0 and < 100) windUp += (100 - move.Accuracy) * LiveNumbers.WindUpPerMiss;
        if (move.Priority > 0) windUp *= LiveNumbers.QuickShare / 100.0;
        if (move.Priority < 0) windUp *= LiveNumbers.SlowShare / 100.0;
        return new()
        {
            Move = move.Name, Shape = shape, Reach = size.Reach, Half = size.Half, WindUp = Hundredths(windUp), Travel = size.Travel,
            Gathers = BattleCore.TakesATurnToGetReady(move) ? LiveNumbers.Gathers : 0,
            Cooldown = status ? LiveNumbers.StatusCooldown : Hundredths(LiveNumbers.CooldownBase + PowerOf(move) * LiveNumbers.CooldownPerPower),
            Follows = sure && shape != LiveShape.Self
        };
    }

    /// <summary>What a move's cooldown goes by: its power, of all its hits together, and a middling one where its power is worked out as it lands.</summary>
    private static int PowerOf(MoveData move) => move.Power == 0 ? LiveNumbers.PowerUnknown : move.Power * move.Effect switch
    {
        "HitTwice" or "PoisonMultiHit" => 2,
        "MultiHit" or "ScaleShot" or "WaterShuriken" => 3,
        "HitThreeTimes" => 6,
        _ => 1
    };

    private static double Hundredths(double seconds) => Math.Round(seconds, 2, MidpointRounding.AwayFromZero);

    /// <summary>Whether two rows come to the same, whatever either says of why.</summary>
    public static bool Same(LiveMoveRow a, LiveMoveRow b) => (a.Move, a.Shape, a.Reach, a.Half, a.Gathers, a.WindUp, a.Travel, a.Cooldown, a.Follows, a.Carries)
        == (b.Move, b.Shape, b.Reach, b.Half, b.Gathers, b.WindUp, b.Travel, b.Cooldown, b.Follows, b.Carries);

    // ---------------------------------------------------------------- the file

    /// <summary>
    /// The file as it should stand: the rows written by hand as they are, the rule's worked out again, one for each move of
    /// the era and none for another, in the names' order, a line to a row.
    /// </summary>
    public static string Written(IEnumerable<LiveMoveRow> rows)
    {
        var byHand = rows.Where(r => r.Why != null).ToDictionary(r => r.Move, StringComparer.OrdinalIgnoreCase);
        var lines = OfTheEra().Select(m => "    " + Line(byHand.TryGetValue(m.Name, out var row) ? row : ByTheRule(m)));
        return "{\n  \"moves\": [\n" + string.Join(",\n", lines) + "\n  ]\n}\n";
    }

    private static string Line(LiveMoveRow row)
    {
        var text = new StringBuilder($"{{ \"move\": \"{row.Move}\", \"shape\": \"{row.Shape}\"");
        void Number(string key, double value)
        {
            if (value != 0) text.Append($", \"{key}\": {value.ToString("0.##", CultureInfo.InvariantCulture)}");
        }
        Number("reach", row.Reach);
        Number("half", row.Half);
        Number("gathers", row.Gathers);
        Number("windUp", row.WindUp);
        Number("travel", row.Travel);
        Number("cooldown", row.Cooldown);
        if (row.Follows) text.Append(", \"follows\": true");
        if (row.Carries) text.Append(", \"carries\": true");
        if (row.Why != null) text.Append($", \"why\": \"{row.Why}\"");
        return text.Append(" }").ToString();
    }
}
