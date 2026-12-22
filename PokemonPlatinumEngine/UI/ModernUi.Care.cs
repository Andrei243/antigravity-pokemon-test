using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>
/// The care close-up on screen (plan 35 · BN2; style guide, "Menu screens (G10)", "The care close-up"): the camp's
/// clearing veiled behind, the Pokémon front on as its model (its still sprite until the model is built), the marks of
/// soil on its body, the hand, the tray of tools and the panel with its fullness and mood.
/// </summary>
internal static partial class ModernUi
{
    /// <summary>The picture's square on the screen, in layout units.</summary>
    public static Rectangle CarePicture => new(510, 70, 900, 900);

    /// <summary>The tray's chips along the foot, in the tools' order.</summary>
    public static Rectangle CareToolChip(int index)
    {
        const float width = 200, height = 64, gap = 16;
        int count = Enum.GetValues<CareTool>().Length;
        float left = (GameEngine.VirtualWidth - (count * width + (count - 1) * gap)) / 2f;
        return new Rectangle(left + index * (width + gap), 984, width, height);
    }

    /// <summary>Where a point of the screen lies on the picture (0 to 1 across and down): <see cref="CareAt"/> turned round.</summary>
    public static Vector2 CareShareOf(Vector2 at) => new((at.X - CarePicture.X) / CarePicture.Width, (at.Y - CarePicture.Y) / CarePicture.Height);

    /// <summary>The two rows of the play's choice, in a panel over the picture's middle (plan 35 · BN8).</summary>
    public static Rectangle[] CarePlayRows()
    {
        var rows = new Rectangle[CareScreen.PlayRows];
        for (int i = 0; i < rows.Length; i++) rows[i] = new Rectangle(720, 456 + i * 92, 480, 76);
        return rows;
    }

    /// <summary>A piece's side on the screen: a third of the sprite's middle 126 texels at five times their size.</summary>
    public const int CarePiece = 210;

    /// <summary>The nine places of the sliding picture, reading order.</summary>
    public static Rectangle[] CarePieces()
    {
        const int gap = 8, side = 3 * CarePiece + 2 * gap;
        float left = CarePicture.X + (CarePicture.Width - side) / 2f, top = CarePicture.Y + (CarePicture.Height - side) / 2f;
        var places = new Rectangle[SlidingPicture.Places];
        for (int i = 0; i < places.Length; i++)
            places[i] = new Rectangle(left + i % 3 * (CarePiece + gap), top + i / 3 * (CarePiece + gap), CarePiece, CarePiece);
        return places;
    }

    private static Color SoilColour(SoilMark mark) => mark switch
    {
        SoilMark.Dust => new Color(196, 170, 120, 255),
        SoilMark.Mud => new Color(112, 82, 56, 255),
        SoilMark.Leaves => new Color(98, 168, 82, 255),
        SoilMark.Wet => new Color(120, 176, 230, 255),
        _ => new Color(236, 240, 248, 255)
    };

    private static Color MoodColour(CareMood mood) => mood switch
    {
        CareMood.Glum => Red,
        CareMood.Low => Darker(Gold, 0.25f),
        CareMood.Cheerful => Green,
        CareMood.Elated => Gold,
        _ => Muted
    };

    /// <summary>A point of the picture (0 to 1 across and down) on the screen.</summary>
    public static Vector2 CareAt(Vector2 share)
    {
        var r = CarePicture;
        return new Vector2(MathF.Round(r.X + share.X * r.Width), MathF.Round(r.Y + share.Y * r.Height));
    }

    public static void DrawCare(int sw, int sh, CareScreen screen)
    {
        Backdrop(sw, sh);
        CampGround(CampClearing);
        UiShapes.Fill(new Rectangle(0, 0, sw, sh), 0, new Color(Ink.R, Ink.G, Ink.B, (byte)102));
        ScreenTitle(Text.Of("care.title"));
        if (screen.Playing != CarePlay.None)
        {
            string act = screen.Playing == CarePlay.Toss && !screen.RoundOver ? screen.Toss!.Phase == TossPhase.Ready ? "care.hint.throw" : "care.hint.catch" : "shared.hints.choose";
            if (screen.Playing == CarePlay.Toss) Hints(sw - Margin, 44, Hint("shared.keys.z", act), Hint("shared.keys.esc", "shared.hints.back"));
            else if (screen.Playing == CarePlay.Picture && !screen.RoundOver) Hints(sw - Margin, 44, Hint("shared.keys.arrows", "care.hint.slide"), Hint("shared.keys.esc", "shared.hints.back"));
            else Hints(sw - Margin, 44, Hint("shared.keys.arrows", screen.Playing == CarePlay.Picture ? "care.hint.slide" : "shared.hints.move"),
                Hint("shared.keys.z", act), Hint("shared.keys.esc", "shared.hints.back"));
        }
        else Hints(sw - Margin, 44, Hint("shared.keys.arrows", "shared.hints.move"), Hint("shared.keys.z", "care.hint.hold"),
            Hint("care.keys.tool", "care.hint.tool"), Hint("shared.keys.esc", "shared.hints.back"));
        if (screen.Pokemon is not { } p) return;

        // ---- The Pokémon, front on
        var pic = CarePicture;
        if (screen.PictureShows == p.LookName && screen.Picture is { } picture)
            Raylib.DrawTexturePro(picture, new Rectangle(0, 0, picture.Width, -picture.Height), pic, Vector2.Zero, 0f, Color.White);
        else if (PokemonSprites.GetBaked(p.LookName, SpriteView.Front) is { } still)
        {
            float size = still.Width * 4f;
            var c = CareAt(new Vector2(0.5f, 0.55f));
            Raylib.DrawTexturePro(still, new Rectangle(0, 0, still.Width, still.Height),
                new Rectangle(MathF.Round(c.X - size / 2f), MathF.Round(c.Y - size / 2f), size, size), Vector2.Zero, 0f, Color.White);
        }

        var layout = screen.Layout;
        var page = screen.Page;
        // ---- The liked spot glows while the hand is near it
        if (screen.Tool == CareTool.Hand && Vector2.Distance(screen.Hand, layout.Liked) <= CareStage.Reach * 1.6f)
            UiShapes.Ring(CareAt(layout.Liked), CareStage.Reach * pic.Width, 5, new Color(Gold.R, Gold.G, Gold.B, (byte)77));
        // ---- The marks of soil, worn away dot by dot
        if (page != null)
            for (int i = 0; i < page.Marks.Count; i++)
            {
                var at = CareAt(layout.Mark(i));
                int left = Math.Max(1, (int)MathF.Ceiling(5f * (1f - screen.WearOf(i) / CareScreen.MarkWear)));
                for (int d = 0; d < left; d++)
                {
                    float angle = d * 1.3f + i;
                    UiShapes.Circle(at + new Vector2(MathF.Cos(angle), MathF.Sin(angle)) * (d == 0 ? 0f : 26f), 12, SoilColour(page.Marks[i]));
                }
            }
        // ---- A status beside the head
        if (p.Status is not (StatusCondition.None or StatusCondition.Faint))
        {
            var h = CareAt(screen.Layout.Head);
            StatusPill(h.X + 90, h.Y - 30, p.Status, 30);
        }

        // ---- The hand: a glove of the kit's shapes, pressed while held; or what is being played
        switch (screen.Playing)
        {
            case CarePlay.None: CareGlove(CareAt(screen.Hand), screen.Holding ? 0.9f : 1f); break;
            case CarePlay.Choose: CarePlayChoice(screen); break;
            case CarePlay.Toss: CareToss(screen); break;
            case CarePlay.Picture: CarePuzzle(screen, p); break;
        }

        // ---- The panel: the name, fullness and mood
        var box = new Rectangle(64, 132, 420, 230);
        Panel(box, 30);
        NameWithGender(p, box.X + 34, box.Y + 46, 34);
        Label(Text.Of("care.fullness"), box.X + 34, box.Y + 86);
        int full = page != null ? CareRules.FullnessOn(page, screen.Day) : 0;
        for (int i = 0; i < CareRules.Fullness; i++) UiShapes.Circle(new Vector2(box.X + 50 + i * 40, box.Y + 130), 14, i < full ? Gold : Rule);
        Label(Text.Of("care.mood"), box.X + 34, box.Y + 160);
        var mood = page != null ? CareRules.MoodOf(page.Mood) : CareMood.Calm;
        UiFonts.Draw(Text.Of($"care.moodWord.{mood}"), box.X + 34, box.Y + 184, 32, MoodColour(mood), UiWeight.Black);

        // ---- The tray of tools
        foreach (var tool in Enum.GetValues<CareTool>())
        {
            var chip = CareToolChip((int)tool);
            bool chosen = tool == screen.Tool;
            if (chosen) UiShapes.Shape(chip, chip.Height / 2f, Lighter(Selection, 0.14f), Darker(Selection, 0.06f), Darker(Selection, 0.3f), 3);
            else Panel(chip, chip.Height / 2f);
            string label = Text.Of($"care.tool.{tool}");
            float w = UiFonts.Measure(label, 26, UiWeight.Black);
            UiFonts.DrawCentered(label, MathF.Round(chip.X + (chip.Width - w) / 2f), chip.Y + chip.Height / 2f, 26, chosen ? Color.White : Ink, UiWeight.Black);
        }

        // ---- What the last thing done came to
        DrawWrapped(screen.Note, 1440, 160, 420, 30, Color.White, 42, UiWeight.ExtraBold);
    }

    // The glove: a palm with three fingers over it
    private static void CareGlove(Vector2 hand, float s)
    {
        for (int f = -1; f <= 1; f++) UiShapes.Circle(hand + new Vector2(f * 18f * s, -30f * s), 12 * s, Color.White);
        UiShapes.Circle(hand, 28 * s, Color.White);
        UiShapes.Ring(hand, 28 * s, 3, Ink);
    }

    // PLAY's two rounds to choose from (plan 35 · BN8)
    private static void CarePlayChoice(CareScreen screen)
    {
        var rows = CarePlayRows();
        Panel(new Rectangle(rows[0].X - 28, rows[0].Y - 28, rows[0].Width + 56, rows[^1].Y + rows[^1].Height - rows[0].Y + 56), 34);
        string[] words = { Text.Of("care.play.toss"), Text.Of("care.play.picture") };
        for (int i = 0; i < rows.Length; i++)
        {
            var r = rows[i];
            bool on = screen.PlayCursor == i;
            if (on) UiShapes.Shape(r, 26, Lighter(Selection, 0.14f), Darker(Selection, 0.06f), Darker(Selection, 0.3f), 3);
            float w = UiFonts.Measure(words[i], 34, UiWeight.Black);
            UiFonts.DrawCentered(words[i], MathF.Round(r.X + (r.Width - w) / 2f), r.Y + r.Height / 2f, 34, on ? Color.White : Ink, UiWeight.Black);
        }
    }

    // The toss: both gloves at the foot, the ring that closes on them as the ball comes back, the ball and the five throws
    private static void CareToss(CareScreen screen)
    {
        var toss = screen.Toss!;
        var hand = CareAt(CareScreen.HandPlace);
        if (toss.Phase == TossPhase.Back)
        {
            var (from, _) = toss.Window;
            float closing = Math.Clamp(1f - toss.Age / from, 0f, 1f);
            UiShapes.Ring(hand, 62 + 120 * closing, toss.InReach ? 9 : 5, toss.InReach ? Gold : new Color(255, 255, 255, 150));
        }
        CareGlove(hand + new Vector2(-34, 0), 1f);
        CareGlove(hand + new Vector2(34, 0), 1f);
        if (!screen.RoundOver)
        {
            // Smaller the further off it is, turning as it flies: a soft ball of two colours with a pale band
            float far = Math.Clamp(toss.At, 0f, 1f), size = 40 - 18 * far;
            var ball = CareAt(screen.BallAt);
            if (toss.Phase == TossPhase.Ready || toss is { Phase: TossPhase.Told, Last: TossEnd.Caught }) ball.Y -= 26;
            float turn = toss.Phase is TossPhase.Out or TossPhase.Back ? toss.Age * 7f : 0.5f;
            var across = new Vector2(MathF.Cos(turn), MathF.Sin(turn));
            UiShapes.Circle(ball, size, Red);
            UiShapes.Line(ball - across * size * 0.72f, ball + across * size * 0.72f, size * 0.5f, new Color(250, 244, 226, 255));
            UiShapes.Ring(ball, size, 3, Ink);
        }
        // How the five throws went
        var box = new Rectangle(64, 386, 420, 116);
        Panel(box, 30);
        Label(Text.Of("care.play.caught"), box.X + 34, box.Y + 20);
        for (int i = 0; i < TossGame.Throws; i++)
        {
            var c = new Vector2(box.X + 50 + i * 40, box.Y + 74);
            UiShapes.Circle(c, 14, screen.ThrowCaught(i) ? Gold : Rule);
            if (i == toss.Throw && !screen.RoundOver) UiShapes.Ring(c, 18, 3, Selection);
        }
    }

    // The sliding picture: the front sprite cut in nine over a sky and a meadow, each piece numbered, the corner's place empty
    private static void CarePuzzle(CareScreen screen, Pokemon p)
    {
        var places = CarePieces();
        var puzzle = screen.Puzzle!;
        var frame = new Rectangle(places[0].X - 22, places[0].Y - 22, places[^1].X + CarePiece - places[0].X + 44, places[^1].Y + CarePiece - places[0].Y + 44);
        Panel(frame, 34);
        var sprite = PokemonSprites.GetBaked(p.LookName, SpriteView.Front);
        for (int place = 0; place < places.Length; place++)
        {
            int piece = puzzle.Pieces[place];
            var r = places[place];
            if (piece == SlidingPicture.Gap && !puzzle.IsWhole)
            {
                UiShapes.Fill(r, 14, new Color(Ink.R, Ink.G, Ink.B, (byte)36));
                continue;
            }
            int row = piece / 3, column = piece % 3;
            UiShapes.Fill(r, 14, row switch { 0 => new Color(150, 206, 240, 255), 1 => new Color(190, 226, 236, 255), _ => new Color(132, 196, 108, 255) });
            if (row == 1) UiShapes.Fill(new Rectangle(r.X, r.Y + 150, r.Width, 60), 14, new Color(160, 212, 128, 255));
            if (row == 1) UiShapes.Fill(new Rectangle(r.X, r.Y + 150, r.Width, 30), 0, new Color(160, 212, 128, 255));
            if (sprite is { } still)
            {
                int third = (still.Width - 2) / 3;
                Raylib.DrawTexturePro(still, new Rectangle(1 + column * third, 1 + row * third, third, third), r, Vector2.Zero, 0f, Color.White);
            }
            if (!puzzle.IsWhole)
            {
                UiShapes.Circle(new Vector2(r.X + 24, r.Y + 24), 17, new Color(255, 255, 255, 220));
                string n = (piece + 1).ToString(System.Globalization.CultureInfo.InvariantCulture);
                UiFonts.DrawCentered(n, r.X + 24 - UiFonts.Measure(n, 24, UiWeight.Black) / 2f, r.Y + 24, 24, Ink, UiWeight.Black);
            }
        }
        var box = new Rectangle(64, 386, 420, 116);
        Panel(box, 30);
        Label(Text.Of("care.play.moves"), box.X + 34, box.Y + 20);
        UiFonts.Draw(puzzle.Moves.ToString(System.Globalization.CultureInfo.InvariantCulture), box.X + 34, box.Y + 52, 40, Ink, UiWeight.Black);
    }
}
