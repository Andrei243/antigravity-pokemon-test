# Mespathos (No. 2481 of our own, grown from Mesprit) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mespathos.py -- <the export's Mespathos.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2481-Mespathos.jpg), turned over left to right so that its hair
# streams to the side the game's front camera sees: Mesprit grown: the four pink lobes of its head become a great mane of
# them, thick and round-ended, all swept over to one side and back; pale cheeks round heavy-lidded red eyes with the pink
# of the head running down between them into a soft muzzle; a red gem on the brow, a small ring of light over the crown;
# a rosy white body, and three slender tails that wind down and swell each into a leaf with a red gem set in it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, inside, smoothstep, outward, spline, sibling, args

ux = sibling("uxinous")
Bird, lobe, halo, stone, streamer, child, Face, cutout, lay_eyes = ux.Bird, ux.lobe, ux.halo, ux.stone, ux.streamer, ux.child, ux.Face, ux.cutout, ux.lay_eyes

SKIN, SKINDK, BELLY = "#EDD3DA", "#C9A3B0", "#FBF4F5"
PINK, PINKLT, PINKDK = "#EE93B0", "#FAB6CA", "#BE6480"
CHEEK, INK = "#F8E6EA", "#3A1828"
C = np.array([0, -0.012, 0.735])


def add_head(b):
    b.add("skull", ell(C, (0.112, 0.103, 0.1)), PINK, "head")
    b.add("jaw", ell(C + (0, -0.014, -0.045), (0.09, 0.084, 0.064)), PINK, "head")
    b.add("muzzle", ell(C + (0, -0.083, -0.052), (0.046, 0.034, 0.027)), PINK, "head")
    b.add("crown", ell(C + (0.01, 0.03, 0.045), (0.11, 0.1, 0.092)), PINK, "head")
    b.paint(lambda P: 0.6 * smoothstep(0.0, 0.07, P[:, 1]) * inside(P[:, 2] - C[2] - 0.02, 0.05), PINKDK, on=["skull", "jaw", "crown"])


def add_face(b, f):
    z = C[2]; sc = 0.0018; at = lambda u, v, l: f.at(np.asarray(u) / sc, v, l)
    # a pale round cheek about each eye; the pink comes down between them
    R = [(9, 0.012), (12, 0.036), (22, 0.054), (36, 0.058), (52, 0.05), (66, 0.026), (72, -0.01), (66, -0.046), (50, -0.075), (32, -0.088), (27, -0.066), (25, -0.046), (17, -0.022)]
    for s in (1, -1):
        b.add(f"cheek{s}", cutout(at, [(a * s * sc, z + h) for a, h in R], 0.002, 0.008, 0.012), CHEEK, "head", fuse=False, surface="skin")
    m = spline([(-9, -0.0555, 0), (-3, -0.0605, 0), (4, -0.0595, 0), (11, -0.052, 0)], n=12)
    b.add("smile", outward(tube(f.at(m[:, 0], z + m[:, 1], np.full(12, 0.001)), np.interp(np.linspace(0, 1, 12), [0, 0.5, 1], [0.0014, 0.0032, 0.0014]), seg=6, per=1)), "#7A2E48", "head", fuse=False)


def add_hair(b):
    T = (PINKLT, PINK, PINKDK); z = C[2]
    lock = lambda name, p, r, **kw: lobe(b, name, p, r, T, seg=18, n=34, **kw)
    # the two great ones, over the crown and from the temple, down behind the shoulder on her +X side
    lock("over", [(-0.035, -0.04, z + 0.062), (0.03, 0.03, z + 0.105), (0.13, 0.12, z + 0.078), (0.215, 0.19, z + 0.005), (0.25, 0.215, z - 0.075), (0.252, 0.217, z - 0.092)], [0.042, 0.053, 0.054, 0.053, 0.048, 0.034])
    lock("front", [(0.03, -0.062, z + 0.05), (0.105, -0.028, z + 0.072), (0.19, 0.03, z + 0.03), (0.245, 0.064, z - 0.07), (0.245, 0.064, z - 0.185), (0.243, 0.064, z - 0.205)], [0.036, 0.048, 0.052, 0.054, 0.05, 0.036])
    lock("side", [(0.07, 0.045, z + 0.03), (0.135, 0.09, z + 0.01), (0.163, 0.112, z - 0.06), (0.16, 0.112, z - 0.125)], [0.036, 0.04, 0.038, 0.034])
    lock("low", [(0.06, 0.06, z - 0.01), (0.1, 0.09, z - 0.035), (0.108, 0.1, z - 0.085)], [0.036, 0.035, 0.03])
    lock("back", [(-0.03, 0.02, z + 0.09), (0.0, 0.1, z + 0.082), (0.055, 0.17, z + 0.02), (0.085, 0.2, z - 0.07), (0.085, 0.2, z - 0.13)], [0.04, 0.047, 0.046, 0.042, 0.037])
    # the far side's: shorter, over the temple and behind
    lock("far", [(-0.03, -0.04, z + 0.06), (-0.075, 0.0, z + 0.08), (-0.105, 0.065, z + 0.055), (-0.1, 0.12, z - 0.01), (-0.085, 0.14, z - 0.075)], [0.034, 0.042, 0.043, 0.039, 0.033])


def add_tails(b):
    S = [(0, "#D6B0BA"), (0.5, "#E6C3CC"), (0.85, "#F6D6DC"), (1, "#F6D6DC")]
    def tail(key, bone, pts, twist, L, w):
        W = np.interp(np.linspace(0, 1, 41), [0, 0.3, 0.62, 0.74, 0.82, 0.88, 0.94, 1], [0.03, 0.033, 0.034, 0.042, 0.068, 0.083, 0.062, 0.002])
        P, T, A, B = streamer(b, "tail" + key, pts, W, [0.026, 0.025, 0.024, 0.022, 0.019, 0.01], S, bone, twist=twist, dark=0.66, n=80)
        # the gem in the leaf, showing on both its faces
        i = 69; stone(b, "gem" + key, P[i], T[i], ux.CAM, L, w, bone, depth=0.42)
    tail("R", "tailR", [(0.02, 0.02, 0.46), (0.12, 0.1, 0.43), (0.21, 0.175, 0.35), (0.235, 0.18, 0.26), (0.21, 0.14, 0.185), (0.178, 0.09, 0.14), (0.15, 0.045, 0.108)], [0, 10, 0, 0, 0], 0.09, 0.054)
    tail("M", "tailM", [(0, 0.03, 0.46), (0.085, 0.12, 0.4), (0.13, 0.15, 0.31), (0.1, 0.1, 0.245), (0.045, 0.03, 0.222), (0.022, 0.0, 0.17), (0.03, 0.0, 0.099)], [0, 0, 0, 0, 0], 0.09, 0.054)
    tail("L", "tailL", [(-0.015, 0.02, 0.46), (0.02, 0.115, 0.39), (0.01, 0.1, 0.315), (-0.05, 0.03, 0.3), (-0.112, -0.03, 0.305), (-0.142, -0.05, 0.255), (-0.128, -0.045, 0.18)], [0, 0, 0, 0, 0], 0.088, 0.052)


# the eye, half shut: its top nearly straight, falling to the nose, its outer corner drawn out
EYE = [(-1.0, 0.04), (-0.5, 0.33), (0.1, 0.45), (0.62, 0.46), (1.14, 0.56), (0.92, 0.0), (0.55, -0.5), (0.0, -0.76), (-0.55, -0.62)]


def look(u, v):
    c = np.tile(srgb("#FFFFFF"), (len(u), 1)); q = np.hypot((u + 0.06) / 0.52, (v + 0.06) / 0.72)
    c[q < 1] = srgb("#C22A3C"); c[(q < 0.8) & (v < -0.05)] = srgb("#EE5A5E"); c[np.hypot((u + 0.06) / 0.2, (v - 0.02) / 0.34) < 1] = srgb("#5A1020")
    c[np.hypot((u + 0.26) / 0.13, (v - 0.12) / 0.2) < 1] = srgb("#FFFFFF")
    c[v > 0.24 + 0.1 * u] = srgb(INK)
    return c


def mespathos(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_head(b)
    f = Face(b.skin(0.0052), C)
    add_face(b, f); add_hair(b)
    p, n = f.spot(0, C[2] + 0.062)
    stone(b, "browgem", p + n * 0.004, (0, 0.35, 1), (0.12, -1, 0.35), 0.072, 0.044, "head", depth=0.4)
    child(b, 0.638, 0.268, SKIN, fat=1.12, spread_=0.29, swing=(0.02, 0.2))
    b.paint(lambda P: 0.6 * smoothstep(0.012, 0.045, P[:, 1]) * inside(P[:, 2] - 0.63), SKINDK, on=["trunk", "leg", "neck"])
    b.paint(lambda P: inside(np.hypot(P[:, 0] / 0.026, (P[:, 2] - 0.55) / 0.052) - 1, 0.08) * inside(P[:, 1] + 0.01, 0.004), BELLY, on=["trunk"])
    add_tails(b)
    halo(b, (0.012, 0.0, 0.905), 0.112, 0.034, ("#FFF3B0", "#FFC04A"), tilt=5, thick=0.017)
    b.build(voxel=0.0052, smooth=4, band=0.005, wband=0.032)
    E = ux.eye_places(k, f, 33, C[2] - 0.012)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0375, 0.0275), EYE, look, CHEEK, INK, rimwide=1.17, line=0.22, lift=0.0032, rings=32, segs=112))
    k.export(out)


if __name__ == "__main__":
    mespathos(*args())
