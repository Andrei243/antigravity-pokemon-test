using System;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;
using Raylib_cs;

namespace PokemonPlatinumEngine.UI;

/// <summary>The café of orders (plan 42 · PS10; style guide, "The tray"). Every drawing is ours, made of the kit's shapes.</summary>
internal static partial class ModernUi
{
    private static readonly Color TrayWood = new(120, 82, 54, 255), TrayWoodDark = new(78, 52, 36, 255), TrayTop = new(168, 122, 82, 255);

    /// <summary>Where the shelf's tile <paramref name="i"/> stands: two rows of five, then CLEAR THE TRAY under them.</summary>
    public static Rectangle CafeShelfRect(int i) => i >= CafeOrdersScreen.ClearIndex
        ? new Rectangle(660, 900, 600, 84)
        : new Rectangle(400 + i % 5 * 226, 588 + i / 5 * 150, 210, 136);

    private static Color PieceColour(CafePiece piece) => piece switch
    {
        CafePiece.Cup => new Color(228, 236, 244, 255),
        CafePiece.Milk => new Color(252, 250, 240, 255),
        CafePiece.Leaves => new Color(86, 156, 92, 255),
        CafePiece.Beans => new Color(112, 74, 52, 255),
        CafePiece.Cocoa => new Color(160, 100, 66, 255),
        CafePiece.Berry => new Color(214, 78, 112, 255),
        CafePiece.Honey => new Color(236, 176, 60, 255),
        CafePiece.Ice => new Color(160, 214, 240, 255),
        CafePiece.Bread => new Color(214, 164, 104, 255),
        _ => new Color(250, 232, 196, 255)
    };

    /// <summary>The dark rim under a nearly white piece: its own shape a little larger.</summary>
    private static void CafePieceRim(CafePiece piece, Vector2 at, float r, Color ink)
    {
        float w = MathF.Max(2f, r * 0.1f);
        switch (piece)
        {
            case CafePiece.Cup:
                UiShapes.Fill(new Rectangle(at.X - r * 0.7f - w, at.Y - r * 0.6f - w, r * 1.2f + w * 2, r * 1.3f + w * 2), r * 0.3f + w, ink);
                break;
            case CafePiece.Milk:
                UiShapes.Fill(new Rectangle(at.X - r * 0.5f - w, at.Y - r * 0.5f - w, r + w * 2, r * 1.35f + w * 2), r * 0.2f + w, ink);
                UiShapes.Triangle(at + new Vector2(-r * 0.5f - w, -r * 0.5f), at + new Vector2(0, -r - w * 1.5f), at + new Vector2(r * 0.5f + w, -r * 0.5f), ink);
                break;
            default:
                UiShapes.Circle(at + new Vector2(0, r * 0.3f), r * 0.55f + w, ink);
                UiShapes.Circle(at + new Vector2(0, -r * 0.2f), r * 0.4f + w, ink);
                UiShapes.Circle(at + new Vector2(0, -r * 0.6f), r * 0.24f + w, ink);
                break;
        }
    }

    /// <summary>The shift's end: the orders served, the customers who left and the tips, on a card over the counter.</summary>
    private static void DrawCafeShiftEnd(int sw, int sh, CafeOrders shift, float shown)
    {
        Dim(sw, sh, (int)(150 * shown));
        var card = new Rectangle(sw / 2f - 450, sh / 2f - 220, 900, 440);
        Panel(card, 36, border: 6, frame: CafeStampInk);
        Middle(Text.Of("cafe.orders.result"), sw / 2f, card.Y + 70, 52, Ink, UiWeight.Black);
        (string Label, string Value, Color Colour)[] columns =
        {
            (Text.Of("cafe.orders.served"), shift.Served.ToString(), Darker(Green, 0.1f)),
            (Text.Of("cafe.orders.left"), shift.Left.ToString(), shift.Left > 0 ? Red : Ink),
            (Text.Of("cafe.orders.tips"), "$" + shift.Tips.ToString("N0"), Ink)
        };
        for (int i = 0; i < columns.Length; i++)
        {
            float x = card.X + 160 + i * 290;
            Middle(columns[i].Label, x, card.Y + 150, 28, Muted, UiWeight.ExtraBold);
            Middle(columns[i].Value, x, card.Y + 222, 76, columns[i].Colour, UiWeight.Black);
        }
        Button(new Rectangle(card.X + 250, card.Y + 316, 400, 84), 42, Green, Text.Of("cafe.orders.done"), 32, true);
    }

    /// <summary>A piece's own drawing, a shape of its own on top of its colour, centred on <paramref name="at"/> within <paramref name="r"/>.</summary>
    private static void DrawCafePiece(CafePiece piece, Vector2 at, float r)
    {
        var colour = PieceColour(piece);
        var ink = Darker(colour, 0.45f);
        // The nearly white pieces stand on a dark rim of their own, or they are lost on cream
        if (piece is CafePiece.Cup or CafePiece.Milk or CafePiece.Cream) CafePieceRim(piece, at, r, Darker(colour, 0.38f));
        switch (piece)
        {
            case CafePiece.Cup:
                UiShapes.Fill(new Rectangle(at.X - r * 0.7f, at.Y - r * 0.6f, r * 1.2f, r * 1.3f), r * 0.3f, colour);
                UiShapes.Ring(at + new Vector2(r * 0.65f, 0), r * 0.35f, MathF.Max(2f, r * 0.16f), ink);
                UiShapes.Line(at + new Vector2(-r * 0.7f, -r * 0.6f), at + new Vector2(r * 0.5f, -r * 0.6f), MathF.Max(2f, r * 0.14f), ink);
                break;
            case CafePiece.Milk:
                UiShapes.Fill(new Rectangle(at.X - r * 0.5f, at.Y - r * 0.5f, r, r * 1.35f), r * 0.2f, colour);
                UiShapes.Triangle(at + new Vector2(-r * 0.5f, -r * 0.5f), at + new Vector2(0, -r), at + new Vector2(r * 0.5f, -r * 0.5f), colour);
                UiShapes.Fill(new Rectangle(at.X - r * 0.5f, at.Y, r, r * 0.3f), 2, new Color(112, 156, 214, 255));
                break;
            case CafePiece.Leaves:
                UiShapes.Circle(at + new Vector2(-r * 0.35f, r * 0.15f), r * 0.5f, colour);
                UiShapes.Circle(at + new Vector2(r * 0.35f, -r * 0.2f), r * 0.55f, Lighter(colour, 0.2f));
                UiShapes.Line(at + new Vector2(-r * 0.6f, r * 0.55f), at + new Vector2(r * 0.5f, -r * 0.45f), MathF.Max(2f, r * 0.12f), ink);
                break;
            case CafePiece.Beans:
                foreach (var o in new[] { new Vector2(-0.4f, 0.2f), new Vector2(0.4f, 0.25f), new Vector2(0, -0.35f) })
                {
                    UiShapes.Circle(at + o * r, r * 0.38f, colour);
                    UiShapes.Line(at + o * r + new Vector2(0, -r * 0.24f), at + o * r + new Vector2(0, r * 0.24f), MathF.Max(2f, r * 0.1f), ink);
                }
                break;
            case CafePiece.Cocoa:
                UiShapes.Fill(new Rectangle(at.X - r * 0.75f, at.Y - r * 0.55f, r * 1.5f, r * 1.1f), r * 0.15f, colour);
                UiShapes.Line(at + new Vector2(0, -r * 0.55f), at + new Vector2(0, r * 0.55f), MathF.Max(2f, r * 0.12f), ink);
                UiShapes.Line(at + new Vector2(-r * 0.75f, 0), at + new Vector2(r * 0.75f, 0), MathF.Max(2f, r * 0.12f), ink);
                break;
            case CafePiece.Berry:
                UiShapes.Circle(at + new Vector2(0, r * 0.15f), r * 0.65f, colour);
                UiShapes.Circle(at + new Vector2(-r * 0.2f, -r * 0.55f), r * 0.2f, new Color(86, 156, 92, 255));
                UiShapes.Circle(at + new Vector2(r * 0.15f, -r * 0.62f), r * 0.2f, new Color(86, 156, 92, 255));
                UiShapes.Circle(at + new Vector2(-r * 0.22f, -r * 0.05f), r * 0.14f, Color.White);
                break;
            case CafePiece.Honey:
                UiShapes.Fill(new Rectangle(at.X - r * 0.55f, at.Y - r * 0.35f, r * 1.1f, r * 1.1f), r * 0.35f, colour);
                UiShapes.Fill(new Rectangle(at.X - r * 0.4f, at.Y - r * 0.65f, r * 0.8f, r * 0.3f), 3, ink);
                break;
            case CafePiece.Ice:
                UiShapes.Fill(new Rectangle(at.X - r * 0.65f, at.Y - r * 0.15f, r * 0.8f, r * 0.8f), r * 0.18f, colour);
                UiShapes.Fill(new Rectangle(at.X - r * 0.1f, at.Y - r * 0.65f, r * 0.75f, r * 0.75f), r * 0.18f, Lighter(colour, 0.3f));
                break;
            case CafePiece.Bread:
                UiShapes.Fill(new Rectangle(at.X - r * 0.75f, at.Y - r * 0.2f, r * 1.5f, r * 0.8f), r * 0.2f, colour);
                UiShapes.Circle(at + new Vector2(-r * 0.35f, -r * 0.2f), r * 0.42f, colour);
                UiShapes.Circle(at + new Vector2(r * 0.35f, -r * 0.2f), r * 0.42f, colour);
                break;
            default:
                UiShapes.Circle(at + new Vector2(0, r * 0.3f), r * 0.55f, colour);
                UiShapes.Circle(at + new Vector2(0, -r * 0.2f), r * 0.4f, colour);
                UiShapes.Circle(at + new Vector2(0, -r * 0.6f), r * 0.24f, colour);
                break;
        }
    }

    public static void DrawCafeOrders(int sw, int sh, CafeOrdersScreen screen, float appear)
    {
        var shift = screen.Shift;
        var cafe = screen.Cafe;
        if (shift == null || cafe == null) return;
        Raylib.DrawRectangleGradientV(0, 0, sw, sh, TrayTop, TrayWoodDark);
        float drop = (1f - UiMotion.EaseOut(appear)) * 60f;
        string cafeId = cafe.Id;
        ScreenTitle(Text.Of($"cafe.name.{cafeId}"));
        if (screen.Phase == CafeOrdersPhase.Result) Hints(sw - Margin, CabinetHintTop, Hint("shared.keys.z", "shared.hints.leave"));
        else Hints(sw - Margin, CabinetHintTop, Hint("shared.keys.z", "cafe.orders.hint.lay"), Hint("shared.keys.x", "cafe.orders.hint.sweep"));

        // ---- the customer, the patience and the tips
        var who = new Rectangle(80, 140 + drop, 440, 320);
        Panel(who, 30, border: 6, frame: CafeStampInk);
        Label(Text.Of("cafe.orders.customer", ("n", Math.Min(shift.Number + 1, CafeOrders.Customers)), ("of", CafeOrders.Customers)), who.X + 36, who.Y + 28);
        if (shift.Waiting == 0 && !shift.Over)
        {
            UiFonts.Draw(screen.GuestName, who.X + 36, who.Y + 60, 40, Ink, UiWeight.Black);
            var guest = shift.Guest;
            if (guest.IsPokemon && guest.Member < screen.Team.Count)
            {
                var icon = PixelArtGenerator.GetPokemonIcon(screen.Team[guest.Member].Species);
                Raylib.DrawTexturePro(icon, new Rectangle(0, 0, icon.Width, icon.Height),
                    new Rectangle(who.X + 150, who.Y + 110, icon.Width * 3, icon.Height * 3), Vector2.Zero, 0f, Color.White);
            }
            else
            {
                // A regular is a head and shoulders of the kit's shapes, each in a coat of their own
                var coat = Palette.GetTypeColor(((Data.PokemonType)(1 + Math.Max(0, guest.Regular) * 2)).ToString());
                UiShapes.Fill(new Rectangle(who.X + 150, who.Y + 192, 140, 80), 40, coat);
                UiShapes.Circle(new Vector2(who.X + 220, who.Y + 160), 44, new Color(238, 196, 164, 255));
                UiShapes.Circle(new Vector2(who.X + 204, who.Y + 154), 6, Ink);
                UiShapes.Circle(new Vector2(who.X + 236, who.Y + 154), 6, Ink);
            }
            var bar = new Rectangle(who.X + 36, who.Y + 276, who.Width - 72, 26);
            UiShapes.Fill(bar, 13, new Color(220, 216, 208, 255));
            float share = shift.MostPatience > 0 ? shift.Patience / (float)shift.MostPatience : 0f;
            if (share > 0f)
                UiShapes.Fill(new Rectangle(bar.X, bar.Y, MathF.Max(26f, bar.Width * share), bar.Height), 13, share > 0.5f ? Green : share > 0.25f ? Gold : Red);
        }

        var till = new Rectangle(1400, 140 + drop, 440, 320);
        Panel(till, 30, border: 6, frame: CafeStampInk);
        Label(Text.Of("cafe.orders.tips"), till.X + 36, till.Y + 30);
        UiFonts.DrawDisplay("$" + shift.Tips.ToString("N0"), till.X + 36, till.Y + 58, 72, 0, Ink);
        Label(Text.Of("cafe.orders.served"), till.X + 36, till.Y + 180);
        UiFonts.Draw(shift.Served.ToString(), till.X + 36, till.Y + 208, 48, Green, UiWeight.Black);
        Label(Text.Of("cafe.orders.left"), till.X + 220, till.Y + 180);
        UiFonts.Draw(shift.Left.ToString(), till.X + 220, till.Y + 208, 48, shift.Left > 0 ? Red : Ink, UiWeight.Black);

        // ---- the order's cards
        if (shift.Waiting == 0 && !shift.Over)
        {
            int n = shift.Order.Count;
            for (int i = 0; i < n; i++)
            {
                var item = shift.Order[i];
                var card = new Rectangle(sw / 2f - (n * 360) / 2f + i * 360 + 10, 140 + drop, 340, 320);
                Panel(card, 30, border: 6, frame: shift.IsMade(i) ? Green : CafeStampInk);
                if (shift.IsMade(i))
                    UiShapes.Fill(new Rectangle(card.X + 6, card.Y + 6, card.Width - 12, card.Height - 12), 25, Green with { A = 34 });
                var middle = new Vector2(card.X + card.Width / 2f, card.Y + 100);
                if (item.IsDish)
                {
                    UiShapes.Circle(middle, 70, new Color(232, 232, 236, 255));
                    UiShapes.Ring(middle, 54, 4, new Color(196, 196, 204, 255));
                    DrawCafePiece(CafePiece.Bread, middle, 40);
                }
                else DrawCafePiece(CafePiece.Cup, middle, 58);
                Middle(CafeOrdersScreen.ItemName(item), card.X + card.Width / 2f, card.Y + 200, 32, Ink, UiWeight.Black);
                float step = 62, start = card.X + card.Width / 2f - (item.Pieces.Count - 1) * step / 2f;
                for (int k = 0; k < item.Pieces.Count; k++) DrawCafePiece(item.Pieces[k], new Vector2(start + k * step, card.Y + 262), 24);
                if (shift.IsMade(i))
                {
                    Middle(Text.Of("cafe.orders.ready"), card.X + card.Width / 2f, card.Y + 300, 26, Darker(Green, 0.15f), UiWeight.Black);
                    var tick = new Vector2(card.X + card.Width - 50, card.Y + 50);
                    UiShapes.Circle(tick, 28, Green);
                    UiShapes.Line(tick + new Vector2(-13, 1), tick + new Vector2(-4, 11), 7, Color.White);
                    UiShapes.Line(tick + new Vector2(-4, 11), tick + new Vector2(14, -10), 7, Color.White);
                }
            }
        }

        // ---- the tray
        var tray = new Rectangle(400, 484 + drop, 1120, 86);
        UiShapes.Fill(tray, 24, TrayWoodDark);
        UiShapes.Fill(new Rectangle(tray.X + 8, tray.Y + 8, tray.Width - 16, tray.Height - 16), 18, TrayWood);
        for (int k = 0; k < shift.Tray.Count; k++) DrawCafePiece(shift.Tray[k], new Vector2(tray.X + 90 + k * 110, tray.Y + 43), 30);

        // ---- the shelf
        for (int i = 0; i <= CafeOrdersScreen.ClearIndex; i++)
        {
            var r = ArcadeMoved(CafeShelfRect(i), drop);
            UiShapes.Shape(r, 20, CafeCardPaper, new Color(232, 218, 194, 255), CafeStampInk, 4);
            if (i == CafeOrdersScreen.ClearIndex)
                Middle(Text.Of("cafe.orders.sweep"), r.X + r.Width / 2f, r.Y + r.Height / 2f, 30, Ink, UiWeight.Black);
            else
            {
                DrawCafePiece((CafePiece)i, new Vector2(r.X + r.Width / 2f, r.Y + 52), 36);
                Middle(CafeOrdersScreen.PieceName((CafePiece)i), r.X + r.Width / 2f, r.Y + 112, 26, Ink, UiWeight.Bold);
            }
        }
        if (screen.Phase == CafeOrdersPhase.Shift)
        {
            var c = ArcadeMoved(CafeShelfRect(screen.Cursor), drop);
            UiShapes.Shape(new Rectangle(c.X - 7, c.Y - 7, c.Width + 14, c.Height + 14), 25, Color.Blank, Color.Blank, Gold, 6);
        }

        var line = new Rectangle(80, 1000, 1240, 66);
        UiShapes.Fill(line, 22, new Color(52, 34, 24, 235));
        UiFonts.Draw(screen.Line, line.X + 28, line.Y + 16, 30, Color.White, UiWeight.ExtraBold);

        switch (screen.Phase)
        {
            case CafeOrdersPhase.Intro:
                Prompt(sw, sh, Text.Of("cafe.orders.ask.title"), Text.Of("cafe.orders.ask.body", ("customers", CafeOrders.Customers)),
                    new[] { (Text.Of("cafe.orders.ask.start"), Green), (Text.Of("cabinet.ask.leave"), Blue) }, screen.Choice);
                break;
            case CafeOrdersPhase.Result:
                DrawCafeShiftEnd(sw, sh, shift, UiMotion.EaseOut(appear));
                break;
            case CafeOrdersPhase.ConfirmQuit:
                Prompt(sw, sh, Text.Of("cafe.orders.quitAsk.title"), Text.Of("cafe.orders.quitAsk.body"),
                    new[] { (Text.Of("cafe.orders.quitAsk.yes"), Red), (Text.Of("cafe.orders.quitAsk.no"), Blue) }, screen.Choice);
                break;
        }
    }
}
