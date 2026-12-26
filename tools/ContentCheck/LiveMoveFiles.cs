using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;

namespace ContentCheck;

/// <summary>
/// The clock's table of moves (plan 49 · LB2): <c>Data/live-moves.json</c> held to its rules (read strictly; a row to every
/// move the era's Pokémon learn and none for another, once each and in the names' order; a shape that is somewhere and
/// times a battle can be fought by; a row written by hand says why and isn't the rule's, and one that says nothing is).
/// </summary>
public static class LiveMoveFiles
{
    public static void Check(GameContent content, List<Finding> found)
    {
        string path = Path.Combine(content.Root, LiveMoves.FileName);
        if (!File.Exists(path)) return;
        string file = content.Relative(path);
        LiveMovesFile data;
        try
        {
            data = GameDataFiles.ReadStrict<LiveMovesFile>(File.ReadAllText(path), file);
        }
        catch (InvalidDataException e)
        {
            found.Add(new Finding(Kind.Unreadable, file, "moves", e.Message));
            return;
        }

        void Add(string name, string what) => found.Add(new Finding(Kind.Data, file, name, what));
        var era = LiveMoves.OfTheEra().ToDictionary(m => m.Name, StringComparer.Ordinal);
        foreach (var group in data.Moves.GroupBy(r => r.Move).Where(g => g.Count() > 1)) Add(group.Key, "has two rows");
        foreach (string name in era.Keys.Except(data.Moves.Select(r => r.Move))) Add(name, "is learnt by a Pokémon of the era and has no row, so a battle on the clock refuses it");
        for (int i = 1; i < data.Moves.Count; i++)
            if (string.CompareOrdinal(data.Moves[i - 1].Move, data.Moves[i].Move) > 0) Add(data.Moves[i].Move, $"stands after {data.Moves[i - 1].Move}: the rows go by the moves' names");

        foreach (var row in data.Moves)
        {
            if (!era.TryGetValue(row.Move, out var move))
            {
                Add(row.Move, MoveDatabase.Has(row.Move) ? "is learnt by no Pokémon of the era" : "is no move");
                continue;
            }
            bool self = row.Shape == LiveShape.Self;
            if (self && (row.Reach != 0 || row.Half != 0 || row.Follows || row.Carries)) Add(row.Move, "is its user's own and has a reach, a width or somebody to go after");
            if (!self && row.Half is < 30 or > 600) Add(row.Move, $"is {row.Half} centimetres to each side (30 to 600)");
            if (row.Shape is LiveShape.Strike or LiveShape.Line or LiveShape.Circle && row.Reach is < 80 or > 1400) Add(row.Move, $"reaches {row.Reach} centimetres (80 to 1400: the arena is fourteen metres)");
            if (row.Shape == LiveShape.Round && (row.Reach != 0 || row.Carries)) Add(row.Move, "goes round its user and has a reach or takes it along");
            if (row.WindUp is < 0.1 or > 5) Add(row.Move, $"winds up for {row.WindUp} seconds (0.1 to 5)");
            if (row.Travel is < 0 or > 2) Add(row.Move, $"is {row.Travel} seconds on its way (0 to 2)");
            if (row.Gathers is < 0 or > 5) Add(row.Move, $"gets ready for {row.Gathers} seconds (0 to 5)");
            if (row.Cooldown is < 1 or > 60) Add(row.Move, $"is away for {row.Cooldown} seconds (1 to 60)");
            bool readies = LiveMoves.ByTheRule(move).Gathers > 0;
            if (readies != row.Gathers > 0) Add(row.Move, readies ? "takes a turn to get ready in turns and no time here (gathers)" : "gets ready first, which its effect knows nothing of (gathers)");

            var rule = LiveMoves.Same(row, LiveMoves.ByTheRule(move));
            if (row.Why == null && !rule) Add(row.Move, "is not what the rule gives and doesn't say why (GOLDEN=accept with LiveMovesTests writes the rule's rows again)");
            if (row.Why is { } why && why.Trim().Length == 0) Add(row.Move, "has an empty why");
            if (row.Why != null && rule) Add(row.Move, "says why and is what the rule gives anyway");
        }
    }
}
