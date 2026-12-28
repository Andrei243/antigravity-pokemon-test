using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What is held of a move played on the land without anybody looking (plan 50 · IP4): that its blow lands as its body
/// arrives, that nothing is under the ground or left hanging over it, that no body jumps from one frame to the next and
/// that it draws no more than it may. The harness's <c>inplace</c> asks these of every move it plays, and the tests of
/// every move there is. GPU-free; each answers with what is wrong, or nothing.
/// </summary>
internal static class LandChecks
{
    /// <summary>The most quads and ribbons a frame of a move on the land may have, the land's own answer among them.</summary>
    public const int MostDrawn = 533;

    /// <summary>The fastest a body may go from one moment to the next, metres a second: beyond it, it has jumped.</summary>
    public const float Fastest = 34f;

    /// <summary>How far from where it strikes a runner may be as its blow lands, metres.</summary>
    public const float NearEnough = 0.3f;

    /// <summary>Whether whoever goes to its foe is there as the blow lands.</summary>
    public static string? Arrives(BattleActor actor, BodyAct act)
    {
        if (act.Way is not (ActWay.Strike or ActWay.Leap)) return null;
        var (along, up, _) = actor.Progress(act, act.Blow);
        if (along < act.Contact - NearEnough) return $"{act.Move}: its user is {act.Contact - along:0.0} m short of its foe as the blow lands";
        return act.Way == ActWay.Strike && up > 0.6f ? $"{act.Move}: its user strikes from {up:0.0} m up" : null;
    }

    /// <summary>Whether a body goes from its place, back to it and never jumps on the way, over a whole act.</summary>
    public static string? GoesSmoothly(BattleActor actor, BattleSide side, float from, float to, float step = 1f / 120f)
    {
        var last = actor.Of(side, from);
        for (float t = from + step; t <= to; t += step)
        {
            var body = actor.Of(side, t);
            float far = Vector3.Distance(body.Feet, last.Feet);
            // (out of sight nobody sees it go)
            if (!body.Hidden && !last.Hidden && far > Fastest * step) return $"{side}'s body jumps {far:0.00} m at {t - from:0.00} s";
            if (!float.IsFinite(body.Feet.X + body.Feet.Y + body.Feet.Z + body.Pitch + body.Yaw + body.Spin + body.Walk)) return $"{side}'s body is nowhere at {t - from:0.00} s";
            last = body;
        }
        return null;
    }

    /// <summary>What of the effects (in the world) is deeper under the ground than its own size.</summary>
    public static string? UnderTheGround(BattleFrame frame, FxList world)
    {
        foreach (var q in world.Quads)
            if (q.Center.Y < frame.Height(q.Center.X, q.Center.Z) - q.Size - 0.3f && q.Color.A > 30) return $"a {q.Shape} is {frame.Height(q.Center.X, q.Center.Z) - q.Center.Y:0.0} m under the ground";
        return null;
    }

    /// <summary>What hangs over the land when a move is long over: an effect still drawn, or a stone lying on the air.</summary>
    public static string? LeftHanging(BattleFrame frame, FxList world, IEnumerable<LandSolid> things)
    {
        if (world.Quads.Count(q => q.Color.A > 12) is > 0 and var left) return $"{left} quads are still in the air";
        foreach (var t in things)
            if (MathF.Abs(t.At.Y - frame.Height(t.At.X, t.At.Z)) > t.Size) return $"a stone lies {t.At.Y - frame.Height(t.At.X, t.At.Z):0.00} m over the land";
        return null;
    }

    /// <summary>Whether a frame draws more than it may.</summary>
    public static string? TooMuch(FxList world, int lying) =>
        world.Count + lying > MostDrawn ? $"{world.Count} pieces over the land and {lying} on it, over {MostDrawn}" : null;
}
