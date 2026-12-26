using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What covers what on a grown body (plan 30 · FM4, part b; style guide, "Grown characters", "Clothes"): whether a
/// garment is worn over the body, its sleeves, a coat or a robe over it, and where the legs are bare.
/// </summary>
internal readonly record struct GrownDress(bool Clothed, bool Sleeves, bool LongSleeves, bool Coat, bool BareThighs, bool BareShins)
{
    /// <summary>
    /// A look's dress: a top in the skin's own colour is a bare chest and a swimsuit the body's own, with nothing over
    /// them; under a short skirt, shorts or a swimsuit the legs are bare (shorts painted on the thighs), under a coat or a robe
    /// without a skirt they are in trousers, as they are, in its colour, under a long skirt.
    /// </summary>
    public static GrownDress Of(CharacterStyle s)
    {
        int dr = s.Top.R - s.Skin.R, dg = s.Top.G - s.Skin.G, db = s.Top.B - s.Skin.B;
        bool clothed = !s.Swimsuit && dr * dr + dg * dg + db * db > 8 * 8;
        bool coat = clothed && (s.Coat || s.Robe);
        bool bareThighs = s.Swimsuit || (s.Skirt && !s.LongSkirt && !s.Robe);
        bool bareShins = bareThighs || s.Shorts;
        return new GrownDress(clothed, clothed, clothed && !s.ShortSleeves, coat, bareThighs, bareShins);
    }

    /// <summary>Whether anything is worn over the body: a garment, or a skirt over bare legs.</summary>
    public bool Wears(CharacterStyle s) => Clothed || (s.Skirt && !s.Swimsuit);
}

internal static partial class CharacterModels
{
    /// <summary>How far a grown garment stands off the body (style guide, "Grown characters", "Clothes"), over the body's slimming under it.</summary>
    public const float GrownClothesOff = 0.0065f;

    /// <summary>How slim a grown arm is under a sleeve, and a grown torso under a garment.</summary>
    public const float GrownUnderSleeve = 0.85f, GrownUnderGarment = 0.95f;

    /// <summary>Where a grown garment's hem is (style guide, "Grown characters", "Clothes"): a shirt's, a jacket's, a coat's, a robe's.</summary>
    internal static float GrownHemOf(CharacterStyle s, GrownFrame f)
    {
        float sz = f.Size;
        if (s.Robe) return f.Ankle.Y + 0.05f * sz;
        if (s.Coat) return f.Knee.Y - 0.05f * sz;
        if (s.ShortCoat) return f.HipY - 0.36f * (f.HipY - f.Knee.Y);
        // (a jacket of the wardrobe's over a skirt ends as a shirt does: lower, it showed through the skirt's sides)
        if (s.Hoodie) return f.HipY + (s.Skirt ? 0.05f : 0.018f) * sz;
        return s.Jacket && !(s.Skirt && (s.TopPiece == "top.Jacket" || s.LongSkirt)) ? f.HipY - 0.035f * sz : f.HipY + 0.05f * sz;
    }

    /// <summary>Where a grown skirt's hem is: just above the knee.</summary>
    internal static float GrownSkirtHem(GrownFrame f) => f.Knee.Y + 0.055f * f.Size;

    /// <summary>
    /// What a grown body wears (style guide, "Grown characters", "Clothes"), a layer of its own over the body as the chibi
    /// kit's is, meshed apart so that every hem is an edge with its own outline: the sleeves first, each cut flat at its
    /// hem; the garment's body over the torso, cut at its hem (a coat's or a robe's tails on the coat's tail bone); a
    /// skirt on the skirt's bone; then what lies on the garment (stripes, a jacket's band and zip, a coat's opening or
    /// buttons, pockets, overalls, an apron, a vest, the team's mark, a bag's straps and the bag) and the collar or the
    /// scarf. A cut only carves what came before it.
    /// </summary>
    private static void GrownClothes(SdfModel w, CharacterStyle s, GrownFrame f, GrownDress dress)
    {
        const SurfaceMaterial Cloth = SurfaceMaterial.Cloth;
        const float Off = GrownClothesOff;
        float sz = f.Size, g = f.Girth, R = f.HeadR;
        var top = s.Top;
        var bottom = s.Bottom;
        var lining = Shade(top, 0.62f);
        var band = Shade(top, 0.86f);
        float cell = GrownMeshCell;

        if (dress.Clothed)
        {
            // ---- the sleeves, each cut flat at its hem: the cut face and a strip a cell wide above it a shade darker
            foreach (float side in new[] { 1f, -1f })
            {
                int upperB = side > 0f ? HumanBones.UpperArmL : HumanBones.UpperArmR;
                int foreB = side > 0f ? HumanBones.ForeArmL : HumanBones.ForeArmR;
                var sh = Side(f.Shoulder, side);
                var el = Side(f.Elbow, side);
                var wr = Side(f.Wrist, side);
                w.Ellipsoid(sh + new Vector3(side * 0.006f * g, -0.03f * sz, 0f), new Vector3(0.046f * g + Off, 0.07f * sz + Off, 0.045f * g + Off), top, upperB, 0.025f * sz, Cloth, AlignY(el - sh))
                    .WeightReach = GrownSleeveReach * sz;
                w.Capsule(sh, el, 0.044f * g + Off, 0.031f * g + Off, top, upperB, 0.02f * sz, Cloth);
                Vector3 hem, along;
                int hemBone;
                if (dress.LongSleeves)
                {
                    w.Sphere(el, 0.032f * g + Off, top, foreB, 0.015f * sz, Cloth);
                    w.Capsule(el, wr, 0.032f * g + Off, 0.025f * g + Off, top, foreB, 0.015f * sz, Cloth);
                    along = Vector3.Normalize(wr - el);
                    hem = wr - along * (0.004f * sz);
                    hemBone = foreB;
                }
                else
                {
                    along = Vector3.Normalize(el - sh);
                    hem = Vector3.Lerp(sh, el, 0.62f);
                    hemBone = upperB;
                }
                var turn = AlignY(along);
                w.Box(hem + along * 0.1f, new Vector3(0.06f, 0.1f, 0.06f), 0f, top, hemBone, 0f, rotation: turn, op: SdfOp.Cut);
                if (s.Jacket || s.Hoodie)
                    w.Paint(w.Box(hem - along * (2.4f * cell), new Vector3(0.06f, 1.4f * cell, 0.06f), 0f, band, hemBone, GrownPaintEdge, rotation: turn), false, hemBone);
                w.Paint(w.Box(hem, new Vector3(0.06f, 0.9f * cell, 0.06f), 0f, lining, hemBone, GrownPaintEdge, rotation: turn), false, hemBone);
            }

            // ---- the garment's body over the torso, a little bigger than the body under it all round
            float hemY = GrownHemOf(s, f);
            GrownGarmentBody(w, f, top, Off, overTheThighs: hemY < f.HipY + 0.01f * sz);
            int[] hemBones;
            if (dress.Coat)
            {
                // A coat's tails on the coat's tail bone: over the tops of the thighs at the hips, straight past the hands
                // and flaring below them to just below the knee; a robe's to the ankles
                float flare = s.Robe ? 1.75f : 1.6f;
                float hips = Math.Max(f.PelvisW * 0.98f, f.ThighOuter + 0.004f * sz) + Off;
                var mid = new Vector3(0, f.HipY - 0.45f * (f.HipY - hemY), -0.008f * sz);
                var upperTail = w.Capsule(new Vector3(0, f.HipY + 0.03f * sz, -0.004f * sz), mid, hips, hips * 1.04f, top, HumanBones.CoatTail, 0.03f * sz, Cloth);
                var lowerTail = w.Capsule(mid, new Vector3(0, hemY + 0.01f * sz, -0.012f * sz), hips * 1.04f, f.PelvisW * flare + Off, top, HumanBones.CoatTail, 0.04f * sz, Cloth);
                upperTail.Stretch = new Vector3(1f, 1f, 0.62f);
                lowerTail.Stretch = new Vector3(1f, 1f, 0.74f);
                w.Box(new Vector3(0, hemY - 0.3f, 0), new Vector3(0.6f, 0.3f, 0.6f), 0f, top, HumanBones.CoatTail, 0f, op: SdfOp.Cut);
                hemBones = new[] { HumanBones.CoatTail, HumanBones.Hips };
            }
            else if (s.ShortCoat)
            {
                // A short coat (plan 47 · WD4): over the tops of the thighs at the hips, flaring a little to its hem on the
                // coat's tail, over a skirt where there is one; the cut keeps clear of the hands at the sides
                float hips = Math.Max(f.PelvisW * 0.98f, f.ThighOuter + 0.006f * sz) + Off;
                var tail = w.Capsule(new Vector3(0, f.HipY + 0.04f * sz, -0.004f * sz), new Vector3(0, hemY + 0.01f * sz, -0.008f * sz), hips, hips * (s.Skirt ? 1.24f : 1.12f), top,
                    HumanBones.CoatTail, 0.03f * sz, Cloth);
                tail.Stretch = new Vector3(1f, 1f, 0.8f);
                // It shares the thighs' weight as a skirt does, or a knee that comes up stands out through its front
                GrownSkirtOverTheThighs(w, f, hemY, hips, hips * (s.Skirt ? 1.24f : 1.12f), top);
                w.Box(new Vector3(0, hemY - 0.3f, 0), new Vector3(0.24f * sz, 0.3f, 0.4f), 0f, top, HumanBones.CoatTail, 0f, op: SdfOp.Cut);
                hemBones = new[] { HumanBones.CoatTail, HumanBones.Hips };
            }
            else
            {
                // A shirt ends over the top of the trousers (so shorts and a skirt show whole), a jacket just below the
                // hips; the cut keeps clear of the hands at the sides
                w.Box(new Vector3(0, hemY - 0.3f, 0), new Vector3(0.21f * sz, 0.3f, 0.21f * sz), 0f, top, HumanBones.Hips, 0f, op: SdfOp.Cut);
                hemBones = new[] { HumanBones.Hips, HumanBones.Spine };
                if (s.Jacket || s.Hoodie)
                    w.Paint(w.Box(new Vector3(0, hemY + 2.6f * cell, 0), new Vector3(0.25f * sz, 1.6f * cell, 0.25f * sz), 0f, band, HumanBones.Hips, GrownPaintEdge), false, hemBones);
            }
            w.Paint(w.Box(new Vector3(0, hemY, 0), new Vector3(0.6f, 0.9f * cell, 0.6f), 0f, lining, HumanBones.Hips, GrownPaintEdge), false, hemBones);
            if (s.LongSkirt && (dress.Coat || s.ShortCoat))
            {
                // What shows of a long skirt under a coat (plan 47 · WD4): from inside the coat's hem to the ankles
                // (straight and flat at its top, as a short one's band, and on the coat's own bone: a cone's round head on the skirt's
                // came out through the coat's front)
                if (!s.Robe)
                {
                    float hem = f.Ankle.Y + 0.036f * sz, high = hemY + 0.02f * sz;
                    float r = (dress.Coat ? f.PelvisW * 1.6f + Off : (Math.Max(f.PelvisW * 0.98f, f.ThighOuter + 0.006f * sz) + Off) * 1.24f) - 0.004f;
                    w.Cylinder(new Vector3(0, (hem + high) / 2f, -0.01f * sz), r, (high - hem) / 2f, 0.003f, s.Bottom, HumanBones.CoatTail, 0f, Cloth).Stretch = new Vector3(1f, 1f, dress.Coat ? 0.74f : 0.8f);
                    w.Paint(w.Box(new Vector3(0, hem, 0), new Vector3(0.6f, 0.9f * cell, 0.6f), 0f, Shade(s.Bottom, 0.62f), HumanBones.CoatTail, GrownPaintEdge), false, HumanBones.CoatTail);
                }
            }
            else if (s.Skirt && s.ShortCoat)
            {
                // What shows of a skirt under a short coat: a band from inside the coat's hem to its own (the whole skirt, as
                // wide as the coat from the waist down, came out through it)
                float hem = GrownSkirtHem(f), high = hemY + 0.02f * sz, r = (Math.Max(f.PelvisW * 0.98f, f.ThighOuter + 0.006f * sz) + Off) * 1.24f - 0.004f;
                w.Cylinder(new Vector3(0, (hem + high) / 2f, -0.008f * sz), r, (high - hem) / 2f, 0.003f, s.Bottom, HumanBones.Skirt, 0f, Cloth).Stretch = new Vector3(1f, 1f, 0.8f);
                w.Paint(w.Box(new Vector3(0, hem, 0), new Vector3(0.6f, 0.9f * cell, 0.6f), 0f, Shade(s.Bottom, 0.62f), HumanBones.Skirt, GrownPaintEdge), false, HumanBones.Skirt);
            }
            else if (s.Skirt && !dress.Coat) GrownSkirt(w, s, f, Off);
            GrownGarmentFront(w, s, f, dress, hemY, lining);
        }
        else if (s.Skirt && !s.Swimsuit)
            GrownSkirt(w, s, f, Off);
    }

    /// <summary>
    /// A grown garment's body (style guide, "Grown characters", "Clothes"): the torso's own shapes, the pelvis, the
    /// waist, the rib cage, the top of the chest, the slopes up the neck to the shoulders and a curved figure's bust,
    /// each <paramref name="off"/> bigger, so the garment rises to a round neck at the neck's foot.
    /// </summary>
    private static void GrownGarmentBody(SdfModel w, GrownFrame f, Color top, float off, bool overTheThighs)
    {
        const SurfaceMaterial Cloth = SurfaceMaterial.Cloth;
        float sz = f.Size, g = f.Girth;
        var o = new Vector3(off);
        w.Ellipsoid(new Vector3(0, f.HipY + 0.045f * sz, -0.008f * sz), new Vector3(f.PelvisW, 0.1f * sz, f.PelvisD) + o, top, HumanBones.Hips, 0f, Cloth);
        // Over the tops of the thighs, which reach out past the pelvis at the hip joints, where a jacket's hem and a coat's
        // tails go down past them (without it the thighs stood out of a jacket's sides like a leotard's)
        if (overTheThighs)
            w.Ellipsoid(new Vector3(0, f.HipY + 0.005f * sz, -0.006f * sz), new Vector3(f.ThighOuter + 0.004f * sz, 0.1f * sz, f.PelvisD) + o, top, HumanBones.Hips, 0.03f * sz, Cloth);
        w.Ellipsoid(new Vector3(0, f.WaistY, 0.004f * sz), new Vector3(f.WaistW, (f.ChestJointY - f.HipY) * 0.62f, f.WaistD) + o, top, HumanBones.Spine, 0.04f * sz, Cloth);
        w.Ellipsoid(new Vector3(0, f.ChestMidY, 0f), new Vector3(f.ChestW, (f.ShoulderY - f.WaistY) * 0.5f, f.ChestD) + o, top, HumanBones.Chest, 0.04f * sz, Cloth);
        w.Ellipsoid(new Vector3(0, f.ShoulderY - 0.035f * sz, -0.008f * sz + f.Forward * 0.25f), new Vector3(f.Shoulder.X * 0.92f, 0.055f * sz, f.ChestD * 0.85f) + o,
            top, HumanBones.Chest, 0.03f * sz, Cloth);
        foreach (var (side, clavicle) in new[] { (1f, HumanBones.ClavicleL), (-1f, HumanBones.ClavicleR) })
            w.Capsule(new Vector3(side * 0.028f * sz, f.NeckFootY + 0.045f * sz, -0.035f * sz + f.Forward * 0.25f),
                new Vector3(side * (f.Shoulder.X - 0.035f * sz), f.ShoulderY + 0.022f * sz, -0.015f * sz + f.Forward * 0.25f),
                0.036f * g + off, 0.028f * g + off, top, clavicle, 0.03f * sz, Cloth);
        // Behind the neck the slopes' two heads are joined, so the garment runs straight across the nape (between them it
        // dipped, and the collar laid along its top dipped with it into a stalk down the back of the neck)
        w.Capsule(new Vector3(-0.028f * sz, f.NeckFootY + 0.045f * sz, -0.038f * sz + f.Forward * 0.25f),
            new Vector3(0.028f * sz, f.NeckFootY + 0.045f * sz, -0.038f * sz + f.Forward * 0.25f), 0.036f * g + off, 0.036f * g + off, top, HumanBones.Chest, 0.03f * sz, Cloth);
        if (f.Curved)
            foreach (float side in new[] { 1f, -1f })
                w.Ellipsoid(new Vector3(side * f.ChestW * 0.42f, f.ChestMidY + 0.02f * sz, f.ChestD * 0.66f), new Vector3(0.046f, 0.044f, 0.04f) * sz + o,
                    top, HumanBones.Chest, 0.025f * sz, Cloth);
        if (f.Forward > 0f)
            w.Ellipsoid(new Vector3(0, f.ChestMidY + 0.06f * sz, -f.ChestD * 0.55f), new Vector3(f.ChestW * 0.8f, 0.09f * sz, f.ChestD * 0.6f) + o, top, HumanBones.Chest, 0.04f * sz, Cloth);
    }

    /// <summary>
    /// A grown skirt (style guide, "Grown characters", "Clothes") on the skirt's bone so it swings: from the waist,
    /// under the shirt's hem, flaring a little to just above the knee, cut flat at its hem with its darker strip.
    /// </summary>
    private static void GrownSkirt(SdfModel w, CharacterStyle s, GrownFrame f, float off)
    {
        float sz = f.Size;
        if (s.LongSkirt)
        {
            GrownLongSkirt(w, s, f, f.WaistY - 0.01f * sz, Math.Max(f.WaistW, f.PelvisW * 0.92f) + off);
            w.Ellipsoid(new Vector3(0, f.HipY + 0.005f * sz, -0.004f * sz), new Vector3(f.ThighOuter + 0.004f * sz + off, 0.08f * sz, f.PelvisD * 1.02f + off), s.Bottom, HumanBones.Skirt,
                0.03f * sz, SurfaceMaterial.Cloth);
            return;
        }
        float hem = GrownSkirtHem(f);
        var bottom = s.Bottom;
        var skirt = w.Capsule(new Vector3(0, f.WaistY - 0.01f * sz, 0.002f * sz), new Vector3(0, hem + 0.012f * sz, -0.006f * sz),
            Math.Max(f.WaistW, f.PelvisW * 0.92f) + off, Math.Max(f.PelvisW * 1.5f, f.ThighOuter * 1.25f) + off, bottom, HumanBones.Skirt, 0.02f * sz, SurfaceMaterial.Cloth);
        skirt.Stretch = new Vector3(1f, 1f, 0.8f);
        // Over the tops of the thighs at the hip joints, where the cone is still narrow
        w.Ellipsoid(new Vector3(0, f.HipY + 0.005f * sz, -0.004f * sz), new Vector3(f.ThighOuter + 0.004f * sz + off, 0.08f * sz, f.PelvisD * 1.02f + off), bottom, HumanBones.Skirt,
            0.03f * sz, SurfaceMaterial.Cloth);
        GrownSkirtOverTheThighs(w, f, hem, Math.Max(f.WaistW, f.PelvisW * 0.92f) + off, Math.Max(f.PelvisW * 1.5f, f.ThighOuter * 1.25f) + off, bottom);
        w.Box(new Vector3(0, hem - 0.3f, 0), new Vector3(0.6f, 0.3f, 0.6f), 0f, bottom, HumanBones.Skirt, 0f, op: SdfOp.Cut);
        w.Paint(w.Box(new Vector3(0, hem, 0), new Vector3(0.6f, 0.9f * GrownMeshCell, 0.6f), 0f, Shade(bottom, 0.62f), HumanBones.Skirt, GrownPaintEdge), false, HumanBones.Skirt);
    }

    /// <summary>A grown skirt to the ankles (plan 47 · WD4) on the skirt's bone, from a height and a half width there, with the thighs' share a short one has.</summary>
    private static void GrownLongSkirt(SdfModel w, CharacterStyle s, GrownFrame f, float high, float narrow)
    {
        float sz = f.Size, hem = f.Ankle.Y + 0.036f * sz, wide = Math.Max(f.PelvisW * 1.72f, f.ThighOuter * 1.35f) + 0.02f * sz;
        w.Capsule(new Vector3(0, high, 0), new Vector3(0, hem + 0.012f * sz, -0.006f * sz), narrow, wide, s.Bottom, HumanBones.Skirt, 0f, SurfaceMaterial.Cloth).Stretch = new Vector3(1f, 1f, 0.8f);
        GrownSkirtOverTheThighs(w, f, f.Knee.Y, narrow, float.Lerp(narrow, wide, (high - f.Knee.Y) / (high - hem)), s.Bottom);
        w.Box(new Vector3(0, hem - 0.3f, 0), new Vector3(0.6f, 0.3f, 0.6f), 0f, s.Bottom, HumanBones.Skirt, 0f, op: SdfOp.Cut);
        w.Paint(w.Box(new Vector3(0, hem, 0), new Vector3(0.6f, 0.9f * GrownMeshCell, 0.6f), 0f, Shade(s.Bottom, 0.62f), HumanBones.Skirt, GrownPaintEdge), false, HumanBones.Skirt);
    }

    /// <summary>
    /// A skirt's share of each thigh (plan 30 · FM10; style guide, "Grown characters", "Clothes"): a cone on the thigh's
    /// bone inside the skirt on each side, from just under the hip joint to the hem, as wide and as deep as the skirt's
    /// ellipse leaves room for less a cell and a half all round, in the skirt's colour, whose weight reaches the skirt's
    /// surface round it (<see cref="GrownSkirtReach"/>).
    /// It adds nothing to the skirt's shape (it lies wholly inside it and joins with no blend; the hem's cut trims its foot)
    /// but its thigh's share of the weight, near half where the skirt lies closest over the thigh, so the skirt goes
    /// forward with a leg in a stride: on the skirt's bone alone the forward thigh came out through its side.
    /// </summary>
    private static void GrownSkirtOverTheThighs(SdfModel w, GrownFrame f, float hem, float waistR, float hemR, Color skirt)
    {
        float sz = f.Size, margin = 1.5f * GrownMeshCell;
        float top = f.HipY - 0.03f * sz, foot = hem + 0.03f * sz;
        float yA = f.WaistY - 0.01f * sz, yB = hem + 0.012f * sz;
        // The skirt's half width at a height (its cone's; the cone is 0.8 as deep as it is wide)
        float HalfWidth(float y) => waistR + (hemR - waistR) * Math.Clamp((yA - y) / (yA - yB), 0f, 1f);
        float xTop = f.LegTop.X, xFoot = Vector3.Lerp(f.LegTop, f.Knee, Math.Clamp((f.HipY - foot) / (f.HipY - f.Knee.Y), 0f, 1f)).X;
        // Its girth across, to the skirt's side less the margin; and how deep an ellipse of that girth off the skirt's
        // middle may be and still lie inside the skirt's ellipse less the margin all round (an ellipse as deep as the
        // skirt, off its middle, came out of its front and back as white)
        float Deepest(float half, float x, float r)
        {
            float room = 1f - margin / half, most = float.MaxValue;
            for (int i = 1; i < 32; i++)
            {
                float t = MathF.PI * i / 32f, across = (x + r * MathF.Cos(t)) / half;
                most = Math.Min(most, 0.8f * half * MathF.Sqrt(Math.Max(0f, room * room - across * across)) / (r * MathF.Sin(t)));
            }
            return most;
        }
        float wFoot = HalfWidth(foot), rFoot = wFoot - xFoot - margin;
        if (rFoot <= margin) return;
        float deep = Deepest(wFoot, xFoot, rFoot);
        // The top's end is a round end that reaches up its own girth, where the skirt is narrower
        float rTop = HalfWidth(top) - xTop - margin;
        for (int i = 0; i < 3 && rTop > margin; i++)
        {
            float wTop = HalfWidth(top + rTop);
            rTop = Math.Min(wTop - xTop - margin, rTop);
            for (int k = 0; k < 4 && rTop > margin && Deepest(wTop, xTop, rTop) < deep; k++) rTop *= 0.85f;
        }
        if (rTop <= margin) return;
        // (One shape's share of a surface it joins is at most half; laid twice, three quarters pulled the skirt's front apart
        // between the legs in a run, so half it is, and the run's flare does the rest: GrownAnimation)
        foreach (var (side, thigh) in new[] { (1f, HumanBones.ThighL), (-1f, HumanBones.ThighR) })
        {
            var cone = w.Capsule(new Vector3(side * xTop, top, -0.004f * sz), new Vector3(side * xFoot, foot, -0.004f * sz), rTop, rFoot,
                skirt, thigh, 0f, SurfaceMaterial.Cloth);
            cone.Stretch = new Vector3(1f, 1f, deep);
            cone.WeightReach = GrownSkirtReach * sz;
        }
    }

    /// <summary>
    /// How far a thigh's weight reaches into the skirt over it (<see cref="GrownSkirtOverTheThighs"/>): the share falls
    /// from near half where the skirt lies a cell and a half over the cone to nothing this far off.
    /// </summary>
    public const float GrownSkirtReach = 0.12f;

    /// <summary>
    /// What lies on a grown garment (style guide, "Grown characters", "Clothes"): stripes; down the front a jacket's zip,
    /// a buttoned coat's placket and three buttons, an open coat's shirt between its fronts to the waist and the line
    /// where they meet below, a robe's sash; pocket flaps; overalls' bib and straps; an apron's bib, waist band and
    /// swinging panel; a vest; the team's mark; a bag's straps and the bag on its bone; the collar, or the scarf over it.
    /// </summary>
    private static void GrownGarmentFront(SdfModel w, CharacterStyle s, GrownFrame f, GrownDress dress, float hemY, Color lining)
    {
        const SurfaceMaterial Cloth = SurfaceMaterial.Cloth;
        const float Off = GrownClothesOff;
        float sz = f.Size, g = f.Girth;
        var top = s.Top;
        float cell = GrownMeshCell, edge = GrownPaintEdge;
        // A probe that finds no clothes ahead of it stops at the body's middle, never far behind it
        Vector3 Front(float x, float y) => SurfaceAlong(w, new Vector3(x, y, 1f), -Vector3.UnitZ) is var p && p.Z < 0f ? p with { Z = 0f } : p;
        float frontTop = f.ShoulderY - 0.02f * sz;
        float frontZ = f.ChestD + 0.05f;
        var seam = new[] { HumanBones.Spine, HumanBones.Hips, HumanBones.Chest, HumanBones.CoatTail };
        void WaistBand(float y, float half, Color colour) =>
            w.Paint(w.Box(new Vector3(0, y, 0), new Vector3(0.4f, half, 0.4f), 0f, colour, HumanBones.Spine, edge), false, HumanBones.Spine, HumanBones.Hips, HumanBones.Skirt, HumanBones.CoatTail);

        if (s.Stripes)
        {
            // Light stripes on a coloured shirt, coloured ones on a white shirt, across the chest and the waist
            var stripe = top.R + top.G + top.B > 690 ? s.Accent : PixelCanvas.Light1(top, 0.55f);
            foreach (float y in new[] { f.ChestMidY - 0.01f * sz, f.WaistY - 0.005f * sz })
                w.Paint(w.Box(new Vector3(0, y, 0), new Vector3(0.4f, 0.016f * sz, 0.4f), 0f, stripe, HumanBones.Chest, edge), false, HumanBones.Chest, HumanBones.Spine);
        }

        if (s.Robe)
            WaistBand(f.WaistY - 0.01f * sz, 0.022f * sz, s.Accent);
        else if (s.Jacket || dress.Coat)
        {
            float from = dress.Coat && !s.Buttoned ? f.WaistY - 0.02f * sz : frontTop;
            w.Paint(w.Box(new Vector3(0, (from + hemY) / 2f, frontZ), new Vector3(0.75f * cell, (from - hemY) / 2f, 0.06f), 0f, Shade(top, dress.Coat ? 0.72f : 0.6f), HumanBones.Spine, edge),
                false, seam);
            // An open coat's fronts part in a V from the collar to the waist, the shirt between them
            if (dress.Coat && !s.Buttoned)
            {
                // (a cone drawn deep through the front, so the coat's surface lies inside it however it curves)
                var opening = w.Capsule(new Vector3(0, frontTop + 0.01f * sz, f.ChestD), new Vector3(0, from, f.ChestD), 0.045f * sz, 0.006f * sz, s.Accent, HumanBones.Spine, edge);
                opening.Stretch = new Vector3(1f, 1f, 2.5f);
                w.Paint(opening, false, HumanBones.Spine, HumanBones.Chest);
            }
        }
        if (s.ShortCoat)
        {
            // The line where its fronts meet, and three buttons beside it, or a zip in the accent colour under a pale pull
            w.Paint(w.Box(new Vector3(0, (frontTop + hemY) / 2f, frontZ), new Vector3(s.Buttoned ? 0.75f * cell : 0.9f * cell, (frontTop - hemY) / 2f, 0.08f), 0f, s.Buttoned ? Shade(top, 0.72f) : s.Accent,
                HumanBones.Spine, edge), false, seam);
            if (s.Buttoned)
                foreach (var (x, y) in Pairs(0.028f * sz, f.ChestMidY - 0.005f * sz, f.WaistY, f.HipY + 0.045f * sz))
                    w.Sphere(Front(x, y) + new Vector3(0, 0, -0.002f), Math.Max(GrownLeastRadius, 0.0105f * sz), s.Accent, HumanBones.Spine, 0f, SurfaceMaterial.Plastic);
            else
                w.Box(Front(0, frontTop - 0.02f * sz) + new Vector3(0, 0, 0.001f), new Vector3(0.009f, 0.011f, 0.0045f) * sz, 0.003f * sz, new Color(206, 210, 220, 255), HumanBones.Chest, 0f,
                    SurfaceMaterial.Metal);
        }
        if (s.Hoodie)
        {
            // A pocket across the front, its edge a shade darker
            float py = f.WaistY - (s.Skirt ? 0f : 0.018f * sz);
            void Pocket(float grow, Color colour) =>
                w.Paint(w.Box(new Vector3(0, py, frontZ), new Vector3(0.066f * sz + grow, 0.034f * sz + grow, 0.08f), 0.014f * sz, colour, HumanBones.Spine, edge), false, HumanBones.Spine, HumanBones.Hips,
                    HumanBones.Chest);
            Pocket(1.1f * cell, Shade(top, 0.68f));
            Pocket(0f, Shade(top, 0.93f));
        }
        if (dress.Coat && s.Buttoned)
        {
            foreach (float y in new[] { f.ChestMidY + 0.01f * sz, f.WaistY + 0.01f * sz, f.HipY + 0.06f * sz })
                w.Sphere(Front(-0.018f * sz, y) + new Vector3(0, 0, -0.002f), Math.Max(GrownLeastRadius, 0.0095f * sz), s.Accent, HumanBones.Spine, 0f, SurfaceMaterial.Plastic);
        }
        else if (s.Jacket)
            w.Box(Front(0, frontTop - 0.01f * sz) + new Vector3(0, 0, 0.001f), new Vector3(0.009f, 0.011f, 0.0045f) * sz, 0.003f * sz, new Color(206, 210, 220, 255),
                HumanBones.Chest, 0f, SurfaceMaterial.Metal);

        // Two pocket flaps: on a jacket over the hips, on a coat lower down its tails
        if ((s.Jacket && hemY < f.HipY) || s.ShortCoat || (dress.Coat && !s.Robe))
        {
            float pocketY = dress.Coat ? f.HipY - 0.06f * sz : f.HipY + (s.ShortCoat ? -0.015f : 0.005f) * sz;
            int pocketBone = dress.Coat || s.ShortCoat ? HumanBones.CoatTail : HumanBones.Hips;
            foreach (float side in new[] { 1f, -1f })
                w.Box(Front(side * f.PelvisW * 0.55f, pocketY) + new Vector3(0, 0, -0.002f), new Vector3(0.024f * sz, Math.Max(GrownLeastRadius, 0.007f * sz), 0.006f * sz),
                    0.0025f * sz, Shade(top, 0.84f), pocketBone, 0f, Cloth);
        }

        // A strap over the shoulder that follows the clothes' surface round it, a little off it, in short pieces, from low
        // on the front to the back
        Vector3[] Strap(float x, float from, float to, Color colour, float radius, SurfaceMaterial material)
        {
            var middle = new Vector3(x, f.ChestMidY, 0f);
            const int Pieces = 12;
            var points = new Vector3[Pieces + 1];
            for (int i = 0; i <= Pieces; i++)
            {
                float a = from + (to - from) * i / Pieces;
                var d = new Vector3(0, MathF.Sin(a), MathF.Cos(a));
                points[i] = SurfaceAlong(w, middle + d * 0.4f, -d) + d * (radius * 0.8f);
            }
            for (int i = 0; i < Pieces; i++)
                w.Capsule(points[i], points[i + 1], radius, radius, colour, HumanBones.Chest, 0.003f * sz, material);
            return points;
        }

        float bibLow = f.WaistY - 0.02f * sz, bibHigh = f.ChestMidY + 0.04f * sz;
        if (s.Overalls)
        {
            w.Paint(w.Box(new Vector3(0, (bibLow + bibHigh) / 2f - 0.02f * sz, frontZ), new Vector3(f.ChestW * 0.5f, (bibHigh - bibLow) / 2f + 0.02f * sz, 0.06f), 0f, s.Bottom,
                HumanBones.Spine, edge), false, HumanBones.Spine, HumanBones.Chest, HumanBones.Hips);
            foreach (float side in new[] { 1f, -1f })
                Strap(side * f.ChestW * 0.42f, -0.35f, MathF.PI + 0.6f, s.Bottom, Math.Max(GrownLeastRadius, 0.0085f * sz), Cloth);
        }
        if (s.Apron is Color apron)
        {
            w.Paint(w.Box(new Vector3(0, (bibLow + bibHigh) / 2f, frontZ), new Vector3(f.ChestW * 0.55f, (bibHigh - bibLow) / 2f, 0.06f), 0f, apron, HumanBones.Spine, edge),
                false, HumanBones.Spine, HumanBones.Chest);
            // The panel from the waist to the knees lies along the front of whatever is under it, tilted to it
            float panelHem = f.Knee.Y + 0.02f * sz;
            var high = Front(0, f.WaistY - 0.01f * sz);
            var low = s.Skirt || dress.Coat ? Front(0, panelHem + 0.02f * sz) : high with { Y = panelHem + 0.02f * sz };
            float tilt = MathF.Atan2(high.Z - low.Z, high.Y - low.Y);
            var mid = (high + low) / 2f + new Vector3(0, 0, 0.012f * sz);
            float half = Vector3.Distance(high, low) / 2f + 0.008f * sz;
            w.Box(mid, new Vector3(f.PelvisW * 0.95f, half, Math.Max(GrownLeastRadius, 0.007f * sz)), 0.004f * sz, apron, HumanBones.Skirt, 0f, Cloth, Pitch(tilt));
            WaistBand(f.WaistY, 0.011f * sz, apron);
        }
        if (s.Vest is Color vest)
        {
            float low = f.WaistY - 0.07f * sz, high = f.ShoulderY + 0.05f * sz;
            w.Paint(w.Box(new Vector3(0, (low + high) / 2f, 0), new Vector3(0.4f, (high - low) / 2f, 0.4f), 0f, vest, HumanBones.Chest, edge), false,
                HumanBones.Spine, HumanBones.Chest, HumanBones.ClavicleL, HumanBones.ClavicleR);
            w.Paint(w.Box(new Vector3(0, (low + high) / 2f, frontZ), new Vector3(0.02f * sz, (high - low) / 2f, 0.06f), 0f, top, HumanBones.Chest, edge),
                false, HumanBones.Spine, HumanBones.Chest);
        }
        if (s.GalacticMark)
        {
            // Team Galactic's mark in the middle of the chest: the lozenge in its yellow round its dark core
            var at = new Vector3(0, f.ChestMidY + 0.01f * sz, f.ChestD + Off + 0.02f);
            var turn = Quaternion.CreateFromAxisAngle(Vector3.UnitZ, MathF.PI / 4f);
            w.Paint(w.Box(at, new Vector3(0.02f * sz, 0.02f * sz, 0.05f), 0f, GalacticMark.Base, HumanBones.Chest, rotation: turn), false, HumanBones.Chest);
            w.Paint(w.Box(at, new Vector3(0.0095f * sz, 0.0095f * sz, 0.052f), 0f, GalacticMark.Ink, HumanBones.Chest, rotation: turn), false, HumanBones.Chest);
        }

        // The bag's straps over the shoulders (laid before the collar and the scarf go on), the bag on the back
        if (s.Bag is Color slung && s.BagKind != BagKind.Backpack)
            BuildSlungBag(w, s, slung, new BagFit(new(f.ChestW * 0.56f, f.ShoulderY + 0.02f * sz), new(f.PelvisW * 1.05f, f.HipY + 0.06f * sz), f.WaistY - 0.002f * sz, f.HipY + 0.012f * sz,
                f.HipY + 0.04f * sz, 1.2f * sz, HumanBones.Chest, HumanBones.Hips, GrownLeastRadius, Math.Max(f.PelvisW, f.ThighOuter) + 0.03f * sz));
        else if (s.Bag is Color bag)
        {
            foreach (float side in new[] { 1f, -1f })
            {
                var points = Strap(side * f.ChestW * 0.62f, -0.55f, MathF.PI + 0.45f, Shade(bag, 0.78f), Math.Max(GrownLeastRadius, 0.0095f * sz), SurfaceMaterial.Leather);
                w.Box(points[1] + new Vector3(0, 0, 0.003f), new Vector3(0.012f, 0.009f, 0.004f) * sz, 0.002f * sz, new Color(206, 210, 220, 255), HumanBones.Chest, 0f, SurfaceMaterial.Metal);
            }
            float bz = -f.ChestD - Off - 0.04f * sz;
            w.Box(new Vector3(0, f.ChestMidY - 0.03f * sz, bz), new Vector3(0.085f, 0.1f, 0.045f) * sz, 0.035f * sz, bag, HumanBones.Bag, 0f, SurfaceMaterial.Leather);
            w.Box(new Vector3(0, f.ChestMidY + 0.04f * sz, bz - 0.01f * sz), new Vector3(0.082f, 0.035f, 0.045f) * sz, 0.025f * sz, Shade(bag, 0.86f), HumanBones.Bag, 0.005f * sz,
                SurfaceMaterial.Leather);
            w.Box(new Vector3(0, f.ChestMidY + 0.005f * sz, bz - 0.054f * sz), new Vector3(0.018f, 0.013f, 0.006f) * sz, 0.005f * sz, new Color(236, 230, 214, 255), HumanBones.Bag, 0f,
                SurfaceMaterial.Metal);
        }

        // A collar in the accent colour where the garment meets the neck, or a scarf wrapped there instead with its tail
        // hanging in front: laid along the garment's own top round the neck's axis, found by probing down onto it, so it
        // shows all round, higher behind than in front as the garment rises there (a ring round the neck's axis alone sank
        // into the garment in front and stood out of it behind, a bar at the nape on every board)
        float neck = 0.055f * g;
        var axis = new Vector3(0, f.NeckFootY + 0.16f * sz, -0.02f * sz + f.Forward * 0.3f);
        float tube = s.Scarf ? 0.016f * sz : Math.Max(GrownLeastRadius, 0.011f * sz);
        const int Around = 20;
        var neckline = new Vector3[Around];
        for (int i = 0; i < Around; i++)
        {
            float a = i * MathF.Tau / Around;
            var d = new Vector3(MathF.Sin(a), 0f, MathF.Cos(a));
            var on = SurfaceAlong(w, axis + d * (neck + 0.002f * sz), -Vector3.UnitY);
            neckline[i] = on + d * (0.35f * tube) + new Vector3(0, (s.Scarf ? 0.7f : 0.4f) * tube, 0);
        }
        if (s.Hood)
        {
            GrownHood(w, s, f, neckline, Front);
            return;
        }
        for (int i = 0; i < Around; i++)
            w.Capsule(neckline[i], neckline[(i + 1) % Around], tube, tube, s.Tie && !s.Scarf ? CharacterStyle.UniformWhite : s.Accent, HumanBones.Chest, 0.006f * sz, Cloth);
        if (s.Scarf)
        {
            var knot = Front(f.ChestW * 0.3f, f.NeckFootY - 0.03f * sz);
            w.Capsule(knot + new Vector3(0, 0, 0.008f * sz), Front(f.ChestW * 0.38f, f.ChestMidY - 0.02f * sz) + new Vector3(0, 0, 0.012f * sz), 0.016f * sz, 0.013f * sz,
                s.Accent, HumanBones.Chest, 0.003f * sz, Cloth);
        }
        else if (s.Tie)
        {
            // A uniform's collar turned down to two white points, and the tie between them to just over the hem (over a
            // skirt, whose top stands higher, to that)
            foreach (float side in new[] { 1f, -1f })
                w.Capsule(Front(side * 0.02f * sz, f.NeckFootY - 0.012f * sz) + new Vector3(0, 0, 0.002f * sz), Front(side * 0.044f * sz, f.NeckFootY - 0.05f * sz) + new Vector3(0, 0, 0.002f * sz),
                    Math.Max(GrownLeastRadius, 0.016f * sz), GrownLeastRadius, CharacterStyle.UniformWhite, HumanBones.Chest, 0.003f * sz, Cloth);
            BuildTie(w, Front, s.Accent, f.NeckFootY - 0.028f * sz, s.Skirt ? f.WaistY + 0.004f * sz : hemY + 0.016f * sz, 0.016f * sz, Math.Max(GrownLeastRadius, 0.0115f * sz), 0.024f * sz, GrownLeastRadius,
                y => y > f.ChestJointY ? HumanBones.Chest : HumanBones.Spine);
        }
    }

    /// <summary>
    /// The shafts of a pair of tall boots on grown legs (plan 47 · WD4; style guide, "The new shapes"): with the clothes,
    /// over the trousers' legs, from the shoe up round the calf to a hand under the knee, flat at the top, a band a shade
    /// darker round it. Laid after everything else of the clothes, since a garment's hem is a cut that would carve them.
    /// </summary>
    private static void GrownBootShafts(SdfModel w, CharacterStyle s, GrownFrame f)
    {
        const SurfaceMaterial Leather = SurfaceMaterial.Leather;
        float sz = f.Size, g = f.Girth, over = 0.008f;
        foreach (var (side, shin) in new[] { (1f, HumanBones.ShinL), (-1f, HumanBones.ShinR) })
        {
            var knee = Side(f.Knee, side);
            var ankle = Side(f.Ankle, side);
            var calf = Vector3.Lerp(knee, ankle, 0.3f) + new Vector3(side * 0.004f * g, 0, -0.012f * g);
            // (the last of the shaft is a flat-ended ring, and the tube under it ends inside that)
            var high = Vector3.Lerp(ankle, knee, 0.76f) + new Vector3(side * 0.003f * g, 0, -0.008f * g);
            var along = Vector3.Normalize(high - calf with { Y = Math.Min(calf.Y, high.Y - 0.05f * sz) });
            w.Capsule(ankle + new Vector3(0, -0.006f * sz, 0), high - along * (0.062f * sz), 0.036f * g + over, 0.047f * g + over, s.Shoes, shin, 0f, Leather);
            w.Cylinder(high - along * (0.03f * sz), 0.049f * g + over, 0.03f * sz, 0.003f * sz, s.Shoes, shin, 0.012f * sz, Leather, AlignY(along));
            w.Cylinder(high - along * (0.01f * sz), 0.049f * g + over + 0.004f * sz, 0.0115f * sz, 0.003f * sz, Shade(s.Shoes, 0.78f), shin, 0f, Leather, AlignY(along));
        }
    }

    /// <summary>
    /// A hood lying down on grown shoulders (plan 47 · WD4; style guide, "The new shapes"), in the collar's place along the
    /// garment's own <paramref name="neckline"/> (from the front round): a roll of cloth, thicker toward the back, where it
    /// falls into a pouch between the shoulder blades; its edge a cord of the accent colour along the top of the roll (a
    /// parka's as thick as a trim), the inside past it a shade darker; on a hoodie two cords hang in front.
    /// </summary>
    private static void GrownHood(SdfModel w, CharacterStyle s, GrownFrame f, Vector3[] neckline, Func<float, float, Vector3> front)
    {
        const SurfaceMaterial Cloth = SurfaceMaterial.Cloth;
        float sz = f.Size;
        var top = s.Top;
        int n = neckline.Length;
        float Behind(int i) => 0.5f - 0.5f * MathF.Cos(i * MathF.Tau / n);
        float Thick(int i) => (0.013f + 0.017f * Behind(i)) * sz;
        var middle = new Vector3(0, 0, -0.02f * sz + f.Forward * 0.3f);
        Vector3 Out(int i) => Vector3.Normalize(neckline[i] - middle with { Y = neckline[i].Y });
        Vector3 At(int i) => neckline[i % n] + Out(i % n) * (0.014f * sz * (0.4f + Behind(i % n))) + new Vector3(0, 0.2f * Thick(i % n), 0);
        // The garment's own top climbs the back of the neck; the hood lies on the shoulders, only a little higher there than
        // in front (along that climb it stood up to the jaw like a scarf)
        neckline = neckline.Select((p, i) => p with { Y = neckline[0].Y + 0.026f * sz * (0.5f - 0.5f * MathF.Cos(i * MathF.Tau / n)) } + Vector3.Normalize(p - new Vector3(0, p.Y, -0.02f * sz + f.Forward * 0.3f)) * (0.018f * sz)).ToArray();
        var nape = neckline[n / 2];
        w.Ellipsoid(nape + new Vector3(0, -0.055f, -0.03f) * sz, new Vector3(0.085f, 0.075f, 0.036f) * sz, top, HumanBones.Chest, 0.02f * sz, Cloth, Pitch(0.15f));
        for (int i = 0; i < n; i++)
            w.Capsule(At(i), At(i + 1), Thick(i), Thick((i + 1) % n), top, HumanBones.Chest, 0.015f * sz, Cloth);
        // The inside, over the roll toward the neck; then the edge between it and the outside
        w.Paint(w.Ellipsoid(nape with { Z = middle.Z } + new Vector3(0, 0.035f, -0.006f) * sz, new Vector3(0.075f, 0.05f, 0.085f) * sz, Shade(top, 0.62f), HumanBones.Chest, GrownPaintEdge), false, HumanBones.Chest);
        float r = s.ShortCoat ? 0.0135f * sz : Math.Max(GrownLeastRadius, 0.0085f * sz);
        Vector3 Edge(int i) => At(i) + Out(i % n) * (0.35f * Thick(i % n)) + new Vector3(0, 0.75f * Thick(i % n), 0);
        for (int i = 0; i < n; i++)
            w.Capsule(Edge(i), Edge(i + 1), r, r, s.Accent, HumanBones.Chest, 0.002f * sz, Cloth);
        if (!s.Hoodie) return;
        foreach (float side in new[] { 1f, -1f })
        {
            var high = front(side * 0.024f * sz, f.NeckFootY - 0.02f * sz);
            var low = front(side * 0.03f * sz, f.NeckFootY - 0.11f * sz);
            var mid = front(side * 0.027f * sz, f.NeckFootY - 0.065f * sz);
            foreach (var (a, b) in new[] { (high, mid), (mid, low) })
                w.Capsule(a + new Vector3(0, 0, 0.002f * sz), b + new Vector3(0, 0, 0.002f * sz), GrownLeastRadius * 0.9f, GrownLeastRadius * 0.9f, s.Accent, HumanBones.Chest, 0f, Cloth);
            w.Sphere(low + new Vector3(0, -0.004f * sz, 0.002f * sz), Math.Max(GrownLeastRadius, 0.0095f * sz), s.Accent, HumanBones.Chest, 0f, Cloth);
        }
    }

    /// <summary>
    /// What a grown person holds (style guide, "Grown characters", "What is held"), a mesh of its own with its own outline
    /// (<see cref="CharacterRig.Held"/>: a parasol's canopy alone is a third of a body's vertices, more than the body's or
    /// the clothes' mesh has room for), on the bone it moves with, at a grown body's size: a rod or a net in the right
    /// hand, a parasol, a pickaxe or a camera over the right shoulder, a guitar slung across the front, a float ring round
    /// the waist. The right hand is the character's right.
    /// </summary>
    private static void GrownHeld(SdfModel m, CharacterStyle s, GrownFrame f)
    {
        const SurfaceMaterial Wood = SurfaceMaterial.Leather, Metal = SurfaceMaterial.Metal, Cloth = SurfaceMaterial.Cloth;
        float sz = f.Size;
        var el = Side(f.Elbow, -1f);
        var wr = Side(f.Wrist, -1f);
        var palm = wr + Vector3.Normalize(wr - el) * (0.45f * f.HandLength);
        float least = GrownLeastRadius;
        switch (s.Holds)
        {
            case HeldProp.Rod:
            {
                // Out ahead and up from the grip, a reel near the hand
                var tip = palm + new Vector3(-0.06f, 0.55f, 0.85f) * sz;
                m.Capsule(palm - (tip - palm) * 0.06f, tip, 0.011f * sz, least, s.PropColor ?? new Color(84, 66, 54, 255), HumanBones.HandR, 0.003f * sz, Wood);
                m.Sphere(palm + Vector3.Normalize(tip - palm) * (0.07f * sz) + new Vector3(0, -0.012f, 0) * sz, 0.017f * sz, new Color(176, 180, 190, 255), HumanBones.HandR, 0.003f * sz, Metal);
                break;
            }
            case HeldProp.Net:
            {
                // A pole up and ahead from the hand, a hoop at its end and a pale bag hanging from it
                var tip = palm + new Vector3(-0.03f, 0.62f, 0.48f) * sz;
                var hoop = tip + new Vector3(0, 0.06f, 0.09f) * sz;
                m.Capsule(palm, tip, 0.01f * sz, Math.Max(least, 0.009f * sz), s.PropColor ?? new Color(176, 136, 84, 255), HumanBones.HandR, 0.003f * sz, Wood);
                m.Torus(hoop, 0.1f * sz, least, new Color(176, 180, 190, 255), HumanBones.HandR, 0.003f * sz, Metal, Pitch(0.5f));
                m.Ellipsoid(hoop + new Vector3(0, -0.085f, 0.025f) * sz, new Vector3(0.082f, 0.105f, 0.082f) * sz, new Color(238, 238, 228, 255), HumanBones.HandR, 0.01f * sz, Cloth);
                break;
            }
            case HeldProp.Parasol:
            {
                // Over the right shoulder: the shaft from the hand up behind the head, the canopy a shallow dome (the top of
                // an ellipsoid cut off underneath and hollowed, so from below it is a hollow: a flattened ellipsoid whole
                // read as a plate, and cut flat as a tray) with a rim in the accent colour round its edge and a tip over
                // its middle
                var canopy = new Vector3(-0.15f * sz, f.Crown + 0.08f * sz, -0.24f * sz);
                var tilt = Quaternion.Concatenate(Quaternion.CreateFromAxisAngle(Vector3.UnitZ, 0.32f), Pitch(-0.5f));
                var up = Vector3.Transform(Vector3.UnitY, tilt);
                const float Rise = 0.12f, Under = 0.08f, Across = 0.436f;
                var cloth = s.PropColor ?? s.Top;
                m.Ellipsoid(canopy - up * (Under * sz), new Vector3(Across, Rise + Under, Across) * sz, cloth, HumanBones.Chest, 0f, Cloth, tilt);
                m.Box(canopy - up * (0.3f * sz), new Vector3(0.6f, 0.3f, 0.6f) * sz, 0f, cloth, HumanBones.Chest, 0f, op: SdfOp.Cut, rotation: tilt);
                m.Ellipsoid(canopy - up * ((Under + 0.025f) * sz), new Vector3(Across - 0.02f, Rise + Under - 0.005f, Across - 0.02f) * sz, Shade(cloth, 0.8f), HumanBones.Chest, 0f,
                    Cloth, tilt, SdfOp.Cut);
                float rim = Across * MathF.Sqrt(1f - Under * Under / ((Rise + Under) * (Rise + Under)));
                m.Torus(canopy, rim * sz, 0.02f * sz, s.Accent, HumanBones.Chest, 0.004f * sz, Cloth, tilt);
                m.Sphere(canopy + up * ((Rise + 0.012f) * sz), 0.018f * sz, s.Accent, HumanBones.Chest, 0.006f * sz, Cloth);
                m.Capsule(palm, canopy, Math.Max(least, 0.01f * sz), Math.Max(least, 0.01f * sz), new Color(112, 84, 64, 255), HumanBones.HandR, 0.003f * sz, Wood);
                break;
            }
            case HeldProp.Pickaxe:
            {
                // Over the right shoulder: the handle from the hand up and back, the head across its top
                var low = palm;
                var head = new Vector3(-f.Shoulder.X - 0.03f * sz, f.ShoulderY + 0.2f * sz, -0.07f * sz);
                m.Capsule(low, head, 0.013f * sz, 0.012f * sz, s.PropColor ?? new Color(150, 108, 66, 255), HumanBones.HandR, 0.003f * sz, Wood);
                m.Capsule(head + new Vector3(0, -0.03f, 0.19f) * sz, head + new Vector3(0, 0.03f, -0.21f) * sz, 0.02f * sz, Math.Max(least, 0.009f * sz), new Color(150, 154, 166, 255),
                    HumanBones.HandR, 0.004f * sz, Metal);
                break;
            }
            case HeldProp.Guitar:
            {
                // Slung across the front: the body at the hips, the neck up to the left shoulder, a dark sound hole
                var colour = s.PropColor ?? new Color(196, 120, 58, 255);
                var along = Vector3.Normalize(new Vector3(0.5f, 0.86f, 0f));
                var turn = AlignY(along);
                var body = new Vector3(-0.03f * sz, f.HipY + 0.02f * sz, f.PelvisD + 0.055f * sz);
                m.Ellipsoid(body, new Vector3(0.12f, 0.105f, 0.032f) * sz, colour, HumanBones.Spine, 0.015f * sz, Wood, turn);
                m.Ellipsoid(body + along * (0.14f * sz), new Vector3(0.09f, 0.075f, 0.03f) * sz, colour, HumanBones.Spine, 0.025f * sz, Wood, turn);
                m.Capsule(body + along * (0.2f * sz), body + along * (0.5f * sz), 0.014f * sz, 0.012f * sz, new Color(84, 56, 40, 255), HumanBones.Spine, 0.004f * sz, Wood);
                m.Paint(m.Sphere(body + along * (0.065f * sz) + new Vector3(0, 0, 0.032f * sz), 0.026f * sz, new Color(52, 36, 28, 255), HumanBones.Spine, GrownPaintEdge), false, HumanBones.Spine);
                break;
            }
            case HeldProp.Camera:
            {
                // A television camera on the right shoulder: a box half a head long, a handle on top, a lens pointing ahead
                var colour = s.PropColor ?? new Color(58, 60, 70, 255);
                var at = new Vector3(-f.Shoulder.X - 0.02f * sz, f.ShoulderY + 0.07f * sz, 0.02f * sz);
                m.Box(at, new Vector3(0.05f, 0.055f, 0.12f) * sz, 0.012f * sz, colour, HumanBones.ClavicleR, 0.003f * sz, SurfaceMaterial.Plastic);
                m.Capsule(at + new Vector3(0, 0.06f, -0.045f) * sz, at + new Vector3(0, 0.06f, 0.045f) * sz, 0.01f * sz, 0.01f * sz, colour, HumanBones.ClavicleR, 0.003f * sz, SurfaceMaterial.Plastic);
                m.Cylinder(at + new Vector3(0, 0.005f, 0.12f) * sz, 0.035f * sz, 0.026f * sz, 0.006f * sz, new Color(28, 30, 36, 255), HumanBones.ClavicleR, 0.003f * sz, SurfaceMaterial.Plastic,
                    Pitch(MathF.PI / 2f));
                break;
            }
            case HeldProp.FloatRing:
            {
                // Round the waist, striped white four times round
                var at = new Vector3(0, f.HipY + 0.06f * sz, 0.002f * sz);
                float ring = f.PelvisW * 1.08f + 0.04f * sz;
                m.Torus(at, ring, 0.042f * sz, s.PropColor ?? new Color(240, 96, 80, 255), HumanBones.Hips, 0f, SurfaceMaterial.Plastic);
                for (int i = 0; i < 4; i++)
                {
                    float a = (i + 0.5f) * MathF.PI / 2f;
                    var stripe = at + new Vector3(MathF.Sin(a), 0, MathF.Cos(a)) * ring;
                    m.Paint(m.Box(stripe, new Vector3(0.026f, 0.06f, 0.026f) * sz, 0f, new Color(248, 248, 244, 255), HumanBones.Hips, GrownPaintEdge,
                        rotation: Quaternion.CreateFromAxisAngle(Vector3.UnitY, a)), false, HumanBones.Hips);
                }
                break;
            }
        }
    }
}
