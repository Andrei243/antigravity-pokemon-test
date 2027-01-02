using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>Everything that decides how a battle's stage is built and lit (plan 04 · G8).</summary>
internal readonly record struct ArenaSpec(BattleArena Kind, PokemonType? Theme = null, TreeStyle Trees = TreeStyle.Round, bool Lakeside = false)
{
    /// <summary>The stage for a battle that starts with the player on (<paramref name="x"/>, <paramref name="y"/>) of <paramref name="map"/>.</summary>
    public static ArenaSpec For(Map map, int x, int y)
    {
        var kind = map.ArenaAt(x, y);
        return new ArenaSpec(kind, kind is BattleArena.Gym or BattleArena.League ? map.ArenaType : null, map.TreesAt(x, y),
            kind == BattleArena.Grass && map.HasLakeNear(x, y)) { Summit = Overworld.Summit.LookOf(map) ?? SummitLook.Whole };
    }

    /// <summary>Which of Mt. Coronet's four summits a battle on it is fought on (style guide, "Spear Pillar").</summary>
    public SummitLook Summit { get; init; }

    /// <summary>Under the open sky, lit by the time of day.</summary>
    public bool Outdoors => Kind is BattleArena.Grass or BattleArena.Forest or BattleArena.Water or BattleArena.Snow or BattleArena.Sand or BattleArena.City or BattleArena.Sky or BattleArena.StarBase or BattleArena.Summit;

    /// <summary>A gym or a room of the League.</summary>
    public bool Hall => Kind is BattleArena.Gym or BattleArena.League;

    /// <summary>A Battle Royal's stage: two more platforms, for the ring (plan 14, finishing B13; <see cref="BattlePlaces.RingSpots"/>).</summary>
    public bool Ring { get; init; }
}

/// <summary>
/// Builds each arena's scenery (plan 04 · G8): the ground, the two platforms, and what surrounds them — the
/// local trees and hills, a forest closing in, cave walls with crystals, the open sea, snowy pines under
/// mountains, dunes and mesas, a room, a gym or League hall themed on its type, or the sea floor's kelp and rock. All of it is static geometry
/// in the smooth battle style: vertex gradients and soft textures, GPU-free until it is uploaded.
/// </summary>
internal static partial class BattleArenas
{
    private static readonly Vector3 Enemy = BattleStage.EnemySpot, Player = BattleStage.PlayerSpot;
    private const float EnemyRadius = BattleStage.EnemyPlatformRadius, PlayerRadius = BattleStage.PlayerPlatformRadius;
    private const float Top = BattleStage.PlatformHeight;

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Color Mix(Color a, Color b, float t) => PixelCanvas.Mix(a, b, Math.Clamp(t, 0f, 1f));

    /// <summary>Whether the stage being built is a Battle Royal's, whose ring has two more platforms (set by <see cref="Build"/>).</summary>
    [ThreadStatic] private static bool ring;

    public static void Build(MeshBatches b, ArenaSpec spec)
    {
        ring = spec.Ring;
        try { BuildKind(b, spec); }
        finally { ring = false; }
    }

    private static void BuildKind(MeshBatches b, ArenaSpec spec)
    {
        switch (spec.Kind)
        {
            case BattleArena.Forest: Forest(b, spec); break;
            case BattleArena.Cave: Cave(b); break;
            case BattleArena.Water: Sea(b); break;
            case BattleArena.Snow: Snow(b); break;
            case BattleArena.Sand: Desert(b); break;
            case BattleArena.Indoors: Room(b); break;
            case BattleArena.Gym: Hall(b, spec.Theme, league: false); break;
            case BattleArena.League: Hall(b, spec.Theme, league: true); break;
            case BattleArena.Underwater: Underwater(b); break;
            case BattleArena.City: City(b); break;
            case BattleArena.Sky: Sky(b); break;
            case BattleArena.StarBase: StarBase(b); break;
            case BattleArena.Summit when Overworld.Summit.IsAbroad(spec.Summit): HighStage(b, spec.Summit); break;
            case BattleArena.Summit: SummitStage(b, spec.Summit); break;
            case BattleArena.Distortion: DistortionWorld(b); break;
            default: Meadow(b, spec); break;
        }
    }

    /// <summary>Whether a point is clear of both platforms by <paramref name="margin"/>.</summary>
    private static bool Clear(float x, float z, float margin) =>
        Vector2.Distance(new(x, z), new(Enemy.X, Enemy.Z)) > EnemyRadius + margin &&
        Vector2.Distance(new(x, z), new(Player.X, Player.Z)) > PlayerRadius + margin;

    // ------------------------------------------------------------------ shared pieces

    /// <summary>
    /// One big textured disc of ground, tiled every four units, its light drifting in patches some fifteen units across
    /// (<paramref name="drift"/> how much), so that the tile is not seen to repeat; its rings lie closer near the field.
    /// </summary>
    private static void GroundDisc(MeshBatches batches, Texture2D tex, float radius = 90f, MeshPass pass = MeshPass.Ground, float drift = 0f)
    {
        var ground = batches.For(tex, pass);
        int rings = drift > 0f ? 30 : 12, segments = drift > 0f ? 72 : 48;
        float R(int r) => drift > 0f ? radius * MathF.Pow(r / (float)rings, 1.6f) : radius * r / rings;
        Color Lit(Vector3 p)
        {
            if (drift <= 0f) return Color.White;
            float n = SoftCanvas.Fbm(p.X / 15f + 3f, p.Z / 15f + 9f, 17), v = Math.Clamp(1f - drift * 1.5f * (0.72f - n) - 0.02f, 0.5f, 1f);
            return new Color((int)(255 * MathF.Min(1f, v * 1.01f)), (int)(255 * v), (int)(255 * v * 0.985f), 255);
        }
        for (int r = 0; r < rings; r++)
        {
            float r0 = R(r), r1 = R(r + 1);
            for (int s = 0; s < segments; s++)
            {
                float a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
                Vector3 P(float rr, float a) => new(MathF.Cos(a) * rr, 0, MathF.Sin(a) * rr - 4f);
                Vector2 T(Vector3 p) => new(p.X / 4f, p.Z / 4f);
                var p00 = P(r0, a0); var p01 = P(r0, a1); var p10 = P(r1, a0); var p11 = P(r1, a1);
                Vector3 up = Vector3.UnitY;
                ground.Tri(p00, p11, p10, T(p00), T(p11), T(p10), up, up, up, Lit(p00), Lit(p11), Lit(p10));
                ground.Tri(p00, p01, p11, T(p00), T(p01), T(p11), up, up, up, Lit(p00), Lit(p01), Lit(p11));
            }
        }
    }

    /// <summary>A flat textured floor over a rectangle (rooms and halls).</summary>
    private static void Floor(MeshBatches batches, Texture2D tex, float x0, float z0, float x1, float z1, float tile = 4f)
    {
        var floor = batches.For(tex, MeshPass.Ground);
        const int n = 8;
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
            {
                float ax = x0 + (x1 - x0) * i / n, bx = x0 + (x1 - x0) * (i + 1) / n;
                float az = z0 + (z1 - z0) * j / n, bz = z0 + (z1 - z0) * (j + 1) / n;
                floor.Quad(new(ax, 0, bz), new(bx, 0, bz), new(bx, 0, az), new(ax, 0, az),
                    new(ax / tile, bz / tile), new(bx / tile, bz / tile), new(bx / tile, az / tile), new(ax / tile, az / tile), Color.White, Vector3.UnitY);
            }
    }

    /// <summary>
    /// A raised platform: a rim of <paramref name="rim"/> under a textured top, like the DS battle platforms. On a Battle
    /// Royal's stage the foe's platform brings the ring's two others with it, of the same make (plan 14, finishing B13).
    /// </summary>
    private static void Platform(MeshBatches batches, Vector3 center, float radius, Texture2D top, Color rim, float height = Top, float baseY = -0.05f)
    {
        OnePlatform(batches, center, radius, top, rim, height, baseY);
        if (ring && center == Enemy)
            foreach (var spot in BattlePlaces.RingSpots)
                if (spot != Enemy) OnePlatform(batches, spot, BattlePlaces.RingPlatformRadius, top, rim, height, baseY);
    }

    private static void OnePlatform(MeshBatches batches, Vector3 center, float radius, Texture2D top, Color rim, float height, float baseY)
    {
        batches.For(SceneTextures.White).Lathe(center, new[]
        {
            new Vector2(radius * 1.02f, baseY), new Vector2(radius * 1.02f, height * 0.55f),
            new Vector2(radius, height), new Vector2(radius * 0.97f, height)
        }, 48, i => i <= 1 ? MeshBuilder.Scale(rim, 0.8f) : rim);

        var t = batches.For(top, MeshPass.Ground);
        const int segments = 48;
        for (int s = 0; s < segments; s++)
        {
            float a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
            var c = center + new Vector3(0, height, 0);
            var p0 = center + new Vector3(MathF.Cos(a0) * radius * 0.97f, height, MathF.Sin(a0) * radius * 0.97f);
            var p1 = center + new Vector3(MathF.Cos(a1) * radius * 0.97f, height, MathF.Sin(a1) * radius * 0.97f);
            Vector2 T(float a, float rr) => new(0.5f + MathF.Cos(a) * rr * 0.5f, 0.5f + MathF.Sin(a) * rr * 0.5f);
            t.Tri(c, p1, p0, new(0.5f, 0.5f), T(a1, 1f), T(a0, 1f), Color.White, Vector3.UnitY);
        }
    }

    private static void Platforms(MeshBatches batches, Texture2D top, Color rim, float height = Top, float baseY = -0.05f)
    {
        Platform(batches, Enemy, EnemyRadius, top, rim, height, baseY);
        Platform(batches, Player, PlayerRadius, top, rim, height, baseY);
    }

    /// <summary>
    /// Tall scenery round the field (walls, rock faces, columns): shaded and shadowed like everything else, but it
    /// casts no shadow, so it can never throw the platforms into shade.
    /// </summary>
    private static MeshBuilder Backdrop(MeshBatches batches) => batches.For(SceneTextures.White, MeshPass.Ground);

    /// <summary>A flat quad of added light (halos, glowing rings), drawn by the stage's light pass.</summary>
    internal static void Halo(MeshBatches batches, Texture2D tex, Vector3 center, float size, Color color, bool flat = false)
    {
        var b = batches.For(tex, MeshPass.Light);
        if (flat)
            b.Quad(center + new Vector3(-size, 0, size), center + new Vector3(size, 0, size), center + new Vector3(size, 0, -size), center + new Vector3(-size, 0, -size),
                new(0, 1), new(1, 1), new(1, 0), new(0, 0), color, Vector3.UnitY);
        else
            b.Quad(center + new Vector3(-size, -size, 0), center + new Vector3(size, -size, 0), center + new Vector3(size, size, 0), center + new Vector3(-size, size, 0),
                new(0, 1), new(1, 1), new(1, 0), new(0, 0), color, Vector3.UnitZ);
    }

    /// <summary>Rows of trees in the given style behind the field, standing in clumps with gaps between them through which the land beyond is seen.</summary>
    /// <param name="open">How much of the first rows is left open (none in a deep wood).</param>
    private static void TreeRows(MeshBatches batches, TreeStyle style, int rows, float firstZ, float rowGap, float scale, Func<float, float, bool> skip, int seedBase = 0, float open = 0f)
    {
        int seed = seedBase;
        for (int row = 0; row < rows; row++)
        {
            float z = firstZ - row * rowGap;
            for (float x = -38f - row * 4f; x <= 26f + row * 4f; x += 2.6f - Math.Min(row, 3) * 0.2f)
            {
                seed++;
                float jx = (Rand(seed, row, 1) - 0.5f) * 1.8f, jz = (Rand(seed, row, 2) - 0.5f) * 3f;
                float s = scale * (0.86f + row * 0.18f + Rand(seed, row, 3) * 0.5f);
                if (skip(x + jx, z + jz) || open > 0f && SoftCanvas.Noise((x + 60f) / 7.5f, row * 1.7f + 4f, 19) < open * (1f - row * 0.25f)) continue;
                Tree(batches, style, x + jx, z + jz, seed, row, s);
            }
        }
    }

    /// <summary>One tree of the place's kind.</summary>
    private static void Tree(MeshBatches batches, TreeStyle style, float x, float z, int seed, int salt, float scale)
    {
        if (style == TreeStyle.Pine) SoftFoliage.Pine(batches, x, z, seed, salt, scale * 0.86f);
        else SoftFoliage.Round(batches, x, z, seed, salt, scale);
    }

    /// <summary>
    /// Grass over the field's ground, thick in some places and thin in others, taller away from the platforms, with
    /// wild flowers in drifts of one kind (<paramref name="flowers"/> how many of them there are).
    /// </summary>
    private static void Grass(MeshBatches batches, int count, Color root, Color tip, float height, int flowers, Func<float, float, bool> skip, int salt = 0)
    {
        var b = batches.For(SceneTextures.White, MeshPass.Ground);
        for (int i = 0; i < count; i++)
        {
            float x = -30f + Rand(i, 5 + salt, 11) * 50f, z = -13f + Rand(i, 6 + salt, 11) * 34f;
            float thick = SoftCanvas.Fbm(x / 5f + 20f, z / 5f + 20f, 23 + salt);
            if (thick < 0.30f + 0.30f * Rand(i, 7 + salt, 11) || !Clear(x, z, 0.1f) || skip(x, z)) continue;
            float near = MathF.Min(Vector2.Distance(new(x, z), new(Enemy.X, Enemy.Z)) - EnemyRadius, Vector2.Distance(new(x, z), new(Player.X, Player.Z)) - PlayerRadius);
            float h = height * (0.55f + 0.5f * Math.Clamp(near / 5f, 0f, 1f) + 0.4f * (thick - 0.4f)) * (0.8f + 0.4f * Rand(i, 8 + salt, 11));
            SoftFoliage.Tuft(b, x, z, 0.62f + 0.3f * Rand(i, 9 + salt, 11), h, i + salt * 1000, root, tip);
        }
        // (drifts of a kind each: daisies, buttercups, pinks, bellflowers, poppies; the first few where the overview sees them)
        Span<Vector2> seen = stackalloc Vector2[] { new(-9.6f, 3.4f), new(2.8f, 6.8f), new(-4.4f, -5.2f), new(5.6f, -4.4f), new(-12.4f, -1.6f), new(-0.6f, 11.4f), new(8.6f, 1.8f) };
        for (int d = 0; d < flowers; d++)
        {
            var c = d < seen.Length ? seen[d] : new Vector2(-28f + Rand(d, 1, 24 + salt) * 46f, -12f + Rand(d, 2, 24 + salt) * 30f);
            int kind = (d + salt) % 5, many = 7 + (int)(Rand(d, 4, 24 + salt) * 8f);
            for (int i = 0; i < many; i++)
            {
                float a = Rand(i + d * 40, 5, 24) * MathF.Tau, r = 2.3f * MathF.Sqrt(Rand(i + d * 40, 6, 24)), x = c.X + MathF.Cos(a) * r * 1.4f, z = c.Y + MathF.Sin(a) * r;
                if (Clear(x, z, 0.15f) && !skip(x, z)) SoftFoliage.Flower(b, x, z, 0.42f + 0.16f * Rand(i, d, 25), i + d * 40, kind);
            }
        }
    }

    /// <summary>A platform's edge grown over: short grass standing all round its foot.</summary>
    private static void Fringe(MeshBatches batches, Color root, Color tip, float height)
    {
        var b = batches.For(SceneTextures.White, MeshPass.Ground);
        foreach (var (center, rad) in Discs())
        {
            int n = (int)(rad * 21f);
            for (int i = 0; i < n; i++)
            {
                float a = (i + 0.6f * Rand(i, 1, 27)) * MathF.Tau / n, r = rad * (1.03f + 0.05f * Rand(i, 2, 27));
                SoftFoliage.Tuft(b, center.X + MathF.Cos(a) * r, center.Z + MathF.Sin(a) * r, 0.36f + 0.14f * Rand(i, 3, 27), height * (0.7f + 0.6f * Rand(i, 4, 27)), i, root, tip);
            }
        }
    }

    /// <summary>Stones lying all round a platform's foot, some half under it.</summary>
    private static void Rubble(MeshBatches batches, Color foot, Color body, Color top, Color? grown, float size = 1f)
    {
        var b = batches.For(SceneTextures.White);
        foreach (var (center, rad) in Discs())
        {
            int n = (int)(rad * 8f);
            for (int i = 0; i < n; i++)
            {
                float a = (i + 0.7f * Rand(i, 1, 28)) * MathF.Tau / n, s = (0.20f + 0.26f * Rand(i, 2, 28)) * size, r = rad * 1.02f + s * 0.35f;
                StageLand.Boulder(b, new Vector3(center.X + MathF.Cos(a) * r, 0, center.Z + MathF.Sin(a) * r), s, 700 + i, foot, body, top, grown);
            }
        }
    }

    /// <summary>The stage's platforms: the two, and on a Battle Royal's the ring's two others.</summary>
    private static IEnumerable<(Vector3 Center, float Radius)> Discs()
    {
        yield return (Enemy, EnemyRadius);
        yield return (Player, PlayerRadius);
        if (!ring) yield break;
        foreach (var spot in BattlePlaces.RingSpots) if (spot != Enemy) yield return (spot, BattlePlaces.RingPlatformRadius);
    }

    // ------------------------------------------------------------------ grass (routes and towns)

    // The lake of a lakeside arena: an oval behind and to the right of the opponent, short of the forest
    private static readonly Vector2 LakeCenter = new(13f, -8.6f);
    private static readonly Vector2 LakeRadii = new(17f, 4.6f);

    /// <summary>How far inside the lake a point is: under 1 is water, 1 is the shoreline.</summary>
    private static float LakeDistance(float x, float z)
    {
        float u = (x - LakeCenter.X) / LakeRadii.X, v = (z - LakeCenter.Y) / LakeRadii.Y;
        return MathF.Sqrt(u * u + v * v);
    }

    /// <summary>The meadow of routes and towns: the map's trees behind, hills on the horizon, a lake if the map has one.</summary>
    private static void Meadow(MeshBatches batches, ArenaSpec spec)
    {
        bool lakeside = spec.Lakeside;
        bool InLake(float x, float z, float margin) => lakeside && LakeDistance(x, z) < 1f + margin;

        GroundDisc(batches, SceneTextures.Meadow, drift: 0.30f);
        Platforms(batches, SceneTextures.PlatformTop, Rgb(170, 134, 92));
        Fringe(batches, Rgb(84, 154, 76), Rgb(164, 216, 112), 0.24f);
        if (lakeside) AddLake(batches);

        // The wood behind the opponent in clumps, bushes and ferns along its edge, far enough back to leave a band of sky above it
        TreeRows(batches, spec.Trees, 3, -15f, 6f, 1f, (x, z) => InLake(x, z, 0.25f), open: 0.42f);
        for (int i = 0; i < 30; i++)
        {
            float x = -36f + i * 2.1f + Rand(i, 1, 25) * 1.6f, z = -12.4f - Rand(i, 2, 25) * 3.4f;
            if (InLake(x, z, 0.2f) || SoftCanvas.Noise((x + 60f) / 6f, 2.5f, 26) < 0.36f) continue;
            float pick = Rand(i, 3, 25);
            if (pick < 0.72f) SoftFoliage.Bush(batches, new Vector3(x, 0, z), 0.62f + 0.42f * Rand(i, 4, 25), i, pick < 0.16f ? OpenClutterKind.FlowerBush : pick < 0.28f ? OpenClutterKind.GorseBush : OpenClutterKind.Bush);
            else SoftFoliage.Piece(batches, OpenClutterKind.Fern, x, z, 1.3f + 0.5f * Rand(i, 5, 25), i);
        }
        // A few trees framing the left side of the field, a bush at the foot of every other
        for (int i = 0; i < 6; i++)
        {
            float x = -17f - i * 1.8f, z = 4f - i * 3.2f;
            Tree(batches, spec.Trees, x, z, 100 + i, 7, 1.35f);
            if (i % 2 == 0) SoftFoliage.Bush(batches, new Vector3(x + 1.5f, 0, z + 1.1f), 0.66f, 60 + i, i == 2 ? OpenClutterKind.FlowerBush : OpenClutterKind.Bush);
        }
        if (lakeside)
            for (int i = 0; i < 22; i++)
            {
                // Reeds in the lake's edge
                float a = MathF.PI * (0.10f + 0.95f * Rand(i, 1, 29)), t = 0.97f + 0.05f * Rand(i, 2, 29);
                SoftFoliage.Piece(batches, OpenClutterKind.Reeds, LakeCenter.X + MathF.Cos(a) * LakeRadii.X * t, LakeCenter.Y + (Rand(i, 3, 29) < 0.6f ? -1f : 1f) * MathF.Sin(a) * LakeRadii.Y * t, 0.75f + 0.4f * Rand(i, 4, 29), i);
            }

        Hills(batches);

        // Boulders at the edges of the meadow, clear of the platforms; by a lake two of them stand on its shore
        var rocks = batches.For(SceneTextures.White);
        (float X, float Z, float Size)[] boulders =
        {
            (-13.5f, -3.5f, 0.9f), (-21f, 6f, 1.3f), (-9.5f, -11.5f, 1.0f), (5.8f, 9.5f, 0.55f), (9.5f, 6.2f, 0.8f),
            (lakeside ? -4.6f : 9.8f, lakeside ? -7.6f : -6.2f, 1.1f), (lakeside ? 5.4f : 12f, lakeside ? -3.4f : -4.8f, 0.6f),
            (15.5f, 2f, 0.7f), (-2.5f, 20.5f, 0.6f)
        };
        for (int i = 0; i < boulders.Length; i++)
        {
            var (x, z, size) = boulders[i];
            if (!InLake(x, z, -0.02f)) SoftFoliage.Rock(rocks, x, z, size, 300 + i);
        }

        Grass(batches, 1150, Rgb(84, 154, 76), Rgb(172, 222, 116), 0.40f, 17, (x, z) => InLake(x, z, 0.12f));
    }

    /// <summary>The hills beyond a meadow: three ranges, each further one paler and bluer, woods over the nearer two.</summary>
    private static void Hills(MeshBatches batches)
    {
        var land = Backdrop(batches);
        StageLand.Range(land, StageLand.RangeKind.Hills, -175f, 165f, -104f, 16f, 10.5f, 3, Rgb(134, 176, 178), Rgb(150, 188, 190), Rgb(124, 166, 172), 110);
        StageLand.Range(land, StageLand.RangeKind.Hills, -130f, 122f, -74f, 14f, 7.6f, 5, Rgb(120, 176, 134), Rgb(146, 194, 146), Rgb(88, 146, 116), 120);
        StageLand.Range(land, StageLand.RangeKind.Hills, -100f, 92f, -48f, 11f, 4.9f, 8, Rgb(114, 180, 98), Rgb(142, 200, 112), Rgb(76, 138, 84), 130);
    }

    /// <summary>
    /// A lake in the smooth style of the battles: a pale shore ringing calm water, with foam where they meet
    /// (the vertex red of the water carries how close each vertex is to the shore).
    /// </summary>
    private static void AddLake(MeshBatches batches)
    {
        const int segments = 56, rings = 6;
        Vector3 P(float t, float a, float y) => new(LakeCenter.X + MathF.Cos(a) * LakeRadii.X * t, y, LakeCenter.Y + MathF.Sin(a) * LakeRadii.Y * t);

        var shore = batches.For(SceneTextures.White, MeshPass.Ground);
        var sand = Rgb(214, 204, 170);
        var meadow = Rgb(120, 190, 100);
        for (int s = 0; s < segments; s++)
        {
            float a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
            shore.Tri(P(0.96f, a0, 0.012f), P(1.1f, a1, 0.012f), P(1.1f, a0, 0.012f), default, default, default,
                Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, sand, meadow, meadow);
            shore.Tri(P(0.96f, a0, 0.012f), P(0.96f, a1, 0.012f), P(1.1f, a1, 0.012f), default, default, default,
                Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, sand, sand, meadow);
        }

        var water = batches.For(SoftTextures.Water, MeshPass.SoftWater);
        Color Foam(float t) => new((int)(255 * Math.Clamp((t - 0.8f) / 0.2f, 0f, 1f)), 0, 0, 255);
        for (int r = 0; r < rings; r++)
        {
            float t0 = r / (float)rings, t1 = (r + 1) / (float)rings;
            for (int s = 0; s < segments; s++)
            {
                float a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
                var p00 = P(t0, a0, 0.02f); var p01 = P(t0, a1, 0.02f); var p10 = P(t1, a0, 0.02f); var p11 = P(t1, a1, 0.02f);
                water.Tri(p00, p11, p10, default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, Foam(t0), Foam(t1), Foam(t1));
                if (r > 0) water.Tri(p00, p01, p11, default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, Foam(t0), Foam(t0), Foam(t1));
            }
        }
    }

    // ------------------------------------------------------------------ forest

    /// <summary>Deep in a forest: trees close in on every side, with bushes, ferns, fallen logs and mushrooms.</summary>
    private static void Forest(MeshBatches batches, ArenaSpec spec)
    {
        GroundDisc(batches, SoftTextures.Land("forest", Rgb(82, 138, 76), Rgb(108, 160, 84), Rgb(60, 108, 64), Rgb(120, 102, 68), 0.34f, SoftTextures.Grain.Litter), drift: 0.42f);
        Platforms(batches, SoftTextures.LandTop("forest", Rgb(124, 184, 98), Rgb(82, 142, 76), Rgb(66, 118, 66), SoftTextures.Grain.Litter), Rgb(122, 92, 64));
        Fringe(batches, Rgb(54, 114, 58), Rgb(118, 180, 88), 0.28f);

        var style = spec.Trees;
        TreeRows(batches, style, 5, -11.5f, 5f, 1.3f, (x, z) => false, 500);
        // What closes the view between the trunks: undergrowth as tall as a person among the back rows, and the wooded rise behind them
        for (int i = 0; i < 44; i++)
            SoftFoliage.Bush(batches, new Vector3(-46f + i * 2.0f + Rand(i, 5, 21) * 1.4f, 0, -22f - Rand(i, 6, 21) * 11f), 1.5f + 1.1f * Rand(i, 7, 21), 200 + i, OpenClutterKind.Bush, 0.86f);
        StageLand.Range(Backdrop(batches), StageLand.RangeKind.Hills, -90f, 82f, -36f, 14f, 8.5f, 4, Rgb(58, 104, 66), Rgb(82, 132, 82), Rgb(48, 92, 60), 110);

        // Trees closing in at the sides, and big ones framing the left
        int seed = 700;
        for (float z = -8f; z <= 22f; z += 3.4f)
            for (int k = 0; k < 2; k++)
            {
                seed++;
                float x = -15.5f - k * 3.2f - Rand(seed, 1, 3) * 1.5f;
                Tree(batches, style, x, z + Rand(seed, 2, 3), seed, 9, 1.7f);
            }
        for (float z = -8f; z <= 8f; z += 3.6f)
        {
            seed++;
            Tree(batches, style, 13f + Rand(seed, 3, 3) * 2f, z, seed, 10, 1.6f);
        }

        // Bushes and ferns along the edge of the trees, and in the undergrowth
        for (int i = 0; i < 26; i++)
        {
            float x = -28f + i * 2.1f + Rand(i, 1, 21) * 1.2f, z = -8.5f - Rand(i, 2, 21) * 2.4f;
            if (Rand(i, 4, 21) < 0.42f) SoftFoliage.Piece(batches, OpenClutterKind.Fern, x, z, 1.5f + 0.6f * Rand(i, 3, 21), i);
            else SoftFoliage.Bush(batches, new Vector3(x, 0, z), 0.72f + Rand(i, 3, 21) * 0.5f, i);
        }
        foreach (var (x, z, s) in new[] { (-12.2f, 6f, 1.1f), (-11.5f, 13f, 0.9f), (7.5f, 4f, 0.8f), (9.5f, -3f, 1.1f), (-10f, -4f, 0.95f) })
            SoftFoliage.Bush(batches, new Vector3(x, 0, z), s, (int)(x * 10));
        for (int i = 0; i < 70; i++)
        {
            float x = -24f + Rand(i, 7, 13) * 38f, z = -8f + Rand(i, 8, 13) * 25f;
            if (Clear(x, z, 1.1f) && MathF.Abs(x - Mid(z)) > 2.6f) SoftFoliage.Piece(batches, OpenClutterKind.Fern, x, z, 0.8f + 0.7f * Rand(i, 9, 13), i + 40);
        }

        // Fallen logs with mushrooms, mossy stones
        SoftFoliage.Log(batches, new Vector3(6.5f, 0, -5.5f), 4.2f, 0.42f, 0.25f);
        SoftFoliage.Log(batches, new Vector3(-11f, 0, 1.5f), 3.2f, 0.36f, -0.6f);
        foreach (var (x, z) in new[] { (5.2f, -4.6f), (8.4f, -4.7f), (-10.2f, 2.6f), (3.4f, 6.2f) })
            SoftFoliage.Mushroom(batches, new Vector3(x, 0, z), 0.34f + Rand((int)(x * 10), (int)(z * 10), 7) * 0.12f);
        var stones = batches.For(SceneTextures.White);
        foreach (var (x, z, s) in new[] { (-8.4f, -7.6f, 0.9f), (10.8f, 1.2f, 0.8f), (-13f, 9.6f, 1f), (3.8f, 11.5f, 0.45f) }) SoftFoliage.Rock(stones, x, z, s, (int)(x * 9));
        Grass(batches, 760, Rgb(60, 122, 62), Rgb(136, 196, 98), 0.44f, 6, (x, z) => false, 1);
    }

    /// <summary>The x of the line between the two platforms at a z: what stands on it stands before a Pokémon.</summary>
    private static float Mid(float z) => Enemy.X + (Player.X - Enemy.X) * Math.Clamp((z - Enemy.Z) / (Player.Z - Enemy.Z), 0f, 1f);

    // ------------------------------------------------------------------ cave

    /// <summary>A cave: walls of rock all round, stalagmites, and crystals that glow in the dark.</summary>
    private static void Cave(MeshBatches batches)
    {
        GroundDisc(batches, SoftTextures.Land("cave", Rgb(142, 124, 110), Rgb(172, 152, 134), Rgb(108, 94, 86), Rgb(98, 88, 84), 0.3f, SoftTextures.Grain.Cracks), drift: 0.42f);
        Platforms(batches, SoftTextures.LandTop("cave", Rgb(162, 150, 136), Rgb(124, 114, 104), Rgb(100, 92, 86), SoftTextures.Grain.Cracks), Rgb(98, 88, 82), Top + 0.06f);
        Rubble(batches, Rgb(74, 66, 64), Rgb(120, 108, 98), Rgb(158, 146, 130), null);

        var rock = batches.For(SceneTextures.White);
        var walls = Backdrop(batches);
        var foot = Rgb(92, 82, 80);
        var mid = Rgb(156, 138, 124);
        var lit = Rgb(206, 186, 164);

        // The back wall, curving round behind the field, and the side walls
        int seed = 0;
        for (float x = -72f; x <= 64f; x += 4.2f)
        {
            seed++;
            float z = -24f - 0.004f * x * x - Rand(seed, 1, 41) * 4f;
            float h = 9f + Rand(seed, 2, 41) * 9f;
            float w = 3.6f + Rand(seed, 3, 41) * 2.4f;
            RockMass(walls, new Vector3(x, 0, z), new Vector3(w, h, w * 0.8f), foot, mid, lit, seed);
            RockMass(walls, new Vector3(x + 2f, 0, z - 6f), new Vector3(w * 1.3f, h * 1.5f, w), foot, mid, lit, seed + 400);
        }
        for (float z = -26f; z <= 34f; z += 4f)
        {
            seed++;
            float x = -22f - 0.01f * (z - 4f) * (z - 4f) - Rand(seed, 1, 42) * 2f;
            RockMass(walls, new Vector3(x, 0, z), new Vector3(3.6f, 8f + Rand(seed, 2, 42) * 6f, 3.2f), foot, mid, lit, seed);
            float xr = 17f + 0.012f * z * z + Rand(seed, 3, 42) * 2f;
            if (z < 14f) RockMass(walls, new Vector3(xr, 0, z), new Vector3(3.6f, 8f + Rand(seed, 4, 42) * 6f, 3.2f), foot, mid, lit, seed + 200);
        }

        // Stalagmites and boulders on the floor
        (float X, float Z, float R, float H)[] spikes =
        {
            (-12f, -6f, 0.7f, 2.6f), (-13.5f, -4.4f, 0.45f, 1.6f), (8.5f, -9f, 0.9f, 3.4f), (10.2f, -7.4f, 0.5f, 1.8f),
            (-16f, 8f, 0.8f, 3f), (13f, 2f, 0.7f, 2.4f), (-5f, -15f, 1f, 4f), (3f, -16f, 0.7f, 2.8f), (-11.5f, 15f, 0.5f, 1.7f)
        };
        foreach (var (x, z, r, h) in spikes)
        {
            Stalagmite(rock, new Vector3(x, 0, z), r, h, (int)(x * 7 + z));
            Stalagmite(rock, new Vector3(x + r * 1.5f, 0, z + r * 0.7f), r * 0.55f, h * 0.45f, (int)(x * 5 + z));
        }
        for (int i = 0; i < 16; i++)
        {
            float x = -18f + Rand(i, 1, 43) * 34f, z = -12f + Rand(i, 2, 43) * 26f;
            if (Clear(x, z, 1.2f) && MathF.Abs(x - Mid(z)) > 3f) SoftFoliage.Rock(rock, x, z, 0.3f + MathF.Pow(Rand(i, 3, 43), 2f) * 0.9f, 600 + i, foot, mid, lit);
        }
        // Pools of water caught in the floor, and caps that give a little light at the walls' foot
        for (int i = 0; i < 7; i++)
            SoftFoliage.Piece(batches, OpenClutterKind.GlowCaps, -15f + i * 4.4f + Rand(i, 4, 43) * 2f, -12.5f - Rand(i, 5, 43) * 4f, 1.1f + 0.6f * Rand(i, 6, 43), i);

        // Crystals glowing blue and violet
        (float X, float Z, float S, bool Violet)[] crystals = { (-10f, -8f, 1.2f, false), (11f, -11f, 1.5f, true), (-14.5f, 4f, 1f, true), (6.5f, -14f, 0.9f, false) };
        for (int i = 0; i < crystals.Length; i++)
        {
            var (x, z, s, violet) = crystals[i];
            Crystals(batches, new Vector3(x, 0, z), s, violet ? Rgb(176, 130, 255) : Rgb(110, 190, 255), i);
        }
    }

    /// <summary>A mass of rock standing in beds, dark at the foot and lit on top (<see cref="StageLand.Crag"/>).</summary>
    internal static void RockMass(MeshBuilder b, Vector3 at, Vector3 size, Color foot, Color mid, Color lit, int seed) =>
        StageLand.Crag(b, at, new Vector3(size.X * 1.12f, size.Y, size.Z * 1.12f), foot, mid, lit, seed, 0.42f + 0.25f * Rand(seed, 7, 56));

    internal static void Stalagmite(MeshBuilder b, Vector3 at, float r, float h, int seed = 0) =>
        StageLand.Spike(b, at, r, h, seed, Rgb(104, 92, 86), Rgb(172, 154, 138), Rgb(226, 210, 188));

    /// <summary>A cluster of six-sided crystals leaning out from a point, with a glow round them.</summary>
    internal static void Crystals(MeshBatches batches, Vector3 at, float size, Color color, int seed)
    {
        var b = batches.For(SceneTextures.White);
        for (int k = 0; k < 9; k++)
        {
            // The tallest in the middle; each is six flat sides under a slanted point, dark at its root
            float first = k == 0 ? 1.15f : 1f - 0.055f * k, h = size * (1.15f + Rand(seed, k, 61) * 0.95f) * first, r = size * (0.15f + Rand(seed, k, 62) * 0.09f) * (0.7f + 0.3f * first);
            float a = k * 2.4f + Rand(seed, k, 64), lean = k == 0 ? 0.05f : 0.20f + 0.42f * Rand(seed, k, 63);
            var turn = Matrix4x4.CreateRotationZ(-lean) * Matrix4x4.CreateRotationY(-a) * Matrix4x4.CreateTranslation(at + new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * (k == 0 ? 0f : size * 0.20f));
            Vector3 P(float y, float rr, int i) => Vector3.Transform(new Vector3(MathF.Cos(i * MathF.PI / 3f) * rr, y, MathF.Sin(i * MathF.PI / 3f) * rr), turn);
            Color root = MeshBuilder.Scale(color, 0.42f), body = MeshBuilder.Scale(color, 0.86f), point = PixelCanvas.Light1(color, 0.55f);
            for (int i = 0; i < 6; i++)
            {
                Vector3 p0 = P(-0.05f, r * 0.8f, i), p1 = P(-0.05f, r * 0.8f, i + 1), q0 = P(h * (0.72f + 0.06f * (i % 3)), r, i), q1 = P(h * (0.72f + 0.06f * ((i + 1) % 3)), r, i + 1), tip = P(h, 0f, 0);
                var n = Vector3.Normalize(Vector3.Cross(q0 - p0, p1 - p0));
                if (Vector3.Dot(n, (p0 + p1) * 0.5f - P(0, 0, 0)) < 0f) n = -n;
                float facet = 0.88f + 0.24f * (i * 5 % 6) / 5f;
                Color c0 = MeshBuilder.Scale(root, facet), c1 = MeshBuilder.Scale(body, facet), c2 = MeshBuilder.Scale(point, facet);
                b.Tri(p0, p1, q1, default, default, default, n, n, n, c0, c0, c1);
                b.Tri(p0, q1, q0, default, default, default, n, n, n, c0, c1, c1);
                var m = Vector3.Normalize(n + Vector3.Normalize(tip - P(0, 0, 0)) * 0.7f);
                b.Tri(q0, q1, tip, default, default, default, m, m, m, c1, c1, c2);
            }
        }
        Halo(batches, SceneTextures.SoftGlow, at + new Vector3(0, size * 0.9f, 0.6f), Math.Min(size * 2.4f, 2.6f), new Color(color.R, color.G, color.B, (byte)150));
    }

    // ------------------------------------------------------------------ water

    /// <summary>Out on the water: the platforms are rocky islets ringed with foam, islands on the horizon.</summary>
    private static void Sea(MeshBatches batches)
    {
        var water = batches.For(SoftTextures.Water, MeshPass.SoftWater);
        const int rings = 12, segments = 48;
        const float radius = 120f;
        var calm = new Color(0, 0, 0, 255);
        for (int r = 0; r < rings; r++)
        {
            float r0 = radius * r / rings, r1 = radius * (r + 1) / rings;
            for (int s = 0; s < segments; s++)
            {
                float a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
                Vector3 P(float rr, float a) => new(MathF.Cos(a) * rr, 0f, MathF.Sin(a) * rr - 4f);
                water.Tri(P(r0, a0), P(r1, a1), P(r1, a0), default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, calm, calm, calm);
                water.Tri(P(r0, a0), P(r0, a1), P(r1, a1), default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, calm, calm, calm);
            }
        }

        // The islets: rock rising out of the water under a sandy top, stones broken off it, with foam round them
        var top = SoftTextures.LandTop("islet", Rgb(234, 222, 180), Rgb(208, 192, 148), Rgb(176, 160, 124), SoftTextures.Grain.Ripples);
        foreach (var (center, rad) in new[] { (Enemy, EnemyRadius), (Player, PlayerRadius) })
        {
            batches.For(SceneTextures.White).Lathe(center, new[]
            {
                new Vector2(rad * 1.18f, -0.6f), new Vector2(rad * 1.1f, 0.02f), new Vector2(rad * 1.02f, Top * 0.6f), new Vector2(rad * 0.97f, Top)
            }, 48, i => i <= 1 ? Rgb(112, 108, 112) : Rgb(150, 142, 132));
            Platform(batches, center, rad, top, Rgb(150, 142, 132));
            Foam(water, center, rad * 1.1f, rad * 1.62f);
        }
        Rubble(batches, Rgb(86, 86, 92), Rgb(136, 130, 126), Rgb(186, 178, 162), null, 1.35f);

        // Islands on the horizon, wooded over their rock, and a few sea stacks with grass on their heads
        var land = Backdrop(batches);
        for (int i = 0; i < 7; i++)
        {
            float x = -96f + i * 31f + Rand(i, 1, 71) * 10f, z = -82f - Rand(i, 2, 71) * 26f;
            float w = 10f + Rand(i, 3, 71) * 13f, h = 3.4f + Rand(i, 4, 71) * 5.5f;
            StageLand.Mound(land, new Vector3(x, -0.5f, z), new Vector3(w * 1.25f, h, w * 0.6f), 40 + i, Rgb(214, 204, 170), Rgb(112, 164, 112), Rgb(136, 134, 136), 0.42f, 30);
            StageLand.Mound(land, new Vector3(x + w * 0.35f, -0.5f, z - 3f), new Vector3(w * 0.7f, h * 1.5f, w * 0.45f), 60 + i, Rgb(150, 150, 150), Rgb(104, 152, 114), Rgb(130, 130, 136), 0.5f, 24);
        }
        var stacks = batches.For(SceneTextures.White);
        foreach (var (x, z, h) in new[] { (19f, -24f, 6.2f), (22.5f, -26f, 3.4f), (-27f, -34f, 8f), (-23.5f, -33f, 3.6f), (24f, -40f, 5f), (-14f, -46f, 4.4f) })
        {
            StageLand.Crag(stacks, new Vector3(x, -0.6f, z), new Vector3(2.1f, h, 1.9f), Rgb(92, 90, 98), Rgb(142, 134, 130), Rgb(186, 176, 160), (int)(x * 3 + z), 0.62f, Rgb(116, 164, 98));
            Foam(water, new Vector3(x, 0, z), 2.3f, 3.6f);
        }
        // Stones that break the surface nearer the field
        foreach (var (x, z, s) in new[] { (-14.5f, -6f, 1.5f), (-13f, -5.2f, 0.7f), (11.5f, -9f, 1.3f), (13.6f, 4f, 1.1f), (-17f, 9f, 1.6f), (7.4f, 8.6f, 0.6f) })
        {
            StageLand.Boulder(stacks, new Vector3(x, -0.12f, z), s, (int)(x * 5 + z), Rgb(84, 86, 94), Rgb(134, 128, 126), Rgb(184, 176, 162));
            Foam(water, new Vector3(x, 0, z), s * 0.55f, s * 1.05f);
        }
    }

    /// <summary>A ring of foam on the water round something standing in it (the water shader whitens by vertex red).</summary>
    internal static void Foam(MeshBuilder water, Vector3 center, float inner, float outer)
    {
        const int segments = 40;
        var white = new Color(255, 0, 0, 255);
        var clear = new Color(0, 0, 0, 255);
        for (int s = 0; s < segments; s++)
        {
            float a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
            Vector3 P(float r, float a) => new(center.X + MathF.Cos(a) * r, 0.012f, center.Z + MathF.Sin(a) * r);
            water.Tri(P(inner, a0), P(outer, a1), P(outer, a0), default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, white, clear, clear);
            water.Tri(P(inner, a0), P(inner, a1), P(outer, a1), default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, white, white, clear);
        }
    }

    // ------------------------------------------------------------------ the sea floor (plan 21 · H5)

    /// <summary>
    /// The sea floor: sand with paler and darker patches, the platforms low rock under sandy tops, rows of kelp
    /// behind the field and closing in at its sides, masses of rock and boulders on the sand. No sky and no
    /// horizon: the sea's blue fog takes everything far off.
    /// </summary>
    private static void Underwater(MeshBatches batches)
    {
        GroundDisc(batches, SoftTextures.Land("seafloor", Rgb(196, 190, 150), Rgb(214, 206, 166), Rgb(170, 166, 128), Rgb(150, 156, 112), 0.25f, SoftTextures.Grain.Ripples), drift: 0.3f);

        // Low rock under the sand of each platform, wider at its foot
        var top = SoftTextures.LandTop("seafloor", Rgb(206, 196, 154), Rgb(184, 174, 136), Rgb(164, 154, 120), SoftTextures.Grain.Ripples);
        Rubble(batches, Rgb(60, 72, 76), Rgb(96, 108, 106), Rgb(138, 150, 136), Rgb(96, 134, 96), 1.2f);
        var rim = Rgb(104, 108, 100);
        foreach (var (center, rad) in new[] { (Enemy, EnemyRadius), (Player, PlayerRadius) })
        {
            batches.For(SceneTextures.White).Lathe(center, new[]
            {
                new Vector2(rad * 1.16f, -0.1f), new Vector2(rad * 1.08f, Top * 0.3f), new Vector2(rad * 1.02f, Top * 0.7f), new Vector2(rad * 0.97f, Top)
            }, 48, i => i <= 1 ? Rgb(78, 88, 88) : rim);
            Platform(batches, center, rad, top, rim);
        }

        // Kelp: a forest of it behind the field, thinner before the open water in its middle, and stands closing in at both sides
        var kelp = Backdrop(batches);
        int seed = 900;
        for (int row = 0; row < 4; row++)
        {
            float z = -12f - row * 5f;
            for (float x = -44f; x <= 36f; x += 2.7f - row * 0.15f)
            {
                seed++;
                if (row < 2 && Rand(seed, row, 100) < 0.34f) continue;
                float jx = (Rand(seed, row, 101) - 0.5f) * 1.9f, jz = (Rand(seed, row, 102) - 0.5f) * 3.4f;
                Kelp(kelp, x + jx, z + jz, 4.6f + row * 1.3f + Rand(seed, row, 103) * 4.4f, seed);
            }
        }
        for (float z = -8f; z <= 22f; z += 3.1f)
            for (int k = 0; k < 2; k++)
            {
                seed++;
                float x = -15.5f - k * 2.8f - Rand(seed, 1, 104) * 1.6f;
                Kelp(kelp, x, z + Rand(seed, 2, 104) * 2f, 5f + Rand(seed, 3, 104) * 4f, seed);
            }
        for (float z = -8f; z <= 8f; z += 2.9f)
        {
            seed++;
            Kelp(kelp, 12.8f + Rand(seed, 3, 105) * 2.7f, z, 5f + Rand(seed, 4, 105) * 4f, seed);
        }

        // Coral in gardens of a few kinds each, sea grass between them
        var reef = batches.For(SceneTextures.White);
        foreach (var (gx, gz, many) in new[] { (-11.5f, -5.8f, 7), (-1.5f, -10.4f, 8), (11.2f, -9.4f, 7), (-12.6f, 5.6f, 5), (10.6f, 5.4f, 4), (-20f, -9f, 6), (3.4f, -13f, 5) })
            for (int i = 0; i < many; i++)
            {
                seed++;
                float a = Rand(seed, 1, 110) * MathF.Tau, r = 2.6f * MathF.Sqrt(Rand(seed, 2, 110)), x = gx + MathF.Cos(a) * r * 1.3f, z = gz + MathF.Sin(a) * r;
                if (Clear(x, z, 0.5f)) Coral(reef, x, z, 0.55f + 0.6f * Rand(seed, 3, 110), seed);
            }
        for (int i = 0; i < 240; i++)
        {
            float x = -26f + Rand(i, 1, 111) * 42f, z = -11f + Rand(i, 2, 111) * 28f;
            if (SoftCanvas.Fbm(x * 0.21f + 40f, z * 0.21f + 40f, 112, 0) < 0.5f || !Clear(x, z, 0.2f)) continue;
            SoftFoliage.Tuft(reef, x, z, 0.5f, 0.34f + 0.3f * Rand(i, 3, 111), i, Rgb(52, 104, 78), Rgb(134, 178, 104));
        }

        // The light that comes down through the water in long slanting shafts
        var shafts = batches.For(SceneTextures.SoftGlow, MeshPass.Light);
        for (int i = 0; i < 9; i++)
        {
            float x = -30f + i * 7f + Rand(i, 1, 113) * 4f, z = -20f + Rand(i, 2, 113) * 9f, w = 1.1f + 1.5f * Rand(i, 3, 113), slant = 5f;
            var glow1 = new Color((byte)150, (byte)226, (byte)232, (byte)(26 + 26 * Rand(i, 4, 113)));
            shafts.Quad(new Vector3(x - w, -6f, z), new Vector3(x + w, -6f, z), new Vector3(x + w * 1.4f + slant, 24f, z), new Vector3(x - w * 1.4f + slant, 24f, z), new(0, 1), new(1, 1), new(1, 0), new(0, 0), glow1, Vector3.UnitZ);
        }

        // Masses of rock far behind the kelp and at the sides, boulders on the sand nearer
        var walls = Backdrop(batches);
        var foot = Rgb(52, 70, 78);
        var mid = Rgb(88, 106, 108);
        var lit = Rgb(124, 140, 132);
        for (int i = 0; i < 9; i++)
        {
            float x = -60f + i * 15f + Rand(i, 1, 106) * 6f;
            float z = -34f - Rand(i, 2, 106) * 10f;
            RockMass(walls, new Vector3(x, 0, z), new Vector3(5f + Rand(i, 3, 106) * 3f, 5f + Rand(i, 4, 106) * 6f, 4f), foot, mid, lit, 300 + i);
        }
        RockMass(walls, new Vector3(-24f, 0, 4f), new Vector3(3.4f, 4.6f, 3f), foot, mid, lit, 320);
        RockMass(walls, new Vector3(20f, 0, -4f), new Vector3(3.2f, 4f, 3f), foot, mid, lit, 321);
        var rock = batches.For(SceneTextures.White);
        foreach (var (x, z, s) in new[] { (-12.5f, -3.2f, 0.9f), (9.2f, -6.4f, 1.1f), (11.5f, 2.6f, 0.7f), (-9.6f, 10.5f, 0.8f), (5.4f, -9.6f, 0.6f) })
            SoftFoliage.Rock(rock, x, z, s, (int)(x * 11), foot, mid, lit);
    }

    /// <summary>
    /// A plant of kelp: from one dark holdfast some four to six long straps that wind upward, each its own way, broad in the
    /// middle, crimped along both edges, going from olive at the root to gold green where the light reaches. It sways more the higher it reaches,
    /// and is lit as leaves are, from above on both its faces: the sea's light comes straight down.
    /// </summary>
    private static void Kelp(MeshBuilder b, float x, float z, float height, int seed)
    {
        Color root = Rgb(72, 104, 66), lower = Rgb(118, 156, 84), upper = Rgb(178, 196, 98), tip = Rgb(232, 226, 130);
        Color At(float t, float shade)
        {
            var c = t < 0.4f ? Mix(root, lower, t / 0.4f) : t < 0.8f ? Mix(lower, upper, (t - 0.4f) / 0.4f) : Mix(upper, tip, (t - 0.8f) / 0.2f);
            return MeshBuilder.Sway(MeshBuilder.Scale(c, shade), 0.85f * t);
        }

        int straps = 4 + (int)(Rand(seed, 0, 107) * 2.99f);
        for (int k = 0; k < straps; k++)
        {
            float tall = height * (k == 0 ? 1f : 0.45f + 0.5f * Rand(seed, k, 108)), wide = 0.20f + 0.13f * Rand(seed, k, 109), way = k * 2.1f + Rand(seed, k, 110) * 1.4f;
            float bend = (0.10f + 0.12f * Rand(seed, k, 111)) * tall, waves = 1.1f + 0.7f * Rand(seed, k, 112), phase = Rand(seed, k, 113) * MathF.Tau, face = Rand(seed, k, 114) * MathF.Tau, shade = 0.86f + 0.3f * Rand(seed, k, 115);
            const int n = 11;
            Vector3 P(float t)
            {
                float swing = MathF.Sin(t * waves * MathF.Tau * 0.7f + phase) - MathF.Sin(phase);
                return new Vector3(x + MathF.Cos(way) * bend * t * t + MathF.Cos(face) * swing * 0.16f * MathF.Sqrt(tall) * t, t * tall - 0.05f, z + MathF.Sin(way) * bend * t * t + MathF.Sin(face) * swing * 0.16f * MathF.Sqrt(tall) * t);
            }
            for (int i = 0; i < n; i++)
            {
                float t0 = i / (float)n, t1 = (i + 1) / (float)n;
                Vector3 p0 = P(t0), p1 = P(t1);
                (Vector3 Side, Vector3 Normal, float W) Across(float t)
                {
                    float turn = face + 1.1f * MathF.Sin(t * 5f + phase);
                    var side = new Vector3(MathF.Cos(turn), 0, MathF.Sin(turn));
                    float w = wide * MathF.Pow(MathF.Max(0f, MathF.Sin(MathF.PI * (0.10f + 0.90f * t))), 0.6f);
                    return (side, Vector3.Normalize(new Vector3(-side.Z * 0.45f, 1f, side.X * 0.45f)), t >= 0.999f ? 0.012f : w * (1f + 0.16f * MathF.Sin(t * n * MathF.PI * 1.7f + phase)));
                }
                var (s0, n0, w0) = Across(t0); var (s1, n1, w1) = Across(t1);
                // The edges crimp out of the strap's plane by turns; the rib down its middle is paler
                Vector3 c0 = new Vector3(-s0.Z, 0, s0.X) * (0.35f * w0 * (i % 2 == 0 ? 1f : -1f)), c1 = new Vector3(-s1.Z, 0, s1.X) * (0.35f * w1 * (i % 2 == 0 ? -1f : 1f));
                Color m0 = At(t0, shade * 1.14f), m1 = At(t1, shade * 1.14f), e0 = At(t0, shade * 0.84f), e1 = At(t1, shade * 0.84f);
                foreach (float way1 in new[] { -1f, 1f })
                {
                    Vector3 a0 = p0 + s0 * w0 * way1 + c0 * way1, a1 = p1 + s1 * w1 * way1 + c1 * way1;
                    b.Tri(p0, a0, p1, default, default, default, n0, n0, n1, m0, e0, m1);
                    b.Tri(a0, a1, p1, default, default, default, n0, n1, n1, e0, e1, m1);
                    b.Tri(p1, a0, p0, default, default, default, n0, n0, n1, m1, e0, m0);
                    b.Tri(p1, a1, a0, default, default, default, n1, n1, n0, m1, e1, e0);
                }
            }
        }
    }

    /// <summary>
    /// A coral about <paramref name="size"/> units across, of one of four builds: a fan of forking branches, a stand of tubes, a brain coral's
    /// furrowed dome, or a table on its foot; in coral pink, orange, violet, gold or teal.
    /// </summary>
    internal static void Coral(MeshBuilder b, float x, float z, float size, int seed)
    {
        Color[] hues = { Rgb(255, 104, 112), Rgb(255, 150, 70), Rgb(206, 120, 240), Rgb(255, 214, 92), Rgb(96, 226, 210), Rgb(255, 124, 190) };
        var hue = hues[(int)(Rand(seed, 1, 120) * 5.99f)];
        Color deep = Mix(MeshBuilder.Scale(hue, 0.68f), Rgb(70, 80, 130), 0.18f), pale = Mix(hue, Rgb(255, 250, 236), 0.45f);
        var at = new Vector3(x, 0, z);
        void Branch(Vector3 from, Vector3 to, float r0, float r1, Color c0, Color c1)
        {
            var d = Vector3.Normalize(to - from); var u = Vector3.Normalize(Vector3.Cross(d, MathF.Abs(d.Y) > 0.9f ? Vector3.UnitX : Vector3.UnitY)); var v = Vector3.Cross(d, u);
            const int n = 6;
            for (int i = 0; i < n; i++)
            {
                float a0 = i * MathF.Tau / n, a1 = (i + 1) * MathF.Tau / n;
                Vector3 n0 = u * MathF.Cos(a0) + v * MathF.Sin(a0), n1 = u * MathF.Cos(a1) + v * MathF.Sin(a1);
                b.Tri(from + n0 * r0, from + n1 * r0, to + n1 * r1, default, default, default, n0, n1, n1, c0, c0, c1);
                b.Tri(from + n0 * r0, to + n1 * r1, to + n0 * r1, default, default, default, n0, n1, n0, c0, c1, c1);
                b.Tri(to + n0 * r1, to + n1 * r1, to + d * r1 * 0.8f, default, default, default, n0, n1, d, c1, c1, c1);
            }
        }
        float build = Rand(seed, 2, 120);
        switch (build < 0.40f ? 0 : build < 0.64f ? 1 : build < 0.86f ? 2 : 3)
        {
            case 0:
                // A fan: branches that fork twice in one plane, turned some way to the lens
                float turn = (Rand(seed, 3, 120) - 0.5f) * 1.2f;
                var wide = new Vector3(MathF.Cos(turn), 0, MathF.Sin(turn));
                void Fork(Vector3 from, float lean, float len, float r, int left, int id)
                {
                    var to = from + (wide * MathF.Sin(lean) + Vector3.UnitY * MathF.Cos(lean)) * len;
                    float t = 1f - left / 3f;
                    Branch(from, to, r, r * 0.72f, Mix(deep, hue, t), Mix(deep, hue, t + 0.33f));
                    if (left == 0) { b.Ellipsoid(to, new Vector3(r * 1.15f), pale, 6, 4); return; }
                    foreach (float way in new[] { -1f, 1f }) Fork(to, lean + way * (0.34f + 0.22f * Rand(seed, id * 3 + (way > 0 ? 1 : 0), 121)), len * (0.72f + 0.12f * Rand(seed, id, 122)), r * 0.72f, left - 1, id * 2 + (way > 0 ? 1 : 0));
                }
                for (int k = 0; k < 3; k++) Fork(at, (k - 1) * 0.5f + (Rand(seed, k, 123) - 0.5f) * 0.2f, size * 0.42f, size * 0.075f, 2, 10 + k);
                break;
            case 1:
                for (int i = 0; i < 9; i++)
                {
                    // Tubes of all heights, open at the top
                    float a = i * 2.4f, r = size * 0.13f * MathF.Sqrt(i), h = size * (0.95f - 0.07f * i) * (0.7f + 0.5f * Rand(seed, i, 124)), w = size * (0.085f + 0.03f * Rand(seed, i, 125));
                    var foot = at + new Vector3(MathF.Cos(a) * r, -0.05f, MathF.Sin(a) * r);
                    b.Lathe(foot, new[] { new Vector2(w * 0.8f, 0f), new Vector2(w * 0.86f, h * 0.6f), new Vector2(w * 1.18f, h), new Vector2(w * 0.8f, h * 0.99f), new Vector2(w * 0.55f, h * 0.8f), new Vector2(0f, h * 0.78f) }, 9, k => k == 0 ? deep : k == 1 ? hue : k == 2 ? pale : deep);
                }
                break;
            case 2:
                // A brain coral: a dome whose furrows wind
                var dome = new MeshBuilder();
                dome.Ellipsoid(Vector3.Zero, new Vector3(size * 0.55f, size * 0.42f, size * 0.55f), hue, 26, 16);
                dome.MapVertices((p, n, _) =>
                {
                    float w = MathF.Sin(p.X / size * 19f + 2.6f * MathF.Sin(p.Z / size * 11f + seed)) * MathF.Cos(p.Z / size * 15f + 2f * MathF.Sin(p.X / size * 9f));
                    return (n, Mix(deep, pale, Math.Clamp(0.5f + 0.55f * w, 0f, 1f)));
                });
                b.Append(dome, Matrix4x4.CreateTranslation(at + new Vector3(0, size * 0.08f, 0)));
                break;
            default:
                // A table coral: two plates on one foot, their rims pale
                for (int k = 0; k < 2; k++)
                {
                    float y = size * (0.28f + 0.24f * k), r = size * (0.62f - 0.14f * k), off = size * 0.16f;
                    var mid = at + new Vector3((Rand(seed, k, 126) - 0.5f) * off, y, (Rand(seed, k, 127) - 0.5f) * off);
                    Branch(at with { Y = k == 0 ? -0.05f : y - size * 0.26f }, mid, size * 0.13f, size * 0.08f, deep, hue);
                    b.Lathe(mid, new[] { new Vector2(0.02f, -size * 0.02f), new Vector2(r * 0.7f, size * 0.02f), new Vector2(r, size * 0.075f), new Vector2(r * 0.96f, size * 0.115f), new Vector2(r * 0.5f, size * 0.07f), new Vector2(0f, size * 0.06f) }, 14, i => i <= 1 ? deep : i <= 3 ? pale : hue);
                }
                break;
        }
    }

    // ------------------------------------------------------------------ snow

    /// <summary>A snowfield: snow-laden pines, drifts and capped rocks under white mountains.</summary>
    private static void Snow(MeshBatches batches)
    {
        GroundDisc(batches, SoftTextures.Land("snow", Rgb(232, 238, 247), Rgb(249, 251, 255), Rgb(208, 219, 236), Rgb(218, 227, 242), 0.2f, SoftTextures.Grain.Drift), drift: 0.16f);
        Platforms(batches, SoftTextures.LandTop("snow", Rgb(251, 253, 255), Rgb(226, 234, 246), Rgb(198, 210, 228), SoftTextures.Grain.Drift), Rgb(178, 190, 210));
        Rubble(batches, Rgb(92, 100, 122), Rgb(132, 140, 158), Rgb(184, 192, 208), Rgb(248, 250, 255));

        int seed = 0;
        for (int row = 0; row < 3; row++)
        {
            float z = -15f - row * 6f;
            for (float x = -40f; x <= 28f; x += 2.5f - row * 0.2f)
            {
                seed++;
                float jx = (Rand(seed, row, 1) - 0.5f) * 1.8f, jz = (Rand(seed, row, 2) - 0.5f) * 3f;
                if (SoftCanvas.Noise((x + 60f) / 7f, row * 1.7f + 9f, 20) < 0.40f - row * 0.08f) continue;
                SnowPine(batches, x + jx, z + jz, seed, 0.82f + row * 0.2f + Rand(seed, row, 3) * 0.42f);
            }
        }
        for (int i = 0; i < 6; i++) SnowPine(batches, -17f - i * 1.8f, 4f - i * 3.2f, 100 + i, 1.25f);
        for (int i = 0; i < 16; i++)
        {
            float x = -30f + i * 3.4f + Rand(i, 1, 86) * 2f, z = -11.8f - Rand(i, 2, 86) * 3f;
            if (Rand(i, 3, 86) < 0.7f) SoftFoliage.Bush(batches, new Vector3(x, 0, z), 0.5f + 0.4f * Rand(i, 4, 86), i, OpenClutterKind.SnowBush);
        }

        SnowPeaks(batches);

        // Drifts and capped rocks
        var white = batches.For(SceneTextures.White);
        var drifts = batches.For(SceneTextures.White, MeshPass.Ground);
        for (int i = 0; i < 22; i++)
        {
            float x = -26f + Rand(i, 1, 82) * 46f, z = -11f + Rand(i, 2, 82) * 28f, s = 0.8f + Rand(i, 3, 82) * 1.8f;
            if (!Clear(x, z, s * 1.2f)) continue;
            StageLand.Mound(drifts, new Vector3(x, -0.03f, z), new Vector3(s * 1.9f, s * 0.30f, s * 1.1f), 90 + i, Rgb(196, 210, 234), Rgb(232, 239, 250), null, 0.10f);
        }
        foreach (var (x, z, s) in new[] { (-13.5f, -3.5f, 0.9f), (9.5f, 6.2f, 0.8f), (12f, -4.8f, 0.7f), (-9.5f, -11.5f, 1.1f), (15.5f, 1.4f, 1f) })
            SoftFoliage.Rock(white, x, z, s, (int)(x * 7), Rgb(92, 98, 120), Rgb(134, 142, 160), Rgb(180, 188, 204), Rgb(249, 251, 255));
        // Dry stalks of grass through the snow
        for (int i = 0; i < 90; i++)
        {
            float x = -24f + Rand(i, 5, 87) * 42f, z = -9f + Rand(i, 6, 87) * 28f;
            if (Clear(x, z, 0.4f) && SoftCanvas.Noise(x / 4f + 9f, z / 4f + 9f, 88) > 0.52f) SoftFoliage.Tuft(drifts, x, z, 0.5f, 0.34f, i, Rgb(150, 140, 112), Rgb(214, 204, 172));
        }
    }

    /// <summary>The mountains beyond a snowfield: a far range of peaks, pale, and a nearer lower one of rock and snow.</summary>
    private static void SnowPeaks(MeshBatches batches)
    {
        var land = Backdrop(batches);
        StageLand.Range(land, StageLand.RangeKind.Peaks, -170f, 160f, -100f, 30f, 17f, 3, Rgb(152, 170, 200), Rgb(232, 240, 251), Rgb(168, 184, 210), 150);
        StageLand.Range(land, StageLand.RangeKind.Peaks, -120f, 112f, -62f, 16f, 7.6f, 6, Rgb(98, 112, 142), Rgb(240, 245, 253), Rgb(122, 136, 166), 150);
    }

    /// <summary>A pine under snow.</summary>
    internal static void SnowPine(MeshBatches batches, float cx, float cz, int seed, float scale) => SoftFoliage.Pine(batches, cx, cz, seed, 0, scale, snow: true);

    // ------------------------------------------------------------------ sand

    /// <summary>A desert: rippled sand, dunes and banded mesas, dry shrubs and bleached rocks.</summary>
    private static void Desert(MeshBatches batches)
    {
        GroundDisc(batches, SoftTextures.Land("sand", Rgb(228, 200, 148), Rgb(243, 221, 173), Rgb(204, 172, 120), Rgb(214, 184, 134), 0.1f, SoftTextures.Grain.Ripples), drift: 0.22f);
        Platforms(batches, SoftTextures.LandTop("sand", Rgb(242, 224, 182), Rgb(216, 190, 142), Rgb(190, 160, 116), SoftTextures.Grain.Ripples), Rgb(178, 138, 96));
        Rubble(batches, Rgb(158, 110, 82), Rgb(198, 152, 112), Rgb(232, 200, 158), Rgb(238, 214, 166));

        Dunes(batches);

        // Rocks fallen from the mesas, sand blown up against them
        var white = batches.For(SceneTextures.White);
        var sand = batches.For(SceneTextures.White, MeshPass.Ground);
        foreach (var (x, z, s) in new[] { (-13.5f, -3.5f, 1f), (-9.5f, -11.5f, 1.5f), (10f, -6f, 1.1f), (14f, 1f, 0.8f), (-2.5f, 20.5f, 0.6f), (-18f, 7f, 1.6f) })
        {
            SoftFoliage.Rock(white, x, z, s, (int)(x * 9), Rgb(164, 112, 82), Rgb(204, 156, 116), Rgb(236, 204, 162), Rgb(240, 218, 172));
            StageLand.Mound(sand, new Vector3(x + 0.5f * s, -0.02f, z + 0.3f * s), new Vector3(s * 2.1f, s * 0.26f, s * 1.3f), (int)(x * 4), Rgb(224, 196, 146), Rgb(244, 224, 178));
        }
        // Dune grass, agaves and dry shrubs
        for (int i = 0; i < 74; i++)
        {
            float x = -24f + Rand(i, 1, 92) * 42f, z = -12f + Rand(i, 2, 92) * 30f, pick = Rand(i, 3, 92);
            if (!Clear(x, z, 0.8f) || SoftCanvas.Noise(x / 5f + 7f, z / 5f + 7f, 93) < 0.40f) continue;
            if (pick < 0.62f) SoftFoliage.Piece(batches, OpenClutterKind.DuneGrass, x, z, 0.8f + 0.7f * Rand(i, 4, 92), i);
            else if (pick < 0.84f) SoftFoliage.Piece(batches, OpenClutterKind.Agave, x, z, 0.8f + 0.7f * Rand(i, 4, 92), i);
            else if (MathF.Abs(x - Mid(z)) > 4f) SoftFoliage.Bush(batches, new Vector3(x, 0, z), 0.34f + 0.3f * Rand(i, 4, 92), i, OpenClutterKind.GorseBush, 1.9f);
        }
    }

    /// <summary>The desert beyond the field: dune behind dune, each with one clean crest, and mesas on the horizon.</summary>
    private static void Dunes(MeshBatches batches)
    {
        var land = Backdrop(batches);
        StageLand.Range(land, StageLand.RangeKind.Dunes, -70f, 62f, -17f, 9f, 1.5f, 2, Rgb(214, 178, 124), Rgb(246, 222, 172), Rgb(228, 190, 138), 120);
        StageLand.Range(land, StageLand.RangeKind.Dunes, -90f, 82f, -31f, 13f, 3.0f, 5, Rgb(208, 168, 114), Rgb(244, 216, 164), Rgb(224, 182, 130), 120);
        StageLand.Range(land, StageLand.RangeKind.Dunes, -120f, 112f, -52f, 20f, 5.0f, 9, Rgb(206, 164, 114), Rgb(240, 210, 160), Rgb(220, 178, 130), 120);
        foreach (var (x, z, r, h) in new[] { (-66f, -98f, 13f, 9.5f), (-24f, -118f, 20f, 11.5f), (10f, -104f, 7f, 8f), (44f, -108f, 15f, 10.5f), (84f, -96f, 14f, 9f) })
            StageLand.Mesa(land, new Vector3(x, -1f, z), r, h, (int)x);
    }

    // ------------------------------------------------------------------ a city's paving (plan 22, wave 48)

    /// <summary>
    /// The street of a city or a town (a battle begun on paving where the area's header names a city's background):
    /// pale flagstones, platforms of paving ringed in stone, a row of buildings behind the field whose windows light
    /// up after dark, lamps, and trees in round planters at the sides.
    /// </summary>
    private static void City(MeshBatches batches)
    {
        GroundDisc(batches, SoftTextures.Tiles("city", Rgb(222, 216, 200), Rgb(210, 204, 186), Rgb(170, 164, 150)));
        Platforms(batches, SoftTextures.Top("city", Rgb(234, 228, 212), Rgb(214, 206, 188), Rgb(160, 152, 138), rings: 2), Rgb(150, 146, 140));

        var walls = Backdrop(batches);
        var glass = batches.For(SceneTextures.White, MeshPass.Light);
        // The row of buildings behind the field: blocks of cream, brick, slate and coral, each with rows of windows
        Color[] fronts = { Rgb(236, 226, 204), Rgb(176, 96, 78), Rgb(150, 160, 178), Rgb(232, 150, 132), Rgb(214, 200, 168), Rgb(120, 132, 154) };
        float x = -60f;
        for (int i = 0; x < 52f; i++)
        {
            float w = 7f + Rand(i, 1, 141) * 6f, h = 8f + Rand(i, 2, 141) * 10f, z = -20f - Rand(i, 3, 141) * 5f;
            var front = fronts[i % fronts.Length];
            walls.Box(new Vector3(x, 0f, z - 8f), new Vector3(x + w, h, z), front, BoxFaces.All);
            // a roof's edge and a plinth in a darker tone
            walls.Box(new Vector3(x - 0.2f, h, z - 8.2f), new Vector3(x + w + 0.2f, h + 0.5f, z + 0.2f), MeshBuilder.Scale(front, 0.78f), BoxFaces.All);
            walls.Box(new Vector3(x, 0f, z), new Vector3(x + w, 1.2f, z + 0.15f), MeshBuilder.Scale(front, 0.7f), BoxFaces.All);
            for (float wy = 2.4f; wy + 1.8f < h; wy += 3.2f)
                for (float wx = x + 1.2f; wx + 1.4f < x + w - 0.6f; wx += 2.4f)
                {
                    walls.Box(new Vector3(wx - 0.15f, wy - 0.15f, z), new Vector3(wx + 1.55f, wy + 1.95f, z + 0.1f), MeshBuilder.Scale(front, 0.6f), BoxFaces.All);
                    glass.Quad(new Vector3(wx, wy, z + 0.12f), new Vector3(wx + 1.4f, wy, z + 0.12f), new Vector3(wx + 1.4f, wy + 1.8f, z + 0.12f), new Vector3(wx, wy + 1.8f, z + 0.12f),
                        new(0, 1), new(1, 1), new(1, 0), new(0, 0), Rgb(255, 232, 170), Vector3.UnitZ);
                }
            x += w + 0.6f + Rand(i, 4, 141) * 1.2f;
        }

        var white = batches.For(SceneTextures.White);
        // Lamps along the kerb behind the field, their heads lit after dark
        foreach (float lx in new[] { -26f, -12f, 2f, 16f })
        {
            white.Cylinder(new Vector3(lx, 0f, -14f), 0.14f, 0.12f, 5f, 8, Rgb(70, 76, 92));
            white.Box(new Vector3(lx - 0.5f, 5f, -14.3f), new Vector3(lx + 0.5f, 5.3f, -13.7f), Rgb(70, 76, 92), BoxFaces.All);
            Halo(batches, SceneTextures.SoftGlow, new Vector3(lx, 4.9f, -14f), 2.4f, new Color(255, 236, 190, 150));
        }
        // Trees in round planters at the sides of the field
        foreach (var (px, pz, s) in new[] { (-17f, 2f, 1.1f), (-20f, -6f, 1.2f), (14f, -9f, 1f), (17f, 4f, 1.1f) })
        {
            white.Cylinder(new Vector3(px, 0f, pz), 1.1f * s, 1.0f * s, 0.8f, 16, Rgb(176, 168, 152));
            SoftFoliage.Round(batches, px, pz, (int)(px * 7 + pz), 7, s * 1.15f, 0.75f);
            for (int k = 0; k < 5; k++) SoftFoliage.Piece(batches, k % 2 == 0 ? OpenClutterKind.FlowerBush : OpenClutterKind.Bush, px + MathF.Cos(k * 1.26f) * 0.62f * s, pz + MathF.Sin(k * 1.26f) * 0.62f * s, 0.5f, k + (int)px, 0.72f);
        }
        // Benches between them
        foreach (var (bx, bz) in new[] { (-14f, -10f), (9f, -12f) })
        {
            white.Box(new Vector3(bx - 1.4f, 0.5f, bz - 0.3f), new Vector3(bx + 1.4f, 0.65f, bz + 0.3f), Rgb(150, 104, 70), BoxFaces.All);
            white.Box(new Vector3(bx - 1.4f, 0.65f, bz - 0.35f), new Vector3(bx + 1.4f, 1.3f, bz - 0.25f), Rgb(150, 104, 70), BoxFaces.All);
            foreach (float leg in new[] { -1.2f, 1.2f })
                white.Box(new Vector3(bx + leg - 0.08f, 0f, bz - 0.25f), new Vector3(bx + leg + 0.08f, 0.5f, bz + 0.25f), Rgb(70, 76, 92), BoxFaces.All);
        }
    }

    /// <summary>
    /// The sky (plan 14 · B2): a sea of cloud far below, the two platforms heaps of cloud under soft white tops, and puffs
    /// drifting at the sides and behind; nothing stands on the ground, since there is none.
    /// </summary>
    private static void Sky(MeshBatches batches)
    {
        // The sea of cloud, well below the platforms: it takes the light as the ground does, and casts nothing
        var under = batches.For(SoftTextures.Ground("cloudsea", Rgb(168, 192, 226), Rgb(204, 218, 242), Rgb(124, 158, 208), Rgb(190, 208, 236), 0.35f), MeshPass.Ground);
        const int rings = 12, segments = 48;
        const float radius = 120f, depth = -9f;
        for (int r = 0; r < rings; r++)
        {
            float r0 = radius * r / rings, r1 = radius * (r + 1) / rings;
            for (int s = 0; s < segments; s++)
            {
                float a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
                Vector3 P(float rr, float a) => new(MathF.Cos(a) * rr, depth, MathF.Sin(a) * rr - 4f);
                Vector2 T(Vector3 p) => new(p.X / 26f, p.Z / 26f);
                var p00 = P(r0, a0); var p01 = P(r0, a1); var p10 = P(r1, a0); var p11 = P(r1, a1);
                under.Tri(p00, p11, p10, T(p00), T(p11), T(p10), Color.White, Vector3.UnitY);
                under.Tri(p00, p01, p11, T(p00), T(p01), T(p11), Color.White, Vector3.UnitY);
            }
        }

        // Heaps of cloud rising out of that sea, near and far, so that it has crests and hollows
        Color fold = Rgb(112, 152, 210), crest = Rgb(206, 220, 242);
        var swell = batches.For(SceneTextures.White, MeshPass.Ground);
        for (int i = 0; i < 54; i++)
        {
            float a = i * 2.399f, r = 9f + 1.35f * i, x = MathF.Cos(a) * r * 1.15f - 4f, z = MathF.Sin(a) * r - 8f, size = 3.6f + 3.4f * Rand(i, 1, 156) + r * 0.05f;
            StageLand.Cloud(swell, new Vector3(x, -9.6f - size * 0.12f, z), size, 90 + i, fold, crest, 1f);
        }

        // The platforms: a heap of cloud under a flat white top, a little grey-blue in its folds
        var top = SoftTextures.Top("sky", Rgb(252, 253, 255), Rgb(234, 240, 250), Rgb(206, 218, 238), rings: 2);
        var puff = batches.For(SceneTextures.White, MeshPass.Ground);
        int salt = 0;
        foreach (var (center, rad) in new[] { (Enemy, EnemyRadius), (Player, PlayerRadius) })
        {
            Platform(batches, center, rad, top, Rgb(214, 224, 242));
            salt++;
            for (int i = 0; i < 9; i++)
            {
                float a = i * MathF.Tau / 9f + Rand(i, salt, 151) * 0.4f;
                float r = rad * (0.62f + Rand(i, salt, 152) * 0.3f), size = rad * (0.34f + Rand(i, salt, 153) * 0.16f);
                var at = center + new Vector3(MathF.Cos(a) * r, -size * 0.55f, MathF.Sin(a) * r);
                puff.Ellipsoid(at, new Vector3(size, size * 0.62f, size), ring => ring < 5 ? Rgb(132, 166, 218) : Rgb(222, 232, 248));
            }
        }

        // Clouds drifting at the sides of the field and behind it, clear of the platforms
        for (int i = 0; i < 16; i++)
        {
            float x = -50f + Rand(i, 1, 154) * 92f, z = -44f + Rand(i, 2, 154) * 38f, y = -5f + Rand(i, 3, 154) * 9f;
            if (Clear(x, z, 7f)) StageLand.Cloud(puff, new Vector3(x, y, z), 3f + Rand(i, 4, 154) * 4.6f, 30 + i, Rgb(132, 166, 218), Rgb(228, 236, 250));
        }
    }

    /// <summary>
    /// A Team Star base's yard (plan 34 · PD5; style guide, "Arenas (G8)", "Star base"): a beaten dirt yard, the two
    /// platforms the crew's painted pads (black, a ring of hot pink, a yellow star laid in the top), the base's black
    /// tent behind the field striped in pink and yellow with its lit star over the door, crates and drums at the sides
    /// and four floodlight masts. Our own picture of a gang's camp; nothing of the originals'.
    /// </summary>
    private static void StarBase(MeshBatches batches)
    {
        GroundDisc(batches, SoftTextures.Land("starbase", Rgb(176, 150, 116), Rgb(160, 134, 104), Rgb(132, 110, 86), Rgb(150, 126, 98), 0.3f, SoftTextures.Grain.Grit));
        Platforms(batches, SoftTextures.Top("starbase", Rgb(70, 64, 78), Rgb(46, 42, 52), Rgb(236, 86, 160), rings: 2), Rgb(40, 36, 46));
        var white = batches.For(SceneTextures.White);
        // A yellow star laid in each pad's top, its points a little proud of the paint
        foreach (var (center, rad) in new[] { (Enemy, EnemyRadius), (Player, PlayerRadius) })
        {
            float y = Top + 0.02f, outer = rad * 0.55f, inner = outer * 0.42f;
            var star = Rgb(246, 206, 72);
            for (int k = 0; k < 5; k++)
            {
                float a = -MathF.PI / 2 + k * MathF.Tau / 5;
                float a0 = a - MathF.PI / 5, a1 = a + MathF.PI / 5;
                var tip = center with { X = center.X + MathF.Cos(a) * outer, Y = y, Z = center.Z + MathF.Sin(a) * outer };
                var left = center with { X = center.X + MathF.Cos(a0) * inner, Y = y, Z = center.Z + MathF.Sin(a0) * inner };
                var right = center with { X = center.X + MathF.Cos(a1) * inner, Y = y, Z = center.Z + MathF.Sin(a1) * inner };
                var mid = center with { Y = y };
                white.Tri(mid, right, tip, Vector2.Zero, Vector2.Zero, Vector2.Zero, star, Vector3.UnitY);
                white.Tri(mid, tip, left, Vector2.Zero, Vector2.Zero, Vector2.Zero, star, Vector3.UnitY);
            }
        }

        // The base's tent behind the field: seven panels round a pole, black striped in pink and yellow
        var walls = Backdrop(batches);
        var apex = new Vector3(-4f, 13f, -30f);
        const int panels = 7;
        const float tentRadius = 11f;
        for (int k = 0; k < panels; k++)
        {
            float a0 = MathF.PI * (0.05f + 0.9f * k / panels), a1 = MathF.PI * (0.05f + 0.9f * (k + 1) / panels);
            // The half of the tent that faces the field (its back hidden behind it)
            var p0 = new Vector3(apex.X + MathF.Cos(a0) * tentRadius, 0f, apex.Z + MathF.Sin(a0) * tentRadius * 0.7f);
            var p1 = new Vector3(apex.X + MathF.Cos(a1) * tentRadius, 0f, apex.Z + MathF.Sin(a1) * tentRadius * 0.7f);
            var colour = k % 3 == 1 ? Rgb(236, 86, 160) : k % 3 == 2 ? Rgb(246, 206, 72) : Rgb(40, 36, 46);
            var normal = Vector3.Normalize(Vector3.Cross(p1 - p0, apex - p0));
            if (normal.Z < 0) normal = -normal;
            walls.Tri(p0, p1, apex, Vector2.Zero, Vector2.Zero, Vector2.Zero, colour, normal);
            walls.Tri(p0, apex, p1, Vector2.Zero, Vector2.Zero, Vector2.Zero, colour, -normal);
        }
        // Its door, a dark gap at the middle panel's foot, and the star over it, lit
        walls.Box(new Vector3(-5.6f, 0f, -22.4f), new Vector3(-2.4f, 3.6f, -22.1f), Rgb(18, 16, 22), BoxFaces.All);
        var lit = batches.For(SceneTextures.White, MeshPass.Light);
        var starAt = new Vector3(-4f, 5.6f, -22.0f);
        for (int k = 0; k < 5; k++)
        {
            float a = -MathF.PI / 2 + k * MathF.Tau / 5;
            float a0 = a - MathF.PI / 5, a1 = a + MathF.PI / 5;
            Vector3 P(float ang, float r) => starAt + new Vector3(MathF.Cos(ang) * r, -MathF.Sin(ang) * r, 0f);
            lit.Tri(starAt, P(a, 1.6f), P(a1, 0.65f), Vector2.Zero, Vector2.Zero, Vector2.Zero, Rgb(255, 214, 96), Vector3.UnitZ);
            lit.Tri(starAt, P(a0, 0.65f), P(a, 1.6f), Vector2.Zero, Vector2.Zero, Vector2.Zero, Rgb(255, 214, 96), Vector3.UnitZ);
        }
        Halo(batches, SceneTextures.SoftGlow, starAt, 4.2f, new Color(255, 120, 190, 150));

        // Crates and drums at both sides of the field
        foreach (var (cx, cz, n) in new[] { (-19f, -6f, 3), (16f, -8f, 2), (-22f, 3f, 2), (19f, 2f, 3) })
        {
            for (int k = 0; k < n; k++)
            {
                float x = cx + (k % 2) * 2.2f, y = (k / 2) * 2f;
                white.Box(new Vector3(x - 1f, y, cz - 1f), new Vector3(x + 1f, y + 2f, cz + 1f), Rgb(120, 96, 70), BoxFaces.All);
                white.Box(new Vector3(x - 1.02f, y + 0.85f, cz - 1.02f), new Vector3(x + 1.02f, y + 1.15f, cz + 1.02f), Rgb(70, 56, 44), BoxFaces.All);
            }
            white.Cylinder(new Vector3(cx + 4f, 0f, cz + 1.5f), 0.7f, 0.7f, 1.8f, 12, (int)cx % 2 == 0 ? Rgb(196, 62, 104) : Rgb(60, 56, 70));
        }
        // Four floodlight masts, their lamps added light
        foreach (var (lx, lz) in new[] { (-28f, -14f), (-12f, -18f), (6f, -18f), (24f, -14f) })
        {
            white.Cylinder(new Vector3(lx, 0f, lz), 0.18f, 0.14f, 8f, 8, Rgb(60, 56, 70));
            white.Box(new Vector3(lx - 1.1f, 8f, lz - 0.3f), new Vector3(lx + 1.1f, 8.8f, lz + 0.3f), Rgb(40, 36, 46), BoxFaces.All);
            lit.Quad(new Vector3(lx - 1f, 8.05f, lz + 0.32f), new Vector3(lx + 1f, 8.05f, lz + 0.32f), new Vector3(lx + 1f, 8.75f, lz + 0.32f), new Vector3(lx - 1f, 8.75f, lz + 0.32f),
                new(0, 1), new(1, 1), new(1, 0), new(0, 0), Rgb(255, 246, 220), Vector3.UnitZ);
            Halo(batches, SceneTextures.SoftGlow, new Vector3(lx, 8.4f, lz + 0.4f), 3f, new Color(255, 240, 210, 140));
        }
    }

    // ------------------------------------------------------------------ indoors

    /// <summary>A room: floorboards, panelled walls with windows, shelves and plants, and a rug under each Pokémon.</summary>
    private static void Room(MeshBatches batches)
    {
        Floor(batches, SoftTextures.Planks("room", Rgb(206, 160, 112), Rgb(150, 104, 68)), -44f, -20f, 40f, 40f, 8f);
        var rug = SoftTextures.Top("rug", Rgb(206, 96, 84), Rgb(176, 66, 64), Rgb(236, 206, 146), rings: 3);
        Platforms(batches, rug, Rgb(150, 56, 56), 0.05f, 0f);

        var white = batches.For(SceneTextures.White);
        var walls = Backdrop(batches);
        var plaster = Rgb(238, 228, 208);
        var panel = Rgb(176, 138, 102);
        var trim = Rgb(120, 86, 62);
        // Back wall and the side walls
        Wall(walls, new Vector3(-44f, 0, BattleStage.RoomNorth), new Vector3(40f, 0, BattleStage.RoomNorth), 14f, plaster, panel, trim);
        Wall(walls, new Vector3(BattleStage.RoomWest, 0, BattleStage.WallsSouth), new Vector3(BattleStage.RoomWest, 0, BattleStage.RoomNorth), 14f, plaster, panel, trim);
        Wall(walls, new Vector3(BattleStage.RoomEast, 0, BattleStage.RoomNorth), new Vector3(BattleStage.RoomEast, 0, BattleStage.WallsSouth), 14f, plaster, panel, trim);

        // Windows on the back wall: dark glass that the light outside fills (the rig's window colour: daylight,
        // an orange dusk, the dark blue night)
        var glass = batches.For(SceneTextures.White, MeshPass.Light);
        foreach (float x in new[] { -15f, -1f, 13f })
        {
            walls.Box(new Vector3(x - 2.6f, 2.8f, -16.05f), new Vector3(x + 2.6f, 7.2f, -15.7f), trim, BoxFaces.All);
            walls.Box(new Vector3(x - 2.3f, 3.1f, -15.75f), new Vector3(x + 2.3f, 6.9f, -15.6f), Rgb(44, 54, 80), BoxFaces.All);
            glass.Quad(new Vector3(x - 2.3f, 3.1f, -15.58f), new Vector3(x + 2.3f, 3.1f, -15.58f), new Vector3(x + 2.3f, 6.9f, -15.58f), new Vector3(x - 2.3f, 6.9f, -15.58f),
                new(0, 1), new(1, 1), new(1, 0), new(0, 0), Rgb(236, 244, 255), Vector3.UnitZ);
            walls.Box(new Vector3(x - 0.1f, 3.1f, -15.56f), new Vector3(x + 0.1f, 6.9f, -15.45f), trim, BoxFaces.All);
            walls.Box(new Vector3(x - 2.3f, 4.9f, -15.56f), new Vector3(x + 2.3f, 5.1f, -15.45f), trim, BoxFaces.All);
            Halo(batches, SceneTextures.SoftGlow, new Vector3(x, 5f, -15.3f), 3.6f, new Color(255, 250, 236, 110));
        }

        // Curtains drawn back from each window on a pole, a sill with a plant on it
        foreach (float x in new[] { -15f, -1f, 13f })
        {
            var cloth = Rgb(70, 116, 138);
            foreach (float side in new[] { -1f, 1f })
                for (int k = 0; k < 7; k++)
                {
                    // the folds of the cloth, gathered in where a cord holds it
                    float fold = x + side * (3.05f - k * 0.17f), out1 = -15.36f + 0.13f * (k % 2);
                    foreach (var (y0, y1, in0, in1) in new[] { (7.6f, 4.4f, 0.55f, 0f), (4.4f, 1.0f, 0f, 0.22f) })
                    {
                        float w = 0.105f, a = fold - side * in0 * (6 - k) * -0.16f, c = fold - side * in1 * (6 - k) * -0.16f;
                        var tone = MeshBuilder.Scale(cloth, k % 2 == 0 ? 0.84f : 1.08f);
                        walls.Quad(new Vector3(c - w, y1, out1), new Vector3(c + w, y1, out1), new Vector3(a + w, y0, out1), new Vector3(a - w, y0, out1), default, default, default, default, tone, Vector3.Normalize(new Vector3((k % 2 - 0.5f) * 0.6f, 0, 1f)));
                    }
                }
            walls.Box(new Vector3(x - 3.7f, 7.55f, -15.5f), new Vector3(x + 3.7f, 7.7f, -15.32f), Rgb(92, 64, 46), BoxFaces.All);
            walls.Box(new Vector3(x - 2.85f, 2.66f, -15.9f), new Vector3(x + 2.85f, 2.82f, -15.42f), MeshBuilder.Scale(trim, 1.25f), BoxFaces.All);
        }
        // The panelling under the plaster: a frame and a raised board every two and a half units
        for (float x = -20f; x < 18.5f; x += 2.6f)
        {
            walls.Box(new Vector3(x + 0.22f, 0.5f, -15.9f), new Vector3(x + 2.38f, 2.1f, -15.82f), MeshBuilder.Scale(panel, 0.86f), BoxFaces.All);
            walls.Box(new Vector3(x + 0.38f, 0.66f, -15.86f), new Vector3(x + 2.22f, 1.94f, -15.76f), MeshBuilder.Scale(panel, 1.08f), BoxFaces.All);
        }
        walls.Box(new Vector3(-21f, 0f, -15.95f), new Vector3(19f, 0.34f, -15.7f), trim, BoxFaces.All);
        // Pictures between the windows, a tall clock and a lamp by an armchair
        foreach (var (x, y, w, h, sky, hill) in new[] { (-5.0f, 6.2f, 1.5f, 1.0f, Rgb(170, 208, 232), Rgb(106, 156, 96)), (3.4f, 6.3f, 1.1f, 1.3f, Rgb(240, 200, 150), Rgb(120, 104, 140)) })
        {
            walls.Box(new Vector3(x - w - 0.14f, y - h - 0.14f, -15.95f), new Vector3(x + w + 0.14f, y + h + 0.14f, -15.78f), Rgb(196, 156, 84), BoxFaces.All);
            walls.Box(new Vector3(x - w, y - h, -15.8f), new Vector3(x + w, y + h, -15.74f), sky, BoxFaces.All);
            walls.Box(new Vector3(x - w, y - h, -15.76f), new Vector3(x + w, y - h * 0.25f, -15.72f), hill, BoxFaces.All);
        }
        Armchair(white, new Vector3(11.6f, 0, -13.2f), -0.5f, Rgb(166, 74, 70));
        white.Lathe(new Vector3(13.9f, 0, -13.9f), new[] { new Vector2(0.55f, 0f), new Vector2(0.5f, 0.1f), new Vector2(0.07f, 0.16f), new Vector2(0.06f, 3.6f), new Vector2(0f, 3.62f) }, 16, Rgb(92, 72, 58));
        white.Lathe(new Vector3(13.9f, 3.2f, -13.9f), new[] { new Vector2(0.78f, 0f), new Vector2(0.44f, 0.95f), new Vector2(0.40f, 0.95f) }, 20, Rgb(248, 226, 176));
        Halo(batches, SceneTextures.SoftGlow, new Vector3(13.9f, 3.6f, -13.2f), 1.9f, new Color(255, 214, 140, 120));

        // Shelves of books and potted plants
        Bookshelf(white, new Vector3(-9f, 0, -15.2f), 4.5f);
        Bookshelf(white, new Vector3(6.2f, 0, -15.2f), 3.8f);
        Bookshelf(white, new Vector3(-20.2f, 0, 4f), 5f, side: true);
        foreach (var (x, z) in new[] { (-18.5f, -13.5f), (16.5f, -13.5f), (-18.5f, 14f), (9f, -12.5f) }) PottedPlant(batches, new Vector3(x, 0, z), 1.2f);
    }

    /// <summary>A wall from <paramref name="a"/> to <paramref name="b"/>: plaster above a wooden panel, with trim.</summary>
    private static void Wall(MeshBuilder b, Vector3 a, Vector3 c, float height, Color plaster, Color panel, Color trim)
    {
        var dir = Vector3.Normalize(c - a);
        var inward = new Vector3(-dir.Z, 0, dir.X);
        void Band(float y0, float y1, Color col, float depth)
        {
            var o = inward * depth;
            b.Quad(a + o + Vector3.UnitY * y0, c + o + Vector3.UnitY * y0, c + o + Vector3.UnitY * y1, a + o + Vector3.UnitY * y1,
                default, default, default, default, col, inward);
        }
        Band(0f, 2.4f, panel, 0.12f);
        Band(2.4f, 2.6f, trim, 0.18f);
        Band(2.6f, height, plaster, 0f);
        Band(height - 0.4f, height, trim, 0.06f);
    }

    /// <summary>
    /// A bookcase: sides, a plinth and a cornice round four open shelves; the books stand at their own heights and depths, a few
    /// lean, a few lie in a pile, and here and there is a vase or a globe in place of them.
    /// </summary>
    private static void Bookshelf(MeshBuilder b, Vector3 at, float width, bool side = false)
    {
        Color wood = Rgb(140, 98, 68), dark = Rgb(86, 58, 42);
        var sh = new MeshBuilder();
        float half = width / 2f;
        sh.Box(new Vector3(-half, 0, -0.55f), new Vector3(half, 5.1f, -0.42f), dark, BoxFaces.All);
        foreach (float x in new[] { -half, half - 0.16f }) sh.Box(new Vector3(x, 0, -0.5f), new Vector3(x + 0.16f, 5.1f, 0.5f), wood, BoxFaces.All);
        sh.Box(new Vector3(-half - 0.06f, 0, -0.5f), new Vector3(half + 0.06f, 0.3f, 0.56f), MeshBuilder.Scale(wood, 0.86f), BoxFaces.All);
        sh.Box(new Vector3(-half - 0.12f, 5.0f, -0.5f), new Vector3(half + 0.12f, 5.16f, 0.62f), MeshBuilder.Scale(wood, 1.1f), BoxFaces.All);
        sh.Box(new Vector3(-half - 0.05f, 5.16f, -0.5f), new Vector3(half + 0.05f, 5.26f, 0.55f), wood, BoxFaces.All);
        Color[] books =
        {
            Rgb(158, 58, 54), Rgb(62, 92, 142), Rgb(204, 170, 96), Rgb(72, 122, 92), Rgb(122, 80, 134), Rgb(92, 70, 60), Rgb(210, 200, 178), Rgb(52, 74, 92), Rgb(182, 104, 62), Rgb(108, 132, 72)
        };
        for (int shelf = 0; shelf < 4; shelf++)
        {
            float y = 0.3f + shelf * 1.18f;
            if (shelf > 0) sh.Box(new Vector3(-half + 0.16f, y - 0.07f, -0.42f), new Vector3(half - 0.16f, y, 0.48f), wood, BoxFaces.All);
            float x = -half + 0.2f;
            int k = shelf * 23 + 200 + (int)(at.X * 3f);
            while (x < half - 0.36f)
            {
                k++;
                float pick = Rand(k, shelf, 103), left = half - 0.2f - x;
                var tone = MeshBuilder.Scale(books[(int)(Rand(k, shelf, 104) * books.Length)], 0.85f + 0.3f * Rand(k, shelf, 105));
                if (pick < 0.05f && left > 0.7f)
                {
                    // A vase, or a globe on its foot
                    if (Rand(k, shelf, 106) < 0.5f) sh.Lathe(new Vector3(x + 0.32f, y, 0.05f), new[] { new Vector2(0.12f, 0f), new Vector2(0.24f, 0.24f), new Vector2(0.22f, 0.42f), new Vector2(0.09f, 0.62f), new Vector2(0.14f, 0.72f), new Vector2(0.10f, 0.72f) }, 16, tone);
                    else
                    {
                        sh.Cylinder(new Vector3(x + 0.32f, y, 0.05f), 0.16f, 0.05f, 0.2f, 12, Rgb(150, 116, 62));
                        sh.Ellipsoid(new Vector3(x + 0.32f, y + 0.46f, 0.05f), new Vector3(0.27f, 0.27f, 0.27f), ring => ring is 3 or 6 ? Rgb(116, 158, 102) : Rgb(92, 142, 182), 16, 10);
                    }
                    x += 0.68f;
                    continue;
                }
                if (pick < 0.12f && left > 0.9f)
                {
                    // A pile of three lying flat
                    float up = y;
                    for (int n = 0; n < 3; n++)
                    {
                        float thick = 0.10f + 0.06f * Rand(k, n, 107), long1 = 0.72f - n * 0.07f;
                        sh.Box(new Vector3(x + n * 0.03f, up, -0.2f), new Vector3(x + n * 0.03f + long1, up + thick, 0.36f), books[(k + n * 3) % books.Length], BoxFaces.All);
                        sh.Box(new Vector3(x + n * 0.03f + 0.03f, up + 0.02f, -0.18f), new Vector3(x + n * 0.03f + long1 + 0.004f, up + thick - 0.02f, 0.34f), Rgb(236, 228, 206), BoxFaces.All);
                        up += thick;
                    }
                    x += 0.8f;
                    continue;
                }
                float w = 0.10f + 0.13f * Rand(k, shelf, 101), h = 0.62f + 0.34f * Rand(k, shelf, 102), deep = 0.22f + 0.16f * Rand(k, shelf, 108);
                float lean = pick > 0.94f && left > 0.5f ? 0.22f : 0f;
                var book = new MeshBuilder();
                book.Box(new Vector3(0, 0, -0.3f), new Vector3(w, h, deep), tone, BoxFaces.All);
                // its title's band, its raised cords
                book.Box(new Vector3(-0.002f, h * 0.70f, deep - 0.02f), new Vector3(w + 0.002f, h * 0.80f, deep + 0.006f), Mix(tone, Rgb(244, 214, 130), 0.7f), BoxFaces.All);
                if (Rand(k, shelf, 109) < 0.5f) book.Box(new Vector3(-0.002f, h * 0.14f, deep - 0.02f), new Vector3(w + 0.002f, h * 0.18f, deep + 0.006f), Mix(tone, Rgb(244, 214, 130), 0.6f), BoxFaces.All);
                sh.Append(book, Matrix4x4.CreateRotationZ(-lean) * Matrix4x4.CreateTranslation(x + (lean > 0f ? 0.02f : 0f), y + (lean > 0f ? MathF.Sin(lean) * w : 0f), 0));
                x += w + 0.012f + (lean > 0f ? h * MathF.Sin(lean) : 0f);
            }
        }
        b.Append(sh, (side ? Matrix4x4.CreateRotationY(MathF.PI / 2f) : Matrix4x4.Identity) * Matrix4x4.CreateTranslation(at));
    }

    /// <summary>An armchair with a buttoned back, round arms, a loose cushion and turned feet.</summary>
    private static void Armchair(MeshBuilder b, Vector3 at, float yaw, Color cloth)
    {
        var c = new MeshBuilder();
        Color shade = MeshBuilder.Scale(cloth, 0.8f), light = PixelCanvas.Light1(cloth, 0.12f);
        foreach (var (x, z) in new[] { (-0.95f, -0.7f), (0.95f, -0.7f), (-0.95f, 0.75f), (0.95f, 0.75f) }) c.Cylinder(new Vector3(x, 0, z), 0.06f, 0.10f, 0.3f, 10, Rgb(84, 58, 42));
        c.Box(new Vector3(-1.12f, 0.28f, -0.85f), new Vector3(1.12f, 0.86f, 0.9f), shade, BoxFaces.All);
        c.Ellipsoid(new Vector3(0, 0.98f, 0.12f), new Vector3(0.88f, 0.24f, 0.86f), light, 22, 10);
        for (int k = -3; k <= 3; k++)
            c.Ellipsoid(new Vector3(k * 0.29f, 1.72f - 0.05f * k * k * 0.3f, -0.74f), new Vector3(0.24f, 1.02f, 0.27f), k % 2 == 0 ? cloth : MeshBuilder.Scale(cloth, 0.93f), 14, 10);
        foreach (float side in new[] { -1f, 1f })
        {
            c.Ellipsoid(new Vector3(side * 1.12f, 0.92f, 0.05f), new Vector3(0.27f, 0.52f, 0.92f), cloth, 16, 10);
            c.Ellipsoid(new Vector3(side * 1.12f, 1.28f, 0.06f), new Vector3(0.33f, 0.24f, 0.96f), light, 16, 10);
        }
        b.Append(c, Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(at));
    }

    /// <summary>A shrub in a glazed pot with a lip and a saucer.</summary>
    private static void PottedPlant(MeshBatches batches, Vector3 at, float size)
    {
        var b = batches.For(SceneTextures.White);
        Color clay = Rgb(186, 98, 66), glaze = Rgb(214, 130, 90);
        b.Lathe(at, new[]
        {
            new Vector2(0.60f, 0f), new Vector2(0.62f, 0.07f), new Vector2(0.40f, 0.09f), new Vector2(0.44f, 0.16f), new Vector2(0.58f, 0.66f), new Vector2(0.60f, 0.70f), new Vector2(0.66f, 0.72f),
            new Vector2(0.66f, 0.86f), new Vector2(0.58f, 0.86f), new Vector2(0.56f, 0.76f), new Vector2(0f, 0.76f)
        }.Select(p => p * size).ToArray(), 26, i => i < 2 ? MeshBuilder.Scale(clay, 0.8f) : i < 6 ? Mix(clay, glaze, (i - 2) / 4f) : i < 9 ? glaze : Rgb(86, 62, 48));
        int seed = (int)(at.X * 3 + at.Z);
        SoftFoliage.Piece(batches, OpenClutterKind.Bush, at.X, at.Z, 1.55f * size, seed, at.Y + 0.70f * size);
        SoftFoliage.Piece(batches, OpenClutterKind.Fern, at.X, at.Z, 1.5f * size, seed + 1, at.Y + 1.1f * size);
        SoftFoliage.Piece(batches, OpenClutterKind.Bush, at.X, at.Z, 1.05f * size, seed + 2, at.Y + 1.45f * size);
    }

    // ------------------------------------------------------------------ gyms and the League

    /// <summary>The colours of a hall themed on <paramref name="theme"/> (none: the Champion's white and gold).</summary>
    public static (Color Floor, Color FloorAlt, Color Wall, Color Trim, Color Accent, Color Glow) HallColors(PokemonType? theme, bool league)
    {
        if (theme == null) return (Rgb(236, 232, 222), Rgb(214, 206, 190), Rgb(232, 228, 220), Rgb(212, 176, 92), Rgb(226, 190, 96), Rgb(255, 236, 170));
        var c = MoveFx.ColorsOf(theme.Value);
        var dark = league ? Rgb(42, 38, 52) : Rgb(96, 92, 104);
        return (Mix(dark, c.Dark, 0.35f), Mix(dark, c.Main, 0.22f), league ? Rgb(52, 48, 62) : Rgb(212, 206, 196),
            league ? Mix(Rgb(70, 64, 80), c.Light, 0.25f) : Mix(Rgb(150, 146, 156), c.Main, 0.3f), c.Main, c.Light);
    }

    /// <summary>
    /// A gym hall or a room of the League: a polished floor with the type's emblem, raised platforms ringed with
    /// light, columns and banners, and props of the type.
    /// </summary>
    private static void Hall(MeshBatches batches, PokemonType? theme, bool league)
    {
        var (floor, floorAlt, wall, trim, accent, glow) = HallColors(theme, league);
        string key = (theme?.ToString() ?? "champion") + (league ? "_league" : "_gym");
        Floor(batches, SoftTextures.Tiles(key, floor, floorAlt, MeshBuilder.Scale(floor, 0.7f)), -44f, -24f, 40f, 40f, 8f);

        // The emblem between the platforms, laid over the tiles
        var emblem = batches.For(SoftTextures.Emblem(key, accent, glow), MeshPass.Ground);
        var mid = (Enemy + Player) / 2f + new Vector3(0, 0.006f, 0);
        const float er = 5.2f;
        emblem.Quad(mid + new Vector3(-er, 0, er), mid + new Vector3(er, 0, er), mid + new Vector3(er, 0, -er), mid + new Vector3(-er, 0, -er),
            new(0, 1), new(1, 1), new(1, 0), new(0, 0), Color.White, Vector3.UnitY);

        // Platforms: a metal drum under a top in the type's colours, ringed with light
        var top = SoftTextures.Top(key, Mix(floor, Rgb(255, 255, 255), 0.5f), Mix(floorAlt, accent, 0.25f), accent, rings: 2);
        Platforms(batches, top, Rgb(150, 154, 168), 0.3f, 0f);
        Halo(batches, SoftTextures.GlowRing, Enemy + new Vector3(0, 0.02f, 0), EnemyRadius * 1.25f, new Color(glow.R, glow.G, glow.B, (byte)200), flat: true);
        Halo(batches, SoftTextures.GlowRing, Player + new Vector3(0, 0.02f, 0), PlayerRadius * 1.25f, new Color(glow.R, glow.G, glow.B, (byte)200), flat: true);

        var white = batches.For(SceneTextures.White);
        var walls = Backdrop(batches);
        // Walls: a dark plinth, the wall, a band of the type's colour and a cornice
        Wall(walls, new Vector3(-46f, 0, BattleStage.HallNorth), new Vector3(42f, 0, BattleStage.HallNorth), 18f, wall, MeshBuilder.Scale(wall, 0.7f), trim);
        Wall(walls, new Vector3(BattleStage.HallWest, 0, BattleStage.WallsSouth), new Vector3(BattleStage.HallWest, 0, BattleStage.HallNorth), 18f, wall, MeshBuilder.Scale(wall, 0.7f), trim);
        Wall(walls, new Vector3(BattleStage.HallEast, 0, BattleStage.HallNorth), new Vector3(BattleStage.HallEast, 0, BattleStage.WallsSouth), 18f, wall, MeshBuilder.Scale(wall, 0.7f), trim);

        // The back wall's order: a pilaster on its foot every six and a half units, a sunk panel with a raised field between each two,
        // a rail before it and a strip of the type's light along the plinth
        Color stone = league ? Mix(wall, accent, 0.16f) : Mix(wall, Rgb(255, 255, 255), 0.22f), sunk = MeshBuilder.Scale(wall, 0.8f);
        float back = BattleStage.HallNorth;
        for (float x = -29.25f; x < 30f; x += 6.5f)
        {
            walls.Box(new Vector3(x - 0.95f, 0f, back), new Vector3(x + 0.95f, 1.1f, back + 0.75f), trim, BoxFaces.All);
            walls.Box(new Vector3(x - 0.82f, 1.1f, back), new Vector3(x + 0.82f, 1.3f, back + 0.62f), MeshBuilder.Scale(trim, 1.12f), BoxFaces.All);
            walls.Box(new Vector3(x - 0.62f, 1.3f, back), new Vector3(x + 0.62f, 16.2f, back + 0.42f), stone, BoxFaces.All);
            foreach (float g in new[] { -0.36f, 0f, 0.36f }) walls.Box(new Vector3(x + g - 0.07f, 1.8f, back + 0.40f), new Vector3(x + g + 0.07f, 15.4f, back + 0.46f), MeshBuilder.Scale(stone, 0.86f), BoxFaces.All);
            walls.Box(new Vector3(x - 0.95f, 16.2f, back), new Vector3(x + 0.95f, 16.9f, back + 0.8f), trim, BoxFaces.All);
            float a = x + 1.35f, c = x + 5.15f;
            walls.Box(new Vector3(a, 2.9f, back), new Vector3(c, 15f, back + 0.10f), MeshBuilder.Scale(trim, 0.9f), BoxFaces.All);
            walls.Box(new Vector3(a + 0.18f, 3.08f, back + 0.04f), new Vector3(c - 0.18f, 14.8f, back + 0.13f), sunk, BoxFaces.All);
            walls.Box(new Vector3(a + 0.5f, 3.4f, back + 0.10f), new Vector3(c - 0.5f, 14.5f, back + 0.20f), Mix(sunk, wall, 0.7f), BoxFaces.All);
            // The plinth's stones and the light over them
            for (int k = 0; k < 3; k++) walls.Box(new Vector3(x + 1.0f + k * 1.52f, 0.08f, back + 0.1f), new Vector3(x + 2.46f + k * 1.52f, 1.02f, back + 0.36f), MeshBuilder.Scale(wall, 0.62f + 0.06f * Rand((int)x + 60, k, 112)), BoxFaces.All);
            walls.Box(new Vector3(x + 0.9f, 1.16f, back + 0.1f), new Vector3(x + 5.6f, 1.30f, back + 0.34f), Mix(glow, Rgb(255, 255, 255), 0.35f), BoxFaces.All);
        }
        var strip = batches.For(SceneTextures.White, MeshPass.Light);
        for (float x = -29.25f; x < 30f; x += 6.5f)
            strip.Quad(new Vector3(x + 0.9f, 1.16f, back + 0.36f), new Vector3(x + 5.6f, 1.16f, back + 0.36f), new Vector3(x + 5.6f, 1.30f, back + 0.36f), new Vector3(x + 0.9f, 1.30f, back + 0.36f),
                new(0, 1), new(1, 1), new(1, 0), new(0, 0), glow, Vector3.UnitZ);

        // Banners down the back wall
        foreach (float x in new[] { -26f, -13f, 0f, 13f, 26f })
        {
            walls.Box(new Vector3(x - 1.6f, 4f, -21.9f), new Vector3(x + 1.6f, 15f, -21.7f), accent, BoxFaces.All);
            walls.Box(new Vector3(x - 1.2f, 4.6f, -21.72f), new Vector3(x + 1.2f, 14.4f, -21.6f), Mix(accent, glow, 0.35f), BoxFaces.All);
            walls.Box(new Vector3(x - 1.8f, 15f, -21.95f), new Vector3(x + 1.8f, 15.4f, -21.5f), trim, BoxFaces.All);
        }

        // Columns along both sides with lamps
        foreach (float x in new[] { -18.5f, 15.5f })
            for (float z = -18f; z <= 30f; z += 9f)
            {
                walls.Cylinder(new Vector3(x, 0, z), 1.25f, 1.2f, 0.8f, 16, trim);
                walls.Cylinder(new Vector3(x, 0.8f, z), 0.85f, 0.8f, 13f, 16, league ? Mix(wall, accent, 0.2f) : Mix(wall, Rgb(255, 255, 255), 0.3f));
                walls.Cylinder(new Vector3(x, 13.8f, z), 1.2f, 1.3f, 0.7f, 16, trim);
                Halo(batches, SceneTextures.SoftGlow, new Vector3(x, 9f, z + 1.2f), 1.8f, new Color(glow.R, glow.G, glow.B, (byte)170));
                walls.Ellipsoid(new Vector3(x, 9f, z + 0.9f), new Vector3(0.35f, 0.45f, 0.35f), Mix(glow, Rgb(255, 255, 255), 0.5f), 10, 6);
            }

        HallProps(batches, white, theme, league, accent, glow);
    }

    /// <summary>What sets each type's hall apart.</summary>
    private static void HallProps(MeshBatches batches, MeshBuilder white, PokemonType? theme, bool league, Color accent, Color glow)
    {
        switch (theme)
        {
            case PokemonType.Rock:
            case PokemonType.Ground:
                foreach (var (x, z, s) in new[] { (-13f, -10f, 1.6f), (-11f, -14f, 1.1f), (9.5f, -12f, 1.4f), (12f, -6f, 1f), (-14f, 5f, 1.2f), (-3f, -17f, 1.8f) })
                    SoftFoliage.Rock(white, x, z, s, (int)(x * 13), Rgb(110, 92, 80), Rgb(156, 134, 112), Rgb(196, 176, 150));
                break;
            case PokemonType.Grass:
            case PokemonType.Bug:
                foreach (float x in new[] { -20f, -10f, 0f, 10f })
                {
                    white.Box(new Vector3(x - 3f, 0, -20.6f), new Vector3(x + 3f, 1.2f, -18.6f), Rgb(150, 110, 80), BoxFaces.All);
                    SoftFoliage.Round(batches, x, -19.6f, (int)x + 50, 3, 1.5f, 1.1f);
                    for (int k = 0; k < 4; k++) SoftFoliage.Piece(batches, k == 1 ? OpenClutterKind.FlowerBush : k == 2 ? OpenClutterKind.Fern : OpenClutterKind.Bush, x - 2.1f + k * 1.4f, -19.4f, 0.95f, k + (int)x, 1.1f);
                }
                for (int i = 0; i < 40; i++)
                {
                    float x = -20f + Rand(i, 1, 111) * 34f, z = -16f + Rand(i, 2, 111) * 24f;
                    if (Clear(x, z, 1.4f) && MathF.Abs(x + 3.3f) > 7f) SoftFoliage.Tuft(white, x, z, 0.8f, 0.5f, i + 900);
                }
                break;
            case PokemonType.Water:
            {
                // Pools along the sides
                var water = batches.For(SoftTextures.Water, MeshPass.SoftWater);
                foreach (var (x0, x1) in new[] { (-17.5f, -12f), (9f, 14.5f) })
                {
                    white.Box(new Vector3(x0 - 0.4f, 0, -20f), new Vector3(x1 + 0.4f, 0.35f, 12f), Rgb(170, 196, 214), BoxFaces.All);
                    var calm = new Color(0, 0, 0, 255);
                    water.Quad(new Vector3(x0, 0.38f, 12f), new Vector3(x1, 0.38f, 12f), new Vector3(x1, 0.38f, -20f), new Vector3(x0, 0.38f, -20f),
                        default, default, default, default, calm, Vector3.UnitY);
                }
                break;
            }
            case PokemonType.Ghost:
            case PokemonType.Dark:
            case PokemonType.Psychic:
                // Candles on tall stands, burning with a soft light
                foreach (var (x, z) in new[] { (-12f, -12f), (-14f, -2f), (10f, -13f), (12.5f, -4f), (-3f, -18f), (4f, -18f) })
                {
                    white.Cylinder(new Vector3(x, 0, z), 0.4f, 0.18f, 3.2f, 12, Rgb(80, 70, 90));
                    white.Cylinder(new Vector3(x, 3.2f, z), 0.16f, 0.15f, 0.7f, 10, Rgb(236, 228, 210));
                    Halo(batches, SceneTextures.SoftGlow, new Vector3(x, 4.2f, z + 0.2f), 1.1f, new Color(glow.R, glow.G, glow.B, (byte)210));
                }
                break;
            case PokemonType.Steel:
                foreach (float x in new[] { -16f, -8f, 0f, 8f })
                {
                    white.Box(new Vector3(x - 0.4f, 0, -21.5f), new Vector3(x + 0.4f, 17f, -20.7f), Rgb(150, 158, 172), BoxFaces.All);
                    white.Box(new Vector3(x - 3.6f, 11f, -21.5f), new Vector3(x + 3.6f, 11.6f, -20.7f), Rgb(126, 132, 146), BoxFaces.All);
                }
                break;
            case PokemonType.Ice:
                foreach (var (x, z, s) in new[] { (-12f, -10f, 2.4f), (10f, -12f, 2.8f), (-14f, 4f, 1.8f), (12.5f, 0f, 2f), (0f, -17f, 3f) })
                    Crystals(batches, new Vector3(x, 0, z), s, Rgb(170, 220, 255), (int)(x * 3));
                break;
            case PokemonType.Electric:
                foreach (var (x, z) in new[] { (-12f, -11f), (10.5f, -11f), (-13f, 3f), (11.5f, 1f) })
                {
                    white.Cylinder(new Vector3(x, 0, z), 0.9f, 0.6f, 1f, 14, Rgb(70, 70, 80));
                    for (int k = 0; k < 5; k++) white.Torus(new Vector3(x, 1.4f + k * 0.55f, z), 0.45f - k * 0.04f, 0.1f, Rgb(200, 150, 80), 16, 8);
                    white.Cylinder(new Vector3(x, 1f, z), 0.2f, 0.2f, 3f, 10, Rgb(110, 110, 120));
                    white.Ellipsoid(new Vector3(x, 4.3f, z), new Vector3(0.5f, 0.5f, 0.5f), Rgb(255, 246, 180), 12, 8);
                    Halo(batches, SceneTextures.SoftGlow, new Vector3(x, 4.3f, z + 0.5f), 1.6f, new Color(255, 236, 120, 220));
                }
                break;
            case PokemonType.Fire:
            case PokemonType.Dragon:
                // Braziers
                foreach (var (x, z) in new[] { (-12f, -10f), (10f, -12f), (-13.5f, 3f), (11.5f, -1f) })
                {
                    white.Lathe(new Vector3(x, 0, z), new[] { new Vector2(0.5f, 0f), new Vector2(0.3f, 1.6f), new Vector2(1.1f, 2.2f), new Vector2(1.2f, 2.5f), new Vector2(0f, 2.3f) }, 16,
                        k => k < 2 ? Rgb(80, 70, 70) : Rgb(140, 110, 90));
                    Halo(batches, SceneTextures.SoftGlow, new Vector3(x, 3.2f, z + 0.4f), 2.2f, new Color(255, 160, 80, 220));
                }
                break;
            case PokemonType.Fighting:
                foreach (var (x, z) in new[] { (-12f, -9f), (-14f, 0f), (11f, -10f), (12.5f, -2f) })
                {
                    white.Cylinder(new Vector3(x, 0, z), 0.5f, 0.5f, 2.8f, 14, Rgb(166, 120, 84));
                    white.Cylinder(new Vector3(x, 2.8f, z), 0.55f, 0.5f, 0.25f, 14, accent);
                }
                break;
            default:
                if (theme == null)
                    // The Champion's room: golden urns and pale pillars of light
                    foreach (var (x, z) in new[] { (-12f, -12f), (10f, -12f), (-14f, 2f), (12f, 0f) })
                    {
                        white.Lathe(new Vector3(x, 0, z), new[] { new Vector2(0.4f, 0f), new Vector2(0.9f, 0.6f), new Vector2(0.5f, 1.6f), new Vector2(0.7f, 2f), new Vector2(0f, 2f) }, 16,
                            _ => Rgb(222, 186, 96));
                        Halo(batches, SceneTextures.SoftGlow, new Vector3(x, 3f, z + 0.3f), 2f, new Color(255, 240, 190, 160));
                    }
                break;
        }
    }
}
