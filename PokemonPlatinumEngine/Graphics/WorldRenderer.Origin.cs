using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What moves about the Hall of Origin (style guide, "The Hall of Origin"): the wheel of stars it hangs before and the clouds its
/// stair climbs out of, the glass of its floor and the light that runs in the gold, the eighteen plates that go round it, the halo at
/// its head, and the lights that climb the stair. All of it a function of the field's clock and of the place, and the picture's alone.
/// </summary>
public sealed partial class WorldRenderer
{
    private Shader starProgram;

    private void PaintOriginSky(Camera3D camera, int w, int h)
    {
        if (starProgram.Id == 0) starProgram = Gpu.ShaderFrom(SummitSky.Vertex, OriginSky.Fragment, "summit");
        float z = camera.Target.Z, risen = OriginSky.Risen(z), time = (float)(Life.Now % 21600.0);
        // The wheel stands still behind everything; it comes down into the picture as the stair is climbed
        var heart = new Vector2(w * 0.5f - (camera.Target.X - Summit.AxisX) * 5f, h * (0.27f - 0.16f * (1f - risen)));
        var at = new Vector2(camera.Target.X, camera.Target.Z * 0.8f - camera.Target.Y * 0.6f) * GroundBaker.ArtTile;
        void F(string name, float v) => Raylib.SetShaderValue(starProgram, FieldShaders.Location(starProgram, name), v, ShaderUniformDataType.Float);
        void V2(string name, Vector2 v) => Raylib.SetShaderValue(starProgram, FieldShaders.Location(starProgram, name), v, ShaderUniformDataType.Vec2);
        var noise = SceneTextures.SummitNoise;
        Raylib.BeginTextureMode(cloudSea);
        Raylib.ClearBackground(Color.Black);
        V2("size", new Vector2(w, h)); V2("scroll", new Vector2(MathF.Floor(at.X), MathF.Floor(at.Y))); V2("heart", new Vector2(MathF.Floor(heart.X), MathF.Floor(heart.Y)));
        F("time", time); F("bright", 0.9f + 0.05f * MathF.Sin(time * 0.5f)); F("still", Core.Accessibility.ReduceMotion ? 0f : 1f);
        Raylib.BeginShaderMode(starProgram);
        Raylib.DrawTexturePro(noise, new Rectangle(0, 0, noise.Width, noise.Height), new Rectangle(0, 0, w, h), Vector2.Zero, 0f, Color.White);
        Raylib.EndShaderMode();
        // The dawn's clouds about the foot of the stair: two layers of them, gone by the time the floor is come to
        foreach (var (moves, off, thin) in new[] { (0.42f, 0f, 0.02f), (0.7f, 611f, 0.07f) })
            if (risen < 0.96f)
                CloudLayer(w, h, 1f, new Vector2(MathF.Floor(at.X * moves) + off, MathF.Floor(at.Y * moves) + off * 0.4f), OriginSky.Clouds, time, 0f, 0f, heart, thin - 0.16f + 0.75f * risen);
        Raylib.EndTextureMode();
    }

    // How much of the hall is awake: whether its master stands in it, eased as they come and go
    private (Map? Map, double At, float Is) awake;
    private float Awake(Map map)
    {
        float want = 0f;
        foreach (var npc in map.NPCs)
            if (npc is { IsPokemon: true, Species: { } who } && who.StartsWith("Arceus", StringComparison.Ordinal)) want = 1f;
        double now = Life.Now;
        float step = awake.Map == map && now >= awake.At ? (float)Math.Min(1.0, (now - awake.At) / 2.2) : 1f;
        awake = (map, now, Math.Clamp(want, awake.Is - step, awake.Is + step));
        return awake.Is;
    }

    // ------------------------------------------------------------------ on the floor

    private void DrawOriginFlat(Map map, Summit plan, Camera3D camera)
    {
        float pitchDeg = MapScene.PitchOf(map);
        double now = Life.Now;
        var player = actors.Count > 0 ? actors[0].Feet : camera.Target;
        float waking = 0.8f + 0.35f * Awake(map);
        Rlgl.DisableDepthMask();
        void Corner(float x, float z, float y, float u, float v, Color c)
        {
            Rlgl.Color4ub(c.R, c.G, c.B, c.A);
            Rlgl.TexCoord2f(u, v);
            Rlgl.Vertex3f(MathF.Abs(y - StraightGround) > 0.01f ? Straighten(camera, pitchDeg, x, y, z) : x, y, z);
        }
        void Lay(Texture2D sheet, bool[] tiles, Func<float, float, byte> strength)
        {
            for (int tz = Math.Max(OriginArt.LaidZ, (int)camera.Target.Z - 15); tz < Math.Min(OriginArt.LaidZ + OriginArt.LaidDeep, (int)camera.Target.Z + 13); tz++)
                for (int tx = OriginArt.LaidX; tx < OriginArt.LaidX + OriginArt.LaidWide; tx++)
                {
                    if (!tiles[(tz - OriginArt.LaidZ) * OriginArt.LaidWide + tx - OriginArt.LaidX] || map.GetGroundTile(tx, tz) == TileType.Void) continue;
                    var (nw, ne, sw, se) = Relief.Corners(map, tx, tz);
                    const float over = 0.01f;
                    float u0 = (tx - OriginArt.LaidX) / (float)OriginArt.LaidWide, u1 = (tx + 1 - OriginArt.LaidX) / (float)OriginArt.LaidWide;
                    float v0 = (tz - OriginArt.LaidZ) / (float)OriginArt.LaidDeep, v1 = (tz + 1 - OriginArt.LaidZ) / (float)OriginArt.LaidDeep;
                    Color At(float x, float z) => new((byte)255, (byte)255, (byte)255, strength(x, z));
                    Rlgl.CheckRenderBatchLimit(4);
                    Rlgl.SetTexture(sheet.Id);
                    Rlgl.Begin(DrawMode.Quads);
                    Corner(tx, tz + 1, sw + over, u0, v1, At(tx, tz + 1));
                    Corner(tx + 1, tz + 1, se + over, u1, v1, At(tx + 1, tz + 1));
                    Corner(tx + 1, tz, ne + over, u1, v0, At(tx + 1, tz));
                    Corner(tx, tz, nw + over, u0, v0, At(tx, tz));
                    Rlgl.End();
                }
            Rlgl.SetTexture(0);
        }
        // How near whoever walks there is: the floor answers them
        float Near(float x, float z)
        {
            float dx = x - player.X, dz = z - player.Z;
            return MathF.Exp(-(dx * dx + dz * dz) * 0.5f);
        }
        Lay(SceneTextures.OriginGlass(plan), TilesOf(plan, "glass", () => OriginArt.Glass(plan)), (x, z) => (byte)(Math.Clamp(0.82f + 0.6f * Near(x, z), 0f, 1f) * 255f));
        var glow = SceneTextures.OriginGlow(plan);
        var shines = TilesOf(plan, "light", () => OriginArt.Glow(plan));
        foreach (bool added in new[] { false, true })
        {
            if (added) Raylib.BeginBlendMode(BlendMode.Additive);
            Lay(glow, shines, (x, z) =>
            {
                float dx = x - Summit.AxisX, dz = z - Summit.HallZ;
                float lit = OriginSky.Pulse(MathF.Sqrt(dx * dx + dz * dz), now) * waking + 0.9f * Near(x, z);
                return (byte)(Math.Clamp(lit * (added ? 0.42f : 0.7f), 0f, 1f) * 255f);
            });
            if (added) Raylib.EndBlendMode();
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    // ------------------------------------------------------------------ in the air

    private readonly List<(Vector3 At, Texture2D Sheet, Rectangle Source, Vector2 Size, Color Tint, bool Adds, bool Over)> hung = new();

    private void DrawOriginAir(Map map, Camera3D camera)
    {
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), high = Relief.At(map, Summit.AxisX, Summit.HallZ), waking = Awake(map);
        float still = Core.Accessibility.ReduceMotion ? 0.25f : 1f;
        double now = Life.Now;
        const float texel = KitBuilder.Texel;
        var (sheet, other) = (SceneTextures.OriginThings, SceneTextures.SummitThings);
        hung.Clear();
        static Color Faint(Color c, float a) => c with { A = (byte)(Math.Clamp(a, 0f, 1f) * 255f) };
        void Put(float x, float y, float z, SummitPiece p, Color tint, bool adds = false, float size = 1f, Texture2D? from = null, bool over = false) =>
            hung.Add((new Vector3(x, y, z), from ?? sheet, p.Source, new Vector2(p.Wide, p.High) * size, tint, adds, over));
        // (a soft light laid about a point, over whatever it shines on)
        void Shine(float x, float y, float z, Color hue, float a, float size) => Put(x, y - SummitArt.Soft.High * size * vs / 2f, z, SummitArt.Soft, Faint(hue, a), adds: true, size, other, over: true);
        float Level(float z) => z <= Summit.StairTop ? high : z >= Summit.StairFoot + 1 ? Relief.At(map, Summit.AxisX, Summit.LandingZ) : Relief.At(map, Summit.AxisX, z);

        // The eighteen plates, each in its type's colour, going round the hall one behind another; they rise over the head of the stair,
        // so that none ever passes before whoever climbs it
        for (int k = 0; k < OriginArt.Plates; k++)
        {
            double turn = (k / (double)OriginArt.Plates + now * still / (64.0 - 26.0 * waking)) % 1.0;
            float a = (float)(turn * Math.Tau), x = Summit.AxisX + MathF.Sin(a) * 8.15f, z = Summit.HallZ - MathF.Cos(a) * 7.7f;
            float gate = z > 34f ? Math.Clamp(1f - (MathF.Abs(x - Summit.AxisX) - 2.2f) / 2.6f, 0f, 1f) : 0f;
            float y = high + 0.55f + 0.16f * MathF.Sin(a * 3f + (float)(now % 628.0)) + gate * gate * (3f - 2f * gate) * 4.6f;
            int frame = Math.Clamp((int)MathF.Round((1f - MathF.Abs(MathF.Cos(a))) * 1.25f * (OriginArt.PlateFrames - 1)), 0, OriginArt.PlateFrames - 1);
            var hue = OriginArt.Hue(k);
            Put(x, y, z, OriginArt.Plate(frame), hue);
            if (frame < 2) Put(x, y + 2f * texel * vs, z + 0.01f, SummitArt.Sign(k % SummitArt.Signs), Faint(Color.White, frame == 0 ? 0.95f : 0.55f), from: other);
            Shine(x, y + 0.65f * vs, z + 0.02f, hue, 0.34f + 0.14f * waking, 1.15f);
        }

        // The halo behind whoever the hall is raised to, and the light it stands in
        {
            const float middle = 2.55f;
            float z = 26.58f, wide = OriginArt.HaloWide * texel, y = high + middle * vs - wide * vs / 2f + 0.06f * MathF.Sin((float)(now % 628.0) * 0.9f);
            int frame = (int)(now * still * (1.6 + 2.4 * waking) % OriginArt.HaloFrames);
            var tint = Mixed(new Color(188, 168, 200, 255), Color.White, 0.45f + 0.55f * waking);
            hung.Add((new Vector3(Summit.AxisX, y, z), SceneTextures.OriginHalo, new Rectangle(frame * OriginArt.HaloWide, 0, OriginArt.HaloWide, OriginArt.HaloWide), new Vector2(wide, wide), tint, false, false));
            hung.Add((new Vector3(Summit.AxisX, y, z + 0.01f), SceneTextures.OriginHalo, new Rectangle(frame * OriginArt.HaloWide, 0, OriginArt.HaloWide, OriginArt.HaloWide), new Vector2(wide, wide),
                Faint(OriginArt.Light, 0.06f + 0.16f * waking + 0.05f * MathF.Sin((float)(now % 628.0) * 1.7f)), true, false));
            Put(Summit.AxisX, high - 0.2f, z - 0.4f, OriginArt.Beam, Faint(OriginArt.Light, 0.05f + 0.13f * waking), adds: true, size: 2.1f);
            Shine(Summit.AxisX, high + middle * vs * 0.8f, z - 0.3f, OriginArt.Light, 0.07f + 0.1f * waking, 5.2f);
        }
        // A beam out of each gem of the floor while the hall is awake
        if (waking > 0f)
            for (int k = 0; k < OriginArt.Plates; k++)
            {
                float a = (k + 0.5f) / OriginArt.Plates * MathF.Tau - MathF.PI, x = Summit.AxisX + MathF.Sin(a) * 6.3f, z = Summit.HallZ - MathF.Cos(a) * 6.3f;
                float beat = 0.5f + 0.5f * MathF.Sin((float)(now % 628.0) * 1.3f - k * MathF.Tau / 6f);
                if (MathF.Abs(x - Summit.AxisX) < 1.7f && z > Summit.HallZ) continue;
                Put(x, high, z, OriginArt.Beam, Faint(OriginArt.Hue(k), waking * (0.16f + 0.26f * beat)), adds: true, size: 0.62f);
            }
        // A star over every pillar
        for (int k = 0; k < OriginArt.Pillars.Length; k++)
        {
            var (x, z, level, rows) = OriginArt.Pillars[k];
            float y = Level(level) - 0.55f + (rows + 23f + 9f + 2f * MathF.Sin((float)(now % 628.0) * 1.1f + k)) * texel * vs, beat = 0.75f + 0.25f * MathF.Sin((float)(now % 628.0) * 2.1f + k * 1.7f);
            Put(x, y, z + 0.02f, OriginArt.Star, Mixed(OriginArt.Light, Color.White, 0.5f * beat));
            Shine(x, y + OriginArt.Star.High * vs / 2f, z + 0.04f, OriginArt.Light, 0.5f * beat, 1.5f);
        }
        // Lights that climb the two rails of the stair, and the ring at its foot
        for (int k = 0; k < 14; k++)
        {
            float t = (float)((now * 0.11 * still + k / 14.0) % 1.0), z = Summit.StairFoot + 1f - t * (Summit.StairFoot + 1f - Summit.StairTop), x = Summit.AxisX + (k % 2 == 0 ? -1.41f : 1.41f);
            float ends = MathF.Min(1f, MathF.Min(t, 1f - t) * 8f);
            Put(x, Level(z) + 0.1f, z, OriginArt.Spark, Faint(Mixed(OriginArt.Light, Color.White, 0.5f), ends));
            Shine(x, Level(z) + 0.2f, z + 0.01f, OriginArt.Light, 0.55f * ends, 0.85f);
        }
        {
            float foot = Level(Summit.LandingZ);
            Put(Summit.AxisX, foot, OriginArt.RingZ - 0.1f, OriginArt.Beam, Faint(OriginArt.Light, 0.2f + 0.06f * MathF.Sin((float)(now % 628.0) * 1.4f)), adds: true, size: 1.15f);
        }
        // Gold dust that rises through the whole of it
        for (int i = 0; i < (Core.Accessibility.ReduceMotion ? 20 : 74); i++)
        {
            float a = Hashed(i, 31), b = Hashed(i, 32), d = Hashed(i, 34);
            const float wide = 26f, deep = 20f;
            float x = Kept(a * wide + 0.5f * MathF.Sin((float)(now % 628.0) * 0.4f + i), camera.Target.X, wide), z = Kept(b * deep, camera.Target.Z, deep);
            float share = (float)((now * (0.07 + 0.08 * d) + Hashed(i, 33)) % 1.0), y = Level(Math.Clamp(z, 30f, 52f)) - 1.5f + share * 8f;
            float seen = MathF.Min(1f, MathF.Min(share, 1f - share) * 6f) * (0.45f + 0.55f * MathF.Sin((float)(now * (1.5 + d * 2.5) % 62.83) + a * 40f));
            var hue = i % 4 == 0 ? OriginArt.Hue(i) : OriginArt.Light;
            Put(x, y, z, i % 6 == 0 ? OriginArt.Spark : SummitArt.Mote, Faint(Mixed(hue, Color.White, 0.35f), seen), adds: i % 6 != 0, from: i % 6 == 0 ? sheet : other);
        }

        Rlgl.DisableDepthMask();
        DrawHung(camera, pitchDeg, vs);
        Rlgl.EnableDepthMask();

        static float Kept(float at, float middle, float span) => middle + ((at - middle) % span + span * 1.5f) % span - span / 2f;
    }

    // Whatever hangs in the air of a high place, from the far to the near, the light of it added and a soft light over everything
    private void DrawHung(Camera3D camera, float pitchDeg, float vs)
    {
        hung.Sort((p, q) => p.At.Z.CompareTo(q.At.Z));
        bool adding = false, over = false;
        foreach (var (at, from, source, size, tint, adds, laid) in hung)
        {
            if (tint.A == 0 || MathF.Abs(at.X - camera.Target.X) > 17f || at.Z < camera.Target.Z - 20f || at.Z > camera.Target.Z + 16f) continue;
            if (adds != adding)
            {
                if (adds) Raylib.BeginBlendMode(BlendMode.Additive); else Raylib.EndBlendMode();
                adding = adds;
            }
            if (over != laid)
            {
                Rlgl.DrawRenderBatchActive();
                over = laid;
                if (over) Rlgl.DisableDepthTest(); else Rlgl.EnableDepthTest();
            }
            DrawUpright(from, source, laid ? at.X : SnapToTexel(at.X), at.Z, at.Y, size.X, size.Y * vs, tint, camera, pitchDeg);
        }
        if (adding) Raylib.EndBlendMode();
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthTest();
    }
}
