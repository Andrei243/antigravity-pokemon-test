using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The seventh pass over the grid's regions (style guide, "Livelier land", "What travels", "Shows by night" and "What the land
/// does"): balloons, airships, planes and boats, fireworks and lanterns, the spray and the rainbow of a fall, the whirls of the
/// drylands and Mt. Chimney's cable car.
/// </summary>
[Collection("Shared clocks and dice")]
public class TravellersTests
{
    private static readonly string[] Regions = { "Sinnoh", "Kanto", "Johto", "Hoenn", "Unova" };
    private static Map Overworld(string region) => MapDatabase.Get(RegionDatabase.Get(region).OverworldMap!);

    private static WildMoment At(Map map, float x, float z, float hour, double now, FieldWeather weather = FieldWeather.Clear) =>
        new(map, x, z, hour, weather, now, null, (px, pz) => Relief.At(map, px, pz));

    // Everything there is at a moment
    private static (List<TravelQuad> Travel, List<WildQuad> Wild, List<AirshipView> Ships) All(in WildMoment at, string region)
    {
        var (travel, wild, ships) = (new List<TravelQuad>(), new List<WildQuad>(), new List<AirshipView>());
        Travellers.Gather(at, region, travel, ships, wild);
        LandAirs.Spray(at, wild);
        LandAirs.Drylands(at, travel, wild);
        NightShows.Lanterns(at, travel, wild);
        return (travel, wild, ships);
    }

    [Fact]
    public void EveryPictureLiesOnTheSheetByItself()
    {
        var sheet = SkyArt.Atlas();
        var pieces = new List<SkyArt.Piece> { SkyArt.Airship, SkyArt.Plane, SkyArt.Sail, SkyArt.Sail2, SkyArt.Fisher, SkyArt.Steamer, SkyArt.Cabin, SkyArt.Lantern, SkyArt.Candle, SkyArt.BalloonShade, SkyArt.AirshipShade, SkyArt.PlaneShade, SkyArt.Rotor };
        for (int i = 0; i < SkyArt.Liveries; i++) pieces.Add(SkyArt.Balloon(i));
        for (int i = 0; i < SkyArt.WeedFrames; i++) pieces.Add(SkyArt.Weed(i));
        for (int i = 0; i < SkyArt.WhirlFrames; i++) pieces.Add(SkyArt.Whirl(i));
        foreach (var p in pieces)
        {
            Assert.True(p.X >= 0 && p.Y >= 0 && p.X + p.W <= SkyArt.Width && p.Y + p.H <= SkyArt.Height, $"{p} is off the sheet");
            Assert.DoesNotContain(pieces, o => o != p && o.X < p.X + p.W && p.X < o.X + o.W && o.Y < p.Y + p.H && p.Y < o.Y + o.H);
            int painted = 0;
            for (int y = 0; y < p.H; y++) for (int x = 0; x < p.W; x++) if (sheet.IsOpaque(p.X + x, p.Y + y)) painted++;
            Assert.True(painted > p.W * p.H / 5, $"{p}: {painted} texels");
        }
        // The board of lamps is on the airship's hull, and what the picture is drawn by stands in it
        for (int y = 0; y < SkyArt.Board.H; y++)
            for (int x = 0; x < SkyArt.Board.W; x++) Assert.True(sheet.IsOpaque(SkyArt.Airship.X + SkyArt.Board.X + x, SkyArt.Airship.Y + SkyArt.Board.Y + y));
        Assert.Equal((SkyArt.BoardColumns * 3, SkyArt.BoardRows * 3), (SkyArt.Board.W, SkyArt.Board.H));
    }

    [Fact]
    public void ABoatKeepsToOpenSeaTheWholeWay()
    {
        foreach (var region in Regions)
        {
            var map = Overworld(region);
            int lanes = 0;
            for (int sz = 0; sz <= map.Height / Travellers.LaneDeep; sz++)
                for (int sx = 0; sx <= map.Width / Travellers.LaneWide; sx++)
                {
                    if (Travellers.LaneOf(map, sx, sz) is not { } lane) continue;
                    lanes++;
                    Assert.InRange(lane.East - lane.West, Travellers.LaneLeast - 1, Travellers.LaneMost);
                    for (float x = lane.West; x <= lane.East; x++)
                        for (int dz = -Travellers.LaneClear; dz <= Travellers.LaneClear; dz++)
                        {
                            int tx = (int)x, tz = (int)lane.Z + dz;
                            Assert.Equal(TileType.Water, map.GetGroundTile(tx, tz));
                            Assert.Null(map.DeckAt(tx, tz));
                        }
                    // It is never past its lane's ends, it gets to both, and it goes no faster than it can from one moment to the next
                    float least = float.MaxValue, most = float.MinValue, last = Travellers.BoatAt(lane, 0).X;
                    for (double t = 0.1; t < 2 * ((lane.East - lane.West) / lane.Pace + Travellers.LaneRest); t += 0.1)
                    {
                        float x = Travellers.BoatAt(lane, t).X;
                        Assert.InRange(x, lane.West - 0.01f, lane.East + 0.01f);
                        Assert.True(MathF.Abs(x - last) < 0.1f * lane.Pace * 2f, $"{region}: a boat jumps from {last} to {x}");
                        (least, most, last) = (MathF.Min(least, x), MathF.Max(most, x), x);
                    }
                    Assert.Equal((lane.West, lane.East), (least, most), (a, b) => MathF.Abs(a.Item1 - b.Item1) < 0.1f && MathF.Abs(a.Item2 - b.Item2) < 0.1f);
                }
            Assert.True(lanes >= 3, $"{region}: {lanes} lanes");
        }
    }

    [Fact]
    public void WhatFliesOverThePlayerThinsAndWhatIsAwayShowsWhole()
    {
        var map = Overworld("Sinnoh");
        var at = At(map, 170, 768, 12f, 0);
        // Its picture right over the player's, and well off to a side
        float up = 6f;
        Assert.InRange(Travellers.Clear(at, 170, 768 + Travellers.Lift(up) + 1f, up, 2.5f, 3.5f), 0.13f, 0.2f);
        Assert.Equal(1f, Travellers.Clear(at, 178, 768 + Travellers.Lift(up), up, 2.5f, 3.5f), 3);
        // Every great city has its airship, which is seen there within two minutes, with its shadow
        foreach (var region in Regions)
        {
            var land = Overworld(region);
            var cities = Travellers.CitiesOf(land);
            Assert.NotEmpty(cities);
            foreach (var city in cities)
            {
                bool seen = false;
                for (double t = 0; t < 120 && !seen; t += 1)
                {
                    var (travel, _, ships) = All(At(land, city.X, city.Z, 22f, t), region);
                    seen = ships.Count > 0;
                    Assert.Equal(ships.Count, travel.Count(q => q.Piece == SkyArt.Airship));
                    Assert.Equal(ships.Count, travel.Count(q => q.Piece == SkyArt.AirshipShade));
                }
                Assert.True(seen, $"{city.Key}: no airship in two minutes");
            }
        }
    }

    [Fact]
    public void EverythingIsTheSameEveryTimeItIsAskedAndNothingFliesInTheRainOrTheDarkUnlessItIsLit()
    {
        foreach (var region in Regions)
        {
            var map = Overworld(region);
            var city = Travellers.CitiesOf(map)[0];
            for (double t = 3; t < 200; t += 23)
            {
                var (a, b, _) = All(At(map, city.X, city.Z, 12f, t), region);
                var (c, d, _) = All(At(map, city.X, city.Z, 12f, t), region);
                Assert.Equal(a, c);
                Assert.Equal(b, d);
                var (rain, _, ships) = All(At(map, city.X, city.Z, 12f, t, FieldWeather.Rain), region);
                Assert.Empty(ships);
                Assert.DoesNotContain(rain, q => q.Aloft);
                Assert.DoesNotContain(All(At(map, city.X, city.Z, 23f, t), region).Travel, q => q.Aloft && q.Piece != SkyArt.Airship);
            }
        }
        // Nothing of it in a room
        var room = MapDatabase.Get("PlayerHouse");
        Assert.Empty(All(At(room, 5, 5, 12f, 40), "Sinnoh").Travel);
    }

    [Fact]
    public void ReduceMotionStillsTheLot()
    {
        var map = Overworld("Johto");
        try
        {
            Accessibility.ReduceMotion = true;
            for (double t = 0; t < 120; t += 7)
                foreach (float hour in new[] { 12f, 22f }) Assert.Empty(All(At(map, 353, 350, hour, t), "Johto").Travel);
            Assert.False(NightShows.Tonight(21f, FieldWeather.Clear));
        }
        finally { Accessibility.ReduceMotion = false; }
    }

    [Fact]
    public void AShowBeginsBurnsAndEnds()
    {
        Assert.True(NightShows.Tonight(20f, FieldWeather.Clear) && NightShows.Tonight(23.9f, FieldWeather.Cloudy));
        Assert.False(NightShows.Tonight(12f, FieldWeather.Clear) || NightShows.Tonight(1f, FieldWeather.Clear) || NightShows.Tonight(21f, FieldWeather.Rain));
        var shells = new List<NightShows.Shell>();
        var sparks = new List<NightShows.Spark>();
        int dark = 0, most = 0;
        var kinds = new HashSet<NightShows.BurstKind>();
        for (double t = 0; t < 3 * NightShows.ShowEvery; t += 0.25)
        {
            shells.Clear();
            NightShows.Shells(100f, 50f, t, shells);
            if (shells.Count == 0) dark++;
            else Assert.True(NightShows.Dimmed(100f, 50f, t) > 0f, "a shell in the air and the lights up");
            most = Math.Max(most, shells.Count);
            foreach (var shell in shells)
            {
                kinds.Add(shell.Kind);
                Assert.InRange(shell.X, 93f, 107f);
                Assert.InRange(shell.Z, 49f, 54f);
                sparks.Clear();
                NightShows.Sparks(shell, sparks);
                Assert.InRange(sparks.Count, 0, NightShows.MostSparks);
                Assert.All(sparks, s => Assert.True(s.Bright is >= 0f and <= 1f && s.Head.Length() < 5.5f && float.IsFinite(s.Tail.X)));
            }
        }
        Assert.Equal(4, kinds.Count);
        Assert.True(most is >= 8 and <= 20, $"{most} shells at once");
        // More than half the time there is none
        Assert.True(dark > 3 * NightShows.ShowEvery * 4 * 0.5, $"{dark} quarters of a second without one");
    }

    [Fact]
    public void LanternsAreTheOldTownsAlone()
    {
        var johto = Overworld("Johto");
        int let = 0;
        for (double t = 0; t < NightShows.LanternsEvery; t += 2)
        {
            foreach (var q in All(At(johto, 389, 171, 22f, t), "Johto").Travel.Where(q => q.Piece == SkyArt.Lantern)) { let++; Assert.True(q.Glows); }
            Assert.DoesNotContain(All(At(johto, 353, 350, 22f, t), "Johto").Travel, q => q.Piece == SkyArt.Lantern);
            Assert.DoesNotContain(All(At(johto, 389, 171, 12f, t), "Johto").Travel, q => q.Piece == SkyArt.Lantern);
        }
        Assert.True(let > 60, $"{let} lanterns");
    }

    [Fact]
    public void AFallHasItsSprayAndByDayItsRainbow()
    {
        var hoenn = Overworld("Hoenn");
        var falls = LandAirs.FallsNear(hoenn, 53, 18).ToList();
        Assert.NotEmpty(falls);
        foreach (var fall in falls)
        {
            for (int x = fall.X0; x <= fall.X1; x++)
            {
                Assert.Equal(TileBehavior.Waterfall, hoenn.BehaviourAt(x, fall.Foot));
                Assert.NotEqual(TileBehavior.Waterfall, hoenn.BehaviourAt(x, fall.Foot + 1));
            }
            Assert.InRange(LandAirs.BowAt(fall, cave: false, 12f, FieldWeather.Clear, 10), 0f, LandAirs.BowMost);
            Assert.Equal(0f, LandAirs.BowAt(fall, cave: true, 12f, FieldWeather.Clear, 10));
            Assert.Equal(0f, LandAirs.BowAt(fall, cave: false, 22f, FieldWeather.Clear, 10));
            Assert.Equal(0f, LandAirs.BowAt(fall, cave: false, 12f, FieldWeather.Rain, 10));
        }
        Assert.Contains(falls, f => LandAirs.BowAt(f, false, 12f, FieldWeather.Clear, 10) > 0.1f);
        var wild = new List<WildQuad>();
        LandAirs.Spray(At(hoenn, 53, 18, 12f, 10), wild);
        Assert.InRange(wild.Count, 4, 60);
        // and a cave's fall too
        var cave = MapDatabase.MapNames.Select(MapDatabase.Get).First(m => m.Name.StartsWith("MeteorFalls", StringComparison.Ordinal) && LandAirs.FallsIn(m, 0, 0).Length > 0);
        var inside = LandAirs.FallsIn(cave, 0, 0)[0];
        wild.Clear();
        LandAirs.Spray(At(cave, inside.Middle, inside.Foot + 3, 12f, 10), wild);
        Assert.NotEmpty(wild);
    }

    [Fact]
    public void WhirlsAndTumbleweedsAreTheDeserts()
    {
        // Route 111's desert and Route 228's sand are dry; the beaches of Route 109 and Sunyshore City are not
        Assert.Equal(LandAirs.DryKind.Dust, Kind("Hoenn", 225, 62));
        Assert.Equal(LandAirs.DryKind.Snow, Kind("Sinnoh", 304, 322));
        foreach (var region in Regions)
        {
            var map = Overworld(region);
            for (int cz = 0; cz * Map.ChunkTiles < map.Height; cz++)
                for (int cx = 0; cx * Map.ChunkTiles < map.Width; cx++)
                    if (LandAirs.DryOf(map, cx, cz) == LandAirs.DryKind.Dust && map.AreaAt(cx * 32 + 16, cz * 32 + 16) is { } area)
                        Assert.False(area.Key.Contains("route_109", StringComparison.Ordinal) || area.Key.Contains("sunyshore", StringComparison.Ordinal), $"{area.Key} is a beach, not a desert");
        }
        var hoenn = Overworld("Hoenn");
        int whirls = 0, weeds = 0;
        for (double t = 0; t < 120; t += 1)
            foreach (var q in All(At(hoenn, 225, 62, 12f, t), "Hoenn").Travel)
            {
                if (q.Piece.H == SkyArt.Whirl(0).H && q.Piece.Y == SkyArt.Whirl(0).Y) whirls++;
                else if (q.Piece.Y == SkyArt.Weed(0).Y && q.Piece.H == SkyArt.Weed(0).H) weeds++;
                else continue;
                Assert.Equal(TileType.Sand, hoenn.GetGroundTile((int)MathF.Floor(q.At.X), (int)MathF.Floor(q.At.Z)));
            }
        Assert.True(whirls > 5 && weeds > 5, $"{whirls} whirls, {weeds} tumbleweeds");

        static LandAirs.DryKind Kind(string region, int x, int z) => LandAirs.DryOf(Overworld(region), x / Map.ChunkTiles, z / Map.ChunkTiles);
    }

    [Fact]
    public void TheCableCarLeavesItsStationsAndTheCabinsPassHalfWay()
    {
        foreach (var line in CableCar.Lines)
        {
            var map = MapDatabase.Get(line.Map);
            Assert.Equal(line.Map, map.Name);
            // It hangs over the station: the building whose door is a step or two from it
            var station = MapStructures.BuildingsOf(map).FirstOrDefault(b => line.From.X >= b.X0 && line.From.X <= b.X1 + 1 && line.From.Y >= b.Y0 && line.From.Y <= b.Y1 + 1);
            Assert.True(station != null, $"{line.Map}: no station under the cable's end");
            Assert.Contains(map.Warps, w => MathF.Abs(w.SourceX - line.From.X) < 5f && MathF.Abs(w.SourceY - line.From.Y) < 4f && w.TargetMap.Contains("CableCarStation", StringComparison.Ordinal));
        }
        bool low = false, high = false, met = false;
        for (double t = 0; t < 2 * (CableCar.RideSeconds + CableCar.WaitSeconds); t += 0.1)
        {
            var cabins = CableCar.CabinsAt(t).ToList();
            Assert.Equal(1f, cabins[0].Along + cabins[1].Along, 4);
            Assert.NotEqual(cabins[0].Side, cabins[1].Side);
            low |= cabins[0].Along == 0f; high |= cabins[0].Along == 1f; met |= MathF.Abs(cabins[0].Along - 0.5f) < 0.01f;
        }
        Assert.True(low && high && met);
    }
}
