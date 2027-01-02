using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What moves on the high places of other regions (style guide, "High places"): the great bell swinging in its frame and the maple
/// leaves about it, with a rainbow on the clouds and feathers of light while Ho-Oh stands there; the wind over Sky Pillar, the stars
/// that fall past it, the light in the serpent of its floor and the coil of jade about the real one; the pennants over Mt. Silver's
/// path, the camp fire at its head, the snow the wind takes off the ridge and the lights of the north. All of it a function of the
/// field's clock and of the place, and the picture's alone.
/// </summary>
public sealed partial class WorldRenderer
{
    // How much of a high place answers the Pokémon it belongs to, eased as it comes and goes
    private (Map? Map, double At, float Is) lordly;
    private float LordHere(Map map, Summit plan)
    {
        float want = 0f;
        foreach (var npc in map.NPCs)
            if (npc is { IsPokemon: true, Species: { } who } && Summit.IsLord(who)) want = 1f;
        double now = Life.Now;
        float step = lordly.Map == map && now >= lordly.At ? (float)Math.Min(1.0, (now - lordly.At) / 1.8) : 1f;
        lordly = (map, now, Math.Clamp(want, lordly.Is - step, lordly.Is + step));
        return lordly.Is;
    }

    private void PaintHighSky(Map map, Summit plan, Camera3D camera, float hour, int w, int h)
    {
        float lord = LordHere(map, plan), time = (float)(Life.Now % 21600.0), down = GroundBaker.ArtTile * MathF.Sin(MapScene.PitchOf(map) * MathF.PI / 180f);
        var clouds = HighSky.Clouds(SummitSky.ColoursAt(hour, SummitLook.Whole), hour, plan.Look);
        var at = new Vector2(camera.Target.X * GroundBaker.ArtTile, camera.Target.Z * down);
        // (the wind is never still over the pillar: its clouds run)
        float pace = plan.Look == SummitLook.Pillar ? 2.6f : 1f;
        float lift = plan.Look == SummitLook.Pillar ? 0.15f : plan.Look == SummitLook.Silver ? 0.03f : 0f;
        void Layer(float near, float moves, float up) => CloudLayer(w, h, near, new Vector2(MathF.Floor(at.X * moves + time * 2f * (pace - 1f)), MathF.Floor(at.Y * moves)) + new Vector2(near * 611f, near * 233f),
            clouds, time * pace, 0f, 0f, Vector2.Zero, up);

        Raylib.BeginTextureMode(cloudSea);
        Raylib.ClearBackground(Color.Black);
        Layer(0f, FarMoves, lift);
        // (what is laid over the clouds leaves the picture whole: its alpha is the clear's alone)
        Rlgl.DrawRenderBatchActive();
        Rlgl.ColorMask(true, true, true, false);
        var tone = Vector3.Lerp(clouds.Lit, clouds.Mid, 0.35f);
        var tint = Bytes(tone, 1f);
        if (plan.Look == SummitLook.Silver)
            foreach (var (piece, x, z) in SilverPeaks)
            {
                float px = MathF.Floor(w / 2f + (x - camera.Target.X) * GroundBaker.ArtTile * (FarMoves + 0.06f)), pz = MathF.Floor(h / 2f + (z - camera.Target.Z) * down * (FarMoves + 0.06f));
                var src = SummitArt.Peaks[piece].Source;
                Raylib.DrawTextureRec(SceneTextures.SummitThings, src, new Vector2(px - src.Width / 2f, pz - src.Height), tint);
                // (each has cloud about its foot)
                foreach (var (puff, off) in new[] { (0, -44f), (2, 40f) })
                    Raylib.DrawTextureRec(SceneTextures.SummitThings, SummitArt.Puffs[puff].Source, new Vector2(px + off - SummitArt.Puffs[puff].W / 2f, pz - SummitArt.Puffs[puff].H * 0.62f), Bytes(Vector3.Lerp(clouds.Mid, clouds.Lit, 0.55f), 1f));
            }
        Layer(1f, NearMoves, lift + (plan.Look == SummitLook.Roof ? 0.03f : 0f));
        if (plan.Look == SummitLook.Roof)
        {
            // A bow on the clouds behind the tower: faint by day, a ghost of one by moonlight, whole while the bird that leaves it is here
            float dark = HighSky.Dark(hour), a = MathF.Max(0.46f * (1f - dark) + 0.2f * dark, 0.95f * lord);
            float px = w / 2f - (camera.Target.X - Summit.RoofX) * GroundBaker.ArtTile * 0.4f, pz = h / 2f + (13.5f - camera.Target.Z) * down * 0.22f;
            Raylib.DrawTexturePro(SceneTextures.Rainbow, new Rectangle(0, 0, HighSky.BowWide, HighSky.BowHigh), new Rectangle(MathF.Floor(px) - HighSky.BowWide / 2f, MathF.Floor(pz) - 158f, HighSky.BowWide, HighSky.BowHigh), Vector2.Zero, 0f,
                new Color((byte)255, (byte)255, (byte)255, (byte)(a * 255f)));
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.ColorMask(true, true, true, true);
        Raylib.EndTextureMode();
    }

    private static Color Bytes(Vector3 v, float a) => new((byte)(Math.Clamp(v.X, 0f, 1f) * 255f), (byte)(Math.Clamp(v.Y, 0f, 1f) * 255f), (byte)(Math.Clamp(v.Z, 0f, 1f) * 255f), (byte)(Math.Clamp(a, 0f, 1f) * 255f));

    // The other mountains of the range, out of the clouds about Mt. Silver
    private static readonly (int Piece, float X, float Z)[] SilverPeaks = { (0, 8f, 4f), (1, 52f, 0f), (2, 62f, 22f), (1, 2f, 26f), (0, 55f, 44f), (2, 6f, 52f), (1, 30f, -16f), (0, 12f, -18f), (2, 50f, -20f) };

    // ------------------------------------------------------------------ on the floor

    private void DrawHighFlat(Map map, Summit plan, Camera3D camera, LightRig rig)
    {
        if (plan.Look == SummitLook.Deep) DrawFalls(map, camera);
        if (plan.Look != SummitLook.Pillar) return;
        // The light in the serpent's scales runs from its head to its tail, and burns while the real one lies on it
        float pitchDeg = MapScene.PitchOf(map), lord = LordHere(map, plan), dim = 1f - Brightness(rig);
        double now = Life.Now;
        var glow = SceneTextures.PillarGlow(plan);
        var shines = TilesOf(plan, "jade", () => HighArt.PillarGlow(plan));
        Rlgl.DisableDepthMask();
        foreach (bool added in new[] { false, true })
        {
            float share = (added ? 0.16f + 0.6f * dim + 0.4f * lord : 0.45f) * (0.55f + 0.45f * lord + 0.3f * dim);
            if (added) Raylib.BeginBlendMode(BlendMode.Additive);
            for (int tz = HighArt.GlowZ; tz < HighArt.GlowZ + HighArt.GlowDeep; tz++)
                for (int tx = HighArt.GlowX; tx < HighArt.GlowX + HighArt.GlowWide; tx++)
                {
                    if (!shines[(tz - HighArt.GlowZ) * HighArt.GlowWide + tx - HighArt.GlowX] || map.GetGroundTile(tx, tz) == TileType.Void) continue;
                    float y = Relief.At(map, tx + 0.5f, tz + 0.5f) + 0.008f;
                    Color At(float x, float z)
                    {
                        float dx = x - HighArt.CoilX, dz = z - HighArt.CoilZ, r = MathF.Sqrt(dx * dx + dz * dz), a = MathF.Atan2(dx, -dz) / MathF.Tau;
                        float wave = MathF.Max(0f, MathF.Sin((float)(now * 0.9 % 628.0) - r * 1.9f - a * MathF.Tau));
                        return new Color((byte)255, (byte)255, (byte)255, (byte)(Math.Clamp((0.4f + 0.75f * wave * wave) * share, 0f, 1f) * 255f));
                    }
                    float u0 = (tx - HighArt.GlowX) / (float)HighArt.GlowWide, u1 = (tx + 1 - HighArt.GlowX) / (float)HighArt.GlowWide, v0 = (tz - HighArt.GlowZ) / (float)HighArt.GlowDeep, v1 = (tz + 1 - HighArt.GlowZ) / (float)HighArt.GlowDeep;
                    void Corner(float x, float z, float u, float v)
                    {
                        var c = At(x, z);
                        Rlgl.Color4ub(c.R, c.G, c.B, c.A);
                        Rlgl.TexCoord2f(u, v);
                        Rlgl.Vertex3f(MathF.Abs(y - StraightGround) > 0.01f ? Straighten(camera, pitchDeg, x, y, z) : x, y, z);
                    }
                    Rlgl.CheckRenderBatchLimit(4);
                    Rlgl.SetTexture(glow.Id);
                    Rlgl.Begin(DrawMode.Quads);
                    Corner(tx, tz + 1, u0, v1);
                    Corner(tx + 1, tz + 1, u1, v1);
                    Corner(tx + 1, tz, u1, v0);
                    Corner(tx, tz, u0, v0);
                    Rlgl.End();
                }
            Rlgl.SetTexture(0);
            if (added) Raylib.EndBlendMode();
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    // ------------------------------------------------------------------ in the air

    private void DrawHighAir(Map map, Summit plan, Camera3D camera, LightRig rig)
    {
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map);
        var air = Vector3.Clamp(rig.Light.SunColor * 0.66f + rig.Light.SkyAmbient * 0.9f, new Vector3(0.2f), Vector3.One);
        hung.Clear();
        switch (plan.Look)
        {
            case SummitLook.Roof: OverTheRoof(map, camera, air, vs, LordHere(map, plan)); break;
            case SummitLook.Pillar: OverThePillar(map, camera, air, vs, LordHere(map, plan)); break;
            case SummitLook.Deep: OverTheLake(map, plan, camera, vs, LordHere(map, plan)); break;
            default: OverSilver(map, camera, air, vs); break;
        }
        if (plan.Look != SummitLook.Deep) Wisps(map, plan, camera, vs);
        Rlgl.DisableDepthMask();
        DrawHung(camera, pitchDeg, vs);
        Rlgl.EnableDepthMask();
    }

    private void HangUp(float x, float y, float z, Texture2D sheet, SummitPiece p, Color tint, bool adds = false, float size = 1f, bool over = false, bool turned = false)
    {
        var src = p.Source;
        if (turned) src = new Rectangle(src.X + src.Width, src.Y, -src.Width, src.Height);
        hung.Add((new Vector3(x, y, z), sheet, src, new Vector2(p.Wide, p.High) * size, tint, adds, over));
    }

    // (a soft light laid about a point, over whatever it shines on)
    private void Shine(float x, float y, float z, Color hue, float a, float size, float vs) =>
        HangUp(x, y - SummitArt.Soft.High * size * vs / 2f, z, SceneTextures.SummitThings, SummitArt.Soft, Alpha(hue, a), adds: true, size, over: true);

    private static Color Alpha(Color c, float a) => c with { A = (byte)(Math.Clamp(a, 0f, 1f) * 255f) };
    private static float Round(float at, float middle, float span) => middle + ((at - middle) % span + span * 1.5f) % span - span / 2f;
    private static float Stir => Core.Accessibility.ReduceMotion ? 0f : 1f;

    private void OverTheRoof(Map map, Camera3D camera, Vector3 air, float vs, float lord)
    {
        const float mx = Summit.RoofX, mz = Summit.RoofZ, texel = KitBuilder.Texel;
        double now = Life.Now;
        float floor = Relief.At(map, mx, mz + 2f), dark = HighSky.Dark(hourOfSummit);
        var sheet = SceneTextures.PagodaThings;
        var lit = Bytes(air, 1f);

        // The great bell in its frame: it swings by itself in the wind, and hums with light while the bird is here. Whoever goes behind
        // it is seen through it
        float foot = mz + 0.35f, seen = 1f;
        if (actors.Count > 0)
        {
            var who = actors[0].Feet;
            float behind = Math.Clamp((foot - 0.1f - who.Z) * 3f, 0f, 1f) * Math.Clamp((2.6f - MathF.Abs(who.X - mx)) * 2f, 0f, 1f) * Math.Clamp((who.Z - foot + 5.5f) * 2f, 0f, 1f);
            seen = 1f - 0.62f * MathF.Max(behind, lord);
        }
        HangUp(mx, floor, foot, sheet, PagodaArt.Frame, lit with { A = (byte)(seen * 255f) });
        float swing = Stir * (1.2f + 2.2f * lord) * MathF.Sin((float)(now % 628.0) * 1.5f);
        HangUp(mx + MathF.Round(swing) * texel, floor + 17f * texel * vs, foot + 0.02f, sheet, PagodaArt.Bell, lit with { A = (byte)(seen * 255f) });
        float hum = 0.5f + 0.5f * MathF.Sin((float)(now % 628.0) * 1.5f);
        Shine(mx - 0.1f, floor + 48f * texel * vs, foot + 0.05f, PagodaArt.Gold.Light, (0.1f + 0.14f * dark) * (0.7f + 0.3f * hum) * seen * (1f - lord), 2.6f, vs);

        // Lanterns at the corners of the floor and beside the stair, lit when it is dark, rocking
        foreach (var (x, z, k) in new[] { (-4.3f, -4.35f, 0), (4.3f, -4.35f, 1), (-4.3f, 4.3f, 2), (4.3f, 4.3f, 3), (-1.05f, 4.33f, 4), (1.05f, 4.33f, 5) })
        {
            float rock = MathF.Round(Stir * 1.2f * MathF.Sin((float)(now % 628.0) * 1.9f + k * 2f)) * texel, y = floor + (z > 0f ? 16f : 19f) * texel * vs;
            var glow = Vector3.Lerp(air, Vector3.One, 0.35f + 0.65f * dark);
            HangUp(mx + x + rock, y, mz + z + 0.14f, sheet, PagodaArt.Lantern, Bytes(glow, 1f));
            if (dark > 0f) Shine(mx + x, y + 12f * texel * vs, mz + z + 0.2f, new Color(255, 158, 84, 255), dark * (0.5f + 0.08f * MathF.Sin((float)(now % 628.0) * 5f + k)), 2.1f, vs);
        }
        // Wind bells under the corners' eaves
        for (int k = 0; k < 4; k++)
        {
            float ex = k % 2 == 0 ? -1f : 1f, ez = k < 2 ? -1f : 1f, x = mx + ex * (Summit.RoofCorner - 0.25f), z = mz + ez * (Summit.RoofCorner - 0.25f);
            HangUp(x + MathF.Round(Stir * 1.6f * MathF.Sin((float)(now % 628.0) * 3.1f + k)) * texel, Relief.At(map, x - ex * 0.5f, z - ez * 0.5f) - 20f * texel * vs, z + 0.1f, sheet, PagodaArt.Chime, lit);
        }

        // Leaves of the city's maples, carried up the tower and over it
        int leaves = Core.Accessibility.ReduceMotion ? 10 : 46;
        for (int i = 0; i < leaves; i++)
        {
            float a = Hashed(i, 41), b = Hashed(i, 42), c = Hashed(i, 43), d = Hashed(i, 44);
            const float wide = 28f, deep = 22f;
            double t = now * (0.8 + 0.7 * d);
            float x = Round(a * wide + (float)(t * 1.5 % wide) + 0.6f * MathF.Sin((float)(t * 1.3 % 62.83) + i), camera.Target.X, wide), z = Round(b * deep + (float)(t * 0.5 % deep), camera.Target.Z, deep);
            float share = (float)((t * 0.06 + c) % 1.0), y = floor + 3.4f - 6.5f * share + 0.5f * MathF.Sin((float)(t * 2.1 % 62.83) + i * 2f);
            float faint = MathF.Min(1f, MathF.Min(share, 1f - share) * 9f);
            HangUp(x, y, z, sheet, PagodaArt.Leaf(i % PagodaArt.LeafKinds, (int)((t * 4.0 + i) % PagodaArt.LeafFrames)), lit with { A = (byte)(faint * 255f) });
        }
        if (lord <= 0f) return;
        // Feathers of light of every colour that rise about it, and sparks of its fire
        for (int i = 0; i < 40; i++)
        {
            float a = Hashed(i, 51), b = Hashed(i, 52), d = Hashed(i, 53);
            float share = (float)((now * (0.1 + 0.1 * d) + b) % 1.0), turn = a * MathF.Tau + (float)(now * 0.5 % 628.0) * (i % 2 == 0 ? 1f : -1f), r = 1.4f + 5.2f * share;
            float x = mx + MathF.Sin(turn) * r, z = mz + 1f + MathF.Cos(turn) * r * 0.8f, y = floor + 0.3f + share * 5.4f, faint = lord * MathF.Min(1f, MathF.Min(share, 1f - share) * 5f);
            var hue = PagodaArt.Rainbow[i % 14];
            if (i % 2 == 0)
            {
                HangUp(x, y, z, sheet, PagodaArt.Feather((int)((now * 3.0 + i) % PagodaArt.FeatherFrames)), Alpha(Mixed(hue, Color.White, 0.3f), faint));
                Shine(x, y + 0.5f, z + 0.01f, hue, 0.22f * faint, 0.9f, vs);
            }
            else HangUp(x, y, z, SceneTextures.SummitThings, i % 4 == 1 ? SummitArt.Glint : SummitArt.Mote, Alpha(new Color(255, 214, 120, 255), faint), adds: true);
        }
        Shine(mx, floor + 2.2f, mz + 0.6f, new Color(255, 168, 74, 255), (0.1f + 0.2f * dark) * lord * (0.9f + 0.1f * hum), 8.5f, vs);
    }

    private void OverThePillar(Map map, Camera3D camera, Vector3 air, float vs, float lord)
    {
        double now = Life.Now;
        float floor = Relief.At(map, Summit.PillarX, 7f), dark = HighSky.Dark(hourOfSummit);
        var sheet = SceneTextures.HighThings;
        // The wind goes over it in long strokes
        int gusts = Core.Accessibility.ReduceMotion ? 0 : 15;
        for (int i = 0; i < gusts; i++)
        {
            float a = Hashed(i, 61), b = Hashed(i, 62), d = Hashed(i, 63);
            const float wide = 44f, deep = 20f;
            float x = Round(a * wide + (float)(now * (9.0 + 7.0 * d) % wide), camera.Target.X, wide), z = Round(b * deep, camera.Target.Z, deep), y = floor + 0.4f + 3.4f * d;
            HangUp(x, y, z, sheet, HighArt.Gust, Alpha(Bytes(Vector3.Lerp(air, Vector3.One, 0.6f), 1f), (0.3f + 0.3f * d) * (1f - 0.5f * dark)), size: 0.8f + 0.9f * b);
        }
        // Stars that fall past it, more of them by night: it is what the serpent feeds on
        for (int k = 0; k < 3; k++)
        {
            double every = (dark > 0.5f ? 3.1 : 7.3) + k * 1.7, turn = now / every + k * 0.37;
            int n = (int)(Math.Floor(turn) % 100000);
            float s = (float)(turn - Math.Floor(turn)) * (float)every;
            if (s > 0.85f || Core.Accessibility.ReduceMotion) continue;
            float go = s / 0.85f, x = camera.Target.X + 11f - 18f * Hashed(n, 64 + k) - go * 8f, z = camera.Target.Z - 7f + 5f * Hashed(n, 67 + k) + go * 1f, y = floor + 2.4f - go * 3.6f;
            HangUp(x, y, z, sheet, HighArt.Meteor, Alpha(new Color(206, 236, 255, 255), (0.35f + 0.6f * dark) * MathF.Sin(MathF.PI * MathF.Min(1f, go * 1.1f + 0.05f))), adds: true, size: 1.1f);
        }
        // Glints in the thin air
        for (int i = 0; i < (Core.Accessibility.ReduceMotion ? 10 : 34); i++)
        {
            float a = Hashed(i, 71), b = Hashed(i, 72), d = Hashed(i, 73), c = Hashed(i, 74);
            const float wide = 26f, deep = 20f;
            float x = Round(a * wide + (float)(now * (2.0 + 2.0 * d) % wide), camera.Target.X, wide), z = Round(b * deep, camera.Target.Z, deep), share = (float)((now * 0.11 + c) % 1.0);
            HangUp(x, floor + 3.6f - 4.4f * share, z, SceneTextures.SummitThings, i % 5 == 0 ? SummitArt.Glint : SummitArt.Mote,
                Alpha(Mixed(HighArt.JadeGlow, Color.White, 0.55f), MathF.Min(1f, MathF.Min(share, 1f - share) * 6f) * (0.4f + 0.4f * MathF.Sin((float)(now * (1.0 + d) % 62.83) + i))), adds: dark > 0.3f);
        }
        // The jewels in the two serpents' brows
        foreach (float x in new[] { 13.35f, 15.65f }) Shine(x, floor + 1.45f * vs, 10.8f, HighArt.JadeGlow, 0.08f + 0.3f * dark + 0.12f * lord, 0.8f, vs);
        if (lord <= 0f) return;
        // While the serpent of the sky is here the wind winds up about it: two coils of jade light
        for (int arm = 0; arm < 2; arm++)
            for (int i = 0; i < 56; i++)
            {
                float t = i / 56f, turn = (float)((now * 0.34 * (0.4 + 0.6 * Stir)) % 1.0) * MathF.Tau + arm * MathF.PI + t * MathF.Tau * 1.5f, r = 4.9f - 1.5f * t;
                float x = HighArt.CoilX + MathF.Sin(turn) * r, z = HighArt.CoilZ + 1.1f - MathF.Cos(turn) * r * 0.86f, y = floor + 0.1f + 6.2f * t, faint = lord * MathF.Sin(MathF.PI * MathF.Min(1f, t * 0.94f + 0.06f));
                HangUp(x, y, z, sheet, HighArt.Scale, Alpha(Mixed(HighArt.JadeGlow, Color.White, 0.25f + 0.3f * (i % 3) / 2f), 0.85f * faint), size: 1.25f - 0.5f * t);
                if (i % 9 == 0) Shine(x, y + 0.2f, z + 0.01f, HighArt.JadeGlow, (0.1f + 0.16f * dark) * faint, 1.3f, vs);
            }
        Shine(HighArt.CoilX, floor + 1.6f, HighArt.CoilZ + 0.6f, HighArt.JadeGlow, (0.06f + 0.2f * dark) * lord, 7f, vs);
    }

    // The colours the pennants come in
    private static readonly Color[] Bunting = { new(70, 128, 214, 255), new(238, 238, 244, 255), new(222, 66, 60, 255), new(84, 168, 96, 255), new(246, 198, 74, 255) };

    private void OverSilver(Map map, Camera3D camera, Vector3 air, float vs)
    {
        const float texel = KitBuilder.Texel;
        double now = Life.Now;
        float dark = HighSky.Dark(hourOfSummit);
        var sheet = SceneTextures.HighThings;
        var lit = Bytes(air, 1f);
        // The lights of the north behind the mountain's head, by night: three folds of them, each wandering
        if (dark > 0f)
            for (int fold = 0; fold < 3; fold++)
            {
                float z = 1.2f + 1.5f * fold, y = Relief.At(map, Summit.SilverX, 5f) - 1.5f + 1.7f * fold, drift = (float)(now * (0.10 + 0.05 * fold) % 8.0);
                for (int k = -3; k <= 3; k++)
                {
                    var hue = Mixed(new Color(64, 236, 176, 255), fold == 1 ? new Color(150, 96, 246, 255) : new Color(76, 176, 250, 255), 0.5f + 0.5f * MathF.Sin(k * 1.3f + fold * 2f + (float)(now % 628.0) * 0.2f));
                    HangUp(Summit.SilverX + k * 8f * 1.25f + (drift - 4f) * 1.25f, y, z, sheet, HighArt.Aurora, Alpha(hue, dark * (0.5f - 0.1f * fold) * (0.8f + 0.2f * MathF.Sin((float)(now % 628.0) * 0.5f + k + fold))), adds: true, size: 1.25f);
                }
            }
        // Pennants on a cord from pole to pole over the path
        foreach (float z in MapScene.SilverPoles)
        {
            if (MathF.Abs(z - camera.Target.Z) > 16f) continue;
            float head = Relief.At(map, 28.55f, z) + 55f * texel * vs;
            const int flags = 9;
            for (int i = 0; i <= 44; i++)
            {
                float u = i / 44f, sag = 4f * u * (1f - u), x = 28.6f + 3.8f * u, y = head - 0.42f * sag * vs + Stir * 0.03f * MathF.Sin((float)(now % 628.0) * 3f + u * 9f);
                HangUp(x, y, z + 0.01f, sheet, HighArt.Knot, lit);
            }
            for (int i = 0; i < flags; i++)
            {
                float u = (i + 0.5f) / flags, sag = 4f * u * (1f - u), x = 28.6f + 3.8f * u, y = head - 0.42f * sag * vs - 18f * texel * vs;
                int frame = (int)((now * 7.0 * Stir + i * 1.7 + z) % HighArt.PennantFrames);
                var hue = Bunting[(i + (int)z) % Bunting.Length];
                HangUp(x + 2f * texel, y, z + 0.02f, sheet, HighArt.Pennant(frame), new Color((byte)(hue.R * air.X), (byte)(hue.G * air.Y), (byte)(hue.B * air.Z), (byte)255));
            }
        }
        // The camp fire, its light on the snow, its sparks and its smoke
        {
            float x = HighArt.FireX, z = HighArt.FireZ + 0.14f, y = Relief.At(map, x, z), beat = 0.9f + 0.07f * MathF.Sin((float)(now % 628.0) * 11f) + 0.05f * MathF.Sin((float)(now % 628.0) * 17f);
            int frame = (int)(now * 11.0 * (0.3 + 0.7 * Stir) % HighArt.FlameFrames);
            HangUp(x, y + 5f * texel * vs, z, sheet, HighArt.Flame(frame), Color.White);
            Shine(x, y + 0.7f, z + 0.02f, new Color(255, 142, 58, 255), (0.34f + 0.3f * dark) * beat, 2.4f + 0.8f * dark, vs);
            Shine(x - 0.4f, y + 0.2f, z + 0.03f, new Color(255, 112, 44, 255), (0.1f + 0.3f * dark) * beat, 6.2f, vs);
            Shine(x + 1.5f, y + 0.5f, 12.15f, new Color(255, 190, 104, 255), 0.16f + 0.3f * dark, 1.5f, vs);
            for (int i = 0; i < (Core.Accessibility.ReduceMotion ? 3 : 14); i++)
            {
                float d = Hashed(i, 81), share = (float)((now * (0.45 + 0.4 * d) + Hashed(i, 82)) % 1.0);
                HangUp(x + (Hashed(i, 83) - 0.5f) * 0.5f + share * share * 1.9f + 0.1f * MathF.Sin((float)(now * 5.0 % 62.83) + i), y + 0.6f + share * 3.2f, z + 0.03f, SceneTextures.SummitThings, SummitArt.Mote, Alpha(Mixed(new Color(255, 96, 40, 255), new Color(255, 226, 130, 255), 1f - share), (1f - share) * 0.95f), adds: true);
            }
        }
        // Snow the wind lifts off the ridge, blown across it, and flakes of it everywhere
        int streams = Core.Accessibility.ReduceMotion ? 0 : 12;
        for (int i = 0; i < streams; i++)
        {
            float a = Hashed(i, 91), b = Hashed(i, 92), d = Hashed(i, 93);
            const float wide = 34f, deep = 22f;
            float x = Round(a * wide + (float)(now * (5.0 + 4.0 * d) % wide), camera.Target.X, wide), z = Round(b * deep, camera.Target.Z, deep), ends = MathF.Min(1f, MathF.Min(x - 20f, 41f - x) / 5f);
            if (ends <= 0f) continue;
            HangUp(x, Relief.At(map, Math.Clamp(x, 26f, 35f), Math.Clamp(z, 3f, 39f)) + 0.15f + 0.5f * d, z, sheet, HighArt.Gust, Alpha(lit, 0.62f * ends), size: 1.1f + 0.6f * d);
        }
        for (int i = 0; i < (Core.Accessibility.ReduceMotion ? 26 : 120); i++)
        {
            float a = Hashed(i, 94), b = Hashed(i, 95), d = Hashed(i, 96), c = Hashed(i, 97);
            const float wide = 27f, deep = 22f;
            double t = now * (0.8 + 0.5 * d);
            float share = (float)((t * 0.16 + c) % 1.0);
            float x = Round(a * wide + (float)(t * 3.0 % wide), camera.Target.X, wide), z = Round(b * deep + (float)(t * 0.6 % deep), camera.Target.Z, deep);
            HangUp(x, camera.Target.Y + 4.6f - 7.5f * share, z, sheet, HighArt.Flake, Alpha(Bytes(Vector3.Lerp(air, Vector3.One, 0.45f), 1f), MathF.Min(1f, MathF.Min(share, 1f - share) * 8f) * (0.55f + 0.45f * d)), size: i % 7 == 0 ? 1.7f : i % 3 == 0 ? 1f : 0.67f);
        }
    }

    // Wisps of cloud that go by under the edge of it, and over the storeys and the flanks below
    private void Wisps(Map map, Summit plan, Camera3D camera, float vs)
    {
        var clouds = HighSky.Clouds(SummitSky.ColoursAt(hourOfSummit, SummitLook.Whole), hourOfSummit, plan.Look);
        var tone = Vector3.Lerp(clouds.Mid, clouds.Lit, 0.5f);
        var (x0, x1, z0, z1, under, deep) = plan.Look switch
        {
            SummitLook.Roof => (-3f, 34f, 20f, 34f, 6.2f, 7f),
            SummitLook.Pillar => (-4f, 33f, 4f, 30f, 2.2f, 3.4f),
            _ => (10f, 51f, 2f, 46f, 2.6f, 2.4f)
        };
        float top = plan.Look == SummitLook.Roof ? Relief.At(map, Summit.RoofX, 17f) : plan.Look == SummitLook.Pillar ? Relief.At(map, Summit.PillarX, 7f) : Relief.At(map, Summit.SilverX, 22f);
        double now = Life.Now * (plan.Look == SummitLook.Pillar ? 2.4 : 1.0);
        for (int i = 0; i < 18; i++)
        {
            float pace = 0.35f + 0.4f * Hashed(i, 101), span = x1 - x0, x = x0 + (float)((now * pace + Hashed(i, 102) * span) % span), z = z0 + (z1 - z0) * Hashed(i, 103);
            if (plan.Look == SummitLook.Silver && MathF.Abs(x - Summit.SilverX) < 6.5f) continue;
            float ends = MathF.Min(1f, MathF.Min(x - x0, x1 - x) / 5f);
            HangUp(x, top - under - deep * Hashed(i, 104), z, SceneTextures.SummitThings, SummitArt.Puffs[i % SummitArt.Puffs.Length], Bytes(tone, ends * 0.8f));
        }
    }
}
