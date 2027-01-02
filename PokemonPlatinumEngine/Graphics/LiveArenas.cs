using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The stages of a battle in real time (plan 49 · LB4; style guide, "A battle in real time", "The arena"): each kind of
/// ground's own scenery stood all the way round a disc, because the camera there turns and a battle of turns has its
/// scenery behind the foe alone. One unit is a metre. Everything is made of the kinds' own pieces and colours.
/// </summary>
internal static partial class BattleArenas
{
    /// <summary>The scenery begins this far past the disc's edge, so that the camera never stands in it: it is that far behind the trainer with the foe at the other end.</summary>
    internal const float LiveClearance = 7.2f;

    /// <summary>The wide arena of a kind of ground: its floor, the disc in its kerb, and what stands round it.</summary>
    public static void BuildLive(MeshBatches batches, ArenaSpec spec, float radius)
    {
        Color rim = Rgb(150, 146, 140), stud = Rgb(240, 226, 176);
        Texture2D? disc = null;
        float tile = 2.4f;
        switch (spec.Kind)
        {
            case BattleArena.City:
                GroundDisc(batches, SoftTextures.Tiles("live_city", Rgb(206, 200, 186), Rgb(194, 188, 172), Rgb(158, 152, 140)));
                disc = SoftTextures.Tiles("live_city_disc", Rgb(228, 222, 208), Rgb(219, 212, 197), Rgb(182, 176, 163));
                rim = Rgb(86, 140, 124);
                Round(batches, radius, Street);
                LiveTower(batches.For(SceneTextures.White), new Vector3(-46f, 0f, -92f));
                break;
            case BattleArena.Forest:
                GroundDisc(batches, SoftTextures.Land("forest", Rgb(86, 146, 80), Rgb(112, 166, 88), Rgb(66, 118, 70), Rgb(132, 112, 76), 0.35f, SoftTextures.Grain.Litter), drift: 0.30f);
                disc = SoftTextures.Land("live_forest", Rgb(150, 128, 88), Rgb(164, 142, 98), Rgb(132, 112, 76), Rgb(120, 150, 84), 0.3f, SoftTextures.Grain.Grit);
                rim = Rgb(122, 92, 64);
                Round(batches, radius, (b, side, edge) => LiveWood(b, side, edge, spec.Trees, rows: 4, from: 0f, scale: 0.85f, undergrowth: true));
                break;
            case BattleArena.Snow:
                GroundDisc(batches, SoftTextures.Land("snow", Rgb(234, 240, 248), Rgb(250, 252, 255), Rgb(210, 220, 236), Rgb(220, 228, 242), 0.12f, SoftTextures.Grain.Drift), drift: 0.30f);
                disc = SoftTextures.Land("live_snow", Rgb(214, 224, 238), Rgb(224, 232, 244), Rgb(196, 208, 226), Rgb(204, 214, 230), 0.12f, SoftTextures.Grain.Drift);
                rim = Rgb(150, 166, 194);
                Round(batches, radius, LiveSnowfield);
                break;
            case BattleArena.Sand:
                GroundDisc(batches, SoftTextures.Land("sand", Rgb(228, 200, 148), Rgb(242, 220, 172), Rgb(206, 174, 122), Rgb(214, 184, 134), 0f, SoftTextures.Grain.Ripples), drift: 0.30f);
                disc = SoftTextures.Land("live_sand", Rgb(212, 182, 132), Rgb(224, 196, 146), Rgb(194, 162, 114), Rgb(202, 170, 122), 0.12f, SoftTextures.Grain.Ripples);
                rim = Rgb(178, 138, 96);
                Round(batches, radius, LiveDunes);
                break;
            case BattleArena.Cave:
                GroundDisc(batches, SoftTextures.Land("cave", Rgb(122, 106, 94), Rgb(146, 128, 112), Rgb(96, 84, 78), Rgb(84, 76, 74), 0.3f, SoftTextures.Grain.Cracks), drift: 0.30f);
                disc = SoftTextures.Land("live_cave", Rgb(152, 140, 126), Rgb(168, 156, 140), Rgb(128, 116, 106), Rgb(120, 110, 102), 0.2f, SoftTextures.Grain.Cracks);
                rim = Rgb(98, 88, 82);
                stud = Rgb(176, 130, 255);
                Round(batches, radius, LiveRockWall);
                break;
            case BattleArena.Water:
                LiveSea(batches);
                disc = SoftTextures.Planks("live_raft", Rgb(196, 158, 112), Rgb(150, 112, 76));
                rim = Rgb(120, 86, 62);
                Foam(batches.For(SoftTextures.Water, MeshPass.SoftWater), Vector3.Zero, radius + 0.3f, radius + 1.5f);
                Round(batches, radius, LiveIslands);
                break;
            case BattleArena.Underwater:
                GroundDisc(batches, SoftTextures.Land("seafloor", Rgb(196, 190, 150), Rgb(214, 206, 166), Rgb(170, 166, 128), Rgb(150, 156, 112), 0.25f, SoftTextures.Grain.Ripples), drift: 0.30f);
                disc = SoftTextures.Land("live_seafloor", Rgb(182, 174, 138), Rgb(196, 188, 150), Rgb(160, 152, 118), Rgb(156, 152, 116), 0.1f, SoftTextures.Grain.Ripples);
                rim = Rgb(104, 108, 100);
                Round(batches, radius, LiveKelp);
                break;
            case BattleArena.Distortion:
                Causeway(batches.For(SceneTextures.White), new Vector3(0f, -0.06f, 0f), radius * 1.35f, 12f, 13, spacing: 1.1f, hole: radius * 1.02f);
                disc = SoftTextures.Land("live_void", Rgb(98, 102, 122), Rgb(110, 114, 134), Rgb(84, 87, 107), Rgb(76, 79, 99), 0.16f, SoftTextures.Grain.Cracks);
                rim = Rgb(104, 98, 138);
                stud = Rgb(92, 226, 216);
                Round(batches, radius, LiveVoid);
                break;
            case BattleArena.Sky:
                LiveClouds(batches, radius);
                disc = SoftTextures.Ground("live_sky", Rgb(200, 215, 240), Rgb(218, 230, 248), Rgb(164, 188, 226), Rgb(190, 208, 236));
                rim = Rgb(206, 218, 238);
                break;
            case BattleArena.Indoors:
                GroundDisc(batches, SoftTextures.Planks("room", Rgb(206, 160, 112), Rgb(150, 104, 68)), 40f);
                disc = SoftTextures.Ground("live_rug", Rgb(196, 88, 78), Rgb(204, 96, 84), Rgb(182, 76, 70), Rgb(190, 82, 74));
                rim = Rgb(236, 206, 146);
                LiveWalls(batches, radius, 9f, Rgb(238, 228, 208), Rgb(176, 138, 102), Rgb(120, 86, 62), null);
                break;
            case BattleArena.Gym or BattleArena.League:
            {
                var (floor, floorAlt, wall, trim, accent, glow) = HallColors(spec.Theme, spec.Kind == BattleArena.League);
                string key = (spec.Theme?.ToString() ?? "champion") + (spec.Kind == BattleArena.League ? "_league" : "_gym");
                GroundDisc(batches, SoftTextures.Tiles(key, floor, floorAlt, MeshBuilder.Scale(floor, 0.7f)), 40f);
                disc = SoftTextures.Tiles("live_" + key, Mix(floor, accent, 0.18f), Mix(floorAlt, accent, 0.24f), MeshBuilder.Scale(floor, 0.75f));
                rim = Mix(accent, Rgb(40, 40, 60), 0.25f);
                stud = glow;
                LiveWalls(batches, radius, 14f, wall, MeshBuilder.Scale(wall, 0.7f), trim, (accent, glow));
                break;
            }
            case BattleArena.Summit when spec.Summit == SummitLook.Origin:
                GroundDisc(batches, SoftTextures.Land("live_origin_round", Rgb(70, 58, 140), Rgb(84, 70, 156), Rgb(56, 46, 122), Rgb(104, 88, 176), 0.4f, SoftTextures.Grain.Drift), drift: 0.2f);
                disc = SoftTextures.Land("origin", Rgb(228, 222, 238), Rgb(240, 235, 246), Rgb(214, 206, 230), Rgb(246, 242, 250), 0.4f, SoftTextures.Grain.Drift);
                rim = Rgb(226, 190, 112);
                stud = Rgb(255, 236, 170);
                break;
            case BattleArena.Summit:
                GroundDisc(batches, SoftTextures.Land("summit", Rgb(186, 185, 194), Rgb(206, 204, 210), Rgb(150, 150, 168), Rgb(168, 170, 188), 0.25f, SoftTextures.Grain.Cracks), drift: 0.3f);
                disc = SoftTextures.Land("live_summit", Rgb(200, 199, 208), Rgb(214, 212, 219), Rgb(168, 167, 182), Rgb(182, 183, 198), 0.2f, SoftTextures.Grain.Cracks);
                rim = Rgb(70, 78, 128);
                stud = Rgb(224, 196, 128);
                Round(batches, radius, LiveRockWall);
                break;
            case BattleArena.StarBase:
                GroundDisc(batches, SoftTextures.Land("starbase", Rgb(176, 150, 116), Rgb(160, 134, 104), Rgb(132, 110, 86), Rgb(150, 126, 98), 0.3f, SoftTextures.Grain.Grit), drift: 0.30f);
                disc = SoftTextures.Ground("live_starbase", Rgb(70, 64, 78), Rgb(78, 72, 86), Rgb(56, 52, 64), Rgb(62, 58, 70));
                rim = Rgb(236, 86, 160);
                stud = Rgb(246, 206, 72);
                Round(batches, radius, LiveYard);
                break;
            default:
                GroundDisc(batches, SceneTextures.Meadow, drift: 0.30f);
                disc = SoftTextures.Land("live_meadow", Rgb(188, 170, 122), Rgb(200, 184, 136), Rgb(168, 150, 104), Rgb(140, 176, 96), 0.35f, SoftTextures.Grain.Grit);
                rim = Rgb(170, 134, 92);
                Round(batches, radius, (b, side, edge) => LiveMeadow(b, side, edge, spec.Trees));
                break;
        }
        LiveDisc(batches, disc.Value, tile, radius, rim, stud);
    }

    /// <summary>The disc the fight keeps to: a floor of its own inside a low kerb with a stud every fifteen degrees, which is where the ground ends for everybody on it.</summary>
    private static void LiveDisc(MeshBatches batches, Texture2D top, float tile, float radius, Color rim, Color stud)
    {
        var floor = batches.For(top, MeshPass.Ground);
        const int segments = 64, rings = 4;
        for (int r = 0; r < rings; r++)
            for (int s = 0; s < segments; s++)
            {
                float r0 = radius * r / rings, r1 = radius * (r + 1) / rings, a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
                Vector3 P(float rr, float a) => new(MathF.Cos(a) * rr, 0.012f, MathF.Sin(a) * rr);
                Vector2 T(Vector3 p) => new(p.X / tile, p.Z / tile);
                var (p00, p01, p10, p11) = (P(r0, a0), P(r0, a1), P(r1, a0), P(r1, a1));
                floor.Tri(p00, p11, p10, T(p00), T(p11), T(p10), Color.White, Vector3.UnitY);
                if (r > 0) floor.Tri(p00, p01, p11, T(p00), T(p01), T(p11), Color.White, Vector3.UnitY);
            }
        var white = batches.For(SceneTextures.White);
        white.Lathe(Vector3.Zero, new[] { new Vector2(radius + 0.34f, 0f), new Vector2(radius + 0.30f, 0.09f), new Vector2(radius + 0.06f, 0.09f), new Vector2(radius + 0.02f, 0f) }, 96, rim);
        for (int i = 0; i < 24; i++)
        {
            float a = i * MathF.Tau / 24f;
            white.Ellipsoid(new Vector3(MathF.Sin(a) * (radius + 0.18f), 0.1f, MathF.Cos(a) * (radius + 0.18f)), new Vector3(0.1f, 0.05f, 0.1f), stud, 10, 6);
        }
    }

    /// <summary>One side of the scenery, north of the disc, made four times and turned a quarter each: the side's number seeds what differs.</summary>
    /// <param name="edge">How far from the middle the scenery may begin.</param>
    private delegate void LiveSide(MeshBatches batches, int side, float edge);

    private static void Round(MeshBatches batches, float radius, LiveSide make)
    {
        for (int side = 0; side < 4; side++)
        {
            var one = new MeshBatches();
            make(one, side, radius + LiveClearance);
            var turn = Matrix4x4.CreateRotationY(side * MathF.PI / 2f);
            foreach (var (tex, pass, _, builder) in one.All) batches.For(tex, pass).Append(builder, turn);
        }
    }

    /// <summary>Whether a point of a side is that side's own: its quarter, seen from the middle.</summary>
    private static bool InItsQuarter(float x, float z) => MathF.Abs(x) <= -z;

    private static void LiveTree(MeshBatches batches, TreeStyle style, float x, float z, int seed, float scale)
    {
        Tree(batches, style, x, z, seed, 7, scale * 1.12f);
    }

    // ------------------------------------------------------------------ the sides

    /// <summary>A side of a city's square: a street's houses with lit windows under steep roofs, and lamps, trees in planters and a bench before them.</summary>
    private static void Street(MeshBatches batches, int side, float edge)
    {
        var walls = Backdrop(batches);
        var glass = batches.For(SceneTextures.White, MeshPass.Light);
        var white = batches.For(SceneTextures.White);
        Color[] fronts = { Rgb(236, 228, 208), Rgb(224, 212, 188), Rgb(232, 218, 204), Rgb(214, 210, 200) };
        Color[] roofs = { Rgb(86, 140, 124), Rgb(96, 150, 134), Rgb(78, 128, 116) };
        float R(int i, int salt) => Rand(i + side * 31, salt, 149);
        float front = -edge - 4.8f, x = -27f + R(0, 1) * 3f;
        for (int i = 0; x < 24f; i++)
        {
            float w = 6.5f + R(i, 2) * 4f, h = 8.4f + (int)(R(i, 3) * 3f) * 1.6f, z = front - R(i, 4) * 2f, deep = 8f;
            // A street between two of them
            if (i == 2) x += 3.4f;
            var stone = fronts[(i + side) % fronts.Length];
            var roof = roofs[(i + side * 2) % roofs.Length];
            walls.Box(new Vector3(x, 0, z - deep), new Vector3(x + w, h, z), stone, BoxFaces.All);
            walls.Box(new Vector3(x, 0, z), new Vector3(x + w, 0.9f, z + 0.12f), MeshBuilder.Scale(stone, 0.74f), BoxFaces.All);
            walls.Box(new Vector3(x - 0.15f, h, z - deep - 0.15f), new Vector3(x + w + 0.15f, h + 0.3f, z + 0.25f), MeshBuilder.Scale(stone, 0.84f), BoxFaces.All);
            // A steep hip
            float y0 = h + 0.3f, y1 = y0 + 2.6f, inset = 1.5f;
            Vector3 a = new(x, y0, z), b = new(x + w, y0, z), c = new(x + w, y0, z - deep), d = new(x, y0, z - deep);
            Vector3 a1 = new(x + inset, y1, z - inset), b1 = new(x + w - inset, y1, z - inset), c1 = new(x + w - inset, y1, z - deep + inset), d1 = new(x + inset, y1, z - deep + inset);
            void Slope(Vector3 p, Vector3 q, Vector3 q1, Vector3 p1, Color tone) => walls.Quad(p, q, q1, p1, default, default, default, default, tone, Vector3.Normalize(Vector3.Cross(q - p, p1 - p)));
            Slope(a, b, b1, a1, roof);
            Slope(b, c, c1, b1, MeshBuilder.Scale(roof, 0.9f));
            Slope(d, a, a1, d1, MeshBuilder.Scale(roof, 0.9f));
            Slope(a1, b1, c1, d1, MeshBuilder.Scale(roof, 1.08f));
            for (float wy = 1.5f; wy + 1.7f < h; wy += 2.8f)
                for (float wx = x + 0.8f; wx + 1f < x + w - 0.5f; wx += 1.9f)
                {
                    walls.Box(new Vector3(wx - 0.12f, wy - 0.12f, z), new Vector3(wx + 1.02f, wy + 1.62f, z + 0.08f), MeshBuilder.Scale(stone, 0.66f), BoxFaces.All);
                    walls.Box(new Vector3(wx, wy, z), new Vector3(wx + 0.9f, wy + 1.5f, z + 0.1f), Rgb(126, 150, 170), BoxFaces.All);
                    if (R((int)(wx * 7 + wy * 13), 5) < 0.6f)
                        glass.Quad(new Vector3(wx, wy, z + 0.11f), new Vector3(wx + 0.9f, wy, z + 0.11f), new Vector3(wx + 0.9f, wy + 1.5f, z + 0.11f), new Vector3(wx, wy + 1.5f, z + 0.11f),
                            new(0, 1), new(1, 1), new(1, 0), new(0, 0), Rgb(255, 226, 160), Vector3.UnitZ);
                }
            x += w + 0.25f;
        }
        foreach (float tx in new[] { -7.6f, 7.2f })
        {
            white.Cylinder(new Vector3(tx, 0, -edge), 0.95f, 0.85f, 0.6f, 18, Rgb(176, 168, 152));
            SoftFoliage.Round(batches, tx, -edge, 40 + side * 5 + (int)tx, 7, 0.95f, 0.55f);
        }
        foreach (float lx in new[] { -11.8f, 2.4f })
        {
            white.Cylinder(new Vector3(lx, 0, -edge), 0.09f, 0.07f, 3.4f, 8, Rgb(58, 74, 78));
            white.Box(new Vector3(lx - 0.18f, 3.4f, -edge - 0.18f), new Vector3(lx + 0.18f, 3.85f, -edge + 0.18f), Rgb(240, 232, 206), BoxFaces.All);
            Halo(batches, SceneTextures.SoftGlow, new Vector3(lx, 3.6f, -edge + 0.2f), 1.3f, new Color(255, 236, 190, 150));
        }
        float bz = -edge - 0.4f;
        white.Box(new Vector3(-3.4f, 0.42f, bz - 0.45f), new Vector3(-1.4f, 0.52f, bz), Rgb(150, 104, 70), BoxFaces.All);
        white.Box(new Vector3(-3.4f, 0.52f, bz - 0.49f), new Vector3(-1.4f, 1.0f, bz - 0.41f), Rgb(150, 104, 70), BoxFaces.All);
        foreach (float leg in new[] { -3.2f, -1.6f }) white.Box(new Vector3(leg - 0.05f, 0, bz - 0.4f), new Vector3(leg + 0.05f, 0.42f, bz - 0.05f), Rgb(58, 74, 78), BoxFaces.All);
    }

    /// <summary>A tower a long way off to the north-west of a city's square, so that a turned camera knows where it looks.</summary>
    private static void LiveTower(MeshBuilder b, Vector3 foot)
    {
        float y = 0f, half = 7f;
        foreach (var (h, narrower) in new[] { (12f, 0.62f), (16f, 0.6f), (18f, 0.5f), (12f, 0.3f) })
        {
            b.Lathe(foot + new Vector3(0, y, 0), new[] { new Vector2(half, 0), new Vector2(half * narrower * 1.1f, h), new Vector2(half * narrower * 1.35f, h + 0.1f), new Vector2(half * narrower * 1.35f, h + 0.9f), new Vector2(0, h + 0.9f) }, 4, i => i % 2 == 0 ? Rgb(196, 206, 210) : Rgb(168, 180, 188));
            y += h + 0.9f;
            half *= narrower;
        }
    }

    private static void LiveMeadow(MeshBatches batches, int side, float edge, TreeStyle trees)
    {
        LiveWood(batches, side, edge, trees, rows: 2, from: 5f, scale: 0.8f, undergrowth: false);
        var white = batches.For(SceneTextures.White);
        // Hills on the horizon, boulders and tufts between the disc and the trees
        StageLand.Range(Backdrop(batches), StageLand.RangeKind.Hills, -96f, 96f, -86f, 13f, 9f, 3 + side, Rgb(126, 176, 150), Rgb(148, 192, 158), Rgb(106, 156, 136), 80);
        StageLand.Range(Backdrop(batches), StageLand.RangeKind.Hills, -58f, 58f, -50f, 10f, 5.2f, 8 + side, Rgb(114, 180, 98), Rgb(142, 200, 112), Rgb(76, 138, 84), 80);
        for (int i = 0; i < 3; i++)
        {
            float x = -9f + i * 8f + Rand(i + side * 5, 1, 161) * 5f;
            SoftFoliage.Rock(white, x, -edge - Rand(i + side * 5, 2, 161) * 3f, 0.4f + Rand(i + side * 5, 3, 161) * 0.5f, 300 + i + side * 9);
        }
        LiveTufts(white, side, edge, 34, 0.5f, 0.3f, null, null);
    }

    /// <summary>Tufts of grass on a side's ground from just past the disc to where its trees stand.</summary>
    private static void LiveTufts(MeshBuilder white, int side, float edge, int count, float width, float height, Color? low, Color? high)
    {
        for (int i = 0; i < count; i++)
        {
            float x = -15f + Rand(i + side * 97, 5, 162) * 30f, z = -(edge - LiveClearance + 0.8f) - Rand(i + side * 97, 6, 162) * (LiveClearance + 5f);
            if (!InItsQuarter(x, z)) continue;
            if (low is { } dark && high is { } light) SoftFoliage.Tuft(white, x, z, width, height, i + side * 97, dark, light);
            else SoftFoliage.Tuft(white, x, z, width, height, i + side * 97);
        }
    }

    /// <summary>Rows of trees along a side, thicker behind; in a wood, bushes, a log and mushrooms before them.</summary>
    private static void LiveWood(MeshBatches batches, int side, float edge, TreeStyle style, int rows, float from, float scale, bool undergrowth)
    {
        int seed = 900 + side * 211;
        for (int row = 0; row < rows; row++)
        {
            float z = -edge - from - row * 3.6f;
            for (float x = z; x <= -z; x += 2.5f)
            {
                seed++;
                float jx = (Rand(seed, row, 1) - 0.5f) * 1.6f, jz = (Rand(seed, row, 2) - 0.5f) * 1.8f;
                LiveTree(batches, style, x + jx, z + jz, seed, scale * (1f + row * 0.16f + Rand(seed, row, 3) * 0.3f));
            }
        }
        if (!undergrowth) return;
        var white = batches.For(SceneTextures.White);
        for (int i = 0; i < 7; i++)
            SoftFoliage.Bush(batches, new Vector3(-11f + i * 3.6f + Rand(i + side * 13, 1, 21), 0, -edge + 0.6f - Rand(i + side * 13, 2, 21)), 0.5f + Rand(i + side * 13, 3, 21) * 0.4f, i + side * 13);
        SoftFoliage.Log(batches, new Vector3(-6f + side * 4f, 0, -edge + 1.6f), 2.6f, 0.26f, 0.25f - side * 0.3f);
        SoftFoliage.Mushroom(batches, new Vector3(-4.4f + side * 4f, 0, -edge + 2.1f), 0.24f);
        LiveTufts(white, side, edge, 30, 0.7f, 0.42f, Rgb(54, 116, 60), Rgb(120, 182, 92));
    }

    private static void LiveSnowfield(MeshBatches batches, int side, float edge)
    {
        var white = batches.For(SceneTextures.White);
        int seed = side * 131;
        for (int row = 0; row < 3; row++)
        {
            float z = -edge - 1f - row * 4f;
            for (float x = z; x <= -z; x += 2.8f)
            {
                seed++;
                SnowPine(batches, x + (Rand(seed, row, 1) - 0.5f) * 1.6f, z + (Rand(seed, row, 2) - 0.5f) * 2f, seed, 0.75f + row * 0.15f + Rand(seed, row, 3) * 0.25f);
            }
        }
        StageLand.Range(Backdrop(batches), StageLand.RangeKind.Peaks, -112f, 112f, -100f, 28f, 24f, 3 + side, Rgb(146, 164, 196), Rgb(234, 241, 252), Rgb(164, 180, 208), 110);
        for (int i = 0; i < 4; i++)
        {
            float x = -10f + i * 6f + Rand(i + side * 5, 1, 82) * 3f, s = 0.6f + Rand(i + side * 5, 3, 82) * 0.8f;
            StageLand.Mound(Backdrop(batches), new Vector3(x, -0.03f, -edge + 1.5f - Rand(i + side * 5, 2, 82) * 2f), new Vector3(s * 1.9f, s * 0.34f, s * 1.1f), 90 + i + side * 4, Rgb(222, 231, 245), Rgb(253, 254, 255), null, 0.10f);
        }
    }

    private static void LiveDunes(MeshBatches batches, int side, float edge)
    {
        var white = batches.For(SceneTextures.White);
        var land = Backdrop(batches);
        StageLand.Range(land, StageLand.RangeKind.Dunes, -30f, 30f, -edge - 7f, 9f, 2.0f, 2 + side, Rgb(212, 176, 122), Rgb(246, 222, 172), Rgb(228, 190, 138), 60);
        StageLand.Range(land, StageLand.RangeKind.Dunes, -52f, 52f, -edge - 22f, 16f, 4.6f, 5 + side, Rgb(206, 166, 114), Rgb(242, 214, 162), Rgb(222, 180, 130), 70);
        StageLand.Mesa(land, new Vector3(-30f + side * 22f, -1f, -95f), 14f + side * 2f, 11f + side * 1.6f, side + 3);
        for (int i = 0; i < 3; i++)
            SoftFoliage.Rock(white, -9f + i * 8f + Rand(i + side * 7, 1, 163) * 4f, -edge - Rand(i + side * 7, 2, 163) * 3f, 0.5f + Rand(i + side * 7, 3, 163) * 0.6f, 40 + i + side * 7, Rgb(170, 120, 90), Rgb(208, 164, 124), Rgb(236, 206, 166));
    }

    private static void LiveRockWall(MeshBatches batches, int side, float edge)
    {
        var walls = Backdrop(batches);
        var rock = batches.For(SceneTextures.White);
        Color foot = Rgb(62, 56, 58), mid = Rgb(112, 100, 94), lit = Rgb(150, 136, 122);
        int seed = side * 71;
        for (int i = 0; i < 9; i++)
        {
            // Along the quarter's arc, a higher row behind
            float a = -MathF.PI / 4f + (i + 0.5f) * MathF.PI / 18f;
            seed++;
            foreach (var (back, tall) in new[] { (4f, 7f), (9f, 13f) })
            {
                float far = edge + back + Rand(seed, 1, 41) * 1.6f, w = 3.2f + Rand(seed, 3, 41) * 1.6f;
                RockMass(walls, new Vector3(MathF.Sin(a) * far, 0, -MathF.Cos(a) * far), new Vector3(w, tall + Rand(seed, 2, 41) * 5f, w), foot, mid, lit, seed + (int)back * 100);
            }
        }
        foreach (float x in new[] { -8f, 5.5f }) Stalagmite(rock, new Vector3(x + side, 0, -edge + 0.4f), 0.5f, 1.8f + side * 0.3f);
        Crystals(batches, new Vector3(side * 3f - 4f, 0, -edge - 0.6f), 0.9f, side % 2 == 1 ? Rgb(176, 130, 255) : Rgb(110, 190, 255), side);
    }

    /// <summary>The sea all round, level with nothing: the disc is a raft on it.</summary>
    private static void LiveSea(MeshBatches batches)
    {
        var water = batches.For(SoftTextures.Water, MeshPass.SoftWater);
        const int rings = 12, segments = 48;
        var calm = new Color(0, 0, 0, 255);
        for (int r = 0; r < rings; r++)
            for (int s = 0; s < segments; s++)
            {
                float r0 = 120f * r / rings, r1 = 120f * (r + 1) / rings, a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
                Vector3 P(float rr, float a) => new(MathF.Cos(a) * rr, -0.02f, MathF.Sin(a) * rr);
                water.Tri(P(r0, a0), P(r1, a1), P(r1, a0), default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, calm, calm, calm);
                water.Tri(P(r0, a0), P(r0, a1), P(r1, a1), default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, calm, calm, calm);
            }
    }

    private static void LiveIslands(MeshBatches batches, int side, float edge)
    {
        var land = batches.For(SceneTextures.White);
        for (int i = 0; i < 2; i++)
        {
            float x = -40f + i * 60f + Rand(i + side * 3, 1, 71) * 16f, z = -80f - Rand(i + side * 3, 2, 71) * 20f;
            float w = 10f + Rand(i + side * 3, 3, 71) * 12f, h = 3.4f + Rand(i + side * 3, 4, 71) * 6f;
            StageLand.Mound(land, new Vector3(x, -0.5f, z), new Vector3(w * 1.25f, h, w * 0.6f), 40 + i + side * 5, Rgb(214, 204, 170), Rgb(112, 164, 112), Rgb(136, 134, 136), 0.42f, 30);
        }
        float sx = -12f + side * 7f, sz = -edge - 14f, tall = 5f + side;
        StageLand.Crag(land, new Vector3(sx, -0.6f, sz), new Vector3(2.1f, tall, 1.9f), Rgb(92, 90, 98), Rgb(142, 134, 130), Rgb(186, 176, 160), side * 7 + 3, 0.62f, Rgb(116, 164, 98));
        Foam(batches.For(SoftTextures.Water, MeshPass.SoftWater), new Vector3(sx, 0, sz), 2.6f, 3.6f);
    }

    private static void LiveKelp(MeshBatches batches, int side, float edge)
    {
        var kelp = Backdrop(batches);
        int seed = 900 + side * 173;
        for (int row = 0; row < 3; row++)
        {
            float z = -edge - 1f - row * 3.6f;
            for (float x = z; x <= -z; x += 2.7f)
            {
                seed++;
                Kelp(kelp, x + (Rand(seed, row, 101) - 0.5f) * 1.2f, z + (Rand(seed, row, 102) - 0.5f) * 2f, 3.4f + row * 0.9f + Rand(seed, row, 103) * 2.4f, seed);
            }
        }
        for (int i = 0; i < 3; i++)
            RockMass(kelp, new Vector3(-20f + i * 18f + Rand(i + side, 1, 106) * 6f, 0, -edge - 14f), new Vector3(4f, 5f + Rand(i + side, 4, 106) * 4f, 3.4f), Rgb(52, 70, 78), Rgb(88, 106, 108), Rgb(124, 140, 132), 300 + i + side * 3);
        SoftFoliage.Rock(batches.For(SceneTextures.White), -5f + side * 3f, -edge, 0.7f, side * 11, Rgb(52, 70, 78), Rgb(88, 106, 108), Rgb(124, 140, 132));
    }

    /// <summary>A sea of cloud far below and the disc a heap of it.</summary>
    private static void LiveClouds(MeshBatches batches, float radius)
    {
        var under = batches.For(SoftTextures.Ground("cloudsea", Rgb(168, 192, 226), Rgb(204, 218, 242), Rgb(124, 158, 208), Rgb(190, 208, 236), 0.35f), MeshPass.Ground);
        const int segments = 48, rings = 10;
        for (int r = 0; r < rings; r++)
            for (int s = 0; s < segments; s++)
            {
                float r0 = 120f * r / rings, r1 = 120f * (r + 1) / rings, a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
                Vector3 P(float rr, float a) => new(MathF.Cos(a) * rr, -9f, MathF.Sin(a) * rr);
                Vector2 T(Vector3 p) => new(p.X / 26f, p.Z / 26f);
                var (p00, p01, p10, p11) = (P(r0, a0), P(r0, a1), P(r1, a0), P(r1, a1));
                under.Tri(p00, p11, p10, T(p00), T(p11), T(p10), Color.White, Vector3.UnitY);
                under.Tri(p00, p01, p11, T(p00), T(p01), T(p11), Color.White, Vector3.UnitY);
            }
        var puff = batches.For(SceneTextures.White, MeshPass.Ground);
        for (int i = 0; i < 22; i++)
        {
            float a = i * MathF.Tau / 22f + Rand(i, 1, 151) * 0.2f, size = 1.3f + Rand(i, 2, 151) * 0.8f;
            puff.Ellipsoid(new Vector3(MathF.Cos(a) * (radius - 0.3f), -size * 0.7f, MathF.Sin(a) * (radius - 0.3f)), new Vector3(size, size * 0.62f, size), ring => ring < 5 ? Rgb(132, 166, 218) : Rgb(222, 232, 248));
        }
        for (int i = 0; i < 18; i++)
        {
            float a = i * MathF.Tau / 18f + Rand(i, 3, 154) * 0.3f, far = radius + 16f + Rand(i, 4, 154) * 24f, size = 3f + Rand(i, 5, 154) * 4.4f, y = -5f + Rand(i, 6, 154) * 8f;
            StageLand.Cloud(puff, new Vector3(MathF.Cos(a) * far, y, MathF.Sin(a) * far), size, 30 + i, Rgb(196, 208, 230), Rgb(253, 254, 255));
        }
    }

    /// <summary>A room or a hall of eight walls round the disc; a hall has a lit column in each corner and a banner on each wall.</summary>
    private static void LiveWalls(MeshBatches batches, float radius, float height, Color plaster, Color panel, Color trim, (Color Accent, Color Glow)? hall)
    {
        var walls = Backdrop(batches);
        float far = radius + LiveClearance + 1.5f;
        for (int i = 0; i < 8; i++)
        {
            float a0 = (i - 0.5f) * MathF.Tau / 8f, a1 = (i + 0.5f) * MathF.Tau / 8f, mid = i * MathF.Tau / 8f;
            Vector3 At(float a, float r, float y = 0f) => new(MathF.Sin(a) * r, y, -MathF.Cos(a) * r);
            float corner = far / MathF.Cos(MathF.PI / 8f);
            Wall(walls, At(a0, corner), At(a1, corner), height, plaster, panel, trim);
            var turn = Matrix4x4.CreateRotationY(-mid);
            var one = new MeshBatches();
            var hang = Backdrop(one);
            if (hall is { } h)
            {
                hang.Box(new Vector3(-1.3f, 3f, -far + 0.05f), new Vector3(1.3f, 10.4f, -far + 0.2f), h.Accent, BoxFaces.All);
                hang.Box(new Vector3(-0.95f, 3.5f, -far + 0.18f), new Vector3(0.95f, 9.9f, -far + 0.28f), Mix(h.Accent, h.Glow, 0.35f), BoxFaces.All);
                var foot = At(a0, corner - 1.4f);
                walls.Cylinder(foot, 0.9f, 0.85f, 0.6f, 16, trim);
                walls.Cylinder(foot + Vector3.UnitY * 0.6f, 0.6f, 0.56f, height - 1.4f, 16, Mix(plaster, Rgb(255, 255, 255), 0.3f));
                walls.Ellipsoid(At(a0, corner - 2.1f, 5.4f), new Vector3(0.28f, 0.36f, 0.28f), Mix(h.Glow, Rgb(255, 255, 255), 0.5f), 10, 6);
                Halo(batches, SceneTextures.SoftGlow, At(a0, corner - 2.1f, 5.4f), 1.4f, new Color(h.Glow.R, h.Glow.G, h.Glow.B, (byte)150));
            }
            else
            {
                // A window on every other wall, filled by the light outside, and shelves and plants between
                if (i % 2 == 0)
                {
                    hang.Box(new Vector3(-1.8f, 2.8f, -far - 0.05f), new Vector3(1.8f, 6.2f, -far + 0.1f), trim, BoxFaces.All);
                    hang.Box(new Vector3(-1.55f, 3.05f, -far + 0.08f), new Vector3(1.55f, 5.95f, -far + 0.16f), Rgb(44, 54, 80), BoxFaces.All);
                    one.For(SceneTextures.White, MeshPass.Light).Quad(new Vector3(-1.55f, 3.05f, -far + 0.18f), new Vector3(1.55f, 3.05f, -far + 0.18f), new Vector3(1.55f, 5.95f, -far + 0.18f), new Vector3(-1.55f, 5.95f, -far + 0.18f),
                        new(0, 1), new(1, 1), new(1, 0), new(0, 0), Rgb(236, 244, 255), Vector3.UnitZ);
                }
                else Bookshelf(hang, new Vector3(0, 0, -far + 0.7f), 3.4f);
                PottedPlant(batches, At(a0, corner - 1.6f), 0.9f);
            }
            foreach (var (tex, pass, _, builder) in one.All) batches.For(tex, pass).Append(builder, turn);
        }
    }

    /// <summary>A side of a Team Star base's yard: a fence in the crew's colours, crates and drums, a floodlight mast.</summary>
    private static void LiveYard(MeshBatches batches, int side, float edge)
    {
        var white = batches.For(SceneTextures.White);
        var walls = Backdrop(batches);
        float z = -edge - 3f;
        for (float x = z; x < -z; x += 2.4f)
        {
            int n = (int)((x - z) / 2.4f);
            walls.Box(new Vector3(x, 0, z - 0.1f), new Vector3(x + 2.3f, 3f + n % 2 * 0.4f, z), n % 3 == 1 ? Rgb(236, 86, 160) : n % 3 == 2 ? Rgb(246, 206, 72) : Rgb(54, 48, 60), BoxFaces.All);
        }
        for (int i = 0; i < 3; i++)
        {
            float x = -8f + i * 7f + Rand(i + side * 3, 1, 171) * 3f, s = 0.8f + Rand(i + side * 3, 2, 171) * 0.5f;
            if (i % 2 == 0) white.Box(new Vector3(x, 0, -edge - 1f), new Vector3(x + s, s, -edge - 1f + s), Rgb(150, 112, 74), BoxFaces.All);
            else white.Cylinder(new Vector3(x, 0, -edge - 0.6f), 0.42f, 0.42f, 1.1f, 16, Rgb(96, 110, 130));
        }
        float mast = -edge - 1.5f;
        white.Cylinder(new Vector3(mast, 0, mast), 0.12f, 0.1f, 7f, 8, Rgb(70, 76, 92));
        white.Box(new Vector3(mast - 0.6f, 7f, mast - 0.2f), new Vector3(mast + 0.6f, 7.6f, mast + 0.2f), Rgb(240, 236, 220), BoxFaces.All);
        Halo(batches, SceneTextures.SoftGlow, new Vector3(mast, 7.3f, mast + 0.3f), 1.8f, new Color(255, 246, 214, 170));
    }
}
