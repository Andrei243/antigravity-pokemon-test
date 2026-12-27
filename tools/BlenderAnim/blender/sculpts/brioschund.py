# Brioschund (No. 2927 of our own, grown from Dachsbun) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/brioschund.py -- <the export's Brioschund.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2927-Brioschund.jpg) and its three views: a dachshund baked to a deep
# gold, its back one long braid of glazed brioche, a twist of pale raw dough for a collar, seeds on its hanging ears, and
# a tail plaited into a round bun with a small flame at its tip. Of the forebear it keeps the long low hound, the ring
# round the neck and the crust; the steam over its back is a drawn effect and is left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, frames, loop, flame, outward, smoothstep, tri, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
ex = sibling("excavabbit")
so = sibling("somnarna")
states = sibling("raitenko").states

COAT, COATD, CREAM, CREAMD = "#D68433", "#B5652A", "#E9C181", "#C99A5E"
CRUST = [(0, "#D9953F"), (0.22, "#CB7A2C"), (0.45, "#A84A1A"), (0.8, "#9A3E16"), (1, "#B4571F")]     # an egg's rim to its glazed crown
GLINT, SEED = "#F2C27A", "#F4DFAE"
DOUGH = ("#B98547", "#E6BC79", "#F6DDA8")
NOSE, INK = "#4A2A20", "#38180F"
IRIS = ("#A8784A", "#855226", "#5E3410")                                                 # a warm brown, lit from below; clear of the coat and the crust, which turn another way in its shiny

AB, BIG = np.array([0, -0.095, 0.235]), 1.19                                             # the head is made larger about the neck
H = lambda p: AB + (np.asarray(p, float) - AB) * BIG


# ==== the hound ================================================================================================================
def add_body(b):
    A = lambda n, c, r, bone="body", **kw: b.add(n, ell(c, r, **kw), COAT, bone)
    A("barrel", (0, 0.055, 0.146), (0.091, 0.172, 0.082)); A("chest", (0, -0.075, 0.149), (0.094, 0.084, 0.089)); A("rump", (0, 0.165, 0.149), (0.091, 0.080, 0.083))
    b.add("neck", tube([(0, -0.066, 0.190), (0, -0.092, 0.262)], [0.070, 0.066]), COAT, "head")
    A("skull", H((0, -0.106, 0.302)), np.array((0.070, 0.064, 0.060)) * BIG, "head"); A("cheek", H((0, -0.130, 0.268)), np.array((0.064, 0.052, 0.040)) * BIG, "head")
    b.add("muzzle", tube([H(p) for p in ((0, -0.145, 0.276), (0, -0.182, 0.264), (0, -0.212, 0.257))], np.array([0.050, 0.0425, 0.0345]) * BIG), COAT, "head")
    for nm, y, bone, c, r in (("leg", -0.080, "leg{s}", (0.062, -0.078, 0.112), (0.042, 0.050, 0.058)), ("hind", 0.188, "hind{s}", (0.062, 0.172, 0.118), (0.045, 0.062, 0.064))):
        b.add(nm + "top", ell(c, r), COAT, bone, mirror=True)
        P = [(0.066, y, 0.095), (0.067, y - 0.004, 0.032)] if nm == "leg" else [(0.066, y - 0.006, 0.095), (0.068, y + 0.014, 0.062), (0.068, y + 0.004, 0.032)]
        b.add(nm, tube(P, [0.039, 0.0345] if nm == "leg" else [0.043, 0.0345, 0.0335]), COAT, bone, mirror=True)
        b.add(nm + "paw", ell((0.068, y - 0.017, 0.0185), (0.0375, 0.044, 0.0200)), COAT, bone, mirror=True)
        for i, x in enumerate((-0.018, 0.0, 0.018)):
            b.add(f"{nm}toe{i}", ell((0.068 + x * 1.14, y - 0.049 + abs(x) * 0.35, 0.0145), (0.0134, 0.0165, 0.0145), sub=3), COAT, bone, mirror=True)


def paints(b):
    top = lambda P: 0.092 + 0.016 * np.abs(np.sin((P[:, 1] + 0.02) * math.pi / 0.082)) * (P[:, 1] > -0.05)
    b.paint(lambda P: inside(P[:, 2] - top(P), 0.003) * inside(P[:, 1] - 0.135, 0.004) * inside(-0.055 - P[:, 1], 0.004), CREAM, on=["barrel", "chest", "rump"])
    b.paint(lambda P: inside(((P[:, 0]) / (0.066 + 0.003 * np.sin(P[:, 2] * 160))) ** 2 + ((P[:, 2] - 0.145) / 0.105) ** 2 - 1, 0.05) * inside(P[:, 1] + 0.075, 0.004), CREAM, on=["barrel", "chest", "neck"])
    b.paint(lambda P: inside(P[:, 2] - 0.043 - 0.005 * np.sin(P[:, 0] * 130 + P[:, 1] * 80), 0.0025) * (np.abs(P[:, 0]) > 0.02), CREAM, on=["leg", "hind"])
    b.paint(lambda P: inside(P[:, 2] - 0.115 + 1.6 * np.maximum(np.abs(P[:, 1] - 0.222) - 0.012, 0), 0.003) * inside(0.205 - P[:, 1], 0.004), CREAM, on=["hind"])
    def cleft(P):
        x = np.abs(np.abs(P[:, 0]) - 0.068); return 0.75 * inside(np.abs(x - 0.0106) - 0.0011, 0.0014) * inside(P[:, 2] - 0.022, 0.003) * (((P[:, 1] < -0.118) | ((P[:, 1] > 0) & (P[:, 1] < 0.150))))
    b.paint(cleft, CREAMD, on=["leg", "hind"])
    # the face: cream from under the eyes to the throat, up over the lips to the nose
    def low(P):
        q = AB + (P - AB) / BIG; y = q[:, 1]
        line = np.interp(y, [-0.24, -0.205, -0.170, -0.140, -0.110, -0.085], [0.285, 0.2845, 0.2835, 0.2815, 0.270, 0.232]); bridge = 0.0125 + 0.30 * np.clip(y + 0.215, 0, 0.1); return inside(q[:, 2] - line, 0.0034) * inside(y + 0.082, 0.004) * np.maximum(inside(bridge - np.abs(q[:, 0]), 0.0034), inside(q[:, 2] - 0.268, 0.004))
    b.paint(low, CREAM, on=["skull", "cheek", "muzzle", "neck"])
    b.paint(lambda P: inside(P[:, 1] + 0.110, 0.005) * inside(np.abs(P[:, 0]) - 0.058, 0.004) * inside(P[:, 2] - 0.275, 0.004), CREAM, on=["neck"])


# ==== the braid ================================================================================================================
def bun(b, name, c, d, n, r, bone, glint=(0.30, -0.10), score=False, low=0.0, tone=1.0):
    """One plait of the loaf: an egg along d with its crown toward n; pale where it touches the next, glazed dark on its
    crown, a run of light over it, or a pale score cut across it."""
    c, d = np.array(c, float), unit(*d); n = np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(d, n)
    L, W, T = r; V, F = ell((0, 0, 0), (1, 1, 1), deform=lambda V: V * np.stack([1 + 0.10 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=4 if L > 0.050 else 3)
    crown = np.clip(V[:, 1] * 0.78 + 0.22 - 0.35 * np.abs(V[:, 2]) ** 3, 0, 1); crown = np.clip(crown - low * smoothstep(0.15, 0.95, V[:, 2]), 0, 1); C = ramp(crown ** 0.9, CRUST) * tone
    if score:
        q = np.abs(V[:, 2] * 0.9 + 0.35 * V[:, 0]); m = smoothstep(0.17, 0.10, q) * (V[:, 1] > 0.25) * smoothstep(0.92, 0.75, np.abs(V[:, 0])); C = C * (1 - m[:, None]) + srgb("#E2A858") * m[:, None]
    else:
        m = smoothstep(1.15, 0.75, ((V[:, 2] - glint[0]) / 0.40) ** 2 + ((V[:, 0] - glint[1]) / 0.13) ** 2) * (V[:, 1] > 0) * 0.85; C = C * (1 - m[:, None]) + srgb(GLINT) * m[:, None]
    b.add(name, outward((c + s * (V[:, :1] * W) + n * (V[:, 1:2] * T) + d * (V[:, 2:] * L), F)), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="shell")


def add_braid(b):
    N = 6
    for i in range(5):
        y = -0.060 + 0.0595 * i; k = [1.0, 1.06, 1.06, 1.0, 0.92][i]
        for s in (1, -1):
            bun(b, f"plait{i}{'RL'[s < 0]}", (s * 0.067, y + 0.016, 0.189 - 0.001 * i), (s * 0.52, 0.50, -0.72), (s * 0.80, -0.24, 0.58), (0.067 * k, 0.0405 * k, 0.0320 * k), "body", glint=(-0.18, -0.30 * s), low=0.62, tone=1.0 - 0.04 * (i % 2))
    for i in range(N):
        y = -0.044 + 0.049 * i; s = 1 if i % 2 else -1
        bun(b, f"crown{i}", (0.004 * s, y + 0.008, 0.2315 - 0.0012 * i), (s * 0.80, 0.55, 0.0), (0, -0.12, 1), (0.047, 0.027, 0.0205), "body", score=True, tone=1.03)


def add_collar(b):
    a = np.linspace(0, 2 * math.pi, 96, endpoint=False); fr = np.clip(np.cos(a), 0, 1)                          # 0 is ahead
    x, y = 0.0955 * np.sin(a), -0.084 - 0.081 * np.cos(a) - 0.010 * fr ** 6; z = 0.194 - 0.036 * np.cos(a) - 0.026 * fr ** 5
    P = np.stack([x, y, z], 1); T, A, B = frames(P, closed=True); r = 0.0225 + 0.002 * np.cos(2 * a)
    for j in range(2):
        ph = 2 * math.pi * (6 * np.arange(96) / 96 + j / 2); L = P + (np.cos(ph)[:, None] * A + np.sin(ph)[:, None] * B) * (r * 0.50)[:, None]
        V, F = loop(L, list(r * 0.70), seg=12, per=1); C = ex.lit(V, F, DOUGH); q = np.linalg.norm(V[:, None] - P[None], axis=2).min(1); C = C * (0.72 + 0.28 * smoothstep(0.45, 0.95, q / 0.0225))[:, None]
        b.add(f"dough{j}", (V, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="skin")


# ==== the ears =================================================================================================================
def add_ears(b):
    rs = np.random.RandomState(29)
    for s, sd in ((1, "R"), (-1, "L")):
        P = [H((s * x, y, z)) for x, y, z in ((0.030, -0.094, 0.343), (0.055, -0.099, 0.353), (0.079, -0.107, 0.341), (0.092, -0.115, 0.304), (0.095, -0.123, 0.264), (0.091, -0.128, 0.238))]
        n, m = 30, 28; L = spline(P, n=n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = unit(0.12 * s, -1, -0.05); W = W[None] - T * (T @ W)[:, None]; W /= np.linalg.norm(W, axis=1, keepdims=True); O = np.cross(T, W) * -s
        O *= np.sign((O @ np.array([s * 1.0, 0, 0.8])))[:, None]; t = np.linspace(0, 1, n); w = BIG * np.interp(t, [0, 0.12, 0.35, 0.6, 0.82, 0.94, 1], [0.022, 0.030, 0.037, 0.042, 0.038, 0.024, 0.003]); h = BIG * np.interp(t, [0, 0.2, 0.5, 0.9, 1], [0.010, 0.0125, 0.0125, 0.0100, 0.002])
        a = np.linspace(0, 2 * math.pi, m, endpoint=False); V, F = ex.solid(L[:, None] + W[:, None] * (np.cos(a)[None] * w[:, None])[..., None] + O[:, None] * (np.sin(a)[None] * h[:, None] - 0.10 * (np.cos(a)[None] ** 2) * w[:, None])[..., None])
        up = np.tile(np.sin(a), n); ed = np.tile(np.abs(np.cos(a)), n); tt = np.repeat(t, m); C = ramp(np.clip(1.0 - 0.95 * np.abs(tt - 0.42) * 1.5 - 0.35 * ed ** 3, 0, 1), [(0, "#CE7A2C"), (0.45, "#C06A26"), (1, "#A44A1B")]); inn = (up < -0.12) & (ed < 0.86); C[inn] = srgb("#E0AE6A")
        C = np.vstack([C, C[:1], C[-1:]]); b.add("ear" + sd, (V, F), None, "ear" + sd, tint=C, fuse=False, surface="shell")
        # the seeds, a few and large, over the fold
        done = []
        for i in range(400):
            j, q = rs.randint(3, 21), rs.uniform(-0.72, 0.72); p = L[j] + W[j] * q * w[j] + O[j] * (h[j] * math.sqrt(1 - q * q) - 0.10 * q * q * w[j])
            if len(done) >= 15 or any(np.linalg.norm(p - r) < 0.0185 for r in done):
                continue
            done.append(p); d = unit(*(T[j] * rs.uniform(-1, 1) + W[j] * rs.uniform(-1, 1))); e = np.cross(O[j], d); Q, G = ell((0, 0, 0), (0.0062, 0.0040, 0.0030), sub=2)
            b.add(f"seed{sd}{len(done)}", outward((p + Q @ np.stack([d, e, O[j]]), G)), SEED, "ear" + sd, fuse=False, surface="shell")


# ==== the tail =================================================================================================================
def add_tail(b):
    c, R = np.array([0.014, 0.266, 0.222]), 1.17
    b.add("tailcore", ell(c, (0.046, 0.054, 0.056), sub=3), "#B4571F", "tail", fuse=False, surface="shell"); b.add("tailroot", tube([(0, 0.205, 0.180), (0.006, 0.235, 0.196)], [0.030, 0.030]), COAT, "tail")
    # the plait goes round the bun; its end is wound into a snail on the +X side
    for i in range(8):
        a = math.radians(-160 + 40 * i); o = np.array([0, math.cos(a), math.sin(a)]); f = np.array([0, -math.sin(a), math.cos(a)])
        for j, (sx, k) in enumerate(((0.55, 0.93), (-0.72, 1.0))):
            q = a + (0.35 if j else 0); o = np.array([0, math.cos(q), math.sin(q)]); f = np.array([0, -math.sin(q), math.cos(q)]); n = unit(*(o * 0.86 + np.array([sx, 0, 0])))
            bun(b, f"tail{i}{j}", c + n * (0.0460, 0.0525, 0.055), f * 0.72 + np.array([-0.68 * np.sign(sx), 0, 0]), n, (0.0340 * k, 0.0245 * k, 0.0190), "tail", low=0.35, glint=(0.1, 0.3), tone=0.94 + 0.12 * (i % 2))
    X, n0 = unit(0.97, -0.24, 0.05), 56; u = unit(*np.cross((0, 0, 1.0), X)); v = np.cross(X, u); t = np.linspace(0, 1, n0); a = 2 * math.pi * 1.75 * t + 0.6; q = 0.0385 * (1 - t) ** 0.85 + 0.001
    L = c + X * (0.042 + 0.0155 * t)[:, None] + (np.cos(a) * q)[:, None] * u + (np.sin(a) * q)[:, None] * v; r = np.interp(t, [0, 0.1, 0.6, 1], [0.004, 0.0145, 0.0130, 0.0098]); V, F = outward(tube(L, r, seg=12, per=1))
    d = np.linalg.norm(V[:, None] - L[None], axis=2).argmin(1); e = np.clip(((V - L[d]) @ X) / r[d], -1, 1); b.add("snail", (V, F), None, "tail", tint=ramp(e, [(-0.4, "#8A3A14"), (0.1, "#BE6824"), (0.6, "#D98E3C"), (1, "#E2A24E")]), fuse=False, surface="shell")
    tip = c + (0.004, 0.038, 0.044); P = [tip, tip + (0.002, 0.012, 0.018), tip + (0.0, 0.010, 0.030)]; V, F = outward(tube(P, [0.0160, 0.0140, 0.0085], seg=12)); b.add("tip", (V, F), None, "tail", tint=ramp(V[:, 2], [(tip[2], "#B4571F"), (tip[2] + 0.04, "#DB9440")]), fuse=False, surface="shell")
    f0 = P[-1] + np.array([0, 0, 0.004]); w = np.array([0.52, -0.85, 0.17])
    b.add("flame", outward(flame(f0, (0.05, 0.05, 1), 0.050, 0.033, thick=0.014, lean=0.18)), "#F0742A", "tail", fuse=False, glow="#F0742A"); b.add("heart", outward(flame(f0 + (0, 0, 0.002), (0.05, 0.05, 1), 0.033, 0.019, thick=0.022, lean=0.16)), "#FFD65A", "tail", fuse=False, glow="#FFD65A")


# ==== the face =================================================================================================================
EYE, EYEN = (0.0415, -0.162, 0.3005), unit(0.50, -0.85, 0.14)
OUT = [(-1.0, -0.22), (-0.78, 0.36), (-0.30, 0.76), (0.28, 0.80), (0.80, 0.42), (1.06, -0.06), (0.80, -0.58), (0.30, -0.94), (-0.34, -0.92), (-0.80, -0.62)]


def add_face(b, tree):
    V, F = ell(H((0, -0.2425, 0.2735)), np.array((0.0205, 0.0140, 0.0140)) * BIG, sub=3); b.add("nose", (V, F), None, "head", tint=ex.lit(V, F, ("#2C1712", NOSE, "#8E5E4C")), fuse=False, surface="skin")
    for s, sd in ((1, "R"), (-1, "L")):
        P = []
        for y, z in ((-0.232, 0.2435), (-0.212, 0.2385), (-0.194, 0.2415), (-0.179, 0.2500)):                    # a small smile, up into the cheek
            o = Vector(H((s * 0.2, y, z))); q = tree.ray_cast(o, Vector((-s, 0, 0))); P.append(np.array(q[0]) + np.array(q[1]) * 0.0004)
        P = [H((0, -0.2478, 0.2470))] + P; b.add("smile" + sd, outward(tube(P, [0.0022, 0.0028, 0.0030, 0.0030, 0.0036], seg=8, per=5)), INK, "head", fuse=False, surface="skin")
        f = so.Face(tree, H((0.0290, -0.155, 0.3350)), unit(0.38, -0.80, 0.48), s); b.add("brow" + sd, cutout(f.at, so.oval(0.0105, 0.0070), 0.0016, 0.005, 0.007), CREAM, "head", fuse=False, surface="skin")


def add_eyes(b, tree):
    a, h = 0.0200, 0.0178; E = [so.Face(tree, H(EYE), EYEN, s) for s in (1, -1)]
    big = lambda O, m: [(u * a * m, v * h * m) for u, v in spline([(*q, 0) for q in O], per=4, closed=True)[:, :2]]
    ring = lambda x, y, r, q: [(x * a + r * a * math.cos(t), y * h + q * h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
    def lay(state):
        for f, s in zip(E, (1, -1)):
            own = big(OUT, 0.985); iris = lambda u, v: ramp(v / h, [(-0.6, IRIS[0]), (0.0, IRIS[1]), (0.5, IRIS[2])])
            L = [([(u * 1.09, v * 1.05 + h * 0.13 * (v > 0) + h * 0.05) for u, v in big(OUT, 1.0)], INK, None, 0.0018), (big(OUT, 1.0), "#FFF6EA", None, 0.0030), (ex.within(ring(-0.20, -0.04, 0.74, 1.12), own), iris, None, 0.0040), (ex.within(ring(-0.20, 0.12, 0.45, 0.62), own), "#34100F", None, 0.0050), (ex.within(ring(-0.20 + 0.20 * s, 0.36, 0.20, 0.24), own), "#FFFFFF", None, 0.0060)]
            so.eye(b, f, "eye" + "LR"[s > 0], state, L, (a, h), INK, brow=(0.25, 0.45), line=0.30, fine=0.007)
    states(b, lay)


def brioschund(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0044)
    add_braid(b); add_collar(b); add_ears(b); add_tail(b); add_face(b, tree); paints(b)
    b.build(voxel=0.0044, smooth=4, band=0.004, wband=0.03)
    add_eyes(b, tree)
    k.export(out)


if __name__ == "__main__":
    brioschund(*args())
