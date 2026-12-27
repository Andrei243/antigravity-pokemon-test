using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>
/// The camera of a battle in real time (plan 49 · LB4; style guide, "A battle in real time"): high behind the player's
/// trainer, looking down at the ground between them and the foe while it is held in sight, and turned by the shoulders
/// once it is let go. It is the picture's alone: no rule reads it, and it goes by the frame's time. One unit is a metre.
/// GPU-free.
/// </summary>
public sealed class LiveCamera
{
    /// <summary>How far behind the trainer it stands, how far to their right and how high, with the foe near.</summary>
    public const float Back = 3.9f, Aside = 0.5f, Height = 4.7f;

    /// <summary>The vertical lens in degrees, on a 16:9 picture.</summary>
    public const float Lens = 46f;

    /// <summary>With the foe further off than this, it stands so much further back and higher for each metre more.</summary>
    public const float FarFrom = 7f, BackPerMetre = 0.28f, HigherPerMetre = 0.2f;

    /// <summary>However near the foe is, it looks at least this far past the trainer, so that the ground ahead stays in the picture.</summary>
    public const float LeastApart = 5f;

    /// <summary>A foe taller than this has the camera back and up by so much for each metre more, so that its head is in the picture.</summary>
    public const float TallFrom = 1.6f, BackForTall = 0.9f, HigherForTall = 0.35f;

    /// <summary>Nearer than this the way to the foe turns too fast to follow: the camera keeps the way it has.</summary>
    public const float TooNear = 1.2f;

    /// <summary>How far ahead of the trainer it looks with nobody held in sight.</summary>
    public const float LooksAhead = 3.5f;

    /// <summary>The half-lives of its ease after the trainer's steps and round to the foe, in seconds, and how fast the shoulders turn it, in radians a second.</summary>
    public const float StepsHalfLife = 0.07f, TurnsHalfLife = 0.14f, TurnRate = 100f * MathF.PI / 180f;

    /// <summary>Over a ball that has opened at the foe: so far before it, so high, and the half-life of its going there and back.</summary>
    public const float CloseBack = 3.1f, CloseHeight = 2.3f, CloseHalfLife = 0.16f;

    /// <summary>The way it looks along the ground, in radians: nought is +Z and a quarter turn +X, as the open world's.</summary>
    public float Yaw { get; private set; } = MathF.PI;

    public Vector3 Eye { get; private set; }
    public Vector3 Target { get; private set; }

    /// <summary>The way along the ground it looks, a metre long.</summary>
    public Vector3 Ahead => new(MathF.Sin(Yaw), 0f, MathF.Cos(Yaw));

    private Vector3 stand;
    private float apart = FarFrom, tall, close;
    private bool placed;

    /// <summary>A frame: the trainer's feet, the foe's while it is held in sight (null otherwise), how tall it is drawn, the shoulders (−1 to the left, 1 to the right), and whether it goes up close to the foe (a ball rocking there).</summary>
    public void Advance(float dt, Vector3 trainer, Vector3? foe, float foeTall = 0f, float shoulders = 0f, bool upClose = false)
    {
        float Ease(float halfLife) => placed ? 1f - MathF.Pow(0.5f, dt / halfLife) : 1f;
        stand += (trainer - stand) * Ease(StepsHalfLife);
        float ahead = LooksAhead * 2f;
        if (foe is { } at)
        {
            var way = at - trainer;
            ahead = new Vector2(way.X, way.Z).Length();
            if (ahead > TooNear || !placed) Yaw = Wrap(Yaw + Wrap(MathF.Atan2(way.X, way.Z) - Yaw) * Ease(TurnsHalfLife));
        }
        else Yaw = Wrap(Yaw - Math.Clamp(shoulders, -1f, 1f) * TurnRate * dt);
        apart += (Math.Max(LeastApart, ahead) - apart) * Ease(TurnsHalfLife);
        tall += (Math.Max(0f, foeTall - TallFrom) - tall) * Ease(TurnsHalfLife * 2f);
        placed = true;

        float over = Math.Max(0f, apart - FarFrom);
        var right = new Vector3(-Ahead.Z, 0f, Ahead.X);
        Eye = stand - Ahead * (Back + over * BackPerMetre + tall * BackForTall) + right * Aside + Vector3.UnitY * (Height + over * HigherPerMetre + tall * HigherForTall);
        Target = stand + Ahead * apart * 0.5f + Vector3.UnitY * (0.2f + tall * 0.35f);

        close += ((upClose && foe != null ? 1f : 0f) - close) * Ease(CloseHalfLife);
        if (close < 0.001f || foe is not { } there) return;
        Eye = Vector3.Lerp(Eye, there - Ahead * CloseBack + Vector3.UnitY * CloseHeight, close);
        Target = Vector3.Lerp(Target, there + Vector3.UnitY * 0.3f, close);
    }

    /// <summary>Where a point of the arena is on a 16:9 picture of this size, or null behind the camera.</summary>
    public Vector2? OnPicture(Vector3 point, float width, float height)
    {
        var forward = Vector3.Normalize(Target - Eye);
        var right = Vector3.Normalize(Vector3.Cross(forward, Vector3.UnitY));
        var up = Vector3.Cross(right, forward);
        var off = point - Eye;
        float depth = Vector3.Dot(off, forward);
        if (depth < 0.1f) return null;
        float half = MathF.Tan(Lens * MathF.PI / 360f) * depth;
        return new Vector2(width / 2f + Vector3.Dot(off, right) / half * height / 2f, height / 2f - Vector3.Dot(off, up) / half * height / 2f);
    }

    internal static float Wrap(float a)
    {
        while (a > MathF.PI) a -= MathF.Tau;
        while (a < -MathF.PI) a += MathF.Tau;
        return a;
    }
}
