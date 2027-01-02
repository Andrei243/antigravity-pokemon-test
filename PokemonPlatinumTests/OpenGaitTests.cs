using System;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// How bodies go in the open regions (style guide, "Four legs", "Feet on the land"; rulings, "A body's weight in the open
/// regions"): a four-legged one up and down through its gaits with nothing in it jumping on uneven frames, the land under
/// the feet, and the stick that gathers and lets go. GPU-free.
/// </summary>
public class OpenGaitTests
{
    [Fact]
    public void FasterIsAnotherGaitAndALongerStride()
    {
        const float leg = 0.75f;
        Assert.Equal(0f, GaitMotion.GaitAt(1.2f, leg));
        Assert.InRange(GaitMotion.GaitAt(3f, leg), 0.95f, 1.05f);
        Assert.InRange(GaitMotion.GaitAt(6.2f, leg), 1.95f, 2.05f);
        Assert.Equal(3f, GaitMotion.GaitAt(11f, leg), 3);
        // (a smaller one gallops where a great one trots)
        Assert.True(GaitMotion.GaitAt(3f, 0.2f) > GaitMotion.GaitAt(3f, 1.2f));
        float gait = 0f, stride = 0f;
        for (float v = 0.5f; v < 14f; v += 0.25f)
        {
            Assert.True(GaitMotion.GaitAt(v, leg) >= gait && GaitMotion.StrideAt(v, leg) >= stride);
            (gait, stride) = (GaitMotion.GaitAt(v, leg), GaitMotion.StrideAt(v, leg));
        }
    }

    [Fact]
    public void AFootIsOnTheGroundForLessOfAStrideTheFasterItGoes()
    {
        float down = 1f;
        for (float g = 0f; g <= 3f; g += 0.1f)
        {
            var shape = GaitShape.At(g);
            Assert.InRange(shape.Down, 0.15f, 0.7f);
            Assert.True(shape.Down <= down + 1e-4f);
            down = shape.Down;
        }
        Assert.Equal(GaitShape.Walk, GaitShape.At(0f));
        Assert.Equal(GaitShape.Trot, GaitShape.At(1f));
        Assert.Equal(GaitShape.Canter, GaitShape.At(2f));
        Assert.Equal(GaitShape.Gallop, GaitShape.At(3f));
    }

    /// <summary>From a stand to a gallop, round a bend, pulled up: on frames as uneven as a real display's, no eased thing takes a leap.</summary>
    [Fact]
    public void NothingLeapsOnUnevenFrames()
    {
        var motion = new GaitMotion();
        float[] frames = { 1f / 60f, 1f / 58f, 1f / 30f, 1f / 62f, 1f / 144f, 1f / 45f };
        float time = 0f, most = 0f;
        for (int i = 0; time < 8f; i++)
        {
            float dt = frames[i % frames.Length];
            time += dt;
            float speed = time < 1f ? 0f : time < 5f ? MathF.Min(11f, (time - 1f) * 8.5f) : MathF.Max(0f, 11f - (time - 5f) * 14f);
            var (gait, lean, moving) = (motion.Gait, motion.Lean, motion.Moving);
            motion.Step(dt, speed, time is > 3f and < 4f ? 1.4f : 0f, 0.75f, new Vector2(0.2f, 0f));
            Assert.InRange(MathF.Abs(motion.Gait - gait), 0f, GaitMotion.GaitsASecond * dt + 1e-4f);
            Assert.InRange(MathF.Abs(motion.Lean - lean), 0f, 2f * dt);
            Assert.InRange(MathF.Abs(motion.Moving - moving), 0f, 9.1f * dt);
            Assert.InRange(motion.Phase, 0f, 1f);
            most = MathF.Max(most, motion.Gait);
        }
        Assert.InRange(most, 2.9f, 3f);
        Assert.Equal(0f, motion.Moving, 1);
    }

    /// <summary>A hillside rising one in two to the east: the body that looks up it has the rise ahead, the one that looks along it has it at its side, and a level floor has none.</summary>
    [Fact]
    public void TheLandUnderTheFeetIsRead()
    {
        var chunk = OpenMovementTests.Profile((0, 0), (16, 0), (32, 8));
        var ground = new OpenGround((x, z) => x == 0 && z == 0 ? chunk : null, null, null);
        var feet = new Vector3(24f, 4f, 16f);
        var up = OpenFooting.SlopeUnder(ground, feet, MathF.PI / 2f);
        var along = OpenFooting.SlopeUnder(ground, feet, 0f);
        Assert.InRange(MathF.Abs(up.X) + MathF.Abs(up.Y), 0.4f, 0.6f);
        Assert.InRange(MathF.Abs(along.X) + MathF.Abs(along.Y), 0.4f, 0.6f);
        Assert.True(MathF.Abs(Vector2.Dot(Vector2.Normalize(up), Vector2.Normalize(along))) < 0.05f);
        Assert.Equal(0f, OpenFooting.SlopeUnder(ground, new Vector3(8f, 0f, 16f), 0.7f).Length(), 3);
    }

    /// <summary>A walker is at their run within a third of a second and stands still soon after the stick is let go; a mount takes longer and turns in an arc.</summary>
    [Fact]
    public void TheStickGathersAndLetsGo()
    {
        const float dt = 1f / 60f;
        var foot = new StickBody(false, 2.4, 5.2, 0);
        var ease = new StickEase();
        var ahead = ActionFrame.None with { Down = 1u << (int)GameAction.Run, MoveY = 127 };
        var first = ease.Next(ahead, dt, foot);
        Assert.InRange(first.MoveY, (sbyte)StickEase.Least, (sbyte)100);
        int frames = 1;
        while (ease.Velocity.Length() < 5.1f && frames < 120) { ease.Next(ahead, dt, foot); frames++; }
        Assert.InRange(frames, 10, 24);
        frames = 0;
        while (ease.Velocity != Vector2.Zero && frames < 120) { ease.Next(ActionFrame.None, dt, foot); frames++; }
        Assert.InRange(frames, 3, 20);
        Assert.Equal(ActionFrame.None, ease.Next(ActionFrame.None, dt, foot));

        var mount = new StickBody(true, 6, 12, 0);
        var ridden = new StickEase();
        for (int i = 0; i < 180; i++) ridden.Next(ahead, dt, mount);
        Assert.InRange(ridden.Velocity.Length(), 11.5f, 12.1f);
        // Asked to go east at a gallop it comes round, and never turns on the spot
        var east = ahead with { MoveX = 127, MoveY = 0 };
        float heading = MathF.Atan2(ridden.Velocity.X, ridden.Velocity.Y);
        for (int i = 0; i < 12; i++)
        {
            ridden.Next(east, dt, mount);
            float now = MathF.Atan2(ridden.Velocity.X, ridden.Velocity.Y);
            Assert.InRange(MathF.Abs(now - heading), 0f, StickEase.TurnsStanding * dt + 1e-3f);
            heading = now;
        }
        Assert.InRange(heading, 0.3f, 1.5f);
    }
}
