using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The noon that does not end (plan 46 · CP25, the chapters' II-1) and the castle's owed looks: where and when the sun is
/// held, the picture's sun on its way in and out, the vârcolac on the chapel's roof, and the keep's rooms and its machine.
/// </summary>
public class EndlessNoonTests
{
    private static StoryState With(int badges, params string[] flags)
    {
        var story = new StoryState();
        foreach (string b in new[] { "Water", "Flying", "Rock", "Ghost", "Ice" }.Take(badges)) story.GiveBadge(RegionDatabase.Carpathia, b);
        foreach (string f in flags) story.Set(f);
        return story;
    }

    [Fact]
    public void ItIsDueOnThePlateauAloneAtTheFourthBadgeAndOnce()
    {
        Assert.False(EndlessNoon.Due(With(3), "chipeana"));
        Assert.True(EndlessNoon.Due(With(4), "chipeana"));
        Assert.True(EndlessNoon.Due(With(5), "cetatea_corbului"));
        foreach (string elsewhere in new[] { "pescarusa", "voioasa", "zugrava", "plaiul_soarelui", "vatra_nucului", "" }) Assert.False(EndlessNoon.Due(With(5), elsewhere));
        Assert.False(EndlessNoon.Due(With(4, EndlessNoon.Flag), "chipeana"));
        // A save that broke the machine before there was a noon never has one
        Assert.False(EndlessNoon.Due(With(4, EndlessNoon.EndedBy), "chipeana"));
    }

    [Fact]
    public void TheHourIsNoonUnderItAndTheClocksEverywhereElse()
    {
        var held = With(4, EndlessNoon.Flag);
        foreach (string place in EndlessNoon.Areas.Concat(new[] { "Chipeana_Gym", "CetateaCorbului_KeepRoof", "Ochisoara_DoinasLab" }))
        {
            Assert.True(EndlessNoon.Holds(held, place), place);
            Assert.Equal(TimeOfDay.Day, EndlessNoon.TimeAt(held, place));
        }
        foreach (string place in new[] { "pescarusa", "Pescarusa_Casino", "carpathia_route_3" }) Assert.False(EndlessNoon.Holds(held, place), place);
        Assert.False(EndlessNoon.Holds(With(4, EndlessNoon.Flag, EndlessNoon.EndedBy), "chipeana"));
        // Every area named is one of the open map's
        Assert.All(EndlessNoon.Areas, a => Assert.Equal("Carpathia", OpenRegions.MapOfArea(a)));
    }

    [Fact]
    public void ItsSceneHoldsTheSunAndTheRoofLetsItGo()
    {
        var script = ScriptLibrary.Default.In(GameEngine.PhoneScripts, EndlessNoon.Script);
        Assert.NotNull(script);
        Assert.Contains(script!.Code, i => i.Op == Op.SetFlag && i.Name == EndlessNoon.Flag);
        var roof = ScriptLibrary.Default.In(EndlessNoon.Roof, ScriptLibrary.OnEnter)!;
        foreach (string flag in new[] { EndlessNoon.MachineBroken, EndlessNoon.EndedBy, EndlessNoon.Owed })
            Assert.Contains(roof.Code, i => i.Op == Op.SetFlag && i.Name == flag);
        Assert.Contains(ScriptLibrary.Default.In("platoul_chipurilor", ScriptLibrary.OnEnter)!.Code, i => i.Op == Op.ClearFlag && i.Name == EndlessNoon.Owed);
    }

    private static List<float> Run(SunEase sun, float? wanted, float clock, double seconds, bool owed = false)
    {
        var hours = new List<float>();
        for (double t = 0; t < seconds; t += 1 / 60.0) { sun.Advance(wanted, clock, 1 / 60.0, owed); hours.Add(sun.Hour); }
        return hours;
    }

    [Fact]
    public void TheSunFollowsTheClockAndGoesToTheHeldHourTheShorterWay()
    {
        var sun = new SunEase();
        sun.Settle(null, 22f);
        Assert.Equal(22f, sun.Hour);
        sun.Advance(null, 22.5f, 0.1);
        Assert.Equal(22.5f, sun.Hour);
        // From half past ten at night back over the day to noon, and never through midnight
        var hours = Run(sun, 12f, 22.5f, SunEase.Into + 0.1);
        Assert.Equal(12f, sun.Hour);
        Assert.False(sun.Moving);
        Assert.All(hours, h => Assert.InRange(h, 11.99f, 22.51f));
        for (int i = 1; i < hours.Count; i++) Assert.True(hours[i] <= hours[i - 1] + 0.001f);
        // Walked out from under it, back to the clock's in the same time
        Run(sun, null, 22.5f, SunEase.Into + 0.1);
        Assert.Equal(22.5f, sun.Hour);
    }

    [Theory]
    [InlineData(22f)]
    [InlineData(14f)]
    [InlineData(12f)]
    [InlineData(3f)]
    public void LetGoForGoodItOwesAnEveningWhateverTheClockSays(float clock)
    {
        var sun = new SunEase();
        sun.Settle(EndlessNoon.Hour, clock);
        var hours = Run(sun, null, clock, SunEase.Out + 0.1, owed: true);
        Assert.Equal(clock, sun.Hour);
        // The dusk is given its share of the seconds, and the sun never goes back
        Assert.True(hours.Count(h => h is >= SunEase.DuskFrom - 0.01f and <= SunEase.DuskTo + 0.01f) >= 60 * SunEase.Out * (SunEase.DuskEnds - SunEase.DuskBegins) - 4);
        for (int i = 1; i < hours.Count; i++)
        {
            float on = ((hours[i] - hours[i - 1]) % 24f + 24f) % 24f;
            Assert.True(on < 3f || on > 23.99f, $"from {hours[i - 1]} to {hours[i]}");
        }
    }

    [Fact]
    public void TheVarcolacIsOutByNightFromAfarAlone()
    {
        var terrace = new Vector3(170, 64, 170);
        Assert.True(OpenThings.VarcolacOut(terrace, 22f, clear: true));
        foreach (float hour in new[] { 0f, 3f, 12f, 18.5f, 19.9f, 23.6f }) Assert.False(OpenThings.VarcolacOut(terrace, hour, clear: true));
        Assert.False(OpenThings.VarcolacOut(terrace, 22f, clear: false));
        Assert.False(OpenThings.VarcolacOut(new Vector3(131, 72, 150), 22f, clear: true)); // the courtyard
        Assert.False(OpenThings.VarcolacOut(new Vector3(-350, 32, -100), 22f, clear: true)); // Ochișoara
        Assert.Equal(0f, OpenThings.Howling(OpenThings.HowlLasts + 0.1));
        Assert.Equal(1f, OpenThings.Howling(OpenThings.HowlLasts / 2), 3);
        Assert.NotEmpty(SdfMesher.Mesh(OpenThings.VarcolacBody(), 1f / 16f).Positions);
        Assert.NotEmpty(SdfMesher.Mesh(OpenThings.VarcolacHead(), 1f / 20f).Positions);
    }

    [Fact]
    public void AFireBurnsAfterDarkAlone()
    {
        var spot = new[] { new OpenAirSpot("a fire", OpenAirKind.Fire, OpenPos.FromMetres(20, 3, 0), 1f) };
        int Glows(float hour)
        {
            var glow = new List<WeatherPiece>();
            var air = new OpenAir(new Vector3(0, 2, 0), 12.0, hour, FieldWeather.Rain, 0f, Flowers: false, Winter: false);
            OpenLife.Pieces(air, (_, _) => 0f, (_, _) => null, new(), new(), glow, null, (_, _) => false, spot);
            return glow.Count(p => p.Colour.R == 255 && p.Colour.G is 150 or 206);
        }
        Assert.Equal(0, Glows(12f));
        Assert.InRange(Glows(22f), 3, 2 + OpenLife.FireSparks);
    }

    [Fact]
    public void TheKeepsRoomsAreItsOwnAndTheMachineStandsOnTheRoof()
    {
        foreach (string floor in new[] { "Keep1F", "Keep2F", "Keep3F" }) Assert.Equal(HallStyle.Keep, MapDatabase.Get("CetateaCorbului_" + floor).Hall);
        var roof = MapDatabase.Get(EndlessNoon.Roof);
        Assert.True(OpenMonumentArt.IsKeepRoof(roof));
        Assert.True(RoomInTheRound.PitchOf(roof) < RoomInTheRound.PitchOf(MapDatabase.Get("CetateaCorbului_Keep1F")));
        var machine = Assert.Single(roof.Props, p => p.Type == PropType.Orrery);
        Assert.False(machine.IsSolid);
        // Murgilă stands inside its rings, and whoever comes up the stair has somewhere to stand
        var horse = roof.Everyone.First(n => n.Species == "Murgila");
        Assert.True(machine.Covers(horse.GridX, horse.GridY));
        var stair = MapDatabase.Get("CetateaCorbului_Keep3F").Warps.Single(w => w.TargetMap == roof.Name);
        Assert.True(roof.IsWalkable(stair.TargetX, stair.TargetY));
        Assert.False(machine.Covers(stair.TargetX, stair.TargetY));
    }
}
