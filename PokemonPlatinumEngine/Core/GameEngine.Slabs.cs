using System;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The Distortion World's slabs carry whoever steps onto them (plan 01 · M8, "until slabs move"; the original's moving platforms,
/// <c>src/overlay009/ov9_02249960.c</c>): a stone of B2F across the drop to the edge it would set them down at, with no dark
/// between, and a slab of a floor's down out of its island or up off it to the floor below or above.
/// </summary>
public partial class GameEngine
{
    /// <summary>A slab on its way: the warp it carries by, how long it has been under way, and whether it has come to the far floor.</summary>
    private (Warp Warp, float Clock, bool Arrived)? slabRide;

    /// <summary>How long a slab takes to sink or rise out of sight, how far it goes meanwhile, and how fast a stone crosses a drop, in tiles a second (the original's four units a frame).</summary>
    private const float SlabSeconds = 0.95f, SlabDrop = 3.4f, StonePace = 7.5f;

    // The floors from the top down; Giratina's room and the corner behind Turnback Cave are come to on foot
    private static int? FloorOf(string map) => map switch
    {
        "DistortionWorld1F" => 0,
        _ when map.StartsWith("DistortionWorldB", StringComparison.Ordinal) && map.EndsWith('F') => map[^2] - '0',
        _ => null
    };

    private bool TakesASlab(Warp warp) =>
        flow.Map.IsVoid && !Accessibility.ReduceMotion && flow.Player.Mode == TravelMode.OnFoot && FloorOf(flow.Map.Name) != null && FloorOf(warp.TargetMap) != null
        && flow.Map.GetGroundTile(warp.SourceX, warp.SourceY) == TileType.DistortionSlab;

    private void StepOntoTheSlab(Warp warp)
    {
        AudioManager.PlaySound("lift");
        slabRide = (warp, 0f, false);
        RideTheSlab(0f);
    }

    private static float EaseInAndOut(float t) => t * t * (3f - 2f * t);

    private void RideTheSlab(float dt)
    {
        var (warp, clock, arrived) = slabRide!.Value;
        clock += dt;
        slabRide = (warp, clock, arrived);
        float level = flow.Map.GroundLevel;
        flow.Player.StandStill(dt);
        if (flow.Map.Name == warp.TargetMap && !arrived && FloorOf(warp.TargetMap) is { } here && here == FloorOf(flow.Map.Name))
        {
            // Across the drop (or up or down between B2F's two levels), off its edge, lifted a little, and set down
            float from = flow.Map.HeightAt(warp.SourceX, warp.SourceY) - level, to = flow.Map.HeightAt(warp.TargetX, warp.TargetY) - level;
            float far = MathF.Max(MathF.Abs(warp.TargetX - warp.SourceX) + MathF.Abs(warp.TargetY - warp.SourceY), MathF.Abs(to - from));
            float long1 = 0.45f + far / StonePace, t = Math.Clamp(clock / long1, 0f, 1f), u = EaseInAndOut(t);
            float x = warp.SourceX + (warp.TargetX - warp.SourceX) * u, y = warp.SourceY + (warp.TargetY - warp.SourceY) * u;
            float top = from + (to - from) * u + 0.22f * MathF.Sin(MathF.PI * t);
            flow.Player.CarryTo(x, y, top + level, dt);
            world.Slab = new CarryingSlab(x + 0.5f, y + 0.5f, top, top, null);
            if (t < 1f) return;
            AudioManager.PlaySound("lift_stop");
            world.Life.Wave(flow.Player.GridX + 0.5f, flow.Player.GridY + 0.5f, 7f);
            slabRide = null;
            world.Slab = null;
            ComeOffTheSlab(warp);
            return;
        }

        bool down = arrived ? slabGoesDown : FloorOf(warp.TargetMap) > FloorOf(flow.Map.Name);
        var tile = arrived ? (X: warp.TargetX, Y: warp.TargetY) : (X: warp.SourceX, Y: warp.SourceY);
        float ground = flow.Map.HeightAt(tile.X, tile.Y) - level, s = Math.Clamp(clock / SlabSeconds, 0f, 1f);
        // (it shudders and gathers way; at the far floor it loses it)
        float gone = arrived ? (1f - s) * (1f - s) : s * s;
        // Below the floor it goes down through its hole, over it up into the dark: leaving downward or coming from below
        bool under = arrived != down;
        world.Slab = new CarryingSlab(tile.X + 0.5f, tile.Y + 0.5f, ground + (under ? -SlabDrop : SlabDrop * 1.5f) * gone, ground, under ? tile : null);
        if (s < 1f) return;
        if (arrived)
        {
            AudioManager.PlaySound("lift_stop");
            world.Life.Wave(flow.Player.GridX + 0.5f, flow.Player.GridY + 0.5f, 7f);
            slabRide = null;
            world.Slab = null;
            return;
        }
        slabGoesDown = down;
        PlayAreaMusic(MapDatabase.Get(warp.TargetMap), warp.TargetX, warp.TargetY);
        StartTransition(GameState.Overworld, () =>
        {
            ComeOffTheSlab(warp);
            slabRide = (warp, 0f, true);
            RideTheSlab(0f);
        });
    }

    /// <summary>Water of the Distortion World that falls from a floor's ceiling to the next floor has a surfer: the warp, how long, and whether they have come through.</summary>
    private (Warp Warp, float Clock, bool Arrived)? fallRide;

    private bool TakesTheFall(Warp warp) =>
        flow.Map.IsVoid && !Accessibility.ReduceMotion && flow.Player.Mode == TravelMode.Surfing && FloorOf(flow.Map.Name) != null && FloorOf(warp.TargetMap) != null
        && flow.Map.IsDeepWater(warp.SourceX, warp.SourceY);

    private void SurfIntoTheFall(Warp warp)
    {
        AudioManager.PlaySound("surf");
        fallRide = (warp, 0f, false);
    }

    // Whichever way it is taken, the far end is overhead: into the water's foot, up with it out of sight, and down it again on
    // the other side, where what was up is down
    private void RideTheFall(float dt)
    {
        var (warp, clock, arrived) = fallRide!.Value;
        clock += dt;
        fallRide = (warp, clock, arrived);
        flow.Player.StandStill(dt);
        const float seconds = 1.15f, far = 9f;
        float s = Math.Clamp(clock / seconds, 0f, 1f);
        world.Lift = far * (arrived ? 1f - s * s : s * s * s);
        if (s < 1f) return;
        if (arrived)
        {
            AudioManager.PlaySound("dive");
            fallRide = null;
            world.Lift = 0f;
            return;
        }
        PlayAreaMusic(MapDatabase.Get(warp.TargetMap), warp.TargetX, warp.TargetY);
        StartTransition(GameState.Overworld, () =>
        {
            ComeOffTheSlab(warp);
            flow.Player.ComeDownOn(flow.Map);
            fallRide = (warp, 0f, true);
            world.Lift = far;
        });
    }

    private bool slabGoesDown;

    // What coming through any way does, once the slab has come to rest
    private void ComeOffTheSlab(Warp warp)
    {
        bool another = flow.Map.Name != warp.TargetMap;
        flow.Map = MapDatabase.Get(warp.TargetMap);
        flow.Player.SetPosition(warp.TargetX, warp.TargetY, warp.TargetFacing);
        world.Life.Clear();
        ArriveOnMap();
        flow.SteppedOutOfWarp = true;
        if (another) AnnounceLocation();
    }
}
