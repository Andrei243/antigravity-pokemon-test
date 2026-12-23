using System.Text.Json;
using Raylib_cs;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumTests;

/// <summary>
/// The menu screens rebuilt in plan 04 · G10 (style guide, "Menu screens" and "The new-game introduction"):
/// what their cursors, buttons and lists do, driven without a window as the game's keys would drive them.
/// </summary>
public class MenuScreenTests
{
    private const float Frame = 1f / 60f;

    private static ItemData Item(string name) => ItemDatabase.Get(name) ?? throw new InvalidOperationException(name + " is not an item");

    private static Pokemon Mon(string species, int level) => new(PokemonDatabase.Get(species)!, level, Gender.Male, Nature.Hardy, false);

    private static Party PartyOf(params Pokemon[] members)
    {
        var party = new Party();
        foreach (var p in members) party.Add(p);
        return party;
    }

    // ------------------------------------------------------------------ lists

    [Fact]
    public void AListsWindowFollowsTheCursorWithContextAhead()
    {
        // Twenty rows, eight showing: nothing moves until the cursor comes within two rows of the bottom
        int first = 0;
        for (int cursor = 0; cursor <= 5; cursor++) Assert.Equal(0, first = UiNav.Window(first, cursor, 20, 8));
        Assert.Equal(1, first = UiNav.Window(first, 6, 20, 8));
        Assert.Equal(2, first = UiNav.Window(first, 7, 20, 8));
        // Coming back up, it stays until the cursor is two rows from the top
        Assert.Equal(2, first = UiNav.Window(first, 5, 20, 8));
        Assert.Equal(2, first = UiNav.Window(first, 4, 20, 8));
        Assert.Equal(1, first = UiNav.Window(first, 3, 20, 8));
        // It never shows past either end, wherever the cursor jumps to
        Assert.Equal(12, UiNav.Window(first, 19, 20, 8));
        Assert.Equal(0, UiNav.Window(12, 0, 20, 8));
        Assert.Equal(12, UiNav.Window(0, 17, 20, 8));
        // The cursor is always inside the window
        for (int cursor = 0; cursor < 20; cursor++)
        {
            int at = UiNav.Window(7, cursor, 20, 8);
            Assert.InRange(cursor, at, at + 7);
        }
        // A list that fits doesn't scroll
        Assert.Equal(0, UiNav.Window(3, 4, 6, 8));
        Assert.Equal(0, UiNav.Window(0, 0, 0, 8));

        Assert.Equal(0, UiNav.Wrap(4, 1, 5));
        Assert.Equal(4, UiNav.Wrap(0, -1, 5));
        Assert.Equal(0, UiNav.Wrap(0, 1, 0));
    }

    [Fact]
    public void TheMenuFrameHasTheStyleGuidesNumbers()
    {
        // Content between rows 132 and 1032, 64 margins, 32 gutters; rows 84 tall and 8 apart
        Assert.Equal((132f, 1032f, 64f, 32f), (ModernUi.ContentTop, ModernUi.ContentBottom, ModernUi.Margin, ModernUi.Gutter));
        Assert.Equal((84f, 8f), (ModernUi.RowHeight, ModernUi.RowPitch - ModernUi.RowHeight));
        // The rows of a panel lie inside it, one under another
        var panel = new Rectangle(ModernUi.Margin, ModernUi.ContentTop, 900, ModernUi.ContentBottom - ModernUi.ContentTop);
        int rows = ModernUi.RowsIn(panel.Height);
        for (int row = 0; row < rows; row++)
        {
            var r = ModernUi.RowRect(panel, row);
            Assert.True(r.X >= panel.X && r.X + r.Width <= panel.X + panel.Width);
            Assert.True(r.Y >= panel.Y && r.Y + r.Height <= panel.Y + panel.Height, $"row {row} leaves its panel");
            if (row > 0) Assert.Equal(ModernUi.RowPitch, r.Y - ModernUi.RowRect(panel, row - 1).Y, 3);
        }
        // A list that scrolls leaves room for its bar
        Assert.True(ModernUi.RowRect(panel, 0, scrolls: true).Width < ModernUi.RowRect(panel, 0).Width);
        // The save's summary is as tall on the title's card as over the field
        Assert.Equal(460f, ModernUi.SaveSummaryHeight);
        Assert.Equal(99, ShopScreen.MostAtOnce);
    }

    [Fact]
    public void TheListsShowAsManyRowsAsTheirPanelsHold()
    {
        float height = ModernUi.ContentBottom - ModernUi.ContentTop;
        Assert.Equal(ShopScreen.VisibleRows, ModernUi.RowsIn(height));
        // The bag's list sits under its tabs; the Pokédex's under its counts
        Assert.Equal(BagScreen.VisibleRows, ModernUi.RowsIn(height - 100));
        Assert.Equal(PokedexScreen.VisibleRows, ModernUi.RowsIn(height - 132 + 24));
        // The Poké Jobs board's choosing list fills its panel (plan 15 · E3)
        Assert.Equal(JobsScreen.VisibleRows, ModernUi.RowsIn(height));
        Assert.True(ModernUi.RowPitch > ModernUi.RowHeight);
    }

    // ------------------------------------------------------------------ the bag

    private static Inventory Bag(params (string Name, int Count)[] items)
    {
        var bag = new Inventory();
        foreach (var (name, count) in items) bag.AddItem(Item(name), count);
        return bag;
    }

    [Fact]
    public void TheBagHasPlatinumsEightPocketsAndEachRemembersItsCursor()
    {
        Assert.Equal(new[]
        {
            ItemPocket.Items, ItemPocket.Medicine, ItemPocket.PokeBalls, ItemPocket.TMsAndHMs,
            ItemPocket.Berries, ItemPocket.Mail, ItemPocket.BattleItems, ItemPocket.KeyItems
        }, new BagScreen().Pockets);
        // And Carpathia's MASKS after them, shown only while a mask is held (plan 46 · CP13)
        Assert.Equal(ItemPocket.Masks, BagScreen.AllPockets[^1]);
        Assert.Equal(BagScreen.AllPockets, new BagScreen { ShowsMasks = true }.Pockets);
        Assert.Equal(BagScreen.AllPockets.Length, ModernUi.PocketTabs.Length);
        Assert.Equal(BagScreen.AllPockets.Length, ModernUi.PocketTabs.Select(t => (t.Color.R, t.Color.G, t.Color.B)).Distinct().Count());
        Assert.Equal(BagScreen.AllPockets.Length, ModernUi.PocketTabs.Select(t => t.Icon).Distinct().Count());
        // Every item of the game has a pocket the bag shows
        Assert.All(ItemDatabase.GetAll(), item => Assert.Contains(item.Pocket, BagScreen.AllPockets));

        var bag = new BagScreen();
        bag.Open();
        Assert.Equal(ItemPocket.Items, bag.CurrentPocket);
        bag.MovePocket(1);
        Assert.Equal(ItemPocket.Medicine, bag.CurrentPocket);
        bag.MoveCursor(1, 5);
        bag.MoveCursor(1, 5);
        Assert.Equal(2, bag.SelectedIndex);

        // Away and back: the cursor is where it was; the other pockets start at their top
        bag.MovePocket(1);
        Assert.Equal((ItemPocket.PokeBalls, 0), (bag.CurrentPocket, bag.SelectedIndex));
        bag.MovePocket(-1);
        Assert.Equal((ItemPocket.Medicine, 2), (bag.CurrentPocket, bag.SelectedIndex));

        // Round the ends
        bag.MovePocket(-2);
        Assert.Equal(ItemPocket.KeyItems, bag.CurrentPocket);
        bag.MovePocket(1);
        Assert.Equal(ItemPocket.Items, bag.CurrentPocket);

        // Opening the bag again starts afresh
        bag.Open();
        bag.MovePocket(1);
        Assert.Equal(0, bag.SelectedIndex);
    }

    [Fact]
    public void TheBagsCursorWrapsAndItsListScrollsWithIt()
    {
        var bag = new BagScreen();
        bag.Open();
        bag.MoveCursor(-1, 12);
        Assert.Equal((11, 4), (bag.SelectedIndex, bag.FirstRow));
        bag.MoveCursor(1, 12);
        Assert.Equal((0, 0), (bag.SelectedIndex, bag.FirstRow));
        for (int i = 0; i < 7; i++) bag.MoveCursor(1, 12);
        Assert.Equal((7, 2), (bag.SelectedIndex, bag.FirstRow));

        // A pocket that has shrunk under the cursor (its last item was used up) pulls the cursor back in
        bag.Follow(3);
        Assert.Equal((2, 0), (bag.SelectedIndex, bag.FirstRow));
        // An empty pocket has nothing to move over
        bag.MoveCursor(1, 0);
        Assert.Equal(2, bag.SelectedIndex);
    }

    [Fact]
    public void AKeyHeldInTheBagRunsToTheEndOfThePocketAndStopsThere()
    {
        var bag = new BagScreen();
        bag.Open();

        // A held key's steps go down an item at a time, the list following, and stop at the last
        for (int i = 0; i < 5; i++) bag.MoveCursor(1, 12, held: true);
        Assert.Equal(5, bag.SelectedIndex);
        for (int i = 0; i < 20; i++) bag.MoveCursor(1, 12, held: true);
        Assert.Equal((11, 4), (bag.SelectedIndex, bag.FirstRow));
        // ...where a press goes round to the first
        bag.MoveCursor(1, 12);
        Assert.Equal((0, 0), (bag.SelectedIndex, bag.FirstRow));
        bag.MoveCursor(-1, 12, held: true);
        Assert.Equal(0, bag.SelectedIndex);

        // An item's actions are three rows: they go round whatever the key
        var inventory = new Inventory();
        inventory.AddItem(Item("Potion"), 1);
        bag.CurrentPocket = Item("Potion").Pocket;
        bag.Confirm(inventory, PartyOf(Mon("Turtwig", 5)), _ => { });
        Assert.NotNull(bag.Actions);
        bag.MoveCursor(-1, 1, held: true);
        Assert.Equal(bag.Actions!.Count - 1, bag.ActionIndex);
    }

    [Fact]
    public void WhatCanBeDoneWithAnItemFollowsWhatItIs()
    {
        Assert.Equal(new[] { BagAction.Use, BagAction.Give, BagAction.Toss, BagAction.Cancel }, BagScreen.ActionsFor(Item("Potion")));
        Assert.Equal(new[] { BagAction.Use, BagAction.Give, BagAction.Toss, BagAction.Cancel }, BagScreen.ActionsFor(Item("Fire Stone")));
        Assert.Equal(new[] { BagAction.Use, BagAction.Give, BagAction.Toss, BagAction.Cancel }, BagScreen.ActionsFor(Item("Rare Candy")));
        // A berry that heals is used too (plan 06 · R11); something only held is given or thrown away
        Assert.Equal(new[] { BagAction.Use, BagAction.Give, BagAction.Toss, BagAction.Cancel }, BagScreen.ActionsFor(Item("Oran Berry")));
        Assert.Equal(new[] { BagAction.Give, BagAction.Toss, BagAction.Cancel }, BagScreen.ActionsFor(Item("Poké Ball")));
        // As in Platinum, a Pokémon holds neither a Key Item nor a TM; a rod is used in the field and can be kept on
        // the item button (plan 02 · S2), and so is the Town Map (plan 01 · M12); a key item that does nothing in the
        // bag only cancels; a TM teaches and can be thrown away, an HM can't
        Assert.Equal(new[] { BagAction.Cancel }, BagScreen.ActionsFor(Item("Works Key")));
        Assert.Equal(new[] { BagAction.Use, BagAction.Register, BagAction.Cancel }, BagScreen.ActionsFor(Item("Town Map")));
        Assert.Equal(new[] { BagAction.Use, BagAction.Register, BagAction.Cancel }, BagScreen.ActionsFor(Item("Old Rod")));
        Assert.Equal(new[] { BagAction.Use, BagAction.Toss, BagAction.Cancel }, BagScreen.ActionsFor(Item("TM01")));
        Assert.Equal(new[] { BagAction.Use, BagAction.Cancel }, BagScreen.ActionsFor(Item("HM01")));
        Assert.All(ItemDatabase.GetAll(), item =>
            Assert.Equal(item.Pocket is not (ItemPocket.KeyItems or ItemPocket.TMsAndHMs or ItemPocket.Masks), BagScreen.CanGive(item)));
    }

    [Fact]
    public void TheAButtonOpensAnItemsActionsAndThenDoesTheOneChosen()
    {
        var hurt = Mon("Turtwig", 10);
        hurt.CurrentHP = 5;
        var party = PartyOf(hurt, Mon("Bidoof", 5));
        var inventory = Bag(("Potion", 2), ("Works Key", 1));
        var notes = new List<string>();
        var bag = new BagScreen();
        bag.Open();

        // The Items pocket is empty: nothing happens
        bag.Confirm(inventory, party, notes.Add);
        Assert.Null(bag.Actions);

        bag.MovePocket(1);
        bag.Confirm(inventory, party, notes.Add);
        Assert.Equal(new[] { BagAction.Use, BagAction.Give, BagAction.Toss, BagAction.Cancel }, bag.Actions);
        Assert.Equal(0, bag.ActionIndex);

        // While they are up the arrows move among them, and the pocket can't be changed
        bag.MoveCursor(-1, 1);
        Assert.Equal(3, bag.ActionIndex);
        bag.MovePocket(1);
        Assert.Equal(ItemPocket.Medicine, bag.CurrentPocket);

        // CANCEL puts them away; so does the B button, without leaving the bag
        bag.Confirm(inventory, party, notes.Add);
        Assert.Null(bag.Actions);
        bag.Confirm(inventory, party, notes.Add);
        bag.Cancel();
        Assert.Null(bag.Actions);
        Assert.True(bag.IsActive);

        // USE goes on to the party
        bag.Confirm(inventory, party, notes.Add);
        bag.Confirm(inventory, party, notes.Add);
        Assert.Null(bag.Actions);
        Assert.Equal("Potion", bag.ChoosingFor?.Name);
        Assert.False(bag.Giving);
        Assert.True(bag.WouldWorkOn(hurt, new EvolutionContext { Party = party, Bag = inventory }));
        Assert.False(bag.WouldWorkOn(party.Members[1], new EvolutionContext { Party = party, Bag = inventory }));

        // On the hurt one it works, and the party stays up while there is more of it
        bag.UseOnTarget(inventory, party, notes.Add, new EvolutionContext { Party = party, Bag = inventory });
        Assert.Equal(25, hurt.CurrentHP);
        Assert.Equal(1, inventory.GetQuantity(Item("Potion")));
        Assert.NotNull(bag.ChoosingFor);

        // On a healthy one it does nothing and nothing is spent
        bag.MoveTarget(1, 0, party.Count);
        bag.UseOnTarget(inventory, party, notes.Add, new EvolutionContext { Party = party, Bag = inventory });
        Assert.Equal("It won't have any effect.", notes.Last());
        Assert.Equal(1, inventory.GetQuantity(Item("Potion")));

        // The last one closes the choice
        hurt.CurrentHP = 1;
        bag.MoveTarget(-1, 0, party.Count);
        bag.UseOnTarget(inventory, party, notes.Add, new EvolutionContext { Party = party, Bag = inventory });
        Assert.Null(bag.ChoosingFor);
        Assert.Equal(0, inventory.GetQuantity(Item("Potion")));

        // A Key Item with nothing to do here says so
        bag.MovePocket(6);
        Assert.Equal(ItemPocket.KeyItems, bag.CurrentPocket);
        bag.Confirm(inventory, party, notes.Add);
        Assert.Null(bag.Actions);
        Assert.Equal("It can't be used here.", notes.Last());

        // The B button leaves the bag
        bag.Cancel();
        Assert.False(bag.IsActive);
    }

    [Fact]
    public void GivingFromTheBagHandsTheItemOverWhateverItIs()
    {
        var turtwig = Mon("Turtwig", 10);
        turtwig.CurrentHP = 5;
        var party = PartyOf(turtwig);
        var inventory = Bag(("Potion", 1), ("Oran Berry", 1));
        var bag = new BagScreen();
        bag.Open();
        bag.MovePocket(1);

        // GIVE, not USE: the Potion is held, not drunk
        bag.Confirm(inventory, party, _ => { });
        bag.MoveCursor(1, 1);
        Assert.Equal(BagAction.Give, bag.Actions![bag.ActionIndex]);
        bag.Confirm(inventory, party, _ => { });
        Assert.True(bag.Giving);
        Assert.Null(bag.WouldWorkOn(turtwig, new EvolutionContext { Party = party, Bag = inventory }));
        bag.UseOnTarget(inventory, party, _ => { }, new EvolutionContext { Party = party, Bag = inventory });
        Assert.Equal("Potion", turtwig.HeldItem?.Name);
        Assert.Equal(5, turtwig.CurrentHP);
        Assert.Equal(0, inventory.GetQuantity(Item("Potion")));

        // Giving something else brings the first back
        bag.BeginTargetChoice(Item("Oran Berry"), give: true);
        Assert.True(bag.Giving);
        bag.UseOnTarget(inventory, party, _ => { }, new EvolutionContext { Party = party, Bag = inventory });
        Assert.Equal("Oran Berry", turtwig.HeldItem?.Name);
        Assert.Equal(1, inventory.GetQuantity(Item("Potion")));

        // With nobody to give it to, the bag says so
        var notes = new List<string>();
        bag.Confirm(inventory, new Party(), notes.Add);
        bag.Confirm(inventory, new Party(), notes.Add);
        Assert.Null(bag.ChoosingFor);
        Assert.Single(notes);
    }

    [Fact]
    public void MedicineHelpsOnlyWhoNeedsIt()
    {
        var p = Mon("Turtwig", 20);
        int full = p.MaxHP;
        var potion = Item("Potion");
        Assert.False(ItemUse.WouldHelp(potion, p));
        Assert.False(ItemUse.Apply(potion, p).Applied);

        p.CurrentHP = full - 30;
        Assert.True(ItemUse.WouldHelp(potion, p));
        Assert.True(ItemUse.Apply(potion, p).Applied);
        Assert.Equal(full - 10, p.CurrentHP);
        // Never past full
        ItemUse.Apply(potion, p);
        Assert.Equal(full, p.CurrentHP);

        // A status: the right cure, or one that cures anything; an Antidote also stops bad poison
        p.Status = StatusCondition.Burn;
        Assert.False(ItemUse.WouldHelp(Item("Antidote"), p));
        Assert.True(ItemUse.WouldHelp(Item("Burn Heal"), p));
        Assert.True(ItemUse.WouldHelp(Item("Full Heal"), p));
        p.Status = StatusCondition.Toxic;
        p.ToxicCounter = 3;
        Assert.True(ItemUse.WouldHelp(Item("Antidote"), p));
        ItemUse.Apply(Item("Antidote"), p);
        Assert.Equal((StatusCondition.None, 0), (p.Status, p.ToxicCounter));
        Assert.False(ItemUse.WouldHelp(Item("Full Heal"), p));

        // Fainted: only a Revive helps, with half its HP; a Max Revive with all of it
        p.CurrentHP = 0;
        p.Status = StatusCondition.Faint;
        Assert.False(ItemUse.WouldHelp(potion, p));
        Assert.False(ItemUse.WouldHelp(Item("Full Heal"), p));
        Assert.False(ItemUse.WouldHelp(Item("Full Restore"), p));
        Assert.True(ItemUse.WouldHelp(Item("Revive"), p));
        ItemUse.Apply(Item("Revive"), p);
        Assert.Equal((full / 2, false), (p.CurrentHP, p.IsFainted));
        Assert.False(ItemUse.WouldHelp(Item("Revive"), p));
        p.CurrentHP = 0;
        ItemUse.Apply(Item("Max Revive"), p);
        Assert.Equal(full, p.CurrentHP);

        // A Full Restore does both
        p.CurrentHP = 1;
        p.Status = StatusCondition.Paralyze;
        ItemUse.Apply(Item("Full Restore"), p);
        Assert.Equal((full, StatusCondition.None), (p.CurrentHP, p.Status));
        Assert.False(ItemUse.WouldHelp(Item("Full Restore"), p));

        // Only what the table says is used on a Pokémon is: medicine, a Rare Candy, the berries that heal
        Assert.True(ItemUse.IsUsedOnPokemon(potion));
        Assert.True(ItemUse.IsUsedOnPokemon(Item("Rare Candy")));
        Assert.True(ItemUse.IsUsedOnPokemon(Item("Oran Berry")));
        Assert.False(ItemUse.IsUsedOnPokemon(Item("Poké Ball")));
        Assert.False(ItemUse.IsUsedOnPokemon(Item("Razz Berry")));
        Assert.False(ItemUse.Apply(Item("Poké Ball"), p).Applied);
    }

    [Fact]
    public void ItemsOfAKindShareAShapeAndTellThemselvesApartByColour()
    {
        static string Key(ItemData item)
        {
            var icon = PixelArtGenerator.ItemIcon(item);
            var text = new System.Text.StringBuilder();
            for (int y = 0; y < icon.Height; y++)
                for (int x = 0; x < icon.Width; x++)
                {
                    var t = icon.Get(x, y);
                    text.Append(t.A == 0 ? 0 : t.R * 65536 + t.G * 256 + t.B).Append(';');
                }
            return text.ToString();
        }
        static string Shape(ItemData item)
        {
            var icon = PixelArtGenerator.ItemIcon(item);
            var text = new System.Text.StringBuilder();
            for (int y = 0; y < icon.Height; y++)
                for (int x = 0; x < icon.Width; x++)
                    text.Append(icon.IsOpaque(x, y) ? '#' : '.');
            return text.ToString();
        }

        string pouch = Shape(Item("Escape Rope"));
        // A kind has its own shape, not the pouch
        foreach (string name in new[] { "TM01", "Oran Berry", "Old Rod", "X Attack", "Fire Stone", "Rare Candy", "Potion", "Revive" })
            Assert.NotEqual(pouch, Shape(Item(name)));
        Assert.All(ItemDatabase.GetAll().Where(i => i.Pocket == ItemPocket.Mail), mail => Assert.NotEqual(pouch, Shape(mail)));

        // A TM's disc is the colour of its move's type: two of one type look alike, two of different types don't
        var byType = ItemDatabase.GetAll().Where(i => i.Name.StartsWith("TM") && !string.IsNullOrEmpty(i.TeachesMove))
            .GroupBy(i => MoveDatabase.Get(i.TeachesMove!).Type).Where(g => g.Count() >= 2).Take(4).ToList();
        Assert.True(byType.Count >= 2);
        foreach (var group in byType) Assert.Equal(Key(group.First()), Key(group.Last()));
        Assert.NotEqual(Key(byType[0].First()), Key(byType[1].First()));
        // An HM has its rim
        var hm = Item("HM01");
        var sameTypeTm = ItemDatabase.GetAll().FirstOrDefault(i => i.Name.StartsWith("TM") && !string.IsNullOrEmpty(i.TeachesMove)
            && MoveDatabase.Get(i.TeachesMove!).Type == MoveDatabase.Get(hm.TeachesMove!).Type);
        if (sameTypeTm != null) Assert.NotEqual(Key(hm), Key(sameTypeTm));

        // The stones are gems of their own colours
        Assert.Equal(Shape(Item("Fire Stone")), Shape(Item("Water Stone")));
        Assert.NotEqual(Key(Item("Fire Stone")), Key(Item("Water Stone")));
    }

    // ------------------------------------------------------------------ the shop

    [Fact]
    public void AShopAsksHowManyAndSellsWhatTheMoneyBuys()
    {
        var shop = new ShopScreen();
        shop.Open("Sandgem Poké Mart", start: ShopMode.Buying);
        Assert.Equal("SANDGEM POKÉ MART", shop.Name);
        Assert.True(shop.Stock.Count >= 4);
        var notes = new List<string>();
        var inventory = new Inventory();
        var potion = shop.Stock.First(i => i.Name == "Potion");
        shop.SelectedIndex = shop.Stock.ToList().IndexOf(potion);
        int money = potion.Price * 3 + 10;

        Assert.Equal(3, ShopScreen.MostAffordable(potion, money));
        Assert.Equal(0, ShopScreen.MostAffordable(potion, potion.Price - 1));
        Assert.Equal(ShopScreen.MostAtOnce, ShopScreen.MostAffordable(potion, potion.Price * 500));

        // The first press asks; nothing is bought yet
        Assert.Equal(0, shop.Confirm(inventory, money, notes.Add));
        Assert.True(shop.ChoosingQuantity);
        Assert.Equal(1, shop.Quantity);
        Assert.Empty(notes);

        // Left and right by one, wrapping between one and the most the money buys
        shop.Move(1, 0, money);
        Assert.Equal(2, shop.Quantity);
        shop.Move(1, 0, money);
        shop.Move(1, 0, money);
        Assert.Equal(1, shop.Quantity);
        shop.Move(-1, 0, money);
        Assert.Equal(3, shop.Quantity);
        // Up and down belong to the number too: the list doesn't move meanwhile
        int before = shop.SelectedIndex;
        shop.Move(0, 1, money);
        Assert.Equal((before, 1), (shop.SelectedIndex, shop.Quantity));

        // The second press buys that many and says what it cost
        shop.Move(1, 0, money);
        // The second press buys that many: the money goes down by what they cost
        int change = shop.Confirm(inventory, money, notes.Add);
        Assert.Equal(-potion.Price * 2, change);
        Assert.Equal(2, inventory.GetQuantity(potion));
        Assert.False(shop.ChoosingQuantity);
        Assert.Single(notes);

        // Up and down by ten, stopping at the ends before wrapping
        int rich = potion.Price * 25;
        shop.Confirm(inventory, rich, notes.Add);
        shop.Move(0, -1, rich);
        Assert.Equal(11, shop.Quantity);
        shop.Move(0, -1, rich);
        shop.Move(0, -1, rich);
        Assert.Equal(25, shop.Quantity);
        shop.Move(0, -1, rich);
        Assert.Equal(1, shop.Quantity);
        shop.Move(0, 1, rich);
        Assert.Equal(25, shop.Quantity);
        shop.Move(0, 1, rich);
        Assert.Equal(15, shop.Quantity);

        // The B button takes the question away, then leaves the shop
        shop.Cancel();
        Assert.False(shop.ChoosingQuantity);
        Assert.True(shop.IsActive);

        // Too poor for even one: it says so and doesn't ask
        Assert.Equal(0, shop.Confirm(inventory, potion.Price - 1, notes.Add));
        Assert.False(shop.ChoosingQuantity);
        Assert.Equal("You don't have enough money.", notes.Last());

        // Out of the list to the first question, and out
        shop.Cancel();
        Assert.Equal(ShopMode.Choosing, shop.Mode);
        shop.Cancel();
        Assert.False(shop.IsActive);
    }

    [Fact]
    public void AShopsCursorWrapsRoundItsStock()
    {
        var shop = new ShopScreen();
        shop.Open(start: ShopMode.Buying);
        Assert.Equal("POKÉ MART", shop.Name);
        shop.Move(0, -1, 0);
        Assert.Equal(shop.Stock.Count - 1, shop.SelectedIndex);
        shop.Move(0, 1, 0);
        Assert.Equal(0, shop.SelectedIndex);
        // Sideways does nothing in the list
        shop.Move(1, 0, 0);
        Assert.Equal(0, shop.SelectedIndex);
        Assert.Equal(shop.Stock[0], shop.Selected);

        // A key held down runs to the end of the stock and stops there, where a press goes round
        int last = shop.Stock.Count - 1;
        shop.Move(0, -1, 0, held: true);
        Assert.Equal(0, shop.SelectedIndex);
        shop.Move(0, 1, 0, held: true);
        Assert.Equal(1, shop.SelectedIndex);
        for (int i = 0; i < shop.Stock.Count + 3; i++) shop.Move(0, 1, 0, held: true);
        Assert.Equal(last, shop.SelectedIndex);
        shop.Move(0, 1, 0);
        Assert.Equal(0, shop.SelectedIndex);
    }

    // ------------------------------------------------------------------ the Pokédex

    [Fact]
    public void ThePokedexSwitchesBetweenTheDexesOfTheRegionsTheGameHasEntered()
    {
        var kanto = RegionDatabase.Get("Kanto")!;
        var pokedex = new Pokedex();
        var dex = new PokedexScreen();
        dex.Open(pokedex, null, RegionDatabase.First);
        dex.OpenSearch();
        Assert.DoesNotContain(PokedexSearchRow.Mode, dex.SearchRows);   // one Pokédex: nothing to switch to

        pokedex.Enter(kanto);
        pokedex.RegisterSeen(PokemonDatabase.Get("Bulbasaur")!.DexNumber);
        dex.Open(pokedex, null, kanto);
        Assert.Equal(Pokedex.Sinnoh, dex.Mode);   // the screen remembers its listing
        dex.OpenSearch();
        Assert.Equal(PokedexSearchRow.Mode, dex.SearchRows[0]);
        Assert.Equal("Sinnoh", dex.ValueOf(PokedexSearchRow.Mode));
        dex.Sideways(1);
        Assert.Equal("Kanto", dex.ValueOf(PokedexSearchRow.Mode));
        dex.Search();
        Assert.Equal("kanto", dex.Mode);
        Assert.Equal(Enumerable.Range(1, 151), dex.Rows.Select(r => r.Number));
        Assert.Equal("Bulbasaur", dex.Species[0].Name);
        Assert.Same(kanto, dex.AreaRegion);

        // The National listing draws the region the player stands in; a regional one its own
        pokedex.UnlockNational();
        dex.Open(pokedex, null, RegionDatabase.First);
        dex.OpenSearch();
        dex.Sideways(1);   // kanto to national
        dex.Search();
        Assert.Equal(Pokedex.National, dex.Mode);
        Assert.Same(RegionDatabase.First, dex.AreaRegion);
        Assert.Equal(1025 + PokemonDatabase.Ours().Count, dex.Rows.Count);
    }

    [Fact]
    public void ThePokedexOpensOnTheFirstSpeciesSeenAndJumpsByTen()
    {
        var pokedex = new Pokedex();
        var dex = new PokedexScreen();
        dex.Open(pokedex);
        Assert.Equal(0, dex.SelectedIndex);
        // Platinum's own Sinnoh Pokédex, in its order
        Assert.Equal(Pokedex.Sinnoh, dex.Mode);
        Assert.Equal(Enumerable.Range(1, 210), dex.Rows.Select(r => r.Number));
        Assert.Equal("Turtwig", dex.Species[0].Name);

        pokedex.RegisterSeen(396);   // Starly, No. 10 in Sinnoh
        pokedex.RegisterCaught(390); // Chimchar, No. 4
        dex.Open(pokedex);
        Assert.Equal("Chimchar", dex.Species[dex.SelectedIndex].Name);
        Assert.InRange(dex.SelectedIndex, dex.FirstRow, dex.FirstRow + PokedexScreen.VisibleRows - 1);

        dex.Move(1);
        Assert.Equal(5, dex.Rows[dex.SelectedIndex].Number);
        dex.Move(PokedexScreen.Jump);
        Assert.Equal(15, dex.Rows[dex.SelectedIndex].Number);
        dex.Move(-PokedexScreen.Jump);
        dex.Move(-1);
        Assert.Equal("Chimchar", dex.Species[dex.SelectedIndex].Name);
        Assert.InRange(dex.SelectedIndex, dex.FirstRow, dex.FirstRow + PokedexScreen.VisibleRows - 1);

        // A step wraps round the ends; a jump stops at them
        dex.SelectedIndex = 0;
        dex.Move(-PokedexScreen.Jump);
        Assert.Equal(0, dex.SelectedIndex);
        dex.Move(-1);
        Assert.Equal(dex.Rows.Count - 1, dex.SelectedIndex);
        Assert.Equal(dex.Rows.Count - PokedexScreen.VisibleRows, dex.FirstRow);
        dex.Move(PokedexScreen.Jump);
        Assert.Equal(dex.Rows.Count - 1, dex.SelectedIndex);
        dex.Move(1);
        Assert.Equal((0, 0), (dex.SelectedIndex, dex.FirstRow));
    }

    [Fact]
    public void APokedexEntryHasFivePagesAndStepsThroughTheSpeciesSeen()
    {
        var pokedex = new Pokedex();
        foreach (int n in new[] { 387, 396, 399 }) pokedex.RegisterSeen(n);   // Turtwig, Starly, Bidoof
        var dex = new PokedexScreen();
        dex.Open(pokedex);
        Assert.Equal("Turtwig", dex.Selected!.Value.Species.Name);

        // An unseen species has no entry to open
        dex.Move(1);
        dex.Confirm();
        Assert.Equal(PokedexFocus.List, dex.Focus);
        dex.Move(-1);

        dex.Confirm();
        Assert.Equal((PokedexFocus.Entry, PokedexPage.Info), (dex.Focus, dex.Page));
        dex.Sideways(1);
        Assert.Equal(PokedexPage.Area, dex.Page);
        dex.Sideways(1);
        Assert.Equal(PokedexPage.Cry, dex.Page);
        dex.Sideways(1);
        Assert.Equal(PokedexPage.Size, dex.Page);
        dex.Sideways(1);
        Assert.Equal(PokedexPage.Tasks, dex.Page);
        dex.Sideways(1);
        Assert.Equal(PokedexPage.Info, dex.Page);
        Assert.Equal(new[] { PokedexPage.Info, PokedexPage.Area, PokedexPage.Cry, PokedexPage.Size, PokedexPage.Tasks }, dex.PagesOf(dex.Selected));
        dex.Sideways(-1);
        Assert.Equal(PokedexPage.Tasks, dex.Page);
        dex.Sideways(-1);
        Assert.Equal(PokedexPage.Size, dex.Page);

        // Up and down skip the species not seen, and wrap
        dex.Move(1);
        Assert.Equal("Starly", dex.Selected!.Value.Species.Name);
        dex.Move(1);
        Assert.Equal("Bidoof", dex.Selected!.Value.Species.Name);
        dex.Move(1);
        Assert.Equal("Turtwig", dex.Selected!.Value.Species.Name);
        Assert.Equal(PokedexPage.Size, dex.Page);

        // B goes back to the list, which shows the first page again
        dex.Cancel();
        Assert.Equal((PokedexFocus.List, PokedexPage.Info), (dex.Focus, dex.Page));
        dex.Cancel();
        Assert.False(dex.IsActive);
    }

    [Fact]
    public void TheCryPageStepsThroughItsRowsPlaysAndGoesBack()
    {
        var pokedex = new Pokedex();
        pokedex.RegisterSeen(396);   // Starly
        var dex = new PokedexScreen();
        dex.Open(pokedex);
        dex.Confirm();
        dex.Sideways(1); dex.Sideways(1);
        Assert.Equal(PokedexPage.Cry, dex.Page);
        var heard = AudioManager.Listen();
        try
        {
            // A moves into the rows, with nothing bent and nothing playing
            dex.Confirm();
            Assert.Equal((PokedexFocus.Cry, PokedexCryRow.Pitch), (dex.Focus, dex.CryRow));
            Assert.True(dex.Shape.IsPlain);
            Assert.False(dex.CryPlaying);

            // Pitch: a semitone a press, stopping at each end of its range
            dex.Sideways(1);
            Assert.Equal(1, dex.Shape.Pitch);
            for (int i = 0; i < 50; i++) dex.Sideways(-1);
            Assert.Equal(CryShape.LowestPitch, dex.Shape.Pitch);
            for (int i = 0; i < 50; i++) dex.Sideways(1);
            Assert.Equal(CryShape.HighestPitch, dex.Shape.Pitch);

            // The switch: a chorus from nothing to its most, then A makes it a pan, from the left to the right
            dex.Move(1);
            Assert.Equal(PokedexCryRow.Stereo, dex.CryRow);
            for (int i = 0; i < 20; i++) dex.Sideways(1);
            Assert.Equal((CryStereo.Chorus, CryShape.MostChorus), (dex.Shape.Stereo, dex.Shape.StereoAmount));
            dex.Sideways(-1);
            Assert.Equal(CryShape.MostChorus - 1, dex.Shape.StereoAmount);
            dex.Confirm();
            Assert.Equal((CryStereo.Pan, 0), (dex.Shape.Stereo, dex.Shape.StereoAmount));
            for (int i = 0; i < 20; i++) dex.Sideways(-1);
            Assert.Equal(-CryShape.FurthestPan, dex.Shape.StereoAmount);
            Assert.Equal(-1f, dex.Shape.PanPosition);
            for (int i = 0; i < 20; i++) dex.Sideways(1);
            Assert.Equal(CryShape.FurthestPan, dex.Shape.StereoAmount);

            // The dial: a reverb or a filter by notches, A switches which, and it holds at its ends
            dex.Move(1);
            Assert.Equal(PokedexCryRow.Room, dex.CryRow);
            for (int i = 0; i < 30; i++) dex.Sideways(1);
            Assert.Equal((CryRoom.Reverb, CryShape.MostRoom), (dex.Shape.Room, dex.Shape.RoomAmount));
            dex.Confirm();
            Assert.Equal(CryRoom.Filter, dex.Shape.Room);
            for (int i = 0; i < 30; i++) dex.Sideways(-1);
            Assert.Equal(0, dex.Shape.RoomAmount);

            // Loop: left, right and A each turn it
            dex.Move(1);
            Assert.Equal(PokedexCryRow.Loop, dex.CryRow);
            dex.Sideways(1);
            Assert.True(dex.Loop);
            dex.Confirm();
            Assert.False(dex.Loop);

            // Play: A plays the cry as shaped, and the playhead runs on the screen's own clock
            dex.Move(1);
            Assert.Equal(PokedexCryRow.Play, dex.CryRow);
            dex.Confirm();
            Assert.True(dex.CryPlaying);
            Assert.Contains(heard.ToList(), h => h.StartsWith("cry Starly shaped p12 "));
            float length = (float)dex.ShapedCry()!.Duration;
            dex.AdvanceCry(length * 0.5f);
            Assert.InRange(dex.CryPlayhead, 0.49f, 0.51f);
            dex.AdvanceCry(length);
            Assert.False(dex.CryPlaying);

            // With the loop on, the cry is played again as it ends, until B goes back to the pages
            dex.Move(-1);
            dex.Sideways(1);
            Assert.True(dex.Loop);
            dex.Move(1);
            dex.Confirm();
            int before = heard.Count;
            dex.AdvanceCry(length * 1.01f);
            Assert.True(dex.CryPlaying && dex.CryPlayhead < 0.1f);
            Assert.True(heard.Count > before);
            dex.Cancel();
            Assert.Equal((PokedexFocus.Entry, PokedexPage.Cry), (dex.Focus, dex.Page));
            Assert.False(dex.CryPlaying);
        }
        finally
        {
            AudioManager.StopListening();
        }
        dex.Cancel();
        Assert.Equal(PokedexFocus.List, dex.Focus);
        Assert.True(dex.Shape.IsPlain);
    }

    [Fact]
    public void TheFormsPageWaitsForTheUpgradeAndShowsEachLookSeenAsACard()
    {
        Pokemon Seen(string species, Gender gender, string? form = null)
        {
            var p = Scenario.Mon(species, 20, "Tackle");
            p.Gender = gender;
            if (form != null) p.ChangeForm(form);
            return p;
        }
        var pokedex = new Pokedex();
        pokedex.RegisterSeen(Seen("Shellos", Gender.Female, "Shellos-East"));
        pokedex.RegisterSeen(Seen("Shellos", Gender.Male, "Shellos-East"));
        pokedex.RegisterSeen(Seen("Shellos", Gender.Male));
        foreach (var letter in Enumerable.Range(0, 28).Select(i => i == 0 ? null : PokemonDatabase.Get("Unown")!.Forms!.ElementAt(i - 1).Name))
            pokedex.RegisterSeen(Seen("Unown", Gender.Genderless, letter));
        pokedex.RegisterSeen(Scenario.Mon("Bidoof", 5, "Tackle"));

        var dex = new PokedexScreen();
        dex.Open(pokedex);
        void Pick(string name) => dex.SelectedIndex = dex.Rows.ToList().FindIndex(r => r.Species.Name == name);
        Pick("Shellos");
        dex.Confirm();

        // Before the upgrade there are five pages (TASKS last) and none is FORMS
        Assert.Equal(5, dex.PagesOf(dex.Selected).Count);
        Assert.DoesNotContain(PokedexPage.Forms, dex.PagesOf(dex.Selected));
        dex.Cancel();

        // After it, FORMS is the fifth
        dex.FormsKnown = true;
        dex.Open(pokedex);
        Pick("Shellos");
        dex.Confirm();
        Assert.Equal(new[] { PokedexPage.Info, PokedexPage.Area, PokedexPage.Cry, PokedexPage.Size, PokedexPage.Forms, PokedexPage.Tasks }, dex.PagesOf(dex.Selected));
        for (int i = 0; i < 4; i++) dex.Sideways(1);
        Assert.Equal(PokedexPage.Forms, dex.Page);

        // A moves into the cards: a card for each look, in the order seen, a sea and a gender each
        dex.Confirm();
        Assert.Equal(PokedexFocus.Forms, dex.Focus);
        Assert.Equal(new[] { new SeenLook("Shellos-East", Gender.Female), new SeenLook("Shellos-East", Gender.Male), new SeenLook("Shellos", Gender.Male) }, dex.Looks);
        Assert.Equal(dex.Looks[0], dex.LookChosen);
        dex.Sideways(1);
        Assert.Equal(1, dex.FormsIndex);
        dex.Sideways(1); dex.Sideways(1);
        Assert.Equal(0, dex.FormsIndex);
        dex.Sideways(-1);
        Assert.Equal(2, dex.FormsIndex);
        // Three cards are one row: up and down stay where they are
        dex.Move(1); dex.Move(-1);
        Assert.Equal(2, dex.FormsIndex);
        // A turns to the look's next written entry
        Assert.Equal(0, dex.FormsEntry);
        dex.Confirm();
        Assert.Equal(1, dex.FormsEntry);
        dex.Sideways(1);
        Assert.Equal(0, dex.FormsEntry);

        // B goes back to the tabs, B again to the list
        dex.Cancel();
        Assert.Equal((PokedexFocus.Entry, PokedexPage.Forms), (dex.Focus, dex.Page));
        dex.Cancel();
        Assert.Equal(PokedexFocus.List, dex.Focus);

        // Unown's twenty-eight marks fill four rows of eight, the grid scrolling two at a time; up and down stop at its ends
        Pick("Unown");
        dex.Confirm();
        while (dex.Page != PokedexPage.Forms) dex.Sideways(1);
        dex.Confirm();
        Assert.Equal(28, dex.Looks.Count);
        Assert.Equal((0, 0), (dex.FormsIndex, dex.FormsFirstRow));
        dex.Move(1);
        Assert.Equal((8, 0), (dex.FormsIndex, dex.FormsFirstRow));
        dex.Move(1);
        Assert.Equal((16, 1), (dex.FormsIndex, dex.FormsFirstRow));
        dex.Move(1);
        Assert.Equal((24, 2), (dex.FormsIndex, dex.FormsFirstRow));
        dex.Move(1);
        Assert.Equal((24, 2), (dex.FormsIndex, dex.FormsFirstRow));
        dex.Move(-1);
        Assert.Equal((16, 2), (dex.FormsIndex, dex.FormsFirstRow));
        // The last row holds four, so a card past them takes the last
        dex.Sideways(1); dex.Sideways(1); dex.Sideways(1); dex.Sideways(1); dex.Sideways(1);
        dex.Move(1);
        Assert.Equal(27, dex.FormsIndex);
        Assert.Equal("Unown", dex.Looks[0].Name);
        Assert.Equal(28, dex.Looks.Select(l => l.Name).Distinct().Count());

        // Moving to another species forgets the cursor, and a species seen with one look has one card
        dex.Cancel();
        dex.Move(1);
        Assert.Equal(0, dex.FormsIndex);
        Pick("Bidoof");
        dex.Move(0);
        dex.Cancel();
        dex.Cancel();
        Pick("Bidoof");
        dex.Confirm();
        while (dex.Page != PokedexPage.Forms) dex.Sideways(1);
        dex.Confirm();
        Assert.Single(dex.Looks);
    }

    [Fact]
    public void AKeyHeldInThePokedexRunsToTheEndAndStopsThere()
    {
        var pokedex = new Pokedex();
        foreach (int n in new[] { 387, 396, 399 }) pokedex.RegisterSeen(n);   // Turtwig, Starly, Bidoof
        var dex = new PokedexScreen();
        dex.Open(pokedex);
        int last = dex.Rows.Count - 1;

        // A held key's steps go on a species at a time and stop at the last, where a press wraps round
        for (int i = 0; i < 3; i++) dex.Move(1, held: true);
        Assert.Equal(3, dex.SelectedIndex);
        for (int i = 0; i < dex.Rows.Count; i++) dex.Move(1, held: true);
        Assert.Equal(last, dex.SelectedIndex);
        Assert.InRange(dex.SelectedIndex, dex.FirstRow, dex.FirstRow + PokedexScreen.VisibleRows - 1);
        dex.Move(1);
        Assert.Equal(0, dex.SelectedIndex);
        dex.Move(-1, held: true);
        Assert.Equal(0, dex.SelectedIndex);

        // Left and right held go ten at a time, and stop at the ends as they always did
        dex.Sideways(1, held: true);
        dex.Sideways(1, held: true);
        Assert.Equal(2 * PokedexScreen.Jump, dex.SelectedIndex);
        for (int i = 0; i < dex.Rows.Count; i++) dex.Sideways(-1, held: true);
        Assert.Equal(0, dex.SelectedIndex);

        // In an entry a held key stops at the last species seen, where a press goes round to the first
        dex.Confirm();
        Assert.Equal(PokedexFocus.Entry, dex.Focus);
        dex.Move(1, held: true);
        Assert.Equal("Starly", dex.Selected!.Value.Species.Name);
        dex.Move(1, held: true);
        dex.Move(1, held: true);
        Assert.Equal("Bidoof", dex.Selected!.Value.Species.Name);
        dex.Move(1);
        Assert.Equal("Turtwig", dex.Selected!.Value.Species.Name);
        dex.Move(-1, held: true);
        Assert.Equal("Turtwig", dex.Selected!.Value.Species.Name);
    }

    [Fact]
    public void ThePokedexSearchFindsAndSortsAmongTheSpeciesSeen()
    {
        var pokedex = new Pokedex();
        foreach (string name in new[] { "Turtwig", "Starly", "Staraptor", "Bidoof", "Shinx", "Kricketot" }) pokedex.RegisterCaught(PokemonDatabase.Get(name)!.DexNumber);
        var dex = new PokedexScreen();
        dex.Open(pokedex);

        dex.OpenSearch();
        Assert.Equal(PokedexFocus.Search, dex.Focus);
        // No choice of Pokédex until the National one is open
        Assert.Equal(PokedexSearchRow.Order, dex.SearchRows[0]);
        Assert.DoesNotContain(PokedexSearchButton.Diploma, dex.Buttons);

        dex.Sideways(1);
        Assert.Equal("A to Z", dex.ValueOf(PokedexSearchRow.Order));
        dex.Move(1);   // Name
        dex.Move(1);   // Type
        Assert.Equal(PokedexSearchRow.Type1, dex.SearchRows[dex.SearchIndex]);
        for (int i = 0; i <= Array.IndexOf(PokedexScreen.SearchTypes, PokemonType.Flying); i++) dex.Sideways(1);
        Assert.Equal("Flying", dex.ValueOf(PokedexSearchRow.Type1));
        dex.Sideways(-1);
        dex.Sideways(1);
        Assert.Equal(PokemonType.Flying, dex.Draft.Type1);

        // The buttons: SEARCH runs it
        while (dex.SearchRows[dex.SearchIndex] != PokedexSearchRow.Buttons) dex.Move(1);
        dex.Confirm();
        Assert.Equal(PokedexFocus.List, dex.Focus);
        Assert.NotNull(dex.Results);
        Assert.Equal(new[] { "Staraptor", "Starly" }, dex.Species.Select(s => s.Name));

        // B goes back to the whole Pokédex, on the species chosen there
        dex.Cancel();
        Assert.Null(dex.Results);
        Assert.Equal(210, dex.Rows.Count);
        Assert.Equal("Staraptor", dex.Selected!.Value.Species.Name);
        Assert.True(dex.IsActive);

        // RESET clears the search; a plain search is the whole list
        dex.OpenSearch();
        while (dex.SearchRows[dex.SearchIndex] != PokedexSearchRow.Buttons) dex.Move(1);
        dex.Sideways(1);
        dex.Confirm();   // RESET
        Assert.True(dex.Draft.IsPlain);
        dex.Search();
        Assert.Null(dex.Results);
        Assert.Equal(210, dex.Rows.Count);
    }

    [Fact]
    public void TheNationalPokedexIsChosenInTheSearchOnceItIsOpen()
    {
        var pokedex = new Pokedex();
        pokedex.RegisterCaught(1);
        pokedex.UnlockNational();
        var dex = new PokedexScreen();
        dex.Open(pokedex);
        dex.OpenSearch();
        Assert.Equal(PokedexSearchRow.Mode, dex.SearchRows[0]);
        Assert.Equal("Sinnoh", dex.ValueOf(PokedexSearchRow.Mode));
        dex.Sideways(1);
        Assert.Equal("National", dex.ValueOf(PokedexSearchRow.Mode));
        dex.Search();
        Assert.Equal((Pokedex.National, 1025 + PokemonDatabase.Ours().Count), (dex.Mode, dex.Rows.Count));
        Assert.Equal("Bulbasaur", dex.Species[0].Name);

        // The screen remembers the Pokédex it showed, but not one the player can no longer open
        dex.Open(pokedex);
        Assert.Equal(Pokedex.National, dex.Mode);
        dex.Open(new Pokedex());
        Assert.Equal(Pokedex.Sinnoh, dex.Mode);
    }

    [Fact]
    public void ADiplomaIsShownOnceThePokedexIsCompleteAndAgainFromTheSearch()
    {
        var pokedex = new Pokedex();
        foreach (var e in Pokedex.Entries(Pokedex.Sinnoh)) pokedex.RegisterSeen(e.Species.DexNumber);
        var dex = new PokedexScreen();
        dex.Open(pokedex);
        Assert.Equal((PokedexFocus.Diploma, Pokedex.Sinnoh), (dex.Focus, dex.ShownDiploma));
        dex.Confirm();
        Assert.Equal(PokedexFocus.List, dex.Focus);

        // Given once
        dex.Open(pokedex);
        Assert.Equal(PokedexFocus.List, dex.Focus);

        // Shown again from the search panel
        dex.OpenSearch();
        Assert.Contains(PokedexSearchButton.Diploma, dex.Buttons);
        while (dex.SearchRows[dex.SearchIndex] != PokedexSearchRow.Buttons) dex.Move(1);
        dex.Sideways(-1);   // from SEARCH round to DIPLOMA
        dex.Confirm();
        Assert.Equal(PokedexFocus.Diploma, dex.Focus);
        dex.Cancel();
        Assert.Equal(PokedexFocus.Search, dex.Focus);
    }

    // ------------------------------------------------------------------ the Trainer Card and saving

    [Theory]
    [InlineData(0, "00000")]
    [InlineData(7, "00007")]
    [InlineData(24391, "24391")]
    [InlineData(65535, "65535")]
    public void ATrainersNumberIsPrintedInFiveDigits(int id, string printed) => Assert.Equal(printed, TrainerCardScreen.FormatId(id));

    [Fact]
    public void ASaveKeepsWhoThePlayerIs()
    {
        var save = new SaveData { PlayerName = "Maya", Look = PlayerLook.Girl, TrainerId = 41350, Started = new DateTime(2026, 10, 4) };
        var read = JsonSerializer.Deserialize<SaveData>(JsonSerializer.Serialize(save))!;
        Assert.Equal(("Maya", PlayerLook.Girl, 41350, new DateTime(2026, 10, 4)), (read.PlayerName, read.Look, read.TrainerId, read.Started!.Value));

        // A save from before any of it was recorded is the boy, with no number or day yet
        var old = JsonSerializer.Deserialize<SaveData>("{\"PlayerName\":\"Lucas\"}")!;
        Assert.Equal((PlayerLook.Boy, 0, (DateTime?)null), (old.Look, old.TrainerId, old.Started));
    }

    [Fact]
    public void SavingAsksFirstAndSaysSoAfterwards()
    {
        var screen = new SaveScreen();
        var summary = new SaveData { PlayerName = "Lucas" };
        screen.Open(summary);
        Assert.True(screen.IsActive);
        Assert.Same(summary, screen.Summary);
        Assert.Equal("SAVE", SaveScreen.Answers[screen.AnswerIndex]);
        Assert.False(screen.TakeRequest());
        // It names the slot the game is saved in (plan 12 · Q2): the first unless it is told another
        Assert.Equal((1, "Save the game in slot 1?"), (screen.Slot, SaveScreen.Question(screen.Slot)));
        screen.Cancel();
        screen.Open(summary, 3);
        Assert.Equal((3, "Save the game in slot 3?"), (screen.Slot, SaveScreen.Question(screen.Slot)));

        // CANCEL leaves without saving
        screen.Move(1);
        screen.Move(1);
        Assert.Equal("CANCEL", SaveScreen.Answers[screen.AnswerIndex]);
        screen.Confirm();
        Assert.False(screen.IsActive);
        Assert.False(screen.TakeRequest());

        // SAVE asks the game to save, once
        screen.Open(summary);
        screen.Confirm();
        Assert.True(screen.IsActive);
        Assert.True(screen.TakeRequest());
        Assert.False(screen.TakeRequest());
        Assert.False(screen.Saved);

        // Once the game has saved, the panel says so for a moment and goes by itself
        screen.MarkSaved();
        Assert.True(screen.Saved);
        screen.Move(1);
        Assert.Equal(0, screen.AnswerIndex);
        for (float t = 0; t < SaveScreen.SavedTime - 0.1f; t += Frame) screen.Advance(Frame);
        Assert.True(screen.IsActive);
        for (float t = 0; t < 0.2f; t += Frame) screen.Advance(Frame);
        Assert.False(screen.IsActive);
        // It slides away before it is gone
        Assert.True(screen.Visible);
        for (float t = 0; t < 0.3f; t += Frame) screen.Advance(Frame);
        Assert.False(screen.Visible);

        // Or any button sends it away at once, without saving twice
        screen.Open(summary);
        screen.Confirm();
        screen.TakeRequest();
        screen.MarkSaved();
        screen.Confirm();
        Assert.False(screen.IsActive);
        Assert.False(screen.TakeRequest());

        // The B button backs out before saving
        screen.Open(summary);
        screen.Cancel();
        Assert.False(screen.IsActive);
        Assert.False(screen.TakeRequest());
    }

    // ------------------------------------------------------------------ PC boxes

    [Fact]
    public void TheStorageCursorGoesFromThePartyIntoTheBoxAndUpToItsName()
    {
        var pc = new PCScreen();
        pc.Open();
        Assert.Equal((StorageZone.Party, 0), (pc.Zone, pc.PartyIndex));

        // Up and down the party, wrapping
        pc.Move(0, -1, 3);
        Assert.Equal(2, pc.PartyIndex);
        pc.Move(0, 1, 3);
        pc.Move(0, 1, 3);
        Assert.Equal(1, pc.PartyIndex);

        // Right: into the box at the row beside that card, in its first column
        pc.Move(1, 0, 3);
        Assert.Equal((StorageZone.Box, PCScreen.Columns), (pc.Zone, pc.Cell));
        pc.Move(1, 0, 3);
        pc.Move(0, 1, 3);
        Assert.Equal(2 * PCScreen.Columns + 1, pc.Cell);

        // Back off its left edge to the party, to the card beside that row (or the last there is)
        pc.Move(-1, 0, 3);
        pc.Move(-1, 0, 3);
        Assert.Equal((StorageZone.Party, 2), (pc.Zone, pc.PartyIndex));
        // Left from the party comes in at the box's far side
        pc.Move(-1, 0, 3);
        Assert.Equal((StorageZone.Box, 2 * PCScreen.Columns + PCScreen.Columns - 1), (pc.Zone, pc.Cell));
        // And off its right edge is the party again
        pc.Move(1, 0, 3);
        Assert.Equal(StorageZone.Party, pc.Zone);

        // Up from the top row to the box's name, where left and right change box, round and round
        pc.Move(1, 0, 3);
        pc.Move(0, -1, 3);
        pc.Move(0, -1, 3);
        Assert.Equal(0, pc.Cell);
        pc.Move(0, -1, 3);
        Assert.Equal((StorageZone.BoxName, 0), (pc.Zone, pc.Box));
        pc.Move(-1, 0, 3);
        Assert.Equal(pc.BoxCount - 1, pc.Box);
        pc.Move(1, 0, 3);
        pc.Move(1, 0, 3);
        Assert.Equal(1, pc.Box);
        // Down again into the top row; up from the name into the last row
        pc.Move(0, 1, 3);
        Assert.Equal((StorageZone.Box, 0), (pc.Zone, pc.Cell));
        pc.Move(0, -1, 3);
        pc.Move(0, -1, 3);
        Assert.Equal((StorageZone.Box, (PCScreen.Rows - 1) * PCScreen.Columns), (pc.Zone, pc.Cell));
        // Down from the last row is the name too
        pc.Move(0, 1, 3);
        Assert.Equal(StorageZone.BoxName, pc.Zone);

        Assert.Equal(30, PCScreen.BoxSize);
        Assert.Equal(18, pc.BoxCount);
    }

    [Fact]
    public void PokemonArePutInStorageAndTakenOut()
    {
        var turtwig = Mon("Turtwig", 5);
        var starly = Mon("Starly", 4);
        var party = PartyOf(turtwig, starly);
        var pc = new PcBoxes();
        var notes = new List<string>();
        var screen = new PCScreen();
        screen.Open(pc);
        Assert.Same(turtwig, screen.Under(party, pc));

        // A on a member of the team opens what can be done with it; STORE puts it in the box on the screen
        screen.Confirm(party, pc, notes.Add);
        Assert.Equal(new[] { PcAction.Move, PcAction.Store, PcAction.Summary, PcAction.Mark, PcAction.Release, PcAction.Cancel }, screen.Menu);
        screen.Choose(PcAction.Store, party, pc, notes.Add);
        Assert.Equal(new[] { starly }, party.Members);
        Assert.Same(turtwig, pc[0, 0]);
        Assert.Contains("Box 1", notes.Last());

        // Never the last one able to battle
        screen.Choose(PcAction.Store, party, pc, notes.Add);
        Assert.Single(party.Members);
        Assert.Equal("That's your last Pokémon able to battle!", notes.Last());

        // WITHDRAW takes it out of its place onto the team, healed
        turtwig.CurrentHP = 1;
        screen.Move(1, 0, party.Count);
        Assert.Same(turtwig, screen.Under(party, pc));
        screen.Choose(PcAction.Withdraw, party, pc, notes.Add);
        Assert.Equal(new[] { starly, turtwig }, party.Members);
        Assert.Equal(turtwig.MaxHP, turtwig.CurrentHP);
        Assert.Null(pc[0, 0]);

        // MOVE picks one up and A puts it down in another place; on someone, the two change places
        var shinx = Mon("Shinx", 3);
        pc.PutIn(0, 1, shinx);
        screen.Move(1, 0, party.Count);
        Assert.Same(shinx, screen.Under(party, pc));
        screen.Choose(PcAction.Move, party, pc, notes.Add);
        Assert.Same(shinx, screen.Held);
        screen.Move(0, 1, party.Count);
        screen.Confirm(party, pc, notes.Add);
        Assert.Null(screen.Held);
        Assert.Same(shinx, pc[0, PCScreen.Columns + 1]);

        // Carried back to the team, it joins it
        screen.Choose(PcAction.Move, party, pc, notes.Add);
        screen.Zone = StorageZone.Party;
        screen.PartyIndex = party.Count;
        screen.Confirm(party, pc, notes.Add);
        Assert.Equal(new[] { starly, turtwig, shinx }, party.Members);

        // B puts a Pokémon carried back where it was
        screen.PartyIndex = 0;
        screen.Choose(PcAction.Move, party, pc, notes.Add);
        Assert.Equal(2, party.Count);
        Assert.True(screen.Cancel(party, pc));
        Assert.Equal(new[] { starly, turtwig, shinx }, party.Members);
    }

    [Fact]
    public void AnEggIsNotTheTeamsLastAbleToBattle()
    {
        // The original counts those that aren't eggs and have HP (BoxAppMan_OnLastAliveMon): an Egg is made with HP
        var pc = new PcBoxes();
        var turtwig = Mon("Turtwig", 5);
        var egg = new Pokemon(PokemonDatabase.Get("Togepi")!, 1, Gender.Male, Nature.Hardy, false) { IsEgg = true };
        var party = PartyOf(turtwig, egg);
        Assert.True(egg.CurrentHP > 0);
        Assert.Equal("That's your last Pokémon able to battle!", pc.WhyNotDeposit(party, 0));
        Assert.Equal("That's your last Pokémon able to battle!", pc.WhyNotDeposit(party, 0, intoABox: false));
        Assert.Equal(ReleaseOutcome.LastOne, pc.WhetherToRelease(turtwig, party));
        Assert.Equal(ReleaseOutcome.LastOne, pc.Release(turtwig, party));
        Assert.Contains(turtwig, party.Members);
        // The Egg itself may go: the Turtwig stays able
        Assert.Null(pc.WhyNotDeposit(party, 1));
        // ... and with a second Pokémon able, either may
        party.Add(Mon("Starly", 4));
        Assert.Null(pc.WhyNotDeposit(party, 0));
    }

    [Fact]
    public void ACarriedPokemonPutDownOnTheLastAbleOrOnOneABoxWontTakeChangesPlacesWithNobody()
    {
        // Put down on a member of the team, the Pokémon carried changes places with it, and the member is carried in
        // its turn and may be set down in a box: so it is asked what MOVE and STORE ask of it
        var turtwig = Mon("Turtwig", 5);
        var egg = new Pokemon(PokemonDatabase.Get("Togepi")!, 1, Gender.Male, Nature.Hardy, false) { IsEgg = true };
        var party = PartyOf(turtwig);
        var pc = new PcBoxes();
        pc.PutIn(0, 0, egg);
        var notes = new List<string>();
        var screen = new PCScreen();
        screen.Open(pc);

        // An Egg out of the box onto the only Pokémon able to battle: refused, the Egg still in hand
        screen.Zone = StorageZone.Box;
        screen.Cell = 0;
        screen.Choose(PcAction.Move, party, pc, notes.Add);
        Assert.Same(egg, screen.Held);
        screen.Zone = StorageZone.Party;
        screen.PartyIndex = 0;
        screen.Confirm(party, pc, notes.Add);
        Assert.Equal("That's your last Pokémon able to battle!", notes.Last());
        Assert.Same(egg, screen.Held);
        Assert.Equal(new[] { turtwig }, party.Members);
        Assert.True(screen.Cancel(party, pc));
        Assert.Same(egg, pc[0, 0]);

        // A Pokémon out of the box may take its place: it comes onto the team whole, so someone able stays
        var shinx = Mon("Shinx", 3);
        shinx.CurrentHP = 0;
        pc.PutIn(0, 1, shinx);
        screen.Zone = StorageZone.Box;
        screen.Cell = 1;
        screen.Choose(PcAction.Move, party, pc, notes.Add);
        screen.Zone = StorageZone.Party;
        screen.PartyIndex = 0;
        screen.Confirm(party, pc, notes.Add);
        Assert.Equal(new[] { shinx }, party.Members);
        Assert.Equal(shinx.MaxHP, shinx.CurrentHP);
        Assert.Same(turtwig, screen.Held);
        Assert.True(screen.Cancel(party, pc));

        // One holding Mail, and one wearing a Ball Capsule, stay on the team as STORE keeps them there
        var withMail = Mon("Starly", 4);
        withMail.HeldItem = ItemDatabase.GetAll().First(i => i.Pocket == ItemPocket.Mail);
        var withCapsule = Mon("Bidoof", 3);
        withCapsule.CapsuleId = 1;
        party = PartyOf(Mon("Piplup", 5), withMail, withCapsule);
        var kricketot = Mon("Kricketot", 3);
        pc.PutIn(1, 0, kricketot);
        screen.Box = 1;
        screen.Zone = StorageZone.Box;
        screen.Cell = 0;
        screen.Choose(PcAction.Move, party, pc, notes.Add);
        Assert.Same(kricketot, screen.Held);
        screen.Zone = StorageZone.Party;
        screen.PartyIndex = 1;
        screen.Confirm(party, pc, notes.Add);
        Assert.Equal("Please remove the Mail first.", notes.Last());
        screen.PartyIndex = 2;
        screen.Confirm(party, pc, notes.Add);
        Assert.Equal("Please take the Ball Capsule off first.", notes.Last());
        Assert.Same(kricketot, screen.Held);
        Assert.Equal(3, party.Count);

        // The same through the team alone: an Egg picked up off the team and set down on the last able
        var another = new Pokemon(PokemonDatabase.Get("Happiny")!, 1, Gender.Female, Nature.Hardy, false) { IsEgg = true };
        party = PartyOf(turtwig, another);
        Assert.True(screen.Cancel(party, pc));
        screen.Zone = StorageZone.Party;
        screen.PartyIndex = 1;
        screen.Choose(PcAction.Move, party, pc, notes.Add);
        Assert.Same(another, screen.Held);
        screen.PartyIndex = 0;
        screen.Confirm(party, pc, notes.Add);
        Assert.Equal("That's your last Pokémon able to battle!", notes.Last());
        Assert.Equal(new[] { turtwig }, party.Members);
    }

    [Fact]
    public void TheBoxesHaveNamesWallpapersAndMarks()
    {
        var pc = new PcBoxes();
        var party = PartyOf(Mon("Turtwig", 5));
        var notes = new List<string>();
        var screen = new PCScreen();
        Assert.Equal("Box 1", pc.Boxes[0].Name);
        Assert.Equal(1, pc.Boxes[17].Wallpaper);

        // A on the box's name: a new name, cut to eight letters, and the next wallpaper the PC has
        screen.Open(pc);
        screen.Zone = StorageZone.BoxName;
        screen.Confirm(party, pc, notes.Add);
        Assert.Equal(new[] { PcBoxAction.Name, PcBoxAction.Wallpaper, PcBoxAction.Cancel }, screen.BoxMenu);
        screen.ChooseForBox(PcBoxAction.Name, pc);
        Assert.NotNull(screen.Naming);
        screen.FinishNaming(pc, "Favourites");
        Assert.Equal("Favourit", pc.Boxes[0].Name);
        pc.Boxes[0].Wallpaper = 15;
        screen.NextWallpaper(pc);
        Assert.Equal(0, pc.Boxes[0].Wallpaper);
        pc.UnlockedWallpapers = 1;
        pc.Boxes[0].Wallpaper = 15;
        screen.NextWallpaper(pc);
        Assert.Equal("Distortion", PcBoxes.WallpaperNames[pc.Boxes[0].Wallpaper]);

        // MARK: the circle and the star, then OK
        var mon = Mon("Starly", 4);
        pc.PutIn(0, 0, mon);
        screen.Zone = StorageZone.Box;
        screen.Cell = 0;
        screen.Choose(PcAction.Mark, party, pc, notes.Add);
        screen.Confirm(party, pc, notes.Add);
        screen.MarkIndex = 4;
        screen.Confirm(party, pc, notes.Add);
        screen.MarkIndex = 6;
        screen.Confirm(party, pc, notes.Add);
        Assert.Equal(Markings.Circle | Markings.Star, (Markings)mon.Marks);
    }

    [Fact]
    public void APokemonSentToThePcGoesToTheBoxItWasLeftOnAndOn()
    {
        // PCBoxes_TryStoreBoxMon: the current box first, then the next ones, round to the first
        var pc = new PcBoxes { CurrentBox = 17 };
        for (int i = 0; i < PcBoxes.BoxSize; i++) pc.PutIn(17, i, Mon("Bidoof", 2));
        Assert.Equal((0, 0), pc.Store(Mon("Shinx", 3)));
        Assert.Equal((0, 1), pc.Store(Mon("Shinx", 3)));

        // Going in restores its PP and takes a Shaymin back to its Land Forme
        var tired = Mon("Starly", 6);
        tired.Moves[0].CurrentPP = 0;
        pc.Store(tired);
        Assert.Equal(tired.Moves[0].MaxPP, tired.Moves[0].CurrentPP);

        // A save from before laid its one list out thirty to a box
        var old = PcBoxes.FromList(Enumerable.Range(0, 31).Select(_ => Mon("Bidoof", 2)));
        Assert.Equal(30, old.Boxes[0].Count);
        Assert.NotNull(old[1, 0]);
    }

    [Fact]
    public void APokemonThatAloneKnowsAMoveTheFieldNeedsComesBackWhenReleased()
    {
        // sReleaseBlockingMoves: Surf, Rock Climb and Waterfall
        var pc = new PcBoxes();
        var swimmer = Mon("Bibarel", 20);
        swimmer.Moves.Clear();
        swimmer.Moves.Add(MoveDatabase.Create("Surf"));
        var party = PartyOf(Mon("Turtwig", 5), swimmer);
        Assert.Equal(ReleaseOutcome.CameBack, pc.Release(swimmer, party));
        Assert.Contains(swimmer, party.Members);

        // With another that knows it, in a box, it can go
        var other = Mon("Buizel", 20);
        other.Moves.Clear();
        other.Moves.Add(MoveDatabase.Create("Surf"));
        pc.Store(other);
        Assert.Equal(ReleaseOutcome.Released, pc.Release(swimmer, party));
        Assert.DoesNotContain(swimmer, party.Members);

        // The team's last able Pokémon stays
        Assert.Equal(ReleaseOutcome.LastOne, pc.Release(party.Members[0], party));
    }

    [Fact]
    public void AnEggThatKnowsAMoveTheFieldNeedsIsNoOtherKnower()
    {
        // docs/bug-hunt-2026-12-05.md, 2.11: an Egg counted among the others that know Surf, so the last Pokémon that
        // could use it went. The original's BoxPokemon_HasMove answers FALSE for an Egg whatever its moves
        var pc = new PcBoxes();
        var swimmer = Mon("Bibarel", 20);
        swimmer.Moves.Clear();
        swimmer.Moves.Add(MoveDatabase.Create("Surf"));
        var egg = Mon("Buizel", 1);
        egg.Moves.Clear();
        egg.Moves.Add(MoveDatabase.Create("Surf"));
        egg.IsEgg = true;
        pc.Store(egg);
        var party = PartyOf(Mon("Turtwig", 5), swimmer);
        Assert.Equal(ReleaseOutcome.CameBack, pc.Release(swimmer, party));
        Assert.Contains(swimmer, party.Members);
    }

    [Fact]
    public void TheBoxesAreSavedPlaceByPlace()
    {
        var pc = new PcBoxes { CurrentBox = 3, UnlockedWallpapers = 5 };
        pc.Rename(3, "Bugs");
        pc.Boxes[3].Wallpaper = 18;
        var starly = Mon("Starly", 9);
        starly.Marks = (int)(Markings.Heart | Markings.Square);
        starly.MetLocation = "Route 201";
        starly.MetLevel = 3;
        pc.PutIn(3, 17, starly);

        var back = GameDataFiles.Deserialize<SavedBoxes>(GameDataFiles.Serialize(SavedBoxes.From(pc))).ToBoxes();
        Assert.Equal((3, 5, "Bugs", 18), (back.CurrentBox, back.UnlockedWallpapers, back.Boxes[3].Name, back.Boxes[3].Wallpaper));
        Assert.Equal("Starly", back[3, 17]!.Species.Name);
        Assert.Equal(starly.Marks, back[3, 17]!.Marks);
        Assert.Equal(("Route 201", 3), (back[3, 17]!.MetLocation, back[3, 17]!.MetLevel));
        Assert.Equal(1, back.Count);
    }

    /// <summary>
    /// Style guide, "Box wallpapers": the twenty-four are painted in code, the same every time, each its own, and quiet
    /// enough for the icons to read on them: no pixel darker than 0.4 in lightness, none more than 0.36 from the rest.
    /// </summary>
    [Fact]
    public void EveryWallpaperIsItsOwnAndQuietEnoughForTheIcons()
    {
        static Color[] Pixels(PixelCanvas canvas)
        {
            var pixels = new Color[canvas.Width * canvas.Height];
            for (int y = 0; y < canvas.Height; y++)
                for (int x = 0; x < canvas.Width; x++) pixels[y * canvas.Width + x] = canvas.Get(x, y);
            return pixels;
        }

        Assert.Equal(24, PcBoxes.WallpaperNames.Count);
        var painted = new List<Color[]>();
        for (int i = 0; i < PcBoxes.WallpaperNames.Count; i++)
        {
            var pixels = Pixels(BoxWallpapers.Paint(i));
            Assert.Equal(pixels, Pixels(BoxWallpapers.Paint(i)));

            double darkest = 1, lightest = 0;
            foreach (var c in pixels)
            {
                if (c.A < 255) continue;
                double lightness = (0.2126 * c.R + 0.7152 * c.G + 0.0722 * c.B) / 255;
                darkest = Math.Min(darkest, lightness);
                lightest = Math.Max(lightest, lightness);
            }
            string name = PcBoxes.WallpaperNames[i];
            Assert.True(darkest >= 0.4, $"{name} is too dark ({darkest:F3})");
            Assert.True(lightest - darkest <= 0.36, $"{name} is too loud ({darkest:F3} to {lightest:F3})");

            // Its own: most of it differs from every other
            foreach (var other in painted)
            {
                int differ = 0;
                for (int p = 0; p < pixels.Length; p++)
                    if (Math.Abs(pixels[p].R - other[p].R) + Math.Abs(pixels[p].G - other[p].G) + Math.Abs(pixels[p].B - other[p].B) > 12) differ++;
                Assert.True(differ > pixels.Length / 4, $"{name} looks like an earlier wallpaper");
            }
            painted.Add(pixels);

            // The corners are rounded off: the lining's corner is clear, its middle whole
            Assert.Equal(0, pixels[0].A);
            Assert.Equal(255, pixels[pixels.Length / 2].A);
        }
    }

    [Fact]
    public void EachColourOfTheTrainerCardIsItsOwnAndTheMarksAreSix()
    {
        // Style guide, "Trainer Card": slate without a Pokédex, then teal, cobalt, bronze, silver, gold and black
        var colours = Enum.GetValues<TrainerCardRules.CardColour>().Select(ModernUi.CardColor).ToList();
        Assert.Equal(7, colours.Count);
        Assert.Equal(colours.Count, colours.Distinct().Count());

        // The marks the PC draws are the six the boxes keep, in their order
        Assert.Equal(ModernUi.MarkCount, Enum.GetValues<Markings>().Length - 1);
        var shapes = new[] { "Circle", "Triangle", "Square", "Heart", "Star", "Diamond" };
        for (int m = 0; m < ModernUi.MarkCount; m++) Assert.Equal(shapes[m], ((Markings)(1 << m)).ToString());
    }

    [Fact]
    public void TheTrainerCardTurnsOverAndOpensOnItsFront()
    {
        var card = new TrainerCardScreen();
        card.Open();
        Assert.False(card.ShowingBack);
        card.Flip();
        Assert.True(card.ShowingBack);
        // Opened again, it shows its front
        card.Close();
        card.Open();
        Assert.False(card.ShowingBack);
    }

    // ------------------------------------------------------------------ the choice of a partner

    [Fact]
    public void APartnerIsChosenOnlyAfterTheQuestionIsAnsweredYes()
    {
        var screen = new StarterSelectScreen();
        Assert.Equal(new[] { "Turtwig", "Chimchar", "Piplup" }, screen.Starters);
        screen.Open();
        screen.Move(-1);
        Assert.Equal(2, screen.SelectedIndex);
        screen.Move(1);
        screen.Move(1);
        Assert.Equal(1, screen.SelectedIndex);

        // The B button does nothing until a question is up: the briefcase can't be left without choosing
        screen.Cancel();
        Assert.True(screen.IsActive);

        // The first press asks, with going back as the answer under the cursor
        Assert.Null(screen.Confirm());
        Assert.True(screen.ConfirmingSelection);
        Assert.False(screen.AnswerYes);
        // No: back to looking, on the same one
        Assert.Null(screen.Confirm());
        Assert.False(screen.ConfirmingSelection);
        Assert.Equal(1, screen.SelectedIndex);
        Assert.True(screen.IsActive);

        // While the question is up the arrows move between its answers, not between the three
        screen.Confirm();
        screen.Move(1);
        Assert.True(screen.AnswerYes);
        Assert.Equal(1, screen.SelectedIndex);
        screen.Move(-1);
        Assert.False(screen.AnswerYes);
        screen.Cancel();
        Assert.False(screen.ConfirmingSelection);

        // Yes: the Pokémon is given, at the level the games give it
        screen.Confirm();
        screen.Move(1);
        var chosen = screen.Confirm();
        Assert.NotNull(chosen);
        Assert.Equal(("Chimchar", StarterSelectScreen.Level), (chosen!.Species.Name, chosen.Level));
        Assert.Equal(5, chosen.Level);
        Assert.False(screen.IsActive);
    }

    // ------------------------------------------------------------------ options and written lines

    [Fact]
    public void TextSpeedFollowsTheLanguageAndLinesAreWrittenAtItWhateverTheFrameRate()
    {
        // The language is the first row (plan 17 · N1), the text speed the second
        Assert.Equal(new[] { OptionRow.Language, OptionRow.TextSpeed }, Enum.GetValues<OptionRow>()[..2]);
        var settings = new GameSettings();
        Assert.Equal(TextSpeed.Normal, settings.TextSpeed);
        OptionsScreen.Change(settings, OptionRow.TextSpeed, 1);
        Assert.Equal(TextSpeed.Fast, settings.TextSpeed);
        OptionsScreen.Change(settings, OptionRow.TextSpeed, 1);
        Assert.Equal(TextSpeed.Slow, settings.TextSpeed);
        OptionsScreen.Change(settings, OptionRow.TextSpeed, -1);
        Assert.Equal(TextSpeed.Fast, settings.TextSpeed);

        Assert.Equal((24f, 45f, 120f), (GameSettings.CharactersPerSecond(TextSpeed.Slow), GameSettings.CharactersPerSecond(TextSpeed.Normal),
            GameSettings.CharactersPerSecond(TextSpeed.Fast)));
        var read = JsonSerializer.Deserialize<GameSettings>(JsonSerializer.Serialize(settings))!;
        Assert.Equal(TextSpeed.Fast, read.TextSpeed);

        // A second of typing writes as much at thirty frames a second as at a hundred and forty-four
        string line = new('x', 200);
        int Written(float speed, int fps)
        {
            var talk = new DialogueManager { CharactersPerSecond = speed };
            talk.ShowDialogue("", line);
            for (int i = 0; i < fps; i++) talk.Type(1f / fps);
            return talk.VisibleText.Length;
        }
        foreach (float speed in new[] { 24f, 45f, 120f })
        {
            Assert.InRange(Written(speed, 30), speed - 1, speed + 1);
            Assert.InRange(Written(speed, 144), speed - 1, speed + 1);
        }

        // The A button finishes a line at once, and goes on only once it is all there
        var said = new DialogueManager();
        bool done = false;
        said.ShowDialogue("Barry", new[] { "Barry: One.", "Two." }, () => done = true);
        Assert.Equal(("Barry", "One."), (said.Speaker, said.CurrentLine));
        said.Advance();
        Assert.Equal("One.", said.CurrentLine);
        said.FinishLine();
        Assert.Equal("One.", said.VisibleText);
        said.Advance();
        Assert.Equal("Two.", said.CurrentLine);
        said.FinishLine();
        said.Advance();
        Assert.True(done);
        Assert.False(said.IsActive);
    }

    // ------------------------------------------------------------------ who the player is

    [Fact]
    public void WrittenLinesNameThePlayerAndTheAssistantWhoeverTheyAre()
    {
        Assert.Equal("Hi, Maya! Lucas is waiting.", PlayerIdentity.Fill("Hi, {player}! {assistant} is waiting.", "Maya", PlayerLook.Girl));
        Assert.Equal("Hi, Lucas! Dawn is waiting.", PlayerIdentity.Fill("Hi, {player}! {assistant} is waiting.", "Lucas", PlayerLook.Boy));
        Assert.Equal("Nothing to fill.", PlayerIdentity.Fill("Nothing to fill.", "Maya", PlayerLook.Girl));

        // The one the player isn't is the assistant; the player's own type follows their look
        Assert.Equal("DAWN", PlayerIdentity.CharacterFor("Assistant", PlayerLook.Boy));
        Assert.Equal("PLAYER", PlayerIdentity.CharacterFor("Assistant", PlayerLook.Girl));
        Assert.Equal("PLAYER", PlayerIdentity.CharacterFor("Player", PlayerLook.Boy));
        Assert.Equal("DAWN", PlayerIdentity.CharacterFor("Player", PlayerLook.Girl));
        Assert.Equal("Lass", PlayerIdentity.CharacterFor("Lass", PlayerLook.Girl));
        Assert.Equal(("Lucas", "Dawn"), (PlayerIdentity.DefaultName(PlayerLook.Boy), PlayerIdentity.DefaultName(PlayerLook.Girl)));
        Assert.Equal(PlayerLook.Boy, PlayerIdentity.Other(PlayerLook.Girl));

        // A name is kept at seven characters at most, trimmed, and can't smuggle a placeholder in
        Assert.Equal(7, PlayerIdentity.MaxNameLength);
        Assert.Equal("Maya", PlayerIdentity.Clean("  Maya "));
        Assert.Equal("Bartho", PlayerIdentity.Clean("Bartho lomew"));
        Assert.Equal("Barthol", PlayerIdentity.Clean("Bartholomew"));
        Assert.Equal("player", PlayerIdentity.Clean("{player}"));
        Assert.Equal("", PlayerIdentity.Clean("   "));
        Assert.Equal("", PlayerIdentity.Clean(null));

        // Both characters have a look of their own
        var boy = CharacterStyle.For(PlayerIdentity.CharacterOf(PlayerLook.Boy));
        var girl = CharacterStyle.For(PlayerIdentity.CharacterOf(PlayerLook.Girl));
        Assert.NotEqual((boy.Top.R, boy.Top.G, boy.Top.B), (girl.Top.R, girl.Top.G, girl.Top.B));
        Assert.NotEqual(boy.Hair, girl.Hair);
        Assert.True(girl.Skirt && !boy.Skirt);
    }

    [Fact]
    public void NoWrittenLineNamesThePlayerOutright()
    {
        // Every line of every map goes through the names chosen in the introduction
        var known = new[] { "{player}", "{assistant}", "{rival}" };
        void Check(string where, string text)
        {
            Assert.DoesNotContain("Lucas", text);
            foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(text, "\\{[^}]*\\}"))
                Assert.True(known.Contains(m.Value), $"{where}: unknown placeholder {m.Value}");
        }

        foreach (string name in MapDatabase.MapNames)
        {
            var map = MapDatabase.Get(name);
            Check(name, map.DisplayName);
            foreach (var npc in map.NPCs)
            {
                if (!npc.IsTrainer) Check(name, npc.Name);
                foreach (string line in npc.DialogLines) Check($"{name}, {npc.Name}", line.Replace("Hiker Lucas", "")); // a trainer of FireRed is called Lucas
            }
        }

        // The assistant stands in Sandgem Town, and is drawn as whichever character the player isn't
        var sinnoh = MapDatabase.Get("Sinnoh");
        // (of everyone: a story another test plays on the shared map may have them off it just now)
        var assistant = Assert.Single(sinnoh.Everyone, n => n.NpcType == "Assistant" && sinnoh.AreaAt(n.GridX, n.GridY)?.Key == "sandgem_town");
        Assert.Equal("{assistant}", assistant.Name);
        Assert.Contains(assistant.DialogLines, line => line.Contains("{player}"));

        // A place named after the player shows their name
        var home = MapDatabase.Get("PlayerHouse");
        Assert.Contains("{player}", home.DisplayName);
        Assert.Equal(PlayerIdentity.Fill(home.DisplayName), home.DisplayNameAt(1, 1));
        Assert.DoesNotContain("{", home.DisplayNameAt(1, 1));
    }

    // ------------------------------------------------------------------ the name keyboard

    [Fact]
    public void ANameIsEnteredKeyByKey()
    {
        var entry = new NameEntry();
        Assert.Equal(("", true, 0, 0), (entry.Text, entry.UpperCase, entry.Row, entry.Column));
        Assert.Equal("ABCDEFGHIJ", entry.RowKeys(0));

        // M is the third key of the second row; after the first capital the keys go to lower case by themselves
        entry.Move(0, 1);
        entry.Move(1, 0);
        entry.Move(1, 0);
        Assert.Equal(NameKey.Letter, entry.KeyUnderCursor);
        Assert.Equal(NameKey.Letter, entry.Press());
        Assert.Equal(("M", false), (entry.Text, entry.UpperCase));
        Assert.Equal("klmnopqrst", entry.RowKeys(1));

        // a: up a row and two to the left
        entry.Move(0, -1);
        entry.Move(-1, 0);
        entry.Move(-1, 0);
        entry.Press();
        Assert.Equal("Ma", entry.Text);

        // The cursor wraps round rows and columns
        entry.Move(-1, 0);
        Assert.Equal(NameEntry.Columns - 1, entry.Column);
        entry.Press();
        Assert.Equal("Maj", entry.Text);
        entry.Move(0, -1);
        Assert.Equal(NameEntry.LetterRows, entry.Row);
        Assert.Equal(NameKey.Done, entry.KeyUnderCursor);

        // The bottom row has three wide keys: a step goes from one to the next, wherever the cursor came down
        entry.Move(1, 0);
        Assert.Equal(NameKey.Case, entry.KeyUnderCursor);
        entry.Move(1, 0);
        Assert.Equal(NameKey.Delete, entry.KeyUnderCursor);
        Assert.Equal(NameKey.Delete, entry.Press());
        Assert.Equal("Ma", entry.Text);
        entry.Move(-1, 0);
        Assert.Equal(NameKey.Case, entry.Press());
        Assert.True(entry.UpperCase);
        entry.Press();
        Assert.False(entry.UpperCase);

        // The B button deletes too; with nothing left the keys are capitals again
        Assert.True(entry.Backspace());
        Assert.True(entry.Backspace());
        Assert.False(entry.Backspace());
        Assert.Equal(("", true), (entry.Text, entry.UpperCase));

        // A name doesn't begin with a space, takes seven characters, and then the cursor waits on OK
        Assert.False(entry.Type(' '));
        foreach (char c in "Bartholomew") entry.Type(c);
        Assert.Equal("Barthol", entry.Text);
        Assert.Equal(NameKey.Done, entry.KeyUnderCursor);
        Assert.False(entry.Type('x'));

        // OK ends it; nothing more can be changed until it is opened again
        Assert.False(entry.Done);
        Assert.Equal(NameKey.Done, entry.Press());
        Assert.True(entry.Done);
        Assert.False(entry.Backspace());
        entry.Move(1, 0);
        Assert.Equal(NameKey.Done, entry.KeyUnderCursor);
        Assert.Equal("Barthol", entry.Result("Lucas"));
        entry.Reopen();
        Assert.True(entry.Backspace());
        Assert.Equal("Bartho", entry.Text);

        // The Start button jumps to OK, and an empty name takes the character's own
        var empty = new NameEntry();
        empty.ToDone();
        Assert.Equal(NameKey.Done, empty.Press());
        Assert.Equal("Dawn", empty.Result("Dawn"));

        // Every key of the four rows is one character, and both cases have the same signs and digits
        var upper = new NameEntry();
        var lower = new NameEntry("a");
        Assert.False(lower.UpperCase);
        for (int row = 0; row < NameEntry.LetterRows; row++)
        {
            Assert.Equal(NameEntry.Columns, upper.RowKeys(row).Length);
            Assert.Equal(upper.RowKeys(row).ToLowerInvariant(), lower.RowKeys(row));
        }
        Assert.Equal(26, Enumerable.Range(0, 3).SelectMany(r => upper.RowKeys(r)).Count(char.IsLetter));
        Assert.Equal("0123456789", upper.RowKeys(3));
        Assert.Equal(NameEntry.WideKeys.Length, NameEntry.WideStarts.Length);
    }

    // ------------------------------------------------------------------ the new-game introduction

    /// <summary>Runs the introduction's clock for a while.</summary>
    private static void Run(IntroScreen intro, float seconds)
    {
        for (float t = 0; t < seconds; t += Frame) intro.Advance(Frame);
    }

    /// <summary>Presses the A button through whatever is being said until the introduction is somewhere else.</summary>
    private static void Through(IntroScreen intro, IntroPhase until)
    {
        for (int guard = 0; guard < 4000 && intro.Phase != until; guard++)
        {
            if (intro.Talking) intro.PressConfirm();
            intro.Advance(Frame);
        }
        Assert.Equal(until, intro.Phase);
    }

    [Fact]
    public void TheIntroductionGoesThroughItsStepsInOrder()
    {
        var intro = new IntroScreen();
        Assert.False(intro.IsActive);
        intro.Open();
        Assert.Equal(IntroPhase.FadeIn, intro.Phase);
        Assert.Equal(0f, intro.Appearance().Backdrop);
        Assert.Equal(0f, intro.Appearance().Professor);

        // Buttons do nothing while it fades in; then the professor speaks, unnamed until he says who he is
        intro.PressConfirm();
        Assert.Equal(IntroPhase.FadeIn, intro.Phase);
        Run(intro, IntroScreen.FadeInTime + 0.05f);
        Assert.Equal(IntroPhase.Greeting, intro.Phase);
        Assert.Equal((1f, 1f), (intro.Appearance().Backdrop, intro.Appearance().Professor));
        Assert.True(intro.Talking);
        Assert.Equal("", intro.Speaker);

        // The A button finishes a line being written, then goes on to the next
        Assert.False(intro.LineComplete);
        intro.PressConfirm();
        Assert.True(intro.LineComplete);
        string first = intro.SpokenText;
        intro.PressConfirm();
        Assert.NotEqual(first, intro.SpokenText);
        // The B button finishes a line but never skips one
        intro.PressCancel();
        Assert.True(intro.LineComplete);
        string second = intro.SpokenText;
        intro.PressCancel();
        Assert.Equal(second, intro.SpokenText);
        intro.PressConfirm();
        Assert.Equal(intro.Professor, intro.Speaker);

        // The world, then the ball: it opens by itself and a Pokémon is there
        Through(intro, IntroPhase.BallOpens);
        Assert.False(intro.Talking);
        Assert.Equal(0f, intro.Appearance().Pokemon);
        intro.PressConfirm();
        Assert.Equal(IntroPhase.BallOpens, intro.Phase);
        Run(intro, 0.45f);
        Assert.True(intro.Appearance().Ball > 0.5f);
        Assert.Equal(0f, intro.Appearance().BallOpen);
        Run(intro, 0.35f);
        Assert.True(intro.Appearance().Flash > 0.5f);
        Run(intro, IntroScreen.BallOpenTime);
        Assert.Equal(IntroPhase.Alongside, intro.Phase);
        var beside = intro.Appearance();
        Assert.Equal((1f, 0f, 0f, 1f), (beside.Pokemon, beside.Ball, beside.Flash, beside.ProfessorShift));

        // It goes back, and he asks who the player is
        Through(intro, IntroPhase.BallCloses);
        Run(intro, IntroScreen.BallCloseTime + 0.05f);
        Assert.Equal(IntroPhase.AboutYou, intro.Phase);
        Assert.Equal((0f, 0f), (intro.Appearance().Pokemon, intro.Appearance().ProfessorShift));
        Through(intro, IntroPhase.ChooseLook);
        Assert.Equal(PlayerLook.Boy, intro.Look);
    }

    [Fact]
    public void TheIntroductionAsksWhoThePlayerIsAndWhatTheyAreCalled()
    {
        var intro = new IntroScreen();
        intro.Open();
        Through(intro, IntroPhase.ChooseLook);
        Run(intro, 0.6f);
        Assert.Equal((1f, 0f), (intro.Appearance().Choice, intro.Appearance().Professor));

        // Left and right between the two; up and down do nothing
        intro.Move(1, 0);
        Assert.Equal(PlayerLook.Girl, intro.Look);
        intro.Move(1, 0);
        Assert.Equal(PlayerLook.Girl, intro.Look);
        intro.Move(0, 1);
        Assert.Equal(PlayerLook.Girl, intro.Look);
        intro.Move(-1, 0);
        Assert.Equal(PlayerLook.Boy, intro.Look);
        intro.Move(1, 0);

        // "So you're a girl?": yes is under the cursor; no goes back to the two
        intro.PressConfirm();
        Assert.Equal(IntroPhase.ConfirmLook, intro.Phase);
        Assert.True(intro.AnswerYes);
        intro.Move(1, 0);
        Assert.False(intro.AnswerYes);
        intro.PressConfirm();
        Assert.Equal((IntroPhase.ChooseLook, PlayerLook.Girl), (intro.Phase, intro.Look));
        intro.PressConfirm();
        intro.PressCancel();
        Assert.Equal(IntroPhase.ChooseLook, intro.Phase);
        intro.PressConfirm();
        Assert.True(intro.AnswerYes);
        intro.PressConfirm();
        // The clothes (plan 11 · C10): her own under the cursor, so a press goes on as before
        Assert.Equal((IntroPhase.ChooseOutfit, 0), (intro.Phase, intro.OutfitIndex));
        Assert.True(intro.Outfit.IsOwn);
        intro.PressConfirm();
        Assert.Equal(IntroPhase.AskName, intro.Phase);

        // The keyboard: with nothing entered the name is the character's own
        Through(intro, IntroPhase.EnterName);
        Assert.NotNull(intro.Entry);
        Assert.Equal("Dawn", intro.Name);
        intro.Move(0, 1);
        intro.Move(1, 0);
        intro.Move(1, 0);
        intro.PressConfirm();
        Assert.Equal("M", intro.Entry!.Text);
        foreach (char c in "ayaa") intro.Entry.Type(c);
        // The B button deletes
        intro.PressCancel();
        Assert.Equal("Maya", intro.Name);
        // The Start button jumps to OK
        intro.PressStart();
        intro.PressConfirm();
        Assert.Equal(IntroPhase.ConfirmName, intro.Phase);

        // "So you're Maya?": no goes back to the keyboard with the name still there
        intro.Move(1, 0);
        intro.PressConfirm();
        Assert.Equal((IntroPhase.EnterName, "Maya"), (intro.Phase, intro.Entry.Text));
        Assert.False(intro.Entry.Done);
        intro.PressStart();
        intro.PressConfirm();
        intro.PressCancel();
        Assert.Equal(IntroPhase.EnterName, intro.Phase);
        intro.PressStart();
        intro.PressConfirm();
        intro.PressConfirm();
        Assert.Equal(IntroPhase.AskRival, intro.Phase);

        // He says the name, then shows the friend from next door (as in Platinum, the rival is named last)
        intro.PressConfirm();
        Assert.StartsWith("Maya!", intro.SpokenText);
        Run(intro, 0.7f);
        Assert.Equal(1f, intro.Appearance().Professor);
        Assert.Equal(1f, intro.Appearance().Friend, 2);
        Through(intro, IntroPhase.EnterRival);
        Assert.Equal(0f, intro.Appearance().Friend);
        Assert.Equal(PlayerIdentity.DefaultRivalName, intro.RivalName);
        foreach (char c in "Kit") intro.RivalEntry!.Type(c);
        intro.PressStart();
        intro.PressConfirm();
        Assert.Equal(IntroPhase.ConfirmRival, intro.Phase);
        // No goes back to the keyboard; B there deletes a letter
        intro.Move(1, 0);
        intro.PressConfirm();
        Assert.Equal((IntroPhase.EnterRival, "Kit"), (intro.Phase, intro.RivalEntry!.Text));
        intro.PressCancel();
        Assert.Equal("Ki", intro.RivalName);
        intro.RivalEntry.Type('t');
        intro.PressStart();
        intro.PressConfirm();
        intro.PressConfirm();
        Assert.Equal(IntroPhase.Farewell, intro.Phase);

        // He says the rival's name back, and sends the player off
        intro.PressConfirm();
        Assert.StartsWith("Kit,", intro.SpokenText);
        Through(intro, IntroPhase.SendOff);
        Assert.False(intro.Talking);
        Run(intro, 1f);
        var leaving = intro.Appearance();
        Assert.Equal((1f, 0f), (leaving.Dark, leaving.Professor));
        Assert.True(leaving.SpriteScale > 0.9f);
        // The sprite shrinks away before the dark is all there is
        Run(intro, 1.4f);
        Assert.Equal(0f, intro.Appearance().SpriteScale);
        Assert.Equal(IntroPhase.SendOff, intro.Phase);
        Run(intro, IntroScreen.SendOffTime);
        Assert.Equal(IntroPhase.Done, intro.Phase);
        Assert.False(intro.IsActive);
        Assert.Equal(("Maya", PlayerLook.Girl, "Kit"), (intro.Name, intro.Look, intro.RivalName));
        Assert.Equal(1f, intro.Appearance().Dark);

        // The boy with nothing entered is Lucas, in his own clothes
        var plain = new IntroScreen();
        plain.Open();
        Through(plain, IntroPhase.ChooseLook);
        plain.PressConfirm();
        plain.PressConfirm();
        plain.PressConfirm();
        Through(plain, IntroPhase.EnterName);
        plain.PressStart();
        plain.PressConfirm();
        plain.PressConfirm();
        Through(plain, IntroPhase.EnterRival);
        plain.PressStart();
        plain.PressConfirm();
        plain.PressConfirm();
        Assert.Equal(("Lucas", PlayerLook.Boy, "Barry"), (plain.Name, plain.Look, plain.RivalName));
        Assert.True(plain.Outfit.IsOwn);
        Assert.Equal("PLAYER", plain.Dressed);
    }

    // ------------------------------------------------------------------ the clothes in the introduction (plan 11 · C10)

    private static IntroScreen AtTheClothes(PlayerLook look)
    {
        var intro = new IntroScreen();
        intro.Open();
        Through(intro, IntroPhase.ChooseLook);
        if (look == PlayerLook.Girl) intro.Move(1, 0);
        intro.PressConfirm();
        intro.PressConfirm();
        Assert.Equal(IntroPhase.ChooseOutfit, intro.Phase);
        return intro;
    }

    [Fact]
    public void TheIntroductionOffersTheLooksOwnClothesFirstAndTheSetsThatSuitIt()
    {
        foreach (var look in new[] { PlayerLook.Boy, PlayerLook.Girl })
        {
            var intro = AtTheClothes(look);
            var sets = ClothingDatabase.SetsFor(look);
            Assert.NotEmpty(sets);
            Assert.Equal(sets.Count + 1, intro.Outfits.Count);
            Assert.True(intro.Outfits[0].IsOwn);
            Assert.Equal(sets.Select(s => s.Outfit), intro.Outfits.Skip(1));
            Assert.Equal(sets.Select(s => s.Name), intro.OutfitNames.Skip(1));
            // Every set is whole: its garments all in the data, each in a slot of its own
            foreach (var set in sets)
            {
                Assert.All(set.Garments, g => Assert.NotNull(ClothingDatabase.Get(g)));
                Assert.Equal(set.Garments.Count, set.Outfit.Garments().Count());
            }
        }
        // A set for the boy alone isn't the girl's, and the other way round
        Assert.DoesNotContain(ClothingDatabase.SetsFor(PlayerLook.Girl), s => s.For == PlayerLook.Boy);
        Assert.DoesNotContain(ClothingDatabase.SetsFor(PlayerLook.Boy), s => s.For == PlayerLook.Girl);
    }

    [Fact]
    public void TheClothesGoRoundAndBGoesBackToTheLook()
    {
        var intro = AtTheClothes(PlayerLook.Girl);
        int count = intro.Outfits.Count;
        intro.Move(-1, 0);
        Assert.Equal(count - 1, intro.OutfitIndex);
        intro.Move(1, 0);
        intro.Move(1, 0);
        Assert.Equal(1, intro.OutfitIndex);
        Assert.Equal(Outfit.Dress("DAWN", intro.Outfits[1]), intro.Dressed);
        // Up and down do nothing
        intro.Move(0, 1);
        Assert.Equal(1, intro.OutfitIndex);

        // B goes back to the two; choosing the look again offers its own clothes first once more
        intro.PressCancel();
        Assert.Equal(IntroPhase.ChooseLook, intro.Phase);
        intro.PressConfirm();
        intro.PressConfirm();
        Assert.Equal((IntroPhase.ChooseOutfit, 0), (intro.Phase, intro.OutfitIndex));

        // A set taken is the outfit the game begins in
        intro.Move(1, 0);
        var chosen = intro.Outfit;
        intro.PressConfirm();
        Assert.Equal(IntroPhase.AskName, intro.Phase);
        Assert.Equal(chosen, intro.Outfit);
        Assert.False(intro.Outfit.IsOwn);
    }

    [Fact]
    public void ASetChosenAtTheStartIsGivenForNothingAndWorn()
    {
        var set = ClothingDatabase.SetsFor(PlayerLook.Boy)[0].Outfit;
        var wardrobe = new Wardrobe();
        wardrobe.Start(set);
        Assert.Equal(set, wardrobe.Worn);
        foreach (var (slot, garment) in set.Garments())
        {
            Assert.True(wardrobe.Owns(garment));
            // ... and is the player's to take off and put on again at no cost
            Assert.True(wardrobe.Wear(slot, null));
            Assert.Equal(0, wardrobe.Buy(ClothingDatabase.Get(garment)!, 0));
        }

        // Nothing chosen is the start the game always had: the look's own clothes and nothing owned
        wardrobe.Start(null);
        Assert.True(wardrobe.Worn.IsOwn);
        Assert.Empty(wardrobe.Owned);
        wardrobe.Start(Outfit.Own);
        Assert.True(wardrobe.Worn.IsOwn);
        Assert.Empty(wardrobe.Owned);
    }

    [Fact]
    public void TheIntroductionShowsPlatinumsPokemonAndItHasAModel()
    {
        var intro = new IntroScreen();
        Assert.Equal("Buneary", intro.ShownSpecies);
        Assert.True(PokemonModels.HasModel(intro.ShownSpecies));
        Assert.NotNull(PokemonDatabase.Get(intro.ShownSpecies));
    }

    // ------------------------------------------------------------------ boxes anywhere and a sorted bag (plan 12 · Q13)

    private static string[] Names(Inventory bag, ItemPocket pocket) => bag.GetPocketItems(pocket).Select(i => i.Name).ToArray();

    [Fact]
    public void APocketIsKeptAsTakenByNameOrByHowMany()
    {
        var bag = Bag(("Potion", 3), ("Antidote", 9), ("Full Heal", 5), ("Awakening", 5));
        var taken = Names(bag, ItemPocket.Medicine);
        Assert.Equal(new[] { "Potion", "Antidote", "Full Heal", "Awakening" }, taken);
        Assert.Equal(BagOrder.Taken, bag.OrderOf(ItemPocket.Medicine));

        bag.SetOrder(ItemPocket.Medicine, BagOrder.Name);
        Assert.Equal(new[] { "Antidote", "Awakening", "Full Heal", "Potion" }, Names(bag, ItemPocket.Medicine));

        // The most first, the names breaking a tie
        bag.SetOrder(ItemPocket.Medicine, BagOrder.Quantity);
        Assert.Equal(new[] { "Antidote", "Awakening", "Full Heal", "Potion" }, Names(bag, ItemPocket.Medicine));
        bag.AddItem(Item("Potion"), 20);
        Assert.Equal("Potion", Names(bag, ItemPocket.Medicine)[0]);

        // Back to the order things were taken in, and another pocket was never touched
        bag.SetOrder(ItemPocket.Medicine, BagOrder.Taken);
        Assert.Equal(taken, Names(bag, ItemPocket.Medicine));
        Assert.Equal(BagOrder.Taken, bag.OrderOf(ItemPocket.Items));
        Assert.Equal(BagOrder.Name, bag.NextOrder(ItemPocket.Items));
    }

    [Fact]
    public void TheMachinePocketByNameIsByNumberTheTmsBeforeTheHms()
    {
        var bag = Bag(("HM01", 1), ("TM10", 1), ("TM02", 1), ("HM02", 1), ("TM01", 1));
        bag.SetOrder(ItemPocket.TMsAndHMs, BagOrder.Name);
        Assert.Equal(new[] { "TM01", "TM02", "TM10", "HM01", "HM02" }, Names(bag, ItemPocket.TMsAndHMs));
    }

    [Fact]
    public void TheCycleOfOrdersGoesRoundAndTheCursorStaysOnItsItem()
    {
        var bag = Bag(("Potion", 3), ("Antidote", 9), ("Awakening", 5));
        var screen = new BagScreen { Sorting = true };
        screen.Open();
        screen.CurrentPocket = ItemPocket.Medicine;
        screen.SelectedIndex = 0; // the Potion
        screen.CycleOrder(bag);
        Assert.Equal(BagOrder.Name, bag.OrderOf(ItemPocket.Medicine));
        Assert.Equal("Potion", bag.GetPocketItems(ItemPocket.Medicine)[screen.SelectedIndex].Name);
        screen.CycleOrder(bag);
        Assert.Equal(BagOrder.Quantity, bag.OrderOf(ItemPocket.Medicine));
        Assert.Equal("Potion", bag.GetPocketItems(ItemPocket.Medicine)[screen.SelectedIndex].Name);
        screen.CycleOrder(bag);
        Assert.Equal(BagOrder.Taken, bag.OrderOf(ItemPocket.Medicine));

        // With the row off nothing turns
        var plain = new BagScreen();
        plain.Open();
        plain.CurrentPocket = ItemPocket.Medicine;
        plain.CycleOrder(bag);
        Assert.Equal(BagOrder.Taken, bag.OrderOf(ItemPocket.Medicine));
    }

    [Fact]
    public void TheShouldersJumpToTheNextAndThePreviousLetterInAToZ()
    {
        var bag = Bag(("Potion", 1), ("Antidote", 1), ("Awakening", 1), ("Full Heal", 1), ("Super Potion", 1), ("Max Potion", 1));
        bag.SetOrder(ItemPocket.Medicine, BagOrder.Name);
        var names = bag.GetPocketItems(ItemPocket.Medicine).Select(i => i.Data.DisplayName).ToList();
        var screen = new BagScreen { Sorting = true };
        screen.Open();
        screen.CurrentPocket = ItemPocket.Medicine;
        screen.SelectedIndex = 0;
        char Initial() => char.ToUpperInvariant(names[screen.SelectedIndex][0]);

        screen.JumpLetter(bag, 1);
        Assert.Equal('F', Initial());
        screen.JumpLetter(bag, 1);
        Assert.Equal('M', Initial());
        screen.JumpLetter(bag, 1);
        screen.JumpLetter(bag, 1);
        Assert.Equal('S', Initial());
        screen.JumpLetter(bag, 1); // the last letter: stays
        Assert.Equal('S', Initial());

        // Back: the first of the letter it is on, when it is further down; otherwise the previous letter's first
        screen.SelectedIndex = names.Count - 1;
        screen.JumpLetter(bag, -1);
        Assert.Equal('P', Initial());
        screen.JumpLetter(bag, -1);
        Assert.Equal('M', Initial());
        screen.JumpLetter(bag, -1);
        Assert.Equal('F', Initial());
        screen.JumpLetter(bag, -1);
        Assert.Equal(0, screen.SelectedIndex);
        screen.SelectedIndex = 1; // the second of the A's
        screen.JumpLetter(bag, -1);
        Assert.Equal(0, screen.SelectedIndex);

        // Not in A TO Z: a page of rows
        bag.SetOrder(ItemPocket.Medicine, BagOrder.Quantity);
        screen.SelectedIndex = 0;
        screen.JumpLetter(bag, 1);
        Assert.Equal(Math.Min(BagScreen.VisibleRows, names.Count - 1), screen.SelectedIndex);
    }

    [Fact]
    public void TheBagsOrdersSurviveASave()
    {
        var bag = Bag(("Potion", 3), ("Antidote", 9));
        bag.SetOrder(ItemPocket.Medicine, BagOrder.Quantity);
        bag.SetOrder(ItemPocket.TMsAndHMs, BagOrder.Name);
        var save = new SaveData { BagOrder = bag.Orders.ToDictionary(o => o.Key.ToString(), o => o.Value.ToString()) };
        var read = JsonSerializer.Deserialize<SaveData>(JsonSerializer.Serialize(save))!;
        Assert.Equal(new Dictionary<string, string> { ["Medicine"] = "Quantity", ["TMsAndHMs"] = "Name" }, read.BagOrder);

        // A save from before has none, and every pocket is as taken
        Assert.Empty(JsonSerializer.Deserialize<SaveData>("{\"PlayerName\":\"Lucas\"}")!.BagOrder);

        // Clearing the bag (a game loaded) forgets the orders
        bag.Clear();
        Assert.Empty(bag.Orders);
    }

    [Fact]
    public void TheStartMenuHasBoxesOnlyWithTheRowOnAndAPokemon()
    {
        var menu = new StartMenu();
        Assert.False(menu.HasBoxes);
        int without = menu.EntryCount;
        menu.HasBoxes = true;
        Assert.Equal(without + 1, menu.EntryCount);
        menu.HasPokemon = false;
        Assert.Equal(without - 1, menu.EntryCount); // no POKéMON and no BOXES before the first Pokémon

        // BOXES stands after POKéMON, and A on it answers Boxes
        menu.HasPokemon = true;
        menu.Open();
        menu.Move(2);
        Assert.Equal(StartMenuChoice.Boxes, menu.Confirm());
        menu.Hide();
    }

    [Fact]
    public void TheRowIsByTheRulesLikeTheOtherHelps()
    {
        var settings = new GameSettings();
        Assert.Equal(RulesDefault.Rules, settings.BoxesAnywhere);
        OptionsScreen.Change(settings, OptionRow.BoxesAnywhere, 1);
        Assert.Equal(RulesDefault.On, settings.BoxesAnywhere);
        OptionsScreen.Change(settings, OptionRow.BoxesAnywhere, 1);
        Assert.Equal(RulesDefault.Off, settings.BoxesAnywhere);
        OptionsScreen.Change(settings, OptionRow.BoxesAnywhere, 1);
        Assert.Equal(RulesDefault.Rules, settings.BoxesAnywhere);
        Assert.True(RulesDefault.Rules.Holds(RulesPreset.Modern));
        Assert.False(RulesDefault.Rules.Holds(RulesPreset.Platinum));
    }
}
