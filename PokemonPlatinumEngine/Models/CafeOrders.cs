using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Models;

/// <summary>A piece of the café's shelf, joined on the tray to make a drink or a dish (their words are <c>ui.json</c>'s).</summary>
public enum CafePiece { Cup, Milk, Leaves, Beans, Cocoa, Berry, Honey, Ice, Bread, Cream }

/// <summary>Something a customer orders: a drink of the café's menu or a dish of ours, and the pieces it is made of.</summary>
public sealed record CafeItem(string Id, bool IsDish, IReadOnlyList<CafePiece> Pieces);

/// <summary>Who stands at the counter: one of our own regulars (0 to <see cref="CafeOrders.Regulars"/> − 1) or a Pokémon of the team.</summary>
public readonly record struct CafeGuest(int Regular, int Member)
{
    public bool IsPokemon => Member >= 0;
}

/// <summary>What a piece laid on the tray came to.</summary>
public enum CafeLay
{
    /// <summary>Nothing happened: no customer stands there, or the shift is over.</summary>
    Nothing,
    /// <summary>The tray holds it and still makes something of the order.</summary>
    Added,
    /// <summary>The piece makes nothing ordered: it is refused and the customer's patience is shorter.</summary>
    Wrong,
    /// <summary>The tray made one of the order's things; the other is still wanted.</summary>
    Made,
    /// <summary>The tray made the last of the order, and the customer paid their tip.</summary>
    Served
}

/// <summary>What a frame of the shift brought.</summary>
public enum CafeTick { None, Left, Arrived, Over }

/// <summary>
/// The café of orders (plan 42 · PS10; rulings, "The café of orders"; an idea from Pokémon Café Mix, on a menu of ours):
/// six customers, our regulars and the team's Pokémon, order a drink of the café's menu and, later in the shift, a dish
/// with it; each is made by joining its pieces on a tray before the customer's patience runs out, and the quicker the
/// tip is the larger. A pure function of its seed, the café, the team's size and the pieces laid frame by frame.
/// GPU-free; tips in money.
/// </summary>
public sealed class CafeOrders
{
    public const int Rate = 60;
    public const int Customers = 6;
    /// <summary>Our own regulars who come to every counter.</summary>
    public const int Regulars = 6;
    /// <summary>The frames between one customer's leaving and the next's coming.</summary>
    public const int Gap = Rate;
    /// <summary>What a piece that makes nothing costs a customer's patience.</summary>
    public const int WrongCost = Rate * 2;
    /// <summary>The tip of a served order: this at least, and up to <see cref="QuickTip"/> more by the patience left.</summary>
    public const int BaseTip = 40, QuickTip = 160;
    /// <summary>The most a shift's tips come to.</summary>
    public const int MostTips = Customers * (BaseTip + QuickTip);

    /// <summary>The dishes of ours, the same at every café.</summary>
    public static readonly IReadOnlyList<CafeItem> Dishes = new[]
    {
        Dish("toast", CafePiece.Bread, CafePiece.Honey),
        Dish("berry_tart", CafePiece.Bread, CafePiece.Berry),
        Dish("cocoa_roll", CafePiece.Bread, CafePiece.Cocoa),
        Dish("cream_scone", CafePiece.Bread, CafePiece.Cream),
        Dish("berry_cake", CafePiece.Bread, CafePiece.Berry, CafePiece.Cream),
        Dish("honey_cake", CafePiece.Bread, CafePiece.Honey, CafePiece.Milk)
    };

    /// <summary>The pieces of every drink of <c>cafes.json</c>'s menus.</summary>
    public static readonly IReadOnlyDictionary<string, IReadOnlyList<CafePiece>> DrinkPieces =
        new Dictionary<string, IReadOnlyList<CafePiece>>
        {
            ["moomoo_latte"] = Cup(CafePiece.Beans, CafePiece.Milk),
            ["oran_tea"] = Cup(CafePiece.Leaves, CafePiece.Berry),
            ["honey_cocoa"] = Cup(CafePiece.Cocoa, CafePiece.Honey),
            ["lemonade"] = Cup(CafePiece.Berry, CafePiece.Ice),
            ["pecha_float"] = Cup(CafePiece.Berry, CafePiece.Cream, CafePiece.Ice),
            ["rooftop_roast"] = Cup(CafePiece.Beans),
            ["harbour_tea"] = Cup(CafePiece.Leaves),
            ["sailors_cocoa"] = Cup(CafePiece.Cocoa, CafePiece.Milk),
            ["salted_caramel"] = Cup(CafePiece.Beans, CafePiece.Cream, CafePiece.Honey),
            ["kettle_tea"] = Cup(CafePiece.Leaves, CafePiece.Honey),
            ["sea_breeze"] = Cup(CafePiece.Leaves, CafePiece.Ice),
            ["spiced_milk"] = Cup(CafePiece.Milk, CafePiece.Honey),
            ["city_espresso"] = Cup(CafePiece.Beans),
            ["iced_mint"] = Cup(CafePiece.Leaves, CafePiece.Milk, CafePiece.Ice),
            ["berry_smoothie"] = Cup(CafePiece.Berry, CafePiece.Milk, CafePiece.Ice),
            ["cafe_creme"] = Cup(CafePiece.Beans, CafePiece.Cream),
            ["rose_tisane"] = Cup(CafePiece.Leaves, CafePiece.Berry, CafePiece.Honey),
            ["chocolat_chaud"] = Cup(CafePiece.Cocoa, CafePiece.Milk, CafePiece.Cream)
        };

    private static CafeItem Dish(string id, params CafePiece[] pieces) => new(id, true, pieces);

    private static CafePiece[] Cup(params CafePiece[] pieces) => pieces.Prepend(CafePiece.Cup).ToArray();

    /// <summary>A drink of a menu as an order's item.</summary>
    public static CafeItem DrinkOf(string id) => new(id, false, DrinkPieces[id]);

    private readonly SplitMix rng;
    private readonly Cafe cafe;
    private readonly int team;
    private readonly TimingAssist assist;
    private readonly List<CafePiece> tray = new();
    private List<CafeItem> order = new();
    private bool[] made = Array.Empty<bool>();

    /// <param name="team">How many Pokémon of the team may come to the counter (Eggs left out by the caller).</param>
    public CafeOrders(uint seed, Cafe cafe, int team, TimingAssist assist = TimingAssist.Off)
    {
        rng = new SplitMix(seed ^ 0x0CAFE0DEu);
        this.cafe = cafe;
        this.team = Math.Max(0, team);
        this.assist = assist;
        Arrive();
    }

    /// <summary>The customer's place in the shift, 0 to <see cref="Customers"/> − 1.</summary>
    public int Number { get; private set; } = -1;

    public CafeGuest Guest { get; private set; }

    /// <summary>What the customer wants: a drink, and from the third customer on a dish too.</summary>
    public IReadOnlyList<CafeItem> Order => order;

    public bool IsMade(int i) => made[i];

    public IReadOnlyList<CafePiece> Tray => tray;

    /// <summary>The patience left and the patience the customer came with, in frames.</summary>
    public int Patience { get; private set; }

    public int MostPatience { get; private set; }

    /// <summary>The frames before the next customer comes; 0 while one stands at the counter.</summary>
    public int Waiting { get; private set; }

    public bool Over { get; private set; }
    public int Served { get; private set; }
    public int Left { get; private set; }
    public int Tips { get; private set; }
    /// <summary>The tip of the order served last.</summary>
    public int LastTip { get; private set; }
    public int Frames { get; private set; }

    /// <summary>The patience of customer <paramref name="number"/>, in frames: a lone drink is quicker, and each customer after the third waits a second less.</summary>
    public int PatienceOf(int number)
    {
        int seconds = number < 2 ? 15 : 21 - (number - 2);
        return (int)TimingAssists.Window(seconds * Rate, assist);
    }

    private void Arrive()
    {
        Number++;
        tray.Clear();
        // Two of the six are the team's own Pokémon, where there are any
        bool pokemon = team > 0 && Number is 1 or 4;
        Guest = pokemon ? new CafeGuest(-1, rng.Int(team)) : new CafeGuest(rng.Int(Regulars), -1);
        var list = new List<CafeItem> { DrinkOf(cafe.Drinks[rng.Int(cafe.Drinks.Count)].Id) };
        if (Number >= 2) list.Add(Dishes[rng.Int(Dishes.Count)]);
        order = list;
        made = new bool[list.Count];
        MostPatience = Patience = PatienceOf(Number);
        Waiting = 0;
    }

    private bool Present => !Over && Waiting == 0;

    /// <summary>Whether the tray with <paramref name="piece"/> on it could still make something wanted.</summary>
    private bool Fits(CafePiece piece)
    {
        for (int i = 0; i < order.Count; i++)
        {
            if (made[i]) continue;
            var want = order[i].Pieces;
            if (want.Contains(piece) && !tray.Contains(piece) && tray.All(want.Contains)) return true;
        }
        return false;
    }

    /// <summary>A piece laid on the tray.</summary>
    public CafeLay Lay(CafePiece piece)
    {
        if (!Present) return CafeLay.Nothing;
        if (!Fits(piece))
        {
            Patience = Math.Max(1, Patience - WrongCost);
            return CafeLay.Wrong;
        }
        tray.Add(piece);
        for (int i = 0; i < order.Count; i++)
        {
            if (made[i] || order[i].Pieces.Count != tray.Count || !order[i].Pieces.All(tray.Contains)) continue;
            made[i] = true;
            tray.Clear();
            if (made.All(m => m))
            {
                LastTip = BaseTip + QuickTip * Patience / MostPatience;
                Tips += LastTip;
                Served++;
                Depart();
                return CafeLay.Served;
            }
            return CafeLay.Made;
        }
        return CafeLay.Added;
    }

    /// <summary>The tray swept clean.</summary>
    public void ClearTray()
    {
        if (Present) tray.Clear();
    }

    private void Depart()
    {
        tray.Clear();
        if (Number >= Customers - 1) Over = true;
        else Waiting = Gap;
    }

    /// <summary>One frame: the patience runs, or the next customer comes.</summary>
    public CafeTick Tick()
    {
        if (Over) return CafeTick.Over;
        Frames++;
        if (Waiting > 0)
        {
            if (--Waiting > 0) return CafeTick.None;
            Arrive();
            return CafeTick.Arrived;
        }
        if (--Patience > 0) return CafeTick.None;
        Patience = 0;
        Left++;
        Depart();
        return CafeTick.Left;
    }

    /// <summary>The piece a quick hand would lay next, or null while nothing is wanted.</summary>
    public CafePiece? NextPiece()
    {
        if (!Present) return null;
        for (int i = 0; i < order.Count; i++)
        {
            if (made[i] || !tray.All(order[i].Pieces.Contains)) continue;
            foreach (var p in order[i].Pieces)
                if (!tray.Contains(p)) return p;
        }
        return null;
    }
}
