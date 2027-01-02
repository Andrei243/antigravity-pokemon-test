using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>The solids of the fifth batch (plan 50 · IP9), in the places the others left between their own.</summary>
internal static partial class LandSolids
{
    /// <summary>A block of ice, an egg, a diamond, an arrow of earth (its point down), a ball of ice and one of steel, each a metre across or long.</summary>
    public const int Block = 13, Egg = 14, Diamond = 15, Arrow = 16, IceBall = 17, Steel = 18;

    private static void OfTheFifthBatch(Mesh[] into)
    {
        // Rows of a turned shape: how high and how wide each is
        Mesh Turned(int sides, (float Y, float R)[] rows, Func<int, int, Color> tone, bool smooth)
        {
            var b = new MeshBuilder();
            Vector3 P(int i, int j) => i % sides * MathF.Tau / sides is var a ? new Vector3(MathF.Cos(a) * rows[j].R, rows[j].Y, MathF.Sin(a) * rows[j].R) : default;
            for (int j = 0; j + 1 < rows.Length; j++)
                for (int i = 0; i < sides; i++)
                {
                    Vector3 p = P(i, j), q = P(i + 1, j), s = P(i + 1, j + 1), t = P(i, j + 1);
                    // (away from the middle of its own row, so that a shaft's sides look sideways)
                    var away = new Vector3(p.X + q.X + s.X + t.X, (rows[j].R - rows[j + 1].R) * 2f, p.Z + q.Z + s.Z + t.Z);
                    var c = tone(i, j);
                    if (smooth)
                    {
                        // (a ball's normals are the ball's own, or it shows its facets)
                        Vector3 N(Vector3 v) => Vector3.Normalize(v);
                        if (rows[j].R > 0f) b.Tri(p, q, s, default, default, default, N(p), N(q), N(s), c, c, c);
                        if (rows[j + 1].R > 0f) b.Tri(p, s, t, default, default, default, N(p), N(s), N(t), c, c, c);
                        continue;
                    }
                    if (rows[j].R > 0f) b.Tri(p, q, s, default, default, default, c, away);
                    if (rows[j + 1].R > 0f) b.Tri(p, s, t, default, default, default, c, away);
                }
            return b.Upload("battle on the land");
        }
        (float, float)[] Ball(float tall, float narrows)
        {
            var rows = new (float, float)[10];
            for (int j = 0; j < 10; j++)
            {
                float e = j / 9f * MathF.PI, y = -MathF.Cos(e);
                rows[j] = (0.5f * tall * y, j is 0 or 9 ? 0f : 0.5f * MathF.Sin(e) * (1f - narrows * y));
            }
            return rows;
        }
        static Color Shaded(Color c, int i, int j, float by) => MeshBuilder.Scale(c, 1f - by * 0.5f + by * GroundBaker.Rand01(i, j, 57));
        into[Block] = Turned(4, [(-0.5f, 0f), (-0.5f, 0.62f), (-0.42f, 0.7f), (0.42f, 0.7f), (0.5f, 0.6f), (0.5f, 0f)], (i, j) => Shaded(new Color(200, 238, 255, 255), i, j, 0.2f), false);
        into[Egg] = Turned(14, Ball(1.3f, 0.16f), (i, j) => GroundBaker.Rand01(i, j, 9) > 0.9f ? new Color(222, 196, 156, 255) : new Color(246, 236, 212, 255), true);
        into[Diamond] = Turned(6, [(-0.6f, 0f), (0.18f, 0.42f), (0.42f, 0.26f), (0.42f, 0f)], (i, j) => Shaded(i % 2 == 0 ? new Color(244, 252, 255, 255) : new Color(190, 228, 252, 255), i, j, 0.2f), false);
        into[Arrow] = Turned(5, [(-0.5f, 0f), (-0.26f, 0.09f), (-0.26f, 0.03f), (0.3f, 0.03f), (0.36f, 0.06f), (0.5f, 0.045f), (0.5f, 0f)], (i, j) => Shaded(j < 2 ? new Color(118, 78, 42, 255) : j < 3 ? new Color(160, 116, 66, 255) : new Color(214, 176, 112, 255), i, j, 0.2f), false);
        into[IceBall] = Turned(12, Ball(1f, 0f), (i, j) => Shaded(new Color(190, 228, 250, 255), i / 2, j / 2, 0.34f), true);
        into[Steel] = Turned(12, Ball(1f, 0f), (i, j) => j is 4 ? new Color(206, 62, 56, 255) : new Color(150, 160, 176, 255), true);
    }
}
