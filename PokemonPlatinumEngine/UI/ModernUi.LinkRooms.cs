using System;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.LinkRooms;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>
/// The link rooms' games on screen (plan 42 · PS9; style guide, "The rides"): each game's briefing on the rides' card, the
/// skipping game's rope between its two turners with the four Pokémon in a row, the berry race's four lanes with a
/// Dodrio's three heads under each, the results and the prize's card. Everything is drawn with the kit's shapes and the
/// menu icons; whose a thing is goes by the Pokéathlon's team colours.
/// </summary>
internal static partial class ModernUi
{
    /// <summary>The skipping game's own colour and the berry race's: each on its band and its clock's bar.</summary>
    public static readonly Color RopeRose = new(196, 76, 108, 255), BerryPlum = new(126, 82, 168, 255);

    private static readonly Color PlankFloor = new(214, 176, 128, 255), PlankSeam = new(180, 140, 96, 255),
        RopeWall = new(244, 232, 214, 255), RopeCord = new(150, 96, 56, 255), TurnerSkin = new(238, 200, 160, 255),
        BerrySky = new(206, 232, 244, 255), BoughLeaf = new(92, 150, 74, 255), BerryRed = new(214, 64, 72, 255),
        BerryRot = new(128, 124, 70, 255), RotSpot = new(66, 58, 34, 255);

    private const float RopeFloor = 800f, RopeLeft = 260f, RopeRight = 1660f, HandHeight = 620f;
    private const float BerryTop = 250f, BerryLine = 700f, LaneWidth = 420f, ColumnGap = 120f;

    /// <summary>Where the four of the row stand across the screen.</summary>
    public static float RopeSpot(int team) => 600f + team * 240f;

    public static Color LinkColor(LinkGame game) => game == LinkGame.Rope ? RopeRose : BerryPlum;

    public static string LinkGameName(LinkGame game) => game == LinkGame.Rope ? Text.Of("rides.link.rope.name") : Text.Of("rides.link.berries.name");

    public static string LinkRoomName(LinkRoom room)
    {
        string id = room.Id;
        return Text.Of($"rides.room.{id}");
    }

    /// <summary>A prize of berries in words: none, a few, more or a basketful.</summary>
    public static string LinkPrizeWord(int tier) => tier switch
    {
        1 => Text.Of("rides.link.prize.few"),
        2 => Text.Of("rides.link.prize.more"),
        3 => Text.Of("rides.link.prize.most"),
        _ => Text.Of("rides.none")
    };

    private static void DrawLinkRoom(int sw, int sh, RideScreen screen, float rise)
    {
        switch (screen.Phase)
        {
            case RidePhase.Briefing: LinkBriefing(sw, screen, rise); break;
            case RidePhase.Riding:
                if (screen.Rope != null) RopePlaying(sw, screen);
                else BerryPlaying(sw, screen);
                LinkCount(sw, sh, screen);
                break;
            case RidePhase.Results: LinkResults(sw, screen, rise); break;
        }
    }

    private static void LinkBriefing(int sw, RideScreen screen, float rise)
    {
        var game = screen.Link!.Value;
        var room = screen.Room!;
        ScreenTitle(LinkGameName(game));
        Hints(sw - Margin, 44, Hint("shared.keys.z", "rides.link.start"), Hint("shared.keys.esc", "shared.hints.back"));
        var card = new Rectangle(sw / 2f - 620, ContentTop + 20 + rise, 1240, 780);
        Panel(card, 36);
        UiShapes.Fill(new Rectangle(card.X, card.Y, card.Width, 130), 36, LinkColor(game));
        UiFonts.Draw(LinkRoomName(room), card.X + 48, card.Y + 22, 26, Color.White, UiWeight.Black);
        UiFonts.Draw(LinkGameName(game), card.X + 48, card.Y + 52, 60, Color.White, UiWeight.Black);

        float y = card.Y + 166;
        string how = game == LinkGame.Rope ? Text.Of("rides.link.rope.howTo") : Text.Of("rides.link.berries.howTo");
        foreach (var line in Wrap(how, card.Width - 96, 32, UiWeight.Bold))
        {
            UiFonts.Draw(line, card.X + 48, y, 32, Ink, UiWeight.Bold);
            y += 44;
        }
        if (game == LinkGame.Berries)
        {
            string whose = screen.OwnDodrio ? Text.Of("rides.link.berries.own") : Text.Of("rides.link.berries.lent");
            UiFonts.Draw(whose, card.X + 48, y + 10, 28, Muted, UiWeight.ExtraBold);
        }

        var teams = LinkGames.Teams(game, room, screen.Mount!);
        for (int t = 0; t < teams.Count; t++)
        {
            var c = new Vector2(card.X + 170 + t * 300, card.Y + 530);
            UiShapes.Circle(c, 80, Disc);
            AthleteIcon(teams[t].Athletes[0].Species, c);
            float w = Math.Max(160f, UiFonts.Measure(RideRiderName(teams[t]), 26, UiWeight.Black) + 40);
            RideChip(new Rectangle(c.X - w / 2f, c.Y + 96, w, 48), teams[t], t);
        }

        int record = screen.Records.BestOf(LinkGames.KeyOf(game));
        string best = record > 0 ? Text.Of("rides.best", ("score", record.ToString("N0"))) : Text.Of("rides.link.unplayed");
        UiFonts.Draw(best, card.X + 48, card.Y + card.Height - 66, 30, Muted, UiWeight.ExtraBold);
        string pays = Text.Of("rides.link.pays", ("score", LinkGames.BandsOf(game)[0]));
        UiFonts.Draw(pays, card.X + card.Width - 48 - UiFonts.Measure(pays, 30, UiWeight.ExtraBold), card.Y + card.Height - 66, 30, Muted, UiWeight.ExtraBold);
    }

    // The bar at the top: the game and its clock, the line in the game's colour running down with the time
    private static void LinkBar(int sw, AthlonEvent ev, LinkGame game)
    {
        var bar = new Rectangle(Margin, 36, sw - Margin * 2, 92);
        Panel(bar, 28);
        UiFonts.DrawCentered(LinkGameName(game), bar.X + 36, bar.Y + bar.Height / 2f, 40, Ink, UiWeight.Black);
        int secs = (int)MathF.Ceiling(ev.SecondsLeft);
        string clock = $"{secs / 60}:{secs % 60:D2}";
        UiFonts.DrawCentered(clock, bar.X + bar.Width - 36 - UiFonts.Measure(clock, 44, UiWeight.Black), bar.Y + bar.Height / 2f, 44,
            ev.SecondsLeft <= 5f ? Red : Ink, UiWeight.Black);
        float shareLeft = ev.Length > 0 ? 1f - (float)ev.Frames / ev.Length : 0f;
        UiShapes.Fill(new Rectangle(bar.X + 24, bar.Y + bar.Height - 10, (bar.Width - 48) * shareLeft, 6), 3, LinkColor(game));
    }

    private static void LinkWord(string word, float cx, float cy, Color color)
    {
        float w = UiFonts.Measure(word, 40, UiWeight.Black) + 48;
        UiShapes.Fill(new Rectangle(cx - w / 2f, cy - 32, w, 64), 32, Color.White);
        TextMiddle(word, cx, cy, 40, color, UiWeight.Black);
    }

    private static void LinkCount(int sw, int sh, RideScreen screen)
    {
        if (screen.CountLeft <= 0f && screen.PhaseAge >= RideScreen.CountIn + 0.6f) return;
        string count = screen.CountLeft > 0f ? ((int)MathF.Ceiling(screen.CountLeft)).ToString() : Text.Of("rides.go");
        float within = screen.CountLeft > 0f ? screen.CountLeft % 1f : 1f - (screen.PhaseAge - RideScreen.CountIn) / 0.6f;
        float size = 200f + 80f * Math.Clamp(within, 0f, 1f);
        var middle = new Vector2(sw / 2f, sh / 2f);
        UiShapes.Circle(middle, 190, new Color(14, 22, 46, 150));
        TextMiddle(count, middle.X, middle.Y, size * 0.7f, Color.White, UiWeight.Black);
    }

    // ------------------------------------------------------------------ the skipping game

    // One of the two who turn the rope: legs, a shirt, a head and an arm out to the hand, which circles with the turn
    private static void Turner(float x, Color shirt, Vector2 hand)
    {
        UiShapes.Line(new Vector2(x - 24, RopeFloor), new Vector2(x - 18, RopeFloor - 100), 28, Ink);
        UiShapes.Line(new Vector2(x + 24, RopeFloor), new Vector2(x + 18, RopeFloor - 100), 28, Ink);
        UiShapes.Fill(new Rectangle(x - 50, RopeFloor - 225, 100, 140), 40, shirt);
        UiShapes.Circle(new Vector2(x, RopeFloor - 262), 44, TurnerSkin);
        UiShapes.Line(new Vector2(x + (hand.X > x ? 30 : -30), RopeFloor - 195), hand, 22, shirt);
        UiShapes.Circle(hand, 15, TurnerSkin);
    }

    private static void Rope(Vector2 left, Vector2 right, float sag)
    {
        const int Points = 40;
        var before = left;
        for (int i = 1; i <= Points; i++)
        {
            float u = (float)i / Points;
            var p = Vector2.Lerp(left, right, u) + new Vector2(0, sag * 4f * u * (1f - u));
            UiShapes.Line(before, p, 10, RopeCord);
            before = p;
        }
    }

    private static void RopePlaying(int sw, RideScreen screen)
    {
        var game = screen.Rope!;
        UiShapes.Fill(new Rectangle(0, AthlonStage, sw, RopeFloor - AthlonStage), 0, RopeWall);
        UiShapes.Fill(new Rectangle(0, RopeFloor, sw, AthlonStageBottom - RopeFloor), 0, PlankFloor);
        for (int x = 0; x < sw; x += 160)
            UiShapes.Fill(new Rectangle(x, RopeFloor, 4, AthlonStageBottom - RopeFloor), 0, PlankSeam);

        // The rope's turn: at the pass (phase 0 and 1) its middle brushes the floor, half a turn on it is high over the row
        float angle = game.Broken ? 0f : game.Phase * MathF.Tau;
        var ring = new Vector2(MathF.Sin(angle) * 18f, MathF.Cos(angle) * 18f);
        var left = new Vector2(RopeLeft + 90, HandHeight) + ring;
        var right = new Vector2(RopeRight - 90, HandHeight) + ring;
        // The middle of the cord: from the floor below the hands to well above the row
        float low = RopeFloor - HandHeight - 6, high = -330f;
        float sag = game.Broken ? low : (low + high) / 2f + (low - high) / 2f * MathF.Cos(angle);
        bool behind = !game.Broken && MathF.Sin(angle) > 0f;

        Turner(RopeLeft, Blue, left);
        Turner(RopeRight, Green, right);
        if (behind) Rope(left, right, sag);
        for (int t = 0; t < 4; t++) RopeJumperFigure(game, t);
        if (!behind) Rope(left, right, sag);

        LinkBar(sw, game, LinkGame.Rope);
        UiFonts.Draw(game.Score.ToString("N0"), Margin + 12, 150, 56, Ink, UiWeight.Black);
        UiFonts.Draw(Text.Of("rides.link.rope.turns", ("n", game.Turns)), Margin + 12, 214, 26, Muted, UiWeight.Black);
        if (!game.Broken && game.Frames - game.LastTogetherFrame is >= 0 and < 20 && game.TogetherTurns > 0)
            LinkWord(Text.Of("rides.link.rope.together"), (RopeSpot(1) + RopeSpot(2)) / 2f, 300, Selection);
    }

    private static void RopeJumperFigure(RopeSkip game, int t)
    {
        var jumper = game.Jumpers[t];
        int since = game.Frames - jumper.LastJump;
        float air = since >= 0 && since < jumper.AirLength ? (float)since / jumper.AirLength : 0f;
        float lift = jumper.Missed ? 0f : 4f * air * (1f - air) * 190f;
        float x = RopeSpot(t);
        UiShapes.Circle(new Vector2(x, RopeFloor + 6), 40 - lift / 10f, new Color(0, 0, 0, 45));
        var icon = Graphics.PixelArtGenerator.GetPokemonIcon(game.Teams[t].Athletes[0].Species);
        float w = icon.Width * 3f, h = icon.Height * 3f;
        Raylib.DrawTexturePro(icon, new Rectangle(0, 0, icon.Width, icon.Height),
            new Rectangle(MathF.Round(x), MathF.Round(RopeFloor - h / 2f - lift), w, h), new Vector2(w / 2f, h / 2f),
            jumper.Missed ? 90f : 0f, Color.White);
        float cw = Math.Max(150f, UiFonts.Measure(RideRiderName(game.Teams[t]), 24, UiWeight.Black) + 36);
        RideChip(new Rectangle(x - cw / 2f, RopeFloor + 40, cw, 44), game.Teams[t], t);
        if (jumper.Missed) LinkWord(Text.Of("rides.link.rope.oops"), x, RopeFloor - h - 40, Red);
    }

    // ------------------------------------------------------------------ the berry race

    private static void BerryFruit(Vector2 c, FallingKind kind)
    {
        switch (kind)
        {
            case FallingKind.Golden:
                UiShapes.Circle(c, 28, Gold);
                UiShapes.Circle(c + new Vector2(-9, -10), 8, Color.White);
                break;
            case FallingKind.Rotten:
                UiShapes.Circle(c, 26, BerryRot);
                UiShapes.Circle(c + new Vector2(-9, -3), 7, RotSpot);
                UiShapes.Circle(c + new Vector2(9, 9), 6, RotSpot);
                break;
            default:
                UiShapes.Circle(c, 24, BerryRed);
                UiShapes.Triangle(c + new Vector2(0, -22), c + new Vector2(24, -38), c + new Vector2(10, -16), BoughLeaf);
                break;
        }
    }

    private static void BerryPlaying(int sw, RideScreen screen)
    {
        var race = screen.Berries!;
        UiShapes.Fill(new Rectangle(0, AthlonStage, sw, 860 - AthlonStage), 0, BerrySky);
        UiShapes.Fill(new Rectangle(0, 860, sw, AthlonStageBottom - 860), 0, RaceGrass);
        float gap = (sw - 4 * LaneWidth) / 5f;
        for (int t = 0; t < 4; t++)
        {
            var pecker = race.Peckers[t];
            float left = gap + t * (LaneWidth + gap), middle = left + LaneWidth / 2f;
            UiShapes.Fill(new Rectangle(left, 190, LaneWidth, 720), 30, new Color(255, 255, 255, 120));
            for (int leaf = 0; leaf < 9; leaf++)
                UiShapes.Circle(new Vector2(left + 30 + leaf * 45, 214 + (leaf % 2) * 12), 28, BoughLeaf);

            // The berries on their way down, those this Dodrio took gone from its lane
            for (int i = 0; i < race.Berries.Count; i++)
            {
                var berry = race.Berries[i];
                if (berry.Spawn > race.Frames || berry.Arrive + 3 < race.Frames || pecker.Taken[i]) continue;
                float share = (float)(race.Frames - berry.Spawn) / berry.Fall;
                BerryFruit(new Vector2(middle + (berry.Column - 1) * ColumnGap, MathF.Round(BerryTop + (BerryLine - BerryTop) * share)), berry.Kind);
            }

            // The body and its three heads, the pecking one raised to the line
            var body = new Vector2(middle + (pecker.Stun > 0 ? MathF.Sin(race.Frames * 0.8f) * 8f : 0f), 862);
            for (int column = 0; column < BerryRace.Columns; column++)
            {
                bool up = pecker.Peck > 0 && pecker.Head == column;
                var head = new Vector2(middle + (column - 1) * ColumnGap, up ? BerryLine : BerryLine + 74);
                UiShapes.Line(body + new Vector2((column - 1) * 24, -40), head, 12, AthlonTeamColors[t]);
                UiShapes.Circle(head, up ? 34 : 24, AthlonTeamColors[t]);
                UiShapes.Circle(head + new Vector2(0, -6), 7, Color.White);
            }
            AthleteIcon(race.Teams[t].Athletes[0].Species, body, 1f, 3f);
            if (pecker.Stun > 0)
                for (int star = 0; star < 3; star++)
                {
                    float a = race.Frames * 0.3f + star * MathF.Tau / 3f;
                    UiShapes.Circle(body + new Vector2(MathF.Cos(a) * 60f, -78 + MathF.Sin(a) * 14f), 9, Gold);
                }

            float cw = Math.Max(170f, UiFonts.Measure(RideRiderName(race.Teams[t]), 24, UiWeight.Black) + 36);
            RideChip(new Rectangle(middle - cw / 2f, 262 - 90, cw, 42), race.Teams[t], t);
            TextMiddle(pecker.Score.ToString("N0"), middle, 272, 40, Ink, UiWeight.Black);
        }
        LinkBar(sw, race, LinkGame.Berries);
    }

    // ------------------------------------------------------------------ the results and the prize

    private static void LinkResults(int sw, RideScreen screen, float rise)
    {
        var game = screen.Link!.Value;
        var ev = screen.Event!;
        ScreenTitle(Text.Of("rides.results"));
        Hints(sw - Margin, 44, Hint("shared.keys.z", "shared.hints.next"));
        var board = new Rectangle(Margin, ContentTop + rise, sw - Margin * 2, 4 * 160 + 96);
        Panel(board, 30);
        float a = board.X + 820, b = board.X + 1160, c = board.X + 1460;
        if (screen.Rope != null)
        {
            TextMiddle(Text.Of("rides.link.rope.jumps"), a, board.Y + 40, 22, Muted, UiWeight.Black);
            TextMiddle(Text.Of("rides.link.rope.inTime"), b, board.Y + 40, 22, Muted, UiWeight.Black);
            TextMiddle(Text.Of("rides.score"), c, board.Y + 40, 22, Muted, UiWeight.Black);
        }
        else
        {
            TextMiddle(Text.Of("rides.score"), a, board.Y + 40, 22, Muted, UiWeight.Black);
            TextMiddle(Text.Of("rides.link.berries.caught"), b, board.Y + 40, 22, Muted, UiWeight.Black);
            TextMiddle(Text.Of("rides.link.berries.rotten"), c, board.Y + 40, 22, Muted, UiWeight.Black);
        }
        var order = screen.Berries?.Ranking ?? Enumerable.Range(0, 4).ToList();
        for (int place = 0; place < order.Count; place++)
        {
            int t = order[place];
            var row = new Rectangle(board.X + 24, board.Y + 72 + place * 160, board.Width - 48, 144);
            UiShapes.Fill(row, 24, t == 0 ? Lighter(AthlonTeamColors[0], 0.82f) : PanelBottom);
            if (screen.Berries != null) TextMiddle($"{place + 1}", row.X + 56, row.Y + row.Height / 2f, 64, place == 0 ? Gold : Muted, UiWeight.Black);
            RideChip(new Rectangle(row.X + 120, row.Y + 18, 300, 48), ev.Teams[t], t);
            AthleteIcon(ev.Teams[t].Athletes[0].Species, new Vector2(row.X + 170, row.Y + 104));
            if (screen.Rope is { } rope)
            {
                var jumper = rope.Jumpers[t];
                TextMiddle(jumper.Cleared.ToString(), a, row.Y + row.Height / 2f, 52, jumper.Missed ? Red : Ink, UiWeight.Black);
                TextMiddle(jumper.Sweet.ToString(), b, row.Y + row.Height / 2f, 44, Ink, UiWeight.Black);
                TextMiddle(rope.Score.ToString("N0"), c, row.Y + row.Height / 2f, 44, Ink, UiWeight.Black);
            }
            else
            {
                var pecker = screen.Berries!.Peckers[t];
                TextMiddle(pecker.Score.ToString("N0"), a, row.Y + row.Height / 2f, 56, Ink, UiWeight.Black);
                TextMiddle((pecker.Ripe + pecker.Golden).ToString(), b, row.Y + row.Height / 2f, 44, Ink, UiWeight.Black);
                TextMiddle(pecker.Rotten.ToString(), c, row.Y + row.Height / 2f, 44, Ink, UiWeight.Black);
            }
        }
        var foot = new Rectangle(Margin, 940 + rise, sw - Margin * 2, 92);
        Panel(foot, 30);
        string line = screen.Rope is { } run
            ? Text.Of("rides.link.rope.yourRun", ("turns", run.Turns), ("row", run.BestStreak), ("score", screen.Result.Score.ToString("N0")))
            : Text.Of("rides.yourScore", ("score", screen.Result.Score.ToString("N0")));
        UiFonts.DrawCentered(line, foot.X + 44, foot.Y + foot.Height / 2f, 36, Ink, UiWeight.ExtraBold);
        if (screen.Result.NewRecord)
        {
            string tag = Text.Of("rides.newRecord");
            float w = UiFonts.Measure(tag, 28, UiWeight.Black) + 48;
            var pill = new Rectangle(foot.X + foot.Width - 32 - w, foot.Y + 22, w, 48);
            UiShapes.Fill(pill, 24, Gold);
            TextMiddle(tag, pill.X + pill.Width / 2f, pill.Y + pill.Height / 2f, 28, Color.White, UiWeight.Black);
        }
    }

    private static void LinkPrize(int sw, int sh, RideScreen screen, float rise)
    {
        var game = screen.Link!.Value;
        ScreenTitle(LinkGameName(game));
        Hints(sw - Margin, 44, Hint("shared.keys.z", "shared.hints.close"));
        var card = new Rectangle(sw / 2f - 450, sh / 2f - 210 + rise, 900, 420);
        Panel(card, 36);
        UiShapes.Fill(new Rectangle(card.X, card.Y, card.Width, 100), 36, LinkColor(game));
        TextMiddle(Text.Of("rides.link.berriesWon"), card.X + card.Width / 2f, card.Y + 50, 40, Color.White, UiWeight.Black);
        if (screen.Tier > 0)
            for (int i = 0; i < screen.Tier * 2; i++)
                BerryFruit(new Vector2(card.X + card.Width / 2f + (i - screen.Tier + 0.5f) * 80f, card.Y + 190), FallingKind.Ripe);
        TextMiddle(LinkPrizeWord(screen.Tier), card.X + card.Width / 2f, card.Y + 310, 48, screen.Tier > 0 ? Ink : Muted, UiWeight.Black);
    }
}
