# Zorila, the brother of dawn (Carpathia No. 10248), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py), on its eldest brother's frame (murgila.py, through sibling("murgila")):
#   blender --background --factory-startup --python sculpts/zorila.py -- <the export's Zorila.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10248-Zorila.jpg) and its brief: a light, quick
# deer, its coat brightening from grey at its slender legs through rose to gold along its back, a cream throat and
# belly, pale cream swirls on its shoulder and haunch. A long neck held high to a fine head with big ears and a gentle
# brown eye. Its mane of streaming morning light, pink above and gold below, falls in long wavy locks down both sides
# of the neck past the chest; its tail is a great fan of the same locks streaming back and down. Antlers of pale rose
# light branch up from its crown, and a small golden four-pointed morning star hangs between them.
# The dew drops at its hooves and the sparkles in the air are drawn effects and are left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, slab, lumpy, srgb, inside, smoothstep, unit, polygon, eye_look,
                       outward, args, sibling)

m = sibling("murgila")
GREY, ROSE, GOLD, CREAM = "#8C8592", "#E0B6AA", "#F2CC96", "#F3DFCE"
SWIRL, HOOF, NOSE, EARIN = "#FBEBD8", "#A27474", "#5E4446", "#C9A2A4"
PINK, DEEPPINK, ORANGE, YELLOW = "#F494AE", "#E87496", "#F6AE68", "#F9D27A"
ANTLER, STARG = "#F7A8C6", "#FFC83A"

# the skeleton: body (0, 0.02, 0.6), head (0, -0.16, 0.7), legs (+-0.06, -0.2, 0.52), hinds (+-0.06, 0.21, 0.52),
# tail (0, 0.24, 0.66)
LEG_X, FORE_Y, HIND_Y = 0.066, -0.2, 0.21
TRUNK = dict(z=0.575, w=0.1, l=0.27, d=0.155, y=0.02)        # the back at 0.73, the belly at 0.42
C, CR = np.array([0.0, -0.265, 1.0]), np.array([0.071, 0.082, 0.073])


def lock(k, name, pts, radii, col, bone, flat=0.55, mirror=True):
    """A broad lock of mane: a tube flattened across its own fall, its face to the side; fused so the locks flow as one."""
    k.add(name, blade(np.array(pts, float), list(radii), (1, 0, 0), flat), col, bone, mirror=mirror)


def zorila(src, out):
    k = Kit(src, coat="fur")
    m.trunk(k, TRUNK, ROSE, ROSE, ROSE)
    m.legs(k, LEG_X, FORE_Y, HIND_Y, 0.52, ROSE, r=(0.054, 0.038, 0.031, 0.033), shoulder=(0.06, 0.085, 0.16),
           thigh=(0.072, 0.11, 0.17), hock=0.055)
    m.hooves(k, LEG_X, FORE_Y, HIND_Y, 0.036, 0.045, HOOF)
    # grey at the hooves brightening to rose, gold along the back, a cream belly
    k.paint(lambda P: inside(P[:, 2] - 0.3, 0.12), GREY, on=["fore", "hind"])
    k.paint(lambda P: inside(0.66 - P[:, 2], 0.05), GOLD, on=["barrel", "chest", "rump", "shoulder", "thigh"])
    k.paint(lambda P: inside(P[:, 2] - 0.47, 0.03) * inside(np.abs(P[:, 0]) - 0.07, 0.03), CREAM,
            on=["barrel", "chest", "rump"])

    # pale cream swirls on the shoulder and the haunch, both sides: a curl of an arc and a hook
    def swirl(cy, cz, r, a0, a1, w):
        def mask(P):
            dy, dz = P[:, 1] - cy, P[:, 2] - cz
            rr = np.hypot(dy, dz)
            a = np.degrees(np.arctan2(dz, dy))
            band = inside(np.abs(rr - r) - w, 0.003)
            return band * inside(a0 - a, 2) * inside(a - a1, 2) * inside(0.06 - np.abs(P[:, 0]), 0.01)
        k.paint(mask, SWIRL, on=["barrel", "chest", "rump", "shoulder", "thigh"])
    swirl(-0.14, 0.6, 0.06, -60, 170, 0.006)
    swirl(-0.1, 0.62, 0.025, -150, 120, 0.005)
    swirl(0.17, 0.6, 0.065, 10, 240, 0.006)
    swirl(0.13, 0.63, 0.028, 40, 300, 0.005)

    # --- the long neck held high to a fine head with big ears ------------------------------------------------------
    k.add("neck", tube([(0, -0.18, 0.66), (0, -0.23, 0.78), (0, -0.25, 0.88), (0, -0.26, 0.96)],
                       [0.09, 0.07, 0.058, 0.054]), ROSE, "head")
    k.paint(lambda P: inside(P[:, 1] + 0.22 + 0.25 * (P[:, 2] - 0.66), 0.012) * inside(np.abs(P[:, 0]) - 0.045, 0.02),
            CREAM, on=["neck"])
    k.add("cranium", ell(C, CR), ROSE, "head")
    MZ = np.array([0.0, -0.358, 0.962])
    k.add("muzzle", ell(MZ, (0.042, 0.068, 0.041), rot=(18, 0, 0)), ROSE, "head")
    k.add("nose", ell(MZ + np.array([0, -0.052, 0.006]), (0.02, 0.016, 0.017)), NOSE, "head", fuse=False,
          surface="skin")
    k.decal(MZ + np.array([0.022, -0.035, -0.022]), unit(0.6, -0.7, -0.4), (0.018, 0.0035), NOSE, eps=0.003,
            rings=3, segs=20, mirror=True)
    # the big ears out to the sides and up
    m.ear(k, (0.04, -0.255, 1.045), (0.135, -0.235, 1.105), 0.034, ROSE, flat=0.42)
    k.decal((0.09, -0.262, 1.08), unit(0.15, -1, 0.15), (0.035, 0.016), EARIN, up=unit(-0.5, 0, 0.85), eps=0.003,
            rings=6, segs=28, mirror=True)

    # --- the antlers of rose light, and the morning star hanging between them ---------------------------------
    for s, nm in ((1, "R"), (-1, "L")):
        M = np.array((s, 1, 1.0))
        P = lambda *p: np.array(p) * M
        parts = [tube([P(0.025, -0.255, 1.05), P(0.06, -0.25, 1.12), P(0.1, -0.235, 1.2), P(0.13, -0.22, 1.29)],
                      [0.024, 0.021, 0.018, 0.013], seg=14, per=6),
                 tube([P(0.06, -0.25, 1.12), P(0.045, -0.28, 1.18), P(0.04, -0.3, 1.22)], [0.018, 0.016, 0.012],
                      seg=12, per=6),
                 tube([P(0.1, -0.235, 1.2), P(0.155, -0.25, 1.235), P(0.18, -0.26, 1.26)], [0.017, 0.015, 0.011],
                      seg=12, per=6),
                 tube([P(0.115, -0.228, 1.245), P(0.085, -0.215, 1.29), P(0.075, -0.21, 1.31)], [0.016, 0.014, 0.011],
                      seg=12, per=6)]
        V, F, off = [], [], 0
        for sv, sf in parts:
            sv, sf = outward((sv, sf))
            V.append(sv); F.extend([[i + off for i in f] for f in sf]); off += len(sv)
        k.add("antler" + nm, (np.vstack(V), F), ANTLER, "head", fuse=False, glow="#FF9CC0", surface="shell")
    star = []
    for i in range(8):
        a = math.pi / 2 + i * math.pi / 4
        rr = 0.05 if i % 2 == 0 else 0.016
        star.append((math.cos(a) * rr, math.sin(a) * rr))
    k.add("star", slab(star, (0.0, -0.26, 1.2), unit(0.94, 0.34, 0), (0, 0, 1), 0.02), STARG, "head", fuse=False,
          glow=STARG, surface="metal")
    k.add("starthread", outward(tube([(0, -0.26, 1.25), (0, -0.258, 1.29)], [0.006, 0.006], seg=8, per=2)), STARG,
          "head", fuse=False, surface="metal")

    # --- the mane of morning light: long wavy locks down both sides of the neck past the chest -----------------
    k.add("manecrest", ell((0, -0.22, 1.0), (0.05, 0.07, 0.06), deform=lumpy(3, 2, 0.05)), PINK, "head")
    lock(k, "manea", [(0.04, -0.215, 1.03), (0.08, -0.2, 0.95), (0.105, -0.18, 0.85), (0.125, -0.165, 0.75),
                      (0.15, -0.13, 0.66), (0.17, -0.08, 0.6)], [0.04, 0.05, 0.055, 0.055, 0.05, 0.03], PINK, "head")
    lock(k, "maneb", [(0.03, -0.2, 1.0), (0.07, -0.16, 0.92), (0.1, -0.11, 0.83), (0.12, -0.08, 0.74),
                      (0.15, -0.03, 0.68), (0.17, 0.03, 0.66)], [0.04, 0.052, 0.058, 0.055, 0.048, 0.028], ORANGE,
         "head")
    lock(k, "manec", [(0.0, -0.18, 1.02), (0.02, -0.12, 0.96), (0.03, -0.07, 0.88), (0.05, -0.04, 0.8),
                      (0.07, 0.0, 0.74)], [0.042, 0.05, 0.05, 0.045, 0.026], DEEPPINK, "head", mirror=False)
    lock(k, "maned", [(0.05, -0.24, 0.99), (0.09, -0.24, 0.9), (0.115, -0.22, 0.8), (0.135, -0.2, 0.7),
                      (0.16, -0.16, 0.62), (0.18, -0.11, 0.58)], [0.032, 0.04, 0.04, 0.044, 0.04, 0.024], YELLOW, "head")
    # the locks gold toward their ends, pink toward their roots
    k.paint(lambda P: inside(P[:, 2] - 0.72, 0.08), YELLOW, on=["manea", "maneb", "maned"])
    k.paint(lambda P: inside(0.92 - P[:, 2], 0.05), PINK, on=["maneb", "maned"])

    # --- the tail: a fan of locks streaming back and down, swept toward +X -------------------------------------
    k.add("tailroot", ell((0, 0.3, 0.7), (0.045, 0.06, 0.05)), PINK, "tail")
    for nm, pts, rad, col in (
            ("taila", [(0, 0.3, 0.71), (0.03, 0.4, 0.74), (0.08, 0.5, 0.7), (0.13, 0.58, 0.6), (0.16, 0.62, 0.5)],
             [0.04, 0.055, 0.06, 0.055, 0.03], PINK),
            ("tailb", [(0, 0.31, 0.69), (0.03, 0.4, 0.66), (0.07, 0.47, 0.56), (0.1, 0.5, 0.44), (0.12, 0.5, 0.34)],
             [0.04, 0.055, 0.06, 0.05, 0.028], ORANGE),
            ("tailc", [(0, 0.3, 0.68), (-0.01, 0.38, 0.62), (0.0, 0.43, 0.5), (0.02, 0.44, 0.4), (0.04, 0.43, 0.3)],
             [0.038, 0.05, 0.052, 0.045, 0.026], DEEPPINK),
            ("taild", [(0, 0.32, 0.72), (0.06, 0.44, 0.78), (0.12, 0.56, 0.75), (0.19, 0.64, 0.68)],
             [0.035, 0.045, 0.045, 0.024], YELLOW)):
        lock(k, nm, pts, rad, col, "tail", flat=0.5, mirror=False)
    k.paint(lambda P: inside(P[:, 2] - 0.5, 0.06), YELLOW, on=["taila", "tailb", "tailc"])

    k.build(voxel=0.0072, smooth=4, band=0.008)

    # --- the eyes: gentle, a dark brown iris in a pale almond under a soft lid (u runs to the back) ------------
    SK, LI = srgb(ROSE), srgb("#7E5552")
    IR, IRD, PU, WH = srgb("#7A4A36"), srgb("#4A2A20"), srgb("#1E1010"), srgb("#FBF2EC")
    def top(u):
        return 0.32 - 0.26 * u * u                      # an even arch: a calm, gentle eye
    def bottom(u):
        return -0.5 + 0.32 * u * u
    def eye(u, v):
        c = np.tile(SK, (len(u), 1))
        inn = (np.abs(u) < 0.92) & (v < top(u)) & (v > bottom(u))
        c[inn] = WH
        ir = ((u + 0.08) / 0.5) ** 2 + ((v + 0.08) / 0.56) ** 2
        c[inn & (ir < 1)] = IRD
        c[inn & (ir < 0.6)] = IR
        c[inn & (((u + 0.08) / 0.2) ** 2 + ((v + 0.1) / 0.28) ** 2 < 1)] = PU
        c[inn & (((u + 0.28) / 0.13) ** 2 + ((v - 0.08) / 0.13) ** 2 < 1)] = (1, 1, 1)
        c[(v > top(u) - 0.02) & (v < top(u) + 0.09) & (np.abs(u) < 0.98)] = LI
        return c
    de = unit(0.74, -0.6, 0.2)
    E = m.on_ell(C + np.array([0, -0.02, -0.005]), CR, de)
    def eyes(state):
        k.decal(E, de, (0.03, 0.026), eye_look(state, eye, SK, LI, line=0.16), up=unit(0, 0.3, 1), eps=0.0045,
                rings=20, segs=56, mirror=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    zorila(*args())
