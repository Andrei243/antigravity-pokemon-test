using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>What the gauge is spent on with a move told (plan 49's decision 9): nothing, a Mega Evolution before it, or the move at full force.</summary>
public enum LivePower { None, Mega, Force }

/// <summary>
/// A side's Mega gauge in a battle on the clock (plan 49 · LB5, decision 9; <c>docs/mechanics/rulings.md</c>, "The Mega
/// gauge"): moves that land fill it, a Mega Evolution takes all of it and lasts while it drains, and a mastered move told
/// at full force takes a share. It is the trainer's and not a Pokémon's, and lasts the battle. The numbers are
/// <see cref="LiveNumbers"/>'.
/// </summary>
public sealed class LiveGauge
{
    /// <summary>How much there is, from nought to <see cref="LiveNumbers.GaugeFull"/>.</summary>
    public int Filled { get; private set; }

    /// <summary>Whoever of its trainer's is Mega Evolved now, out or called back; null for nobody.</summary>
    public Pokemon? Mega { get; internal set; }

    public bool IsFull => Filled >= LiveNumbers.GaugeFull;

    /// <summary>From nought to one, for whoever draws it.</summary>
    public float Share => Filled / (float)LiveNumbers.GaugeFull;

    /// <summary>A move of its side's has landed. While one of theirs is Mega Evolved it only drains, or the Mega would never end.</summary>
    internal void Fill(int by)
    {
        if (Mega == null) Filled = Math.Min(LiveNumbers.GaugeFull, Filled + by);
    }

    internal void Take(int much) => Filled = Math.Max(0, Filled - much);
}

// The Mega gauge of a battle on the clock (plan 49 · LB5): who has one, what fills it and what it is spent on
public sealed partial class LiveBattle
{
    private readonly LiveGauge?[] gauges = new LiveGauge?[2];

    /// <summary>A side's gauge; null where it has none (<see cref="BattleCore.LiveHasAGauge"/>).</summary>
    public LiveGauge? GaugeOf(Place place) => gauges[(int)place.Side];

    /// <summary>What the player's next move is told to take from the gauge, chosen ahead of it (<see cref="LiveInput.Gauge"/>).</summary>
    public LivePower Armed { get; private set; }

    /// <summary>Whether the Pokémon in a place could Mega Evolve with a move told now: its trainer's gauge full, and nothing in the rules against it.</summary>
    public bool MayMegaEvolve(Place place) =>
        GaugeOf(place) is { IsFull: true, Mega: null } && Core.At(place).IsActive && Core.WhyNotMega(Core.At(place)) == null;

    /// <summary>Whether a move of the Pokémon in a place could be told at full force now: mastered, with enough in the gauge, and a move that force makes more of.</summary>
    public bool MayForce(Place place, Move move) =>
        move.Mastered && GaugeOf(place) is { } gauge && gauge.Filled >= LiveNumbers.GaugeOfAForce && Core.At(place).IsActive && Core.LiveForceTells(move);

    /// <summary>What could be armed for the player's next move, in the order the button goes through it.</summary>
    public IEnumerable<LivePower> CouldArm()
    {
        if (MayMegaEvolve(Mine)) yield return LivePower.Mega;
        if (Core.At(Mine) is { IsActive: true, Pokemon: { } p } && p.Moves.Any(m => MayForce(Mine, m))) yield return LivePower.Force;
    }

    /// <summary>The button: on to the next thing the gauge can do, and past the last to nothing.</summary>
    private void Arm(LiveInput input)
    {
        var could = CouldArm().ToList();
        if (!could.Contains(Armed)) Armed = LivePower.None;
        if (input.Gauge) Armed = could.ElementAtOrDefault(Armed == LivePower.None ? 0 : could.IndexOf(Armed) + 1);
    }

    /// <summary>What a move just told takes from its side's gauge, by what was armed for it: whoever Mega Evolves does so here, before the move's shape is laid.</summary>
    /// <returns>What it came to; null when the Pokémon that told it stands there no more.</returns>
    private LivePower? Spend(Place place, Pokemon user, Move move, LivePower wanted)
    {
        if (wanted == LivePower.Force && MayForce(place, move))
        {
            if (place == Mine) Armed = LivePower.None;
            Core.LiveForce(place);
            return LivePower.Force;
        }
        if (wanted != LivePower.Mega || !MayMegaEvolve(place)) return LivePower.None;
        if (place == Mine) Armed = LivePower.None;
        GaugeOf(place)!.Mega = user;
        Core.LiveMegaEvolve(place);
        BodyOf(place).Radius = RadiusOf(user);
        // (its new ability acts as it comes in, which may have ended the battle or its own stay)
        SeeWhatBecame();
        return IsOver || Core.At(place).Pokemon != user || !Core.At(place).IsActive ? null : LivePower.Mega;
    }

    /// <summary>A move has landed: at full force it is paid for by what it gave, and any other fills the gauge by whether it was a blow.</summary>
    private void Pay(LiveAct act, LiveGave gave, bool forced, bool lengthened)
    {
        if (GaugeOf(act.Who) is not { } gauge) return;
        // An attack is spent as it lands, on somebody or on the bare ground; one that gives something only where it gave something longer
        if (forced)
        {
            if (act.Move.Category != Data.MoveCategory.Status || lengthened) gauge.Take(LiveNumbers.GaugeOfAForce);
            return;
        }
        if (gave != LiveGave.Nothing) gauge.Fill(gave == LiveGave.ABlow ? LiveNumbers.GaugeByABlow : LiveNumbers.GaugeByAGift);
    }

    /// <summary>
    /// A tick of the gauges: a Mega's drains while it is out and stands still while it is in its ball, and with nothing left
    /// it is itself again; one that has fallen and left is itself too, so that a Revive brings no Mega back.
    /// </summary>
    private void DrainTheGauges()
    {
        foreach (var place in new[] { Mine, Foe })
        {
            if (GaugeOf(place) is not { Mega: { } mega } gauge) continue;
            var b = Core.At(place);
            if (b.Pokemon == mega && b.IsActive)
            {
                gauge.Take(1);
                if (gauge.Filled > 0) continue;
                Core.LiveMegaOver(place);
                BodyOf(place).Radius = RadiusOf(mega);
                gauge.Mega = null;
            }
            else if (mega.IsFainted && b.Pokemon != mega)
            {
                Core.LiveMegaForgotten(mega);
                gauge.Mega = null;
            }
        }
    }

    /// <summary>What a move at full force has just brought up that lasts goes on a quarter longer: its first count waits that much more.</summary>
    private bool Lengthen(Dictionary<(Timed, Place), (int At, object? Whose, int Count)> before)
    {
        KeepTheTimers();
        bool any = false;
        foreach (var (key, now) in timers.ToList())
        {
            if (!LiveTimes.Lasts(key.Item1) || before.TryGetValue(key, out var was) && was.At == now.At) continue;
            timers[key] = now with { At = now.At + Times.Of(key.Item1) * now.Count * LiveNumbers.ForceLasts / 100 };
            any = true;
        }
        return any;
    }
}
