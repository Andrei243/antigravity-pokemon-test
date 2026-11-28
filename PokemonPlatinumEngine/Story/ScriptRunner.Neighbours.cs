using System.Collections.Generic;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Story;

/// <summary>
/// The command of plan 43 · LF8: <c>neighbour</c>, said of the neighbour the script was started with, in their home
/// (<see cref="Neighbours"/>). <c>greet</c>, <c>beaten</c> and <c>again</c> say their lines under their name;
/// <c>taken</c> is 1 when their flag has been taken today (and for someone who is no neighbour); <c>battle</c> fights
/// them, a loss costing nothing, RESULT 1 won and 0 lost; <c>take</c> takes their flag, once a day, RESULT the home's new
/// rank where the flag raised it and 0 otherwise, with <c>{thing}</c> their name and <c>{price}</c> the pieces the home
/// holds now.
/// </summary>
public sealed partial class ScriptRunner
{
    private void NeighbourCommand(Instruction i)
    {
        var neighbour = host.NeighbourOf(Subject);
        var flags = host.HomeFlags;
        int day = ApricornBox.DayOf(GameClock.Today);
        switch (i.Name)
        {
            case "greet" or "beaten" or "again":
            {
                if (neighbour == null) break;
                string line = i.Name, who = neighbour.Person.Id;
                host.Say(neighbour.Person.Name, new List<string> { Text.Of($"neighbourLines.{line}.{who}") });
                break;
            }
            case "taken":
                Result = neighbour == null || flags == null || flags.TakenOn(neighbour, day) ? 1 : 0;
                break;
            case "battle":
            {
                if (neighbour == null || Subject?.TrainerData == null)
                {
                    Result = 0;
                    break;
                }
                if (NoPokemonToBattle()) break;
                // A neighbour battled again after a loss brings the team whole
                Subject.TrainerData.Party.HealAll();
                host.Battle(Subject, null, null, mayLose: true, first: false);
                afterBusy = () => AfterBattle(mayLose: true);
                break;
            }
            case "take":
            {
                Result = 0;
                if (neighbour == null || flags == null) break;
                int before = flags.Rank;
                if (!flags.Take(neighbour, day)) break;
                lastThing = neighbour.Person.Name;
                lastPrice = flags.Pieces;
                host.NeighbourFlagTaken();
                if (flags.Rank > before) Result = flags.Rank;
                break;
            }
        }
    }
}
