using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.Contest;

namespace PokemonPlatinumEngine.Story;

/// <summary>
/// The commands of plan 21 · H11: <c>appeals</c>, Hoenn's contests (<see cref="AppealRound"/>), and <c>pokeblock</c>, the
/// Berry Blender and the Pokéblock Case (<see cref="Pokeblocks"/>), on the lines of Emerald's scripts they stand for
/// (<c>data/scripts/contest_hall.inc</c>, <c>LilycoveCity_ContestLobby</c>, <c>data/scripts/berry_blender.inc</c>).
/// </summary>
public sealed partial class ScriptRunner
{
    private AppealRank appealRank = AppealRank.Normal;
    private ContestStat appealCategory = ContestStat.Cool;
    private string lastWinner = "", lastWinnerMon = "", lastTaste = "", lastFeeder = "";

    /// <summary>
    /// <c>rank</c> and <c>category</c> set what is entered; <c>check</c> asks whether the Pokémon chosen (the slot in
    /// RESULT, as <c>choosepokemon</c> leaves it) may enter (<c>GetContestEntryEligibility</c>: 0 it may, 1 none was chosen,
    /// 2 an Egg or fainted, 3 it lacks the ribbon of the rank before, 4 it may, having won this rank already);
    /// <c>enter</c> holds the contest for the Pokémon checked, the script waiting for it, and RESULT is the player's place,
    /// 0 for the winner (a win at the Master Rank sets <c>FLAG_HOENN_CONTEST_MASTER_&lt;QUALITY&gt;</c>); <c>ribbon</c> asks
    /// what that win gave (RESULT 1 with a ribbon the Pokémon hadn't, <c>{ribbon}</c>), <c>prize</c> whether a Luxury Ball
    /// is due (a Master Rank winner of a rank it had won; RESULT 1; the script gives it), <c>painter</c> whether the
    /// painter comes (a Master Rank win of 800 points or more); <c>hang</c> takes the painting to the museum (RESULT 1
    /// when the Artist Ribbon was given with it, <c>{ribbon}</c>); <c>records</c> counts the contests entered or won;
    /// <c>winner</c> asks the Contest Hall's wall for the winner at a place (1 to 6, the newest first): RESULT 1 when one
    /// hangs there, <c>{wall}</c> and <c>{wallmon}</c> name the trainer and the Pokémon; <c>painting</c>, <c>paintings</c>
    /// and <c>view</c> ask the museum's gallery (part b). <c>{contestant}</c> names the
    /// Pokémon entered.
    /// </summary>
    private void Appeals(Instruction i)
    {
        switch (i.Name)
        {
            case "rank":
                appealRank = Enum.Parse<AppealRank>(i.Other, ignoreCase: true);
                break;
            case "category":
                appealCategory = Enum.Parse<ContestStat>(i.Other, ignoreCase: true);
                break;
            case "check":
            {
                int slot = Result;
                contestSlot = -1;
                if (slot < 0 || slot >= host.Party.Count)
                {
                    Result = 1;
                    break;
                }
                Result = HoennContestRules.Check(host.Party.Members[slot], appealCategory, appealRank) switch
                {
                    AppealEntry.Equal => 0,
                    AppealEntry.Above => 4,
                    AppealEntry.TooLow => 3,
                    _ => 2
                };
                if (Result is 0 or 4) contestSlot = slot;
                break;
            }
            case "enter":
            {
                if (contestSlot < 0 || contestSlot >= host.Party.Count) throw Wrong(i, "no Pokémon has been checked for the contest (appeals check)");
                var category = appealCategory;
                var rank = appealRank;
                host.HoldAppeals(contestSlot, category, rank);
                afterBusy = () =>
                {
                    Result = host.AppealOutcome?.Placement ?? 0;
                    if (host.AppealOutcome is { Won: true, Rank: AppealRank.Master }) host.Story.Set(HoennContestRules.MasterFlag(category));
                };
                break;
            }
            case "ribbon":
                Result = host.AppealOutcome?.Ribbon != null ? 1 : 0;
                if (host.AppealOutcome?.Ribbon is { } ribbon) lastRibbon = RibbonDatabase.ShownName(ribbon);
                break;
            case "prize":
                Result = host.AppealOutcome is { GaveLuxuryBall: true } ? 1 : 0;
                break;
            case "painter":
                Result = host.AppealOutcome is { PaintingOffered: true } ? 1 : 0;
                break;
            case "hang":
            {
                Result = 0;
                if (host.AppealOutcome is not { PaintingOffered: true } outcome || contestSlot < 0 || contestSlot >= host.Party.Count) break;
                var pokemon = host.Party.Members[contestSlot];
                host.HoennContests.HangInMuseum(HoennContestRules.PaintingOf(outcome, pokemon, host.PlayerName));
                host.Story.Set(HoennContestRules.PaintingFlag(outcome.Category));
                if (HoennContestRules.GivesArtistRibbon(pokemon) && RibbonRules.Give(pokemon, HoennContestRules.ArtistRibbon))
                {
                    lastRibbon = RibbonDatabase.ShownName(HoennContestRules.ArtistRibbon);
                    Result = 1;
                }
                break;
            }
            // The Lilycove Museum's gallery (plan 21 · H11, part b): the painting of a quality, if one hangs (RESULT 1; {wall}
            // and {wallmon} name the trainer and the Pokémon), how many of the five hang, and one looked at
            case "painting":
            {
                var painting = host.HoennContests.Museum[(int)Enum.Parse<ContestStat>(i.Other, ignoreCase: true)];
                Result = painting != null ? 1 : 0;
                if (painting == null) break;
                lastWinner = painting.Trainer;
                lastWinnerMon = painting.Nickname.Length > 0 ? painting.Nickname : LocalNames.Species(painting.Species);
                break;
            }
            case "paintings":
                Result = host.HoennContests.MuseumCount;
                break;
            case "view":
                Result = 0;
                if (host.HoennContests.Museum[(int)Enum.Parse<ContestStat>(i.Other, ignoreCase: true)] == null) break;
                Result = 1;
                host.Open(ScriptScreen.ContestPainting, Subject, Enum.Parse<ContestStat>(i.Other, ignoreCase: true).ToString());
                break;
            case "records":
                Result = i.Other == "won" ? host.HoennContests.TotalWon : host.HoennContests.TotalEntered;
                break;
            case "winner":
            {
                int place = int.Parse(i.Other) - 1;
                var hall = host.HoennContests.Hall;
                Result = place < hall.Count ? 1 : 0;
                if (place < hall.Count)
                {
                    lastWinner = hall[place].Trainer;
                    lastWinnerMon = hall[place].Nickname.Length > 0 ? hall[place].Nickname : LocalNames.Species(hall[place].Species);
                }
                break;
            }
        }
    }

    /// <summary>
    /// <c>blend</c> with so many others at the blender: the bag chooses the player's berry, the blender plays and the
    /// script waits (RESULT 1 when a Pokéblock went into the case, 0 when the player backed out or the case was full);
    /// <c>count</c> is how many Pokéblocks the case holds and <c>full</c> is 1 when it can take no more.
    /// </summary>
    /// <summary>The tile one step before the player (<c>GetXYCoordsOneStepInFrontOfPlayer</c>): the feeder they face.</summary>
    private (int X, int Y) FeederTile()
    {
        var (x, y) = host.TileOf(null);
        var (dx, dy) = Overworld.FieldMovement.Delta(host.FacingOf(null));
        return (x + dx, y + dy);
    }

    private void PokeblockOp(Instruction i)
    {
        switch (i.Name)
        {
            case "blend":
                host.BlendPokeblocks(i.Number);
                afterBusy = () => Result = host.PokeblockKept ? 1 : 0;
                break;
            case "count":
                Result = host.PokeblockCase.Count;
                break;
            // Mossdeep's black belt: the colour of Pokéblock the lead's nature likes (RESULT 1 and {taste}), 0 for no taste
            case "taste":
            {
                var lead = host.Party.Members.FirstOrDefault();
                var color = lead == null ? PokeblockColor.None : Pokeblocks.FavouriteOf(lead.Nature);
                Result = color == PokeblockColor.None ? 0 : 1;
                lastTaste = color == PokeblockColor.None ? "" : Pokeblocks.NameOf(color);
                break;
            }
            case "full":
                Result = host.PokeblockCase.IsFull ? 1 : 0;
                break;
            // Hoenn's Safari Zone's feeders (plan 21 · H11, part d; Emerald's GetPokeblockFeederInFront): RESULT 1, with
            // {feeder} its name, when a Pokéblock already lies on the feeder before the player, else 0
            case "feeder":
            {
                var (x, y) = FeederTile();
                int at = host.Safari.Feeders.At(x, y);
                Result = at >= 0 ? 1 : 0;
                lastFeeder = at >= 0 ? host.Safari.Feeders.Slots[at]!.Block.Name : "";
                break;
            }
            // A Pokéblock of the case chosen and set down on that feeder (OpenPokeblockCaseOnFeeder,
            // SafariZoneActivatePokeblockFeeder): RESULT 1 with {feeder} its name, 0 when the player backed out, had none
            // or every one of the zone's ten places is taken
            case "place":
            {
                var listed = host.PokeblockCase.Listed();
                if (listed.Count == 0) { Result = 0; break; }
                var rows = listed.Select(p => Text.Of("scriptLines.pokeblockRow", ("name", p.Block.Name), ("level", p.Block.Level)))
                    .Append(Text.Of("scriptLines.noThanks")).ToList();
                host.Ask(speakerShown, Text.Of("scriptLines.whichPokeblock"), rows, cancel: listed.Count);
                afterBusy = () =>
                {
                    if (host.Answer < 0 || host.Answer >= listed.Count) { Result = 0; return; }
                    var (slot, block) = listed[host.Answer];
                    var (x, y) = FeederTile();
                    if (!host.Safari.Feeders.Place(x, y, block)) { Result = 0; return; }
                    host.PokeblockCase.RemoveAt(slot);
                    lastFeeder = block.Name;
                    Result = 1;
                };
                break;
            }
            // Lilycove's Contest Lady (plan 21 · H12, part n; Models/ContestLady.cs): a Pokéblock of the case chosen and fed
            // to her Pokémon, judged by the condition it trains for (RESULT 0 backed out, 1 not its flavour, 2 its flavour)
            case "lady":
            {
                var listed = host.PokeblockCase.Listed();
                var rows = listed.Select(p => Text.Of("scriptLines.pokeblockRow", ("name", p.Block.Name), ("level", p.Block.Level)))
                    .Append(Text.Of("scriptLines.noThanks")).ToList();
                host.Ask(speakerShown, Text.Of("scriptLines.whichPokeblock"), rows, cancel: listed.Count);
                afterBusy = () =>
                {
                    if (host.Answer < 0 || host.Answer >= listed.Count) { Result = 0; return; }
                    var (slot, block) = listed[host.Answer];
                    host.PokeblockCase.RemoveAt(slot);
                    int category = Math.Clamp(host.Story.Var(ContestLady.CategoryVariable) - 1, 0, ContestLady.Categories.Length - 1);
                    var (good, sheen) = ContestLady.Judge(category, block);
                    if (good)
                    {
                        host.Story.SetVar(ContestLady.GoodVariable, host.Story.Var(ContestLady.GoodVariable) + 1);
                        if (sheen >= host.Story.Var(ContestLady.SheenVariable)) host.Story.SetVar(ContestLady.SheenVariable, sheen);
                    }
                    else host.Story.SetVar(ContestLady.OtherVariable, host.Story.Var(ContestLady.OtherVariable) + 1);
                    Result = good ? 2 : 1;
                };
                break;
            }
        }
    }
}
