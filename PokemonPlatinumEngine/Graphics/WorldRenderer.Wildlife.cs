using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The field's wildlife and the light with a shape (style guide, "Livelier land"): what <see cref="FieldWildlife"/> and
/// <see cref="FieldCritters"/> say is about, shafts of sunlight in a wood, a lighthouse's beam and snow country's aurora.
/// </summary>
public sealed partial class WorldRenderer
{
    private readonly FieldCritters critters = new();
    private readonly List<Critter> about = new();
    private readonly List<WildQuad> wild = new();
    private Map? regionOf;
    private string regionId = "";
    private float hourNow = 12f;
    private bool livedIn;

    /// <summary>What is about this frame, for a tool: the small Pokémon, and everything else that lives there.</summary>
    internal IReadOnlyList<Critter> CrittersNow => about;
    internal IReadOnlyList<WildQuad> WildNow => wild;
    internal IReadOnlyList<Vector3> Beacons(Map map) { FindBeacons(map); return beacons; }

    /// <summary>Forgets who was startled: the player is somewhere else, or a scene has moved people about.</summary>
    public void ForgetWildlife() => critters.Clear();

    // Who and what is about round the player this frame; the small Pokémon join the field's own
    private void GatherWildlife(Map map, Player? player, float px, float pz, float hour)
    {
        about.Clear();
        wild.Clear();
        hourNow = hour;
        livedIn = !map.IsIndoors && !map.IsVoid && !map.IsUnderwater && !dark && !Summit.Is(map);
        // A room has an air of its own (style guide, "Rooms", "The air of a room")
        if (map.IsIndoors && !dark) RoomLife.Quads(new WildMoment(map, px, pz, hour, weather, Life.Now, null, (x, z) => Relief.At(map, x, z)), wild);
        if (!livedIn) return;
        if (map != regionOf) (regionOf, regionId) = (map, RegionDatabase.RegionOfMap(map.Name)?.Id ?? "");
        var moment = new WildMoment(map, px, pz, hour, weather, Life.Now, SeasonOf(map), (x, z) => Relief.At(map, x, z));
        FieldWildlife.Quads(moment, wild);
        GatherTravel(map, moment);
        FindLamps(map);
        WetGround.Quads(moment, Photo?.Weather, lampPosts, wild);
        if (FieldWildlife.IsNight(hour) && !Weathers.IsRain(weather)) FieldWildlife.Moths(moment, lampPosts, wild);
        if (player == null) return;
        critters.Gather(moment, regionId, about, wild);
        FieldCritters.Floaters(moment, regionId, about, wild);
        FindBeacons(map);
        FieldCritters.Perched(moment, regionId, ridges, about);
        // (at a grown region's scale where its people are grown, as the map's own Pokémon are)
        foreach (var c in about) pokemon.Add((c.At, GrownField ? FieldSprites.GrownName(c.Species) : c.Species, c.Facing, c.Frame, c.Moving, 1f, false, float.IsNaN(c.Floor) ? c.At.Y : c.Floor, null));
    }

    private readonly List<Garlands.Garland> garlands = new();
    private readonly List<Garlands.Knot> knots = new();

    // The garlands between the lamps in view: the cord, what hangs on it, and after dark the light of its bulbs
    private void DrawGarlands(Map map, Camera3D camera, LightRig rig)
    {
        if (!livedIn || garlands.Count == 0) return;
        float px = camera.Target.X, pz = camera.Target.Z, pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = 0.25f + 0.75f * Brightness(rig);
        bool night = FieldWildlife.IsNight(hourNow);
        const float texel = 1f / GroundBaker.ArtTile;
        void Corner(float x, float y, float z, Color c)
        {
            Rlgl.Color4ub(c.R, c.G, c.B, c.A);
            Rlgl.Vertex3f(Straighten(camera, pitchDeg, x, y, z), y, z);
        }
        void Piece(Vector3 at, float half, float up, float down, float foot, Color c)
        {
            // (from its foot, as wide as foot, up to its head, as wide as half)
            Rlgl.CheckRenderBatchLimit(4);
            Rlgl.Begin(DrawMode.Quads);
            Corner(at.X - foot * texel, at.Y - down * texel * vs, at.Z, c);
            Corner(at.X + foot * texel, at.Y - down * texel * vs, at.Z, c);
            Corner(at.X + half * texel, at.Y + up * texel * vs, at.Z, c);
            Corner(at.X - half * texel, at.Y + up * texel * vs, at.Z, c);
            Rlgl.End();
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        for (int pass = 0; pass < (night ? 2 : 1); pass++)
        {
            if (pass == 1) { Rlgl.DrawRenderBatchActive(); Raylib.BeginBlendMode(BlendMode.Additive); Rlgl.SetTexture(Rlgl.GetTextureIdDefault()); }
            foreach (var g in garlands)
            {
                if (g.X1 < px - 17f || g.X0 > px + 17f || MathF.Abs(g.Z0 - pz) > 15f) continue;
                knots.Clear();
                Garlands.Knots(g, Core.Accessibility.ReduceMotion ? 0.0 : Life.Now, Relief.At(map, g.X0, g.Z0), vs, knots);
                for (int i = 0; i < knots.Count; i++)
                {
                    var k = knots[i];
                    if (pass == 1)
                    {
                        if (k.Hangs != Garlands.Bulb) continue;
                        for (int s = 0; s < 10; s++)
                        {
                            float a = s / 10f * MathF.Tau, b = (s + 1) / 10f * MathF.Tau, wide = 0.27f;
                            Rlgl.CheckRenderBatchLimit(4);
                            Rlgl.Begin(DrawMode.Triangles);
                            Corner(k.At.X, k.At.Y - 3f * texel * vs, k.At.Z, k.Tint with { A = 150 });
                            Corner(k.At.X + MathF.Cos(a) * wide, k.At.Y - 3f * texel * vs + MathF.Sin(a) * wide * vs, k.At.Z, k.Tint with { A = 0 });
                            Corner(k.At.X + MathF.Cos(b) * wide, k.At.Y - 3f * texel * vs + MathF.Sin(b) * wide * vs, k.At.Z, k.Tint with { A = 0 });
                            Rlgl.End();
                        }
                        continue;
                    }
                    if (i > 0)
                    {
                        var last = knots[i - 1];
                        var cord = Dimmed(new Color(74, 60, 66, 255), lit);
                        Rlgl.CheckRenderBatchLimit(4);
                        Rlgl.Begin(DrawMode.Quads);
                        Corner(last.At.X, last.At.Y - 0.6f * texel * vs, last.At.Z, cord);
                        Corner(k.At.X, k.At.Y - 0.6f * texel * vs, k.At.Z, cord);
                        Corner(k.At.X, k.At.Y + 0.6f * texel * vs, k.At.Z, cord);
                        Corner(last.At.X, last.At.Y + 0.6f * texel * vs, last.At.Z, cord);
                        Rlgl.End();
                    }
                    if (k.Hangs == Garlands.Bulb)
                    {
                        Piece(k.At, 1f, 0f, 2f, 1f, Dimmed(new Color(74, 60, 66, 255), lit));
                        Piece(k.At with { Y = k.At.Y - 2f * texel * vs }, 1.6f, 0f, 4f, 1.6f, night ? PixelCanvas.Light1(k.Tint, 0.4f) : Dimmed(PixelCanvas.Light1(k.Tint, 0.25f), lit));
                    }
                    else if (k.Hangs == Garlands.Flag)
                    {
                        // (it swings after the wind, its point more than its head)
                        float swing = Core.Accessibility.ReduceMotion ? 0f : 1.6f * MathF.Sin((float)(Life.Now % 3600.0) * 2.6f + i * 1.3f + g.Seed % 7);
                        var cloth = Dimmed(k.Tint, lit);
                        Rlgl.CheckRenderBatchLimit(4);
                        Rlgl.Begin(DrawMode.Triangles);
                        Corner(k.At.X + swing * texel, k.At.Y - 11f * texel * vs, k.At.Z, PixelCanvas.Shadow(cloth, 0.18f));
                        Corner(k.At.X + 4.5f * texel, k.At.Y, k.At.Z, cloth);
                        Corner(k.At.X - 4.5f * texel, k.At.Y, k.At.Z, cloth);
                        Rlgl.End();
                    }
                }
            }
            if (pass == 1) { Rlgl.DrawRenderBatchActive(); Raylib.EndBlendMode(); }
        }
        Rlgl.SetTexture(0);
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    private void DrawWild(Map map, Camera3D camera, LightRig rig, bool flat)
    {
        if (!flat) DrawGarlands(map, camera, rig);
        if (wild.Count == 0) return;
        var atlas = SceneTextures.Wildlife;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = Brightness(rig);
        const float cell = WildlifeArt.Cell;
        Rlgl.DisableDepthMask();
        foreach (var q in wild)
        {
            if (q.Flat != flat) continue;
            var tint = q.Glows || flat ? q.Tint : Dimmed(q.Tint, 0.25f + 0.75f * lit);
            // Turned the other way by reading its cell backwards
            var src = new Rectangle(q.Cell % WildlifeArt.Columns * cell, q.Cell / WildlifeArt.Columns * cell, cell, cell);
            if (q.Mirrored) { src.X += cell; src.Width = -cell; }
            if (!flat)
            {
                // (a room isn't straightened as the open is)
                DrawUpright(atlas, src, SnapToTexel(q.At.X), q.At.Z, q.At.Y, q.Size, vs * q.Size, tint, map.IsIndoors ? null : camera, pitchDeg);
                continue;
            }
            float cx = q.At.X;
            if (!map.IsIndoors && MathF.Abs(q.At.Y - StraightGround) > 0.05f) cx = Straighten(camera, pitchDeg, cx, q.At.Y, q.At.Z);
            float u0 = src.X / atlas.Width, u1 = (src.X + src.Width) / atlas.Width, v0 = src.Y / atlas.Height, v1 = (src.Y + src.Height) / atlas.Height;
            Rlgl.CheckRenderBatchLimit(4);
            Rlgl.SetTexture(atlas.Id);
            Rlgl.Begin(DrawMode.Quads);
            Rlgl.Color4ub(tint.R, tint.G, tint.B, tint.A);
            float half = q.Size / 2f;
            Rlgl.TexCoord2f(u0, v1); Rlgl.Vertex3f(cx - half, q.At.Y, q.At.Z + half);
            Rlgl.TexCoord2f(u1, v1); Rlgl.Vertex3f(cx + half, q.At.Y, q.At.Z + half);
            Rlgl.TexCoord2f(u1, v0); Rlgl.Vertex3f(cx + half, q.At.Y, q.At.Z - half);
            Rlgl.TexCoord2f(u0, v0); Rlgl.Vertex3f(cx - half, q.At.Y, q.At.Z - half);
            Rlgl.End();
        }
        Rlgl.SetTexture(0);
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    // ------------------------------------------------------------------ light with a shape

    /// <summary>One shaft of sunlight in a wood: where its foot stands and how strong it is now, 0 to 1.</summary>
    internal readonly record struct Shaft(float X, float Z, float Wide, float Strength);

    /// <summary>
    /// The shafts of sunlight round a point (style guide, "Livelier land"): in a wood, on open ground with a tree just north or
    /// west of it, one to a stretch of five tiles at most, each swelling and fading on its own beat. GPU-free.
    /// </summary>
    internal static void ShaftsIn(Map map, float px, float pz, double now, List<Shaft> into)
    {
        const int size = 5;
        for (int sz = (int)MathF.Floor((pz - 12) / size); sz <= (int)MathF.Floor((pz + 8) / size); sz++)
            for (int sx = (int)MathF.Floor((px - 14) / size); sx <= (int)MathF.Floor((px + 14) / size); sx++)
            {
                if (GroundBaker.Rand01(sx, sz, 641) > 0.75f) continue;
                for (int attempt = 0; attempt < 3; attempt++)
                {
                    int x = sx * size + (int)(GroundBaker.Rand01(sx, sz, 642 + attempt * 10) * size), z = sz * size + (int)(GroundBaker.Rand01(sx, sz, 643 + attempt * 10) * size);
                    if (!map.InBounds(x, z) || !FieldWildlife.IsForest(map.AreaAt(x, z)) || !Open(x, z)) continue;
                    if (!Tree(x - 1, z) && !Tree(x, z - 1) && !Tree(x - 2, z) && !Tree(x, z - 2) && !Tree(x - 2, z - 2) && !Tree(x - 3, z)) continue;
                    float beat = 0.62f + 0.38f * MathF.Sin((float)(now % 3600.0) * 0.32f + GroundBaker.Rand01(sx, sz, 644) * MathF.Tau);
                    into.Add(new Shaft(x + 0.5f, z + 0.5f, 1.3f + 1.3f * GroundBaker.Rand01(sx, sz, 645), beat));
                    break;
                }
            }
        bool Tree(int x, int z) => map.InBounds(x, z) && map.GetGroundTile(x, z) is TileType.Tree or TileType.TreeTrunk;
        bool Open(int x, int z) => map.GetGroundTile(x, z) is TileType.Grass or TileType.FlowerGrass or TileType.TallGrass or TileType.Path or TileType.Dirt;
    }

    private readonly List<Shaft> shafts = new();
    private Map? beaconsOf;
    private readonly List<Vector3> beacons = new();
    // The lamps on the roofs of the tallest buildings, and the places a town shows off after dark (style guide, "Livelier land", "Cities by night")
    private readonly List<Vector3> roofLamps = new();
    private readonly List<FieldCritters.Ridge> ridges = new();
    private readonly List<(float X, float Y, float Z, Vector3 Tint)> skyBeams = new();
    private static readonly string[] ShowPlaces = { "GameCorner", "RadioTower_1F", "ContestLobby", "ContestHallLobby", "Stadium", "MusicalTheater", "PokestarStudios", "BattleTower", "PokeathlonDome" };
    private static readonly Vector3[] ShowTints = { new(1f, 0.86f, 0.52f), new(0.6f, 0.82f, 1f), new(1f, 0.62f, 0.86f) };

    /// <summary>The shafts' colour and strength at an hour: gold at dawn, pale by day, orange at dusk, none at night.</summary>
    internal static (Vector3 Colour, float Strength) ShaftLight(float hour) => hour switch
    {
        >= 4f and < 10f => (new Vector3(1f, 0.86f, 0.62f), 0.30f),
        >= 10f and < 17f => (new Vector3(1f, 0.95f, 0.76f), 0.22f),
        >= 17f and < 20f => (new Vector3(1f, 0.66f, 0.38f), 0.28f),
        _ => (Vector3.Zero, 0f)
    };

    private void DrawShapedLight(Map map, Camera3D camera, float px, float pz)
    {
        if (map.IsIndoors) { DrawGymLights(map); return; }
        if (!livedIn) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map);
        bool cave = map.IsCave;
        var (colour, strength) = cave ? CaveLife.OutsideLight(hourNow) : ShaftLight(hourNow);
        shafts.Clear();
        if (cave) CaveLife.Skylights(map, CaveKinds.Of(map), px, pz, Core.Accessibility.ReduceMotion ? 0.0 : Life.Now, shafts);
        else if (strength > 0f && weather == FieldWeather.Clear && !Core.Accessibility.ReduceMotion) ShaftsIn(map, px, pz, Life.Now, shafts);
        FindBeacons(map);
        FindMouths(map);
        bool night = !cave && FieldWildlife.IsNight(hourNow), beams = night && beacons.Count > 0;
        bool Near(float x, float z) => MathF.Abs(x - px) < 30f && MathF.Abs(z - pz) < 26f;
        bool city = night && (roofLamps.Exists(l => Near(l.X, l.Z)) || skyBeams.Exists(b => Near(b.X, b.Z)));
        if (shafts.Count == 0 && !beams && !city && mouths.Count == 0) return;

        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Raylib.BeginBlendMode(BlendMode.Additive);
        Rlgl.SetTexture(0);
        void Corner(float x, float y, float z, Vector3 c, float a)
        {
            Rlgl.Color4ub((byte)(c.X * 255f), (byte)(c.Y * 255f), (byte)(c.Z * 255f), (byte)(Math.Clamp(a, 0f, 1f) * 255f));
            Rlgl.Vertex3f(Straighten(camera, pitchDeg, x, y, z), y, z);
        }
        // Daylight in at a cave's mouths: a fan over the floor, bright at the mouth and gone six tiles in
        foreach (var m in mouths)
        {
            if (MathF.Abs(m.X - px) > 24f || MathF.Abs(m.Z - pz) > 20f) continue;
            (float In, float Half, float Share)[] steps = { (0.4f, 0.55f, 1f), (2.2f, 1.1f, 0.62f), (6f, 2.3f, 0f) };
            for (int step = 0; step < 2; step++)
                for (int side = -1; side <= 1; side += 2)
                {
                    void Falls(float along, float across, float share)
                    {
                        float x = m.X + m.InX * along + m.InZ * across, z = m.Z + m.InZ * along + m.InX * across;
                        Corner(x, Relief.At(map, m.X + m.InX * 0.9f, m.Z + m.InZ * 0.9f) + 0.04f, z, colour, share * strength * 1.7f);
                    }
                    Rlgl.CheckRenderBatchLimit(4);
                    Rlgl.Begin(DrawMode.Quads);
                    Falls(steps[step].In, 0f, steps[step].Share);
                    Falls(steps[step].In, side * steps[step].Half, 0f);
                    Falls(steps[step + 1].In, side * steps[step + 1].Half, 0f);
                    Falls(steps[step + 1].In, 0f, steps[step + 1].Share);
                    Rlgl.End();
                }
        }
        foreach (var s in shafts)
        {
            float ground = Relief.At(map, s.X, s.Z), a = strength * s.Strength;
            // (in a cave it lies on the floor in a round pool)
            if (cave)
                for (int k = 0; k < 16; k++)
                {
                    float from = k / 16f * MathF.Tau, to = (k + 1) / 16f * MathF.Tau, wide = s.Wide * 0.62f;
                    Rlgl.CheckRenderBatchLimit(4);
                    Rlgl.Begin(DrawMode.Triangles);
                    Corner(s.X, ground + 0.04f, s.Z, colour, a * 1.5f);
                    Corner(s.X + MathF.Cos(to) * wide, ground + 0.04f, s.Z + MathF.Sin(to) * wide * 0.8f, colour, 0f);
                    Corner(s.X + MathF.Cos(from) * wide, ground + 0.04f, s.Z + MathF.Sin(from) * wide * 0.8f, colour, 0f);
                    Rlgl.End();
                }
            // Leaning from the upper left, brightest a third of the way up, gone at both ends and at both sides
            (float Up, float Share)[] rows = { (0f, 0.55f), (1.3f * vs / 1.945f, 1f), (4.2f * vs / 1.945f, 0f) };
            for (int r = 0; r < 2; r++)
                for (int side = 0; side < 2; side++)
                {
                    float w0 = side == 0 ? -s.Wide / 2f : 0f, w1 = side == 0 ? 0f : s.Wide / 2f, a0 = side == 0 ? 0f : 1f, a1 = side == 0 ? 1f : 0f;
                    float l0 = -0.55f * rows[r].Up, l1 = -0.55f * rows[r + 1].Up;
                    Rlgl.CheckRenderBatchLimit(4);
                    Rlgl.Begin(DrawMode.Quads);
                    Corner(s.X + w0 + l0, ground + rows[r].Up, s.Z, colour, a * a0 * rows[r].Share);
                    Corner(s.X + w1 + l0, ground + rows[r].Up, s.Z, colour, a * a1 * rows[r].Share);
                    Corner(s.X + w1 + l1, ground + rows[r + 1].Up, s.Z, colour, a * a1 * rows[r + 1].Share);
                    Corner(s.X + w0 + l1, ground + rows[r + 1].Up, s.Z, colour, a * a0 * rows[r + 1].Share);
                    Rlgl.End();
                }
        }
        if (city)
        {
            double now = Core.Accessibility.ReduceMotion ? 0.0 : Life.Now;
            foreach (var b in skyBeams)
            {
                if (!Near(b.X, b.Z)) continue;
                // Two beams from behind the roof up into the sky, each on a slow swing of its own
                for (int way = -1; way <= 1; way += 2)
                {
                    float lean = way * 0.24f + 0.26f * (float)Math.Sin(now * 0.33 + way * 0.9), foot = 0.2f, top = 1.7f, high = 11f * vs / 1.945f;
                    float x = b.X + way * 0.9f, over = x + lean * high;
                    for (int side = -1; side <= 1; side += 2)
                    {
                        Rlgl.CheckRenderBatchLimit(4);
                        Rlgl.Begin(DrawMode.Quads);
                        Corner(x, b.Y, b.Z, b.Tint, 0.17f);
                        Corner(x + side * foot, b.Y, b.Z, b.Tint, 0f);
                        Corner(over + side * top, b.Y + high, b.Z, b.Tint, 0f);
                        Corner(over, b.Y + high, b.Z, b.Tint, 0.02f);
                        Rlgl.End();
                    }
                }
            }
            foreach (var l in roofLamps)
            {
                if (!Near(l.X, l.Z)) continue;
                // A red lamp that comes and goes every two seconds and a half, each roof in its own time
                float glow = MathF.Pow(0.5f + 0.5f * MathF.Sin((float)(now * Math.Tau / 2.5 % Math.Tau) + l.X), 2f), wide = 0.5f;
                for (int k = 0; k < 12; k++)
                {
                    float from = k / 12f * MathF.Tau, to = (k + 1) / 12f * MathF.Tau;
                    Rlgl.CheckRenderBatchLimit(4);
                    Rlgl.Begin(DrawMode.Triangles);
                    Corner(l.X, l.Y, l.Z, new Vector3(1f, 0.14f, 0.1f), 0.15f + 0.85f * glow);
                    Corner(l.X + MathF.Cos(from) * wide, l.Y + MathF.Sin(from) * wide * 0.6f * vs, l.Z, new Vector3(1f, 0.1f, 0.08f), 0f);
                    Corner(l.X + MathF.Cos(to) * wide, l.Y + MathF.Sin(to) * wide * 0.6f * vs, l.Z, new Vector3(1f, 0.1f, 0.08f), 0f);
                    Rlgl.End();
                }
            }
        }
        if (beams)
        {
            // It falls on whatever is there, roofs and trees too: added over all of them, at the height the player stands at
            Rlgl.DrawRenderBatchActive();
            Rlgl.DisableDepthTest();
            foreach (var lamp in beacons)
            {
                if (MathF.Abs(lamp.X - px) > 46f || MathF.Abs(lamp.Z - pz) > 46f) continue;
                // Two fans of the lamp's light, opposite one another, a turn in fourteen seconds
                double turn = Core.Accessibility.ReduceMotion ? 0.6 : Life.Now * Math.Tau / 14.0 % Math.Tau;
                var warm = new Vector3(1f, 0.92f, 0.66f);
                const float reach = 30f, half = 0.13f;
                float over = StraightGround + 0.05f;
                for (int way = 0; way < 2; way++)
                    for (int side = 0; side < 2; side++)
                    {
                        float middle = (float)turn + way * MathF.PI, edge = middle + (side == 0 ? -half : half);
                        Rlgl.CheckRenderBatchLimit(4);
                        Rlgl.Begin(DrawMode.Triangles);
                        // (both faces are drawn: culling is off in the field's pass)
                        // from the lamp down to the ground it falls on
                        Corner(lamp.X, lamp.Y, lamp.Z, warm, 0.2f);
                        Corner(lamp.X + MathF.Cos(middle) * reach, over, lamp.Z + MathF.Sin(middle) * reach, warm, 0.1f);
                        Corner(lamp.X + MathF.Cos(edge) * reach, over, lamp.Z + MathF.Sin(edge) * reach, warm, 0f);
                        Rlgl.End();
                    }
            }
            Rlgl.DrawRenderBatchActive();
            Rlgl.EnableDepthTest();
        }
        Rlgl.DrawRenderBatchActive();
        Raylib.EndBlendMode();
        Rlgl.EnableDepthMask();
    }

    private readonly List<RoomLife.Spot> spots = new();

    // A Gym's lights over its floor: a pool each in the type's colour, and the faint beam it falls by
    private void DrawGymLights(Map map)
    {
        spots.Clear();
        if (dark) return;
        RoomLife.Spots(map, Life.Now, spots);
        if (spots.Count == 0) return;
        var tint = RoomLife.LightOf(map.ArenaType);
        float vs = MapScene.VerticalScaleOf(map);
        // (a pale floor takes less of it, or it burns out)
        var tile = GroundBaker.HallTone(map.ArenaType);
        float lit = Math.Clamp(1.35f - (0.3f * tile.R + 0.59f * tile.G + 0.11f * tile.B) / 255f, 0.42f, 1f);
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Raylib.BeginBlendMode(BlendMode.Additive);
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        void Corner(float x, float y, float z, float a)
        {
            Rlgl.Color4ub(tint.R, tint.G, tint.B, (byte)(Math.Clamp(a * lit, 0f, 1f) * 255f));
            Rlgl.Vertex3f(x, y, z);
        }
        foreach (var s in spots)
        {
            float floor = Relief.At(map, s.X, s.Z) + 0.035f, high = floor + 3.4f * vs;
            const int sides = 20;
            for (int k = 0; k < sides; k++)
            {
                float from = k * MathF.Tau / sides, to = (k + 1) * MathF.Tau / sides;
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.Begin(DrawMode.Triangles);
                Corner(s.X, floor, s.Z, 0.34f);
                Corner(s.X + MathF.Cos(to) * s.Wide, floor, s.Z + MathF.Sin(to) * s.Wide, 0.1f);
                Corner(s.X + MathF.Cos(from) * s.Wide, floor, s.Z + MathF.Sin(from) * s.Wide, 0.1f);
                Rlgl.End();
            }
            // The beam: from a narrow lamp over the picture down to the pool's sides, bright along its middle
            for (int side = -1; side <= 1; side += 2)
            {
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.Begin(DrawMode.Quads);
                Corner(s.X, floor, s.Z, 0.11f);
                Corner(s.X + side * s.Wide, floor, s.Z, 0f);
                Corner(s.FromX + side * 0.18f, high, s.Z, 0f);
                Corner(s.FromX, high, s.Z, 0.02f);
                Rlgl.End();
            }
        }
        Rlgl.DrawRenderBatchActive();
        Raylib.EndBlendMode();
        Rlgl.EnableDepthMask();
    }

    private Map? lampsOf;
    private readonly List<(float X, float Z)> lampPosts = new();

    // The street lamps of a map, looked for once
    private void FindLamps(Map map)
    {
        if (lampsOf == map) return;
        lampsOf = map;
        lampPosts.Clear();
        foreach (var p in map.Props) if (p.Type == PropType.LampPost) lampPosts.Add((p.X + 0.5f, p.Y + 0.5f));
        foreach (var light in StreetLights.In(map, new TileWindow(0, 0, map.Width, map.Height))) lampPosts.Add((light.X + 0.5f + light.Aside, light.Y + 0.5f));
        garlands.Clear();
        if (!map.IsIndoors && !map.IsCave) garlands.AddRange(Garlands.Between(map, lampPosts));
    }

    private Map? mouthsOf;
    private int mouthsAt;
    private List<CaveLife.Mouth> mouths = new();

    // The ways out of a cave into the open: looked for once a map, and again when the story opens or shuts one
    private void FindMouths(Map map)
    {
        if (!map.IsCave) { mouths.Clear(); mouthsOf = null; return; }
        int at = Warp.Moves + map.Warps.Count(w => w.Shut);
        if (mouthsOf == map && mouthsAt == at) return;
        (mouthsOf, mouthsAt) = (map, at);
        mouths = CaveLife.MouthsOf(map);
    }

    // Where each lighthouse of the map has its lamp: looked for once a map, by the height its building is given (BuildingModels.Stages)
    private void FindBeacons(Map map)
    {
        if (beaconsOf == map) return;
        beaconsOf = map;
        beacons.Clear();
        roofLamps.Clear();
        skyBeams.Clear();
        shows.Clear();
        ridges.Clear();
        if (map.IsIndoors || map.IsCave) return;
        float vs = MapScene.VerticalScaleOf(map);
        foreach (var b in MapStructures.BuildingsOf(map))
        {
            float middle = (b.X0 + b.X1 + 1) / 2f, ground = Relief.At(map, b.X0 + b.Width / 2f, b.Y1 + 0.5f);
            if (Rooftops.RidgeOf(b, BuildingArt.StyleOf(b, map.ArchitectureAt(b.X0, b.Y0)), vs) is { } ridge)
                ridges.Add(new FieldCritters.Ridge(b.X0 + ridge.RidgeX0 / GroundBaker.ArtTile, b.X0 + ridge.RidgeX1 / GroundBaker.ArtTile,
                    ground + (ridge.RidgeY + 2) * vs / GroundBaker.ArtTile, b.Y0 + (ridge.RidgeZ + 2.5f) / GroundBaker.ArtTile));
            if (!b.Annex && b.Doors.Exists(d => d.Target is { } to && Array.Exists(ShowPlaces, to.Contains)))
            {
                shows.Add(new Vector2(middle, b.Y1 + 1f));
                skyBeams.Add((middle, ground + 1.2f * vs, b.Y0 + 0.2f, ShowTints[(b.X0 + b.Y0) % ShowTints.Length]));
            }
            if (!b.Annex && BuildingArt.StyleOf(b, map.ArchitectureAt(b.X0, b.Y1)) is var raised && (raised.FlatTop || raised.Roof == RoofShape.Flat && raised.Storeys >= 4))
            {
                if (!raised.FlatTop)
                {
                    roofLamps.Add(new Vector3(b.X1 + 0.6f, ground + (raised.WallHeight + 6) * vs / GroundBaker.ArtTile, b.Y1 + 0.9f));
                    continue;
                }
                int tall = Math.Clamp((int)MathF.Round(b.Height * GroundBaker.ArtTile / vs), 300, b.TallestRows > 0 ? Math.Max(300, b.TallestRows) : 300);
                roofLamps.Add(new Vector3(middle, ground + (tall + 8) * vs / GroundBaker.ArtTile, b.Y0 + (b.Y1 - b.Y0 + 1) * 0.45f));
            }
            if (b.Kind != BuildingKind.Lighthouse || b.Annex) continue;
            int rows = Math.Clamp((int)MathF.Round(b.Height * GroundBaker.ArtTile / vs), 150, b.TallestRows > 0 ? b.TallestRows : 300);
            float x = (b.X0 + b.X1 + 1) / 2f, z = (b.Y0 + b.Y1 + 1) / 2f;
            beacons.Add(new Vector3(x, Relief.At(map, b.X0 + b.Width / 2f, b.Y1 + 0.5f) + (rows - 14) * vs / GroundBaker.ArtTile, z));
        }
    }

    /// <summary>The aurora over snow country after dark: two slow layers of the mist's cloud, stretched wide, added over the picture.</summary>
    private void DrawAurora(int destWidth, int destHeight)
    {
        if (snowMix <= 0f || !FieldWildlife.IsNight(hourNow) || weather is not (FieldWeather.Clear or FieldWeather.Snow or FieldWeather.Cloudy)) return;
        Raylib.BeginBlendMode(BlendMode.Additive);
        foreach (var (scale, east, lead, tint) in new[] { (34f, 11.0, 0.0, new Color(96, 240, 186, 92)), (46f, -8.0, 900.0, new Color(158, 120, 246, 84)) })
        {
            double repeat = LifeArt.HazeSize * (double)scale;
            float offset = (float)((lead + Life.Now * east) % repeat), breathe = 0.7f + 0.3f * MathF.Sin((float)(Life.Now % 3600.0) * 0.21f + (float)lead);
            // (a third as tall as it is wide: curtains lying along the picture, not clouds)
            var source = new Rectangle(-offset / scale, (float)(lead / scale), destWidth / scale, destHeight / scale * 2.6f);
            Raylib.DrawTexturePro(SceneTextures.Haze, source, new Rectangle(0, 0, destWidth, destHeight), Vector2.Zero, 0f, tint with { A = (byte)(tint.A * breathe * snowMix) });
        }
        Raylib.EndBlendMode();
    }
}
