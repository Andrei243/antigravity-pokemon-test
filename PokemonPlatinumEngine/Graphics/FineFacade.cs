using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>A façade as its painter told of it: its size, its pieces, and what of it is only painted (cropped, four texels to one), if anything is.</summary>
internal sealed record FineFace(int Width, int Height, List<ReliefPiece> Pieces, Art? Painted, int PaintedX, int PaintedY, int PaintedW, int PaintedH);

/// <summary>
/// Builds a façade's pieces in the round on the plane its picture would have been drawn on (style guide, "Open world",
/// "Façades in relief"): the wall in its material with the openings cut out of it, a window's glass and a door's leaves
/// set back in them, and their frames, sills, shutters, boxes, balconies and mouldings standing out. What closes the wall
/// goes into the kit's own mesh; what only stands on it goes into <see cref="KitBuilder.Detail"/>, which is left out far
/// off. Measured in the façade's texels, a third number the way out of the wall. GPU-free.
/// </summary>
internal sealed class FineFacade
{
    /// <summary>How far back a window's glass and a door's leaf stand in the wall.</summary>
    private const float Recess = 3f, DoorRecess = 4f;

    private readonly KitBuilder kit;
    private readonly FineFace face;
    private readonly Vector3 foot, ex, ey, n;
    private readonly float w, h;
    private readonly int seed;

    private FineFacade(KitBuilder kit, FineFace face, Vector3 foot, Vector3 ex, Vector3 ey)
    {
        this.kit = kit;
        this.face = face;
        (this.foot, this.ex, this.ey) = (foot, ex, ey);
        n = Vector3.Normalize(Vector3.Cross(ex, ey));
        (w, h) = (face.Width, face.Height);
        seed = (int)MathF.Abs(foot.X * 7f + foot.Z * 13f + n.X * 3f + n.Z * 5f);
    }

    /// <summary>What <see cref="ArtSheet"/> keeps of a painted canvas: the part with anything on it, made four times finer with its corners rounded (each texel's edge taken from its neighbours').</summary>
    public static (PixelCanvas Canvas, int X, int Y, int W, int H)? Finer(PixelCanvas c)
    {
        int x0 = c.Width, y0 = c.Height, x1 = -1, y1 = -1;
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
                if (c.Get(x, y).A > 0) { x0 = Math.Min(x0, x); x1 = Math.Max(x1, x); y0 = Math.Min(y0, y); y1 = Math.Max(y1, y); }
        if (x1 < 0) return null;
        int w = x1 - x0 + 1, h = y1 - y0 + 1;
        // (a face as wide as a hall's would not fit the sheet at four to one: it is made twice as fine, or left)
        int doublings = w * 4 + 2 <= ArtSheet.Width ? 2 : w * 2 + 2 <= ArtSheet.Width ? 1 : 0;
        var from = new PixelCanvas(w, h);
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) from.SetRaw(x, y, c.Get(x0 + x, y0 + y));
        for (int i = 0; i < doublings; i++) from = Doubled(from);
        // An empty texel beside a full one takes its colour, or the blend between them is a dark rim
        var to = new PixelCanvas(from.Width, from.Height);
        for (int y = 0; y < from.Height; y++)
            for (int x = 0; x < from.Width; x++)
            {
                var at = from.Get(x, y);
                if (at.A == 0)
                    foreach (var (dx, dy) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
                    {
                        int px = Math.Clamp(x + dx, 0, from.Width - 1), py = Math.Clamp(y + dy, 0, from.Height - 1);
                        var by = from.Get(px, py);
                        if (by.A > 0) { at = new Color(by.R, by.G, by.B, (byte)0); break; }
                    }
                to.SetRaw(x, y, at);
            }
        return (to, x0, y0, w, h);
    }

    private static PixelCanvas Doubled(PixelCanvas c)
    {
        var to = new PixelCanvas(c.Width * 2, c.Height * 2);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                var p = c.Get(x, y);
                Color a = c.Get(x, Math.Max(0, y - 1)), b = c.Get(Math.Min(c.Width - 1, x + 1), y), l = c.Get(Math.Max(0, x - 1), y), d = c.Get(x, Math.Min(c.Height - 1, y + 1));
                static bool Same(Color s, Color t) => s.R == t.R && s.G == t.G && s.B == t.B && s.A == t.A;
                bool la = Same(l, a), ab = Same(a, b), bd = Same(b, d), dl = Same(d, l);
                to.SetRaw(x * 2, y * 2, la && !ab && !dl ? a : p);
                to.SetRaw(x * 2 + 1, y * 2, ab && !la && !bd ? b : p);
                to.SetRaw(x * 2, y * 2 + 1, dl && !la && !bd ? l : p);
                to.SetRaw(x * 2 + 1, y * 2 + 1, bd && !ab && !dl ? d : p);
            }
        return to;
    }

    /// <summary>Something opaque of the sheet, for a face nobody sees the picture of (a shadow's).</summary>
    public static Art Solid(ArtSheet sheet) => sheet.Paint("fine.solid", 4, 4, c => c.Rect(0, 0, 4, 4, new Color(200, 200, 200, 255)));

    /// <summary>The façade over a rectangle, its corners named as seen from its front; <paramref name="top"/> is how many of the canvas's rows stand above the rectangle (a gable's).</summary>
    public static void Quad(KitBuilder kit, FineFace face, Vector3 bottomLeft, Vector3 bottomRight, Vector3 topLeft, int top)
    {
        float rows = face.Height - top;
        if (rows <= 0f) return;
        new FineFacade(kit, face, bottomLeft, (bottomRight - bottomLeft) / face.Width, (topLeft - bottomLeft) / rows).Build(top);
    }

    /// <summary>The gable over it: the triangle's foot from left to right as seen from outside, and its top. Its rows are the canvas's above <paramref name="eave"/>.</summary>
    public static void Gable(KitBuilder kit, FineFace face, Vector3 left, Vector3 right, Vector3 apex, int eave)
    {
        var ex = (right - left) / face.Width;
        float texel = ex.Length();
        var up = apex - (left + right) / 2f;
        var ey = Vector3.Normalize(up) * texel;
        // The canvas's foot lies under the gable's by the wall's height, so the courses run on
        new FineFacade(kit, face, left - ey * (face.Height - eave), ex, ey).BuildGable(eave, up.Length() / texel);
    }

    // ------------------------------------------------------------------ the plane

    /// <summary>A point of the façade: right from its left, down from its canvas's top, and out of the wall.</summary>
    private Vector3 P(float x, float y, float o) => foot + ex * x + ey * (h - y) + n * (o * ex.Length());

    private static Color Shade(float f) { byte v = (byte)Math.Clamp(f * 255f, 0f, 255f); return new Color(v, v, v, (byte)255); }

    /// <summary>A quad square to the wall or to one of its ways, all of <paramref name="art"/> on it: corners from the bottom left as seen from its front.</summary>
    private void Face(MeshBuilder into, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Art art, float bottom = 1f, float top = 1f) =>
        into.Quad(a, b, c, d, new(art.X, art.Y + art.Height), new(art.X + art.Width, art.Y + art.Height), new(art.X + art.Width, art.Y), new(art.X, art.Y),
            Shade(bottom), Shade(top), Vector3.Normalize(Vector3.Cross(b - a, d - a)));

    /// <summary>One colour with a little of a surface to it.</summary>
    private Art Plain(Color c) => kit.Sheet.Paint($"fine.plain.{c.R}.{c.G}.{c.B}.{c.A}", 16, 16, canvas =>
    {
        for (int y = 0; y < 16; y++)
            for (int x = 0; x < 16; x++)
            {
                float f = 0.97f + 0.05f * ((Core.SplitMix.Mix(5, (uint)x, (uint)y) & 255) / 255f) + (y < 2 ? 0.05f : y > 13 ? -0.06f : 0f);
                canvas.SetRaw(x, y, new Color((byte)Math.Clamp(c.R * f, 0, 255), (byte)Math.Clamp(c.G * f, 0, 255), (byte)Math.Clamp(c.B * f, 0, 255), c.A));
            }
    });

    /// <summary>A box standing on the wall from <paramref name="o0"/> to <paramref name="o1"/> out of it: its front, and its four sides where asked.</summary>
    private void Box(float x0, float x1, float y0, float y1, float o0, float o1, Art art, bool ends = true, bool lids = true, MeshBuilder? into = null)
    {
        var m = into ?? kit.Detail;
        Face(m, P(x0, y1, o1), P(x1, y1, o1), P(x1, y0, o1), P(x0, y0, o1), art);
        if (ends)
        {
            Face(m, P(x0, y1, o0), P(x0, y1, o1), P(x0, y0, o1), P(x0, y0, o0), art);
            Face(m, P(x1, y1, o1), P(x1, y1, o0), P(x1, y0, o0), P(x1, y0, o1), art);
        }
        if (!lids) return;
        Face(m, P(x0, y0, o1), P(x1, y0, o1), P(x1, y0, o0), P(x0, y0, o0), art);
        Face(m, P(x0, y1, o0), P(x1, y1, o0), P(x1, y1, o1), P(x0, y1, o1), art, 0.8f, 0.8f);
    }

    // ------------------------------------------------------------------ the whole

    private readonly record struct Hole(float X0, float X1, float Y0, float Y1, float Deep);

    private List<Hole> HolesOf(int top)
    {
        var holes = new List<Hole>();
        foreach (var p in face.Pieces)
        {
            if (p.Y < top) continue;
            float deep = p.Kind switch
            {
                ReliefKind.Window or ReliefKind.Sash or ReliefKind.Shop or ReliefKind.Arched or ReliefKind.Slit => Recess,
                ReliefKind.Ribbon => 1.6f,
                ReliefKind.WoodDoor or ReliefKind.DoubleDoor or ReliefKind.GlassDoor => DoorRecess,
                _ => 0f
            };
            if (deep > 0f) holes.Add(new Hole(MathF.Max(0.2f, p.X), MathF.Min(w - 0.2f, p.X + p.W), p.Y, MathF.Min(h, p.Y + p.H), deep));
        }
        return holes;
    }

    private void Build(int top)
    {
        bool walled = face.Pieces.Any(p => p.Kind == ReliefKind.Wall);
        var holes = walled ? HolesOf(top) : new List<Hole>();
        foreach (var p in face.Pieces)
        {
            if (p.Kind == ReliefKind.Wall) { Wall(p, top, holes); continue; }
            if (p.Y + p.H <= top) continue;
            Piece(p, holes, top, walled);
        }
        if (face.Painted is { } art && face.PaintedY + face.PaintedH > top)
        {
            // What is only painted is a board of its own, so far out that a cornice or a course never stands before it
            float o = 2.2f, x0 = face.PaintedX, x1 = x0 + face.PaintedW, y0 = face.PaintedY, y1 = y0 + face.PaintedH;
            if (!walled) o = 0f;
            Face(kit.Solid, P(x0, y1, o), P(x1, y1, o), P(x1, y0, o), P(x0, y0, o), art);
            if (o <= 0f) return;
            Art Strip(int x, int y, int sw, int sh) => new(art.X + x, art.Y + y, sw, sh);
            Face(kit.Solid, P(x0, y1, 0), P(x0, y1, o), P(x0, y0, o), P(x0, y0, 0), Strip(0, 0, 1, art.Height), 0.85f, 0.85f);
            Face(kit.Solid, P(x1, y1, o), P(x1, y1, 0), P(x1, y0, 0), P(x1, y0, o), Strip(art.Width - 1, 0, 1, art.Height), 0.85f, 0.85f);
            Face(kit.Solid, P(x0, y0, o), P(x1, y0, o), P(x1, y0, 0), P(x0, y0, 0), Strip(0, 0, art.Width, 1));
            Face(kit.Solid, P(x0, y1, 0), P(x1, y1, 0), P(x1, y1, o), P(x0, y1, o), Strip(0, art.Height - 1, art.Width, 1), 0.75f, 0.75f);
        }
    }

    /// <summary>The shade of a wall at a row: darker in the splash at its foot and under its eave.</summary>
    private float WallShade(float y, float top) =>
        MathF.Min(0.84f + 0.16f * Math.Clamp((h - y) / 16f, 0f, 1f), 0.76f + 0.24f * Math.Clamp((y - top) / 15f, 0f, 1f));

    private void Wall(ReliefPiece p, int top, List<Hole> holes)
    {
        var into = kit.FineWalls!(p.Wall, p.Colour.A == 0 ? null : p.Colour);
        float y0 = MathF.Max(p.Y, top), y1 = p.Y + p.H, x0 = p.X, x1 = p.X + p.W;
        if (y1 <= y0) return;
        const float covers = BuildingArt.FineCovers;
        void Patch(float ax, float bx, float ay, float by, float o = 0f, float dim = 1f)
        {
            Vector2 T(float x, float y) => new((x + seed * 8 % 64) / covers, -(h - y) / covers);
            into.Quad(P(ax, by, o), P(bx, by, o), P(bx, ay, o), P(ax, ay, o), T(ax, by), T(bx, by), T(bx, ay), T(ax, ay),
                Shade(WallShade(by, top) * dim), Shade(WallShade(ay, top) * dim), n);
        }
        // In strips between the rows where an opening begins or ends or the shade turns, each strip in the lengths between its openings
        var rows = new SortedSet<float> { y0, y1 };
        foreach (float r in holes.SelectMany(o => new[] { o.Y0, o.Y1 }).Append(top + 15f).Append(h - 16f)) if (r > y0 && r < y1) rows.Add(r);
        float from = y0;
        foreach (float to in rows.Skip(1))
        {
            float at = x0, mid = (from + to) / 2f;
            foreach (var hole in holes.Where(o => o.Y0 < mid && o.Y1 > mid).OrderBy(o => o.X0))
            {
                if (hole.X0 > at) Patch(at, MathF.Min(hole.X0, x1), from, to);
                at = MathF.Max(at, hole.X1);
            }
            if (at < x1) Patch(at, x1, from, to);
            from = to;
        }
        // Behind it all the same wall again, dark, so that no seam between two strips shows the day through the house
        if (holes.Count > 0) Patch(x0, x1, y0, y1, -DoorRecess - 0.6f, 0.45f);
        foreach (var hole in holes)
        {
            float hy1 = MathF.Min(hole.Y1, y1 + BuildingArt.BaseHeight);
            var stone = Plain(Mixed(BuildingArt.TrimOf(p.Wall).Base, 0.94f));
            var m = kit.Solid;
            Face(m, P(hole.X0, hy1, 0), P(hole.X0, hy1, -hole.Deep), P(hole.X0, hole.Y0, -hole.Deep), P(hole.X0, hole.Y0, 0), stone, 0.9f, 0.7f);
            Face(m, P(hole.X1, hy1, -hole.Deep), P(hole.X1, hy1, 0), P(hole.X1, hole.Y0, 0), P(hole.X1, hole.Y0, -hole.Deep), stone, 0.9f, 0.7f);
            Face(m, P(hole.X0, hole.Y0, -hole.Deep), P(hole.X1, hole.Y0, -hole.Deep), P(hole.X1, hole.Y0, 0), P(hole.X0, hole.Y0, 0), stone, 0.6f, 0.6f);
            Face(m, P(hole.X0, hy1, 0), P(hole.X1, hy1, 0), P(hole.X1, hy1, -hole.Deep), P(hole.X0, hy1, -hole.Deep), stone, 0.95f, 0.8f);
        }
        if (p.Wall == WallKind.HalfTimber) Timbers(x0, x1, y0, y1, holes, _ => y0);
        else if (p.W >= 56 && y1 - y0 >= 40 && p.Wall is WallKind.Brick or WallKind.Plaster or WallKind.Stucco or WallKind.Render or WallKind.Ornate or WallKind.Painted or WallKind.PaleStone or WallKind.Stone)
            Quoins(p.Wall, x0, x1, y0, y1, holes);
    }

    private static Color Mixed(Color c, float f) => new((byte)Math.Clamp(c.R * f, 0, 255), (byte)Math.Clamp(c.G * f, 0, 255), (byte)Math.Clamp(c.B * f, 0, 255), (byte)255);

    /// <summary>Dressed stones up both corners, long and short in turn.</summary>
    private void Quoins(WallKind wall, float x0, float x1, float y0, float y1, List<Hole> holes)
    {
        var tone = BuildingArt.TrimOf(wall);
        var (a, b) = (Plain(tone.Base), Plain(Mixed(tone.Base, 0.92f)));
        const float tall = 8f, proud = 0.8f;
        int i = 0;
        for (float y = y1; y - tall >= y0 - 0.01f; y -= tall, i++)
        {
            float reach = i % 2 == 0 ? 8f : 5f;
            var art = i % 3 == 1 ? b : a;
            bool Clear(float from, float to) => !holes.Any(o => o.X0 - 3f < to && o.X1 + 3f > from && o.Y0 < y && o.Y1 > y - tall);
            if (Clear(x0, x0 + reach)) Box(x0 - proud, x0 + reach, y - tall + 0.35f, y - 0.35f, 0f, proud, art);
            if (Clear(x1 - reach, x1)) Box(x1 - reach, x1 + proud, y - tall + 0.35f, y - 0.35f, 0f, proud, art);
        }
    }

    /// <summary>A half-timbered wall's beams: posts, the rail of every storey and a brace in each corner, let go at the openings.</summary>
    private void Timbers(float x0, float x1, float y0, float y1, List<Hole> holes, Func<float, float> topAt)
    {
        var art = Plain(BuildingArt.BeamTone.Base);
        for (float x = 0f; x + 3f <= x1 + 0.1f; x += 16f)
        {
            float px = x == 0f ? x0 : x - BuildingArt.Inset, at = MathF.Max(y0, topAt(px + 1.5f));
            foreach (var o in holes.Where(o => o.X0 - 1f < px + 3f && o.X1 + 1f > px).OrderBy(o => o.Y0))
            {
                if (o.Y0 - 1f > at) Box(px, px + 3f, at, o.Y0 - 1f, 0f, 1f, art, lids: false);
                at = MathF.Max(at, o.Y1 + 2f);
            }
            if (at < y1) Box(px, px + 3f, at, y1, 0f, 1f, art, lids: false);
        }
        for (float up = 24f; h - up - 3f > y0; up += BuildingArt.UpperStorey)
        {
            float ry = h - up - 3f;
            if (ry + 3f > y1) continue;
            float at = x0;
            foreach (var o in holes.Where(o => o.Y0 - 1f < ry + 3f && o.Y1 + 1f > ry).OrderBy(o => o.X0))
            {
                if (o.X0 - 1f > at) Box(at, o.X0 - 1f, ry, ry + 3f, 0f, 1.25f, art, ends: false);
                at = MathF.Max(at, o.X1 + 1f);
            }
            if (at < x1 && topAt(at) < ry) Box(at, x1, ry, ry + 3f, 0f, 1.25f, art, ends: false);
        }
    }

    private void BuildGable(int eave, float rise)
    {
        foreach (var p in face.Pieces)
        {
            if (p.Kind == ReliefKind.Wall)
            {
                var into = kit.FineWalls!(p.Wall, p.Colour.A == 0 ? null : p.Colour);
                const float covers = BuildingArt.FineCovers;
                Vector2 T(float x, float y) => new((x + seed * 8 % 64) / covers, -(h - y) / covers);
                float apex = eave - rise;
                into.Tri(P(0, eave, 0), P(w, eave, 0), P(w / 2f, apex, 0), T(0, eave), T(w, eave), T(w / 2f, apex), n, n, n, Shade(1f), Shade(1f), Shade(0.72f));
                if (p.Wall == WallKind.HalfTimber)
                {
                    var art = Plain(BuildingArt.BeamTone.Base);
                    for (float x = 16f - BuildingArt.Inset; x + 3f < w; x += 16f)
                    {
                        float near = MathF.Min(x, w - x - 3f), y = eave - rise * near / (w / 2f);
                        if (eave - y > 3f) Box(x, x + 3f, y, eave, 0f, 1f, art, lids: false);
                    }
                    Box(0, w, eave - 3f, eave, 0f, 1.25f, art, ends: false);
                }
            }
            else if (p.Kind == ReliefKind.Attic && p.Y < eave) Round(p);
        }
    }

    // ------------------------------------------------------------------ the pieces

    private Art Pane(float pw, float ph, byte light, bool curtains) =>
        kit.Sheet.Paint($"fine.glass.{(int)pw}x{(int)ph}.{light}.{curtains}.{seed % 3}", (int)(pw * 4), (int)(ph * 4), c =>
        {
            var g = BuildingArt.FineGlass(c.Width, c.Height, light, curtains, seed % 3 * 5 + 1);
            for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, g.Get(x, y));
        });

    private void Set(float x0, float x1, float y0, float y1, float o, Art art) => Face(kit.Solid, P(x0, y1, o), P(x1, y1, o), P(x1, y0, o), P(x0, y0, o), art);

    /// <summary>A frame of bars round an opening's glass and the bars across it, at shares of its width and height.</summary>
    private void Frame(float x0, float x1, float y0, float y1, float o, float bar, Art art, float[] across, float[] up)
    {
        float front = o + 1.3f;
        Box(x0, x0 + bar, y0, y1, o, front, art, lids: false);
        Box(x1 - bar, x1, y0, y1, o, front, art, lids: false);
        Box(x0, x1, y0, y0 + bar, o, front, art, ends: false);
        Box(x0, x1, y1 - bar, y1, o, front, art, ends: false);
        foreach (float f in across) { float x = x0 + (x1 - x0) * f; Box(x - bar * 0.4f, x + bar * 0.4f, y0, y1, o, front - 0.3f, art, lids: false); }
        foreach (float f in up) { float y = y0 + (y1 - y0) * f; Box(x0, x1, y - bar * 0.4f, y + bar * 0.4f, o, front - 0.3f, art, ends: false); }
    }

    private static readonly float[] Half = { 0.5f }, Third = { 0.36f }, Thirds = { 1f / 3f, 2f / 3f }, None = Array.Empty<float>();

    private void Piece(ReliefPiece p, List<Hole> holes, int top, bool walled)
    {
        float x0 = p.X, x1 = p.X + p.W, y0 = p.Y, y1 = p.Y + p.H;
        // With no wall of the kit's to cut (a painted church), an opening stands on the picture instead of in it
        float back = walled ? -Recess : 0.2f;
        var frame = Plain(BuildingArt.FrameTone.Base);
        var steel = Plain(BuildingArt.SteelTone.Base);
        var iron = Plain(BuildingArt.IronTone.Base);
        var wall = face.Pieces.FirstOrDefault(o => o.Kind == ReliefKind.Wall);
        var trim = Plain(BuildingArt.TrimOf(wall.H > 0 ? wall.Wall : p.Wall).Base);
        switch (p.Kind)
        {
            case ReliefKind.Window:
                Set(x0, x1, y0, y1, back, Pane(p.W, p.H, p.Light, true));
                Frame(x0, x1, y0, y1, back, 1.6f, frame, Half, Third);
                if (p.Rich)
                {
                    Box(x0 - 2.4f, x0, y0, y1, 0f, 0.9f, trim, lids: false);
                    Box(x1, x1 + 2.4f, y0, y1, 0f, 0.9f, trim, lids: false);
                }
                Box(x0 - (p.Rich ? 3.4f : 1.5f), x1 + (p.Rich ? 3.4f : 1.5f), y0 - 3f, y0, 0f, 1.6f, trim);
                break;
            case ReliefKind.Sash:
                Set(x0, x1, y0, y1, back, Pane(p.W, p.H, p.Light, true));
                Frame(x0, x1, y0, y1, back, 1.5f, frame, None, Half);
                Box(x0 - 2f, x0, y0, y1, 0f, 0.9f, trim, lids: false);
                Box(x1, x1 + 2f, y0, y1, 0f, 0.9f, trim, lids: false);
                Box(x0 - 3f, x1 + 3f, y0 - 3f, y0, 0f, 1.4f, trim);
                Box(x0 - 3.8f, x1 + 3.8f, y0 - 4.2f, y0 - 3f, 0f, 2.4f, trim);
                break;
            case ReliefKind.Shop:
                Set(x0, x1, y0, y1, back, Pane(p.W, p.H, p.Light, false));
                Frame(x0, x1, y0, y1, back, 1.6f, frame, Half, None);
                Box(x0 - 2f, x0, y0 - 2.5f, y1, 0f, 1.1f, trim, lids: false);
                Box(x1, x1 + 2f, y0 - 2.5f, y1, 0f, 1.1f, trim, lids: false);
                if ((kit.FineAwnings || p.Rich) && h - y1 < 26f && p.Light == ArtSheet.PublicLight) Awning(x0 - 2f, x1 + 2f, y0 - 2f);
                else Box(x0 - 2.6f, x1 + 2.6f, y0 - 2.5f, y0, 0f, 1.7f, trim);
                break;
            case ReliefKind.Ribbon:
            {
                float o = walled ? -1.6f : 0.2f;
                for (float x = x0; x < x1 - 0.5f; x += 16f) Set(x, MathF.Min(x1, x + 16f), y0, y1, o, Pane(16, p.H, p.Light, false));
                for (float x = x0; x < x1 + 0.5f; x += 16f) Box(MathF.Min(x, x1 - 1f) - 0.5f, MathF.Min(x, x1 - 1f) + 0.9f, y0, y1, o, 0.4f, steel, lids: false);
                Box(x0 - 1.5f, x1 + 1.5f, y0 - 1.8f, y0, 0f, 1.5f, steel);
                Box(x0 - 1.5f, x1 + 1.5f, y1, y1 + 1.8f, 0f, 1.8f, steel);
                break;
            }
            case ReliefKind.Arched: Arched(p, back, walled, frame, trim); break;
            case ReliefKind.Slit:
                Set(x0, x1, y0, y1, back, p.Colour.A > 0
                    ? Plain(new Color(p.Colour.R, p.Colour.G, p.Colour.B, p.Light)) : Pane(p.W, p.H, p.Light, false));
                Box(x0 - 1.5f, x0, y0, y1, 0f, 0.9f, trim, lids: false);
                Box(x1, x1 + 1.5f, y0, y1, 0f, 0.9f, trim, lids: false);
                Box(x0 - 2.2f, x1 + 2.2f, y0 - 2f, y0, 0f, 1.3f, trim);
                Box(x0 - 2.2f, x1 + 2.2f, y1, y1 + 1.6f, 0f, 1.8f, trim);
                break;
            case ReliefKind.Attic: Round(p); break;
            case ReliefKind.Sill: Box(x0 - 0.6f, x1 + 0.6f, y0, y0 + 1.9f, 0f, 2.6f, trim); break;
            case ReliefKind.Shutter:
            {
                // A leaf folded back against the wall, half as wide again as the field's four texels, away from its window
                bool left = face.Pieces.Any(o => o.Kind == ReliefKind.Window && o.X == p.X + p.W && o.Y == p.Y);
                float a = left ? x0 - 2f : x0, b = left ? x1 : x1 + 2f;
                var leaf = kit.Sheet.Paint($"fine.shutter.{p.Colour.R}.{p.Colour.G}.{p.Colour.B}", 24, 88, c =>
                {
                    var s = BuildingArt.FineShutter(24, 88, p.Colour);
                    for (int y = 0; y < 88; y++) for (int x = 0; x < 24; x++) c.SetRaw(x, y, s.Get(x, y));
                });
                Box(a, b, y0 - 0.5f, y1 + 0.5f, 0f, 1.1f, leaf);
                break;
            }
            case ReliefKind.FlowerBox: Flowers(x0, x1, y0); break;
            case ReliefKind.Balcony: Balcony(x0, x1, y0, y1, trim, iron); break;
            case ReliefKind.StoreyLine: Box(-1.2f, w + 1.2f, y0 - 0.4f, y1 + 0.4f, 0f, 1.25f, Plain(p.Colour)); break;
            case ReliefKind.Post: Box(x0 < 1f ? -0.95f : x0, x1 > w - 1f ? w + 0.95f : x1, MathF.Max(y0, top), y1, 0f, 1f, Plain(BuildingArt.TrimOf(p.Wall is WallKind.Plaster ? WallKind.Planks : p.Wall).Base), lids: false); break;
            case ReliefKind.Cornice:
                Box(-3.4f, w + 3.4f, y0, y0 + 2f, 0f, 3.5f, Plain(Mixed(p.Colour, 1.04f)));
                Box(-2.2f, w + 2.2f, y0 + 2f, y0 + 3.6f, 0f, 2.7f, Plain(p.Colour));
                Box(-2.4f, w + 2.4f, y1 - 1.6f, y1 + 0.4f, 0f, 2.9f, Plain(Mixed(p.Colour, 0.97f)));
                // Blocks under the crown
                if (!p.Rich)
                    for (float x = 5f; x < w - 5f; x += 9f) Box(x, x + 3f, y0 + 3.6f, y0 + 6.2f, 2.2f, 3.1f, Plain(p.Colour));
                break;
            case ReliefKind.Base: Foot(p, holes); break;
            case ReliefKind.WoodDoor: DoorIn(p, walled, trim, iron, 1, false); break;
            case ReliefKind.DoubleDoor: DoorIn(p, walled, trim, iron, 2, false); break;
            case ReliefKind.GlassDoor: DoorIn(p, walled, steel, steel, 2, true); break;
            case ReliefKind.Lantern:
                Box(x0 + 1.8f, x0 + 3.2f, y0 - 0.5f, y0 + 1f, 0f, 3.6f, iron);
                Box(x0 + 0.4f, x1 - 0.4f, y0 + 1f, y0 + 2.2f, 1.2f, 5.2f, iron);
                Box(x0 + 0.9f, x1 - 0.9f, y0 + 2.2f, y1 - 1f, 1.7f, 4.7f, Plain(new Color(255, 226, 150, (int)ArtSheet.PublicLight)));
                Box(x0 + 0.6f, x1 - 0.6f, y1 - 1f, y1, 1.4f, 5f, iron);
                break;
            case ReliefKind.Lettering:
            {
                var art = kit.Sheet.Paint($"fine.sign.{p.Text}.{p.H}.{p.Colour.R}.{p.Colour.G}.{p.Colour.B}", Math.Min(ArtSheet.Width - 2, p.W * 7), p.H * 7,
                    c => Lettering.Paint(c, p.Text!, new Color(255, 250, 236, (int)p.Light), p.Colour));
                float o = walled ? 3.1f : 0.5f;
                Face(kit.Solid, P(x0, y1, o), P(x1, y1, o), P(x1, y0, o), P(x0, y0, o), art);
                break;
            }
        }
    }

    /// <summary>The base course: a plinth of cut stone standing out of the wall, let go at the doors.</summary>
    private void Foot(ReliefPiece p, List<Hole> holes)
    {
        const float proud = 1.3f;
        bool dado = p.Wall == WallKind.Whitewash;
        var stone = p.Wall is WallKind.Panel or WallKind.Metal or WallKind.DarkPanel ? BuildingArt.GraniteTone : dado ? BuildingArt.DadoTone : BuildingArt.StoneTone;
        var cap = Plain(Mixed(stone.Base, 1.08f));
        var art = kit.Sheet.Paint($"fine.foot.{stone.Base.R}.{stone.Base.G}.{dado}", 128, 28, c =>
        {
            for (int y = 0; y < 28; y++)
                for (int x = 0; x < 128; x++)
                {
                    int block = x / 64, at = x % 64;
                    float f = 0.94f + 0.08f * ((Core.SplitMix.Mix(9, (uint)x, (uint)y) & 255) / 255f) - (block == 1 ? 0.05f : 0f);
                    if (!dado && (at < 2 || y > 25)) f *= 0.62f; else if (!dado && at < 4) f *= 1.12f;
                    c.SetRaw(x, y, Mixed(stone.Base, f));
                }
        });
        void Run(float a, float b)
        {
            for (float x = a; x < b - 0.05f; )
            {
                float to = MathF.Min(b, (MathF.Floor(x / 32f + 0.001f) + 1f) * 32f), u = x / 32f - MathF.Floor(x / 32f + 0.001f);
                var part = new Art(art.X + (int)(Math.Clamp(u, 0f, 1f) * 128f), art.Y, Math.Max(1, (int)((to - x) * 4f)), art.Height);
                Face(kit.Solid, P(x, p.Y + p.H, proud), P(to, p.Y + p.H, proud), P(to, p.Y, proud), P(x, p.Y, proud), part, 0.78f, 1f);
                x = to;
            }
            Face(kit.Solid, P(a, p.Y, proud), P(b, p.Y, proud), P(b, p.Y, 0), P(a, p.Y, 0), cap);
            Face(kit.Solid, P(a, p.Y + p.H, 0), P(a, p.Y + p.H, proud), P(a, p.Y, proud), P(a, p.Y, 0), cap, 0.8f);
            Face(kit.Solid, P(b, p.Y + p.H, proud), P(b, p.Y + p.H, 0), P(b, p.Y, 0), P(b, p.Y, proud), cap, 0.8f);
        }
        float at = p.X < 1 ? -proud + 0.05f : p.X, end = p.X + p.W > w - 1 ? w + proud - 0.05f : p.X + p.W;
        foreach (var o in holes.Where(o => o.Y1 > p.Y + 1f).OrderBy(o => o.X0))
        {
            if (o.X0 - 2.6f > at) Run(at, o.X0 - 2.6f);
            at = MathF.Max(at, o.X1 + 2.6f);
        }
        if (at < end) Run(at, end);
    }

    private void DoorIn(ReliefPiece p, bool walled, Art trim, Art metal, int leaves, bool glass)
    {
        float x0 = p.X, x1 = p.X + p.W, y0 = p.Y, y1 = p.Y + p.H, back = walled ? -DoorRecess : 0.3f, wide = (float)p.W / leaves;
        var tone = BuildingArt.DoorTone;
        for (int i = 0; i < leaves; i++)
        {
            float a = x0 + i * wide, b = a + wide;
            if (glass)
            {
                Set(a, b, y0, y1, back, Pane(wide, p.H, p.Light, false));
                Frame(a, b, y0, y1, back, 1.5f, metal, None, new[] { 0.80f });
            }
            else
            {
                byte light = p.Light;
                Set(a, b, y0, y1, back, kit.Sheet.Paint($"fine.leaf.{(int)wide}x{p.H}.{light}", (int)(wide * 4), p.H * 4, c =>
                {
                    var leaf = BuildingArt.FineLeaf(c.Width, c.Height, light, tone);
                    for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, leaf.Get(x, y));
                }));
            }
            // The handle, on the side where two leaves meet
            float hx = leaves == 2 && i == 1 ? a + 2.4f : b - 3.2f;
            Box(hx, hx + 0.9f, y0 + p.H * 0.52f, y0 + p.H * 0.52f + (glass ? 6f : 1.4f), back, back + 1.8f, Plain(glass ? BuildingArt.SteelTone.Dark : new Color(206, 170, 92, 255)));
        }
        Box(x0 - 2.6f, x0, y0, y1, 0f, 1.7f, trim, lids: false);
        Box(x1, x1 + 2.6f, y0, y1, 0f, 1.7f, trim, lids: false);
        Box(x0 - 3.4f, x1 + 3.4f, y0 - 3.2f, y0, 0f, 2.2f, trim);
        Box(x0 - 4.4f, x1 + 4.4f, y0 - 4.6f, y0 - 3.2f, 0f, 3.6f, trim);
    }

    private void Awning(float x0, float x1, float y)
    {
        var colour = kit.FineAccent;
        var cloth = kit.Sheet.Paint($"fine.awning.{colour.R}.{colour.G}.{colour.B}.{(int)(x1 - x0)}", (int)((x1 - x0) * 4), 64, c =>
        {
            var a = BuildingArt.FineAwning(c.Width, c.Height, colour);
            for (int yy = 0; yy < c.Height; yy++) for (int x = 0; x < c.Width; x++) c.SetRaw(x, yy, a.Get(x, yy));
        });
        const float reach = 13f, drop = 6.5f;
        var slope = new Art(cloth.X, cloth.Y, cloth.Width, 50);
        var hem = new Art(cloth.X, cloth.Y + 50, cloth.Width, 14);
        Face(kit.Detail, P(x0, y + drop, reach), P(x1, y + drop, reach), P(x1, y - 3f, 0.4f), P(x0, y - 3f, 0.4f), slope);
        Face(kit.Detail, P(x0, y + drop + 3.2f, reach), P(x1, y + drop + 3.2f, reach), P(x1, y + drop, reach), P(x0, y + drop, reach), hem);
        var side = Plain(Mixed(colour, 0.9f));
        foreach (float x in new[] { x0, x1 })
        {
            var m = new Vector2(side.X + 8, side.Y + 8);
            var way = Vector3.Normalize(ex) * (x == x0 ? -1f : 1f);
            kit.Detail.Tri(P(x, y - 3f, 0.4f), P(x, y + drop, reach), P(x, y + drop, 0.4f), m, m, m, way, way, way, Color.White, Color.White, Color.White);
        }
    }

    private void Balcony(float x0, float x1, float y0, float y1, Art slab, Art iron)
    {
        const float reach = 9f;
        Box(x0 - 2f, x1 + 2f, y1, y1 + 2f, 0f, reach + 1f, slab);
        Box(x0 + 2f, x0 + 4f, y1 + 2f, y1 + 5f, 0f, 5f, slab);
        Box(x1 - 4f, x1 - 2f, y1 + 2f, y1 + 5f, 0f, 5f, slab);
        float a = x0 - 1f, b = x1 + 1f, t = y0 - 3f;
        Box(a, b, t, t + 1f, reach - 1f, reach, iron);
        foreach (float x in new[] { a, b - 1f }) Box(x, x + 1f, t, t + 1f, 0f, reach - 1f, iron, ends: true);
        for (float x = a; x <= b - 0.5f; x += (b - a - 0.7f) / 8f) Box(x, x + 0.7f, t + 1f, y1, reach - 0.9f, reach - 0.2f, iron, lids: false);
        for (float o = 2f; o < reach - 2f; o += 2.6f)
            foreach (float x in new[] { a, b - 0.7f }) Box(x, x + 0.7f, t + 1f, y1, o, o + 0.7f, iron, lids: false);
    }

    /// <summary>A window's box of flowers: the wood, and a row of leafy clumps with blossoms on them.</summary>
    private void Flowers(float x0, float x1, float y0)
    {
        Box(x0, x1, y0, y0 + 4.6f, 0.4f, 5f, Plain(BuildingArt.DoorTone.Base));
        Color[] blossoms = { new(222, 62, 78, 255), new(250, 246, 240, 255), new(244, 190, 60, 255), new(214, 96, 168, 255) };
        int count = Math.Max(3, (int)((x1 - x0) / 3.2f));
        for (int i = 0; i < count; i++)
        {
            uint r = Core.SplitMix.Mix((uint)seed, (uint)i, (uint)x0);
            float x = x0 + (i + 0.5f) * (x1 - x0) / count, tall = 1.7f + (r & 7) * 0.12f, o = 2.6f + (r >> 3 & 3) * 0.3f;
            Clump(x, y0 - 0.7f, o, 2.2f, tall, Plain((r >> 5 & 1) == 0 ? new Color(84, 132, 62, 255) : new Color(64, 112, 58, 255)));
            Clump(x + ((r >> 6 & 3) - 1.5f) * 0.6f, y0 - 1.9f - tall * 0.4f, o + 0.9f, 0.95f, 0.85f, Plain(blossoms[(int)((r >> 8) % 4)]));
        }
    }

    /// <summary>Eight facets round a middle: a clump of leaves, a blossom.</summary>
    private void Clump(float x, float y, float o, float wide, float tall, Art art)
    {
        var at = new Vector2(art.X + 8, art.Y + 8);
        Vector3 mid = P(x, y, o), u = P(x, y - tall, o), d = P(x, y + tall, o);
        Vector3[] ring = { P(x + wide, y, o), P(x, y, o + wide), P(x - wide, y, o), P(x, y, o - wide * 0.8f) };
        for (int i = 0; i < 4; i++)
        {
            Vector3 a = ring[i], b = ring[(i + 1) % 4];
            Vector3 N(Vector3 p) => Vector3.Normalize(p - mid);
            kit.Detail.Tri(a, b, u, at, at, at, N(a), N(b), N(u), Shade(0.9f), Shade(0.9f), Color.White);
            kit.Detail.Tri(b, a, d, at, at, at, N(b), N(a), N(d), Shade(0.9f), Shade(0.9f), Shade(0.6f));
        }
    }

    /// <summary>An arch's points from its left spring over its crown to its right.</summary>
    private static IEnumerable<Vector2> Arc(float cx, float cy, float rx, float ry, int steps)
    {
        for (int i = 0; i <= steps; i++)
        {
            float a = MathF.PI * i / steps;
            yield return new Vector2(cx - MathF.Cos(a) * rx, cy - MathF.Sin(a) * ry);
        }
    }

    /// <summary>A round-headed window: the glass in a square opening whose corners the stone of the arch fills.</summary>
    private void Arched(ReliefPiece p, float back, bool walled, Art frame, Art trim)
    {
        float x0 = p.X, x1 = p.X + p.W, y0 = p.Y, y1 = p.Y + p.H, rx = p.W / 2f - 2.2f, cx = (x0 + x1) / 2f, spring = y0 + 2.4f + rx, o = 1f;
        Set(x0, x1, y0, y1, back, Pane(p.W, p.H, p.Light, false));
        var m = new Vector2(trim.X + 8, trim.Y + 8);
        var arc = Arc(cx, spring, rx, rx, 10).ToList();
        void Flat(Vector2 a, Vector2 b, Vector2 c, Vector2 d, float at) =>
            kit.Solid.Quad(P(a.X, a.Y, at), P(b.X, b.Y, at), P(c.X, c.Y, at), P(d.X, d.Y, at), m, m, m, m, Color.White, n);
        for (int i = 0; i < 10; i++)
        {
            Vector2 a = arc[i], b = arc[i + 1];
            Flat(a, b, new(b.X, y0 - 1f), new(a.X, y0 - 1f), o);
            var inward = Vector3.Normalize(P(cx, spring, 0) - P((a.X + b.X) / 2f, (a.Y + b.Y) / 2f, 0));
            kit.Solid.Quad(P(a.X, a.Y, o), P(b.X, b.Y, o), P(b.X, b.Y, back), P(a.X, a.Y, back), m, m, m, m, Shade(0.85f), Shade(0.7f), inward);
        }
        // The jambs from the arch's spring to the sill, and the frame's two bars
        Box(x0 - 0.6f, cx - rx, y0 - 1f, y1, back, o, trim, into: kit.Solid);
        Box(cx + rx, x1 + 0.6f, y0 - 1f, y1, back, o, trim, into: kit.Solid);
        Box(cx - 2f, cx + 2f, y0 - 2.6f, y0 + 2.6f, o, o + 0.9f, trim);
        Box(cx - 0.6f, cx + 0.6f, spring - rx, y1, back, back + 1.1f, frame, lids: false);
        Box(cx - rx, cx + rx, spring - 0.6f, spring + 0.6f, back, back + 1.1f, frame, ends: false);
    }

    /// <summary>A gable's round window: glass in a ring of stone.</summary>
    private void Round(ReliefPiece p)
    {
        float cx = p.X + p.W / 2f, cy = p.Y + p.H / 2f, r = p.W / 2f, inner = r - 1.5f;
        var glass = Pane(p.W, p.H, p.Light, false);
        var trim = Plain(BuildingArt.FrameTone.Base);
        var m = new Vector2(trim.X + 8, trim.Y + 8);
        const int sides = 14;
        for (int i = 0; i < sides; i++)
        {
            float a = i * MathF.Tau / sides, b = (i + 1) * MathF.Tau / sides;
            Vector2 A = new(MathF.Cos(a), MathF.Sin(a)), B = new(MathF.Cos(b), MathF.Sin(b));
            Vector2 G(Vector2 v) => new(glass.X + (0.5f + v.X * 0.46f) * glass.Width, glass.Y + (0.5f - v.Y * 0.46f) * glass.Height);
            Vector3 At(Vector2 v, float q, float o) => P(cx + v.X * q, cy - v.Y * q, o);
            kit.Solid.Tri(At(Vector2.Zero, 0, 0.3f), At(A, inner, 0.3f), At(B, inner, 0.3f), G(Vector2.Zero), G(A), G(B), n, n, n, Color.White, Color.White, Color.White);
            kit.Solid.Quad(At(A, inner, 1.4f), At(A, r, 1.4f), At(B, r, 1.4f), At(B, inner, 1.4f), m, m, m, m, Color.White, n);
            var outward = Vector3.Normalize(At(A + B, 1f, 0) - At(Vector2.Zero, 0, 0));
            kit.Solid.Quad(At(A, r, 0), At(B, r, 0), At(B, r, 1.4f), At(A, r, 1.4f), m, m, m, m, Color.White, outward);
            kit.Solid.Quad(At(A, inner, 1.4f), At(B, inner, 1.4f), At(B, inner, 0.3f), At(A, inner, 0.3f), m, m, m, m, Shade(0.8f), -outward);
        }
        Box(cx - 0.5f, cx + 0.5f, cy - inner, cy + inner, 0.3f, 1.1f, trim, lids: false);
        Box(cx - inner, cx + inner, cy - 0.5f, cy + 0.5f, 0.3f, 1.1f, trim, ends: false);
    }
}
