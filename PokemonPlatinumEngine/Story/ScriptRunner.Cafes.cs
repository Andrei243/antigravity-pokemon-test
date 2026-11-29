using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Story;

/// <summary>
/// The commands of plan 43 · LF9 (<c>docs/scripts.md</c>, "The cafés and the travelling folk"): <c>cafe</c>, a café's
/// counter, and <c>folk</c>, the five travelling folk. Nothing here changes a rule of play: a drink costs its price and
/// raises the lead's friendship a little once a day at each café; the folk read the story, the counters and the phrases
/// and remember in the story's own variables.
/// </summary>
public sealed partial class ScriptRunner
{
    /// <summary>The drink the last <c>cafe menu</c> chose; null for none.</summary>
    private CafeDrink? chosenDrink;

    /// <summary>
    /// <c>cafe menu "id"</c> asks which of the café's drinks (RESULT 1 to 3, 0 for none; <c>{thing}</c> and <c>{price}</c>);
    /// <c>order</c> pays for the one chosen: RESULT 0 short of money, 1 paid (stamped already today), 2 paid and stamped with
    /// the lead's friendship raised, 3 the tenth stamp (its gift due); <c>{number}</c> the stamps. <c>sip</c> says the drink's
    /// line. <c>gift</c> hands the tenth's gift over (RESULT 1, 2 with no room in the decoration PC, 0 none due; <c>{thing}</c>).
    /// <c>card</c> shows the card and waits. <c>orders</c> (plan 42 · PS10) puts the player behind the counter for a shift of
    /// orders and pays its tips as it closes: RESULT 1 worked through (<c>{number}</c> the tips), 0 left or given up.
    /// </summary>
    private void CafeCommand(Instruction i)
    {
        var cafe = CafeDatabase.Get(i.Other) ?? throw Wrong(i, $"there is no café '{i.Other}' in {CafeDatabase.FileName}");
        var cards = host.CafeCards;
        switch (i.Name)
        {
            case "menu":
            {
                var drinks = cafe.Drinks;
                var rows = drinks.Select(d => Text.Of("cafe.menu.row", ("drink", DrinkName(d.Id)), ("price", d.Price.ToString("N0"))))
                    .Append(Text.Of("scriptLines.noThanks")).ToList();
                chosenDrink = null;
                host.Ask(speakerShown, Text.Of("cafe.menu.question"), rows, cancel: drinks.Count);
                afterBusy = () =>
                {
                    if (host.Answer < 0 || host.Answer >= drinks.Count) { Result = 0; return; }
                    chosenDrink = drinks[host.Answer];
                    lastThing = DrinkName(chosenDrink.Id);
                    lastPrice = chosenDrink.Price;
                    Result = host.Answer + 1;
                };
                break;
            }
            case "order":
            {
                if (chosenDrink == null || !cafe.Drinks.Contains(chosenDrink)) { Result = 0; break; }
                if (host.Money < chosenDrink.Price) { Result = 0; break; }
                host.Money -= chosenDrink.Price;
                if (cards == null) { Result = 1; break; }
                var visit = cards.Drink(cafe.Id, ApricornBox.DayOf(host.Today));
                if (visit != CafeVisit.Paid && host.Party.Members.FirstOrDefault(p => !p.IsEgg) is { } lead)
                    FriendshipRules.Apply(lead, FriendshipEvent.Cafe);
                lastNumber = cards.StampsAt(cafe.Id);
                Result = visit switch { CafeVisit.Paid => 1, CafeVisit.Stamped => 2, _ => 3 };
                break;
            }
            case "sip":
            {
                if (chosenDrink == null) break;
                string lead = host.Party.Members.FirstOrDefault(p => !p.IsEgg)?.DisplayName ?? "";
                string drink = chosenDrink.Id;
                host.Say(null, new List<string> { Text.Of($"cafe.sip.{drink}", ("lead", lead)) });
                break;
            }
            case "gift":
            {
                if (cards == null || !cards.GiftDue(cafe.Id)) { Result = 0; break; }
                var story = host.Story;
                var gift = CafeCards.GiftFor(cafe, g => story.Has(CafeCards.FlagOf(g)));
                if (gift == CafeGift.Kettle && !SecretBases.Add(host.Decorations, DecorationDatabase.Get(CafeCards.KettleDecoration)!.Id))
                {
                    Result = 2;
                    break;
                }
                story.Set(CafeCards.FlagOf(gift));
                cards.Gift(cafe.Id);
                string tag = gift.ToString().ToLowerInvariant();
                lastThing = Text.Of($"cafe.gift.{tag}.name");
                host.Fanfare(MusicRole.FanfareItem);
                host.Say(null, new List<string> { Text.Of("found.received", ("n", 1), ("item", lastThing)), Text.Of($"cafe.gift.{tag}.where") });
                Result = 1;
                break;
            }
            case "card":
                host.Open(ScriptScreen.CafeCard, Subject, cafe.Id);
                break;
            // The café of orders (plan 42 · PS10): a shift behind the counter, its tips paid as it closes
            case "orders":
                host.Open(ScriptScreen.CafeOrders, Subject, cafe.Id);
                afterBusy = () =>
                {
                    int tips = Math.Min(host.Answer, CafeOrders.MostTips);
                    if (tips < 0)
                    {
                        Result = 0;
                        lastNumber = 0;
                        return;
                    }
                    host.Money += tips;
                    lastNumber = tips;
                    Result = 1;
                };
                break;
        }
    }

    /// <summary>A drink's name as the language says it.</summary>
    private static string DrinkName(string drink) => Text.Of($"cafe.drink.{drink}");

    /// <summary>
    /// <c>folk here "id"</c> is who sits in the café this week (RESULT 1 to 5 by <see cref="Folk"/>'s order, 0 for nobody),
    /// which <c>common.FolkSeat</c> turns into the five flags that stand them there. <c>sing</c> sings the phrase SONG to
    /// its tune and leaves the tune playing (RESULT the tune 1 to 5, 0 with no whole phrase; <c>{thing}</c> the tune's name);
    /// <c>tell</c> tells the tale as far as the counters have come (RESULT its chapters past the opening); <c>swap</c> asks
    /// which of the week's three and which of the PC's decorations (RESULT 1 swapped, 2 not, 0 with nothing in the PC, 3
    /// swapped already this week; <c>{thing}</c>); <c>chat</c> chatters with the last phrase given (RESULT 0 with none);
    /// <c>teach</c> teaches today's Roadside Sayings (RESULT how many, 0 with today's lesson given, -1 with every word taught).
    /// </summary>
    private void FolkCommand(Instruction i)
    {
        var story = host.Story;
        int week = TravellingFolk.Week(host.Today);
        int day = ApricornBox.DayOf(host.Today);
        switch (i.Name)
        {
            case "here":
            {
                if (CafeDatabase.Get(i.Other) == null) throw Wrong(i, $"there is no café '{i.Other}' in {CafeDatabase.FileName}");
                Result = TravellingFolk.At(i.Other, week) is { } folk ? (int)folk + 1 : 0;
                break;
            }
            case "sing":
            {
                var words = story.PhraseOf(TravellingFolk.SongPhrase);
                if (!PhraseGroups.IsWhole(words)) { Result = 0; break; }
                int tune = TravellingFolk.TuneOf(words!);
                host.Music(TravellingFolk.TrackOf(tune));
                lastThing = Text.Of($"folk.tune.{tune}");
                string a = PhraseGroups.Shown(words![0]), b = PhraseGroups.Shown(words[1]);
                host.Say(speakerShown, new List<string>
                {
                    Text.Of("folk.song.title", ("tune", lastThing)),
                    Text.Of($"folk.song.{tune}.verse", ("a", a), ("b", b)),
                    Text.Of($"folk.song.{tune}.refrain", ("a", a), ("b", b))
                });
                Result = tune + 1;
                break;
            }
            case "tell":
            {
                var told = TravellingFolk.TaleOf(host.TaleFacts);
                string name = PlayerIdentity.Name;
                host.Say(speakerShown, told.Select(n => Text.Of($"folk.tale.{n}", ("player", name))).ToList());
                Result = told.Count - 1;
                break;
            }
            case "swap":
            {
                if (story.Var(TravellingFolk.SwapWeekVar) == week + 1) { Result = 3; break; }
                var store = host.Decorations;
                var mine = store.Where(s => !s.Out).Select(s => s.Kind).Distinct().Where(k => DecorationDatabase.Get(k) != null).OrderBy(k => k).ToList();
                if (mine.Count == 0) { Result = 0; break; }
                var offers = TravellingFolk.SwapOffers(week);
                host.Ask(speakerShown, Text.Of("folk.swap.which"), offers.Select(o => DecorationDatabase.ShownName(DecorationDatabase.Get(o)!)).Append(Text.Of("scriptLines.noThanks")).ToList(), cancel: offers.Count);
                afterBusy = () =>
                {
                    if (host.Answer < 0 || host.Answer >= offers.Count) { Result = 2; return; }
                    var offer = DecorationDatabase.Get(offers[host.Answer])!;
                    host.Ask(speakerShown, Text.Of("folk.swap.yours", ("thing", DecorationDatabase.ShownName(offer))),
                        mine.Select(k => DecorationDatabase.ShownName(DecorationDatabase.Get(k)!)).Append(Text.Of("scriptLines.cancel")).ToList(), cancel: mine.Count);
                    afterBusy = () =>
                    {
                        if (host.Answer < 0 || host.Answer >= mine.Count) { Result = 2; return; }
                        var given = store.First(s => !s.Out && s.Kind == mine[host.Answer]);
                        store.Remove(given);
                        if (!SecretBases.Add(store, offer.Id))
                        {
                            store.Add(given);
                            Result = 2;
                            return;
                        }
                        story.SetVar(TravellingFolk.SwapWeekVar, week + 1);
                        lastThing = DecorationDatabase.ShownName(offer);
                        Result = 1;
                    };
                };
                break;
            }
            case "chat":
            {
                var words = story.PhraseOf(TravellingFolk.LastPhrase);
                if (!PhraseGroups.IsWhole(words)) { Result = 0; break; }
                int k = (int)(SplitMix.Fnv(string.Join("|", words!)) % 3);
                host.Say(speakerShown, new List<string> { Text.Of($"folk.chat.{k}", ("phrase", PhraseGroups.Shown(words!))) });
                Result = 1;
                break;
            }
            case "teach":
            {
                int taught = story.Var(TravellingFolk.TaughtVar);
                int lesson = TravellingFolk.Lesson(taught, story.Var(TravellingFolk.TaughtDayVar), day);
                lastNumber = lesson;
                // -1 once every word is taught, which a script tells from a lesson given today already
                Result = lesson == 0 && taught >= PhraseGroups.OwnWords(PhraseGroup.Roadside).Count ? -1 : lesson;
                if (lesson == 0) break;
                var words = PhraseGroups.OwnWords(PhraseGroup.Roadside).Skip(taught).Take(lesson)
                    .Select(w => PhraseGroups.Shown(PhraseGroups.Key(PhraseGroup.Roadside, w)));
                story.SetVar(TravellingFolk.TaughtVar, taught + lesson);
                story.SetVar(TravellingFolk.TaughtDayVar, day + 1);
                host.Say(speakerShown, new List<string> { Text.Of("folk.teach.words", ("words", string.Join(", ", words))) });
                break;
            }
        }
    }
}
