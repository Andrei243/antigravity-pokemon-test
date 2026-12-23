using System;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Paldea's mount in an open map (plan 30 · FM12, built as plan 34 · PD2; rulings, "The mount on the open world"): the
/// Mount key gets on and off where <see cref="MountRules.WhyNot"/> lets it, the story's powers are handed to the body
/// while it is mounted, a follower goes into its ball, and every fade over an open field and every script that begins
/// in one takes the player off. No region's file lists <c>Mount</c> today, so nothing here happens in a game of today.
/// </summary>
public partial class GameEngine
{
    /// <summary>Whether the player rides the mount (in an open map; never on the grid).</summary>
    internal bool OpenMounted => flow.Open?.Player.Body.Mounted == true;

    /// <summary>Why the player can't get on now (plan 30 · FM12).</summary>
    internal MountRefusal WhyNotMountNow() => MountRules.WhyNot(new MountAsk(
        MovementHere.Offers(RegionMode.Mount),
        flow.Open != null,
        MountHere(),
        ScriptRunning,
        partner != null,
        flow.Open?.Player.Body.Stance ?? OpenStance.Standing));

    /// <summary>
    /// The Mount key: on where the rules allow, off where the body stands on the ground; a refusal is told on the toast.
    /// Returns whether the player changed.
    /// </summary>
    internal bool ToggleMount()
    {
        if (flow.Open is not { } field) return false;
        var reason = OpenMounted ? MountRules.WhyNotOff(field.Player.Body.Stance) : WhyNotMountNow();
        if (reason != MountRefusal.None)
        {
            flow.Toast.Show(Text.Of($"mount.refused.{reason}"));
            return false;
        }
        if (OpenMounted) GetOffTheMount();
        else GetOnTheMount(field);
        return true;
    }

    private void GetOnTheMount(OpenField field)
    {
        field.Player.Body.Mount();
        field.Player.RideGrants = MountRules.Grants(flow.Story, MountHere());
        // A Pokémon following the player goes back into its ball (plan 30, "Followers")
        field.Follower = null;
    }

    /// <summary>The player off the mount, wherever the body is (a fade's, a script's, the key's), and whoever follows out again behind them.</summary>
    private void GetOffTheMount()
    {
        if (flow.Open is not { } field || !field.Player.Body.Mounted) return;
        field.Player.Body.Dismount();
        field.Follower = OpenFollowerNow(field);
    }

    /// <summary>The mount's frame: the powers the story has granted handed to the body, before its ticks.</summary>
    private void KeepTheMountsPowers(OpenField field) =>
        field.Player.RideGrants = field.Player.Body.Mounted ? MountRules.Grants(flow.Story, MountHere()) : MovementGrants.None;

    /// <summary>A fade's midpoint over an open field takes the player off the mount first (plan 30 · FM12: battles, doors, warps, crossings).</summary>
    private Action? OffTheMountBehind(Action? onMidpoint)
    {
        if (OpenCycling)
        {
            // A fade takes the player off the bike too, behind it
            var then = onMidpoint;
            onMidpoint = () => { GetOffTheBike(); then?.Invoke(); };
        }
        if (!OpenMounted) return onMidpoint;
        return () =>
        {
            // A battle met on the water (plan 32 · OW7's water zones): the mount is got back on as the field is back
            mountLeftAfloat = flow.Open?.Player.Body.Stance == OpenStance.Swimming;
            GetOffTheMount();
            // No dismount is played behind the fade, and the camera is on foot at once (plan 30 · FM13)
            openMount.Reset();
            openMountAsked = 0;
            openCamera.OffTheMount();
            onMidpoint?.Invoke();
        };
    }

    // A fade took the player off the mount in the middle of the water
    private bool mountLeftAfloat;

    /// <summary>
    /// After the frame's ticks: a player a fade took off the mount in the middle of the water, still afloat there, is back
    /// on it (as the bike's rider is: on foot they could neither mount nor get out of the biters' way); ashore, it is
    /// forgotten.
    /// </summary>
    private void BackOnTheMountAfloat(OpenField field)
    {
        if (!mountLeftAfloat || ScriptRunning) return;
        mountLeftAfloat = false;
        if (field.Player.Body is { Stance: OpenStance.Swimming, Mounted: false } && partner == null && MayWakeMounted()
            && (MountRules.Grants(flow.Story, MountHere()) & MovementGrants.Swim) != 0)
            GetOnTheMount(field);
    }

    /// <summary>Whether a save taken up in an open map may wake mounted: the movement in force lists the mount and one is had.</summary>
    private bool MayWakeMounted() =>
        MovementHere.Offers(RegionMode.Mount) && MountRules.SpeciesOf(MountHere()) != null;

    /// <summary>The mount had where the player is (plan 46 · CP21): the pony in Carpathia once lent, the story's variable elsewhere.</summary>
    internal int MountHere() => MountRules.MountIn(flow.Story, FieldRegion.Id);

    /// <summary>
    /// The region of the field the player stands in: an open map's own region (no region's list of grid maps names an
    /// open map), and otherwise <see cref="Here"/>. The grid map the player came from is no answer on an open map
    /// (plan 46 · CP21: the pony was never had on Carpathia's open map, nor the mount offered to a game placed there).
    /// </summary>
    internal Region FieldRegion =>
        flow.Open is { } open && OpenRegions.MapNames.TryGetValue(open.Map.Name, out var id) && RegionDatabase.Get(id) is { } region ? region : Here;

    internal sealed partial class Driver
    {
        /// <summary>Whether the player rides the mount in the open map (plan 30 · FM12).</summary>
        public bool OpenMounted => game.OpenMounted;

        /// <summary>Why the player can't get on now (plan 30 · FM12).</summary>
        public MountRefusal WhyNotMount => game.WhyNotMountNow();

        /// <summary>The Mount key pressed: on or off, or told why not.</summary>
        public bool ToggleMount() => game.ToggleMount();
    }
}
