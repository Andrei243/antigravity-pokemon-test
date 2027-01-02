using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What moves about Mt. Coronet's summit (style guide, "Spear Pillar"): the sea of clouds it stands over, the light that runs in its
/// floor, the crystals over its columns, the pieces of it that float beside it, the tear and the rifts. All of it a function of the
/// field's clock and of the place, and all of it the picture's alone.
/// </summary>
public sealed partial class WorldRenderer
{
    private Shader cloudProgram;
    private RenderTexture2D cloudSea;
    private Rectangle cloudPart;

    // The picture of the clouds is one texel of the field to a pixel, whatever the window's size
    private const int CloudWide = 1024, CloudHigh = 640;

    /// <summary>How much nearer the eye than the far clouds the near ones are, as shares of the way the temple itself moves.</summary>
    private const float FarMoves = 0.42f, NearMoves = 0.66f;

    // What has come through over the whole temple in the story's scene (time, space, the shadow), eased in as they stand there; the
    // picture's alone: it asks the map who is on it and nothing else
    private (Map? Map, double At, Vector3 Is) storm;
    private readonly List<(int X, int Y, float Open)> riftsLit = new();

    private Vector3 StormOver(Map map, Summit plan)
    {
        var want = Vector3.Zero;
        if (plan.Look == SummitLook.Whole)
            foreach (var npc in map.NPCs)
                if (npc is { IsPokemon: true, Species: { } who })
                    want = Vector3.Max(want, who.StartsWith("Dialga", StringComparison.Ordinal) ? Vector3.UnitX : who.StartsWith("Palkia", StringComparison.Ordinal) ? Vector3.UnitY
                        : who.StartsWith("Giratina", StringComparison.Ordinal) ? Vector3.UnitZ : Vector3.Zero);
        double now = Life.Now;
        float step = storm.Map == map && now >= storm.At ? (float)Math.Min(1.0, (now - storm.At) / 1.4) : 1f;
        storm = (map, now, Vector3.Clamp(want, storm.Is - new Vector3(step), storm.Is + new Vector3(step)));
        return storm.Is;
    }

    private void PaintCloudSea(Map map, Summit plan, Camera3D camera, float hour)
    {
        hourOfSummit = hour;
        // (Lugia's cavern has a lake about it, painted where it lies)
        lakeOf = plan.Look == SummitLook.Deep ? (map, plan, camera) : null;
        if (lakeOf != null) return;
        if (cloudProgram.Id == 0) cloudProgram = Gpu.ShaderFrom(SummitSky.Vertex, SummitSky.Fragment, "summit");
        if (cloudSea.Id == 0)
        {
            cloudSea = Gpu.Target(CloudWide, CloudHigh, "summit");
            Raylib.SetTextureFilter(cloudSea.Texture, TextureFilter.Point);
        }
        OnPicture(camera.Target, camera, out var tile);
        int w = Math.Clamp((int)MathF.Round(GroundBaker.ArtTile / MathF.Max(tile.X, 0.01f)), 160, CloudWide);
        int h = Math.Min(CloudHigh, w * height / width);
        cloudPart = new Rectangle(0, CloudHigh - h, w, -h);
        if (plan.Look == SummitLook.Origin)
        {
            PaintOriginSky(camera, w, h);
            return;
        }
        if (plan.Abroad)
        {
            PaintHighSky(map, plan, camera, hour, w, h);
            return;
        }
        float pitch = MapScene.PitchOf(map) * MathF.PI / 180f, down = GroundBaker.ArtTile * MathF.Sin(pitch);
        var at = new Vector2(camera.Target.X * GroundBaker.ArtTile, camera.Target.Z * down);
        var clouds = SummitSky.Stormed(SummitSky.ColoursAt(hour, plan.Look), hour, storm.Is);
        double now = SummitSky.Clock(plan.Look, Life.Now);
        float time = (float)(now % 21600.0);
        float flash = Core.Accessibility.Flash(SummitSky.Lightning(Life.Now) * (plan.Look == SummitLook.Torn ? 1f : storm.Is.Z));
        var heart = OnPicture(new Vector3(Summit.AxisX, StraightGround, 25.4f), camera, out _);

        void Layer(float near, float moves) => CloudLayer(w, h, near, new Vector2(MathF.Floor(at.X * moves), MathF.Floor(at.Y * moves)) + new Vector2(near * 611f, near * 233f),
            clouds, time, (float)plan.Look, flash, new Vector2(heart.X * w, heart.Y * h), 0f);

        Raylib.BeginTextureMode(cloudSea);
        Raylib.ClearBackground(Color.Black);
        Layer(0f, FarMoves);
        // Other summits, and pieces of the temple that have drifted far, between the two layers of cloud
        if (plan.Look != SummitLook.Torn)
        {
            // (their alpha stays out of the picture's own, which is laid over the scene's clear)
            Rlgl.DrawRenderBatchActive();
            Rlgl.ColorMask(true, true, true, false);
            var sheet = SceneTextures.SummitThings;
            var tone = Vector3.Lerp(clouds.Lit, clouds.Mid, 0.35f);
            var tint = new Color((byte)(Math.Clamp(tone.X, 0f, 1f) * 255f), (byte)(Math.Clamp(tone.Y, 0f, 1f) * 255f), (byte)(Math.Clamp(tone.Z, 0f, 1f) * 255f), (byte)255);
            foreach (var (piece, x, z) in FarPeaks)
            {
                // (each stands on the far clouds, so it moves as they do)
                float px = MathF.Floor(w / 2f + (x - Summit.AxisX) * GroundBaker.ArtTile - (camera.Target.X - Summit.AxisX) * GroundBaker.ArtTile * (FarMoves + 0.06f));
                float pz = MathF.Floor(h / 2f + (z - 30f) * down * (FarMoves + 0.06f) - (camera.Target.Z - 30f) * down * (FarMoves + 0.06f));
                var src = SummitArt.Peaks[piece].Source;
                Raylib.DrawTextureRec(sheet, src, new Vector2(px - src.Width / 2f, pz - src.Height), tint);
            }
            Rlgl.DrawRenderBatchActive();
            Rlgl.ColorMask(true, true, true, true);
        }
        Layer(1f, NearMoves);
        Raylib.EndTextureMode();
    }

    // One layer of cloud over the picture of them; the higher it is lifted the less of it is left
    private void CloudLayer(int w, int h, float near, Vector2 scroll, in CloudColours clouds, float time, float look, float flash, Vector2 heart, float lift)
    {
        void F(string name, float v) => Raylib.SetShaderValue(cloudProgram, FieldShaders.Location(cloudProgram, name), v, ShaderUniformDataType.Float);
        void V2(string name, Vector2 v) => Raylib.SetShaderValue(cloudProgram, FieldShaders.Location(cloudProgram, name), v, ShaderUniformDataType.Vec2);
        void V3(string name, Vector3 v) => Raylib.SetShaderValue(cloudProgram, FieldShaders.Location(cloudProgram, name), v, ShaderUniformDataType.Vec3);
        V2("size", new Vector2(w, h)); V2("scroll", scroll); V2("heart", heart);
        F("time", time); F("near", near); F("look", look); F("stars", clouds.Stars); F("flash", flash); F("lift", lift);
        V3("lit", clouds.Lit); V3("mid", clouds.Mid); V3("shade", clouds.Shade); V3("deep", clouds.Deep); V3("haze", clouds.Haze);
        var noise = SceneTextures.SummitNoise;
        Raylib.BeginShaderMode(cloudProgram);
        Raylib.DrawTexturePro(noise, new Rectangle(0, 0, noise.Width, noise.Height), new Rectangle(0, 0, w, h), Vector2.Zero, 0f, Color.White);
        Raylib.EndShaderMode();
    }

    // Which peak stands where over the far clouds: across from the temple's middle line in tiles of the picture, and the row it is level with
    private static readonly (int Piece, float X, float Z)[] FarPeaks =
    {
        (0, 21f, 6f), (1, 43f, 2f), (2, 32.5f, -12f), (1, 19.5f, -14f), (0, 45f, -18f), (2, 20f, 34f), (0, 44.5f, 30f), (1, 42f, 62f), (2, 20.5f, 70f)
    };

    private void DrawCloudSea()
    {
        if (lakeOf is var (map, plan, camera)) DrawLake(map, plan, camera);
        else Raylib.DrawTexturePro(cloudSea.Texture, cloudPart, new Rectangle(0, 0, context.PartWidth, context.PartHeight), Vector2.Zero, 0f, Color.White);
    }

    // ------------------------------------------------------------------ on the floor

    // Which tiles of a picture laid over the floor hold anything at all: most of a floor's light is in a few of them, and a quad is
    // drawn for those alone
    private static readonly System.Runtime.CompilerServices.ConditionalWeakTable<Summit, Dictionary<string, bool[]>> laidTiles = new();
    private static bool[] TilesOf(Summit plan, string what, Func<PixelCanvas> paint)
    {
        var known = laidTiles.GetOrCreateValue(plan);
        if (known.TryGetValue(what, out var tiles)) return tiles;
        var c = paint();
        const int t = GroundBaker.ArtTile;
        int across = c.Width / t, down = c.Height / t;
        tiles = new bool[across * down];
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
                if (c.Get(x, y).A != 0) tiles[y / t * across + x / t] = true;
        return known[what] = tiles;
    }

    private void DrawSummitFlat(Map map, Summit plan, Camera3D camera, LightRig rig)
    {
        if (plan.Look == SummitLook.Origin)
        {
            DrawOriginFlat(map, plan, camera);
            return;
        }
        if (plan.Abroad)
        {
            DrawHighFlat(map, plan, camera, rig);
            return;
        }
        float pitchDeg = MapScene.PitchOf(map);
        double now = SummitSky.Clock(plan.Look, Life.Now);
        float top = Relief.At(map, Summit.AxisX, 30.5f);
        Rlgl.DisableDepthMask();
        void Corner(float x, float y, float z, float u, float v, Color c)
        {
            Rlgl.Color4ub(c.R, c.G, c.B, c.A);
            Rlgl.TexCoord2f(u, v);
            Rlgl.Vertex3f(MathF.Abs(y - StraightGround) > 0.01f ? Straighten(camera, pitchDeg, x, y, z) : x, y, z);
        }

        // The tear: a whirl in the floor, turning
        if (plan.Look == SummitLook.Torn)
            foreach (var prop in map.Props)
            {
                if (prop.Type != PropType.RiftShadow) continue;
                float cx = prop.X + prop.Width / 2f, cz = prop.Y + prop.Depth / 2f, half = SummitArt.TearWide / (2f * GroundBaker.ArtTile);
                int frame = (int)(Life.Now * 9.0 % SummitArt.WhirlFrames);
                var tear = SceneTextures.SummitTear;
                float u0 = frame / (float)SummitArt.WhirlFrames, u1 = (frame + 1f) / SummitArt.WhirlFrames, y = top + 0.012f;
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.SetTexture(tear.Id);
                Rlgl.Begin(DrawMode.Quads);
                Corner(cx - half, y, cz + half, u0, 1f, Color.White);
                Corner(cx + half, y, cz + half, u1, 1f, Color.White);
                Corner(cx + half, y, cz - half, u1, 0f, Color.White);
                Corner(cx - half, y, cz - half, u0, 0f, Color.White);
                Rlgl.End();
                Rlgl.SetTexture(0);
            }

        // The light in the carving, a tile at a time so a wave of it can run: laid over the stone first as colour, then, the darker the
        // hour, added as light
        var glow = SceneTextures.SummitGlow(plan);
        var shines = TilesOf(plan, "glow", () => SummitFloor.Glow(plan));
        float dim = 1f - Brightness(rig), px = camera.Target.X, pz = camera.Target.Z;
        foreach (bool added in new[] { false, true })
        {
            float share = added ? 0.25f + 0.85f * dim : 0.75f;
            if (added) Raylib.BeginBlendMode(BlendMode.Additive);
            Rlgl.SetTexture(glow.Id);
            for (int tz = Math.Max(SummitFloor.GlowZ, (int)pz - 14); tz < Math.Min(SummitFloor.GlowZ + SummitFloor.GlowDeep, (int)pz + 11); tz++)
                for (int tx = SummitFloor.GlowX; tx < SummitFloor.GlowX + SummitFloor.GlowWide; tx++)
                {
                    if (!shines[(tz - SummitFloor.GlowZ) * SummitFloor.GlowWide + tx - SummitFloor.GlowX] || map.GetGroundTile(tx, tz) == TileType.Void || map.SlopeAt(tx, tz) != (0f, 0f)) continue;
                    float y = Relief.At(map, tx + 0.5f, tz + 0.5f) + 0.008f;
                    Color At(float x, float z)
                    {
                        float dx = x - Summit.AxisX, dz = z - Summit.WheelZ;
                        float lit = Math.Clamp(SummitSky.Pulse(MathF.Sqrt(dx * dx + dz * dz), now, plan.Look) * share, 0f, 1f);
                        return new Color((byte)255, (byte)255, (byte)255, (byte)(lit * 255f));
                    }
                    float u0 = (tx - SummitFloor.GlowX) / (float)SummitFloor.GlowWide, u1 = (tx + 1 - SummitFloor.GlowX) / (float)SummitFloor.GlowWide;
                    float v0 = (tz - SummitFloor.GlowZ) / (float)SummitFloor.GlowDeep, v1 = (tz + 1 - SummitFloor.GlowZ) / (float)SummitFloor.GlowDeep;
                    Rlgl.CheckRenderBatchLimit(4);
                    Rlgl.SetTexture(glow.Id);
                    Rlgl.Begin(DrawMode.Quads);
                    Corner(tx, y, tz + 1, u0, v1, At(tx, tz + 1));
                    Corner(tx + 1, y, tz + 1, u1, v1, At(tx + 1, tz + 1));
                    Corner(tx + 1, y, tz, u1, v0, At(tx + 1, tz));
                    Corner(tx, y, tz, u0, v0, At(tx, tz));
                    Rlgl.End();
                }
            Rlgl.SetTexture(0);
            if (added) Raylib.EndBlendMode();
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    // ------------------------------------------------------------------ in the air

    private readonly List<(Vector3 At, SummitPiece Piece, Color Tint, bool Adds, float Size)> afloat = new();

    private void DrawSummitAir(Map map, Summit plan, Camera3D camera, LightRig rig)
    {
        if (plan.Look == SummitLook.Origin)
        {
            DrawOriginAir(map, camera);
            return;
        }
        if (plan.Abroad)
        {
            DrawHighAir(map, plan, camera, rig);
            return;
        }
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = Brightness(rig), dim = 1f - lit;
        // What floats is lit as the floor is: by the sun and the sky of the hour and the place
        var air = Vector3.Clamp(rig.Light.SunColor * 0.66f + rig.Light.SkyAmbient * 0.9f, new Vector3(0.2f), Vector3.One);
        Color Lit(float a = 1f) => new((byte)(air.X * 255f), (byte)(air.Y * 255f), (byte)(air.Z * 255f), (byte)(a * 255f));
        double clock = SummitSky.Clock(plan.Look, Life.Now);
        float top = Relief.At(map, Summit.AxisX, 30.5f), still = Core.Accessibility.ReduceMotion ? 0f : 1f;
        const float texel = KitBuilder.Texel;
        afloat.Clear();
        void Put(float x, float y, float z, SummitPiece piece, Color tint, bool adds = false, float size = 1f) => afloat.Add((new Vector3(x, y, z), piece, tint, adds, size));
        float Sway(float seed, float every, float by) => still * by * MathF.Sin((float)((clock / every + seed) % 1.0) * MathF.Tau);
        static Color Faint(Color c, float a) => c with { A = (byte)(Math.Clamp(a, 0f, 1f) * 255f) };
        var (west, east) = plan.Look switch
        {
            SummitLook.Torn => (SummitFloor.TornGlow, SummitFloor.TornGlow),
            SummitLook.Time => (SummitFloor.TimeGlow, SummitFloor.TimeGlow),
            SummitLook.Space => (SummitFloor.SpaceGlow, SummitFloor.SpaceGlow),
            _ => (SummitFloor.TimeGlow, SummitFloor.SpaceGlow)
        };
        int hueWest = plan.Look == SummitLook.Space ? 1 : 0, hueEast = plan.Look == SummitLook.Time ? 0 : 1;

        // Pieces of the temple that never fell
        foreach (var (kind, x, y, z, seed) in Islets)
            Put(x, top + y + MathF.Round(Sway(seed, 7f + kind, 5f)) * texel, z, SummitArt.Islets[kind], Lit());
        // Tablets along the two rims, their signs answering the light in the floor
        for (int i = 0; i < Tablets.Length; i++)
        {
            var (x, z) = Tablets[i];
            float y = top + 0.5f + MathF.Round(Sway(i * 0.27f, 5.5f, 4f)) * texel;
            int sign = (i * 4 + 1) % SummitArt.Signs;
            float pulse = SummitSky.Pulse(Vector2.Distance(new Vector2(x, z), new Vector2(Summit.AxisX, Summit.WheelZ)), clock, plan.Look);
            Put(x, y, z, SummitArt.Tablet(sign), Lit());
            Put(x, y, z + 0.01f, SummitArt.Sign(sign), Faint(x < Summit.AxisX ? west : east, pulse), adds: false);
            Put(x, y, z + 0.02f, SummitArt.Sign(sign), Faint(x < Summit.AxisX ? west : east, pulse * (0.3f + 0.7f * dim)), adds: true);
        }
        // Stones in the gaps of the floor and off its edges
        for (int i = 0; i < 34; i++)
        {
            float x = 20f + 23f * Hashed(i, 1), z = 11f + 43f * Hashed(i, 2);
            if (plan.At((int)(x * Summit.Cells), (int)(z * Summit.Cells)) != 0 || plan.At((int)(x * Summit.Cells), (int)((z + 0.6f) * Summit.Cells)) != 0) continue;
            float y = top - 0.4f - 2.2f * Hashed(i, 3) + MathF.Round(Sway(Hashed(i, 4), 4f + 3f * Hashed(i, 5), 4f)) * texel;
            // (over the tear they are drawn up, and begin again)
            if (plan.Look == SummitLook.Torn) y = top - 3f + (float)((clock * (0.5 + Hashed(i, 6)) + Hashed(i, 7) * 9f) % 9.0);
            Put(x, y, z, SummitArt.Shards[i % SummitArt.Shards.Length], Lit());
        }
        // A spearhead of crystal turning over every whole column, in a ring of light
        foreach (var prop in map.Props)
        {
            if (prop.Type == PropType.Rift)
            {
                bool space = prop.Model.EndsWith("_p", StringComparison.Ordinal);
                var hue = space ? SummitFloor.SpaceGlow : SummitFloor.TimeGlow;
                float rx = prop.X + prop.Width / 2f, rz = prop.Y + prop.Depth / 2f;
                float foot = top + 0.1f;
                Put(rx, foot, rz, SummitArt.Rift((int)(Life.Now * 8.0 + (space ? 3 : 0)) % SummitArt.RiftFrames), Mixed(hue, Color.White, 0.35f));
                Put(rx, foot + 0.4f, rz + 0.03f, SummitArt.Soft, Faint(hue, 0.5f + 0.16f * Sway(0f, 1.6f, 1f)), adds: true, size: 2.3f);
                continue;
            }
            if (prop.Type != PropType.Column || prop.Width >= 4) continue;
            var column = SummitColumn.Of(prop);
            if (column.Broken) continue;
            float cx = prop.X + prop.Width / 2f, cz = prop.Y + prop.Depth / 2f, seed = Hashed(prop.X * 31 + prop.Y, 8);
            float head = Relief.At(map, cx, cz) + (SummitColumn.Foot + column.Rows + SummitColumn.Head) * texel * vs;
            bool left = cx < Summit.AxisX;
            float hung = head + (10f + MathF.Round(Sway(seed, 4.5f, 3f))) * texel * vs;
            int turn = (int)((clock * 5.0 + seed * 8f) % SummitArt.CrystalFrames + SummitArt.CrystalFrames) % SummitArt.CrystalFrames;
            var glowing = left ? west : east;
            float beat = SummitSky.Pulse(Vector2.Distance(new Vector2(cx, cz), new Vector2(Summit.AxisX, Summit.WheelZ)), clock, plan.Look);
            Put(cx, head + 3f * texel * vs, cz + 0.02f, SummitArt.Halo, Faint(glowing, (0.35f + 0.5f * beat) * (0.55f + 0.45f * dim)), adds: dim > 0.35f);
            Put(cx, hung, cz + 0.03f, SummitArt.Crystal(left ? hueWest : hueEast, turn), Dimmed(Color.White, 0.7f + 0.3f * lit));
            Put(cx, hung - 9f * texel * vs, cz + 0.05f, SummitArt.Soft, Faint(glowing, 0.02f + 0.38f * dim + (0.03f + 0.3f * dim) * beat), adds: true);
        }
        // A rift a scene opens here is the summit's own, torn up into the sky, and not the field's small one
        riftsLit.Clear();
        Life.RiftsLit(riftsLit);
        void Torn(float rx, float rz, bool space, float come)
        {
            var hue = plan.Look == SummitLook.Torn ? SummitFloor.TornGlow : space ? SummitFloor.SpaceGlow : SummitFloor.TimeGlow;
            Put(rx, top + 0.1f, rz, SummitArt.Rift((int)(Life.Now * 8.0 + (space ? 3 : 0)) % SummitArt.RiftFrames), Faint(Mixed(hue, Color.White, 0.35f), come), size: 1.3f);
            Put(rx, top + 1.6f, rz + 0.6f, SummitArt.Soft, Faint(hue, come * (0.13f + 0.05f * Sway(0f, 1.6f, 1f))), adds: true, size: 4.4f);
        }
        // Behind each of the two Cyrus calls stands the rift it came through
        if (storm.Is is { X: > 0f } or { Y: > 0f })
            foreach (var npc in map.NPCs)
                if (npc is { IsPokemon: true, Species: { } who } && Summit.IsLord(who) && !who.StartsWith("Giratina", StringComparison.Ordinal))
                {
                    bool space = who.StartsWith("Palkia", StringComparison.Ordinal);
                    float come = space ? storm.Is.Y : storm.Is.X;
                    for (int i = riftsLit.Count - 1; i >= 0; i--)
                        if (riftsLit[i].X == npc.GridX && riftsLit[i].Y == npc.GridY) { come = MathF.Max(come, riftsLit[i].Open); riftsLit.RemoveAt(i); }
                    Torn(npc.DrawX + 0.5f, npc.DrawY + 0.5f - 0.3f, space, come);
                }
        foreach (var rift in riftsLit) Torn(rift.X + 0.5f, rift.Y + 0.5f - 0.3f, rift.X + 0.5f > Summit.AxisX, rift.Open);
        // Two lights that chase one another about the wheel, time's and space's, each drawing a tail; while the temple stands whole
        if (plan.Look != SummitLook.Torn && still > 0f)
            for (int k = 0; k < 2; k++)
                for (int n = 0; n < 30; n++)
                {
                    double turn = (clock / 11.0 + k * 0.5 - n * 0.0078) % 1.0;
                    float a = (float)(turn * Math.Tau), r = 6.45f + 0.16f * MathF.Sin(a * 5f), share = 1f - n / 30f;
                    float x = Summit.AxisX + MathF.Sin(a) * r, z = Summit.WheelZ - MathF.Cos(a) * r, y = top + 0.5f + 0.22f * MathF.Sin(a * 3f);
                    var hue = Mixed(k == 0 ? west : east, Color.White, n == 0 ? 0.6f : 0.25f * share);
                    Put(x, y, z, n % 4 == 0 ? SummitArt.Glint : SummitArt.Mote, Faint(hue, MathF.Sqrt(share)), adds: dim > 0.3f);
                    if (n % 10 == 0) Put(x, y - 0.55f, z + 0.01f, SummitArt.Soft, Faint(hue, (0.3f + 0.35f * dim) * share), adds: true, size: 1.5f - n * 0.03f);
                }
        SummitMotes(plan, camera, clock, top, lit, west, east, Put);

        // The gate's mouth, where it is open
        Rlgl.DisableDepthMask();
        float open = plan.Look != SummitLook.Whole ? 1f : MathF.Max(storm.Is.X, MathF.Max(storm.Is.Y, storm.Is.Z));
        if (open > 0f)
        {
            var into = plan.Look != SummitLook.Whole ? west : storm.Is.Z > 0f ? SummitFloor.TornGlow : storm.Is.Y > 0f ? SummitFloor.SpaceGlow : SummitFloor.TimeGlow;
            var mouth = SceneTextures.SummitMouth;
            float gz = Summit.GateRow + 1.35f - 0.02f, gy = Relief.At(map, Summit.AxisX, Summit.GateRow + 1.2f);
            int frame = (int)((clock * 8.0 % SummitArt.WhirlFrames + SummitArt.WhirlFrames) % SummitArt.WhirlFrames);
            float wide = SummitArt.MouthWide * texel, y0 = gy + (SummitArt.GateHigh - SummitArt.GateMiddle.Y - SummitArt.MouthWide / 2f) * texel * vs;
            DrawUpright(mouth, new Rectangle(frame * SummitArt.MouthWide, 0, SummitArt.MouthWide, SummitArt.MouthWide), Summit.AxisX, gz, y0, wide, wide * vs, Faint(Mixed(into, Color.White, 0.25f), open), camera, pitchDeg);
        }

        var sheet = SceneTextures.SummitThings;
        // From the far to the near, the light after the stone it lies on
        afloat.Sort((a, b) => a.At.Z.CompareTo(b.At.Z));
        bool adding = false, over = false;
        foreach (var (at, piece, tint, adds, size) in afloat)
        {
            if (MathF.Abs(at.X - camera.Target.X) > 17f || at.Z < camera.Target.Z - 20f || at.Z > camera.Target.Z + 16f) continue;
            if (adds != adding)
            {
                if (adds) Raylib.BeginBlendMode(BlendMode.Additive); else Raylib.EndBlendMode();
                adding = adds;
            }
            // (a soft light is laid about its middle, over whatever it shines on; everything else stands on its foot)
            if (over != (piece == SummitArt.Soft))
            {
                Rlgl.DrawRenderBatchActive();
                over = !over;
                if (over) Rlgl.DisableDepthTest(); else Rlgl.EnableDepthTest();
            }
            float high = piece.High * size * vs, y = piece == SummitArt.Soft ? at.Y + 0.7f - high / 2f : at.Y;
            DrawUpright(sheet, piece.Source, piece == SummitArt.Soft ? at.X : SnapToTexel(at.X), at.Z, y, piece.Wide * size, high, tint, camera, pitchDeg);
        }
        if (adding) Raylib.EndBlendMode();
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthTest();
        DrawSummitWisps(plan, camera, clock, top, vs, pitchDeg);
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    private static float Hashed(int i, int salt) => GroundBaker.Rand01(i, salt, 5431);
    private static Color Mixed(Color a, Color b, float t) => PixelCanvas.Mix(a, b, t);

    // The pieces that float beside the temple: which, and where its foot hangs, across, over the floor, and the row it is level with
    private static readonly (int Kind, float X, float Y, float Z, float Seed)[] Islets =
    {
        (0, 20.4f, -5.2f, 19.5f, 0.1f), (1, 42.6f, -4.6f, 15f, 0.45f), (2, 22.2f, -3.4f, 12.5f, 0.8f), (0, 43.4f, -5.6f, 29f, 0.3f), (1, 19.6f, -4.8f, 31.5f, 0.62f),
        (2, 41.6f, -3.8f, 22f, 0.2f), (1, 20.6f, -5f, 44f, 0.9f), (0, 43f, -5.4f, 44.5f, 0.55f), (2, 24.6f, -3.6f, 52.5f, 0.35f), (2, 39f, -3.4f, 53.5f, 0.05f),
        (1, 36.8f, -4.4f, 8f, 0.7f), (0, 24.8f, -5.6f, 7f, 0.15f)
    };

    private static readonly (float X, float Z)[] Tablets =
    {
        (21.6f, 23.5f), (41.5f, 25.5f), (21.3f, 37f), (41.8f, 36.5f), (22f, 16f), (41.2f, 17.5f), (22.3f, 49.5f), (41f, 50.5f)
    };

    // What drifts in the air: glints of snow by day, sparks by night; on the torn summit embers of it drawn up; bubbles where space is open
    private static void SummitMotes(Summit plan, Camera3D camera, double clock, float top, float lit, Color west, Color east, Action<float, float, float, SummitPiece, Color, bool, float> put)
    {
        const float wide = 26f, deep = 22f;
        int count = Core.Accessibility.ReduceMotion ? 20 : plan.Look == SummitLook.Whole ? 54 : 70;
        for (int i = 0; i < count; i++)
        {
            float a = Hashed(i, 11), b = Hashed(i, 12), c = Hashed(i, 13), d = Hashed(i, 14);
            bool rising = plan.Look == SummitLook.Torn;
            double t = clock * (rising ? 0.55 + d * 0.6 : 0.16 + d * 0.2);
            // (each keeps to the world: its place comes round again as far off as the picture is wide)
            float x = Around(a * wide + (float)(t * (rising ? 0.3 : 1.6) % wide), camera.Target.X, wide), z = Around(b * deep + (float)(t * (rising ? 0.1 : 0.7) % deep), camera.Target.Z - 2f, deep);
            float share = (float)((t * 0.5 + c) % 1.0 + 1.0) % 1f, y = top + (rising ? share * 7f : 4.4f - share * 5f);
            float seen = MathF.Min(1f, MathF.Min(share, 1f - share) * 6f), twinkle = 0.5f + 0.5f * MathF.Sin((float)(clock * (2.0 + d * 3.0) % 62.83) + a * 40f);
            var hue = x < Summit.AxisX ? west : east;
            bool great = i % 5 == 0;
            if (plan.Look == SummitLook.Space && i % 3 == 0) put(x, y, z, SummitArt.Bubble, Mixed(hue, Color.White, 0.55f) with { A = (byte)(seen * 190f) }, false, 1f);
            else if (plan.Look == SummitLook.Whole) put(x, y, z, great ? SummitArt.Glint : SummitArt.Mote, Mixed(hue, Color.White, 0.35f + 0.5f * lit) with { A = (byte)(seen * twinkle * 235f) }, lit < 0.75f, 1f);
            else put(x, y, z, great ? SummitArt.Glint : SummitArt.Mote, Mixed(hue, Color.White, 0.4f) with { A = (byte)(seen * (0.35f + 0.65f * twinkle) * 255f) }, true, 1f);
        }
        static float Around(float at, float middle, float span) => middle + ((at - middle) % span + span * 1.5f) % span - span / 2f;
    }

    // Wisps of cloud that pass just under the floor's edges, and now and then over a corner of it
    private void DrawSummitWisps(Summit plan, Camera3D camera, double clock, float top, float vs, float pitchDeg)
    {
        var clouds = SummitSky.Stormed(SummitSky.ColoursAt(hourOfSummit, plan.Look), hourOfSummit, storm.Is);
        var tone = Vector3.Lerp(clouds.Mid, clouds.Lit, 0.5f);
        for (int i = 0; i < 16; i++)
        {
            float pace = 0.35f + 0.4f * Hashed(i, 21), span = 46f;
            float x = 8.5f + (float)(((clock * pace + Hashed(i, 22) * span) % span + span) % span), z = 10f + 45f * Hashed(i, 23);
            if (MathF.Abs(x - camera.Target.X) > 17f || z < camera.Target.Z - 18f || z > camera.Target.Z + 15f) continue;
            var piece = SummitArt.Puffs[i % SummitArt.Puffs.Length];
            float ends = MathF.Min(1f, MathF.Min(x - 8.5f, 54.5f - x) / 5f);
            var tint = new Color((byte)(Math.Clamp(tone.X, 0f, 1f) * 255f), (byte)(Math.Clamp(tone.Y, 0f, 1f) * 255f), (byte)(Math.Clamp(tone.Z, 0f, 1f) * 255f), (byte)(ends * 205f));
            DrawUpright(SceneTextures.SummitThings, piece.Source, SnapToTexel(x), z, top - 2.1f - 2.2f * Hashed(i, 24), piece.Wide, piece.High * vs, tint, camera, pitchDeg);
        }
    }

    private float hourOfSummit;
}
