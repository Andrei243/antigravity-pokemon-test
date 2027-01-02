using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the sixth batch adds to the bodies (plan 50 · IP10): a foe taken off its feet and thrown from side to side in the air.</summary>
internal sealed partial class BattleActor
{
    /// <summary>How often one that is battered is thrown across.</summary>
    private const int Throws = 3;

    /// <summary>Up at the blow, from side to side as if there were walls there, and down where it stood.</summary>
    private static bool Battered(Struck blow, ActorSize me, float since, ref ActorBody body)
    {
        if (blow.Batters <= 0f) return false;
        float u = Math.Clamp(since / GiveWay, 0f, 1f), up = Smooth(0f, 0.16f, u) * (1f - Smooth(0.74f, 0.94f, u));
        float way = Math.Clamp((u - 0.1f) / 0.66f, 0f, 1f) * Throws, side = MathF.Sin(way * MathF.PI);
        var across = new Vector3(-blow.Way.Z, 0f, blow.Way.X);
        float high = 0.2f + 0.45f * MathF.Min(2f, me.Tall);
        body.Feet += Vector3.UnitY * (high * up * (1f + 0.3f * MathF.Sin(way * 5f))) + across * (blow.Batters * side * up);
        body.Roll += 1.1f * side * up;
        body.Spin += 0.7f * MathF.Sin(way * 2.4f) * up;
        body.Airborne |= up > 0.02f;
        body.Reel = 0.25f * up;
        return true;
    }
}
