# Stindrac (Carpathia No. 10242, the war banner: Steel / Sound) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stindrac.py -- <the export's Stindrac.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10242-Stindrac.jpg) and its brief (CP-dex-6, "242"): the Dacian
# draco come alive, a wolf's head on a serpent's body that the wind sounds through. A head carved in bronzed wood with
# its jaws wide, a spiral cut on its cheek, riveted brows, a crest, ears and jowls like blades and two grey horns; a neck
# of pointed plates in front, of scales at its sides, of spurs down its back, in an ornate collar; then a body of woven
# cloth, crimson between gold and green, a gold serpent running along it, that hangs in a deep fold, rises over a hump and
# falls to its end through four carved rings, and streams out there in torn ribbons and tassels. The rings of sound out of
# its jaws are a drawn effect and are left out.
# The tale form (stindractale.py) reads BRONZE, H, at, BONES and ribbon of this script: they stay.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler
from sculptkit import (Kit, ell, boxy, tube, sheet, torus, lathe, scroll, outward, srgb, inside, unit, spline, sibling, args)

z_ = sibling("solzmeu")
Bird, ramp, lick, steady, lay_eyes = z_.Bird, z_.ramp, z_.lick, z_.steady, z_.lay_eyes

BRONZE, WOODDK, WOODLT, CARVED = "#7A5B41", "#402C20", "#AB8558", "#5C4130"
HORN, HORNDK = "#85776E", "#4E4340"
CRIMSON, WINE, INNER = "#A2323C", "#7A242E", "#4A1A22"
GOLD, GOLDDK, GREEN = "#D2A344", "#8F6A2C", "#6B7F42"
MAW, TONGUE, FANG, INK = "#4A1C20", "#B0645E", "#EADFC6", "#1E140F"
EYE = "#FFF9D8"

CAM = np.array([0.52, -0.85, 0]) / math.hypot(0.52, 0.85)
SEEN = lambda r, z, e: np.array((0.853 * r + 0.52 * e, 0.522 * r - 0.85 * e, z))      # a place as the front camera has it: to its right, up, toward it

# ==== the line it lies along, from the cloth's open end to the head's joint ==================================================
P = np.array([SEEN(*p) for p in ((0.185, 0.285, -0.285), (0.158, 0.375, -0.30), (0.175, 0.48, -0.305), (0.235, 0.585, -0.295), (0.303, 0.685, -0.27), (0.333, 0.79, -0.235), (0.297, 0.885, -0.20), (0.213, 0.922, -0.16),
                                 (0.13, 0.872, -0.12), (0.078, 0.765, -0.085), (0.035, 0.645, -0.045), (-0.02, 0.515, 0.0), (-0.1, 0.45, 0.035), (-0.172, 0.485, 0.06), (-0.176, 0.572, 0.075), (-0.152, 0.675, 0.09), (-0.115, 0.775, 0.1), (-0.085, 0.872, 0.105))])
R = np.array([0.07, 0.068, 0.066, 0.07, 0.071, 0.073, 0.074, 0.075, 0.075, 0.074, 0.075, 0.08, 0.084, 0.086, 0.082, 0.086, 0.076, 0.066])
BONES = ["tail", "body", "seg1", "seg2", "seg2", "seg3", "seg3", "seg3", "seg3", "seg4", "seg4", "seg4", "seg5", "seg5", "seg5", "seg5", "head"]
COLLAR, RINGS = 14.05, (1.75, 4.15, 7.25, 10.0)
N_ = 40                                                                                    # stations of the line to each point
FC = spline(P, per=N_); FS = np.linspace(0, len(P) - 1, len(FC))
FT = np.gradient(FC, axis=0); FT /= np.linalg.norm(FT, axis=1, keepdims=True)
FN = CAM - FT * (FT @ CAM)[:, None]; FN /= np.linalg.norm(FN, axis=1, keepdims=True)       # the way its picture side looks
FB = np.cross(FT, FN)
CUM = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(FC, axis=0), axis=1))])


def at(s):
    """The line's place, its way, the way of its picture side, the way across and its radius."""
    i = int(np.clip(round(s * N_), 0, len(FC) - 1))
    return FC[i], FT[i], FN[i], FB[i], float(np.interp(s, np.arange(len(P)), R))


def width(s):
    """The cloth's half width: drawn in at each ring, full between them."""
    r = float(np.interp(s, np.arange(len(P)), R))
    for q in (*RINGS, COLLAR):
        r *= 1 - 0.13 * math.exp(-((s - q) / 0.3) ** 2) + 0.05 * math.exp(-((abs(s - q) - 0.85) / 0.4) ** 2)
    return r


def cloth(s, a, lift=0.0):
    """The cloth's surface at s along it, a degrees from the middle of its picture side (90: across): an oval in soft pleats,
    with one deep fold along its inner side."""
    a = (a + 180) % 360 - 180; c, t, n, b, _ = at(s); w = width(s); th = math.radians(a)
    q = a if abs(a) <= 90 else math.copysign(180 - abs(a), a)                              # the same on its back
    f = 1 + 0.035 * math.sin(math.radians(q * 4.2 + 60 * s)) * (abs(q) < 88) - 0.34 * math.exp(-((q - 56) / 11) ** 2)
    return c + (n * math.cos(th) * 0.74 - b * math.sin(th)) * (w * f + lift)


HJ = SEEN(-0.14, 0.94, 0.135)                                                              # before and over the joint, (0, -0.16, 0.851)
HS = 1.17                                                                                  # the head's size over what is written
HROT = np.array(Euler((math.radians(-13), 0, math.radians(-36)), "XYZ").to_matrix())       # pitched up, turned to -X


def H(p):
    """The head is laid out level and facing -Y about its joint, then pitched up and turned toward -X."""
    return HJ + HS * (np.asarray(p, float) @ HROT.T)


# ==== what the kit has not ===================================================================================================
class Banner(Bird):
    """A bird's kit (a colour to each point) whose loose pieces may bend with the line: way gives each point its s."""

    def add(self, name, shape, colour, bone, tint=None, way=None, **kw):
        super().add(name, shape, colour, bone, tint=tint, **kw)
        if way is not None:
            self.k.parts[-1]["way"] = np.asarray(way, float)

    def build(self, voxel=0.0085, **kw):
        k = self.k; parts = [p for p in k.parts if not p["fuse"] and not p["carve"]]
        ob = super().build(voxel=voxel, **kw)
        j = len(k.surfaces[kw.get("name") or k.name][0])
        for p in parts:
            if "way" in p:
                s = np.clip(p["way"] - 0.5, 0, len(BONES) - 1); i = s.astype(int); f = s - i
                f = f * f * (3 - 2 * f)
                for g in ob.vertex_groups:
                    g.remove(list(range(j, j + len(s))))
                for v in range(len(s)):
                    for bone, w in ((BONES[i[v]], 1 - f[v]), (BONES[min(i[v] + 1, len(BONES) - 1)], f[v])):
                        if w > 1e-4:
                            g = ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone); g.add([j + v], float(w), "ADD")
            j += len(p["V"])
        return ob


def loft(G, close=True):
    """A closed skin over rows of points (rows x columns x 3), each row a ring; its two ends are filled flat."""
    G = np.array(G); m, n = G.shape[:2]; V = G.reshape(-1, 3)
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]
    for i, turn in ((0, -1), (m - 1, 1)):
        r = [i * n + j for j in range(n)][::turn]; a, b = 0, n - 1
        while b - a > 2:
            F.append([r[a], r[a + 1], r[b - 1], r[b]]); a, b = a + 1, b - 1
        if b - a == 2:
            F.append([r[a], r[a + 1], r[b]])
    return outward((V, F))


# ==== the cloth ==============================================================================================================
WEAVE = [(-90, GOLD), (-82, GOLD), (-80.5, CRIMSON), (-64, CRIMSON), (-47, CRIMSON), (-30, CRIMSON), (-14, CRIMSON), (2, CRIMSON), (3.5, GOLD), (8, GOLD), (9.5, GREEN), (18.5, GREEN), (27.5, GREEN), (29, GOLD), (34, GOLD), (35.5, WINE), (46, INNER), (56, INNER), (66, INNER), (78, WINE)]


def add_cloth(b):
    cols = [(a, c) for a, c in WEAVE] + [(180 - a, c) for a, c in WEAVE[::-1]][:-1]
    cols = [(a, c) for a, c in cols]
    A = [a for a, _ in cols]; C = np.array([srgb(c) for _, c in cols]); n = len(A)
    S = np.linspace(-0.02, COLLAR, 92); rows, tint, way = [], [], []
    rag = np.abs(((np.arange(n) * 0.37) % 1) * 2 - 1)
    c0, t0 = at(0)[:2]
    wide = lambda a, u: c0 + (cloth(0, a) - c0) * (1 + 0.34 * u) - t0 * u * 0.085
    inner = [np.array([c0 + (wide(a, 0.55) - c0) * 0.2 + t0 * 0.05 for a in A]), np.array([c0 + (wide(a, 0.5) - c0) * 0.85 for a in A])]      # a hollow at its end
    rows += inner; tint += [np.tile(srgb(INNER), (n, 1))] * 2; way += [np.zeros(n)] * 2
    for u in (1.0, 0.5):
        rows.append(np.array([wide(a, u * (0.45 + 0.75 * r)) for a, r in zip(A, rag)])); tint.append(C if u < 1 else C * 0.6 + srgb(GOLD) * 0.4); way.append(np.zeros(n))
    for s in S:
        sh = 0.5 + 0.5 * math.sin(s * 2.1)                                                  # a shade that comes and goes along the folds
        rows.append(np.array([cloth(max(s, 0), a) for a in A])); tint.append(C * (0.86 + 0.14 * sh)); way.append(np.full(n, s))
    b.add("cloth", loft(rows), None, "seg3", tint=np.vstack(tint), way=np.concatenate(way), fuse=False, surface="cloth")

    def band(name, S, mid, half, lift, colours, back):
        """An embroidered band on the cloth: mid and half (degrees) at each s."""
        rows, tint, way = [], [], []
        for i, s in enumerate(S):
            q = [mid[i] + half[i] * u for u in (-1, -0.8, 0, 0.8, 1)]
            rows.append([cloth(s, a if not back else 180 - a, l) for a, l in zip(q, (-0.004, lift, lift * 1.5, lift, -0.004))])
            tint.append([srgb(c) for c in colours(i)]); way.append([s] * 5)
        b.add(name, loft(np.array(rows)), None, "seg3", tint=np.array(tint).reshape(-1, 3), way=np.array(way).ravel(), fuse=False, surface="cloth")
    for back in (False, True):
        tag = "b" if back else "a"
        # the green's zigzag
        S = np.linspace(0.12, 13.7, 104)
        band("zigzag" + tag, S, 18.5 + 5.2 * np.where(np.arange(104) % 2, 1, -1), np.full(104, 2.6), 0.0022, lambda i: [GOLD] * 5, back)
        # the gold serpent, a scale to every other row, its head toward the collar
        for w, (s0, s1) in enumerate(((0.35, 6.75), (7.75, 13.2))):
            S = np.linspace(s0, s1, 78); t = np.linspace(0, 1, 78)
            half = np.interp(t, [0, 0.1, 0.8, 0.88, 0.94, 1], [0.5, 8, 15, 10, 17, 4])
            band(f"serpent{tag}{w}", S, -40 + 17 * np.sin(t * 16.5 + w), half, 0.0032, lambda i: [GOLDDK, GOLD, GOLDDK if i % 3 == 0 and i < 70 else GOLD, GOLD, GOLDDK], back)


def hoop(b, name, s, wide, high, bone, point=0.0, step=48):
    """A carved ring round the cloth: two raised lips and a cut pattern between; point: how far its front hangs in a tongue."""
    c, t, n, bb, _ = at(s); w = width(s) * 1.02
    prof = [(-1, -0.006), (-1.06, 0.006), (-1, high), (-0.72, high), (-0.62, high * 0.55), (0.0, high * 0.62), (0.62, high * 0.55), (0.72, high), (1, high), (1.06, 0.006), (1, -0.006)]
    rows, tint = [], []
    for j in range(step):
        th = 2 * math.pi * j / step; d = n * math.cos(th) * 0.86 - bb * math.sin(th)
        drop = point * max(0.0, 1 - abs((math.degrees(th) + 180) % 360 - 180) / 58)
        rows.append([c + d * (w * 1.02 + h) + t * (wide / 2 * x - drop * (0.5 - 0.5 * x)) for x, h in prof])
        cut = CARVED if j % 4 < 2 else WOODLT
        tint.append([srgb(q) for q in (WOODDK, WOODDK, WOODLT, BRONZE, WOODDK, cut, WOODDK, BRONZE, WOODLT, WOODDK, WOODDK)])
    G, m = np.array(rows), len(prof)
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) % step * m + (j + 1) % m, (i + 1) % step * m + j] for i in range(step) for j in range(m)]
    b.add(name, outward((G.reshape(-1, 3), F)), None, bone, tint=np.array(tint).reshape(-1, 3), fuse=False, surface="metal")


def add_rings(b):
    for i, s in enumerate(RINGS):
        hoop(b, f"ring{i}", s, 0.05, 0.0165, BONES[int(s)])
    hoop(b, "collar", COLLAR, 0.066, 0.021, "seg5", point=0.05, step=56)
    c, t, n, bb, r = at(COLLAR)
    for i, d in enumerate((SEEN(0.8, 0.05, 0.6), SEEN(0.35, 0, -0.93))):                    # a boss with a spiral, on each side one
        d = unit(*(d - t * (d @ t))); w = width(COLLAR)
        q = c + (n * (n @ d) * 0.88 + bb * (bb @ d)) * (w * 1.02 + 0.014)
        b.k.add(f"boss{i}", lathe(q, d, [(0, -0.01), (0.043, -0.01), (0.043, 0.012), (0.036, 0.018), (0.034, 0.011), (0, 0.013)], seg=22), BRONZE, "seg5", fuse=False, surface="metal")
        b.k.add(f"bosscurl{i}", outward(scroll(q + d * 0.014, d, (0, 0, 1), 0.004, 0.029, 1.9, 0.0042)), WOODLT, "seg5", fuse=False, surface="metal")
    # the cords that hang from the collar, a gold drop to each
    for i, path in enumerate((((-0.252, 0.535, 0.09), (-0.285, 0.47, 0.11), (-0.278, 0.405, 0.115)), ((-0.1, 0.535, 0.145), (-0.092, 0.48, 0.16), (-0.106, 0.42, 0.158)))):
        p = [SEEN(*q) for q in path]
        b.k.add(f"cord{i}", outward(tube(p, [0.0085, 0.0085, 0.0085], seg=8, per=4)), CRIMSON, "seg5", fuse=False)
        b.k.add(f"drop{i}", lathe(p[-1] + (0, 0, 0.008), (0, 0, -1), [(0, 0), (0.012, 0.004), (0.0165, 0.02), (0.012, 0.036), (0, 0.05)], seg=12), GOLD, "seg5", fuse=False, surface="metal")


# ==== the ribbons ============================================================================================================
def streamer(b, name, path, w, bone, colour=CRIMSON, edge=GOLD, torn=2, turn=(0.0, 0.6), root=0.55, seed=0):
    """A torn strip of the cloth that flies along a path: its broad side to the picture, rolled as it goes, its end in rags."""
    rs = np.random.RandomState(seed); m = 28
    L = spline([SEEN(*q) for q in path], n=m); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = (-1, -0.8, -0.72, 0, 0.72, 0.8, 1); rows, tint = [], []
    t = np.linspace(0, 1, m); nick = 1 - 0.32 * (rs.rand(m, 2) > 0.9) * (t > 0.4)[:, None] * (torn > 2)
    for i in range(m):
        n = CAM - T[i] * (CAM @ T[i]); n = unit(*n); s = np.cross(T[i], n)
        a = turn[0] + turn[1] * math.sin(t[i] * 5.2 + seed)
        side, up = s * math.cos(a) + n * math.sin(a), n * math.cos(a) - s * math.sin(a)
        half = w * np.interp(t[i], [0, 0.18, 0.6, 0.9, 1], [root, 1, 0.95, 0.72, 0.6]) * 1.15
        rag = lambda u: T[i] * ((0.06 * abs(u) + 0.02 * u - 0.02) * (w / 0.03) if i == m - 1 else 0)      # a swallow's tail
        cut = lambda u: nick[i, int(u > 0)] if abs(u) > 0.5 and i < m - 3 else 1
        bow = lambda u: up * half * 0.28 * (1 - u * u) * math.sin(t[i] * 7 + seed)
        rows.append([L[i] + side * u * half * cut(u) + bow(u) + up * 0.0045 + rag(u) for u in U] + [L[i] + side * u * half * cut(u) + bow(u) - up * 0.0045 + rag(u) for u in U[::-1]])
        dim = 0.78 + 0.22 * math.cos(t[i] * 7 + seed)
        body = srgb(colour) * dim
        line = [srgb(edge), srgb(edge), body, body, body, srgb(edge), srgb(edge)]
        tint.append(line + [srgb(edge), srgb(edge), body * 0.75, body * 0.75, body * 0.75, srgb(edge), srgb(edge)])
    b.add(name, loft(np.array(rows)), None, bone, tint=np.array(tint).reshape(-1, 3), fuse=False, surface="cloth")


def tassel(b, name, path, tip, colour, bone):
    """A cord with a gold knot and a brush of thread that flies toward tip."""
    p = [SEEN(*q) for q in path]; e = p[-1]; d = SEEN(*tip) - e; L = np.linalg.norm(d); d /= L
    b.k.add(name + "cord", outward(tube(p, [0.007] * len(p), seg=7, per=4)), CRIMSON, bone, fuse=False)
    b.k.add(name + "knot", lathe(e - d * 0.012, d, [(0, 0), (0.012, 0.003), (0.0155, 0.012), (0.009, 0.022), (0.0135, 0.028), (0.012, 0.036), (0, 0.038)], seg=11), GOLD, bone, fuse=False, surface="metal")
    x = unit(*np.cross(d, CAM)); y = np.cross(d, x); n = 14; rows, tint = [], []
    for t, r, c in ((0.12, 0.009, 0.6), (0.3, 0.02, 0.9), (0.62, 0.03, 1.0), (1.0, 0.036, 0.85)):
        rows.append([e + d * L * (t + (0.0 if t < 1 else 0.16 * (j % 2) - 0.05)) + (x * math.cos(a) + y * math.sin(a) * 0.7) * r * (1.12 if j % 2 else 0.8) + np.array((0, 0, -0.012)) * t * t for j, a in enumerate(np.linspace(0, 2 * math.pi, n, endpoint=False))])
        tint += [srgb(colour) * c * (1.0 if j % 2 else 0.62) for j in range(n)]
    b.add(name + "brush", loft(np.array(rows)), None, bone, tint=np.array(tint), fuse=False, surface="cloth")


def add_ribbons(b):
    fan = [("torn", ((0.15, 0.31, -0.24), (0.165, 0.265, -0.235), (0.215, 0.19, -0.23)), 0.032, CRIMSON, GOLD, 2),
           ("broad", ((0.2, 0.3, -0.27), (0.27, 0.25, -0.23), (0.37, 0.262, -0.2), (0.44, 0.325, -0.19), (0.485, 0.42, -0.2)), 0.045, CRIMSON, GOLD, 3),
           ("long", ((0.2, 0.28, -0.3), (0.29, 0.225, -0.33), (0.41, 0.232, -0.36), (0.5, 0.315, -0.37), (0.585, 0.41, -0.36)), 0.03, CRIMSON, WINE, 2),
           ("gold", ((0.21, 0.28, -0.29), (0.34, 0.285, -0.3), (0.47, 0.262, -0.28), (0.56, 0.3, -0.27), (0.62, 0.385, -0.28)), 0.022, GOLD, GOLDDK, 2),
           ("low", ((0.19, 0.28, -0.26), (0.27, 0.215, -0.22), (0.37, 0.162, -0.2), (0.475, 0.182, -0.21), (0.585, 0.24, -0.23)), 0.027, WINE, CRIMSON, 2)]
    for i, (nm, path, w, c, e, torn) in enumerate(fan):
        streamer(b, "fan" + nm, path, w, "tail", c, e, torn, seed=i * 3 + 1)
    tassel(b, "tasa", ((0.2, 0.32, -0.25), (0.24, 0.31, -0.23), (0.285, 0.33, -0.22)), (0.365, 0.385, -0.215), CRIMSON, "tail")
    tassel(b, "tasb", ((0.22, 0.28, -0.24), (0.29, 0.222, -0.2), (0.345, 0.212, -0.18)), (0.43, 0.202, -0.17), GOLD, "tail")
    tassel(b, "tasc", ((0.19, 0.27, -0.24), (0.215, 0.215, -0.21), (0.26, 0.18, -0.2)), (0.335, 0.13, -0.19), CRIMSON, "tail")
    # the second fall of cloth, out of the hump's hollow, down behind and up again into rags
    streamer(b, "fall", ((0.322, 0.755, -0.255), (0.272, 0.63, -0.355), (0.278, 0.525, -0.39), (0.325, 0.46, -0.4), (0.385, 0.462, -0.4), (0.425, 0.525, -0.39), (0.455, 0.615, -0.38)), 0.045, "seg2", CRIMSON, GOLD, 3, turn=(0.0, 0.45), root=0.9, seed=5)
    for i, (nm, path, w, c, e) in enumerate((("a", ((0.44, 0.56, -0.38), (0.47, 0.655, -0.37), (0.545, 0.675, -0.36), (0.625, 0.71, -0.35)), 0.03, CRIMSON, GOLD), ("b", ((0.44, 0.57, -0.38), (0.485, 0.625, -0.34), (0.55, 0.6, -0.33), (0.625, 0.605, -0.33)), 0.0165, CRIMSON, WINE),
                                             ("c", ((0.43, 0.54, -0.38), (0.48, 0.585, -0.35), (0.53, 0.545, -0.33), (0.6, 0.53, -0.33)), 0.0165, CRIMSON, WINE))):
        streamer(b, "rag" + nm, path, w, "seg2", c, e, 2, seed=i + 8)


# ==== the neck ===============================================================================================================
def shield(b, name, s, phi, half, down, point, lift, bone, tones=(WOODDK, BRONZE, WOODLT), cols=9, flat=1.0):
    """A carved plate on the neck that hangs from s: phi degrees round from its throat, half its half width, down its
    length, point how much further its middle reaches, lift how far its edge stands off."""
    c, t, _, _, _ = at(s); f = THROAT - t * (THROAT @ t); f = unit(*f); x = np.cross(t, f)
    rows, tint = [], []
    for g, l, c_ in ((0, -0.5, 0), (0.12, 0.12, 0), (0.45, 0.3, 1), (0.74, 0.5, 1), (0.8, 1.0, 2), (0.96, 1.0, 2), (1.0, 0.75, 0), (0.97, -0.3, 0)):
        row = []
        for w in np.linspace(-1, 1, cols):
            L = (down + point * (1 - abs(w)) ** 1.0) * g; q = s - L / STEP
            cc, tt, _, _, rr = at(q); th = math.radians(phi + half * w)
            row.append(cc + (f * math.cos(th) + x * math.sin(th)) * (rr + lift * l * (0.25 + 0.75 * math.cos(w * 1.45)) + 0.002 - 0.005 * (abs(w) == 1)))
        rows.append(row); tint += [srgb(tones[c_])] * cols
    G = np.array(rows); m, n = G.shape[:2]
    F = [[i * n + j, i * n + j + 1, (i + 1) % m * n + j + 1, (i + 1) % m * n + j] for i in range(m) for j in range(n - 1)]
    for j, turn in ((0, 1), (n - 1, -1)):
        r = [i * n + j for i in range(m)][::turn]; F += [[r[0], r[1], r[6], r[7]], [r[1], r[2], r[5], r[6]], [r[2], r[3], r[4], r[5]]]
    b.add(name, outward((G.reshape(-1, 3), F)), None, bone, tint=np.array(tint), fuse=False, surface="metal")
    return G


STEP = float((CUM[-1] - CUM[int(14 * N_)]) / 3)                                             # one point of the neck's line, in the model's measure
THROAT = SEEN(-1, 0, 0.35)


def rivet(b, name, p, d, bone, r=0.0075):
    b.k.add(name, lathe(np.array(p) - np.array(d) * 0.004, d, [(0, 0), (r, 0.001), (r * 0.95, 0.006), (r * 0.5, 0.0095), (0, 0.0105)], seg=8), WOODLT, bone, fuse=False, surface="metal")


def add_neck(b):
    k = b.k
    S = np.linspace(13.95, 17, 12)
    k.add("neck", tube([at(s)[0] for s in S[:9]], [at(s)[4] * 0.985 for s in S[:9]], seg=20, per=3), BRONZE, "seg5", surface="metal")
    k.add("nape", tube([at(s)[0] for s in S[7:]], [at(s)[4] * 0.985 for s in S[7:]], seg=20, per=3), BRONZE, "head", surface="metal")
    where = lambda s: "head" if s > 16.45 else "seg5"
    for i, s in enumerate(np.linspace(17.0, 14.75, 6)):                                     # the throat's pointed plates
        G = shield(b, f"throat{i}", s, 0, 74, 0.04, 0.036, 0.011, where(s))
        for j, u in enumerate((1, 7)):
            p = G[3][u]; d = unit(*(p - at(s - 0.35)[0])); rivet(b, f"throatrivet{i}{j}", p + d * 0.002, d, where(s))
    for i, s in enumerate(np.linspace(17.05, 14.75, 7)):                                    # the scales at its sides
        for j, a in enumerate((86, 108, 130)):
            for g in (1, -1):
                q = s - 0.17 * (j % 2)
                if q > 14.5:
                    shield(b, f"scale{i}{j}{g}", q, a * g, 14, 0.022, 0.018, 0.009, where(q), tones=(WOODDK, "#866547", "#9C7850"), cols=5)
    for i, s in enumerate(np.linspace(17.15, 14.7, 6)):                                     # the spurs down its back
        shield(b, f"spur{i}", s, 180, 42, 0.03, 0.055, 0.044, where(s), tones=(WOODDK, "#70503A", WOODLT))


# ==== the head ===============================================================================================================
def add_head(b):
    k = b.k; way = lambda d: unit(*(np.asarray(d, float) @ HROT.T)); put = lambda s: (H(s[0]), s[1])
    st = dict(fuse=False, surface="metal")
    m = lambda pts, s: [np.array(p, float) * (s, 1, 1) for p in pts]
    def taper(V):
        V = boxy(2.7)(V); t = np.clip(-V[:, 1], -1, 1); V[:, 0] *= 0.88 - 0.14 * t; V[:, 2] *= 0.95 - 0.06 * t
        return V
    k.add("skull", put(ell((0, -0.03, 0.05), (0.071, 0.085, 0.058), deform=boxy(2.3))), BRONZE, "head", surface="metal")
    k.add("snout", put(ell((0, -0.155, 0.056), (0.049, 0.1, 0.034), rot=(-3, 0, 0), deform=taper)), BRONZE, "head", surface="metal")
    k.add("nosepad", put(ell((0, -0.238, 0.078), (0.035, 0.026, 0.026))), CARVED, "head", surface="metal")
    k.add("jaw", put(tube([(0, -0.005, -0.07), (0, -0.07, -0.108), (0, -0.14, -0.143), (0, -0.19, -0.158)], [0.034, 0.026, 0.023, 0.02])), BRONZE, "head", surface="metal")
    for s in (1, -1):
        k.add(f"cheek{s}", put(ell((0.046 * s, 0.0, -0.02), (0.026, 0.05, 0.06), rot=(-14, 0, 0))), BRONZE, "head", surface="metal")
        k.add(f"jawside{s}", put(tube(m([(0.043, 0.0, -0.066), (0.041, -0.07, -0.1), (0.033, -0.14, -0.134), (0.018, -0.19, -0.15)], s), [0.022, 0.018, 0.016, 0.015])), BRONZE, "head", surface="metal")
        # the lip that runs from the nose back round the corner of the mouth
        V, F = lick(m([(0.018, -0.245, 0.04), (0.042, -0.21, 0.034), (0.052, -0.14, 0.026), (0.061, -0.07, 0.008), (0.066, -0.03, -0.036), (0.056, -0.045, -0.085)], s), [0.008, 0.012, 0.0125, 0.0125, 0.0115, 0.006], (0, 0, 1), 0.9)
        k.add(f"lip{s}", put((V, F)), WOODLT, "head", **st)
        # folds of the snarl over its snout
        for i, y in enumerate((-0.112, -0.138, -0.164)):
            V, F = lick(m([(0.004, y - 0.014, 0.092 - 0.002 * i), (0.026, y, 0.087 - 0.002 * i), (0.047, y + 0.012, 0.062 - 0.002 * i)], s), [0.004, 0.0085, 0.002], (0, 1, 0), 0.9)
            k.add(f"snarl{s}{i}", put((V, F)), BRONZE, "head", **st)
        k.add(f"nostril{s}", put(outward(tube(m([(0.014, -0.262, 0.074), (0.023, -0.254, 0.081), (0.031, -0.238, 0.079)], s), [0.0035, 0.0062, 0.002], seg=8, per=3))), INK, "head", **st)
        # riveted plates over and under the eye
        over = m([(0.026, -0.142, 0.088), (0.05, -0.112, 0.102), (0.071, -0.07, 0.106), (0.083, -0.02, 0.096), (0.094, 0.035, 0.108)], s)
        V, F = lick(over, [0.008, 0.0165, 0.021, 0.018, 0.0015], (1.0 * s, 0, 0.45), 0.55)
        k.add(f"brow{s}", put((V, F)), WOODLT, "head", **st)
        under = m([(0.047, -0.118, 0.052), (0.063, -0.09, 0.036), (0.073, -0.05, 0.034), (0.079, -0.01, 0.052), (0.083, 0.022, 0.074)], s)
        V, F = lick(under, [0.004, 0.0125, 0.0145, 0.0125, 0.0015], (1.0 * s, 0, -0.1), 0.6)
        k.add(f"undereye{s}", put((V, F)), CARVED, "head", **st)
        for i, (p, d) in enumerate((((0.063, -0.103, 0.109), (0.75, -0.35, 0.5)), ((0.084, -0.052, 0.107), (0.9, 0, 0.4)), ((0.092, -0.008, 0.1), (0.95, 0.1, 0.3)), ((0.074, -0.075, 0.034), (0.95, -0.2, -0.1)), ((0.082, -0.03, 0.038), (1, 0, -0.1)))):
            rivet(b, f"browrivet{s}{i}", H(np.array(p) * (s, 1, 1)), way(np.array(d) * (s, 1, 1)), "head", r=0.0062)
        # the disc on its cheek, a spiral cut on it
        q, d = np.array((0.066 * s, 0.008, -0.03)), unit(0.97 * s, -0.1, -0.05)
        k.add(f"disc{s}", put(lathe(q, d, [(0, -0.02), (0.05, -0.02), (0.05, 0.006), (0.044, 0.012), (0.041, 0.006), (0, 0.009)], seg=26)), BRONZE, "head", **st)
        k.add(f"spiral{s}", put(outward(scroll(q + d * 0.009, d, (0, 0, 1), 0.003, 0.034, 2.2, 0.0045, hand=s))), WOODLT, "head", **st)
        # an ear like a leaf, its hollow dark, and the two blades of its jowl
        def leafy(name, pts, r, f, colour, hollow, ax):
            V, F = lick(m(pts, s), r, np.array(ax, float) * (s, 1, 1), f); k.add(name, put((V, F)), colour, "head", **st)
            o = np.array(ax, float) * (s, 1, 1); o /= np.linalg.norm(o); P_ = [np.array(p) * 1.0 for p in m(pts, s)]; cc = P_[0] * 0.25 + P_[1] * 0.75
            V, F = lick([cc + o * r[1] * f * 0.55, P_[2] + o * r[2] * f * 0.6, P_[2] * 0.35 + P_[3] * 0.65 + o * r[3] * f * 0.55], [r[1] * 0.45, r[2] * 0.58, 0.0012], o, 0.75); k.add(name + "in", put((V, F)), hollow, "head", **st)
        leafy(f"ear{s}", [(0.064, 0.02, 0.05), (0.086, 0.06, 0.054), (0.104, 0.105, 0.068), (0.114, 0.15, 0.094)], [0.018, 0.029, 0.024, 0.0015], 0.5, BRONZE, WOODDK, (0.9, -0.35, 0.1))
        leafy(f"jowla{s}", [(0.062, 0.03, -0.012), (0.082, 0.068, -0.02), (0.095, 0.108, -0.04), (0.096, 0.135, -0.075)], [0.019, 0.026, 0.021, 0.0015], 0.5, WOODLT, CARVED, (1, -0.2, 0))
        leafy(f"jowlb{s}", [(0.056, 0.022, -0.055), (0.074, 0.05, -0.075), (0.083, 0.075, -0.103), (0.082, 0.088, -0.142)], [0.017, 0.024, 0.0195, 0.0015], 0.5, WOODLT, CARVED, (1, -0.2, 0))
        # the crest: a carved blade that leaps back off the brow
        leafy(f"crest{s}", [(0.03, -0.05, 0.096), (0.042, -0.026, 0.14), (0.052, 0.022, 0.166), (0.056, 0.058, 0.2)], [0.017, 0.018, 0.0155, 0.0015], 0.5, BRONZE, WOODDK, (1, 0, 0))
        # the horns: out, back and down, then flung up
        pts = m([(0.052, 0.022, 0.078), (0.083, 0.075, 0.104), (0.103, 0.14, 0.086), (0.113, 0.195, 0.062), (0.117, 0.245, 0.09), (0.114, 0.268, 0.158)], s); rr = [0.031, 0.031, 0.026, 0.0205, 0.0145, 0.0015]
        k.add(f"horn{s}", put(outward(tube(pts, rr, seg=14, per=5))), HORN, "head", fuse=False, surface="shell")
        L = spline(pts, n=51); r = np.interp(np.linspace(0, 1, 51), np.linspace(0, 1, 6), rr)
        for i, j in enumerate((5, 14, 23, 31)):
            k.add(f"hornring{s}{i}", put(torus(L[j], L[j + 1] - L[j - 1], r[j] + 0.0002, 0.0042, seg=14, rseg=5)), HORNDK, "head", fuse=False, surface="shell")
        # its teeth: fangs before, small ones behind
        up = ((0.026, -0.236, 0.036, 0.052, 0.0105), (0.036, -0.216, 0.032, 0.02, 0.0065), (0.043, -0.185, 0.03, 0.046, 0.0105), (0.047, -0.15, 0.024, 0.021, 0.0075), (0.051, -0.12, 0.019, 0.021, 0.0075), (0.054, -0.09, 0.012, 0.019, 0.007))
        dn = ((0.018, -0.196, -0.146, 0.05, 0.0105), (0.03, -0.165, -0.132, 0.048, 0.0105), (0.036, -0.135, -0.116, 0.021, 0.0075), (0.041, -0.105, -0.102, 0.021, 0.0075), (0.044, -0.075, -0.086, 0.019, 0.007))
        for i, (x, y, zz, l, r0) in enumerate(up):
            k.add(f"fang{s}{i}", put(outward(tube([(x * s, y, zz + 0.006), (x * s * 1.02, y - 0.003, zz - l * 0.5), (x * s, y + 0.004, zz - l)], [r0, r0 * 0.72, 0.001], seg=7, per=2))), FANG, "head", fuse=False, surface="shell")
        for i, (x, y, zz, l, r0) in enumerate(dn):
            k.add(f"tooth{s}{i}", put(outward(tube([(x * s, y, zz - 0.006), (x * s * 1.02, y - 0.006, zz + l * 0.5), (x * s, y - 0.004, zz + l)], [r0, r0 * 0.72, 0.001], seg=7, per=2))), FANG, "head", fuse=False, surface="shell")
    # within its jaws
    k.add("maw", put(outward(ell((0, -0.028, -0.035), (0.049, 0.05, 0.062), rot=(-20, 0, 0), sub=3))), MAW, "head", fuse=False, surface="skin")
    k.add("palate", put(outward(ell((0, -0.14, 0.03), (0.043, 0.085, 0.014), rot=(-6, 0, 0), sub=3))), MAW, "head", fuse=False, surface="skin")
    k.add("gum", put(outward(ell((0, -0.11, -0.113), (0.034, 0.085, 0.017), rot=(28, 0, 0), sub=3))), MAW, "head", fuse=False, surface="skin")
    V, F = lick([(0, -0.03, -0.07), (0, -0.075, -0.066), (0, -0.12, -0.093), (0, -0.158, -0.118), (0, -0.182, -0.112)], [0.024, 0.029, 0.029, 0.024, 0.01], (0, 0.45, 0.9), 0.5)
    k.add("tongue", put((V, F)), TONGUE, "head", fuse=False, surface="skin")


ALMOND = [(-1.0, -0.42), (-0.5, 0.12), (0.05, 0.42), (0.6, 0.55), (1.02, 0.42), (0.85, -0.25), (0.4, -0.72), (-0.15, -0.86), (-0.65, -0.76)]


def eye(u, v):
    """No pupil: a light in the hollow of the wood."""
    r = np.hypot(u * 0.9, v)
    return ramp(np.clip(r, 0, 1), [(0, "#FFFFFF"), (0.55, EYE), (0.85, "#F0DC90"), (1, "#C79A48")])


def stindrac(src, out):
    k = Kit(src, coat="cloth")
    b = Banner(k)
    add_neck(b)
    add_head(b)
    add_cloth(b)
    add_rings(b)
    add_ribbons(b)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.05)
    E = []
    for s in (1, -1):
        n = unit(*(np.array((0.88 * s, -0.42, 0.12)) @ HROT.T))
        E.append((steady(k, H((0.066 * s, -0.083, 0.069)), n, reach=0.0025), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.028, 0.018), ALMOND, eye, CARVED, INK if state in ("Open", "Fierce") else "#241710", rimwide=1.3, shut=1.0, line=0.2, rings=12, segs=44))
    k.export(out)


def ribbon(path, w0, w1, twist, thick=0.013):
    """A plain strip of cloth along a path (the tale form's flags)."""
    C = spline(path, per=10); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N, B = [], []
    n = np.array([1.0, 0, 0]) - T[0] * T[0][0]
    for t in T:
        n = n - t * (n @ t); n /= np.linalg.norm(n); N.append(n.copy()); B.append(np.cross(t, n))
    N, B, L = np.array(N), np.array(B), len(C)
    def at_(u, v):
        i = np.clip((v * (L - 1)).round().astype(int), 0, L - 1); a = twist[0] + (twist[1] - twist[0]) * v
        side = N[i] * np.cos(a)[..., None] + B[i] * np.sin(a)[..., None]
        return C[i] + side * ((0.015 + 0.97 * u - 0.5) * (w0 + (w1 - w0) * v ** 1.3))[..., None]
    return outward(sheet(at_, 5, L, thick))


if __name__ == "__main__":
    stindrac(*args())
