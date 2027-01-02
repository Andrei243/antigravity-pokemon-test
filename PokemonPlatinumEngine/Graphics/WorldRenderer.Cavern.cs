using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Lugia's cavern drawn (style guide, "High places", "Lugia's cavern"): the lake it lies in, painted before the scene where the
/// summits have their clouds; the falls round the pool, behind everyone; and what hangs in the air over it all, the shaft of light, the
/// spray, drops that fall from the roof, and the feathers that come down while Lugia rests there. Every piece is a function of the
/// field's clock, and nothing of it is in the rules.
/// </summary>
public sealed partial class WorldRenderer
{
    private Shader lakeProgram;
    private (Map Map, Summit Plan, Camera3D Camera)? lakeOf;
    // The mirrored view of this frame's mirror pass, which the lake's program reads the mirror through as the field's water does
    private Matrix4x4 mirrorVP = Matrix4x4.Identity;

    private void DrawLake(Map map, Summit plan, Camera3D camera)
    {
        if (lakeProgram.Id == 0) lakeProgram = Gpu.ShaderFrom(SummitSky.Vertex, CavernArt.Lake, "summit");
        void F(string name, float v) => Raylib.SetShaderValue(lakeProgram, FieldShaders.Location(lakeProgram, name), v, ShaderUniformDataType.Float);
        void V2(string name, Vector2 v) => Raylib.SetShaderValue(lakeProgram, FieldShaders.Location(lakeProgram, name), v, ShaderUniformDataType.Vec2);
        void V3(string name, Vector3 v) => Raylib.SetShaderValue(lakeProgram, FieldShaders.Location(lakeProgram, name), v, ShaderUniformDataType.Vec3);
        void V4(string name, Vector4 v) => Raylib.SetShaderValue(lakeProgram, FieldShaders.Location(lakeProgram, name), v, ShaderUniformDataType.Vec4);

        float plane = LakeOf(map), tall = MathF.Tan(camera.FovY * MathF.PI / 360f);
        var ahead = Vector3.Normalize(camera.Target - camera.Position);
        var across = Vector3.Normalize(Vector3.Cross(ahead, camera.Up));
        V3("eye", camera.Position);
        V3("ahead", ahead);
        V3("across", across * tall * context.PartWidth / context.PartHeight);
        V3("up", Vector3.Cross(across, ahead) * tall);
        F("plane", plane);
        F("lean", (plane - StraightGround) * MathF.Sin(MapScene.PitchOf(map) * MathF.PI / 180f));
        F("time", (float)(Life.Now % 21600.0));
        F("lord", LordHere(map, plan));
        F("still", Core.Accessibility.ReduceMotion ? 0.25f : 1f);
        V3("heart", new Vector3(Summit.DeepX, Summit.DeepZ, CavernArt.FallsHalf));
        V2("extent", new Vector2(plan.Width, plan.Height));
        bool mirrors = Mirrored != null;
        var (sin, under) = Reflections.Straightening(MapScene.PitchOf(map), plane, StraightGround);
        V4("mirror", new Vector4(mirrors ? 1f : 0f, plane, sin, under));
        int at = FieldShaders.Location(lakeProgram, "mirrorVP");
        if (mirrors && at >= 0) Raylib.SetShaderValueMatrix(lakeProgram, at, mirrorVP);

        var noise = SceneTextures.SummitNoise;
        var shore = SceneTextures.CavernShore(plan);
        Raylib.BeginShaderMode(lakeProgram);
        Raylib.SetShaderValueTexture(lakeProgram, FieldShaders.Location(lakeProgram, "shore"), shore);
        if (mirrors) Raylib.SetShaderValueTexture(lakeProgram, FieldShaders.Location(lakeProgram, "mirrored"), context.Mirror.Texture);
        Raylib.DrawTexturePro(noise, new Rectangle(0, 0, noise.Width, noise.Height), new Rectangle(0, 0, context.PartWidth, context.PartHeight), Vector2.Zero, 0f, Color.White);
        Raylib.EndShaderMode();
    }

    private static float LakeOf(Map map) => Relief.At(map, Summit.DeepX, 18.5f);

    // The water that comes down all round the pool, in threads that fall a texel at a time, out of the dark at its head
    private void DrawFalls(Map map, Camera3D camera)
    {
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), plane = LakeOf(map), texel = KitBuilder.Texel;
        var sheet = SceneTextures.CavernFalls;
        float run = (float)(Math.Floor(Life.Now * (Core.Accessibility.ReduceMotion ? 20.0 : 86.0)) % CavernArt.FallsDeep) / CavernArt.FallsDeep;
        const int strips = 88;
        float left = Summit.DeepX - CavernArt.FallsHalf, step = 2f * CavernArt.FallsHalf / strips;
        Rlgl.DisableDepthMask();
        Rlgl.SetTexture(sheet.Id);
        for (int i = 0; i < strips; i++)
        {
            float x0 = left + i * step, x1 = x0 + step;
            if (x1 < camera.Target.X - 16f || x0 > camera.Target.X + 16f) continue;
            Rlgl.CheckRenderBatchLimit(8);
            Rlgl.SetTexture(sheet.Id);
            Rlgl.Begin(DrawMode.Quads);
            // (the lower half of it lit by the shaft and the foam, the upper going up into the dark)
            void Corner(float x, float up)
            {
                float off = (x - Summit.DeepX) / CavernArt.FallsHalf, tall = 7.4f - 1.8f * off * off, z = CavernArt.FallsAt(x), y = plane + tall * up * vs;
                float light = (1f - 0.45f * off * off) * (up <= 0f ? 1f : up < 0.9f ? 0.74f : 0.05f) * Math.Clamp((1f - MathF.Abs(off)) * 7f + 0.12f, 0f, 1f), blue = MathF.Min(1f, light * 1.08f);
                Rlgl.Color4ub((byte)(light * 236f), (byte)(light * 246f), (byte)(blue * 255f), 255);
                Rlgl.TexCoord2f((x - left) / texel / CavernArt.FallsWide, (1f - up) * tall / texel / CavernArt.FallsDeep - run);
                Rlgl.Vertex3f(MathF.Abs(y - StraightGround) > 0.01f ? Straighten(camera, pitchDeg, x, y, z) : x, y, z);
            }
            foreach (var (low, high) in new[] { (0f, 0.5f), (0.5f, 1f) })
            {
                Corner(x0, low);
                Corner(x1, low);
                Corner(x1, high);
                Corner(x0, high);
            }
            Rlgl.End();
        }
        Rlgl.SetTexture(0);
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    private void OverTheLake(Map map, Summit plan, Camera3D camera, float vs, float lord)
    {
        double now = Life.Now;
        float plane = LakeOf(map), calm = Core.Accessibility.ReduceMotion ? 0.3f : 1f;
        var things = SceneTextures.SummitThings;
        var mist = new Color(150, 196, 226, 255);
        // Spray along the foot of the falls, drifting
        for (int i = 0; i < 26; i++)
        {
            float off = (i + 0.5f) / 26f * 2f - 1f, x = Summit.DeepX + off * CavernArt.FallsHalf, sway = 0.35f * MathF.Sin((float)(now * 0.5 * calm % 628.0) + i * 1.9f);
            var puff = SummitArt.Puffs[i % SummitArt.Puffs.Length];
            HangUp(x + sway, plane - 0.5f + 0.2f * MathF.Sin((float)(now * 0.8 * calm % 628.0) + i), CavernArt.FallsAt(x) + 0.25f, things, puff, Alpha(mist, 0.3f - 0.1f * off * off), size: 0.52f);
        }
        for (int i = 0; i < (int)(54 * calm); i++)
        {
            float a = Hashed(i, 121), b = Hashed(i, 122), d = Hashed(i, 123), share = (float)((now * (0.5 + 0.5 * d) + b) % 1.0), x = Summit.DeepX + (a * 2f - 1f) * CavernArt.FallsHalf;
            HangUp(x + (d - 0.5f) * share, plane + 0.1f + 1.5f * share * (1.3f - share), CavernArt.FallsAt(x) + 0.3f + 0.9f * share, things, SummitArt.Mote, Alpha(new Color(214, 240, 250, 255), 0.75f * (1f - share)));
        }
        // The shaft of light, and the dust that turns in it
        float breath = 0.9f + 0.1f * MathF.Sin((float)(now % 628.0) * 0.6f);
        HangUp(Summit.DeepX - 0.5f, plane - 0.7f, Summit.DeepZ + 0.9f, SceneTextures.CavernThings, CavernArt.Beam, Alpha(CavernArt.Moon, (0.27f - 0.05f * lord) * breath), adds: true, over: true);
        for (int i = 0; i < (int)(46 * calm); i++)
        {
            float a = Hashed(i, 131), b = Hashed(i, 132), d = Hashed(i, 133), share = (float)((now * (0.03 + 0.04 * d) + b) % 1.0), up = 7.5f * (1f - share);
            float x = Summit.DeepX - 0.24f * up + (a * 2f - 1f) * (2.3f - 0.16f * up) + 0.25f * MathF.Sin((float)(now * 0.7 % 628.0) + i * 2.3f);
            HangUp(x, plane + up, Summit.DeepZ + 0.95f, things, i % 9 == 0 ? SummitArt.Glint : SummitArt.Mote, Alpha(CavernArt.Moon, MathF.Min(1f, MathF.Min(share, 1f - share) * 7f) * (0.35f + 0.35f * MathF.Sin((float)(now * (1.2 + d) % 628.0) + i * 3f))), adds: true, over: true);
        }
        // What shines by itself: the basin, the crystals
        float slow = 0.5f + 0.5f * MathF.Sin((float)(now % 628.0) * 1.1f), floor = Relief.At(map, Summit.DeepX, 28.5f);
        Shine(Summit.DeepX, floor + 0.55f, Summit.BasinZ + 0.3f, CavernArt.Glow, 0.3f + 0.1f * slow + 0.14f * lord, 3.1f, vs);
        for (int i = 0; i < (int)(12 * calm); i++)
        {
            float b = Hashed(i, 141), d = Hashed(i, 142), share = (float)((now * (0.16 + 0.12 * d) + b) % 1.0), turn = i * 2.4f + (float)(now * 0.6 % 628.0);
            HangUp(Summit.DeepX + MathF.Sin(turn) * (1f - 0.5f * share), floor + 0.5f + 2.2f * share, Summit.BasinZ + 0.5f + MathF.Cos(turn) * 0.7f * (1f - 0.5f * share), things, SummitArt.Mote, Alpha(CavernArt.Glow, MathF.Min(1f, MathF.Min(share, 1f - share) * 6f)), adds: true);
        }
        int lights = 0;
        foreach (var (x, z, kind) in plan.Stones)
            if (kind >= 10) Shine(x, plane + 0.7f, z + 0.02f, CavernArt.Glow, 0.2f + 0.1f * MathF.Sin((float)(now % 628.0) * 0.9f + lights++ * 1.7f), 2.1f, vs);
        foreach (float x in new[] { 12.45f, 20.55f }) Shine(x, plane + 2.15f * vs, 24.15f, CavernArt.Glow, 0.34f + 0.2f * lord, 0.6f, vs);
        // Drops out of the dark overhead, and the ring each leaves is the lake's own
        for (int i = 0; i < 9; i++)
        {
            double every = 2.3 + 2.1 * Hashed(i, 151), turn = now / every + Hashed(i, 152);
            int n = (int)(Math.Floor(turn) % 100000);
            float s = (float)((turn - Math.Floor(turn)) * every);
            if (s > 0.62f) continue;
            HangUp(camera.Target.X - 10f + 20f * Hashed(n, 153 + i), plane + 7f * (1f - s * s / 0.3844f), camera.Target.Z - 5f + 13f * Hashed(n, 170 + i), SceneTextures.CavernThings, CavernArt.Drop, Alpha(new Color(190, 230, 250, 255), 0.7f));
        }
        if (lord <= 0f) return;
        // While Lugia rests there: feathers of silver come down the light, and sparks go up from the water
        for (int i = 0; i < 22; i++)
        {
            float a = Hashed(i, 161), b = Hashed(i, 162), d = Hashed(i, 163), share = (float)((now * (0.07 + 0.05 * d) * (0.4 + 0.6 * calm) + b) % 1.0);
            float x = Summit.DeepX + (a * 2f - 1f) * 4.6f + 0.7f * MathF.Sin((float)(now * 0.9 % 628.0) + i * 1.7f), y = plane + 7.2f * (1f - share), faint = lord * MathF.Min(1f, MathF.Min(share, 1f - share) * 7f);
            HangUp(x, y, Summit.DeepZ - 1.6f + 3.6f * b, SceneTextures.PagodaThings, PagodaArt.Feather((int)((now * 3.0 + i) % PagodaArt.FeatherFrames)), Alpha(Mixed(CavernArt.Silver.Light, Color.White, 0.4f), faint), size: 0.8f);
        }
        for (int i = 0; i < (int)(40 * calm); i++)
        {
            float a = Hashed(i, 171), b = Hashed(i, 172), d = Hashed(i, 173), share = (float)((now * (0.25 + 0.2 * d) + b) % 1.0), turn = a * MathF.Tau + (float)(now * 0.35 % 628.0), r = 1.2f + 3.4f * d;
            HangUp(Summit.DeepX + MathF.Sin(turn) * r, plane + 2.4f * share, Summit.DeepZ + MathF.Cos(turn) * r * 0.8f, things, i % 6 == 0 ? SummitArt.Glint : SummitArt.Mote, Alpha(CavernArt.Glow, lord * 0.9f * (1f - share)), adds: true);
        }
        Shine(Summit.DeepX, plane + 1.5f, Summit.DeepZ + 0.5f, CavernArt.Moon, 0.09f * lord * breath, 8.2f, vs);
    }
}
