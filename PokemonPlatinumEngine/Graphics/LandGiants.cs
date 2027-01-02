using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// How a Dynamaxed Pokémon stands on the land (plan 50 · IP11): how tall it is when it is grown, how far back from its own place its
/// middle is then, how far out from there it reaches to the sides and along the line, metres.
/// </summary>
/// <param name="Aside">How far to the right of the battle's line it stands from behind its own place, where another giant is beside it (plan 50 · IP12).</param>
internal readonly record struct LandGiant(float Tall, float Back, float HalfWidth, float Reach, float Aside = 0f);

/// <summary>
/// The giants of a battle on the land (plan 50 · IP11; style guide, "Giants on the land"): twelve to eighteen metres, as the
/// land has room for. <b>A giant grows back from the line and not over it</b>: its trainer stays before its feet and its foe
/// where it stood, so the rules' two places, the way of a runner and the frame are what they were, and only the picture of
/// the one body is somewhere else. Where a house or a rock stands in the room it wants it is smaller, never in it. What is
/// worked out here is the picture's alone and says nothing to the battle's clock. GPU-free.
/// </summary>
internal static class LandGiants
{
    /// <summary>How tall the smallest and the largest stand grown, metres.</summary>
    public const float Least = 12f, Most = 18f;

    /// <summary>How much of what it wants to be it is where there is less and less room.</summary>
    public static readonly float[] Shares = { 1f, 0.85f, 0.7f, 0.55f };

    /// <summary>How much of it is left where there is room for none of those: it stands over whatever is there.</summary>
    public const float Cramped = 0.45f;

    /// <summary>How far behind its trainer a giant's front is, metres.</summary>
    public const float BehindItsTrainer = 1.4f;

    /// <summary>How tall one of a height in the field stands grown.</summary>
    public static float TallOf(float small) => Least + (Most - Least) * Math.Clamp((small - 0.6f) / 4.4f, 0f, 1f);

    /// <summary>How far a side's growth has come: nought for its own size, 1 for a giant, a hair under nought as it falls in (the stage's own ease, <see cref="BattleAnimator.GiantOf"/>).</summary>
    public static float Grown(CombatantView v, bool isPlayer)
    {
        float big = BattleAnimator.GiantScale(isPlayer, false);
        return (BattleAnimator.GiantOf(v, isPlayer) - 1f) / (big - 1f);
    }

    /// <summary>A giant of a height: where it stands behind its own place.</summary>
    /// <param name="halfWidth">Half its width and how far it reaches along the ground, in its height.</param>
    public static LandGiant Of(float small, float tall, float halfWidth, float reach) =>
        new(tall, 0.2f + 0.35f * small + BehindItsTrainer + reach * tall, halfWidth * tall, reach * tall);

    /// <summary>The largest giant a side of a place has room for.</summary>
    public static LandGiant Fit(BattlePlace place, OpenGround ground, BattleSide side, float small, float halfWidth, float reach)
    {
        halfWidth = Math.Clamp(halfWidth, 0.15f, 0.9f);
        reach = Math.Clamp(reach, 0.15f, 0.9f);
        float whole = TallOf(small);
        foreach (float share in Shares)
        {
            var giant = Of(small, whole * share, halfWidth, reach);
            if (HasRoom(place, ground, side, giant)) return giant;
        }
        return Of(small, whole * Cramped, halfWidth, reach);
    }

    /// <summary>The middle of a side's giant on the land.</summary>
    public static OpenVec MiddleOf(BattlePlace place, BattleSide side, float back)
    {
        var at = side == BattleSide.Player ? place.Own - place.Way * back : place.Foe + place.Way * back;
        return at with { Y = place.Height(at.X, at.Z) };
    }

    /// <summary>Whether nothing but trees stands where a giant would, the land there is not a cliff's and the sky is over it.</summary>
    public static bool HasRoom(BattlePlace place, OpenGround ground, BattleSide side, LandGiant giant)
    {
        var middle = MiddleOf(place, side, giant.Back);
        double level = side == BattleSide.Player ? place.Own.Y : place.Foe.Y, wide = Math.Max(giant.HalfWidth, giant.Reach) * 0.8;
        for (int i = 0; i < 17; i++)
        {
            double a = i * Math.PI / 4, far = i == 16 ? 0 : i < 8 ? wide : wide * 0.5;
            double x = middle.X + Math.Cos(a) * far, z = middle.Z + Math.Sin(a) * far, y = place.Height(x, z);
            if (Math.Abs(y - level) > giant.Tall * 0.28) return false;
            if (ground.Underside(x, z, y + 1, y + giant.Tall) != null) return false;
            if (ground.Footing(x, z, y + giant.Tall, y + 2.5) != null) return false;
            if (place.Things.StandingAt(x, y, z) is { } thing && !thing.Kind.StartsWith("a tree", StringComparison.Ordinal) && thing.Y1 - y > 1.5) return false;
        }
        return !place.Houses.Any(h => middle.X > h.Min.MetresX - wide && middle.X < h.Max.MetresX + wide && middle.Z > h.Min.MetresZ - wide && middle.Z < h.Max.MetresZ + wide);
    }

    // ------------------------------------------------------------------ the camera

    /// <summary>The lens a giant is seen through, degrees, and how high over the land the camera stands: low, so that it is looked up at.</summary>
    public const double Lens = 54, EyeHigh = 1.7;

    /// <summary>Where in the picture's height the lowest foot and the highest head are, −1 the foot of the picture and 1 its top: clear of the boxes.</summary>
    public const double Foot = -0.3, Head = 0.9;

    /// <summary>How much of half the picture's width may be used.</summary>
    public const double Side = 0.86;

    /// <summary>The furthest a camera goes back for a giant, metres.</summary>
    public const double Furthest = 46;

    /// <summary>
    /// The shot that takes in every point asked from a way (a unit along the ground, from what is looked at to the camera), low
    /// over the land: as near as it may be for all of them to stand between the boxes and the top of the picture.
    /// </summary>
    public static BattleShot Frame(IReadOnlyList<OpenVec> points, OpenVec from, Func<double, double, double> land, double eyeHigh = EyeHigh, double lens = Lens)
    {
        var focus = new OpenVec(points.Average(p => p.X), 0, points.Average(p => p.Z));
        double half = Math.Tan(lens * Math.PI / 360), across = half * 16 / 9 * Side;
        for (double far = 4; ; far += 0.5)
        {
            double x = focus.X + from.X * far, z = focus.Z + from.Z * far;
            var eye = new OpenVec(x, Math.Max(land(x, z), points.Min(p => p.Y) - 4) + eyeHigh, z);
            // Turned so that what is furthest to the left and to the right are as far from the middle
            double ahead = Math.Atan2(-from.X, -from.Z), left = double.MaxValue, right = double.MinValue, low = double.MaxValue, high = double.MinValue;
            bool before = true;
            foreach (var p in points)
            {
                double dx = p.X - eye.X, dz = p.Z - eye.Z, flat = Math.Sqrt(dx * dx + dz * dz), turn = OrbitCamera.Angle(Math.Atan2(dx, dz) - ahead);
                before &= flat > 1.6 && Math.Abs(turn) < 1.2;
                (left, right) = (Math.Min(left, turn), Math.Max(right, turn));
                double up = Math.Atan2(p.Y - eye.Y, flat * Math.Cos(turn));
                (low, high) = (Math.Min(low, up), Math.Max(high, up));
            }
            // Tipped so that the lowest foot is where it should be
            double pitch = low - Math.Atan(Foot * half), yaw = ahead + (left + right) / 2;
            bool fits = before && Math.Tan((right - left) / 2) / Math.Cos(pitch) <= across && Math.Tan(high - pitch) <= Head * half;
            if (fits || far >= Furthest)
            {
                double reach = Math.Max(2, (focus with { Y = eye.Y } - eye).Length);
                return new BattleShot(eye, eye + new OpenVec(Math.Sin(yaw) * Math.Cos(pitch), Math.Sin(pitch), Math.Cos(yaw) * Math.Cos(pitch)) * reach, lens);
            }
        }
    }

    /// <summary>The points of a body a picture must hold: its feet, its head and its sides.</summary>
    public static IEnumerable<OpenVec> Points(OpenVec feet, double tall, double wide)
    {
        yield return feet;
        yield return feet + new OpenVec(0, tall, 0);
        foreach (var (x, z) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) }) yield return feet + new OpenVec(x * wide, tall * 0.5, z * wide);
    }

    /// <summary>
    /// The first of some ways to look from which everybody small is seen (no wall, no hump and no tree before them), from low
    /// over the land and where that won't do from higher; or the one from which most of them are.
    /// </summary>
    /// <param name="seen">The middles of whoever is small; the first is what the camera is let down toward.</param>
    /// <param name="large">Places on the giants' own bodies, which no tree is to stand before either.</param>
    public static BattleShot First(BattlePlace place, OpenGround ground, IReadOnlyList<OpenVec> points, IEnumerable<OpenVec> ways, IReadOnlyList<OpenVec> seen, IReadOnlyList<OpenVec> large, double eyeHigh = EyeHigh)
    {
        BattleShot? best = null;
        double most = -1;
        var all = ways.ToList();
        foreach (var (higher, lens) in Tries)
            foreach (var way in all)
            {
                var (stands, clear) = BattleShots.LetDown(ground, place.Height, place.Houses, Frame(points, way, place.Height, eyeHigh + higher, lens), seen[0]);
                foreach (var who in seen)
                {
                    var sight = who - stands.Eye;
                    double far = sight.Length;
                    if (far < 0.5) continue;
                    var along = sight * (1 / far);
                    if (place.Things.Meets(stands.Eye, along, far - 0.6) || ground.Raycast(stands.Eye, along, far - 0.6) != null) clear *= 0.6;
                }
                foreach (var body in large)
                {
                    var sight = body - stands.Eye;
                    double far = sight.Length;
                    // (what stands among its own feet is no matter)
                    if (far > 1 && place.Things.Meets(stands.Eye, sight * (1 / far), far * 0.72)) clear *= 0.7;
                }
                if (clear >= 0.97) return stands;
                if (clear > most + 1e-6) (best, most) = (stands, clear);
            }
        return best!.Value;
    }

    /// <summary>What the camera tries where something is in the way everywhere: a wider lens, which stands nearer and before it, and then higher than it would, metres.</summary>
    private static readonly (double Higher, double Lens)[] Tries = { (0, Lens), (0, 68), (2, Lens), (2, 68), (4.5, Lens) };
}
