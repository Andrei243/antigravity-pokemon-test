# Umbreon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/umbreon.py -- <the export's Umbreon.glb> <out.glb>
# From its 3D picture: a lean dark fox that stands and looks away, soft charcoal and not black. A trunk drawn up at the
# loins, a thick neck, a round head with a small muzzle carried high and turned aside; ears and tail are one shape at two
# sizes, a full leaf drawn to a point, each with a yellow band; a yellow ring on the brow and on every shoulder and thigh;
# narrow red eyes with a black slit.
#
# WRITTEN TO BE GROWN FROM: Eevee's evolutions of the games are one family and stand on what is here first, Frame, trunk,
# seat, head, vane, leaf, face and gaze (jolteon.py, flareon.py, vaporeon.py, espeon.py, leafeon.py, glaceon.py). The kit
# with a turned head, the locks and the paws are luxio.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout = lx.lock, lx.so, lx.ex, lx.cutout
cushion = sibling("prinplup").cushion


# ==== the family's =============================================================================================================
class Frame:
    """Where one of the family stands: j the height of its legs' joints, which all the rest goes by; fore and hind where each
    side's feet are (x, y); girth and stout how broad the trunk and the legs are; H the skull's middle and s its size."""

    def __init__(f, j, fore=((0.052, -0.13), (0.052, -0.07)), hind=((0.054, 0.17), (0.054, 0.085)), girth=1.0, stout=1.0, head=(0, -0.135, 0.195), s=1.0, foot=1.0):
        f.j, f.girth, f.stout, f.s, f.foot = j, girth, stout, s, foot
        f.fore, f.hind = ({"R": np.array([*t[0], 0.0]), "L": np.array([*t[1], 0.0])} for t in (fore, hind)); f.H = np.array([head[0], head[1], j + head[2]])

    def at(f, x, y, z):
        """A place on the head, from the skull's middle, in the family's measure."""
        return f.H + np.array([x, y, z]) * f.s


def trunk(b, f, coat, neck=1.0):
    """The standing body: chest, a waist drawn up, round haunches, tapering legs bent at knee and hock, round paws."""
    j, g, w = f.j, f.girth, f.stout
    b.add("chest", ell((0, -0.082, j + 0.026), (0.07 * g, 0.078, 0.086 * g)), coat, "body")
    b.add("middle", ell((0, 0.02, j + 0.032), (0.0615 * g, 0.135, 0.07 * g)), coat, "body")
    b.add("rump", ell((0, 0.112, j + 0.024), (0.069 * g, 0.079, 0.08 * g)), coat, "body")
    n = f.H + (0, 0.022, -0.05); b.add("neck", tube([(0, -0.082, j + 0.045), (0, -0.103, j + 0.105), n], [0.068 * neck, 0.056 * neck, 0.054 * neck]), coat, "head")
    k = j / 0.26
    b.each("foremass", lambda s: ell((0.045, -0.083 + 0.2 * (f.fore[s][1] + 0.08), j - 0.02), (0.038 * w, 0.049 * w, 0.076 * k)), coat, "leg{s}")
    b.each("fore", lambda s: tube([(0.047, -0.082, j - 0.035), (0.051, -0.076 + 0.38 * (f.fore[s][1] + 0.08), 0.55 * j), f.fore[s] + (0, 0.017, 0.24 * j), f.fore[s] + (0, 0.009, 0.033)], np.array([0.0395, 0.0315, 0.0265, 0.0275]) * w), coat, "leg{s}")
    b.each("haunch", lambda s: ell((0.045, 0.112 + 0.3 * (f.hind[s][1] - 0.12), j - 0.022), (0.043 * w, 0.067 * w, 0.085 * k), rot=(-14, 0, 0)), coat, "hind{s}")
    b.each("hind", lambda s: tube([(0.047, 0.1 + 0.35 * (f.hind[s][1] - 0.12), j - 0.055), (0.052, f.hind[s][1] + 0.01, 0.57 * j), f.hind[s] + (0, 0.034, 0.4 * j), f.hind[s] + (0, 0.022, 0.2 * j), f.hind[s] + (0, 0.009, 0.033)], np.array([0.0475, 0.037, 0.0295, 0.026, 0.0275]) * w), coat, "hind{s}")
    r = np.array([0.036, 0.046, 0.025]) * f.foot * w
    lx.paw(b, "forepaw", {s: f.fore[s] + (0, -0.006, 0) for s in "RL"}, r, coat, "leg{s}"); lx.paw(b, "hindpaw", {s: f.hind[s] + (0, -0.006, 0) for s in "RL"}, r * (0.97, 0.97, 0.97), coat, "hind{s}")


def seat(b, f, coat, neck=1.0, top=0.0):
    """The sitting body: a pear that leans on two straight forelegs, the haunches folded at its sides; the hind legs go with it,
    since a bone at the hip would swing them off the ground. top: how much higher the chest is carried."""
    g, w = f.girth, f.stout; T = f.j + top
    b.add("rump", ell((0, 0.082, 0.098), (0.083 * g, 0.092, 0.097)), coat, "body")
    b.add("middle", tube([(0, 0.085, 0.11), (0, 0.048, 0.165), (0, 0.002, T - 0.02), (0, -0.032, T + 0.032)], np.array([0.09, 0.0855, 0.07, 0.055]) * g, seg=20), coat, "body")
    b.add("chest", ell((0, -0.052, T - 0.01), (0.066 * g, 0.063, 0.092), rot=(-10, 0, 0)), coat, "body")
    n = f.H + (0, 0.018, -0.05); b.add("neck", tube([(0, -0.055, T + 0.03), (0, -0.07, (T + n[2]) / 2 + 0.03), n], [0.056 * neck, 0.05 * neck, 0.046 * neck]), coat, "head")
    b.each("foremass", lambda s: ell((0.04, -0.066, T - 0.055), (0.033 * w, 0.038 * w, 0.064)), coat, "leg{s}")
    b.each("fore", lambda s: tube([(0.041, -0.066, T - 0.06), (0.043, -0.08, 0.5 * T), f.fore[s] + (0, 0.012, 0.055), f.fore[s] + (0, 0.008, 0.03)], np.array([0.033, 0.0275, 0.024, 0.0245]) * w), coat, "leg{s}")
    b.add("haunch", ell((0.06 * g, 0.062, 0.083), (0.044 * w, 0.076 * w, 0.08), rot=(10, 0, 0)), coat, "body", mirror=True)
    r = np.array([0.031, 0.041, 0.0225]) * f.foot * w
    lx.paw(b, "forepaw", {s: f.fore[s] + (0, -0.006, 0) for s in "RL"}, r, coat, "leg{s}")
    b.add("shank", ell((0.075 * g, 0.012, 0.021), (0.025 * w, 0.058, 0.0205)), coat, "body", mirror=True)
    lx.paw(b, "hindpaw", {s: np.array([0.077 * g, -0.03, 0]) for s in "RL"}, r, coat, "body")


def head(b, f, coat, snout=1.0, cheek=1.0):
    """A round skull, full cheeks and a small muzzle set low. Between b.look and b.ahead."""
    s = f.s
    b.add("skull", ell(f.H, np.array([0.09, 0.091, 0.085]) * s), coat, "head")
    b.add("cheek", ell(f.at(0.038, -0.03, -0.03), np.array([0.052 * cheek, 0.056, 0.048]) * s), coat, "head", mirror=True)
    b.add("muzzle", tube([f.at(0, -0.045, -0.024), f.at(0, -0.078 - 0.01 * snout, -0.03), f.at(0, -0.086 - 0.024 * snout, -0.033)], np.array([0.054, 0.039, 0.0265]) * s), coat, "head")


def leaf(b, name, pts, wide, thick, face, colour, bone, mirror=False, fuse=True, seg=20, **kw):
    """A full leaf drawn to a point along a curve: wide across it, thick toward face."""
    lock(b, name, pts, np.array(wide, float), face, colour, bone, f=thick, fuse=fuse, mirror=mirror, seg=seg, **kw)


def neck_share(low, high, most=1.0):
    """A weigh for build(): what stands round the neck goes with the body below and, by most of it, with the head above."""
    def f(P, W, bi):
        s = most * smoothstep(low, high, P[:, 2]); W = np.zeros_like(W); W[:, bi["head"]] = s; W[:, bi["body"]] = 1 - s
        return W
    return f


def vane(b, name, O, along, face, A, B, look, bone, high=0.01, low=0.01, bend=None, n=46, m=27, mirror=False, back=None, surface="fur", **kw):
    """
    An ear, a fin, a leaf of a tail as one smooth cushion: A and B its two edges from root to tip as (across, along) from O in
    metres, face the way its good side looks; look(u, v) gives the colours of that side from the same measures, back those of
    the other (or one colour); bend(v): how far it curls toward its face at v.
    """
    d = unit(*along); n_ = np.array(face, float); n_ = unit(*(n_ - d * (n_ @ d))); x = np.cross(d, n_); O = np.array(O, float)
    at = lambda u, v, l: O + np.outer(u, x) + np.outer(v, d) + np.outer(np.asarray(l) + (bend(np.asarray(v)) if bend else 0), n_)
    (V, F), U, K = cushion(at, A, B, high, low, n=n, m=m, **kw); q = (V - O) @ n_ - (bend(U[:, 1]) if bend else 0)
    C = look(U[:, 0], U[:, 1]); D = C if back is None else np.tile(srgb(back), (len(U), 1)) if isinstance(back, str) else back(U[:, 0], U[:, 1])
    b.add(name, (V, F), None, bone, tint=np.where((q >= -1e-5)[:, None], C, D), fuse=False, mirror=mirror, surface=surface)


def fields(ground, *areas, edge=0.0021):
    """Colours for a vane: the ground, then each (outline, colour) laid over what is under it."""
    def f(u, v):
        C = np.tile(srgb(ground), (len(u), 1))
        for O, c in areas:
            m = lx.poly_mask(u, v, O, edge=edge)[:, None]; C = C * (1 - m) + srgb(c) * m
        return C
    return f


def burst(b, name, spikes, colour, bone, first=0, mid=0.62, **kw):
    """Spikes or tips of fur that leave a mass, each (root, tip, half its width): run into one mesh with what they stand on, so
    that only their points break its outline."""
    for i, (p, q, r) in enumerate(spikes):
        p, q = np.array(p, float), np.array(q, float); b.add(f"{name}{first + i}", outward(tube([p, p * 0.5 + q * 0.5, q], [r, r * mid, 0.0022], seg=12, per=5)), colour, bone, **kw)


def ring(b, c, n, half, wide, colour, on, turn=0.0, reach=0.06):
    """A ring painted on the coat about c, seen along n: half its half sizes, wide its band's width."""
    n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); a = math.radians(turn); x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a); c = np.array(c, float); h = np.array(half, float)
    def f(P):
        q = P - c; u, v = q @ x, q @ y; e = np.hypot(u / h[0], v / h[1]); i = np.hypot(u / (h[0] - wide), v / (h[1] - wide))
        return inside((e - 1) * h.min(), 0.0022) * inside((1 - i) * (h.min() - wide), 0.0022) * (np.abs(q @ n) < reach)
    b.paint(f, colour, on=on)


def face(b, tree, f, ink, nose="#17141A", y=-0.11, z=-0.026, wide=0.026, smile=0.2, size=1.0):
    """The nose and one small line of a mouth under it."""
    s = f.s; p = so.Face(tree, f.at(0, y, z), (0, -1, 0.25)); b.add("nose", cutout(p.at, [(u * s * size, v * s * size) for u, v in ((-0.0085, 0.004), (0, 0.0058), (0.0085, 0.004), (0.0045, -0.0035), (0, -0.0055), (-0.0045, -0.0035))], 0.0035, 0.008, 0.008), nose, "head", fuse=False, surface="skin")
    p = so.Face(tree, f.at(0, y, z - 0.021), (0, -1, -0.2)); w = wide * s; b.add("mouth", cutout(p.at, so.stroke([(-w, smile * w), (-w * 0.5, -0.12 * w), (0, 0.1 * w), (w * 0.5, -0.12 * w), (w, smile * w)], 0.0048 * s), 0.003, 0.008, 0.009), ink, "head", fuse=False, surface="skin")


def gaze(b, tree, f, p, n, half, outline, layers, ink, **kw):
    """The eyes in their five states, clear of the head's outline."""
    q = dict(brow=(0.05, 0.6), rim=1.12, line=0.32, fine=0.012, base=0.006); q.update(kw)
    ex.eyes_of(b, tree, f.at(*p), unit(*n), (half[0] * f.s, half[1] * f.s), outline, layers, ink, **q)


# ==== Umbreon ==================================================================================================================
COAT, GOLD, RED, INK = "#3E4A4B", "#F4CE34", "#E8202E", "#0E1012"
F = Frame(0.26, head=(0, -0.128, 0.2), s=1.0)
ALMOND = [(-1.12, -0.2), (-0.65, 0.42), (0.0, 0.86), (0.6, 0.9), (1.22, 0.42), (0.75, -0.42), (0.2, -0.88), (-0.45, -0.8)]


def band(b, pts, t0, t1, colour, on, reach=0.09):
    """A band painted square across a leaf, from t0 to t1 of its length."""
    L = spline(pts, n=161); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); t = c / c[-1]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); size = c[-1]
    def f(P):
        r = np.zeros(len(P))
        for i in range(0, len(P), 4000):
            p = P[i:i + 4000]; D = ((p[:, None] - L[None]) ** 2).sum(2); j = D.argmin(1); s = t[j] + ((p - L[j]) * T[j]).sum(1) / size
            r[i:i + 4000] = inside((t0 - s) * size, 0.002) * inside((s - t1) * size, 0.002) * (D.min(1) < reach ** 2)
        return r
    b.paint(f, colour, on=on)


def umbreon(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); f = F
    trunk(b, f, COAT)
    # the tail: the ears' leaf at twice the size, up and back and to the right
    T = [np.array(q) for q in ((0.0, 0.155, 0.295), (0.04, 0.21, 0.335), (0.085, 0.265, 0.39), (0.125, 0.315, 0.465), (0.15, 0.345, 0.55))]
    leaf(b, "tail", T, [0.026, 0.058, 0.066, 0.046, 0.003], 0.82, (0.8, -0.55, 0.0), COAT, "tail"); band(b, T, 0.46, 0.64, GOLD, ["tail"], reach=0.12)
    for s, m in (("R", 1), ("L", -1)):
        ring(b, (0.08 * m, -0.09 + 0.2 * (f.fore[s][1] + 0.08), 0.228), (m, -0.12, 0), (0.025, 0.0375), 0.0115, GOLD, ["fore", "chest"], turn=-12 * m)
        ring(b, (0.085 * m, 0.108 + 0.3 * (f.hind[s][1] - 0.12), 0.215), (m, 0.05, 0), (0.027, 0.0395), 0.012, GOLD, ["haunch", "hind", "rump", "middle"], turn=-26 * m)
    b.look((0, -0.105, 0.39), yaw=-24, pitch=-2)
    head(b, f, COAT, snout=1.15)
    E = [f.at(0.045, 0.02, 0.055), f.at(0.083, 0.06, 0.098), f.at(0.127, 0.105, 0.147), f.at(0.166, 0.147, 0.19), f.at(0.19, 0.174, 0.222)]
    leaf(b, "ear", E, [0.021, 0.036, 0.0415, 0.029, 0.003], 0.72, (0.55, -0.6, -0.15), COAT, "head", mirror=True)
    band(b, E, 0.5, 0.69, GOLD, ["ear"]); band(b, [p * (-1, 1, 1) for p in E], 0.5, 0.69, GOLD, ["ear"])
    ring(b, f.at(0, -0.07, 0.062), (0, -0.74, 0.67), (0.0195, 0.0295), 0.0095, GOLD, ["skull"], reach=0.05)
    tree = b.skin(0.0056); face(b, tree, f, INK, wide=0.022, smile=-0.25); b.ahead()
    b.build(voxel=0.0056, smooth=5, band=0.004, wband=0.045)
    b.again(); cut = lambda O: ex.within(O, ALMOND)
    gaze(b, tree, f, (0.058, -0.07, -0.004), (0.8, -0.6, 0.04), (0.033, 0.0215), ALMOND, [(None, RED, None), (so.oval(0.17, 0.8, (-0.12, 0.0)), INK, None), (so.oval(0.17, 0.24, (-0.42, 0.34)), "#FFFFFF", None)], INK, brow=(-0.02, 0.4), shut="#0A0C0E", rim=1.16)
    b.ahead(); k.export(out)


if __name__ == "__main__":
    umbreon(*args())
