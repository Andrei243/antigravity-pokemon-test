using System;
using System.Collections.Generic;
using System.Numerics;
using System.Runtime.CompilerServices;
using System.Threading.Tasks;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// What Carpathia's pony wears while it is ridden (plan 46 · CP21, the second sitting; style guide, "Open world", "The
/// mount"): a striped blanket, a girth and a breast strap cut from the pony's own surface, so they lie on whatever model it
/// has, and a mountain saddle of ash with a fleece on it. All of it goes with the body's bone; the rider and the rules
/// know nothing of it. Made once a model, in the background. GPU-free but the drawing, which is <see cref="OpenThings"/>'s.
/// </summary>
internal static class MountTack
{
    /// <summary>How far the cloth and the straps stand off the coat, and the outline off them, in model units.</summary>
    public const float Off = 0.009f, Ink = 0.007f;

    /// <summary>The blanket about the seat line: how far it reaches behind and ahead, how far down the sides, and the girth's and the breast strap's half widths, in model units.</summary>
    public const float Behind = 0.150f, Ahead = 0.105f, Down = 0.185f, Girth = 0.017f, Strap = 0.014f, StrapDown = 0.165f;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>The blanket's stripes from its back edge to its front: a red wool with black, cream and green in it.</summary>
    private static readonly (float Share, Color Colour)[] Stripes =
    {
        (0.07f, Rgb(44, 38, 44)), (0.10f, Rgb(178, 44, 42)), (0.05f, Rgb(236, 224, 198)), (0.08f, Rgb(178, 44, 42)), (0.06f, Rgb(56, 104, 74)),
        (0.28f, Rgb(178, 44, 42)),
        (0.06f, Rgb(56, 104, 74)), (0.08f, Rgb(178, 44, 42)), (0.05f, Rgb(236, 224, 198)), (0.10f, Rgb(178, 44, 42)), (0.07f, Rgb(44, 38, 44))
    };

    private static readonly Color Leather = Rgb(104, 66, 42), Ash = Rgb(190, 148, 98), AshDark = Rgb(142, 102, 64), Fleece = Rgb(234, 224, 202);

    private sealed class Fitted { public Task<ThingModel>? Cloth; }

    private static readonly ConditionalWeakTable<PokeModel, Fitted> fitted = new();
    private static readonly Lazy<Task<ThingModel>> saddle = new(() => Task.Run(() =>
    {
        var m = SaddleModel();
        return new ThingModel { Mesh = SdfCache.Get(m, 1f / 72f), Shell = SdfCache.Get(m, 1f / 58f, 0.012f) };
    }));

    /// <summary>Whether a form is ridden in tack: Carpathia's pony alone.</summary>
    public static bool Wears(string form) => form == MountRules.SpeciesOf(MountRules.Hutulmare);

    /// <summary>The tack on a model placed at <paramref name="place"/>, posed already; what isn't made yet is left out.</summary>
    public static void Add(List<OpenThingDraw> into, PokeModel model, in MountSeat seat, Matrix4x4 place, float scale)
    {
        if (!Wears(model.Species) || scale <= 0f) return;
        var bone = seat.Bone < model.Skin.Length ? model.Skin[seat.Bone] : Matrix4x4.Identity;
        var its = fitted.GetOrCreateValue(model);
        var on = seat;
        its.Cloth ??= Task.Run(() => Cloth(model.Mesh, on));
        if (its.Cloth.IsCompletedSuccessfully) into.Add(new OpenThingDraw(its.Cloth.Result, bone * place));
        // (sculpted in metres at the size the pony is ridden at, over the seat)
        if (saddle.Value.IsCompletedSuccessfully)
            into.Add(new OpenThingDraw(saddle.Value.Result, Matrix4x4.CreateScale(1f / MountRig.MetresPerUnit(MountRules.Hutulmare)) * Matrix4x4.CreateTranslation(seat.Rest) * bone * place));
    }

    /// <summary>The cloth and the straps: the pony's own triangles clipped to each piece's edges, moved off along their normals and coloured.</summary>
    public static ThingModel Cloth(SdfMesh coat, MountSeat seat)
    {
        List<Vector3> at = new(), normals = new();
        List<Color> colours = new();
        float line = seat.Rest.Z, top = seat.Rest.Y, back = line - Behind, length = Behind + Ahead;
        void Piece(Color colour, float off, params (Vector3 N, float D)[] edges)
        {
            var poly = new List<(Vector3 P, Vector3 N)>(12);
            var next = new List<(Vector3 P, Vector3 N)>(12);
            for (int t = 0; t < coat.Indices.Length; t += 3)
            {
                int a = coat.Indices[t], b = coat.Indices[t + 1], c = coat.Indices[t + 2];
                // Only what goes with the body: a leg, a mane and a tail have their own way
                if (coat.WeightOf(a, seat.Bone) + coat.WeightOf(b, seat.Bone) + coat.WeightOf(c, seat.Bone) < 1.5f) continue;
                poly.Clear();
                foreach (int v in new[] { a, b, c }) poly.Add((coat.Positions[v], coat.Normals[v]));
                foreach (var (n, d) in edges)
                {
                    // What is on the side the edge's normal points to is kept
                    next.Clear();
                    for (int i = 0; i < poly.Count; i++)
                    {
                        var p = poly[i];
                        var q = poly[(i + 1) % poly.Count];
                        float dp = Vector3.Dot(p.P, n) - d, dq = Vector3.Dot(q.P, n) - d;
                        if (dp >= 0) next.Add(p);
                        if (dp >= 0 != dq >= 0) next.Add((Vector3.Lerp(p.P, q.P, dp / (dp - dq)), Vector3.Lerp(p.N, q.N, dp / (dp - dq))));
                    }
                    (poly, next) = (next, poly);
                    if (poly.Count < 3) break;
                }
                for (int i = 1; i + 1 < poly.Count; i++)
                    foreach (var v in new[] { poly[0], poly[i], poly[i + 1] })
                    {
                        var n = v.N.LengthSquared() > 1e-8f ? Vector3.Normalize(v.N) : Vector3.UnitY;
                        at.Add(v.P + n * off);
                        normals.Add(n);
                        colours.Add(colour);
                    }
            }
        }
        (Vector3, float) From(float z) => (Vector3.UnitZ, z);
        (Vector3, float) To(float z) => (-Vector3.UnitZ, -z);
        (Vector3, float) Over(float y) => (Vector3.UnitY, y);
        (Vector3, float) Under(float y) => (-Vector3.UnitY, -y);
        float z = back;
        foreach (var (share, colour) in Stripes)
        {
            Piece(colour, Off, From(z), To(z + share * length), Over(top - Down));
            z += share * length;
        }
        // Its cream hem down the sides, the girth over it and round under the belly, and the strap round the breast
        Piece(Rgb(236, 224, 198), Off * 1.12f, From(back), To(back + length), Over(top - Down), Under(top - Down + 0.012f));
        Piece(Leather, Off * 1.35f, From(line - Girth), To(line + Girth));
        Piece(Leather, Off * 1.10f, From(line + Ahead), Over(top - StrapDown - Strap), Under(top - StrapDown + Strap));
        return new ThingModel { Mesh = Of(at, normals, colours, 0f), Shell = Of(at, normals, colours, Ink) };
    }

    private static SdfMesh Of(List<Vector3> at, List<Vector3> normals, List<Color> colours, float off)
    {
        int n = at.Count;
        var mesh = new SdfMesh
        {
            Positions = new Vector3[n], Normals = normals.ToArray(), Colors = colours.ToArray(), Materials = new byte[n],
            BoneIndices = new byte[n * 4], BoneWeights = new float[n * 4], Indices = new int[n]
        };
        for (int i = 0; i < n; i++)
        {
            mesh.Positions[i] = at[i] + normals[i] * off;
            mesh.BoneWeights[i * 4] = 1f;
            mesh.Indices[i] = i;
        }
        return mesh;
    }

    /// <summary>The saddle over the seat (the origin; +z ahead), in metres: two ash arches on their side boards, the front one tall with a grip, a fleece between them.</summary>
    public static SdfModel SaddleModel()
    {
        var m = new SdfModel("mountain saddle") { ColorSharpness = 0.92f };
        foreach (float s in new[] { -1f, 1f })
        {
            m.Capsule(new Vector3(s * 0.17f, 0.005f, -0.24f), new Vector3(s * 0.16f, 0.005f, 0.22f), 0.034f, 0.030f, AshDark, 0, 0.01f);
            m.Capsule(new Vector3(s * 0.17f, 0.00f, 0.19f), new Vector3(0, 0.165f, 0.23f), 0.028f, 0.030f, Ash, 0, 0.02f);
            m.Capsule(new Vector3(s * 0.18f, 0.00f, -0.23f), new Vector3(0, 0.125f, -0.28f), 0.028f, 0.030f, Ash, 0, 0.02f);
        }
        m.Capsule(new Vector3(0, 0.16f, 0.23f), new Vector3(0, 0.235f, 0.265f), 0.026f, 0.034f, Ash, 0, 0.02f);
        // The fleece, thin where the rider sits
        m.Ellipsoid(new Vector3(0, 0.012f, -0.02f), new Vector3(0.20f, 0.040f, 0.23f), Fleece, 0, 0f);
        for (int i = 0; i < 14; i++)
        {
            float a = i * MathF.Tau / 14;
            m.Ellipsoid(new Vector3(MathF.Sin(a) * 0.185f, 0.004f, -0.02f + MathF.Cos(a) * 0.205f), new Vector3(0.045f, 0.032f, 0.045f), Fleece, 0, 0.012f);
        }
        return m;
    }
}
