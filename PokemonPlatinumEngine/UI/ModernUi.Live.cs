using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

// A battle in real time (plan 49 · LB4; style guide, "A battle in real time"): the four moves round the side-step's
// button, each with its cooldown as a ring; the foe's HP over its head; the player's own Pokémon in the corner with the
// trainer's hits and the Mega gauge beside it; the feed of lines over it; the picture's edge red for a hit on the trainer
internal static partial class ModernUi
{
    private static readonly Color LiveBack = new(24, 30, 48, 205), LiveTrack = new(20, 26, 42, 215), LiveQuiet = new(178, 186, 206, 255), LiveTold = new(255, 208, 72, 255);

    /// <summary>The middle of the moves' cross and how far each stands from it; the player's own box; the widest line of the feed.</summary>
    internal static readonly Vector2 LiveHub = new(1652, 792);
    internal const float LiveSpread = 142f, LiveMoveRadius = 72f;
    internal static readonly Rectangle LiveOwnBox = new(48, 904, 470, 128);
    internal const float LiveFeedWidth = 620f;

    /// <summary>The Mega gauge beside the player's box (plan 49 · LB5): its middle and how far it reaches; its colours filling, enough for a move at full force, and full or a Mega's.</summary>
    internal static readonly Vector2 LiveGaugeAt = new(LiveOwnBox.X + LiveOwnBox.Width + 78, LiveOwnBox.Y + 58);
    internal const float LiveGaugeRadius = 58f;
    private static readonly Color GaugeLow = new(134, 120, 214, 255), GaugeEnough = new(214, 112, 208, 255), GaugeWhole = new(255, 176, 236, 255);

    /// <summary>Where a move's button stands, as the pad's face buttons lie: the first below, then right, left and above.</summary>
    internal static Vector2 LiveMoveAt(int slot) => LiveHub + slot switch
    {
        0 => new Vector2(0, LiveSpread),
        1 => new Vector2(LiveSpread, 0),
        2 => new Vector2(-LiveSpread, 0),
        _ => new Vector2(0, -LiveSpread)
    };

    public static void DrawLive(int sw, int sh, BattleEngine battle, LiveView view)
    {
        RedEdge(sw, sh, view);
        FoeTag(sw, sh, battle, view);
        // A menu over it all, the picture and the clock standing under it
        if (battle.LiveMenuUp)
        {
            if (battle.HUD.MenuState == BattleMenuState.Main) Dim(sw, sh, 90);
            BattleMenu(battle.HUD, sw, sh, battle, "", battle.Anim);
            LiveRefused(sw, view);
            return;
        }
        OwnBox(battle, view);
        Gauge(battle);
        LiveFeed(view);
        // (nothing can be told while a ball is out)
        if (battle.LiveFighting && battle.Anim.Ball == null) LiveMoves(battle, view);
        LiveRefused(sw, view);
    }

    /// <summary>Why something can't be done now, over the top of the picture.</summary>
    private static void LiveRefused(int sw, LiveView view)
    {
        if (view.Refused is not { } line) return;
        float shows = Math.Clamp((LiveView.LineStays - line.Age) / LiveView.LineFades, 0f, 1f), wide = UiFonts.Measure(line.Text.Replace('\n', ' '), 30, UiWeight.Black);
        var r = new Rectangle((sw - wide) / 2f - 32, 40, wide + 64, 64);
        UiShapes.Fill(r, 32, LiveBack with { A = (byte)(235 * shows) });
        UiFonts.DrawCentered(line.Text.Replace('\n', ' '), r.X + 32, r.Y + 32, 30, new Color(255, 255, 255, (int)(255 * shows)), UiWeight.Black);
    }

    /// <summary>The trainer hit: the picture's edge reddens and clears in most of a second (held to a quarter under REDUCE FLASHES).</summary>
    private static void RedEdge(int sw, int sh, LiveView view)
    {
        if (view.TrainerHitAge < 0f) return;
        float t = Math.Clamp((view.TrainerHitAge - 0.15f) / (LiveView.TrainerHitTime - 0.15f), 0f, 1f);
        float strength = Accessibility.Flash(1f - t * t * (3f - 2f * t));
        var red = new Color(214, 30, 40, (int)(175 * strength));
        var none = red with { A = 0 };
        var (x, y, w, h) = Canvas2D.Bled(sw, sh);
        const int d = 150;
        Raylib.DrawRectangleGradientV(x, y, w, d, red, none);
        Raylib.DrawRectangleGradientV(x, y + h - d, w, d, none, red);
        Raylib.DrawRectangleGradientH(x, y, d, h, red, none);
        Raylib.DrawRectangleGradientH(x + w - d, y, d, h, none, red);
    }

    private static void FoeTag(int sw, int sh, BattleEngine battle, LiveView view)
    {
        var shown = battle.Anim[BattleSide.Enemy, 0];
        if (shown.Shown is not { } foe || !shown.Present || shown.CaptureAge >= 0f && shown.CaptureDelay <= 0f || shown.SendOutAge is >= 0f and < BattleAnimator.SendOutBallTime) return;
        if (view.Camera.OnPicture(view.At(LiveWho.Foe) + Vector3.UnitY * (LiveView.DrawnHeight(foe.Height * foe.Scale) + 0.28f), sw, sh) is not { } head) return;
        bool held = battle.Clock!.Locked;
        string name = foe.DisplayName;
        float size = name.Length > 11 ? 20 : 23;
        var tag = new Rectangle(Math.Clamp(head.X - 135, 20, sw - 290), Math.Clamp(head.Y - 66, 20, sh - 200), 270, 62);
        UiShapes.Shape(tag, 16, LiveBack, LiveBack, held ? Seen(LiveTold) : new Color(255, 255, 255, 70), held ? 3 : 2);
        UiFonts.DrawCentered(name, tag.X + 16, tag.Y + 19, size, Color.White, UiWeight.Black);
        string levelWord = Text.Of("party.level");
        string level = battle.HidesLevel(BattleSide.Enemy) ? Text.Of("battle.hiddenLevel") : $"{levelWord} {foe.Level}";
        UiFonts.DrawCentered(level, tag.X + tag.Width - 16 - UiFonts.Measure(level, 20, UiWeight.Black), tag.Y + 19, 20, LiveQuiet, UiWeight.Black);
        if (foe.Status is not (StatusCondition.None or StatusCondition.Faint)) StatusPill(tag.X + tag.Width + 8, tag.Y + 4, foe.Status, 28);
        HpBar(tag.X + 14, tag.Y + 37, tag.Width - 28, 14, shown.DisplayedHp / Math.Max(1, foe.MaxHP));
    }

    private static void OwnBox(BattleEngine battle, LiveView view)
    {
        var shown = battle.Anim[BattleSide.Player, 0];
        if (shown.Shown is not { } own) return;
        var box = LiveOwnBox;
        Panel(box, 22);
        UiFonts.DrawCentered(own.DisplayName, box.X + 30, box.Y + 34, own.DisplayName.Length > 13 ? 26 : 32, Ink, UiWeight.Black);
        if (own.Status is not (StatusCondition.None or StatusCondition.Faint)) StatusPill(box.X + box.Width - 200, box.Y + 18, own.Status);
        Level(box.X + box.Width - 30, box.Y + 34, own.Level, 28);
        HpBar(box.X + 30, box.Y + 60, box.Width - 60, 20, shown.DisplayedHp / Math.Max(1, own.MaxHP));
        string numbers = $"{(int)MathF.Ceiling(shown.DisplayedHp)} / {own.MaxHP}";
        UiFonts.DrawCentered(numbers, box.X + box.Width - 30 - UiFonts.Measure(numbers, 24, UiWeight.Black), box.Y + 103, 24, Ink, UiWeight.Black);
        // Only a wild Pokémon's moves take the trainer in
        if (battle.IsTrainerBattle) return;
        bool stunned = view.Stunned;
        string word = Text.Of(stunned ? "liveBattle.stunned" : "liveBattle.trainer");
        UiFonts.DrawCentered(word, box.X + 30, box.Y + 103, 20, stunned ? Red : Muted, UiWeight.Black);
        float at = box.X + 48 + UiFonts.Measure(word, 20, UiWeight.Black);
        for (int i = 0; i < LiveTimes.TrainerHitsToStun; i++)
        {
            var c = new Vector2(at + i * 26, box.Y + 103);
            if (stunned || i < view.TrainerHits) UiShapes.Circle(c, 8, Red);
            else UiShapes.Ring(c, 8, 3, Rule);
        }
    }

    /// <summary>
    /// The Mega gauge: a ring that closes as it fills, notched at the third a move at full force takes, round the word for
    /// what is armed or could be. A Mega's empties. Nothing where nobody of the team could spend it.
    /// </summary>
    private static void Gauge(BattleEngine battle)
    {
        if (battle.Clock!.GaugeOf(LiveBattle.Mine) is not { } gauge || !battle.GaugeServes) return;
        var (c, armed) = (LiveGaugeAt, battle.Clock.Armed);
        bool enough = gauge.Filled >= LiveNumbers.GaugeOfAForce, could = battle.Clock.CouldArm().Any();
        UiShapes.Shadow(new Rectangle(c.X - 52, c.Y - 52, 104, 104), 52, 14, new Vector2(0, 5), ShadowColor);
        if (armed != LivePower.None) UiShapes.Ring(c, LiveGaugeRadius + 8, 5, Seen(LiveTold));
        LiveDial(c, LiveGaugeRadius, 13, gauge.Share, Seen(gauge.Mega != null || gauge.IsFull ? GaugeWhole : enough ? GaugeEnough : GaugeLow));
        float at = MathF.Tau * LiveNumbers.GaugeOfAForce / LiveNumbers.GaugeFull;
        var way = new Vector2(MathF.Sin(at), -MathF.Cos(at));
        UiShapes.Line(c + way * (LiveGaugeRadius - 13), c + way * LiveGaugeRadius, 3, Color.White);
        UiShapes.Circle(c, 43, armed != LivePower.None ? GaugeEnough : could || gauge.Mega != null ? new Color(98, 72, 150, 245) : LiveBack);
        string word = Text.Of(armed == LivePower.Force ? "liveBattle.gaugeForce" : armed == LivePower.Mega || gauge.Mega != null ? "liveBattle.gaugeMega" : "liveBattle.gauge");
        var rows = LiveRows(word);
        for (int i = 0; i < rows.Count; i++) LiveWord(rows[i], c + new Vector2(0, (i - (rows.Count - 1) / 2f) * 20), 78, 19, could || armed != LivePower.None || gauge.Mega != null ? Color.White : LiveQuiet);
        if (could && !battle.Watching) LiveKey(c + new Vector2(0, LiveGaugeRadius - 1), GameAction.LiveGauge);
    }

    /// <summary>The last lines of the log, the newest nearest the box, each fading by itself. Nothing waits for them.</summary>
    private static void LiveFeed(LiveView view)
    {
        float foot = LiveOwnBox.Y - 14;
        for (int i = view.Feed.Count - 1; i >= 0; i--)
        {
            var line = view.Feed[i];
            string text = line.Speaker == null ? line.Text : Text.Of("liveBattle.speaks", ("speaker", line.Speaker), ("line", line.Text));
            var rows = Wrap(text.Replace('\n', ' '), LiveFeedWidth, 22);
            float shows = Math.Clamp((LiveView.LineStays - line.Age) / LiveView.LineFades, 0f, 1f), high = 14 + rows.Count * 28;
            var r = new Rectangle(LiveOwnBox.X, foot - high, rows.Max(row => UiFonts.Measure(row, 22)) + 32, high);
            UiShapes.Fill(r, 14, LiveBack with { A = (byte)(190 * shows) });
            for (int k = 0; k < rows.Count; k++)
                UiFonts.DrawCentered(rows[k], r.X + 16, r.Y + 21 + k * 28, 22, new Color(255, 255, 255, (int)(255 * shows)));
            foot -= high + 6;
        }
    }

    private static void LiveMoves(BattleEngine battle, LiveView view)
    {
        if (battle.Anim[BattleSide.Player, 0].Shown is { } own)
            for (int slot = 0; slot < Math.Min(4, own.Moves.Count); slot++) LiveMove(battle, view, own, slot);

        float back = view.SideStepBack;
        LiveDial(LiveHub, 46, 8, back, new Color(120, 200, 240, 255));
        UiShapes.Circle(LiveHub, 36, back >= 1f ? new Color(58, 92, 128, 240) : new Color(44, 50, 66, 235));
        LiveWord(Text.Of("liveBattle.dodge"), LiveHub, 60, 16, back >= 1f ? Color.White : LiveQuiet);
        // (a recording's hands were somebody's already: no key of theirs is shown, nor what the clock would stop for)
        if (battle.Watching) return;
        LiveKey(LiveHub + new Vector2(0, 46), GameAction.LiveDodge);
        // The foe held in sight, or let go; and what stops the clock: the team, the bag, and the panel with all of it and running
        float right = LiveHub.X - LiveSpread + 14, busy = view.HandsBusy;
        right = LiveChip(right, Text.Of(battle.Clock!.Locked ? "liveBattle.letGo" : "liveBattle.hold"), GameAction.LiveTarget, Color.White);
        right = LiveChip(right, Text.Of("liveBattle.team"), GameAction.LiveTeam, Color.White);
        // (on a pad the bag has no button of its own: it is on the panel MENU opens)
        bool ownButton = InputManager.LastDevice != InputDevice.Pad || Prompts.PadName(GameAction.LiveBag) != null;
        if (ownButton || busy > 0f)
            right = LiveChip(right, busy > 0f ? Text.Of("liveBattle.bag") + " " + Tenths(busy) : Text.Of("liveBattle.bag"), ownButton ? GameAction.LiveBag : null, busy > 0f ? LiveQuiet : Color.White);
        LiveChip(right, Text.Of("liveBattle.menu"), GameAction.Menu, Color.White);
        // Nobody out: how long is left to say who comes in
        if (view.ChoosesFor is not (>= 0f and var chooses)) return;
        string ask = Text.Of("liveBattle.choose", ("seconds", Tenths(chooses)));
        float wide = UiFonts.Measure(ask, 30, UiWeight.Black);
        var r = new Rectangle((Core.GameEngine.VirtualWidth - wide) / 2f - 32, 500, wide + 104, 64);
        UiShapes.Shape(r, 32, LiveBack, LiveBack, Seen(LiveTold), 3);
        UiFonts.DrawCentered(ask, r.X + 28, r.Y + 32, 30, Color.White, UiWeight.Black);
        LiveKey(new Vector2(r.X + r.Width - 40, r.Y + 32), GameAction.LiveTeam);
    }

    private static string Tenths(float seconds) => (MathF.Ceiling(seconds * 10f) / 10f).ToString("0.0", System.Globalization.CultureInfo.InvariantCulture);

    /// <summary>A word and its key on a dark pill that ends at <paramref name="right"/>, on the row under the moves.</summary>
    /// <returns>Where the next one to its left ends.</returns>
    private static float LiveChip(float right, string word, GameAction? action, Color ink)
    {
        const float high = 36, gap = 14;
        float y = LiveHub.Y + LiveSpread + 46, wide = UiFonts.Measure(word, 18, UiWeight.Black), cap = action is { } named ? Math.Max(28, UiFonts.Measure(Prompts.NameOf(named), 17, UiWeight.Black) + 16) : -8;
        float left = right - wide - cap - 26;
        UiShapes.Fill(new Rectangle(left, y - high / 2f, right - left, high), 18, LiveBack);
        UiFonts.DrawCentered(word, left + 14, y, 18, ink, UiWeight.Black);
        if (action is { } key) LiveKey(new Vector2(right - 4 - cap / 2f, y), key);
        return left - gap;
    }

    private static void LiveMove(BattleEngine battle, LiveView view, Pokemon own, int slot)
    {
        // Left to struggle, every button does that and says so
        bool struggles = battle.Clock!.Struggles(LiveBattle.Mine);
        var move = struggles ? new Move(BattleCore.StruggleData) : own.Moves[slot];
        var c = LiveMoveAt(slot);
        var colour = Seen(Palette.GetTypeColor(move.Type.ToString()));
        var act = view.ActOf(LiveWho.Mine);
        bool told = act != null && act.Slot == (struggles ? -1 : slot);
        var (back, left) = struggles ? (1f, 0f) : view.CooldownOf(slot);
        var refused = battle.Clock!.WhyNot(LiveBattle.Mine, struggles ? -1 : slot);
        bool barred = refused is not (LiveRefusal.None or LiveRefusal.Busy or LiveRefusal.Cooldown or LiveRefusal.Down);
        bool ready = back >= 1f && !barred;
        UiShapes.Shadow(new Rectangle(c.X - 66, c.Y - 66, 132, 132), 66, 14, new Vector2(0, 5), ShadowColor);
        // The move being told wears a gold ring in the place of its own
        if (told) UiShapes.Ring(c, LiveMoveRadius, 12, Seen(LiveTold));
        else LiveDial(c, LiveMoveRadius, 12, barred ? 0f : back, ready ? Color.White : colour);
        UiShapes.Circle(c, 58, ready || told ? colour : PixelCanvas.Mix(colour, new Color(40, 46, 62, 255), 0.66f));
        var ink = ready || told ? Color.White : LiveQuiet;
        if (!ready && !told && !barred)
        {
            LiveWord(Tenths(left), c + new Vector2(0, -12), 100, 34, Color.White);
            LiveWord(move.DisplayName, c + new Vector2(0, 22), 104, 18, ink);
        }
        else
        {
            var words = LiveRows(move.DisplayName);
            for (int w = 0; w < words.Count; w++) LiveWord(words[w], c + new Vector2(0, (w - (words.Count - 1) / 2f) * 25), 106, 23, ink);
        }
        // A mastered move the gauge has enough for bears a gold mark, and a gold ring once it is what is armed
        if (!struggles && battle.Clock.MayForce(LiveBattle.Mine, move))
        {
            if (battle.Clock.Armed == LivePower.Force && !told) UiShapes.Ring(c, LiveMoveRadius + 6, 5, Seen(LiveTold));
            var at = c + new Vector2(0, -LiveMoveRadius + 2);
            UiShapes.Triangle(at + new Vector2(0, -11), at + new Vector2(-9, 0), at + new Vector2(9, 0), MasteredGold);
            UiShapes.Triangle(at + new Vector2(-9, 0), at + new Vector2(0, 11), at + new Vector2(9, 0), Darker(MasteredGold, 0.2f));
        }
        if (!battle.Watching) LiveKey(c + new Vector2(0, LiveMoveRadius - 2), GameAction.LiveMove1 + slot);
    }

    /// <summary>A move's name on its button: on two rows where it has two words or more.</summary>
    private static List<string> LiveRows(string name)
    {
        var words = name.Split(' ');
        if (words.Length < 2) return new() { name };
        int first = (words.Length + 1) / 2;
        return new() { string.Join(' ', words.Take(first)), string.Join(' ', words.Skip(first)) };
    }

    /// <summary>A word centred on a point, drawn smaller where it would be wider than it may.</summary>
    private static void LiveWord(string text, Vector2 c, float widest, float size, Color color)
    {
        float wide = UiFonts.Measure(text, size, UiWeight.Black);
        if (wide > widest) size *= widest / wide;
        UiFonts.DrawCentered(text, c.X - UiFonts.Measure(text, size, UiWeight.Black) / 2f, c.Y, size, color, UiWeight.Black);
    }

    /// <summary>The key or the pad's button of an action, on a small white cap.</summary>
    private static void LiveKey(Vector2 c, GameAction action)
    {
        string key = Prompts.NameOf(action);
        float wide = Math.Max(28, UiFonts.Measure(key, 17, UiWeight.Black) + 16);
        UiShapes.Shape(new Rectangle(c.X - wide / 2f, c.Y - 14, wide, 28), 14, Color.White, Color.White, LiveTrack, 2);
        UiFonts.DrawCentered(key, c.X - UiFonts.Measure(key, 17, UiWeight.Black) / 2f, c.Y, 17, Ink, UiWeight.Black);
    }

    /// <summary>A ring filled clockwise from the top by a share, over its dark track.</summary>
    private static void LiveDial(Vector2 c, float r, float width, float share, Color color)
    {
        UiShapes.Ring(c, r, width, LiveTrack);
        float turn = Math.Clamp(share, 0f, 1f) * MathF.Tau, middle = r - width / 2f;
        if (turn >= MathF.Tau - 1e-3f)
        {
            UiShapes.Ring(c, r - 1f, width - 2f, color);
            return;
        }
        Vector2 At(float angle) => c + new Vector2(MathF.Sin(angle), -MathF.Cos(angle)) * middle;
        const float step = MathF.Tau / 64f;
        for (float from = 0f; from < turn - 1e-4f; from += step) UiShapes.Line(At(from), At(MathF.Min(turn, from + step)), width - 2f, color);
    }
}
