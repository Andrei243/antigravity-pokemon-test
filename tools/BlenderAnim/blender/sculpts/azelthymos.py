# Azelthymos (No. 2482 of our own, grown from Azelf) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/azelthymos.py -- <the export's Azelthymos.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2482-Azelthymos.jpg): Azelf grown: the points of its blue head drawn
# out into a crown of three long horns that pale to violet and lean back, a blade of an ear at each side and a small
# spike behind; a great ring of rose light tilted round the horns' feet; large slate eyes under a set brow, pale cheeks
# behind them, a red gem between; a pale blue body going to violet at the hands and feet, and three slender tails that
# sweep out behind and up, each opening into a leaf with a burning red gem in it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, inside, smoothstep, outward, spline, sibling, args

ux = sibling("uxinous")
Bird, lobe, halo, stone, streamer, child, Face, cutout, lay_eyes = ux.Bird, ux.lobe, ux.halo, ux.stone, ux.streamer, ux.child, ux.Face, ux.cutout, ux.lay_eyes

SKIN, SKINDK, BELLY, VIOLET = "#B4D4F0", "#7E8CC8", "#DDF1F9", "#CDB4E8"
BLUE, BLUELT, BLUEDK = "#4A83D2", "#6199E2", "#2C529E"
CHEEK, INK = "#BCDCF2", "#1B1E4A"
C = np.array([0, -0.014, 0.748])


def add_head(b):
    b.add("skull", ell(C, (0.137, 0.124, 0.112)), BLUE, "head")
    b.add("jaw", ell(C + (0, -0.018, -0.058), (0.098, 0.094, 0.07)), BLUE, "head")
    b.add("muzzle", ell(C + (0, -0.096, -0.072), (0.044, 0.04, 0.03)), BLUE, "head")
    b.add("crown", ell(C + (0, 0.02, 0.05), (0.126, 0.115, 0.092)), BLUE, "head")
    b.paint(lambda P: 0.55 * smoothstep(0.0, 0.08, P[:, 1]) * inside(P[:, 2] - C[2] - 0.01, 0.05), BLUEDK, on=["skull", "jaw", "crown"])


def add_face(b, f):
    z = C[2]; sc = 0.0021; at = lambda u, v, l: f.at(np.asarray(u) / sc, v, l)
    # the pale cheek that shows behind and under each eye
    R = [(40, 0.04), (56, 0.05), (69, 0.05), (72, 0.016), (66, -0.03), (54, -0.066), (38, -0.092), (30, -0.09), (36, -0.06), (40, -0.03)]
    for s in (1, -1):
        b.add(f"cheek{s}", cutout(at, [(a * s * sc, z + h) for a, h in R], 0.002, 0.008, 0.013), CHEEK, "head", fuse=False, surface="skin")
    m = spline([(-7, -0.0805, 0), (0, -0.0785, 0), (7, -0.0805, 0)], n=9)
    b.add("mouth", outward(tube(f.at(m[:, 0], z + m[:, 1], np.full(9, 0.001)), np.interp(np.linspace(0, 1, 9), [0, 0.5, 1], [0.0016, 0.0036, 0.0016]), seg=6, per=1)), "#1E3470", "head", fuse=False)


def add_crown(b):
    T = (BLUELT, BLUE, BLUEDK); z = C[2]; V = [(0.22, BLUE), (0.5, "#7680D6"), (0.72, "#A488D4"), (1.0, "#BC94D6")]
    horn = lambda name, p, r, **kw: lobe(b, name, p, r, T, seg=16, n=34, **kw)
    horn("middle", [(0, -0.05, z + 0.06), (0, -0.045, z + 0.13), (0.002, 0.005, z + 0.24), (0.01, 0.08, z + 0.35), (0.022, 0.165, z + 0.46)], [0.066, 0.058, 0.038, 0.022, 0.002], along=V)
    horn("point", [(0.06, -0.02, z + 0.03), (0.116, 0.0, z + 0.085), (0.14, 0.046, z + 0.17), (0.168, 0.122, z + 0.27), (0.25, 0.21, z + 0.385)], [0.062, 0.062, 0.041, 0.025, 0.002], along=V, mirror=True)
    horn("ear", [(0.08, 0.02, z - 0.04), (0.142, 0.034, z - 0.02), (0.19, 0.058, z + 0.012), (0.226, 0.08, z + 0.06)], [0.05, 0.046, 0.03, 0.002], axis=(0.5, -0.85, 0.1), f=0.5, mirror=True)
    horn("spike", [(0.0, 0.06, z + 0.07), (0.004, 0.1, z + 0.115), (0.01, 0.135, z + 0.175)], [0.05, 0.036, 0.002])


def add_tails(b):
    S = [(0, "#7C8ACA"), (0.55, "#9AA6E0"), (0.85, "#BC9CDC"), (1, "#C090D0")]
    W = np.interp(np.linspace(0, 1, 41), [0, 0.3, 0.68, 0.78, 0.86, 0.91, 0.96, 1], [0.034, 0.034, 0.033, 0.042, 0.074, 0.09, 0.06, 0.002])
    def tail(key, bone, pts, twist):
        P, T, A, B = streamer(b, "tail" + key, pts, W, [0.032, 0.031, 0.03, 0.027, 0.022, 0.01], S, bone, twist=twist, dark=0.62, n=80)
        i = 72; stone(b, "gem" + key, P[i], T[i], ux.CAM, 0.098, 0.056, bone, depth=0.44)
    tail("L", "tailL", [(-0.018, 0.02, 0.45), (0.03, 0.12, 0.4), (0.13, 0.2, 0.38), (0.215, 0.235, 0.45), (0.255, 0.25, 0.545), (0.32, 0.275, 0.64)], [0])
    tail("M", "tailM", [(0, 0.03, 0.44), (0.07, 0.12, 0.35), (0.19, 0.2, 0.305), (0.31, 0.24, 0.36), (0.38, 0.26, 0.45), (0.475, 0.27, 0.5)], [0])
    tail("R", "tailR", [(0.02, 0.02, 0.44), (0.07, 0.06, 0.31), (0.16, 0.1, 0.2), (0.28, 0.13, 0.186), (0.36, 0.14, 0.24), (0.46, 0.145, 0.268)], [0])


# the eye: tall, its top cut on a slope down to the nose
EYE = [(-0.96, -0.02), (-0.4, 0.36), (0.2, 0.66), (0.7, 0.86), (1.02, 0.98), (0.96, 0.3), (0.74, -0.46), (0.25, -0.88), (-0.3, -0.86), (-0.75, -0.5)]


def look(u, v):
    c = np.tile(srgb("#FFFFFF"), (len(u), 1)); q = np.hypot((u + 0.1) / 0.5, (v + 0.06) / 0.72)
    c[q < 1] = srgb("#2E3E7C"); c[q < 0.84] = srgb("#6C82BE"); c[(q < 0.84) & (v < -0.24)] = srgb("#9DB2DE"); c[np.hypot((u + 0.1) / 0.23, (v + 0.02) / 0.44) < 1] = srgb(INK)
    c[np.hypot((u + 0.32) / 0.14, (v - 0.2) / 0.17) < 1] = srgb("#FFFFFF")
    return c


def azelthymos(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_head(b)
    f = Face(b.skin(0.0058), C)
    add_face(b, f); add_crown(b)
    p, n = f.spot(0, C[2] + 0.038)
    stone(b, "browgem", p + n * 0.006, (0, 0.2, 1), (0.12, -1, 0.2), 0.086, 0.046, "head", depth=0.4)
    child(b, 0.612, 0.362, SKIN, hands=VIOLET, fat=1.08, spread_=0.32, swing=(0.03, 0.16))
    b.paint(lambda P: 0.55 * smoothstep(0.012, 0.055, P[:, 1]) * inside(P[:, 2] - 0.6), SKINDK, on=["trunk", "leg", "neck"])
    b.paint(lambda P: 0.85 * smoothstep(0.44, 0.27, P[:, 2]), VIOLET, on=["leg"])
    b.paint(lambda P: 0.8 * smoothstep(0.52, 0.455, P[:, 2]), VIOLET, on=["arm"])
    b.paint(lambda P: inside(np.hypot(P[:, 0] / 0.04, (P[:, 2] - 0.5) / 0.066) - 1, 0.08) * inside(P[:, 1] + 0.012, 0.004), BELLY, on=["trunk"])
    add_tails(b)
    halo(b, (0, 0.03, C[2] + 0.128), 0.29, 0.064, ("#FFC4CE", "#FF6C86"), tilt=6, thick=0.018)
    b.build(voxel=0.0058, smooth=4, band=0.005, wband=0.04)
    E = ux.eye_places(k, f, 31, C[2] - 0.022)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.044, 0.045), EYE, look, BLUE, INK, rimwide=1.15, line=0.17, lift=0.0032, rings=32, segs=112, cut=True))
    k.export(out)


if __name__ == "__main__":
    azelthymos(*args())
