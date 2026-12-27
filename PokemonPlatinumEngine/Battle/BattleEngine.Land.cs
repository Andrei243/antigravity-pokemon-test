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
    internal Func<IReadOnlyList<BattleEvent>, float>? MoveLead { get; set; }

    /// <summary>What is left until the blow of a move under way lands, seconds.</summary>
    private float untilTheBlow;

    /// <summary>
    /// How long the lines must still wait for a body on its way (nought for none, as on every stage): a line read before then
    /// goes on by itself once the blow has landed, as one read during a growth does (<see cref="GrowthHold"/>).
    /// </summary>
    internal float MoveHold => MathF.Max(0f, untilTheBlow);

    private float LeadOf(Said said) =>
        MoveLead is { } lead && Scene && said.Shows.Any(e => e is MoveShown) ? Math.Max(0f, lead(said.Shows)) : 0f;

    /// <summary>A line whose user is on its way: its effect after the lead, what lands with it that much later.</summary>
    private void ShowAfter(float lead, Said said, Action show)
    {
        After(lead, show);
        foreach (var landing in said.OnImpact) After(lead + ImpactDelay, () => Show(landing));
        // (a hair more, so that whatever lands has landed before the next line is asked for)
        untilTheBlow = lead + ImpactDelay + 0.03f;
    }
}
