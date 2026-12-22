using System;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's roamers on its open map (plan 46 · CP25b, its second sitting; <see cref="OpenRoamers"/>): two slots
/// apart from every grid's, which the grid's rules pass by and draw nothing for; one by day and one by night at a place
/// of the day's number; and in the whole game with no window, a roamer that runs from the player, then
/// stands at bay, is met as the save's own Pokémon in a wary battle and, having run from it, keeps its HP and is gone
/// for the day. The game test seeds the dice, so it runs with the recordings, alone.
/// </summary>
[Collection("Recordings")]
public class CarpathiaRoamerTests
{
    private static int Slot(string species) => Roamers.SlotOf(species, "carpathia")!.Value;

    /// <summary>A Random that counts every draw made of it.</summary>
    private sealed class Counting : Random
    {
        public int Draws;
        public Counting() : base(7) { }
        public override int Next() { Draws++; return base.Next(); }
        public override int Next(int maxValue) { Draws++; return base.Next(maxValue); }
        public override int Next(int minValue, int maxValue) { Draws++; return base.Next(minValue, maxValue); }
        public override double NextDouble() { Draws++; return base.NextDouble(); }
        protected override double Sample() { Draws++; return base.Sample(); }
    }

    [Fact]
    public void TheTwoAreSlotsOfTheirOwnAtSeventyThatTheGridsRulesDrawNothingFor()
    {
        foreach (string species in new[] { "Solzmeu", "Lunacolac" })
        {
            int slot = Slot(species);
            Assert.True(Roamers.OnAnOpenMap(slot));
            Assert.Equal(70, Roamers.Slots[slot].Level);
            Assert.Equal(4, OpenRoamers.PlacesOf(slot).Length);
        }
        Assert.All(Enumerable.Range(0, Roamers.Slots.Length).Where(s => !Roamers.OnAnOpenMap(s)), s => Assert.Empty(OpenRoamers.PlacesOf(s)));

        // With only the two loose, walking about, flying and an ordinary roamer's after-battle draw nothing for them
        var state = SpecialEncounters.NewGame(new Random(0));
        var story = new StoryState();
        foreach (string species in new[] { "Solzmeu", "Lunacolac" }) Roamers.SetLoose(state, Slot(species), new Random(3), 70);
        Assert.All(new[] { "Solzmeu", "Lunacolac" }, s => Assert.Null(Roamers.PlaceOf(state.Roamers[Slot(s)])));
        var rng = new Counting();
        Roamers.PlayerWalkedInto(state, "route_201", rng);
        Roamers.NotePlace(state, "route_201");
        Roamers.Scatter(state, rng);
        Assert.Null(Roamers.MeetHere(state, "route_201", rng));
        Assert.Equal(0, rng.Draws);

        // ...and a battle with one keeps its HP, with nothing drawn either
        var foe = Roamers.ToBattle(state.Roamers[Slot("Solzmeu")]);
        foe.CurrentHP = foe.MaxHP / 3;
        Roamers.AfterBattle(state, foe, won: false, caught: false, "plaiul_soarelui", story, rng);
        Assert.Equal(0, rng.Draws);
        Assert.Equal(foe.MaxHP / 3, state.Roamers[Slot("Solzmeu")].Pokemon!.CurrentHP);
        Assert.True(state.Roamers[Slot("Solzmeu")].Active);
    }

    [Fact]
    public void OneIsOutByDayAndTheOtherByNightAtAPlaceOfTheDaysNumber()
    {
        int sun = Slot("Solzmeu"), moon = Slot("Lunacolac");
        for (int hour = 0; hour < 24; hour++)
            Assert.NotEqual(OpenRoamers.OutAt(sun, hour), OpenRoamers.OutAt(moon, hour));
        Assert.True(OpenRoamers.OutAt(sun, 12));
        Assert.True(OpenRoamers.OutAt(moon, 0));

        // Every place is a marker of Carpathia's open map, and none of one's is in an area of the other's
        var map = OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Carpathia)!).Single();
        string AreaOf(string marker) => map.AreaAt(map.Marker(marker)!.Pos)?.Key ?? "";
        var sunAreas = OpenRoamers.SolzmeuPlaces.Select(AreaOf).ToHashSet();
        var moonAreas = OpenRoamers.LunacolacPlaces.Select(AreaOf).ToHashSet();
        Assert.DoesNotContain("", sunAreas);
        Assert.DoesNotContain("", moonAreas);
        Assert.Empty(sunAreas.Intersect(moonAreas));

        // Over a year every place comes up, and the same day always gives the same place
        var seen = Enumerable.Range(0, 365).Select(d => OpenRoamers.PlaceToday(sun, (uint)(d * 7919 + 13))).ToHashSet();
        Assert.Equal(OpenRoamers.SolzmeuPlaces.ToHashSet(), seen);
        Assert.Equal(OpenRoamers.PlaceToday(moon, 4242u), OpenRoamers.PlaceToday(moon, 4242u));

        // Out only once the ridge has let them go, while roaming, and not on a day it has fled
        var state = SpecialEncounters.NewGame(new Random(0));
        var story = new StoryState();
        Roamers.SetLoose(state, sun, new Random(3), 70);
        Assert.Null(OpenRoamers.WhereNow(sun, state, story, 12));
        story.Set(OpenRoamers.OutFlag);
        Assert.Equal(OpenRoamers.PlaceToday(sun, state.DailyNumber), OpenRoamers.WhereNow(sun, state, story, 12));
        Assert.Null(OpenRoamers.WhereNow(sun, state, story, 20));
        story.Set(OpenRoamers.GoneFlag(sun));
        Assert.StartsWith(StoryState.DailyFlagPrefix, OpenRoamers.GoneFlag(sun));
        Assert.Null(OpenRoamers.WhereNow(sun, state, story, 12));
        story.Unset(OpenRoamers.GoneFlag(sun));
        story.SetVar(Roamers.StateVariable(sun), Roamers.Captured);
        Assert.Null(OpenRoamers.WhereNow(sun, state, story, 12));
    }

    [Fact]
    public void TheRidgeSetsThemLoose()
    {
        // (the two lines alone: the scene round them is CarpathiaTests.TheRidgesActPlayedAndSkippedLeavesTheSame's)
        var script = ScriptLibrary.Default.Find("TheRoamersLeave", "CreastaFurtunii")!;
        Assert.Contains(script.Everything(), i => i.Op == Op.Roamer && i.Name == "Solzmeu");
        Assert.Contains(script.Everything(), i => i.Op == Op.Roamer && i.Name == "Lunacolac");
    }

    [Fact]
    public void OneOfTheProfessorsSaysItsWordOnceAsItFallsIntoTheRedAndOnceAsItIsSentOut()
    {
        // A weak Pokémon of the player's against a Solzmeu a point over the red: one hit and its word comes after the hit's line
        var mine = Scenario.Mon("Bidoof", 10, "Tackle");
        var foe = Scenario.Mon("Solzmeu", 30, "Growl");
        foe.CurrentHP = (int)(foe.MaxHP * 0.2f) + 1;
        string red = GameEngine.BeastLine("Solzmeu", inTheRed: true)!;
        var party = new Party();
        party.Add(mine);
        var setup = new BattleSetup
        {
            PlayerParty = party, Inventory = new Inventory(), Pokedex = new Pokedex(),
            WildPokemon = new() { foe }, Random = Scenario.Steady(), Rules = Ruleset.Platinum,
            BeastWords = new[] { new BeastWord("Solzmeu", true, red) }
        };
        var battle = new BattleEngine(setup);
        Scenario.Settle(battle);
        var said = Scenario.Turn(battle);
        Assert.InRange(battle.EnemyPokemon!.CurrentHP, 1, (int)(foe.MaxHP * 0.2f));
        Assert.Contains(red, said);
        Assert.Single(battle.BeastWordsSaid);
        Assert.DoesNotContain(red, Scenario.Turn(battle));

        // Sent out: its word after the send-out's line, once, and none for a word of another species
        string sent = GameEngine.BeastLine("Lunacolac", inTheRed: false)!;
        var luna = Scenario.Mon("Lunacolac", 70, "Growl");
        var team = new Party();
        team.Add(luna);
        var second = new BattleEngine(new BattleSetup
        {
            PlayerParty = team, Inventory = new Inventory(), Pokedex = new Pokedex(),
            WildPokemon = new() { Scenario.Mon("Bidoof", 5, "Growl") }, Random = Scenario.Steady(), Rules = Ruleset.Platinum,
            BeastWords = new[] { new BeastWord("Lunacolac", false, sent), new BeastWord("Solzmeu", false, "never") }
        });
        var opening = Scenario.Settle(second);
        Assert.Contains(sent, opening);
        Assert.DoesNotContain("never", opening);
        Assert.Single(second.BeastWordsSaid);
        Assert.Null(GameEngine.BeastLine("Bidoof", inTheRed: true));
    }

    private const float Frame = 1f / 60f;

    private static void Run(GameEngine engine, int frames, ActionFrame? frame = null)
    {
        for (int f = 0; f < frames; f++)
        {
            InputManager.Feed(frame ?? ActionFrame.None);
            engine.Update(Frame);
        }
        InputManager.Feed(null);
    }

    private static OpenPos On(OpenMap map, double x, double z) =>
        OpenPos.FromMetres(x, map.Ground.Footing(x, z, 20, -20, walkableOnly: true)!.Value.Y, z);

    [Fact]
    public void LetsGoAtARoamerIsAMeetingWithItAndNoFightOfItsOwn()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine, level: 50);
            var game = engine.Drive;
            var map = OpenWorldPeopleTests.LabWithPeople();
            game.AddOpenMap(map);
            game.PlaceOpen(map, On(map, 14, 22), OpenYaw.East);
            Run(engine, 2);
            game.OpenWild!.Clear();
            int slot = Slot("Solzmeu");
            Roamers.SetLoose(game.Encounters, slot, new Random(5), 20);
            var roamer = game.Encounters.Roamers[slot];
            roamer.Pokemon!.CurrentHP = roamer.Pokemon.CurrentHP * 2 / 3;
            int hpBefore = roamer.Pokemon.CurrentHP;
            game.Story.Set(OpenRoamers.SeenFlag(slot));
            var zone = new OpenZone("roamer_solzmeu", "lab_meadow", new (int X, int Z)[] { (0, 0), (60_000, 0), (60_000, 60_000), (0, 60_000) },
                -100_000, 100_000, new[] { new OpenSlot("Solzmeu", 20, 20, 1) }, 0, 1);
            game.OpenWild!.Put(map, zone, zone.Slots[0], 20, On(map, 19, 22), OpenYaw.West, new OpenWildKind(OpenTemperament.Shy, 1, 1, 1, 0), slot);
            Run(engine, 1, ActionFrame.Press(GameAction.LetsGo));
            Assert.Null(game.LastLetsGo);
            Assert.Equal(slot, game.OpenRoamerMet);
            for (int f = 0; f < 300 && game.State != GameState.Battle; f++) Run(engine, 1);
            Assert.Equal(hpBefore, game.Battle!.EnemyPokemon!.CurrentHP);
            Assert.Equal(3, game.Battle.Core.FleeAfterTurns);
        });
    }

    [Fact]
    public void ARoamerRunsStandsAtBayAndIsMetAsItselfInAWaryBattle()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine, level: 50);
            var game = engine.Drive;
            var map = OpenWorldPeopleTests.LabWithPeople();
            game.AddOpenMap(map);
            game.PlaceOpen(map, On(map, 14, 22), OpenYaw.East);
            Run(engine, 2);
            foreach (var z in map.Zones) game.OpenWild!.Ended(z, OpenWildEnd.CaughtOrFelled);
            for (int i = 0; i < OpenWildField.Grace; i++) game.OpenWild!.Step(game.OpenField!, false);

            // Solzmeu set loose, weaker than its seventy so the test's team stands, its HP already down from a meeting before
            int slot = Slot("Solzmeu");
            Roamers.SetLoose(game.Encounters, slot, new Random(5), 20);
            var roamer = game.Encounters.Roamers[slot];
            roamer.Pokemon!.CurrentHP = roamer.Pokemon.CurrentHP * 2 / 3;
            int hpBefore = roamer.Pokemon.CurrentHP;
            game.Story.Set(OpenRoamers.SeenFlag(slot));
            var zone = new OpenZone("roamer_solzmeu", "lab_meadow", new (int X, int Z)[] { (0, 0), (60_000, 0), (60_000, 60_000), (0, 60_000) },
                -100_000, 100_000, new[] { new OpenSlot("Solzmeu", 20, 20, 1) }, 0, 1);
            var senses = new OpenWildKind(OpenTemperament.Shy, 30_000, OpenYaw.Turn / 4, 15_000, 0);
            var seen = game.OpenWild!.Put(map, zone, zone.Slots[0], 20, On(map, 34, 22), OpenYaw.West, senses, slot);
            Assert.Equal(slot, seen.RoamerSlot);

            // Walked toward, it runs, leg after leg, and then waits facing the player
            for (int f = 0; f < 60 * 60 && seen.Mood != OpenWildMood.AtBay && game.State != GameState.Battle; f++)
            {
                var me = game.OpenPlayer!.Pos;
                double dx = seen.Pos.X - me.X, dz = seen.Pos.Z - me.Z, len = Math.Max(1, Math.Sqrt(dx * dx + dz * dz));
                Run(engine, 1, ActionFrame.Stick((sbyte)Math.Round(127 * dx / len), (sbyte)Math.Round(127 * dz / len)));
            }
            Assert.Equal(OpenRoamers.Flights, seen.Fled);
            Assert.Equal(OpenWildMood.AtBay, seen.Mood);

            for (int f = 0; f < 60 * 30 && game.State != GameState.Battle; f++)
            {
                var me = game.OpenPlayer!.Pos;
                double dx = seen.Pos.X - me.X, dz = seen.Pos.Z - me.Z, len = Math.Max(1, Math.Sqrt(dx * dx + dz * dz));
                Run(engine, 1, ActionFrame.Stick((sbyte)Math.Round(127 * dx / len), (sbyte)Math.Round(127 * dz / len)));
            }
            Assert.Equal(GameState.Battle, game.State);
            var battle = game.Battle!;
            Assert.Equal("Solzmeu", battle.EnemyPokemon!.Species.Name);
            Assert.Equal(hpBefore, battle.EnemyPokemon.CurrentHP);
            Assert.Equal(2, battle.Core.WatchTurns);
            Assert.Equal(3, battle.Core.FleeAfterTurns);
            Assert.Equal(slot, game.OpenRoamerMet);

            // Three turns of a move that does nothing to it, and it runs: kept at its HP, roaming, gone for the day
            var team = game.Party.Members[0];
            team.Moves.Clear();
            team.Moves.Add(new Move(MoveDatabase.Get("Growl")!));
            for (int f = 0; f < 60 * 120 && (game.State != GameState.Overworld || engine.ScriptRunning); f++)
            {
                if (!battle.IsBattleOver && battle.HUD.MenuState == BattleMenuState.Main)
                {
                    foreach (var p in game.Party.Members) p.CurrentHP = p.MaxHP;
                    battle.SelectMove(0);
                }
                Run(engine, 1, f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            }
            Assert.Equal(GameState.Overworld, game.State);
            Assert.True(roamer.Active);
            Assert.Equal(hpBefore, roamer.Pokemon!.CurrentHP);
            Assert.True(game.Story.Has(OpenRoamers.GoneFlag(slot)));
            Assert.Equal(-1, game.OpenRoamerMet);
        });
    }
}
