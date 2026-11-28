using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Galar's Rotom Bike in an open map (plan 30's <c>RotomBike</c> mode, plan 33; rulings, "The Rotom Bike"): the Mount
/// key, or the Bicycle used from the bag, gets on and off where <see cref="BikeRules.WhyNot"/> lets it; the bike's paces
/// are the body's (<see cref="OpenBody.Cycling"/>); the field's swim is the bike's alone where the mode is offered, and a
/// walker who comes to deep water with the water kit fitted is put on the bike by itself and taken off again on the far
/// shore. A follower goes into its ball while the bike is ridden, and every fade over an open field and every script that
/// begins in one takes the player off, as the mount's do. Nothing of it happens outside Galar.
/// </summary>
public partial class GameEngine
{
    /// <summary>Whether the player rides the bike (in an open map; never on the grid).</summary>
    internal bool OpenCycling => flow.Open?.Player.Body.Cycling == true;

    // The ride began by itself at the water's edge: it ends by itself on the far shore
    private bool bikeForTheWater, bikeOnTheWater;

    /// <summary>Whether the bag holds the bike.</summary>
    private bool HasTheBike => ItemDatabase.Get(BikeRules.Item) is { } bike && flow.Bag.GetQuantity(bike) > 0;

    private BikeAsk BikeAskNow() => new(
        MovementHere.Offers(RegionMode.RotomBike),
        flow.Open != null,
        HasTheBike,
        flow.Story.Has(OpenGrants.BikeWaterFlag),
        ScriptRunning,
        partner != null,
        flow.Open?.Player.Body.Mounted == true,
        flow.Open?.Player.Body.Stance ?? OpenStance.Standing);

    /// <summary>Why the player can't get on the bike now.</summary>
    internal BikeRefusal WhyNotBikeNow() => BikeRules.WhyNot(BikeAskNow());

    /// <summary>The Mount key or the Bicycle's use in an open map: on where the rules allow, off on the ground; a refusal on the toast. Returns whether the player changed.</summary>
    internal bool ToggleBike()
    {
        if (flow.Open is not { } field) return false;
        var reason = OpenCycling ? BikeRules.WhyNotOff(field.Player.Body.Stance) : WhyNotBikeNow();
        if (reason != BikeRefusal.None)
        {
            flow.Toast.Show(Text.Of($"bike.refused.{reason}"));
            AudioManager.PlaySound("error");
            return false;
        }
        if (OpenCycling) GetOffTheBike();
        else GetOnTheBike(field);
        return true;
    }

    private void GetOnTheBike(OpenField field)
    {
        field.Player.Body.GetOnTheBike();
        bikeForTheWater = bikeOnTheWater = false;
        // A Pokémon following the player goes back into its ball, as for the mount (plan 30, "Followers")
        field.Follower = null;
        AudioManager.PlaySound("bike_bell");
    }

    /// <summary>The player off the bike, wherever the body is (the key's, a fade's, a script's), and whoever follows out again behind them.</summary>
    private void GetOffTheBike()
    {
        bikeForTheWater = bikeOnTheWater = false;
        if (flow.Open is not { } field || !field.Player.Body.Cycling) return;
        field.Player.Body.GetOffTheBike();
        field.Follower = OpenFollowerNow(field);
    }

    /// <summary>The bike's frame, before the ticks: whose the swim is, and (with a window) the bike's model asked for ahead, so no frame is the first to want it.</summary>
    private void KeepTheBike(OpenField field)
    {
        bool here = MovementHere.Offers(RegionMode.RotomBike);
        field.Player.SwimOnTheBikeOnly = here;
        if (here && !IsHeadless && HasTheBike) Graphics.OpenWorld.RotomBikeArt.TryGet();
    }

    /// <summary>
    /// After the frame's ticks: a walker stopped at deep water with the kit fitted is put on the bike (told once on the
    /// toast), and a ride the water began ends on the far shore.
    /// </summary>
    private void TakeTheBikeOverTheWater(OpenField field)
    {
        var body = field.Player.Body;
        if (body.Cycling)
        {
            if (!bikeForTheWater) return;
            if (body.Stance == OpenStance.Swimming) bikeOnTheWater = true;
            // (off only once the feet stand clear of the water: at the edge the body stands and swims by turns)
            else if (bikeOnTheWater && body.Stance == OpenStance.Standing && OutOfTheWater(field)) GetOffTheBike();
            return;
        }
        // (a walker already swimming, a fade or a script having taken them off in the middle of the water, is put back on)
        if (!body.StoppedAtWater && body.Stance != OpenStance.Swimming || !BikeRules.RidesOntoTheWater(BikeAskNow())) return;
        GetOnTheBike(field);
        bikeForTheWater = true;
        flow.Toast.Show(Text.Of("bike.onTheWater"));
    }

    /// <summary>Whether the feet stand over no water, or over water no deeper than a step: a ride the water began ends there.</summary>
    private static bool OutOfTheWater(OpenField field)
    {
        var feet = field.Player.Pos;
        return field.Map.Ground.WaterAt(feet.MetresX, feet.MetresZ) is not { } surface || surface - feet.MetresY < OpenBody.StepUp;
    }

    /// <summary>Whether a save taken up in an open map may wake on the bike: the mode offered and a bike in the bag.</summary>
    private bool MayWakeCycling() => MovementHere.Offers(RegionMode.RotomBike) && HasTheBike;

    /// <summary>
    /// A save past Route 5 from before the bike was given in Galar (or one whose bike was fitted for the water with no bike
    /// in the bag, as GL5 left it) is handed the Bicycle as it loads, with no story version: the bay's water is the bike's.
    /// </summary>
    private void OweTheBike()
    {
        if (flow.Story.Has(GalarBikeFlag) || HasTheBike || ItemDatabase.Get(BikeRules.Item) is not { } bike) return;
        if (!flow.Story.Has(OpenGrants.BikeWaterFlag) && flow.Story.Var("VAR_GALAR_STORY") < 20) return;
        flow.Bag.AddItem(bike, 1);
        flow.Story.Set(GalarBikeFlag);
    }

    /// <summary>The flag Route 5's League staffer sets as she hands the challenger the bike.</summary>
    internal const string GalarBikeFlag = "FLAG_GALAR_GOT_BIKE";

    internal sealed partial class Driver
    {
        /// <summary>Whether the player rides the Rotom Bike in the open map.</summary>
        public bool OpenCycling => game.OpenCycling;

        /// <summary>Why the player can't get on the bike now.</summary>
        public BikeRefusal WhyNotBike => game.WhyNotBikeNow();

        /// <summary>The Mount key pressed in Galar: on the bike or off, or told why not.</summary>
        public bool ToggleBike() => game.ToggleBike();

        /// <summary>What the last frame drew of the bike and its rider, or null on foot.</summary>
        public string? BikeTold => game.OpenCycling ? game.openBikeTold : null;

        /// <summary>Whether the last frame drew the bike.</summary>
        public bool BikeDrawn => game.openRenderer?.BikeDrawn == true;
    }
}
