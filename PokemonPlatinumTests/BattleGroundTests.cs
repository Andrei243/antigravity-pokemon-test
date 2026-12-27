using OpenWorldBake;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 50 · IP1: the ground a battle in an open map stands on (<see cref="BattleGround"/>), GPU-free: on floors built
/// of boxes, each thing the finder asks for by itself; on the open test world, that every place it gives is as it says;
/// and on the game's own seven maps, that hardly any place is without one. Nothing in the game uses it yet.
/// </summary>
public class BattleGroundTests
{
    static OpenPos P(double x, double y, double z) => OpenPos.FromMetres(x, y, z);

    /// <summary>A floor at nought, x0 to x1 east and z0 to z1 south, and whatever else.</summary>
    static OpenMap Floor(double x0 = -50, double z0 = -50, double x1 = 50, double z1 = 50, params OpenBox[] more)
    {
        var map = new OpenMap("BattleFloor", "Test");
        map.Add(OpenBox.Metres("floor", x0, -1, z0, x1, 0, z1));
        foreach (var box in more) map.Add(box);
        return map;
    }

    /// <summary>The player at the middle and the foe a step south of them.</summary>
    static BattleAsk Met(double own = 1, double foe = 1) => new(P(0, 0, 0), P(0, 0, 0.8), own, foe);

    static BattlePlace Found(OpenMap map, BattleAsk ask)
    {
        var search = BattleGround.Find(map, ask);
        Assert.True(search.Place != null, $"no place: {search.Fault}, as met {search.AsMet}, {search.Lines} lines");
        Assert.Equal(BattleFault.None, search.Fault);
        return search.Place!;
    }

    [Fact]
    public void OnAnOpenFloorTheBattleStandsWhereTheTwoMet()
    {
        var place = Found(Floor(), Met());
        Assert.Equal(0, place.Slid);
        Assert.Equal(0, place.Turned);
        Assert.False(place.Afloat);
        Assert.True(place.RoomRight && place.RoomLeft && place.Sunlit);
        Assert.Equal(1, place.CameraSide);
        // The middle is the middle of the two, the foe on its own side, the length as the sizes ask
        Assert.Equal(0.4, place.Middle.Z, 6);
        Assert.True(place.Foe.Z > place.Own.Z);
        Assert.Equal(4.7 + 1.15 * 2, place.Length, 6);
        Assert.Equal(place.Length, (place.Foe - place.Own).Length, 6);
        Assert.Equal(OpenYaw.South, place.Yaw);
        // The trainer beside their Pokémon and a little behind, on the side the camera is not (looking south, right is west)
        Assert.True(place.Trainer.X > 0.5 && place.Trainer.Z < place.Own.Z, $"{place.Trainer}");
        Assert.Equal(0, place.Height(3.3, 2.2), 6);
    }

    [Fact]
    public void TheLineGrowsWithTheTwoBetweenSixMetresAndThirteen()
    {
        Assert.InRange(new BattleAsk(P(0, 0, 0), P(0, 0, 1), 0.1, 0.3).Length, 6.0, 6.2);
        Assert.Equal(13, new BattleAsk(P(0, 0, 0), P(0, 0, 1), 14.5, 9).Length);
        Assert.Equal(20, new BattleAsk(P(0, 0, 0), P(0, 0, 1), 14.5, 9) { MoreRoom = 7 }.Length);
        Assert.Equal(13, Found(Floor(), Met(6, 6)).Length);
        Assert.True(Found(Floor(), Met(5, 1)).HalfWidth > Found(Floor(), Met(1, 1)).HalfWidth);
    }

    [Fact]
    public void AWallAcrossTheLineTurnsItAndNothingOfThePlaceStandsInIt()
    {
        var wall = OpenBox.Metres("wall", -20, 0, 2.5, 20, 3, 3);
        var map = Floor(more: wall);
        var search = BattleGround.Find(map, Met());
        Assert.Equal(BattleFault.NotClear, search.AsMet);
        Assert.Contains("a solid", search.InTheWay.Keys);
        var place = search.Place!;
        Assert.True(place.Turned > 0 || place.Slid > 0);
        // The whole of it on the player's side: nobody walks through a wall to a battle
        foreach (var feet in new[] { place.Own, place.Foe, place.Trainer }) Assert.True(feet.Z < 2.3, $"{place}");
    }

    [Fact]
    public void ACropIsInTheWayThoughNothingOfItIsSolidAndADomeOverheadIsNot()
    {
        var map = Floor();
        map.Add(new OpenMonument("sunflowers_1", OpenMonumentKind.Sunflowers, OpenBox.Metres("sunflowers_1", -6, 0, 1.5, 6, 2, 9), Direction.Down));
        map.Add(new OpenMonument("dome", OpenMonumentKind.TerariumDome, OpenBox.Metres("dome", -45, 0, -45, 45, 40, 45), Direction.Down));
        var search = BattleGround.Find(map, Met());
        Assert.Contains("Sunflowers", search.InTheWay.Keys);
        Assert.DoesNotContain("TerariumDome", search.InTheWay.Keys);
        Assert.NotNull(search.Place);
        Assert.True(search.Place!.Foe.Z < 1.5 && search.Place.Own.Z < 1.5, $"{search.Place}");
        // Met in the middle of it, the two walk out of it: it stops nobody
        var amid = Found(map, new BattleAsk(P(0, 0, 4.5), P(0, 0, 5.3), 1, 1));
        Assert.True(amid.Slid > 0);
        Assert.All(new[] { amid.Own, amid.Foe, amid.Trainer }, p => Assert.True(p.Z < 1.5 || p.Z > 9 || Math.Abs(p.X) > 6, $"{amid}"));
        // One the story has taken away is no longer in the way
        var gone = Floor();
        gone.Add(new OpenMonument("sunflowers_1", OpenMonumentKind.Sunflowers, OpenBox.Metres("sunflowers_1", -6, 0, 1.5, 6, 2, 9), Direction.Down) { HiddenBy = "FLAG_CUT" });
        gone.PlaceMonuments(flag => flag == "FLAG_CUT");
        Assert.Equal(0, Found(gone, Met()).Slid + Found(gone, Met()).Turned);
    }

    [Fact]
    public void ATreeWithNoSolidTrunkIsInTheWayAndSoIsSomeoneWhoStandsThere()
    {
        var map = Floor();
        map.Add(new OpenTree(0, 2500, null, OpenTreeKind.Pine, 1000, 0, 0));
        Assert.NotEqual(BattleFault.None, BattleGround.Find(map, Met()).AsMet);
        var place = Found(map, Met());
        // No nearer the tree than its trunk, along the whole line
        for (double s = 0; s <= 1; s += 0.05)
        {
            var p = place.Own + (place.Foe - place.Own) * s;
            Assert.True(p.X * p.X + (p.Z - 2.5) * (p.Z - 2.5) > 1, $"{place}");
        }
        var clerk = BattleGround.Find(Floor(), Met() with { Standing = new[] { P(0.4, 0, 3) } });
        Assert.Equal(BattleFault.NotClear, clerk.AsMet);
        Assert.NotNull(clerk.Place);
    }

    [Fact]
    public void ALedgeIsNeverInsideABattleAndABattleNeverSlidesOverOne()
    {
        // The player on a strip four metres wide, a drop of two metres either side onto wide ground
        var strip = new OpenMap("BattleLedge", "Test");
        strip.Add(OpenBox.Metres("low", -50, -3, -50, 50, -2, 50));
        strip.Add(OpenBox.Metres("strip", -2, -2, -4, 2, 0, 4));
        var search = BattleGround.Find(strip, Met());
        Assert.Null(search.Place);
        Assert.Equal(BattleFault.NotClear, search.Fault);
        // A step of a kerb's height is walked
        var kerb = Floor(more: OpenBox.Metres("kerb", -50, 0, 1, 50, 0.3, 50));
        Assert.Equal(0, Found(kerb, Met()).Slid);
        Assert.Equal(0.3, Found(kerb, Met()).Foe.Y, 6);
    }

    [Fact]
    public void ABattleIsOnLandOrOnTheWaterNeverBothAndDoesNotCrossARiver()
    {
        // A river eight metres wide a metre and a half south of the player, wide land beyond it, a wall behind
        OpenMap River(double wall)
        {
            var map = new OpenMap("BattleRiver", "Test");
            map.Add(OpenBox.Metres("bed", -50, -4, -50, 50, -3, 50));
            map.Add(OpenBox.Metres("near", -50, -3, -50, 50, 0, 1.5));
            map.Add(OpenBox.Metres("far", -50, -3, 9.5, 50, 0, 50));
            map.Add(OpenBox.Metres("wall", -50, 0, wall - 1, 50, 4, wall));
            map.Add(OpenWaterBox.Metres("river", -50, 1.5, 50, 9.5, -0.2));
            return map;
        }
        var bank = Found(River(-20), Met());
        Assert.False(bank.Afloat);
        Assert.All(new[] { bank.Own, bank.Foe, bank.Trainer }, p => Assert.True(p.Z < 1.5 && p.Y == 0, $"{bank}"));
        // No room on the near bank: the far one is out of reach, and nobody dry is put on the water
        Assert.Null(BattleGround.Find(River(-1), Met()).Place);
        // Somebody swimming battles on the surface
        var swum = Found(River(-20), new BattleAsk(P(0, -1.3, 5.5), P(0, -1.3, 6.3), 1, 1) { Afloat = true });
        Assert.True(swum.Afloat);
        Assert.All(new[] { swum.Own, swum.Foe, swum.Trainer }, p => Assert.Equal(-0.2, p.Y, 6));
        Assert.All(new[] { swum.Own, swum.Foe, swum.Trainer }, p => Assert.InRange(p.Z, 1.5, 9.5));
    }

    [Fact]
    public void ATunnelAndALowCeilingAreNoPlaceAndSayWhy()
    {
        var tunnel = Floor(more: new[] { OpenBox.Metres("west", -30, 0, -40, -1.4, 6, 40), OpenBox.Metres("east", 1.4, 0, -40, 30, 6, 40) });
        Assert.Null(BattleGround.Find(tunnel, Met()).Place);
        var cellar = Floor(more: OpenBox.Metres("ceiling", -50, 2.2, -50, 50, 3, 50));
        var search = BattleGround.Find(cellar, Met());
        Assert.Null(search.Place);
        Assert.Equal(BattleFault.LowCeiling, search.Fault);
        // The floor over that ceiling is another storey: a battle upstairs stays there
        var upstairs = Found(cellar, new BattleAsk(P(0, 3, 0), P(0, 3, 0.8), 1, 1));
        Assert.Equal(3, upstairs.Own.Y, 6);
    }

    [Fact]
    public void ARoomWithNoRoomForTheCameraIsNoPlace()
    {
        // Wide enough for the two and their trainers, walls all round just behind them
        var room = Floor(more: new[]
        {
            OpenBox.Metres("north", -5, 0, -6, 5, 5, -5), OpenBox.Metres("south", -5, 0, 5.6, 5, 5, 6.6),
            OpenBox.Metres("west", -5, 0, -6, -4, 5, 6), OpenBox.Metres("east", 4, 0, -6, 5, 5, 6)
        });
        var search = BattleGround.Find(room, Met());
        Assert.Null(search.Place);
        Assert.Equal(BattleFault.NoCamera, search.Fault);
    }

    [Fact]
    public void SunIsPreferredToAShadowAndNeverAskedFor()
    {
        // A cliff seven metres high a few steps east, the sun low behind it: its shadow is seven metres long
        var map = Floor(more: OpenBox.Metres("cliff", 3, 0, -50, 5, 7, 50));
        var sun = new OpenVec(1, 1, 0).Normalized();
        var lit = Found(map, Met() with { Sun = sun });
        Assert.True(lit.Sunlit && lit.Slid > 0, $"{lit}");
        Assert.All(new[] { lit.Own, lit.Foe }, p => Assert.True(p.X < -2, $"{lit}"));
        // Where all of it is in the shade the battle stands there all the same
        var gorge = Floor(more: OpenBox.Metres("cliff", 4, 0, -50, 5, 60, 50));
        Assert.False(Found(gorge, Met() with { Sun = sun }).Sunlit);
    }

    // ------------------------------------------------------------------ the open test world

    [Fact]
    public void EveryPlaceOnTheTestWorldIsAsItSays()
    {
        var map = OpenWorldPeopleTests.LabWithPeople();
        var ground = map.Ground;
        var nav = map.Land!.Nav!;
        int found = 0, asked = 0;
        for (int i = 0; i < nav.Polygons.Count; i += Math.Max(1, nav.Polygons.Count / 200))
        {
            var p = nav.Polygons[i];
            var at = P(p.Hub.MetresX, nav.FeetIn(p, p.Hub.MetresX, p.Hub.MetresZ), p.Hub.MetresZ);
            var ask = new BattleAsk(at, at.Plus(500, 0, 600), 0.5 + i % 4, 0.5 + i % 3) { Afloat = p.Swim };
            var search = BattleGround.Find(map, ask);
            asked++;
            // The same answer twice, and of a map made afresh
            Assert.Equal(search.Place?.ToString(), BattleGround.Find(map, ask).Place?.ToString());
            if (search.Place is not { } place) { Assert.NotEqual(BattleFault.None, search.Fault); continue; }
            found++;
            Assert.InRange(place.Slid, 0, BattleGround.MostSlide);
            Assert.Equal(ask.Length, place.Length);
            Assert.True(place.RoomLeft || place.RoomRight);
            Assert.InRange(Math.Abs(place.Rise), 0, BattleGround.MostRise);
            foreach (var feet in new[] { place.Own, place.Foe, place.Trainer })
            {
                double? water = ground.WaterAt(feet.X, feet.Z);
                // (read at the grid's nearest point, a third of a metre off at most, on land no steeper than is walked)
                var land = ground.Footing(feet.X, feet.Z, feet.Y + 0.5, feet.Y - 0.5);
                if (place.Afloat) Assert.True(water is { } w && Math.Abs(w - feet.Y) < 0.05, $"{feet} is not on the water: {place}");
                else Assert.True(land != null, $"nothing under {feet}: {place}");
            }
        }
        Assert.True(found > asked * 6 / 10, $"{found} of {asked}");
    }

    [Fact]
    public void TheLayerDrawsTheBattlesPlaceOrSaysWhyThereIsNone()
    {
        var map = OpenWorldPeopleTests.LabWithPeople();
        var field = new OpenField(map, map.Marker("north_meadow")!.Pos, OpenYaw.South);
        var feet = field.Player.Pos;
        var centre = new System.Numerics.Vector3(feet.X / 1000f, feet.Y / 1000f, feet.Z / 1000f);
        var picture = OpenDebugLayers.Build(map, field, centre, DebugLayer.Battle);
        Assert.True(picture.LinesOf(DebugLayer.Battle) > 20);
        Assert.Contains(picture.Labels, l => l.Layer == DebugLayer.Battle && l.Text.Contains(" m, slid "));
        Assert.Equal(DebugLayer.Battle, DebugLayers.Parse("battle", out _));
    }

    // ------------------------------------------------------------------ the game's own maps

    /// <summary>
    /// Decision 7 on the game's own land, a few hundred places a map (the whole ten thousand are
    /// <c>dotnet run --project tools/OpenWorldBake -- battles</c>).
    /// </summary>
    [Theory]
    [InlineData("carpathia")]
    [InlineData("crown_tundra")]
    [InlineData("galar")]
    [InlineData("isle_of_armor")]
    [InlineData("kitakami")]
    [InlineData("paldea")]
    [InlineData("terarium")]
    public void HardlyAnyPlaceOfTheGamesOwnMapsIsWithoutOne(string folder)
    {
        foreach (var map in OpenPlaceFiles.LoadRegion(RegionFolders.Find(folder)!))
        {
            var told = new StringWriter();
            var (asked, none, unlike) = BattleSurvey.Ask(map, 400, 50, sun: false, dir: null, told);
            Assert.True(unlike == 0, told.ToString());
            Assert.True(none <= asked * MostWithout, told.ToString());
        }
    }

    /// <summary>One in fifty (decision 7).</summary>
    const double MostWithout = BattleSurvey.MostFailing;
}
