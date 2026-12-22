# Hutulet (Huțuleț, Carpathia No. 10127), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hutulet.py -- <the export's Hutulet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10127-Hutulet.jpg) and its brief: a mountain pony's foal, all hair.
# A round bay body on four short thick legs, black and feathered from the knee to the hoof; a great head carried low, its
# grey muzzle open in a smile; a black mane in heavy lying locks that falls over the brow to the eyes, down both cheeks
# and over the neck; small ruffled ears out of it; a dun stripe down the back and another over the shoulder; a red and white
# woven blanket with a fringe over its back; a bushy tail turned up at its end.
#
# The line's frame is here; hutulmare.py takes it through sibling("hutulet") with a table of its own measures: Pony (trunk,
# legs, head), hair (a lying lock: a strand of light down it), drape (a cloth laid over the back, a colour for every
# point), band (a woven strip laid on the skin) and tassel. hutulmaretale.py reads HOOF and RED.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

hz = sibling("hatzlet")
lu, m = hz.lu, hz.m
Frame, Fur, loft, mix, build, tint, tress, Turn = hz.Frame, hz.Fur, hz.loft, hz.mix, hz.build, hz.tint, hz.tress, hz.Turn

COAT, COATD, COATL = "#7F452A", "#5E3020", "#985A38"
MANE, MANEL, MANED = "#201F21", "#55535A", "#121113"
LEG, HOOF, HOOFD, DUN = "#262120", "#4C3E3B", "#2C2422", "#4C362E"
MUZZLE, MUZZLED, NOSTRIL, MOUTH, TONGUE = "#5E524F", "#463B3A", "#1E1717", "#5A2A2E", "#B87472"
RED, WHITE, FRINGE = "#A5352A", "#EFDDD2", "#8A2A22"
EYE, GLINT = "#141012", "#FFFFFF"


class Foal:
    """Hutulet's measures, before the turn (the body level, facing -y)."""
    YAW, VOXEL = -19, 0.0071
    TRUNK = ((-0.2, 0.335, 0.085, 0.1, 0.09), (-0.15, 0.33, 0.118, 0.138, 0.118), (-0.07, 0.325, 0.13, 0.15, 0.126), (0.03, 0.322, 0.132, 0.15, 0.124), (0.12, 0.325, 0.128, 0.142, 0.126), (0.19, 0.33, 0.11, 0.125, 0.115), (0.24, 0.335, 0.07, 0.085, 0.082))
    NECK = (((0, -0.1, 0.37), 0.112, 0.12, 0.13), ((0, -0.165, 0.43), 0.102, 0.108, 0.115), ((0, -0.21, 0.49), 0.094, 0.09, 0.1))
    # legs from the trunk down: place, half width, ahead, behind; the fore pair, the hind pair
    FORE = (((0.082, -0.13, 0.25), 0.056, 0.07, 0.07), ((0.088, -0.135, 0.17), 0.05, 0.056, 0.054), ((0.09, -0.138, 0.115), 0.044, 0.046, 0.045), ((0.09, -0.134, 0.075), 0.041, 0.043, 0.045), ((0.09, -0.142, 0.036), 0.04, 0.042, 0.042))
    HIND = (((0.08, 0.15, 0.26), 0.06, 0.085, 0.084), ((0.088, 0.14, 0.18), 0.053, 0.062, 0.062), ((0.092, 0.168, 0.12), 0.043, 0.044, 0.05), ((0.092, 0.172, 0.08), 0.041, 0.042, 0.045), ((0.092, 0.156, 0.036), 0.04, 0.043, 0.042))
    STEP = dict(foreR=-0.012, foreL=0.01, hindR=0.014, hindL=-0.02)
    HOOFR, HOOFH, FEATHER = 0.0435, 0.042, 0.078
    HEAD, SIZE, HYAW, HPITCH = (-0.002, -0.25, 0.522), 0.113, -3, 0
    FACE = (((0, 0.0, 0.05), 0.92, 0.86, 0.9), ((0, -0.42, -0.24), 0.84, 0.76, 0.8), ((0, -0.86, -0.62), 0.63, 0.58, 0.62), ((0, -1.12, -0.88), 0.57, 0.5, 0.52), ((0, -1.24, -1.0), 0.5, 0.42, 0.42))
    CHEEK = ((0.46, -0.14, -0.36), (0.42, 0.56, 0.52))


def rows(T, R, s, dy=0.0):
    n = len(R); return [(T(r[0][0] * s, r[0][1] + dy * smoothstep(0, 1, i / (n - 1)), r[0][2]), *r[1:4]) for i, r in enumerate(R)]


class Pony:
    def __init__(self, k, S):
        self.k, self.S, self.T = k, S, Turn(S.YAW); self.F = Frame(k, self.T(*S.HEAD), S.SIZE, yaw=S.HYAW + S.YAW, pitch=S.HPITCH); self.feet = {}

    def body(self):
        k, S, T = self.k, self.S, self.T; X, up, back = tuple(T.way(1, 0, 0)), (0, 0, 1), T.way(0, 1, 0)
        k.add("trunk", loft([(T(0, y, z), w, lo, hi) for y, z, w, lo, hi in S.TRUNK], up, side=X, sq=2.1, seg=30), COAT, "body")
        k.add("neck", loft(rows(T, S.NECK, 1), back, side=X, seg=26), COAT, "body"); k.add("nape", loft(rows(T, S.NECK[1:], 1), back, side=X, seg=26), COAT, "head")
        for s, b in ((1, "R"), (-1, "L")):
            for tag, R, bone in (("fore", S.FORE, f"leg{b}"), ("hind", S.HIND, f"hind{b}")):
                L = rows(T, R, s, S.STEP[tag + b]); k.add(f"{tag}{b}", loft(L, back, side=X, seg=20), COAT, bone)
                q = np.array(L[-1][0]); r, h = S.HOOFR, S.HOOFH; f = T.way(0.1 * s, -1, 0); self.feet[tag + b] = (q, bone, s)
                V, F = m.outward(m.lathe((0, 0, 0), (0, 0, 1), [(0, 0.0), (r * 0.96, 0.0), (r * 1.06, r * 0.1), (r * 1.0, h * 0.5), (r * 0.82, h), (0, h * 1.06)], seg=28)) if hasattr(m, "lathe") else (None, None)
                V = V * (0.94, 1.08, 1); V[:, 1] -= (h - V[:, 2]) * 0.3; a = math.atan2(f[0], -f[1]); Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
                c = mix(np.tile(srgb(HOOF), (len(V), 1)), HOOFD, 0.8 * smoothstep(h * 0.55, h * 1.0, V[:, 2])); c = mix(c, HOOFD, 0.75 * inside(np.abs(V[:, 0]) - 0.0016, 0.004) * (V[:, 1] < -r * 0.4))
                tint(k, f"hoof{tag}{b}", (V @ Rz.T + (q[0], q[1], 0), F), c, bone, surface="shell")

    def head(self):
        k, F, S = self.k, self.F, self.S
        F.add("face", loft(S.FACE, (0, 0.5, 1), seg=28, sq=2.1), COAT); c, r = S.CHEEK; F.add("cheek", ell(c, r), COAT, both=True)

    def ear(self, s, root, d, L, w, colour=COAT, lining=COATD, wide=(0.62, 0.92, 1.0, 0.9, 0.7, 0.46), blunt=0.62):
        """A small rounded horse's ear, cupped forward."""
        F, k = self.F, self.k; q = np.array([s, 1, 1]); r = F.at(np.array(root) * q); a = F.way(np.array(d) * q); g = F.g
        fc = F.way((0.5 * s, -1, 0.05)); sh = sibling("liliacel").dish
        return sh(k, f"ear{s}", f"ear{'RL'[s < 0]}", r, a, L * g, w * g, fc, wide, (colour, colour), lambda u, v: mix(np.tile(srgb(lining), (len(u), 1)), MANED, 0.55 * smoothstep(0.55, 0.1, np.abs(v)) * smoothstep(0.75, 0.3, u)), None, cup=0.75, rim=0.7, foot=0.1, top=0.86, thick=0.26, blunt=blunt, nu=16, nv=13)


def lit(s, r, base=MANE, light=MANEL, dark=MANED, at=0.3, much=0.8):
    """A lock's colours: a strand of light over its bend, dark along its edges."""
    c = np.tile(srgb(base), (len(s), 1)); c = mix(c, dark, 0.6 * smoothstep(0.55, 1.0, np.abs(r)))
    return mix(c, light, much * inside(np.abs(r - 0.05) - 0.26, 0.2) * smoothstep(at - 0.22, at - 0.02, s) * smoothstep(at + 0.3, at + 0.1, s))


def hair(k, fur, name, p, d, L, w, bone, flick=0.12, lift=0.3, free=0.35, sink=0.3, f=0.42, sway=(0, 0, 0), shape=(0.22, 0.9, 1.0, 0.72, 0.0), share=None, seg=9, per=4, **kw):
    """A heavy lock that lies along the skin from near p by way of d, L long and w its half width; sway: how far its end is
    carried aside, a share of its length."""
    P, n = fur.path(p, d, L, w, flick, lift, free, sink); P = [np.array(q) for q in P]; e = np.linspace(0, 1, len(P)) ** 2
    P = [q + np.array(sway, float) * L * x for q, x in zip(P, e)]
    V, s, r = tress(P, np.array(shape) * w, n, f=f, seg=seg, per=per)[:3]
    V, Q = V if isinstance(V, tuple) else (V, None)
    tint(k, name, (V, Q), lit(s, r, **kw), bone, share=share, surface="hair")


def lock(k, name, pts, radii, axis, bone, f=0.42, share=None, seg=10, per=5, **kw):
    """The same through places given."""
    (V, Q), s, r = tress(pts, radii, axis, f=f, seg=seg, per=per)[:3]
    tint(k, name, (V, Q), lit(s, r, **kw), bone, share=share, surface="hair")


def tresses(k, T, name, core, radii, locks, bone, **kw):
    """A tail's coat: locks that run along its core and part from it at their ends: (from, to along it, degrees round it, 0
    above, half width, how far the end parts, in core radii) each."""
    P = spline(core, n=61); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); R = np.interp(np.linspace(0, len(radii) - 1, 61), np.arange(len(radii)), radii); X = T.way(1, 0, 0); big = max(radii)
    for i, (t0, t1, a, w, part) in enumerate(locks):
        a = math.radians(a); L = []; ax = None
        for j, t in enumerate(np.linspace(t0, t1, 6)):
            c = min(int(round(t * 60)), 60); u = unit(*np.cross(X, D[c])); o = u * math.cos(a) + X * math.sin(a); L.append(P[c] + o * (R[c] * (0.55, 0.95, 1.0, 1.0, 0.9, 0.6)[j] + big * part * 2.2 * max(0, (j - 2) / 3) ** 2)); ax = o if j == 2 else ax
        lock(k, f"{name}{i}", L, np.array((0.35, 0.9, 1.0, 0.95, 0.65, 0.0)) * w, ax, bone, f=0.45, seg=9, per=4, at=0.36, much=0.6, **kw)


def drape(k, T, tree, name, y0, y1, zc, long, colour, off=0.006, thick=0.005, nu=40, nv=96, lead=None, folds=None, tag="body"):
    """A cloth over the back from y0 to y1, hanging long to each side from the ridge: colour(a, b) by lengths, a along the
    back from its front edge, b from the ridge (over nought on +X). Gives where a place (a 0 to 1, b -1 to 1) lies."""
    G = np.zeros((nu, nv, 3)); N = np.zeros((nu, nv, 3)); A = np.zeros((nu, nv)); B = np.zeros((nu, nv)); th = np.radians(np.linspace(-118, 118, 119))
    for i, a in enumerate(np.linspace(0, 1, nu)):
        H = []
        for t in th:
            y = y0 + (y1 - y0) * a + (lead(abs(t)) if lead else 0); o = T(0.4 * math.sin(t), y, zc + 0.4 * math.cos(t)); h = tree.ray_cast(Vector(o), Vector(T.way(-math.sin(t), 0, -math.cos(t))))
            H.append((np.array(h[0]), np.array(h[1])) if h[0] is not None else H[-1])
        P = np.array([p for p, _ in H]); W = np.array([n for _, n in H]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s -= np.interp(0, th, s)
        for j, b in enumerate(np.linspace(-1, 1, nv)):
            G[i, j] = [np.interp(b * long, s, P[:, c]) for c in range(3)]; N[i, j] = unit(*[np.interp(b * long, s, W[:, c]) for c in range(3)]); A[i, j] = a * abs(y1 - y0); B[i, j] = b * long
    for _ in range(3):                                         # its own weight takes the small hollows out
        G[1:-1, 1:-1] = 0.4 * G[1:-1, 1:-1] + 0.15 * (G[2:, 1:-1] + G[:-2, 1:-1] + G[1:-1, 2:] + G[1:-1, :-2])
    out = off + (folds(A, B) if folds else 0.0); G = G + N * (np.broadcast_to(out, A.shape))[..., None]
    V, F = outward(sheet(lambda u, v: G, nu, nv, thick)); c = colour(A.ravel(), B.ravel())
    tint(k, name, (V, F), np.tile(c, (2, 1)), tag, surface="cloth")
    def at(a, b, lift=0.0):
        i, j = a * (nu - 1), (b + 1) / 2 * (nv - 1); i0, j0 = int(min(i, nu - 2)), int(min(j, nv - 2)); return G[i0, j0] + (G[i0 + 1, j0] - G[i0, j0]) * (i - i0) + (G[i0, j0 + 1] - G[i0, j0]) * (j - j0) + N[i0, j0] * lift, N[i0, j0]
    return at


def woven(a, b, wide, long, cell, ground=RED, thread=WHITE):
    """The foal's cloth in cross stitch: a border, a row of peaks, a band of small teeth at the hem, great stepped lozenges."""
    i, j = np.floor(a / cell), np.floor((long - np.abs(b)) / cell); n = np.floor(wide / cell); mid = (n - 1) / 2; x = np.abs(i - mid)
    on = (j == 1) | (j == 5) | (j == 12) | ((i == 2) | (i == n - 3)) & (j > 12) | ((i == 0) | (i == n - 1)) & (j > 12) & (j % 2 == 0)
    on |= (j > 1) & (j < 5) & ((i + j) % 3 == 0)                                                              # the teeth
    z = np.abs((i % 8) - 3.5); on |= (j > 5) & (j < 12) & ((np.floor(z) == j - 7) | (np.floor(z) == j - 8))    # the peaks
    v = (j - 14) % 14; d = np.abs(v - 6) + np.floor(x); on |= (j > 13) & (x < mid - 2.5) & ((d == 6) | (d == 5) | (d == 1) | ((d == 3) & (x > 1)))
    return mix(np.tile(srgb(ground), (len(a), 1)), thread, on * 1.0)


def band(k, T, tree, name, pts, half, colour, off=0.004, thick=0.005, n=70, nv=13, bone="body", share=None):
    """A strip laid along the skin through places near it, half its half width: colour(a, v) by lengths along it and across.
    Gives where a place of its lower edge lies, and which way the skin looks there."""
    P = spline(pts, n=n); D_ = np.gradient(P, axis=0); D_ /= np.linalg.norm(D_, axis=1, keepdims=True); G, N = np.zeros((n, nv, 3)), np.zeros((n, nv, 3))
    near = lambda p: [np.array(q) for q in tree.find_nearest(Vector(p))[:2]]
    for i in range(n):
        q, w = near(P[i]); x = unit(*np.cross(D_[i], w)); x = x if x[2] < 0 else -x
        for j, v in enumerate(np.linspace(-1, 1, nv)):
            r, w2 = near(q + x * v * half); G[i, j], N[i, j] = r, unit(*(w * 0.6 + w2 * 0.4))
    for _ in range(3):
        G[1:-1] = 0.5 * G[1:-1] + 0.25 * (G[2:] + G[:-2])
    G = G + N * off; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, nv // 2], axis=0), axis=1))]); a, v = np.meshgrid(s, np.linspace(-1, 1, nv) * half, indexing="ij")
    tint(k, name, outward(sheet(lambda p, q: G, n, nv, thick)), np.tile(colour(a.ravel(), v.ravel()), (2, 1)), bone, share=share, surface="cloth")
    return lambda t: (G[int(round(t * (n - 1))), -1], N[int(round(t * (n - 1))), -1])


def tassel(p, n, L, r, colour, bead=WHITE):
    """A bead and a skirt of thread that hangs: gives its shape and colours."""
    A = ell(p + n * r * 0.6, (r * 0.62,) * 3, sub=1); B = outward(tube([p + n * r * 0.7 - (0, 0, L * z) for z in (0.12, 0.3, 0.62, 1.0)], [r * 0.45, r * 0.95, r * 1.15, r * 0.9], seg=7, per=1))
    return m.join([A, B]), np.vstack([np.tile(srgb(bead), (len(A[0]), 1)), np.tile(srgb(colour), (len(B[0]), 1))])


def tassels(k, name, places, L, r, colours, bone="body", bead=WHITE):
    T_ = [tassel(p, n, L, r, colours[i % len(colours)], bead) for i, (p, n) in enumerate(places)]
    tint(k, name, m.join([s for s, _ in T_]), np.vstack([c for _, c in T_]), bone, surface="cloth")


def fringe(k, name, at, a0, a1, b, n, L, r, colours, bone="body", ends=0.0, seed=5):
    """Tufts of thread along a hem."""
    rs = np.random.RandomState(seed); V, Q, C, o = [], [], [], 0
    for i in range(n):
        p, nr = at(a0 + (a1 - a0) * (i + 0.5) / n, b, 0.001); l = L * rs.uniform(0.8, 1.15); w = np.array([rs.uniform(-0.25, 0.25), rs.uniform(-0.25, 0.25), 0]) * l
        v, q = outward(tube([p + (0, 0, 0.004), p + nr * 0.004 - (0, 0, l * 0.4), p + nr * 0.005 + w - (0, 0, l)], [r * 0.55, r * 1.0, r * 0.5], seg=7, per=3)); V.append(v); Q += [[c + o for c in f] for f in q]; o += len(v); C.append(np.tile(srgb(colours[i % len(colours)]), (len(v), 1)))
    tint(k, name, (np.vstack(V), Q), np.vstack(C), bone, surface="cloth")


def hutulet(src, out):
    k = Kit(src, coat="fur"); b = Pony(k, Foal); T, F, S = b.T, b.F, b.S; g = F.g
    b.body(); b.head()
    F.add("muzzle", ell((0, -1.17, -0.82), (0.6, 0.42, 0.46)), MUZZLE); F.add("nosewing", ell((0.28, -1.4, -0.7), (0.24, 0.2, 0.22)), MUZZLE, both=True); F.add("chin", ell((0, -1.0, -1.31), (0.42, 0.44, 0.19), rot=(10, 0, 0)), MUZZLE)
    F.add("gape", ell((0.06, -1.24, -1.08), (0.5, 0.42, 0.15), rot=(8, 0, 0)), MOUTH, carve=True)
    TAIL = [T(0, 0.225, 0.4), T(0.0, 0.285, 0.43), T(0.01, 0.335, 0.385), T(0.02, 0.35, 0.305), T(0.03, 0.346, 0.235), T(0.055, 0.36, 0.185), T(0.1, 0.388, 0.2)]
    TR = [0.03, 0.044, 0.052, 0.05, 0.042, 0.026, 0.006]
    k.add("tail", tube(TAIL, TR, seg=18), MANE, "tail")
    # the mane's own mass, under its locks: a cap over the skull, a crest down the neck
    F.add("cap", ell((0, 0.14, 0.3), (1.02, 1.02, 0.86)), MANE)
    k.add("crest", loft([(T(0, -0.215, 0.56), 0.09, 0.05, 0.05), (T(0, -0.15, 0.525), 0.09, 0.05, 0.055), (T(0, -0.085, 0.46), 0.075, 0.04, 0.05), (T(0, -0.04, 0.425), 0.04, 0.03, 0.03)], (0, 0, 1), side=tuple(T.way(1, 0, 0))), MANE, "body")
    fur = Fur(k, Foal.VOXEL, 4, 9); rs = np.random.RandomState(4)
    F.add("tongue", ell((0.1, -1.1, -1.17), (0.32, 0.36, 0.075), rot=(8, 0, 0)), TONGUE, fuse=False)

    # the forelock: from the crown over the brow to the eyes, one long lock down the far cheek, one flung out
    W = lambda *d: F.way(d)
    for i, (p, d, L, w, fl, sw, bone) in enumerate((
            ((-0.75, -0.1, 0.95), (-0.6, -0.75, -0.6), 1.45, 0.3, 0.2, (0, 0, 0.1), "head"), ((-0.85, -0.2, 0.7), (-0.45, -0.5, -1), 1.9, 0.32, 0.1, (0, 0, 0), "head"), ((-0.9, 0.1, 0.55), (-0.3, -0.25, -1), 2.1, 0.32, 0.08, (0, 0, 0), "head"),
            ((0.8, 0.0, 0.8), (0.35, -0.55, -1), 1.35, 0.27, 0.12, (0, 0, 0), "head"), ((0.95, 0.15, 0.5), (0.2, -0.1, -1), 1.35, 0.27, 0.1, (0, 0, 0), "head"),
            ((-0.5, -0.45, 0.95), (-0.35, -0.8, -1), 1.62, 0.28, 0.08, (0, 0, 0), "head"), ((0.6, -0.3, 0.95), (0.3, -0.8, -1), 1.2, 0.26, 0.12, (0, 0, 0), "head"),
            ((-0.2, -0.45, 1.05), (-0.12, -0.9, -1), 1.5, 0.29, 0.06, (0, 0, 0), "head"), ((0.3, -0.42, 1.04), (0.16, -0.9, -1), 1.42, 0.28, 0.1, (0, 0, 0), "head"), ((0.08, -0.5, 1.05), (0.02, -0.9, -1), 1.68, 0.25, 0.05, (0, 0, 0), "head"))):
        hair(k, fur, f"fore{i}", F.at(p), W(*d), L * g, w * g, bone, flick=fl, sway=sw, lift=0.42 + 0.05 * (i % 3), free=0.3, f=0.4, seg=11, at=0.36)
    # the crown, blown back, and the neck's locks to both sides, the near side's over the shoulder
    for i, (p, d, L, w) in enumerate((((0.0, 0.2, 1.16), (0.25, 0.8, 0.75), 0.85, 0.2), ((0.45, 0.3, 1.02), (0.4, 0.8, 0.5), 0.8, 0.2), ((-0.45, 0.3, 1.02), (-0.4, 0.7, 0.6), 0.75, 0.2), ((0.15, 0.7, 0.86), (0.2, 1, 0.35), 0.95, 0.22), ((-0.2, 0.75, 0.8), (-0.2, 1, 0.3), 0.9, 0.22), ((0.2, -0.1, 1.14), (0.5, 0.35, 1.0), 0.7, 0.15))):
        hair(k, fur, f"crown{i}", F.at(p), W(*d), L * 1.1 * g, w * 1.3 * g, "head", flick=0.02, lift=0.25, free=0.35, f=0.4, at=0.3, much=0.5, shape=(0.4, 1.0, 0.95, 0.6, 0.0))
    for s in (1, -1):
        for i, (p, d, L, w) in enumerate((((0.075, -0.19, 0.55), (0.75, -0.15, -1), 0.2, 0.031), ((0.07, -0.14, 0.53), (0.75, 0.15, -1), 0.21, 0.033), ((0.06, -0.095, 0.48), (0.7, 0.4, -1), 0.18, 0.031), ((0.045, -0.05, 0.445), (0.75, 0.6, -0.8), 0.13, 0.026), ((0.085, -0.2, 0.5), (0.45, -0.3, -1), 0.2, 0.03), ((0.09, -0.165, 0.49), (0.5, 0.05, -1), 0.21, 0.03),
                                          ((0.04, -0.12, 0.53), (0.6, 0.9, -0.1), 0.1, 0.022), ((0.03, -0.08, 0.485), (0.4, 1, 0.0), 0.09, 0.02))):
            hair(k, fur, f"neck{s}{i}", T(p[0] * s, p[1], p[2]), T.way(d[0] * s, d[1], d[2]), L * (1.1 if s < 0 and i in (0, 4) else 1), w, "body", flick=0.14 if i < 6 else 0.02, lift=0.35 + 0.08 * (i % 2), free=0.35 if i < 6 else 0.5, f=0.4, at=0.42, much=0.55)
    # the tail: falls of locks over its core and an end turned up
    tresses(k, T, "tail", TAIL, TR, ((0.02, 0.55, 0, 0.03, 0.3), (0.02, 0.62, 65, 0.032, 0.25), (0.02, 0.6, -65, 0.032, 0.25), (0.05, 0.6, 180, 0.026, 0.1), (0.22, 0.84, 20, 0.032, 0.35), (0.25, 0.9, 85, 0.032, 0.2), (0.25, 0.88, -80, 0.032, 0.25), (0.3, 0.82, 170, 0.03, 0.3), (0.45, 1.0, 40, 0.03, 0.25), (0.45, 1.0, 130, 0.028, 0.1), (0.45, 0.96, -50, 0.03, 0.3), (0.5, 0.95, -140, 0.026, 0.4)), "tail")
    # the ears
    for s in (1, -1):
        b.ear(s, (0.74, 0.14, 0.62), (0.42, 0.12, 1), 0.72, 0.3)
        for j, (p, d) in enumerate((((0.9, 0.0, 0.9), (0.5, -0.4, 0.5)), ((0.98, 0.1, 1.05), (0.8, -0.2, 0.3)))):
            q = np.array([s, 1, 1]); a = F.at(np.array(p) * q); d = F.way(np.array(d) * q); k.add(f"eartuft{s}{j}", lu.lick([a, a + d * 0.012, a + d * 0.022, a + d * 0.034], [0.006, 0.008, 0.006, 0.0008], F.way((0, -1, 0)), 0.4), COATL if j else COAT, f"ear{'RL'[s < 0]}", fuse=False)

    # the coat's fringes: cheeks, breast, belly; the feathers over the hooves
    for s in (1, -1):
        fur.tier(f"cheekf{s}", [F.at((0.86 * s, 0.12, -0.45)), F.at((0.84 * s, -0.25, -0.72)), F.at((0.6 * s, -0.6, -0.9))], F.way((0.12 * s, 0.35, -1)), 5, 0.36 * g, 0.16 * g, COAT, "head", lift=0.003, flick=0.12, wild=0.35, thick=0.003)
    ring = lambda z, y, a, r: [T(r * math.sin(t), y - r * math.cos(t), z) for t in np.radians(np.linspace(-a, a, 9))]
    for i, (z, y, a, r, n, L, c) in enumerate(((0.265, -0.13, 85, 0.12, 8, 0.05, COATD), (0.325, -0.13, 95, 0.125, 8, 0.055, COAT), (0.39, -0.14, 95, 0.12, 8, 0.05, COATL))):
        fur.tier(f"breast{i}", ring(z, y, a, r), (0, 0, -1), n, L, 0.03, c, "body", lift=0.003, flick=0.1, wild=0.4, thick=0.003)
    for s in (1, -1):
        fur.tier(f"belly{s}", [T(0.1 * s, y, 0.205) for y in (-0.07, 0.02, 0.11)], T.way(0.1 * s, 0.25, -1), 6, 0.034, 0.01, COATD, "body", lift=0.001, flick=0.3, wild=0.4, thick=0.003)
    circle = lambda q, z, r: [q + np.array([math.sin(t) * r, math.cos(t) * r * 1.04, z - q[2]]) for t in np.linspace(0.0, 2 * math.pi, 13)]
    for nm, (q, bone, s) in b.feet.items():
        fur.tier(f"knee{nm}", circle(q + (0, 0.004, 0), 0.172, 0.054), (0, 0, -1), 8, 0.036, 0.024, COATD if nm[:4] == "hind" else COAT, bone, lift=0.0008, flick=0.05, wild=0.5, thick=0.0026)
        fur.tier(f"feather{nm}", circle(q, 0.1, 0.05), (0, 0, -1), 9, 0.05, 0.022, LEG, bone, lift=0.0012, flick=0.32, wild=0.4, thick=0.003)

    # the blanket and its fringe
    wide, long, cell = 0.172, 0.212, 0.0086
    at = drape(k, T, fur.tree, "blanket", -0.055, 0.117, 0.31, long, lambda a, c: woven(a, c, wide, long, cell), off=0.009, lead=lambda t: -0.02 * t, nu=38, nv=91)
    for s in (1, -1):
        fringe(k, f"fringe{s}", at, 0.02, 0.98, s * 0.985, 13, 0.034, 0.0058, (RED, FRINGE, RED, WHITE), seed=5 + s)

    # the face's lines
    for s in (1, -1):
        for nm, L, r, c in (("nostril", ((0.2, -0.66), (0.32, -0.6), (0.42, -0.68), (0.38, -0.78)), 0.06, NOSTRIL), ("smile", ((0.34, -1.04), (0.46, -1.0), (0.55, -0.92), (0.59, -0.82)), 0.036, NOSTRIL)):
            P = []
            for x, z in spline([(p, q, 0) for p, q in L], n=13)[:, :2]:
                h = fur.tree.ray_cast(Vector(F.at((x * s, -2.4, z))), Vector(F.way((0, 1, 0))))
                if h[0] is not None:
                    P.append(np.array(h[0]) + np.array(h[1]) * 0.004 * g)
            k.add(f"{nm}{s}", tube(P, np.sin(np.linspace(0.3, math.pi - 0.3, len(P))) ** 0.6 * r * g, seg=7, per=1), c, "head", fuse=False)

    def skin(P, C):
        q, t = F.back(P), T.back(P); x, y, z = np.abs(t[:, 0]), t[:, 1], t[:, 2]; A = np.array(C)
        dark = (np.abs(A - srgb(MANE)).max(1) < 0.02) | (np.abs(A - srgb(MOUTH)).max(1) < 0.01); hd = inside(np.linalg.norm(q - (0, -0.4, -0.3), axis=1) - 1.45, 0.05); body = (1 - hd) * ~dark; keep = A.copy()
        A = np.tile(srgb(COAT), (len(P), 1))
        A = mix(A, COATD, body * 0.75 * smoothstep(0.27, 0.2, z) * smoothstep(0.125, 0.09, x)); A = mix(A, COATL, body * 0.5 * smoothstep(0.36, 0.42, z) * smoothstep(0.06, 0.1, x))
        A = mix(A, DUN, body * inside(x - 0.016, 0.008) * smoothstep(0.4, 0.42, z))                                                                     # the dorsal stripe
        A = mix(A, DUN, 0.8 * body * inside(np.abs(y + 0.105 - 0.15 * (z - 0.35)) - 0.012, 0.007) * smoothstep(0.29, 0.33, z))                               # the shoulder's
        A = mix(A, LEG, body * smoothstep(0.136, 0.126, z + 0.006 * np.sin(np.arctan2(t[:, 0], y) * 40)))
        A = mix(A, MUZZLE, hd * smoothstep(-0.78, -0.86, q[:, 1] + 0.12 * np.abs(q[:, 0])) * smoothstep(-0.2, -0.5, q[:, 2])); A = mix(A, MUZZLED, hd * 0.6 * smoothstep(-1.1, -1.35, q[:, 2]))
        A = mix(A, COATL, hd * 0.75 * inside(np.linalg.norm((q - (0.8, -0.68, -0.34)) / (0.3, 0.3, 0.1), axis=1) - 1, 0.4)); A = mix(A, COATL, hd * 0.75 * inside(np.linalg.norm((q - (-0.8, -0.68, -0.34)) / (0.3, 0.3, 0.1), axis=1) - 1, 0.4))
        return np.where(dark[:, None], keep, A)
    build(k, skin, voxel=Foal.VOXEL, smooth=4, band=0.006, wband=0.03)
    K_, W_ = srgb(EYE), srgb(GLINT)
    def look(u, v):
        c = np.tile(K_, (len(u), 1)); c = mix(c, "#4A2A20", 0.85 * smoothstep(-0.35, -0.85, v)); c[np.hypot((u + 0.12) / 0.3, (v - 0.42) / 0.3) < 1] = W_; c[np.hypot((u - 0.3) / 0.14, (v + 0.32) / 0.14) < 1] = W_
        return c
    lu.eyes(k, F, (0.74, -0.6, -0.06), (0.8, -0.62, 0.08), (0.16, 0.235), sibling("iepurel").ROUND, look, COAT, EYE, rim="#2E1812", rimwide=1.2, line=0.2, lift=0.0045, shut=1.1)
    k.export(out)


if __name__ == "__main__":
    hutulet(*args())
