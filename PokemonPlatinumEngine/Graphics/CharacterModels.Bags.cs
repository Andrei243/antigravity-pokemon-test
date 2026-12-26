using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

internal static partial class CharacterModels
{
    /// <summary>
    /// Where a bag goes on a body (plan 47 · WD4): the place at the neck's side its strap goes over (on the left; a strap across the
    /// body takes the other side's), the hip it comes down to, the heights of the belt and of the bags' middles, how big the
    /// bags are beside the chibi kit's, the bones, the least a shape may be thick in the kit's mesh, and how far to the side the clothes
    /// may reach and still be the body's: past it a probe is in a sleeve.
    /// </summary>
    private readonly record struct BagFit(Vector2 Neck, Vector2 Hip, float BeltY, float BagY, float ToteY, float Scale, int Torso, int Hips, float Least, float Side);

    /// <summary>
    /// A shoulder bag, a waist bag or a tote in the sculpting kits (style guide, "The bags and the long skirt"), laid on whatever is
    /// worn: call it once the clothes under it are there and before the hood or the scarf.
    /// </summary>
    private static void BuildSlungBag(SdfModel w, CharacterStyle s, Color bag, BagFit f)
    {
        const SurfaceMaterial Leather = SurfaceMaterial.Leather;
        float k = f.Scale;
        var trim = s.BagTrim ?? Shade(bag, 0.78f);
        var pale = new Color(214, 216, 222, 255);

        // How far the clothes reach from a point inside them, found from within: from without, a probe meets the arms
        float Reach(Vector3 from, Vector3 dir)
        {
            float t = 0f;
            for (int i = 0; i < 256 && t < 0.5f; i++)
            {
                float d = w.Distance(from + dir * t);
                if (d > -0.0005f) break;
                t += Math.Max(-d * 0.9f, 0.0005f);
            }
            return MathF.Abs(dir.X) > 1e-3f ? Math.Min(t, Math.Max(0f, f.Side - from.X * MathF.Sign(dir.X)) / MathF.Abs(dir.X)) : t;
        }

        // The same where the plane of a strap leaves the body at the waist and comes back to it at the hip: the furthest of the
        // two probes, one from without that meets no arm
        float Outer(Vector3 from, Vector3 dir)
        {
            float within = Reach(from, dir);
            var hit = SurfaceAlong(w, from + dir * 0.5f, -dir);
            float without = Vector3.Dot(hit - from, dir);
            return without > within && MathF.Abs(hit.X) < f.Side ? without : within;
        }

        // A band round the body through two places of the front view, in the plane they make with the way to the front
        void Band(Vector2 high, Vector2 low, float radius, float aside, bool level = false)
        {
            const int Pieces = 28;
            // Its lowest place is outside the clothes, and it goes no lower
            if (!level) low.X = Math.Max(low.X, Reach(new Vector3(0, low.Y, 0), Vector3.UnitX) + radius * 0.4f);
            float most = level ? 1f : (low - high).Length() / 2f;
            var middle = new Vector3((high + low) / 2f, 0f);
            var down = Vector3.Normalize(new Vector3(low - high, 0f));
            var across = Vector3.Cross(down, Vector3.UnitZ);
            var points = new Vector3[Pieces];
            for (int i = 0; i < Pieces; i++)
            {
                float a = i * MathF.Tau / Pieces;
                var d = down * MathF.Cos(a) + Vector3.UnitZ * MathF.Sin(a);
                var along = d * (Outer(middle + across * aside, d) + radius * 0.55f);
                points[i] = middle + across * aside + along - down * Math.Max(0f, Vector3.Dot(along, down) - most);
            }
            for (int i = 0; i < Pieces; i++)
            {
                var (a, b) = (points[i], points[(i + 1) % Pieces]);
                w.Capsule(a, b, radius, radius, trim, level || (a.Y + b.Y) / 2f > f.BeltY ? f.Torso : f.Hips, 0.002f, Leather);
            }
        }

        // A bag against the hips: its middle at a height and a turn round from the front, and a way to lay boxes on it
        Func<Vector3, Vector3, float, Color, int, SdfPrimitive> Hung(float turn, float y, float tall, float thick)
        {
            var away = new Vector3(MathF.Sin(turn), 0, MathF.Cos(turn));
            var right = new Vector3(MathF.Cos(turn), 0, -MathF.Sin(turn));
            float far = 0f;
            for (int i = 0; i < 5; i++) far = Math.Max(far, Reach(new Vector3(0, y + (i / 2f - 1f) * tall, 0), away));
            var c = new Vector3(0, y, 0) + away * (far + thick);
            var rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, turn);
            return (at, half, rounding, colour, bone) => w.Box(c + (right * at.X + Vector3.UnitY * at.Y + away * at.Z) * k,
                Vector3.Max(half * k, new Vector3(f.Least)), rounding * k, colour, bone, 0f, Leather, rotation);
        }

        const float Behind = 2.4f;
        float strap = Math.Max(f.Least, 0.011f * k);
        switch (s.BagKind)
        {
            case BagKind.Shoulder:
            {
                Band(f.Neck with { X = -f.Neck.X }, f.Hip, strap, 0f);
                var box = Hung(Behind, f.BagY, 0.05f * k, 0.024f * k);
                box(new(0, -0.004f, 0), new(0.066f, 0.05f, 0.024f), 0.016f, bag, f.Hips);
                box(new(0, -0.004f, 0.003f), new(0.068f, 0.006f, 0.0265f), 0.004f, Shade(bag, 0.72f), f.Hips);
                box(new(0, 0.022f, 0.003f), new(0.07f, 0.028f, 0.026f), 0.014f, Shade(bag, 0.93f), f.Hips);
                box(new(0, -0.006f, 0.03f), new(0.014f, 0.013f, 0.006f), 0.004f, pale, f.Hips);
                break;
            }
            case BagKind.Waist:
            {
                Band(new(-0.02f, f.BeltY), new(0.02f, f.BeltY), strap, 0f, level: true);
                var box = Hung(0.32f, f.BeltY - 0.004f * k, 0.03f * k, 0.018f * k);
                box(new(0, -0.002f, 0), new(0.062f, 0.034f, 0.027f), 0.026f, bag, f.Torso);
                box(new(0, 0.013f, 0.024f), new(0.042f, 0.0055f, 0.006f), 0.003f, trim, f.Torso);
                Hung(MathF.PI, f.BeltY, 0.004f, 0.012f * k)(default, new(0.017f, 0.014f, 0.006f), 0.004f, pale, f.Torso);
                break;
            }
            case BagKind.Tote:
            {
                foreach (float side in new[] { 1f, -1f }) Band(f.Neck, f.Hip, Math.Max(f.Least, 0.0075f * k), side * 0.013f * k);
                var box = Hung(Behind, f.ToteY, 0.07f * k, 0.028f * k);
                box(default, new(0.068f, 0.074f, 0.028f), 0.014f, bag, f.Hips);
                box(new(0, -0.056f, 0), new(0.07f, 0.02f, 0.03f), 0.012f, trim, f.Hips);
                box(new(0, 0.069f, 0), new(0.055f, 0.0075f, 0.016f), 0.004f, Shade(bag, 0.35f), f.Hips);
                break;
            }
        }
    }
}
