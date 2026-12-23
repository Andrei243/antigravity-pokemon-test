using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Story;

/// <summary>
/// The script's <c>adventure</c> (plan 33 · GL9, its second session; <c>docs/scripts.md</c>, "Dynamax Adventures"): the Max Lair's
/// way down (<see cref="DynamaxAdventure"/>), played by one script from the desk to the haul. An adventure lives as long as its
/// script does and is never saved: a game closed on the way down wakes before the desk with nothing changed.
/// </summary>
public sealed partial class ScriptRunner
{
    /// <summary>What the commands write for the lines to say with <c>{species:…}</c>: the legend at the bottom, the three offered, the boss in the den and the one of the haul asked about.</summary>
    public const string LairLegendVariable = "VAR_GALAR_LAIR_LEGEND", LairOfferVariable = "VAR_GALAR_LAIR_OFFER_", LairBossVariable = "VAR_GALAR_LAIR_BOSS", LairHaulVariable = "VAR_GALAR_LAIR_HAUL";

    /// <summary>The adventures begun, the Dynite Ore held.</summary>
    public const string LairBegunVariable = "VAR_GALAR_LAIR_BEGUN", DyniteVariable = "VAR_GALAR_DYNITE";

    private DynamaxAdventure? adventure;
    // The place in the haul the last `adventure haul` named
    private int haulAt;

    private static int NumberOf(string species) => PokemonDatabase.Get(species)?.DexNumber ?? 0;

    /// <summary>
    /// <c>legend</c> names the legend asleep today; <c>begin</c> (with <c>peonia</c> beside the player) starts a way down and names
    /// the three offered; <c>take N</c> takes one along; <c>next</c> comes to the next choice (RESULT 2 two dens, whose types
    /// are <c>{lair:1}</c> and <c>{lair:2}</c>, 1 the legend's alone, 0 where the way is over); <c>enter N</c> chooses a den and
    /// names its boss; <c>fight</c> is its raid (RESULT 1 won, 0 lost); <c>swap</c> trades the one in hand for the one just
    /// caught; <c>rest</c> gives half its HP back; <c>ore</c> hands over the Dynite Ore earned (RESULT); <c>haul</c> names the one
    /// caught last and then the one before it, each time it's asked (RESULT 0 when there's no more); <c>keep</c> gives the one
    /// named; <c>end</c> puts the adventure away.
    /// </summary>
    private void AdventureCommand(Instruction i)
    {
        var story = host.Story;
        if (i.Name is not ("legend" or "begin" or "end") && adventure == null) throw Wrong(i, "no adventure has been begun");
        switch (i.Name)
        {
            case "legend":
                story.SetVar(LairLegendVariable, NumberOf(DynamaxAdventure.LegendToday(host.DayNumber, story.Var(LairBegunVariable), story.Has)));
                break;
            case "begin":
            {
                string legend = DynamaxAdventure.LegendToday(host.DayNumber, story.Var(LairBegunVariable), story.Has);
                story.SetVar(LairLegendVariable, NumberOf(legend));
                adventure = new DynamaxAdventure(legend, host.Chance, withPeonia: i.Option);
                haulAt = 0;
                for (int n = 0; n < adventure.Offered.Count; n++) story.SetVar(LairOfferVariable + (n + 1), NumberOf(adventure.Offered[n]));
                break;
            }
            case "take":
                adventure!.Take(i.Number - 1);
                story.SetVar(LairBegunVariable, story.Var(LairBegunVariable) + 1);
                break;
            case "next":
                Result = adventure!.GoOn() ? adventure.Ways.Count : 0;
                break;
            case "enter":
                adventure!.Enter(i.Number - 1);
                story.SetVar(LairBossVariable, NumberOf(adventure.Boss!.Species.Name));
                break;
            case "fight":
                host.AdventureBattle(adventure!.Team!, adventure.Boss!, adventure.Terms);
                afterBusy = () =>
                {
                    bool won = host.Outcome is BattleOutcome.Won or BattleOutcome.Caught;
                    adventure.Fought(won);
                    lastOutcome = won ? BattleOutcome.Won : BattleOutcome.Lost;
                    Result = won ? 1 : 0;
                };
                break;
            case "swap":
                adventure!.Swap();
                break;
            case "rest":
                adventure!.Rest();
                break;
            case "ore":
                Result = lastNumber = adventure!.Ore;
                story.SetVar(DyniteVariable, story.Var(DyniteVariable) + adventure.Ore);
                break;
            case "haul":
                haulAt++;
                Result = haulAt <= adventure!.Haul.Count ? 1 : 0;
                if (Result == 1) story.SetVar(LairHaulVariable, NumberOf(adventure.Haul[^haulAt].Species.Name));
                break;
            case "keep":
            {
                if (haulAt < 1 || haulAt > adventure!.Haul.Count) throw Wrong(i, "nothing of the haul has been named");
                var kept = adventure.Haul[^haulAt];
                if (kept.Species.Name == adventure.Legend) story.Set(DynamaxAdventure.LegendFlag(adventure.Legend));
                host.GivePokemon(kept);
                break;
            }
            case "end":
                adventure = null;
                break;
        }
    }

    /// <summary>The type of a den of the choice come to, in the language chosen (<c>{lair:1}</c>, <c>{lair:2}</c>).</summary>
    private string LairType(int way) => adventure is { Ways.Count: > 0 } a && way >= 1 && way <= a.Ways.Count ? Words.Type(a.TypeOf(way - 1)) : "";
}
