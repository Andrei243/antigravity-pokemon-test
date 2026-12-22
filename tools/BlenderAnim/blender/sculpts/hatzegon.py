# Hatzegon (Hațegon, Carpathia No. 10142), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hatzegon.py -- <the export's Hatzegon.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10142-Hatzegon.jpg) and its brief (CP-dex-3, "142. Hatzegon: the
# giant pterosaur"): Hatzlet's frame (sibling("hatzlet")) on a skeleton 1.4 times as large, grown heavy. A massive beak,
# deep as the skull and hooked at its end; a crown of broken stone, its spires swept back over the head, one slab of it
# low over a small hard eye; a short neck corded with muscle, a deep chest, arms like pillars that bend and swell, planted
# wide on clawed hands; a ridge of the same stone over the shoulders and down the back; dark folded wings with an ochre
# edge, thrown up behind; bent hind legs, a long tail that hangs and turns up at its point.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, hull, srgb, unit, tube, args, sibling

hz = sibling("hatzlet")
m, lu = hz.m, hz.lu

COAT, SHADE, LIT, UNDER = "#C69A5C", "#8A6440", "#D6AE72", "#9C7549"
STONE, STONE2, STONE3, CRACK, INK = "#AE9B80", "#97866D", "#BDAB90", "#5E5144", "#17130F"


class Giant(hz.Chick):
    K, YAW, VOXEL = 1.4, -19, 0.01
    COLOURS = dict(coat=COAT, shade=SHADE, lit=LIT, under=UNDER, beak="#C0AE92", beakd="#9A866E", web="#7C5C35", webd="#4E3A25", webl="#94713F", claw="#6E665A", line="#4E3A2B", edge="#B98A4C", iris="#D9C79A")
    TRUNK = ((-0.178, 0.43, 0.088, 0.105, 0.1), (-0.13, 0.43, 0.126, 0.14, 0.13), (-0.05, 0.43, 0.13, 0.132, 0.138), (0.04, 0.415, 0.11, 0.106, 0.118), (0.11, 0.4, 0.092, 0.09, 0.1), (0.165, 0.392, 0.07, 0.068, 0.076), (0.2, 0.386, 0.042, 0.042, 0.048))
    BREAST = ((0, -0.155, 0.425), (0.105, 0.085, 0.12))
    NECK = (((0, -0.07, 0.46), 0.112, 0.12, 0.12), ((-0.002, -0.14, 0.54), 0.098, 0.108, 0.102), ((-0.008, -0.195, 0.6), 0.088, 0.096, 0.09), ((-0.012, -0.225, 0.655), 0.088, 0.094, 0.088))
    HEAD, SIZE, HYAW, HPITCH = (-0.014, -0.25, 0.68), 0.128, -6, 0
    SHOULDER = ((0.112, -0.098, 0.455), (0.082, 0.095, 0.098))
    ARM = (((0.112, -0.105, 0.445), 0.072, 0.08, 0.086), ((0.165, -0.075, 0.375), 0.068, 0.07, 0.072), ((0.208, -0.035, 0.3), 0.054, 0.056, 0.056), ((0.224, -0.07, 0.222), 0.058, 0.06, 0.058), ((0.234, -0.125, 0.125), 0.044, 0.045, 0.045), ((0.238, -0.155, 0.062), 0.039, 0.038, 0.04))
    HAND = dict(w=0.049, L=0.074, r=0.021, h=0.062, clawl=0.62)
    HIP = ((0.088, 0.105, 0.365), (0.058, 0.084, 0.092))
    SHANK = (((0.094, 0.085, 0.335), 0.056, 0.062, 0.068), ((0.114, 0.045, 0.255), 0.052, 0.054, 0.058), ((0.124, 0.095, 0.17), 0.039, 0.04, 0.043), ((0.126, 0.135, 0.105), 0.033, 0.034, 0.036), ((0.126, 0.118, 0.045), 0.035, 0.036, 0.033))
    FOOT = dict(w=0.041, L=0.056, r=0.0185, h=0.052, clawl=0.6)
    TAIL = ([(0, 0.165, 0.395), (0.03, 0.235, 0.355), (0.075, 0.305, 0.3), (0.13, 0.365, 0.262), (0.185, 0.41, 0.255)], [0.056, 0.044, 0.034, 0.022, 0.005])
    FINGER = [(0, 0, 0), (0.07, 0.125, 0.062), (0.135, 0.235, 0.2), (0.17, 0.315, 0.38), (0.176, 0.35, 0.57)]
    EDGE = [((0.138, 0.255, 0.42), (0.088, 0.13, 0.13)), ((0.055, 0.24, 0.345), (0.05, 0.12, 0.125))]
    SKULL = (("skull", (0, 0.1, 0.05), (0.88, 1.02, 0.86), (0, 0, 0)), ("cheek", (0.44, -0.22, -0.4), (0.44, 0.56, 0.48), (0, 0, 0)))
    BILL = (((0, -0.3, -0.12), 0.72, 0.86, 0.72), ((0, -0.85, -0.34), 0.66, 0.86, 0.74), ((0, -1.5, -0.8), 0.52, 0.68, 0.66), ((0, -2.05, -1.28), 0.36, 0.42, 0.5), ((0, -2.42, -1.78), 0.2, 0.2, 0.28), ((0, -2.5, -2.12), 0.07, 0.07, 0.09))
    HORN = (-0.66, 0.34, 0.26)
    TONGUE = ((-1.4, -0.8, -0.35, 0.02), (-0.96, -0.56, -0.26, -0.1), 0.23)
    LIP = ((0.06, -0.08), (-0.1, -0.06), (-0.35, -0.24), (-0.8, -0.66), (-1.3, -1.16), (-1.85, -1.6), (-2.25, -1.86))
    NOSTRIL = ((-1.12, -0.04), (-1.24, -0.12), (-1.42, -0.36))
    BROWLINE = ()


def splinter(b, d, L, w, t, face, seed, blunt=0.3):
    """A spire of broken stone from b along d: L long, w and t its half breadth and half depth, chiselled off at its end."""
    rs = np.random.RandomState(seed); d = unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n); P = []
    for f, g in ((-0.25, 0.8), (0.12, 0.98), (0.55, 0.92), (0.86, 0.6)):
        for a in np.linspace(0, 2 * math.pi, 5, endpoint=False) + rs.uniform(-0.4, 0.4, 5):
            P.append(np.array(b) + d * L * (f + rs.uniform(-0.12, 0.09)) + (x * math.cos(a) * w * 1.22 + n * math.sin(a) * t * 1.15) * g * rs.uniform(0.72, 1.14))
    P += [np.array(b) + d * L + x * w * rs.uniform(-0.1, 0.5) * blunt * 2, np.array(b) + d * L * 0.96 - x * w * blunt * rs.uniform(0.5, 1)]
    return hull(P, merge=10)


def hatzegon(src, out):
    b = hz.Beast(src, Giant); k, F, C = b.k, b.F, b.C; K = b.K; g = F.g
    b.body(); b.head()
    for s in (1, -1):                                        # the breast's two muscles, the swell of the upper arm
        k.add(f"pec{s}", b.T.put(ell(np.array((0.056 * s, -0.19, 0.415)) * K, np.array((0.066, 0.05, 0.062)) * K, rot=(-20, 0, 18 * s))), COAT, "body")
        k.add(f"biceps{s}", b.T.put(ell(np.array((0.168 * s, -0.112, 0.385)) * K, np.array((0.045, 0.05, 0.068)) * K, rot=(-24, 28 * -s, 0))), COAT, "leg" + "RL"[s < 0])
    fur = hz.Fur(k, Giant.VOXEL, 4, 3)
    b.wings(); b.face(fur.tree)
    b.folds(fur.tree, (("body", ((0.012, -0.24, 0.44), (0.03, -0.232, 0.4), (0.075, -0.2, 0.36))), ("head", ((0.075, -0.235, 0.62), (0.07, -0.24, 0.57), (0.05, -0.235, 0.52))), ("head", ((0.1, -0.2, 0.6), (0.11, -0.17, 0.55), (0.1, -0.17, 0.51))),
                        ("leg{s}", ((0.15, -0.17, 0.44), (0.18, -0.135, 0.4), (0.2, -0.1, 0.35))), ("leg{s}", ((0.25, -0.12, 0.27), (0.265, -0.13, 0.22), (0.262, -0.15, 0.17))), ("hind{s}", ((0.13, 0.05, 0.4), (0.15, 0.025, 0.35), (0.15, 0.02, 0.3)))), r=0.0042)
    # the crown: spires swept back over the skull, and on each side a slab that comes down over the eye
    S = {STONE: [], STONE2: [], STONE3: []}
    side = F.way((1, 0, 0))
    for i, (p, t, w, q, col) in enumerate((
            ((0, -0.1, 0.72), (0, 0.3, 2.15), 0.46, 0.34, STONE), ((0, 0.45, 0.72), (0.0, 1.15, 1.72), 0.4, 0.32, STONE2), ((0, -0.62, 0.66), (0, -0.5, 1.6), 0.3, 0.26, STONE2), ((0, 0.75, 0.4), (0, 1.62, 1.06), 0.36, 0.3, STONE),
            ((0.42, 0.1, 0.62), (0.72, 0.62, 1.78), 0.34, 0.26, STONE3), ((0.4, -0.5, 0.66), (0.6, -0.5, 1.42), 0.24, 0.2, STONE), ((0.62, 0.42, 0.4), (0.95, 1.28, 1.18), 0.32, 0.24, STONE), ((0.7, 0.5, 0.05), (0.92, 1.3, 0.46), 0.26, 0.2, STONE2), ((0.66, 0.5, -0.3), (0.84, 1.02, -0.2), 0.17, 0.14, STONE),
            ((0.66, -0.62, 0.38), (0.8, 0.3, 0.74), 0.26, 0.17, STONE3))):
        for s in ((1, -1) if p[0] else (1,)):
            m_ = np.array([s, 1, 1.0]); a, e = F.at(np.array(p) * m_), F.at(np.array(t) * m_)
            S[col].append(splinter(a, e - a, np.linalg.norm(e - a), w * g, q * g, side * s, 70 + i * 2 + (s < 0), blunt=0.36))
    for c, L in S.items():
        k.add(f"crown{c[1:]}", m.join(L), c, "head", fuse=False, surface="shell")
    # the same stone over the shoulders and down the back
    R = {}
    for i, (bone, p, d, L, w, col) in enumerate((
            ("body", (0.02, -0.06, 0.55), (0.1, 0.5, 1), 0.19, 0.05, STONE), ("body", (-0.03, -0.1, 0.55), (-0.2, 0.4, 1), 0.15, 0.043, STONE2), ("body", (-0.025, 0.0, 0.54), (-0.15, 0.6, 1), 0.17, 0.046, STONE3), ("body", (0.03, 0.03, 0.53), (0.15, 0.7, 1), 0.15, 0.042, STONE2),
            ("body", (0.0, 0.085, 0.5), (0, 0.8, 1), 0.12, 0.036, STONE), ("body", (0.0, 0.14, 0.47), (0, 0.8, 0.9), 0.09, 0.03, STONE2), ("body", (0.075, -0.03, 0.52), (0.5, 0.5, 1), 0.12, 0.038, STONE3), ("body", (-0.075, -0.03, 0.52), (-0.5, 0.5, 1), 0.12, 0.038, STONE),
            ("legR", (0.105, -0.115, 0.545), (0.4, -0.05, 1), 0.085, 0.04, STONE), ("legL", (-0.105, -0.115, 0.545), (-0.4, -0.05, 1), 0.085, 0.04, STONE2), ("legR", (0.135, -0.075, 0.53), (0.8, 0.4, 1), 0.1, 0.038, STONE2), ("legL", (-0.135, -0.075, 0.53), (-0.8, 0.4, 1), 0.1, 0.038, STONE3), ("legR", (0.155, -0.125, 0.5), (0.9, -0.2, 0.8), 0.055, 0.034, STONE3), ("legL", (-0.155, -0.125, 0.5), (-0.9, -0.2, 0.8), 0.055, 0.034, STONE),
            ("tail", (0.012, 0.2, 0.43), (0.1, 0.7, 1), 0.05, 0.02, STONE), ("tail", (0.045, 0.262, 0.375), (0.2, 0.6, 1), 0.04, 0.017, STONE2), ("tail", (0.095, 0.325, 0.315), (0.2, 0.6, 1), 0.032, 0.014, STONE), ("body", (0.03, -0.16, 0.6), (0.1, 0.8, 0.9), 0.07, 0.026, STONE2), ("body", (-0.03, -0.155, 0.6), (-0.1, 0.8, 0.9), 0.06, 0.024, STONE))):
        q = b.p(p); R.setdefault((bone, col), []).append(splinter(q, b.T.way(*d), L * K, w * K, w * 0.75 * K, b.T.way(1, 0, 0), 120 + i, blunt=0.34))
    for (bone, c), L in R.items():
        k.add(f"ridge{bone}{c[1:]}", m.join(L), c, bone, fuse=False, surface="shell")
    H = "head"
    b.stones(fur, ((H, (0.88, 0.12, -0.05), 0.02, 0.024), (H, (0.8, 0.2, -0.36), 0.013, 0.015), (H, (0.8, -0.1, -0.52), 0.011, 0.012), (H, (0.76, 0.0, -0.7), 0.012, 0.012), (H, (0.74, -0.22, -0.74), 0.009, 0.01), (H, (0.7, 0.36, -0.62), 0.016, 0.018),
                   ("legR", (0.17, -0.15, 0.475), 0.03, 0.026), ("legR", (0.185, -0.12, 0.44), 0.012, 0.012), ("legR", (0.165, -0.175, 0.43), 0.013, 0.013), ("legR", (0.15, -0.19, 0.46), 0.011, 0.012), ("legR", (0.195, -0.09, 0.45), 0.014, 0.014),
                   ("legL", (-0.17, -0.15, 0.475), 0.03, 0.026), ("legL", (-0.185, -0.13, 0.44), 0.013, 0.012), ("legL", (-0.165, -0.175, 0.43), 0.013, 0.013), ("body", (0.09, 0.09, 0.46), 0.022, 0.018), ("body", (-0.09, 0.09, 0.46), 0.022, 0.018)), 160)
    # cracks in the horn
    for i, L in enumerate((((-1.3, 0.12), (-1.2, -0.25), (-1.42, -0.62), (-1.3, -0.95)), ((-0.62, 0.24), (-0.74, -0.1), (-0.6, -0.36)), ((-1.95, -0.62), (-1.82, -0.95), (-1.98, -1.25)))):
        for s in (1, -1):
            P = [p for p in (b.cast(fur.tree, y, z, s, 0.004) for y, z in np.array([np.array(L[j]) + (np.array(L[j + 1]) - L[j]) * t for j in range(len(L) - 1) for t in (0, 0.33, 0.67)] + [L[-1]])) if p is not None]
            if len(P) > 3:
                k.add(f"crack{i}{s}", tube(P, np.linspace(0.02, 0.008, len(P)) * g, seg=5, per=1), CRACK, "head", fuse=False)
    m.build(k, b.skin, voxel=Giant.VOXEL, smooth=4, band=0.0084, wband=0.042)
    HARD = [(-1.05, -0.5), (-0.5, 0.0), (0.05, 0.36), (0.6, 0.62), (1.02, 0.66), (1.05, 0.1), (0.7, -0.55), (0.1, -0.86), (-0.55, -0.82)]
    lu.eyes(k, F, (0.8, -0.48, 0.12), (0.92, -0.38, 0.06), (0.25, 0.23), HARD, b.eye(), COAT, INK, rim=INK, rimwide=1.18, line=0.18, lift=0.006, shut=1.1)
    k.export(out)


if __name__ == "__main__":
    hatzegon(*args())
