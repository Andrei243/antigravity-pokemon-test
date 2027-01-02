using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// How the walls and ceilings of the Distortion World are stood up in the picture (style guide, "The Distortion World", "Where
/// gravity turns"). To the rules a wall is a flat piece of the map laid out beside its floors (<see cref="Gravity"/>); here it
/// stands at the line of the floor it goes up from, and the whole world is turned about whoever walks there, so that what
/// they stand on is always the ground: coming near a wall it leans, with the step onto it it turns over, and on a ceiling
/// what was the floor is gone over their head. Everything turns about the line of sight (the way north), so a card that
/// faced the camera goes on facing it. A pure function of where the player stands and of the step they are taking. GPU-free.
/// </summary>
internal sealed class GravityView
{
    private readonly Gravity gravity;
    private readonly Matrix3x2[] placed;

    /// <summary>How far from a turning step the world begins to lean, in tiles, and how much of the turn it has leaned by there.</summary>
    public const float LeanFrom = 3.2f, LeanBy = 0.3f;

    /// <summary>How far the world is turned, in radians, counter-clockwise on the picture: nought is a floor as it lies everywhere else.</summary>
    public float Roll { get; private set; }

    /// <summary>Where the player's feet are among the floors as they lie, and the way their head points from straight up there, in radians.</summary>
    public Vector3 Feet { get; private set; }
    public float Body { get; private set; }

    /// <summary>Where the camera would stand over the map unfolded: what the void behind moves by.</summary>
    public float Unfolded { get; private set; }

    /// <summary>Whether anything is drawn otherwise than on a map with no walls.</summary>
    public bool Turned => Roll != 0f;

    private Matrix3x2 world = Matrix3x2.Identity;
    private readonly float drop;

    /// <param name="ground">The map's ground level: what its heights are drawn less by.</param>
    public GravityView(Gravity gravity, float ground)
    {
        this.gravity = gravity;
        drop = ground;
        placed = new Matrix3x2[gravity.Nets.Count];
        for (int i = 0; i < placed.Length; i++) placed[i] = Stood(gravity.Nets[i]);
    }

    // A wall's flat piece stood up among the floors: across and up alone, since its rows are the floor's own
    private Matrix3x2 Stood(GravityNet net)
    {
        float y = net.Level - drop;
        return net.Side switch
        {
            GravitySide.West => Matrix3x2.CreateTranslation(-(net.X + net.Cols), -y) * Matrix3x2.CreateRotation(-MathF.PI / 2f) * Matrix3x2.CreateTranslation(net.Edge, y),
            GravitySide.East => Matrix3x2.CreateTranslation(-net.X, -y) * Matrix3x2.CreateRotation(MathF.PI / 2f) * Matrix3x2.CreateTranslation(net.Edge, y),
            _ => Matrix3x2.CreateTranslation(-net.X, -y) * Matrix3x2.CreateRotation(MathF.PI / 2f) * Matrix3x2.CreateTranslation(net.On!.X + net.On.Cols, y) * Stood(net.On)
        };
    }

    /// <summary>The way a head points on a wall or a ceiling, from straight up over a floor, in radians.</summary>
    public static float UpOn(GravityNet? net) => net?.Side switch
    {
        null => 0f,
        GravitySide.West => -MathF.PI / 2f,
        GravitySide.East => MathF.PI / 2f,
        _ => MathF.PI
    };

    private static float Smooth(float t) => t <= 0f ? 0f : t >= 1f ? 1f : t * t * (3f - 2f * t);

    private (Matrix3x2 At, float Up, GravityNet? Net) On(float x, float z)
    {
        var net = gravity.At(x, z);
        if (net == null) return (Matrix3x2.Identity, 0f, null);
        for (int i = 0; i < placed.Length; i++) if (gravity.Nets[i] == net) return (placed[i], UpOn(net), net);
        return (Matrix3x2.Identity, 0f, null);
    }

    // How far the world is turned with someone at a place: upright for what they stand on, leaning toward each footing a step
    // near them leads to
    private float RollAt(float x, float z, GravityNet? net)
    {
        float up = UpOn(net), roll = -up;
        if (Core.Accessibility.ReduceMotion) return roll;
        foreach (var other in Others(net))
        {
            float near = float.MaxValue;
            foreach (var (from, to) in gravity.Ways)
                if (gravity.At(from.X + 0.5f, from.Y + 0.5f) == net && gravity.At(to.X + 0.5f, to.Y + 0.5f) == other)
                    near = MathF.Min(near, Vector2.Distance(new Vector2(from.X + 0.5f, from.Y + 0.5f), new Vector2(x, z)));
            roll += -(UpOn(other) - up) * LeanBy * (1f - Smooth(near / LeanFrom));
        }
        return roll;
    }

    private IEnumerable<GravityNet?> Others(GravityNet? net)
    {
        if (net != null) yield return null;
        foreach (var other in gravity.Nets) if (other != net) yield return other;
    }

    /// <summary>Stands the walls up and turns the world for a player at a point of the map.</summary>
    /// <param name="ground">The drawn height of what they stand on, as the map has it.</param>
    /// <param name="under">The drawn height of the ground at a point of the map: what a turning step leaves and comes to.</param>
    /// <param name="turning">The step they are taking, where it turns their footing (<see cref="Player.TurningOver"/>).</param>
    public void Look(float x, float z, float ground, Func<float, float, float> under, ((int X, int Y) From, (int X, int Y) To, float Progress)? turning)
    {
        if (turning is { } step)
        {
            float fx = step.From.X + 0.5f, fz = step.From.Y + 0.5f, tx = step.To.X + 0.5f, tz = step.To.Y + 0.5f, t = Smooth(step.Progress);
            var (from, fromUp, fromNet) = On(fx, fz);
            var (to, toUp, toNet) = On(tx, tz);
            var a = Vector2.Transform(new Vector2(fx, under(fx, fz)), from);
            var b = Vector2.Transform(new Vector2(tx, under(tx, tz)), to);
            // (the short way between two tiles that meet at a corner, a little off it)
            var at = Vector2.Lerp(a, b, t);
            Feet = new Vector3(at, fz + (tz - fz) * t);
            Body = fromUp + (toUp - fromUp) * t;
            Roll = Lerp(RollAt(fx, fz, fromNet), RollAt(tx, tz, toNet), t);
            Unfolded = Lerp(UnfoldedAt(fx, fromNet), UnfoldedAt(tx, toNet), t);
        }
        else
        {
            var (place, up, net) = On(x, z);
            Feet = new Vector3(Vector2.Transform(new Vector2(x, ground), place), z);
            Body = up;
            Roll = RollAt(x, z, net);
            Unfolded = UnfoldedAt(x, net);
        }
        // (a hair's breadth of a lean is none: the picture of a floor is then the one it always was, to the bit)
        if (MathF.Abs(Roll) < 0.002f) Roll = 0f;
        world = Roll == 0f ? Matrix3x2.Identity : Matrix3x2.CreateRotation(Roll, new Vector2(Feet.X, Feet.Y));
    }

    private static float Lerp(float a, float b, float t) => a + (b - a) * t;

    private static float UnfoldedAt(float x, GravityNet? net) => net?.Side switch
    {
        null => x,
        GravitySide.West => net.Edge - (net.X + net.Cols - x),
        GravitySide.East => net.Edge + (x - net.X),
        _ => net.On!.Edge + net.On.Cols + (x - net.X)
    };

    /// <summary>The matrix that puts a piece of the map where the picture has it: the floors, or a wall by its number.</summary>
    public Matrix4x4 Of(int net) => Deep(net < 0 ? world : placed[net] * world);

    private static Matrix4x4 Deep(Matrix3x2 m) => new(m.M11, m.M12, 0f, 0f, m.M21, m.M22, 0f, 0f, 0f, 0f, 1f, 0f, m.M31, m.M32, 0f, 1f);

    /// <summary>Which wall lies in a column of the map's chunks, or -1 for the floors.</summary>
    public int NetInChunk(int chunkX)
    {
        if (chunkX * Map.ChunkTiles < gravity.FloorWidth) return -1;
        for (int i = 0; i < placed.Length; i++) if (gravity.Nets[i].X / Map.ChunkTiles == chunkX) return i;
        return -1;
    }

    /// <summary>Whether a piece is drawn as the world is turned now: the floors until they are over one's head, and a ceiling only once it is under one's feet or nearly.</summary>
    public bool Shows(int net) => net < 0 ? MathF.Abs(Roll) < 1.9f : gravity.Nets[net].Side == GravitySide.Ceiling ? MathF.Abs(Roll) > 1.1f : true;

    /// <summary>Whether a piece lies more or less as ground does, as the world is turned now.</summary>
    public bool LiesFlat(int net) => MathF.Abs((net < 0 ? 0f : UpOn(gravity.Nets[net])) + Roll) < MathF.PI / 4f;

    /// <summary>Where a point of the map is in the picture, and how far whoever stands there leans, in radians.</summary>
    public (Vector3 At, float Lean) Place(Vector3 point)
    {
        var (at, up, _) = On(point.X, point.Z);
        return (new Vector3(Vector2.Transform(new Vector2(point.X, point.Y), at * world), point.Z), up + Roll);
    }

    /// <summary>Where a point about someone is in the picture: on the footing they stand on, though nothing of it lies under the point.</summary>
    public Vector3 PlaceBeside(Vector3 point, Vector3 whose)
    {
        var (at, _, _) = On(whose.X, whose.Z);
        return new Vector3(Vector2.Transform(new Vector2(point.X, point.Y), at * world), point.Z);
    }

    /// <summary>Where a point over the player's feet is in the picture, and how far they lean: through a turning step too, when they are on no tile of the map.</summary>
    /// <param name="over">How far over their feet it is, up their own body, and how far beside them.</param>
    public (Vector3 At, float Lean) Player(Vector2 over)
    {
        float lean = Body + Roll;
        var up = Vector2.Transform(over, Matrix3x2.CreateRotation(lean));
        return (Feet + new Vector3(up, 0f), lean);
    }
}
