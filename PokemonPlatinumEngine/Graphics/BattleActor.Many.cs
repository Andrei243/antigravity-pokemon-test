using System;
using PokemonPlatinumEngine.Battle;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>The bodies of two among several (plan 50 · IP12): a move aimed at more than one is its user's act toward the first of them, and the others are struck by it where they stand.</summary>
internal sealed partial class BattleActor
{
    private readonly BodyAct?[] echoes = new BodyAct?[2];

    /// <summary>The act whose effect is played at this pair's target though its user acts in another pair: the same move, in this pair's own line.</summary>
    public BodyAct? EchoOf(BattleSide side, float time) => echoes[I(side)] is { } act && time >= act.Start && time < act.Home ? act : null;

    /// <summary>When a side's body began what it is in the middle of, an act of its own or a blow it was dealt; less than nought for nothing.</summary>
    public float StirredAt(BattleSide side, float time) =>
        ActOf(side, time) is { } act ? act.Start : BlowOn(side, time) is { } blow ? blow.At : -1f;

    public bool IsBusy(BattleSide side, float time) => StirredAt(side, time) >= 0f;

    /// <summary>Until when a side's body is busy, as <see cref="Begin"/> waits for it.</summary>
    public float BusyUntil(BattleSide side) =>
        MathF.Max(acts[I(side)]?.Home ?? float.MinValue, struck[I(side)] is { } hurt ? hurt.Last + GiveWay * 0.7f : float.MinValue);

    /// <summary>
    /// A move aimed at several lands on this pair's target too, at the moment it lands on the first: struck as it would be alone,
    /// and the land under it answers. What comes over the whole field (a wave, a tremor, a wind) came with the first.
    /// </summary>
    public void Echoes(BodyAct first, bool lands, bool doll)
    {
        var (me, foe) = (sizes[I(first.Side)], sizes[I(Other(first.Side))]);
        var act = new BodyAct
        {
            Side = first.Side, Move = first.Move, Type = first.Type, Way = first.Way, Call = first.Call, Thrown = first.Thrown, Start = first.Start, Blow = first.Blow, Home = first.Home, Lands = lands,
            Under = first.Under, Above = first.Above, Dark = first.Dark, Dances = first.Dances, Seed = first.Seed + 31, Limb = first.Limb, Stage = first.Stage, Blows = first.Blows, Between = first.Between,
            Holds = first.Holds, Toss = first.Toss, Contact = MathF.Max(0.6f, frame.Length - foe.HalfWidth * 0.8f - MathF.Min(me.Reach, me.Tall) * 0.7f)
        };
        echoes[I(first.Side)] = act;
        var other = Other(first.Side);
        if (lands && !doll)
        {
            struckBefore[I(other)] = struck[I(other)];
            struck[I(other)] = AsStaged(BlowOf(act, me, foe) with { Blows = act.Blows, Between = act.Between, Held = act.Holds, Over = act.Stage is { Tosses: true }, Sinks = act.Stage?.Sinks ?? 0f }, act.Stage)
                with { Batters = act.Stage?.Batters ?? 0f };
        }
        // (its user's own feet, its charge and what passes over the field are the first's)
        if (act.Way is ActWay.Throw or ActWay.Shoot) touch?.Acted(act, HomeOf(act.Side), HomeOf(other), Toward(act.Side), Across(act.Side), me, foe);
        else if (lands) touch?.StruckToo(HomeOf(other), foe, act.Blow, act.Seed);
    }

    /// <summary>Whether what is played at this pair's target comes over the whole field at once, and was drawn with the first's.</summary>
    public static bool Passes(BodyAct echo) => echo.Way == ActWay.Call || echo.Stage is { Across: true } or { Whole: true };
}
