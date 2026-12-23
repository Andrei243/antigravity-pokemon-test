# Viperin (Carpathia No. 10070, Poison) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/viperin.py -- <the export's Viperin.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10070-Viperin.jpg) and its brief (CP-dex-2-mountains, "70"): a short,
# thick viper of the stony hills, coiled and ready: the neck comes up out of its front coil in a great S and carries a broad
# flat wedge of a head low and level in profile, pale ringed scales all up its throat; heavy coils lie over one another
# behind, and the thin tail stands up at the back; warm grey, one bold dark zigzag down the whole of the back that ends in
# an arrow on the crown, a dark stripe from the eye to the neck, a stern shelf of a brow over a grey slit eye, a soft pale
# bump on the tip of the snout.
#
# The picture is laid on the plane the game's front camera sees (it faces left, as there): at. That camera looks along the
# ground where the picture looks down on it, so the hinder coils are lifted onto the ones under them. The body is a loose
# tube with its own colours whose columns run along the zigzag's edges (hide), hung bone by bone along the export's chain
# (serpel.py's chain) and swayed about half as far by it (stilled). Drawn a unit high and made to the skeleton's size last.
# cornviper.py calls viper(src, out, own=...) with its own line, head and stones: Snout, hide, zig and at are its frame too.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, hull, sibling, args

b = sibling("stimara")
SEEN, UPZ, Cord = b.SEEN, b.UPZ, b.Cord
ramp, mix, loft, tint, build, surface_of, steady, lay_eyes, Frame = b.ramp, b.mix, b.loft, b.tint, b.build, b.surface_of, b.steady, b.lay_eyes, b.Frame
serpel = sibling("serpel")
at_size = serpel.at_size

PAL = dict(skin="#6B6657", deep="#4A4145", zig="#262327", belly="#CBC4B6", bellylow="#958A92", seam="#665B63", ink="#121013", lite="#8A8474",
           bump="#A08A7E", spike="#837C70", jaw="#BDB4AC", eye="#D9D6D0")

SCALE, OFF = 695.0, (0.0, -0.02)


def at(px, h, e=0.0):
    """A place of the picture: px across it, h px off the ground, e px toward the front camera."""
    return SEEN((px - 512) / SCALE + OFF[0], h / SCALE, e / SCALE + OFF[1])


# the body from the tip of its tail to its head: px across the picture, px off the ground, half as thick, depth
LINE = [(836, 566, 7, -205), (803, 520, 17, -210), (788, 460, 24, -216), (806, 395, 30, -224), (842, 320, 37, -230), (856, 235, 44, -230), (828, 150, 53, -215), (755, 96, 63, -192), (655, 82, 72, -160),
        (550, 82, 78, -112), (445, 84, 83, -62), (345, 88, 86, -22), (252, 96, 88, 0), (208, 120, 90, -45), (222, 158, 92, -112), (298, 190, 93, -158), (400, 212, 95, -182), (515, 226, 96, -192), (630, 226, 96, -186), (728, 206, 95, -158),
        (796, 164, 95, -86), (812, 122, 96, 8), (768, 99, 97, 94), (684, 96, 97, 134), (588, 96, 97, 148), (500, 112, 95, 150), (443, 160, 92, 138), (428, 226, 87, 124), (450, 294, 81, 108), (497, 362, 75, 92), (550, 430, 69, 80),
        (596, 500, 65, 72), (616, 566, 62, 68), (592, 624, 60, 68), (534, 646, 59, 70), (474, 622, 57, 74), (428, 588, 53, 78), (388, 564, 42, 82), (352, 548, 26, 84)]
# which way its back looks (point number: to the picture's right, up, toward the camera)
BACK = {0: (-0.8, 0.5, 0.2), 2: (-1, 0.0, 0.25), 4.5: (0.3, 0.3, -1), 7: (0, 1, -0.3), 10: (0, 1, 0.1), 12: (-0.3, 1, 0.5), 13: (-0.6, 1, 0.1), 14.5: (-0.3, 1, -0.4), 18: (0, 1, -0.45), 20: (0.45, 1, -0.2), 21.5: (0.35, 1, 0.3), 24: (0.1, 1, 0.55), 25.4: (0.55, 0.8, 0.5),
        26.6: (1, 0.4, -0.1), 28: (1, -0.3, -0.3), 30: (1, -0.5, -0.3), 32: (1, 0.05, -0.1), 33: (0.7, 0.8, 0.2), 34: (0.0, 1, 0.42), 35.2: (-0.4, 1, 0.34), 36: (-0.5, 1, 0.25)}
# how far round toward the front camera the zigzag is carried (point number: degrees): the picture has it and the throat both
ROUND = {0: 0, 24: 0, 26.5: -42, 31: -48, 33: -28, 35: -8, 38: 0}
BELLY = 62


def zig(cord, a, z, period=1.45):
    """The zigzag's corners between two point numbers: their places along the line (stations, whole and part) and their side."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cord.C, axis=0), axis=1))]); q, S = np.interp(a, cord.k, s), []
    end = np.interp(z, cord.k, s)
    while not S or S[-1] < end:
        S.append(q); q += period / 2 * float(np.interp(q, s, cord.R)) + 0.004
    S = np.array(S); return s, S[0] + (S - S[0]) * (end - S[0]) / (S[-1] - S[0])


def hide(k, cord, c, a=0.5, z=None, amp=27.0, half=15.0, belly=BELLY, period=1.45, name="hide", carried=None):
    """
    The body's own skin: grey over, pale below with a clean edge between, and the zigzag down its back. The skin's columns
    run along the zigzag's edges, so that it lies flush and is crisp at any size.
    """
    carried = carried or ROUND; z = cord.k[-1] if z is None else z; s, S = zig(cord, a, z, period); side = np.array([1 if i % 2 else -1 for i in range(len(S))], float)
    fine = np.interp(np.linspace(0, cord.n - 1, 260), np.arange(cord.n), s); sub = np.concatenate([S] + [S[:-1] + np.diff(S) * f for f in (0.2, 0.4, 0.6, 0.8)]); Q = np.sort(np.concatenate([sub, fine[(fine < S[0]) | (fine > S[-1])]]))
    K = np.interp(Q, s, cord.k); mid = np.interp(Q, S, side) * amp + np.interp(K, list(carried), list(carried.values()))
    w = half * np.clip((Q - S[0]) / (S[2] - S[0]), 0.05, 1)                                       # it begins as a point
    B = 180.0 - belly; e = 1.3
    A, tones = [], []
    fr = (0.0, 0.16, 0.33, 0.5, 0.67, 0.84, 1.0)
    for f in fr: A.append(-B + e + (mid - w - e + B - e) * f); tones.append(("skin", "deep", 0.55 * (1 - f) ** 2))
    for f in (0, 0.5, 1): A.append(mid - w + e * 0.4 + (2 * w - 0.8 * e) * f); tones.append(("zig", "zig", 0))
    for f in fr[::-1]: A.append(B - e - (B - e - mid - w - e) * f); tones.append(("skin", "deep", 0.55 * (1 - f) ** 2))
    for f, t in ((0, 0.55), (0.22, 0.12), (0.5, 0), (0.78, 0.12), (1, 0.55)): A.append(np.full(len(Q), B + e + (2 * belly - 2 * e) * f)); tones.append(("belly", "bellylow", t))
    A = np.radians(np.array(A)).T; n, m = A.shape
    f = np.interp(K, cord.k, np.arange(cord.n)); i = np.minimum(f.astype(int), cord.n - 2); g = (f - i)[:, None]
    C, U, X = (Z[i] * (1 - g) + Z[i + 1] * g for Z in (cord.C, cord.U, cord.S)); R = np.interp(f, np.arange(cord.n), cord.R)
    V = (C[:, None] + R[:, None, None] * (U[:, None] * np.cos(A)[..., None] + X[:, None] * np.sin(A)[..., None])).reshape(-1, 3)
    V = np.vstack([V, cord.C[0] - cord.T[0] * cord.R[0] * 1.6, cord.C[-1] + cord.T[-1] * cord.R[-1] * 0.3])
    F = [[u * m + v, u * m + (v + 1) % m, (u + 1) * m + (v + 1) % m, (u + 1) * m + v] for u in range(n - 1) for v in range(m)]
    F += [[n * m, (v + 1) % m, v] for v in range(m)] + [[n * m + 1, (n - 1) * m + v, (n - 1) * m + (v + 1) % m] for v in range(m)]
    row = np.array([srgb(c[p]) * (1 - t) + srgb(c[q]) * t for p, q, t in tones]); col = np.vstack([np.tile(row, (n, 1)), row[:1], row[:1]])
    W = cord.share(np.append(np.repeat(K, m), [cord.k[0], cord.k[-1]]))
    tint(k, name, outward((V, F)), col, "head", share=lambda P, W=W: W, surface="scales")


class Snout:
    """The head's frame, and places on it from the enlarged picture (z to one, from ox, oy): own(x, y, side) is where the
    picture has that place for a point so far (px) to the side of its midline, as the front camera sees it."""

    def __init__(self, c, ox, oy, z, yaw, pitch, ground=868, scale=SCALE, mid=512, off=OFF):
        self.h = Frame(c, yaw=yaw, pitch=pitch); self.ox, self.oy, self.z, self.g, self.k, self.m, self.off = ox, oy, z, ground, scale, mid, off
        R = np.array([0.853, 0.522, 0]); M = self.h.M; self.R = R; self.A = np.array([[R @ M[:, 1], R @ M[:, 2]], [M[2, 1], M[2, 2]]])

    def own(self, x, y, side=0.0):
        want = np.array([(self.ox + x / self.z - self.m) / self.k + self.off[0], (self.g - self.oy - y / self.z) / self.k]); p = self.h((side / self.k, 0, 0))
        q = np.linalg.solve(self.A, want - (self.R @ p, p[2])); return np.array((side / self.k, q[0], q[1]))

    def put(self, x, y, side=0.0, s=1):
        return self.h(self.own(x, y, side) * (s, 1, 1))

    def seen(self, P):
        """For places of the model: where the enlarged picture has them, the far half of the head read as the near one."""
        q = (P - self.h.c) @ self.h.M; p = self.h(q * np.where(q[:, :1] < 0, -1, 1) * (1, 0, 0) + q * (0, 1, 1))
        return ((p @ self.R - self.off[0]) * self.k + self.m - self.ox) * self.z, (self.g - self.oy - p[:, 2] * self.k) * self.z, q

    def rows(self, spec, sq=2.3, seg=30, per=5):
        """A skull through (its top's place, its underside's place, half its width in px) from its snout back."""
        R = []
        for t, u, w in spec:
            t, u = self.own(*t), self.own(*u); m = (t + u) / 2; r = abs(t[2] - u[2]) / 2; R.append(((0, m[1], m[2]), w / self.k, r, r))
        return self.h.put(loft(R, UPZ, sq=sq, seg=seg, per=per))

    def skin(self, tree, x, y, side, s=1, lift=0.0, frm=None):
        """The skin at a place of the picture on one side of the head, met straight in from that side; and the way in."""
        p = self.own(x, y, side) * (s, 1, 1); d = unit(*(frm if frm is not None else (1.0, -0.12, 0.1))) * (s, 1, 1)
        o, w = self.h(p + d * 0.2), self.h.way(-d); q = tree.ray_cast(Vector(o), Vector(w))[0]
        return (np.array(q) if q is not None else self.h(p)) - w * lift, w


def off(px, py, poly):
    """How far places lie outside a polygon of the picture (below nought within it)."""
    P = np.stack([px, py], 1); Q = np.array(poly, float); d = np.full(len(P), 1e9); w = np.zeros(len(P), bool)
    for p, q in zip(Q, np.roll(Q, -1, axis=0)):
        e = q - p; t = np.clip(((P - p) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(P - p - t[:, None] * e, axis=1))
        w ^= ((p[1] > P[:, 1]) != (q[1] > P[:, 1])) & (P[:, 0] < e[0] * (P[:, 1] - p[1]) / (e[1] if e[1] else 1e-9) + p[0])
    return np.where(w, -d, d)


def spine(p, d, L, r, n, sides=5):
    """A small pointed scale from p along d, flat to n."""
    d = unit(*d); n = np.array(n, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n)
    return hull([p - d * r * 0.6 + (x * math.cos(t) + n * 0.7 * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, sides, endpoint=False)] + [p + d * L])


# ==== the young viper's head ===================================================================================================
MOUTH = [(110, 760), (200, 765), (290, 796), (400, 800), (560, 740), (760, 672), (880, 622), (975, 565), (1060, 520)]
STRIPE = [(640, 560), (690, 522), (770, 470), (840, 470), (915, 436), (1000, 398), (1130, 410), (1170, 560), (1060, 530), (920, 508), (820, 545), (740, 552)]
ARROW = [(405, 352), (470, 200), (505, 150), (560, 60), (640, 20), (540, 212), (690, 160), (800, 90), (850, -60), (1000, -60), (960, 100), (870, 188), (770, 190), (585, 262)]


def young_head(k, c, cord):
    f = Snout(at(330, 508, 84), 195, 230, 4, -37, -19); h = f.h
    k.add("skull", f.rows([((104, 640), (178, 846), 34), (((172, 505)), (300, 878), 53), ((262, 345), (520, 842), 70), ((372, 205), (760, 775), 88), ((520, 135), (930, 705), 100), ((700, 75), (1070, 560), 92), ((880, 60), (1130, 440), 64)]), c["skin"], "head")
    for s in (1, -1):
        k.add(f"brow{s}", tube([f.put(380, 600, 58, s), f.put(470, 505, 78, s), f.put(600, 445, 92, s), f.put(745, 385, 98, s)], [0.005, 0.024, 0.028, 0.009], seg=12), c["skin"], "head")
        k.add(f"cheek{s}", h.put(ell(f.own(880, 480, 74) * (s, 1, 1), (0.05, 0.088, 0.062), rot=(-6, 0, 0))), c["skin"], "head")
        k.add(f"nose{s}", h.put(ell(f.own(262, 690, 34) * (s, 1, 1), (0.02, 0.034, 0.026))), c["skin"], "head")
    k.add("ridge", tube([f.put(255, 440, 0), f.put(190, 372, 0)], [0.024, 0.011], seg=10), c["skin"], "head")

    def paint(P, C):
        x, y, q = f.seen(P); on = (q[:, 1] < 0.24) & (np.abs(q[:, 0]) < 0.17) & (np.linalg.norm(q, axis=1) < 0.36)
        M = np.array(MOUTH, float); low = smoothstep(-5, 5, y - np.interp(x, M[:, 0], M[:, 1]) - 4) * on
        C = mix(C, c["deep"], 0.5 * smoothstep(-70, -8, y - np.interp(x, M[:, 0], M[:, 1])) * on)
        C = mix(C, c["zig"], inside(off(x, y, STRIPE), 6) * on); C = mix(C, c["zig"], inside(off(x, y, ARROW), 6) * on * (q[:, 2] > 0))
        C = mix(C, c["jaw"], low); return mix(C, c["bellylow"], 0.6 * low * smoothstep(0.0, -0.5, q[:, 1] / 0.3))
    tree = surface_of(k, 0.0062, 4)
    for s in (1, -1):
        L = spline([(x, y, 0) for x, y in MOUTH[:8]], n=26)
        k.add(f"lips{s}", outward(tube([f.skin(tree, p[0], p[1], 30, s)[0] for p in L], np.interp(np.linspace(0, 1, 26), [0, 0.1, 0.8, 1], [0.003, 0.0058, 0.0058, 0.0015]), seg=7, per=1)), c["ink"], "head", fuse=False)
        k.add(f"frown{s}", outward(tube([f.skin(tree, x, y, z, s)[0] for x, y, z in ((392, 580, 60), (454, 524, 74), (550, 466, 87), (660, 424, 93), (775, 394, 95))], [0.0015, 0.007, 0.0085, 0.0075, 0.0015], seg=8, per=5)), c["ink"], "head", fuse=False)
        k.add(f"nostril{s}", outward(tube([f.skin(tree, x, y, 34, s, 0.0008)[0] for x, y in ((315, 672), (300, 695), (290, 722))], [0.004, 0.0085, 0.004], seg=8, per=3)), c["ink"], "head", fuse=False)
        for i, (x, y, d) in enumerate(((1085, 500, 78), (1060, 600, 66), (900, 700, 58))):
            p, w = f.skin(tree, x, y, d, s); k.add(f"jawspine{s}{i}", spine(p, h.way((0.5 * s, 0.9, -0.1)), 0.05, 0.016, w), c["spike"], "head", fuse=False)
    k.add("bump", h.put(ell(f.own(148, 610, 0), (0.021, 0.021, 0.024))), c["lite"], "head", fuse=False, surface="skin")
    return f, paint, (562, 570, 66), (0.045, 0.044), (0.93, -0.3, 0.08)


EYE = [(-1.0, -0.42), (-0.5, -0.06), (0.1, 0.3), (0.6, 0.58), (1.0, 0.72), (1.04, 0.2), (0.85, -0.45), (0.35, -0.9), (-0.2, -0.98), (-0.72, -0.78)]


def slit(c):
    def look(u, v):
        q = np.tile(srgb(c["eye"]), (len(u), 1)); q[v < -0.42] = srgb("#A9A4A2")
        q[np.abs(u - 0.02) < 0.2 * np.sqrt(np.clip(1 - (v / 0.92) ** 2, 0, 1))] = srgb("#0E0C10")
        q[np.hypot((u + 0.42) / 0.17, (v - 0.02) / 0.17) < 1] = 1.0
        return q
    return look


def plates(k, cord, c, a, z, count):
    """The rings of its throat and belly."""
    cord.plates(k, None, "bar", a, z, count, [(0, c["belly"]), (0.62, c["belly"]), (0.86, c["bellylow"]), (1, c["seam"])], half=BELLY - 0.8, lift=0.0055, bow=0.2, surface="scales")


def viper(src, out, own=None):
    """The one or the other: own (cornviper.py's module) gives its colours, line, head and what it wears over the skin."""
    o = own or sys.modules[__name__]; c, line, size = getattr(own, "PAL", PAL), getattr(own, "LINE", LINE), getattr(own, "SIZE", 0.49)
    k = Kit(src, coat="scales")
    line = [(512 + (x - 512) * (0.965 if i < 23 else 1), h, r, e) for i, (x, h, r, e) in enumerate(line)]                    # drawn in a hair for the cell
    cord = Cord([at(x, h, e) for x, h, _, e in line], [r / SCALE for _, _, r, _ in line], {q: SEEN(*v) for q, v in getattr(own, "BACK", BACK).items()}, [], n=361)
    names = [n for n in ["body"] + [f"seg{i}" for i in range(1, 14)] + ["head"] if n in k.bones]
    joint = lambda n: np.array(k.arm.matrix_world @ k.arm.data.bones[n].head_local)
    cord.stops = serpel.chain(cord, [(n, joint(n) / size) for n in names])
    f, paint, ew, half, en = o.grown_head(k, c, cord) if own else young_head(k, c, cord)
    hide(k, cord, c, a=1.0, z=cord.k[-1] - 0.5, carried=getattr(own, "ROUND", None))
    plates(k, cord, c, 4.0, cord.k[-1] - 2.4, 62)
    if own: own.wear(k, c, cord, f)
    build(k, skin=paint, voxel=0.0062, smooth=4, band=0.004, wband=0.02)
    E = []
    for s in (1, -1):
        n = f.h.way(np.array(en) * (s, 1, 1)); E.append((steady(k, f.h(f.own(*ew) * (s, 1, 1)), n, reach=0.0025), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, half, EYE, slit(c), c["skin"], c["ink"], up=f.h.way((0, 0, 1)), rimwide=1.22, shut=1.05, line=0.2, rings=34, segs=100))
    serpel.stilled(k, getattr(own, "STILL", 0.7))
    at_size(k, size); k.export(out)


if __name__ == "__main__":
    viper(*args())
