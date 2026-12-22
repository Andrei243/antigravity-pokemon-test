using System;
using System.IO;
using System.Numerics;
using System.Text.RegularExpressions;
using PokemonPlatinumEngine.Graphics;

namespace PokemonPlatinumTests;

/// <summary>
/// The field's straightening of upright things only in front of the camera (found 2026-12-16: on Melemele's beach below
/// the lab, at 237, 174, the ground vanished a few seconds after arriving, once the chunk south of the camera was ready).
/// The straightening is anchored at the ground the camera follows, which there is drawn at -1, so the chunk behind the
/// camera, at 0, is lifted; a vertex of it just behind the camera had its w turned positive and its y and depth flipped,
/// and a triangle from it across the camera's plane covered the picture. No GPU: <see cref="FieldShaders.FootDepth"/>
/// states the rule the vertex programs repeat, and the programs' source is held to it.
/// </summary>
public class StraightenedBehindTheCameraTests
{
    // The camera of the beach below the lab, as the renderer built it, and the ground it straightened about
    private static readonly Vector3 Position = new(237.5f, 22.343102f, 196.20807f);
    private static readonly Vector3 Target = new(237.5f, -0.13626605f, 174.5f);
    private const float Ground = -1f;

    private static float PitchSin
    {
        get
        {
            var forward = Vector3.Normalize(Target - Position);
            return -forward.Y;
        }
    }

    private static float Depth(Vector3 point) => Vector3.Dot(point - Position, Vector3.Normalize(Target - Position));

    private static float Lift(Vector3 point) => point.Y * PitchSin + FieldShaders.CardBase(Ground, PitchSin);

    [Fact]
    public void AVertexOfTheChunkBehindTheCameraKeepsItsSide()
    {
        // The chunk south of the camera, flat at 0: find its row that lies just behind the camera's plane
        int flipped = 0;
        for (float z = 192f; z <= 224f; z += 0.25f)
        {
            var point = new Vector3(237f, 0f, z);
            float w = Depth(point);
            if (w >= 0f) continue;
            float old = w + Lift(point) * ArtLook.FieldUpright;
            if (old > 0f) flipped++;
            float foot = FieldShaders.FootDepth(w, Lift(point), ArtLook.FieldUpright);
            Assert.True(foot < 0f, $"a vertex behind the camera at z {z} (w {w}) was given w {foot}, in front of it");
        }
        // (the old rule turned some of them round: the case is really there)
        Assert.True(flipped > 0);
    }

    [Fact]
    public void InFrontOfTheCameraTheStraighteningIsWhatItWas()
    {
        for (float z = 150f; z <= 186f; z += 1f)
            foreach (float y in new[] { -1f, 0f, 0.5f, 2.5f })
            {
                var point = new Vector3(240f, y, z);
                float w = Depth(point), lift = Lift(point);
                Assert.True(w > 0f);
                Assert.Equal(w + lift * ArtLook.FieldUpright, FieldShaders.FootDepth(w, lift, ArtLook.FieldUpright));
            }
        // Nothing straightened, nothing changed
        Assert.Equal(3.5f, FieldShaders.FootDepth(3.5f, 0.8f, 0f));
    }

    [Fact]
    public void BothVertexProgramsStraightenOnlyInFrontOfTheCamera()
    {
        string source = File.ReadAllText(Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Graphics", "FieldShaders.cs"));
        int straightenings = Regex.Matches(source, @"clip\.w = foot;").Count;
        int guarded = Regex.Matches(source, @"if \(clip\.w > 0\.0 && foot > 0\.0\)").Count;
        Assert.True(straightenings >= 2, "the scenery's and the skinned models' straightening are both in FieldShaders.cs");
        Assert.Equal(straightenings, guarded);
    }
}
