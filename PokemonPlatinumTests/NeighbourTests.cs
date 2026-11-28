using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using Xunit;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 43 · LF8: the neighbours (<see cref="Neighbours"/>, <c>neighbours.json</c>, the script command
/// <c>neighbour</c>): a day's neighbours the same all day and others the next, never at a spot taken; a flag once a day;
/// the home's rank and how many pieces it lets stand; their teams and homes made from the table; their battle replayed
/// from its record; and their script on its ways.
/// </summary>
public class NeighbourTests
{
    private static readonly Lazy<World> Hoenn = new(() => World.LoadAll().Single(w => w.Index.Region == RegionDatabase.Hoenn));

    private static List<HomeSpot> Spots() => Enumerable.Range(0, 12)
        .Select(i => new HomeSpot("Sinnoh", 100 + i * 7, 800, i * 20 + 9)).ToList();

    private static Neighbour Of(string person, int id = 169, int day = 3) =>
        new(NeighbourDatabase.Get(person)!, RegionDatabase.Sinnoh, new HomeSpot("Sinnoh", 107, 867, id), day);

    [Fact]
    public void TheTableHoldsItsPeopleKindsLayoutsAndRanks()
    {
        var file = NeighbourDatabase.File;
        Assert.True(file.People.Count >= Neighbours.Most);
        Assert.Equal(file.People.Count, file.People.Select(p => p.Id).Distinct().Count());
        foreach (var person in file.People)
        {
            Assert.True(CharacterStyles.Default.Has(person.Look), $"{person.Id}: no look '{person.Look}'");
            Assert.InRange(person.Layout, 0, file.Layouts.Count - 1);
            foreach (var line in new[] { "greet", "beaten", "again" })
                Assert.NotEqual($"neighbourLines.{line}.{person.Id}", Text.Of($"neighbourLines.{line}.{person.Id}"));
        }
        Assert.All(file.Layouts.SelectMany(l => l), name => Assert.True(DecorationDatabase.IdOf(name) > 0, $"no decoration '{name}'"));
        foreach (var kind in Enum.GetValues<SecretBaseKind>().Where(k => k != SecretBaseKind.None))
        {
            var lines = Assert.Single(file.Kinds, k => k.Kind == kind).Lines;
            Assert.True(lines.Count >= 4, $"{kind} has {lines.Count} lines");
            Assert.All(lines.SelectMany(l => l), stage => Assert.NotNull(PokemonDatabase.Get(stage.Split('@')[0])));
        }
        Assert.Equal(9, file.Levels.Count);
        Assert.Equal(new[] { 16, 20, 24, 30 }, file.Ranks.Select(r => r.Pieces));
        Assert.Equal(SecretBases.MostOut, file.Ranks[0].Pieces);
        Assert.Equal(Neighbours.MostPieces, file.Ranks[^1].Pieces);
    }

    [Fact]
    public void ADaysNeighboursAreTheSameAllDayAndOthersAnotherDay()
    {
        var spots = Spots();
        var today = Neighbours.Today(100, RegionDatabase.Sinnoh, 4242, spots);
        Assert.Equal(Neighbours.Most, today.Count);
        Assert.Equal(today, Neighbours.Today(100, RegionDatabase.Sinnoh, 4242, Enumerable.Reverse(spots)));
        Assert.Equal(Neighbours.Most, today.Select(n => n.Person.Id).Distinct().Count());
        Assert.Equal(Neighbours.Most, today.Select(n => n.Spot).Distinct().Count());
        var week = Enumerable.Range(101, 6).Select(d => string.Join(",", Neighbours.Today(d, RegionDatabase.Sinnoh, 4242, spots)
            .Select(n => n.Person.Id + "@" + n.Spot.X))).ToList();
        Assert.True(week.Distinct().Count() > 3);
    }

    [Fact]
    public void ASpotTakenHasNoNeighbourAndMovesNobodyElse()
    {
        var spots = Spots();
        var today = Neighbours.Today(100, RegionDatabase.Sinnoh, 4242, spots);
        var home = today[0].Spot;
        var without = Neighbours.Today(100, RegionDatabase.Sinnoh, 4242, spots, s => s == home);
        Assert.DoesNotContain(without, n => n.Spot == home);
        Assert.Equal(today.Skip(1).Select(n => n.Spot), without.Take(2).Select(n => n.Spot));
        // A region of one spot, taken, has none; a region of two has two
        Assert.Empty(Neighbours.Today(100, RegionDatabase.Sinnoh, 1, spots.Take(1), _ => true));
        Assert.Equal(2, Neighbours.Today(100, RegionDatabase.Sinnoh, 1, spots.Take(2)).Count);
    }

    [Fact]
    public void AFlagIsTakenOnceADayAndTheRankFollowsTheFlags()
    {
        var flags = new HomeFlagsState();
        var mabry = Of("mabry");
        Assert.Null(flags.ToSave());
        Assert.True(flags.Take(mabry, 10));
        Assert.False(flags.Take(mabry, 10));
        Assert.True(flags.TakenOn(mabry, 10));
        Assert.False(flags.TakenOn(mabry, 11));
        Assert.True(flags.Take(mabry, 11));
        Assert.Equal((2, 1, 16), (flags.Flags, flags.Rank, flags.Pieces));
        Assert.True(flags.Take(Of("isra"), 11));
        Assert.Equal((3, 2, 20), (flags.Flags, flags.Rank, flags.Pieces));
        Assert.Equal(new[] { (1, 16), (2, 20), (2, 20), (3, 24), (3, 24), (4, 30), (4, 30) },
            new[] { 0, 3, 9, 10, 24, 25, 99 }.Select(f => (Neighbours.RankOf(f), Neighbours.PiecesAt(f))));
        Assert.Equal(7, Neighbours.ToNextRank(3));
        Assert.Equal(0, Neighbours.ToNextRank(25));

        // Kept through a save: the flags, and today's still taken
        var again = new HomeFlagsState();
        again.Load(flags.ToSave());
        Assert.Equal(3, again.Flags);
        Assert.False(again.Take(mabry, 11));
        Assert.True(again.Take(mabry, 12));
    }

    [Fact]
    public void TheHomeHoldsAsManyPiecesAsItsRankLets()
    {
        var home = new SecretBaseSave { Id = 169 };
        var store = new List<StoredDecoration>();
        var floor = new BaseFloor { Floor = Enumerable.Range(0, 40).Select(x => (x, 1)).ToHashSet(), Start = (0, 1) };
        Assert.Equal(16, SecretBases.Room(home, store, floor).Limit);
        Assert.Equal(20, SecretBases.Room(home, store, floor, Neighbours.PiecesAt(3)).Limit);
        // Moved into another room, a layout of twenty comes back whole at the rank that holds twenty
        for (int i = 0; i < 20; i++) SecretBases.Add(store, DecorationDatabase.IdOf(i % 2 == 0 ? "Pikachu Doll" : "Pichu Doll"));
        int placed = store.Count;
        home.DoorRoom = 179;
        home.Layouts = new Dictionary<int, List<PlacedDecoration>>
        {
            [179] = Enumerable.Range(0, placed).Select(i => new PlacedDecoration { Slot = i, X = i, Y = 1 }).ToList()
        };
        Assert.True(SecretBases.MoveIn(home, store, Neighbours.PiecesAt(3)));
        Assert.Equal(Math.Min(20, placed), home.Placed.Count);
    }

    [Fact]
    public void ATeamIsOfTheSpotsKindAtTheLevelTheBadgesGive()
    {
        var n = Of("mabry", id: 169);
        var kind = NeighbourDatabase.File.Kinds.Single(k => k.Kind == n.Room.Kind);
        foreach (var (badges, champion, size) in new[] { (0, false, 2), (3, false, 3), (6, false, 4), (8, true, 4) })
        {
            var record = Neighbours.RecordOf(n, badges, champion);
            Assert.Equal(size, record.Party.Count);
            Assert.Equal(Neighbours.LevelFor(badges, champion), record.Party[0].Level);
            Assert.All(record.Party, m => Assert.Contains(kind.Lines, line => line.Any(s => s.Split('@')[0] == m.Species)));
            var trainer = Neighbours.TrainerOf(n, badges, champion);
            Assert.Equal(("neighbour_mabry", "Mabry", Neighbours.TrainerClass), (trainer.Id, trainer.Name, trainer.TrainerClass));
            Assert.Equal(size, trainer.Party.Count);
            Assert.Null(TrainerDatabase.Get(trainer.Id));
        }
        Assert.Equal("Golbat", Neighbours.StageAt(new[] { "Zubat", "Golbat@22", "Crobat@42" }, 30));
        Assert.Equal("Zubat", Neighbours.StageAt(new[] { "Zubat", "Golbat@22" }, 21));
    }

    [Fact]
    public void EveryRoomIsFurnishedWithTheWaysLeftOpen()
    {
        foreach (var layout in SecretBaseLayouts.All)
        {
            var room = WorldMapBuilder.Build(Hoenn.Value, Hoenn.Value.Index.Maps.Single(e => e.Name == layout.Map));
            var floor = BaseFloor.Of(room, layout);
            foreach (var person in NeighbourDatabase.File.People.Take(8))
            {
                var n = new Neighbour(person, RegionDatabase.Sinnoh, new HomeSpot("Sinnoh", 1, 1, layout.Group * 10 + 9), 7);
                var (owner, pieces) = Neighbours.Furnish(n, floor, (x, y) => room.IsSolid(x, y));
                var (againOwner, again) = Neighbours.Furnish(n, floor, (x, y) => room.IsSolid(x, y));
                Assert.Equal(owner, againOwner);
                Assert.Equal(pieces, again);
                Assert.NotNull(owner);
                Assert.True(pieces.Count >= 3, $"{layout.Map}: {person.Id} has only {pieces.Count} pieces");
                var blocked = pieces.SelectMany(p => Bedrooms.Blocked(DecorationDatabase.Get(p.Decoration)!, p.X, p.Y)).ToHashSet();
                Assert.DoesNotContain(owner!.Value, blocked);
                var keep = floor.KeptClear.Append(owner.Value).ToList();
                Assert.All(keep, t => Assert.DoesNotContain(t, blocked));
                // Every tile kept clear that was walked to from the door (one room's PC is not), and where they stand, still is
                HashSet<(int X, int Y)> Walk(ICollection<(int X, int Y)> shut)
                {
                    var seen = new HashSet<(int X, int Y)> { floor.KeptClear[^1] };
                    var queue = new Queue<(int X, int Y)>(seen);
                    while (queue.Count > 0)
                    {
                        var (cx, cy) = queue.Dequeue();
                        foreach (var next in new[] { (cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1) })
                            if (floor.Floor.Contains(next) && !shut.Contains(next) && seen.Add(next)) queue.Enqueue(next);
                    }
                    return seen;
                }
                var walked = Walk(Array.Empty<(int, int)>());
                var seen = Walk(blocked);
                Assert.Contains(owner.Value, walked);
                Assert.All(keep.Where(walked.Contains), t => Assert.Contains(t, seen));
            }
        }
    }

    [Fact]
    public void ANeighboursBattleIsReplayedFromItsRecord()
    {
        var mine = new Party();
        mine.Add(Mon("Monferno", 20, "Ember", "Mach Punch"));
        mine.Add(Mon("Staravia", 18, "Wing Attack", "Quick Attack"));
        var trainer = Neighbours.TrainerOf(Of("greta"), 1, false);
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = mine, Inventory = new Inventory(), Pokedex = new Pokedex(), Trainers = { trainer },
            Random = new BattleRandom(43), Rules = Ruleset.Platinum, PlayerName = "Lucas"
        });
        Settle(battle);
        for (int turn = 0; turn < 80 && !battle.IsBattleOver; turn++)
        {
            if (battle.IsChoosingReplacement)
                battle.SelectSwitch(Enumerable.Range(0, mine.Count).First(i => !mine.Members[i].IsFainted));
            else battle.SelectMove(0);
            Settle(battle);
        }
        Assert.True(battle.IsBattleOver);
        var file = battle.RecordFile(new DateTime(2026, 11, 28))!;
        Assert.Equal("neighbour_greta", file.Trainers.Single().Id);
        var read = BattleRecordFile.Read(file.Serialize());
        Assert.Equal(ReplayRefusal.None, read.Refused);
        var again = read.File!.Replay();
        Assert.Equal(battle.Result, again.Result);
        Assert.Equal(Golden.BattleText.Written(battle.Core), Golden.BattleText.Written(again));
    }

    [Fact]
    public void BeatenTheirFlagIsTakenAndTheyBattleNoMoreThatDay()
    {
        var host = new HeadlessScriptHost { Today = new DateTime(2026, 3, 2) };
        host.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 20, new Random(1)));
        var n = Of("pippa");
        var person = new NPC { Name = n.Person.Name, TrainerData = Neighbours.TrainerOf(n, 0, false) };
        host.NeighbourPeople[person] = n;
        // Two flags had already: this one makes the second rank
        host.HomeFlags!.Load(new HomeFlagsSave { Flags = 2 });
        void Talk()
        {
            host.Answers.Enqueue(0);
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find(FieldScripts.Neighbour)!, person);
            runner.RunToEnd();
        }
        Talk();
        Assert.Contains("battle neighbour_pippa Won", host.Log);
        Assert.Contains("neighbour flag taken", host.Log);
        Assert.Equal((3, 20), (host.HomeFlags.Flags, host.HomeFlags.Pieces));
        Assert.Contains(host.Transcript, l => l.Text.Contains("20 decorations"));
        int battles = host.Log.Count(l => l.StartsWith("battle "));
        Talk();
        Assert.Equal(battles, host.Log.Count(l => l.StartsWith("battle ")));
        Assert.Equal(3, host.HomeFlags.Flags);
    }

    [Fact]
    public void LostNothingIsTaken()
    {
        var host = new HeadlessScriptHost { Today = new DateTime(2026, 3, 2), Fight = _ => BattleOutcome.Lost };
        host.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 20, new Random(1)));
        var n = Of("tobin");
        var person = new NPC { Name = n.Person.Name, TrainerData = Neighbours.TrainerOf(n, 0, false) };
        host.NeighbourPeople[person] = n;
        host.Answers.Enqueue(0);
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(ScriptLibrary.Default.Find(FieldScripts.Neighbour)!, person);
        runner.RunToEnd();
        Assert.Equal(0, host.HomeFlags!.Flags);
        Assert.DoesNotContain("neighbour flag taken", host.Log);
    }
}
