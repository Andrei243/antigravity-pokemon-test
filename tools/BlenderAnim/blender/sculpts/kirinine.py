# Kirinine (No. 2059 of our own, grown from Arcanine) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kirinine.py -- <the export's Kirinine.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2059-Kirinine.jpg): Arcanine grown into the beast of old stories: a
# red coat, the mane a lion dance's, crimson locks streaming back in waves with orange and cream among them and scrolls
# curling at its side, two ringed horns swept back from the brow, a long beard of cream fur down to the knees, two long
# whiskers, gold eyes under cream brows, the black stripes curled into scrolls, flames of fur at the elbows, wrists and
# hocks, and a great tail in an S, striped cream, orange and red. The frame of trunk and legs stands on Arcanine's joints
# (arcanine.py, which makes its kit as it is read and so is copied, not imported).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, sheet, ell, tube, blade, torus, scroll, srgb, inside, unit, polygon, eye_look, on_ell, spline, outward, args


RED, SHADE, CRIMSON, FLAME, ORANGE, CREAM = "#C4532F", "#9B3722", "#95261B", "#C13922", "#DC8040", "#EFD8A8"
STRIPE, HORN, RING, CLAW = "#3A2A28", "#C6A07E", "#8E6A54", "#E2C8A8"
NOSE, INK, GOLD, PUPIL = "#4A2620", "#2C1512", "#F2C24A", "#20100C"

H, HR = np.array([0, -0.262, 0.738]), np.array([0.107, 0.112, 0.095])            # the head
LEG_X, FORE_Y, HIND_Y = 0.089, -0.175, 0.215


def lick(pts, radii, axis, f=0.55):
    """A lock like a tongue of fire (kitsunox.py's, of fewer points, since there are some hundred and forty): a wavy tube
    flattened about its own line across axis by f, its end a point."""
    V, F = tube(pts, radii, seg=8, per=3)
    c = unit(*axis); line = spline(pts, per=16)
    near = line[np.argmin(((V[:, None, :] - line[None]) ** 2).sum(2), axis=1)]
    return outward((V - np.outer(((V - near) @ c) * (1 - f), c), F))


def wave(base, d, L, up, bend=1.0, curl=0.24):
    """The line of a lock that streams from base along d: it sinks, swells, and flicks up at its end."""
    base, d = np.array(base, float), unit(*d)
    up = np.array(up, float); up = unit(*(up - d * (up @ d)))
    return [base + d * L * t + up * L * h for t, h in ((0, 0), (0.28, -0.07 * bend), (0.55, 0.05 * bend), (0.8, 0.07 * bend), (0.95, 0.07 * bend + curl * 0.45), (0.96, 0.07 * bend + curl))]


def lock(k, name, base, d, L, r, up, axis, colour, bone, bend=1.0, curl=0.24, f=0.6, mirror=False, shape=(0.75, 1, 0.86, 0.6, 0.34)):
    k.add(name, lick(wave(base, d, L, up, bend, curl), [r * g for g in shape] + [0.002], axis, f), colour, bone, fuse=False, mirror=mirror)


def add_body(k):
    k.add("chest", ell((0, -0.135, 0.435), (0.125, 0.13, 0.145)), RED, "body")
    k.add("middle", ell((0, 0.04, 0.436), (0.112, 0.17, 0.134)), RED, "body")
    k.add("rump", ell((0, 0.19, 0.445), (0.116, 0.115, 0.125)), RED, "body")
    k.add("shoulder", ell((LEG_X - 0.002, FORE_Y + 0.01, 0.375), (0.066, 0.078, 0.13)), RED, "leg{s}", mirror=True)
    k.add("leg", tube([(LEG_X, FORE_Y, 0.36), (LEG_X + 0.005, FORE_Y + 0.013, 0.26), (LEG_X + 0.004, FORE_Y + 0.004, 0.13), (LEG_X + 0.005, FORE_Y - 0.004, 0.055)], [0.063, 0.06, 0.046, 0.047]), RED, "leg{s}", mirror=True)
    k.add("thigh", ell((LEG_X - 0.004, HIND_Y + 0.0, 0.365), (0.072, 0.1, 0.135)), RED, "hind{s}", mirror=True)
    k.add("hind", tube([(LEG_X, HIND_Y + 0.02, 0.31), (LEG_X + 0.004, HIND_Y + 0.062, 0.2), (LEG_X + 0.005, HIND_Y + 0.05, 0.12), (LEG_X + 0.005, HIND_Y + 0.02, 0.05)],
                       [0.066, 0.05, 0.043, 0.044]), RED, "hind{s}", mirror=True)
    for nm, bone, y in (("paw", "leg{s}", FORE_Y - 0.026), ("hpaw", "hind{s}", HIND_Y - 0.004)):
        x = LEG_X + 0.006
        k.add(nm, ell((x, y, 0.036), (0.058, 0.062, 0.038)), RED, bone, mirror=True)
        for i, dx in enumerate((-0.034, 0.0, 0.034)):
            t = np.array([x + dx, y - 0.047 + 8 * dx * dx, 0.026])
            k.add(f"{nm}toe{i}", ell(t, (0.0215, 0.03, 0.026)), RED, bone, mirror=True)
            k.add(f"{nm}claw{i}", tube([t + (0, -0.018, 0.004), t + (0, -0.036, -0.002), t + (0, -0.05, -0.019)], [0.013, 0.0105, 0.002], seg=8, per=3), CLAW, bone, fuse=False, mirror=True,
                  surface="shell")
    # the pale underside between the legs
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.07, 0.008) * inside(P[:, 2] - 0.338, 0.006) * (P[:, 1] > -0.1) * (P[:, 1] < 0.16), "#E0B683", on=["middle", "chest", "rump"])


# the stripes, seen from the side (y back, z up): tongues, each a line with its half width, and lines wound into scrolls
TONGUES = [("body", (-0.06, 0.56), (-0.068, 0.5), (-0.04, 0.435), 0.014), ("body", (-0.01, 0.57), (-0.02, 0.51), (0.005, 0.425), 0.0155), ("body", (0.04, 0.565), (0.03, 0.515), (0.055, 0.44), 0.0145),
           ("body", (0.09, 0.565), (0.08, 0.51), (0.105, 0.455), 0.0135), ("body", (0.222, 0.55), (0.24, 0.49), (0.228, 0.425), 0.0145), ("hind{s}", (0.238, 0.42), (0.25, 0.365), (0.225, 0.3), 0.0145),
           ("leg{s}", (-0.11, 0.44), (-0.118, 0.385), (-0.155, 0.325), 0.0145), ("leg{s}", (-0.14, 0.276), (-0.178, 0.25), (-0.216, 0.215), 0.0125),
           ("leg{s}", (-0.138, 0.236), (-0.175, 0.209), (-0.214, 0.172), 0.0125)]
SCROLLS = [("leg{s}", (-0.172, 0.412), 0.05, -1, 0.7), ("body", (0.165, 0.488), 0.049, 1, 2.6), ("hind{s}", (0.183, 0.362), 0.043, -1, 0.3)]          # middle, radius, hand, where its line begins


def surface_of(k, voxel, smooth):
    """The very surface the fused parts added so far will have once they are built, for inlays to be laid on."""
    return BVHTree.FromPolygons(*[x.tolist() if hasattr(x, "tolist") else x for x in k._fuse(voxel, smooth)])


def inlay(k, tree, name, L, half, colour, bone, thick=0.0075, reach=0.5):
    """A line drawn from the side (L: places back and up; half: half its width at each) laid on the body as a thin
    loose piece, on both its sides: crisp at any size, where paint hatches."""
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    G = np.zeros((len(L), 5, 3))
    for i in range(len(L)):
        for j, w in enumerate((-1, -0.5, 0, 0.5, 1)):
            y, z = L[i] + N[i] * half[i] * w
            q = tree.ray_cast(Vector((reach, y, z)), Vector((-1, 0, 0)))
            G[i, j] = q[0] if q[0] is not None else (0.05, y, z)
    k.add(name, outward(sheet(lambda u, v: G, len(L), 5, thick)), colour, bone, fuse=False, mirror=True)


def add_stripes(k, voxel, smooth):
    tree = surface_of(k, voxel, smooth)
    for i, (bone, a, b, c, w) in enumerate(TONGUES):
        L = spline([(*a, 0), (*b, 0), (*c, 0)], n=13)[:, :2]
        inlay(k, tree, f"stripe{i}", L, np.maximum(w * np.sin(np.pi * np.linspace(0.1, 1, 13)) ** 0.75, 0.0012), STRIPE, bone)
    for i, (bone, (cy, cz), R, hand, a0) in enumerate(SCROLLS):
        q = np.linspace(0, 1, 40) ** 0.75
        th, r = a0 + hand * q * 1.6 * 2 * math.pi, R * (0.12 + 0.88 * q)
        inlay(k, tree, f"curl{i}", np.stack([cy + r * np.cos(th), cz + r * np.sin(th)], 1), np.interp(q, [0, 0.3, 0.75, 1], [0.0065, 0.0085, 0.0095, 0.0012]), STRIPE, bone)


def add_fur_flames(k):
    """Flames of fur behind the elbows, wrists and hocks, each with a scroll at its foot."""
    for tag, bone, at, s in (("elbow", "leg{s}", (0.142, FORE_Y + 0.04, 0.255), 1.0), ("wrist", "leg{s}", (0.128, FORE_Y + 0.035, 0.098), 0.95), ("hock", "hind{s}", (0.128, HIND_Y + 0.082, 0.125), 1.15)):
        at = np.array(at)
        ax = (1, -0.25, 0)
        for i, (dy, dz, L, r, c, tilt) in enumerate(((0.012, 0.0, 0.135, 0.027, CREAM, 0.42), (0.02, -0.008, 0.09, 0.024, ORANGE, 0.95), (0.0, 0.01, 0.1, 0.02, ORANGE, 0.05))):
            d = unit(0.1, tilt, 1)
            b = at + np.array([-0.008 * i, dy, dz]) * s
            k.add(f"{tag}{i}", lick([b, b + d * L * s * 0.32 + (0, 0.008, 0), b + d * L * s * 0.62 - (0, 0.006, 0), b + d * L * s * 0.86, b + d * L * s + (0, 0.012, 0)], [r * s * 0.85, r * s, r * s * 0.72, r * s * 0.36, 0.002], ax, 0.6),
                  c, bone, fuse=False, mirror=True)
        k.add(f"{tag}curl", scroll(at + (0.012, 0.004, -0.006), ax, (0, 1, 0.3), 0.004, 0.031 * s, 1.35, (0.0085, 0.0125), hand=1), ORANGE, bone, fuse=False, mirror=True)


def add_mane(k):
    # the mass of it: over the crown, round the neck, down on to the withers
    k.add("manecrown", ell((0, -0.185, 0.785), (0.13, 0.13, 0.115)), CRIMSON, "head")
    k.add("maneneck", ell((0, -0.095, 0.67), (0.155, 0.15, 0.15)), CRIMSON, "head")
    k.add("manewither", ell((0, -0.07, 0.55), (0.148, 0.145, 0.1)), CRIMSON, "body")
    up = (0, 0.25, 1)
    # the ridge: over the crown and down the nape in one line
    for i, (x, y, z, d, L, r, c) in enumerate(((0.0, -0.27, 0.83, (0, 0.75, 0.5), 0.13, 0.038, FLAME), (0.028, -0.21, 0.865, (0.1, 1, 0.32), 0.17, 0.043, CRIMSON), (-0.03, -0.2, 0.86, (-0.12, 1, 0.3), 0.17, 0.042, FLAME),
                                               (0.0, -0.15, 0.85, (0.05, 1, 0.12), 0.2, 0.046, FLAME), (0.035, -0.1, 0.78, (0.1, 1, 0.0), 0.2, 0.045, CRIMSON), (-0.04, -0.1, 0.77, (-0.12, 1, 0.02), 0.2, 0.045, ORANGE),
                                               (0.0, -0.05, 0.7, (0.05, 1, -0.1), 0.2, 0.046, FLAME), (0.03, -0.01, 0.62, (0.08, 1, -0.16), 0.19, 0.042, CRIMSON), (-0.035, -0.01, 0.61, (-0.1, 1, -0.15), 0.19, 0.042, FLAME),
                                               (0.0, 0.05, 0.575, (0, 1, -0.05), 0.15, 0.034, CRIMSON))):
        lock(k, f"ridge{i}", (x, y, z), d, L, r, up, (1, 0, 0), c, "head" if i < 7 else "body", f=0.8)
    # the back of it: a coat of long locks that fall from the crown to the withers, each over the next
    for i, (x, y, z, L, c) in enumerate(((0.0, 0.03, 0.8, 0.21, CRIMSON), (0.062, 0.022, 0.79, 0.21, FLAME), (-0.062, 0.022, 0.79, 0.21, FLAME), (0.108, -0.005, 0.765, 0.2, ORANGE), (-0.108, -0.005, 0.765, 0.2, CRIMSON),
                                          (0.03, 0.055, 0.7, 0.2, ORANGE), (-0.032, 0.055, 0.7, 0.2, FLAME), (0.09, 0.035, 0.69, 0.2, CRIMSON), (-0.09, 0.035, 0.69, 0.2, ORANGE), (0.0, 0.065, 0.62, 0.17, CRIMSON),
                                          (0.06, 0.05, 0.61, 0.17, FLAME), (-0.06, 0.05, 0.61, 0.17, CRIMSON), (0.115, 0.02, 0.61, 0.16, FLAME), (-0.115, 0.02, 0.61, 0.16, FLAME))):
        lock(k, f"nape{i}", (x, y - 0.012, z), (x * 1.2, 0.42, -1), L, 0.045, (0, 1, 0.3), (x * 4, 1, 0.3), c, "head" if i < 9 else "body", f=0.55, curl=0.26)
    # the sides: rows of waves, one over another, streaming back
    SIDE = [((0.085, -0.225, 0.83), (0.28, 1, 0.22), 0.17, 0.034, FLAME), ((0.105, -0.185, 0.785), (0.25, 1, 0.14), 0.215, 0.037, ORANGE), ((0.12, -0.17, 0.735), (0.22, 1, 0.06), 0.235, 0.039, CRIMSON),
            ((0.132, -0.15, 0.685), (0.2, 1, 0.02), 0.235, 0.037, FLAME), ((0.137, -0.14, 0.63), (0.18, 1, 0.0), 0.225, 0.037, CREAM), ((0.138, -0.13, 0.582), (0.16, 1, -0.02), 0.215, 0.036, ORANGE),
            ((0.137, -0.14, 0.535), (0.14, 1, -0.06), 0.185, 0.034, FLAME), ((0.12, -0.13, 0.71), (0.3, 1, 0.12), 0.24, 0.03, CREAM), ((0.128, -0.1, 0.61), (0.3, 1, 0.1), 0.21, 0.03, CRIMSON)]
    for i, (b, d, L, r, c) in enumerate(SIDE):
        lock(k, f"side{i}", b, d, L, r, (0.1, 0, 1), (1, -0.2, 0.1), c, "head" if i < 5 or i == 7 else "body", mirror=True)
    # the front of it, falling either side of the beard, and the scrolls that lie on its side
    for i, (b, d, L, r, c) in enumerate((((0.12, -0.215, 0.62), (0.12, 0.1, -1), 0.2, 0.036, CRIMSON), ((0.105, -0.245, 0.57), (0.1, 0.05, -1), 0.19, 0.034, FLAME), ((0.135, -0.18, 0.56), (0.1, 0.3, -1), 0.14, 0.032, ORANGE))):
        lock(k, f"fall{i}", b, d, L, r, (0.6, 0.2, 0), (1, -0.6, 0), c, "body", mirror=True, curl=0.14)
    for i, (c, R, t) in enumerate((((0.158, -0.1, 0.665), 0.04, "head"), ((0.16, -0.115, 0.548), 0.046, "body"))):
        k.add(f"scroll{i}", scroll(c, (1, -0.35, 0.1), (0, 0.2, 1), 0.004, R, 1.5, (0.01, 0.0155), hand=-1), ORANGE, t, fuse=False, mirror=True)
    # the forelock between the horns
    lock(k, "forelock0", (0.016, -0.32, 0.815), (0.05, 0.55, 1), 0.105, 0.021, (0, 1, 0), (1, 0, 0), CREAM, "head", curl=0.12)
    lock(k, "forelock1", (-0.018, -0.315, 0.815), (-0.12, 0.6, 1), 0.1, 0.023, (0, 1, 0), (1, 0, 0), ORANGE, "head", curl=0.12)


def add_head(k):
    k.add("head", ell(H, HR), RED, "head")
    def snout(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.22 * t; V[:, 2] *= 1 - 0.18 * t
        return V
    k.add("muzzle", ell(H + (0, -0.115, -0.032), (0.059, 0.095, 0.049), rot=(7, 0, 0), deform=snout), RED, "head")
    k.add("jaw", ell(H + (0, -0.1, -0.068), (0.052, 0.08, 0.03)), "#E8C48E", "head")
    # the lips and chin pale, and the coat ruddy above
    k.paint(lambda P: inside(P[:, 2] - (H[2] - 0.047 + 0.25 * np.clip(np.abs(P[:, 0]) - 0.035, 0, 0.1)), 0.003) * (P[:, 1] < H[1] - 0.04) * (P[:, 2] > 0.6), "#E8C48E", on=["head", "muzzle"])
    # cheeks: cream locks flung back over the mane
    for i, (b, d, L, r) in enumerate((((0.085, -0.275, 0.735), (0.62, 1, 0.12), 0.12, 0.026), ((0.09, -0.275, 0.7), (0.62, 1, -0.12), 0.125, 0.029), ((0.082, -0.285, 0.665), (0.55, 0.9, -0.5), 0.12, 0.03))):
        lock(k, f"cheek{i}", b, d, L, r, (0.2, 0, 1), (0.8, -0.6, 0.1), CREAM, "head", mirror=True, curl=0.2)
    # ears, low behind the horns, pointed out and back
    E = [np.array(p) for p in ((0.085, -0.235, 0.782), (0.122, -0.222, 0.815), (0.158, -0.205, 0.848), (0.178, -0.196, 0.87))]
    k.add("ear", outward(blade(E, [0.034, 0.036, 0.021, 0.002], (0.25, 1, -0.1), 0.45)), RED, "ear{s}", fuse=False, mirror=True)
    k.add("earin", lick([p + (0.0, -0.0125, 0.0) for p in E[:3]] + [E[3] * 0.4 + E[2] * 0.6 + (0, -0.01, 0)], [0.018, 0.023, 0.013, 0.002], (0.25, 1, -0.1), 0.35), ORANGE, "ear{s}", fuse=False, mirror=True)
    # the horns: thick at the brow, swept back and up, ringed, a spur behind
    P = [np.array(p) for p in ((0.046, -0.305, 0.8), (0.064, -0.262, 0.85), (0.085, -0.205, 0.893), (0.102, -0.158, 0.94), (0.108, -0.142, 0.99))]
    R = [0.029, 0.027, 0.022, 0.0145, 0.002]
    k.add("horn", outward(tube(P, R, seg=14, per=6)), HORN, "head", fuse=False, mirror=True, surface="shell")
    L = spline(P, n=41); Rr = np.interp(np.linspace(0, 1, 41), np.linspace(0, 1, 5), R)
    for i, j in enumerate((2, 7, 12, 17, 22)):
        k.add(f"hornring{i}", torus(L[j], L[j + 1] - L[j - 1], Rr[j] - 0.001, 0.0056, seg=18, rseg=6), RING, "head", fuse=False, mirror=True, surface="shell")
    k.add("spur", outward(tube([L[20], L[20] + (0.012, 0.035, 0.004), L[20] + (0.018, 0.062, 0.024)], [0.016, 0.0125, 0.002], seg=10, per=4)), HORN, "head", fuse=False, mirror=True, surface="shell")
    # cream brows: a bar down to the nose that ends in a curl
    b = [H + p for p in ((0.019, -0.121, 0.022), (0.04, -0.111, 0.036), (0.067, -0.091, 0.05), (0.096, -0.058, 0.068), (0.12, -0.022, 0.098))]
    k.add("brow", lick(b, [0.0115, 0.016, 0.0165, 0.012, 0.002], (0.4, -0.85, 0.4), 0.75), CREAM, "head", fuse=False, mirror=True)
    k.add("browcurl", scroll(H + (0.022, -0.123, 0.034), (0.25, -1, 0.35), (1, 0, 0), 0.002, 0.0125, 1.1, (0.005, 0.0062), hand=-1), CREAM, "head", fuse=False, mirror=True)
    k.add("nose", ell(H + (0, -0.206, -0.017), (0.027, 0.019, 0.02), rot=(12, 0, 0), sub=3, deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)), NOSE, "head", fuse=False,
          surface="shell")
    # the whiskers, hung out before the beard
    w = [H + p for p in ((0.045, -0.165, -0.045), (0.078, -0.178, -0.048), (0.108, -0.16, -0.085), (0.122, -0.14, -0.15), (0.15, -0.13, -0.2), (0.178, -0.115, -0.192))]
    k.add("whisker", outward(tube(w, [0.0105, 0.0105, 0.01, 0.0095, 0.0085, 0.004], seg=8, per=5)), CREAM, "head", fuse=False, mirror=True)


def add_beard(k):
    # a long cream fall from the chin and throat over the whole breast, to a point between the forelegs
    def fall(V):
        V = V.copy(); t = np.clip(-V[:, 2], 0, 1)
        V[:, 0] *= 1 - 0.5 * t ** 1.6
        return V
    k.add("beard", ell((0, -0.268, 0.5), (0.098, 0.075, 0.185), deform=fall), CREAM, "body")
    k.add("throat", ell((0, -0.275, 0.63), (0.085, 0.09, 0.07)), CREAM, "head")
    for i, (x, y, z, d, L, r, tone) in enumerate(((0.0, -0.345, 0.655, (0.05, 0.02, -1), 0.24, 0.036, 0), (0.042, -0.338, 0.64, (0.12, 0.06, -1), 0.235, 0.034, 1), (-0.042, -0.338, 0.64, (-0.12, 0.06, -1), 0.25, 0.034, 1),
                                                  (0.078, -0.305, 0.62, (0.18, 0.08, -1), 0.23, 0.033, 0), (-0.078, -0.305, 0.62, (-0.18, 0.08, -1), 0.23, 0.033, 0), (0.028, -0.345, 0.5, (0.05, 0.16, -1), 0.205, 0.035, 0),
                                                  (-0.03, -0.342, 0.5, (-0.05, 0.16, -1), 0.19, 0.035, 0), (0.062, -0.318, 0.475, (0.1, 0.15, -1), 0.17, 0.032, 1), (-0.064, -0.315, 0.47, (-0.1, 0.15, -1), 0.175, 0.032, 1),
                                                  (0.0, -0.318, 0.405, (0.03, 0.25, -1), 0.16, 0.034, 1), (0.035, -0.295, 0.385, (0.08, 0.25, -1), 0.125, 0.028, 0), (-0.035, -0.295, 0.385, (-0.08, 0.25, -1), 0.125, 0.028, 0))):
        s = 1 if (i % 2 == 0) else -1
        lock(k, f"beard{i}", (x, y, z), d, L, r, (s, 0, 0), (x * 5, -1, 0), CREAM if tone == 0 else "#E0C292", "head" if z > 0.6 else "body", bend=1.1, curl=0.13, f=0.5, shape=(0.8, 1, 0.84, 0.5, 0.24))


def add_tail(k):
    # a plume in an S, in a plane that runs back and out to the right: strands side by side, each its own colour
    B, Z = unit(0.55, 0.835, 0), np.array([0, 0, 1.0])
    O = np.array([0, 0.265, 0])
    C2 = spline([(b, z, 0) for b, z in ((-0.01, 0.52), (0.07, 0.445), (0.165, 0.45), (0.22, 0.53), (0.19, 0.615), (0.135, 0.69), (0.145, 0.785), (0.215, 0.825), (0.285, 0.81))], n=81)[:, :2]
    T = np.gradient(C2, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([-T[:, 1], T[:, 0]], 1)                                    # to the inside of the lower bend, the outside of the upper
    W = np.interp(np.linspace(0, 1, 81), [0, 0.12, 0.3, 0.5, 0.72, 0.88, 1], [0.034, 0.07, 0.108, 0.11, 0.1, 0.07, 0.03])
    F = np.cross(B, Z)
    at = lambda q, o=0.0: O + B * q[0] + Z * q[1] + F * o
    k.add("tailroot", ell(at(C2[0]), (0.05, 0.055, 0.05)), RED, "tail")
    core = [0, 12, 26, 40, 54, 66]
    k.add("tailcore", outward(blade([at(C2[j]) for j in core], [W[j] * 0.74 for j in core], F, 0.5)), FLAME, "tail", fuse=False)
    # its hair: five streams side by side, each of locks that follow the curl and leave it at their points
    n = 0
    for o, colour, w, starts, out_ in ((-0.8, CREAM, 0.4, (2, 12, 22, 32, 42, 52), 0.7), (-0.36, CRIMSON, 0.34, (4, 20, 38, 52), 0.0), (0.05, ORANGE, 0.33, (0, 16, 32, 48), 0.0), (0.42, FLAME, 0.34, (8, 26, 42, 58), 0.0),
                                       (0.82, CREAM, 0.38, (0, 10, 20, 31, 42, 52), 0.75)):
        for j0 in starts:
            # along the curl for a while, then off it at a slant with the point turned up
            J = np.minimum([j0, j0 + 7, j0 + 14, j0 + 20], 80)
            side = (1 if o > 0 else -1) if out_ else (1 if n % 2 else -1)
            lift = (0.012 if n % 2 else -0.012) * (abs(o) < 0.6)
            q = [C2[j] + N[j] * W[j] * o for j in J]
            j, L = J[-1], 0.105 if out_ else 0.09
            d = T[j] + N[j] * side * (0.42 if out_ else 0.22); d = d / np.linalg.norm(d)
            m = np.array([-d[1], d[0]]) * side
            q += [q[-1] + d * L * 0.42, q[-1] + d * L * 0.8 + m * L * 0.1, q[-1] + d * L * 0.95 + m * L * 0.32]
            P = [at(p, lift) for p in q]
            R = [W[j0 + 7 if j0 < 70 else 80] * w * g for g in (0.55, 0.95, 1.0, 0.95, 0.72, 0.4)] + [0.002]
            k.add(f"stream{n}", lick(P, R, F, 1.5 if abs(o) < 0.6 else 1.15), colour if (n % 5 or abs(o) > 0.6) else CREAM, "tail", fuse=False)
            n += 1
    for i, (j, side, L, r, c, lean) in enumerate(((66, -1, 0.1, 0.032, FLAME, 0.35), (72, 0.3, 0.12, 0.037, FLAME, 0.1), (70, 0.9, 0.1, 0.03, ORANGE, 0.3))):
        b = C2[j] + N[j] * W[j] * side * 0.7
        d = T[j] + N[j] * side * lean
        d = d / np.linalg.norm(d); m = np.array([-d[1], d[0]]) * (1 if side > 0 else -1)
        P = [b, b + d * L * 0.35, b + d * L * 0.68 + m * L * 0.02, b + d * L * 0.9 + m * L * 0.14, b + d * L * 0.96 + m * L * 0.32]
        k.add(f"tailend{i}", lick([at(p) for p in P], [r * 0.8, r, r * 0.72, r * 0.4, 0.002], F, 0.75), c, "tail", fuse=False)
    for s in (1, -1):                                            # a scroll on each of its faces, near the root
        k.add(f"tailcurl{s}", scroll(at(C2[20], 0.056 * s), F, Z, 0.004, 0.036, 1.4, (0.009, 0.013), hand=s), ORANGE, "tail", fuse=False)


def kirinine(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_fur_flames(k)
    add_mane(k)
    add_head(k)
    add_beard(k)
    add_tail(k)

    # --- the mouth's line and the strokes on the cheek ------------------------------------------------------------------------
    k.decal(H + (0.04, -0.15, -0.048), unit(0.85, -0.5, -0.15), (0.042, 0.0052), INK, up=(-0.05, -0.1, 1), eps=0.003, rings=5, segs=36, mirror=True)
    add_stripes(k, 0.0096, 4)
    k.build(voxel=0.0096, smooth=4, band=0.006, wband=0.05)

    # --- the eyes: gold, a dark line round them, cut by the slope of the brow ----------------------------------------------------
    CI, CG, CP, CO = srgb(INK), srgb(GOLD), srgb(PUPIL), srgb("#C98A2C")
    ALMOND = [(-1.0, -0.6), (-0.5, 0.0), (0.05, 0.4), (0.55, 0.68), (1.0, 0.75), (0.88, 0.0), (0.42, -0.56), (-0.1, -0.8), (-0.65, -0.84)]
    de = unit(0.56, -0.81, 0.16)
    E = on_ell(H, HR, de)[0] + (0.001, 0, 0.0)
    def eye(u, v):
        c = np.tile(CG, (len(u), 1))
        c[np.hypot(u / 0.95, (v + 0.05) / 0.72) > 1] = CO
        c[np.hypot((u + 0.02) / 0.24, (v + 0.02) / 0.42) < 1] = CP
        c[np.hypot((u + 0.26) / 0.14, (v - 0.12) / 0.17) < 1] = (1, 1, 1)
        return c
    def eyes(state):
        shown = state in ("Open", "Fierce")
        if shown:
            k.decal(E, de, (0.0425, 0.0365), CI, eps=0.0035, rings=8, segs=56, outline=polygon(ALMOND), mirror=True, mirror_outline=True)
        k.decal(E, de, (0.034, 0.0275) if shown else (0.041, 0.035), eye_look(state, eye, srgb(RED), CI, line=0.17), eps=0.0055, rings=20, segs=56, outline=polygon(ALMOND), mirror=True, mirror_outline=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    kirinine(*args())
