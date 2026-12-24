using System;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;
using Stance = PokemonPlatinumEngine.Overworld.Stance;

namespace PokemonPlatinumTests;

/// <summary>
/// The player on a bicycle (style guide, "Characters", "On a bicycle"): the strips its sprite frames come from, the
/// rider's hands on the grips and feet on the pedals in both kits, and the three bicycles' sculpts.
/// </summary>
public class BicycleArtTests(ITestOutputHelper output)
{
    private static readonly CharacterRig Chibi = CharacterModels.Build("PLAYER"), Teen = CharacterModels.Build("PLAYER~Teen");

    private static CharacterPose Rider(float turn, bool low = false, BikeKind bike = BikeKind.Bicycle) =>
        new() { Time = 0.4f, Riding = Riding.Bicycle, Bike = bike, Walk = turn, Running = low, RunBlend = low ? 1f : 0f };

    private static Vector3 Joint(CharacterRig rig, int bone) => Skeleton.Transform(rig.Skeleton[bone].Joint, bone, rig.Skin);

    [Fact]
    public void ACyclistShowsTheBicyclesStripsAndNoneOfAWalkers()
    {
        SpriteKey Key(CharacterPose p) => CharacterSprites.KeyOf(Chibi, p, 0f);
        for (int f = 0; f < CharacterSprites.CycleFrames; f++)
            Assert.Equal((SpriteAnim.Cycle, f), (Key(Rider((f + 0.5f) / 8f)).Anim, Key(Rider((f + 0.5f) / 8f)).Frame));
        Assert.Equal(SpriteAnim.CycleLow, Key(Rider(0.1f, low: true)).Anim);
        // A jump and a gesture show no one on foot
        Assert.Equal(SpriteAnim.CycleHop, Key(Rider(0.1f) with { Hop = 0.5f }).Anim);
        Assert.Equal(SpriteAnim.Cycle, Key(Rider(0.1f) with { Emote = Emote.Wave, EmoteTime = 0.4f, WalkBlend = 1f }).Anim);
        // A stance is taken off it, and a surfer's or a rider's pose is none of the bicycle's
        Assert.Equal(SpriteAnim.Fish, Key(Rider(0.1f) with { Stance = Stance.Fish }).Anim);
        Assert.Equal(SpriteAnim.Idle, Key(new CharacterPose { Riding = Riding.Surf }).Anim);
        // Each bicycle's frames are its own, and a frame is baked from a pose that shows it
        foreach (var bike in Enum.GetValues<BikeKind>())
            foreach (var (strip, frames) in new[] { (SpriteAnim.Cycle, 8), (SpriteAnim.CycleLow, 8), (SpriteAnim.CycleHop, 3) })
                for (int f = 0; f < frames; f++)
                {
                    var key = new SpriteKey(Chibi, 1, strip, f, false, Expression.Neutral, Bike: bike);
                    Assert.Equal(key, CharacterSprites.KeyOf(Chibi, CharacterSprites.BakePose(key), MathF.PI / 2f));
                }
        Assert.Equal("right_cycle_2.png", CharacterSprites.OverrideName(new SpriteKey(Chibi, 1, SpriteAnim.Cycle, 2, false, Expression.Neutral)));
        Assert.Equal("right_cycle_2_mach.png", CharacterSprites.OverrideName(new SpriteKey(Chibi, 1, SpriteAnim.Cycle, 2, false, Expression.Neutral, Bike: BikeKind.Mach)));
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void TheRidersHandsAreOnTheGripsAndTheirFeetOnThePedals(bool grown)
    {
        var rig = grown ? Teen : Chibi;
        var shape = BicycleArt.ShapeOf(rig.Style.Kit);
        var (shift, size, saddle) = BicycleArt.SeatOf(rig);
        foreach (bool low in new[] { false, true })
            for (int i = 0; i < 8; i++)
            {
                float turn = i / 8f;
                rig.Animate(Rider(turn, low));
                foreach (bool left in new[] { true, false })
                {
                    float side = left ? 1f : -1f;
                    // Half a hand past the wrist, in the bicycle's own space
                    int hand = left ? HumanBones.HandL : HumanBones.HandR, fore = left ? HumanBones.ForeArmL : HumanBones.ForeArmR, foot = left ? HumanBones.FootL : HumanBones.FootR;
                    var wrist = (Joint(rig, hand) + shift) / size;
                    var along = Vector3.Normalize(Joint(rig, hand) - Joint(rig, fore));
                    var palm = wrist + along * (grown ? 0.06f : 0.044f);
                    var grip = shape.Grip with { X = side * shape.Grip.X };
                    var ankle = (Joint(rig, foot) + shift) / size;
                    var pedal = shape.Pedal(turn, left);
                    var sole = ankle - new Vector3(0, rig.Skeleton[foot].Joint.Y / size, 0);
                    if (i is 0 or 2) output.WriteLine($"{(low ? "low" : "up")} {turn:0.00} {(left ? "L" : "R")}: palm {palm:0.000} grip {grip:0.000}; sole {sole:0.000} pedal {pedal:0.000}");
                    Assert.True(Vector3.Distance(palm, grip) < (grown ? 0.09f : 0.05f), $"the palm {palm} is off the grip {grip}");
                    Assert.True(MathF.Abs(sole.Y - pedal.Y) < 0.05f && MathF.Abs(sole.Z - pedal.Z) < 0.1f, $"the sole {sole} is off the pedal {pedal}");
                }
                // Seated: the hip joints a little over the saddle
                float over = (Joint(rig, HumanBones.ThighL) + shift).Y - saddle.Y;
                Assert.InRange(over, 0.03f, 0.12f);
            }
    }

    [Fact]
    public void EveryBicycleIsWholeStandsOnTheGroundAndTurnsRoundOnItself()
    {
        foreach (var kit in Enum.GetValues<CharacterKit>())
            foreach (var kind in Enum.GetValues<BikeKind>())
            {
                var m = BicycleArt.Build(kit, kind);
                foreach (var (piece, name) in new[] { (m.Frame, "frame"), (m.Wheel, "wheel"), (m.Saddle, "saddle"), (m.Crank, "crank") })
                    Assert.True(piece.VertexCount > 200, $"{kit} {kind}: the {name} is nearly nothing");
                float low = float.MaxValue, out_ = 0f;
                foreach (var p in m.Wheel.Positions) { low = MathF.Min(low, p.Y); out_ = MathF.Max(out_, new Vector2(p.Y, p.Z).Length()); }
                Assert.InRange(low + m.Shape.WheelRadius, -0.01f, 0.01f);
                Assert.InRange(out_ - m.Shape.WheelRadius, -0.01f, 0.01f);
                // Half a turn of a wheel is the wheel again, which is what lets eight frames run round
                var wheel = BicycleArt.WheelModel(kit, kind);
                wheel.Prepare();
                foreach (var p in new[] { new Vector3(0, 0.1f, 0.03f), new Vector3(0.01f, -0.05f, 0.11f), new Vector3(0, 0.02f, 0.15f) })
                    Assert.Equal(wheel.Distance(p), wheel.Distance(p with { Y = -p.Y, Z = -p.Z }), 4);
                // The bicycle fits the sprite's frame, side on
                if (kit == CharacterKit.Chibi)
                    Assert.True((m.Shape.FrontAxle - m.Shape.BackAxle + 2 * m.Shape.WheelRadius) * CharacterSprites.TexelsPerUnit * Chibi.Scale < CharacterSprites.SpriteW - 4);
            }
    }

    [Fact]
    public void TheCardStandsClearOfTheGroundWhereItShowsWhatItDid()
    {
        // The field's camera, 59° down: a step toward it lowers a thing on the picture by the sine, a height raises it by the cosine
        float pitch = 59.05f * MathF.PI / 180f, vs = 1f / MathF.Cos(pitch);
        var feet = new Vector3(3f, 2f, 5f);
        float OnPicture(Vector3 p) => p.Y * MathF.Cos(pitch) - p.Z * MathF.Sin(pitch);
        var stood = CharacterSprites.OnItsFoot(feet, 0.2f, vs, inPlace: true);
        var stepped = CharacterSprites.OnItsFoot(feet, 0.2f, vs, inPlace: false);
        Assert.Equal(feet.Y, stepped.Y, 4);
        Assert.Equal(OnPicture(stood), OnPicture(stepped), 3);
        Assert.Equal(feet.Z, stood.Z);
    }
}
