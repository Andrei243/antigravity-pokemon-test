# Miezila, the brother of midnight (Carpathia No. 10247), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py), on its elder brother's frame (murgila.py, through sibling("murgila")):
#   blender --background --factory-startup --python sculpts/miezila.py -- <the export's Miezila.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10247-Miezila.jpg) and its brief: a massive,
# silent beast between a black horse and an ox, its coat the night sky (near black, with drifts of deep blue nebula
# and white stars). A broad bull's head carried low on a thick neck, small ears out to the sides, great curved horns
# sweeping out, up and in to a near ring, and a slim silver crescent resting between them. Its eyes are always shut:
# a pale silver lid line with a fainter line under it. A great curly mane of night rises over the poll and the neck
# into a hump at the withers; a long curly tail hangs to the hocks. Thick legs, broad dark hooves.
# The brief's ring of still dark air is a drawn effect and is left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, slab, lumpy, srgb, inside, unit, polygon, eye_look, outward, args,
                       sibling)

m = sibling("murgila")
NIGHT, DEEP, NEBULA, NEBULA2 = "#1C1C30", "#141424", "#2E2E62", "#3A3474"
CLOUD, CLOUD2, CLOUD3 = "#1A1A30", "#26264C", "#34305E"
HORN, HOOF, MUZZLE, NOSTRIL = "#1E2040", "#101018", "#16162A", "#0A0A12"
SILVER, STARC = "#D8DCF0", "#F2F4FF"

# the skeleton: body (0, 0.02, 0.58), head (0, -0.24, 0.72), legs (+-0.1, -0.23, 0.48), hinds (+-0.1, 0.26, 0.48),
# tail (0, 0.32, 0.68)
LEG_X, FORE_Y, HIND_Y = 0.108, -0.23, 0.26
TRUNK = dict(z=0.535, w=0.172, l=0.35, d=0.205, y=0.02)      # the back at 0.74, the belly at 0.33
C, CR = np.array([0.0, -0.44, 0.775]), np.array([0.122, 0.128, 0.117])


def miezila(src, out):
    k = Kit(src, coat="fur")
    m.trunk(k, TRUNK, NIGHT, NIGHT, NIGHT)
    # the withers' hump under the mane, and the great chest
    k.add("hump", ell((0, -0.16, 0.7), (0.15, 0.17, 0.12)), NIGHT, "body")
    m.legs(k, LEG_X, FORE_Y, HIND_Y, 0.47, NIGHT, r=(0.094, 0.074, 0.062, 0.066), shoulder=(0.1, 0.13, 0.2),
           thigh=(0.112, 0.16, 0.21), hock=0.05)
    m.hooves(k, LEG_X, FORE_Y, HIND_Y, 0.07, 0.06, HOOF)
    # the cloven hooves' split, toward the front
    for y in (FORE_Y - 0.08, HIND_Y - 0.064):
        k.add("cleft", ell((LEG_X + 0.002, y, 0.03), (0.006, 0.02, 0.03)), "#2A2A40", "leg{s}" if y < 0 else "hind{s}",
              fuse=False, mirror=True, surface="shell")
    # drifts of deep blue nebula through the black coat
    def nebula(P, f=1.0):
        n = (np.sin(P[:, 0] * 23 + P[:, 1] * 11) + np.sin(P[:, 1] * 17 - P[:, 2] * 13 + 1.3)
             + np.sin(P[:, 2] * 19 + P[:, 0] * 7 + 2.1))
        return inside(1.1 * f - n, 0.35) * inside(0.3 - P[:, 2], 0.05)
    k.paint(lambda P: nebula(P), NEBULA, on=["barrel", "chest", "rump", "hump", "shoulder", "thigh"])
    k.paint(lambda P: nebula(P, 1.7), NEBULA2, on=["barrel", "rump", "hump"])
    k.paint(lambda P: inside(P[:, 2] - 0.16, 0.04), DEEP, on=["fore", "hind"])

    # --- a thick neck to the broad bull's head carried low --------------------------------------------------------
    k.add("neck", tube([(0, -0.2, 0.62), (0, -0.3, 0.7), (0, -0.38, 0.76)], [0.16, 0.14, 0.115]), NIGHT, "head")
    k.add("cranium", ell(C, CR, rot=(15, 0, 0)), NIGHT, "head")
    MZ = np.array([0.0, -0.535, 0.66])
    k.add("muzzle", ell(MZ, (0.096, 0.078, 0.08), rot=(25, 0, 0)), MUZZLE, "head")
    k.add("jowl", ell((0, -0.44, 0.7), (0.098, 0.09, 0.075)), NIGHT, "head")
    m.nostrils(k, MZ + np.array([0.036, -0.058, 0.0]), unit(0.45, -0.85, 0.0), NOSTRIL, half=(0.014, 0.01))
    k.decal(MZ + np.array([0.0, -0.05, -0.05]), unit(0, -0.6, -0.8), (0.04, 0.004), NOSTRIL, eps=0.003, rings=3,
            segs=24)
    # the small ears out to the sides
    k.add("ear", outward(blade([(0.095, -0.41, 0.83), (0.135, -0.405, 0.825), (0.17, -0.4, 0.815)], [0.032, 0.026, 0.008],
                               (0, 0, 1), 0.45)), NIGHT, "head", fuse=False, mirror=True)

    # --- the great horns: out, up and in to a near ring --------------------------------------------------------
    hp = [(0.085, -0.42, 0.86), (0.16, -0.42, 0.88), (0.215, -0.41, 0.94), (0.225, -0.4, 1.01),
          (0.19, -0.39, 1.07), (0.13, -0.385, 1.1)]
    k.add("horn", outward(tube(hp, [0.046, 0.042, 0.036, 0.03, 0.022, 0.012], seg=16, per=6)), HORN, "head",
          fuse=False, mirror=True, surface="shell")

    # --- the silver crescent resting between the horns, turned toward the front camera --------------------------
    R, r0, off = 0.074, 0.056, 0.03
    pts = []
    for t in np.linspace(-150, 150, 31):
        a = math.radians(t - 90)
        pts.append((R * math.cos(a), R * math.sin(a)))
    # the inner edge: a circle of radius r0 set off toward the opening, walked back
    def inner(t):
        a = math.radians(t - 90)
        return (r0 * math.cos(a), r0 * math.sin(a) + off)
    tips = [p for p in pts[:1] + pts[-1:]]
    for t in np.linspace(140, -140, 29):
        x, y = inner(t)
        if x * x + y * y <= R * R:
            pts.append((x, y))
    ex, ez = unit(0.94, 0.34, 0), unit(0, 0, 1)
    k.add("crescent", slab(pts, (0.0, -0.4, 1.02), ex, ez, 0.026), SILVER, "head", fuse=False, glow=SILVER,
          surface="metal")

    # --- the curly mane of night over the poll and the neck to the hump at the withers -------------------------
    cl = [CLOUD, CLOUD2, CLOUD3, CLOUD2]
    m.puffs(k, "mane", [(0, -0.36, 0.9), (0, -0.28, 0.95), (0, -0.19, 0.97), (0, -0.1, 0.94), (0, -0.01, 0.86),
                        (0, 0.07, 0.79)],
            [0.085, 0.11, 0.125, 0.12, 0.105, 0.08], cl, ["head", "head", "body", "body", "body", "body"], seed=21,
            jitter=0.15)
    m.puffs(k, "maneside", [(0.11, -0.3, 0.84), (0.13, -0.2, 0.8), (0.13, -0.1, 0.78)], [0.075, 0.08, 0.07],
            [CLOUD2, CLOUD, CLOUD3], "head", seed=22, jitter=0.15)
    m.puffs(k, "manefar", [(-0.11, -0.3, 0.84), (-0.13, -0.2, 0.8), (-0.12, -0.1, 0.79)], [0.07, 0.078, 0.068],
            [CLOUD, CLOUD3, CLOUD2], "head", seed=23, jitter=0.15)
    k.add("forelock", ell((0, -0.43, 0.88), (0.075, 0.06, 0.05), deform=lumpy(3, 2, 0.06)), CLOUD2, "head")
    # a few curls lifting clear of the mane's outline
    for i, (b, d) in enumerate((((0.06, -0.1, 1.03), (0.5, 0.6, 0.6)), ((-0.05, -0.02, 0.95), (-0.5, 0.7, 0.4)),
                                ((0.09, 0.08, 0.83), (0.6, 0.8, -0.1)))):
        b = np.array(b); d = unit(*d)
        k.add(f"curl{i}", outward(blade([b, b + d * 0.05, b + d * 0.08 + np.array([0, 0, -0.02])],
                                        [0.035, 0.026, 0.01], (0, 0, 1), 0.6)), CLOUD3, "body", fuse=False,
              surface="hair")

    # --- the long curly tail to the hocks, swept a little toward +X ---------------------------------------------
    m.puffs(k, "tail", [(0, 0.36, 0.7), (0.02, 0.44, 0.66), (0.05, 0.5, 0.56), (0.07, 0.52, 0.44), (0.08, 0.51, 0.32),
                        (0.08, 0.48, 0.21)], [0.06, 0.085, 0.1, 0.1, 0.095, 0.08], cl, "tail", seed=24, jitter=0.15)

    # --- the stars: a few white points over the coat, the mane and the tail ---------------------------------------
    sp = [((0.17, 0.05, 0.6), (1, 0.1, 0.2), 0.016), ((0.15, -0.15, 0.67), (0.8, -0.2, 0.5), 0.013),
          ((0.16, 0.22, 0.62), (1, 0.2, 0.3), 0.014), ((0.12, 0.12, 0.72), (0.5, 0, 1), 0.012),
          ((-0.17, 0.02, 0.6), (-1, 0.1, 0.2), 0.015), ((-0.14, 0.2, 0.68), (-0.7, 0.2, 0.6), 0.013),
          ((0.1, -0.31, 0.6), (0.6, -0.8, 0.1), 0.012), ((0.0, 0.4, 0.64), (0, 1, 0.3), 0.014)]
    for at, n, s in sp:
        m.star(k, at, n, s, col=STARC)
    for c, r, d, s in (((0, -0.19, 0.97), 0.125, (0.6, -0.3, 0.75), 0.016), ((0, -0.1, 0.94), 0.12, (0.4, 0.4, 0.8), 0.014),
                       ((0.07, 0.52, 0.44), 0.1, (0.8, 0.4, 0.2), 0.015), ((0.05, 0.5, 0.56), 0.1, (-0.3, 0.9, 0.3), 0.014)):
        m.star(k, m.on_ell(c, (r, r, r * 0.88), unit(*d)), d, s, col=STARC)

    k.build(voxel=0.0088, smooth=4, band=0.01)

    # --- the eyes, always shut: a pale silver lid line with a fainter line under it --------------------------------
    BG, SI, FA = srgb(NIGHT), srgb(SILVER), srgb("#7C82AC")
    def arc(v, u, lift):
        return np.abs(v - (lift - 0.3 * (1 - u * u))) < 0.16
    def shut_open(u, v):
        c = np.tile(BG, (len(u), 1))
        wide = np.abs(u) < 0.86
        c[wide & (np.abs(v - (-0.48 + 0.14 * (1 - u * u))) < 0.08) & (np.abs(u) < 0.6)] = FA
        c[wide & arc(v, u, 0.1)] = SI
        return c
    def fierce(u, v):
        c = np.tile(BG, (len(u), 1))
        wide = np.abs(u) < 0.86
        c[wide & (np.abs(v - (0.05 + 0.35 * u)) < 0.15)] = SI
        return c
    de = unit(0.72, -0.62, 0.28)
    E = m.on_ell(C + np.array([0, -0.01, 0.01]), CR, de)
    def eyes(state):
        if state == "Open":
            look = shut_open
        elif state == "Fierce":
            look = fierce
        else:
            look = eye_look(state, shut_open, BG, SI, line=0.16)
        k.decal(E, de, (0.042, 0.03), look, up=unit(0, 0.3, 1), eps=0.0045, rings=20, segs=56, mirror=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    miezila(*args())
