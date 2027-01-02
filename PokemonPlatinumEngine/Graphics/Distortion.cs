using System;
using System.Collections.Generic;
using System.Numerics;
using System.Runtime.CompilerServices;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>A piece that floats or rises about the player in the Distortion World, a quad of <see cref="DistortionArt"/>'s sheet standing in the scene.</summary>
internal readonly record struct VoidPiece(Vector3 At, Rectangle Piece, Color Tint, float Size = 1f, bool Lit = false);

/// <summary>An island far off in the void: where its middle is on the picture in texels, how far off it lies, and how it has come to hang.</summary>
internal readonly record struct FarIsland(Vector2 At, int Look, int Layer, int Turns);

/// <summary>
/// The Distortion World as it is seen (style guide, "The Distortion World"): the shattered basalt its islands are made of, what
/// floats and rises about the player, the islands far off in the void and the shadow that swims among them. Each is a pure function
/// of the place and the field's clock, never <c>Dice</c>, and the picture's alone: nobody is met in it and nothing is walked on
/// that wasn't. GPU-free.
/// </summary>
internal static class Distortion
{
    private const int T = GroundBaker.ArtTile;
    private static Color Rgb(int r, int g, int b, int a = 255) => new(r, g, b, a);
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    // ------------------------------------------------------------------ the stone

    // The floor one walks: pale plates, split by dark cracks; and the rock that rims it: the heads of basalt columns, much darker
    private static readonly Color[] Plates = { Rgb(132, 132, 156), Rgb(142, 142, 166), Rgb(151, 151, 175) };
    private static readonly Color PlateLight = Rgb(178, 180, 202), PlateDark = Rgb(106, 104, 132), Crack = Rgb(66, 60, 90);
    private static readonly Color[] Heads = { Rgb(62, 58, 84), Rgb(72, 68, 96), Rgb(82, 78, 108), Rgb(94, 90, 122) };
    private static readonly Color HeadLight = Rgb(126, 124, 158), HeadDark = Rgb(46, 42, 66), HeadCrack = Rgb(30, 26, 46);

    /// <summary>The light in the cracks: marked as lit, so that it glows with the place's own light at every hour.</summary>
    public static readonly Color Vein = new(86, 226, 214, (int)ArtSheet.PublicLight), VeinEdge = Rgb(74, 118, 140);

    // The nearest of a scatter of points to a texel, one to a cell, and how much nearer it is than the next: the plates' and the
    // columns' outlines. The same from whichever chunk it is asked
    private static (int Id, float Edge, float Dx, float Dy) Shard(int px, int py, float cell, float stray, int salt)
    {
        float gx = px / cell, gy = py / cell;
        int cx = (int)MathF.Floor(gx), cy = (int)MathF.Floor(gy);
        float best = float.MaxValue, next = float.MaxValue, bx = 0f, by = 0f;
        int id = 0;
        for (int dy = -1; dy <= 1; dy++)
            for (int dx = -1; dx <= 1; dx++)
            {
                int ax = cx + dx, ay = cy + dy;
                // (every other row half a cell on, as columns pack)
                float x = ax + 0.5f + ((ay & 1) == 0 ? 0.25f : -0.25f) + (Rand(ax, ay, salt) - 0.5f) * stray - gx, y = ay + 0.5f + (Rand(ax, ay, salt + 1) - 0.5f) * stray - gy;
                float d = MathF.Sqrt(x * x + y * y);
                if (d < best) (next, best, bx, by, id) = (best, d, -x, -y, (ax * 73856093) ^ (ay * 19349663));
                else if (d < next) next = d;
            }
        return (id, (next - best) * cell, bx * cell, by * cell);
    }

    /// <summary>The floor's stone at a texel of the map.</summary>
    public static Color Floor(int px, int py)
    {
        var (id, edge, dx, dy) = Shard(px, py, 27f, 0.85f, 3101);
        float broken = SoftCanvas.Noise(px / 150f, py / 130f, 3103);
        if (edge < 1.5f)
        {
            // Light comes up through the cracks where the ground is most broken, in runs that come and go
            float run = SoftCanvas.Noise(px / 62f, py / 54f, 3105);
            if (broken > 0.5f && run > 0.44f) return edge < 0.9f ? Vein : VeinEdge;
            return Crack;
        }
        if (edge < 3f) return dx + dy < 0f ? PlateLight : PlateDark;
        // Here and there a plate has split again
        if (((id >> 3) & 3) == 0)
        {
            float split = MathF.Abs(dx * 0.8f + dy * 0.6f * ((id & 1) == 0 ? 1f : -1f) + 2.5f * MathF.Sin(dy * 0.5f + id % 7));
            if (split < 0.8f) return PlateDark;
        }
        int tone = ((id >> 5) & 0xFF) % Plates.Length;
        // (chips, two texels across, a shade off)
        if (Rand(px >> 1, py >> 1, 3107) > 0.975f) return PlateDark;
        return Plates[tone];
    }

    /// <summary>The rock's top at a texel of the map: the heads of its columns, each at a height of its own.</summary>
    public static Color Top(int px, int py)
    {
        var (id, edge, dx, dy) = Shard(px, py, 12.5f, 0.42f, 3111);
        if (edge < 1.1f) return HeadCrack;
        int tone = Math.Clamp((int)(SoftCanvas.Noise(px / 46f, py / 40f, 3113) * 2.6f + ((id >> 4) & 0xFF) / 255f * 2.2f), 0, Heads.Length - 1);
        if (edge < 2.3f) return dx + dy < 0f ? tone > 0 ? HeadLight : Heads[3] : HeadDark;
        return Heads[tone];
    }

    /// <summary>Whether a texel of the map lies in a seam between two stones, of the floor or of the rock's top.</summary>
    public static bool SeamAt(int px, int py, bool rock) => rock ? Shard(px, py, 12.5f, 0.42f, 3111).Edge < 1.1f : Shard(px, py, 27f, 0.85f, 3101).Edge < 1.5f;

    /// <summary>The seams of a tile, as runs of texels along its rows, none longer than four, so that a ring of light is round.</summary>
    public static (byte X, byte Y, byte Long)[] SeamsOf(int x, int z, bool rock)
    {
        var runs = new List<(byte, byte, byte)>();
        for (int y = 0; y < T; y++)
        {
            int from = -1;
            for (int i = 0; i <= T; i++)
            {
                bool on = i < T && SeamAt(x * T + i, z * T + y, rock);
                if (on && from < 0) from = i;
                if (from >= 0 && (!on || i - from == 4))
                {
                    runs.Add(((byte)from, (byte)y, (byte)(i - from)));
                    from = on ? i : -1;
                }
            }
        }
        return runs.ToArray();
    }

    /// <summary>
    /// The colour of a floor's void (style guide, "The Distortion World", "Each floor its own sky"): what the whirl's steps are
    /// multiplied by, and how far it has gone over to Giratina's red, which grows from B6F down.
    /// </summary>
    public static (Vector3 Hue, float Red) SkyOf(string map) => map switch
    {
        "DistortionWorldB1F" => (new(0.66f, 1.14f, 1.1f), 0f),
        "DistortionWorldB2F" => (new(0.82f, 0.94f, 1.32f), 0f),
        "DistortionWorldB3F" => (new(0.5f, 1.2f, 1.24f), 0f),
        "DistortionWorldB4F" => (new(0.56f, 1.56f, 0.9f), 0f),
        "DistortionWorldB5F" => (new(1.36f, 0.84f, 1.16f), 0f),
        "DistortionWorldB6F" => (new(1.5f, 0.98f, 0.8f), 0.12f),
        "DistortionWorldB7F" => (new(1.06f, 0.94f, 0.92f), 0.74f),
        "DistortionWorldTurnbackCaveRoom" => (new(0.78f, 1f, 1.22f), 0f),
        _ => (Vector3.One, map.EndsWith("GiratinaRoom", StringComparison.Ordinal) ? 1f : 0f)
    };

    /// <summary>The place's light with a third of its floor's sky in it.</summary>
    public static LightRig UnderTheSky(LightRig rig, string map)
    {
        var (hue, red) = SkyOf(map);
        var by = Vector3.Lerp(Vector3.One, hue, 0.34f) * Vector3.Lerp(Vector3.One, new Vector3(1.14f, 0.9f, 0.96f), red);
        // (whoever walks there keeps the colour of their own face)
        return rig with { PeopleWash = MathF.Max(rig.PeopleWash, 0.7f), Light = rig.Light with { SunColor = rig.Light.SunColor * by, SkyAmbient = rig.Light.SkyAmbient * by, GroundAmbient = rig.Light.GroundAmbient * by } };
    }

    // ------------------------------------------------------------------ the far lightning

    /// <summary>Every how long a bolt goes through the void far off, in seconds, and how long it is seen.</summary>
    public const double BoltEvery = 19.0, BoltFor = 0.5;

    /// <summary>Whether the thunder of a bolt comes in between two moments of the field's clock: a second and a half after it, as far off as it is.</summary>
    public static bool ThunderBetween(double before, double now) =>
        Math.Floor((before + 8.0 - 1.5) / BoltEvery) < Math.Floor((now + 8.0 - 1.5) / BoltEvery);

    /// <summary>The bolt of a moment: how bright (0 for none) and its path, in shares of the picture.</summary>
    public static float Bolt(double now, Span<Vector2> path)
    {
        double beat = (now + 8.0) / BoltEvery;
        int n = (int)(Math.Floor(beat) % 100000);
        float age = (float)((beat - Math.Floor(beat)) * BoltEvery);
        if (age >= BoltFor) return 0f;
        // (it strikes, is gone, and strikes again twice, weaker)
        float bright = age < 0.09f ? 1f : age < 0.15f ? 0f : age < 0.24f ? 0.75f : age < 0.3f ? 0.15f : 0.5f * (1f - (age - 0.3f) / 0.2f);
        var from = new Vector2(0.1f + 0.8f * Rand(n, 1, 3501), -0.05f);
        var to = new Vector2(from.X + 0.5f * (Rand(n, 2, 3501) - 0.5f), 0.35f + 0.5f * Rand(n, 3, 3501));
        for (int i = 0; i < path.Length; i++)
        {
            float t = i / (float)(path.Length - 1);
            path[i] = Vector2.Lerp(from, to, t) + new Vector2((Rand(n * 31 + i, 4, 3501) - 0.5f) * 0.09f * MathF.Sin(MathF.PI * MathF.Min(1f, t * 1.2f + 0.05f)), 0f);
        }
        return bright;
    }

    /// <summary>The line an island ends in over the void, one texel wide, and the one within it.</summary>
    public static readonly Color Brink = Rgb(196, 194, 222), BrinkTop = Rgb(150, 146, 186);

    /// <summary>
    /// Frays a tile's edges over the void: notches up to three texels deep along every side but the south, where the underside
    /// hangs, and a pale line where the stone ends.
    /// </summary>
    public static void Fray(PixelCanvas c, int ox, int oy, int mapX, int mapY, bool rock, Func<int, int, bool> isVoid)
    {
        bool north = isVoid(0, -1), south = isVoid(0, 1), west = isVoid(-1, 0), east = isVoid(1, 0);
        if (!north && !south && !west && !east) return;
        // How deep the edge is bitten at a place along it: in steps, three to a tile, none next to the south side
        int Bite(int along, int side) => (int)(3.4f * SoftCanvas.Noise(along / 5f, side * 7.3f, 3121));
        var pale = rock ? BrinkTop : Brink;
        for (int y = 0; y < T; y++)
            for (int x = 0; x < T; x++)
            {
                int ax = mapX * T + x, ay = mapY * T + y, off = 99;
                if (north) off = Math.Min(off, y - Bite(ax, mapY));
                if (west) off = Math.Min(off, x - (south && y > T - 5 ? 0 : Bite(ay, mapX * 2)));
                if (east) off = Math.Min(off, T - 1 - x - (south && y > T - 5 ? 0 : Bite(ay, mapX * 2 + 1)));
                // (the corners to the north are broken off)
                if (north && west) off = Math.Min(off, x + y - 6);
                if (north && east) off = Math.Min(off, T - 1 - x + y - 6);
                if (off < 0) { c.SetRaw(ox + x, oy + y, new Color(0, 0, 0, 0)); continue; }
                if (south) off = Math.Min(off, T - 1 - y);
                if (off == 0) c.SetRaw(ox + x, oy + y, pale);
                else if (off == 1 && !rock) c.SetRaw(ox + x, oy + y, PlateLight);
            }
    }

    // ------------------------------------------------------------------ what floats and rises

    /// <summary>A tile of nothing.</summary>
    private static bool IsNothing(Map map, int x, int y) => !map.InBounds(x, y) || map.GetGroundTile(x, y) is TileType.Void;

    /// <summary>How far round the player there is something in the air, in tiles each way.</summary>
    private const int Across = 15, North = 12, South = 10;

    /// <summary>Everything that floats, falls up or shines round a place.</summary>
    /// <param name="ground">The drawn height of the ground at a point.</param>
    public static void Pieces(Map map, float px, float pz, double now, float vs, Func<float, float, float> ground, List<VoidPiece> into)
    {
        bool still = Core.Accessibility.ReduceMotion;
        double clock = still ? 0.0 : now;
        int x0 = (int)MathF.Floor(px) - Across, x1 = (int)MathF.Floor(px) + Across, z0 = (int)MathF.Floor(pz) - North, z1 = (int)MathF.Floor(pz) + South;
        float level = ground(px, pz);
        for (int z = z0; z <= z1; z++)
            for (int x = x0; x <= x1; x++)
            {
                bool nothing = IsNothing(map, x, z);
                // Splinters of stone hanging in the nothing beside an island, turning over slowly as they bob
                if (nothing && Rand(x, z, 3131) < 0.1f && Beside(map, x, z))
                {
                    int look = (int)(Rand(x, z, 3132) * DistortionArt.Splinters);
                    float bob = 0.16f * MathF.Sin((float)(clock % 3600.0) * (0.5f + 0.4f * Rand(x, z, 3133)) + 6f * Rand(x, z, 3134));
                    into.Add(new VoidPiece(new Vector3(x + 0.2f + 0.6f * Rand(x, z, 3135), level - 0.5f - 0.7f * Rand(x, z, 3136) + bob, z + 0.5f), DistortionArt.Splinter(look), Color.White, Lit: true));
                }
                // Dust and sparks that fall upward, out of the void and past the islands
                if (Rand(x, z, 3141) < 0.17f)
                {
                    float pace = 0.07f + 0.07f * Rand(x, z, 3142);
                    double beat = clock * pace + Rand(x, z, 3143);
                    int n = (int)(Math.Floor(beat) % 100000);
                    float u = (float)(beat - Math.Floor(beat)), sx = x + Rand(n, x * 31 + z, 3144) + 0.25f * MathF.Sin(u * 7f + x), from = nothing ? -4f : 0.1f, to = nothing ? 4.5f : 3.4f;
                    float shown = MathF.Min(1f, MathF.Min(u * 5f, (1f - u) * 4f));
                    bool spark = Rand(x, z, 3145) < 0.45f;
                    into.Add(new VoidPiece(new Vector3(sx, (nothing ? level : ground(x + 0.5f, z + 0.5f)) + (from + (to - from) * u) * (vs * 0.62f), z + 0.5f), spark ? DistortionArt.Spark((int)(clock * 5.0 + x) & 1) : DistortionArt.Dust(x + z & 1), new Color(255, 255, 255, (int)((spark ? 235f : 200f) * shown))));
                }
                if (nothing || !map.InBounds(x, z)) continue;
                var type = map.GetGroundTile(x, z);
                // A way somewhere: a shaft of light stands on its slab and sparks climb in it
                if (type == TileType.DistortionSlab)
                {
                    float foot = ground(x + 0.5f, z + 0.5f), pulse = still ? 0.8f : 0.75f + 0.25f * MathF.Sin((float)(clock % 3600.0) * 1.7f);
                    into.Add(new VoidPiece(new Vector3(x + 0.5f, foot, z + 0.86f), DistortionArt.Shaft, new Color(255, 255, 255, (int)(84f * pulse))));
                    for (int i = 0; i < 6; i++)
                    {
                        double beat = clock * (0.28 + 0.1 * Rand(i, x, 3151)) + Rand(i, z, 3152);
                        float u = (float)(beat - Math.Floor(beat));
                        int n = (int)(Math.Floor(beat) % 100000);
                        into.Add(new VoidPiece(new Vector3(x + 0.18f + 0.64f * Rand(n, i, 3153), foot + 1.5f * u * vs, z + 0.9f), DistortionArt.Spark(i & 1), new Color(255, 255, 255, (int)(240f * MathF.Min(1f, MathF.Min(u * 6f, (1f - u) * 3f))))));
                    }
                }
                // Water that has forgotten which way is down: it climbs an island's side out of the dark and comes apart over its edge
                else if (RisesAt(map, x, z))
                {
                    float top = ground(x + 0.5f, z + 0.5f);
                    int frame = (int)(clock * 9.0) & 3;
                    for (int i = 0; i < 3; i++)
                        into.Add(new VoidPiece(new Vector3(x + 0.5f, top - (i + 1) * vs, z + 1.03f), DistortionArt.Rise(frame, i), new Color(255, 255, 255, 235)));
                    for (int i = 0; i < 7; i++)
                    {
                        double beat = clock * (0.7 + 0.3 * Rand(i, x, 3161)) + Rand(i, z, 3162);
                        float u = (float)(beat - Math.Floor(beat));
                        int n = (int)(Math.Floor(beat) % 100000);
                        into.Add(new VoidPiece(new Vector3(x + 0.18f + 0.64f * Rand(n, i, 3163) + 0.2f * u * (Rand(n, i, 3164) - 0.5f), top + (-0.1f + 1.3f * u) * vs, z + 1.04f), DistortionArt.Drop, new Color(255, 255, 255, (int)(230f * (1f - u)))));
                    }
                }
            }
    }

    /// <summary>
    /// Where water falls between a floor and the ceiling over it, on the map's own tiles: B4F's ceiling lets it fall into B5F's
    /// pool, and seen from either end it comes from overhead. Null where none does.
    /// </summary>
    public static (float X, float Z, float Wide, float Deep)? FallOn(string map) => map switch
    {
        "DistortionWorldB4F" => (104f, 42.1f, 2f, 3.8f),
        "DistortionWorldB5F" => (47f, 42.1f, 2f, 3.8f),
        _ => null
    };

    private static bool Beside(Map map, int x, int z)
    {
        for (int dz = -2; dz <= 2; dz++) for (int dx = -2; dx <= 2; dx++) if (!IsNothing(map, x + dx, z + dz)) return true;
        return false;
    }

    /// <summary>Whether water climbs the south side of a tile: a run of rock over at least four tiles of nothing, one in fourteen.</summary>
    public static bool RisesAt(Map map, int x, int z)
    {
        if (map.GetGroundTile(x, z) != TileType.Rock || Rand(x, z, 3165) >= 1f / 14f) return false;
        for (int i = 1; i <= 4; i++) if (!map.InBounds(x, z + i) || map.GetGroundTile(x, z + i) != TileType.Void) return false;
        return map.InBounds(x - 1, z) && map.InBounds(x + 1, z) && !IsNothing(map, x - 1, z) && !IsNothing(map, x + 1, z);
    }

    // ------------------------------------------------------------------ what grows and stands

    /// <summary>What stands on a tile for the picture alone: a look of <see cref="DistortionArt.Growths"/> and where on the tile, or null.</summary>
    public static (int Look, float X, float Z)? GrowthAt(Map map, int x, int z)
    {
        if (!map.InBounds(x, z)) return null;
        var type = map.GetGroundTile(x, z);
        float r = Rand(x, z, 3171), sx = 0.05f + 0.4f * Rand(x, z, 3172), sz = 0.3f + 0.5f * Rand(x, z, 3173);
        // (the lawn of the import's odd green tile always has something on it)
        if (type is TileType.Grass or TileType.FlowerGrass) return ((int)(Rand(x, z, 3174) * 3), sx, sz);
        if (type == TileType.DistortionGround && !map.IsSolid(x, z)) return r < 0.06f ? ((int)(Rand(x, z, 3174) * 3), sx, sz) : null;
        if (type == TileType.Rock) return r < 0.15f ? (3 + (int)(Rand(x, z, 3174) * 4.99f), sx, sz) : null;
        return null;
    }

    /// <summary>
    /// Whether what stands up out of a tile would reach out over a wall that is walked on, or over the floor or the ceiling such a
    /// wall meets, once the world has turned (<see cref="GravityView"/>): then nothing tall stands there.
    /// </summary>
    public static bool OverAWall(Map map, int x, int z)
    {
        if (map.Gravity is not { } gravity) return false;
        foreach (var net in gravity.Nets)
        {
            bool beside = z >= net.Z - 1 && z < net.Z + net.Rows + 7;
            if (!beside) continue;
            if (x < gravity.FloorWidth)
            {
                // (the floor stands at the wall's side as a wall itself)
                if (net.Side == GravitySide.West ? x >= net.Edge && x < net.Edge + 7 : net.Side == GravitySide.East && x < net.Edge && x >= net.Edge - 7) return true;
            }
            else if (net.Side == GravitySide.Ceiling)
            {
                // ... and so does the wall at its ceiling's, and the ceiling at its wall's
                if (x >= net.On!.X + net.On.Cols - 6 && x < net.On.X + net.On.Cols) return true;
            }
            else if (net.Side == GravitySide.West ? x >= net.X + net.Cols - 2 && x < net.X + net.Cols : x >= net.X && x < net.X + 2) return true;
        }
        return false;
    }

    /// <summary>Whether a map is the room at the end of Turnback Cave, where Giratina stands in the world's own shape of it.</summary>
    public static bool IsTurnbackLair(Map map) => map.Name == "TurnbackCaveGiratinaRoom";

    /// <summary>The light a guardian of the lakes hangs in there, or null for anyone else.</summary>
    public static Color? Keeper(string species) => species switch
    {
        "Mesprit" => Rgb(255, 120, 172),
        "Uxie" => Rgb(255, 208, 96),
        "Azelf" => Rgb(104, 164, 255),
        _ => null
    };

    /// <summary>The light of a boulder at rest in its guardian's pit, by its key in B6F's file, or null for anything else.</summary>
    public static Color? AtRest(string? key) => key switch
    {
        "mesprit_boulder_in_pit" => Keeper("Mesprit"),
        "uxie_boulder_in_pit" => Keeper("Uxie"),
        "azelf_boulder_in_pit" => Keeper("Azelf"),
        _ => null
    };

    /// <summary>
    /// The stones that come up out of nothing (the story's FLAG_DISTORTION_WORLD_STEPPING_STONES): the middle of each, half its
    /// width, and the tile whose height it lies at. They are over the gap of B6F that is jumped, and change nothing of that.
    /// </summary>
    public static (float X, float Z, float Half, (int X, int Y) From)[] SteppingStones(string map) => map == "DistortionWorldB6F" ? B6FsStones : Array.Empty<(float, float, float, (int, int))>();

    private static readonly (float, float, float, (int, int))[] B6FsStones = { (29.46f, 44.42f, 0.34f, (29, 43)), (29.56f, 45.38f, 0.36f, (29, 46)) };

    // Where the guardians hang on B6F: nothing tall stands before them
    private static bool BeforeAKeeper(Map map, int x, int z)
    {
        if (map.Name != "DistortionWorldB6F") return false;
        foreach (var (kx, kz) in new[] { (12, 26), (26, 22), (40, 33) })
            if (Math.Abs(x - kx) <= 1 && z >= kz && z <= kz + 3) return true;
        return false;
    }

    /// <summary>How much larger than the one that swims far off the shadow is that goes over in the story's scenes.</summary>
    public const float PassingScale = 1.9f;

    /// <summary>
    /// The body of Giratina going over the picture in a scene (style guide, "The Distortion World", "It goes over"), as
    /// <see cref="Shadow"/> has it: from beyond one side to beyond the other by <paramref name="through"/> of its crossing.
    /// </summary>
    public static void GoesOver(float through, Data.Direction way, Span<Vector2> body)
    {
        var along = Vector2.Normalize(way switch
        {
            Data.Direction.Left => new Vector2(-1f, 0.16f),
            Data.Direction.Right => new Vector2(1f, -0.16f),
            Data.Direction.Up => new Vector2(0.3f, -1f),
            _ => new Vector2(-0.3f, 1f)
        });
        var across = new Vector2(-along.Y, along.X);
        const float length = 0.56f * PassingScale;
        for (int i = 0; i < body.Length; i++)
        {
            float s = -0.72f + (1.44f + length) * through - i * length / body.Length;
            body[i] = along * s + across * (0.06f * MathF.Sin(s * 5f - through * 3f));
        }
    }

    /// <summary>The columns that stand up out of a tile of rock: where each is, how wide and how high. None that would hide ground one walks.</summary>
    public static IEnumerable<(float X, float Z, float Wide, float High)> ColumnsAt(Map map, int x, int z)
    {
        if (!map.InBounds(x, z) || map.GetGroundTile(x, z) != TileType.Rock || !map.IsSolid(x, z) || OverAWall(map, x, z) || BeforeAKeeper(map, x, z)) yield break;
        bool Free(int dz) => !map.InBounds(x, z - dz) || map.IsSolid(x, z - dz);
        float most = !Free(1) ? 0.14f : !Free(2) ? 0.5f : 1.5f;
        // (they stand in groups)
        float crowd = SoftCanvas.Noise(x / 3.2f, z / 3.2f, 3181);
        if (crowd < 0.54f) yield break;
        for (int i = 0; i < 4; i++)
        {
            if (Rand(x, z, 3182 + i) > crowd) continue;
            // (a few tall among many low, as broken ground is)
            float tall = Rand(x, z, 3190 + i), high = most * (0.12f + 0.88f * tall * tall) * Math.Clamp((crowd - 0.44f) * 3.4f, 0.3f, 1f);
            yield return (x + 0.27f + 0.46f * (i & 1) + 0.16f * (Rand(x, z, 3200 + i) - 0.5f), z + 0.27f + 0.44f * (i >> 1) + 0.12f * (Rand(x, z, 3205 + i) - 0.5f), 0.14f + 0.12f * Rand(x, z, 3210 + i), high);
        }
    }

    // ------------------------------------------------------------------ far off in the void

    /// <summary>How much of the camera's way each layer of far islands moves, the farthest first.</summary>
    public static readonly float[] Parallax = { 0.14f, 0.34f };
    private static readonly Vector2[] Cells = { new(210f, 150f), new(330f, 250f) };

    /// <summary>The far islands in view, the farthest first.</summary>
    /// <param name="camera">What the camera looks at, in texels of the picture.</param>
    /// <param name="size">The picture's width and height in texels.</param>
    public static void FarIslands(string map, Vector2 camera, Vector2 size, double now, List<FarIsland> into)
    {
        int seed = (int)(HouseLooks.Hash(map) % 977);
        double clock = Core.Accessibility.ReduceMotion ? 0.0 : now;
        for (int layer = 0; layer < Parallax.Length; layer++)
        {
            var cell = Cells[layer];
            var corner = camera * Parallax[layer] - size / 2f;
            for (int cy = (int)MathF.Floor(corner.Y / cell.Y) - 1; cy <= (corner.Y + size.Y) / cell.Y + 1; cy++)
                for (int cx = (int)MathF.Floor(corner.X / cell.X) - 1; cx <= (corner.X + size.X) / cell.X + 1; cx++)
                {
                    int s = 3221 + layer * 20 + seed;
                    if (Rand(cx, cy, s) > 0.72f) continue;
                    float bob = 3.5f * MathF.Sin((float)(clock % 7200.0) * (0.22f + 0.16f * Rand(cx, cy, s + 1)) + 6.3f * Rand(cx, cy, s + 2));
                    var at = new Vector2((cx + 0.15f + 0.7f * Rand(cx, cy, s + 3)) * cell.X, (cy + 0.15f + 0.7f * Rand(cx, cy, s + 4)) * cell.Y + bob) - corner;
                    // (more than half of them hang as an island should; the rest on their heads or their sides)
                    float way = Rand(cx, cy, s + 5);
                    into.Add(new FarIsland(at, (int)(Rand(cx, cy, s + 6) * DistortionArt.Islands), layer, way < 0.56f ? 0 : way < 0.76f ? 2 : way < 0.88f ? 1 : 3));
                }
        }
    }

    /// <summary>How long it is from one passing of the shadow to the next, and how long it is in sight, in seconds.</summary>
    public const double ShadowEvery = 47.0, ShadowFor = 13.0;

    /// <summary>Whether something swims in the void of a map: every floor of the story's way down but the room where it waits and the one it has left.</summary>
    public static bool HasShadow(string map) => map.StartsWith("DistortionWorld", StringComparison.Ordinal) && !map.EndsWith("Room", StringComparison.Ordinal);

    /// <summary>
    /// The shadow's way across the picture: the points of its body from its head to its tail, in shares of the picture's width
    /// about its middle, or none where it isn't passing.
    /// </summary>
    public static bool Shadow(double now, Span<Vector2> body)
    {
        double beat = (now + 31.0) / ShadowEvery;
        int n = (int)(Math.Floor(beat) % 100000);
        float u = (float)((beat - Math.Floor(beat)) * ShadowEvery / ShadowFor);
        if (u >= 1f || Core.Accessibility.ReduceMotion) return false;
        float turn = (Rand(n, 0, 3291) < 0.5f ? 0f : MathF.PI) + (Rand(n, 1, 3291) - 0.5f) * 0.9f, aside = (Rand(n, 2, 3291) - 0.5f) * 0.28f;
        var along = new Vector2(MathF.Cos(turn), MathF.Sin(turn));
        var across = new Vector2(-along.Y, along.X);
        for (int i = 0; i < body.Length; i++)
        {
            float s = -0.75f + 2.1f * u - i * 0.56f / body.Length;
            body[i] = along * s + across * (aside + 0.045f * MathF.Sin(s * 8f - (float)now * 1.1f));
        }
        return true;
    }
}
