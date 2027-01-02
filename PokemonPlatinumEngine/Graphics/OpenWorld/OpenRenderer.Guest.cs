using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

// The weathers a guest calls (plan 50 · IP11): a battle on the land whose move brings rain has it out of this renderer's own sky,
// beside the land's own or in its place, each eased. With no guest, and with one that calls nothing, every answer here is the
// scene's own weather to the bit.
internal sealed partial class OpenRenderer
{
    private readonly List<(FieldWeather Weather, float Share)> called = new();
    private readonly List<WeatherPiece> calledPieces = new();

    private List<(FieldWeather Weather, float Share)> CalledNow()
    {
        called.Clear();
        Guest?.Called(called);
        return called;
    }

    /// <summary>The light under the land's own weather, as much of it as there still is.</summary>
    private LightRig Aired(LightRig rig, FieldWeather weather)
    {
        float left = Guest?.OwnWeather ?? 1f;
        var under = OpenLook.Weathered(rig, weather);
        return left >= 1f ? under : left <= 0f ? rig : LightRig.Lerp(rig, under, left);
    }

    private float WindNow(FieldWeather weather)
    {
        float wind = Weathers.Wind(weather) * (Guest?.OwnWeather ?? 1f);
        foreach (var (what, share) in CalledNow()) wind = MathF.Max(wind, Weathers.Wind(what) * share);
        return wind;
    }

    /// <summary>The weather whatever lives in the air goes by: one that falls half or more sends it home.</summary>
    private FieldWeather InTheAir(FieldWeather weather)
    {
        foreach (var (what, share) in CalledNow()) if (share > 0.4f && what != FieldWeather.Clear) return what;
        return weather;
    }

    /// <summary>What is called falls with the rest, into the frame's own pieces.</summary>
    private void CalledDown(OpenScene scene)
    {
        foreach (var (what, share) in CalledNow())
        {
            OpenWeatherFx.Pieces(what, scene.Eye, scene.Time, (1f - scene.CaveShare) * share, calledPieces, (x, z) => ShelterAt(scene.Map, x, z));
            pieces.AddRange(calledPieces);
        }
    }
}
