# Ghiocel, a snowdrop (Carpathia No. 10183), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ghiocel.py -- <the export's Ghiocel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10183-Ghiocel.jpg) and its brief (CP-dex-4, "183. Ghiocel: a
# snowdrop"): the first flower through the snow. One slender stem rises, leans and bows over, and from the end of its arch the
# flower hangs nodding: a green knob, a wreath of snow, long white petals each with a green mark near its tip, and under the
# scalloped inner cup a small shy face. The stem's sheath arches over it all with a drift of snow on its back; two thin leaves
# hang from its bend like arms, two stand from its foot, and four little ones curl on the ground.
#
# bell (the hanging flower, with a face or without), blade (a long leaf) and snow are martisoara.py's too, through
# sibling("ghiocel").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from types import SimpleNamespace
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

c_ = sibling("clopotel")
v_, u_, m, mix, flat, ramp = c_.v_, c_.u_, c_.m, c_.mix, c_.flat, c_.v_.ramp
TOWARD, RIGHT, UP, Place, around = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place, c_.around

WHITE, WHITESH, WITHIN = "#EFF5F2", "#CAD9DD", "#CFDDE1"
MARK, STEM, STEMLT, STEMDK, STEMPALE = "#739E45", "#678F46", "#8DB062", "#456B34", "#BBD09A"
SNOW, SNOWSH = "#F0F6FA", "#B4C7D8"
FACE, BLUSH, INK, EYE = "#F3EFDF", "#F2A3A6", "#30201C", "#33221F"
AT = Place(505, 930, 0.000855, 0.007)


# ==== a snowdrop ===================================================================================================================
def snow(k, name, balls, bone, share=None, voxel=0.0045, smooth=3, up=UP, base=SNOW, shade=SNOWSH):
    """Fresh snow: heaps (place, radius) run into one, blue in its shade."""
    P, F = m.melt(k, [ell(c, (r, r, r * 0.86), sub=3) for c, r in balls], voxel, smooth); N = np.zeros_like(P)
    for f in F:
        n = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
        for i in f: N[i] += n
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); m.tint(k, name, (P, F), mix(flat(base, len(P)), shade, smoothstep(0.05, -0.75, N @ up) * 0.95), bone, share=share, surface="cloth")


def blade(k, at, name, pts, width, bone, share=None, face=TOWARD, prof=((0, 0.45), (0.3, 0.85), (0.6, 1.0), (0.82, 0.72), (0.94, 0.34), (1, 0.06)), tones=(STEM, STEMLT, STEMDK), points=None, na=24, cup=0.22, pale=None, thick=7.0, wave=0.0):
    """A long narrow leaf along places of the picture: a dark rib, one half lighter than the other."""
    base, lt, dk = tones
    def tone(a, b):
        C = mix(flat(base, len(a)), pale or lt, smoothstep(-0.05, 0.12, b) * 0.9); C = mix(C, dk, smoothstep(0.17, 0.07, np.abs(b)) * 0.9); return mix(C, dk, smoothstep(0.25, 0.0, a) * 0.5)
    return v_.petal(k, at, name, pts, face, width, tone, bone, share=share, prof=prof, cup=cup, na=na, nb=9, thick=thick, lining=dk, step=(2, 4), points=points, under=0.6, wave=wave)


class Bell:
    """A snowdrop hanging from apex along down, its front looking along front; L is a petal's length. at(turn round it in
    degrees, 0 its front, how far out, how far down) gives its places, in shares of L."""

    def __init__(self, apex, down, front, L):
        self.o, self.d, self.L = np.asarray(apex, float), unit(*down), L; f = np.asarray(front, float); self.f = unit(*(f - self.d * (f @ self.d))); self.s = np.cross(self.d, self.f)

    def at(self, a, r, h):
        a = np.radians(np.asarray(a, float))[..., None]; r, h = np.asarray(r, float)[..., None], np.asarray(h, float)[..., None]
        return self.o + ((self.s * np.sin(a) + self.f * np.cos(a)) * r + self.d * h) * self.L

    def way(self, a):
        a = math.radians(a); return self.s * math.sin(a) + self.f * math.cos(a)


def bell(k, name, B, bone, share=None, petals=((0, 1), (70, 0), (140, 0), (216, 0), (303, 0)), face=False, detail=1.0, wreath=True, flare=1.08, wide=0.25):
    """The flower on its frame B: a green knob with snow on it, a wreath of snow, petals (turn, how far lifted), the inner cup
    with its green scallops and, with face, a round face in it. Returns the face as a shape (or None)."""
    L = B.L; un = SimpleNamespace(U=L); nr = lambda n: max(5, int(round(n * detail)))
    V, F = ell((0, 0, 0), (1, 1, 1), sub=3); V = V * (0.118, 0.118, 0.155); W = B.o + (V[:, :1] * B.s + V[:, 1:2] * B.f + (V[:, 2:] - 0.06) * B.d) * L; m.tint(k, name + "knob", outward((W, F)), mix(mix(flat(STEM, len(V)), STEMLT, smoothstep(0.0, 0.1, V[:, 1]) * 0.7), STEMDK, smoothstep(0.02, 0.12, V[:, 2]) * 0.7), bone, share=share, surface="leaf")
    for i, (a, up) in enumerate(petals):
        g = 1 + 0.05 * math.sin(i * 2.4 + 1); t = np.linspace(0, 1 - 0.36 * up, 6); r = np.interp(t, [0, 0.2, 0.4, 0.6, 0.8, 1], [0.05, 0.17, 0.285, 0.385, 0.475, 0.555]) * (1 + (flare - 1) * t) + up * 0.13 * t ** 1.5; h = np.interp(t, [0, 0.2, 0.4, 0.6, 0.8, 1], [0.03, 0.17, 0.37, 0.58, 0.79, 0.98]) * g - up * 0.12 * t ** 1.4
        P = B.at(np.full(6, a), r, h); o = B.way(a); f = np.stack([unit(*(o * (1.0 - 0.25 * q) - B.d * (0.75 - 0.35 * q))) for q in np.linspace(0, 1, nr(42))])
        def tone(x, b, i=i):
            C = mix(flat(WHITE, len(x)), WHITESH, np.maximum(smoothstep(0.35, 0.05, x) * 0.7, smoothstep(0.8, 1.0, np.abs(b)) * 0.45)); C = mix(C, WHITESH, smoothstep(0.1, 0.02, np.abs(np.abs(b) - 0.36)) * smoothstep(0.62, 0.4, x) * 0.7)
            q = 0.79 + 0.1 * np.abs(((b * 1.0 + 0.5) % 1) * 2 - 1); return mix(C, MARK, smoothstep(0.066, 0.05, np.abs(x - q)) * smoothstep(1.0, 0.94, np.abs(b)))
        v_.petal(k, un, f"{name}petal{i}", None, f, wide, tone, bone, share=share, points=P, prof=((0, 0.34), (0.25, 0.78), (0.55, 1.0), (0.78, 0.92), (0.91, 0.6), (0.97, 0.32), (1, 0.08)), cup=-0.3, na=nr(42), nb=17, thick=0.02, lining=WITHIN, step=(2, 5), surface="leaf", under=0.0)
    nu, nv = nr(72), 12; a, q = np.meshgrid(np.linspace(0, 360, nu, endpoint=False), np.linspace(0, 1, nv), indexing="ij"); sc = np.abs(np.sin(np.radians(a * 3.5))); top = smoothstep(70, 20, np.abs((a + 180) % 360 - 180)) if face else 0 * a             # the inner cup, drawn up over the face
    hem = 0.58 + 0.075 * sc ** 0.7 - 0.05 * top; h = 0.05 + (hem - 0.05) * q; r = np.interp(h, [0, 0.12, 0.3, 0.5, 0.7], [0.06, 0.13, 0.2, 0.29, 0.345]) + 0.02 * sc * q; P = B.at(a, r, h); mark = (hem - h)
    C = mix(flat("#E4ECEA", nu * nv), WITHIN, smoothstep(0.5, 0.0, q.ravel()) * 0.9); C = mix(C, MARK, (smoothstep(0.03, 0.045, mark) * smoothstep(0.125, 0.105, mark - 0.03 * np.abs(((a / 25.7) % 1) * 2 - 1))).ravel()); br = sibling("bradonor"); I = B.at(a, r - 0.03, h); S, K = br.shell(P, I, C.reshape(nu, nv, 3), np.tile(srgb(WITHIN), (nu, nv, 1)), closed=True); m.tint(k, name + "cup", S, K, bone, share=share, surface="leaf")
    if wreath:
        rs = np.random.RandomState(len(name)); n = 9; H = [(B.at(np.array(360 * i / n + rs.uniform(-6, 6)), np.array(0.155), np.array(0.10 + 0.025 * (i % 2)))[()], (0.1 + 0.02 * (i % 2)) * L) for i in range(n)]; H += [(B.at(np.array(360 * i / 6 + 20), np.array(0.09), np.array(0.05)), 0.09 * L) for i in range(6)]
        snow(k, name + "wreath", H, bone, share, voxel=max(0.0036, L * 0.018), smooth=6)
    top = B.o - B.d * 0.17 * L; H = [(top + UP * 0.02 * L, 0.07 * L)] + [(top + (B.s * math.sin(t) + B.f * math.cos(t)) * 0.065 * L - UP * 0.012 * L, 0.055 * L) for t in (0.4, 1.9, 3.3, 4.8)]; snow(k, name + "cap", H, bone, share, voxel=max(0.0034, L * 0.016))
    if not face:
        return None
    V, F = ell((0, 0, 0), (1, 1, 1), sub=4); W = B.at(np.zeros(1), np.array([0.06]), np.array([0.655]))[0] + (V[:, :1] * B.s * 0.305 + V[:, 1:2] * B.f * 0.29 + V[:, 2:] * B.d * 0.285) * L; return outward((W, F))


def visage(k, S, at, cheeks, r, bone, share=None, name="face", shade=0.0):
    """The face laid on the kit with its two blushes, at their places on the picture. Returns the tree to draw on."""
    px, py, t = at.back(S[0]); C = flat(FACE, len(px)); front = (t > np.median(t)); C = mix(C, "#D9D6C4", smoothstep(-0.1, 0.9, (py - np.mean(py)) / np.ptp(py) * 2 - 0.3) * 0.0)
    for c in cheeks:
        C = mix(C, BLUSH, front * smoothstep(1.0, 0.55, np.hypot((px - c[0]) / r[0], (py - c[1]) / r[1])) * 0.95)
    m.tint(k, name, S, C, bone, share=share, surface="skin"); return m.tree_of(S)


def dewy(u, v):
    """A shy dark eye: brown at its foot, two glints."""
    C = mix(flat(EYE, len(u)), "#7A4A38", smoothstep(-0.1, -0.85, v)); C[np.hypot(u, v) > 0.88] = srgb("#241614"); C[np.hypot((u + 0.26) / 0.36, (v - 0.36) / 0.34) < 1] = (1, 1, 1); C[np.hypot((u - 0.34) / 0.17, (v + 0.34) / 0.17) < 1] = srgb("#F0DCD2"); return C


# ==== Ghiocel ======================================================================================================================
def rise(P):
    """The stem's own bend: its foot is the ground's, its middle the body's, its arch and what hangs from it the head's."""
    px, py, _ = AT.back(P); g = smoothstep(905, 740, py); h = smoothstep(430, 190, py) * 0.85; return {"root": 1 - g, "head": g * h, "body": g * (1 - h)}


def held(P):
    n = len(P); return {"head": np.full(n, 0.85), "body": np.full(n, 0.15)}


def ghiocel(src, out):
    k = Kit(src, coat="leaf"); at = AT; U = at.U
    stem = [(527, 905, 0), (514, 800, 0), (518, 690, 0), (543, 580, 0), (584, 480, 0), (622, 390, 0), (640, 310, 0), (634, 236, 0), (602, 188, 0), (558, 172, 0), (520, 180, 2), (500, 204, 4)]; V, F = outward(tube(at.line(stem), np.array([21, 17, 15, 15, 15, 15, 14, 12.5, 11.5, 11, 11, 13]) * U, seg=14, per=6))
    d = (V @ RIGHT); px, py, t = at.back(V); m.tint(k, "stem", (V, F), mix(flat(STEM, len(V)), STEMDK, smoothstep(250, 215, py) * 0.0 + smoothstep(840, 900, py) * 0.5), "body", share=rise, surface="leaf")
    blade(k, at, "sheath", [(632, 380, 6), (656, 316, 8), (676, 244, 8), (660, 172, 6), (606, 128, 4), (540, 122, 4), (464, 156, 6)], 28, "head", rise, face=TOWARD + UP * 0.25, prof=((0, 0.3), (0.25, 0.85), (0.5, 1.0), (0.75, 0.75), (0.92, 0.36), (1, 0.05)), pale=STEMPALE, na=30, thick=8)
    snow(k, "drift", [(at(x, y, 6 + z), r * U) for x, y, z, r in ((502, 124, 0, 15), (528, 110, 4, 23), (560, 105, -2, 27), (592, 110, 4, 22), (618, 122, 0, 15), (545, 114, -14, 18), (578, 114, 16, 18))], "head", rise)
    arms = lambda b, x0, x1: (lambda P: (lambda q: {b: q, "body": 1 - q})(0.6 * smoothstep(x0, x1, at.back(P)[0])))
    blade(k, at, "leafL", [(580, 490, 8), (530, 530, 16), (460, 582, 30), (396, 658, 40), (350, 750, 46)], 23, "armL", arms("armL", 580, 430)); blade(k, at, "leafR", [(580, 494, 8), (586, 566, 16), (614, 642, 26), (658, 716, 34), (720, 776, 38)], 23, "armR", arms("armR", 588, 690))
    foot = lambda P: (lambda g: {"root": 1 - g, "body": g})(smoothstep(880, 640, at.back(P)[1])); up = ((0, 0.55), (0.3, 0.85), (0.6, 1.0), (0.86, 0.85), (0.96, 0.5), (1, 0.1))
    blade(k, at, "back0", [(520, 850, -10), (500, 740, -26), (478, 620, -36), (466, 490, -40)], 24, "body", foot, prof=up); blade(k, at, "back1", [(526, 850, -8), (548, 740, -22), (600, 628, -34), (680, 524, -42), (756, 438, -46)], 27, "body", foot, prof=up)
    for i, (L, w) in enumerate((([(520, 876, 6), (490, 884, 26), (458, 908, 40), (430, 888, 44)], 17), ([(530, 880, 10), (552, 896, 40), (570, 922, 62), (602, 908, 66)], 19), ([(530, 876, -6), (556, 862, -26), (584, 876, -40), (610, 858, -46)], 16), ([(520, 874, -6), (504, 862, -26), (490, 846, -40), (476, 842, -46)], 16))):
        blade(k, at, f"foot{i}", L, w, "root", face=UP + TOWARD * 0.55, prof=((0, 0.7), (0.4, 1.0), (0.8, 0.85), (0.95, 0.5), (1, 0.15)), na=14, thick=8)
    B = Bell(at(496, 214, 4), -UP * 0.95 - RIGHT * 0.3 + TOWARD * 0.05, RIGHT * -0.3 + TOWARD, 340 * U); S = bell(k, "bell", B, "head", held, face=True)
    c = at.back(B.at(np.zeros(1), np.array([0.34]), np.array([0.715])))[:2]; print("DBG face", [float(q[0]) for q in c]); cx, cy = float(c[0][0]), float(c[1][0])
    tree = visage(k, S, at, ((cx - 52, cy + 27), (cx + 45, cy + 31)), (18, 13), "head", held)
    c_.brush(k, tree, at, "mouth", [(cx - 15, cy + 27), (cx - 9, cy + 33), (cx - 1, cy + 34), (cx + 6, cy + 28)], (1.8, 3.6, 3.6, 1.8), INK, "head", share=held, per=4)
    u_.build(k, None)
    c_.round_eyes(k, tree, at, ((cx - 36, cy), (cx + 28, cy + 2)), (19, 24), dewy, "#F0EAD8", INK, "head", line=0.17, share=held)
    k.export(out)


if __name__ == "__main__":
    ghiocel(*args())
