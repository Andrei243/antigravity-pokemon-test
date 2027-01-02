using System.Numerics;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumTests;

/// <summary>
/// People don't tremble (2026-12-26, the user: "as if they had Parkinson's"): the open field moves everyone by whole
/// ticks of a 120th of a second, a real display's frames are never quite even, and a walker drawn at the last tick's
/// place, whose body follows the velocity between two frames, shook at every frame. The harness's frames are even, so no
/// shot showed it: these frames are a display's.
/// </summary>
public class SteadyWalkTests
{
    private readonly ITestOutputHelper output;
    public SteadyWalkTests(ITestOutputHelper output) => this.output = output;

    [Theory]
    [InlineData(60, 1.2f)]
    [InlineData(60, 4.5f)]
    [InlineData(75, 1.2f)]
    [InlineData(144, 1.2f)]
    public void AWalkerInTheOpenGoesSteadilyOnUnevenFrames(int rate, float speed)
    {
        var chance = new Random(7);
        var motion = new GrownMotion(0.8f);
        var clock = new OpenClock();
        double x = 0, t = 0;
        Vector3 shown = Vector3.Zero;
        var paces = new List<float>();
        float leanMost = 0f, blendStep = 0f, runLast = 0f, raw = 0f;
        for (int frame = 0; frame < rate * 5; frame++)
        {
            float dt = (1f + 0.25f * (float)(chance.NextDouble() * 2 - 1)) / rate;
            t += dt;
            int ticks = (int)(t * OpenClock.TicksPerSecond) - (int)((t - dt) * OpenClock.TicksPerSecond);
            x += ticks * speed / OpenClock.TicksPerSecond;
            var drawn = OpenFigures.Eased(shown, new Vector3((float)x, 0f, 0f), dt);
            motion.Step(dt, FieldRigChoice.VelocityOf(shown, drawn, dt, 1f), 0f);
            if (frame > rate)
            {
                paces.Add((drawn.X - shown.X) / dt);
                raw = Math.Max(raw, Math.Abs(ticks / (float)OpenClock.TicksPerSecond / dt - 1f));
                leanMost = Math.Max(leanMost, Math.Abs(motion.Lean));
                blendStep = Math.Max(blendStep, Math.Abs(motion.RunBlend - runLast));
            }
            runLast = motion.RunBlend;
            shown = drawn;
        }
        float off = paces.Max(p => Math.Abs(p / speed - 1f));
        output.WriteLine($"{rate} frames a second at {speed} m/s: the drawn pace is off by {off:P0} at most (the ticks' own {raw:P0}), the lean {leanMost * 57.3f:0.00} degrees, the run's blend moves {blendStep:0.000} a frame");
        Assert.True(off < 0.3f, $"the drawn pace jumps by {off:P0}");
        Assert.True(leanMost < 0.35f / 57.3f, $"a walker going straight leans {leanMost * 57.3f:0.00} degrees");
        Assert.True(blendStep < 0.02f, $"the run's blend jumps by {blendStep:0.000}");
    }

    /// <summary>
    /// No part of the body jumps from one frame to the next (2026-12-26, the second time the user saw it tremble: the root
    /// fell four to six centimetres in one frame as each foot came down). Every joint of a walk and a run is held to the
    /// curve through its neighbours in time, and a foot that is down stays on the ground.
    /// </summary>
    [Theory]
    [InlineData("PLAYER~Teen", 0.6f)]
    [InlineData("PLAYER~Teen", 1f)]
    [InlineData("PLAYER~Teen", 1.5f)]
    [InlineData("PLAYER~Teen", 2.4f)]
    [InlineData("PLAYER~GrownBroad", 1f)]
    [InlineData("PLAYER~GrownBroad", 2.2f)]
    [InlineData("DAWN~Child", 1f)]
    [InlineData("DAWN~Child", 2.2f)]
    public void NoPartOfAWalkingOrRunningBodyJumps(string look, float pace)
    {
        var rig = CharacterModels.Build(look);
        var motion = GrownMotion.For(rig);
        float speed = pace * motion.WalkPace, size = motion.Leg, worst = 0f, off = 0f;
        var pose = new SkeletonPose(rig.Skeleton.Count);
        var skin = new Matrix4x4[rig.Skeleton.Count];
        int[] bones = { HumanBones.Root, HumanBones.Hips, HumanBones.Chest, HumanBones.Head, HumanBones.HandL, HumanBones.HandR };
        var seen = new List<Vector3[]>();
        for (int frame = 0; frame < 60 * 4; frame++)
        {
            motion.Step(1f / 60f, new Vector2(0f, speed));
            if (frame < 90) continue;
            var p = new CharacterPose { Time = frame / 60f };
            motion.Fill(ref p);
            CharacterAnimation.Apply(rig, p, pose);
            rig.Skeleton.Evaluate(pose, skin);
            seen.Add(bones.Select(b => Vector3.Transform(rig.Skeleton[b].Joint, skin[b])).ToArray());
            // Whichever foot is down by the gait has some of its sole on the ground: the heel as it comes down, the ball, or
            // the toes as it rolls off them (people walk heel to toe since 2027-01-02)
            float share = GrownAnimation.WalkStance + (GrownAnimation.RunStance - GrownAnimation.WalkStance) * motion.RunBlend;
            foreach (var (toe, phase) in new[] { (HumanBones.ToeL, motion.Cycle), (HumanBones.ToeR, (motion.Cycle + 0.5f) % 1f) })
                if (phase > 0.02f && phase < share - 0.02f)
                {
                    int foot = rig.Skeleton[toe].Parent;
                    Vector3 ball = rig.Skeleton[toe].Joint with { Y = 0f }, heel = rig.Skeleton[foot].Joint with { Y = 0f };
                    var tip = ball + (ball - heel) * 0.5f;
                    off = Math.Max(off, new[] { Vector3.Transform(heel, skin[foot]).Y, Vector3.Transform(ball, skin[foot]).Y, Vector3.Transform(tip, skin[toe]).Y }.Min());
                }
        }
        for (int k = 2; k + 2 < seen.Count; k++)
            for (int b = 0; b < bones.Length; b++)
                // (the fourth difference: nought for anything that goes by a smooth curve, and six times a jump of one frame)
                worst = Math.Max(worst, (seen[k - 2][b] - 4f * seen[k - 1][b] + 6f * seen[k][b] - 4f * seen[k + 1][b] + seen[k + 2][b]).Length() / 6f);
        output.WriteLine($"{look} at {pace:0.0} of walking pace: the worst jump {worst / size:0.0000} of a leg, a foot that is down {off / size:0.0000} off the ground");
        Assert.True(worst / size < 0.006f, $"a joint jumps by {worst / size:0.0000} of a leg in a frame");
        Assert.True(off / size < 0.02f, $"a foot that is down hangs {off / size:0.0000} of a leg over the ground");
    }

    [Fact]
    public void SomeonePutDownElsewhereIsThereAtOnce()
    {
        var far = new Vector3(10f, 1f, 3f);
        Assert.Equal(far, OpenFigures.Eased(Vector3.Zero, far, 1f / 60f));
        Assert.Equal(new Vector3(0.1f, 0f, 0f), OpenFigures.Eased(Vector3.Zero, new Vector3(0.1f, 0f, 0f), 0f));
    }
}
