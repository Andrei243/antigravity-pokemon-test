using System;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>How people stand (style guide, "Characters", "Manners"): each look's own bearing, a trainer's guard, and feet that stay where they are.</summary>
public class MannerTests
{
    private static Vector3 At(CharacterRig rig, int bone)
    {
        int parent = rig.Skeleton[bone].Parent;
        return parent < 0 ? rig.Skeleton[bone].Joint : Vector3.Transform(rig.Skeleton[bone].Joint, rig.Skin[parent]);
    }

    private static CharacterRig Posed(string look, CharacterPose pose)
    {
        var rig = CharacterModels.Build(look);
        rig.Animate(pose);
        return rig;
    }

    [Fact]
    public void ALookSaysItsMannerAndAnElderStandsWithTheHandsBehind()
    {
        Assert.Equal(Manner.Akimbo, Manners.Of(CharacterStyle.For("maylene")));
        Assert.Equal(Manner.Behind, Manners.Of(CharacterStyle.For("cyrus")));
        Assert.Equal(Manner.Easy, Manners.Of(CharacterStyle.For("player")));
        var elder = CharacterStyles.Default.Names.Select(CharacterStyle.For).First(s => s.Build == BodyBuild.Elder && s.Holds == HeldProp.None && s.Manner == null);
        Assert.Equal(Manner.Behind, Manners.Of(elder));
        // Hands that hold something are busy
        foreach (var holder in CharacterStyles.Default.Names.Select(CharacterStyle.For).Where(s => s.Holds != HeldProp.None))
            Assert.Equal(Manner.Easy, Manners.Of(holder));
    }

    [Theory]
    [InlineData("cyrus")]
    [InlineData("cyrus~Grown")]
    public void HandsBehindTheBackAreBehindIt(string look)
    {
        var rig = Posed(look, new CharacterPose { Time = 0.4f });
        foreach (int hand in new[] { HumanBones.HandL, HumanBones.HandR })
            Assert.True(At(rig, hand).Z < At(rig, HumanBones.Spine).Z - 0.05f, $"{look}: a hand is at {At(rig, hand)}");
    }

    [Theory]
    [InlineData("player")]
    [InlineData("player~Teen")]
    public void OnGuardTheBallHandIsUpAheadAndTheFeetStandWide(string look)
    {
        var easy = Posed(look, new CharacterPose { Time = 0.4f });
        float apart = At(easy, HumanBones.FootL).X - At(easy, HumanBones.FootR).X, ground = easy.Skeleton[HumanBones.FootL].Joint.Y, hand = At(easy, HumanBones.HandR).Y;
        var ready = Posed(look, new CharacterPose { Time = 0.4f, Ready = true });
        Assert.True(At(ready, HumanBones.FootL).X - At(ready, HumanBones.FootR).X > apart);
        Assert.True(At(ready, HumanBones.HandR).Y > hand + 0.05f && At(ready, HumanBones.HandR).Z > At(ready, HumanBones.Spine).Z + 0.05f);
        Assert.InRange(At(ready, HumanBones.FootL).Y, ground - 0.01f, ground + 0.01f);
        Assert.InRange(At(ready, HumanBones.FootR).Y, ground - 0.01f, ground + 0.01f);
    }

    [Theory]
    [InlineData("player")]
    [InlineData("cyrus")]
    public void ABreathNeverMovesAStandingFoot(string look)
    {
        var rig = Posed(look, new CharacterPose { Time = 0.1f });
        var at = new[] { At(rig, HumanBones.FootL), At(rig, HumanBones.FootR) };
        for (float t = 0.5f; t < 8f; t += 0.7f)
        {
            rig.Animate(new CharacterPose { Time = t });
            Assert.True(Vector3.Distance(at[0], At(rig, HumanBones.FootL)) < 0.004f && Vector3.Distance(at[1], At(rig, HumanBones.FootR)) < 0.004f, $"{look} at {t}s");
        }
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void TheGaitRunsRoundWithNoJump(bool running)
    {
        // A step's start is the last one's end: no foot leaps from one moment of the cycle to the next
        var rig = Posed("player", new CharacterPose { Walk = 0f, WalkBlend = 1f, Running = running, Time = 0.4f });
        Vector3 l = At(rig, HumanBones.FootL), r = At(rig, HumanBones.FootR);
        for (int i = 1; i <= 200; i++)
        {
            rig.Animate(new CharacterPose { Walk = i / 100f, WalkBlend = 1f, Running = running, Time = 0.4f });
            Vector3 l2 = At(rig, HumanBones.FootL), r2 = At(rig, HumanBones.FootR);
            Assert.True(Vector3.Distance(l, l2) < 0.03f && Vector3.Distance(r, r2) < 0.03f, $"at {i / 100f}: {Vector3.Distance(l, l2):F3}, {Vector3.Distance(r, r2):F3}");
            (l, r) = (l2, r2);
        }
    }
}
