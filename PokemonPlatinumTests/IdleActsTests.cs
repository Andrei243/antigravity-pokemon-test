using System.Numerics;
using PokemonPlatinumEngine.Graphics;

namespace PokemonPlatinumTests;

/// <summary>
/// People who stand about (2026-12-26; style guide, "Grown animation", "Standing about"): what they do comes in and goes
/// out slowly, no joint of theirs ever jumps, they look at who is near and never behind themselves, and it is the same
/// every run.
/// </summary>
public class IdleActsTests
{
    private readonly ITestOutputHelper output;
    public IdleActsTests(ITestOutputHelper output) => this.output = output;

    [Fact]
    public void EveryActIsDoneByACrowdAndNobodyIsAlwaysAtIt()
    {
        var seen = new Dictionary<IdleAct, int>();
        int busy = 0, all = 0;
        for (int who = 0; who < 40; who++)
            for (double t = 0; t < 300; t += 0.5, all++)
            {
                var (act, share) = IdleActs.At(who / 40f, t);
                Assert.InRange(share, 0f, 1f);
                Assert.Equal((act, share), IdleActs.At(who / 40f, t));
                if (share <= 0f) continue;
                busy++;
                seen[act] = seen.GetValueOrDefault(act) + 1;
            }
        output.WriteLine(string.Join(", ", seen.Select(p => $"{p.Key} {p.Value}")) + $"; busy {busy / (double)all:P0} of the time");
        Assert.Equal(6, seen.Count);
        Assert.InRange(busy / (double)all, 0.1, 0.4);
    }

    [Theory]
    [InlineData("ROWAN~Grown")]
    [InlineData("LASS~Teen")]
    [InlineData("OLD_MAN~GrownElder")]
    [InlineData("YOUNGSTER~Child")]
    public void NoJointJumpsThroughMinutesOfStandingAboutLookingAndTalking(string look)
    {
        var rig = CharacterModels.Build(look);
        var motion = GrownMotion.For(rig);
        var pose = new SkeletonPose(rig.Skeleton.Count);
        var last = new Quaternion[rig.Skeleton.Count];
        const float dt = 1f / 60f;
        float worst = 0f;
        string where = "";
        for (int frame = 0; frame < 60 * 150; frame++)
        {
            float t = frame * dt;
            motion.Step(dt, Vector2.Zero);
            motion.Attend(dt, IdleActs.Glance(0.3f, t), t % 20f > 14f);
            var p = new CharacterPose { Time = t };
            (p.Idle, p.IdleShare) = IdleActs.At(0.3f, t);
            motion.Fill(ref p);
            CharacterAnimation.Apply(rig, p, pose);
            for (int b = 0; b < last.Length; b++)
            {
                if (frame > 0)
                {
                    float turned = 2f * MathF.Acos(Math.Clamp(MathF.Abs(Quaternion.Dot(last[b], pose.Rotation[b])), 0f, 1f)) / dt;
                    if (turned > worst) (worst, where) = (turned, $"bone {b} at {t:0.00} s ({p.Idle}, talking {motion.TalkShare:0.00})");
                }
                last[b] = pose.Rotation[b];
            }
        }
        output.WriteLine($"{look}: the quickest turn of a joint {worst * 57.3f:0} degrees a second, {where}");
        // An arm brought up in a second turns about a hundred and fifty; a jump is thousands
        Assert.True(worst * 57.3f < 420f, $"{worst * 57.3f:0} degrees a second: {where}");
    }

    [Fact]
    public void TheyLookAtWhoIsNearAndNeverBehindThemselves()
    {
        Assert.Equal(0f, IdleActs.Toward(Vector3.Zero, 0f, new Vector3(0f, 0f, 3f))!.Value.X, 3);
        Assert.True(IdleActs.Toward(Vector3.Zero, 0f, new Vector3(2f, 0f, 2f))!.Value.X > 0.7f);
        Assert.Null(IdleActs.Toward(Vector3.Zero, 0f, new Vector3(0f, 0f, -3f)));
        Assert.Null(IdleActs.Toward(Vector3.Zero, 0f, Vector3.Zero));
        for (int i = 0; i < 2000; i++) Assert.InRange(MathF.Abs(IdleActs.Glance(0.7f, i * 0.1).X), 0f, IdleActs.MostYaw);
    }
}
