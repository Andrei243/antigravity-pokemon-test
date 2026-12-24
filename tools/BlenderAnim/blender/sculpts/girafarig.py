# Girafarig sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/girafarig.py -- <the export's Girafarig.glb> <out.glb>
# From its 3D picture, a side view whose pixels its places and patches are written in: half a yellow giraffe and half a brown
# beast. A deep chest and a long thick neck held upright, a head with a pink ball of a nose, a white crown with two white
# knobs and an open mouth; knobbed knees over grey hooves; pink spikes down the nape; brown patches on the yellow and
# yellow ones on the brown, which meet in one bowed line round the barrel; and for a tail a second head, a brown ball on a
# stalk with an eye on either side and a row of teeth, that looks out behind to the right, where both cameras see it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, inside, unit, spline, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout = lx.lock, lx.so, lx.ex, lx.cutout
hoof = sibling("hoarsteed").hoof
YELLOW, BROWN, PINK, WHITE, INK = "#F2C80C", "#4C3023", "#EFA0AC", "#DDE1E5", "#15131A"
HOOF, MAW, BLUE, EYE2 = ("#3E444B", "#535A62", "#6C747D"), "#6E262A", "#1470D8", "#F6DE1C"

Q = 0.00238
FORE = {"R": (0.068, -0.14), "L": (0.068, -0.25)}
HIND = {"R": (0.07, 0.215), "L": (0.07, 0.105)}
H = np.array([0, -0.15, 0.89])
BALL, BR = np.array([0.135, 0.285, 0.635]), 0.074


def add_body(b):
    b.add("barrel", ell((0, 0.035, 0.435), (0.104, 0.2, 0.119)), YELLOW, "body")
    b.add("chest", ell((0, -0.105, 0.445), (0.104, 0.115, 0.152)), YELLOW, "body")
    b.add("rump", ell((0, 0.15, 0.435), (0.104, 0.112, 0.122)), BROWN, "body")
    b.add("neck", tube([(0, -0.115, 0.43), (0, -0.115, 0.54), (0, -0.115, 0.62), (0, -0.12, 0.72), (0, -0.13, 0.82)], [0.098, 0.095, 0.0765, 0.068, 0.064]), YELLOW, "head")
    b.add("neckbase", ell((0, -0.112, 0.55), (0.09, 0.09, 0.105)), YELLOW, "body")
    A = lambda t, s, z: np.array([t[s][0], t[s][1], z])
    b.each("foremass", lambda s: ell((0.068, -0.12, 0.375), (0.056, 0.078, 0.115)), YELLOW, "leg{s}")
    def fore(s):
        y = FORE[s][1]; m = -0.12 * 0.45 + y * 0.55 - (0.022 if s == "L" else 0.0)
        return [(0.07, -0.12, 0.36), (0.07, m * 0.6 - 0.12 * 0.4, 0.29), (0.07, m, 0.235), (0.069, m * 0.45 + y * 0.55 + 0.004, 0.16), A(FORE, s, 0.085) + (0, 0.004, 0), A(FORE, s, 0.05)]
    b.each("fore", lambda s: tube(fore(s), [0.058, 0.043, 0.0395, 0.0275, 0.034, 0.0315], per=6), YELLOW, "leg{s}")
    b.each("thigh", lambda s: ell((0.066, 0.165 + 0.3 * (HIND[s][1] - 0.16), 0.38), (0.06, 0.092, 0.13), rot=(-10, 0, 0)), BROWN, "hind{s}")
    b.each("hind", lambda s: tube([(0.07, 0.165 + 0.3 * (HIND[s][1] - 0.16), 0.34), (0.071, HIND[s][1] - 0.012, 0.275), A(HIND, s, 0.225) + (0, 0.03, 0), A(HIND, s, 0.15) + (0, 0.016, 0), A(HIND, s, 0.085) + (0, 0.004, 0), A(HIND, s, 0.05)], [0.064, 0.045, 0.0395, 0.0275, 0.034, 0.0315], per=6), BROWN, "hind{s}")
    for s, m in (("R", 1), ("L", -1)):
        for nm, t, bone in (("forehoof", FORE, "leg"), ("hindhoof", HIND, "hind")):
            hoof(b, nm + s, (t[s][0] * m, t[s][1] + 0.004), 0.038, 0.052, HOOF, bone + s, mirror=False)
    edge = lambda P: np.interp(P[:, 2], [0.25, 0.33, 0.37, 0.43, 0.5, 0.56], [-0.05, -0.005, 0.055, 0.095, 0.085, 0.035])
    b.paint(lambda P: np.ones(len(P)), YELLOW, on=["barrel", "chest", "rump", "neckbase"])
    b.paint(lambda P: inside(edge(P) - P[:, 1], 0.0035) * (P[:, 2] > 0.25) * (P[:, 2] < 0.6), BROWN)


def add_nape(b):
    for i, (y, z, a, L) in enumerate(((-0.072, 0.815, 8, 0.046), (-0.058, 0.745, 10, 0.05), (-0.05, 0.675, 14, 0.052), (-0.036, 0.61, 34, 0.054), (0.0, 0.565, 62, 0.056), (0.055, 0.55, 80, 0.054))):
        d = np.array([0, math.cos(math.radians(a)), math.sin(math.radians(a))]); p = np.array([0, y, z]); bone = "head" if z > 0.6 else "body"
        b.add(f"spike{i}", outward(tube([p - d * 0.012, p + d * L * 0.55, p + d * L], [0.0285, 0.0145, 0.002], seg=12, per=4)), PINK, bone, fuse=False, surface="skin")


PATCH = [("R", [(-0.126, 0.775), (-0.152, 0.738), (-0.139, 0.7), (-0.108, 0.708), (-0.102, 0.744)]), ("R", [(-0.12, 0.676), (-0.151, 0.663), (-0.153, 0.622), (-0.123, 0.588), (-0.092, 0.606), (-0.096, 0.657)]),
         ("R", [(-0.09, 0.56), (-0.127, 0.534), (-0.106, 0.476), (-0.066, 0.462), (-0.027, 0.482), (-0.042, 0.543)]), ("R", [(0.002, 0.543), (-0.012, 0.49), (0.022, 0.436), (0.052, 0.45), (0.055, 0.5)])]
SPOTS = [[(0.112, 0.522), (0.118, 0.47), (0.134, 0.435), (0.162, 0.452), (0.17, 0.485), (0.148, 0.518)], [(0.182, 0.5), (0.186, 0.46), (0.207, 0.45), (0.216, 0.47), (0.2, 0.497)]]


def add_patches(b, spots=2):
    """Painted from either side; the last spots yellow ones lie on the brown."""
    on = ["neck", "chest", "barrel", "rump", "foremass"]                 # the neck's patches stand a little forward, where the front camera sees them
    for _, O in PATCH:
        b.paint(lambda P, O=O: lx.poly_mask(P[:, 1], P[:, 2], O, edge=0.003) * inside(0.02 - np.abs(P[:, 0]), 0.004), BROWN, on=on)
    for O in SPOTS[2 - spots:]:
        b.paint(lambda P, O=O: lx.poly_mask(P[:, 1], P[:, 2], O, edge=0.003) * inside(0.02 - np.abs(P[:, 0]), 0.004), YELLOW, on=["barrel", "rump", "thigh"])


def add_tail(b):
    b.add("stalk", tube([(0.0, 0.2, 0.5), (0.05, 0.235, 0.545), tuple(BALL - (0.03, 0.02, 0.035))], [0.03, 0.0215, 0.022]), BROWN, "tail")
    b.add("ball", ell(BALL, (BR, BR, BR)), BROWN, "tail")


def add_tail_face(b, tree):
    F, A = unit(0.853, 0.522, -0.02), unit(-0.522, 0.853, 0)
    for s in (1, -1):
        n = unit(*(F * 0.62 - A * 0.78 * s + (0, 0, 0.3))); f = so.Face(tree, BALL + n * BR, n)
        for i, (r, c) in enumerate(((0.0245, "#241410"), (0.0205, EYE2), (0.0098, INK))):
            b.add(f"tail eye{s}{i}", cutout(f.at, so.oval(r, r * 1.08), 0.0035 + 0.0016 * i, 0.007, 0.012), c, "tail", fuse=False, surface="skin")
    f = so.Face(tree, BALL + F * BR, F); t = lambda a: (0.062 * math.sin(a), -0.02 + 0.006 * math.cos(a))
    at = lambda u, v, l: np.array([(lambda d: BALL + d * (BR + q))(unit(*(F * math.cos(a) + A * math.sin(a)) * math.cos(h) + np.array([0, 0, math.sin(h)]))) for a, h, q in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u))))])
    b.add("gum", cutout(at, [(-1.15, -0.12), (-0.6, -0.17), (0, -0.19), (0.6, -0.17), (1.15, -0.12), (0.95, -0.5), (0.45, -0.66), (0, -0.7), (-0.45, -0.66), (-0.95, -0.5)], 0.003, 0.007, 0.2), "#2A1512", "tail", fuse=False, surface="skin")
    for i in range(6):
        c = -0.87 + i * 0.348; w = 0.155; lo = -0.55 + 0.12 * abs(c); b.add(f"tooth{i}", cutout(at, [(c - w, -0.19), (c + w, -0.19), (c + w * 0.75, lo + 0.08), (c, lo), (c - w * 0.75, lo + 0.08)], 0.006, 0.007, 0.2), "#E6E8EA", "tail", fuse=False, surface="shell")


def add_head(b):
    b.look((0, -0.125, 0.8), yaw=-24, size=1.06)
    b.add("skull", ell(H, (0.071, 0.088, 0.075)), YELLOW, "head")
    b.add("snout", tube([H + (0, -0.03, 0.002), H + (0, -0.085, 0.004), H + (0, -0.125, 0.004)], [0.064, 0.052, 0.045]), YELLOW, "head")
    b.add("nose", ell(H + (0, -0.142, 0.009), (0.041, 0.038, 0.04)), PINK, "head")
    b.add("jaw", tube([H + (0, -0.02, -0.052), H + (0, -0.062, -0.083), H + (0, -0.092, -0.098)], [0.046, 0.033, 0.0265]), YELLOW, "head")
    b.add("maw", ell(H + (0, -0.093, -0.048), (0.029, 0.03, 0.032), rot=(-25, 0, 0)), MAW, "head", fuse=False, surface="skin")
    b.paint(lambda P: inside(H[1] - 0.12 - P[:, 1], 0.0025) * inside(P[:, 1] - H[1] - 0.09, 0.004) * inside(H[2] + 0.034 - P[:, 2] - 0.12 * np.clip(P[:, 1] - H[1], 0, 1), 0.0025), WHITE, on=["skull", "snout"])
    b.add("knobstem", outward(tube([H + (0.03, 0.012, 0.055), H + (0.036, 0.014, 0.105), H + (0.041, 0.014, 0.135)], [0.0125, 0.0105, 0.0105], seg=12)), WHITE, "head", fuse=False, mirror=True)
    b.add("knob", ell(H + (0.043, 0.014, 0.148), (0.0255, 0.0255, 0.0255), sub=3), WHITE, "head", fuse=False, mirror=True)
    A = [H + (0.045, 0.05, 0.02), H + (0.083, 0.072, 0.032), H + (0.116, 0.1, 0.045), H + (0.142, 0.132, 0.058)]
    lock(b, "ear", A, [0.02, 0.0315, 0.0235, 0.002], (0.55, -0.6, -0.25), YELLOW, "head", f=0.42, fuse=False, mirror=True, seg=14)
    B = [p + unit(0.55, -0.6, -0.25) * 0.009 - (0, 0, 0.002) for p in A]
    lock(b, "earin", [B[0] * 0.3 + B[1] * 0.7, B[1] * 0.35 + B[2] * 0.65, B[2] * 0.3 + B[3] * 0.7], [0.02, 0.0185, 0.002], (0.55, -0.6, -0.25), PINK, "head", f=0.45, fuse=False, mirror=True, seg=12, surface="skin")
    b.ahead()


def add_eyes(b, tree):
    O = [(-1.0, -0.75), (-0.98, 0.1), (-0.6, 0.8), (0.1, 1.05), (0.75, 0.7), (1.05, -0.05), (0.95, -0.85), (0.2, -0.8)]
    L = [(None, WHITE, None), (so.oval(0.72, 0.95, (-0.26, 0.02)), INK, None), (so.oval(0.46, 0.4, (-0.22, -0.46)), BLUE, None), (so.oval(0.24, 0.3, (-0.2, 0.42)), "#FFFFFF", None)]
    ex.eyes_of(b, tree, H + (0.062, -0.05, 0.016), unit(0.86, -0.5, 0.1), (0.031, 0.034), O, L, INK, brow=(0.2, 0.6), rim=1.07, line=0.26, fine=0.013, base=0.006)


def girafarig(src, out, spots=2):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_patches(b, spots); add_nape(b); add_tail(b); add_head(b)
    tree = b.skin(0.0082); add_tail_face(b, tree)
    b.again(); tree = b.skin(0.0082); b.ahead()
    b.build(voxel=0.0082, smooth=5, band=0.004)
    b.again(); add_eyes(b, tree); b.ahead()
    k.export(out)


if __name__ == "__main__":
    girafarig(*args())
