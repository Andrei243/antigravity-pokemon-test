using System;
using System.Collections.Generic;
using System.Linq;
using Xunit;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>Plan 42 · PS10: the café of orders (<see cref="CafeOrders"/>, <see cref="CafeOrdersScreen"/>, <c>cafe orders</c>).</summary>
public class CafeOrderTests
{
    private static Cafe Cabin => CafeDatabase.Get("cabin")!;

    [Fact]
    public void EveryDrinkOfEveryMenuHasPiecesAndNothingOfACafeIsMadeOfTheSame()
    {
        foreach (var cafe in CafeDatabase.All)
        {
            var items = cafe.Drinks.Select(d => CafeOrders.DrinkOf(d.Id)).Concat(CafeOrders.Dishes).ToList();
            var made = items.Select(i => string.Join(",", i.Pieces.OrderBy(p => p))).ToList();
            Assert.Equal(made.Count, made.Distinct().Count());
            Assert.All(items, i => Assert.Equal(i.Pieces.Count, i.Pieces.Distinct().Count()));
            Assert.All(items.Where(i => !i.IsDish), i => Assert.Contains(CafePiece.Cup, i.Pieces));
            Assert.All(items.Where(i => i.IsDish), i => Assert.Contains(CafePiece.Bread, i.Pieces));
        }
        // Every word of the shelf, the dishes, the drinks and the regulars is in the table
        foreach (var piece in Enum.GetValues<CafePiece>()) Assert.DoesNotContain("cafe.", CafeOrdersScreen.PieceName(piece));
        foreach (var item in CafeOrders.Dishes.Concat(CafeOrders.DrinkPieces.Keys.Select(CafeOrders.DrinkOf)))
            Assert.DoesNotContain("cafe.", CafeOrdersScreen.ItemName(item));
        for (int r = 0; r < CafeOrders.Regulars; r++) Assert.DoesNotContain("cafe.", Text.Of($"cafe.orders.regular.{r}"));
    }

    /// <summary>A shift worked by a hand that lays the next piece every <paramref name="pace"/> frames.</summary>
    private static (CafeOrders Shift, List<string> Trace) Work(uint seed, int pace, int team = 2, TimingAssist assist = TimingAssist.Off)
    {
        var shift = new CafeOrders(seed, Cabin, team, assist);
        var trace = new List<string>();
        while (!shift.Over && shift.Frames < 100000)
        {
            if (pace > 0 && shift.Frames % pace == pace - 1 && shift.NextPiece() is { } piece)
                trace.Add($"{shift.Frames} {shift.Number} {piece} {shift.Lay(piece)} {shift.Tips}");
            if (!shift.Over && shift.Tick() is var tick && tick != CafeTick.None)
                trace.Add($"{shift.Frames} {tick} {shift.Guest} {string.Join('+', shift.Order.Select(o => o.Id))}");
        }
        return (shift, trace);
    }

    [Fact]
    public void AShiftIsAPureFunctionOfItsSeedAndItsPieces()
    {
        Assert.Equal(Work(5, 20).Trace, Work(5, 20).Trace);
        Assert.NotEqual(Work(5, 20).Trace, Work(6, 20).Trace);
    }

    [Fact]
    public void AQuickerHandIsPaidMoreAndATooSlowOneIsPaidNothing()
    {
        for (uint seed = 1; seed <= 12; seed++)
        {
            var (quick, _) = Work(seed, 10);
            var (steady, _) = Work(seed, 90);
            var (idle, _) = Work(seed, 0);
            Assert.Equal(CafeOrders.Customers, quick.Served);
            Assert.True(quick.Tips > steady.Tips, $"seed {seed}: {quick.Tips} against {steady.Tips}");
            Assert.True(quick.Tips <= CafeOrders.MostTips);
            Assert.Equal(0, idle.Tips);
            Assert.Equal(CafeOrders.Customers, idle.Left);
        }
    }

    [Fact]
    public void AShiftEndsInABoundedTimeWhateverIsLaid()
    {
        for (uint seed = 1; seed <= 30; seed++)
        {
            var dice = new Random((int)seed);
            var shift = new CafeOrders(seed, Cabin, 6);
            int bound = Enumerable.Range(0, CafeOrders.Customers).Sum(i => shift.PatienceOf(i) + CafeOrders.Gap);
            while (!shift.Over && shift.Frames <= bound)
            {
                if (dice.Next(15) == 0) shift.Lay((CafePiece)dice.Next(10));
                if (dice.Next(200) == 0) shift.ClearTray();
                shift.Tick();
            }
            Assert.True(shift.Over, $"seed {seed}");
            Assert.Equal(CafeOrders.Customers, shift.Served + shift.Left);
        }
    }

    [Fact]
    public void AWrongPieceIsRefusedAndCostsPatienceAndTheLaterOrdersAreTwoThings()
    {
        var shift = new CafeOrders(4, Cabin, 1);
        Assert.Single(shift.Order);
        var wrong = Enum.GetValues<CafePiece>().First(p => !shift.Order[0].Pieces.Contains(p));
        int patience = shift.Patience;
        Assert.Equal(CafeLay.Wrong, shift.Lay(wrong));
        Assert.Equal(patience - CafeOrders.WrongCost, shift.Patience);
        Assert.Empty(shift.Tray);
        // The same piece twice is wrong too
        var first = shift.Order[0].Pieces[0];
        Assert.Equal(shift.Order[0].Pieces.Count == 1 ? CafeLay.Served : CafeLay.Added, shift.Lay(first));

        var (worked, trace) = Work(4, 5);
        Assert.Equal(2, worked.Order.Count);
        Assert.Contains(trace, t => t.Contains("Made"));
    }

    [Fact]
    public void TheTeamsPokemonComeToTheCounterAndOnlyWhereThereAreSome()
    {
        var (_, with) = Work(8, 10, team: 3);
        Assert.Contains(with, t => t.Contains("Regular = -1"));
        var (_, without) = Work(8, 10, team: 0);
        Assert.DoesNotContain(without, t => t.Contains("Regular = -1"));
    }

    [Fact]
    public void TheTimingAssistGivesEveryCustomerTwiceThePatience()
    {
        var plain = new CafeOrders(1, Cabin, 0);
        var helped = new CafeOrders(1, Cabin, 0, TimingAssist.Generous);
        Assert.Equal(plain.MostPatience * 2, helped.MostPatience);
    }

    [Fact]
    public void TheScreenServesAShiftByItsOwnButtons()
    {
        var screen = new CafeOrdersScreen();
        screen.Open(Cabin, new CafeOrders(3, Cabin, 0), Array.Empty<(string, string)>());
        screen.Confirm();
        for (int i = 0; i < 100000 && screen.Phase == CafeOrdersPhase.Shift; i++)
        {
            if (i % 8 == 0 && screen.Shift!.NextPiece() is { } piece)
            {
                screen.PointAt((int)piece);
                screen.Confirm();
            }
            screen.Frame();
        }
        Assert.Equal(CafeOrdersPhase.Result, screen.Phase);
        Assert.Equal(CafeOrders.Customers, screen.Shift!.Served);
        screen.Confirm();
        Assert.False(screen.IsActive);
        Assert.Equal(screen.Shift.Tips, screen.Outcome);
    }

    [Fact]
    public void TheShelfsCursorWalksItsRowsAndAShiftGivenUpPaysNothing()
    {
        var screen = new CafeOrdersScreen();
        screen.Open(Cabin, new CafeOrders(3, Cabin, 0), Array.Empty<(string, string)>());
        screen.Confirm();
        screen.Move(-1, 0);
        Assert.Equal(4, screen.Cursor);
        screen.Move(0, 1);
        Assert.Equal(9, screen.Cursor);
        screen.Move(0, 1);
        Assert.Equal(CafeOrdersScreen.ClearIndex, screen.Cursor);
        screen.Move(0, 1);
        Assert.Equal(4, screen.Cursor);
        screen.Cancel();
        Assert.Equal(CafeOrdersPhase.ConfirmQuit, screen.Phase);
        screen.Move(1, 0);
        screen.Confirm();
        Assert.False(screen.IsActive);
        Assert.Equal(-1, screen.Outcome);
    }

    private static HeadlessScriptHost Order(HeadlessScriptHost host, string script, params int[] answers)
    {
        foreach (int a in answers) host.Answers.Enqueue(a);
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(ScriptLibrary.Default.Find(script)!, new NPC { Name = "Barista" });
        runner.RunToEnd();
        return host;
    }

    [Fact]
    public void EveryCafeOffersAShiftOnceADayAndPaysItsTips()
    {
        foreach (var cafe in CafeDatabase.All)
        {
            string flag = "FLAG_DAILY_CAFE_ORDERS_" + cafe.Id.ToUpperInvariant();
            var host = new HeadlessScriptHost { Money = 500, CafeShiftTips = 700 };
            // No drink (the menu's last row), then yes to lending a hand
            Order(host, cafe.Place + ".Barista", cafe.Drinks.Count, 0);
            Assert.Equal(1200, host.Money);
            Assert.True(host.Story.Has(flag), cafe.Id);
            // Not again the same day
            Order(host, cafe.Place + ".Barista", cafe.Drinks.Count, 0);
            Assert.Equal(1200, host.Money);
            host.Story.ClearDaily();
            host.Answers.Clear();
            Order(host, cafe.Place + ".Barista", cafe.Drinks.Count, 0);
            Assert.Equal(1900, host.Money);
        }
    }

    [Fact]
    public void AShiftLeftOrRefusedPaysNothingAndCanStillBeWorkedThatDay()
    {
        var host = new HeadlessScriptHost { Money = 500, CafeShiftTips = -1 };
        Order(host, "CafeCabin.Barista", 3, 0);
        Assert.Equal(500, host.Money);
        Assert.False(host.Story.Has("FLAG_DAILY_CAFE_ORDERS_CABIN"));
        host.CafeShiftTips = 300;
        Order(host, "CafeCabin.Barista", 3, 1);
        Assert.Equal(500, host.Money);
        Order(host, "CafeCabin.Barista", 3, 0);
        Assert.Equal(800, host.Money);
    }
}
