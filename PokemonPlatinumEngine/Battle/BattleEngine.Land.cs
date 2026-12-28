using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;

namespace PokemonPlatinumEngine.Battle;

/// <summary>
/// The lead a move has in a battle on the land (plan 50 · IP4; rulings, "Battles on the land"): its user really goes to its
/// foe there, so the line that tells of the move waits for the body. The line stands in the box as ever; what it shows
/// and what lands with it come that much later, together. The rules, the log and the order of everything are the same; on
/// a stage, with the scene off and in every battle nobody hands a <see cref="MoveLead"/>, nothing waits and nothing here is run.
/// </summary>
public partial class BattleEngine
{
    /// <summary>
    /// Asked as the line of a move appears, with everything the line shows: how long its effect waits, seconds. The picture
    /// sets its user off as it is asked. It must be worked out from the battle and the place alone, never from a frame.
    /// </summary>
    internal Func<IReadOnlyList<BattleEvent>, MoveLeadTime>? MoveLead { get; set; }

    /// <summary>How many times the move whose lead is being asked strikes its target: a Fury Attack's four are four blows of its user's (plan 50 · IP5).</summary>
    internal int BlowsLanding { get; private set; } = 1;

    /// <summary>What is left until the blow of a move under way lands, seconds.</summary>
    private float untilTheBlow;

    /// <summary>
    /// How long the lines must still wait for a body on its way (nought for none, as on every stage): a line read before then
    /// goes on by itself once the blow has landed, as one read during a growth does (<see cref="GrowthHold"/>).
    /// </summary>
    internal float MoveHold => MathF.Max(0f, untilTheBlow);

    private MoveLeadTime LeadOf(Said said)
    {
        if (MoveLead is not { } lead || !Scene || said.Shows.OfType<MoveShown>().FirstOrDefault() is not { } move) return 0f;
        BlowsLanding = Math.Max(1, said.OnImpact.Count(e => e is Struck hit && hit.Place == move.To));
        var (seconds, between) = lead(said.Shows);
        return new MoveLeadTime(Math.Max(0f, seconds), Math.Max(0f, between));
    }

    /// <summary>A line whose user is on its way: its effect after the lead, what lands with it that much later.</summary>
    private void ShowAfter(MoveLeadTime lead, Said said, Action show)
    {
        After(lead.Seconds, show);
        // Several blows land one after another, each with its own share of the damage and its sound; what else the line
        // brings comes with the last of them
        int blow = 0, blows = said.OnImpact.Count(e => e is Struck);
        var sound = said.OnImpact.OfType<HitSounded>().FirstOrDefault();
        foreach (var landing in said.OnImpact)
        {
            float at = lead.Seconds + ImpactDelay;
            if (lead.Between > 0f && blows > 1)
            {
                if (landing is Struck)
                {
                    at += blow * lead.Between;
                    if (blow++ > 0 && sound != null) After(at, () => Show(sound));
                }
                else if (landing is not HitSounded) at += (blows - 1) * lead.Between;
            }
            After(at, () => Show(landing));
        }
        // (a hair more, so that whatever lands has landed before the next line is asked for)
        untilTheBlow = lead.Seconds + ImpactDelay + (lead.Between > 0f ? (Math.Max(1, blows) - 1) * lead.Between : 0f) + 0.03f;
    }
}

/// <summary>What whoever plays a move's bodies answers: how long its line's effect waits, and how long there is from one of its blows to the next, seconds.</summary>
internal readonly record struct MoveLeadTime(float Seconds, float Between = 0f)
{
    public static implicit operator MoveLeadTime(float seconds) => new(seconds);
}
