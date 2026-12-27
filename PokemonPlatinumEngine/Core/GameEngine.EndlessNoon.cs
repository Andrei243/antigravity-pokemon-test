using System.Linq;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Core;

/// <summary>Where the sun a story holds over a place meets the game (plan 46 · CP25; <see cref="EndlessNoon"/>).</summary>
public partial class GameEngine
{
    // The open picture's sun, on its way between the clock's and the held one's
    private readonly SunEase openSun = new();
    private bool openSunSettled;

    /// <summary>Whether the sun stands still where the player is.</summary>
    private bool NoonHolds => EndlessNoon.Holds(flow.Story, NoonPlace);

    // (an open map's area out of doors, the room's own name within)
    private string NoonPlace => flow.Open is { } open ? open.Map.AreaAt(open.Player.Pos)?.Key ?? "" : flow.Map.Name;

    /// <summary>
    /// The hour, the time of day and whether it is night where the player stands: what whatever a place's hour decides asks
    /// (the wild Pokémon, evolutions, a Dusk Ball, a mark, a script's <c>if time</c>) in place of <see cref="GameClock"/>.
    /// What counts the player's own day (the daily events, the calls, the care, the roamers) goes on by the clock.
    /// </summary>
    internal float HourHere => NoonHolds ? EndlessNoon.Hour : GameClock.Hour;
    internal TimeOfDay TimeHere => NoonHolds ? GameClock.ForHour((int)EndlessNoon.Hour) : GameClock.Now;
    internal bool NightHere => TimeHere is TimeOfDay.Night or TimeOfDay.LateNight;

    /// <summary>The hour the open map's picture is lit at: a scene's (<c>lighting</c>), else the eased sun's.</summary>
    private float OpenPictureHour => world.HeldHour ?? (openSunSettled ? openSun.Hour : HourHere);

    /// <summary>
    /// A frame of the open picture's sun. Leaving an open map keeps it where it stood, so whoever broke the machine comes
    /// out of the keep under the noon they left, and sees it go.
    /// </summary>
    private void KeepTheOpenSun(float dt)
    {
        float? wanted = NoonHolds ? EndlessNoon.Hour : null;
        // (put down somewhere, a warp or a load, there is no way to watch the sun take, but for the noon just ended)
        bool owed = flow.Story.Has(EndlessNoon.Owed);
        if (owed && openSun.Held == null && !openSun.Moving) { openSun.Settle(EndlessNoon.Hour, GameClock.Hour); openSunSettled = true; }
        if (!openSunSettled || !openViewSettled && !owed) { openSun.Settle(wanted, GameClock.Hour); openSunSettled = true; }
        else openSun.Advance(wanted, GameClock.Hour, dt, owed);
    }

    /// <summary>
    /// The Stilling machine on the keep's roof as the story has it, whole until its last ring is broken (asked whenever the
    /// story has changed): the roof is drawn afresh when it goes from one to the other, under the burst that breaks it.
    /// </summary>
    private void KeepTheOrrery()
    {
        if (!MapDatabase.MapNames.Contains(EndlessNoon.Roof)) return;
        var roof = MapDatabase.Get(EndlessNoon.Roof);
        int at = roof.Props.FindIndex(p => p.Type == PropType.Orrery);
        if (at < 0) return;
        string model = flow.Story.Has(EndlessNoon.MachineBroken) || flow.Story.Has(EndlessNoon.EndedBy) ? "broken" : "whole";
        var stands = roof.Props[at];
        if (stands.Model == model) return;
        roof.Props[at] = new Prop { Type = stands.Type, X = stands.X, Y = stands.Y, Width = stands.Width, Depth = stands.Depth, Model = model };
        world?.Forget(roof, 0, 0, roof.Width, roof.Height);
    }

    // The howl last heard, counted by the frame's clock
    private long varcolacHowl = -1;

    /// <summary>The vârcolac on the chapel's roof by night (<see cref="Graphics.OpenWorld.OpenThings.Varcolac"/>): drawn, and heard, for whoever looks from afar. The picture's alone.</summary>
    private void TheVarcolacOnTheRoof()
    {
        if (flow.Open is not { } open || open.Map.Name != RegionDatabase.Carpathia) return;
        var from = new System.Numerics.Vector3((float)open.Player.Pos.MetresX, (float)open.Player.Pos.MetresY, (float)open.Player.Pos.MetresZ);
        if (!Graphics.OpenWorld.OpenThings.VarcolacOut(from, OpenPictureHour, OpenWeatherHere(open) == FieldWeather.Clear)) return;
        double time = Graphics.FrameClock.Now;
        Graphics.OpenWorld.OpenThings.Varcolac(openThings, time);
        long howl = (long)(time / Graphics.OpenWorld.OpenThings.HowlEvery);
        if (howl == varcolacHowl || Graphics.OpenWorld.OpenThings.Howling(time) < 0.5f) return;
        varcolacHowl = howl;
        if (flow.State == GameState.Overworld && !ScriptRunning) AudioManager.PlaySound("varcolac_howl");
    }

    /// <summary>The chapters' II-1 begun on the plateau's open ground, asked on every quiet tick as Carpathia's calls are.</summary>
    private bool NoonOnThePlateau()
    {
        if (!HasTravelPhone || ScriptRunning || flow.State != GameState.Overworld || Here.Id != RegionDatabase.Carpathia) return false;
        return EndlessNoon.Due(flow.Story, NoonPlace) && StartScript(EndlessNoon.Script, file: PhoneScripts);
    }
}
