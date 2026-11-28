using System;
using System.Linq;
using Xunit;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>Plan 43 · LF9: the cafés (<see cref="CafeCards"/>, <c>cafes.json</c>, the script command <c>cafe</c>).</summary>
public class CafeTests
{
    [Fact]
    public void SixCafesEachWithThreeDrinksOfItsOwnRegion()
    {
        Assert.Equal(6, CafeDatabase.All.Count);
        Assert.Equal(6, CafeDatabase.All.Select(c => c.Region).Distinct().Count());
        foreach (var cafe in CafeDatabase.All)
        {
            Assert.Equal(3, cafe.Drinks.Count);
            Assert.All(cafe.Drinks, d => Assert.True(d.Price > 0, d.Id));
            Assert.NotNull(RegionDatabase.Get(cafe.Region));
            // Its counter's script is in the place's own file
            Assert.NotNull(ScriptLibrary.Default.Find(cafe.Place + ".Barista"));
        }
        Assert.Equal(18, CafeDatabase.All.SelectMany(c => c.Drinks).Select(d => d.Id).Distinct().Count());
    }

    [Fact]
    public void ACardTakesOneStampADayAndTheTenthOnce()
    {
        var cards = new CafeCards();
        Assert.Equal(CafeVisit.Stamped, cards.Drink("cabin", 100));
        Assert.Equal(CafeVisit.Paid, cards.Drink("cabin", 100));
        Assert.Equal(1, cards.StampsAt("cabin"));
        // Another café's card is its own, the same day
        Assert.Equal(CafeVisit.Stamped, cards.Drink("lumiose", 100));
        for (int day = 101; day < 109; day++) Assert.Equal(CafeVisit.Stamped, cards.Drink("cabin", day));
        Assert.False(cards.GiftDue("cabin"));
        Assert.Equal(CafeVisit.Tenth, cards.Drink("cabin", 109));
        Assert.True(cards.GiftDue("cabin"));
        cards.Gift("cabin");
        Assert.False(cards.GiftDue("cabin"));
        // A full card takes no more stamps
        Assert.Equal(CafeVisit.Paid, cards.Drink("cabin", 200));
        Assert.Equal(CafeCards.Full, cards.StampsAt("cabin"));
    }

    [Fact]
    public void TheCardsGoThroughASaveWhole()
    {
        var cards = new CafeCards();
        Assert.Null(cards.ToSave());
        cards.Drink("olivine", 5);
        var again = new CafeCards();
        again.Load(cards.ToSave());
        Assert.Equal(1, again.StampsAt("olivine"));
        Assert.Equal(CafeVisit.Paid, again.Drink("olivine", 5));
    }

    [Fact]
    public void TheTenthGivesTheCafesOwnGiftThenTheOthersThenTheKettle()
    {
        var cafe = CafeDatabase.Get("olivine")!;
        Assert.Equal(CafeGift.Teal, CafeCards.GiftFor(cafe, _ => false));
        Assert.Equal(CafeGift.Kettle, CafeCards.GiftFor(cafe, g => g == CafeGift.Teal));
        Assert.Equal(CafeGift.Teahouse, CafeCards.GiftFor(cafe, g => g != CafeGift.Teahouse));
        Assert.Equal(CafeGift.Kettle, CafeCards.GiftFor(cafe, _ => true));
        // What the gifts are is there
        Assert.NotNull(DecorationDatabase.Get(CafeCards.KettleDecoration));
        Assert.Contains(ClothingDatabase.Dyes, d => d.Id == CafeCards.TealDye && !d.Sold);
        Assert.Equal(StudioLooks.CafeGift, StudioLooks.Backdrop(CafeCards.TeahouseBackdrop)!.Unlock);
    }

    [Fact]
    public void TheTeahouseIsOpenInTheStudioOnlyOnceGiven()
    {
        Assert.DoesNotContain(CafeCards.TeahouseBackdrop, StudioLooks.BackdropsOpen(new StudioFacts()));
        Assert.Contains(CafeCards.TeahouseBackdrop, StudioLooks.BackdropsOpen(new StudioFacts { CafeBackdrop = true }));
    }

    [Fact]
    public void ADrinkIsPaidStampedAndRaisesTheLeadsFriendshipOnceADay()
    {
        var day = new DateTime(2026, 3, 2);
        var host = new HeadlessScriptHost { Today = day };
        var lead = new Pokemon(PokemonDatabase.Get("Turtwig")!, 10, new Random(1)) { Friendship = 70 };
        host.Party.Add(lead);
        int money = host.Money;
        void Drink()
        {
            host.Answers.Enqueue(1);
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find("CafeCabin.Barista")!, new NPC { Name = "Barista" });
            runner.RunToEnd();
        }
        Drink();
        int price = CafeDatabase.Get("cabin")!.Drinks[1].Price;
        Assert.Equal(money - price, host.Money);
        Assert.Equal(1, host.CafeCards!.StampsAt("cabin"));
        Assert.Equal(70 + FriendshipRules.ChangeFor(FriendshipEvent.Cafe).Low, lead.Friendship);
        // The same day again: paid, no stamp and no friendship
        Drink();
        Assert.Equal(money - 2 * price, host.Money);
        Assert.Equal(1, host.CafeCards.StampsAt("cabin"));
        Assert.Equal(70 + FriendshipRules.ChangeFor(FriendshipEvent.Cafe).Low, lead.Friendship);
    }

    [Fact]
    public void NoDrinkWithoutTheMoney()
    {
        var host = new HeadlessScriptHost { Today = new DateTime(2026, 3, 2), Money = 10 };
        host.Answers.Enqueue(0);
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(ScriptLibrary.Default.Find("LumioseCity_Cafe.Barista")!, new NPC { Name = "Barista" });
        runner.RunToEnd();
        Assert.Equal(10, host.Money);
        Assert.Equal(0, host.CafeCards!.StampsAt("lumiose"));
    }

    [Fact]
    public void TheTenthStampsGiftIsHandedOverOnce()
    {
        var host = new HeadlessScriptHost { Money = 100000 };
        host.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 10, new Random(1)));
        for (int d = 0; d < 12; d++)
        {
            host.Today = new DateTime(2026, 4, 1).AddDays(d);
            host.Answers.Enqueue(0);
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find("olivine_cafe.Barista")!, new NPC { Name = "Barista" });
            runner.RunToEnd();
        }
        Assert.True(host.Story.Has(CafeCards.FlagOf(CafeGift.Teal)));
        Assert.False(host.Story.Has(CafeCards.FlagOf(CafeGift.Kettle)));
        Assert.Single(host.Transcript, t => t.Text.Contains(PokemonPlatinumEngine.Core.Text.Of("cafe.gift.teal.where")));
    }
}
