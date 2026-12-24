# Flareon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/flareon.py -- <the export's Flareon.glb> <out.glb>
# From its 3D picture: a low orange fox half hidden in its own cream fur: a crest that rolls up off the brow and stands in a
# point, a ruff as broad as the head that lies about the neck and breast like a full bowl, its tips flicked up behind, and a
# tail as large as the body, one soft cloud that ends in an upright brush. Each is one smooth mass with its tips on the
# outline alone. Ears of the head's own length, dark within, notched. The family's frame, face and eyes are umbreon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, unit, inside, smoothstep, args, sibling

um = sibling("umbreon"); lx, so, ex, lock = um.lx, um.so, um.ex, um.lock
COAT, CREAM, CREAMDK, INNER, INK = "#E67A2E", "#EADD9A", "#D2C078", "#2B3640", "#15110F"
F = um.Frame(0.2, fore=((0.062, -0.165), (0.062, -0.075)), hind=((0.066, 0.2), (0.066, 0.1)), girth=1.06, stout=1.1, head=(0, -0.155, 0.185), s=1.08)
ALMOND = [(-1.05, -0.65), (-0.72, 0.25), (-0.05, 0.85), (0.6, 0.98), (1.1, 0.95), (1.0, 0.05), (0.6, -0.8), (0.0, -0.98), (-0.7, -0.95)]


def add_ruff(b):
    c = np.array([0, -0.108, 0.262]); b.add("ruff", ell(c, (0.115, 0.116, 0.093), rot=(16, 0, 0)), CREAM, "body"); b.add("bib", ell((0, -0.15, 0.215), (0.09, 0.084, 0.084)), CREAM, "body")
    S = []
    for a, z, L, up in ((58, 0.0, 0.075, 0.2), (76, 0.03, 0.09, 0.55), (92, -0.01, 0.09, 0.4), (108, 0.035, 0.095, 0.6), (126, 0.01, 0.085, 0.45), (146, 0.04, 0.08, 0.5), (70, -0.045, 0.07, -0.2), (100, -0.045, 0.075, 0.0)):
        for m in (1, -1):
            q = math.radians(a); o = np.array([math.sin(q) * m, -math.cos(q), 0]); p = c + o * 0.084 + (0, 0, z); S.append((p, p + unit(*(o * 0.65 + np.array([0, 0.75, up]))) * L, 0.028))
    S += [((x, -0.17, 0.17), (x * 1.5, -0.165, 0.105), 0.03) for x in (-0.03, 0.03)] + [((0, -0.175, 0.165), (0, -0.175, 0.09), 0.032)]
    um.burst(b, "tip", S, CREAM, "body", mid=0.7)
    b.paint(lambda P: 0.75 * inside(P[:, 2] - 0.2, 0.05), CREAMDK)
    b.k.weigh = um.neck_share(0.24, 0.36, 0.4); b.k.build(voxel=0.0068, smooth=3, name="ruff", wband=0.05)


def add_tail(b):
    """The cloud: large puffs in one row that run together, a brush at the end; it swings to the right, broad to both cameras."""
    A = lambda u, z, x=0.0: np.array([0.0 + 0.62 * u + 0.78 * x, 0.15 + 0.78 * u - 0.62 * x, z])
    for i, (u, z, r) in enumerate(((0.02, 0.265, 0.05), (0.075, 0.3, 0.085), (0.15, 0.325, 0.112), (0.225, 0.335, 0.105), (0.275, 0.37, 0.075))):
        b.add(f"cloud{i}", ell(A(u, z), (r * 0.86, r * 0.86, r)), CREAM, "tail")
    S = [(A(0.27, 0.37), A(0.315, 0.565), 0.056), (A(0.25, 0.37), A(0.262, 0.52), 0.045), (A(0.29, 0.36), A(0.352, 0.49), 0.042), (A(0.275, 0.33), A(0.37, 0.415), 0.044), (A(0.27, 0.3), A(0.36, 0.33), 0.04), (A(0.235, 0.27), A(0.315, 0.262), 0.038), (A(0.18, 0.4), A(0.225, 0.465), 0.035), (A(0.27, 0.36, 0.03), A(0.33, 0.5, 0.055), 0.04), (A(0.27, 0.36, -0.03), A(0.32, 0.485, -0.055), 0.04),
         (A(0.17, 0.25), A(0.235, 0.21), 0.036)]
    um.burst(b, "brush", S, CREAM, "tail", mid=0.66)
    b.paint(lambda P: 0.7 * inside(P[:, 2] - 0.265, 0.05), CREAMDK)
    b.k.build(voxel=0.0075, smooth=4, name="tail")


def add_crest(b, f):
    b.add("roll", ell(f.at(0, -0.06, 0.066), np.array([0.056, 0.05, 0.042]) * f.s, rot=(28, 0, 0)), CREAM, "head")
    lock(b, "crest", [f.at(0, -0.07, 0.05), f.at(0, -0.092, 0.092), f.at(0.004, -0.045, 0.125), f.at(0.01, 0.005, 0.155), f.at(0.012, 0.0, 0.215)], np.array([0.045, 0.05, 0.046, 0.034, 0.003]) * f.s, (1, 0, 0), CREAM, "head", f=0.95)
    lock(b, "crest2", [f.at(0.0, -0.02, 0.07), f.at(0.01, 0.03, 0.11), f.at(0.014, 0.045, 0.15), f.at(0.014, 0.036, 0.19)], np.array([0.042, 0.038, 0.024, 0.003]) * f.s, (1, 0, 0), CREAM, "head", f=0.9)
    lock(b, "crest3", [f.at(0, -0.075, 0.07), f.at(0, -0.093, 0.055), f.at(0, -0.092, 0.034)], np.array([0.035, 0.028, 0.003]) * f.s, (0, 1, 0), CREAM, "head", f=0.8)
    b.k.build(voxel=0.0058, smooth=4, name="crest")


def flareon(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); f = F
    um.trunk(b, f, COAT)
    b.look((0, -0.12, 0.31), yaw=-20, pitch=3)
    um.head(b, f, COAT, snout=0.9)
    d, n = unit(0.72, 0.42, 0.68), (0.55, -0.8, 0.0); O = f.at(0.042, 0.012, 0.045)
    A = [(0, 0), (-0.03, 0.05), (-0.05, 0.115), (-0.043, 0.172), (-0.019, 0.226), (0, 0.272)]; B = [(-a, v) for a, v in A]
    kk = [(0, 0.032), (-0.023, 0.068), (-0.037, 0.12), (-0.031, 0.168), (-0.012, 0.215), (0, 0.242), (0.012, 0.215), (0.031, 0.168), (0.037, 0.12), (0.023, 0.068)]
    um.vane(b, "ear", O, d, n, A, B, um.fields(COAT, (kk, INNER)), "head", high=0.008, low=0.016, mirror=True, back=COAT, bend=lambda v: 0.014 * np.sin(np.clip(v / 0.272, 0, 1) * math.pi))
    tree = b.skin(0.0058); um.face(b, tree, f, "#5A2410", y=-0.108, z=-0.02, wide=0.02, smile=0.3); b.ahead()
    b.build(voxel=0.0058, smooth=5, band=0.004, wband=0.04)
    b.again(); um.gaze(b, tree, f, (0.056, -0.072, -0.004), (0.74, -0.67, 0.05), (0.031, 0.026), ALMOND, [(None, INK, None), (so.oval(0.32, 0.36, (-0.3, 0.3)), "#FFFFFF", None)], INK, rim=1.02); add_crest(b, f); b.ahead()
    add_ruff(b); add_tail(b); k.export(out)


if __name__ == "__main__":
    flareon(*args())
