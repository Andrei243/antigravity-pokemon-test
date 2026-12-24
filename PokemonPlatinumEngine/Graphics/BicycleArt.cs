using System;
using System.Collections.Concurrent;
using System.Numerics;
using System.Threading.Tasks;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Where a bicycle's parts are, in the model units of the body it is made for (+z ahead, the ground at nought): what the
/// sculpt is built from and what its rider's hands and feet are put on.
/// </summary>
internal sealed record BicycleShape(float WheelRadius, float Tyre, float Tube, float FrontAxle, float BackAxle,
    Vector3 Crank, float CrankArm, float PedalOut, Vector3 Saddle, Vector3 Head, Vector3 HeadLow, Vector3 Grip)
{
    /// <summary>The distance a whole turn of a wheel rides.</summary>
    public float Girth => MathF.Tau * WheelRadius;

    /// <summary>A pedal's middle with the crank turned: the left one up at nought and going ahead, the right across from it.</summary>
    public Vector3 Pedal(float turn, bool left)
    {
        float a = turn * MathF.Tau, side = left ? 1f : -1f;
        return Crank + new Vector3(side * PedalOut, side * CrankArm * MathF.Cos(a), side * CrankArm * MathF.Sin(a));
    }
}

/// <summary>A bicycle's pieces, meshed, and (once drawn) on the GPU.</summary>
internal sealed class BicycleModel
{
    public required BicycleShape Shape;
    public SdfMesh Frame = new(), Wheel = new(), Saddle = new(), Crank = new();
    public SdfMesh FrameShell = new(), WheelShell = new(), SaddleShell = new(), CrankShell = new();
    internal SkinnedModel?[]? Bodies, Outlines;
}

/// <summary>
/// The bicycles ridden on the grid (style guide, "Characters", "On a bicycle"): Platinum's and Emerald's two, of our own
/// design, sculpted with the SDF kit for each kit of people and meshed once in the background; the wheels, the saddle and
/// the crank are pieces of their own, so the wheels and the pedals turn and the saddle stands under whoever rides.
/// Sculpting, meshing and placing are GPU-free.
/// </summary>
internal static class BicycleArt
{
    /// <summary>The bicycle under a chibi rider, in the Kid build's units.</summary>
    public static readonly BicycleShape Chibi = new(0.17f, 0.030f, 0.026f, 0.30f, -0.29f,
        new Vector3(0, 0.185f, -0.02f), 0.062f, 0.085f, new Vector3(0, 0.425f, -0.09f),
        new Vector3(0, 0.50f, 0.185f), new Vector3(0, 0.37f, 0.225f), new Vector3(0.15f, 0.575f, 0.165f));

    /// <summary>The bicycle under a grown rider, in a grown adult's units (<see cref="GrownAnimation.Legs.Size"/>).</summary>
    public static readonly BicycleShape Grown = new(0.27f, 0.026f, 0.022f, 0.46f, -0.46f,
        new Vector3(0, 0.27f, -0.03f), 0.123f, 0.10f, new Vector3(0, 0.74f, -0.24f),
        new Vector3(0, 0.80f, 0.28f), new Vector3(0, 0.60f, 0.34f), new Vector3(0.185f, 0.87f, 0.28f));

    /// <summary>Tiles ridden for a turn of the crank: at a bicycle's easy pace, and in top gear or on the Mach Bike.</summary>
    public const float CrankStride = 4f, CrankStrideFast = 6f;

    /// <summary>How far the bicycle tips off a ramp or a ledge, in radians: its front up as it leaves, down as it lands.</summary>
    public const float HopTilt = 0.26f;

    private const float OutlineWidth = 0.010f;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static readonly Color Cream = Rgb(240, 230, 206), Tyre = Rgb(44, 44, 52), Steel = Rgb(176, 184, 196), Brown = Rgb(96, 64, 46), Dark = Rgb(58, 60, 72);

    /// <summary>The frame's colour, by the bicycle.</summary>
    public static Color PaintOf(BikeKind kind) => kind switch
    {
        BikeKind.Mach => Rgb(44, 92, 196),
        BikeKind.Acro => Rgb(240, 140, 36),
        _ => Rgb(40, 158, 152)
    };

    public static BicycleShape ShapeOf(CharacterKit kit) => kit == CharacterKit.Grown ? Grown : Chibi;

    // ------------------------------------------------------------------ sculpting

    private static Quaternion AlongX => Quaternion.CreateFromAxisAngle(Vector3.UnitZ, MathF.PI / 2f);

    private static string NameOf(CharacterKit kit, BikeKind kind, string piece) => $"bicycle {kit} {kind} {piece}";

    /// <summary>The frame: its tubes, the fork, the bars with their grips, and the town bike's mudguards and lamp.</summary>
    public static SdfModel FrameModel(CharacterKit kit, BikeKind kind)
    {
        var s = ShapeOf(kit);
        var m = new SdfModel(NameOf(kit, kind, "frame")) { ColorSharpness = 0.92f };
        const SurfaceMaterial paint = SurfaceMaterial.Plastic, metal = SurfaceMaterial.Metal;
        var colour = PaintOf(kind);
        float t = s.Tube, thin = t * 0.72f, blend = t * 0.4f;
        var back = new Vector3(0, s.WheelRadius, s.BackAxle);
        var front = new Vector3(0, s.WheelRadius, s.FrontAxle);
        var seat = Vector3.Lerp(s.Crank, s.Saddle, 0.72f);
        // The diamond (the town bike's top tube runs low from the seat to the head), the head tube and the seat tube
        m.Capsule(s.HeadLow, s.Crank, t, t, colour, 0, blend, paint);
        m.Capsule(s.Crank, seat, t, thin, colour, 0, blend, paint);
        m.Capsule(Vector3.Lerp(s.Head, s.HeadLow, 0.35f), kind == BikeKind.Bicycle ? Vector3.Lerp(s.Crank, seat, 0.62f) : seat, t * 0.9f, t * 0.9f, colour, 0, blend, paint);
        m.Capsule(s.Head, s.HeadLow, t * 1.1f, t * 1.1f, colour, 0, blend, paint);
        float gap = s.Tyre + thin * 0.9f;
        foreach (float side in new[] { -1f, 1f })
        {
            var out_ = new Vector3(side * gap, 0, 0);
            m.Capsule(s.HeadLow + out_ * 0.8f, front + out_, thin, thin * 0.85f, kind == BikeKind.Mach ? colour : Steel, 0, blend, metal);
            m.Capsule(s.Crank + out_ * 0.8f, back + out_, thin, thin * 0.85f, colour, 0, blend, paint);
            m.Capsule(seat + out_ * 0.6f, back + out_, thin, thin * 0.85f, colour, 0, blend, paint);
        }
        // The fork's crown over the wheel, the stem and the bars: swept back to the grips, risen high on the stunt bike
        m.Capsule(s.HeadLow - new Vector3(gap, 0, 0), s.HeadLow + new Vector3(gap, 0, 0), thin, thin, colour, 0, blend, paint);
        var stem = new Vector3(0, kind == BikeKind.Acro ? s.Head.Y + t : s.Grip.Y, s.Head.Z + (s.Head.Z - s.HeadLow.Z) * 0.25f + t);
        m.Capsule(s.Head, stem, thin, thin, Steel, 0, blend, metal);
        foreach (float side in new[] { -1f, 1f })
        {
            var grip = s.Grip with { X = s.Grip.X * side };
            m.Capsule(stem, grip - new Vector3(side * t * 0.8f, 0, 0), thin, thin, Steel, 0, blend, metal);
            m.Capsule(grip - new Vector3(side * t, 0, 0), grip + new Vector3(side * t * 1.1f, 0, 0), t, t, kind == BikeKind.Bicycle ? Brown : Dark, 0, 0f, SurfaceMaterial.Leather);
        }
        if (kind == BikeKind.Acro) // the crossbar between the high bars
            m.Capsule(Vector3.Lerp(stem, s.Grip, 0.55f), Vector3.Lerp(stem, s.Grip with { X = -s.Grip.X }, 0.55f), thin * 0.9f, thin * 0.9f, Steel, 0, 0f, metal);
        if (kind == BikeKind.Bicycle)
        {
            // A lamp before the head tube, and a mudguard's arc over each wheel
            var lamp = Vector3.Lerp(s.Head, s.HeadLow, 0.35f) + new Vector3(0, 0, t * 2.2f);
            m.Sphere(lamp, t * 1.35f, Rgb(255, 214, 120), 0, 0f, paint);
            foreach (var axle in new[] { back, front })
            {
                const int steps = 7;
                float ring = s.WheelRadius + thin * 0.9f;
                float from = axle == back ? 0.35f : 0.75f, to = axle == back ? 2.9f : 2.25f;
                Vector3 On(int i)
                {
                    float a = from + (to - from) * i / steps;
                    return axle + new Vector3(0, MathF.Sin(a) * ring, MathF.Cos(a) * ring);
                }
                for (int i = 0; i < steps; i++)
                    foreach (float side in new[] { -1f, 1f })
                        m.Capsule(On(i) + new Vector3(side * s.Tyre * 0.7f, 0, 0), On(i + 1) + new Vector3(side * s.Tyre * 0.7f, 0, 0), thin * 0.85f, thin * 0.85f, Cream, 0, 0f, paint);
            }
        }
        return m;
    }

    /// <summary>A wheel round its own axle (the x axis) at the origin: a tyre and four spokes, or the racer's solid disc with its two dark wedges; the same after half a turn.</summary>
    public static SdfModel WheelModel(CharacterKit kit, BikeKind kind)
    {
        var s = ShapeOf(kit);
        var m = new SdfModel(NameOf(kit, kind, "wheel")) { ColorSharpness = 0.92f };
        float tyre = kind == BikeKind.Acro ? s.Tyre * 1.25f : s.Tyre;
        m.Torus(Vector3.Zero, s.WheelRadius - tyre, tyre, Tyre, 0, 0f, SurfaceMaterial.Leather, AlongX);
        float inner = s.WheelRadius - tyre * 1.6f;
        if (kind == BikeKind.Mach)
        {
            m.Cylinder(Vector3.Zero, inner, s.Tyre * 0.55f, s.Tyre * 0.2f, Rgb(226, 230, 238), 0, 0f, SurfaceMaterial.Metal, AlongX);
            foreach (float side in new[] { -1f, 1f })
                m.Paint(m.Ellipsoid(new Vector3(0, 0, side * inner * 0.62f), new Vector3(s.Tyre * 2f, inner * 0.3f, inner * 0.45f), Dark, 0));
            return m;
        }
        float spoke = MathF.Max(s.Tube * 0.42f, 0.008f);
        m.Torus(Vector3.Zero, inner, spoke, Steel, 0, 0f, SurfaceMaterial.Metal, AlongX);
        for (int i = 0; i < 4; i++)
        {
            float a = i * MathF.Tau / 4f;
            m.Capsule(Vector3.Zero, new Vector3(0, MathF.Sin(a), MathF.Cos(a)) * inner, spoke, spoke, Steel, 0, 0f, SurfaceMaterial.Metal);
        }
        m.Cylinder(Vector3.Zero, spoke * 2.2f, s.Tyre + s.Tube * 0.5f, 0.004f, Steel, 0, 0f, SurfaceMaterial.Metal, AlongX);
        return m;
    }

    /// <summary>The saddle on its post, the saddle's top at the origin, the post running down into the seat tube.</summary>
    public static SdfModel SaddleModel(CharacterKit kit, BikeKind kind)
    {
        var s = ShapeOf(kit);
        var m = new SdfModel(NameOf(kit, kind, "saddle")) { ColorSharpness = 0.9f };
        float k = kit == CharacterKit.Grown ? 1.05f : 0.75f;
        var leather = kind == BikeKind.Bicycle ? Brown : Dark;
        m.Ellipsoid(new Vector3(0, -0.032f, -0.03f) * k, new Vector3(0.085f, 0.032f, 0.075f) * k, leather, 0, 0f, SurfaceMaterial.Leather);
        m.Capsule(new Vector3(0, -0.034f, 0f) * k, new Vector3(0, -0.036f, 0.11f) * k, 0.032f * k, 0.018f * k, leather, 0, 0.02f, SurfaceMaterial.Leather);
        var down = Vector3.Normalize(s.Crank - s.Saddle) * Vector3.Distance(s.Crank, s.Saddle) * 0.55f;
        m.Capsule(new Vector3(0, -0.04f * k, 0), down, s.Tube * 0.6f, s.Tube * 0.6f, Steel, 0, 0f, SurfaceMaterial.Metal);
        return m;
    }

    /// <summary>The crank round its own axle at the origin, the left arm up: a chainring, two arms and two pedals.</summary>
    public static SdfModel CrankModel(CharacterKit kit, BikeKind kind)
    {
        var s = ShapeOf(kit);
        var m = new SdfModel(NameOf(kit, kind, "crank")) { ColorSharpness = 0.92f };
        float arm = s.Tube * 0.62f, gap = s.Tube * 1.5f;
        m.Cylinder(new Vector3(-gap, 0, 0), s.CrankArm * 0.62f, s.Tube * 0.3f, 0.003f, Steel, 0, 0f, SurfaceMaterial.Metal, AlongX);
        m.Capsule(new Vector3(-gap, 0, 0), new Vector3(gap, 0, 0), arm, arm, Steel, 0, 0f, SurfaceMaterial.Metal);
        foreach (float side in new[] { -1f, 1f })
        {
            var end = new Vector3(side * gap, side * s.CrankArm, 0);
            m.Capsule(new Vector3(side * gap, 0, 0), end, arm, arm, Steel, 0, 0f, SurfaceMaterial.Metal);
            m.Capsule(end, end with { X = side * (s.PedalOut + s.Tube) }, s.Tube * 0.75f, s.Tube * 0.75f, Dark, 0, 0f, SurfaceMaterial.Leather);
        }
        return m;
    }

    // ------------------------------------------------------------------ making

    private static readonly ConcurrentDictionary<(CharacterKit, BikeKind), Lazy<BicycleModel>> models = new();
    private static readonly ConcurrentDictionary<(CharacterKit, BikeKind), Task> building = new();

    private static Lazy<BicycleModel> Of(CharacterKit kit, BikeKind kind) => models.GetOrAdd((kit, kind), k => new Lazy<BicycleModel>(() => Build(k.Item1, k.Item2)));

    /// <summary>The bicycle if it has been made; otherwise starts making it in the background and gives null. Never waits.</summary>
    public static BicycleModel? TryGet(CharacterKit kit, BikeKind kind)
    {
        var made = Of(kit, kind);
        if (made.IsValueCreated) return made.Value;
        building.GetOrAdd((kit, kind), _ => Task.Run(() => made.Value));
        return null;
    }

    /// <summary>The bicycle made now, waiting for a build in progress: a tool's, or for a sprite once <see cref="TryGet"/> has given it.</summary>
    public static BicycleModel Get(CharacterKit kit, BikeKind kind) => Of(kit, kind).Value;

    /// <summary>Sculpts and meshes every piece and its outline shell (no GPU calls).</summary>
    internal static BicycleModel Build(CharacterKit kit, BikeKind kind)
    {
        float cell = kit == CharacterKit.Grown ? 1f / 110f : 1f / 130f;
        SdfModel frame = FrameModel(kit, kind), wheel = WheelModel(kit, kind), saddle = SaddleModel(kit, kind), crank = CrankModel(kit, kind);
        // Only a grown region's bicycle is drawn as itself with an outline; the chibi one is outlined as a sprite is
        SdfMesh Shell(SdfModel m) => kit == CharacterKit.Grown ? SdfCache.Get(m, cell * 1.25f, OutlineWidth) : new SdfMesh();
        return new BicycleModel
        {
            Shape = ShapeOf(kit),
            Frame = SdfCache.Get(frame, cell), Wheel = SdfCache.Get(wheel, cell), Saddle = SdfCache.Get(saddle, cell), Crank = SdfCache.Get(crank, cell),
            FrameShell = Shell(frame), WheelShell = Shell(wheel), SaddleShell = Shell(saddle), CrankShell = Shell(crank)
        };
    }

    // ------------------------------------------------------------------ the rider

    /// <summary>
    /// How a rig sits its bicycle: how far the rider is moved in the bicycle's space so that the feet are on the pedals
    /// (nought for the chibi kit, whose clip is made on the bicycle), the bicycle's size beside its sculpt, and where the
    /// saddle's top is, all in the rig's model units.
    /// </summary>
    public static (Vector3 Shift, float Size, Vector3 Saddle) SeatOf(CharacterRig rig)
    {
        if (rig.Style.Kit != CharacterKit.Grown)
        {
            float k = SizeOf(rig.Skeleton);
            return (Vector3.Zero, k, Chibi.Saddle * k);
        }
        // The grown clip turns the ankles round a crank of its own (GrownAnimation.BicycleCrankOf): the soles, a foot's
        // height under them and the ball a little ahead, are put on the pedals
        float size = GrownAnimation.LegsOf(rig.Skeleton).Size;
        float sole = rig.Skeleton[HumanBones.FootL].Joint.Y;
        var shift = Grown.Crank * size - GrownAnimation.BicycleCrankOf(rig.Skeleton) + new Vector3(0, sole + 0.015f * size, -0.06f * size);
        return (shift, size, GrownAnimation.BicycleSeatOf(rig.Skeleton) + shift);
    }

    /// <summary>A chibi body's size beside the Kid build's, by its hips.</summary>
    public static float SizeOf(Skeleton sk) => sk[HumanBones.Hips].Joint.Y / 0.40f;

    /// <summary>
    /// The chibi rider (style guide, "On a bicycle"): on the saddle, leaning to the bars (further when
    /// <paramref name="low"/>), the hands on the grips and the soles on the pedals of a crank turned by
    /// <paramref name="turn"/>, each limb solved to its place. Over the idle, whose arms and head it replaces.
    /// </summary>
    public static void Ride(CharacterRig rig, float turn, bool low, SkeletonPose pose)
    {
        var sk = rig.Skeleton;
        float k = SizeOf(sk);
        pose.Reset();
        // The hips over the saddle: the hip joints stand a seat's flesh over its top
        var hip = sk[HumanBones.ThighL].Joint;
        pose.Offset[HumanBones.Root] = new Vector3(0, Chibi.Saddle.Y * k + 0.065f * k - hip.Y, Chibi.Saddle.Z * k + 0.005f * k - hip.Z);
        float lean = low ? 0.62f : 0.3f;
        pose.Turn(HumanBones.Spine, lean);
        // (the head up to see the way, tipped a little to the camera as the walk's is)
        pose.Turn(HumanBones.Head, low ? -0.52f : -0.26f);
        pose.Turn(HumanBones.Hair, low ? 0.2f : 0.08f);
        pose.Turn(HumanBones.Skirt, -0.75f);

        foreach (bool left in new[] { true, false })
        {
            float side = left ? 1f : -1f;
            int thigh = left ? HumanBones.ThighL : HumanBones.ThighR, shin = left ? HumanBones.ShinL : HumanBones.ShinR, foot = left ? HumanBones.FootL : HumanBones.FootR;
            // The ankle over the pedal by the foot's height and a little behind it, so the ball is what presses
            var ankle = Chibi.Pedal(turn, left) * k + new Vector3(0, sk[foot].Joint.Y + 0.012f * k, -0.03f * k);
            ankle.X = side * MathF.Max(MathF.Abs(sk[foot].Joint.X), Chibi.PedalOut * 0.95f * k);
            Reach(sk, pose, thigh, shin, foot, ankle, new Vector3(side * 0.18f, 0.25f, 1f));
            Level(sk, pose, foot);

            int upper = left ? HumanBones.UpperArmL : HumanBones.UpperArmR, fore = left ? HumanBones.ForeArmL : HumanBones.ForeArmR, hand = left ? HumanBones.HandL : HumanBones.HandR;
            // The wrist behind and over the grip by most of a hand
            var wrist = new Vector3(side * Chibi.Grip.X, Chibi.Grip.Y + 0.022f, Chibi.Grip.Z - 0.034f) * k;
            Reach(sk, pose, upper, fore, hand, wrist, new Vector3(side * 0.8f, -1f, -0.2f));
        }
    }

    // Where a bone's parent takes the sculpted model, and how it turns it
    private static (Matrix4x4 Place, Quaternion Turn) Above(Skeleton sk, SkeletonPose pose, int bone)
    {
        var place = Matrix4x4.Identity;
        var turn = Quaternion.Identity;
        for (int b = sk[bone].Parent; b >= 0; b = sk[b].Parent)
        {
            var j = sk[b].Joint;
            place *= Matrix4x4.CreateTranslation(-j) * Matrix4x4.CreateFromQuaternion(pose.Rotation[b]) * Matrix4x4.CreateTranslation(j + pose.Offset[b]);
            turn = pose.Rotation[b] * turn;
        }
        return (place, turn);
    }

    /// <summary>
    /// Turns a limb's two bones so that its end's joint is at <paramref name="target"/> (model space), the middle joint
    /// bent toward <paramref name="bend"/>; a target past its reach is reached for with the limb straight.
    /// </summary>
    internal static void Reach(Skeleton sk, SkeletonPose pose, int upper, int lower, int end, Vector3 target, Vector3 bend)
    {
        var (place, turn) = Above(sk, pose, upper);
        if (!Matrix4x4.Invert(place, out var undo)) return;
        var to = Vector3.Transform(target, undo);
        var way = Vector3.Transform(bend, Quaternion.Inverse(turn));
        Vector3 j = sk[upper].Joint, k = sk[lower].Joint, e = sk[end].Joint;
        float a = Vector3.Distance(j, k), b = Vector3.Distance(k, e);
        var line = to - j;
        float d = Math.Clamp(line.Length(), MathF.Abs(a - b) + 1e-3f, (a + b) * 0.999f);
        var along = Vector3.Normalize(line);
        var across = Vector3.Normalize(way - along * Vector3.Dot(way, along));
        float x = (a * a - b * b + d * d) / (2f * d);
        var middle = j + along * x + across * MathF.Sqrt(MathF.Max(0f, a * a - x * x));
        var first = GrownAnimation.FromTo(k - j, middle - j);
        var onward = Vector3.Transform(j + along * d - middle, Quaternion.Inverse(first));
        pose.Rotation[upper] = first;
        pose.Rotation[lower] = GrownAnimation.FromTo(e - k, onward);
    }

    // A foot kept as level as it was sculpted, whatever the leg does
    private static void Level(Skeleton sk, SkeletonPose pose, int foot) =>
        pose.Rotation[foot] = Quaternion.Normalize(Quaternion.Inverse(Above(sk, pose, foot).Turn));

    // ------------------------------------------------------------------ placing and drawing

    /// <summary>How the bicycle and its rider are tipped at a moment of a hop (0 or 1 for none), about a point at the height of the hips.</summary>
    public static Matrix4x4 Tilt(CharacterRig rig, float hop)
    {
        if (hop <= 0f || hop >= 1f) return Matrix4x4.Identity;
        var about = new Vector3(0, SeatOf(rig).Saddle.Y * rig.Scale, 0);
        return Matrix4x4.CreateTranslation(-about) * Matrix4x4.CreateRotationX(-HopTilt * MathF.Cos(hop * MathF.PI)) * Matrix4x4.CreateTranslation(about);
    }

    /// <summary>Where the rider's own root goes, given the bicycle's: moved onto the saddle.</summary>
    public static Matrix4x4 RiderRoot(CharacterRig rig, Matrix4x4 root) => Matrix4x4.CreateTranslation(SeatOf(rig).Shift * rig.Scale) * root;

    private static readonly Matrix4x4[] Skin = { Matrix4x4.Identity };

    /// <summary>
    /// Draws the bicycle under <paramref name="rig"/> in a pass, its foot at <paramref name="root"/>, the crank and the
    /// wheels turned by <paramref name="crank"/> and <paramref name="wheel"/> turns.
    /// </summary>
    public static void Draw(RenderContext context, BicycleModel m, CharacterRig rig, Matrix4x4 root, float crank, float wheel, CharacterPass pass)
    {
        bool outline = pass == CharacterPass.Outline;
        if (outline && m.FrameShell.VertexCount == 0) return;
        m.Bodies ??= Array.ConvertAll(new[] { m.Frame, m.Wheel, m.Saddle, m.Crank }, x => SkinnedModel.Upload(x, 1))!;
        if (outline) m.Outlines ??= Array.ConvertAll(new[] { m.FrameShell, m.WheelShell, m.SaddleShell, m.CrankShell }, x => SkinnedModel.Upload(x, 1))!;
        var pieces = outline ? m.Outlines! : m.Bodies;
        var (_, size, saddle) = SeatOf(rig);
        var s = m.Shape;
        // (a wheel rolling ahead turns over its top toward +z: about +x)
        var world = Matrix4x4.CreateScale(size * rig.Scale) * root;
        var rolling = Matrix4x4.CreateRotationX(wheel % 1f * MathF.Tau);
        var material = pass switch { CharacterPass.Depth => context.DepthSkinned, CharacterPass.Outline => context.OutlineSkinned, _ => context.ToonSkinned };
        if (outline)
        {
            context.Shaders.SetOutlineWidth(0f);
            Rlgl.DrawRenderBatchActive();
            Rlgl.EnableBackfaceCulling();
            Rlgl.SetCullFace(0);
        }
        pieces[0]!.Draw(material, Skin, world);
        pieces[1]!.Draw(material, Skin, rolling * Matrix4x4.CreateTranslation(0, s.WheelRadius, s.FrontAxle) * world);
        pieces[1]!.Draw(material, Skin, rolling * Matrix4x4.CreateTranslation(0, s.WheelRadius, s.BackAxle) * world);
        pieces[2]!.Draw(material, Skin, Matrix4x4.CreateTranslation(saddle / size) * world);
        pieces[3]!.Draw(material, Skin, Matrix4x4.CreateRotationX(crank * MathF.Tau) * Matrix4x4.CreateTranslation(s.Crank) * world);
        if (outline) Rlgl.SetCullFace(1);
    }
}
