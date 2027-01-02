using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What stands on Mt. Coronet's summit (style guide, "Spear Pillar"): the cliff under the broken edge of its floor, its columns,
/// whole, broken and fallen, and the gate at its head. The floor itself is <see cref="SummitFloor"/>'s, and what moves there the
/// renderer's (<c>WorldRenderer.Summit.cs</c>). No GPU calls.
/// </summary>
internal sealed partial class MapScene
{
    // The side of the floor wherever it ends toward the south: a curtain of rock under the plateau, a short root under a slab that
    // has come away. Nothing is drawn for the other sides, which the field's camera sees edge on or not at all
    private void AddSummitEdges(Summit plan, MeshBatches batches)
    {
        var cliff = batches.For(SceneTextures.CliffOf(plan.Look), MeshPass.Ground);
        var root = batches.For(SceneTextures.RootOf(plan.Look), MeshPass.Ground);
        const int cells = Summit.Cells;
        const float cell = 1f / cells;
        float texel = KitBuilder.Texel;

        float HeightAt(int cx, int cz, bool south)
        {
            int tx = cx / cells, tz = cz / cells;
            var (nw, ne, sw, se) = Relief.Corners(Map, tx, tz);
            float f = (cz % cells + (south ? 1f : 0f)) * cell;
            return MathF.Max(nw, ne) * (1f - f) + MathF.Max(sw, se) * f;
        }

        for (int cz = content.Y * cells; cz < content.Bottom * cells; cz++)
        {
            int from = -1, kind = 0;
            float top = 0f;
            for (int cx = content.X * cells; cx <= content.Right * cells; cx++)
            {
                int held = cx < content.Right * cells ? plan.At(cx, cz) : 0, south = held == 0 ? 0 : plan.At(cx, cz + 1);
                float y = held == 0 ? 0f : HeightAt(cx, cz, south: true);
                bool edge = held != 0 && (south == 0 || y - HeightAt(cx, cz + 1, south: false) > 0.3f);
                if (from >= 0 && (!edge || held != kind || MathF.Abs(y - top) > 0.01f || cx % (cells * 4) == 0))
                {
                    Curtain(from, cx, cz + 1, top, kind);
                    from = -1;
                }
                if (edge && from < 0) (from, kind, top) = (cx, held, y);
            }
        }

        void Curtain(int from, int to, int cz, float top, int kind)
        {
            float x0 = from * cell, x1 = to * cell, z = cz * cell;
            if (kind == 1)
            {
                // (a slab's cut corners have its edge alone, its long side its whole root)
                bool whole = to - from > 2;
                int rows = whole ? SummitArt.RootDeep * Math.Min(to - from, cells) / cells + (to - from < cells ? 8 : 0) : SummitArt.RootEdge;
                float under = top - rows * texel * VS, v = whole ? 1f : SummitArt.RootEdge / (float)SummitArt.RootDeep;
                root.Quad(new(x0, under, z), new(x1, under, z), new(x1, top, z), new(x0, top, z), new(0f, v), new(1f, v), new(1f, 0f), new(0f, 0f), Color.White, KitBuilder.FrontNormal);
                return;
            }
            const int wide = SummitArt.CliffWide, deep = SummitArt.CliffDeep;
            float foot = top - deep * texel * VS, end = 1f;
            // (in Lugia's cavern the rock goes down into the lake, and a little of it is seen through the water)
            if (plan.Look == SummitLook.Deep)
            {
                // (and where the way out goes into the rock it has no edge at all)
                if (z > 38.9f) return;
                foot = MathF.Max(foot, Relief.At(Map, Summit.DeepX, 18.5f) - 0.3f);
                end = (top - foot) / (deep * texel * VS);
            }
            // (the row of tiles it stands on moves the rock along, so two edges one behind the other are never the same piece; and it
            // reaches a hair past its ends, where the next piece stands a little behind it)
            x0 -= texel * 0.75f;
            x1 += texel * 0.75f;
            float shift = (cz - 1) / cells * 83 % wide / (float)wide, u0 = x0 * GroundBaker.ArtTile / wide + shift, u1 = x1 * GroundBaker.ArtTile / wide + shift;
            cliff.Quad(new(x0, foot, z), new(x1, foot, z), new(x1, top, z), new(x0, top, z),
                new(u0, end), new(u1, end), new(u1, 0f), new(u0, 0f), Color.White, KitBuilder.FrontNormal);
        }
    }

    // ------------------------------------------------------------------ columns

    // Everything of the temple's that stands on this chunk
    private void AddSummitThings(Summit plan, KitBuilder kit)
    {
        if (plan.Look == SummitLook.Origin)
        {
            AddOriginPillars(kit);
            return;
        }
        foreach (var prop in Map.Props)
        {
            if (prop.Type != PropType.Column || !content.Contains(prop.X, prop.Y)) continue;
            float cx = prop.X + prop.Width / 2f, cz = prop.Y + prop.Depth / 2f;
            kit.Origin = new Vector3(cx, Relief.At(Map, cx, cz), cz);
            int salt = prop.X * 13 + prop.Y * 7;
            if (prop.Width >= 4) Fallen(kit, prop, salt);
            else Standing(kit, SummitColumn.Of(prop), salt);
        }
        if (content.Contains((int)Summit.AxisX, Summit.GateRow))
        {
            kit.Origin = new Vector3(Summit.AxisX, Relief.At(Map, Summit.AxisX, Summit.GateRow + 1.2f), Summit.GateRow + 1.35f);
            kit.Sprite(kit.Face("summit.gate", SummitArt.GateWide, SummitArt.GateHigh, SummitArt.PaintGate), 0f, 0f);
        }
    }

    private static Vector2 Round(int i, float r)
    {
        float a = i * MathF.Tau / SummitArt.Sides;
        return new Vector2(MathF.Sin(a) * r, MathF.Cos(a) * r);
    }

    private static void Standing(KitBuilder kit, SummitColumn column, int salt)
    {
        const int sides = SummitArt.Sides, wide = SummitArt.SideWide;
        int rows = column.Rows;
        // Its foot: a square plinth and a round cushion on it, snow on both
        Stone(kit, 0f, 0f, 21, 0, 6, salt);
        Stone(kit, 0f, 0f, 18, 6, 11, salt + 1);
        var skin = kit.Face($"summit.shaft.{rows}.{salt % 5}", sides * wide, rows, c => SummitArt.PaintShaft(c, salt % 5, band: !column.Broken));
        const float foot = 11f, low = 15.3f, high = 13.6f;
        var tops = new float[sides];
        for (int i = 0; i < sides; i++) tops[i] = foot + rows - (column.Broken ? 22f * Rand(salt, i, 5411) : 0f);
        for (int i = 0; i < sides; i++)
        {
            // (the sides turned from the camera are never seen, but they cast its shadow)
            var (a, b) = (Round(i, low), Round(i + 1, low));
            var (c, d) = (Round(i, high), Round(i + 1, high));
            float middle = (i + 0.5f) * MathF.Tau / sides;
            var normal = Vector3.Normalize(new Vector3(MathF.Sin(middle), 0.18f, MathF.Cos(middle)));
            int j = (i + 1) % sides;
            kit.Solid.Quad(kit.At(a.X, foot, a.Y), kit.At(b.X, foot, b.Y), kit.At(d.X, tops[j], d.Y), kit.At(c.X, tops[i], c.Y),
                new(skin.X + i * wide, skin.Y + rows), new(skin.X + (i + 1) * wide, skin.Y + rows), new(skin.X + (i + 1) * wide, skin.Y + rows - (tops[j] - foot)), new(skin.X + i * wide, skin.Y + rows - (tops[i] - foot)),
                Color.White, normal);
        }
        if (!column.Broken)
        {
            // Its head: a cushion spreading to a square slab with a gold line under it, and the slab the roof once lay on
            Stone(kit, 0f, 0f, 17, foot + rows, foot + rows + 5, salt + 2, gold: true);
            Stone(kit, 0f, 0f, 21, foot + rows + 5, foot + rows + 12, salt + 3);
            return;
        }
        var rough = kit.Face("summit.break", 32, 32, SummitArt.PaintBreak);
        float heart = tops[0];
        for (int i = 0; i < sides; i++) heart = MathF.Min(heart, tops[i]);
        for (int i = 0; i < sides; i++)
        {
            int j = (i + 1) % sides;
            var (a, b) = (Round(i, high), Round(j, high));
            kit.Tri(kit.At(a.X, tops[i], a.Y), kit.At(b.X, tops[j], b.Y), kit.At(0f, heart - 2f, 0f), rough, new(16f + a.X, 16f + a.Y), new(16f + b.X, 16f + b.Y), new(16f, 16f), Vector3.UnitY);
        }
        // What fell from it, lying about its foot
        for (int i = 0; i < 4; i++)
        {
            float turn = (i + Rand(salt, i, 5413)) * MathF.Tau / 4f, off = 23f + 7f * Rand(salt, i, 5415);
            int half = 4 + (int)(5f * Rand(salt, i, 5417));
            Stone(kit, MathF.Round(MathF.Sin(turn) * off), MathF.Round(MathF.Cos(turn) * off * 0.8f), half, 0, half + 3, salt + i + 4);
        }
    }

    // The Hall of Origin's pillars: whole, and standing on nothing, each on a foot of pearl with crystals under it; the map's own
    // columns, which stood on the ground that isn't there, are not drawn
    private void AddOriginPillars(KitBuilder kit)
    {
        const int sides = SummitArt.Sides, wide = SummitArt.SideWide;
        for (int k = 0; k < OriginArt.Pillars.Length; k++)
        {
            var (x, z, level, rows) = OriginArt.Pillars[k];
            if (!content.Contains((int)x, (int)z)) continue;
            kit.Origin = new Vector3(x, Relief.At(Map, Summit.AxisX, level) - 0.55f, z);
            Slab(22, 0, 7);
            Slab(18, 7, 12);
            kit.Sprite(kit.Face("origin.hang", OriginArt.HangWide, OriginArt.HangDeep, OriginArt.PaintHang), 0f, 20f, -OriginArt.HangDeep);
            int salt = k % 11;
            var skin = kit.Face($"origin.shaft.{rows}.{salt}", sides * wide, rows, c => OriginArt.PaintShaft(c, salt));
            const float foot = 12f, low = 13.4f, high = 11.8f;
            for (int i = 0; i < sides; i++)
            {
                var (a, b, c, d) = (Round(i, low), Round(i + 1, low), Round(i, high), Round(i + 1, high));
                float middle = (i + 0.5f) * MathF.Tau / sides;
                kit.Solid.Quad(kit.At(a.X, foot, a.Y), kit.At(b.X, foot, b.Y), kit.At(d.X, foot + rows, d.Y), kit.At(c.X, foot + rows, c.Y),
                    new(skin.X + i * wide, skin.Y + rows), new(skin.X + (i + 1) * wide, skin.Y + rows), new(skin.X + (i + 1) * wide, skin.Y), new(skin.X + i * wide, skin.Y),
                    Color.White, Vector3.Normalize(new Vector3(MathF.Sin(middle), 0.18f, MathF.Cos(middle))));
            }
            Slab(15, foot + rows, foot + rows + 5);
            Slab(19, foot + rows + 5, foot + rows + 11);
        }

        void Slab(int half, float y0, float y1)
        {
            int across = half * 2, tall = (int)(y1 - y0);
            var top = kit.Face($"origin.top.{across}", across, across, OriginArt.PaintTop);
            var front = kit.Face($"origin.block.{across}x{tall}", across, tall, OriginArt.PaintBlock);
            kit.Box(-half, half, -half, half, y0, y1, top, front, front, front);
        }
    }

    // A column lying where it fell, in three drums that have rolled a little apart
    private static void Fallen(KitBuilder kit, Prop prop, int salt)
    {
        const int sides = SummitArt.Sides, wide = SummitArt.SideWide, radius = 15;
        int run = (int)(prop.Width * GroundBaker.ArtTile) - 22, drums = 3, each = run / drums - 7;
        var skin = kit.Face($"summit.lying.{each}", each, sides * wide, c =>
        {
            var standing = new PixelCanvas(sides * wide, each);
            SummitArt.PaintShaft(standing, 3, band: false);
            for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, standing.Get(y, x));
        });
        var rough = kit.Face("summit.break", 32, 32, SummitArt.PaintBreak);
        for (int n = 0; n < drums; n++)
        {
            float mid = -run / 2f + (n + 0.5f) * run / drums, lean = (Rand(salt, n, 5421) - 0.5f) * 0.34f, off = (Rand(salt, n, 5423) - 0.5f) * 9f;
            var (cos, sin) = (MathF.Cos(lean), MathF.Sin(lean));
            float half = each / 2f;
            // A point of the drum: along it, and round it from straight up toward the south
            Vector3 P(float along, int side, float r)
            {
                float a = side * MathF.Tau / sides, up = MathF.Cos(a) * r, out1 = MathF.Sin(a) * r;
                return kit.At(mid + along * cos - out1 * sin, radius + up / kit.VS * 1.2f, off + along * sin + out1 * cos);
            }
            for (int i = 0; i < sides; i++)
            {
                float a = (i + 0.5f) * MathF.Tau / sides;
                var normal = Vector3.Normalize(new Vector3(-MathF.Sin(a) * sin, MathF.Cos(a), MathF.Sin(a) * cos));
                kit.Solid.Quad(P(-half, i + 1, radius), P(half, i + 1, radius), P(half, i, radius), P(-half, i, radius),
                    new(skin.X, skin.Y + (i + 1) * wide), new(skin.X + each, skin.Y + (i + 1) * wide), new(skin.X + each, skin.Y + i * wide), new(skin.X, skin.Y + i * wide), Color.White, normal);
                foreach (int end in new[] { -1, 1 })
                {
                    float b = (i + 1) * MathF.Tau / sides, c = i * MathF.Tau / sides;
                    kit.Tri(P(half * end, i, radius), P(half * end, i + 1, radius), P(half * end, 0, 0f), rough, new(16f + 14f * MathF.Sin(c), 16f - 14f * MathF.Cos(c)), new(16f + 14f * MathF.Sin(b), 16f - 14f * MathF.Cos(b)), new(16f, 16f),
                        new Vector3(cos * end, 0.25f, sin * end));
                }
            }
        }
        Stone(kit, -run / 2f - 6, 12f, 9, 0, 9, salt);
    }

    // A square block of the temple's stone, half as wide as given each way, its top dusted with snow
    private static void Stone(KitBuilder kit, float cx, float cz, int half, float y0, float y1, int salt, bool gold = false)
    {
        int wide = half * 2, high = (int)(y1 - y0);
        var top = kit.Face($"summit.top.{wide}.{salt % 4}", wide, wide, c => SummitArt.PaintTop(c, salt % 4));
        var front = kit.Face($"summit.block.{wide}x{high}{(gold ? ".gold" : "")}", wide, high, c =>
        {
            Pix.Raised(c, 0, 0, wide, high, SummitArt.Stone);
            if (gold && high > 3) { c.HLine(1, 1, wide - 2, SummitArt.Gold.Light); c.HLine(1, 2, wide - 2, SummitArt.Gold.Dark); }
        });
        kit.Box(cx - half, cx + half, cz - half, cz + half, y0, y1, top, front, front, front);
    }
}

/// <summary>A column of the temple on Mt. Coronet: how many texels its shaft is tall on the picture, and whether its head is gone.</summary>
internal readonly record struct SummitColumn(int Rows, bool Broken)
{
    /// <summary>A whole column's head stands this many texels over its shaft, and its foot this many under it.</summary>
    public const int Head = 12, Foot = 11;

    public static SummitColumn Of(Prop prop)
    {
        bool broken = prop.Model.Contains("colum05", StringComparison.Ordinal) || prop.Model.Contains("colum06", StringComparison.Ordinal);
        // (those within the nave stand no taller than lets whoever is behind them be seen)
        float middle = prop.X + prop.Width / 2f;
        bool within = middle is > 27f and < 36f;
        return new SummitColumn(Math.Clamp((int)MathF.Round(prop.Height * (within ? 10.5f : 22f)), within ? 42 : 58, 146), broken);
    }
}
