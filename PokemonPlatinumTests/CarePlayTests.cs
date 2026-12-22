using System;
using System.Linq;
using System.Numerics;
using Xunit;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 35 · BN8, playing with the team: the toss and the sliding picture play to their end for a seed, the toss's window
/// follows the timing assists, a day's play counts once and a round left counts for nothing; and what a locked heart takes
/// of care in the close-up and the pasture.
/// </summary>
public class CarePlayTests
{
    private const int Today = 9800;

    // Plays a round of the toss at sixty frames a second, pressing as the ball is in reach (or never)
    private static TossGame Play(uint seed, int speed, TimingAssist assist, bool press)
    {
        var toss = new TossGame(seed, speed, assist);
        for (int frame = 0; frame < 60 * 60 && !toss.IsOver; frame++)
        {
            if (toss.Phase == TossPhase.Ready || press && toss.InReach) toss.Press();
            toss.Advance(1f / 60f);
        }
        return toss;
    }

    [Fact]
    public void ATossPlaysToItsEndAndIsTheSameForItsSeed()
    {
        for (uint seed = 1; seed <= 40; seed++)
        {
            var round = Play(seed, 60, TimingAssist.Off, press: true);
            Assert.True(round.IsOver);
            Assert.Equal(TossGame.Throws, round.Ends.Count);
            // Every throw it caught came back and was caught in time
            Assert.Equal(round.ItCaught, round.Caught);
            Assert.Equal(TossGame.Throws - round.ItCaught, round.Ends.Count(e => e == TossEnd.ItMissed));
            Assert.Equal(round.Ends, Play(seed, 60, TimingAssist.Off, press: true).Ends);
        }
        // Nobody pressing: what comes back goes by
        var idle = Play(3, 200, TimingAssist.Off, press: false);
        Assert.Equal(0, idle.Caught);
        Assert.DoesNotContain(TossEnd.Caught, idle.Ends);
    }

    [Fact]
    public void AFasterPokemonCatchesMoreOften()
    {
        Assert.Equal(60, TossGame.CatchChance(0));
        Assert.Equal(75, TossGame.CatchChance(60));
        Assert.Equal(95, TossGame.CatchChance(200));
        int Caught(int speed) => Enumerable.Range(1, 400).Sum(seed => Enumerable.Range(0, TossGame.Throws).Count(new TossGame((uint)seed, speed, TimingAssist.Off).ItCatches));
        Assert.True(Caught(140) > Caught(20) + 200);
    }

    [Fact]
    public void TheTosssWindowFollowsTheTimingAssists()
    {
        var plain = new TossGame(1, 200, TimingAssist.Off).Window;
        var generous = new TossGame(1, 200, TimingAssist.Generous).Window;
        Assert.Equal(TossGame.Reach, plain.To - plain.From, 3);
        Assert.Equal(2f * TossGame.Reach, generous.To - generous.From, 3);
        // Automatic catches whatever comes back with no press but the throws
        var auto = Play(9, 200, TimingAssist.Automatic, press: false);
        Assert.True(auto.ItCaught > 0);
        Assert.Equal(auto.ItCaught, auto.Caught);

        // Too soon spoils the throw, but not under Automatic
        foreach (var assist in new[] { TimingAssist.Off, TimingAssist.Automatic })
        {
            uint seed = Enumerable.Range(1, 50).Select(s => (uint)s).First(s => new TossGame(s, 60, assist).ItCatches(0));
            var early = new TossGame(seed, 60, assist);
            early.Press();
            early.Advance(TossGame.OutTime + 0.1f);
            Assert.Equal(TossPhase.Back, early.Phase);
            early.Press();
            for (int i = 0; i < 200 && early.Ends.Count == 0; i++)
            {
                if (assist == TimingAssist.Off && early.InReach) early.Press();
                early.Advance(1f / 60f);
            }
            Assert.Equal(assist == TimingAssist.Off ? TossEnd.TooSoon : TossEnd.Caught, early.Last);
        }
        // One long frame steps over nothing: the round comes to its first end
        var slow = new TossGame(1, 200, TimingAssist.Off);
        slow.Press();
        slow.Advance(100f);
        Assert.Single(slow.Ends);
        Assert.Equal(TossPhase.Ready, slow.Phase);
    }

    [Fact]
    public void ThePictureIsMixedUpTheSameForASeedAndCanAlwaysBePutBack()
    {
        for (uint seed = 1; seed <= 25; seed++)
        {
            var picture = new SlidingPicture(seed);
            Assert.False(picture.IsWhole);
            Assert.Equal(Enumerable.Range(0, 9), picture.Pieces.OrderBy(p => p));
            Assert.Equal(picture.Pieces, new SlidingPicture(seed).Pieces);
            var way = picture.WayHome();
            Assert.InRange(way.Count, 1, 31);
            foreach (int place in way) Assert.True(picture.Slide(place));
            Assert.True(picture.IsWhole);
            Assert.Equal(8, picture.Right);
            Assert.Equal(way.Count, picture.Moves);
            Assert.False(picture.Slide(picture.GapAt - 1));
        }
        // A piece away from the empty place doesn't slide, and a push moves the one that can go that way
        var fresh = new SlidingPicture(4);
        int far = Enumerable.Range(0, 9).First(p => p != fresh.GapAt && !SlidingPicture.Beside(p, fresh.GapAt));
        Assert.False(fresh.Slide(far));
        int gap = fresh.GapAt;
        bool canRight = gap % 3 > 0;
        Assert.Equal(canRight, fresh.Push(1, 0));
        Assert.Equal(canRight ? gap - 1 : gap, fresh.GapAt);
        Assert.False(fresh.Push(1, 1));
    }

    private static (CareScreen Screen, Pokemon Pokemon, CareBook Book) Open(TimingAssist assist = TimingAssist.Automatic)
    {
        var p = Mon("Turtwig", 10);
        p.Friendship = 70;
        var book = new CareBook();
        var screen = new CareScreen();
        Assert.True(screen.Open(p, book, Today, night: false, assist));
        return (screen, p, book);
    }

    private static void PlayPicture(CareScreen screen)
    {
        foreach (int place in screen.Puzzle!.WayHome()) screen.SlidePiece(place);
    }

    [Fact]
    public void BothRoundsPlayThroughTheScreenAndADaysPlayCountsOnce()
    {
        var (screen, p, book) = Open();
        int once = FriendshipRules.ChangeFor(FriendshipEvent.Played).Low;
        screen.ChooseTool(CareTool.Play);
        screen.Hold();
        Assert.Equal(CarePlay.Choose, screen.Playing);
        Assert.False(screen.Holding);
        // The toss: pressed for each throw, caught by the assist
        screen.ConfirmPlay();
        Assert.Equal(CarePlay.Toss, screen.Playing);
        for (int i = 0; i < 60 * 60 && !screen.RoundOver; i++)
        {
            if (screen.Toss!.Phase == TossPhase.Ready) screen.ConfirmPlay();
            screen.Advance(1f / 60f);
            Assert.InRange(screen.BallAt.X, 0f, 1f);
        }
        Assert.True(screen.RoundOver);
        Assert.Equal(70 + once, p.Friendship);
        Assert.Equal(CareRules.MoodPlayed, book.Of(p).Mood);
        Assert.True(screen.Pose().Happy > 0f || screen.Age > 0f);

        // The picture, the same day: the mood lifts again, the friendship has counted the day's play
        screen.ConfirmPlay();
        Assert.Equal(CarePlay.Choose, screen.Playing);
        screen.MovePlay(0, screen.PlayCursor == 0 ? 1 : -1);
        screen.ConfirmPlay();
        Assert.Equal(CarePlay.Picture, screen.Playing);
        PlayPicture(screen);
        Assert.True(screen.RoundOver);
        Assert.Equal(70 + once, p.Friendship);
        Assert.Equal(2 * CareRules.MoodPlayed, book.Of(p).Mood);

        // The next day it counts again
        Assert.True(screen.Open(p, book, Today + 1, night: false));
        screen.BeginRound(CarePlay.Picture);
        PlayPicture(screen);
        Assert.Equal(70 + 2 * once, p.Friendship);

        // The page of it is saved and read back
        p.Id = new Guid(5, 0, 0, new byte[8]);
        book.Of(p);
        var again = new CareBook();
        again.Restore(book.ToSave());
        Assert.Equal(Today + 1, again.Of(p).PlayDay);
    }

    [Fact]
    public void ARoundLeftCountsForNothingAndCancelGoesBackAStepAtATime()
    {
        var (screen, p, book) = Open();
        screen.ChooseTool(CareTool.Play);
        screen.Hold();
        screen.ConfirmPlay();
        screen.ConfirmPlay();
        screen.Advance(0.3f);
        screen.Cancel();
        Assert.Equal(CarePlay.Choose, screen.Playing);
        screen.Cancel();
        Assert.Equal(CarePlay.None, screen.Playing);
        Assert.True(screen.IsActive);
        Assert.Equal(CareRequest.None, screen.TakeRequest());
        Assert.Equal(70, p.Friendship);
        Assert.Equal(0, book.Of(p).Mood);
        screen.Cancel();
        Assert.False(screen.IsActive);
        Assert.Equal(CareRequest.Close, screen.TakeRequest());
    }

    [Fact]
    public void ALockedHeartIsLoweredByADaysPatAMealAndADaysPlayAndTakesNoFriendship()
    {
        var p = Mon("Turtwig", 10);
        p.Friendship = 70;
        p.Lock = HeartLock.Locked("lock_test");
        var book = new CareBook();
        var page = book.Of(p);
        int gauge = HeartLock.Full;
        Assert.True(CareRules.Pat(page, p, Today));
        Assert.False(CareRules.Pat(page, p, Today));
        Assert.Equal(gauge -= HeartLock.Fall.Pat, p.Lock!.Gauge);
        Assert.True(CareRules.FeedBerry(page, p, Today, ItemDatabase.Get("Oran Berry")!));
        Assert.Equal(gauge -= HeartLock.Fall.Meal, p.Lock!.Gauge);
        Assert.True(Treats.Feed(page, p, Today, Treats.Of(null, 3)!));
        Assert.Equal(gauge -= HeartLock.Fall.Meal, p.Lock!.Gauge);
        Assert.True(CareRules.Played(page, p, Today));
        Assert.False(CareRules.Played(page, p, Today));
        Assert.Equal(gauge -= HeartLock.Fall.Play, p.Lock!.Gauge);
        Assert.Equal(70, p.Friendship);

        // The camp's own pat and berry fall once each, not twice over with the book's
        var camp = Mon("Starly", 10);
        camp.Lock = HeartLock.Locked("lock_test_2");
        var visit = new CampVisit(book, Today);
        Assert.True(visit.Pet(camp));
        Assert.Equal(HeartLock.Full - HeartLock.Fall.Pat, camp.Lock!.Gauge);
        // (another visit the same day lowers it again, as plan 44 has the camp's pat)
        Assert.True(new CampVisit(book, Today).Pet(camp));
        Assert.Equal(HeartLock.Full - 2 * HeartLock.Fall.Pat, camp.Lock!.Gauge);
        var bag = new Inventory();
        bag.AddItem(ItemDatabase.Get("Oran Berry")!, 1);
        Assert.True(visit.Feed(camp, ItemDatabase.Get("Oran Berry")!, bag));
        Assert.Equal(HeartLock.Full - 2 * HeartLock.Fall.Pat - HeartLock.Fall.Meal, camp.Lock!.Gauge);
    }

    [Fact]
    public void ALockedHeartIsRefusedByTheJobsAndTheStrollCounterAndTakenAlongAsThePCWithdrawsIt()
    {
        var p = Mon("Turtwig", 10);
        p.Lock = HeartLock.Locked("lock_test");
        foreach (var kind in new[] { JobKind.Errand, JobKind.Orchard, JobKind.HotSpring, JobKind.Cave })
            Assert.Equal(JobRefusal.Locked, new JobBoard().WhyNot(p, 4, kind));
        Assert.Null(new JobBoard().Post(p, JobKind.Cave, 4, new DateTime(2026, 6, 1)));
        Assert.Equal(StrollRefusal.Locked, StrollCounter.WhyNotPut(new StrollSave(), p));
        Assert.False(StrollCounter.Put(new StrollSave(), p, "sinnoh_meadow"));
        // The team is where a heart opens: TAKE ALONG lets it come, as the PC's own withdrawal does
        var party = new Party();
        var boxes = new PcBoxes();
        boxes.Boxes[0].Slots[0] = p;
        Assert.Equal(PokemonPlatinumEngine.Overworld.PastureRefusal.None, PokemonPlatinumEngine.Overworld.Pasture.WhyNotTake(p, party, RunRules.Normal, null));
        Assert.True(boxes.Withdraw(party, 0, 0));
        Assert.Contains(p, party.Members);
    }

    [Fact]
    public void AGoodMoodShowsInTheFaceByDay()
    {
        var (screen, p, book) = Open();
        screen.MoveHandTo(new Vector2(0.05f, 0.05f));
        var faces = new[] { -80, -30, 0, 30, 80 }.Select(mood =>
        {
            book.Of(p).Mood = mood;
            var pose = screen.Pose();
            return (pose.Happy, pose.Sleepy, PokemonAnimation.EyesOf(pose with { Blink = 0f }));
        }).ToList();
        Assert.True(faces[0].Sleepy > 0f && faces[1].Sleepy > 0f && faces[2].Sleepy == 0f);
        Assert.Equal(0f, faces[2].Happy);
        Assert.True(faces[3].Happy > 0f && faces[4].Happy > faces[3].Happy);
        Assert.Equal(EyeState.Smile, faces[4].Item3);
    }
}
