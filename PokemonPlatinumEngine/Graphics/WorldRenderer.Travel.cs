using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Draws what travels over the old regions and what their towns and their land put on (style guide, "Livelier land", "What
/// travels", "Shows by night", "What the land does"): <see cref="Travellers"/>, <see cref="NightShows"/>, <see cref="LandAirs"/>
/// and <see cref="CableCar"/> say where everything is, and this puts it in the picture.
/// </summary>
public sealed partial class WorldRenderer
{
    private readonly List<TravelQuad> travel = new();
    private readonly List<AirshipView> airships = new();
    private readonly List<NightShows.Shell> shells = new();
    private readonly List<NightShows.Spark> sparks = new();
    private float dimmed;
    // Where a town lets its fireworks off: before the doors of the places it shows off (looked for with them)
    private readonly List<Vector2> shows = new();

    /// <summary>Leaves all of it out, for a tool that weighs a frame with it and without.</summary>
    internal bool NoTravel { get; set; }

    /// <summary>What travels in this frame, for a tool.</summary>
    internal IReadOnlyList<TravelQuad> TravelNow => travel;
    internal IReadOnlyList<NightShows.Shell> ShellsNow => shells;

    /// <summary>The places a map shows off after dark, and lets its fireworks off over, for a tool.</summary>
    internal IReadOnlyList<Vector2> ShowsOff(Map map) { FindBeacons(map); return shows; }

    private void GatherTravel(Map map, in WildMoment moment)
    {
        travel.Clear();
        airships.Clear();
        shells.Clear();
        dimmed = 0f;
        if (NoTravel) return;
        LandAirs.Spray(moment, wild);
        if (map.IsCave) return;
        LandAirs.Drylands(moment, travel, wild);
        // (a scene of the story with its bars up has the sky and the sea to itself)
        if (Camera.Bars > 0f) return;
        Travellers.Gather(moment, regionId, travel, airships, wild);
        NightShows.Lanterns(moment, travel, wild);
        if (!NightShows.Tonight(hourNow, weather)) return;
        FindBeacons(map);
        foreach (var show in shows)
        {
            float away = MathF.Max(MathF.Abs(show.X - moment.X) / 26f, MathF.Abs(show.Y - moment.Z) / 20f);
            if (away >= 1f) continue;
            NightShows.Shells(show.X, show.Y, Life.Now, shells);
            dimmed = MathF.Max(dimmed, NightShows.Dimmed(show.X, show.Y, Life.Now) * Math.Clamp((1f - away) * 3f, 0f, 1f));
        }
    }

    private void DrawTravel(Map map, Camera3D camera, LightRig rig, bool flat)
    {
        if (!livedIn) return;
        if (!flat && !NoTravel) DrawCableCar(map, camera, rig);
        if (travel.Count == 0) return;
        var atlas = SceneTextures.Sky;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = Brightness(rig);
        Rlgl.DisableDepthMask();
        foreach (var q in travel)
        {
            if (q.Flat != flat || q.Aloft) continue;
            var tint = q.Glows || flat && !q.Mirrored ? q.Tint : Dimmed(q.Tint, 0.25f + 0.75f * lit);
            var src = q.Piece.Source(q.Turned);
            float wide = q.Piece.Wide * q.Size, high = q.Piece.High * q.Size;
            if (!flat)
            {
                DrawUpright(atlas, src, SnapToTexel(q.At.X), q.At.Z, q.At.Y, wide, high * vs, tint, camera, pitchDeg);
                continue;
            }
            float cx = q.At.X;
            if (MathF.Abs(q.At.Y - StraightGround) > 0.05f) cx = Straighten(camera, pitchDeg, cx, q.At.Y, q.At.Z);
            float u0 = src.X / atlas.Width, u1 = (src.X + src.Width) / atlas.Width, v0 = src.Y / atlas.Height, v1 = (src.Y + src.Height) / atlas.Height;
            // (its likeness in the water hangs from its foot, upside down and shorter)
            float north = q.Mirrored ? q.At.Z : q.At.Z - high / 2f, south = q.Mirrored ? q.At.Z + high * 0.6f : q.At.Z + high / 2f;
            if (q.Mirrored) (v0, v1) = (v1, v0);
            Rlgl.CheckRenderBatchLimit(4);
            Rlgl.SetTexture(atlas.Id);
            Rlgl.Begin(DrawMode.Quads);
            Rlgl.Color4ub(tint.R, tint.G, tint.B, tint.A);
            Rlgl.TexCoord2f(u0, v1); Rlgl.Vertex3f(cx - wide / 2f, q.At.Y, south);
            Rlgl.TexCoord2f(u1, v1); Rlgl.Vertex3f(cx + wide / 2f, q.At.Y, south);
            Rlgl.TexCoord2f(u1, v0); Rlgl.Vertex3f(cx + wide / 2f, q.At.Y, north);
            Rlgl.TexCoord2f(u0, v0); Rlgl.Vertex3f(cx - wide / 2f, q.At.Y, north);
            Rlgl.End();
        }
        Rlgl.SetTexture(0);
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    // What is up in the sky: over everything there is, roofs too
    private void DrawAloft(Map map, Camera3D camera, LightRig rig)
    {
        if (!livedIn || !travel.Exists(q => q.Aloft)) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = Brightness(rig);
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.DisableDepthTest();
        foreach (var q in travel)
            if (q.Aloft) DrawUpright(SceneTextures.Sky, q.Piece.Source(q.Turned), SnapToTexel(q.At.X), q.At.Z, q.At.Y, q.Piece.Wide * q.Size, q.Piece.High * q.Size * vs, Dimmed(q.Tint, 0.25f + 0.75f * lit), camera, pitchDeg);
        Rlgl.DrawRenderBatchActive();
        DrawAirshipLights(camera, pitchDeg, vs, lit);
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthTest();
        Rlgl.EnableDepthMask();
    }

    // What runs over the airship's board, seven lamps high: a ball, a star, a heart, a bolt, a note, two arrows
    private static readonly string[] BoardRows =
    {
        "..###.....#......##.##......##....####....#...#...",
        ".#...#....#.....#######....##.....#..#....##..##..",
        "#.....#.#####...#######...##......#..#....###.###.",
        "###.###..###....#######..#####....#..#....#######.",
        "#.....#..###.....#####.....##....##.##....###.###.",
        ".#...#..##.##.....###.....##....###.##....##..##..",
        "..###...#...#......#.....##......#........#...#..."
    };

    private void DrawAirshipLights(Camera3D camera, float pitchDeg, float vs, float lit)
    {
        if (airships.Count == 0) return;
        bool night = FieldWildlife.IsNight(hourNow);
        var piece = SkyArt.Airship;
        var white = SceneTextures.White;
        Rlgl.DrawRenderBatchActive();
        foreach (var ship in airships)
        {
            float way = ship.Turned ? -1f : 1f;
            // A square of its picture, in texels from its corner, lit from within
            void Lamp(float x, float y, float size, float tall, Color c, float ahead = 0.02f)
            {
                float cx = ship.At.X + way * (x + size / 2f - piece.W / 2f) / 32f, foot = ship.At.Y + (piece.H - y - tall) / 32f * vs;
                DrawUpright(white, new Rectangle(0, 0, white.Width, white.Height), cx, ship.At.Z + ahead, foot, size / 32f, tall / 32f * vs, c with { A = (byte)(c.A * ship.Shown) }, camera, pitchDeg);
            }
            int run = BoardRows[0].Length, offset = (int)(Life.Now * 7.0 % run);
            var amber = night ? new Color(255, 206, 96, 255) : new Color(255, 214, 120, 255);
            for (int row = 0; row < SkyArt.BoardRows; row++)
                for (int column = 0; column < SkyArt.BoardColumns; column++)
                    if (BoardRows[row][((ship.Turned ? SkyArt.BoardColumns - 1 - column : column) + offset) % run] == '#')
                        Lamp(SkyArt.Board.X + column * 3, SkyArt.Board.Y + row * 3, 2f, 2f, amber);
            // Its rotors turn: a blur that widens and narrows
            float spin = 0.35f + 0.65f * MathF.Abs(MathF.Sin((float)(Life.Now % 3600.0) * 21f));
            foreach (var (x, y) in new[] { SkyArt.RotorAt, SkyArt.RotorAt2 })
                DrawUpright(SceneTextures.Sky, SkyArt.Rotor.Source(), ship.At.X + way * (x - piece.W / 2f) / 32f, ship.At.Z + 0.03f, ship.At.Y + (piece.H - y - 12f) / 32f * vs, SkyArt.Rotor.Wide * spin, 24f / 32f * vs, new Color(255, 255, 255, (int)(255f * ship.Shown)), camera, pitchDeg);
            if (!night) continue;
            for (int i = 0; i < 6; i++) Lamp(78 + i * 7, 68, 5, 5, new Color(255, 226, 140, 255));
            // A red lamp at its tail and a white one at its nose, turn about
            bool beat = Life.Now * 1.2 % 1.0 < 0.5;
            Lamp(beat ? 6 : 186, beat ? 30 : 34, 4, 4, beat ? new Color(255, 70, 60, 255) : new Color(246, 250, 255, 255));
        }
        Rlgl.DrawRenderBatchActive();
    }

    // Fireworks, the light they throw on the land, an airship's lamp on the ground, and the rainbows in the spray
    private void DrawShows(Map map, Camera3D camera, float px, float pz)
    {
        if (!livedIn || NoTravel) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map);
        void Corner(float x, float y, float z, Color c, float a)
        {
            Rlgl.Color4ub(c.R, c.G, c.B, (byte)(Math.Clamp(a, 0f, 1f) * 255f));
            Rlgl.Vertex3f(Straighten(camera, pitchDeg, x, y, z), y, z);
        }
        // Rainbows: five bands of an arch standing in the spray, faint at its feet
        bool bows = false;
        foreach (var fall in LandAirs.FallsNear(map, px, pz))
        {
            float most = LandAirs.BowAt(fall, map.IsCave, hourNow, weather, Life.Now);
            if (most <= 0f) continue;
            if (!bows)
            {
                bows = true;
                Rlgl.DrawRenderBatchActive();
                Rlgl.DisableDepthMask();
                Rlgl.DisableDepthTest();
                Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
            }
            float reach = LandAirs.BowReach(fall), z = fall.Foot + 1.25f, foot = Relief.At(map, fall.Middle, fall.Foot + 1.3f);
            const int steps = 30;
            for (int band = 0; band < LandAirs.Bow.Length; band++)
            {
                float outer = reach - band * LandAirs.BowBand, inner = outer - LandAirs.BowBand;
                for (int s = 0; s < steps; s++)
                {
                    float a = s / (float)steps * MathF.PI, b = (s + 1) / (float)steps * MathF.PI;
                    float Strong(float at) => most * MathF.Min(1f, MathF.Sin(at) * 1.7f) * (band is 0 or 4 ? 0.7f : 1f);
                    Rlgl.CheckRenderBatchLimit(4);
                    Rlgl.Begin(DrawMode.Quads);
                    var c = LandAirs.Bow[band];
                    Corner(fall.Middle - MathF.Cos(a) * inner, foot + MathF.Sin(a) * inner * vs, z, c, Strong(a));
                    Corner(fall.Middle - MathF.Cos(a) * outer, foot + MathF.Sin(a) * outer * vs, z, c, Strong(a));
                    Corner(fall.Middle - MathF.Cos(b) * outer, foot + MathF.Sin(b) * outer * vs, z, c, Strong(b));
                    Corner(fall.Middle - MathF.Cos(b) * inner, foot + MathF.Sin(b) * inner * vs, z, c, Strong(b));
                    Rlgl.End();
                }
            }
        }
        if (bows)
        {
            Rlgl.SetTexture(0);
            Rlgl.DrawRenderBatchActive();
            Rlgl.EnableDepthTest();
            Rlgl.EnableDepthMask();
        }
        bool night = FieldWildlife.IsNight(hourNow);
        if (shells.Count == 0 && dimmed <= 0f && !(night && airships.Count > 0)) return;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.DisableDepthTest();
        if (dimmed > 0f)
        {
            // The town's lights go down for its show: a veil of night over the whole picture
            float over = StraightGround;
            Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
            Rlgl.Begin(DrawMode.Quads);
            Rlgl.Color4ub(12, 10, 44, (byte)(104f * dimmed));
            Rlgl.Vertex3f(px - 60f, over, pz + 40f); Rlgl.Vertex3f(px + 60f, over, pz + 40f); Rlgl.Vertex3f(px + 60f, over, pz - 60f); Rlgl.Vertex3f(px - 60f, over, pz - 60f);
            Rlgl.End();
            Rlgl.DrawRenderBatchActive();
        }
        Raylib.BeginBlendMode(BlendMode.Additive);
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        void Pool(float x, float z, float wide, Color c, float a)
        {
            float over = Relief.At(map, x, z) + 0.05f;
            const int sides = 20;
            for (int k = 0; k < sides; k++)
            {
                float from = k * MathF.Tau / sides, to = (k + 1) * MathF.Tau / sides;
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.Begin(DrawMode.Triangles);
                Corner(x, over, z, c, a);
                Corner(x + MathF.Cos(to) * wide, over, z + MathF.Sin(to) * wide * 0.8f, c, 0f);
                Corner(x + MathF.Cos(from) * wide, over, z + MathF.Sin(from) * wide * 0.8f, c, 0f);
                Rlgl.End();
            }
        }
        if (night)
            foreach (var ship in airships)
                Pool(ship.At.X + 2.2f * MathF.Sin((float)(Life.Now % 3600.0) * 0.6f), ship.At.Z - 0.5f, 2.4f, new Color(255, 240, 196, 255), 0.3f);
        foreach (var shell in shells)
        {
            float ground = Relief.At(map, shell.X, shell.Z), middle = ground + shell.Up * vs;
            if (shell.Light > 0.02f && !Core.Accessibility.ReduceFlashes)
            {
                Pool(shell.X, shell.Z, 9f, shell.A, 0.2f * shell.Light);
                // The flash at its heart
                float flash = MathF.Max(0f, 1f - shell.Burst * 5f);
                if (flash > 0f)
                    for (int k = 0; k < 16; k++)
                    {
                        float from = k * MathF.Tau / 16f, to = (k + 1) * MathF.Tau / 16f, wide = 1.2f;
                        Rlgl.CheckRenderBatchLimit(4);
                        Rlgl.Begin(DrawMode.Triangles);
                        Corner(shell.X, middle, shell.Z, PixelCanvas.Light1(shell.A, 0.4f), 0.36f * flash);
                        Corner(shell.X + MathF.Cos(to) * wide, middle + MathF.Sin(to) * wide * vs, shell.Z, shell.A, 0f);
                        Corner(shell.X + MathF.Cos(from) * wide, middle + MathF.Sin(from) * wide * vs, shell.Z, shell.A, 0f);
                        Rlgl.End();
                    }
            }
            sparks.Clear();
            NightShows.Sparks(shell, sparks);
            foreach (var s in sparks)
            {
                var along = s.Head - s.Tail;
                along = along.LengthSquared() > 1e-6f ? Vector2.Normalize(along) : Vector2.UnitY;
                var side = new Vector2(-along.Y, along.X) * s.Wide;
                void At(Vector2 p, Color c, float a) => Corner(shell.X + p.X, middle + p.Y * vs, shell.Z, c, a);
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.Begin(DrawMode.Quads);
                At(s.Tail, s.Colour, 0f); At(s.Head - side, s.Colour, s.Bright); At(s.Head + along * s.Wide * 1.5f, s.Colour, s.Bright); At(s.Head + side, s.Colour, s.Bright);
                Rlgl.End();
            }
        }
        Rlgl.SetTexture(0);
        Rlgl.DrawRenderBatchActive();
        Raylib.EndBlendMode();
        Rlgl.EnableDepthTest();
        Rlgl.EnableDepthMask();
    }

    // The cable car: its two cables, its pylons and its two cabins, in the scene and behind whatever stands before them
    private void DrawCableCar(Map map, Camera3D camera, LightRig rig)
    {
        foreach (var line in CableCar.On(map))
        {
            if (MathF.Abs((line.From.X + line.To.X) / 2f - camera.Target.X) > 34f || MathF.Abs((line.From.Y + line.To.Y) / 2f - camera.Target.Z) > 34f) continue;
            float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = 0.25f + 0.75f * Brightness(rig), ground = Relief.At(map, line.From.X, line.From.Y + 1f);
            void Corner(float x, float y, float z, Color c) { Rlgl.Color4ub(c.R, c.G, c.B, 255); Rlgl.Vertex3f(Straighten(camera, pitchDeg, x, y, z), y, z); }
            void Bar(Vector3 a, Vector3 b, float half, Color c)
            {
                // (as wide across the picture whichever way it runs)
                var flat = new Vector2(b.X - a.X, (b.Y - a.Y) - (b.Z - a.Z));
                flat = flat.LengthSquared() > 1e-6f ? Vector2.Normalize(flat) : Vector2.UnitX;
                float ox = -flat.Y * half, oy = flat.X * half * vs;
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.Begin(DrawMode.Quads);
                Corner(a.X - ox, a.Y - oy, a.Z, c); Corner(b.X - ox, b.Y - oy, b.Z, c); Corner(b.X + ox, b.Y + oy, b.Z, c); Corner(a.X + ox, a.Y + oy, a.Z, c);
                Rlgl.End();
            }
            Rlgl.DrawRenderBatchActive();
            Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
            var steel = Dimmed(new Color(118, 124, 150, 255), lit);
            foreach (var pylon in line.Pylons)
            {
                var top = CableCar.At(line, pylon, 0, vs) + new Vector3(0f, ground, 0f);
                float foot = Relief.At(map, top.X, top.Z);
                Bar(new Vector3(top.X, foot, top.Z), top with { Y = top.Y + 0.1f }, 0.11f, steel);
                Bar(top with { X = top.X - 0.75f }, top with { X = top.X + 0.75f }, 0.07f, PixelCanvas.Light1(steel, 0.2f));
            }
            for (int side = -1; side <= 1; side += 2)
                for (int s = 0; s < CableCar.Pieces; s++)
                    Bar(CableCar.At(line, s / (float)CableCar.Pieces, side, vs) + new Vector3(0f, ground, 0f), CableCar.At(line, (s + 1) / (float)CableCar.Pieces, side, vs) + new Vector3(0f, ground, 0f), 0.03f, Dimmed(new Color(70, 66, 92, 255), lit));
            Rlgl.SetTexture(0);
            Rlgl.DrawRenderBatchActive();
            foreach (var (along, side) in CableCar.CabinsAt(Core.Accessibility.ReduceMotion ? 0.0 : Life.Now))
            {
                var hangs = CableCar.At(line, along, side, vs) + new Vector3(0f, ground, 0f);
                DrawUpright(SceneTextures.Sky, SkyArt.Cabin.Source(side > 0), hangs.X, hangs.Z + 0.03f, hangs.Y - (SkyArt.Cabin.High - 0.06f) * vs, SkyArt.Cabin.Wide, SkyArt.Cabin.High * vs, Dimmed(Color.White, lit), camera, pitchDeg);
            }
            Rlgl.DrawRenderBatchActive();
        }
    }
}
