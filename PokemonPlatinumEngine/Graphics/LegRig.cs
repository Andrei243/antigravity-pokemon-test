using System;
using System.Numerics;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The joints of a model on four legs (2027-01-02; style guide, "Open world", "Four legs"). A sculpt's leg is one bone from
/// the body to the hoof, which a walk could only swing like a stick; as the file is read each leg is cut at the joints a
/// horse's has (the knee and the fetlock before, the stifle, the hock and the fetlock behind), the neck from the body and
/// the tail in two (<see cref="ImportedModels"/>, "the legs' joints"), and the vertices shared out anew along them. With
/// nothing asked of it the parts of a leg go as the one bone did; given a <see cref="GaitPose"/> it is posed here: each foot
/// set where the gait has it on the ground, the leg bent to reach it, the body, neck and tail over them. GPU-free.
/// </summary>
internal sealed class LegRig
{
    /// <summary>One leg: its joints from the body down to the fetlock in the straightened model, the toe's tip ahead of the fetlock, and the bones its parts are.</summary>
    internal sealed class Leg
    {
        public bool Hind, Left;
        public Vector3[] Joints = Array.Empty<Vector3>();
        public float Toe;
        public int[] Parts = Array.Empty<int>();
    }

    public Leg[] Legs = Array.Empty<Leg>();

    /// <summary>The height of the elbow over the ground, which a gait's lengths are in.</summary>
    public float Reach;

    /// <summary>From the model as it was sculpted to the model facing straight ahead: many are turned a little to show their side.</summary>
    public Matrix4x4 Straight = Matrix4x4.Identity;

    public Vector3 Centre, NeckJoint, HeadJoint, TailJoint, TailMiddle;
    public Vector3[] EarJoints = new Vector3[2];

    /// <summary>The crest of the neck where its mane hangs from: a quarter of the way up it, and three quarters.</summary>
    public Vector3[] ManeJoints = new Vector3[2];

    /// <summary>What each bone of the rig follows here: one of the parts below, a leg's from <see cref="FirstLeg"/> on.</summary>
    public int[] Follows = Array.Empty<int>();

    public const int Body = 0, Neck = 1, Head = 2, EarL = 3, EarR = 4, Tail = 5, TailEnd = 6, Mane = 7, FirstLeg = 11;

    /// <summary>A bone of the rig that goes with the body itself: what a rider's seat is carried by.</summary>
    public int BodyBone;

    private Matrix4x4[] parts = Array.Empty<Matrix4x4>();
    private const float Tau = MathF.PI * 2f;

    /// <summary>Poses the model by its gait: fills one matrix a bone of the rig.</summary>
    public void Pose(in GaitPose p, Span<Matrix4x4> skin)
    {
        if (parts.Length == 0) parts = new Matrix4x4[FirstLeg + Legs.Length * 4];
        var shape = GaitShape.At(p.Gait);
        float go = Smooth(Math.Clamp(p.Moving, 0f, 1f)), still = 1f - go, L = Reach, f = p.Phase;
        float fast = Math.Clamp(p.Gait / 3f, 0f, 1f);
        static float Wave(float turns) => MathF.Cos(Tau * turns);

        // What it does standing: it breathes, shifts its weight from one side to the other, rests a hind foot on its toe,
        // looks about, dips its head, flicks an ear and its tail
        float seed = p.Seed;
        double now = p.Time + seed * 53.0;
        float breath = (float)Math.Sin(now * 1.55);
        long turn = (long)Math.Floor(now / 7.0);
        float into = (float)(now / 7.0 - turn);
        float Roll(uint what, long of) => (SplitMix.Mix((uint)(seed * 1048576f), unchecked((uint)of), what) >> 8) / (float)(1 << 24);
        float Held(float from, float to) => Smooth(Math.Clamp(into / from, 0f, 1f)) * Smooth(Math.Clamp((1f - into) / to, 0f, 1f));
        float Look(long of) => Roll(1, of) < 0.35f ? 0f : (Roll(2, of) - 0.5f) * 1.0f;
        float look = (Look(turn - 1) + (Look(turn) - Look(turn - 1)) * Smooth(Math.Clamp(into * 5f, 0f, 1f))) * still;
        float dip = (Roll(3, turn) > 0.66f ? Held(0.2f, 0.2f) : 0f) * still;
        int resting = Roll(4, turn) < 0.55f ? (Roll(5, turn) < 0.5f ? 0 : 1) : -1;
        float rest = resting < 0 ? 0f : Held(0.12f, 0.1f) * still;
        float side = (resting < 0 ? 0f : resting == 0 ? -1f : 1f) * rest;

        // The body: up and down and rocking over its feet, pitched to the hill, leaning into the turn about its feet
        float up = L * go * (shape.Twice * Wave(2f * (f - shape.TwiceAt)) + shape.Once * Wave(f - shape.OnceAt) - shape.Low)
            + still * L * (0.004f * breath - 0.02f * rest);
        // (nose up as the hind feet land, nose down over the fore)
        float rock = -go * shape.Rock * Wave(f - shape.RockAt) - 0.07f * p.Surge * go;
        float hill = MathF.Atan(p.Slope.Y), across = MathF.Atan(p.Slope.X);
        float roll = go * (1f - fast) * 0.02f * Wave(f - 0.1f) + 0.03f * side;
        float crouch = L * 0.05f * MathF.Abs(MathF.Sin(hill));
        var about = new Vector3(0f, p.Slope.Y * Centre.Z, 0f);
        var body = Matrix4x4.CreateTranslation(-Centre) * Matrix4x4.CreateRotationX(rock - 0.9f * hill) * Matrix4x4.CreateRotationZ(roll + 0.5f * across)
            * Matrix4x4.CreateTranslation(Centre + about + new Vector3(0.012f * L * side + go * (1f - fast) * 0.02f * L * Wave(f - 0.35f), up - crouch, go * 0.03f * L * p.Surge))
            // (a lean to its left tips its back toward +X, its feet where they are)
            * Matrix4x4.CreateRotationZ(-p.Lean);
        parts[Body] = body;

        // The neck stretched out as it goes faster and pumped once a stride, or nodded with each fore foot of a walk
        float beats = p.Gait < 1f ? 2f : 1f;
        float nod = go * shape.Nod * Wave(beats * (f - shape.NodAt));
        float neck = go * (shape.Neck + 0.10f * MathF.Max(0f, p.Surge) - 0.16f * MathF.Max(0f, -p.Surge)) + nod + still * (0.02f * breath + 0.38f * dip) - 0.35f * rock + 0.25f * hill;
        parts[Neck] = At(NeckJoint, Turn(neck, 0.35f * look + 0.30f * p.Lean, 0f)) * body;
        float head = -0.55f * go * shape.Neck - 0.6f * nod + still * (-0.01f * breath + 0.12f * dip) - 0.35f * rock + 0.25f * hill + 0.1f * MathF.Max(0f, -p.Surge);
        parts[Head] = At(HeadJoint, Turn(head, 0.55f * look + 0.25f * p.Lean, 0f)) * parts[Neck];
        for (int e = 0; e < 2; e++)
        {
            // (laid back in a gallop, pricked and turning about otherwise, an ear flicked now and then)
            double t = now * 0.9 + e * 0.37;
            float flick = (float)(t - Math.Floor(t)) is var w && Roll(8 + (uint)e, (long)Math.Floor(t)) > 0.72f && w < 0.22f ? MathF.Sin(w / 0.22f * MathF.PI) : 0f;
            parts[EarL + e] = At(EarJoints[e], Turn(-0.55f * go * fast - 0.3f * flick, 0f, (e == 0 ? 1f : -1f) * 0.35f * flick)) * parts[Head];
        }

        // The mane: the locks' ends stream back and out from the crest the faster it goes, a wave running down them, and stir standing
        for (int m = 0; m < 4; m++)
        {
            bool upper = m >= 2;
            float out_ = (m & 1) == 0 ? 1f : -1f, late = upper ? 0f : 0.16f;
            float back = go * (0.16f + 0.62f * fast + (0.05f + 0.10f * fast) * Wave(beats * (f - 0.30f - late))) + still * 0.03f * (float)Math.Sin(now * 1.3 + m) + 0.12f * MathF.Max(0f, p.Surge);
            float apart = go * (0.04f + 0.12f * fast + 0.06f * fast * Wave(beats * (f - 0.05f - late))) + still * 0.02f * (float)Math.Sin(now * 1.7 + 2 * m);
            parts[Mane + m] = At(ManeJoints[upper ? 1 : 0], Turn(back - neck * 0.5f, 0f, out_ * apart)) * parts[Neck];
        }

        // The tail carried out behind the faster it goes, streaming with the stride; standing it swishes
        float swish = (float)Math.Sin(now * 1.9) * 0.10f + (Roll(6, turn) > 0.5f ? Held(0.3f, 0.3f) * (float)Math.Sin(now * 5.2) * 0.38f : 0f);
        float lift = go * (shape.Tail + 0.10f * Wave(beats * (f - 0.25f))) + still * 0.02f;
        float wag = still * swish + go * ((0.07f + 0.20f * fast) * Wave(f - 0.15f) - 0.5f * p.Lean);
        parts[Tail] = At(TailJoint, Turn((0.62f + 0.20f * fast) * lift, 0f, wag)) * body;
        parts[TailEnd] = At(TailMiddle, Turn(0.42f * lift + go * 0.12f * Wave(beats * (f - 0.42f)), 0f, 0.8f * wag + still * 0.3f * (float)Math.Sin(now * 5.2 - 0.9) * MathF.Abs(swish))) * parts[Tail];

        for (int i = 0; i < Legs.Length; i++)
        {
            var leg = Legs[i];
            float lands = leg.Hind ? (leg.Left ? shape.LeftHind : 0f) : leg.Left ? shape.LeftFore : shape.RightFore;
            bool rests = leg.Hind && resting == (leg.Left ? 0 : 1);
            PoseLeg(leg, FirstLeg + i * 4, p, shape, f - lands, go, rests ? rest : 0f, body);
        }

        for (int b = 0; b < skin.Length && b < Follows.Length; b++) skin[b] = Straight * parts[Follows[b]];
    }

    /// <summary>What the last pose did with the head, from the straightened model at rest.</summary>
    public Matrix4x4 HeadPosed => parts.Length == 0 ? Matrix4x4.Identity : parts[Head];

    /// <summary>When a leg's foot comes down, as a share of the stride.</summary>
    public static float LandsAt(Leg leg, in GaitShape shape)
    {
        float at = leg.Hind ? (leg.Left ? shape.LeftHind : 0f) : leg.Left ? shape.LeftFore : shape.RightFore;
        return at - MathF.Floor(at);
    }

    /// <summary>Where a foot comes down, in the straightened model: to its left and ahead of the middle.</summary>
    public Vector2 LandsOn(Leg leg, in GaitPose p)
    {
        var fetlock = leg.Joints[^1];
        float middle = leg.Hind ? 0.06f * Reach : -0.03f * Reach;
        return new Vector2(fetlock.X * (1f - 0.35f * Math.Clamp(p.Gait / 3f, 0f, 1f)), fetlock.Z + middle + GaitShape.At(p.Gait).Down * p.Stride / 2f + 0.4f * leg.Toe);
    }

    /// <summary>One leg: its foot put where the gait has it, the joints bent to reach it.</summary>
    private void PoseLeg(Leg leg, int first, in GaitPose p, in GaitShape shape, float phase, float go, float rest, Matrix4x4 body)
    {
        var joints = leg.Joints;
        int last = joints.Length - 1;
        var fetlock = joints[last];
        float L = Reach;
        phase -= MathF.Floor(phase);
        float middle = leg.Hind ? 0.06f * L : -0.03f * L;
        var (z, y, pitch) = Foot(leg, shape, phase, p.Stride, middle, L);
        // (what the stride has of it comes in with the going; a hind foot at rest stands on its toe, drawn a little up under it)
        z *= go;
        y = fetlock.Y + (y - fetlock.Y) * go;
        pitch *= go;
        if (rest > 0f)
        {
            pitch += 0.62f * rest;
            (float sin, float cos) = MathF.SinCos(0.62f * rest);
            y += leg.Toe * sin + fetlock.Y * (cos - 1f);
            z += 0.10f * L * rest;
        }
        float x = fetlock.X * (1f - 0.35f * go * Math.Clamp(p.Gait / 3f, 0f, 1f));
        z += fetlock.Z;
        // On the hill: the ground under this foot, the foot laid to it
        y += p.Slope.X * x + p.Slope.Y * z;
        var target = new Vector3(x, y, z);

        // The joint at the body goes with it, and a little after the foot, as a shoulder and a croup do
        var hip = Vector3.Transform(joints[0], body);
        hip.Z += Math.Clamp(0.16f * (target.Z - hip.Z), -0.13f * L, 0.13f * L);

        // The leg as two lengths: before, the forearm and the cannon; behind, the thigh and the cannon, which a horse's
        // tendons keep the one beside the other, and the gaskin between them
        Vector3 upper, lower;
        if (leg.Hind) (upper, lower) = (joints[1] - joints[0] + joints[3] - joints[2], joints[2] - joints[1]);
        else (upper, lower) = (joints[1] - joints[0], joints[2] - joints[1]);
        float a = new Vector2(upper.Z, upper.Y).Length(), b = new Vector2(lower.Z, lower.Y).Length();
        var to = target - hip;
        float far = to.Length(), most = (a + b) * 0.9985f;
        if (far > most)
        {
            // (further than it reaches: the shoulder drops to it)
            hip += to * ((far - most) / far);
            to = target - hip;
            far = most;
        }
        float aside = MathF.Atan2(to.X, -to.Y);
        float down = MathF.Sqrt(to.X * to.X + to.Y * to.Y);
        float way = MathF.Atan2(to.Z, down);
        far = MathF.Max(far, MathF.Abs(a - b) * 1.02f + 1e-4f);
        float bend = MathF.Acos(Math.Clamp((a * a + far * far - b * b) / (2f * a * far), -1f, 1f));
        float upperWay = way + bend;
        var knee = new Vector2(a * MathF.Sin(upperWay), -a * MathF.Cos(upperWay));
        var end = new Vector2(far * MathF.Sin(way), -far * MathF.Cos(way));
        float lowerWay = MathF.Atan2(end.X - knee.X, -(end.Y - knee.Y));
        float turnUpper = upperWay - MathF.Atan2(upper.Z, -upper.Y), turnLower = lowerWay - MathF.Atan2(lower.Z, -lower.Y);

        var at = hip;
        for (int j = 0; j < last; j++)
        {
            float turned = leg.Hind ? (j == 1 ? turnLower : turnUpper) : j == 0 ? turnUpper : turnLower;
            parts[first + j] = Matrix4x4.CreateTranslation(-joints[j]) * Matrix4x4.CreateRotationX(-turned) * Matrix4x4.CreateRotationZ(aside) * Matrix4x4.CreateTranslation(at);
            at = Vector3.Transform(joints[j + 1], parts[first + j]);
        }
        parts[first + last] = Matrix4x4.CreateTranslation(-fetlock) * Matrix4x4.CreateRotationX(pitch - MathF.Atan(p.Slope.Y)) * Matrix4x4.CreateRotationZ(MathF.Atan(p.Slope.X) + 0.5f * aside) * Matrix4x4.CreateTranslation(at);
    }

    /// <summary>
    /// Where a fetlock is through its cycle (it lands at 0), ahead of where it stands and over the ground, and how far the hoof
    /// is pitched (toe down). Down, the hoof lies flat and goes back with the ground, and at the last rolls over its toe; in
    /// the air it is folded up, carried through and let down as fast as the ground goes there.
    /// </summary>
    private static (float Z, float Y, float Pitch) Foot(Leg leg, in GaitShape shape, float phase, float stride, float middle, float L)
    {
        float height = leg.Joints[^1].Y, toe = leg.Toe, landed = middle + shape.Down * stride / 2f;
        const float Flat = 0.12f, Rolls = 0.62f, Comes = 0.16f;
        float down = shape.Down, off = shape.Off * 0.62f;
        (float Z, float Y, float Pitch) On(float at)
        {
            float share = at / down, pitch = 0f;
            if (share < Flat) pitch = -Comes * MathF.Pow(1f - share / Flat, 2f);
            else if (share > Rolls) pitch = off * MathF.Pow((share - Rolls) / (1f - Rolls), 1.8f);
            if (pitch <= 0f) return (landed - stride * at, height + toe * 0.4f * -pitch, pitch);
            // (the fetlock about the toe's tip, which stays where it is)
            (float sin, float cos) = MathF.SinCos(pitch);
            float z = -toe * cos + height * sin, y = height * cos + toe * sin;
            return (landed - stride * at + z + toe, y, pitch);
        }
        if (phase < down) return On(phase);
        const float e = 2e-3f;
        float air = 1f - down, w = (phase - down) / air, per = air / e;
        var (z0, y0, p0) = On(down - 1e-5f);
        var (zb, yb, pb) = On(down - e);
        var (z1, y1, p1) = On(0f);
        var (za, ya, _) = On(e);
        float lift = (leg.Hind ? shape.LiftHind : shape.LiftFore) * L, liftAt = leg.Hind ? 0.42f : 0.50f;
        float zNow = Hermite(w, 0f, z0, (z0 - zb) * per * 0.8f, 1f, z1, (za - z1) * per);
        float top = MathF.Max(height + lift, y0 + 0.02f * L);
        float yNow = w < liftAt ? Hermite(w, 0f, y0, MathF.Min((y0 - yb) * per, 2.5f * (top - y0) / liftAt), liftAt, top, 0f) : Hermite(w, liftAt, top, 0f, 1f, y1, (ya - y1) * per * 0.6f);
        float folded = shape.Off, foldAt = leg.Hind ? 0.30f : 0.36f;
        float pitchNow = w < foldAt ? Hermite(w, 0f, p0, Math.Clamp((p0 - pb) * per, 0f, 3f * MathF.Abs(folded - p0) / foldAt), foldAt, folded, 0f)
            : w < 0.88f ? Hermite(w, foldAt, folded, 0f, 0.88f, p1 - 0.05f, 0f) : Hermite(w, 0.88f, p1 - 0.05f, 0f, 1f, p1, 0f);
        return (zNow, yNow, pitchNow);
    }

    private static float Hermite(float x, float x0, float y0, float v0, float x1, float y1, float v1)
    {
        float h = x1 - x0, t = (x - x0) / h, t2 = t * t, t3 = t2 * t;
        return y0 * (2f * t3 - 3f * t2 + 1f) + v0 * h * (t3 - 2f * t2 + t) + y1 * (3f * t2 - 2f * t3) + v1 * h * (t3 - t2);
    }

    private static Matrix4x4 Turn(float pitch, float yaw, float roll) => Matrix4x4.CreateRotationZ(roll) * Matrix4x4.CreateRotationX(pitch) * Matrix4x4.CreateRotationY(yaw);

    private static Matrix4x4 At(Vector3 joint, Matrix4x4 turn) => Matrix4x4.CreateTranslation(-joint) * turn * Matrix4x4.CreateTranslation(joint);

    private static float Smooth(float t) => t * t * (3f - 2f * t);
}
