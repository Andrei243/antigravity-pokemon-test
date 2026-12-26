using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Unova's landmarks of its own (plan 22 · U7; style guide, "Props", "Mistralton's planes" and "Chargestone's crystals"):
/// the small aeroplanes of Mistralton City's apron and runway, and the charged crystals that light Chargestone Cave.
/// No GPU calls.
/// </summary>
internal static partial class Landmarks
{
    private static readonly Tone PlaneBody = Tone.Of(212, 218, 230, 226, 232, 242, 160, 170, 192);
    private static readonly Tone PlaneStripe = Tone.Of(238, 134, 50, 252, 176, 92, 176, 92, 30);
    private static readonly Tone PlaneWing = Tone.Of(196, 204, 220, 220, 226, 238, 146, 156, 182);
    private static readonly Color CrystalLight = Rgb(206, 244, 255), CrystalBase = Rgb(112, 202, 238), CrystalDark = Rgb(58, 128, 200);
    private static readonly Color CrystalSpark = Rgb(255, 250, 164);

    /// <summary>
    /// An aeroplane with its nose along the longer side of its tiles (to the west or the north), built of slices as thick as
    /// two texels laid over one another, so that it is round from every side: a white fuselage a ninth as wide as it is long,
    /// rounded at the nose and drawn in at the tail, with an orange stripe, a row of windows and a cockpit; swept wings with
    /// orange tips over two engines; a tail plane and an orange fin. It stands on its wheels four texels up.
    /// </summary>
    private static void Airplane(KitBuilder kit, int w, int d)
    {
        bool eastWest = w >= d;
        int length = (eastWest ? w : d) - 8, span = (eastWest ? d : w) - 8;
        int beam = Math.Clamp(length / 9, 14, 34) & ~1, tall = beam * 5 / 6 & ~1;
        const int stand = 4, thick = 2;
        string size = $"{length}x{span}{(eastWest ? "" : ".ns")}";
        // A slice of the plane from above, at a height: the canvas is as long and as wide as it needs, middle on middle
        void Slice(string part, float y, int across, Action<PixelCanvas> paint)
        {
            var art = kit.Face($"plane.{part}.{size}", eastWest ? length : across, eastWest ? across : length, paint);
            float x0 = eastWest ? 4 : (w - across) / 2f, z0 = eastWest ? (d - across) / 2f : 4;
            float x1 = x0 + (eastWest ? length : across), z1 = z0 + (eastWest ? across : length);
            kit.Quad(kit.At(x0, y, z1), kit.At(x1, y, z1), kit.At(x1, y, z0), kit.At(x0, y, z0), art, Vector3.UnitY);
        }
        // The engines hang under the wings, the wings at a third of the body's height, the tail plane at two
        for (int k = 0; k < 4; k++) { int at = k; Slice($"engine.{k}", stand + 1 + k * thick, span, c => PaintPlaneEngines(c, eastWest, at)); }
        int wing = stand + tall / 3;
        Slice("wing.under", wing, span, c => PaintPlaneWing(c, eastWest, beam, under: true));
        Slice("wing", wing + thick, span, c => PaintPlaneWing(c, eastWest, beam, under: false));
        int slices = tall / thick;
        for (int k = 0; k <= slices; k++) { int at = k; Slice($"body.{k}", stand + k * thick, beam, c => PaintPlaneBody(c, eastWest, at / (float)slices)); }
        int fin = beam;
        for (int k = 0; k * thick < fin; k++) { int at = k; Slice($"fin.{k}", stand + tall * 4 / 5 + k * thick, 4, c => PaintPlaneFin(c, eastWest, at * thick / (float)fin)); }
    }

    // A texel of a plane's slice: how far along from the nose, and how far across
    private static void PlaneTexel(PixelCanvas c, bool eastWest, int along, int across, Color colour) =>
        c.SetRaw(eastWest ? along : across, eastWest ? across : along, colour);

    /// <summary>How wide a plane's body is at a share of its length, 0 to 1: rounded at the nose, drawn in from seven tenths back.</summary>
    internal static float PlaneTaper(float along) =>
        along < 0.13f ? MathF.Sqrt(MathF.Max(0f, 1f - MathF.Pow(1f - along / 0.13f, 2f))) : along > 0.7f ? 1f - 0.72f * (along - 0.7f) / 0.3f : 1f;

    /// <summary>A slice of a plane's body at a share of its height: only its rim shows, but for the topmost.</summary>
    public static void PaintPlaneBody(PixelCanvas c, bool eastWest, float up)
    {
        int length = eastWest ? c.Width : c.Height, beam = eastWest ? c.Height : c.Width;
        float round = MathF.Sqrt(MathF.Max(0f, 1f - MathF.Pow(up * 2f - 1f, 2f) * 0.92f)), middle = (beam - 1) / 2f;
        for (int a = 0; a < length; a++)
        {
            float along = a / (float)(length - 1), half = beam / 2f * PlaneTaper(along) * round;
            for (int s = 0; s < beam; s++)
            {
                float off = MathF.Abs(s - middle);
                if (off > half) continue;
                bool rim = off > half - 4f;
                var col = up < 0.3f ? PlaneBody.Dark : up is > 0.36f and < 0.54f ? PlaneStripe.Base : off < half * 0.45f ? PlaneBody.Light : PlaneBody.Base;
                if (up is > 0.6f and < 0.8f && along is > 0.17f and < 0.68f && a % 10 < 5 && rim) col = Glass;
                if (up is > 0.6f and < 0.95f && along is > 0.045f and < 0.085f) col = Glass;
                PlaneTexel(c, eastWest, a, s, col);
            }
        }
    }

    /// <summary>A plane's wings and tail plane from above: swept back, lit along the front, the flaps' line near the back, orange at the tips; the slice under them is their shade.</summary>
    public static void PaintPlaneWing(PixelCanvas c, bool eastWest, int beam, bool under)
    {
        int length = eastWest ? c.Width : c.Height, span = eastWest ? c.Height : c.Width;
        float middle = (span - 1) / 2f;
        for (int s = 0; s < span; s++)
        {
            float out_ = MathF.Abs(s - middle) / (span / 2f);
            void Row(float front, float back, bool tip)
            {
                int a0 = (int)(length * front), a1 = (int)(length * back);
                for (int a = Math.Max(0, a0); a < a1 && a < length; a++)
                    PlaneTexel(c, eastWest, a, s, under ? PlaneWing.Dark : tip ? PlaneStripe.Base : a < a0 + 3 ? PlaneWing.Light : a == a1 - 6 ? PlaneWing.Dark : PlaneWing.Base);
            }
            Row(0.32f + 0.17f * out_, 0.50f + 0.075f * out_, out_ > 0.93f);
            if (out_ < 0.36f) Row(0.86f + 0.16f * out_, 0.95f + 0.09f * out_, out_ > 0.32f);
        }
    }

    /// <summary>A slice of a plane's two engines, one of four from their foot up: a barrel ahead of each wing with a dark mouth.</summary>
    public static void PaintPlaneEngines(PixelCanvas c, bool eastWest, int slice)
    {
        int length = eastWest ? c.Width : c.Height, span = eastWest ? c.Height : c.Width;
        float half = slice is 0 or 3 ? 4f : 6f;
        int from = (int)(length * 0.33f), to = (int)(length * 0.46f);
        foreach (float side in new[] { -0.38f, 0.38f })
        {
            float middle = (span - 1) / 2f + side * span / 2f;
            for (int a = from; a < to; a++)
                for (int s = (int)MathF.Ceiling(middle - half); s <= middle + half; s++)
                    PlaneTexel(c, eastWest, a, s, a < from + 3 ? Iron.Dark : a < from + 7 ? PlaneStripe.Base : slice == 3 ? PlaneBody.Light : PlaneBody.Dark);
        }
    }

    /// <summary>A slice of a plane's fin at a share of its height: swept back as it rises, white at its top.</summary>
    public static void PaintPlaneFin(PixelCanvas c, bool eastWest, float up)
    {
        int length = eastWest ? c.Width : c.Height;
        for (int a = (int)(length * (0.83f + 0.11f * up)); a < (int)(length * (0.96f + 0.03f * up)); a++)
            for (int s = 0; s < 4; s++)
                PlaneTexel(c, eastWest, a, s, up > 0.8f ? PlaneBody.Base : PlaneStripe.Base);
    }

    /// <summary>
    /// A cluster of charged crystals standing on the cave floor, 72 by 83 texels (a 40 by 46 drawing at 1.8 times, for the three tiles of the original's model): three shards of pale cyan leaning from one
    /// foot, light on their left faces and dark on their right, with a spark of yellow in the tallest. Its glow is a pool
    /// on the floor and a halo about the tallest shard, drawn with the lamps' light.
    /// </summary>
    private static void ChargeStone(KitBuilder kit, int w, int d, MeshBuilder lamplight)
    {
        const float k = 1.8f;
        kit.Sprite(kit.Face("chargestone3", (int)(40 * k), (int)(46 * k), c => PaintChargeStone(c, k)), w / 2f, d / 2f + 8);
        var foot = kit.Origin + new Vector3(w / 64f, 0.04f, d / 64f + 0.15f);
        const float pool = 1.6f, halo = 0.7f;
        var poolLevel = new Color(110, 120, 130, 255);
        var haloLevel = new Color(120, 130, 140, 255);
        lamplight.Quad(foot + new Vector3(-pool, 0, pool), foot + new Vector3(pool, 0, pool), foot + new Vector3(pool, 0, -pool), foot + new Vector3(-pool, 0, -pool),
            new(0, 1), new(1, 1), new(1, 0), new(0, 0), poolLevel, Vector3.UnitY);
        var heart = kit.At(w / 2f, 30 * k, d / 2f + 9);
        float up = halo * kit.VS;
        lamplight.Quad(heart + new Vector3(-halo, -up, 0), heart + new Vector3(halo, -up, 0), heart + new Vector3(halo, up, 0), heart + new Vector3(-halo, up, 0),
            new(0, 1), new(1, 1), new(1, 0), new(0, 0), haloLevel, Vector3.UnitZ);
    }

    /// <summary>Three shards from one foot, the tallest in the middle; each is a triangle on a narrow base, its left half light and its right half dark.</summary>
    public static void PaintChargeStone(PixelCanvas c, float k = 1f)
    {
        void Shard(float cx, float baseY, float apexX, float apexY, float half)
        {
            c.Tri(cx - half, baseY, cx, baseY, apexX, apexY, CrystalLight);
            c.Tri(cx, baseY, cx + half, baseY, apexX, apexY, CrystalBase);
            c.Tri(cx + half * 0.3f, baseY, cx + half, baseY, apexX, apexY, CrystalDark);
        }
        Shard(12f * k, 44f * k, 7f * k, 22f * k, 6f * k);
        Shard(28f * k, 44f * k, 31f * k, 25f * k, 7f * k);
        Shard(20f * k, 44f * k, 20f * k, 3f * k, 8f * k);
        // Broken rock heaped about the foot, in place of a plain block across it
        void Rubble(float cx, float half, float top)
        {
            c.Tri(cx - half, 44f * k, cx + half * 0.2f, 44f * k, cx - half * 0.2f, top, Rgb(112, 114, 128));
            c.Tri(cx - half * 0.2f, 44f * k, cx + half, 44f * k, cx - half * 0.2f, top, Rgb(84, 86, 100));
        }
        Rubble(15f * k, 5f * k, 38f * k);
        Rubble(25f * k, 5f * k, 37f * k);
        Rubble(20f * k, 4f * k, 40f * k);
        c.Dot(20f * k, 24f * k, CrystalSpark);
        c.Dot(19f * k, 25f * k, CrystalSpark);
        c.Dot(20f * k, 26f * k, CrystalLight);
        Pix.Outline(c);
    }
}
