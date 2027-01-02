using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// The three rods in an open map (rulings, "Fishing in the open maps"), GPU-free: where a line comes down, what each rod
/// hooks of a water's one table, a cast played through in the whole game on the lab's pond to a battle on the water and
/// back, and every water zone of the regions fished for species of its land. The game's part seeds the dice, so it runs
/// with the recordings, alone.
/// </summary>
[Collection("Recordings")]
public class OpenFishingTests
{
    private const float Frame = 1f / 60f;

    private static OpenZone Pond() => OpenWorldWaterTests.Pond() with
    {
        Fishing = new[] { new OpenSlot("Magikarp", 5, 9, 60), new OpenSlot("Goldeen", 7, 9, 30), new OpenSlot("Feebas", 9, 9, 10) }
    };

    private static OpenPos? Dry(OpenMap map, double x, double z)
    {
        if (map.Ground.Footing(x, z, 20, -20, walkableOnly: true) is not { } ground) return null;
        return map.Ground.WaterAt(x, z) is { } water && water > ground.Y ? null : OpenPos.FromMetres(x, ground.Y, z);
    }

    /// <summary>The last dry place on the pond's south bank a line cast north comes down in the water from.</summary>
    private static OpenPos Bank(OpenMap map)
    {
        for (double z = -32; z < -10; z += 0.25)
            if (Dry(map, 40, z) is { } at && OpenFishing.Cast(map, at, OpenYaw.North) != null) return at;
        throw new InvalidOperationException("the pond can't be fished from its south bank");
    }

    [Fact]
    public void ALineComesDownOnTheWaterAheadAndNowhereElse()
    {
        var map = OpenWorldPeopleTests.LabWithPeople();
        var zone = Pond();
        map.Add(zone);
        var bank = Bank(map);
        var cast = OpenFishing.Cast(map, bank, OpenYaw.North)!;
        Assert.Same(zone, cast.Zone);
        Assert.InRange(Math.Sqrt(cast.Float.GroundDistanceSquared(bank)) / OpenPos.PerMetre, OpenFishing.Nearest - 0.01, OpenFishing.Reach + 0.01);
        Assert.Equal(OpenPos.Millimetres(map.Ground.WaterAt(cast.Float.MetresX, cast.Float.MetresZ)!.Value), cast.Float.Y);
        Assert.NotNull(OpenWildField.Afloat(map, null, cast.Float.X, cast.Float.Z));
        // Away from the water, from too far off, and from too high over it
        Assert.Null(OpenFishing.Cast(map, bank, OpenYaw.South));
        Assert.Null(OpenFishing.Cast(map, Dry(map, 40, -8)!.Value, OpenYaw.North));
        Assert.Null(OpenFishing.Cast(map, bank with { Y = bank.Y + 8_000 }, OpenYaw.North));
        // A wall between the eyes and the water
        map.Add(OpenBox.Metres("a wall", 36, -4, bank.MetresZ - 0.6, 44, 6, bank.MetresZ - 0.4));
        Assert.Null(OpenFishing.Cast(map, bank, OpenYaw.North));
    }

    [Fact]
    public void WaterNoZoneHoldsIsFishedInVain()
    {
        var map = OpenWorldPeopleTests.LabWithPeople();
        var cast = OpenFishing.Cast(map, Bank(map), OpenYaw.North)!;
        Assert.Null(cast.Zone);
        Assert.Null(OpenFishing.Hook(null, FishingRod.Super, new OpenWildField(), null, new Random(1)));
    }

    [Fact]
    public void EachRodHooksItsShareOfTheOneTableAtPlatinumsRates()
    {
        var zone = Pond();
        IEnumerable<string> Of(FishingRod rod) => OpenFishing.Bites(rod, zone.Fishing, s => s.Weight).Select(s => s.Species);
        Assert.Equal(new[] { "Magikarp" }, Of(FishingRod.Old));
        Assert.Equal(new[] { "Magikarp", "Goldeen" }, Of(FishingRod.Good));
        Assert.Equal(new[] { "Magikarp", "Goldeen", "Feebas" }, Of(FishingRod.Super));
        // Two rows as common as one another are the Old Rod's both
        Assert.Equal(2, OpenFishing.Bites(FishingRod.Old, new[] { 20, 20, 10 }, w => w).Count());
        var field = new OpenWildField();
        foreach (var rod in Enum.GetValues<FishingRod>())
        {
            var random = new Random(7);
            var hooked = Enumerable.Range(0, 4000).Select(_ => OpenFishing.Hook(zone, rod, field, null, random)).ToList();
            Assert.InRange(hooked.Count(h => h != null) / 40.0, OpenFishing.Rate(rod) - 3, OpenFishing.Rate(rod) + 3);
            Assert.Equal(Of(rod).OrderBy(s => s), hooked.Where(h => h != null).Select(h => h!.SpeciesName).Distinct().OrderBy(s => s));
            Assert.All(hooked.Where(h => h?.SpeciesName == "Goldeen"), h => Assert.InRange(h!.MinLevel, 7, 9));
        }
        // A row of the night bites at night alone, and a zone the story keeps shut not at all
        var night = zone with { Fishing = new[] { new OpenSlot("Magikarp", 5, 5, 1, OpenSlotTime.Night) }, OpenedBy = "FLAG_X" };
        Assert.All(Enumerable.Range(0, 50), i => Assert.Null(OpenFishing.Hook(night, FishingRod.Super, new OpenWildField { Now = TimeOfDay.Day }, null, new Random(i))));
        Assert.Contains(Enumerable.Range(0, 50), i => OpenFishing.Hook(night, FishingRod.Super, new OpenWildField { Now = TimeOfDay.Night }, null, new Random(i)) != null);
        Assert.All(Enumerable.Range(0, 50), i => Assert.Null(OpenFishing.Hook(night, FishingRod.Super, new OpenWildField { Now = TimeOfDay.Night, FlagSet = _ => false }, null, new Random(i))));
    }

    [Fact]
    public void ARodUsedOnTheBankIsPlayedThroughToABattleOnTheWaterAndBack()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            var map = OpenWorldPeopleTests.LabWithPeople();
            var pond = Pond();
            map.Add(pond);
            game.AddOpenMap(map);
            var bank = Bank(map);
            game.PlaceOpen(map, bank, OpenYaw.North);
            var rod = ItemDatabase.Get("Super Rod")!;
            void Run(ActionFrame? frame = null)
            {
                InputManager.Feed(frame ?? ActionFrame.None);
                engine.Update(Frame);
                InputManager.Feed(null);
            }
            Run();
            // Turned from the water, nothing is cast
            game.PlaceOpen(map, bank, OpenYaw.South);
            game.UseFieldItem(rod);
            Assert.Null(game.Fishing);
            // In the water neither
            game.PlaceOpen(map, OpenWorldWaterTests.In(map, 40, -38), OpenYaw.North);
            for (int i = 0; i < 5; i++) Run();
            Assert.Equal(OpenStance.Swimming, game.OpenPlayer!.Body.Stance);
            game.UseFieldItem(rod);
            Assert.Null(game.Fishing);

            // From the bank: cast until something bites, the button pressed as it does; the stick moves nobody meanwhile
            game.PlaceOpen(map, bank, OpenYaw.North);
            Run();
            int casts = 0;
            var seen = new HashSet<FishingStage>();
            while (game.State != GameState.Battle && casts < 40)
            {
                casts++;
                game.UseFieldItem(rod);
                Assert.NotNull(game.Fishing);
                for (int f = 0; f < 60 * 12 && (game.Fishing != null || game.State is GameState.Dialogue or GameState.Transition); f++)
                {
                    if (game.Fishing is { } cast) seen.Add(cast.Stage);
                    if (game.Fishing?.Stage == FishingStage.Hooked) engine.FishingPress = true;
                    bool reading = game.State == GameState.Dialogue && f % 4 == 0;
                    Run(reading ? ActionFrame.None.Next(GameAction.Confirm) : ActionFrame.None with { MoveX = 100 });
                    if (game.Fishing != null) Assert.True(bank.GroundDistanceSquared(game.OpenPlayer!.Pos) < 100L * 100);
                    if (game.State == GameState.Battle) break;
                }
                if (game.State != GameState.Battle) game.PlaceOpen(map, bank, OpenYaw.North);
            }
            Assert.Equal(GameState.Battle, game.State);
            Assert.Contains(FishingStage.Hooked, seen);
            var foe = game.Battle!.EnemyPokemon;
            Assert.Contains(foe.Species.Name, pond.Fishing.Select(s => s.Species));
            Assert.InRange(foe.Level, 5, 9);
            Assert.Equal(BattleTerrain.Water, game.Battle.Core.Conditions.Terrain);
            Assert.True(game.Battle.Core.Conditions.Fishing);
            Assert.Null(game.Fishing);
        });
    }

    [Fact]
    public void ThePlayersGrownLookHoldsTheRod()
    {
        var plain = CharacterStyle.For(CharacterStyle.InKit("DAWN", CharacterKit.Grown));
        var holding = CharacterStyle.For(CharacterStyle.Holding(CharacterStyle.InKit("DAWN", CharacterKit.Grown), HeldProp.Rod));
        Assert.Equal(HeldProp.Rod, holding.Holds);
        Assert.Equal((CharacterKit.Grown, plain.Build, plain.Hair), (holding.Kit, holding.Build, holding.Hair));
    }

    public static TheoryData<string> OpenRegionIds => new(RegionDatabase.All.Where(r => r.Field == FieldKind.Open).Select(r => r.Id));

    [Theory]
    [MemberData(nameof(OpenRegionIds))]
    public void EveryWaterZoneOfTheRegionsIsFished(string region)
    {
        int waters = 0;
        foreach (var map in OpenRegions.Load(RegionDatabase.Get(region)!, withLand: false))
            foreach (var zone in map.Zones.Where(z => z.Water))
            {
                waters++;
                // (its sea wall stands sixteen metres over it: rulings, "Fishing in the open maps")
                if (zone.Name == "levincia_sea") { Assert.Empty(zone.Fishing); continue; }
                Assert.True(zone.Fishing.Count > 0, $"{map.Name}'s {zone.Name} has nothing for a rod");
                int low = zone.Slots.Where(s => !s.Ours).Min(s => s.MinLevel) - 2, high = zone.Slots.Max(s => s.MaxLevel);
                foreach (var slot in zone.Fishing)
                {
                    var species = PokemonDatabase.Get(slot.Species) ?? PokemonDatabase.SpeciesOfForm(slot.Species);
                    Assert.True(species != null, slot.Species);
                    // Nothing with wings and no fins comes up on a line
                    Assert.DoesNotContain(species!.Name, new[] { "Wingull", "Pelipper", "Ducklett", "Swanna", "Cramorant", "Drifloon", "Cormoran" });
                    Assert.InRange(slot.MinLevel, low, high);
                    Assert.InRange(slot.MaxLevel, slot.MinLevel, high);
                }
            }
        Assert.True(waters > 0, $"{region} has no water zone");
    }

    [Fact]
    public void AFishedZoneIsReadStrictlyAndIsOfTheWaterAlone()
    {
        const string Zone = """{ "zones": [ { "name": "z", WATER"polygon": [[0,0],[1,0],[1,1]], "slots": [ { "species": "Magikarp", "minLevel": 2, "maxLevel": 3 } ], "fishing": [ROWS] } ] }""";
        const string Row = """{ "species": "Feebas", "minLevel": 2, "maxLevel": 3, "weight": 5 }""";
        const string Water = """ "water": true, """;
        Assert.Equal("Feebas", OpenPlaceFiles.Read(Zone.Replace("WATER", Water).Replace("ROWS", Row), "places/x.json").Zones.Single().Fishing!.Single().Species);
        Assert.Contains("fishing", Assert.Throws<InvalidDataException>(() => OpenPlaceFiles.Read(Zone.Replace("WATER", "").Replace("ROWS", Row), "places/x.json")).Message);
        Assert.Contains("fishing", Assert.Throws<InvalidDataException>(() => OpenPlaceFiles.Read(Zone.Replace("WATER", Water).Replace("ROWS", ""), "places/x.json")).Message);
    }

    [Fact]
    public void NothingThatWasComingIsUponWhoeverHasJustFished()
    {
        // Found 2027-01-02: one that had noticed the player went on over while the line was out, and was met as it came in
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            var map = OpenWorldPeopleTests.LabWithPeople();
            map.Add(Pond());
            game.AddOpenMap(map);
            var bank = Bank(map);
            void Run(ActionFrame? frame = null)
            {
                InputManager.Feed(frame ?? ActionFrame.None);
                engine.Update(Frame);
                InputManager.Feed(null);
            }
            // Somewhere dry on the land behind, where one with a temper stands and sees them
            var there = Enumerable.Range(5, 6).Select(m => Dry(map, bank.X / 1000.0, bank.Z / 1000.0 + m)).First(d => d != null)!.Value;
            var zone = new OpenZone("meadow", "meadow", new (int, int)[] { (there.X - 9_000, there.Z - 9_000), (there.X + 9_000, there.Z - 9_000), (there.X + 9_000, there.Z + 9_000), (there.X - 9_000, there.Z + 9_000) },
                there.Y - 3_000, there.Y + 3_000, new[] { new OpenSlot("Mightyena", 20, 20, 1) }, 1, 1);
            game.PlaceOpen(map, bank, OpenYaw.North);
            Run();
            game.OpenWild!.Put(map, zone, zone.Slots[0], 20, there, OpenYaw.North);
            var one = game.OpenWild.All.Single(w => w.Species == "Mightyena");
            for (int f = 0; f < 60 && one.Mood != OpenWildMood.Charging; f++) Run();
            Assert.Equal(OpenWildMood.Charging, one.Mood);
            game.UseFieldItem(ItemDatabase.Get("Old Rod")!);
            Assert.NotNull(game.Fishing);
            long from = one.Pos.GroundDistanceSquared(bank);
            for (int f = 0; f < 60 * 12 && (game.Fishing != null || game.State is GameState.Dialogue); f++)
                Run(game.State == GameState.Dialogue && f % 4 == 0 ? ActionFrame.None.Next(GameAction.Confirm) : null);
            Assert.Null(game.Fishing);
            Assert.Equal(GameState.Overworld, game.State);
            // It went about its zone meanwhile and came no nearer than that, and takes no notice for a moment
            Assert.NotEqual(OpenWildMood.Charging, one.Mood);
            Assert.True(one.Pos.GroundDistanceSquared(bank) > from / 9);
            Assert.True(game.OpenWild.GraceLeft > 0);
        });
    }
}
