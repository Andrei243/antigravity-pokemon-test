using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The guardians of the lakes in the Distortion World, each in light of its own colour, their boulders at rest, and the stones
/// that come up out of nothing once all three have gone home (style guide, "The Distortion World", "The guardians").
/// </summary>
public sealed partial class WorldRenderer
{
    /// <summary>Whether the stones of <see cref="Distortion.SteppingStones"/> have come up, told by the game every frame.</summary>
    internal bool StonesUp { get; set; }

    private Map? stonesOn;
    private double stonesSince = double.PositiveInfinity;

    /// <summary>How long a stone takes to come up, how long after the one before it, and from how deep, in tiles.</summary>
    internal const float StoneSeconds = 1.1f, StoneAfter = 0.35f, StoneFrom = 5f;

    // The guardians seen the frame before, and those that have just gone: who, where, and when
    private readonly List<(string Who, Vector3 At)> keepers = new(), keepersBefore = new();
    private readonly List<(string Who, Vector3 At, double When)> goneHome = new();

    /// <summary>How long a guardian's light takes to go home.</summary>
    internal const float HomeSeconds = 1.2f;

    private static float KeeperSways(double now, string species) => Distortion.Keeper(FieldSprites.ModelOf(species)) == null ? 0f
        : 0.55f + (Core.Accessibility.ReduceMotion ? 0f : 0.12f * MathF.Sin((float)(now % 3600.0) * 1.7f + species[0]));

    private void WatchTheKeepers(Map map)
    {
        bool another = stonesOn != map;
        if (another)
        {
            stonesOn = map;
            stonesSince = StonesUp ? double.NegativeInfinity : double.PositiveInfinity;
            goneHome.Clear();
            keepers.Clear();
        }
        else if (!StonesUp) stonesSince = double.PositiveInfinity;
        else if (double.IsPositiveInfinity(stonesSince)) stonesSince = Life.Now;
        if (!map.IsVoid) return;
        keepersBefore.Clear();
        keepersBefore.AddRange(keepers);
        keepers.Clear();
        foreach (var npc in map.NPCs)
            if (npc is { IsPokemon: true, Species: { } who } && Distortion.Keeper(who) != null)
            {
                float x = npc.DrawX + 0.5f, z = npc.DrawY + 0.5f;
                keepers.Add((who, new Vector3(x, npc.Level is { } level ? Relief.Under(map, x, z, level) : Relief.At(map, x, z), z)));
            }
        foreach (var (who, at) in keepersBefore)
            if (!keepers.Exists(k => k.Who == who)) goneHome.Add((who, at, Life.Now));
        goneHome.RemoveAll(g => Life.Now - g.When > HomeSeconds || keepers.Exists(k => k.Who == g.Who));
    }

    private void DrawTheKeepers(Map map, Camera3D camera, LightRig rig)
    {
        if (!map.IsVoid || NoVoidLife || walls is { Turned: true }) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map);
        float now = Core.Accessibility.ReduceMotion ? 0f : (float)(Life.Now % 3600.0);
        DrawTheStones(map, camera, rig, pitchDeg, vs);
        var sheet = SceneTextures.Distortion;
        static Color Share(Color c, float by, int alpha = 255) => new((int)(c.R * by), (int)(c.G * by), (int)(c.B * by), alpha);
        void Glow(float x, float middle, float z, float size, Color tint) =>
            DrawUpright(sheet, DistortionArt.Disc, SnapToTexel(x), z, middle - size / 2f * vs, size, size * vs, tint, camera, pitchDeg);
        void Spark(int i, float x, float y, float z, Color tint) =>
            DrawUpright(sheet, DistortionArt.Spark(i & 1), SnapToTexel(x), z, y, 7f / 32f, 7f / 32f * vs, tint, camera, pitchDeg);

        bool any = keepers.Count > 0 || goneHome.Count > 0;
        if (!any) foreach (var npc in map.NPCs) if (Distortion.AtRest(npc.Key) != null) { any = true; break; }
        if (!any) return;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.SetBlendMode(BlendMode.Additive);
        foreach (var (who, at) in keepers)
        {
            var own = Distortion.Keeper(who)!.Value;
            float middle = at.Y + (KeeperSways(Life.Now, who) + 0.6f) * vs, breath = 0.85f + 0.15f * MathF.Sin(now * 1.7f);
            for (int i = 0; i < 6; i++) Glow(at.X, middle, at.Z - 0.3f, 3.1f - 0.42f * i, Share(own, 0.095f * breath));
        }
        foreach (var npc in map.NPCs)
        {
            // A boulder in the pit cut for it: the pit gives light, in the colour of whoever kept it
            if (Distortion.AtRest(npc.Key) is not { } own) continue;
            float x = npc.DrawX + 0.5f, z = npc.DrawY + 0.5f, foot = Relief.Under(map, x, z, npc.Level ?? 0f), breath = 0.8f + 0.2f * MathF.Sin(now * 1.3f + x);
            for (int i = 0; i < 4; i++) Glow(x, foot + 0.4f * vs, z - 0.4f, 2.3f - 0.4f * i, Share(own, 0.075f * breath));
            DrawUpright(sheet, DistortionArt.Shaft, SnapToTexel(x), z - 0.45f, foot, 1.1f, 2.6f * vs, Share(own, 0.16f * breath), camera, pitchDeg);
        }
        foreach (var (who, at, when) in goneHome)
        {
            // Gone in a streak of its own light, slowly and then all at once
            var own = Distortion.Keeper(who)!.Value;
            float u = Math.Clamp((float)(Life.Now - when) / HomeSeconds, 0f, 1f), high = 11f * u * u * u, left = 1f - u * u;
            float middle = at.Y + (1.15f + high) * vs, wide = 1.7f * (1f - 0.65f * u), tall = wide * (1f + 4f * u * u);
            for (int i = 0; i < 3; i++)
                DrawUpright(sheet, DistortionArt.Disc, SnapToTexel(at.X), at.Z, middle - tall * (1f - 0.25f * i) * 0.5f * vs, wide * (1f - 0.25f * i), tall * (1f - 0.25f * i) * vs, Share(own, 0.42f * left), camera, pitchDeg);
            Glow(at.X, at.Y + 1.15f * vs, at.Z - 0.1f, 1.5f + 3.5f * u, Share(own, 0.35f * (1f - u)));
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.SetBlendMode(BlendMode.Alpha);
        static Color Pale(Color c, float alpha) => new((c.R + 510) / 3, (c.G + 510) / 3, (c.B + 510) / 3, (int)(255f * Math.Clamp(alpha, 0f, 1f)));
        foreach (var (who, at) in keepers)
            for (int i = 0; i < 9; i++)
            {
                float a = now * 1.3f + i * MathF.Tau / 9f, blink = 0.55f + 0.45f * MathF.Sin(now * 3.1f + i * 2.3f);
                Spark(i, at.X + MathF.Cos(a) * 1.15f, at.Y + (KeeperSways(Life.Now, who) + 0.55f + 0.3f * MathF.Sin(a) + 0.12f * MathF.Sin(a * 2f + i)) * vs, at.Z + 0.35f * MathF.Sin(a), Pale(Distortion.Keeper(who)!.Value, blink));
            }
        foreach (var (who, at, when) in goneHome)
        {
            float age = (float)(Life.Now - when) / HomeSeconds;
            for (int i = 0; i < 22; i++)
            {
                // (left hanging along the way it went, falling a little)
                float way = (i + 0.5f) / 22f, came = MathF.Cbrt(way);
                if (age < came * 0.9f) continue;
                float since = age - came * 0.9f;
                Spark(i, at.X + (GroundBaker.Rand01(i, 7, 3431) - 0.5f) * (0.5f + 1.2f * since), at.Y + (1.1f + 9f * way - 1.1f * since) * vs, at.Z + 0.1f, Pale(Distortion.Keeper(who)!.Value, (1f - age) * 2.5f));
            }
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    // The stones of the gap, come up one after another out of the dark, and hanging in it ever so slightly unquiet
    private void DrawTheStones(Map map, Camera3D camera, LightRig rig, float pitchDeg, float vs)
    {
        if (!StonesUp || double.IsPositiveInfinity(stonesSince)) return;
        var stones = Distortion.SteppingStones(map.Name);
        if (stones.Length == 0) return;
        var sheet = SceneTextures.DistortionRaft;
        var size = new Vector2(sheet.Width, sheet.Height);
        float now = Core.Accessibility.ReduceMotion ? 0f : (float)(Life.Now % 3600.0), lit = 0.45f + 0.55f * Brightness(rig);
        Rlgl.DrawRenderBatchActive();
        for (int i = 0; i < stones.Length; i++)
        {
            var (x, z, half, from) = stones[i];
            float s = double.IsNegativeInfinity(stonesSince) ? 1f : Math.Clamp(((float)(Life.Now - stonesSince) - i * StoneAfter) / StoneSeconds, 0f, 1f);
            if (s <= 0f) continue;
            float left = 1f - s, top = Relief.At(map, from.X + 0.5f, from.Y + 0.5f) - StoneFrom * left * left * left - 0.03f + 0.025f * MathF.Sin(now * 1.5f + i * 2f);
            var tint = Dimmed(Color.White, lit * 0.74f);
            Rlgl.SetTexture(sheet.Id);
            // (the field's own slab without its rim, whose light is for a way somewhere)
            LayFlat(camera, pitchDeg, x, z, top, half, new Rectangle(0, 32 + DistortionArt.RaftFace, 32, 32), size, tint);
            Rlgl.SetTexture(0);
            float high = DistortionArt.RaftFace / 32f * half * 2f;
            DrawUpright(sheet, new Rectangle(0, 32, 32, DistortionArt.RaftFace), x, z + half, top - high * vs, half * 2f, high * vs, tint, camera, pitchDeg);
        }
        Rlgl.DrawRenderBatchActive();
    }
}
