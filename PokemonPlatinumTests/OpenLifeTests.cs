using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The open world's life in the air (style guide, "Open world", "Life in the air"; <see cref="OpenLife"/>), without a
/// window: who is out at which hour, in which weather and season, that nothing of it is chance (the same air gives
/// the same pieces), that everything keeps over the ground and off the water and the steep, and its numbers as the
/// style guide has them.
/// </summary>
public class OpenLifeTests
{
    private const float GroundHeight = 4f;

    private static float Level(float x, float z) => GroundHeight;
    private static float? Dry(float x, float z) => null;

    private static OpenAir At(float hour, double time = 100, FieldWeather weather = FieldWeather.Clear, float cave = 0f,
        bool flowers = true, bool winter = false, Vector3? eye = null) =>
        new(eye ?? new Vector3(503f, GroundHeight + 2.2f, 497f), time, hour, weather, cave, flowers, winter);

    private static (List<WeatherPiece> Lit, List<WeatherPiece> Dots, List<WeatherPiece> Glow) Of(OpenAir air,
        Func<float, float, float>? ground = null, Func<float, float, float?>? water = null)
    {
        var lit = new List<WeatherPiece>();
        var dots = new List<WeatherPiece>();
        var glow = new List<WeatherPiece>();
        OpenLife.Pieces(air, ground ?? Level, water ?? Dry, lit, dots, glow);
        return (lit, dots, glow);
    }

    private static bool IsWing(WeatherPiece p) => OpenLife.Wings.Any(w => w.R == p.Colour.R && w.G == p.Colour.G && w.B == p.Colour.B);
    private static bool IsBird(WeatherPiece p) => p.Colour.R == OpenLife.Bird.R && p.Colour.G == OpenLife.Bird.G && p.Colour.B == OpenLife.Bird.B;

    [Fact]
    public void DaylightIsNoughtBeforeFiveWholeByHalfPastSixAndGoneByHalfPastEight()
    {
        Assert.Equal(0f, OpenLife.Daylight(3f));
        Assert.Equal(0f, OpenLife.Daylight(5f));
        Assert.InRange(OpenLife.Daylight(5.75f), 0.4f, 0.6f);
        Assert.Equal(1f, OpenLife.Daylight(6.5f));
        Assert.Equal(1f, OpenLife.Daylight(12f));
        Assert.Equal(1f, OpenLife.Daylight(18.5f));
        Assert.InRange(OpenLife.Daylight(19.5f), 0.4f, 0.6f);
        Assert.Equal(0f, OpenLife.Daylight(20.5f));
        Assert.Equal(0f, OpenLife.Daylight(23.9f));
        // What lives by day and what lives by night are never both whole
        for (float h = 0f; h < 24f; h += 0.25f) Assert.True(OpenLife.ByDay(h) < 0.01f || OpenLife.ByNight(h) < 0.01f, $"at {h}");
        Assert.Equal(1f, OpenLife.ByDay(12f));
        Assert.Equal(1f, OpenLife.ByNight(0f));
    }

    [Fact]
    public void ByDayThereAreButterfliesBirdsAndSeedsAndNoLight()
    {
        var (lit, dots, glow) = Of(At(12f));
        Assert.Contains(lit, IsWing);
        Assert.Contains(lit, IsBird);
        Assert.NotEmpty(dots);
        Assert.Empty(glow);
    }

    [Fact]
    public void AfterDarkThereAreFirefliesAndNothingElse()
    {
        // (the moment is one of many: some are lit at any time)
        var (lit, dots, glow) = Of(At(23f));
        Assert.Empty(lit);
        Assert.Empty(dots);
        Assert.NotEmpty(glow);
        Assert.All(glow, g => Assert.Equal((OpenLife.Firefly.R, OpenLife.Firefly.G, OpenLife.Firefly.B), (g.Colour.R, g.Colour.G, g.Colour.B)));
        // A light and its halo, pair by pair: 7 cm and 32 cm across
        Assert.Equal(0, glow.Count % 2);
        for (int i = 0; i < glow.Count; i += 2)
        {
            Assert.Equal(0.07f, glow[i].Width, 3);
            Assert.Equal(0.32f, glow[i + 1].Width, 3);
            Assert.True(glow[i + 1].Colour.A <= glow[i].Colour.A / 4);
        }
    }

    [Fact]
    public void TheSameAirGivesTheSamePieces()
    {
        foreach (float hour in new[] { 12f, 23f, 19.4f })
        {
            var a = Of(At(hour, time: 4321.5));
            var b = Of(At(hour, time: 4321.5));
            Assert.Equal(a.Lit, b.Lit);
            Assert.Equal(a.Dots, b.Dots);
            Assert.Equal(a.Glow, b.Glow);
        }
        // And the clock moves them
        Assert.NotEqual(Of(At(12f, time: 10)).Lit, Of(At(12f, time: 10.5)).Lit);
    }

    [Theory]
    [InlineData(FieldWeather.Rain)]
    [InlineData(FieldWeather.Snow)]
    [InlineData(FieldWeather.Sandstorm)]
    [InlineData(FieldWeather.Thunderstorm)]
    public void NothingLivesInFallingWeather(FieldWeather weather)
    {
        foreach (float hour in new[] { 12f, 23f })
        {
            var (lit, dots, glow) = Of(At(hour, weather: weather));
            Assert.Empty(lit);
            Assert.Empty(dots);
            Assert.Empty(glow);
        }
        // A cloudy sky keeps nobody in
        Assert.NotEmpty(Of(At(12f, weather: FieldWeather.Cloudy)).Lit);
    }

    [Fact]
    public void UnderRockThereIsNoneOfIt()
    {
        foreach (float hour in new[] { 12f, 23f })
        {
            var (lit, dots, glow) = Of(At(hour, cave: 1f));
            Assert.Empty(lit);
            Assert.Empty(dots);
            Assert.Empty(glow);
        }
    }

    [Fact]
    public void ASeasonWithoutFlowersHasBirdsAloneAndWinterNoFireflies()
    {
        var (lit, dots, _) = Of(At(12f, flowers: false));
        Assert.DoesNotContain(lit, IsWing);
        Assert.Contains(lit, IsBird);
        Assert.Empty(dots);
        Assert.Empty(Of(At(23f, flowers: false, winter: true)).Glow);
        // Autumn has no flowers and still has fireflies
        Assert.NotEmpty(Of(At(23f, flowers: false)).Glow);
    }

    [Fact]
    public void ButterfliesAndFirefliesKeepOverTheGroundWhichMayLean()
    {
        // A slope of one in five to the east: every butterfly's body (the head of its wings) is 0.3 m or more over
        // the ground under it and no more than 1.75 m, and every firefly from 0.15 m to 1.5 m
        float Sloped(float x, float z) => GroundHeight + (x - 500f) * 0.2f;
        var eye = new Vector3(503f, Sloped(503f, 0) + 2.2f, 497f);
        for (double time = 0; time < 40; time += 1.7)
        {
            var day = Of(At(12f, time, eye: eye), Sloped);
            foreach (var wing in day.Lit.Where(IsWing))
                Assert.InRange(wing.Head.Y - Sloped(wing.Head.X, wing.Head.Z), 0.3f, 1.75f);
            var night = Of(At(23f, time, eye: eye), Sloped);
            foreach (var light in night.Glow)
            {
                var middle = (light.Head + light.Tail) * 0.5f;
                Assert.InRange(middle.Y - Sloped(middle.X, middle.Z), 0.15f, 1.5f);
            }
        }
    }

    [Fact]
    public void NoneOverWaterNorOnTheSteepNorWhereTheSkyMeetsNoGround()
    {
        // Water over everything: no butterfly, no firefly (the birds and the seeds don't ask)
        float? Flooded(float x, float z) => GroundHeight + 0.5f;
        Assert.DoesNotContain(Of(At(12f), water: Flooded).Lit, IsWing);
        Assert.Empty(Of(At(23f), water: Flooded).Glow);
        // Ground leaning 45°: steeper than the 30° they keep to
        float Steep(float x, float z) => x;
        var onIt = new Vector3(503f, 505.2f, 497f);
        Assert.DoesNotContain(Of(At(12f, eye: onIt), Steep).Lit, IsWing);
        Assert.Empty(Of(At(23f, eye: onIt), Steep).Glow);
        // No ground at all (past the map's edge): nothing but the seeds, which only ask not to be under it
        float Nothing(float x, float z) => float.MinValue;
        var past = Of(At(12f), Nothing);
        Assert.Empty(past.Lit);
        Assert.Empty(Of(At(23f), Nothing).Glow);
    }

    [Fact]
    public void NothingIsNearerTheCameraThanItMayBeAndNeverMoreThanTheMost()
    {
        int most = 0;
        for (int i = 0; i < 60; i++)
        {
            var eye = new Vector3(200f + i * 37.3f, GroundHeight + 2.2f, 900f - i * 51.7f);
            foreach (float hour in new[] { 12f, 19.5f, 23f })
            {
                var air = At(hour, time: i * 13.37, eye: eye);
                var (lit, dots, glow) = Of(air);
                most = Math.Max(most, lit.Count + dots.Count + glow.Count);
                Assert.All(lit.Where(IsWing), p => Assert.True(Vector3.Distance(p.Head, eye) >= OpenLife.Nearest - 1e-3f));
                Assert.All(dots, p => Assert.True(Vector3.Distance((p.Head + p.Tail) * 0.5f, eye) >= OpenLife.SeedsNearest - 0.03f));
                Assert.All(glow, p => Assert.True(Vector3.Distance((p.Head + p.Tail) * 0.5f, eye) >= OpenLife.Nearest - 0.2f));
                Assert.All(dots, p => Assert.True((p.Head.Y + p.Tail.Y) * 0.5f >= GroundHeight));
            }
        }
        Assert.InRange(most, 150, OpenLife.MostPieces);
    }

    [Fact]
    public void AFlockKeepsOneHeightAndItsButterfliesTheirSquaresColour()
    {
        var (lit, _, _) = Of(At(12f));
        // Birds fly 48 to 80 m over the ground under their square's own spot (and bob 0.4 m), wings and bodies alike
        foreach (var bird in lit.Where(IsBird))
        {
            Assert.InRange(bird.Head.Y - GroundHeight, 47f, 82f);
            Assert.InRange(bird.Tail.Y - GroundHeight, 47f, 82f);
        }
        // A butterfly is two wings from one body, each 15 cm long, 7 cm at the body and 14 cm at the tip
        var wings = lit.Where(IsWing).ToList();
        Assert.Equal(0, wings.Count % 2);
        for (int i = 0; i < wings.Count; i += 2)
        {
            Assert.Equal(wings[i].Head, wings[i + 1].Head);
            Assert.Equal(wings[i].Colour, wings[i + 1].Colour);
            Assert.Equal(0.15f, Vector3.Distance(wings[i].Head, wings[i].Tail), 3);
            Assert.Equal((0.07f, 0.14f), (wings[i].Width, wings[i].WidthAtTail));
        }
    }

    [Fact]
    public void AChimneySmokesAtEveryHourAndInEveryWeatherAndItsPuffsRiseAndThinAsTheyGo()
    {
        var chimney = new Vector3(520f, GroundHeight + 6f, 500f);
        foreach (var (hour, weather) in new[] { (12f, FieldWeather.Clear), (23f, FieldWeather.Clear), (12f, FieldWeather.Rain), (2f, FieldWeather.Snow) })
        {
            var lit = new List<WeatherPiece>();
            var dots = new List<WeatherPiece>();
            var glow = new List<WeatherPiece>();
            OpenLife.Pieces(At(hour, time: 77.7, weather: weather), Level, Dry, lit, dots, glow, new[] { chimney });
            var puffs = dots.Where(d => d.Colour.R == OpenLife.Smoke.R && d.Colour.G == OpenLife.Smoke.G && d.Colour.B == OpenLife.Smoke.B).ToList();
            // Eight to a chimney, less whichever was born this instant and can't be seen yet
            Assert.InRange(puffs.Count, OpenLife.Puffs - 1, OpenLife.Puffs);
            foreach (var puff in puffs)
            {
                var middle = (puff.Head + puff.Tail) * 0.5f;
                // Up to 0.9 m a second for 6.4 s over the chimney's top, drifting east, never under it
                Assert.InRange(middle.Y - chimney.Y, 0.1f, 0.1f + 0.9f * OpenLife.PuffLife);
                Assert.InRange(middle.X - chimney.X, -0.2f, 0.35f * OpenLife.PuffLife + 0.2f);
                Assert.InRange(puff.Width, 0.5f, 2f);
                Assert.True(puff.Colour.A <= OpenLife.Smoke.A);
            }
            // The widest puffs are the highest and the faintest: the oldest
            var oldest = puffs.OrderByDescending(p => p.Width).First();
            var youngestWhole = puffs.OrderByDescending(p => p.Colour.A).First();
            Assert.True(oldest.Head.Y > youngestWhole.Head.Y);
            Assert.True(oldest.Colour.A < youngestWhole.Colour.A);
        }
    }

    [Fact]
    public void OnlyTheNearestChimneysSmokeAndNoneUnderRock()
    {
        var eye = new Vector3(503f, GroundHeight + 2.2f, 497f);
        // Forty chimneys in a row from 10 m to 205 m off: 160 m is as far as smoke is drawn, and 24 chimneys smoke at most
        var many = Enumerable.Range(0, 40).Select(i => new Vector3(eye.X + 10f + i * 5f, GroundHeight + 6f, eye.Z)).ToList();
        var dots = new List<WeatherPiece>();
        OpenLife.Pieces(At(12f, flowers: false, eye: eye), Level, Dry, new List<WeatherPiece>(), dots, new List<WeatherPiece>(), many);
        Assert.InRange(dots.Count, OpenLife.SmokingChimneys * (OpenLife.Puffs - 1), OpenLife.SmokingChimneys * OpenLife.Puffs);
        Assert.All(dots, d => Assert.True(d.Head.X - eye.X < 10f + 24 * 5f + 0.35f * OpenLife.PuffLife + 1f));
        // The same chimneys twice give the same smoke, whatever order they are handed in
        var again = new List<WeatherPiece>();
        many.Reverse();
        OpenLife.Pieces(At(12f, flowers: false, eye: eye), Level, Dry, new List<WeatherPiece>(), again, new List<WeatherPiece>(), many);
        Assert.Equal(dots, again);
        // Under rock none of it is drawn
        var under = new List<WeatherPiece>();
        OpenLife.Pieces(At(12f, cave: 1f, eye: eye), Level, Dry, new List<WeatherPiece>(), under, new List<WeatherPiece>(), many);
        Assert.Empty(under);
    }

    // ------------------------------------------------------------------ a place's own air

    private static (List<WeatherPiece> Lit, List<WeatherPiece> Dots, List<WeatherPiece> Glow) SpotOnly(OpenAirKind kind, OpenAir air, float size = 1f)
    {
        var lit = new List<WeatherPiece>();
        var dots = new List<WeatherPiece>();
        var glow = new List<WeatherPiece>();
        // Without flowers there are birds and fireflies alone beside it, told apart by their colours
        OpenLife.Pieces(air, Level, Dry, lit, dots, glow, null, (_, _) => false, new[] { new OpenAirSpot("a spot", kind, OpenPos.FromMetres(520, GroundHeight, 500), size) });
        return (lit, dots, glow);
    }

    [Fact]
    public void AVentSteamsAtEveryHourAndInEveryWeatherAndNoneUnderRock()
    {
        foreach (float hour in new[] { 0f, 8f, 12f, 21f })
            foreach (var weather in new[] { FieldWeather.Clear, FieldWeather.Rain })
            {
                var (_, dots, _) = SpotOnly(OpenAirKind.Steam, At(hour, weather: weather, flowers: false));
                Assert.Contains(dots, p => p.Colour.R == OpenLife.Steam.R);
                // Never under the vent, never more than its puffs, its bubbles and their drops, and gone within a few metres of it
                Assert.InRange(dots.Count, 5, OpenLife.SteamPuffs + 4 * OpenLife.Bubbles);
                Assert.All(dots, p => Assert.InRange(((p.Head + p.Tail) / 2).Y, GroundHeight - 0.6f, GroundHeight + 8f));
            }
        Assert.Empty(SpotOnly(OpenAirKind.Steam, At(12f, cave: 1f, flowers: false)).Dots);
        // The same clock gives the same vent, and mud swells in it somewhere in every round
        Assert.Equal(SpotOnly(OpenAirKind.Steam, At(12f, 33.3, flowers: false)).Dots, SpotOnly(OpenAirKind.Steam, At(12f, 33.3, flowers: false)).Dots);
        for (double t = 0; t < 12; t += 0.25)
            Assert.Contains(SpotOnly(OpenAirKind.Steam, At(12f, t, flowers: false)).Dots, p => p.Colour.R == OpenLife.MudBubble.R);
    }

    [Fact]
    public void VulturesCircleByDayInDryWeatherAlone()
    {
        static List<WeatherPiece> Theirs(List<WeatherPiece> lit) => lit.Where(p => p.Colour.R == OpenLife.Vulture.R && p.Colour.G == OpenLife.Vulture.G).ToList();
        // A body and two wings of two pieces each
        var noon = Theirs(SpotOnly(OpenAirKind.Vultures, At(12f, flowers: false)).Lit);
        Assert.Equal(5 * OpenLife.Vultures, noon.Count);
        Assert.All(noon, p => Assert.InRange(Vector2.Distance(new Vector2(p.Head.X, p.Head.Z), new Vector2(520f, 500f)), 3f, OpenLife.VultureRadius + 3f));
        Assert.Empty(Theirs(SpotOnly(OpenAirKind.Vultures, At(0f, flowers: false)).Lit));
        Assert.Empty(Theirs(SpotOnly(OpenAirKind.Vultures, At(12f, weather: FieldWeather.Rain, flowers: false)).Lit));
        Assert.NotEqual(noon, Theirs(SpotOnly(OpenAirKind.Vultures, At(12f, 101, flowers: false)).Lit));
    }

    [Fact]
    public void TheMorningsLightIsTheFirstHoursAndAClearSkysAlone()
    {
        Assert.Equal((0f, 0f, 1f, 1f, 0f, 0f), (OpenLife.MorningShare(5f), OpenLife.MorningShare(6f), OpenLife.MorningShare(7f), OpenLife.MorningShare(9f), OpenLife.MorningShare(10.5f), OpenLife.MorningShare(18f)));
        Assert.NotEmpty(SpotOnly(OpenAirKind.MorningLight, At(8f, flowers: false)).Glow);
        Assert.InRange(SpotOnly(OpenAirKind.MorningLight, At(8f, flowers: false)).Glow.Count, 3, 3 + OpenLife.MorningMotes);
        Assert.Empty(SpotOnly(OpenAirKind.MorningLight, At(12f, flowers: false)).Glow);
        Assert.Empty(SpotOnly(OpenAirKind.MorningLight, At(8f, weather: FieldWeather.Rain, flowers: false)).Glow);
    }

    [Fact]
    public void AButterflyIsNotDrawnRightAtTheCamera()
    {
        // Flat wings four metres off are sheets of paper: none nearer, and whole only from eight
        for (int i = 0; i < 40; i++)
        {
            var eye = new Vector3(300f + i * 3.1f, GroundHeight + 1.6f, 700f + i * 2.3f);
            foreach (var wing in Of(At(12f, time: i * 0.37, eye: eye)).Lit.Where(IsWing))
            {
                float away = Vector3.Distance(wing.Head, eye);
                Assert.True(away >= OpenLife.ButterflyNearest);
                if (away < OpenLife.ButterflyNearest * 1.5f) Assert.True(wing.Colour.A < 140);
            }
        }
    }

    [Fact]
    public void OnlyWhatTheCameraFacesIsMadeAndWhatItFacesIsMadeAsBefore()
    {
        // Looking north along the ground: nothing is made behind the camera but what is within reach of it, and every
        // piece that is made is one the same air makes with no way to look
        var eye = new Vector3(503f, GroundHeight + 2.2f, 497f);
        foreach (float hour in new[] { 12f, 23f })
        {
            var all = At(hour, eye: eye);
            var north = all with { Forward = Vector3.Normalize(new Vector3(0f, -0.4f, -1f)) };
            var (lit, dots, glow) = Of(north);
            var (allLit, allDots, allGlow) = Of(all);
            Assert.NotEmpty(hour < 20f ? lit : glow);
            Assert.True(lit.Count + dots.Count + glow.Count < allLit.Count + allDots.Count + allGlow.Count);
            Assert.All(lit, piece => Assert.Contains(piece, allLit));
            Assert.All(dots, piece => Assert.Contains(piece, allDots));
            Assert.All(glow, piece => Assert.Contains(piece, allGlow));
            // South of the camera by more than a flock's loop and its reach: nothing
            foreach (var piece in lit.Concat(dots).Concat(glow))
                Assert.True(piece.Head.Z < eye.Z + OpenLife.FlockKeptNear + 60f, $"a piece {piece.Head.Z - eye.Z:F0} m behind the camera");
        }
        // The rule itself: ahead, within 70 degrees, or near; an air with no way to look faces everything
        var air = At(12f, eye: eye) with { Forward = new Vector3(0f, 0f, -1f) };
        Assert.True(OpenLife.Faces(air, eye.X, eye.Z - 100f));
        Assert.True(OpenLife.Faces(air, eye.X + 90f, eye.Z - 100f));
        Assert.False(OpenLife.Faces(air, eye.X + 300f, eye.Z - 100f));
        Assert.False(OpenLife.Faces(air, eye.X, eye.Z + 30f));
        Assert.True(OpenLife.Faces(air, eye.X, eye.Z + 10f));
        Assert.True(OpenLife.Faces(At(12f, eye: eye), eye.X, eye.Z + 300f));
        // Looking straight down it faces all round
        Assert.True(OpenLife.Faces(air with { Forward = new Vector3(0.05f, -1f, 0.05f) }, eye.X, eye.Z + 30f));
    }

    [Fact]
    public void ButterfliesAndFirefliesKeepToGrass()
    {
        // A road down the middle of the land: east of it grass, west of it none
        static bool Grassy(float x, float z) => x > 503f;
        foreach (float hour in new[] { 12f, 23f })
        {
            var lit = new List<WeatherPiece>();
            var dots = new List<WeatherPiece>();
            var glow = new List<WeatherPiece>();
            OpenLife.Pieces(At(hour), Level, Dry, lit, dots, glow, null, Grassy);
            var kept = hour < 20f ? lit.Where(IsWing).ToList() : glow;
            Assert.NotEmpty(kept);
            // (a square's own spot is on the grass; its butterflies wander up to 2.6 m from it, its fireflies 2.1 m)
            Assert.All(kept, piece => Assert.True(piece.Head.X > 503f - 3f, $"one at x {piece.Head.X:F1}, off the grass"));
            // Birds and seeds go where they will
            if (hour < 20f)
            {
                Assert.Contains(lit, piece => IsBird(piece));
                Assert.Contains(dots, piece => piece.Head.X < 500f);
            }
        }
    }

    [Fact]
    public void TheColoursAreTheStyleGuides()
    {
        Assert.Equal(new[] { new Color(240, 240, 232, 255), new Color(246, 216, 96, 255), new Color(238, 152, 70, 255), new Color(156, 190, 242, 255) }, OpenLife.Wings);
        Assert.Equal(new Color(44, 48, 58, 255), OpenLife.Bird);
        Assert.Equal(new Color(214, 255, 120, 255), OpenLife.Firefly);
        Assert.Equal(new Color(190, 192, 200, 190), OpenLife.Smoke);
        Assert.Equal((8, 6.4f, 12, 160f), (OpenLife.Puffs, OpenLife.PuffLife, OpenLife.SmokingChimneys, OpenLife.SmokeReach));
        Assert.Equal((252, 250, 240), (OpenLife.Seed.R, OpenLife.Seed.G, OpenLife.Seed.B));
        Assert.Equal((10f, 40f, 180f, 460f, 8f, 30f, 100), (OpenLife.ButterflySquare, OpenLife.ButterflyReach, OpenLife.BirdSquare, OpenLife.BirdReach, OpenLife.FireflySquare, OpenLife.FireflyReach, OpenLife.Seeds));
    }
}
