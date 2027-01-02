using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Draws the void the Distortion World's islands hang in and what floats about the player there (style guide, "The Distortion
/// World"): <see cref="Distortion"/> says what there is and where, and this puts it in the picture.
/// </summary>
public sealed partial class WorldRenderer
{
    private readonly List<FarIsland> farIslands = new();
    private readonly List<VoidPiece> voidPieces = new();

    /// <summary>Leaves out the whirl, what floats and rises and what lies far off, for a tool that weighs a frame with it and without.</summary>
    internal bool NoVoidLife { get; set; }

    /// <summary>What floats about the player this frame, for a tool.</summary>
    internal IReadOnlyList<VoidPiece> VoidPiecesNow => voidPieces;

    // The whirl at one pixel to a texel, worked out before the scene is opened and then laid behind it enlarged: a thirtieth of the
    // pixels the scene has, and the same picture
    private RenderTexture2D? whirl;
    private Vector2 voidSize, voidLook;
    private float voidTexel;

    private void PrepareVoid(Map map, Camera3D camera)
    {
        voidTexel = 0f;
        if (NoVoidLife) return;
        OnPicture(camera.Target, camera, out var tile);
        int wide = context.PartWidth, high = context.PartHeight;
        float texel = tile.X * wide / GroundBaker.ArtTile;
        if (texel <= 0.01f) return;
        int across = Math.Clamp((int)MathF.Ceiling(wide / texel), 16, 4096), tall = Math.Clamp((int)MathF.Ceiling(high / texel), 16, 4096);
        var size = new Vector2(across, tall);
        // What the camera looks at, in texels of the picture: a tile to the south is a little less than one across
        float down = tile.Y * high / (tile.X * wide);
        var look = new Vector2(camera.Target.X + (walls != null ? walls.Unfolded - walls.Feet.X : 0f), camera.Target.Z * down) * GroundBaker.ArtTile;
        // The heart of the whirl hangs over a room's far end, or under the middle of a floor, a long way down
        var sky = Distortion.SkyOf(map.Name);
        bool lair = map.Name.EndsWith("GiratinaRoom", StringComparison.Ordinal);
        var heart = lair ? new Vector2(15.5f, 11.5f * down) * GroundBaker.ArtTile : new Vector2(map.FloorWidth / 2f, map.Height / 2f * down) * GroundBaker.ArtTile;
        float follows = lair ? 0.55f : 0.16f;
        var middle = size / 2f + (heart - look) * follows + (lair ? new Vector2(0f, -size.Y * 0.1f) : new Vector2(0f, -size.Y * 0.16f));
        shaders.SetVoid(size, middle, look * 0.2f, Core.Accessibility.ReduceMotion ? 0f : (float)(Life.Now % 36000.0), sky.Red, walls?.Roll ?? 0f, sky.Hue);
        // (kept with room to spare, so that a lens that widens doesn't make it again every frame)
        if (whirl is not { } held || held.Texture.Width < across || held.Texture.Height < tall)
        {
            if (whirl is { } old) Gpu.Unload(old);
            whirl = held = Gpu.Target((across + 127) / 128 * 128, (tall + 127) / 128 * 128, "void");
            Raylib.SetTextureFilter(held.Texture, TextureFilter.Point);
        }
        Raylib.BeginTextureMode(held);
        Raylib.BeginShaderMode(shaders.Void);
        var noise = SceneTextures.VoidNoise;
        Raylib.DrawTexturePro(noise, new Rectangle(0, 0, noise.Width, noise.Height), new Rectangle(0, 0, across, tall), Vector2.Zero, 0f, Color.White);
        Raylib.EndShaderMode();
        Raylib.EndTextureMode();
        (voidSize, voidLook, voidTexel) = (size, look, texel);
    }

    // The void behind everything: the great slow whirl, the far islands over it and the shadow that swims between them. Drawn
    // flat before the scene, in the field's own texels, so that it lies still against the islands' pixels
    private void DrawVoid(Map map)
    {
        if (voidTexel <= 0f || whirl is not { } painted) return;
        float texel = voidTexel;
        var (size, look) = (voidSize, voidLook);
        Raylib.DrawTexturePro(painted.Texture, new Rectangle(0, painted.Texture.Height - size.Y, size.X, -size.Y), new Rectangle(0, 0, size.X * texel, size.Y * texel), Vector2.Zero, 0f, Color.White);

        DrawFarLightning(size, texel);
        farIslands.Clear();
        Distortion.FarIslands(map.Name, look, size, Life.Now, farIslands);
        bool shadow = false;
        var sky = Distortion.SkyOf(map.Name).Hue;
        float roll = walls?.Roll ?? 0f, cos = MathF.Cos(roll), sin = MathF.Sin(roll);
        foreach (var far in farIslands)
        {
            // (the void turns with the world, about the middle of the picture)
            var island = far;
            if (roll != 0f)
            {
                var off = far.At - size / 2f;
                island = far with { At = size / 2f + new Vector2(off.X * cos + off.Y * sin, off.Y * cos - off.X * sin) };
            }
            if (island.Layer > 0 && !shadow) { shadow = true; DrawTheShadow(map, size, texel); }
            var src = DistortionArt.Island(island.Look);
            bool near = island.Layer > 0;
            // (the farthest are half as large, and more of the void lies before them)
            float scale = texel * (near ? 1f : 0.5f);
            var at = new Vector2(MathF.Round(island.At.X) * texel, MathF.Round(island.At.Y) * texel);
            var tint = InTheSky(near ? new Color(150, 146, 190, 215) : new Color(108, 104, 160, 150), sky);
            Raylib.DrawTexturePro(SceneTextures.VoidIslands, src, new Rectangle(at.X, at.Y, src.Width * scale, src.Height * scale), new Vector2(src.Width, src.Height) * scale / 2f, island.Turns * 90f - roll * 180f / MathF.PI, tint);
        }
        if (!shadow) DrawTheShadow(map, size, texel);
    }

    // A colour of the void's own things under a floor's sky: half of the sky's hue
    private static Color InTheSky(Color c, Vector3 hue)
    {
        byte Part(byte v, float by) => (byte)Math.Clamp(v * (0.5f + 0.5f * by), 0f, 255f);
        return new Color(Part(c.R, hue.X), Part(c.G, hue.Y), Part(c.B, hue.Z), c.A);
    }

    // Lightning a long way off, behind the far islands, and the void lit by it
    private void DrawFarLightning(Vector2 size, float texel)
    {
        if (Core.Accessibility.ReduceMotion || Core.Accessibility.ReduceFlashes) return;
        Span<Vector2> path = stackalloc Vector2[13];
        float bright = Distortion.Bolt(Life.Now, path);
        if (bright <= 0f) return;
        Raylib.BeginBlendMode(BlendMode.Additive);
        Raylib.DrawRectangle(0, 0, (int)(size.X * texel) + 1, (int)(size.Y * texel) + 1, new Color((int)(34 * bright), (int)(28 * bright), (int)(62 * bright), 255));
        void Line(Vector2 a, Vector2 b, float thick, Color c)
        {
            var d = (b - a) * size;
            int n = Math.Max(1, (int)MathF.Ceiling(MathF.Max(MathF.Abs(d.X), MathF.Abs(d.Y)) / 2f));
            for (int i = 0; i < n; i++)
            {
                var at = (a * size + d * (i / (float)n));
                Raylib.DrawRectangleV(new Vector2(MathF.Floor(at.X - thick / 2f), MathF.Floor(at.Y)) * texel, new Vector2(thick, 2f) * texel, c);
            }
        }
        Color Of(int r, int g, int b) => new((int)(r * bright), (int)(g * bright), (int)(b * bright), 255);
        for (int i = 1; i < path.Length; i++)
        {
            Line(path[i - 1], path[i], 7f, Of(40, 26, 88));
            Line(path[i - 1], path[i], i < 8 ? 2f : 1f, Of(190, 176, 255));
            // (two arms leave it, and come to nothing)
            if (i is not (4 or 7)) continue;
            var arm = path[i];
            for (int k = 0; k < 3; k++)
            {
                var to = arm + new Vector2((i == 4 ? 1f : -1f) * (0.035f + 0.02f * k), 0.045f + 0.02f * ((k + i) % 2));
                Line(arm, to, 1f, Of(130 - 30 * k, 112 - 28 * k, 210 - 40 * k));
                arm = to;
            }
        }
        Raylib.EndBlendMode();
    }

    // What swims there: a long body, six ragged wings and two red eyes, seen for a while and gone
    private void DrawTheShadow(Map map, Vector2 size, float texel)
    {
        if (!Distortion.HasShadow(map.Name) || Camera.Bars > 0f) return;
        var body = passingBody;
        if (!Distortion.Shadow(Life.Now, body)) return;
        // (a step darker than the darkest of the void, so that it is seen as something before it)
        DrawTheBody(body, size, texel, 1f, new Color(9, 6, 19, 255));
    }

    // In the story's scenes it goes over the whole picture, over whoever stands there, and the light with it
    private void DrawItGoingOver(Map map, int width, int height)
    {
        if (!map.IsVoid || Core.Accessibility.ReduceMotion || Life.Passing is not { } pass) return;
        float dim = MathF.Sin(MathF.PI * pass.Through);
        Raylib.DrawRectangle(0, 0, width, height, new Color(6, 3, 18, (int)(110f * dim)));
        var body = passingBody;
        Distortion.GoesOver(pass.Through, pass.Way, body);
        // (in the field's own texels, three units of the screen each)
        DrawTheBody(body, new Vector2(width / 3f, height / 3f), 3f, Distortion.PassingScale, new Color(7, 4, 16, 255));
    }

    private readonly Vector2[] passingBody = new Vector2[84];

    // Half its width along it: a narrow head, a neck, the breast, and a long tail
    private static float HalfAcross(float t) => 0.5f * (t < 0.05f ? 15f + t * 120f : t < 0.16f ? 19f - (t - 0.05f) * 30f : t < 0.4f ? 16f + 18f * MathF.Sin((t - 0.16f) / 0.24f * MathF.PI * 0.62f) : 33f * MathF.Pow((1f - t) / 0.6f, 0.8f) + 2f);

    private void DrawTheBody(Vector2[] body, Vector2 size, float texel, float larger, Color dark)
    {
        var sheet = SceneTextures.Distortion;
        var disc = DistortionArt.Disc;
        Vector2 On(Vector2 p) => (size / 2f + p * size.X) * texel;
        void Blot(Vector2 at, float across, Color c)
        {
            float r = MathF.Max(2f, MathF.Round(across * larger)) * texel;
            Raylib.DrawTexturePro(sheet, disc, new Rectangle(MathF.Round(at.X / texel) * texel - r / 2f, MathF.Round(at.Y / texel) * texel - r / 2f, r, r), Vector2.Zero, 0f, c);
        }
        float now = (float)(Life.Now % 3600.0);
        // (close to, an edge of the void's light runs round it, and its bands and its ribs are seen)
        bool close = larger > 1f;
        var edge = new Color(104, 78, 176, 255);
        for (int pass = close ? 0 : 1; pass < 2; pass++)
        {
        float wider = pass == 0 ? 2.2f / larger : 0f;
        // The wings first, three to a side: ragged blades that sweep back from its shoulders, each ending in a red claw
        int steps = (int)(34f * larger);
        for (int w = 0; w < 6; w++)
        {
            int pair = w / 2, root = 15 + pair * 7, side = w % 2 == 0 ? 1 : -1;
            var back = Vector2.Normalize(body[root + 3] - body[root - 3]);
            var out1 = new Vector2(-back.Y, back.X) * side;
            float beat = 0.2f * MathF.Sin(now * 1.3f - pair * 0.8f), long1 = (0.15f - 0.022f * pair) * larger;
            for (int i = 0; i <= steps; i++)
            {
                float t = i / (float)steps;
                var at = body[root] + out1 * long1 * MathF.Sin(t * (1.75f + beat)) + back * long1 * (0.15f * t + 1.05f * t * t);
                // (its hind edge is torn: every few steps it is broader)
                float across = 30f * MathF.Pow(1f - t, 0.75f) * (0.82f + 0.18f * (i % 5 < 3 ? 1f : 0f)) + 3f;
                Blot(On(at), across + wider, pass == 0 ? t > 0.9f ? new Color(246, 92, 104, 255) : edge : t > 0.9f ? new Color(150, 30, 58, 255) : dark);
            }
        }
        }
        // (the body over them, a little paler, with an edge of its own)
        var flesh = close ? new Color(24, 17, 44, 255) : dark;
        for (int pass = close ? 0 : 1; pass < 2; pass++)
        {
        float wider = pass == 0 ? 2.2f / larger : 0f;
        for (int i = body.Length - 1; i >= 0; i--)
        {
            float t = i / (float)(body.Length - 1);
            float across = 2f * HalfAcross(t);
            Blot(On(body[i]), across + wider, pass == 0 ? edge : flesh);
            if (pass == 0) continue;
            // (three bands of dull gold round its neck)
            if (i is 9 or 12 or 15) Blot(On(body[i]), across * 0.62f, new Color(74, 52, 40, 255));
        }
        }
        if (close)
        {
            // Six gold ribs to a side down its breast, a grey band between every two and a red one between those
            void Across(int i, float from, float to, float thick, Color c)
            {
                var on = Vector2.Normalize(body[Math.Max(0, i - 1)] - body[Math.Min(body.Length - 1, i + 1)]);
                var aside = new Vector2(-on.Y, on.X);
                float half = HalfAcross(i / (float)(body.Length - 1)) * larger;
                for (float s = from; s <= to; s += 0.5f / half) Blot(On(body[i]) + aside * s * half * texel, thick, c);
            }
            for (int k = 0; k < 7; k++)
            {
                int i = 17 + k * 5;
                Across(i, -0.84f, 0.84f, 5.5f, new Color(104, 100, 130, 255));
                Across(i + 2, -0.84f, 0.84f, 2f, new Color(150, 34, 56, 255));
                if (k == 6) continue;
                var on = Vector2.Normalize(body[i] - body[i + 2]);
                var aside = new Vector2(-on.Y, on.X);
                float half = HalfAcross(i / (float)(body.Length - 1)) * larger;
                foreach (int side in new[] { -1, 1 })
                    for (int j = 0; j <= 16; j++)
                    {
                        float t = j / 16f;
                        Blot(On(body[i + 1]) + (aside * side * (half * 0.95f + 21f * t) - on * 13f * t * t) * texel, 5.4f * (1f - t) + 0.7f, t < 0.25f ? new Color(122, 86, 30, 255) : new Color(214, 166, 62, 255));
                    }
            }
        }
        var ahead = Vector2.Normalize(body[0] - body[1]);
        var beside = new Vector2(-ahead.Y, ahead.X);
        if (close)
        {
            // The gold helm: a plate over the brow, a crest to each side swept back from it, and the collar's points
            for (int j = 0; j <= 10; j++) Blot(On(body[2]) - ahead * j * 1.1f * texel, 6.5f - 0.25f * j, new Color(226, 180, 70, 255));
            foreach (int side in new[] { -1, 1 })
                for (int part = 0; part < 2; part++)
                    for (int j = 0; j <= 18; j++)
                    {
                        float t = j / 18f;
                        var root = part == 0 ? On(body[3]) + beside * side * 7f * texel : On(body[9]) + beside * side * 9f * texel;
                        Blot(root + (beside * side * (part == 0 ? 15f : 11f) * t - ahead * (part == 0 ? 17f : 15f) * t * t) * texel, 5.2f * (1f - t) + 0.8f, t < 0.3f ? new Color(168, 122, 42, 255) : new Color(226, 180, 70, 255));
                    }
        }
        foreach (int side in new[] { -1, 1 })
        {
            var at = On(body[0]) + (ahead * 2f + beside * side * 4.5f) * larger * texel;
            Raylib.DrawTexturePro(sheet, DistortionArt.Eye, new Rectangle(MathF.Round(at.X / texel) * texel, MathF.Round(at.Y / texel) * texel, 3f * MathF.Round(larger) * texel, 3f * MathF.Round(larger) * texel), Vector2.Zero, 0f, Color.White);
        }
    }

    // What floats, climbs and shines about the player, in the scene and behind whatever stands before it
    private void DrawVoidPieces(Map map, Camera3D camera, LightRig rig, float px, float pz)
    {
        voidPieces.Clear();
        if (!map.IsVoid || NoVoidLife) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = Brightness(rig);
        // (on a step that turns the footing the player is on no tile: what is about the floor they leave goes with it)
        if (walls is { Turned: true } && map.Gravity!.At(px, pz) == null && px >= map.FloorWidth) return;
        Distortion.Pieces(map, px, pz, Life.Now, vs, (x, z) => Relief.At(map, x, z), voidPieces);
        var sheet = SceneTextures.Distortion;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        foreach (var piece in voidPieces)
        {
            var p = walls is { Turned: true } ? piece with { At = walls.PlaceBeside(piece.At, new Vector3(px, 0f, pz)) } : piece;
            DrawUpright(sheet, p.Piece, SnapToTexel(p.At.X), p.At.Z, p.At.Y, p.Piece.Width * p.Size / 32f, p.Piece.Height * p.Size / 32f * vs, p.Lit ? Dimmed(p.Tint, 0.25f + 0.75f * lit) : p.Tint, camera, pitchDeg);
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }
}
