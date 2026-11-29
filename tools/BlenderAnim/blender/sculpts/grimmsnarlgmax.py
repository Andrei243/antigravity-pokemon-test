# The Gigantamax Grimmsnarl sculpted from nothing on the skeleton and clips of the game's own export of the form
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grimmsnarlgmax.py -- <the export's Grimmsnarl-Gmax.glb> <out.glb>
# Grown from grimmsnarl.py (sibling): its green face with the horn of a nose, the small angry eyes with red pupils,
# the open grin and its fangs, the cupped green ears lined red, the green stripe and red diamond down the chest, the
# locks of hair with pointed tips; and through it impidimp.py's fangs, claws and eyes.
#
# The design, from the two pictures (both drawn from behind, the figure leaning away from the viewer): a lanky giant
# of dark navy hair on long muscled legs. Largest masses first, as shares of the height:
#   1. the legs, 0.6 of the height from the hips down, thick bulging thighs (0.12 across) and calves (0.1), set wide,
#      each foot a spray of three long curved talons;
#   2. the arms: the right (+X) carried forward at shoulder height in a great sleeve of hair that flares on top, three
#      long hooked claws hanging from its end; the left (-X) hanging down beside the thigh, four long finger locks
#      curling at its end (in the art both are flung forward and out: carried forward and down here);
#   3. the hunched trunk, broad shoulders (0.33 across) over a pinched waist;
#   4. the head, small on the hunched shoulders, ringed by a crown of dark spikes glowing red between them, two of
#      them the line's tall green ears;
#   5. the kit's red clouds round the crown.
# The old C# sculptor's legs "like stilts" are the design's: kept long, as the pictures have them, but thick and bent.
# The skeleton: body (0, 0, 0.62), armL/R (-+0.17, 0, 0.74), head (0, -0.05, 0.8), legL/R (-+0.11, 0, 0.46).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, hull, srgb, inside, smoothstep, unit, polygon, slab, max_cloud, MAX_RED,
                       args, sibling)

g = sibling("grimmsnarl")
imp = g.imp
on_head, ear, fang, claw, lock, chinned = imp.on_head, imp.ear, imp.fang, imp.claw, g.lock, g.chinned

HAIR, DEEP, LIGHT = "#2B2545", "#1E1A33", "#7E70AC"     # very dark navy-violet, lilac only in the fibre bands
SLEEVE = "#463C6E"
GREEN, RED, LINING, MOUTH, TEETH = g.GREEN, g.RED, g.LINING, g.MOUTH, g.TEETH
WHITE, PUPIL, LIDLINE = g.WHITE, g.PUPIL, g.LIDLINE
GLOW = "#D8405E"

UP = np.array([0.0, -0.035, 0.145])          # the base's head parts moved to this form's head
F, FR = g.F + UP, g.FR
HOOD, HOODR = g.HOOD + UP, g.HOODR * np.array([0.92, 0.95, 0.9])


def grimmsnarl_gmax(src, out_path):
    k = Kit(src, coat="hair")

    # --- 1. the legs: thick thighs and calves, bent a little, set wide; a spray of talons each ----------------------
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        HIP, KNEE, ANK = np.array([0.12, 0.0, 0.62]), np.array([0.19, -0.05, 0.35]), np.array([0.235, -0.01, 0.075])
        k.add(f"thigh{side}", tube(np.array([HIP, (HIP + KNEE) / 2 + (0.01, -0.01, 0), KNEE]) * m,
                                   [0.085, 0.082, 0.056]), HAIR, f"leg{side}")
        k.add(f"calf{side}", tube(np.array([KNEE, (KNEE + ANK) / 2 + (0.0, 0.02, 0.03), ANK]) * m,
                                  [0.056, 0.064, 0.038]), HAIR, f"leg{side}")
        k.add(f"foot{side}", ell((ANK + (0.0, -0.03, -0.035)) * m, (0.055, 0.075, 0.04)), DEEP, f"leg{side}")
        for j, (dx, dy) in enumerate(((-0.6, -1.0), (0.1, -1.0), (0.8, -0.6))):
            b = ANK + np.array([0.025 * dx, -0.07, -0.05])
            k.add(f"talon{side}{j}", claw(b * m, np.array([dx * 0.5 * s, dy, 0.18]), 0.17, 0.05, 0.034), LIGHT,
                  f"leg{side}", fuse=False, surface="shell")
        k.add(f"spur{side}", claw((ANK + (0.0, 0.04, -0.05)) * m, np.array([0.3 * s, 1, 0.1]), 0.09, 0.04, 0.03),
              LIGHT, f"leg{side}", fuse=False, surface="shell")
    # the muscles' fibres: lilac bands along each thigh (three) and calf (two), front and back, by the offset from
    # the leg's own line
    def leg_bands(P):
        x, z = np.abs(P[:, 0]), P[:, 2]
        xt = 0.12 + 0.07 * np.clip((0.62 - z) / 0.27, 0, 1)                    # the thigh's line
        xc = 0.19 + 0.045 * np.clip((0.35 - z) / 0.275, 0, 1)                  # the calf's
        d = np.where(z > 0.35, x - xt, x - xc)
        m = np.zeros(len(P))
        for o in (-0.048, 0.0, 0.048):
            m = np.maximum(m, inside(np.abs(d - o) - 0.011, 0.003) * inside(z - 0.6) * inside(0.37 - z))
        for o in (-0.028, 0.028):
            m = np.maximum(m, inside(np.abs(d - o) - 0.01, 0.003) * inside(z - 0.33) * inside(0.11 - z))
        return m
    k.paint(leg_bands, LIGHT, on=["thigh", "calf"])

    # --- 3. the hunched trunk -------------------------------------------------------------------------------------
    k.add("hips", ell((0, 0.005, 0.63), (0.17, 0.12, 0.09)), HAIR, "body")
    k.add("waist", ell((0, -0.01, 0.71), (0.13, 0.11, 0.09)), HAIR, "body")
    k.add("chest", ell((0, -0.05, 0.83), (0.21, 0.15, 0.13), rot=(18, 0, 0)), HAIR, "body")
    k.add("hump", ell((0, 0.04, 0.88), (0.16, 0.12, 0.1)), HAIR, "body")

    def stripe(P):
        z = P[:, 2]
        w = 0.02 + 0.02 * np.clip(1 - np.abs(z - 0.72) / 0.08, 0, 1)
        return inside(np.abs(P[:, 0]) - w, 0.003) * inside(z - 0.88, 0.003) * inside(0.64 - z, 0.003) * (P[:, 1] < -0.05)
    k.paint(stripe, GREEN, on=["chest", "waist", "hips"])
    k.paint(lambda P: inside(np.abs(P[:, 0]) / 0.028 + np.abs(P[:, 2] - 0.875) / 0.04 - 1, 0.003) * (P[:, 1] < -0.1),
            RED, on=["chest"])
    # the maroon glow on the upper back the pictures show
    k.paint(lambda P: inside(np.hypot(P[:, 0] + 0.08, (P[:, 2] - 0.9) * 1.3) - 0.035, 0.004) * (P[:, 1] > 0.08),
            "#6F2450", on=["hump", "chest"])
    # five lilac fibre bands down the back, curving a little
    def back_bands(P):
        x, z = P[:, 0], P[:, 2]
        bend = 0.018 * np.sin((z - 0.6) * 11)
        m = np.zeros(len(P))
        for o in (-0.12, -0.06, 0.0, 0.06, 0.12):
            m = np.maximum(m, inside(np.abs(x - o * (1 + 0.4 * (z - 0.64)) - bend * np.sign(o)) - 0.011, 0.003))
        return m * (P[:, 1] > 0.03) * inside(z - 0.97) * inside(0.64 - z) * (1 - inside(np.hypot(x + 0.08, (z - 0.9) * 1.3) - 0.04))
    k.paint(back_bands, LIGHT, on=["hips", "waist", "chest", "hump"])

    # --- 2. the arms ------------------------------------------------------------------------------------------------
    # +X, the signature: flung out level with the shoulder and a little forward, its hair a wide bell of a sleeve
    # flaring from the elbow to the wrist, three long hooked claws hanging from the hand (a fifth of the height each)
    SH, EL, WR = np.array([0.22, 0.0, 0.86]), np.array([0.38, -0.035, 0.87]), np.array([0.55, -0.075, 0.86])
    k.add("shoulderR", ell(SH, (0.11, 0.1, 0.1)), HAIR, "armR")
    k.add("upperR", tube([SH, (SH + EL) / 2, EL], [0.085, 0.08, 0.07]), HAIR, "armR")
    k.add("foreR", tube([EL, (EL + WR) / 2, WR], [0.068, 0.064, 0.058]), HAIR, "armR")
    ad = unit(*(WR - EL))
    L = float(np.linalg.norm(WR - EL))
    # the sleeve: a flared wedge of hair in the arm's upright plane, from the elbow out past the wrist, widening
    # downward to two ragged points; a lilac plate a little larger and thinner inside it is its rim
    out = [(-0.03, 0.075), (L * 0.5, 0.1), (L + 0.07, 0.13), (L + 0.03, 0.03), (L + 0.09, -0.12), (L + 0.0, -0.08),
           (L * 0.75, -0.22), (L * 0.4, -0.12), (-0.03, -0.07)]
    k.add("sleeveR", slab(out, EL, ad, (0, 0, 1), 0.06), SLEEVE, "armR", fuse=False, surface="hair")
    rim = [(a * 1.06 + (0.01 if a > 0.05 else -0.01), b * 1.1) for a, b in out]
    k.add("sleeverimR", slab(rim, EL, ad, (0, 0, 1), 0.034), LIGHT, "armR", fuse=False, surface="hair")
    HD = WR + ad * 0.06
    k.add("handR", ell(HD, (0.065, 0.06, 0.055)), HAIR, "armR")
    for j, dy in enumerate((-0.045, 0.0, 0.045)):
        a = HD + np.array([0.03, dy, -0.03])
        lock(k, f"clawR{j}", [a, a + (0.05, dy * 0.4 - 0.02, -0.08), a + (0.07, dy * 0.6 - 0.05, -0.17)],
             [0.034, 0.03, 0.022], (1, 0, 0.3), HAIR, "armR", tip=0.08)
    # -X: hanging down beside the thigh, four finger locks curling at its end
    SH, EL, WR = np.array([-0.22, 0.0, 0.85]), np.array([-0.3, -0.03, 0.66]), np.array([-0.3, -0.1, 0.5])
    k.add("shoulderL", ell(SH, (0.11, 0.1, 0.1)), HAIR, "armL")
    k.add("upperL", tube([SH, (SH + EL) / 2 + (-0.01, 0, 0), EL], [0.082, 0.077, 0.066]), HAIR, "armL")
    k.add("foreL", tube([EL, (EL + WR) / 2, WR], [0.066, 0.07, 0.058]), HAIR, "armL")
    for j, dy in enumerate((-0.05, -0.017, 0.017, 0.05)):
        a = WR + np.array([0.0, dy - 0.03, -0.04])
        lock(k, f"fingerL{j}", [a, a + (-0.02, -0.05, -0.06), a + (0.0, -0.09, -0.13)], [0.028, 0.024, 0.018],
             (1, 0, 0), HAIR, "armL", tip=0.07)
    # a lilac fibre band over each shoulder's top
    k.paint(lambda P: inside(np.abs(P[:, 1] - 0.0) - 0.014, 0.003) * smoothstep(0.88, 0.91, P[:, 2]), LIGHT,
            on=["shoulder"])
    # locks of hair rising off the shoulders, laid back
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        r, t = np.array([0.2, 0.05, 0.92]), np.array([0.29, 0.14, 1.0])
        lock(k, f"wisp{side}", np.array([r, (r + t) / 2 + (0.03, 0, -0.01), t]) * m, [0.05, 0.036, 0.024],
             (0, 1, 0.3), HAIR, "body", tip=0.06)

    # --- 4. the head: the base's hood and face, a crown of spikes ---------------------------------------------------
    k.add("hood", ell(HOOD, HOODR), HAIR, "head")
    k.add("hoodback", ell(HOOD + (0, 0.06, -0.08), (0.13, 0.11, 0.13)), HAIR, "head")
    k.add("face", ell(F, FR, deform=chinned), GREEN, "head", surface="skin")
    def in_face(P):
        q = (P - F) / FR
        q[:, 0] /= 1 - 0.45 * np.clip(-q[:, 2], 0, 1)
        return np.linalg.norm(q, axis=1)
    k.paint(lambda P: inside(1.04 - in_face(P), 0.004), HAIR, on=["face", "hood"])
    k.paint(lambda P: inside(in_face(P) - 1.04, 0.004), GREEN, on=["face", "hood"])
    # the red glow on the crown between the spikes
    k.paint(lambda P: inside(HOOD[2] + 0.1 - P[:, 2], 0.01) * (P[:, 1] > F[1] + 0.06), GLOW, on=["hood"])
    NB, NS = F + np.array([0, -0.045, 0.0]), 1.25
    k.add("nose", hull([NB + NS * np.array(p) for p in ((0.022, 0.01, -0.025), (-0.022, 0.01, -0.025), (0, 0.012, 0.03),
                        (0.016, -0.02, 0.0), (-0.016, -0.02, 0.0), (0, -0.035, -0.012), (0.008, -0.05, 0.06),
                        (-0.008, -0.05, 0.06), (0, -0.06, 0.15))]), GREEN, "head", fuse=False, surface="skin")
    # the crown: five dark spikes round the top behind the face, red at their roots; the two ears at its sides
    for j, a in enumerate((-1.25, -0.6, 0.0, 0.6, 1.25)):
        base = HOOD + np.array([math.sin(a) * HOODR[0] * 0.75, 0.02 + math.cos(a) * HOODR[1] * 0.5, HOODR[2] * 0.75])
        d = np.array([math.sin(a) * 0.45, 0.25 + 0.15 * math.cos(a), 1.0])
        k.add(f"crown{j}", fang(base, d, 0.11 - 0.015 * abs(j - 2), 0.045, 0.03, toward=(math.sin(a), math.cos(a), 0)),
              DEEP, "head", fuse=False, surface="hair")
    for s, side in ((1, "R"), (-1, "L")):
        base, nrm = on_head(s * 0.85, 0.62, HOOD, HOODR)
        ear(k, f"ear{side}", base - nrm * 0.03, (s * 0.35, 0.05, 0.95), (s * 0.3, -0.95, 0.05), 0.15, 0.045, 0.016,
            GREEN, LINING, "head", cup=0.45, curl=0.05, surface="skin")
    # the grin
    p, n = on_head(0.0, -0.44, F, FR)
    k.decal(p, unit(0, -1, -0.3), (0.054, 0.04), srgb(MOUTH), eps=0.003, rings=12, segs=72,
            outline=polygon([(-1, 0.6), (-0.5, 0.75), (0, 0.65), (0.5, 0.75), (1, 0.6), (0.7, -0.4),
                             (0.3, -0.85), (0, -0.95), (-0.3, -0.85), (-0.7, -0.4)]))
    for j, (a, e, dz) in enumerate([(-0.45, -0.2, -1), (0.0, -0.17, -1), (0.45, -0.2, -1), (-0.28, -0.72, 1),
                                    (0.28, -0.72, 1)]):
        fp, fn = on_head(a, e, F, FR)
        k.add(f"tooth{j}", fang(fp + fn * 0.001, (0, -0.5, dz), 0.042, 0.026, 0.016, toward=fn), TEETH, "head",
              fuse=False, surface="shell")

    # --- 5. the red clouds round the crown, behind the face --------------------------------------------------------
    #        two wisps in open air behind the crown, clear of the ears and the face, under the crown's tips
    for i, path in enumerate(([(0.1, 0.13, 1.04), (0.05, 0.18, 1.06), (-0.02, 0.2, 1.07), (-0.08, 0.18, 1.06)],
                              [(-0.31, 0.0, 1.06), (-0.34, 0.04, 1.04), (-0.35, 0.08, 1.02), (-0.33, 0.11, 1.0)])):
        k.add(f"cloud{i}", max_cloud(path, 0.046), MAX_RED, "head", fuse=False, glow=MAX_RED)

    k.build(voxel=0.0085, smooth=4, band=0.008, wband=0.07)

    almond = [(1.0, 0.3), (0.5, 0.8), (-0.2, 0.45), (-1.0, -0.15), (-0.6, -0.7), (0.3, -0.85), (0.95, -0.35)]
    lay = imp.lay_eyes(k, F, FR, 0.55, 0.12, (0.028, 0.025), WHITE, PUPIL, GREEN, LIDLINE, pupil_r=0.42,
                       pupil_dv=-0.12, outline=almond)
    k.eye_states(lay)
    k.export(out_path)


if __name__ == "__main__":
    grimmsnarl_gmax(*args())
