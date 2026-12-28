using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The buildings every town has (style guide, "Open world", "Centers, Gyms and stadiums"): a Pokémon Center under one red
/// shell with the ball over its door, a Gym with its portal, its medallion and its town's colours, and Galar's stadiums,
/// bowls of brick and glass under a white ring. Each fills its box to the edge, since the box is what one walks into, and
/// has its door where the map's is. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    private static bool IsStadium(OpenBuilding b) => b.Kind == BuildingKind.Hall && b.Sign != null && b.Sign.EndsWith("STADIUM", StringComparison.Ordinal);

    /// <summary>Whether a building is one of those modelled whole rather than laid out by the kit.</summary>
    public static bool IsCivic(OpenBuilding b) => b.Kind is BuildingKind.PokemonCenter or BuildingKind.Gym || IsStadium(b) || IsLeague(b);

    /// <summary>Builds one in its own frame: its box's middle on the floor, its front toward +z, metres; <paramref name="drop"/> is how far under its floor the lowest land lies.</summary>
    public static MeshBuilder BuildCivic(OpenBuilding b, OpenBuildingPlan plan, KitBuilder kit, float width, float depth, float height, float drop,
        Func<WallKind, Color?, MeshBuilder> walls, Func<Color, MeshBuilder> roofs, MeshBuilder lights)
    {
        var mason = new Mason(kit, width, depth, height) { Walls = walls, Roofs = roofs, Lights = lights, Drop = MathF.Max(0f, drop) + 0.4f, DoorX = Math.Clamp(plan.DoorAt, -width / 2f + 2.2f, width / 2f - 2.2f) };
        bool wooden = b.Town == Architecture.Wooden;
        if (b.Kind == BuildingKind.PokemonCenter) mason.PokemonCenter(b.Town);
        else if (b.Kind == BuildingKind.Gym) mason.Gym(TownsColour(b.Name), b.Town, b.Sign ?? "GYM");
        else if (IsLeague(b)) mason.League(b.Sign!);
        else mason.Stadium(TownsColour(b.Name), b.Sign!);
        return mason.Mesh;
    }

    /// <summary>The colour a town's Gym flies: its Leader's type's.</summary>
    private static Color TownsColour(string? name)
    {
        foreach (var (town, colour) in new[]
        {
            ("Cortondo", Hue(150, 176, 44)), ("Artazon", Hue(74, 156, 72)), ("Levincia", Hue(232, 186, 40)), ("Cascarrafa", Hue(48, 122, 200)),
            ("Medali", Hue(196, 142, 96)), ("Montenevera", Hue(112, 84, 160)), ("Alfornada", Hue(214, 92, 142)), ("Glaseado", Hue(96, 184, 214)),
            ("Turffield", Hue(78, 158, 70)), ("Hulbury", Hue(44, 120, 196)), ("Motostoke", Hue(212, 84, 44)), ("Stow", Hue(190, 98, 48)),
            ("Ballonlea", Hue(216, 104, 168)), ("Circhester", Hue(104, 178, 208)), ("Hammerlocke", Hue(58, 82, 158)), ("Wyndon", Hue(126, 62, 148)),
            ("Brumari", Hue(70, 128, 96)), ("Chipeana", Hue(200, 120, 50)), ("Pescărușa", Hue(52, 134, 178)), ("Plăureni", Hue(58, 150, 148)),
            ("Șindrilești", Hue(160, 78, 62)), ("Voioasa", Hue(150, 60, 92)),
        })
            if (name != null && name.Contains(town, StringComparison.Ordinal)) return colour;
        return Hue(176, 66, 58);
    }

    private sealed partial class Mason
    {
        public Func<WallKind, Color?, MeshBuilder>? Walls { get; init; }
        public Func<Color, MeshBuilder>? Roofs { get; init; }
        public MeshBuilder? Lights { get; init; }
        public float Drop { get; init; }
        public float DoorX { get; init; }

        // ---------------------------------------------------------------- outlines

        /// <summary>A point of a building's outline from above: where it is, the way out of it, and how far along it.</summary>
        private readonly record struct Rim(Vector2 P, Vector2 N, float S);

        /// <summary>A rectangle with round corners about (0, <paramref name="mz"/>), grown by <paramref name="grow"/>: as seen from outside it runs left to right, from the front's left end round.</summary>
        private static Rim[] Outline(float hw, float hd, float r, float grow, float mz = 0f, int arc = 8)
        {
            hw += grow; hd += grow; r = MathF.Max(0.02f, r + grow);
            r = MathF.Min(r, MathF.Min(hw, hd));
            var points = new List<Rim>();
            float s = 0f; Vector2? last = null;
            void Put(Vector2 p, Vector2 n) { if (last is { } l) s += Vector2.Distance(l, p); last = p; points.Add(new(p, n, s)); }
            var corners = new[] { new Vector2(hw - r, hd - r), new Vector2(hw - r, -hd + r), new Vector2(-hw + r, -hd + r), new Vector2(-hw + r, hd - r) };
            Put(new(-hw + r, hd + mz), Vector2.UnitY);
            for (int c = 0; c < 4; c++)
                for (int i = 0; i <= arc; i++)
                {
                    float a = (c + (float)i / arc) * MathF.PI / 2f;
                    var n = new Vector2(MathF.Sin(a), MathF.Cos(a));
                    Put(corners[c] + n * r + new Vector2(0, mz), n);
                }
            return points.ToArray();
        }

        private static Color Dim(float f) { byte v = (byte)Math.Clamp(f * 255f, 0f, 255f); return new(v, v, v, (byte)255); }
        private static Color Dim(Color c, float f) => new((byte)Math.Clamp(c.R * f, 0f, 255f), (byte)Math.Clamp(c.G * f, 0f, 255f), (byte)Math.Clamp(c.B * f, 0f, 255f), (byte)255);
        private static Vector3 Up(Vector2 p, float y) => new(p.X, y, p.Y);

        /// <summary>A skin between two outlines of one kind: a wall, a lip or a roof. With no art its material repeats every three metres.</summary>
        private void Skin(Rim[] low, float y0, Rim[] high, float y1, MeshBuilder into, Art? art, Color t0, Color t1, float lean0, float lean1)
        {
            float run = 0f;
            for (int i = 0; i + 1 < low.Length; i++)
            {
                Rim a = low[i], b = low[i + 1], c = high[i + 1], e = high[i];
                if (Vector2.DistanceSquared(a.P, b.P) < 1e-8f && Vector2.DistanceSquared(c.P, e.P) < 1e-8f) continue;
                static Vector3 N(Vector2 n, float lean) => Vector3.Normalize(new Vector3(n.X * MathF.Cos(lean), MathF.Sin(lean), n.Y * MathF.Cos(lean)));
                Vector2 ta, tb, tc, te;
                if (art is { } k) (ta, tb, tc, te) = (new(k.X + 0.5f, k.Y + k.Height - 0.5f), new(k.X + k.Width - 0.5f, k.Y + k.Height - 0.5f), new(k.X + k.Width - 0.5f, k.Y + 0.5f), new(k.X + 0.5f, k.Y + 0.5f));
                else
                {
                    float slope = MathF.Sqrt((y1 - y0) * (y1 - y0) + Vector2.DistanceSquared(a.P, e.P) * 0.5f), v0 = -y0 / 3f, v1 = v0 - slope / 3f;
                    float mid = (a.S + b.S) / 2f, half = (b.S - a.S) / 2f, top = Vector2.Distance(c.P, e.P) / 2f;
                    (ta, tb, tc, te) = (new((mid - half) / 3f, v0), new((mid + half) / 3f, v0), new((mid + top) / 3f, v1), new((mid - top) / 3f, v1));
                }
                run += Vector2.Distance(a.P, b.P);
                Vector3 pa = Up(a.P, y0), pb = Up(b.P, y0), pc = Up(c.P, y1), pe = Up(e.P, y1);
                Vector3 na = N(a.N, lean0), nb = N(b.N, lean0), nc = N(c.N, lean1), ne = N(e.N, lean1);
                into.Tri(pa, pb, pc, ta, tb, tc, na, nb, nc, t0, t0, t1);
                into.Tri(pa, pc, pe, ta, tc, te, na, nc, ne, t0, t1, t1);
            }
        }

        /// <summary>A ring of one colour standing on an outline: its face, its top and its underside back to <paramref name="from"/>.</summary>
        private void Ring(float hw, float hd, float r, float from, float to, float y0, float y1, Art art, Color tint, float mz = 0f)
        {
            Rim[] inner = Outline(hw, hd, r, from, mz), outer = Outline(hw, hd, r, to, mz);
            Skin(outer, y0, outer, y1, Mesh, art, tint, tint, 0f, 0f);
            Skin(outer, y1, inner, y1 + 0.001f, Mesh, art, tint, tint, MathF.PI / 2, MathF.PI / 2);
            Skin(inner, y0, outer, y0 + 0.001f, Mesh, art, Dim(tint, 0.72f), Dim(tint, 0.72f), -MathF.PI / 2, -MathF.PI / 2);
        }

        /// <summary>The flat inside an outline.</summary>
        private void Lid(Rim[] rim, float y, float mz, MeshBuilder into, Art? art, Color tint)
        {
            var c = new Vector3(0, y, mz);
            for (int i = 0; i + 1 < rim.Length; i++)
            {
                Vector2 T(Vector2 p) => art is { } k ? new(k.X + k.Width / 2f, k.Y + k.Height / 2f) : p / 3f;
                into.Tri(c, Up(rim[i].P, y), Up(rim[i + 1].P, y), T(new(0, mz)), T(rim[i].P), T(rim[i + 1].P), Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, tint, tint, tint);
            }
        }

        /// <summary>Where something stands on a wall: a point, the way right along it and the way out.</summary>
        private readonly record struct Spot(Vector3 At, Vector3 Right, Vector3 Out, Vector3 Rise)
        {
            public Vector3 this[float x, float y, float o] => At + Right * x + Rise * y + Out * o;
        }

        private static Spot SpotAt(Rim[] rim, float s, float lean = 0f)
        {
            s = Math.Clamp(s, 0f, rim[^1].S);
            int i = 0;
            while (i + 2 < rim.Length && rim[i + 1].S < s) i++;
            float t = rim[i + 1].S > rim[i].S ? (s - rim[i].S) / (rim[i + 1].S - rim[i].S) : 0f;
            var p = Vector2.Lerp(rim[i].P, rim[i + 1].P, t); var n = Vector2.Normalize(Vector2.Lerp(rim[i].N, rim[i + 1].N, t));
            var flat = new Vector3(n.X, 0, n.Y);
            var rise = Vector3.Normalize(Vector3.UnitY + flat * MathF.Tan(lean));
            var right = new Vector3(n.Y, 0, -n.X);
            return new Spot(Up(p, 0), right, Vector3.Normalize(Vector3.Cross(right, rise)), rise);
        }

        /// <summary>A block on a wall: its front, its sides, its head and its foot.</summary>
        private void On(Spot s, float x0, float x1, float y0, float y1, float o0, float o1, Art art, Color tint, Art? side = null)
        {
            var e = side ?? art;
            Q(s[x0, y0, o1], s[x1, y0, o1], s[x1, y1, o1], s[x0, y1, o1], art, tint, s.Out);
            Q(s[x0, y0, o0], s[x0, y0, o1], s[x0, y1, o1], s[x0, y1, o0], e, Dim(tint, 0.94f), -s.Right);
            Q(s[x1, y0, o1], s[x1, y0, o0], s[x1, y1, o0], s[x1, y1, o1], e, Dim(tint, 0.94f), s.Right);
            Q(s[x0, y1, o1], s[x1, y1, o1], s[x1, y1, o0], s[x0, y1, o0], e, tint, s.Rise);
            Q(s[x0, y0, o0], s[x1, y0, o0], s[x1, y0, o1], s[x0, y0, o1], e, Dim(tint, 0.7f), -s.Rise);
        }

        /// <summary>A window on a wall: glass in a standing frame, its panes parted, a sill under it.</summary>
        private void Glazing(Spot s, float half, float y0, float y1, int panes, int rows, Art glass, Art frame, Color tint, float bar = 0.07f, bool sill = true)
        {
            Q(s[-half, y0, 0.03f], s[half, y0, 0.03f], s[half, y1, 0.03f], s[-half, y1, 0.03f], glass, White, s.Out);
            On(s, -half - bar, half + bar, y1, y1 + bar * 1.6f, 0f, 0.13f, frame, tint);
            On(s, -half - bar * 1.6f, half + bar * 1.6f, y0 - bar * 1.6f, y0, 0f, sill ? 0.2f : 0.13f, frame, tint);
            On(s, -half - bar, -half, y0, y1, 0f, 0.12f, frame, tint);
            On(s, half, half + bar, y0, y1, 0f, 0.12f, frame, tint);
            for (int i = 1; i < panes; i++) { float x = -half + 2 * half * i / panes; On(s, x - bar * 0.35f, x + bar * 0.35f, y0, y1, 0f, 0.085f, frame, tint); }
            for (int i = 1; i < rows; i++) { float y = y0 + (y1 - y0) * i / rows; On(s, -half, half, y - bar * 0.35f, y + bar * 0.35f, 0f, 0.08f, frame, tint); }
        }

        /// <summary>A round-headed window or a portal's light: glass to the spring and a fan of it over, in a moulded surround.</summary>
        private void ArchedLight(Spot s, float half, float y0, float spring, Art glass, Art frame, Color tint, float moulding = 0.16f)
        {
            const int n = 14;
            Q(s[-half, y0, 0.03f], s[half, y0, 0.03f], s[half, spring, 0.03f], s[-half, spring, 0.03f], glass, White, s.Out);
            var mid = new Vector2(glass.X + glass.Width / 2f, glass.Y + glass.Height * 0.4f);
            for (int i = 0; i < n; i++)
            {
                float a0 = MathF.PI * i / n, a1 = MathF.PI * (i + 1) / n;
                Vector3 P(float a, float q, float o) => s[MathF.Cos(a) * q, spring + MathF.Sin(a) * q, o];
                Vector2 T(float a) => mid + new Vector2(MathF.Cos(a) * glass.Width * 0.48f, -MathF.Sin(a) * glass.Height * 0.36f);
                Mesh.Tri(s[0, spring, 0.03f], P(a0, half, 0.03f), P(a1, half, 0.03f), mid, T(a0), T(a1), s.Out, s.Out, s.Out, White, White, White);
                var way = s.Right * MathF.Cos((a0 + a1) / 2) + s.Rise * MathF.Sin((a0 + a1) / 2);
                Q(P(a0, half, 0.15f), P(a0, half + moulding, 0.15f), P(a1, half + moulding, 0.15f), P(a1, half, 0.15f), frame, tint, s.Out);
                Q(P(a0, half, 0f), P(a0, half, 0.15f), P(a1, half, 0.15f), P(a1, half, 0f), frame, Dim(tint, 0.8f), -way);
                Q(P(a0, half + moulding, 0.15f), P(a0, half + moulding, 0f), P(a1, half + moulding, 0f), P(a1, half + moulding, 0.15f), frame, tint, way);
            }
            foreach (float x in new[] { -half - moulding, half }) On(s, x, x + moulding, y0, spring, 0f, 0.15f, frame, tint);
            On(s, -half - moulding * 1.5f, half + moulding * 1.5f, y0 - 0.14f, y0, 0f, 0.24f, frame, tint);
            On(s, -0.035f, 0.035f, y0, spring + half * 0.97f, 0f, 0.08f, frame, tint);
            On(s, -half, half, spring - 0.035f, spring + 0.035f, 0f, 0.08f, frame, tint);
        }

        /// <summary>Glass doors that part: two leaves of glass in steel, their pulls, a lintel and a mat before them.</summary>
        private void SlidingDoors(float x, float z, float half, float high, Color steel, Color mat)
        {
            var s = new Spot(new Vector3(x, 0, z), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY);
            var metal = Sheen(steel);
            Q(s[-half, 0.02f, 0.05f], s[half, 0.02f, 0.05f], s[half, high, 0.05f], s[-half, high, 0.05f], DoorGlass(), White, s.Out);
            foreach (float at in new[] { -half - 0.1f, -0.06f, 0f, half }) On(s, at, at + (MathF.Abs(at) < half - 0.1f ? 0.06f : 0.1f), 0f, high, 0f, 0.14f, metal, White);
            On(s, -half - 0.1f, half + 0.1f, high, high + 0.18f, 0f, 0.2f, metal, White);
            On(s, -half, half, 0f, 0.12f, 0f, 0.1f, metal, White);
            foreach (float at in new[] { -0.2f, 0.15f }) On(s, at, at + 0.05f, 0.85f, 1.5f, 0.05f, 0.17f, Sheen(Hue(222, 224, 228)), White);
            Box(x - half * 0.95f, x + half * 0.95f, 0f, 0.035f, z + 0.15f, z + 1.35f, Weave(mat), Weave(mat), Weave(mat), White);
        }

        /// <summary>A Poké Ball standing half out of a front, its button and its white half lit after dark.</summary>
        private void HalfBall(Spot s, float r, float y)
        {
            Art red = Sheen(Hue(222, 52, 46)), white = GlowEnamel(Hue(250, 249, 245)), ink = Sheen(Hue(44, 44, 52));
            const int rings = 9, flats = 36;
            var c = s[0, y, 0];
            Vector3 D(int ring, int flat)
            {
                float b = MathF.PI / 2 * ring / rings, a = MathF.Tau * flat / flats;
                return s.Right * (MathF.Cos(a) * MathF.Sin(b)) + s.Rise * (MathF.Sin(a) * MathF.Sin(b)) + s.Out * (MathF.Cos(b) * 0.62f);
            }
            Vector3 N(Vector3 q) => Vector3.Normalize(q + s.Out * Vector3.Dot(q, s.Out) * 1.2f);
            for (int i = 0; i < rings; i++)
                for (int k = 0; k < flats; k++)
                {
                    var art = k < flats / 2 ? red : white;
                    var mid = new Vector2(art.X + art.Width / 2f, art.Y + art.Height * 0.5f);
                    Vector3 p0 = D(i, k), p1 = D(i + 1, k), p2 = D(i + 1, k + 1), p3 = D(i, k + 1);
                    Mesh.Tri(c + p0 * r, c + p1 * r, c + p2 * r, mid, mid, mid, N(p0), N(p1), N(p2), White, White, White);
                    if (i > 0) Mesh.Tri(c + p0 * r, c + p2 * r, c + p3 * r, mid, mid, mid, N(p0), N(p2), N(p3), White, White, White);
                }
            // The band round its middle, bent with it, and the button
            const int bends = 16;
            for (int i = 0; i < bends; i++)
            {
                float a0 = MathF.PI * i / bends, a1 = MathF.PI * (i + 1) / bends;
                Vector3 B(float a, float v, float q) => s[-MathF.Cos(a) * r * q, y + v * r, MathF.Sin(a) * r * 0.62f * q + 0.01f];
                var n = Vector3.Normalize(s.Right * -MathF.Cos((a0 + a1) / 2) + s.Out * MathF.Sin((a0 + a1) / 2));
                Q(B(a0, -0.075f, 1.035f), B(a1, -0.075f, 1.035f), B(a1, 0.075f, 1.035f), B(a0, 0.075f, 1.035f), ink, White, n);
                Q(B(a0, 0.075f, 1.035f), B(a1, 0.075f, 1.035f), B(a1, 0.075f, 0.97f), B(a0, 0.075f, 0.97f), ink, White, s.Rise);
            }
            Stud(s, 0f, y, r * 0.27f, r * 0.6f, r * 0.69f, ink);
            Stud(s, 0f, y, r * 0.18f, r * 0.6f, r * 0.76f, white);
            // The rim it sits in
            for (int k = 0; k < flats; k++)
            {
                float a0 = MathF.Tau * k / flats, a1 = MathF.Tau * (k + 1) / flats;
                Vector3 P(float a, float q, float o) => s[MathF.Cos(a) * q, y + MathF.Sin(a) * q, o];
                var way = s.Right * MathF.Cos((a0 + a1) / 2) + s.Rise * MathF.Sin((a0 + a1) / 2);
                Q(P(a0, r, 0.1f), P(a0, r * 1.14f, 0.1f), P(a1, r * 1.14f, 0.1f), P(a1, r, 0.1f), white, White, s.Out);
                Q(P(a0, r * 1.14f, 0.1f), P(a0, r * 1.14f, -0.25f), P(a1, r * 1.14f, -0.25f), P(a1, r * 1.14f, 0.1f), white, Dim(0.92f), way);
                Mesh.Tri(P(0, 0, -0.25f), P(a1, r * 1.14f, -0.25f), P(a0, r * 1.14f, -0.25f), new(ink.X + 2, ink.Y + 2), new(ink.X + 3, ink.Y + 2), new(ink.X + 3, ink.Y + 3), -s.Out, -s.Out, -s.Out, White, White, White);
            }
        }

        /// <summary>A round stud on a front: a disc and its edge.</summary>
        private void Stud(Spot s, float x, float y, float r, float o0, float o1, Art art, Color? tint = null, bool picture = false)
        {
            const int flats = 24;
            var mid = new Vector2(art.X + art.Width / 2f, art.Y + art.Height / 2f);
            for (int k = 0; k < flats; k++)
            {
                float a0 = MathF.Tau * k / flats, a1 = MathF.Tau * (k + 1) / flats;
                Vector3 P(float a, float o) => s[x + MathF.Cos(a) * r, y + MathF.Sin(a) * r, o];
                Vector2 T(float a) => picture ? mid + new Vector2(MathF.Cos(a) * art.Width, -MathF.Sin(a) * art.Height) * 0.49f : mid;
                Mesh.Tri(s[x, y, o1], P(a0, o1), P(a1, o1), mid, T(a0), T(a1), s.Out, s.Out, s.Out, tint ?? White, tint ?? White, tint ?? White);
                Q(P(a0, o1), P(a0, o0), P(a1, o0), P(a1, o1), art, picture ? Hue(150, 146, 140) : tint ?? White, s.Right * MathF.Cos((a0 + a1) / 2) + s.Rise * MathF.Sin((a0 + a1) / 2));
            }
        }

        /// <summary>A low box of green with blossom along a wall.</summary>
        private void Greenery(float x0, float x1, float z0, float z1, float high, int seed, Color bloom)
        {
            var leaf = Lay("civic.leaves", 128, 64, (x, y) => Tint(Hue(70, 124, 54), 0.72f + 0.5f * Haze(x, y, 5, 26, 13, 141) + 0.2f * (Dice(x / 2, y / 2, 143) - 0.5f)));
            Pillow(x0, x1, -0.05f, high, z0, z1, MathF.Min(high, (z1 - z0) / 2f) * 0.6f, leaf, White);
            var petal = Plain();
            int many = (int)((x1 - x0) * (z1 - z0) * 5f);
            for (int i = 0; i < Math.Min(60, many); i++)
            {
                float x = x0 + 0.15f + (x1 - x0 - 0.3f) * Dice(i, seed, 151), z = z0 + 0.12f + (z1 - z0 - 0.24f) * Dice(i, seed, 152), q = 0.045f + 0.03f * Dice(i, seed, 153);
                var tone = i % 3 == 0 ? Hue(252, 246, 232) : bloom;
                Pillow(x - q, x + q, high - 0.03f, high + q * 0.9f, z - q, z + q, q * 0.6f, petal, tone);
            }
        }

        /// <summary>Flags of stone before a door, a hair over the ground.</summary>
        private void Apron(float x, float z, float wide, float deep)
        {
            var flags = Lay("civic.flags", 256, 160, (px, py) =>
            {
                int row = py / 40, shift = row % 2 * 32, col = (px + shift) / 64; float ex = MathF.Min((px + shift) % 64, 63 - (px + shift) % 64), ey = MathF.Min(py % 40, 39 - py % 40), e = MathF.Min(ex, ey);
                var stone = Tint(Hue(198, 190, 174), 0.86f + 0.2f * Dice(col % 4, row, 181) + 0.08f * (Haze(px, py, 9, 28, 18, 182) - 0.5f));
                return e < 1.2f ? Hue(120, 114, 104) : e < 3f ? Dim(stone, 0.9f) : stone;
            });
            var kerb = Slab(Hue(176, 170, 158));
            Box(x - wide / 2, x + wide / 2, -0.6f, 0.03f, z - 0.1f, z + deep, kerb, kerb, flags, White);
        }

        private void Spill(float x, float z, float wide, float deep)
        {
            var level = new Color(200, 200, 200, 255);
            Lights?.Quad(new(x - wide / 2, 0.04f, z + deep), new(x + wide / 2, 0.04f, z + deep), new(x + wide / 2, 0.04f, z), new(x - wide / 2, 0.04f, z), new(0, 1), new(1, 1), new(1, 0), new(0, 0), level, Vector3.UnitY);
        }

        // ---------------------------------------------------------------- the three

        /// <summary>The Pokémon Center: pale walls with round corners and long windows under one red shell, the ball over its door.</summary>
        public void PokemonCenter(Architecture town)
        {
            bool wood = town is Architecture.Wooden;
            float hw = w / 2f, hd = d / 2f, r = MathF.Min(2.2f, MathF.Min(hw, hd) * 0.38f), wall = Math.Clamp(h * 0.5f, 2.9f, 3.5f);
            Art white = Sheen(Hue(248, 246, 240)), red = Sheen(Hue(214, 54, 44)), stone = Sheen(Hue(150, 148, 146)), glass = LitGlass();
            var tint = wood ? Hue(240, 226, 200) : Hue(244, 238, 226);
            Rim[] face = Outline(hw, hd, r, -0.06f);
            // A foot of granite down to the lowest land, the wall, a stripe of red and a white head
            Ring(hw, hd, r, -0.1f, 0.03f, -Drop, 0.32f, stone, White);
            Skin(face, 0.3f, face, wall, Walls!(WallKind.Painted, tint), null, Dim(0.9f), Dim(0.97f), 0f, 0f);
            Ring(hw, hd, r, -0.06f, 0.02f, wall - 0.62f, wall - 0.36f, red, White);
            // Windows round it, each a bay of three panes; none on the back's middle, where nobody looks out
            float total = face[^1].S, front = 2 * (hw - r);
            void Bay(float s) => Glazing(SpotAt(face, s), 1.02f, 0.86f, wall - 0.78f, 3, 1, glass, white, White);
            float doorS = DoorX + hw - r;
            foreach (float edge in new[] { -1f, 1f })
                for (float at = doorS + edge * 2.9f; at > 1.0f && at < front - 1.0f; at += edge * 2.5f) Bay(at);
            float corner = r * MathF.PI / 2f, side = 2 * (hd - r);
            foreach (float from in new[] { front + corner, front + corner * 3 + side + front })
                for (int i = 0, n = Math.Max(1, (int)(side / 2.6f)); i < n; i++) Bay(from + side * (i + 0.5f) / n);
            for (int i = 0, n = Math.Max(1, (int)(front / 3.4f)); i < n; i++) Bay(front + corner * 2 + side + front * (i + 0.5f) / n);
            // The eave: a white lip, its underside warm
            float over = 0.7f;
            Skin(Outline(hw, hd, r, -0.1f), wall - 0.02f, Outline(hw, hd, r, over - 0.1f), wall + 0.05f, Mesh, white, Hue(226, 214, 190), Hue(236, 226, 206), -1.4f, -1.4f);
            Skin(Outline(hw, hd, r, over - 0.1f), wall + 0.05f, Outline(hw, hd, r, over), wall + 0.16f, Mesh, white, White, White, -0.6f, 0.1f);
            Skin(Outline(hw, hd, r, over), wall + 0.16f, Outline(hw, hd, r, over - 0.06f), wall + 0.36f, Mesh, white, White, White, 0.1f, 0.9f);
            // The shell: it rises steeply and turns over to a flat crown, seamed like a car's bonnet
            float rise = MathF.Max(1.6f, h - wall - 0.9f), deep = MathF.Min(hw, hd) * 0.62f;
            const int steps = 9;
            (float In, float Y) Shell(int i) { float a = MathF.PI / 2 * i / steps; return (over - 0.06f - deep * (1f - MathF.Cos(a)), wall + 0.36f + rise * MathF.Sin(a)); }
            for (int i = 0; i < steps; i++)
            {
                var (g0, y0) = Shell(i); var (g1, y1) = Shell(i + 1);
                float Lean(int k) => MathF.Atan2(deep * MathF.Sin(MathF.PI / 2 * k / steps), rise * MathF.Cos(MathF.PI / 2 * k / steps) + 1e-3f);
                Skin(Outline(hw, hd, r, g0), y0, Outline(hw, hd, r, g1), y1, Mesh, red, White, White, Lean(i), Lean(i + 1));
            }
            Seams(hw, hd, r, Shell, steps, Sheen(Hue(236, 92, 74)), 2.4f);
            // The crown: a white drum of glass let into it
            var (gt, yt) = Shell(steps);
            Lid(Outline(hw, hd, r, gt), yt, 0, Mesh, red, White);
            float cw = (hw + gt) * 0.62f, cd = (hd + gt) * 0.62f, cr = MathF.Min(cw, cd) * 0.5f;
            var drum = Outline(cw, cd, cr, 0f);
            Skin(drum, yt, drum, yt + 0.42f, Mesh, GlowEnamel(Hue(255, 236, 196)), White, White, 0f, 0f);
            Ring(cw, cd, cr, -0.1f, 0.22f, yt + 0.42f, yt + 0.6f, white, White);
            Lid(Outline(cw, cd, cr, 0f), yt + 0.6f, 0, Mesh, white, White);
            // The way in: a white portal standing out of the wall as far as the eave, the doors in it and the ball over it
            float pz = hd, half = 1.75f, head = wall + 0.5f;
            Pillow(DoorX - half, DoorX - half + 0.42f, -0.2f, head, pz - 0.5f, pz + 0.16f, 0.08f, white, White);
            Pillow(DoorX + half - 0.42f, DoorX + half, -0.2f, head, pz - 0.5f, pz + 0.16f, 0.08f, white, White);
            Pillow(DoorX - half - 0.12f, DoorX + half + 0.12f, 2.62f, head + 0.25f, pz - 0.6f, pz + 1.0f, 0.14f, red, White);
            Box(DoorX - half + 0.3f, DoorX + half - 0.3f, 2.585f, 2.6f, pz, pz + 0.85f, GlowEnamel(Hue(255, 240, 206)), GlowEnamel(Hue(255, 240, 206)), white, White, bottom: true);
            SlidingDoors(DoorX, pz - 0.04f, half - 0.44f, 2.4f, Hue(206, 210, 216), Hue(190, 52, 46));
            HalfBall(new Spot(new Vector3(DoorX, 0, pz + 0.75f), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY), 1.12f, head + 0.95f);
            // Flowers under the front windows
            foreach (var (a, b) in new[] { (-hw + r, DoorX - half - 0.5f), (DoorX + half + 0.5f, hw - r) })
                if (b - a > 1f)
                {
                    Box(a, b, -0.2f, 0.34f, hd - 0.05f, hd + 0.5f, stone, stone, stone, White);
                    Greenery(a + 0.05f, b - 0.05f, hd, hd + 0.45f, 0.62f, (int)(a * 7), Hue(236, 96, 112));
                }
            Apron(DoorX, hd, 5.4f, 3.4f);
            Spill(DoorX, hd, 4.4f, 3.6f);
            Spill(-hw / 2, hd, hw * 0.8f, 2.2f); Spill(hw / 2, hd, hw * 0.8f, 2.2f);
        }

        /// <summary>Ribs up a shell, one every <paramref name="apart"/> metres round its foot.</summary>
        private void Seams(float hw, float hd, float r, Func<int, (float In, float Y)> shell, int steps, Art art, float apart)
        {
            var foot = Outline(hw, hd, r, shell(0).In);
            int many = (int)(foot[^1].S / apart);
            for (int k = 0; k < many; k++)
            {
                float t = (k + 0.5f) / many;
                for (int i = 0; i < steps; i++)
                {
                    var (g0, y0) = shell(i); var (g1, y1) = shell(i + 1);
                    // (the same place of each outline: the straight runs shorten inward, the corners tighten)
                    Spot a = Along(hw, hd, r, g0, t), b = Along(hw, hd, r, g1, t);
                    const float q = 0.05f, lift = 0.05f;
                    var n = Vector3.Normalize(Vector3.Cross(a.Right, b.At + Vector3.UnitY * y1 - a.At - Vector3.UnitY * y0));
                    Vector3 pa = a.At + Vector3.UnitY * y0, pb = b.At + Vector3.UnitY * y1;
                    Q(pa - a.Right * q + n * lift, pa + a.Right * q + n * lift, pb + b.Right * q + n * lift, pb - b.Right * q + n * lift, art, White, n);
                    Q(pa - a.Right * q * 1.8f, pa - a.Right * q + n * lift, pb - b.Right * q + n * lift, pb - b.Right * q * 1.8f, art, Dim(0.9f), Vector3.Normalize(n - a.Right));
                    Q(pa + a.Right * q + n * lift, pa + a.Right * q * 1.8f, pb + b.Right * q * 1.8f, pb + b.Right * q + n * lift, art, Dim(0.9f), Vector3.Normalize(n + a.Right));
                }
            }
        }

        private static Spot Along(float hw, float hd, float r, float grow, float t)
        {
            // A point is known by which run of the outline it lies in and how far along that run
            var first = Outline(hw, hd, r, 0f); var here = Outline(hw, hd, r, grow);
            float s = t * first[^1].S; int i = 0;
            while (i + 2 < first.Length && first[i + 1].S < s) i++;
            float q = first[i + 1].S > first[i].S ? (s - first[i].S) / (first[i + 1].S - first[i].S) : 0f;
            return SpotAt(here, here[i].S + (here[i + 1].S - here[i].S) * q);
        }

        /// <summary>A Gym: a long hall of pale stone with tall round-headed windows between its piers, and before it a portal with the town's medallion and its banners.</summary>
        public void Gym(Color colour, Architecture town, string sign)
        {
            bool wood = town == Architecture.Wooden;
            float hw = w / 2f, hd = d / 2f, set = 1.5f, mz = -set / 2f, hdIn = hd - set / 2f, eave = h * (wood ? 0.46f : 0.56f);
            const float r = 0.5f;
            Art trim = wood ? Grain(Hue(112, 74, 46)) : Slab(Hue(236, 228, 210)), stone = Slab(Hue(164, 158, 148)), flag = Weave(colour), gilt = Sheen(Hue(214, 172, 84)), glass = LitGlass();
            var wallOf = Walls!(wood ? WallKind.Log : WallKind.PaleStone, null);
            Rim[] face = Outline(hw, hdIn, r, -0.12f, mz);
            Ring(hw, hdIn, r, -0.2f, 0.04f, -Drop, 0.62f, stone, White, mz);
            Skin(face, 0.6f, face, eave, wallOf, null, Dim(0.9f), Dim(1f), 0f, 0f);
            // Piers and windows round it
            float front = 2 * (hw - r), side = 2 * (hdIn - r), corner = r * MathF.PI / 2f, half = MathF.Min(2.5f, w * 0.12f) + 1.9f;
            float spring = MathF.Min(eave - 1.6f, 1.5f + (eave - 1.5f) * 0.62f);
            void Run(float from, float length, bool gap)
            {
                int n = Math.Max(2, (int)MathF.Round(length / 3.6f));
                for (int i = 0; i <= n; i++)
                {
                    float s = from + length * i / n;
                    if (gap && MathF.Abs(s - (DoorX + hw - r)) < half) continue;
                    var at = SpotAt(face, Math.Clamp(s, from + 0.35f, from + length - 0.35f));
                    On(at, -0.32f, 0.32f, 0.6f, eave - 0.5f, 0f, 0.24f, trim, White);
                    On(at, -0.42f, 0.42f, 0.55f, 0.95f, 0f, 0.34f, trim, White);
                    On(at, -0.44f, 0.44f, eave - 0.72f, eave - 0.42f, 0f, 0.36f, trim, White);
                }
                for (int i = 0; i < n; i++)
                {
                    float s = from + length * (i + 0.5f) / n;
                    if (gap && MathF.Abs(s - (DoorX + hw - r)) < half + 0.9f) continue;
                    ArchedLight(SpotAt(face, s), MathF.Min(0.95f, length / n * 0.27f), 1.4f, spring, glass, trim, White);
                }
            }
            Run(0, front, true); Run(front + corner, side, false); Run(front + corner * 2 + side, front, false); Run(front * 2 + corner * 3 + side, side, false);
            // The head of the wall: a band in the town's colour between two mouldings
            Ring(hw, hdIn, r, -0.12f, 0.12f, eave - 0.44f, eave - 0.3f, trim, White, mz);
            Ring(hw, hdIn, r, -0.12f, 0.05f, eave - 0.3f, eave, Sheen(colour), White, mz);
            Ring(hw, hdIn, r, -0.12f, 0.42f, eave, eave + 0.2f, trim, White, mz);
            Ring(hw, hdIn, r, -0.12f, 0.6f, eave + 0.2f, eave + 0.34f, trim, White, mz);
            // Its roof: a steep skirt of tiles, a moulding, and a low hip over it with a lantern of glass on the ridge
            var tiles = Roofs!(wood ? BuildingArt.ShingleRoof : PixelCanvas.Mix(colour, Hue(66, 60, 72), 0.52f));
            float y0 = eave + 0.34f, y1 = y0 + (h - eave) * 0.44f, cut = MathF.Min(hw, hdIn) * 0.26f, y2 = h - 0.7f;
            Skin(Outline(hw, hdIn, r, 0.55f, mz), y0, Outline(hw, hdIn, r, -cut, mz), y1, tiles, null, Dim(0.92f), White, 0.7f, 0.7f);
            Ring(hw, hdIn, r, -cut - 0.3f, -cut + 0.14f, y1 - 0.04f, y1 + 0.16f, trim, White, mz);
            float cut2 = MathF.Min(hw, hdIn) - 1.3f;
            Skin(Outline(hw, hdIn, r, -cut - 0.1f, mz), y1 + 0.16f, Outline(hw, hdIn, r, -cut2, mz), y2, tiles, null, Dim(0.95f), White, 1.1f, 1.1f);
            float lw = hw - cut2, ld = hdIn - cut2;
            var lantern = Outline(lw * 0.96f, ld * 0.9f, 0.3f, 0f, mz);
            Skin(lantern, y2 - 0.2f, lantern, y2 + 0.6f, Mesh, GlowEnamel(Hue(255, 232, 182)), White, White, 0f, 0f);
            Ring(lw * 0.96f, ld * 0.9f, 0.3f, -0.1f, 0.3f, y2 + 0.6f, y2 + 0.76f, trim, White, mz);
            Skin(Outline(lw * 0.96f, ld * 0.9f, 0.3f, 0.2f, mz), y2 + 0.76f, Outline(lw * 0.96f, ld * 0.9f, 0.3f, -ld * 0.8f, mz), y2 + 1.2f, tiles, null, White, White, 1.1f, 1.1f);

            // The portal: a block as tall as the roof's foot, standing to the box's front
            float px = DoorX, ph = eave + (h - eave) * 0.5f, zf = hd - 0.02f, zb = hd - set - 1.2f, open = 1.75f, arch = MathF.Min(2.5f, ph * 0.34f);
            var block = new Spot(new Vector3(px, 0, zf), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY);
            var plain = Slab(Hue(238, 231, 214));
            Box(px - half, px + half, -Drop, ph, zb, zf, wood ? trim : plain, wood ? trim : plain, trim, White);
            // Corner piers, a cornice and a stepped gable with the medallion
            foreach (float x in new[] { px - half - 0.12f, px + half - 0.58f }) Pillow(x, x + 0.7f, -Drop, ph + 0.05f, zf - 0.55f, zf + 0.14f, 0.05f, trim, White);
            Pillow(px - half - 0.35f, px + half + 0.35f, ph, ph + 0.3f, zb - 0.1f, zf + 0.4f, 0.07f, trim, White);
            Pillow(px - half - 0.1f, px + half + 0.1f, ph + 0.3f, ph + 0.62f, zb, zf + 0.12f, 0.05f, Sheen(colour), White);
            Pillow(px - half * 0.62f, px + half * 0.62f, ph + 0.62f, ph + 1.15f, zb + 0.2f, zf, 0.06f, trim, White);
            // The arch: deep shade, the doors, a fan of glass over them
            ArchedLight(block, open, 0f, arch, DoorShade(), trim, White, 0.34f);
            SlidingDoors(px, zf - 0.02f, open - 0.35f, arch - 0.1f, Hue(92, 88, 86), colour);
            // Its name on a board, the medallion over it, and a keystone where there is room for one
            float at = arch + open + 1.0f, room = ph - at;
            float big = MathF.Min(1.5f, MathF.Max(0.9f, (room + 0.9f) / 2f)), my = MathF.Max(at + big * 0.35f, ph - big * 0.55f);
            Stud(block, 0, my + 0.3f, big + 0.24f, 0f, 0.5f, gilt);
            Stud(block, 0, my + 0.3f, big, 0f, 0.58f, Medallion(colour), picture: true);
            Lettered(block, sign, 0f, my + 0.3f - big - 0.72f > arch + open + 0.3f ? my + 0.3f - big - 0.72f : arch + open + 0.12f, 0.6f, open * 2f, Sheen(Dim(colour, 0.62f)), 0.2f);
            if (my + 0.3f - big - 0.72f > arch + open + 0.75f) On(block, -0.26f, 0.26f, arch + open - 0.05f, arch + open + 0.5f, 0f, 0.34f, gilt, White);
            // The banners down its two sides, in the town's colour
            foreach (float x in new[] { px - half + 1.0f, px + half - 1.0f })
            {
                float top = ph - 0.45f, low = MathF.Max(1.9f, ph * 0.3f);
                if (half - open < 1.5f) continue;
                On(new Spot(new Vector3(x, 0, zf), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY), -0.62f, 0.62f, top, top + 0.08f, 0.1f, 0.42f, gilt, White);
                Drape(x - 0.5f, x + 0.5f, low, top, zf + 0.3f, 2, 0.05f, BannerCloth(colour), White);
            }
            // Beds of green either side of it, where the hall stands back
            foreach (var (a, b) in new[] { (-hw, px - half - 0.35f), (px + half + 0.35f, hw) })
                if (b - a > 0.8f)
                {
                    Box(a, b, -Drop, 0.5f, hd - set, hd, stone, stone, stone, White);
                    Greenery(a + 0.18f, b - 0.18f, hd - set + 0.12f, hd - 0.18f, 0.95f, (int)(a * 5), colour);
                }
            Apron(px, hd, half * 2f, 3.2f);
            Spill(px, hd, 5f, 4f);
            Spill(-hw * 0.6f, hd, hw * 0.6f, 2.4f); Spill(hw * 0.6f, hd, hw * 0.6f, 2.4f);
        }

        /// <summary>A Galar stadium: an arcade of brick, a bowl of glass leaning out between white fins, a white ring over the stands and four masts of lights.</summary>
        public void Stadium(Color colour, string sign)
        {
            float hw = w / 2f, hd = d / 2f, r = MathF.Min(hw, hd) * 0.62f, lean = 0f;
            Art white = Sheen(Hue(240, 241, 243)), steel = Sheen(Hue(120, 126, 138)), stone = Slab(Hue(178, 174, 168)), glass = LitGlass(), lit = GlowEnamel(Hue(255, 246, 220)), accent = Sheen(colour);
            // The ground its corners leave: a low terrace out to the box, planted
            Ring(hw, hd, 0.8f, -4f, 0f, -Drop, 0.42f, stone, White);
            Lid(Outline(hw, hd, 0.8f, -0.02f), 0.415f, 0, Mesh, stone, White);
            foreach (float sx in new[] { -1f, 1f })
                foreach (float sz in new[] { -1f, 1f })
                {
                    float q = r * 0.2f;
                    if (q > 0.8f) Greenery(MathF.Min(sx * (hw - 0.35f), sx * (hw - 0.35f - q)), MathF.Max(sx * (hw - 0.35f), sx * (hw - 0.35f - q)), MathF.Min(sz * (hd - 0.35f), sz * (hd - 0.35f - q)), MathF.Max(sz * (hd - 0.35f), sz * (hd - 0.35f - q)), 1.0f, (int)(sx * 3 + sz), colour);
                }
            float deck = h * 0.36f, rimY = h * 0.78f, inset = 1.5f;
            Rim[] foot = Outline(hw, hd, r, -inset);
            float total = foot[^1].S, front = 2 * (hw - inset - MathF.Max(0.02f, r - inset)), doorS = DoorX + front / 2f;
            Skin(foot, 0.4f, foot, deck, Walls!(WallKind.Brick, null), null, Dim(0.86f), Dim(0.98f), 0f, 0f);
            // The arcade: round-headed lights between brick piers
            int bays = (int)(total / 4.2f);
            for (int i = 0; i < bays; i++)
            {
                float s = total * (i + 0.5f) / bays, off = MathF.Abs(s - doorS);
                if (off < 5.6f || total - off < 5.6f) continue;
                ArchedLight(SpotAt(foot, s), 1.05f, 1.1f, MathF.Max(1.7f, deck - 1.75f), glass, white, Hue(226, 214, 196), 0.2f);
                On(SpotAt(foot, total * i / bays), -0.3f, 0.3f, 0.4f, deck, 0f, 0.3f, stone, White);
            }
            Ring(hw, hd, r, -inset - 0.2f, -inset + 0.45f, deck, deck + 0.3f, white, White);
            Ring(hw, hd, r, -inset - 0.2f, -inset + 0.3f, deck + 0.3f, deck + 0.75f, accent, White);
            // The bowl: glass leaning out to the box's edge, white fins between its lights
            Rim[] low = Outline(hw, hd, r, -inset + 0.05f), high = Outline(hw, hd, r, -0.35f);
            lean = MathF.Atan2(inset - 0.4f, rimY - deck - 0.75f);
            int fins = (int)(total / 2.4f);
            for (int i = 0; i < fins; i++)
            {
                Spot a = Along(hw, hd, r, -inset + 0.05f, (float)i / fins), b = Along(hw, hd, r, -0.35f, (float)i / fins), a1 = Along(hw, hd, r, -inset + 0.05f, (i + 1f) / fins), b1 = Along(hw, hd, r, -0.35f, (i + 1f) / fins);
                Vector3 y0 = Vector3.UnitY * (deck + 0.75f), y1 = Vector3.UnitY * rimY;
                Vector3 pa = a.At + y0, pb = b.At + y1, pa1 = a1.At + y0, pb1 = b1.At + y1;
                var n = Vector3.Normalize(Vector3.Cross(pa1 - pa, pb - pa));
                Q(pa, pa1, pb1, pb, glass, i % 2 == 0 ? White : Dim(0.93f), n);
                float mid = 0.52f;
                Q(Vector3.Lerp(pa, pb, mid) + n * 0.06f, Vector3.Lerp(pa1, pb1, mid) + n * 0.06f, Vector3.Lerp(pa1, pb1, mid + 0.05f) + n * 0.06f, Vector3.Lerp(pa, pb, mid + 0.05f) + n * 0.06f, white, White, n);
                // A fin: a blade standing out of the glass, broad at its head
                var side = a.Right * 0.11f; Vector3 outA = a.Out * 0.35f, outB = b.Out * 0.75f;
                Q(pa - side + outA, pa + side + outA, pb + side + outB, pb - side + outB, white, White, a.Out);
                Q(pa - side, pa - side + outA, pb - side + outB, pb - side, white, Dim(0.94f), -a.Right);
                Q(pa + side + outA, pa + side, pb + side, pb + side + outB, white, Dim(0.94f), a.Right);
            }
            // The ring over the stands: a rolled edge out over the fins, sloping in to the open middle
            float wide = MathF.Min(hw, hd) * 0.42f, roof = rimY + 0.5f;
            Skin(Outline(hw, hd, r, -0.6f), rimY - 0.05f, Outline(hw, hd, r, 0.55f), rimY, Mesh, white, Dim(0.78f), Dim(0.84f), -1.4f, -1.2f);
            float[] turn = { -1.2f, -0.4f, 0.4f, 1.1f };
            (float G, float Y)[] lip = { (0.55f, rimY), (0.8f, rimY + 0.2f), (0.75f, rimY + 0.55f), (0.35f, rimY + 0.85f) };
            for (int i = 0; i < 3; i++) Skin(Outline(hw, hd, r, lip[i].G), lip[i].Y, Outline(hw, hd, r, lip[i + 1].G), lip[i + 1].Y, Mesh, white, White, White, turn[i], turn[i + 1]);
            Ring(hw, hd, r, 0.7f, 0.86f, rimY + 0.24f, rimY + 0.44f, accent, White);
            float inner = rimY + 0.85f + (h - rimY - 0.85f) * 0.8f;
            Skin(Outline(hw, hd, r, 0.35f), rimY + 0.85f, Outline(hw, hd, r, -wide), inner, Mesh, white, White, Dim(0.98f), 1.25f, 1.25f);
            Skin(Outline(hw, hd, r, -wide), inner, Outline(hw, hd, r, -wide - 0.05f), inner - 1.2f, Mesh, steel, White, Dim(0.6f), -0.2f, -0.2f);
            Ring(hw, hd, r, -wide - 0.12f, -wide + 0.1f, inner - 0.02f, inner + 0.22f, lit, White);
            // (what one would see down in it: the stands' dark and the pitch's glow)
            Lid(Outline(hw, hd, r, -wide), inner - 1.2f, 0, Mesh, Sheen(Hue(70, 104, 74)), White);
            // Trusses over the ring
            for (int i = 0, n = Math.Max(16, fins / 3); i < n; i++)
            {
                Spot a = Along(hw, hd, r, 0.3f, (i + 0.5f) / n), b = Along(hw, hd, r, -wide, (i + 0.5f) / n);
                Vector3 p = a.At + Vector3.UnitY * (rimY + 0.92f), q = b.At + Vector3.UnitY * (inner + 0.1f), s = a.Right * 0.09f, u = Vector3.UnitY * 0.16f;
                Q(p - s + u, p + s + u, q + s + u, q - s + u, steel, White, Vector3.UnitY);
                Q(p - s, p - s + u, q - s + u, q - s, steel, Dim(0.85f), -a.Right);
                Q(p + s + u, p + s, q + s, q + s + u, steel, Dim(0.85f), a.Right);
            }
            // Masts of lights at the four quarters
            foreach (float t in new[] { 0.21f, 0.37f, 0.71f, 0.87f })
            {
                var a = Along(hw, hd, r, -wide * 0.4f, t);
                float top = h + MathF.Min(7f, h * 0.42f);
                Round(a.At.X, a.At.Z, new[] { (0.3f, rimY), (0.14f, top) }, 8, white, White, 4);
                var face = new Spot(a.At, -a.Right, -a.Out, Vector3.Normalize(Vector3.UnitY - a.Out * 0.25f));
                On(face, -1.5f, 1.5f, top - 1.1f, top + 0.7f, 0.12f, 0.36f, FloodArt(), White, steel);
                Q(face[1.5f, top - 1.1f, 0.11f], face[-1.5f, top - 1.1f, 0.11f], face[-1.5f, top + 0.7f, 0.11f], face[1.5f, top + 0.7f, 0.11f], steel, White, a.Out);
            }
            // The gate: a tall frame of white with the town's screen, a canopy and glass doors
            float gate = MathF.Min(4.6f, hw * 0.4f), gh = rimY + 1.6f, zf = hd - 0.02f, zb = hd - inset - 2.4f, px = DoorX;
            var g = new Spot(new Vector3(px, 0, zf), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY);
            Box(px - gate, px + gate, -Drop, gh, zb, zf - 0.25f, accent, accent, white, White);
            foreach (float x in new[] { px - gate - 0.35f, px + gate - 0.55f }) Pillow(x, x + 0.9f, -Drop, gh + 0.35f, zb + 0.2f, zf + 0.12f, 0.12f, white, White);
            Pillow(px - gate - 0.35f, px + gate + 0.35f, gh - 0.1f, gh + 0.75f, zb + 0.2f, zf + 0.12f, 0.14f, white, White);
            var wallAt = g with { At = new Vector3(px, 0, zf - 0.25f) };
            Glazing(wallAt, gate - 0.75f, 0.1f, 3.6f, 6, 2, DoorGlass(), steel, White, 0.09f, sill: false);
            SlidingDoors(px, zf - 0.16f, 1.6f, 2.5f, Hue(220, 222, 226), colour);
            Pillow(px - gate - 0.6f, px + gate + 0.6f, 3.75f, 4.1f, zf - 0.6f, zf + 1.5f, 0.1f, white, White);
            Box(px - gate, px + gate, 3.72f, 3.74f, zf, zf + 1.3f, lit, lit, lit, White, bottom: true);
            // Its name over the canopy, the league's ball on the screen above
            string name = sign.EndsWith(" STADIUM", StringComparison.Ordinal) ? sign[..^8] : sign;
            Lettered(wallAt, name, 0f, 4.3f, 0.92f, gate * 2 - 1.6f, Sheen(Dim(colour, 0.5f)), 0.16f);
            float sy0 = 5.45f, sy1 = rimY - 0.25f;
            if (sy1 - sy0 > 1.2f) HalfBall(wallAt, MathF.Min(1.7f, (sy1 - sy0) / 2.35f), (sy0 + sy1) / 2f);
            // Flags along the gate
            foreach (float x in new[] { px - gate - 2.4f, px + gate + 2.4f })
            {
                if (MathF.Abs(x) > hw - r * 0.6f) continue;
                Round(x, hd - 0.35f, new[] { (0.16f, 0.3f), (0.08f, 0.6f), (0.06f, 6.6f), (0.12f, 6.7f), (0f, 6.85f) }, 8, steel, White, 4);
                Drape(x + 0.08f, x + 1.05f, 3.2f, 6.4f, hd - 0.35f, 2, 0.06f, BannerCloth(colour), White);
                Drape(x + 1.05f, x + 0.08f, 3.2f, 6.4f, hd - 0.36f, 2, 0.06f, BannerCloth(colour), White);
            }
            Apron(px, hd, gate * 2f + 1.6f, 4.2f);
            Spill(px, hd, gate * 2.2f, 5f);
        }

        /// <summary>A name on a board: a plate of <paramref name="ground"/> with a raised rim and the letters standing off it.</summary>
        private void Lettered(Spot s, string text, float x, float y, float high, float most, Art ground, float o)
        {
            float tall = high * 0.62f, wide = Lettering.Width(text) * tall;
            if (wide > most - 0.5f) { tall *= (most - 0.5f) / wide; wide = most - 0.5f; }
            float hw = wide / 2f + 0.32f;
            On(s, x - hw, x + hw, y, y + high, 0f, o, ground, White);
            Art rim = Sheen(Hue(226, 192, 116));
            foreach (float q in new[] { y - 0.02f, y + high - 0.04f }) On(s, x - hw - 0.04f, x + hw + 0.04f, q, q + 0.06f, 0f, o + 0.04f, rim, White);
            foreach (float q in new[] { x - hw - 0.04f, x + hw - 0.02f }) On(s, q, q + 0.06f, y, y + high, 0f, o + 0.04f, rim, White);
            int h4 = 64, w4 = Math.Clamp((int)(Lettering.Width(text) * h4) / 4 * 4, 8, 1400);
            var letters = kit.Sheet.Paint("civic.name." + text, w4, h4, c => Lettering.Paint(c, text, new Color(255, 250, 236, (int)ArtSheet.PublicLight), Hue(60, 44, 40)));
            float y0 = y + (high - tall) / 2f;
            Q(s[x - wide / 2, y0, o + 0.02f], s[x + wide / 2, y0, o + 0.02f], s[x + wide / 2, y0 + tall, o + 0.02f], s[x - wide / 2, y0 + tall, o + 0.02f], letters, White, s.Out);
        }

        // ---------------------------------------------------------------- their surfaces

        /// <summary>Enamel, steel or a glazed tile: smooth, with a sheen the light runs over (<see cref="ArtSheet.Sheen"/>).</summary>
        private Art Sheen(Color c) => Lay("civic.sheen." + Hex(c), 16, 16, (_, _) => new Color(c.R, c.G, c.B, ArtSheet.Sheen));

        private Art GlowEnamel(Color c) => Lay("civic.glow." + Hex(c), 16, 16, (_, _) => new Color(c.R, c.G, c.B, ArtSheet.PublicLight));

        /// <summary>A pane by day: the sky in its head, the street's dark at its foot, two streaks of light; lit from inside after dark.</summary>
        private Art LitGlass() => Lay("civic.glass", 128, 128, (x, y) =>
        {
            float t = y / 127f, streak = (x + y * 0.6f) % 96f;
            var c = PixelCanvas.Mix(Hue(150, 190, 214), Hue(52, 78, 104), t * t * (3 - 2 * t));
            c = Tint(c, 0.94f + 0.12f * Haze(x, y, 32, 4, 4, 161) + (streak is > 20 and < 34 ? 0.16f : streak is > 38 and < 43 ? 0.1f : 0f));
            return new Color(c.R, c.G, c.B, ArtSheet.PublicLight);
        });

        private Art DoorGlass() => Lay("civic.doorglass", 128, 128, (x, y) =>
        {
            float t = y / 127f, streak = (x + y * 0.5f) % 64f;
            var c = PixelCanvas.Mix(Hue(170, 206, 220), Hue(96, 118, 132), t);
            c = Tint(c, 0.95f + 0.1f * Haze(x, y, 32, 4, 4, 163) + (streak is > 12 and < 22 ? 0.15f : 0f));
            return new Color(c.R, c.G, c.B, ArtSheet.PublicLight);
        });

        private Art DoorShade() => Lay("civic.shade", 32, 64, (_, y) => { var c = PixelCanvas.Mix(Hue(96, 118, 138), Hue(48, 50, 60), y / 63f); return new Color(c.R, c.G, c.B, ArtSheet.PublicLight); });

        private Art FloodArt() => Lay("civic.flood", 120, 72, (x, y) =>
        {
            float fx = x % 24 - 11.5f, fy = y % 24 - 11.5f, q = MathF.Sqrt(fx * fx + fy * fy);
            return q < 9.5f ? new Color((byte)255, (byte)252, (byte)238, ArtSheet.PublicLight) : Hue(96, 102, 114);
        });

        /// <summary>The Gyms' medallion, ours: a ring of eight rays round a ball's band, gold on the town's colour.</summary>
        private Art Medallion(Color colour) => Lay("civic.medal." + Hex(colour), 160, 160, (x, y) =>
        {
            float fx = x - 79.5f, fy = y - 79.5f, q = MathF.Sqrt(fx * fx + fy * fy), a = MathF.Atan2(fy, fx);
            Color gold = Hue(238, 204, 120), deep = Dim(colour, 0.72f);
            if (q > 72) return gold;
            if (q < 13) return Hue(252, 248, 236);
            if (q < 19) return Hue(56, 48, 48);
            if (MathF.Abs(fy) < 5f && q < 44) return Hue(56, 48, 48);
            if (q < 44) return fy < 0 ? gold : Hue(250, 246, 236);
            if (q < 49) return Hue(56, 48, 48);
            float ray = MathF.Abs(MathF.IEEERemainder(a, MathF.PI / 4f)) * q;
            return ray < (72 - q) * 0.42f ? gold : Tint(deep, 0.95f + 0.1f * Haze(x, y, 20, 8, 8, 171));
        });

        private Art BannerCloth(Color colour) => Lay("civic.banner." + Hex(colour), 64, 192, (x, y) =>
        {
            float fx = x - 31.5f, fy = y - 62f, q = MathF.Sqrt(fx * fx + fy * fy);
            // (a swallow's tail cut from its foot)
            if (y > 191 - 26 + MathF.Abs(fx) * 0.8f) return new Color((byte)0, (byte)0, (byte)0, (byte)0);
            if (x < 4 || x > 59 || y < 5) return Hue(238, 210, 140);
            if (q < 5) return Hue(252, 248, 236);
            if (q < 8 || q < 22 && MathF.Abs(fy) < 2.5f) return Dim(colour, 0.5f);
            if (q < 20) return fy < 0 ? Hue(238, 210, 140) : Hue(252, 248, 236);
            return Tint(colour, 0.94f + 0.08f * ((x + y) % 3 == 0 ? 0f : 1f));
        });
    }
}
