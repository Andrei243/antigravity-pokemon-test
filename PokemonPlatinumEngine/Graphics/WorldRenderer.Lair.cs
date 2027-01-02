using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The water that falls between B4F's ceiling and B5F's pool, and Giratina in the depth of its own world (style guide, "The
/// Distortion World").
/// </summary>
public sealed partial class WorldRenderer
{
    /// <summary>How far over the water the falls have the player who surfs them, in tiles, set by the game while they do.</summary>
    internal float Lift { get; set; }

    // Giratina's coming: the map it was last looked for on, whether it was there, and since when it is
    private Map? lairSeen;
    private bool lairHeld;
    private double lairSince = double.NegativeInfinity, lairFirst;
    private (Vector3 At, string Name, double When)? lairLeft;
    private (Vector3 At, string Name, double From)? lairLast;

    /// <summary>Whether Giratina is in a ball of the player's, told by the game: then nothing flies off.</summary>
    internal bool LordCaught { get; set; }

    /// <summary>How long Giratina takes to be gone overhead once it is beaten, and how far it goes, in tiles.</summary>
    internal const float LeavingSeconds = 1.7f, LeavingTo = 17f;

    /// <summary>How long Giratina takes to come down out of the dark, and from how high, in tiles.</summary>
    internal const float ComingSeconds = 2.6f, ComingFrom = 9f;

    // How far over its place a Pokémon that hangs in the void is: Giratina comes down from overhead where it wasn't before, and
    // then rises and sinks slowly; a guardian of the lakes hangs a little over its place; nought for everyone else
    private float Hovering(Map map, string species)
    {
        if (!map.IsVoid) return 0f;
        if (!species.StartsWith("Giratina", StringComparison.Ordinal)) return KeeperSways(Life.Now, species) * MapScene.VerticalScaleOf(map);
        double now = Life.Now;
        if (lairSeen != map) (lairSeen, lairFirst, lairHeld) = (map, now, false);
        if (!lairHeld)
        {
            // (there when the room is come to, it simply hangs there)
            lairHeld = true;
            lairSince = now;
        }
        if (Core.Accessibility.ReduceMotion) return 0f;
        float s = Math.Clamp((float)(now - lairSince) / ComingSeconds, 0f, 1f), left = 1f - s;
        return ComingFrom * left * left * left + 0.16f * MathF.Sin((float)(now % 3600.0) * 1.1f);
    }

    // Once a frame, before anyone is gathered: whether it is still there, and a place come to with it there
    private void WatchTheLair(Map map, Player? player)
    {
        if (!map.IsVoid && !Distortion.IsTurnbackLair(map)) { lairSeen = null; return; }
        bool here = false;
        foreach (var npc in map.NPCs) if (npc is { IsPokemon: true, Species: { } who } && who.StartsWith("Giratina", StringComparison.Ordinal))
            {
                here = true;
                float x = npc.DrawX + 0.5f, z = npc.DrawY + 0.5f;
                lairLast = (new Vector3(x, Relief.Under(map, x, z, npc.Level ?? 0f), z), FieldSprites.NameOn(map, who, GrownField), lairLast?.From ?? Life.Now);
            }
        if (lairSeen != map)
        {
            (lairSeen, lairHeld) = (map, here);
            lairSince = double.NegativeInfinity;
            (lairLeft, lairLast) = (null, here ? lairLast : null);
        }
        else if (!here)
        {
            // (a room come to again has it there for a frame, until the room's own script has taken it off)
            if (lairHeld && lairLast is { } last && Life.Now - last.From > 0.5 && !LordCaught) lairLeft = (last.At, last.Name, Life.Now);
            lairHeld = false;
            lairLast = null;
        }
        if (here || LordCaught || lairLeft is { } gone && Life.Now - gone.When > LeavingSeconds) lairLeft = null;
    }

    // Beaten, it gathers itself, sinking a little, and is gone overhead
    private void GatherTheLeaving(float time)
    {
        if (lairLeft is not { } left || Core.Accessibility.ReduceMotion) return;
        float u = Math.Clamp((float)(Life.Now - left.When) / LeavingSeconds, 0f, 1f), t = Math.Clamp((u - 0.25f) / 0.75f, 0f, 1f);
        // (in Turnback Cave it sinks back into the shadow it stands on)
        float up = lairSeen is { IsVoid: false } ? -6f * u * u : -0.5f * MathF.Sin(MathF.PI * Math.Clamp(u / 0.4f, 0f, 1f)) + LeavingTo * t * t * t;
        pokemon.Add((left.At + new Vector3(0f, up, 0f), left.Name, CharacterSprites.FacingIndex(Player.YawOf(Direction.Down)), FieldSprites.FrameAt(time), false, 1f, false, left.At.Y, null));
    }

    // What Giratina draws round it: a glow that swells like breath, splinters that go about it, and sparks that fall toward it
    private void DrawGiratinasCourt(Map map, Camera3D camera, LightRig rig)
    {
        bool standing = Distortion.IsTurnbackLair(map);
        if (!standing && !(map.IsVoid && map.Name.EndsWith("GiratinaRoom", StringComparison.Ordinal)) || NoVoidLife) return;
        NPC? lord = null;
        foreach (var npc in map.NPCs) if (npc is { IsPokemon: true, Species: { } who } && who.StartsWith("Giratina", StringComparison.Ordinal)) lord = npc;
        if (lord == null) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = Brightness(rig);
        float x = lord.DrawX + 0.5f, z = lord.DrawY + 0.5f, foot = Relief.Under(map, x, z, lord.Level ?? 0f) + Hovering(map, lord.Species!), middle = foot + (standing ? 1.7f : 2.6f) * vs, share = standing ? 0.68f : 1f;
        float now = Core.Accessibility.ReduceMotion ? 0f : (float)(Life.Now % 3600.0);
        var sheet = SceneTextures.Distortion;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        void Put(Rectangle piece, float px, float py, float pz, float size, Color tint) =>
            DrawUpright(sheet, piece, SnapToTexel(px), pz, py - piece.Height * size / 64f * vs, piece.Width * size / 32f, piece.Height * size / 32f * vs, tint, camera, pitchDeg);
        // (the glow is behind it, three discs one within another)
        Rlgl.SetBlendMode(BlendMode.Additive);
        float breath = 0.75f + 0.25f * MathF.Sin(now * 1.1f);
        for (int i = 0; i < 4; i++) Put(DistortionArt.Disc, x, middle, z - 0.7f, (6.6f - i * 1.25f) * (standing ? 0.5f : 1f), new Color((int)(30 * breath), (int)(6 * breath), (int)(13 * breath), 255));
        Rlgl.DrawRenderBatchActive();
        Rlgl.SetBlendMode(BlendMode.Alpha);
        for (int i = 0; i < 16; i++)
        {
            // Two rings that lean against one another, those before it over it and the rest behind
            bool outer = i % 2 == 0;
            float a = now * (outer ? 0.42f : -0.6f) + i * MathF.Tau / 16f, r = (outer ? 3.9f : 3.1f) * share;
            float ox = MathF.Cos(a) * r, oz = MathF.Sin(a) * 0.9f, tilt = (outer ? 0.34f : -0.42f) * ox;
            Put(DistortionArt.Splinter(i % DistortionArt.Splinters), x + ox, middle + (tilt + 0.25f * MathF.Sin(now * 0.9f + i)) * vs, z + oz, 1f, Dimmed(Color.White, 0.35f + 0.65f * lit));
        }
        for (int i = 0; i < 26; i++)
        {
            float beat = now * (0.24f + 0.16f * GroundBaker.Rand01(i, 1, 3401)) + GroundBaker.Rand01(i, 2, 3401), u = beat - MathF.Floor(beat);
            int n = (int)MathF.Floor(beat);
            float a = GroundBaker.Rand01(n, i, 3402) * MathF.Tau + u * 1.6f, r = (5.6f * (1f - u) + 0.6f) * share;
            Put(DistortionArt.Spark(i & 1), x + MathF.Cos(a) * r, middle + MathF.Sin(a) * r * 0.75f * vs, z + 0.4f, 1f, new Color(255, 150, 160, (int)(230f * MathF.Min(1f, MathF.Min(u * 5f, (1f - u) * 5f)))));
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    // A portal out of the void: daylight behind it, and sparks that are drawn round and into it
    private void DrawPortalLight(Map map, Camera3D camera)
    {
        if (!map.IsVoid || NoVoidLife || walls is { Turned: true }) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map);
        float now = Core.Accessibility.ReduceMotion ? 0f : (float)(Life.Now % 3600.0);
        foreach (var npc in map.NPCs)
        {
            if (npc.NpcType != "Rift" || !InSight(npc)) continue;
            float x = npc.DrawX + 0.5f, z = npc.DrawY + 0.5f, middle = (npc.Level is { } level ? Relief.Under(map, x, z, level) : Relief.At(map, x, z)) + 0.75f * vs;
            Rlgl.DrawRenderBatchActive();
            Rlgl.DisableDepthMask();
            Rlgl.SetBlendMode(BlendMode.Additive);
            float breath = 0.8f + 0.2f * MathF.Sin(now * 1.9f);
            for (int i = 0; i < 4; i++)
            {
                float size = (2.9f - 0.6f * i) * (0.96f + 0.04f * breath);
                DrawUpright(SceneTextures.Distortion, DistortionArt.Disc, SnapToTexel(x), z - 0.3f, middle - size / 2f * vs, size, size * vs, new Color((int)(20 * breath), (int)(24 * breath), (int)(34 * breath), 255), camera, pitchDeg);
            }
            Rlgl.DrawRenderBatchActive();
            Rlgl.SetBlendMode(BlendMode.Alpha);
            for (int i = 0; i < 18; i++)
            {
                float beat = now * 0.45f + i / 18f, u = beat - MathF.Floor(beat), a = i * 2.4f + u * 5f, r = 1.9f * (1f - u);
                DrawUpright(SceneTextures.Distortion, DistortionArt.Spark(i & 1), SnapToTexel(x + MathF.Cos(a) * r), z + 0.3f, middle + MathF.Sin(a) * r * 0.9f * vs, 7f / 32f, 7f / 32f * vs, new Color(232, 240, 255, (int)(235f * MathF.Min(1f, MathF.Min(u * 5f, (1f - u) * 5f)))), camera, pitchDeg);
            }
            Rlgl.DrawRenderBatchActive();
            Rlgl.EnableDepthMask();
        }
    }

    // The water that falls from overhead: sheets of it one behind another, streaked as the field's waterfalls are and as violet as
    // the water there, white where it strikes
    private void DrawTheFall(Map map, Camera3D camera, LightRig rig, float pz)
    {
        if (!map.IsVoid || NoVoidLife || Distortion.FallOn(map.Name) is not { } fall) return;
        bool onWall = fall.X >= map.FloorWidth;
        if (onWall)
        {
            // (from B4F's floor it is the far side of the ceiling, which isn't seen)
            if (walls == null || map.Gravity!.At(fall.X + 1f, fall.Z + 1f) is not { } net) return;
            int which = 0;
            while (which < map.Gravity.Nets.Count && map.Gravity.Nets[which] != net) which++;
            if (!walls.LiesFlat(which) || !walls.Shows(which)) return;
        }
        if (MathF.Abs(pz - fall.Z) > 26f) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = 0.35f + 0.65f * Brightness(rig);
        float ground = Relief.At(map, fall.X + fall.Wide / 2f + (onWall ? 0.8f : -0.6f), fall.Z + 1f), now = Core.Accessibility.ReduceMotion ? 0f : (float)(Life.Now % 3600.0);
        Vector3 At(float x, float y, float z) => onWall ? walls!.Place(new Vector3(x, y, z)).At : new Vector3(x, y, z);
        var water = SceneTextures.DistortionFall;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        const int sheets = 4;
        const float high = 15f;
        for (int i = 0; i < sheets; i++)
        {
            float z = fall.Z + fall.Deep - 1.35f + 0.27f * i, sway = MathF.Round(2f * MathF.Sin(now * 2.1f + i * 1.7f)) / 32f;
            var foot = At(fall.X + fall.Wide / 2f, ground, z);
            // (the body of it behind, and two runs of white before, each at a pace of its own)
            bool body = i < 2;
            int run = (int)(now * (body ? 74f + 20f * i : 120f + 34f * i)) % DistortionArt.FallHigh;
            var src = new Rectangle(body ? 0 : DistortionArt.FallWide, DistortionArt.FallHigh - run + i * 37, DistortionArt.FallWide, high * 32f);
            DrawUpright(water, src, SnapToTexel(foot.X) + sway, foot.Z, foot.Y, fall.Wide, high * vs, Dimmed(Color.White, lit), camera, pitchDeg);
            // Where they strike it seethes: a low heap of foam, broadest in its middle
            for (int k = 0; k < 15; k++)
            {
                float t = (k + 0.5f) / 15f, puff = 0.5f + 0.5f * MathF.Sin(now * 5.3f + k * 2.4f + i * 1.3f), size = (0.08f + 0.2f * puff) * (0.6f + 0.4f * MathF.Sin(MathF.PI * t));
                DrawUpright(SceneTextures.Distortion, DistortionArt.Disc, SnapToTexel(foot.X + fall.Wide * (t - 0.5f)), foot.Z + 0.04f + 0.13f * MathF.Sin(k * 1.9f + i) + 0.3f * MathF.Sin(MathF.PI * t), foot.Y - 0.04f, size * 1.7f, size * vs, Dimmed(i % 2 == 0 ? new Color(178, 172, 240, 200) : new Color(236, 234, 255, 215), lit), camera, pitchDeg);
            }
        }
        // What it throws up where it strikes: drops in low arcs
        var sheet = SceneTextures.Distortion;
        for (int i = 0; i < 40; i++)
        {
            float beat = now * (1.3f + 0.5f * GroundBaker.Rand01(i, 1, 3411)) + GroundBaker.Rand01(i, 2, 3411), u = beat - MathF.Floor(beat);
            int n = (int)MathF.Floor(beat);
            float side = GroundBaker.Rand01(n, i, 3412) * 2f - 1f, z = fall.Z + fall.Deep - 1.1f + 1.3f * GroundBaker.Rand01(n, i, 3413);
            var at = At(fall.X + fall.Wide / 2f + side * (fall.Wide * 0.42f + 0.9f * u), ground + (1.9f * u * (1f - u) * 1.6f) * vs, z + 0.3f * u);
            DrawUpright(sheet, DistortionArt.Drop, SnapToTexel(at.X), at.Z, at.Y, 3f / 32f, 5f / 32f * vs, Dimmed(new Color(255, 255, 255, (int)(240f * (1f - u))), lit), camera, pitchDeg);
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }
}
