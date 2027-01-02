using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Draws what a battle on the land throws about that is solid (plan 50 · IP4, <see cref="LandSolid"/>): stones, clods,
/// splinters of ice and husks, a few small meshes of our own, lit and shadowed as the land is; and the wall of water a
/// move calls up over the land itself. Only a battle on the land asks for either.
/// </summary>
internal static partial class LandSolids
{
    private static Mesh[]? shapes;
    private static Material lit, depth;

    /// <summary>How many shapes there are: three stones, a clod, a splinter of ice, a husk, a clod of snow and one of sand, and a blade of rock that stands in the ground.</summary>
    public const int Shapes = 33;

    /// <summary>A stone out of a fire mountain, an apple as large as a boulder and a pin (plan 50 · IP7).</summary>
    public const int Lava = 19, Apple = 20, Pin = 21;

    /// <summary>A lance of crystal, one of ice, a spine, a rivet and a stone that burns as it falls, and a boulder that breaks (plan 50 · IP8).</summary>
    public const int Crystal = 22, Frost = 23, Spine = 24, Rivet = 25, Meteor = 26, Boulder = 27;

    /// <summary>How long a lance's shape is, of its size.</summary>
    public const float LanceLong = 6f;

    /// <summary>What a pin is made of, by its move's type.</summary>
    public static int PinOf(PokemonType type) => type switch { PokemonType.Poison => Spine, PokemonType.Steel => Rivet, _ => Pin };

    public static void Draw(RenderContext context, List<LandSolid> things, CharacterPass pass)
    {
        // (a rim of ink round every pebble would be all one saw of them)
        if (things.Count == 0 || pass == CharacterPass.Outline) return;
        Ready(context);
        foreach (var t in things)
        {
            if (t.Size <= 0.01f) continue;
            var root = Matrix4x4.CreateScale(t.Size) * Matrix4x4.CreateRotationX(t.Tumble) * Matrix4x4.CreateRotationY(t.Turn) * Matrix4x4.CreateTranslation(t.At);
            Raylib.DrawMesh(shapes![Math.Clamp(t.Shape, 0, Shapes - 1)], pass == CharacterPass.Depth ? depth : lit, Matrix4x4.Transpose(root));
        }
    }

    private static void Ready(RenderContext context)
    {
        if (shapes != null) return;
        // Seven sides and four rows, each corner pushed in or out: a stone a metre across
        Mesh Stone(int seed, Color c, float tall = 0.8f, float rough = 0.3f)
        {
            var b = new MeshBuilder();
            const int n = 7, m = 4;
            Vector3 P(int i, int j)
            {
                float a = i % n * MathF.Tau / n, e = (j / (float)m - 0.5f) * MathF.PI;
                float r = 0.5f * (1f - rough * 0.75f + rough * GroundBaker.Rand01(i % n + seed * 13, j is 0 or m ? 99 : j, 77));
                return new Vector3(MathF.Cos(a) * MathF.Cos(e) * r, MathF.Sin(e) * r * tall, MathF.Sin(a) * MathF.Cos(e) * r);
            }
            for (int j = 0; j < m; j++)
                for (int i = 0; i < n; i++)
                {
                    Vector3 p = P(i, j), q = P(i + 1, j), s = P(i + 1, j + 1), t = P(i, j + 1);
                    var shade = MeshBuilder.Scale(c, 0.86f + 0.24f * GroundBaker.Rand01(i, j + seed * 7, 31));
                    b.Tri(p, q, s, default, default, default, shade, p + q + s);
                    b.Tri(p, s, t, default, default, default, shade, p + s + t);
                }
            return b.Upload("battle on the land");
        }
        // Five sides drawn up to a point that leans, a metre and a half over a foot that goes into the ground
        Mesh Blade(Color c)
        {
            var b = new MeshBuilder();
            const int n = 5;
            var tip = new Vector3(0.12f, 1.05f, 0.05f);
            Vector3 P(int i, float y, float r)
            {
                float a = i % n * MathF.Tau / n + y;
                return new Vector3(MathF.Cos(a) * r * (0.8f + 0.4f * GroundBaker.Rand01(i % n, 5, 91)), y, MathF.Sin(a) * r * 0.75f);
            }
            for (int i = 0; i < n; i++)
            {
                Vector3 p = P(i, -0.5f, 0.32f), q = P(i + 1, -0.5f, 0.32f), s = P(i + 1, 0.35f, 0.24f), t = P(i, 0.35f, 0.24f);
                var shade = MeshBuilder.Scale(c, 0.82f + 0.32f * GroundBaker.Rand01(i, 7, 31));
                b.Tri(p, q, s, default, default, default, shade, p with { Y = 0f } + q with { Y = 0f });
                b.Tri(p, s, t, default, default, default, shade, p with { Y = 0f } + t with { Y = 0f });
                b.Tri(t, s, tip, default, default, default, MeshBuilder.Scale(shade, 1.08f), t with { Y = 0.12f } + s with { Y = 0.12f });
            }
            return b.Upload("battle on the land");
        }
        // Round, drawn in at the top and a little at the bottom, paler where the sun hasn't reached, with its stalk
        Mesh Fruit(Color c, Color pale)
        {
            var b = new MeshBuilder();
            const int n = 14, m = 9;
            Vector3 P(int i, int j)
            {
                float a = i % n * MathF.Tau / n, e = j / (float)m * MathF.PI, r = 0.5f * (1f - 0.42f * MathF.Pow(MathF.Max(0f, -MathF.Cos(e)), 7f) - 0.2f * MathF.Pow(MathF.Max(0f, MathF.Cos(e)), 7f));
                return new Vector3(MathF.Cos(a) * MathF.Sin(e) * 0.52f, -MathF.Cos(e) * r * 0.94f, MathF.Sin(a) * MathF.Sin(e) * 0.52f);
            }
            for (int j = 0; j < m; j++)
                for (int i = 0; i < n; i++)
                {
                    Vector3 p = P(i, j), q = P(i + 1, j), s = P(i + 1, j + 1), t = P(i, j + 1);
                    var shade = Fx.Mix(c, pale, j is 0 or m - 1 ? 0.55f : i % 7 == 3 ? 0.18f : 0f);
                    // (its normals are the ball's, so that it looks round)
                    b.Tri(p, q, s, default, default, default, shade, p + q + s);
                    b.Tri(p, s, t, default, default, default, shade, p + s + t);
                }
            for (int i = 0; i < 4; i++)
            {
                Vector3 S(int k, float y, float r) => new(MathF.Cos(k * MathF.PI / 2f) * r + (y - 0.25f) * 0.25f, y, MathF.Sin(k * MathF.PI / 2f) * r);
                Vector3 p = S(i, 0.25f, 0.03f), q = S(i + 1, 0.25f, 0.03f), s = S(i + 1, 0.64f, 0.045f), t = S(i, 0.64f, 0.045f);
                var side = new Vector3(MathF.Cos((i + 0.5f) * MathF.PI / 2f), 0f, MathF.Sin((i + 0.5f) * MathF.PI / 2f));
                b.Tri(p, q, s, default, default, default, new Color(92, 62, 36, 255), side);
                b.Tri(p, s, t, default, default, default, new Color(92, 62, 36, 255), side);
            }
            return b.Upload("battle on the land");
        }
        shapes = new[]
        {
            Stone(1, new Color(146, 134, 118, 255)), Stone(2, new Color(126, 116, 104, 255)), Stone(3, new Color(160, 146, 124, 255)),
            Stone(4, new Color(112, 78, 48, 255)), Stone(5, new Color(184, 224, 246, 255), 1.9f, 0.45f), Stone(6, new Color(128, 96, 44, 255), 1.15f, 0.12f),
            Stone(7, new Color(222, 230, 242, 255)), Stone(8, new Color(204, 176, 122, 255)), Blade(new Color(150, 134, 112, 255))
        };
        // (a batch's own have places of their own, and nobody asks for those between)
        Array.Resize(ref shapes, Shapes);
        OfTheFifthBatch(shapes);
        OfTheSixthBatch(shapes);
        shapes[Lava] = Stone(9, new Color(224, 84, 34, 255));
        shapes[Apple] = Fruit(new Color(206, 46, 40, 255), new Color(236, 150, 70, 255));
        shapes[Pin] = Stone(11, new Color(226, 244, 172, 255), 5.5f, 0.1f);
        shapes[Crystal] = Stone(12, new Color(232, 222, 255, 255), 6f, 0.34f);
        shapes[Frost] = Stone(13, new Color(168, 216, 246, 255), 6f, 0.42f);
        shapes[Spine] = Stone(14, new Color(150, 78, 186, 255), 6f, 0.12f);
        shapes[Rivet] = Stone(15, new Color(176, 186, 202, 255), 2.6f, 0.06f);
        shapes[Boulder] = Stone(17, new Color(146, 134, 118, 255), 0.86f, 0.3f);
        shapes[Meteor] = Stone(16, new Color(104, 70, 58, 255), 0.9f, 0.34f);
        lit = RenderContext.MaterialFor(context.Shaders.World, SceneTextures.White);
        depth = RenderContext.MaterialFor(context.Shaders.Depth, SceneTextures.White);
    }

    // ------------------------------------------------------------------ the wave

    /// <summary>How far to either side of the line a wave reaches, metres.</summary>
    public const float WaveHalfWide = 5.6f;

    // From its foot up to the crest's curl and down its back: how far behind the front, how high, in its own height
    private static readonly (float Back, float Up)[] Profile =
    {
        (0.55f, 0f), (0.35f, 0.22f), (0.22f, 0.48f), (0.12f, 0.72f), (-0.1f, 0.92f), (0.02f, 1.02f), (0.35f, 1.0f), (0.9f, 0.86f), (1.7f, 0.62f), (2.4f, 0.36f), (3.1f, 0.15f), (3.8f, 0.03f), (4.2f, 0f)
    };

    /// <summary>A point of the wave's surface in the world: <paramref name="u"/> from −1 to 1 along it, <paramref name="j"/> a row of its profile. Every foot of it is on the ground it passes over.</summary>
    internal static Vector3 WavePoint(BattleFrame frame, Vector3 home, Vector3 toward, Vector3 across, float front, float high, float u, int j)
    {
        float x = u * WaveHalfWide, lag = 0.9f * u * u + 0.18f * MathF.Sin(x * 1.3f + front * 0.6f);
        float tall = high * (1f - 0.8f * u * u * u * u) * (1f + 0.08f * MathF.Sin(x * 1.9f + front * 1.3f));
        var foot = frame.World(home + toward * (front - lag - Profile[j].Back * high) + across * x);
        return new Vector3(foot.X, frame.Height(foot.X, foot.Z) + 0.03f + Profile[j].Up * tall, foot.Z);
    }

    internal static int WaveRows => Profile.Length;

    /// <summary>The wave over the scene, inside its 3D pass: hidden by what stands before it, hiding what is behind.</summary>
    public static void DrawWave(BattleFrame frame, Vector3 home, Vector3 toward, Vector3 across, float front, float high, float share, WaveTint tint)
    {
        if (high <= 0.05f || share <= 0f) return;
        const int Along = 40;
        var (deep, lift, foams) = tint;
        Color Tone(int i, int j)
        {
            float foam = j is >= 4 and <= 6 ? 0.85f : j is 3 or 7 ? 0.35f : j >= 11 ? 0.5f : 0f;
            foam = Math.Clamp(foam + 0.22f * MathF.Sin(i * 2.3f + j * 1.7f + front * 3f), 0f, 1f);
            var c = Vector3.Lerp(deep + lift * Profile[j].Up, foams, foam);
            float edge = MathF.Min(1f, MathF.Min(i, Along - i) / 6f);
            return new Color((int)MathF.Min(255, c.X), (int)MathF.Min(255, c.Y), (int)MathF.Min(255, c.Z), (int)(235 * share * edge * (j >= 9 ? 0.6f : 1f)));
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableBackfaceCulling();
        Rlgl.DisableDepthMask();
        Rlgl.SetBlendMode(BlendMode.Alpha);
        for (int j = Profile.Length - 2; j >= 0; j--)
            for (int i = 0; i < Along; i++)
            {
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
                Rlgl.Begin(DrawMode.Quads);
                foreach (var (a, b) in stackalloc[] { (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1) })
                {
                    var p = WavePoint(frame, home, toward, across, front, high, a / (float)Along * 2f - 1f, b);
                    var c = Tone(a, b);
                    Rlgl.Color4ub(c.R, c.G, c.B, c.A);
                    Rlgl.Vertex3f(p.X, p.Y, p.Z);
                }
                Rlgl.End();
            }
        Rlgl.DrawRenderBatchActive();
        Rlgl.SetTexture(0);
        Rlgl.EnableDepthMask();
        Rlgl.EnableBackfaceCulling();
    }

    /// <summary>The spray along a wave's crest and the foam at its foot, into the effects of the world.</summary>
    public static void Spray(FxList fx, BattleFrame frame, Vector3 home, Vector3 toward, Vector3 across, float front, float high, float share, float time, int seed, WaveTint tint)
    {
        var colour = tint.Spray;
        for (int i = 0; i < 24; i++)
        {
            float u = (i / 23f * 2f - 1f) * 0.86f, beat = (time * 3.1f + Fx.Rand(seed, i, 2)) % 1f, fade = share * (1f - beat);
            var crest = WavePoint(frame, home, toward, across, front, high, u, 5) + Vector3.UnitY * high * 0.35f * beat;
            var foot = WavePoint(frame, home, toward, across, front, high, u, 0) + Vector3.UnitY * 0.14f;
            fx.Sprite(FxShape.Dot, crest, 0.045f + 0.045f * Fx.Rand(seed, i, 4), Fx.Fade(colour, fade), FxBlend.Alpha, depth: true);
            fx.Sprite(FxShape.Smoke, foot, 0.34f + 0.26f * beat, Fx.Fade(colour, 0.6f * fade), FxBlend.Alpha, i, depth: true);
        }
    }
}
