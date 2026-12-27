using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

// What stands and hangs in a cave (style guide, "Open world", "Caves"): teeth of stone, ice and salt, crystals, caps that
// glow, worms of light, roots and fallen rock. What stands is on the origin, what hangs reaches down from a little over it.
// All of it on the sheet's plain white; how much a face gives its own light, or that it takes the cave's own stone, is
// told by the whole number its texture's x is moved by (the instanced program reads it, <c>LEAVES</c>)
internal static partial class OpenTreeArt
{
    /// <summary>A face that takes its cave's own stone, and one that gives a quarter, two or three quarters or all of its own light.</summary>
    // (asked, never kept: which of a class's files is begun first is nobody's to say)
    private static Vector2 CaveStone => Plain - new Vector2(2, 0);
    private static Vector2 Lit(int quarters) => Plain + new Vector2(2 * quarters, 0);

    private static readonly Color PaleRock = Rgb(196, 180, 158), DimRock = Rgb(128, 114, 100);

    /// <summary>Whether a kind is a cave's, and its mesh.</summary>
    private static bool CaveClutter(MeshBuilder b, OpenClutterKind kind)
    {
        switch (kind)
        {
            case OpenClutterKind.Stalactites: Teeth(b, 301, true, 0.17f, 0.78f, CaveStone, DimRock, PaleRock, Rgb(232, 220, 200)); return true;
            case OpenClutterKind.Stalagmites: Teeth(b, 317, false, 0.21f, 0.62f, CaveStone, DimRock, PaleRock, Rgb(226, 212, 190)); return true;
            case OpenClutterKind.Icicles: Teeth(b, 331, true, 0.10f, 0.95f, Lit(1), Rgb(128, 178, 222), Rgb(188, 226, 250), Rgb(240, 252, 255)); return true;
            case OpenClutterKind.IceSpikes: Prisms(b, 347, 0.17f, 6, Lit(1), Rgb(104, 160, 214), Rgb(176, 220, 250), Rgb(240, 252, 255)); return true;
            case OpenClutterKind.SaltHangings: Teeth(b, 353, true, 0.15f, 0.80f, Plain, Rgb(206, 186, 184), Rgb(240, 228, 222), Rgb(255, 250, 246)); return true;
            case OpenClutterKind.SaltTeeth: Teeth(b, 367, false, 0.20f, 0.60f, Plain, Rgb(206, 186, 184), Rgb(238, 226, 220), Rgb(255, 250, 246)); return true;
            case OpenClutterKind.SaltCrystals: Cubes(b, 373); return true;
            case OpenClutterKind.BlueCrystals: Prisms(b, 389, 0.13f, 7, Lit(3), Rgb(26, 84, 190), Rgb(70, 168, 246), Rgb(206, 244, 255)); return true;
            case OpenClutterKind.AmberCrystals: Prisms(b, 397, 0.13f, 6, Lit(3), Rgb(160, 72, 22), Rgb(242, 150, 50), Rgb(255, 232, 160)); return true;
            case OpenClutterKind.VioletCrystals: Prisms(b, 409, 0.12f, 6, Lit(3), Rgb(82, 40, 156), Rgb(160, 96, 236), Rgb(236, 210, 255)); return true;
            case OpenClutterKind.SaltLamps: Prisms(b, 379, 0.24f, 5, Lit(3), Rgb(222, 98, 54), Rgb(255, 156, 104), Rgb(255, 224, 190)); return true;
            case OpenClutterKind.GlowCaps: Caps(b, 419, Rgb(150, 190, 178), Rgb(18, 146, 124), Rgb(70, 226, 178), Rgb(190, 255, 226)); return true;
            case OpenClutterKind.VioletCaps: Caps(b, 431, Rgb(176, 160, 196), Rgb(92, 40, 160), Rgb(172, 92, 238), Rgb(236, 200, 255)); return true;
            case OpenClutterKind.GlowWorms: Worms(b, 439); return true;
            case OpenClutterKind.Roots: Roots(b, 443); return true;
            case OpenClutterKind.Rubble:
                foreach (var (x, z, r, s) in new[] { (0f, 0f, 0.40f, 13), (0.52f, 0.16f, 0.25f, 14), (-0.40f, 0.30f, 0.21f, 15), (0.20f, 0.52f, 0.15f, 16), (-0.24f, -0.42f, 0.17f, 17), (0.66f, -0.30f, 0.12f, 18) })
                    Rock(b, new Vector3(x, r * 0.42f, z), r, s);
                return true;
            default: return false;
        }
    }

    // A cone of stone or ice: rings along it swelling and pinching by its own number, a blunt or a sharp point
    private static void Tooth(MeshBuilder b, Vector3 from, Vector3 to, float r0, float power, int sides, int rings, int s, Vector2 uv, Color root, Color body, Color tip)
    {
        var axis = Vector3.Normalize(to - from);
        var side = Vector3.Normalize(Vector3.Cross(axis, Vector3.UnitZ)); var other = Vector3.Cross(axis, side);
        float R(int k)
        {
            float t = k / (float)rings;
            return k == rings ? 0f : r0 * MathF.Pow(1f - t, power) * (k == 0 ? 1.25f : 0.86f + 0.30f * Rand(s, k, 3));
        }
        Vector3 At(int k, int i)
        {
            float a = i * MathF.Tau / sides, t = k / (float)rings;
            float lump = 0.88f + 0.24f * Rand(s, i % sides, 5);
            var off = (side * MathF.Sin(k * 1.3f + s) + other * MathF.Cos(k * 1.9f + s)) * r0 * 0.16f * t * (1f - t) * 4f;
            return Vector3.Lerp(from, to, t) + off + (side * MathF.Cos(a) + other * MathF.Sin(a)) * R(k) * lump;
        }
        Vector3 N(int k, int i)
        {
            float a = i * MathF.Tau / sides;
            return Vector3.Normalize(side * MathF.Cos(a) + other * MathF.Sin(a) + axis * 0.18f);
        }
        Color C(int k)
        {
            float t = k / (float)rings;
            var c = t < 0.55f ? Mix(root, body, t / 0.55f) : Mix(body, tip, (t - 0.55f) / 0.45f);
            // (a ring in two a shade darker: how it grew, a drop at a time)
            return k % 2 == 1 ? Mix(c, root, 0.28f) : c;
        }
        for (int k = 0; k < rings; k++)
            for (int i = 0; i < sides; i++)
            {
                Vector3 p00 = At(k, i), p01 = At(k, i + 1), p10 = At(k + 1, i), p11 = At(k + 1, i + 1);
                if (k + 1 == rings) { b.Tri(p00, p01, p10, uv, uv, uv, N(k, i), N(k, i + 1), axis, C(k), C(k), C(k + 1)); continue; }
                b.Tri(p00, p01, p11, uv, uv, uv, N(k, i), N(k, i + 1), N(k + 1, i + 1), C(k), C(k), C(k + 1));
                b.Tri(p00, p11, p10, uv, uv, uv, N(k, i), N(k + 1, i + 1), N(k + 1, i), C(k), C(k + 1), C(k + 1));
            }
    }

    // A long one and the smaller round it, hanging from the roof or standing up off the floor; a metre long at size one
    private static void Teeth(MeshBuilder b, int s, bool hanging, float thick, float power, Vector2 uv, Color root, Color body, Color tip)
    {
        float way = hanging ? -1f : 1f, sunk = hanging ? 0.30f : -0.10f;
        for (int i = 0; i < 6; i++)
        {
            float a = i * 2.4f + Rand(s, i, 1), r = i == 0 ? 0f : 0.22f + 0.30f * Rand(s, i, 2);
            float len = i == 0 ? 1f : 0.20f + 0.50f * Rand(s, i, 4), w = i == 0 ? thick : thick * (0.42f + 0.34f * Rand(s, i, 6));
            var foot = new Vector3(MathF.Cos(a) * r, sunk, MathF.Sin(a) * r);
            var end = foot + new Vector3(0.05f * MathF.Cos(a), way * (len + MathF.Abs(sunk)), 0.05f * MathF.Sin(a));
            Tooth(b, foot, end, w, power, i == 0 ? 8 : 6, i == 0 ? 7 : 4, s + i * 13, uv, root, body, tip);
        }
    }

    // Six-sided crystals leaning out of one foot, each with its point cut askew and a tone to every face
    private static void Prisms(MeshBuilder b, int s, float thick, int many, Vector2 uv, Color root, Color body, Color tip)
    {
        for (int i = 0; i < many; i++)
        {
            float a = i * 2.4f + 0.6f * Rand(s, i, 1), lean = i == 0 ? 0.10f : 0.30f + 0.55f * Rand(s, i, 2), len = i == 0 ? 1f : 0.34f + 0.48f * Rand(s, i, 3);
            float w = thick * (i == 0 ? 1f : 0.55f + 0.40f * Rand(s, i, 4));
            var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a));
            var axis = Vector3.Normalize(new Vector3(0, 1, 0) + o * lean);
            var foot = o * (i == 0 ? 0f : 0.10f + 0.12f * Rand(s, i, 5)) - axis * 0.12f;
            var side = Vector3.Normalize(Vector3.Cross(axis, new Vector3(o.Z, 0.1f, -o.X))); var other = Vector3.Cross(axis, side);
            Vector3 Ring(float along, int k, float wide) => foot + axis * along + (side * MathF.Cos(k * MathF.Tau / 6f + a) + other * MathF.Sin(k * MathF.Tau / 6f + a)) * wide;
            float shoulder = len * (0.70f + 0.12f * Rand(s, i, 6)) + 0.12f, mid = shoulder * 0.52f;
            var point = foot + axis * (len + 0.12f) + side * w * 0.35f * (Rand(s, i, 7) - 0.5f);
            for (int k = 0; k < 6; k++)
            {
                float tone = Rand(s, i * 7 + k, 8);
                Color c0 = Mix(root, body, 0.15f + 0.2f * tone), c1 = Mix(body, root, 0.45f - 0.55f * tone), c2 = Mix(body, tip, 0.15f + 0.55f * tone), c3 = Mix(tip, Color.White, 0.25f);
                Vector3 p0 = Ring(0f, k, w * 0.86f), p1 = Ring(0f, k + 1, w * 0.86f), m0 = Ring(mid, k, w), m1 = Ring(mid, k + 1, w), q0 = Ring(shoulder, k, w * 0.92f), q1 = Ring(shoulder, k + 1, w * 0.92f);
                var n = Vector3.Normalize((m0 + m1) * 0.5f - (foot + axis * mid));
                b.Tri(p0, p1, m1, uv, uv, uv, n, n, n, c0, c0, c1); b.Tri(p0, m1, m0, uv, uv, uv, n, n, n, c0, c1, c1);
                b.Tri(m0, m1, q1, uv, uv, uv, n, n, n, c1, c1, c2); b.Tri(m0, q1, q0, uv, uv, uv, n, n, n, c1, c2, c2);
                var t = Vector3.Normalize(n + axis * 1.1f);
                b.Tri(q0, q1, point, uv, uv, uv, t, t, t, Mix(c2, tip, 0.3f), Mix(c2, tip, 0.3f), c3);
            }
        }
    }

    // Salt grows in cubes: white ones turned every way, a rose tinge in their hearts
    private static void Cubes(MeshBuilder b, int s)
    {
        for (int i = 0; i < 9; i++)
        {
            float a = i * 2.4f, r = i == 0 ? 0f : 0.16f + 0.34f * Rand(s, i, 1), half = (i == 0 ? 0.26f : 0.08f + 0.12f * Rand(s, i, 2));
            var turn = Matrix4x4.CreateRotationY(Rand(s, i, 3) * 3f) * Matrix4x4.CreateRotationX((Rand(s, i, 4) - 0.5f) * 1.1f) * Matrix4x4.CreateRotationZ((Rand(s, i, 5) - 0.5f) * 1.1f);
            var at = new Vector3(MathF.Cos(a) * r, half * (0.5f + 0.7f * Rand(s, i, 6)) + (i % 4 == 3 ? 0.22f : 0f), MathF.Sin(a) * r);
            var uv = i % 3 == 0 ? Lit(1) : Plain;
            for (int f = 0; f < 6; f++)
            {
                Vector3 n = f switch { 0 => new(1, 0, 0), 1 => new(-1, 0, 0), 2 => new(0, 1, 0), 3 => new(0, -1, 0), 4 => new(0, 0, 1), _ => new(0, 0, -1) };
                var x = new Vector3(n.Y, n.Z, n.X); var y = Vector3.Cross(n, x);
                Vector3 P(float u, float v) => at + Vector3.TransformNormal((n + x * u + y * v) * half, turn);
                var wn = Vector3.Normalize(Vector3.TransformNormal(n, turn));
                float tone = Rand(s, i * 6 + f, 7);
                Color pale = Mix(Rgb(255, 250, 246), Rgb(240, 214, 208), tone * 0.7f), deep = Mix(pale, Rgb(214, 166, 166), 0.45f);
                b.Tri(P(-1, -1), P(1, -1), P(1, 1), uv, uv, uv, wn, wn, wn, deep, pale, pale); b.Tri(P(-1, -1), P(1, 1), P(-1, 1), uv, uv, uv, wn, wn, wn, deep, pale, pale);
            }
        }
    }

    // Mushrooms with a light of their own: a pale stem, a cap in three rings, brightest at its rim and under it
    private static void Caps(MeshBuilder b, int s, Color stem, Color crown, Color cap, Color rim)
    {
        for (int i = 0; i < 6; i++)
        {
            float a = i * 2.4f + Rand(s, i, 1), r = i == 0 ? 0f : 0.14f + 0.28f * Rand(s, i, 2), h = i == 0 ? 0.56f : 0.14f + 0.30f * Rand(s, i, 3), w = i == 0 ? 0.24f : 0.08f + 0.11f * Rand(s, i, 4);
            var foot = new Vector3(MathF.Cos(a) * r, -0.03f, MathF.Sin(a) * r); var top = foot + new Vector3(0.10f * MathF.Cos(a + 1f), h, 0.10f * MathF.Sin(a + 1f)) * (0.6f + 0.4f * Rand(s, i, 5));
            top.Y = foot.Y + h;
            const int sides = 9;
            for (int k = 0; k < sides; k++)
            {
                float a0 = k * MathF.Tau / sides, a1 = (k + 1) * MathF.Tau / sides;
                Vector3 o0 = new(MathF.Cos(a0), 0, MathF.Sin(a0)), o1 = new(MathF.Cos(a1), 0, MathF.Sin(a1)), up = new(0, w, 0);
                Vector3 s0 = foot + o0 * w * 0.24f, s1 = foot + o1 * w * 0.24f, t0 = top + o0 * w * 0.17f, t1 = top + o1 * w * 0.17f;
                b.Tri(s0, s1, t1, Lit(1), Lit(1), Lit(1), o0, o1, o1, Mix(stem, crown, 0.35f), Mix(stem, crown, 0.35f), stem); b.Tri(s0, t1, t0, Lit(1), Lit(1), Lit(1), o0, o1, o0, Mix(stem, crown, 0.35f), stem, stem);
                Vector3 tip = top + up * 0.92f, m0 = top + o0 * w * 0.66f + up * 0.66f, m1 = top + o1 * w * 0.66f + up * 0.66f, e0 = top + o0 * w * 1.05f + up * 0.10f, e1 = top + o1 * w * 1.05f + up * 0.10f;
                Vector3 n0 = Vector3.Normalize(o0 + new Vector3(0, 1.1f, 0)), n1 = Vector3.Normalize(o1 + new Vector3(0, 1.1f, 0));
                b.Tri(tip, m0, m1, Lit(2), Lit(2), Lit(2), Vector3.UnitY, n0, n1, crown, Mix(crown, cap, 0.55f), Mix(crown, cap, 0.55f));
                b.Tri(m0, e0, e1, Lit(3), Lit(3), Lit(3), n0, o0, o1, Mix(crown, cap, 0.55f), rim, rim); b.Tri(m0, e1, m1, Lit(3), Lit(3), Lit(3), n0, o1, n1, Mix(crown, cap, 0.55f), rim, Mix(crown, cap, 0.55f));
                b.Tri(top, e0, e1, Lit(3), Lit(3), Lit(3), -Vector3.UnitY, -Vector3.UnitY, -Vector3.UnitY, Mix(cap, rim, 0.3f), rim, rim);
            }
        }
    }

    // Threads let down from the roof, each strung with drops of light
    private static void Worms(MeshBuilder b, int s)
    {
        for (int i = 0; i < 12; i++)
        {
            float a = i * 2.4f, r = 0.10f + 0.62f * MathF.Sqrt(Rand(s, i, 1)), len = 0.18f + 0.55f * Rand(s, i, 2);
            var top = new Vector3(MathF.Cos(a) * r, 0.10f, MathF.Sin(a) * r);
            var x = new Vector3(MathF.Cos(a * 1.7f), 0, MathF.Sin(a * 1.7f)) * 0.004f;
            var end = top - new Vector3(0, len + 0.10f, 0);
            Color thread = MeshBuilder.Sway(Rgb(70, 130, 170), 0.10f), low = MeshBuilder.Sway(Rgb(110, 190, 230), 0.22f);
            b.Tri(top - x, top + x, end, Lit(2), Lit(2), Lit(2), Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, thread, thread, low);
            for (int k = 0; k < 3; k++)
            {
                float t = 0.45f + 0.275f * k, w = 0.016f + 0.012f * Rand(s, i * 3 + k, 3);
                var at = Vector3.Lerp(top, end, t);
                var c = MeshBuilder.Sway(k == 2 ? Rgb(214, 246, 255) : Rgb(120, 214, 255), 0.10f + 0.12f * t);
                Vector3 u = new(0, w * 1.5f, 0), e = new(w, 0, 0), f = new(0, 0, w);
                b.Tri(at + u, at + e, at + f, Lit(4), Lit(4), Lit(4), Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, c, c, c); b.Tri(at + u, at + f, at - e, Lit(4), Lit(4), Lit(4), Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, c, c, c);
                b.Tri(at + u, at - e, at - f, Lit(4), Lit(4), Lit(4), Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, c, c, c); b.Tri(at + u, at - f, at + e, Lit(4), Lit(4), Lit(4), Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, c, c, c);
                b.Tri(at - u, at + f, at + e, Lit(4), Lit(4), Lit(4), Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, c, c, c); b.Tri(at - u, at - e, at + f, Lit(4), Lit(4), Lit(4), Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, c, c, c);
            }
        }
    }

    // Roots of the wood overhead: each bends as it comes down and forks once
    private static void Roots(MeshBuilder b, int s)
    {
        for (int i = 0; i < 7; i++)
        {
            float a = i * 2.4f + Rand(s, i, 1), r = 0.10f + 0.40f * Rand(s, i, 2), len = 0.45f + 0.75f * Rand(s, i, 3), w = 0.034f + 0.030f * Rand(s, i, 4);
            var p = new Vector3(MathF.Cos(a) * r, 0.25f, MathF.Sin(a) * r);
            for (int k = 0; k < 4; k++)
            {
                float t0 = k / 4f, t1 = (k + 1) / 4f, turn = a + (Rand(s, i * 4 + k, 5) - 0.5f) * 4f;
                var q = p + new Vector3(MathF.Cos(turn) * 0.09f, -(len + 0.25f) / 4f, MathF.Sin(turn) * 0.09f);
                Tube(b, p, q, w * (1f - 0.75f * t0), w * (1f - 0.75f * t1), 5, MeshBuilder.Sway(Mix(Rgb(104, 78, 58), Rgb(168, 134, 98), t1), 0.10f * t1), 0f, 0.3f);
                if (k == 1) Tube(b, q, q + new Vector3(MathF.Cos(turn + 1.6f) * 0.16f, -len * 0.34f, MathF.Sin(turn + 1.6f) * 0.16f), w * 0.40f, w * 0.10f, 4, MeshBuilder.Sway(Rgb(150, 118, 86), 0.08f), 0f, 0.3f);
                p = q;
            }
        }
    }

    // A fallen rock: a stone's shape in the cave's own colour, its edges paler where it broke
    private static void Rock(MeshBuilder b, Vector3 at, float r, int s)
    {
        int from = b.VertexCount;
        Stone(b, at, r, r > 0.3f ? 1 : 0, s, DimRock, PaleRock, Rgb(210, 194, 172));
        b.Reuv(from, CaveStone);
    }
}
