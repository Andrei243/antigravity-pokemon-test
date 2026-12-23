# Ossuarion (No. 2442 of our own, grown from Spiritomb) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ossuarion.py -- <the export's Ossuarion.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2442-Ossuarion.jpg) and its three views: Spiritomb with a second
# keystone. The two stand one on the other, a cairn of dark cracked rock, mossed, cut with spirals and hung with old chain,
# and what they held is coming out: green light in the cracks and between the stones, and over them, where a flat disc of
# mist was, a whirlwind of spirits, one great ribbon of ghost wound over another round a dark heart, with faces in them.
# One face, the largest, turned to whoever stands before it, is the one whose eyes open and shut; the others keep theirs.
# Bones: root and body (0, 0, 0.48) alone; all of it hangs on the body, as Spiritomb's does.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, loop, srgb, inside, smoothstep, unit, spline, frames, lathe, outward, sibling, args

Bird = sibling("glacirune").Bird
Skin = sibling("raitenko").Skin
faced = sibling("regimonolith").faced
boar = sibling("boarcane")
scrollwork, curl = boar.scrollwork, boar.curl
cutout = sibling("totemsight").cutout
kir = sibling("kirinine")
lick, wave = kir.lick, kir.wave
normals = sibling("atlascross").normals
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

GHOST, GHOST2, MID, DUSK, HEART = "#83C199", "#9ADBAE", "#5C9775", "#345F4C", "#2F2A3B"
LIGHT, LIGHT2 = "#6CF79C", "#B4FFCB"
ROCK, MOSS, MOSS2 = ("#545D54", "#3D4540", "#272D2A"), "#59622F", "#6E7838"
CARVED, IRON, IRON2, HOLLOW = "#191E1C", "#55604F", "#3B4439", "#1B2B26"


class Rock(Skin):
    """Places on the stones; a ray that goes by them, or down a split, is given the nearest of the rock instead."""

    def cast(self, o, d, h, far=0.56, miss=0.45):
        o, d = np.array(o, float), np.array(d, float); q = self.tree.ray_cast(o.tolist(), d.tolist(), far)
        p, n = (np.array(q[0]), -d) if q[0] is not None else [np.array(x) for x in self.tree.find_nearest((o + d * miss).tolist())[:2]]
        p = p + n * h
        return np.array([p[0], p[1], max(p[2], 0.004)])


# ---- the cairn --------------------------------------------------------------------------------------------------------------------------
def quarry(low, high, z0, z1, e=0.02, seed=0, jit=0.006):
    """A block of rock between a foot and a top, each a list of corners (x, y) walked alike, its edges and corners struck off."""
    rs = np.random.RandomState(seed); n = len(low); P = []
    for ring, other, z, up in ((low, high, z0, 1), (high, low, z1, -1)):
        R = np.array([(x, y, z) for x, y in ring]); O = np.array([(x, y, z1 if up > 0 else z0) for x, y in other])
        for i in range(n):
            for q in (R[i - 1], R[(i + 1) % n], O[i]):
                d = q - R[i]; L = np.linalg.norm(d); P.append(R[i] + d / L * min(e * (0.7 + 0.8 * rs.rand()), L * 0.4) + rs.normal(0, jit, 3) * (1, 1, 0.4))
    return hull(P, merge=9)


def add_cairn(b):
    """The two keystones, each split; the parts stand a finger's breadth from one another with the light between them."""
    T = []
    tilt = lambda V, a, c: np.stack([c[0] + (V[:, 0] - c[0]) * math.cos(a) - (V[:, 2] - c[1]) * math.sin(a), V[:, 1], c[1] + (V[:, 0] - c[0]) * math.sin(a) + (V[:, 2] - c[1]) * math.cos(a)], 1)
    B = [([(-0.25, -0.16), (-0.052, -0.2), (-0.03, 0.17), (-0.235, 0.17)], [(-0.205, -0.135), (-0.075, -0.16), (-0.05, 0.14), (-0.19, 0.14)], 0.0, 0.262, 1),
         ([(-0.028, -0.202), (0.13, -0.195), (0.15, 0.175), (-0.01, 0.17)], [(-0.05, -0.16), (0.095, -0.155), (0.11, 0.145), (-0.03, 0.14)], 0.0, 0.272, 2),
         ([(0.15, -0.19), (0.26, -0.13), (0.25, 0.155), (0.168, 0.175)], [(0.113, -0.152), (0.205, -0.115), (0.2, 0.13), (0.128, 0.143)], 0.0, 0.265, 3)]
    U = [([(-0.19, -0.115), (-0.065, -0.145), (-0.05, 0.135), (-0.18, 0.13)], [(-0.15, -0.09), (-0.02, -0.115), (-0.01, 0.105), (-0.14, 0.1)], 0.292, 0.5, 4),
         ([(-0.044, -0.147), (0.198, -0.125), (0.185, 0.13), (-0.03, 0.135)], [(0.002, -0.117), (0.15, -0.1), (0.14, 0.1), (0.012, 0.105)], 0.292, 0.51, 5)]
    VV, FF = [], []
    for i, (lo, hi, z0, z1, s) in enumerate(B + U):
        V, F = quarry(lo, hi, z0, z1, e=0.024, seed=s)
        V = V * (1, 1, 1); V[:, 2] = np.maximum(V[:, 2], 0.0)
        if i > 2:
            V = tilt(V, 0.03, (0.0, 0.29))
        b.add(f"stone{i}", (V, F), None, "body", tint=faced(V, F, ROCK, seed=s, wild=0.06, at=(0.42, -0.3)), fuse=False, surface="shell")
        FF += [[j + len(VV) for j in f] for f in F]; VV += V.tolist()
    st = dict(fuse=False, surface="shell")
    # what is behind the cracks: light
    for nm, c, r in (("glowlow", (-0.052, 0.0, 0.135), (0.016, 0.158, 0.125)), ("glowlow2", (0.132, 0.0, 0.13), (0.012, 0.155, 0.12)), ("glowtop", (-0.035, 0.0, 0.4), (0.022, 0.112, 0.105))):
        b.add(nm, hull([np.array(c) + np.array(r) * (x, y, z) + (x * 0 + z * (0.012 if nm == "glowtop" else -0.012), 0, 0) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]), LIGHT, "body", glow=LIGHT, fuse=False)
    b.add("seam", outward(ell((0, 0, 0.279), (0.2, 0.147, 0.02), sub=3)), LIGHT, "body", fuse=False, glow=LIGHT)
    return BVHTree.FromPolygons(VV, FF)


def add_carving(b, tree):
    S = Rock(tree)
    # the spirals cut in the faces of the stones, before, on the side and behind
    for i, (o, n, r, h) in enumerate((((-0.148, -0.17, 0.142), (-0.05, -1, 0.15), 0.052, 1), ((0.038, -0.18, 0.135), (0.03, -1, 0.15), 0.06, -1), ((0.225, -0.02, 0.14), (1, -0.1, 0.2), 0.055, 1), ((-0.115, -0.13, 0.39), (-0.1, -1, 0.14), 0.04, 1), ((0.09, -0.13, 0.405), (0.05, -1, 0.12), 0.048, -1),
                                      ((-0.13, 0.16, 0.13), (-0.05, 1, 0.15), 0.052, -1), ((0.055, 0.17, 0.13), (0, 1, 0.15), 0.056, 1), ((0.09, 0.12, 0.4), (0.05, 1, 0.12), 0.046, 1), ((-0.22, 0.02, 0.13), (-1, 0, 0.2), 0.05, -1), ((0.175, 0.0, 0.4), (1, 0, 0.18), 0.042, 1))):
        L = curl((0, 0), r * 0.1, r, 1.75, 0.6 + i, hand=h, n=24)
        scrollwork(b, tree, f"spiral{i}", o, n, (0, 0, 1), L, np.interp(np.linspace(0, 1, 24), [0, 0.2, 0.75, 1], [0.008, 0.0125, 0.0135, 0.005]), CARVED, "body", thick=0.008, lift=0.0016)
    # cracks running from the splits
    front = S.of(lambda x, z: (np.array([x, -0.6, z]), np.array([0, 1.0, 0]))); back = S.of(lambda x, z: (np.array([x, 0.6, z]), np.array([0, -1.0, 0])))
    from_ = lambda P, w: [(x - q, z) for (x, z), q in zip(P, w)] + [(x + q, z) for (x, z), q in zip(P, w)][::-1]
    for i, (at, P) in enumerate(((front, [(-0.045, 0.19), (-0.07, 0.15), (-0.06, 0.12), (-0.095, 0.075), (-0.085, 0.045)]), (front, [(-0.035, 0.12), (-0.012, 0.075), (-0.02, 0.055), (0.0, 0.02)]), (front, [(-0.01, 0.46), (0.03, 0.44), (0.035, 0.405), (0.02, 0.36), (0.035, 0.32)]), (front, [(0.155, 0.47), (0.135, 0.43), (0.145, 0.4), (0.125, 0.37)]), (back, [(-0.02, 0.2), (0.02, 0.16), (0.01, 0.12), (0.05, 0.06)]), (back, [(0.03, 0.47), (0.055, 0.43), (0.04, 0.39)]))):
        b.add(f"crack{i}", cutout(at, from_(P, np.interp(np.linspace(0, 1, len(P)), [0, 1], [0.0065, 0.0012])), 0.0018, 0.008, 0.02), CARVED, "body", fuse=False, surface="shell")
    # moss, at the feet and over the upper edges, in pads with a ragged edge
    rs = np.random.RandomState(2442)
    side = S.of(lambda y, z: (np.array([0.7, y, z]), np.array([-1.0, 0, 0]))); left = S.of(lambda y, z: (np.array([-0.7, y, z]), np.array([1.0, 0, 0]))); top = S.of(lambda x, y: (np.array([x, y, 0.9]), np.array([0, 0, -1.0])))
    for i, (at, c, w, h) in enumerate(((front, (-0.185, 0.045), 0.06, 0.05), (front, (0.065, 0.05), 0.062, 0.042), (front, (0.205, 0.06), 0.035, 0.05), (front, (-0.15, 0.235), 0.045, 0.022), (front, (0.06, 0.25), 0.055, 0.018), (front, (0.085, 0.478), 0.06, 0.03), (front, (-0.105, 0.47), 0.05, 0.028),
                                      (side, (-0.05, 0.05), 0.08, 0.05), (side, (0.06, 0.24), 0.05, 0.025), (side, (0.0, 0.475), 0.06, 0.03), (back, (0.07, 0.05), 0.062, 0.042), (back, (-0.16, 0.06), 0.055, 0.05), (back, (-0.08, 0.47), 0.06, 0.03), (back, (0.02, 0.24), 0.06, 0.02), (left, (0.03, 0.05), 0.08, 0.045), (left, (-0.02, 0.24), 0.05, 0.022),
                                      (top, (0.09, -0.05), 0.045, 0.04), (top, (-0.09, -0.04), 0.045, 0.04), (top, (0.06, 0.05), 0.05, 0.035), (top, (-0.175, -0.1), 0.03, 0.03))):
        q = np.linspace(0, 2 * math.pi, 15, endpoint=False); r = 1 + rs.uniform(-0.32, 0.25, 15)
        b.add(f"moss{i}", cutout(at, [(c[0] + w * k * math.cos(t), c[1] + h * k * math.sin(t)) for t, k in zip(q, r)], 0.0085, 0.016, 0.03), (MOSS, MOSS2, MOSS)[i % 3], "body", fuse=False, surface="leaf")


def chain(b, name, tree, pts, inner, link=0.031, r=0.0062):
    """Old chain lying on the stones: links turned this way and that along a line drawn round them."""
    S = Rock(tree); L = spline(pts, per=12); P = []
    for q in L:
        c = np.array(inner, float); c = np.array([c[0], c[1], q[2]]); d = unit(*(c - q)); P.append(S.cast(q, d, 0.011))
    P = np.array(P); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(int(s[-1] / (link * 0.72)), 2)
    Q = np.stack([np.interp(np.linspace(0, s[-1], n), s, P[:, j]) for j in range(3)], 1); T = np.gradient(Q, axis=0)
    for i in range(n):
        t = unit(*T[i]); o = unit(*(Q[i] - np.array([inner[0], inner[1], Q[i][2]]))); a = np.cross(t, o); a = unit(*a); w = a * math.cos(0.5) + np.cross(t, a) * math.sin(0.5) if i % 2 else a * math.cos(-0.75) + np.cross(t, a) * math.sin(-0.75)
        b.add(f"{name}{i}", loop([Q[i] + t * link * 0.56 * math.cos(q) + w * link * 0.33 * math.sin(q) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)], r, seg=6, per=1), (IRON, IRON2)[i % 2], "body", fuse=False, surface="metal")


def add_chains(b, tree):
    chain(b, "chainA", tree, [(-0.3, 0.1, 0.42), (-0.28, -0.1, 0.44), (-0.17, -0.25, 0.465), (-0.09, -0.27, 0.48)], (0, 0))
    chain(b, "chainB", tree, [(0.07, -0.28, 0.485), (0.15, -0.25, 0.452), (0.27, -0.1, 0.43), (0.28, 0.06, 0.445), (0.18, 0.25, 0.42), (0.04, 0.28, 0.385), (-0.1, 0.27, 0.4), (-0.24, 0.2, 0.43), (-0.3, 0.1, 0.42)], (0, 0))
    chain(b, "chainC", tree, [(-0.07, -0.32, 0.262), (-0.12, -0.32, 0.215), (-0.2, -0.29, 0.165), (-0.3, -0.18, 0.135)], (0, 0))
    chain(b, "chainD", tree, [(0.09, -0.32, 0.265), (0.13, -0.32, 0.21), (0.21, -0.28, 0.165), (0.32, -0.12, 0.17), (0.34, 0.06, 0.2)], (0, 0))


# ---- the whirlwind ------------------------------------------------------------------------------------------------------------------------------
# its outline from the foot to the crown (half width, height): a neck, a high wide shoulder, a full dome over it; and how far
# its middle stands toward +X at each height: a slanted S
LINE_ = spline([(0.088, 0.5, 0), (0.096, 0.56, 0), (0.135, 0.625, 0), (0.22, 0.7, 0), (0.325, 0.785, 0), (0.405, 0.87, 0), (0.43, 0.955, 0), (0.405, 1.05, 0), (0.34, 1.145, 0), (0.25, 1.23, 0), (0.15, 1.296, 0), (0.06, 1.332, 0), (0.004, 1.34, 0)], n=160)[:, :2]
RUN = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LINE_, axis=0), axis=1))]); LONG = float(RUN[-1])
OUT_ = np.gradient(LINE_, axis=0); OUT_ = np.stack([OUT_[:, 1], -OUT_[:, 0]], 1); OUT_ /= np.linalg.norm(OUT_, axis=1, keepdims=True)
DEEP = 0.66
# the faces: middle's angle round from the front, height, half width, half height, turn, alight (their own light) or hollow
FACES = [(0.28, 0.85, 0.112, 0.148, 8, 0), (-0.62, 1.03, 0.076, 0.106, 12, 1), (1.3, 0.87, 0.07, 0.096, 10, 0), (0.75, 0.69, 0.053, 0.062, -6, 1), (-1.4, 0.88, 0.06, 0.084, 14, 0), (2.6, 1.0, 0.08, 0.112, 10, 0), (-2.5, 0.84, 0.068, 0.094, 8, 1)]


def storm(a, l, lift=0.0, normal=False):
    """The whirlwind's surface: a round from the front toward +X, l metres along its outline from the foot to the crown."""
    a, l, lift = np.broadcast_arrays(np.asarray(a, float), np.asarray(l, float), np.asarray(lift, float))
    g = lambda M: np.interp(l, RUN, M)
    r, z, nr, nz = g(LINE_[:, 0]), g(LINE_[:, 1]), g(OUT_[:, 0]), g(OUT_[:, 1])
    N = np.stack([np.sin(a) * nr, -np.cos(a) * nr, nz], -1); N = N / np.linalg.norm(N, axis=-1, keepdims=True)
    x = np.interp(z, [0.5, 0.62, 0.72, 0.9, 1.08, 1.26], [0.0, 0.035, 0.04, 0.0, 0.015, 0.075])
    P = np.stack([np.sin(a) * r + x, -np.cos(a) * r * DEEP, z], -1) + N * lift[..., None]
    return (P, N) if normal else P


def along(z):
    """How far along the outline a height is (below the crown's own flat)."""
    return np.interp(z, np.maximum.accumulate(LINE_[:, 1]), RUN)


def face_place(i):
    a, z, w, h, turn, lit = FACES[i]
    p, n = storm(a, along(z), 0.014, normal=True); n = unit(n[0], n[1], n[2] * 0.3)
    x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return p, n, x * c + y * s, y * c - x * s, w, h, lit


def add_whirl(b):
    L = np.linspace(0, LONG * 0.985, 40); a = np.linspace(0, 2 * math.pi, 48, endpoint=False); m = len(L)
    V = np.vstack([storm(a, np.full(48, l), -min(0.055, 0.02 + l * 0.12) + 0.008 * np.sin(3 * a - 14 * l)) for l in L] + [storm([0], [0.0]) * (0, 0, 1), storm([0], [LONG], -0.055)])
    F = [[i * 48 + j, i * 48 + (j + 1) % 48, i * 48 + 48 + (j + 1) % 48, i * 48 + 48 + j] for i in range(m - 1) for j in range(48)] + [[m * 48, (j + 1) % 48, j] for j in range(48)] + [[m * 48 + 1, (m - 1) * 48 + j, (m - 1) * 48 + (j + 1) % 48] for j in range(48)]
    b.add("heart", outward((V, F)), HEART, "body")
    # the spirits' heads, drawn long, each running off into the wind behind it
    for i in range(len(FACES)):
        p, n, x, y, w, h, lit = face_place(i); M = np.stack([x, y, n])
        q, f = ell((0, 0, 0), (1, 1, 1), sub=4)
        q = q * np.stack([1 - 0.24 * np.clip(-q[:, 1], 0, 1), np.ones(len(q)), np.ones(len(q))], 1)
        b.add(f"ghost{i}", ((q * (w, h, w * 0.62)) @ M + p, f), GHOST if i else GHOST2, "body")
    # bright where it comes up out of the stone
    b.paint(lambda P: 1 - smoothstep(0.53, 0.63, P[:, 2]), LIGHT, on=["heart"])


def ribbon_of(b, name, a, l, lift, w, thick, base, top, low, m=10):
    """One ribbon of the storm: its middle line round (a) and along (l) the surface, its half width at each place, its upper edge pale and its lower dark."""
    P, O = storm(a, l, lift, normal=True); n = len(P); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    U = np.cross(O, T); U /= np.linalg.norm(U, axis=1, keepdims=True); U = U * (1 if U[n // 3, 2] > 0 else -1); V, C = [], []
    for j in range(n):
        for c in np.linspace(0, 2 * math.pi, m, endpoint=False):
            V.append(P[j] + U[j] * w[j] * math.cos(c) + O[j] * w[j] * thick * math.sin(c)); h = math.cos(c)
            g = np.clip(h * 1.7 - 0.85, 0, 1) if math.sin(c) > -0.2 else 0; d = np.clip(-h * 1.1 - 0.15, 0, 1)
            C.append((base * (1 - g) + top * g) * (1 - d) + low * d)
    F = [[j * m + c, j * m + (c + 1) % m, j * m + m + (c + 1) % m, j * m + m + c] for j in range(n - 1) for c in range(m)] + [list(range(m))[::-1], [(n - 1) * m + c for c in range(m)]]
    b.add(name, outward((np.array(V), F)), None, "body", tint=np.array(C), fuse=False)


def add_ribbons(b):
    """The ribbons of ghost: a steep coat of them wound from the foot over the shoulder to the crown, dark ones deep between
    the pale, and greater ones flung across those; each dips behind the faces."""
    def dips(a, z, w):
        off = np.zeros(len(a))
        for ca, cz, fw, fh, _, _ in FACES:                                      # drawn in where a face looks out
            d = np.abs((a - ca + math.pi) % (2 * math.pi) - math.pi) / (fw / 0.36 * 1.15 + w * 2.0); e = np.abs(z - cz) / (fh + w * 0.9)
            off = off - 0.065 * smoothstep(1.3, 0.55, np.hypot(d, e))
        return np.maximum(off, -0.07)
    pale = [(srgb("#5B9273"), srgb(GHOST2), srgb(DUSK)), (srgb("#66A482"), srgb(GHOST2), srgb("#3F6F5A")), (srgb("#4B7C61"), srgb("#83C199"), srgb("#2C5142"))]
    night = (srgb("#3F374B"), srgb("#5A5B68"), srgb("#28232F"))
    rs = np.random.RandomState(11); n = 15
    for i in range(n):
        dark = i % 3 == 1; fat = (1.35, 0.95, 0.85, 1.15, 0.9)[i % 5] * (1.2 if dark else 1.0)
        l1 = LONG * ((1.0, 0.86, 0.93)[i % 3] if not dark else 0.95); l = np.linspace(0.012 + 0.05 * (i % 4), l1, 54); r = np.interp(l, RUN, LINE_[:, 0])
        steep = math.tan(math.radians(33 + 5 * math.sin(2.3 * i)))
        a = 2 * math.pi * i / n + np.concatenate([[0], np.cumsum(np.diff(l) / steep / np.maximum((r[1:] + r[:-1]) / 2, 0.14))]) + 0.11 * np.sin(9 * l + 1.9 * i)
        t = np.linspace(0, 1, 54); w = np.clip(2 * math.pi * r / n * 0.36, 0.013, 0.07) * fat * np.interp(t, [0, 0.1, 0.8, 1], [0.35, 1, 0.95, 0.12])
        ribbon_of(b, f"ribbon{i}", a, l, dips(a, np.interp(l, RUN, LINE_[:, 1]), w) + (-0.022 if dark else -0.012 + 0.012 * math.sin(3.1 * i)), w, 0.62, *(night if dark else pale[i % 3]))
    # the greater ones, thrown over the coat at a slant of their own: where round, how high, how far round, how much they climb
    for i, (a0, z0, da, dz, r, c) in enumerate(((-1.75, 0.74, 1.9, 0.33, 0.05, 1), (-1.0, 0.98, 2.2, 0.31, 0.052, 0), (1.7, 0.76, 2.0, 0.42, 0.054, 0), (2.9, 1.0, 2.2, 0.3, 0.046, 2), (-2.9, 0.68, 1.8, 0.28, 0.04, 2))):
        t = np.linspace(0, 1, 40); a = a0 + da * t; z = z0 + dz * t + 0.03 * np.sin(6 * t + i); l = along(np.minimum(z, 1.315)); w = r * np.interp(t, [0, 0.2, 0.5, 0.85, 1], [0.04, 0.7, 1, 0.55, 0.03])
        ribbon_of(b, f"great{i}", a, l, dips(a, z, w) + 0.022 * np.sin(math.pi * t) + 0.004, w, 0.6, *pale[c])
    # what each face trails behind it: the ribbon it is the head of, from its brow up and round with the wind
    for i in range(len(FACES)):
        p, n_, x, y, w, h, lit = face_place(i); t = np.linspace(0, 1, 26); far = 1.75 if i == 0 else 1.3
        a = FACES[i][0] + 0.02 + far * t; z = FACES[i][1] + h * 0.42 * np.sin(math.pi / 2 * np.clip(t * 3.2, 0, 1)) + (0.36 if i == 0 else 0.24) * t + 0.012 * np.sin(9 * t)
        W = np.interp(t, [0, 0.14, 0.4, 0.75, 1], [0.8, 0.72, 0.54, 0.34, 0.02]) * w
        ribbon_of(b, f"trail{i}", a, along(np.minimum(z, 1.315)), 0.03 + 0.014 * np.sin(math.pi * t) - w * 0.72 * smoothstep(0.42, 0.12, t), W, 0.55, srgb("#74B28E" if i == 0 else "#69A483"), srgb(GHOST2), srgb("#477A61"), m=12)
    # tongues torn from its edge all round, the crown's too, no two alike: where round, along, length, thickness, how much they rise, which way they wave
    for i, (a, z, L, r, up, g) in enumerate(((1.45, 0.72, 0.16, 0.02, 0.35, 1), (1.7, 0.8, 0.25, 0.028, 0.5, -1), (1.4, 0.92, 0.17, 0.022, 0.6, 1), (1.62, 1.0, 0.29, 0.032, 0.75, -1), (1.5, 1.09, 0.2, 0.026, 0.9, 1), (1.7, 1.2, 0.23, 0.029, 0.8, -1),
                                             (-1.45, 0.71, 0.14, 0.019, 0.3, -1), (-1.65, 0.79, 0.22, 0.026, 0.45, 1), (-1.42, 0.9, 0.28, 0.031, 0.6, -1), (-1.7, 1.0, 0.18, 0.024, 0.7, 1), (-1.5, 1.085, 0.27, 0.032, 0.85, -1), (-1.4, 1.19, 0.17, 0.024, 0.8, 1),
                                             (-1.2, 1.285, 0.14, 0.025, 0.3, -1), (1.3, 1.3, 0.17, 0.028, 0.3, 1), (2.7, 1.26, 0.17, 0.027, 0.5, -1), (-2.5, 1.16, 0.17, 0.025, 0.6, 1), (2.4, 0.85, 0.18, 0.024, 0.5, 1))):
        l = along(z); p, o = storm(a, l, -0.03, normal=True); u = np.array([0, 0, 1.0]); s = np.array([math.cos(a), math.sin(a) * DEEP, 0])
        d = unit(*(o * 0.8 + u * 0.5 * up + s * (0.75 if z > 1.25 else 0.3)))
        v = u if abs(d[2]) < 0.8 else np.array([1.0, 0, 0])
        b.add(f"tongue{i}", lick(wave(p, d, L, v, bend=1.5 * g, curl=0.12), np.array([1.6, 1.35, 1.0, 0.62, 0.32, 0.07]) * r, unit(*np.cross(d, v)), 0.6), ("#6BA684", "#4F8167", "#83C199")[i % 3], "body", fuse=False)


def add_faces(b, tree):
    """The lesser faces, whose eyes and mouths never change: some alight from within, some hollow; and the great one's mouth."""
    for i in range(len(FACES)):
        p, n, x, y, w, h, lit = face_place(i); S = Skin(tree)
        at = S.of(lambda u, v, p=p, n=n, x=x, y=y, w=w, h=h: (p + x * u * w + y * v * h + n * 0.3, -n))
        kw = dict(fuse=False, glow=LIGHT2) if lit else dict(fuse=False)
        c = LIGHT2 if lit else HOLLOW
        jaw = [(-0.42, -0.3), (-0.3, -0.22), (-0.2, -0.36), (-0.08, -0.22), (0.04, -0.36), (0.16, -0.22), (0.28, -0.36), (0.4, -0.24), (0.36, -0.5), (0.27, -0.76), (0.18, -0.6), (0.08, -0.88), (-0.03, -0.66), (-0.14, -0.86), (-0.22, -0.6), (-0.33, -0.7)]
        b.add(f"jaw{i}", cutout(at, jaw, 0.0035, 0.01, 0.2), c, "body", **kw)
        if not i:
            for s in (1, -1):
                b.add(f"nostril{s}", cutout(at, [(0.03 * s, 0.02), (0.1 * s, -0.09), (0.03 * s, -0.12)], 0.0035, 0.01, 0.2), c, "body", **kw)
            continue
        for s in (1, -1):
            b.add(f"eye{i}{s}", cutout(at, [(s * q[0], q[1]) for q in ((0.14, 0.12), (0.2, 0.36), (0.42, 0.52), (0.6, 0.46), (0.62, 0.22), (0.44, 0.06), (0.26, 0.02))], 0.0035, 0.01, 0.2), c, "body", **kw)


def add_light(b):
    """Light licking up out of the stones: from the split between them, before and at each side, and round the whirlwind's foot."""
    st = dict(fuse=False, glow=LIGHT)
    for i, (P, r, n) in enumerate((([(-0.05, -0.165, 0.255), (-0.085, -0.18, 0.3), (-0.1, -0.175, 0.345), (-0.125, -0.17, 0.375), (-0.115, -0.17, 0.425)], 0.02, (0, 1, 0)), ([(0.1, -0.155, 0.27), (0.14, -0.17, 0.3), (0.15, -0.165, 0.35), (0.17, -0.16, 0.38), (0.165, -0.155, 0.42)], 0.018, (0, 1, 0)),
                                   ([(-0.02, -0.17, 0.285), (-0.025, -0.18, 0.31), (-0.01, -0.178, 0.335), (-0.02, -0.176, 0.365)], 0.015, (0, 1, 0)),
                                   ([(0.17, -0.02, 0.28), (0.235, -0.03, 0.285), (0.262, -0.03, 0.335), (0.24, -0.03, 0.385), (0.268, -0.03, 0.45)], 0.021, (0.5, -0.85, 0)), ([(-0.17, -0.02, 0.28), (-0.235, -0.02, 0.29), (-0.255, -0.02, 0.34), (-0.23, -0.02, 0.39), (-0.255, -0.02, 0.455)], 0.021, (0.5, -0.85, 0)),
                                   ([(0.05, 0.15, 0.28), (0.075, 0.18, 0.31), (0.06, 0.175, 0.36), (0.08, 0.172, 0.41)], 0.019, (0, 1, 0)), ([(-0.09, 0.15, 0.28), (-0.11, 0.18, 0.31), (-0.095, 0.175, 0.35), (-0.11, 0.172, 0.39)], 0.017, (0, 1, 0)),
                                   ([(0.143, -0.18, 0.09), (0.15, -0.205, 0.12), (0.142, -0.2, 0.155), (0.156, -0.195, 0.2)], 0.02, (0, 1, 0)))):
        R = np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 0.7, 1], [0.8, 1, 0.75, 0.08]) * r
        b.add(f"flame{i}", lick(P, R, n, 0.75), LIGHT, "body", **st)
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.35; o = np.array([math.sin(a), -0.72 * math.cos(a), 0]); L = 0.15 + 0.04 * math.sin(2.7 * i)
        p = np.array([0.0, 0, 0.485]) + o * 0.095
        s = np.cross(o, (0, 0, 1.0)) * (0.022 if i % 2 else -0.022) / 0.8
        b.add(f"foot{i}", lick([p, p + o * 0.006 + s * 0.5 + (0, 0, L * 0.26), p + o * 0.022 - s * 0.5 + (0, 0, L * 0.52), p + o * 0.045 + s * 0.4 + (0, 0, L * 0.78), p + o * 0.075 - s * 0.2 + (0, 0, L)], [0.027, 0.026, 0.02, 0.012, 0.002], np.cross(o, (0, 0, 1.0)), 0.8), (LIGHT, "#4FD884", LIGHT)[i % 3], "body", **st)


EYE = [(-0.72, -0.62), (-0.95, -0.1), (-0.72, 0.4), (-0.2, 0.72), (0.42, 0.95), (0.92, 0.72), (1.0, 0.1), (0.8, -0.5), (0.35, -0.9), (-0.25, -0.95)]


EYE = [tuple(p[:2]) for p in spline([(u, v, 0) for u, v in EYE], per=3, closed=True)]


def look(u, v):
    C = np.tile(srgb(HOLLOW), (len(u), 1))
    C[np.hypot((u + 0.06) / 0.4, (v + 0.12) / 0.44) < 1] = srgb("#4FD884")
    C[np.hypot((u + 0.06) / 0.24, (v + 0.12) / 0.28) < 1] = srgb(LIGHT2)
    return C


def ossuarion(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_whirl(b)
    tree = b.skin(0.0098, smooth=3)
    add_faces(b, tree); add_ribbons(b); add_light(b)
    rock = add_cairn(b)
    add_carving(b, rock); add_chains(b, rock)
    b.build(voxel=0.0098, smooth=3, band=0.006, wband=0.05)
    p, n, x, y, w, h, _ = face_place(0); E = []
    for s in (1, -1):
        m = unit(*(n + x * s * 0.32)); q = p + x * s * w * 0.44 + y * h * 0.3 + n * w * 0.5
        E.append((steady(k, q, m, up=tuple(y), reach=0.0025), m))
    CUT = [(u, min(v, 0.08 + 0.45 * u)) for u, v in EYE]                 # a glare: the socket itself cut slantwise
    k.eye_states(lambda st: lay_eyes(k, "Open" if st == "Fierce" else st, E, (0.036, 0.041), CUT if st == "Fierce" else EYE, look, GHOST2, "#2B4A3E" if st in ("Open", "Fierce") else HOLLOW, up=tuple(y), rimwide=1.14, shut=1.0, line=0.22 if st != "Squeeze" else 0.17))
    k.export(out)


if __name__ == "__main__":
    ossuarion(*args())
