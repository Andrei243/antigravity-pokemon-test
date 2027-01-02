using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>A flat quad of an effect that lies on the land: its shape and colour over the ground, bent to it as it is drawn.</summary>
/// <param name="At">The ground under its middle, in the world.</param>
/// <param name="Over">How far over the ground it lies, metres.</param>
/// <param name="Turn">Its turn about the upright, radians, as an <see cref="FxQuad"/> lying flat has it.</param>
internal readonly record struct LyingQuad(FxShape Shape, FxBlend Blend, Vector3 At, float Over, float Size, float Turn, Color Color);

/// <summary>
/// One transform that carries a battle's own space onto the land it is fought on (plan 50 · IP2; rulings, "Battles on the
/// land"). A battle on the land is worked out in the stage's own space, metres for units: the two stand on the stage's own
/// line, brought as near to one another as the land has them, about the stage's own middle, at the height of its platforms.
/// So a recipe that counts on the stage's ways (what hangs before a body, a room's grid, the box a rain falls in) finds
/// them as they were, and no recipe is written again. <b>Everything that is drawn passes through here</b>: turned to the
/// land's line, set at its middle, and lifted by the land: what is near the ground follows it, what is high up the
/// straight line between the two, so that a beam stays straight over a hump and a ring lies on it. Nothing is scaled, since
/// the recipes go by the bodies' own places and heights. GPU-free.
/// </summary>
internal sealed class BattleFrame
{
    /// <summary>How high the ground is in the battle's own space: a platform's top.</summary>
    public const float Floor = BattleStage.PlatformHeight;

    /// <summary>Up to this over the ground a point follows the land under it, and from there on less and less, to nothing at <see cref="Straight"/>, metres.</summary>
    public const float Hugs = 0.2f, Straight = 1.4f;

    /// <summary>A flat quad this near the ground lies on the land.</summary>
    public const float LiesUnder = 0.5f;

    /// <summary>The middle of the stage's line, on the ground, and the way along it from the foe back to the player's Pokémon.</summary>
    public static readonly Vector3 StageMiddle = (BattleStage.EnemySpot + BattleStage.PlayerSpot) * 0.5f;
    public static readonly Vector3 StageBack = Vector3.Normalize(BattleStage.PlayerSpot - BattleStage.EnemySpot);

    private const float Cell = (float)BattleGround.Cell;

    private readonly Func<float, float, float> height;
    private readonly Dictionary<(int, int), float> nodes = new();
    private readonly Matrix4x4 turn, back;

    /// <summary>Both Pokémon's feet on the land, and the middle of the line between them.</summary>
    public Vector3 Own { get; }
    public Vector3 Foe { get; }
    public Vector3 Middle { get; }

    /// <summary>How far apart the two stand along the ground, metres.</summary>
    public float Length { get; }

    /// <summary>How far the battle's space is turned about the upright to lie along the land's line, radians.</summary>
    public float Turned { get; }

    /// <param name="height">The land's height over a column.</param>
    public BattleFrame(Vector3 own, Vector3 foe, Func<float, float, float> height)
    {
        this.height = height;
        (Own, Foe) = (own, foe);
        Middle = (own + foe) * 0.5f;
        var line = new Vector2(own.X - foe.X, own.Z - foe.Z);
        Length = line.Length();
        Turned = Length < 1e-4f ? 0f : MathF.Atan2(line.X, line.Y) - MathF.Atan2(StageBack.X, StageBack.Z);
        turn = Matrix4x4.CreateRotationY(Turned);
        back = Matrix4x4.CreateRotationY(-Turned);
    }

    /// <summary>The frame of a place the finder gave, the two set down on the smooth of the land (their own heights are its grid's nearest).</summary>
    public static BattleFrame Of(BattlePlace place)
    {
        Vector3 On(OpenVec v) => new((float)v.X, (float)place.Height(v.X, v.Z), (float)v.Z);
        return new BattleFrame(On(place.Own), On(place.Foe), (x, z) => (float)place.Height(x, z));
    }

    /// <summary>Where a side's Pokémon stands in the battle's own space.</summary>
    public Vector3 Feet(BattleSide side) =>
        (StageMiddle + StageBack * (side == BattleSide.Player ? Length * 0.5f : -Length * 0.5f)) with { Y = Floor };

    // The land's points each asked for once: a battle asks after the same few squares every frame
    private float Node(int i, int k)
    {
        if (nodes.TryGetValue((i, k), out float y)) return y;
        return nodes[(i, k)] = height(i * Cell, k * Cell);
    }

    /// <summary>The land's height over a column of the world, smooth between the points of a half metre's grid.</summary>
    public float Height(float x, float z)
    {
        float gx = x / Cell, gz = z / Cell;
        int i = (int)MathF.Floor(gx), k = (int)MathF.Floor(gz);
        float u = gx - i, v = gz - k;
        float a = Node(i, k) + (Node(i + 1, k) - Node(i, k)) * u, b = Node(i, k + 1) + (Node(i + 1, k + 1) - Node(i, k + 1)) * u;
        return a + (b - a) * v;
    }

    // The straight line from the one's feet to the other's, level past them; by how far along the stage's line a point is
    private float Line(float along) => Length < 1e-4f ? Middle.Y : Foe.Y + (Own.Y - Foe.Y) * Math.Clamp(along / Length + 0.5f, 0f, 1f);

    // (let go of over a longer way where the land stands far over the line, past the end of a steep one: over 1.2 m alone, a
    // point higher up could be carried under one below it)
    private static float Hug(float over, float above)
    {
        float t = Math.Clamp((over - Hugs) / MathF.Max(Straight - Hugs, above * 1.7f), 0f, 1f);
        return 1f - t * t * (3f - 2f * t);
    }

    private float Lifted(float along, float x, float z, float over)
    {
        float line = Line(along), above = Height(x, z) - line;
        return line + above * Hug(over, above) + over;
    }

    /// <summary>A point of the battle's own space on the land.</summary>
    public Vector3 World(Vector3 p)
    {
        var flat = new Vector3(p.X - StageMiddle.X, 0f, p.Z - StageMiddle.Z);
        var way = Vector3.Transform(flat, turn);
        float x = Middle.X + way.X, z = Middle.Z + way.Z;
        return new Vector3(x, Lifted(Vector3.Dot(flat, StageBack), x, z, p.Y - Floor), z);
    }

    /// <summary>A place of the world in the battle's own space: what <see cref="World"/> carries to it.</summary>
    public Vector3 Local(Vector3 w)
    {
        var flat = Vector3.Transform(new Vector3(w.X - Middle.X, 0f, w.Z - Middle.Z), back);
        float along = Vector3.Dot(flat, StageBack), line = Line(along), land = Height(w.X, w.Z);
        // (its height over the ground is between its heights over the land and over the line: halved down to it)
        float low = w.Y - MathF.Max(line, land), high = w.Y - MathF.Min(line, land);
        for (int i = 0; i < 24 && high - low > 1e-5f; i++)
        {
            float mid = (low + high) * 0.5f;
            if (Lifted(along, w.X, w.Z, mid) < w.Y) low = mid;
            else high = mid;
        }
        return new Vector3(flat.X + StageMiddle.X, (low + high) * 0.5f + Floor, flat.Z + StageMiddle.Z);
    }

    /// <summary>A direction of the battle's own space on the land (turned, never bent).</summary>
    public Vector3 Way(Vector3 way) => Vector3.TransformNormal(way, turn);

    /// <summary>A direction of the land in the battle's own space: what <see cref="Way"/> turns to it.</summary>
    public Vector3 LocalWay(Vector3 way) => Vector3.TransformNormal(way, back);

    /// <summary>A body's matrix in the battle's own space (its feet or its middle where it was made to stand) set on the land.</summary>
    public Matrix4x4 Set(Matrix4x4 root)
    {
        var at = World(root.Translation);
        root.Translation = Vector3.Zero;
        return root * turn * Matrix4x4.CreateTranslation(at);
    }

    /// <summary>
    /// The effects of a frame carried onto the land: each quad's middle and each ribbon's points, their directions turned;
    /// a flat quad that lies at the ground goes to <paramref name="lying"/>, which is bent to it. The flash and the shake
    /// are the picture's and go with neither.
    /// </summary>
    public void Carry(FxList from, FxList into, List<LyingQuad> lying)
    {
        foreach (var quad in from.Quads)
        {
            var q = quad;
            bool up = MathF.Abs(q.Normal.Y) > 0.9f;
            if (q.Normal.Y > 0.85f && q.Center.Y - Floor < LiesUnder)
            {
                var at = World(q.Center);
                lying.Add(new LyingQuad(q.Shape, q.Blend, at with { Y = Height(at.X, at.Z) }, MathF.Max(0f, q.Center.Y - Floor), q.Size, q.Rotation + Turned, q.Color));
                continue;
            }
            q.Center = World(q.Center);
            if (q.Along != Vector3.Zero) q.Along = Way(q.Along);
            if (q.Normal != Vector3.Zero)
            {
                // (the drawing turns a level quad from the world's own x, which a turn of its normal says nothing of)
                if (up) q.Rotation += q.Normal.Y > 0f ? Turned : -Turned;
                q.Normal = Way(q.Normal);
            }
            into.Quads.Add(q);
        }
        foreach (var r in from.Ribbons)
            into.Ribbons.Add(new FxRibbon { Points = Array.ConvertAll(r.Points, World), Width = r.Width, Color = r.Color, Blend = r.Blend, Shape = r.Shape, Depth = r.Depth });
    }

    /// <summary>
    /// A corner of a lying quad (u and v each −1 to 1 across it), on the land: the way <see cref="FxRenderer"/> lays a level
    /// quad out, bent to the ground, a hair over it.
    /// </summary>
    public Vector3 Corner(in LyingQuad q, float u, float v)
    {
        float c = MathF.Cos(q.Turn), s = MathF.Sin(q.Turn);
        // (its own two axes there: north and west, turned by its rotation)
        float x = q.At.X + (-s * u - c * v) * q.Size, z = q.At.Z + (-c * u + s * v) * q.Size;
        return new Vector3(x, Height(x, z) + q.Over + LyingLift, z);
    }

    /// <summary>How far over the land's own points a lying quad is drawn, metres: the land is a mesh between them.</summary>
    public const float LyingLift = 0.05f;
}
