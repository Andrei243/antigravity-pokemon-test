using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Models;

/// <summary>Where the toss's ball is (plan 35 · BN8).</summary>
public enum TossPhase { Ready, Out, Back, Told, Over }

/// <summary>What the last throw came to.</summary>
public enum TossEnd { None, Caught, Missed, ItMissed, TooSoon }

/// <summary>
/// The toss (plan 35 · BN8; docs/mechanics/rulings.md, "Care", "Playing with it"), GPU-free: five throws of a soft ball. Each
/// flies out to the Pokémon, which catches it by its Speed (<see cref="CatchChance"/>, one roll a throw worked out from the
/// round's seed) and tosses it back; a press as it comes within reach catches it. The window is
/// <see cref="TimingAssists"/>': twice as long under Generous, pressed by the game under Automatic. A function of its seed,
/// the time it is given and its presses, so the same of each is the same round.
/// </summary>
public sealed class TossGame
{
    public const int Throws = 5;

    /// <summary>How long the ball flies each way, and how long a throw's end is looked at.</summary>
    public const float OutTime = 0.7f, BackTime = 0.9f, TellTime = 0.8f;

    /// <summary>How long the ball is within reach, before the assist: it opens this long before the ball lands, less a half of the longer window past it.</summary>
    public const float Reach = 0.3f;

    private readonly uint seed;
    private readonly int speed;
    private readonly TimingAssist assist;
    private bool spoiled;

    public TossGame(uint seed, int baseSpeed, TimingAssist assist)
    {
        this.seed = seed;
        speed = baseSpeed;
        this.assist = assist;
    }

    public TossPhase Phase { get; private set; } = TossPhase.Ready;

    /// <summary>Seconds into the phase.</summary>
    public float Age { get; private set; }

    /// <summary>The throw under way or just told, from 0.</summary>
    public int Throw { get; private set; }

    /// <summary>How many the player caught, and how many the Pokémon did.</summary>
    public int Caught { get; private set; }
    public int ItCaught { get; private set; }
    public TossEnd Last { get; private set; }

    /// <summary>What each throw so far came to, in order.</summary>
    public IReadOnlyList<TossEnd> Ends => ends;
    private readonly List<TossEnd> ends = new();

    public bool IsOver => Phase == TossPhase.Over;

    /// <summary>The chance in a hundred that a Pokémon of this base Speed catches a throw: 60, and one more for every four of it, 95 at most.</summary>
    public static int CatchChance(int baseSpeed) => Math.Min(95, 60 + Math.Max(0, baseSpeed) / 4);

    /// <summary>Whether the Pokémon catches this throw: the round's own answer, whenever it is asked.</summary>
    public bool ItCatches(int nth) => SplitMix.Mix(seed, (uint)nth, 0x7055u) % 100 < CatchChance(speed);

    /// <summary>When the window opens and shuts, in seconds of the ball's way back: centred on its landing in the hand.</summary>
    public (float From, float To) Window
    {
        get
        {
            float half = TimingAssists.Window(Reach, assist) / 2f;
            return (BackTime - half, BackTime + half);
        }
    }

    /// <summary>The ball is within reach now.</summary>
    public bool InReach => Phase == TossPhase.Back && Age >= Window.From && Age <= Window.To;

    /// <summary>
    /// Where the ball is: 0 in the player's hand, 1 at the Pokémon. Past the hand (under 0) once it has gone by.
    /// </summary>
    public float At => Phase switch
    {
        TossPhase.Out => Math.Clamp(Age / OutTime, 0f, 1f),
        TossPhase.Back => 1f - Age / BackTime,
        TossPhase.Told => Last switch { TossEnd.ItMissed => 1f, TossEnd.Missed or TossEnd.TooSoon => 1f - Window.To / BackTime, _ => 0f },
        _ => 0f
    };

    /// <summary>The A button: throws from the hand, or catches what comes back. A press before the ball is in reach drops it.</summary>
    public void Press()
    {
        switch (Phase)
        {
            case TossPhase.Ready:
                Go(TossPhase.Out);
                Last = TossEnd.None;
                spoiled = false;
                return;
            case TossPhase.Back when InReach && !spoiled:
                Caught++;
                End(TossEnd.Caught);
                return;
            case TossPhase.Back when Age < Window.From && TimingAssists.EarlyPressCounts(assist):
                spoiled = true;
                return;
        }
    }

    /// <summary>Time passes; however long a frame is, no phase is stepped over.</summary>
    public void Advance(float dt)
    {
        while (dt > 0f && Phase is not (TossPhase.Ready or TossPhase.Over))
        {
            float end = Phase switch { TossPhase.Out => OutTime, TossPhase.Back => Window.To, _ => TellTime };
            float step = Math.Min(dt, Math.Max(0f, end - Age));
            // Automatic's own press, as the window opens
            if (Phase == TossPhase.Back && assist == TimingAssist.Automatic && Age + step >= Window.From)
            {
                Age = Math.Max(Age, Window.From);
                Press();
                continue;
            }
            Age += step;
            dt -= step;
            if (Age < end) return;
            switch (Phase)
            {
                case TossPhase.Out:
                    if (ItCatches(Throw)) { ItCaught++; Go(TossPhase.Back); }
                    else End(TossEnd.ItMissed);
                    break;
                case TossPhase.Back:
                    End(spoiled ? TossEnd.TooSoon : TossEnd.Missed);
                    break;
                case TossPhase.Told:
                    Throw++;
                    Go(Throw >= Throws ? TossPhase.Over : TossPhase.Ready);
                    break;
            }
        }
    }

    private void End(TossEnd how)
    {
        Last = how;
        ends.Add(how);
        Go(TossPhase.Told);
    }

    private void Go(TossPhase phase)
    {
        Phase = phase;
        Age = 0f;
    }
}

/// <summary>
/// The sliding picture (plan 35 · BN8; docs/mechanics/rulings.md, "Care", "Playing with it"), GPU-free: the Pokémon's own
/// picture cut three by three with one place empty, mixed up by moves of its own from whole (so it can always be put back)
/// and slid whole again a piece at a time.
/// </summary>
public sealed class SlidingPicture
{
    public const int Side = 3, Places = Side * Side;

    /// <summary>The piece that is left out: the bottom right corner's.</summary>
    public const int Gap = Places - 1;

    /// <summary>How many moves mix it up: an even number, never the last one taken back.</summary>
    public const int MixMoves = 24;

    private readonly int[] pieces;

    /// <summary>The piece in each place, reading order; <see cref="Gap"/> is the empty one.</summary>
    public IReadOnlyList<int> Pieces => pieces;

    public int Moves { get; private set; }
    public int GapAt => Array.IndexOf(pieces, Gap);
    public bool IsWhole => pieces.Select((piece, place) => piece == place).All(right => right);

    /// <summary>How many of its eight pieces lie where they belong.</summary>
    public int Right => pieces.Where((piece, place) => piece == place && piece != Gap).Count();

    public SlidingPicture(uint seed)
    {
        pieces = Enumerable.Range(0, Places).ToArray();
        int before = -1;
        for (int i = 0; i < MixMoves || IsWhole; i++)
        {
            int gap = GapAt;
            var near = Enumerable.Range(0, Places).Where(p => p != before && Beside(p, gap)).ToList();
            int from = near[(int)(SplitMix.Mix(seed, (uint)i, 0x51DEu) % (uint)near.Count)];
            Swap(from, gap);
            before = gap;
        }
    }

    public static bool Beside(int a, int b) =>
        Math.Abs(a % Side - b % Side) + Math.Abs(a / Side - b / Side) == 1;

    /// <summary>Slides the piece in a place into the empty one beside it; false if it has none.</summary>
    public bool Slide(int place)
    {
        if (place < 0 || place >= Places || IsWhole || !Beside(place, GapAt)) return false;
        Swap(place, GapAt);
        Moves++;
        return true;
    }

    /// <summary>A push of the arrows: the piece that can move that way does (right moves the piece left of the empty place).</summary>
    public bool Push(int dx, int dy)
    {
        int x = GapAt % Side - Math.Sign(dx), y = GapAt / Side - Math.Sign(dy);
        return (dx != 0) != (dy != 0) && x is >= 0 and < Side && y is >= 0 and < Side && Slide(y * Side + x);
    }

    private void Swap(int a, int b) => (pieces[a], pieces[b]) = (pieces[b], pieces[a]);

    /// <summary>
    /// The shortest way to the whole picture from here, as the places to slide one after another: what the tests and the
    /// harness play it by (every arrangement is within thirty-one).
    /// </summary>
    public List<int> WayHome()
    {
        static string Key(int[] p) => string.Concat(p);
        string home = Key(Enumerable.Range(0, Places).ToArray());
        var from = new Dictionary<string, (string Before, int Place)> { [Key(pieces)] = ("", -1) };
        var open = new Queue<int[]>();
        open.Enqueue((int[])pieces.Clone());
        while (open.Count > 0 && !from.ContainsKey(home))
        {
            var at = open.Dequeue();
            int gap = Array.IndexOf(at, Gap);
            for (int p = 0; p < Places; p++)
            {
                if (!Beside(p, gap)) continue;
                var next = (int[])at.Clone();
                (next[p], next[gap]) = (next[gap], next[p]);
                if (from.TryAdd(Key(next), (Key(at), p))) open.Enqueue(next);
            }
        }
        var way = new List<int>();
        for (string k = home; from[k].Place >= 0; k = from[k].Before) way.Add(from[k].Place);
        way.Reverse();
        return way;
    }
}
