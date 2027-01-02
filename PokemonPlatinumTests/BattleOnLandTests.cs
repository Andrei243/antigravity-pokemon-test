using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using Raylib_cs;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 50 · IP2: the frame that carries a battle onto the land (<see cref="BattleFrame"/>), GPU-free. Given the stage's
/// own two places on level ground it changes nothing; on any level ground it is a turn and a shift, for every recipe; on a
/// slope what is near the ground follows it and what is high up keeps to the line between the two.
/// </summary>
public class BattleFrameTests
{
    private static readonly Vector3 Up = Vector3.UnitY * BattleStage.PlatformHeight;

    private static BattleFrame Stage() => new(BattleStage.PlayerSpot + Up, BattleStage.EnemySpot + Up, (_, _) => BattleStage.PlatformHeight);

    private static void Near(Vector3 want, Vector3 is_, float by, string what) =>
        Assert.True(Vector3.Distance(want, is_) <= by, $"{what}: {is_} and not {want}");

    [Fact]
    public void OnTheStagesOwnPlacesItChangesNothing()
    {
        var frame = Stage();
        Assert.Equal(0f, frame.Turned, 5);
        Near(BattleStage.PlayerSpot + Up, frame.Feet(BattleSide.Player), 1e-3f, "the player's");
        Near(BattleStage.EnemySpot + Up, frame.Feet(BattleSide.Enemy), 1e-3f, "the foe's");
        for (int i = 0; i < 200; i++)
        {
            var p = new Vector3(-14f + i * 7 % 27, i % 11 * 0.7f, -9f + i * 5 % 31);
            Near(p, frame.World(p), 1e-3f, "a point");
        }
    }

    /// <summary>The plan's guard: every recipe through the frame, on level land anywhere and turned anyhow, gives to a hundredth what it gives on the stage.</summary>
    [Fact]
    public void EveryRecipeOnLevelLandIsTheStagesTurnedAndSetDown()
    {
        var middle = new Vector3(412.3f, 27.5f, -188.8f);
        const float yaw = 2.1f;
        var turn = Matrix4x4.CreateRotationY(yaw);
        Vector3 There(Vector3 p) => middle + Vector3.TransformNormal(p - BattleFrame.StageMiddle - Up, turn);
        var frame = new BattleFrame(There(BattleStage.PlayerSpot + Up), There(BattleStage.EnemySpot + Up), (_, _) => middle.Y);
        var places = new FxPlaces();
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
            for (int slot = 0; slot < BattleAnimator.MostSlots; slot++) places.Set(side, slot, frame.Feet(side), side == BattleSide.Player ? 1.2f : 2.2f);
        var stage = new FxPlaces();
        var wrong = new List<string>();
        foreach (var move in MoveDatabase.GetAll().Where(m => MoveFx.BatchOf(m.Name) != null || m.Id <= 467))
            foreach (float age in new[] { 0.1f, 0.35f, 0.6f, 1f })
            {
                bool self = move.Target is MoveTarget.User or MoveTarget.UserSide or MoveTarget.UserAndAllies;
                var cue = new BattleAnimator().Cue(new EffectCue
                {
                    Kind = CueKind.Move, Move = move.Name, Type = move.Type, Category = move.Category,
                    FromSide = BattleSide.Player, ToSide = self ? BattleSide.Player : BattleSide.Enemy
                });
                cue.Age = age;
                FxList was = new(), now = new(), into = new();
                var lying = new List<LyingQuad>();
                MoveFx.Play(cue, stage, was);
                MoveFx.Play(cue, places, now);
                frame.Carry(now, into, lying);
                if (was.Quads.Count != into.Quads.Count + lying.Count || was.Ribbons.Count != into.Ribbons.Count) { wrong.Add($"{move.Name} at {age}: {was.Count} pieces are {into.Count + lying.Count}"); continue; }
                int stood = 0, laid = 0;
                foreach (var q in was.Quads)
                {
                    bool lies = q.Normal.Y > 0.85f && q.Center.Y - BattleFrame.Floor < BattleFrame.LiesUnder;
                    Vector3 at = lies ? lying[laid].At + Vector3.UnitY * MathF.Min(0f, q.Center.Y - BattleFrame.Floor) + Vector3.UnitY * lying[laid].Over : into.Quads[stood].Center;
                    if (Vector3.Distance(at, There(q.Center)) > 0.01f) { wrong.Add($"{move.Name} at {age}: a {q.Shape} is at {at} and not {There(q.Center)}"); break; }
                    if (!lies && q.Along != Vector3.Zero && Vector3.Distance(into.Quads[stood].Along, Vector3.TransformNormal(q.Along, turn)) > 0.01f) { wrong.Add($"{move.Name} at {age}: a {q.Shape} points {into.Quads[stood].Along}"); break; }
                    if (lies) laid++; else stood++;
                }
            }
        Assert.True(wrong.Count == 0, string.Join("\n", wrong.Take(30)));
    }

    [Fact]
    public void ALyingQuadsCornersAreTheOnesALevelQuadIsDrawnWith()
    {
        // (as FxRenderer lays a level quad out: from the north and the west, turned by its rotation)
        static Vector3 Drawn(Vector3 at, float size, float rotation, float u, float v)
        {
            Vector3 t1 = Vector3.Normalize(Vector3.Cross(Vector3.UnitY, Vector3.UnitX)), t2 = Vector3.Cross(Vector3.UnitY, t1);
            float c = MathF.Cos(rotation), s = MathF.Sin(rotation);
            return at + (t1 * c + t2 * s) * size * u + (t2 * c - t1 * s) * size * v;
        }
        var frame = new BattleFrame(new Vector3(3, 5, 9), new Vector3(8, 5, 2), (_, _) => 5f);
        var turn = Matrix4x4.CreateRotationY(frame.Turned);
        var fx = new FxList();
        var at = frame.Feet(BattleSide.Enemy) + new Vector3(0.4f, 0.02f, 0.7f);
        fx.Flat(FxShape.Ring, at, Vector3.UnitY, 1.3f, Color.White, rotation: 0.6f);
        fx.Flat(FxShape.Ring, at + Vector3.UnitY * 2f, Vector3.UnitY, 1.3f, Color.White, rotation: 0.6f);
        var into = new FxList();
        var lying = new List<LyingQuad>();
        frame.Carry(fx, into, lying);
        Assert.Single(lying);
        Assert.Single(into.Quads);
        foreach (var (u, v) in new[] { (-1f, -1f), (1f, -1f), (1f, 1f), (0f, 1f) })
        {
            var turned = Vector3.TransformNormal(Drawn(Vector3.Zero, 1.3f, 0.6f, u, v), turn);
            var low = frame.World(at) + turned;
            Near(low with { Y = 5.02f + BattleFrame.LyingLift }, frame.Corner(lying[0], u, v), 1e-3f, "a lying corner");
            Near(turned, Drawn(Vector3.Zero, 1.3f, into.Quads[0].Rotation, u, v), 1e-3f, "a corner over the ground");
        }
    }

    [Fact]
    public void OnASlopeTheGroundIsFollowedAndABeamIsStraight()
    {
        // Rising to the south three in ten, a hump of half a metre in the middle
        static float Land(float x, float z) => z * 0.3f + 0.5f * MathF.Max(0f, 1f - MathF.Abs(z) / 1.5f);
        var own = new Vector3(0, Land(0, -4), -4);
        var foe = new Vector3(0, Land(0, 4), 4);
        var frame = new BattleFrame(own, foe, Land);
        Assert.Equal(8f, frame.Length, 4);
        Near(own, frame.World(frame.Feet(BattleSide.Player)), 0.02f, "the player's");
        Near(foe, frame.World(frame.Feet(BattleSide.Enemy)), 0.02f, "the foe's");
        for (float t = 0; t <= 1; t += 0.1f)
        {
            var on = Vector3.Lerp(frame.Feet(BattleSide.Player), frame.Feet(BattleSide.Enemy), t);
            var low = frame.World(on);
            Assert.Equal(Land(low.X, low.Z), low.Y, 1);
            // Two metres up it is the straight line from the one to the other
            var high = frame.World(on + Vector3.UnitY * 2f);
            Assert.Equal(own.Y + (foe.Y - own.Y) * t + 2f, high.Y, 2);
        }
        // And back again, wherever it was
        for (int i = 0; i < 100; i++)
        {
            var p = new Vector3(-9f + i * 7 % 13, BattleFrame.Floor + i % 9 * 0.4f, i * 5 % 17);
            Near(p, frame.Local(frame.World(p)), 0.02f, "a point there and back");
        }
    }

    [Fact]
    public void ABodyIsSetOnTheLandByTheSameTurn()
    {
        var frame = new BattleFrame(new Vector3(10, 2, 10), new Vector3(10, 2, 3), (_, _) => 2f);
        // Turned to the foe in the battle's own space, a body is turned to the foe on the land
        var toward = -BattleFrame.StageBack;
        var root = Matrix4x4.CreateRotationY(MathF.Atan2(toward.X, toward.Z)) * Matrix4x4.CreateTranslation(frame.Feet(BattleSide.Player));
        var set = frame.Set(root);
        Near(new Vector3(10, 2, 10), set.Translation, 1e-3f, "its feet");
        Near(new Vector3(0, 0, -1), Vector3.TransformNormal(Vector3.UnitZ, set), 1e-3f, "its way");
    }
}

/// <summary>
/// Plan 50 · IP2: the camera's shots on the land (<see cref="BattleShots"/>), which the finder asks for and the picture
/// takes, on floors built of boxes.
/// </summary>
public class BattleShotTests
{
    private static OpenMap Floor(params OpenBox[] more)
    {
        var map = new OpenMap("BattleFloor", "Test");
        map.Add(OpenBox.Metres("floor", -50, -1, -50, 50, 0, 50));
        foreach (var box in more) map.Add(box);
        return map;
    }

    private static readonly OpenBox[] NoHouses = Array.Empty<OpenBox>();

    private static readonly OpenVec Own = new(0, 0, -3.5), Foe = new(0, 0, 3.5);

    [Fact]
    public void TheMenusShotLooksOverAShoulderAtTheFoe()
    {
        var right = BattleShots.Menu(Own, Foe, 1, 1, 1);
        var left = BattleShots.Menu(Own, Foe, 1, 1, -1);
        // Behind the player's Pokémon, over it, one to a side of the line (looking south, right is west)
        Assert.True(right.Eye.Z < Own.Z - 2 && right.Eye.Y > 1.5 && right.Eye.X < 0);
        Assert.Equal(-right.Eye.X, left.Eye.X, 6);
        Assert.Equal(right.Target, left.Target);
    }

    [Fact]
    public void AShotIsBroughtInShortOfAWallAndUpOffTheGround()
    {
        var shot = BattleShots.Menu(Own, Foe, 1, 1, 1);
        var pivot = BattleShots.MenuPivot(Own, Foe, 1);
        static double Level(double x, double z) => 0;
        var (open, all) = BattleShots.LetDown(Floor().Ground, Level, NoHouses, shot, pivot);
        Assert.Equal(1, all);
        Assert.Equal(shot, open);
        // A wall two metres before where it would stand
        var (held, clear) = BattleShots.LetDown(Floor(OpenBox.Metres("wall", -50, 0, shot.Eye.Z + 1, 50, 9, shot.Eye.Z + 2)).Ground, Level, NoHouses, shot, pivot);
        Assert.InRange(clear, 0.5, 0.95);
        Assert.True(held.Eye.Z > shot.Eye.Z + 2, $"{held.Eye}");
        // A wall just behind it, which its own way never met, is stood off from as well
        var (just, _) = BattleShots.LetDown(Floor(OpenBox.Metres("wall", -50, 0, shot.Eye.Z - 1, 50, 9, shot.Eye.Z - 0.1)).Ground, Level, NoHouses, shot, pivot);
        Assert.True(just.Eye.Z > shot.Eye.Z + 0.1, $"{just.Eye}");
        // Ground that rises under it lifts it
        var (over, _) = BattleShots.LetDown(Floor().Ground, (_, z) => z < -6 ? 4 : 0, NoHouses, shot, pivot);
        Assert.Equal(4 + BattleShots.OverLand, over.Eye.Y, 6);
    }

    /// <summary>A building is drawn past its solid (its porch, its sign): the camera keeps a porch's depth off it. At Paldea's League it stood in one.</summary>
    [Fact]
    public void ACameraKeepsAPorchsDepthOffABuilding()
    {
        var shot = BattleShots.Menu(Own, Foe, 1, 1, 1);
        var pivot = BattleShots.MenuPivot(Own, Foe, 1);
        static double Level(double x, double z) => 0;
        var house = OpenBox.Metres("house", -20, 0, shot.Eye.Z - 9, 20, 9, shot.Eye.Z + 0.2);
        var map = Floor(house);
        var (wall, _) = BattleShots.LetDown(map.Ground, Level, NoHouses, shot, pivot);
        var (off, clear) = BattleShots.LetDown(map.Ground, Level, new[] { house }, shot, pivot);
        Assert.InRange(wall.Eye.Z - (shot.Eye.Z + 0.2), 0.1, 0.5);
        Assert.Equal(BattleShots.OffAHouse, off.Eye.Z - (shot.Eye.Z + 0.2), 3);
        Assert.True(clear < 1);
        // One behind the two is no matter
        Assert.Equal(1, BattleShots.LetDown(map.Ground, Level, new[] { OpenBox.Metres("far", -20, 0, 9, 20, 9, 12) }, shot with { Eye = shot.Eye + new OpenVec(0, 0, 2) }, pivot).Clear);
    }

    [Fact]
    public void APlacesShotsStandWhereNothingIsInTheirWay()
    {
        var map = Floor(OpenBox.Metres("house", -9, 0, -14, 9, 6, -7), OpenBox.Metres("barn", 6, 0, -5, 12, 5, 6));
        var ask = new BattleAsk(OpenPos.FromMetres(0, 0, -2), OpenPos.FromMetres(0, 0, -1), 1, 1);
        var place = BattleGround.Find(map, ask).Place!;
        foreach (var shot in new[] { BattleShots.MenuAt(place, map.Ground, 1, 1), BattleShots.SideAt(place, map.Ground, 1, 1) })
        {
            Assert.True(shot.Eye.Y >= 0.3);
            var way = place.Foe + new OpenVec(0, 0.6, 0) - shot.Eye;
            Assert.Null(map.Ground.Raycast(shot.Eye, way.Normalized(), way.Length));
        }
    }
}

/// <summary>
/// Plan 50 · IP2 in the whole game with no window: the switch is the picture's alone, so a battle fought with it on is,
/// answer for answer, the one fought with it off, and the player's body never leaves where it met the foe. It seeds the
/// dice, so it runs with the recordings, alone.
/// </summary>
[Collection("Recordings")]
public class BattleOnLandGameTests
{
    private const float Frame = 1f / 60f;

    private static (string Told, OpenPos Before, OpenPos After) Fight(bool onTheLand)
    {
        (string, OpenPos, OpenPos) fought = default;
        Headless.Play(engine =>
        {
            Dice.Seed(50);
            var map = OpenLabGame.Lay(engine);
            var game = engine.Drive;
            game.BattlesOnTheLand = onTheLand;
            var at = OpenPos.FromMetres(0, map.Ground.Footing(0, 22, 20, -20, walkableOnly: true)!.Value.Y, 22);
            game.PlaceOpen(map, at, OpenYaw.South);
            var before = game.OpenField!.Player.Pos;
            var wild = new Pokemon(PokemonDatabase.Get("Bidoof")!, 30, new Random(5));
            game.MeetWildAt(wild, before.Plus(0, 0, 900));
            var told = new List<string>();
            BattleEngine? battle = null;
            for (int i = 0; i < 60 * 240 && (battle == null || game.State != GameState.Overworld); i++)
            {
                InputManager.Feed(ActionFrame.None);
                engine.Update(Frame);
                if (game.State != GameState.Battle || game.Battle is not { } b) continue;
                battle = b;
                if (i % 30 != 0) continue;
                if (b.HUD.MenuState == BattleMenuState.Main) b.SelectMainMenuOption(0);
                else if (b.HUD.MenuState == BattleMenuState.Moves) b.SelectMove(0);
                else if (b.IsWaitingForConfirm) b.ConfirmMessage();
                if (b.CurrentMessage is { } line && (told.Count == 0 || told[^1] != line)) told.Add(line);
            }
            Assert.NotNull(battle);
            // With no window there is no picture: the land is never asked
            Assert.Null(game.BattleLand);
            fought = (string.Join("\n", told) + $"\n{battle!.Result} {battle.Core.Record?.Seed} {battle.Core.Record?.Answers.Count}", before, game.OpenField!.Player.Pos);
        });
        return fought;
    }

    [Fact]
    public void TheSwitchChangesNothingOfTheBattleNorOfWhereThePlayerStands()
    {
        var off = Fight(false);
        var on = Fight(true);
        Assert.Equal(off.Told, on.Told);
        Assert.Equal(off.Before, off.After);
        Assert.Equal(on.Before, on.After);
    }

    [Fact]
    public void ABattleInTurnsStandsOnTheLandWhateverItsFormat()
    {
        BattleEngine Made(params string[] wilds)
        {
            var team = new Party();
            team.Add(new Pokemon(PokemonDatabase.Get("Starly")!, 20, new Random(1)));
            team.Add(new Pokemon(PokemonDatabase.Get("Shinx")!, 20, new Random(2)));
            return new BattleEngine(new BattleSetup
            {
                PlayerParty = team, Inventory = new Inventory(), Pokedex = new Pokedex(), Random = new BattleRandom(3),
                WildPokemon = wilds.Select((w, i) => new Pokemon(PokemonDatabase.Get(w)!, 20, new Random(4 + i))).ToList(),
                Format = wilds.Length > 1 ? BattleFormat.Double : BattleFormat.Single
            });
        }
        Assert.True(GameEngine.CanStandOnTheLand(Made("Bidoof")));
        // (several on a side since plan 50 · IP12)
        Assert.True(GameEngine.CanStandOnTheLand(Made("Bidoof", "Bidoof")));
    }
}
