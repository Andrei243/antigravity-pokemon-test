using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>The solids of the sixth batch (plan 50 · IP10): what is swung, what flies and what rains. What is swung has its grip at nought and its head up.</summary>
internal static partial class LandSolids
{
    public const int Sword = 9, Hammer = 10, Cudgel = 11, Dart = 12, Coin = 28, SteelBlade = 29, Star = 30, Scale = 31;

    private static void OfTheSixthBatch(Mesh[] into)
    {
        static Color Shaded(Color c, int i, int j, float by = 0.16f) => MeshBuilder.Scale(c, 1f - by * 0.5f + by * GroundBaker.Rand01(i, j, 83));
        // A bar with as many sides, its rows going up: how high, how wide, how deep each is
        static void Bar(MeshBuilder b, int sides, (float Y, float X, float Z)[] rows, Func<int, int, Color> tone, float spin = 0f)
        {
            Vector3 P(int i, int j)
            {
                float a = (i % sides + 0.5f) * MathF.Tau / sides + spin;
                return new Vector3(MathF.Cos(a) * rows[j].X, rows[j].Y, MathF.Sin(a) * rows[j].Z);
            }
            for (int j = 0; j + 1 < rows.Length; j++)
                for (int i = 0; i < sides; i++)
                {
                    Vector3 p = P(i, j), q = P(i + 1, j), s = P(i + 1, j + 1), t = P(i, j + 1);
                    var middle = new Vector3(0f, (rows[j].Y + rows[j + 1].Y) * 0.5f, 0f);
                    var away = (p + q + s + t) * 0.25f - middle + Vector3.UnitY * (rows[j].X + rows[j].Z - rows[j + 1].X - rows[j + 1].Z) * 0.5f;
                    var c = tone(i, j);
                    if (rows[j].X > 0f) b.Tri(p, q, s, default, default, default, c, away);
                    if (rows[j + 1].X > 0f) b.Tri(p, s, t, default, default, default, c, away);
                }
        }
        Mesh Of(Action<MeshBuilder> shape)
        {
            var b = new MeshBuilder();
            shape(b);
            return b.Upload("battle on the land");
        }
        Color gold = new(232, 190, 84, 255), steel = new(196, 206, 224, 255), pale = new(238, 244, 255, 255), grip = new(70, 84, 150, 255), wood = new(138, 96, 56, 255);

        // A blade with a ridge down it, broad below and drawn to a point, its guard and its grip
        into[Sword] = Of(b =>
        {
            Bar(b, 6, [(-0.06f, 0f, 0f), (-0.06f, 0.026f, 0.026f), (0.15f, 0.024f, 0.024f), (0.15f, 0f, 0f)], (i, j) => Shaded(grip, i, j));
            Bar(b, 4, [(0.14f, 0f, 0f), (0.14f, 0.04f, 0.19f), (0.19f, 0.04f, 0.23f), (0.21f, 0f, 0f)], (i, j) => Shaded(gold, i, j), MathF.PI / 4f);
            Bar(b, 4, [(0.2f, 0.024f, 0.09f), (0.72f, 0.022f, 0.105f), (0.88f, 0.018f, 0.08f), (1f, 0f, 0f)], (i, j) => i % 2 == 0 ? Shaded(pale, i, j) : Shaded(steel, i, j), MathF.PI / 4f);
        });
        // A head as broad as it is long on a stout haft
        into[Hammer] = Of(b =>
        {
            Bar(b, 7, [(-0.08f, 0f, 0f), (-0.08f, 0.032f, 0.032f), (0.72f, 0.028f, 0.028f), (0.72f, 0f, 0f)], (i, j) => Shaded(wood, i, j));
            Bar(b, 4, [(0.62f, 0f, 0f), (0.62f, 0.17f, 0.34f), (0.66f, 0.2f, 0.38f), (0.96f, 0.2f, 0.38f), (1f, 0.17f, 0.34f), (1f, 0f, 0f)], (i, j) => j == 2 ? Shaded(new Color(150, 158, 178, 255), i, j, 0.3f) : Shaded(steel, i, j), MathF.PI / 4f);
        });
        // A club that swells to its head, with a band of leaves and studs about it
        into[Cudgel] = Of(b =>
        {
            Bar(b, 8, [(-0.06f, 0f, 0f), (-0.06f, 0.035f, 0.035f), (0.3f, 0.04f, 0.04f), (0.5f, 0.1f, 0.1f), (0.86f, 0.15f, 0.15f), (1f, 0.11f, 0.11f), (1f, 0f, 0f)], (i, j) => j == 3 && i % 2 == 0 ? Shaded(new Color(96, 168, 74, 255), i, j) : Shaded(j < 2 ? wood : new Color(120, 84, 50, 255), i, j, 0.24f));
            for (int k = 0; k < 6; k++)
            {
                float a = k * MathF.Tau / 6f, y = k % 2 == 0 ? 0.68f : 0.84f;
                var at = new Vector3(MathF.Cos(a) * 0.13f, y, MathF.Sin(a) * 0.13f);
                var out_ = new Vector3(MathF.Cos(a), 0f, MathF.Sin(a));
                var side = new Vector3(-out_.Z, 0f, out_.X) * 0.035f;
                var up = Vector3.UnitY * 0.035f;
                var tip = at + out_ * 0.09f;
                foreach (var (p, q) in new[] { (at + side, at + up), (at + up, at - side), (at - side, at - up), (at - up, at + side) })
                    b.Tri(p, q, tip, default, default, default, pale, (p + q) * 0.5f - at + out_ * 0.3f);
            }
        });
        // A small dragon drawn out like a dart, its snout up: pale green, darker down its back, two horns laid back
        into[Dart] = Of(b =>
        {
            Color body = new(104, 168, 150, 255), belly = new(178, 224, 196, 255), crest = new(232, 92, 84, 255);
            Bar(b, 8, [(-0.62f, 0f, 0f), (-0.4f, 0.035f, 0.05f), (-0.1f, 0.085f, 0.1f), (0.1f, 0.07f, 0.08f), (0.22f, 0.15f, 0.14f), (0.36f, 0.14f, 0.12f), (0.5f, 0.05f, 0.05f), (0.52f, 0f, 0f)], (i, j) => Shaded(i is 1 or 2 ? belly : body, i, j));
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 root = new(0.1f * s, 0.3f, 0f), end = new(0.3f * s, -0.06f, 0f);
                b.Tri(root + Vector3.UnitZ * 0.05f, root - Vector3.UnitZ * 0.05f, end, default, default, default, crest, new Vector3(s, 1f, 0f));
                b.Tri(root + Vector3.UnitZ * 0.05f, root + new Vector3(-0.02f * s, -0.12f, 0f), end, default, default, default, crest, Vector3.UnitZ);
                b.Tri(root - Vector3.UnitZ * 0.05f, root + new Vector3(-0.02f * s, -0.12f, 0f), end, default, default, default, crest, -Vector3.UnitZ);
            }
        });
        into[Coin] = Of(b => Bar(b, 14, [(-0.05f, 0f, 0f), (-0.05f, 0.36f, 0.36f), (-0.05f, 0.5f, 0.5f), (0.05f, 0.5f, 0.5f), (0.05f, 0.36f, 0.36f), (0.03f, 0.32f, 0.32f), (0.03f, 0f, 0f)], (i, j) => j is 1 or 3 or 2 ? Shaded(new Color(255, 240, 160, 255), i, j, 0.06f) : Shaded(new Color(255, 214, 96, 255), i, j)));
        // A spike of steel over a foot that goes into the ground, as the blade of rock stands
        into[SteelBlade] = Of(b => Bar(b, 4, [(-0.5f, 0.2f, 0.2f), (0.1f, 0.17f, 0.17f), (0.62f, 0.1f, 0.1f), (1.15f, 0f, 0f)], (i, j) => i % 2 == 0 ? Shaded(pale, i, j) : Shaded(new Color(192, 204, 228, 255), i, j)));
        into[LandWonders.IceBlade] = Of(b => Bar(b, 5, [(-0.5f, 0.24f, 0.2f), (0.15f, 0.2f, 0.17f), (0.7f, 0.1f, 0.09f), (1.1f, 0f, 0f)], (i, j) => Shaded(i % 2 == 0 ? new Color(232, 250, 255, 255) : new Color(176, 226, 252, 255), i, j, 0.12f)));
        // Five points, thick in the middle, flat to whoever looks at the line from the side
        into[Star] = Of(b =>
        {
            for (int i = 0; i < 10; i++)
            {
                Vector3 P(int k) => k * MathF.PI / 5f is var a && k % 2 == 0 ? new Vector3(0f, -MathF.Cos(a) * 0.5f, MathF.Sin(a) * 0.5f) : new Vector3(0f, -MathF.Cos(a) * 0.22f, MathF.Sin(a) * 0.22f);
                foreach (float s in new[] { -1f, 1f })
                    b.Tri(P(i), P((i + 1) % 10), new Vector3(0.15f * s, 0f, 0f), default, default, default, i % 2 == 0 ? new Color(255, 226, 120, 255) : new Color(255, 190, 214, 255), new Vector3(s, 0f, 0f) + (P(i) + P((i + 1) % 10)) * 0.5f);
            }
        });
        // One scale, its point up
        into[Scale] = Of(b => Bar(b, 6, [(-0.4f, 0f, 0f), (-0.22f, 0.2f, 0.05f), (0.06f, 0.26f, 0.07f), (0.5f, 0f, 0f)], (i, j) => Shaded(i % 3 == 0 ? new Color(150, 176, 240, 255) : new Color(98, 116, 206, 255), i, j, 0.24f)));
    }
}
