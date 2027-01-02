using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What stands on the high places of other regions (style guide, "High places"): the Bell Tower's eaves, rails, gilded birds and the
/// storeys under its roof; the wall between Sky Pillar's courts and the stone serpents at the neck of it; the head of Mt. Silver, the
/// poles along its path, and the camp by it. No GPU calls.
/// </summary>
internal sealed partial class MapScene
{
    private void AddAbroad(Summit plan, MeshBatches batches, KitBuilder kit)
    {
        switch (plan.Look)
        {
            case SummitLook.Roof:
                if (content.Contains((int)Summit.RoofX, (int)Summit.RoofZ)) AddPagoda(batches, kit);
                break;
            case SummitLook.Pillar:
                AddSummitEdges(plan, batches);
                AddPillarCourts(plan, kit);
                break;
            case SummitLook.Deep:
                AddSummitEdges(plan, batches);
                AddCavern(plan, kit);
                break;
            default:
                // (its flanks go out into the clouds by themselves: there is no edge to them)
                AddSilver(kit);
                break;
        }
    }

    // ------------------------------------------------------------------ the Bell Tower

    // The drawn height of the Bell Tower's roof at a point
    private float RoofY(float x, float z) => Relief.At(Map, Summit.RoofX, Summit.RoofZ + 2f) - Summit.RoofDown(x, z);

    // A tile of its slopes, laid at their own heights and parted along the hip where one goes through it
    private void AddRoofTile(MeshBuilder b, int tx, int ty, float u0, float v0, float u1, float v1)
    {
        float mx = tx + 0.5f - Summit.RoofX, mz = ty + 0.5f - Summit.RoofZ;
        Vector3 sw = new(tx, RoofY(tx, ty + 1), ty + 1), se = new(tx + 1, RoofY(tx + 1, ty + 1), ty + 1), ne = new(tx + 1, RoofY(tx + 1, ty), ty), nw = new(tx, RoofY(tx, ty), ty);
        Vector2 tsw = new(u0, v1), tse = new(u1, v1), tne = new(u1, v0), tnw = new(u0, v0);
        // (each side leans its own way in the light, though less than it would in life)
        static Vector3 Leaning(float x, float z) => MathF.Max(MathF.Abs(x), MathF.Abs(z)) < Summit.RoofFloor ? Up
            : Vector3.Normalize(MathF.Abs(x) > MathF.Abs(z) ? new Vector3(x < 0f ? -0.45f : 0.45f, 1f, 0f) : new Vector3(0f, 1f, z < 0f ? -0.45f : 0.45f));
        if (mx * mz > 0f)
        {
            b.Tri(sw, se, nw, tsw, tse, tnw, Color.White, Leaning(mx - 0.2f, mz + 0.2f));
            b.Tri(se, ne, nw, tse, tne, tnw, Color.White, Leaning(mx + 0.2f, mz - 0.2f));
        }
        else
        {
            b.Tri(sw, se, ne, tsw, tse, tne, Color.White, Leaning(mx + 0.2f, mz + 0.2f));
            b.Tri(sw, ne, nw, tsw, tne, tnw, Color.White, Leaning(mx - 0.2f, mz - 0.2f));
        }
    }

    /// <summary>How far under the floor of the roof the next storey's roof begins and falls, and the one under that.</summary>
    private static readonly (float Down, float Falls, float Wide)[] Storeys = { (7.4f, 0.5f, 1f), (16.6f, 0.46f, 1.13f) };

    private void AddPagoda(MeshBatches batches, KitBuilder kit)
    {
        const float mx = Summit.RoofX, mz = Summit.RoofZ, texel = KitBuilder.Texel;
        float floor = Relief.At(Map, mx, mz + 2f);

        // The eaves along the south, drawn to the texel: a board, the ends of the rafters, and shade
        var eave = batches.For(SceneTextures.PagodaEave, MeshPass.Ground);
        float South(float off)
        {
            float a = MathF.Abs(off), d = Summit.RoofSide;
            for (int i = 0; i < 6; i++) d = Summit.Eaves(MathF.Min(1f, a / d));
            return MathF.Max(d, a);
        }
        const float step = 0.125f;
        for (float off = -Summit.RoofCorner; off < Summit.RoofCorner - 0.001f; off += step)
        {
            float d0 = South(off), d1 = South(off + step), x0 = mx + off, x1 = x0 + step;
            float y0 = RoofY(x0, mz + d0), y1 = RoofY(x1, mz + d1), deep = PagodaArt.EaveDeep * texel * VS;
            float u0 = (off + 16f) * GroundBaker.ArtTile / PagodaArt.EaveWide, u1 = (off + 16f + step) * GroundBaker.ArtTile / PagodaArt.EaveWide;
            eave.Quad(new(x0, y0 - deep, mz + d0), new(x1, y1 - deep, mz + d1), new(x1, y1, mz + d1), new(x0, y0, mz + d0), new(u0, 1f), new(u1, 1f), new(u1, 0f), new(u0, 0f), Color.White, KitBuilder.FrontNormal);
        }

        // The storeys under it: each a roof wider than the last, and the wall it springs from
        var lower = batches.For(SceneTextures.PagodaLower, MeshPass.Ground);
        var wall = batches.For(SceneTextures.PagodaWall, MeshPass.Ground);
        int storey = 0;
        foreach (var (down, falls, wide) in Storeys)
        {
            const int half = PagodaArt.LowerHalf, hole = PagodaArt.LowerHole;
            float top = floor - down;
            var haze = storey++ == 0 ? new Color(226, 226, 238, 255) : new Color(168, 178, 216, 255);
            float Level(float x, float z)
            {
                float ax = MathF.Abs(x), az = MathF.Abs(z), m = MathF.Max(ax, az), corner = m < 0.01f ? 0f : MathF.Min(ax, az) / m, c = corner * corner * corner * corner;
                float t = Math.Clamp((m - hole) / 5f, 0f, 1.2f);
                return top - falls * (m - hole) * wide + 1.5f * c * t * t;
            }
            for (int z = -half; z < half; z++)
                for (int x = -half; x < half; x++)
                {
                    if (Math.Max(Math.Max(x + 1, -x), Math.Max(z + 1, -z)) <= hole) continue;
                    Vector3 P(int px, int pz) => new(mx + px * wide, Level(px, pz), mz + pz * wide);
                    Vector2 U(int px, int pz) => new((px + half) / (2f * half), (pz + half) / (2f * half));
                    // (the light as it falls on a slope: brighter to the north and the west)
                    var normal = Math.Abs(x + 0.5f) > Math.Abs(z + 0.5f) ? new Vector3(x < 0 ? -0.42f : 0.42f, 0.9f, 0f) : new Vector3(0f, 0.9f, z < 0 ? -0.42f : 0.42f);
                    // (parted along the hip where one goes through it)
                    if ((x + 0.5f) * (z + 0.5f) > 0f)
                    {
                        lower.Tri(P(x, z + 1), P(x + 1, z + 1), P(x, z), U(x, z + 1), U(x + 1, z + 1), U(x, z), haze, normal);
                        lower.Tri(P(x + 1, z + 1), P(x + 1, z), P(x, z), U(x + 1, z + 1), U(x + 1, z), U(x, z), haze, normal);
                    }
                    else
                    {
                        lower.Tri(P(x, z + 1), P(x + 1, z + 1), P(x + 1, z), U(x, z + 1), U(x + 1, z + 1), U(x + 1, z), haze, normal);
                        lower.Tri(P(x, z + 1), P(x + 1, z), P(x, z), U(x, z + 1), U(x + 1, z), U(x, z), haze, normal);
                    }
                }
            float front = mz + hole * wide + 0.05f, reach = hole * wide + 0.05f, high = down < 10f ? 5.4f : 9.4f, run = 2f * reach * GroundBaker.ArtTile / PagodaArt.WallWide;
            float v = high / (texel * VS * PagodaArt.WallDeep);
            wall.Quad(new(mx - reach, top, front), new(mx + reach, top, front), new(mx + reach, top + high, front), new(mx - reach, top + high, front), new(0f, v), new(run, v), new(run, 0f), new(0f, 0f), haze, KitBuilder.FrontNormal);
        }

        // A rail of lacquer round the floor, its posts capped in gold, open where the stair comes up
        kit.Origin = new Vector3(mx, floor, mz);
        const int rim = 138;
        var red = kit.Face("pagoda.red", 8, 8, c => Plain(c, PagodaArt.Lacquer.Base, PagodaArt.Lacquer.Light, PagodaArt.Lacquer.Dark));
        var gold = kit.Face("pagoda.gold", 8, 8, c => Plain(c, PagodaArt.Gold.Base, PagodaArt.Gold.Light, PagodaArt.Gold.Dark));
        void Post(float x, float z, float high)
        {
            kit.Box(x - 3f, x + 3f, z - 3f, z + 3f, 0f, high, red, red, red, red);
            kit.Box(x - 4f, x + 4f, z - 4f, z + 4f, high, high + 2f, gold, gold, gold, gold);
            kit.Box(x - 2f, x + 2f, z - 2f, z + 2f, high + 2f, high + 5f, gold, gold, gold, gold);
        }
        for (int i = -4; i <= 4; i++)
        {
            float at = i * (rim / 4f);
            Post(at, -rim, 15f);
            if (i is not 0) Post(i is 1 or -1 ? i * 22f : at, rim, 12f);
            if (i is not (-4 or 4)) { Post(-rim, at, 14f); Post(rim, at, 14f); }
        }
        foreach (var (y0, y1) in new[] { (4f, 6f), (10f, 12.5f) })
        {
            kit.Box(-rim, rim, -rim - 1f, -rim + 1f, y0, y1, red, red, red, red);
            kit.Box(-rim - 1f, -rim + 1f, -rim, rim, y0, y1, red, red, red, red);
            kit.Box(rim - 1f, rim + 1f, -rim, rim, y0, y1, red, red, red, red);
            kit.Box(-rim, -22f, rim - 1f, rim + 1f, y0 - 1f, y1 - 2f, red, red, red, red);
            kit.Box(22f, rim, rim - 1f, rim + 1f, y0 - 1f, y1 - 2f, red, red, red, red);
        }
        // Two rails that go down beside the stair
        for (int row = 20; row <= Summit.RoofStairFoot; row++)
            foreach (int side in new[] { -1, 1 })
            {
                float x = mx + side * 22f * texel, y0 = Relief.At(Map, mx, row) + 9f * texel * VS, y1 = Relief.At(Map, mx, row + 0.98f) + 9f * texel * VS, w = 1.5f * texel, high = 2.5f * texel * VS;
                kit.Solid.Quad(new(x - w, y1, row + 1), new(x + w, y1, row + 1), new(x + w, y0, row), new(x - w, y0, row), new(red.X, red.Y + 4), new(red.X + 4, red.Y + 4), new(red.X + 4, red.Y), new(red.X, red.Y), Color.White, Up);
                kit.Solid.Quad(new(x - w, y1 - high, row + 1), new(x + w, y1 - high, row + 1), new(x + w, y1, row + 1), new(x - w, y1, row + 1), new(red.X, red.Y + 8), new(red.X + 4, red.Y + 8), new(red.X + 4, red.Y + 4), new(red.X, red.Y + 4), Color.White, KitBuilder.FrontNormal);
                kit.Origin = new Vector3(x, Relief.At(Map, mx, row + 0.9f), row + 0.9f);
                Post(0f, 0f, 9f);
            }

        // The porch over its foot
        kit.Origin = new Vector3(mx, Relief.At(Map, mx, Summit.RoofStairFoot + 0.9f), Summit.RoofStairFoot + 1.02f);
        kit.Sprite(kit.Face("pagoda.porch", PagodaArt.Porch.W, PagodaArt.Porch.H, c => PagodaArt.PaintPorch(c, new SummitPiece(0, 0, c.Width, c.Height))), 0f, 0f);
        // A gilded bird on each of the four corners, looking outward
        foreach (int ex in new[] { -1, 1 })
            foreach (int ez in new[] { -1, 1 })
            {
                float off = Summit.RoofCorner - 0.55f, x = mx + ex * off, z = mz + ez * off;
                kit.Origin = new Vector3(x, RoofY(x, z) - 0.08f, z);
                kit.Sprite(kit.Face(ex < 0 ? "pagoda.bird.l" : "pagoda.bird.r", PagodaArt.Bird.W, PagodaArt.Bird.H, c => PagodaArt.PaintBird(c, new SummitPiece(0, 0, c.Width, c.Height), turned: ex > 0)), 0f, 0f);
            }
    }

    private static void Plain(PixelCanvas c, Color body, Color light, Color dark)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, y == 0 || x == 0 ? light : y == c.Height - 1 || x == c.Width - 1 ? dark : body);
    }

    // ------------------------------------------------------------------ Sky Pillar

    private void AddPillarCourts(Summit plan, KitBuilder kit)
    {
        if (!content.Contains((int)Summit.PillarX, (int)Summit.PillarCourtZ)) return;
        float floor = Relief.At(Map, Summit.PillarX, Summit.PillarCourtZ);
        // The wall between the lower court and the terrace before it, a course of carved blocks, open at its two ways
        for (int x = 7, from = -1; x <= 22; x++)
        {
            bool stands = x is >= 8 and <= 19 && !plan.Walked(x, 13) && !plan.Walked(x, 14);
            if (stands && from < 0) from = x;
            if (stands || from < 0) continue;
            int wide = (x - from) * GroundBaker.ArtTile - 6;
            kit.Origin = new Vector3((from + x) / 2f, floor, 14f);
            var top = kit.Face($"pillar.top.{wide}", wide, 44, HighArt.PaintBlockTop);
            var front = kit.Face($"pillar.front.{wide}", wide, 17, c => HighArt.PaintBlock(c, carved: true));
            var side = kit.Face("pillar.side", 44, 17, c => HighArt.PaintBlock(c, carved: false));
            kit.Box(-wide / 2f, wide / 2f, -22f, 22f, 0f, 17f, top, front, side, side);
            from = -1;
        }
        // Whatever stands in the way within the courts: two serpents of stone that come up out of the floor in hoops and lift their heads
        // at the neck of it, and the stumps of the columns that once went round
        for (int z = 4; z <= 12; z++)
            for (int x = 7; x <= 21; x++)
            {
                if (plan.Walked(x, z) || plan.At(x * Summit.Cells + 4, z * Summit.Cells + 4) != 2) continue;
                int round = 0;
                for (int i = 0; i < 9; i++) if (plan.Walked(x + i % 3 - 1, z + i / 3 - 1)) round++;
                if (round < 5) continue;
                bool west = x < Summit.PillarX, head = z == 10 && x is 13 or 15 && z == 10, body = MathF.Abs(x + 0.5f - Summit.PillarX) < 4f;
                kit.Origin = new Vector3(x + 0.5f, floor, z + 0.72f);
                if (head) kit.Sprite(kit.Face(west ? "pillar.serpent.l" : "pillar.serpent.r", HighArt.SerpentWide, HighArt.SerpentHigh, c => HighArt.PaintSerpent(c, turned: !west)), west ? -3f : 3f, 0f);
                else if (body) kit.Sprite(kit.Face(west ? "pillar.hoop.l" : "pillar.hoop.r", HighArt.HoopWide, HighArt.HoopHigh, c => HighArt.PaintHoop(c, turned: !west)), 0f, 0f);
                else
                {
                    int tall = 16 + (x * 7 + z * 3) % 14;
                    var top = kit.Face("pillar.stump.top", 24, 24, HighArt.PaintBlockTop);
                    var front = kit.Face($"pillar.stump.{tall}", 24, tall, c => HighArt.PaintBlock(c, carved: false));
                    var foot = kit.Face("pillar.stump.foot", 30, 5, c => HighArt.PaintBlock(c, carved: false));
                    var rim = kit.Face("pillar.stump.rim", 30, 30, HighArt.PaintBlockTop);
                    kit.Box(-15f, 15f, -21f, 9f, 0f, 5f, rim, foot, foot, foot);
                    kit.Box(-12f, 12f, -18f, 6f, 5f, 5f + tall, top, front, front, front);
                }
            }
    }

    // ------------------------------------------------------------------ Mt. Silver

    // ------------------------------------------------------------------ Lugia's cavern

    private void AddCavern(Summit plan, KitBuilder kit)
    {
        float lake = Relief.At(Map, Summit.DeepX, 18.5f);
        void Stand(float x, float y, float z, string key, int w, int h, Action<PixelCanvas> paint)
        {
            if (!content.Contains((int)x, (int)z)) return;
            kit.Origin = new Vector3(x, y, z);
            kit.Sprite(kit.Face(key, w, h, paint), 0f, 0f);
        }
        void Stone(float x, float y, float z, int kind)
        {
            if (kind >= 10) Stand(x, y, z, "cavern.crystal." + kind, CavernArt.CrystalWide, CavernArt.CrystalHigh, c => CavernArt.PaintCrystal(c, (kind - 10) % CavernArt.CrystalKinds));
            else Stand(x, y, z, "cavern.rock." + kind, CavernArt.RockWide, CavernArt.RockHigh, c => CavernArt.PaintRock(c, kind % CavernArt.RockKinds));
        }
        foreach (var (x, z, kind) in plan.Stones) Stone(x, lake - 0.02f, z, kind);
        // The two birds, before the islet's north shore, looking in over the pool
        Stand(12.1f, lake - 0.02f, 24.1f, "cavern.bird.l", CavernArt.BirdWide, CavernArt.BirdHigh, c => CavernArt.PaintBird(c, turned: false));
        Stand(20.9f, lake - 0.02f, 24.1f, "cavern.bird.r", CavernArt.BirdWide, CavernArt.BirdHigh, c => CavernArt.PaintBird(c, turned: true));
        // Crystals where the islet's own stones are in the way, one tile of it each
        for (int z = 26; z < 35; z++)
            for (int x = 12; x <= 20; x++)
            {
                if (plan.Walked(x, z) || MathF.Abs(x + 0.5f - Summit.DeepX) < 2f && MathF.Abs(z + 0.5f - Summit.BasinZ) < 2f) continue;
                int kind = (x * 5 + z * 3) % 3 == 0 ? 10 + (x + z) % 3 : (x * 7 + z) % 2 == 0 ? 12 - (x + z) % 2 : -1;
                if (kind >= 0) Stone(x + 0.5f, Relief.At(Map, x + 0.5f, z + 0.5f) - 0.02f, z + 0.7f, kind);
            }
        // A post of silver to either side of the way out
        var post = kit.Face("cavern.post", 8, 12, c => Plain(c, CavernArt.Silver.Base, CavernArt.Silver.Light, CavernArt.Silver.Dark));
        var cap = kit.Face("cavern.cap", 8, 8, c => Plain(c, CavernArt.Silver.Light, Color.White, CavernArt.Silver.Base));
        foreach (float x in new[] { Summit.DeepX - 1.75f, Summit.DeepX + 1.75f })
        {
            if (!content.Contains((int)x, 38)) continue;
            kit.Origin = new Vector3(x, Relief.At(Map, Summit.DeepX, 38.5f), 39.3f);
            kit.Box(-6f, 6f, -5f, 5f, 0f, 14f, cap, post, post, post);
        }
        // The basin at the heart of the islet, a post of silver at each corner
        if (!content.Contains((int)Summit.DeepX, (int)Summit.BasinZ)) return;
        kit.Origin = new Vector3(Summit.DeepX, Relief.At(Map, Summit.DeepX, 28.5f), Summit.BasinZ);
        var step = kit.Face("cavern.step", 92, 6, CavernArt.PaintCourse);
        var course = kit.Face("cavern.course", 80, 8, CavernArt.PaintCourse);
        var tread = kit.Face("cavern.tread", 92, 92, c => Plain(c, CavernArt.Slate.Base, CavernArt.Silver.Light, CavernArt.Slate.Dark));
        var basin = kit.Face("cavern.basin", 80, 80, CavernArt.PaintBasin);
        kit.Box(-46f, 46f, -46f, 46f, 0f, 6f, tread, step, step, step);
        kit.Box(-40f, 40f, -40f, 40f, 6f, 14f, basin, course, course, course);
        foreach (var (px, pz) in new[] { (-36f, -36f), (36f, -36f), (-36f, 36f), (36f, 36f) })
            kit.Box(px - 4f, px + 4f, pz - 4f, pz + 4f, 14f, 26f, cap, post, post, post);
    }

    /// <summary>The rows of the poles that stand in pairs along Mt. Silver's path, a cord of pennants between each two.</summary>
    internal static readonly float[] SilverPoles = { 34.6f, 29.7f, 24.8f, 19.9f, 15.4f };

    private void AddSilver(KitBuilder kit)
    {
        void Stand(float x, float z, string key, int w, int h, Action<PixelCanvas> paint)
        {
            if (!content.Contains((int)x, (int)z)) return;
            kit.Origin = new Vector3(x, Relief.At(Map, x, z) - 0.04f, z);
            kit.Sprite(kit.Face(key, w, h, paint), 0f, 0f);
        }
        Stand(Summit.SilverX + 0.2f, 7.5f, "silver.crag", HighArt.CragWide, HighArt.CragHigh, HighArt.PaintCrag);
        foreach (float z in SilverPoles)
        {
            Stand(28.55f, z, "silver.pole", 11, 62, HighArt.PaintPole);
            Stand(32.45f, z, "silver.pole", 11, 62, HighArt.PaintPole);
        }
        Stand(HighArt.FireX + 1.55f, 12.1f, "silver.tent", HighArt.TentWide, HighArt.TentHigh, HighArt.PaintTent);
        Stand(HighArt.FireX, HighArt.FireZ + 0.1f, "silver.hearth", 34, 18, HighArt.PaintHearth);
    }
}
