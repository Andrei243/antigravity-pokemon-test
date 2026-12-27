using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 50 · IP3: the shots of a battle on the land beyond the menu's (<see cref="BattleShots"/>), its director
/// (<see cref="LandDirector"/>) and the ways in and out (<see cref="LandWays"/>), on floors built of boxes with no window.
/// </summary>
public class LandCameraTests
{
    private static readonly OpenBox[] NoHouses = Array.Empty<OpenBox>();
    private static readonly OpenVec Own = new(0, 0, -3.5), Foe = new(0, 0, 3.5);

    private static double Level(double x, double z) => 0;

    private static OpenMap Floor(params OpenBox[] more)
    {
        var map = new OpenMap("CameraFloor", "Test");
        map.Add(OpenBox.Metres("floor", -80, -1, -80, 80, 0, 80));
        foreach (var box in more) map.Add(box);
        return map;
    }

    // ------------------------------------------------------------------ the very large

    /// <summary>The user's word of 2026-12-27: the camera goes back for a very large foe, and for nobody else.</summary>
    [Fact]
    public void OnlyAVeryLargeFoeHasTheMenusCameraGoBack()
    {
        foreach (double own in new[] { 0.6, 1.5, 3, 5 })
        {
            foreach (double foe in new[] { 0.6, 1, 2, 2.4 }) Assert.Equal(0, BattleShots.PullBack(own, foe, 3.5));
            double last = 0;
            for (double foe = 2.4; foe <= 5.0001; foe += 0.05)
            {
                double half = new BattleAsk(default, default, own, foe).Length / 2, pull = BattleShots.PullBack(own, foe, half);
                Assert.InRange(pull, 0, BattleShots.MostPull);
                // (no foe a hand taller sends it off by metres)
                Assert.True(Math.Abs(pull - last) < 0.9, $"{own} against {foe:0.00}: {last:0.00} and then {pull:0.00}");
                last = pull;
            }
        }
        // Whole, it brings the head under the foe's own box
        foreach (double own in new[] { 0.6, 1.5, 3 })
        {
            double half = new BattleAsk(default, default, own, 5).Length / 2, pull = BattleShots.PullBack(own, 5, half);
            Assert.True(BattleShots.HeadAt(own, 5, half, pull) >= BattleShots.HeadUnder - 1e-6, $"{own}: {BattleShots.HeadAt(own, 5, half, pull)}");
        }
        // Against the smallest it is gone back by metres
        Assert.True(BattleShots.PullBack(0.6, 5, 6.5) > 4);
    }

    [Fact]
    public void TheHeadsPlaceInThePictureIsTheShotsOwn()
    {
        foreach (var (own, foe) in new[] { (0.6, 1.0), (1.5, 2.0), (0.6, 5.0), (3.0, 4.0) })
        {
            double half = new BattleAsk(default, default, own, foe).Length / 2;
            var a = new OpenVec(0, 0, -half);
            var b = new OpenVec(0, 0, half);
            var shot = BattleShots.Menu(a, b, own, foe, 1);
            // (the head as the shot sees it, projected here by hand)
            var look = (shot.Target - shot.Eye).Normalized();
            var right = OpenVec.Cross(look, new OpenVec(0, 1, 0)).Normalized();
            var up = OpenVec.Cross(right, look);
            var head = b + new OpenVec(0, foe, 0) - shot.Eye;
            double y = 0.5 - 0.5 * OpenVec.Dot(head, up) / OpenVec.Dot(head, look) / Math.Tan(shot.Lens * Math.PI / 360);
            Assert.InRange(BattleShots.HeadAt(own, foe, half, BattleShots.PullBack(own, foe, half)), y - 0.02, y + 0.02);
        }
    }

    // ------------------------------------------------------------------ the player's hand

    [Fact]
    public void TurnedByNothingTheMenusShotIsItselfAndTurnedItKeepsItsDistance()
    {
        var menu = BattleShots.Menu(Own, Foe, 1, 1, 1);
        Assert.Equal(menu, BattleShots.Turned(menu, Own, Foe, 0, 0));
        var about = BattleShots.TurnedAbout(Own, Foe);
        double far = (menu.Eye - about).Length;
        for (int i = 1; i < 36; i++)
        {
            var shot = BattleShots.Turned(menu, Own, Foe, i * Math.PI / 18, i % 5 * 0.3 - 0.6);
            Assert.Equal(far, (shot.Eye - about).Length, 6);
            double up = Math.Asin((shot.Eye.Y - about.Y) / far);
            Assert.InRange(up, BattleShots.LowestTurn - 1e-9, BattleShots.HighestTurn + 1e-9);
        }
        // Half a turn round, it looks at the middle of the two from beyond the foe
        var round = BattleShots.Turned(menu, Own, Foe, Math.PI, 0);
        Assert.True(round.Eye.Z > Foe.Z);
        Assert.True((round.Target - about).Length < 1e-6);
    }

    [Fact]
    public void ATurnedShotIsLetDownLikeAnyOther()
    {
        // A wall three metres to one side of the line, a mound beyond the foe
        var map = Floor(OpenBox.Metres("wall", 3, 0, -20, 4, 9, 20));
        var place = BattleGround.Find(Floor(), new BattleAsk(OpenPos.FromMetres(0, 0, -0.5), OpenPos.FromMetres(0, 0, 0.5), 1, 1)).Place!;
        for (int i = 0; i < 24; i++)
        {
            var shot = BattleShots.MenuAt(place, map.Ground, 1, 1, i * Math.PI / 12, 0);
            Assert.True(shot.Eye.X < 3, $"turned {i * 15}: {shot.Eye} is in the wall");
            Assert.True(shot.Eye.Y >= BattleShots.OverLand * 0.7 - 1e-9);
        }
    }

    // ------------------------------------------------------------------ the first that has room

    [Fact]
    public void AShotIsTheFirstThatHasRoomWithNobodyBeforeIt()
    {
        BattleShot At(double angle) => BattleShots.Close(Foe, 1, new OpenVec(0, 0, -1), new OpenVec(1, 0, 0), angle, 3);
        var ways = new[] { At(0.4), At(1.1), At(-0.4) };
        var nobody = Array.Empty<BattleBody>();
        Assert.Equal(ways[0], BattleShots.First(Floor().Ground, Level, NoHouses, ways, nobody));
        // Somebody stands in the first one's way
        var middle = (ways[0].Eye + ways[0].Target) * 0.5;
        Assert.Equal(ways[1], BattleShots.First(Floor().Ground, Level, NoHouses, ways, new[] { new BattleBody(middle with { Y = 0 }, 1.7, 0.3) }));
        // A wall just beside the foe leaves the first two hardly any room
        var walled = Floor(OpenBox.Metres("wall", 0.8, 0, -20, 1.2, 9, 20)).Ground;
        Assert.Equal(ways[2], BattleShots.First(walled, Level, NoHouses, ways, nobody));
        // Walled in all round there is none, and the menu's is the answer
        var shut = Floor(OpenBox.Metres("a", 0.8, 0, -20, 1.2, 9, 20), OpenBox.Metres("b", -1.2, 0, -20, -0.8, 9, 20), OpenBox.Metres("c", -20, 0, 2.4, 20, 9, 2.6)).Ground;
        Assert.Null(BattleShots.First(shut, Level, NoHouses, ways, nobody));
    }

    [Fact]
    public void ASwingBeginsAndEndsOnItsShotsAndGoesRoundTheShorterWay()
    {
        var from = new BattleShot(new OpenVec(0.4, 2.8, -9), new OpenVec(0, 1.3, -3), 50);
        var to = BattleShots.Menu(new OpenVec(3, 0, 0), new OpenVec(-3, 0, 0), 1, 1, 1);
        var about = new OpenVec(0, 0.6, 0);
        Assert.Equal(from, BattleShots.Swing(from, to, about, 0));
        Assert.Equal(to, BattleShots.Swing(from, to, about, 1));
        double gone = 0;
        var last = from.Eye;
        for (int i = 1; i <= 50; i++)
        {
            var shot = BattleShots.Swing(from, to, about, i / 50.0);
            // (never through the middle, where the two stand)
            Assert.True(new OpenVec(shot.Eye.X, 0, shot.Eye.Z).Length > 5, $"{i}: {shot.Eye}");
            gone += (shot.Eye - last).Length;
            last = shot.Eye;
        }
        Assert.True(gone < Math.PI * 9, $"{gone:0.0} m");
        Assert.True(BattleShots.SwingIsClear(Floor().Ground, NoHouses, from, to, about));
        Assert.False(BattleShots.SwingIsClear(Floor(OpenBox.Metres("house", 4, 0, -8, 8, 6, -4)).Ground, NoHouses, from, to, about));
        Assert.False(BattleShots.SwingIsClear(Floor().Ground, new[] { OpenBox.Metres("house", 4, 0, -8, 8, 6, -4) }, from, to, about));
    }

    // ------------------------------------------------------------------ the director

    private static Pokemon Mon(string name) => new(PokemonDatabase.Get(name)!, 20, new Random(3));

    private sealed class Stage
    {
        public readonly OpenMap Map;
        public readonly BattlePlace Place;
        public readonly LandDirector Director;
        public readonly BattleAnimator Anim = new();
        public readonly FxPlaces Places = new();
        public readonly Pokemon Mine = Mon("Shinx"), Theirs = Mon("Bidoof");

        public Stage(params OpenBox[] more)
        {
            Map = Floor(more);
            Place = BattleGround.Find(Map, new BattleAsk(OpenPos.FromMetres(0, 0, -0.5), OpenPos.FromMetres(0, 0, 0.5), 1, 1)).Place!;
            Director = new LandDirector(Place, Map.Ground);
            var frame = BattleFrame.Of(Place);
            foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
                for (int slot = 0; slot < BattleAnimator.MostSlots; slot++) Places.Set(side, slot, frame.Feet(side), 1f, 0.35f);
            Anim.Appear(BattleSide.Player, Mine);
            Anim.Appear(BattleSide.Enemy, Theirs);
            Pass(3f);
        }

        public void Pass(float seconds)
        {
            for (float t = 0; t < seconds; t += 1 / 60f) Anim.Update(1 / 60f, Mine, Theirs);
        }

        public BattleShot Film(bool choosing = false, float seconds = 1 / 60f) => Director.Update(new LandMoment(Anim, Places, 1, 1, choosing, false, seconds));

        public EffectCue Move(BattleSide from) => Anim.Cue(new EffectCue
        {
            Kind = CueKind.Move, Move = "Tackle", Type = PokemonType.Normal, Category = MoveCategory.Physical,
            FromSide = from, ToSide = from == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player
        });
    }

    [Fact]
    public void AMoveIsFilmedFromItsUserThenCutToItsTargetAndTheMenuComesBack()
    {
        foreach (var from in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var s = new Stage();
            var menu = s.Film(choosing: true);
            Assert.Equal(LandSubject.Menu, s.Director.Subject);
            Assert.Equal(s.Director.Menu(1, 1), menu);
            var user = from == BattleSide.Player ? LandSubject.Own : LandSubject.Foe;
            var target = from == BattleSide.Player ? LandSubject.Foe : LandSubject.Own;
            s.Move(from);
            s.Pass(0.05f);
            var wind = s.Film();
            Assert.Equal((ShotKind.Attacker, user), (s.Director.Kind, s.Director.Subject));
            Assert.Equal(s.Director.Wanted, wind); // (a cut: its shot is over in a quarter of a second)
            s.Pass(0.3f);
            var hit = s.Film();
            Assert.Equal((ShotKind.Target, target), (s.Director.Kind, s.Director.Subject));
            Assert.Equal(s.Director.Wanted, hit);
            // Each looks at whoever it is of, from no nearer than a close shot stands, over the land
            var feet = target == LandSubject.Foe ? s.Place.Foe : s.Place.Own;
            Assert.True((hit.Target - feet).Length < 1);
            Assert.True(hit.Eye.Y > 0.3 && (hit.Eye - hit.Target).Length >= BattleShots.Nearest * 0.79);
            s.Pass(1.5f);
            for (int i = 0; i < 120; i++) { s.Pass(1 / 60f); s.Film(); }
            Assert.Equal(LandSubject.Menu, s.Director.Subject);
            Assert.True((s.Director.Current.Eye - s.Director.Menu(1, 1).Eye).Length < 0.05);
        }
    }

    [Fact]
    public void TheCameraKeepsToItsSideOfTheLineWhereItHasRoom()
    {
        var s = new Stage();
        var right = new OpenVec(-s.Place.Way.Z, 0, s.Place.Way.X);
        foreach (var from in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            s.Move(from);
            for (int i = 0; i < 40; i++)
            {
                s.Pass(1 / 60f);
                s.Film();
                if (s.Director.Subject == LandSubject.Menu) continue;
                Assert.True(OpenVec.Dot(s.Director.Wanted.Eye - s.Place.Middle, right) * s.Place.CameraSide > 0, $"{s.Director.Kind} of {s.Director.Subject}");
            }
            s.Pass(2f);
        }
    }

    [Fact]
    public void ThePlayersTurnIsKeptAtTheMenuAndLetGoOfOnceTheyHaveChosen()
    {
        var s = new Stage();
        s.Film(choosing: true);
        s.Director.Turn(1.2, 0.2);
        for (int i = 0; i < 200; i++) s.Film(choosing: true);
        Assert.Equal(1.2, s.Director.Yaw, 9);
        Assert.True((s.Director.Current.Eye - s.Director.Menu(1, 1).Eye).Length > 4);
        for (int i = 0; i < 200; i++) s.Film();
        Assert.Equal((0.0, 0.0), (s.Director.Yaw, s.Director.Pitch));
        Assert.Equal(s.Director.Menu(1, 1), s.Director.Wanted);
    }

    [Fact]
    public void BattlesEndIsFilmedByHowItWent()
    {
        foreach (var (how, of) in new[] { (BattleClosing.Won, LandSubject.Winners), (BattleClosing.Lost, LandSubject.Player), (BattleClosing.Ran, LandSubject.Menu) })
        {
            var s = new Stage();
            s.Film(choosing: true);
            s.Anim.NoteClosing(how);
            s.Pass(0.1f);
            s.Film();
            Assert.Equal(of, s.Director.Subject);
            // The stage's own shots know nothing of a way out that isn't theirs
            if (how == BattleClosing.Ran)
                foreach (var manner in CameraManners.All) Assert.Null(BattleCamera.ClosingNow(s.Anim, s.Places, manner));
        }
    }

    [Fact]
    public void WhateverItFilmsItIsOverTheLandAndOutOfTheWalls()
    {
        // A long house close along one side of the line
        var s = new Stage(OpenBox.Metres("house", -12, 0, -60, -3.2, 7, 60));
        foreach (var from in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            s.Move(from);
            for (int i = 0; i < 160; i++)
            {
                s.Pass(1 / 60f);
                var eye = s.Film(choosing: i > 130).Eye;
                Assert.True(eye.Y >= 0.3, $"{eye}");
                Assert.True(eye.X > -3.2, $"{s.Director.Kind} of {s.Director.Subject} from {eye}");
            }
        }
    }

    // ------------------------------------------------------------------ the ways in and out

    [Fact]
    public void TheCameraIsInWithinASecondWhateverTheWaysOwnLength()
    {
        foreach (var kind in Enum.GetValues<TransitionKind>().Where(SceneTransition.IsByPlace))
        {
            float whole = SceneTransition.OutSeconds(kind) + SceneTransition.InSeconds(kind);
            float last = 0f;
            for (float t = 0f; t <= whole; t += 1 / 60f)
            {
                var way = new LandPassing(LandPassage.In, t, whole);
                Assert.InRange(LandWays.Swung(way), last, 1f);
                last = LandWays.Swung(way);
                if (t >= LandWays.SwingSeconds) Assert.Equal(1f, last);
            }
        }
        Assert.False(SceneTransition.IsByPlace(TransitionKind.Fade));
        foreach (var kind in new[] { TransitionKind.LeaderBand, TransitionKind.EliteBand, TransitionKind.Legendary, TransitionKind.Mythical, TransitionKind.Double, TransitionKind.Grunt })
            Assert.False(SceneTransition.IsByPlace(kind));
    }

    [Fact]
    public void WhoeverGotAwayRunsAndWhoWasLeftGoesOff()
    {
        float ran = 0f, off = 0f, size = 1f;
        for (float t = 0f; t < 5f; t += 0.05f)
        {
            float now = LandWays.Ran(t);
            Assert.InRange(now, ran, LandWays.RunsFar);
            Assert.True(now - ran <= LandWays.RunPace * 0.0501f);
            var (far, large) = LandWays.Off(t);
            Assert.InRange(far, off, LandWays.GoesFar);
            Assert.InRange(large, 0f, size);
            (ran, off, size) = (now, far, large);
        }
        Assert.Equal((LandWays.RunsFar, 0f), (ran, size));
        Assert.Equal((0f, 1f), LandWays.Off(LandWays.LooksAfter));
    }

    // ------------------------------------------------------------------ a photo

    [Fact]
    public void APhotoOnTheLandIsNeverUnderIt()
    {
        var start = new CameraShot(new Vector3(0, 22, -8), new Vector3(0, 20.6f, 0), 40f);
        // (ground at 20 m that rises to the south)
        static float Land(float z) => 20f + MathF.Max(0f, z) * 0.5f;
        var photo = new BattlePhotoView(start, start.Target, (at, about) => at with { Y = MathF.Max(at.Y, Land(at.Z) + 0.5f) });
        Assert.True(Vector3.Distance(start.Position, photo.Shot.Position) < 1e-3f);
        for (int i = 0; i < 200; i++)
        {
            photo.Turn(new Vector2(1f, i % 40 < 20 ? 1f : -1f), 0.1f);
            Assert.True(photo.Shot.Position.Y >= Land(photo.Shot.Position.Z) + 0.49f);
        }
    }
}

/// <summary>
/// Plan 50 · IP3 in the whole game with no window: the ways in and out are the picture's, so with the switch on the game
/// takes to the frame the time it takes with it off, however the battle ends. It seeds the dice, so it runs with the
/// recordings, alone.
/// </summary>
[Collection("Recordings")]
public class LandWaysGameTests
{
    private const float Frame = 1f / 60f;

    private static (List<(int Frame, GameState State)> Turns, BattleResult Result, OpenPos Where) Fight(bool onTheLand, BattleResult how)
    {
        (List<(int, GameState)>, BattleResult, OpenPos) fought = default;
        Headless.Play(engine =>
        {
            Dice.Seed(503);
            var map = OpenLabGame.Lay(engine);
            var game = engine.Drive;
            game.BattlesOnTheLand = onTheLand;
            game.PlaceOpen(map, OpenPos.FromMetres(0, map.Ground.Footing(0, 22, 20, -20, walkableOnly: true)!.Value.Y, 22), OpenYaw.South);
            game.Party.Clear();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Garchomp")!, 60, new Random(8)));
            if (how == BattleResult.EnemyCaught) game.Bag.AddItem(ItemDatabase.Get("Master Ball")!, 1);
            var at = game.OpenField!.Player.Pos;
            game.MeetWildAt(new Pokemon(PokemonDatabase.Get("Bidoof")!, 5, new Random(5)), at.Plus(0, 0, 900));
            var turns = new List<(int, GameState)> { (0, game.State) };
            BattleEngine? battle = null;
            for (int i = 1; i < 60 * 240 && (battle == null || game.State != GameState.Overworld); i++)
            {
                InputManager.Feed(ActionFrame.None);
                engine.Update(Frame);
                if (game.State != turns[^1].Item2) turns.Add((i, game.State));
                Assert.False(game.LandWay.On); // (nothing is drawn, so there is no picture to be on its way)
                if (game.State != GameState.Battle || game.Battle is not { } b) continue;
                battle = b;
                if (i % 30 != 0) continue;
                if (b.HUD.MenuState == BattleMenuState.Main && how == BattleResult.PlayerRan) b.SelectMainMenuOption(3);
                else if (b.HUD.MenuState == BattleMenuState.Main && how == BattleResult.EnemyCaught) b.UseBagItem("Master Ball");
                else if (b.HUD.MenuState == BattleMenuState.Main) b.SelectMainMenuOption(0);
                else if (b.HUD.MenuState == BattleMenuState.Moves) b.SelectMove(0);
                else if (b.IsWaitingForConfirm) b.ConfirmMessage();
            }
            Assert.NotNull(battle);
            Assert.Equal(at, game.OpenField!.Player.Pos);
            fought = (turns, battle!.Result, game.OpenField!.Player.Pos);
        });
        return fought;
    }

    [Theory]
    [InlineData(BattleResult.PlayerVictory)]
    [InlineData(BattleResult.PlayerRan)]
    [InlineData(BattleResult.EnemyCaught)]
    public void WithNoCurtainTheGameTakesTheSameTimeToTheFrame(BattleResult how)
    {
        var off = Fight(false, how);
        var on = Fight(true, how);
        Assert.Equal(how, off.Result);
        Assert.Equal(off.Result, on.Result);
        Assert.Equal(off.Turns, on.Turns);
        Assert.Equal(off.Where, on.Where);
    }
}
