using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json.Serialization;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Battle.Sim.Link;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Online;

namespace PokemonPlatinumTests.Online;

/// <summary>The online protocol's messages and the server's check of a Pokémon, with no server (plan 07 · O4, O5).</summary>
public class OnlineProtocolTests
{
    private static IEnumerable<OnlineMessage> OneOfEach()
    {
        var p = Tradeable.Make("Bidoof", 12, 7);
        var receipt = new TradeReceipt(Guid.NewGuid(), p.Id!.Value, Tradeable.Make("Starly", 10, 8), "1234-5678-9012");
        yield return new Hello("abcd", "token", "Lucas");
        yield return new Welcome("1234-5678-9012", OnlineProtocol.Version, "abcd", new[] { receipt }, "12345678");
        yield return new Refused(RefusalCode.Illegal, "a line\nanother");
        yield return new MakeCode(RoomKind.Battle, LinkRoom.Default with { Level = LinkLevel.FlatHundred });
        yield return new CodeMade("12345678", RoomKind.Trade, 600);
        yield return new JoinCode("12345678");
        yield return new Joined("12345678", RoomKind.Battle, LinkRoom.Default, "1234-5678-9012", "Dawn");
        yield return new Rejoin("12345678");
        yield return new LeaveRoom();
        yield return new RoomClosed("12345678");
        yield return new OtherAway(60);
        yield return new OtherBack();
        yield return new TradeOffer(p);
        yield return new TradeOffered(true, p);
        yield return new TradeConfirm();
        yield return new TradeConfirmed(false);
        yield return new TradeCancel();
        yield return new TradeCancelled();
        yield return receipt;
        yield return new TradeAck(receipt.Receipt);
        yield return new TradeDone(receipt.Receipt);
        yield return new BattleTeam(new LinkPlayer("Lucas", new[] { new RecordedPokemon { Pokemon = p } }));
        yield return new BattleMessage("{\"v\":1}");
        yield return new BattleRecorded("1234-5678-9012", LinkOutcome.Win, LinkEnding.Forfeit);
        yield return new ServerClosing();
    }

    [Fact]
    public void EveryMessageHasAWireNameAndATestHere()
    {
        var named = typeof(OnlineMessage).GetCustomAttributes(typeof(JsonDerivedTypeAttribute), false).Cast<JsonDerivedTypeAttribute>()
            .Select(a => a.DerivedType).ToHashSet();
        var kinds = typeof(OnlineMessage).Assembly.GetTypes().Where(t => t.IsSubclassOf(typeof(OnlineMessage)) && !t.IsAbstract).ToHashSet();
        Assert.Equal(kinds.OrderBy(t => t.Name), named.OrderBy(t => t.Name));
        Assert.Equal(kinds.OrderBy(t => t.Name), OneOfEach().Select(m => m.GetType()).ToHashSet().OrderBy(t => t.Name));
    }

    [Fact]
    public void EveryMessageCrossesAndComesBackTheSame()
    {
        foreach (var message in OneOfEach())
        {
            var text = OnlineProtocol.Write(message);
            Assert.Contains("\"v\":1", text);
            var back = OnlineProtocol.Read(text);
            Assert.Equal(message.GetType(), back.GetType());
            Assert.Equal(text, OnlineProtocol.Write(back));
        }
    }

    [Fact]
    public void AnotherVersionIsToldToUpdateAndNonsenseIsABadMessage()
    {
        var other = OnlineProtocol.Write(new LeaveRoom()).Replace("\"v\":1", "\"v\":2");
        Assert.Equal(RefusalCode.Outdated, Assert.Throws<OnlineProtocolException>(() => OnlineProtocol.Read(other)).Code);
        Assert.Equal(RefusalCode.BadMessage, Assert.Throws<OnlineProtocolException>(() => OnlineProtocol.Read("{\"v\":1,\"msg\":{\"type\":\"nothing\"}}")).Code);
        Assert.Equal(RefusalCode.BadMessage, Assert.Throws<OnlineProtocolException>(() => OnlineProtocol.Read("not json")).Code);
    }

    [Fact]
    public void AVersionThatIsNoWholeNumberIsRefusedAsAMessageOfAnotherVersion()
    {
        // docs/bug-hunt-2026-12-05.md, 2.11: a "v" of 1.5 or past an int's range threw a FormatException out of the
        // reader, which neither end catches, where any other version is refused cleanly
        var text = OnlineProtocol.Write(new LeaveRoom());
        foreach (string v in new[] { "1.5", "1e3", "99999999999", "-0.5" })
        {
            var refused = Assert.Throws<OnlineProtocolException>(() => OnlineProtocol.Read(text.Replace("\"v\":1", $"\"v\":{v}")));
            Assert.Equal(RefusalCode.Outdated, refused.Code);
        }
    }

    [Fact]
    public void AMessageWithNothingWhereItMustHaveSomethingIsABadMessage()
    {
        // docs/bug-hunt-2026-12-05.md, 2.11: a welcome whose list of trades waiting was null (or held a null) went
        // through, and the link's session then fell over it; a trade offered with no Pokémon reached the server's check
        var welcome = OnlineProtocol.Write(new Welcome("1234-5678-9012", OnlineProtocol.Version, "abcd", Array.Empty<TradeReceipt>(), null));
        Assert.Contains("\"pending\":[]", welcome);
        foreach (string broken in new[] { welcome.Replace("\"pending\":[]", "\"pending\":null"), welcome.Replace(",\"pending\":[]", ""),
                     welcome.Replace("\"pending\":[]", "\"pending\":[null]") })
            Assert.Equal(RefusalCode.BadMessage, Assert.Throws<OnlineProtocolException>(() => OnlineProtocol.Read(broken)).Code);
        var offer = OnlineProtocol.Write(new TradeOffer(Tradeable.Make("Bidoof", 12, 7)));
        Assert.Equal(RefusalCode.BadMessage, Assert.Throws<OnlineProtocolException>(() =>
            OnlineProtocol.Read(offer[..offer.IndexOf("\"pokemon\":", StringComparison.Ordinal)] + "\"pokemon\":null}}")).Code);
        // What may be left out is still left out: a welcome with no room and a refusal with no details
        Assert.Null(((Welcome)OnlineProtocol.Read(welcome)).Room);
        Assert.Null(((Refused)OnlineProtocol.Read(OnlineProtocol.Write(new Refused(RefusalCode.Illegal)))).Details);
    }

    [Fact]
    public void APokemonTheDataAllowsPassesTheCheck()
    {
        foreach (var (species, level, seed) in new[] { ("Bidoof", 12, 1u), ("Garchomp", 60, 2u), ("Pikachu", 30, 3u), ("Magikarp", 5, 4u), ("Arceus", 100, 5u) })
            Assert.Empty(PokemonCheck.Faults(Tradeable.Make(species, level, seed)));
    }

    [Fact]
    public void AnImpossiblePokemonIsRefusedWithWhy()
    {
        static List<string> FaultsOf(Action<SavedPokemonData> change)
        {
            var p = Tradeable.Make("Bidoof", 20, 11);
            change(p);
            return PokemonCheck.Faults(p);
        }
        Assert.Contains(FaultsOf(p => p.Id = null), f => f.Contains("no id"));
        Assert.Contains(FaultsOf(p => p.SpeciesName = "Missingno"), f => f.Contains("no species"));
        Assert.Contains(FaultsOf(p => p.Moves[0].MoveName = "Spacial Rend"), f => f.Contains("can't know Spacial Rend"));
        Assert.Contains(FaultsOf(p => p.Moves[0].MoveName = "Not A Move"), f => f.Contains("no move"));
        Assert.Contains(FaultsOf(p => p.EvAttack = 253), f => f.Contains("effort value"));
        Assert.Contains(FaultsOf(p => { p.EvAttack = 252; p.EvHP = 252; p.EvSpeed = 10; }), f => f.Contains("past 510"));
        Assert.Contains(FaultsOf(p => p.IvSpeed = 32), f => f.Contains("IV"));
        Assert.Contains(FaultsOf(p => p.Level = 300), f => f.Contains("level 300"));
        Assert.Contains(FaultsOf(p => p.CurrentExp += 1_000_000), f => f.Contains("EXP"));
        Assert.Contains(FaultsOf(p => p.Gender = Gender.Genderless), f => f.Contains("can't be Genderless"));
        Assert.Contains(FaultsOf(p => p.Ability = "Levitate"), f => f.Contains("can't have Levitate"));
        Assert.Contains(FaultsOf(p => p.HeldItem = "Golden Banana"), f => f.Contains("no item"));
        Assert.Contains(FaultsOf(p => p.Moves[0].CurrentPP = 99), f => f.Contains("PP"));
        Assert.Contains(FaultsOf(p => p.Moves.Add(p.Moves[0])), f => f.Contains("twice"));
        Assert.Contains(FaultsOf(p => p.Friendship = 300), f => f.Contains("friendship"));
        Assert.Contains(FaultsOf(p => p.CurrentHP = 999), f => f.Contains("HP"));
    }

    [Fact]
    public void AFormOfABattleAloneAndAnItemNothingHoldsAreRefused()
    {
        // docs/bug-hunt-2026-12-05.md, 2.11: any form the species has and any item the data has went through. A Mega
        // is taken in a battle and given back after it, so no save holds one; and nothing puts a key item, an HM or a
        // mask in a hand
        var mega = Tradeable.Make("Charizard", 50, 21);
        mega.Form = "Charizard-Mega-X";
        Assert.Contains(PokemonCheck.Faults(mega), f => f.Contains("only in a battle"));
        var holder = Tradeable.Make("Bidoof", 20, 22);
        foreach (string never in new[] { "Bicycle", "HM01", "Bear Mask" })
        {
            holder.HeldItem = never;
            Assert.Contains(PokemonCheck.Faults(holder), f => f == $"{never} can't be held");
        }

        // A TM is another matter. The bag gives none to hold, but Pickup puts its find straight into the hand, and
        // three of its rare finds are TMs: a Pokémon that picked one up is traded and battled with as it is
        Assert.Contains("TM44", BattleCore.PickupRare);
        Assert.All(BattleCore.PickupCommon.Concat(BattleCore.PickupRare).Append("Honey"), found =>
        {
            Assert.True(PokemonCheck.MayBeHeld(ItemDatabase.Get(found)!), $"Pickup finds {found}, which the check refuses");
            holder.HeldItem = found;
            Assert.DoesNotContain(PokemonCheck.Faults(holder), f => f.Contains("can't be held"));
        });
        // Nor is anything refused that the bag itself gives to hold, or that a wild Pokémon carries
        Assert.All(ItemDatabase.GetAll().Where(PokemonPlatinumEngine.UI.BagScreen.CanGive), item =>
            Assert.True(PokemonCheck.MayBeHeld(item), $"the bag gives {item.Name} to hold, which the check refuses"));
        var carried = PokemonDatabase.Everyone().SelectMany(s => new[] { s.WildItems?.Common, s.WildItems?.Rare }).OfType<string>().Distinct().ToList();
        Assert.NotEmpty(carried);
        Assert.All(carried, name => Assert.True(PokemonCheck.MayBeHeld(ItemDatabase.Get(name)!), $"a wild Pokémon carries {name}, which the check refuses"));
        // Nor what a Pokémon brought over from a GBA game held there: Pal Park turns away a key item and an HM
        // (BoxMonGBAHasInvalidItem) and takes every TM in hand
        var broughtOver = Enumerable.Range(1, 600).Where(id => !MigrationDatabase.IsInvalidGbaItem(id))
            .Select(MigrationDatabase.ItemFromGba).OfType<string>().Distinct().ToList();
        Assert.Contains("TM01", broughtOver);
        Assert.All(broughtOver, name => Assert.True(ItemDatabase.Get(name) is not { } item || PokemonCheck.MayBeHeld(item),
            $"Pal Park takes a Pokémon holding {name}, which the check refuses"));
        // What is refused is exactly the key items, the HMs and the masks
        Assert.All(ItemDatabase.GetAll(), item => Assert.Equal(
            item.Pocket is ItemPocket.KeyItems or ItemPocket.Masks || MoveTeaching.IsHm(item), !PokemonCheck.MayBeHeld(item)));

        // A Tale Form is taken while a tale is told and given back as the tale or the battle ends (BattleCore.Tales.cs):
        // no save holds one either
        var bound = Tradeable.Make("Mumapadura", 50, 24);
        var plain = PokemonCheck.Faults(bound);
        bound.Form = "Mumapadura-Tale";
        Assert.Equal(FormKind.Tale, PokemonDatabase.Get("Mumapadura")!.Form(bound.Form)!.Kind);
        Assert.Contains(PokemonCheck.Faults(bound).Except(plain), f => f.Contains("only in a battle"));

        // A form kept outside battle and a berry in hand are as they may be
        var giratina = Tradeable.Make("Giratina", 50, 23);
        var before = PokemonCheck.Faults(giratina);
        giratina.Form = "Giratina-Origin";
        giratina.HeldItem = "Oran Berry";
        Assert.DoesNotContain(PokemonCheck.Faults(giratina).Except(before), f => f.Contains("only in a battle") || f.Contains("can't be held"));
    }

    [Fact]
    public void ABattleTeamNeedsNoIds()
    {
        var p = Tradeable.Make("Bidoof", 20, 11);
        p.Id = null;
        Assert.Empty(PokemonCheck.Faults(p, needsId: false));
    }
}
