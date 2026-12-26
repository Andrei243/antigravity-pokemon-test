using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using ContentCheck;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumTests.Golden;

namespace PokemonPlatinumTests;

/// <summary>
/// The clock's table of moves (plan 49 · LB2, <c>Data/live-moves.json</c>): a row to every move the era's Pokémon learn, the
/// rule's rows what the rule gives, the hand's saying why, and what a shape holds. The rule's rows are written again with
/// <c>GOLDEN=accept dotnet test PokemonPlatinumTests --filter LiveMovesTests</c>, which leaves the hand's as they are.
/// </summary>
public class LiveMovesTests
{
    private static string InTheRepository => Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", LiveMoves.FileName);

    private static List<LiveMoveRow> Rows => GameDataFiles.ReadStrict<LiveMovesFile>(File.ReadAllText(InTheRepository), LiveMoves.FileName).Moves;

    private static LiveMoveRow Row(string move) => Rows.Single(r => r.Move == move);

    /// <summary>
    /// The file as it should stand: the rows written by hand as they are, the rule's worked out again, one for each move of
    /// the era and none for another, in the names' order, a line to a row.
    /// </summary>
    private static string Written(IEnumerable<LiveMoveRow> rows)
    {
        var byHand = rows.Where(r => r.Why != null).ToDictionary(r => r.Move, StringComparer.OrdinalIgnoreCase);
        var lines = LiveMoves.OfTheEra().Select(m => "    " + Line(byHand.TryGetValue(m.Name, out var row) ? row : LiveMoves.ByTheRule(m)));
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

    [Fact]
    public void TheFileHasARowToEveryMoveOfTheEraAndTheRulesOwnAreTheRules()
    {
        string should = Written(Rows), stands = File.ReadAllText(InTheRepository).Replace("\r\n", "\n");
        if (should == stands) return;
        if (GoldenFile.Accepting)
        {
            File.WriteAllText(InTheRepository, should);
            return;
        }
        var (a, b) = (stands.Split('\n'), should.Split('\n'));
        Assert.Fail($"live-moves.json isn't what the rule and the hand rows come to; first of what differs:\n{string.Join("\n", b.Except(a).Take(10))}\n(instead of)\n{string.Join("\n", a.Except(b).Take(10))}");
    }

    [Fact]
    public void EveryMoveTheErasPokemonLearnMayBeTold()
    {
        var era = LiveMoves.OfTheEra();
        Assert.True(era.Count > 700, $"{era.Count} moves");
        // A plain walk over the two Pokédexes' own level lists, beside the table's own way of finding them
        foreach (var species in PokemonDatabase.GetAll().Where(s => s.DexNumbers != null && (s.DexNumbers.ContainsKey("lumiose-city") || s.DexNumbers.ContainsKey("hyperspace"))))
            foreach (var learnt in species.Under(Ruleset.Modern).Learnset)
                Assert.True(LiveMoves.Has(MoveDatabase.Get(learnt.MoveName)), $"{species.Name} learns {learnt.MoveName}, which has no row");
        Assert.False(LiveMoves.Has(MoveDatabase.Get("Instruct")));
    }

    [Fact]
    public void TheRuleReadsAMovesOwnData()
    {
        LiveMoveRow Of(string move) => LiveMoves.ByTheRule(MoveDatabase.Get(move).Under(Ruleset.Modern));
        Assert.Equal(LiveShape.Strike, Of("Tackle").Shape);
        Assert.Equal(LiveShape.Line, Of("Flamethrower").Shape);
        Assert.Equal(LiveShape.Circle, Of("Will-O-Wisp").Shape);
        Assert.Equal(LiveShape.Round, Of("Earthquake").Shape);
        Assert.Equal(LiveShape.Self, Of("Swords Dance").Shape);
        Assert.Equal(LiveShape.Self, Of("Stealth Rock").Shape);
        // At both foes: wider and shorter than at one
        Assert.True(Of("Razor Leaf").Half > Of("Flamethrower").Half && Of("Razor Leaf").Reach < Of("Flamethrower").Reach);
        // What never misses goes after its target; what misses now and then is longer to wind up; what goes first, half as long
        Assert.True(Of("Magical Leaf").Follows);
        Assert.False(Of("Flamethrower").Follows);
        Assert.True(Of("Fire Blast").WindUp > Of("Flamethrower").WindUp);
        Assert.Equal(Of("Tackle").WindUp / 2, Of("Quick Attack").WindUp, 2);
        Assert.True(Of("Vital Throw").WindUp > Of("Tackle").WindUp);
        // By power, all of its hits together
        Assert.Equal(1.5 + 90 / 30.0, Of("Flamethrower").Cooldown, 2);
        Assert.Equal(1.5 + 75 / 30.0, Of("Bullet Seed").Cooldown, 2);
        Assert.Equal(6, Of("Growl").Cooldown);
        Assert.True(Of("Solar Beam").Gathers > 1);
    }

    [Fact]
    public void EachShapeHoldsWhoStandsInItAndNobodyBesideIt()
    {
        static LiveAct Laid(LiveMove shape) => new()
        {
            Who = LiveBattle.Mine, User = new Pokemon(PokemonDatabase.Get("Bidoof")!, 5), Move = new Move(MoveDatabase.Get("Tackle")), Slot = 0, Shape = shape,
            From = default, Way = new(0, -1000), Spot = shape.Shape == LiveShape.Circle ? new(0, -400) : default, UserRadius = 20, Told = 0, AimsUntil = 0
        };
        // A body of twenty centimetres, just in and just out of each edge
        void Holds(LiveMove shape, params (int X, int Z, bool In)[] stands)
        {
            foreach (var (x, z, inside) in stands) Assert.True(Laid(shape).Holds(new(x, z), 20) == inside, $"{shape.Shape} at {x}, {z}");
        }
        // A strike: past its user's own circle by its reach
        Holds(new(LiveShape.Strike, 120, 55, 1, 0, 1), (0, -159, true), (0, -161, false), (74, -100, true), (76, -100, false), (0, 30, false));
        Holds(new(LiveShape.Line, 850, 45, 1, 0, 1), (0, -889, true), (0, -891, false), (-64, -500, true), (-66, -500, false));
        Holds(new(LiveShape.Circle, 700, 130, 1, 0, 1), (0, -251, true), (0, -249, false), (149, -400, true), (151, -400, false), (0, 0, false));
        Holds(new(LiveShape.Round, 0, 300, 1, 0, 1), (0, 319, true), (0, 321, false), (319, 0, true), (-321, 0, false));
        Holds(new(LiveShape.Self, 0, 0, 1, 0, 1), (0, 0, false));
    }

    [Fact]
    public void WhatTheTableSaysOfAFew()
    {
        Assert.True(Row("Quick Attack").Carries);
        Assert.Equal(LiveShape.Circle, Row("Thunder").Shape);
        Assert.Equal(LiveShape.Self, Row("Metronome").Shape);
        // The knockouts' whole price is time
        foreach (string knockout in new[] { "Fissure", "Guillotine", "Horn Drill", "Sheer Cold" })
        {
            Assert.True(Row(knockout).WindUp >= 3 && Row(knockout).Cooldown >= 20, knockout);
            Assert.DoesNotContain(Rows, r => r.WindUp > Row(knockout).WindUp);
        }
        // Nothing gives half its user's HP back as often as a move hits
        foreach (var row in Rows.Where(r => MoveDatabase.Get(r.Move) is { Category: MoveCategory.Status, HealPercent: >= 50 })) Assert.True(row.Cooldown >= 12 || row.Move == "Heal Pulse", row.Move);
    }

    [Fact]
    public void TheContentCheckHoldsTheTable()
    {
        string root = Path.Combine(Path.GetTempPath(), "live-moves-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(root);
        try
        {
            List<Finding> Found(string text)
            {
                File.WriteAllText(Path.Combine(root, LiveMoves.FileName), text);
                var found = new List<Finding>();
                LiveMoveFiles.Check(GameContent.Load(root), found);
                return found;
            }
            string whole = File.ReadAllText(InTheRepository).Replace("\r\n", "\n");
            Assert.Empty(Found(whole));

            string[] lines = whole.Split('\n');
            string tackle = lines.Single(l => l.Contains("\"move\": \"Tackle\""));
            Assert.Contains(Found(whole.Replace(tackle + "\n", "")), f => f.ToString().Contains("Tackle") && f.ToString().Contains("no row"));
            Assert.Contains(Found(whole.Replace(tackle, tackle.Replace("\"reach\": 120", "\"reach\": 130"))), f => f.ToString().Contains("doesn't say why"));
            Assert.Contains(Found(whole.Replace(tackle, tackle.Replace(" }", ", \"why\": \"so\" }"))), f => f.ToString().Contains("the rule gives anyway"));
            Assert.Contains(Found(whole.Replace("\"move\": \"Tackle\"", "\"move\": \"Tackel\"")), f => f.ToString().Contains("is no move"));
            Assert.Contains(Found(whole.Replace(tackle, tackle.Replace("\"cooldown\"", "\"coldown\""))), f => f.ToString().Contains("coldown"));
        }
        finally
        {
            Directory.Delete(root, recursive: true);
        }
    }
}
