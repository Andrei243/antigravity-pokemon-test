using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The stages of a battle on the high places of other regions and in Lugia's cavern (style guide, "High places", "The stages"): the
/// Bell Tower's floor before its bell, the sand-coloured head of Sky Pillar with the stone serpent about it, the ridge of Mt. Silver,
/// and two islets in the lake under the Whirl Islands. GPU-free until they are uploaded.
/// </summary>
internal static partial class BattleArenas
{
    private static void HighStage(MeshBatches batches, SummitLook look)
    {
        switch (look)
        {
            case SummitLook.Roof: RoofStage(batches); break;
            case SummitLook.Pillar: PillarStage(batches); break;
            case SummitLook.Deep: DeepStage(batches); break;
            default: SilverStage(batches); break;
        }
    }

    // ------------------------------------------------------------------ the Bell Tower's roof

    private static void RoofStage(MeshBatches batches)
    {
        Color red = Rgb(196, 62, 50), redLight = Rgb(228, 98, 72), redDark = Rgb(120, 32, 40), gold = Rgb(232, 184, 88), goldLight = Rgb(255, 228, 146), goldDark = Rgb(158, 104, 52);
        CloudSea(batches, Rgb(150, 150, 196), Rgb(252, 236, 222));
        var side = Backdrop(batches);

        // The floor: boards that run across it, and a second floor behind, where the bell hangs
        var board = batches.For(SoftTextures.Land("rooffloor", Rgb(206, 150, 100), Rgb(226, 174, 120), Rgb(182, 126, 86), Rgb(232, 186, 132), 0.2f, SoftTextures.Grain.Drift), MeshPass.Ground);
        void Floor(float x0, float x1, float z0, float z1, int seed)
        {
            const float deep = 0.92f;
            side.Quad(new(x0, -0.1f, z1), new(x1, -0.1f, z1), new(x1, -0.1f, z0), new(x0, -0.1f, z0), default, default, default, default, Rgb(92, 52, 46), Vector3.UnitY);
            int row = 0;
            for (float z = z0; z < z1 - 0.01f; z += deep, row++)
                for (float x = x0 - 5f * Rand(row, seed, 5801); x < x1; x += 5f)
                {
                    float a = MathF.Max(x0, x + 0.02f), b = MathF.Min(x1, x + 4.98f), n = z + 0.02f, s = MathF.Min(z1, z + deep - 0.02f);
                    if (b <= a) continue;
                    var tint = MeshBuilder.Scale(Color.White, 0.84f + 0.16f * Rand(row, (int)MathF.Floor(x / 5f) + seed, 5803));
                    board.Quad(new(a, 0f, s), new(b, 0f, s), new(b, 0f, n), new(a, 0f, n), new(a / 9f, s), new(b / 9f, s), new(b / 9f, n), new(a / 9f, n), tint, Vector3.UnitY);
                }
        }
        const float west = -17.4f, east = 12.6f, north = -9.2f, south = 22f, mid = -2.4f, back = -23.8f;
        Floor(west, east, north, south, 1);
        Floor(mid - 6.4f, mid + 6.4f, back, north, 40);

        // A rail of lacquer about it, its posts capped with gold
        void Rail(Vector3 from, Vector3 to)
        {
            float run = Vector3.Distance(from, to);
            int n = Math.Max(1, (int)MathF.Round(run / 2.6f));
            bool across = MathF.Abs(to.X - from.X) > MathF.Abs(to.Z - from.Z);
            foreach (var (y, thick) in new[] { (0.46f, 0.07f), (1.04f, 0.1f) })
                side.Box(new(MathF.Min(from.X, to.X) - (across ? 0f : thick), y - thick, MathF.Min(from.Z, to.Z) - (across ? thick : 0f)), new(MathF.Max(from.X, to.X) + (across ? 0f : thick), y + thick, MathF.Max(from.Z, to.Z) + (across ? thick : 0f)), red);
            for (int i = 0; i <= n; i++)
            {
                var at = Vector3.Lerp(from, to, i / (float)n);
                side.Box(at + new Vector3(-0.16f, 0f, -0.16f), at + new Vector3(0.16f, 1.3f, 0.16f), redLight);
                side.Lathe(at + new Vector3(0f, 1.3f, 0f), new[] { new Vector2(0.24f, 0f), new Vector2(0.26f, 0.1f), new Vector2(0.14f, 0.2f), new Vector2(0.2f, 0.34f), new Vector2(0.02f, 0.56f) }, 10, k => k % 2 == 0 ? gold : goldLight);
            }
        }
        Rail(new(west, 0f, north), new(mid - 6.4f, 0f, north));
        Rail(new(mid + 6.4f, 0f, north), new(east, 0f, north));
        Rail(new(west, 0f, north), new(west, 0f, south));
        Rail(new(east, 0f, north), new(east, 0f, south));
        Rail(new(mid - 6.4f, 0f, back), new(mid + 6.4f, 0f, back));
        Rail(new(mid - 6.4f, 0f, back), new(mid - 6.4f, 0f, north));
        Rail(new(mid + 6.4f, 0f, back), new(mid + 6.4f, 0f, north));

        Platforms(batches, SceneTextures.RoofWheelSoft, gold);
        foreach (var (center, rad) in Discs()) Halo(batches, SoftTextures.GlowRing, center + new Vector3(0f, 0.05f, 0f), rad * 1.34f, Rgb(150, 92, 40), flat: true);

        // ------------------------------------------------------------ the bell in its house: four posts, two beams, a roof of glazed tiles
        var tiles = batches.For(SceneTextures.White);
        const float bz = -19f, half = 3.1f, eave = 3.55f;
        foreach (float px in new[] { -half, half })
            foreach (float pz in new[] { -2.3f, 2.3f })
            {
                tiles.Cylinder(new(mid + px, 0f, bz + pz), 0.36f, 0.32f, eave + 0.1f, 18, red);
                tiles.Lathe(new(mid + px, 0f, bz + pz), new[] { new Vector2(0.56f, 0f), new Vector2(0.56f, 0.28f), new Vector2(0.4f, 0.4f) }, 18, _ => gold);
            }
        foreach (float pz in new[] { -2.3f, 2.3f })
        {
            tiles.Box(new(mid - half - 0.9f, 3.06f, bz + pz - 0.18f), new(mid + half + 0.9f, 3.4f, bz + pz + 0.18f), redLight);
            tiles.Box(new(mid - half, 2.62f, bz + pz - 0.1f), new(mid + half, 2.8f, bz + pz + 0.1f), red);
            foreach (float px in new[] { -half - 0.9f, half + 0.9f }) tiles.Box(new(mid + px - 0.08f, 3.02f, bz + pz - 0.22f), new(mid + px + 0.08f, 3.44f, bz + pz + 0.22f), goldLight);
        }
        // (the bell: a lip, bands, and the loop it hangs by)
        var bell = new[] { new Vector2(1.34f, 0f), new Vector2(1.4f, 0.14f), new Vector2(1.24f, 0.34f), new Vector2(1.16f, 0.9f), new Vector2(1.18f, 0.98f), new Vector2(1.1f, 1.1f), new Vector2(1.02f, 1.9f), new Vector2(0.84f, 2.26f), new Vector2(0.4f, 2.48f), new Vector2(0.1f, 2.52f) };
        for (int k = 0; k < bell.Length; k++) bell[k] *= 0.84f;
        tiles.Lathe(new(mid, 0.5f, bz), bell, 36, k => k is 0 or 3 ? goldDark : k is 1 or 4 or 7 ? goldLight : gold);
        tiles.Cylinder(new(mid, 2.5f, bz), 0.09f, 0.09f, 1f, 8, redDark);
        Halo(batches, SceneTextures.LampGlow, new(mid, 1.7f, bz + 1.5f), 4f, Rgb(170, 120, 60));
        TiledRoof(tiles, new(mid, eave, bz), 5.3f, 3.9f, 2.6f, 1.75f, 0.6f);

        // Lanterns at the corners, and along the rail behind
        foreach (var at in new[] { new Vector3(west, 1.9f, north), new Vector3(mid - 6.4f, 1.9f, north), new Vector3(mid + 6.4f, 1.9f, north), new Vector3(east, 1.9f, north), new Vector3(west, 1.9f, 4.6f), new Vector3(east, 1.9f, 4.6f) })
        {
            tiles.Lathe(at, new[] { new Vector2(0.14f, 0f), new Vector2(0.16f, 0.08f), new Vector2(0.3f, 0.2f), new Vector2(0.36f, 0.44f), new Vector2(0.3f, 0.68f), new Vector2(0.16f, 0.8f), new Vector2(0.14f, 0.88f) }, 14, k => k is 0 or 5 ? redDark : k % 2 == 0 ? Rgb(255, 176, 92) : Rgb(255, 146, 74));
            Halo(batches, SceneTextures.LampGlow, at + new Vector3(0f, 0.44f, 0.4f), 1.9f, Rgb(214, 132, 66));
            Halo(batches, SceneTextures.LightPool, at with { Y = 0.05f }, 2.2f, Rgb(140, 78, 36), flat: true);
        }

        // ------------------------------------------------------------ out over the clouds: other towers, the sun low, and a bow of every colour
        foreach (var (x, z, s) in new[] { (-37f, -92f, 1.5f), (24f, -104f, 1.7f), (40f, -84f, 1.2f) })
            for (int k = 0; k < 3; k++)
            {
                float y = -7.4f + k * 4.1f * s, w = (4.6f - 0.9f * k) * s;
                side.Box(new(x - w * 0.5f, y - 2.6f * s, z - w * 0.5f), new(x + w * 0.5f, y + 0.1f, z + w * 0.5f), Mix(red, Rgb(226, 206, 214), 0.5f));
                TiledRoof(side, new(x, y, z), w, w * 0.8f, w * (k == 2 ? 0.12f : 0.6f), 1.5f * s, 0.5f * s, far: 0.5f);
            }
        Halo(batches, SceneTextures.LampGlow, new(6f, 13f, -108f), 34f, Rgb(255, 196, 120));
        var bow = batches.For(SceneTextures.White, MeshPass.Light);
        for (int k = 0; k < 7; k++)
        {
            float r0 = 20f + 0.95f * k, r1 = r0 + 1f;
            var hue = MeshBuilder.Scale(PagodaArt.Rainbow[Math.Min(13, 12 - k * 2)], 0.42f);
            for (int s = 0; s < 48; s++)
            {
                float a0 = MathF.PI * s / 48f, a1 = MathF.PI * (s + 1) / 48f;
                Vector3 P(float r, float a) => new(-14f + MathF.Cos(a) * r * 1.5f, -10.5f + MathF.Sin(a) * r, -116f);
                bow.Quad(P(r0, a1), P(r0, a0), P(r1, a0), P(r1, a1), default, default, default, default, hue, Vector3.UnitZ);
            }
        }
    }

    // A hipped roof of glazed tiles over a place: half its eaves' width and depth, half its ridge, how high it stands, and how far its corners are turned up
    private static void TiledRoof(MeshBuilder b, Vector3 at, float wide, float deep, float ridge, float high, float lift, float far = 0f)
    {
        Color haze = Rgb(226, 206, 214);
        Color Tile(Color c) => Mix(c, haze, far);
        Color light = Tile(Rgb(112, 194, 172)), body = Tile(Rgb(50, 134, 126)), dark = Tile(Rgb(24, 78, 88)), gold = Tile(Rgb(236, 190, 96)), goldLight = Tile(Rgb(255, 230, 150));
        const int down = 5;
        void Slope(Vector3 eaveL, Vector3 eaveR, Vector3 topL, Vector3 topR, Vector3 outward)
        {
            int ribs = Math.Max(4, (int)(Vector3.Distance(eaveL, eaveR) / (far > 0f ? 0.9f : 0.46f)));
            Vector3 P(float u, float t)
            {
                float turned = MathF.Pow(MathF.Abs(u * 2f - 1f), 3.4f) * lift * (1f - t) * (1f - t);
                return Vector3.Lerp(Vector3.Lerp(eaveL, eaveR, u), Vector3.Lerp(topL, topR, u), t) + new Vector3(0f, turned - 0.16f * high * MathF.Sin(MathF.PI * t), 0f);
            }
            for (int i = 0; i < ribs; i++)
                for (int k = 0; k < down; k++)
                {
                    float u0 = i / (float)ribs, um = (i + 0.55f) / ribs, u1 = (i + 1f) / ribs, t0 = k / (float)down, t1 = (k + 1f) / down;
                    b.Quad(P(u0, t0), P(um, t0), P(um, t1), P(u0, t1), default, default, default, default, body, light, outward);
                    b.Quad(P(um, t0), P(u1, t0), P(u1, t1), P(um, t1), default, default, default, default, dark, body, outward);
                }
            // (the eave: a lip of gold, and the dark under it)
            for (int i = 0; i < 16; i++)
            {
                Vector3 p = P(i / 16f, 0f), q = P((i + 1f) / 16f, 0f), drop = new(0f, -0.17f, 0f);
                b.Quad(p + drop, q + drop, q, p, default, default, default, default, gold, goldLight, outward);
            }
            // and a ridge down each hip
            foreach (float u in new[] { 0f, 1f })
                for (int k = 0; k < down; k++)
                {
                    Vector3 p = P(u, k / (float)down), q = P(u, (k + 1f) / down), across = Vector3.Normalize(eaveR - eaveL) * 0.14f, up = new(0f, 0.16f, 0f);
                    b.Quad(p - across, p + across, q + across + up, q - across + up, default, default, default, default, gold, goldLight, outward);
                }
        }
        Vector3 sw = at + new Vector3(-wide, 0f, deep), se = at + new Vector3(wide, 0f, deep), nw = at + new Vector3(-wide, 0f, -deep), ne = at + new Vector3(wide, 0f, -deep);
        Vector3 rw = at + new Vector3(-ridge, high, 0f), re = at + new Vector3(ridge, high, 0f);
        var n = new Vector3(0f, 0.8f, 0.6f);
        Slope(sw, se, rw, re, n);
        Slope(ne, nw, re, rw, new(0f, 0.8f, -0.6f));
        Slope(nw, sw, rw, rw, new(-0.6f, 0.8f, 0f));
        Slope(se, ne, re, re, new(0.6f, 0.8f, 0f));
        b.Box(rw + new Vector3(-0.2f, -0.1f, -0.16f), re + new Vector3(0.2f, 0.26f, 0.16f), gold);
        foreach (var end in new[] { rw, re }) b.Lathe(end + new Vector3(0f, 0.2f, 0f), new[] { new Vector2(0.3f, 0f), new Vector2(0.34f, 0.2f), new Vector2(0.12f, 0.5f), new Vector2(0.16f, 0.6f), new Vector2(0.02f, 0.95f) }, 10, k => k % 2 == 0 ? gold : goldLight);
    }

    // ------------------------------------------------------------------ the top of Sky Pillar

    private static void PillarStage(MeshBatches batches)
    {
        Color sand = Rgb(222, 184, 138), sandLight = Rgb(246, 220, 178), sandDark = Rgb(150, 108, 92), jade = Rgb(38, 150, 108), jadeLight = Rgb(118, 220, 162), jadeDark = Rgb(16, 84, 76), gold = Rgb(240, 206, 120);
        CloudSea(batches, Rgb(108, 150, 214), Rgb(240, 246, 255));
        var slab = batches.For(SoftTextures.Land("pillar", Rgb(222, 184, 138), Rgb(238, 206, 162), Rgb(194, 150, 112), Rgb(210, 176, 136), 0.25f, SoftTextures.Grain.Cracks), MeshPass.Ground);
        var side = Backdrop(batches);

        // ------------------------------------------------------------ the floor: courses of long stones, broken off about the edge
        const float deep = 2.1f, along = 3.7f;
        for (int j = -7; j <= 11; j++)
            for (int i = -7; i <= 6; i++)
            {
                float z = j * deep + 1f, x = (i + (j & 1) * 0.5f) * along - 1.6f, off = MathF.Sqrt(MathF.Pow((x + 2.6f) / 18f, 2f) + MathF.Pow((z - 5f) / 18f, 2f)) + 0.14f * (Rand(i, j, 5811) - 0.5f);
                float drop = 0f;
                if (off > 1f)
                {
                    if (off > 1.3f || Rand(i, j, 5813) > 0.6f) continue;
                    drop = (off - 1f) * 8f * (0.5f + Rand(i, j, 5815));
                }
                float y = -drop - 0.05f * Rand(i, j, 5817), w = along / 2f - 0.035f, d = deep / 2f - 0.035f, thick = 0.75f;
                var tint = MeshBuilder.Scale(Color.White, 0.84f + 0.16f * Rand(i, j, 5819));
                Vector3 a = new(x - w, y, z + d), b = new(x + w, y, z + d), c = new(x + w, y, z - d), e = new(x - w, y, z - d);
                slab.Quad(a, b, c, e, new(a.X / 4f, a.Z / 4f), new(b.X / 4f, b.Z / 4f), new(c.X / 4f, c.Z / 4f), new(e.X / 4f, e.Z / 4f), tint, Vector3.UnitY);
                if (off < 1f)
                    side.Quad(new(x - along / 2f, -0.11f, z + deep / 2f), new(x + along / 2f, -0.11f, z + deep / 2f), new(x + along / 2f, -0.11f, z - deep / 2f), new(x - along / 2f, -0.11f, z - deep / 2f), default, default, default, default, Rgb(124, 86, 78), Vector3.UnitY);
                var under = new Vector3(0f, -thick, 0f);
                foreach (var (p, q, n) in new[] { (a, b, Vector3.UnitZ), (b, c, Vector3.UnitX), (c, e, -Vector3.UnitZ), (e, a, -Vector3.UnitX) })
                    side.Quad(p + under, q + under, q, p, default, default, default, default, sandDark, sand, n);
                if (off > 0.8f) side.Lathe(new Vector3(x, y - thick, z), new[] { new Vector2(0.02f, -1f - 2.4f * Rand(i, j, 5821)), new Vector2(0.8f, -0.6f), new Vector2(1.5f, 0f) }, 7, k => k == 0 ? sandDark : sand);
            }

        Platforms(batches, SceneTextures.PillarWheelSoft, gold);
        foreach (var (center, rad) in Discs()) Halo(batches, SoftTextures.GlowRing, center + new Vector3(0f, 0.05f, 0f), rad * 1.34f, Rgb(40, 150, 100), flat: true);

        // ------------------------------------------------------------ the serpent of stone: it goes in and out of the floor all the way across behind the field
        var body = batches.For(SceneTextures.White);
        (float X, float Z, float R, float Thick, float Lean)[] hoops = { (-13.6f, -6.4f, 1.25f, 0.42f, 0.1f), (-9.6f, -9.4f, 1.9f, 0.62f, -0.16f), (-3.9f, -12f, 2.9f, 0.86f, 0.05f), (3.1f, -11.4f, 2.5f, 0.78f, 0.2f), (8.5f, -8.2f, 1.7f, 0.56f, -0.1f) };
        foreach (var (x, z, r, thick, lean) in hoops) Hoop(new(x, -0.2f, z), r, thick, lean);
        void Hoop(Vector3 at, float r, float thick, float lean)
        {
            const int steps = 26, round = 12;
            Vector3 along = new(MathF.Cos(lean), 0f, MathF.Sin(lean)), across = new(-along.Z, 0f, along.X);
            (Vector3 P, Vector3 N) On(float a, float b, float t)
            {
                var spine = along * -MathF.Cos(a) + Vector3.UnitY * MathF.Sin(a);
                var n = spine * MathF.Cos(b) + across * MathF.Sin(b);
                return (at + spine * r * 1.12f + n * t, n);
            }
            for (int s = 0; s < steps; s++)
            {
                float a0 = MathF.PI * s / steps, a1 = MathF.PI * (s + 1) / steps;
                for (int k = 0; k < round; k++)
                {
                    float b0 = MathF.Tau * k / round, b1 = MathF.Tau * (k + 1) / round, bm = (b0 + b1) / 2f;
                    // (jade plates down its back, each overlapping the next; its belly is the stone)
                    bool back = MathF.Cos(bm) > -0.25f, belt = MathF.Abs(MathF.Cos(bm) + 0.1f) < 0.2f;
                    float t0 = thick * (back ? 1.09f : 1f), t1 = thick * (back ? 1f : 1f);
                    var (p0, n) = On(a0, b0, t0);
                    var (p1, _) = On(a0, b1, t0);
                    var (p2, _) = On(a1, b1, t1);
                    var (p3, _) = On(a1, b0, t1);
                    b0 = (k + s) % 2;
                    body.Quad(p0, p1, p2, p3, default, default, default, default, belt ? gold : back ? b0 > 0f ? jade : Mix(jade, jadeDark, 0.35f) : sand, belt ? gold : back ? jadeLight : sandLight, n);
                }
                if (s % 3 == 1 && s > 2 && s < steps - 2)
                {
                    var (foot, up) = On(a0, 0f, thick);
                    var run = Vector3.Normalize(Vector3.Cross(up, across));
                    Vector3 tip = foot + up * thick * 0.95f + run * thick * 0.25f;
                    body.Tri(foot - run * thick * 0.42f + across * 0.1f, foot + run * thick * 0.42f + across * 0.1f, tip, default, default, default, gold, across);
                    body.Tri(foot + run * thick * 0.42f - across * 0.1f, foot - run * thick * 0.42f - across * 0.1f, tip, default, default, default, gold, -across);
                }
            }
            foreach (float end in new[] { -1f, 1f })
                for (int k = 0; k < 7; k++)
                {
                    float a = k * MathF.Tau / 7f;
                    StageLand.Boulder(body, at + along * end * r * 1.12f + new Vector3(MathF.Cos(a) * thick * 1.25f, 0.2f, MathF.Sin(a) * thick * 1.25f), 0.26f + 0.2f * Rand(k, (int)(at.X * 7f), 5823), 860 + k, sandDark, sand, sandLight);
                }
        }

        // Three stones on their stands: the sky's in the middle, the land's and the sea's before it
        foreach (var (x, z, high, gem, glow) in new[] { (-3.9f, -9.3f, 1.05f, Rgb(120, 255, 186), Rgb(40, 190, 120)), (-16.2f, 1.5f, 1.2f, Rgb(255, 132, 100), Rgb(200, 62, 50)), (11.2f, 1.2f, 1.2f, Rgb(120, 190, 255), Rgb(46, 110, 220)) })
        {
            body.Box(new(x - 0.8f, 0f, z - 0.8f), new(x + 0.8f, high * 0.3f, z + 0.8f), sand);
            body.Box(new(x - 0.56f, high * 0.3f, z - 0.56f), new(x + 0.56f, high, z + 0.56f), sandLight);
            body.Box(new(x - 0.66f, high, z - 0.66f), new(x + 0.66f, high + 0.14f, z + 0.66f), gold);
            Crystal(body, new(x, high + 1.05f, z), 0.48f, 0.9f, gem, glow);
            Halo(batches, SceneTextures.LampGlow, new(x, high + 1.05f, z + 0.5f), 2.6f, Mix(glow, Rgb(20, 20, 40), 0.15f));
            Halo(batches, SceneTextures.LightPool, new(x, 0.06f, z), 2.8f, Mix(glow, Rgb(20, 20, 40), 0.45f), flat: true);
        }
        // What is left of the walls
        foreach (var (x, z, high) in new[] { (-19f, -4f, 3.2f), (13.6f, -4.4f, 2.4f), (-19.6f, 7.4f, 1.6f), (15f, 7f, 3f) })
        {
            body.Box(new(x - 1f, -0.1f, z - 0.9f), new(x + 1f, high, z + 0.9f), sand);
            body.Box(new(x - 1.12f, high - 0.5f, z - 1f), new(x + 1.12f, high - 0.24f, z + 1f), jade);
            body.Box(new(x - 1.1f, high, z - 1f), new(x + 1.1f, high + 0.16f, z + 1f), sandLight);
        }

        // ------------------------------------------------------------ pieces of it that never came down, and the world's other tops far under
        var afloat = batches.For(SceneTextures.SummitAfloatSoft, MeshPass.Ground);
        foreach (var (kind, x, y, z, high) in new[] { (0, -22f, -1.8f, -17f, 7f), (1, 17f, -1f, -18f, 6f), (2, -12f, 5f, -34f, 4.6f), (1, 9f, 6.4f, -40f, 6f), (0, 31f, 2.4f, -44f, 12f), (0, -38f, 2.6f, -46f, 12f), (2, 3f, 9.5f, -56f, 5f) })
        {
            var p = SummitArt.Islets[kind];
            const float w = SummitArt.AfloatWide, h = SummitArt.AfloatHigh;
            Card(afloat, new Vector3(x, y, z), high * p.W / p.H, high, p.X / w, p.Y / h, (p.X + p.W) / w, (p.Y + p.H) / h, Mix(Rgb(255, 212, 160), Rgb(226, 234, 250), Math.Clamp((-z - 10f) / 90f, 0f, 0.5f)));
        }
    }

    // ------------------------------------------------------------------ Mt. Silver

    /// <summary>Where the fire burns in the camp on Mt. Silver's stage (<see cref="ArenaFx"/> has it burn).</summary>
    public static readonly Vector3 SilverFire = new(-4.9f, 0f, -3.1f);

    private static void SilverStage(MeshBatches batches)
    {
        Color foot = Rgb(70, 78, 118), mid = Rgb(120, 130, 168), lit = Rgb(190, 202, 228), snow = Rgb(240, 245, 255);
        CloudSea(batches, Rgb(124, 150, 206), Rgb(232, 240, 252));
        // The ridge: trodden snow, falling away all round in snow and bare rock
        var ground = batches.For(SoftTextures.Land("silver", Rgb(222, 232, 248), Rgb(242, 247, 255), Rgb(192, 208, 236), Rgb(176, 196, 232), 0.35f, SoftTextures.Grain.Drift), MeshPass.Ground);
        const int rings = 20, segments = 64;
        (Vector3 P, float R) At(int ring, int s)
        {
            float a = (s % segments) * MathF.Tau / segments, r = ring * 1.75f, over = MathF.Max(0f, r - 22f - 2.4f * (Rand(s % segments / 3, 0, 5831) - 0.5f));
            float y = -0.16f * over * over * (0.7f + 0.6f * Rand(s % segments / 2, ring, 5833)) + (ring > 2 && over <= 0f ? 0.1f * (Rand(s % segments, ring, 5835) - 0.7f) : 0f);
            return (new(-2.6f + MathF.Cos(a) * r, MathF.Max(-12f, y), 5f + MathF.Sin(a) * r), over);
        }
        for (int ring = 0; ring < rings; ring++)
            for (int s = 0; s < segments; s++)
            {
                var (a, oa) = At(ring, s);
                var (b, _) = At(ring, s + 1);
                var (c, oc) = At(ring + 1, s + 1);
                var (d, _) = At(ring + 1, s);
                var tint = oc > 2.5f && Rand(s / 2, ring, 5837) < 0.45f ? mid : Mix(Color.White, Rgb(206, 220, 246), 0.5f * Rand(s / 4, ring, 5839));
                Vector2 T(Vector3 p) => new(p.X / 6f, p.Z / 6f);
                ground.Tri(a, d, c, T(a), T(d), T(c), tint, Vector3.UnitY);
                ground.Tri(a, c, b, T(a), T(c), T(b), tint, Vector3.UnitY);
            }
        Platforms(batches, SceneTextures.SilverWheelSoft, Rgb(206, 222, 246));
        Rubble(batches, foot, mid, snow, snow, 0.9f);

        // ------------------------------------------------------------ the summit's crags, and drifts at their feet
        var rock = Backdrop(batches);
        foreach (var (x, z, w, h, seed) in new[] { (-2.2f, -17.5f, 4.6f, 6.9f, 871), (-8.6f, -14.6f, 3.2f, 5f, 872), (4.4f, -14.6f, 3.3f, 5.6f, 873), (-14.2f, -10.6f, 2.5f, 3.9f, 874), (9.6f, -10.4f, 2.4f, 4.1f, 875), (-18.6f, -3.4f, 1.9f, 2.9f, 876), (13.8f, -3.8f, 1.8f, 2.8f, 877) })
        {
            Horn(rock, new(x, -0.4f, z), w, h, seed, foot, mid, lit, snow);
            StageLand.Mound(rock, new(x - 0.3f, -0.15f, z + w * 0.75f), new(w * 1.35f, 0.42f + h * 0.05f, w * 0.6f), seed + 20, Rgb(196, 212, 240), snow, null, 0.2f);
        }
        foreach (var (x, z, r, h, seed) in new[] { (-5.6f, -11.8f, 0.42f, 1.9f, 881), (-5f, -11.4f, 0.28f, 1.1f, 886), (1.4f, -12f, 0.4f, 1.7f, 882), (7.2f, -11.2f, 0.42f, 1.9f, 883), (-11.6f, -8.6f, 0.36f, 1.5f, 884), (11.6f, -6.6f, 0.32f, 1.3f, 885) })
            StageLand.Spike(rock, new(x, -0.05f, z), r, h, seed, Rgb(70, 130, 196), Rgb(128, 196, 236), Rgb(226, 246, 255));

        // ------------------------------------------------------------ a camp: whoever waits up here has been here for years
        var cloth = batches.For(SceneTextures.White);
        var tent = new Vector3(-7.9f, 0f, -4.6f);
        const int gores = 16;
        for (int s = 0; s < gores; s++)
            for (int k = 0; k < 6; k++)
            {
                float a0 = s * MathF.Tau / gores, a1 = (s + 1) * MathF.Tau / gores, h0 = k * MathF.PI / 12f, h1 = (k + 1) * MathF.PI / 12f;
                Vector3 P(float a, float h) => tent + new Vector3(MathF.Cos(a) * MathF.Cos(h) * 1.95f, MathF.Sin(h) * 1.6f, MathF.Sin(a) * MathF.Cos(h) * 1.6f);
                // (its mouth looks to the fire, lit from within)
                bool mouth = s is 2 or 3 && k < 3;
                var colour = mouth ? Rgb(255, 206, 128) : s / 2 % 2 == 0 ? Rgb(216, 62, 58) : Rgb(244, 244, 250);
                cloth.Quad(P(a1, h0), P(a0, h0), P(a0, h1), P(a1, h1), default, default, default, default, colour, P((a0 + a1) / 2f, h0) - tent);
            }
        var fire = SilverFire;
        for (int k = 0; k < 9; k++) StageLand.Boulder(cloth, fire + new Vector3(MathF.Cos(k * 0.7f) * 0.62f, 0f, MathF.Sin(k * 0.7f) * 0.5f), 0.17f, 890 + k, foot, mid, lit);
        for (int k = 0; k < 4; k++) cloth.Cone(fire + new Vector3(0.2f * MathF.Cos(k * 1.6f), 0f, 0.16f * MathF.Sin(k * 1.6f)), 0.16f, 0.4f, Rgb(112, 70, 52), 6);
        Halo(batches, SceneTextures.LampGlow, fire + new Vector3(0f, 0.6f, 0.3f), 2.8f, Rgb(255, 160, 76));
        Halo(batches, SceneTextures.LightPool, fire + new Vector3(0f, 0.07f, 0f), 3.6f, Rgb(214, 118, 50), flat: true);

        // Other summits out of the clouds, along the horizon
        for (int i = 0; i < 9; i++)
        {
            float x = -88f + i * 22f + 8f * Rand(i, 2, 5841), z = -84f - 16f * Rand(i, 3, 5841);
            Horn(rock, new(x, -9f, z), 11f + 5f * Rand(i, 4, 5841), 15f + 7f * Rand(i, 1, 5841), 840 + i, Rgb(128, 146, 190), Rgb(150, 168, 208), Rgb(184, 200, 230), Rgb(226, 234, 250));
        }
    }

    // A horn of rock: ribs that run to one sharp head, snow lying in the gullies between them and all over its top
    private static void Horn(MeshBuilder b, Vector3 at, float wide, float high, int seed, Color foot, Color mid, Color lit, Color snow)
    {
        const int sides = 15, rings = 9;
        float leanX = wide * 0.5f * (Rand(seed, 1, 5861) - 0.5f), leanZ = wide * 0.3f * (Rand(seed, 2, 5861) - 0.5f);
        Vector3 P(int ring, int side)
        {
            int s = side % sides;
            float t = ring / (float)rings, a = (s + 0.5f * (Rand(seed, s, 5863) - 0.5f)) * MathF.Tau / sides + 0.3f * t;
            float rib = s % 2 == 0 ? 1.06f + 0.2f * Rand(seed, s, 5865) : 0.74f + 0.14f * Rand(seed, s, 5865);
            float r = wide * (rib + (1f - rib) * t * t) * (MathF.Pow(1f - t, 1.22f) + (ring < rings ? 0.03f * MathF.Sin(ring * 2.3f + seed) : 0f)) * (1f + 0.14f * (Rand(seed * 31 + s, ring, 5867) - 0.5f));
            float y = high * (t + (ring is > 0 and < rings ? 0.05f * (Rand(seed * 17 + s, ring, 5869) - 0.5f) : 0f));
            return at + new Vector3(MathF.Sin(a) * r + leanX * t * t, y, MathF.Cos(a) * r * 0.82f + leanZ * t * t);
        }
        for (int k = 0; k < rings; k++)
            for (int s = 0; s < sides; s++)
            {
                Vector3 p = P(k, s), q = P(k, s + 1), u = P(k + 1, s + 1), v = P(k + 1, s);
                var n = Vector3.Cross(q - p, v - p);
                n = n.LengthSquared() < 1e-8f ? Vector3.UnitY : Vector3.Normalize(n);
                float t = (k + 0.5f) / rings;
                // (it lies on the side the wind leaves alone, and lower down in drifts)
                bool white = s % 2 == 1 && Rand(seed * 13 + s, k / 2, 5871) < 0.34f + 0.6f * t || t > 0.84f || Rand(seed * 7 + s, k, 5873) < 0.1f;
                var body = Mix(foot, mid, Math.Clamp(t * 2.2f, 0f, 1f));
                var colour = white ? Mix(snow, Rgb(188, 206, 240), 0.35f * Rand(seed + s, k, 5875)) : s % 4 == 0 ? Mix(body, lit, 0.55f) : body;
                b.Quad(p, q, u, v, default, default, default, default, colour, n);
            }
    }

    // ------------------------------------------------------------------ Lugia's cavern

    /// <summary>Where the water falls behind a battle in Lugia's cavern: round its back, at an angle from straight behind (<see cref="ArenaFx"/> has it run).</summary>
    public static Vector3 FallsFoot(float angle) => new(-2.6f + MathF.Sin(angle) * 25f, -0.1f, 5f - MathF.Cos(angle) * 25f);

    private static void DeepStage(MeshBatches batches)
    {
        Color foot = Rgb(32, 42, 78), mid = Rgb(66, 84, 130), lit = Rgb(124, 150, 192), aqua = Rgb(120, 222, 250), silver = Rgb(206, 222, 240);
        var water = batches.For(SoftTextures.DarkWater, MeshPass.SoftWater);
        const int rings = 12, segments = 48;
        for (int r = 0; r < rings; r++)
            for (int s = 0; s < segments; s++)
            {
                float a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments, r0 = 60f * r / rings, r1 = 60f * (r + 1) / rings;
                Vector3 P(float rr, float a) => new(MathF.Cos(a) * rr, 0f, MathF.Sin(a) * rr - 4f);
                var calm = new Color(0, 0, 0, 255);
                water.Tri(P(r0, a0), P(r1, a1), P(r1, a0), default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, calm, calm, calm);
                water.Tri(P(r0, a0), P(r0, a1), P(r1, a1), default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, calm, calm, calm);
            }

        // ------------------------------------------------------------ the water that comes down all round, out of the dark
        var fall = Backdrop(batches);
        const int strips = 420;
        for (int i = 0; i < strips; i++)
        {
            float a0 = -2.1f + 4.2f * i / strips, a1 = -2.1f + 4.2f * (i + 1) / strips, bright = 0.5f * (0.5f + 0.5f * MathF.Sin(i * 0.37f + 2.1f * MathF.Sin(i * 0.083f))) + 0.5f * Rand(i, 1, 5851), stand = 0.16f * Rand(i, 2, 5851);
            Vector3 p = FallsFoot(a0), q = FallsFoot(a1), inward = Vector3.Normalize(new Vector3(-2.6f, 0f, 5f) - p) * stand;
            p += inward; q += inward;
            bright = bright > 0.8f ? 1f : bright * bright;
            var low = Mix(Rgb(40, 92, 168), Rgb(206, 236, 254), bright);
            var middle = Mix(Rgb(18, 48, 110), Rgb(104, 160, 216), bright);
            Vector3 up = new(0f, 3.6f, 0f), top = new(0f, 10.5f, 0f);
            fall.Quad(p, q, q + up, p + up, default, default, default, default, low, middle, inward);
            fall.Quad(p + up, q + up, q + top, p + top, default, default, default, default, middle, Rgb(6, 12, 34), inward);
        }
        for (int i = 0; i < 40; i++)
        {
            var at = FallsFoot(-1.9f + 3.8f * i / 39f);
            StageLand.Cloud(fall, at + Vector3.Normalize(new Vector3(-2.6f, 0f, 5f) - at) * 1.2f + new Vector3(0f, -0.5f, 0f), 1.1f + 0.8f * Rand(i, 1, 5853), 900 + i, Rgb(84, 130, 190), Rgb(206, 232, 250), 0.9f);
        }

        // ------------------------------------------------------------ the two islets, and the ring of rocks
        foreach (var (center, rad) in Discs())
        {
            batches.For(SceneTextures.White).Lathe(center, new[] { new Vector2(rad * 1.2f, -0.6f), new Vector2(rad * 1.12f, 0.02f), new Vector2(rad * 1.03f, Top * 0.6f), new Vector2(rad * 0.97f, Top) }, 48, i => i <= 1 ? foot : mid);
            Platform(batches, center, rad, SceneTextures.DeepWheelSoft, silver);
            Foam(water, center, rad * 1.12f, rad * 1.7f);
            Halo(batches, SoftTextures.GlowRing, center + new Vector3(0f, 0.05f, 0f), rad * 1.5f, Rgb(50, 140, 190), flat: true);
        }
        Rubble(batches, foot, mid, lit, null, 1.3f);
        var stone = batches.For(SceneTextures.White);
        for (int i = 0; i < 30; i++)
        {
            float a = -2.25f + 4.5f * i / 29f + 0.06f * (Rand(i, 1, 5855) - 0.5f), r = 13.6f + 2.6f * Rand(i, 2, 5855), s = 0.9f + 0.9f * Rand(i, 3, 5855);
            var at = new Vector3(-2.6f + MathF.Sin(a) * r, -0.15f, 5f - MathF.Cos(a) * r);
            if (i % 5 == 2)
            {
                for (int k = 0; k < 4; k++)
                    Crystal(stone, at + new Vector3(0.55f * MathF.Cos(k * 1.9f), 0.5f + 0.35f * (k == 0 ? 2f : Rand(i, k, 5857)), 0.5f * MathF.Sin(k * 1.9f)), 0.3f, k == 0 ? 1.7f : 0.9f + 0.4f * Rand(i, k, 5859), Rgb(190, 234, 255), Rgb(52, 118, 210));
                Halo(batches, SceneTextures.LampGlow, at + new Vector3(0f, 1.3f, 0.7f), 2.7f, Rgb(70, 150, 200));
            }
            else StageLand.Crag(stone, at, new(s * 0.62f, s * 1.5f, s * 0.55f), foot, mid, lit, 920 + i, 0.5f);
            Foam(water, at with { Y = 0f }, s * 0.7f, s * 1.4f);
        }
        // The two birds of stone that watch the pool
        foreach (var (x, turned) in new[] { (-7.4f, false), (4.7f, true) })
        {
            const float size = 0.66f;
            var cut = new MeshBuilder();
            var eye = SeaBird(cut, Vector3.Zero, turned ? -1f : 1f, foot, mid, lit, silver) * size + new Vector3(x, 0f, -7f);
            stone.Append(cut, Matrix4x4.CreateScale(size) * Matrix4x4.CreateTranslation(x, 0f, -7f));
            Foam(water, new(x, 0f, -7f), 1f, 1.9f);
            Halo(batches, SceneTextures.LampGlow, eye, 0.9f, aqua);
        }
        // The light that comes down on the pool from a hole in the roof
        Card(batches.For(SceneTextures.ShaftSoft, MeshPass.Light), new(-0.2f, -0.5f, -2.6f), 7.6f, 11f, 0f, 0f, 1f, 1f, Rgb(150, 190, 214));
        Halo(batches, SceneTextures.LampGlow, new(0f, 0.03f, 0f), 6.5f, Rgb(70, 130, 170), flat: true);
    }

    // A great sea-bird cut in stone on a stand, its wings let down like hands at its sides, looking in over the water; gives back where its eye is
    private static Vector3 SeaBird(MeshBuilder b, Vector3 at, float way, Color foot, Color mid, Color lit, Color silver)
    {
        Color Shade(int k) => k < 3 ? Mix(foot, mid, 0.4f) : k < 6 ? mid : Mix(mid, lit, 0.8f);
        b.Lathe(at, new[] { new Vector2(1.5f, -0.5f), new Vector2(1.42f, 0.26f), new Vector2(1.16f, 0.36f), new Vector2(1.1f, 0.74f), new Vector2(1.18f, 0.78f), new Vector2(1.18f, 0.9f), new Vector2(0.02f, 0.92f) }, 26, k => k is 3 or 4 ? silver : k < 2 ? foot : mid);
        // the body, its tail behind, and the neck in one long bow
        b.Ellipsoid(at + new Vector3(0f, 2f, 0f), new(0.84f, 1.2f, 0.72f), Shade, 20, 10);
        b.Ellipsoid(at + new Vector3(-way * 0.72f, 1.35f, 0f), new(0.34f, 0.72f, 0.3f), Shade, 14, 9);
        b.Ellipsoid(at + new Vector3(way * 0.16f, 1.86f, 0.3f), new(0.6f, 0.86f, 0.52f), _ => Mix(lit, silver, 0.45f), 16, 9);
        Vector3 head = default;
        for (int k = 0; k <= 26; k++)
        {
            float t = k / 26f, r = 0.5f - 0.26f * t;
            head = at + new Vector3(way * (0.1f - 0.34f * MathF.Sin(MathF.PI * t) + 0.34f * t), 2.7f + 1.72f * t, 0f);
            b.Ellipsoid(head, new(r, r * 1.05f, r * 0.94f), Shade, 14, 8);
        }
        head += new Vector3(way * 0.14f, 0.14f, 0f);
        b.Ellipsoid(head, new(0.4f, 0.31f, 0.3f), Shade, 16, 9);
        void Spine(Vector3 from, Vector3 to, float thick, Color colour)
        {
            var run = Vector3.Normalize(to - from);
            Vector3 u = Vector3.Normalize(Vector3.Cross(run, Vector3.UnitZ)) * thick, v = Vector3.Normalize(Vector3.Cross(u, run)) * thick;
            var ring = new[] { from + u, from + v, from - u, from - v };
            for (int k = 0; k < 4; k++)
            {
                Vector3 p = ring[k], q = ring[(k + 1) % 4], n = Vector3.Normalize(p + q - from * 2f);
                // (either way about: a spine is seen from both sides of the pool)
                b.Tri(p, q, to, default, default, default, Mix(colour, foot, 0.14f * k), n);
            }
        }
        Spine(head + new Vector3(way * 0.24f, 0f, 0f), head + new Vector3(way * 1.02f, -0.16f, 0f), 0.17f, silver);
        Spine(head + new Vector3(-way * 0.1f, 0.16f, 0.12f), head + new Vector3(-way * 1.05f, 0.62f, 0.2f), 0.1f, lit);
        Spine(head + new Vector3(-way * 0.1f, 0.16f, -0.12f), head + new Vector3(-way * 1.05f, 0.5f, -0.2f), 0.1f, lit);
        // each wing three long feathers, hanging from the shoulder
        for (int k = 0; k < 4; k++)
            b.Ellipsoid(at + new Vector3(-way * (0.62f - 0.34f * k), 1.72f - 0.1f * MathF.Abs(k - 1.4f), 0.66f + 0.05f * k), new(0.2f, 0.98f - 0.08f * k, 0.13f), j => j < 2 ? silver : Shade(j), 12, 9);
        b.Ellipsoid(at + new Vector3(-way * 0.1f, 2.66f, 0.5f), new(0.74f, 0.32f, 0.28f), Shade, 16, 8);
        return head + new Vector3(way * 0.14f, 0.05f, 0.4f);
    }
}
