using System;
using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>
/// PLAY in the close-up (plan 35 · BN8; style guide, "The care close-up", "Playing with it"): a round of the toss or of the
/// sliding picture, chosen from two rows. The rounds are <see cref="TossGame"/>'s and <see cref="SlidingPicture"/>'s; one
/// played to its end is the book's (<see cref="CareRules.Played"/>), and one left early counts for nothing. Seeded from the
/// Pokémon, the day, its mood and the rounds of this look, so nothing is drawn from the dice.
/// </summary>
public sealed partial class CareScreen
{
    /// <summary>The rounds offered, in the choice's order.</summary>
    public const int PlayRows = 2;

    /// <summary>The options' help with the toss's press.</summary>
    public TimingAssist Assist { get; private set; }

    public CarePlay Playing { get; private set; }

    /// <summary>The row of the choice under the cursor: the toss, the picture.</summary>
    public int PlayCursor { get; private set; }

    public TossGame? Toss { get; private set; }
    public SlidingPicture? Puzzle { get; private set; }

    /// <summary>Whether the round on screen has been played to its end (and counted).</summary>
    public bool RoundOver { get; private set; }

    /// <summary>Whether the player caught this throw of the round.</summary>
    public bool ThrowCaught(int nth) => Toss is { } toss && nth < toss.Ends.Count && toss.Ends[nth] == TossEnd.Caught;

    private int rounds;

    private void StopPlaying()
    {
        Playing = CarePlay.None;
        Toss = null;
        Puzzle = null;
        RoundOver = false;
    }

    // PLAY pressed: the two rounds are offered
    private void BeginPlaying()
    {
        Playing = CarePlay.Choose;
        PlayCursor = 0;
        Holding = false;
        Note = Text.Of("care.play.choose", ("name", Pokemon?.DisplayName ?? ""));
        AudioManager.PlaySound("select");
    }

    /// <summary>B while playing: a round is left for the choice, the choice for the tools. False when nothing is being played.</summary>
    private bool LeavePlay()
    {
        if (Playing == CarePlay.None) return false;
        bool wasChoosing = Playing == CarePlay.Choose;
        int row = PlayCursor;
        StopPlaying();
        if (wasChoosing) Note = Text.Of("care.tool.help.Play");
        else
        {
            BeginPlaying();
            PlayCursor = row;
        }
        AudioManager.PlaySound("cancel");
        return true;
    }

    /// <summary>The arrows while playing: the choice's row, or a piece slid the way pushed.</summary>
    public void MovePlay(int dx, int dy)
    {
        if (dx == 0 && dy == 0) return;
        if (Playing == CarePlay.Choose && dy != 0)
        {
            PlayCursor = UiNav.Wrap(PlayCursor, Math.Sign(dy), PlayRows);
            AudioManager.PlaySound("cursor");
        }
        else if (Playing == CarePlay.Picture && Puzzle is { IsWhole: false } puzzle)
            Slid(dx != 0 ? puzzle.Push(dx, 0) : puzzle.Push(0, dy));
    }

    /// <summary>The A button while playing: the round chosen begins, the ball is thrown or caught, a round over goes back to the choice.</summary>
    public void ConfirmPlay()
    {
        if (Playing == CarePlay.Choose) { BeginRound(PlayCursor == 0 ? CarePlay.Toss : CarePlay.Picture); return; }
        if (Playing == CarePlay.None) return;
        if (RoundOver)
        {
            int row = PlayCursor;
            StopPlaying();
            BeginPlaying();
            PlayCursor = row;
            return;
        }
        if (Toss is not { } toss) return;
        var before = toss.Phase;
        toss.Press();
        if (before == TossPhase.Ready)
        {
            Note = Text.Of("care.play.tossOut");
            AudioManager.PlaySound("ball_throw");
        }
        else if (toss.Phase == TossPhase.Told) TellTheThrow();
    }

    /// <summary>A piece of the picture pressed (the pointer's): slid if the empty place is beside it.</summary>
    public void SlidePiece(int place)
    {
        if (Playing == CarePlay.Picture && Puzzle is { IsWhole: false } puzzle) Slid(puzzle.Slide(place));
    }

    /// <summary>Begins a round (the choice's; a tool's).</summary>
    public void BeginRound(CarePlay round)
    {
        if (Pokemon is not { } p || Page is not { } page || round is not (CarePlay.Toss or CarePlay.Picture)) return;
        uint seed = SplitMix.Mix(SplitMix.Fnv(p.Id.ToString("N")), (uint)Day, (uint)((page.Mood - CareRules.MoodLowest) * 64 + rounds));
        rounds++;
        StopPlaying();
        Playing = round;
        PlayCursor = round == CarePlay.Toss ? 0 : 1;
        if (round == CarePlay.Toss)
        {
            Toss = new TossGame(seed, p.FormData?.BaseStats?.Speed ?? p.Species.BaseSpeed, Assist);
            Note = Text.Of("care.play.tossHow");
        }
        else
        {
            Puzzle = new SlidingPicture(seed);
            Note = Text.Of("care.play.pictureHow", ("name", p.DisplayName));
        }
        AudioManager.PlaySound("select");
    }

    private void Slid(bool moved)
    {
        if (!moved) return;
        AudioManager.PlaySound("cursor");
        if (Puzzle!.IsWhole) Finish(Text.Of("care.play.pictureDone", ("name", Pokemon!.DisplayName), ("moves", Puzzle.Moves)));
    }

    private void AdvancePlay(float dt)
    {
        if (Toss is not { } toss || RoundOver) return;
        var phase = toss.Phase;
        int nth = toss.Throw;
        toss.Advance(dt);
        if (toss.IsOver) { Finish(Text.Of("care.play.tossDone", ("n", toss.Caught), ("of", TossGame.Throws))); return; }
        if (toss.Phase == phase && toss.Throw == nth) return;
        switch (toss.Phase)
        {
            case TossPhase.Back:
                Note = Text.Of("care.play.tossBack", ("name", Pokemon!.DisplayName));
                AudioManager.PlaySound("ball_throw");
                break;
            case TossPhase.Told:
                TellTheThrow();
                break;
            case TossPhase.Ready:
                Note = Text.Of("care.play.tossHow");
                break;
        }
    }

    private void TellTheThrow()
    {
        var end = Toss!.Last;
        Note = Text.Of($"care.play.tossEnd.{end}", ("name", Pokemon!.DisplayName));
        AudioManager.PlaySound(end == TossEnd.Caught ? "ball_click" : "ball_shake");
        if (end == TossEnd.Caught) happyFor = 0f;
    }

    // A round played to its end: the book hears of it, and it is glad
    private void Finish(string note)
    {
        RoundOver = true;
        bool counted = CareRules.Played(Page!, Pokemon!, Day);
        Note = note + " " + Text.Of(counted ? "care.play.counted" : "care.play.again", ("name", Pokemon!.DisplayName));
        happyFor = 0f;
        AudioManager.PlayCry(Pokemon!, CryMode.FieldEvent);
    }

    /// <summary>
    /// Where the ball is on the picture (0 to 1 across and down): in an arc between the hand's place at the foot and the
    /// Pokémon's head, fallen beside it when it missed.
    /// </summary>
    public Vector2 BallAt
    {
        get
        {
            var hand = HandPlace;
            if (Toss is not { } toss) return hand;
            float t = toss.At;
            var at = Vector2.Lerp(hand, Layout.Head, t);
            if (toss.Phase == TossPhase.Told && toss.Last == TossEnd.ItMissed)
                return new Vector2(at.X + 0.16f, MathF.Min(0.88f, Layout.High.Y));
            at.Y -= 0.24f * MathF.Sin(MathF.PI * Math.Clamp(t, 0f, 1f));
            return at;
        }
    }

    /// <summary>Where the player's hands are while the ball is tossed: the middle of the picture's foot.</summary>
    public static Vector2 HandPlace => new(0.5f, 0.82f);
}
