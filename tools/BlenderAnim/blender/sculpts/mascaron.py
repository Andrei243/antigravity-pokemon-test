# Mascaron (Carpathia No. 10229) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/mascaron.py -- <the export's Mascaron.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10229-Mascaron.jpg) and its brief (CP-dex-4b-towns-more.md, 229): the
# masked dancer of the winter customs, with nobody in it. A tall egg of a carved mask painted red and white, a wooden rim,
# two great empty eyeholes and a small open mouth; ram's horns that rise, turn over and flick out; a cloak of long shaggy
# fleece in three falls, a mantle over the shoulders, a second fall hung with old bells, and a third that trails on the
# ground; it stands open on a body of dark twisted roots, a fleece apron and a cord of three bells across it, and on
# carved wooden legs with a knee and clawed feet. The paint is its own; Mascuta's script (its first stage) is untouched.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, polygon, eye_look, sibling, args

la = sibling("lanita")
ie, lu, Fleece, Lock, fall, tint, mix, tress, loft = la.ie, la.lu, la.Fleece, la.Lock, la.fall, la.tint, la.mix, la.tress, la.loft

WOOL = ("#EFE6CE", "#DDD0B4", "#B8A88D", "#82745F")
TRAIL = ("#CFC2AC", "#BBAC97", "#968873", "#675C4E")
RED, WHITE, WOOD, WOODD, WOODL = "#BE4534", "#F0E9DC", "#8A6A49", "#5E4630", "#A98A62"
ROOT, ROOTL, VOID, HOLE = "#3B3F36", "#6A6F5C", "#14130F", "#0D0A09"
HORN, HORND = "#94784F", "#5F4A32"
SILVER, BRASS, RUST = ("#A9A9AC", "#C6C6C8", "#2A2623"), ("#B78D35", "#D9B457", "#33250F"), ("#94573B", "#B0734D", "#2A1A12")
VOXEL, SMOOTH, NOD = 0.0125, 3, 0.55


# ==== the mask ===================================================================================================================
A, B = 0.158, 0.272                                  # half its width and height
O, YAW, PITCH = np.array([0.0, -0.225, 0.872]), 4, -4


def mask_frame():
    a, b = math.radians(YAW), math.radians(-PITCH); Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); return Z @ X


M = mask_frame()
put = lambda V: np.asarray(V, float) @ M.T + O
half = lambda y: np.sqrt(np.clip(1 - y * y, 0, 1)) * (1 + 0.1 * y - 0.05 * y * y)              # an egg, its chin the narrow end


def depth(x, y):
    """How far the painted board stands forward at (x, y), each -1 to 1: a shallow dome, a nose, hollows round the eyes."""
    r2 = np.clip(x * x + y * y, 0, 1.2); X, Y = np.abs(x), y; d = 0.062 * (1 - r2 ** 1.4)
    n = np.interp(Y, [-0.26, -0.22, 0.3], [0, 1.0, 0.1]) * np.clip(1 - X / np.interp(Y, [-0.24, 0.3], [0.17, 0.12]), 0, 1); return d + 0.034 * n - 0.012 * np.exp(-((X - 0.5) / 0.26) ** 2 - ((Y - 0.17) / 0.2) ** 2)


EYE, EYEH = (0.5, 0.175), (0.3, 0.215)


def paint(x, y):
    """The face's paint at (x, y): red, with the white of the dance's own marks."""
    X, Y = np.abs(x), y * 1.72; C = np.tile(srgb(RED), (len(x), 1)); w = np.zeros(len(x)); s = lambda d, e=0.026: smoothstep(e, -e, d)
    e = np.hypot((X - EYE[0]) / EYEH[0], (y - EYE[1]) / EYEH[1]); g = np.degrees(np.arctan2((y - EYE[1]) * 1.72, X - EYE[0]))
    w = np.maximum(w, s(np.abs(e - 1.44) - 0.15 * smoothstep(0, 60, np.abs(g - 8)), 0.05))                                          # the ring round each eye, open to the temple
    w = np.maximum(w, s(X - np.interp(Y, [-0.42, -0.36, 0.1, 0.66], [0.2, 0.21, 0.13, 0.09])) * s(-0.42 - Y) * s(Y - 0.72))        # the nose
    def rays(o, L, near, w0, w1):
        q = np.zeros(len(x)); u, v = X - o[0], Y - o[1]
        for a in L:
            c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); d = u * c + v * z; q = np.maximum(q, s(np.abs(-u * z + v * c) - (w0 + w1 * d)) * s(near - d))
        return q
    w = np.maximum(w, rays((0.0, 0.6), (77, 43), 0.2, 0.03, 0.1) * s(0.66 - Y)); w = np.maximum(w, rays((0.05, -0.34), (-6, -34), 0.26, 0.03, 0.095) * s(-0.02 - 0 * Y + (e < 1.55)) * s(Y + 0.12))
    q = np.hypot(X / 0.46, (Y + 1.62) / 0.66); w = np.maximum(w * s(1.12 - q), np.maximum(s(np.abs(q - 0.84) - 0.15, 0.04), s(q - 0.34, 0.04)))
    C = mix(C, WHITE, w); r = np.hypot(x, y)
    for cx, cy, a, b in ((0.42, 0.5, 0.05, 0.05), (0.58, -0.09, 0.05, 0.075), (0.12, 0.93, 0.13, 0.09), (-0.5, -0.36, 0.035, 0.07), (0.3, -0.78, 0.04, 0.075), (-0.66, 0.42, 0.04, 0.05), (-0.2, -0.9, 0.05, 0.04)):
        C = mix(C, WOODL, s(np.hypot((x - cx) / a, (y - cy) / b) - 1 - 0.25 * np.sin(9 * np.arctan2(y - cy, x - cx)), 0.12))         # where the paint has gone
    m = np.hypot(x / 0.35, (y + 0.445 + 0.075 * (x / 0.35) ** 2) / 0.062); C = mix(C, WOODD, s(m - 1.32, 0.06)); C = mix(C, HOLE, s(m - 1.0, 0.06))
    C = mix(C, WOODD, s(e - 1.13, 0.03)); return mix(C, WOODD, smoothstep(0.945, 0.965, r))


def add_mask(k, share):
    nr, na = 54, 156; r = np.linspace(0.012, 1, nr) ** 0.9; a = np.linspace(0, 2 * math.pi, na, endpoint=False); R, T = np.meshgrid(r, a, indexing="ij"); x, y = R * np.cos(T), R * np.sin(T)
    squeeze = np.where(np.abs(np.cos(T)) > -1, 1 + 0.1 * y - 0.05 * y * y, 1); P = np.stack([x * squeeze * A, -depth(x, y), y * B], -1); C = paint(x.ravel(), y.ravel()).reshape(nr, na, 3); rim = P[-1]; V = [P.reshape(-1, 3)]; K = [C.reshape(-1, 3)]
    grain = 0.5 + 0.5 * np.sin(a * 23 + 2 * np.sin(a * 5))
    for f, d, c in ((1.035, 0.004, WOOD), (1.05, 0.02, WOOD), (1.05, 0.062, WOOD), (1.0, 0.078, WOODD)):
        V.append(rim * (f, 1, f) + (0, d, 0)); K.append(mix(np.tile(srgb(c), (na, 1)), WOODD, smoothstep(0.62, 0.9, grain) * 0.8))
    V, K = np.concatenate(V), np.concatenate(K); n = len(V) // na; idx = np.arange(n * na).reshape(n, na); Z = np.roll(idx, -1, 1); F = np.stack([idx[:-1], idx[1:], Z[1:], Z[:-1]], -1).reshape(-1, 4).tolist()
    V = np.vstack([V, V[:na].mean(0), V[-na:].mean(0)]); K = np.vstack([K, K[0], srgb(WOODD)]); o = n * na; F += [[o, idx[0, i], Z[0, i]] for i in range(na)] + [[o + 1, Z[-1, i], idx[-1, i]] for i in range(na)]
    tint(k, "mask", outward((put(V), F)), K, "body", share=share, surface="shell")
    # the same board just under the paint, for the eyeholes to lie on
    x, y = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 41), indexing="ij"); W = []
    k.add("core", (lambda V, F: (put(np.stack([V[:, 0] * (1 + 0.1 * V[:, 2]) * A * 0.98, np.where(V[:, 1] < 0, -depth(V[:, 0], V[:, 2]) + 0.006, 0.05 * V[:, 1]), V[:, 2] * B * 0.98], 1)), F))(*ell((0, 0, 0), (1, 1, 1), sub=5)), WOODD, "head", surface="shell")


# ==== the dancer =================================================================================================================
# Skeleton: body (0, 0, 0.6), head (0, -0.08, 0.92), legs (+-0.12, 0, 0.25).
def dented(yc, z0, wide, deep):
    """The ring pressed in before the body, so that the cloak stands open there: wide (degrees) and deep at each height."""
    def f(P):
        a = np.degrees(np.arctan2(P[..., 0], yc - P[..., 1])); w = np.interp(P[..., 2], z0, wide); q = np.exp(-(a / w) ** 6); d = np.interp(P[..., 2], z0, deep); return P + np.stack([-P[..., 0] * q * 0.25, q * d, 0 * d], -1)
    return f


def opened(F_, half_, tone=VOID):
    """What of a fall lies inside the opening goes dark: half_ the opening's half angle at shares down the fall."""
    nu, nv = F_.q.shape; a = np.degrees((F_.aj + math.pi) % (2 * math.pi) - math.pi)[:, None]; v = np.linspace(0, 1, nv)[None]; m = smoothstep(1.5, -1.5, np.abs(a) - np.interp(v, *half_)); C = F_.C.reshape(nu, -1, 3)
    C[:, :nv] = mix(C[:, :nv].reshape(-1, 3), tone, m.ravel()).reshape(nu, nv, 3); F_.C = C.reshape(-1, 3); return F_


low = lambda P: smoothstep(0.34, 0.03, P[:, 2])
TRAILS = lambda P: {"body": 1 - 0.85 * low(P), "root": 0.85 * low(P)}


def add_cloak(k):
    r = np.random.RandomState(5)
    # the train, in shade, to the ground
    rows = [(0, 0.07, 0.72, 0.17, 0.1, 0.14), (0, 0.07, 0.6, 0.25, 0.15, 0.2), (0, 0.075, 0.4, 0.31, 0.19, 0.25), (0, 0.08, 0.22, 0.355, 0.22, 0.29), (0, 0.08, 0.1, 0.4, 0.25, 0.33), (0, 0.08, 0.035, 0.455, 0.29, 0.38), (0, 0.08, 0.02, 0.52, 0.33, 0.44)]
    L = fall(30, 0.0, lambda a: (0.985 if abs((a + 180) % 360 - 180) > 38 else 0.9) - r.uniform(0, 0.1), (0.05, 0.072), 0.03, 3, wave=(0.004, 0.012), long=(0.3, 0.4), tip=(0.12, 0.2), end=1.0, curl=(-0.05, 0.05))
    t = Fleece(rows, L, nu=150, nv=34, qmin=0.7, tones=TRAIL, occ=0.03, low=0.2, warp=dented(0.08, [0, 0.4, 0.7], [44, 40, 34], [0.2, 0.17, 0.1])); opened(t, ([0, 1], [40, 47]), "#4C443A").lay(k, "train", "body", share=TRAILS)
    # the second fall, hung with the bells
    rows = [(0, 0.05, 0.8, 0.13, 0.09, 0.13), (0, 0.05, 0.7, 0.21, 0.15, 0.19), (0, 0.055, 0.56, 0.29, 0.21, 0.25), (0, 0.06, 0.42, 0.345, 0.245, 0.285), (0, 0.06, 0.29, 0.375, 0.265, 0.305), (0, 0.06, 0.16, 0.405, 0.28, 0.325)]
    end = lambda a: 1.0 - 0.1 * (abs((a + 180) % 360 - 180) > 110) - r.uniform(0, 0.15)
    L = fall(34, 0.0, end, (0.042, 0.062), 0.027, 7, wave=(0.004, 0.011), long=(0.26, 0.36), tip=(0.12, 0.2), end=1.0, curl=(-0.05, 0.05))
    L += fall(22, 0.0, lambda a: end(a) * r.uniform(0.7, 0.9), (0.038, 0.055), 0.025, 8, a0=6, a1=366, over=0.015, wave=(0.004, 0.011), long=(0.26, 0.36), tip=(0.12, 0.2), end=1.0, lean=(-0.03, 0.03))
    c = Fleece(rows, L, nu=178, nv=42, qmin=0.7, tones=WOOL, occ=0.03, low=0.25, line=0.8, warp=dented(0.06, [0.1, 0.5, 0.86], [32, 29, 24], [0.17, 0.15, 0.08])); opened(c, ([0, 1], [26, 34]), "#4C443A").lay(k, "cloak", "body", share=TRAILS)
    # the mantle over the shoulders
    rows = [(0, 0.05, 1.115, 0.05, 0.05, 0.06), (0, 0.05, 1.105, 0.16, 0.1, 0.14), (0, 0.045, 1.05, 0.27, 0.15, 0.22), (0, 0.04, 0.95, 0.345, 0.2, 0.27), (0, 0.04, 0.82, 0.375, 0.235, 0.295), (0, 0.045, 0.67, 0.388, 0.255, 0.305), (0, 0.045, 0.52, 0.398, 0.265, 0.312)]
    end = lambda a: 0.985 - 0.09 * (abs((a + 180) % 360 - 180) > 120) - r.uniform(0, 0.15)
    L = fall(32, 0.0, end, (0.044, 0.064), 0.028, 11, wave=(0.004, 0.011), long=(0.26, 0.36), tip=(0.12, 0.2), end=1.0, curl=(-0.05, 0.05))
    L += fall(20, 0.0, lambda a: end(a) * r.uniform(0.66, 0.88), (0.04, 0.056), 0.026, 12, a0=6, a1=366, over=0.017, wave=(0.004, 0.011), long=(0.26, 0.36), tip=(0.12, 0.2), end=1.0, lean=(-0.03, 0.03))
    L += fall(13, 0.0, (0.36, 0.56), (0.04, 0.056), 0.025, 13, a0=9, a1=369, over=0.032, wave=(0.004, 0.011), long=(0.26, 0.36), tip=(0.12, 0.18), end=1.0, lean=(-0.04, 0.04))
    s = Fleece(rows, L, nu=184, nv=46, qmin=0.7, tones=WOOL, occ=0.03, low=0.15, line=0.8, warp=dented(0.045, [0.45, 0.8, 1.0], [30, 26, 20], [0.17, 0.13, 0.03])); opened(s, ([0, 0.45, 1], [0, 20, 30]), "#4C443A")
    s.lay(k, "mantle", "body", share=lambda P: (lambda w: {"head": 0.3 * w, "body": 1 - 0.3 * w})(smoothstep(0.85, 1.05, P[:, 2])))
    return t, c, s


def add_body(k):
    """Roots twisted together where a body should be, black between them."""
    k.add("void", ell((0, 0.0, 0.56), (0.15, 0.08, 0.28)), VOID, "body")
    for i, (P, R) in enumerate((([(-0.13, -0.06, 0.2), (-0.11, -0.12, 0.34), (-0.02, -0.145, 0.46), (0.07, -0.13, 0.58), (0.1, -0.1, 0.72)], [0.045, 0.04, 0.036, 0.034, 0.03]), ([(0.13, -0.05, 0.22), (0.12, -0.115, 0.36), (0.05, -0.15, 0.5), (-0.05, -0.14, 0.6), (-0.1, -0.1, 0.74)], [0.04, 0.036, 0.032, 0.03, 0.028]),
                                ([(-0.03, -0.1, 0.24), (0.02, -0.135, 0.4), (-0.06, -0.145, 0.52), (-0.02, -0.14, 0.66), (0.03, -0.1, 0.76)], [0.03, 0.03, 0.028, 0.028, 0.026]), ([(0.05, -0.1, 0.24), (0.11, -0.13, 0.46), (0.06, -0.14, 0.62), (0.0, -0.12, 0.74)], [0.022, 0.022, 0.02, 0.018]), ([(-0.14, -0.08, 0.42), (-0.09, -0.13, 0.5), (-0.08, -0.135, 0.62), (-0.03, -0.12, 0.74)], [0.022, 0.022, 0.02, 0.018]))):
        V, t, u = tress(P, R, None, 1.0, seg=12, per=8); C = mix(np.tile(srgb(ROOT), (len(t), 1)), ROOTL, smoothstep(0.35, 0.8, np.sin(np.arccos(np.clip(u, -1, 1)) * 5 + t * 7)) * 0.75); tint(k, f"root{i}", V, C, "body", surface="leaf")


def add_legs(k):
    T = {1: ie.Turn(20, (0.116, -0.15, 0)), -1: ie.Turn(-24, (-0.122, -0.185, 0))}
    for s, b in ((1, "legR"), (-1, "legL")):
        t = T[s]; add = lambda n, shp, c, **kw: k.add(f"{n}{s}", t.put(shp), c, b, **kw)
        add("thigh", loft([((0, 0.06, 0.42), 0.05, 0.05, 0.05), ((0, 0.03, 0.34), 0.052, 0.052, 0.052), ((0, 0.02, 0.28), 0.046, 0.048, 0.048)], (0, 1, 0)), ROOT)
        add("shin", loft([((0, 0.015, 0.262), 0.045, 0.045, 0.047), ((0, 0.012, 0.2), 0.045, 0.044, 0.048), ((0, 0.018, 0.13), 0.041, 0.04, 0.044), ((0, 0.012, 0.085), 0.042, 0.044, 0.046), ((0, -0.004, 0.05), 0.05, 0.062, 0.05)], (0, 1, 0), sq=2.4), WOOD)
        V, F = loft([((0, 0.012, 0.3), 0.056, 0.058, 0.056), ((0, 0.01, 0.285), 0.062, 0.066, 0.06), ((0, 0.01, 0.255), 0.06, 0.066, 0.058), ((0, 0.01, 0.235), 0.053, 0.056, 0.054)], (0, 1, 0), sq=2.5); add("knee", outward((V, F)), WOODL, fuse=False, surface="shell")
        for i, a in enumerate((-34, 0, 34, 180)):
            d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); g = 0.75 if a == 180 else 1.0; P = [d * 0.02 + (0, 0, 0.044), d * 0.075 * g + (0, 0, 0.05), d * 0.118 * g + (0, 0, 0.034), d * 0.135 * g + (0, 0, 0.026)]
            add(f"toe{i}", tube(P, [0.032, 0.031, 0.026, 0.02]), WOOD); c = d * 0.138 * g
            add(f"claw{i}", tress([c * 0.94 + (0, 0, 0.032), c + d * 0.022 + (0, 0, 0.032), c + d * 0.042 + (0, 0, 0.016), c + d * 0.046 + (0, 0, 0.001)], [0.019, 0.0185, 0.012, 0.002], None, 1.0, seg=9)[0], WOODD, fuse=False, surface="shell")


def mascaron(src, out):
    k = Kit(src, coat="fur"); nod = lambda P: {"head": np.full(len(P), NOD), "body": np.full(len(P), 1 - NOD)}
    add_mask(k, nod); add_legs(k); add_body(k); train, cloak, mantle = add_cloak(k)
    # a shock of fleece behind and over the mask
    rows = [(0, -0.02, 1.215, 0.02, 0.03, 0.03), (0, -0.02, 1.2, 0.075, 0.075, 0.08), (0, -0.01, 1.14, 0.13, 0.11, 0.13), (0, 0.0, 1.06, 0.163, 0.125, 0.165), (0, 0.01, 0.96, 0.185, 0.12, 0.185), (0, 0.02, 0.84, 0.2, 0.11, 0.2)]
    L = fall(17, 0.0, (0.82, 0.98), 0.046, 0.03, 21, tip=0.1, end=1.0, wave=0.004, long=0.3) + fall(12, 0.0, (0.5, 0.64), 0.045, 0.028, 22, a0=8, a1=368, over=0.016, tip=0.1, end=1.0, wave=0.004, long=0.3) + fall(8, 0.0, (0.26, 0.34), 0.042, 0.026, 23, over=0.03, tip=0.08, end=1.0, wave=0.003, long=0.3)
    Fleece(rows, L, nu=100, nv=34, qmin=0.6, tones=WOOL, occ=0.03, low=0.1, line=0.8).lay(k, "shock", "body", share=nod)

    # the apron between the legs
    rows = [(0, -0.13, 0.455, 0.05, 0.03, 0.03), (0, -0.14, 0.44, 0.075, 0.045, 0.035), (0, -0.15, 0.36, 0.098, 0.05, 0.035), (0, -0.155, 0.26, 0.108, 0.052, 0.035), (0, -0.155, 0.15, 0.1, 0.05, 0.035)]
    L = [Lock(a, 0.0, q, 0.036, 0.022, tip=0.12, end=1.0, wave=0.004, long=0.25, phase=a, tone=t, over=o) for a, q, t, o in ((-80, 0.72, 0.2, 0), (-48, 0.84, -0.4, 0), (-16, 0.99, 0.3, 0), (14, 0.94, 0.0, 0), (44, 0.82, -0.3, 0), (78, 0.7, 0.5, 0), (-30, 0.6, 0.6, 0.014), (30, 0.56, 0.1, 0.014), (0, 0.42, -0.3, 0.022), (130, 0.8, 0, 0), (180, 0.9, 0, 0), (230, 0.8, 0, 0))]
    Fleece(rows, L, nu=70, nv=34, qmin=0.5, tones=WOOL, occ=0.03, low=0.2, line=0.8).lay(k, "apron", "body")
    # the cord over it with three bells, and the bells of the second fall's hem
    P = spline([(-0.165, -0.13, 0.56), (-0.12, -0.19, 0.49), (-0.04, -0.215, 0.448), (0.05, -0.215, 0.446), (0.13, -0.195, 0.462), (0.185, -0.14, 0.5)], n=30); k.add("cord", outward(tube(P, [0.0095] * 30, seg=8, per=1)), WOODD, "body", fuse=False, surface="skin")
    for i, (j, c, g) in enumerate(((8, SILVER, 0.92), (14, RUST, 1.18), (20, BRASS, 0.95))):
        la.bell(k, f"cordbell{i}", P[j] + (0, -0.012, -0.024), (0, -0.05, -1), 0.074 * g, 0.034 * g, "body", colours=c)
    for i, (a, c, g, dz) in enumerate(((43, SILVER, 1.12, 0.0), (62, BRASS, 1.05, -0.012), (84, RUST, 1.1, 0.0), (112, SILVER, 1.0, 0.01), (150, BRASS, 1.1, 0.0), (188, SILVER, 1.15, 0.01), (222, RUST, 1.0, 0.0), (254, BRASS, 1.1, 0.0), (290, SILVER, 1.05, -0.01), (314, BRASS, 1.1, 0.0))):
        p = cloak.at(a, 0.8, 0.012, soft=4); d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); c0 = p + d * 0.024 - (0, 0, 0.03 + dz)
        k.add(f"string{i}", outward(tube([p - d * 0.02 + (0, 0, 0.02), p + d * 0.012, c0], [0.0065] * 3, seg=6, per=3)), WOODD, "body", fuse=False, surface="skin"); la.bell(k, f"bell{i}", c0 - (0, 0, 0.012), d * 0.12 + (0, 0, -1), 0.082 * g, 0.038 * g, "body", colours=c, share=TRAILS)
    # the horns
    for s in (1, -1):
        P = [(s * x, y, z) for x, y, z in ((0.085, 0.045, 0.165), (0.125, 0.05, 0.25), (0.185, 0.06, 0.335), (0.262, 0.055, 0.372), (0.33, 0.03, 0.33), (0.366, 0.0, 0.25), (0.41, -0.03, 0.205), (0.462, -0.04, 0.235), (0.482, -0.035, 0.31))]
        la.ram(k, f"horn{s}", list(put(P)), [0.05, 0.053, 0.052, 0.048, 0.041, 0.034, 0.026, 0.016, 0.003], "body", rings=15, upto=0.85, colours=(HORN, HORND), share=nod)
    k.weigh = weigh
    la.build(k, bark, voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.03)
    lay = holes(k); k.eye_states(lay); k.export(out)


def weigh(P, w, b):
    """The mask nods by half, and half goes with the body."""
    h = w[:, b["head"]].copy(); w[:, b["head"]] = h * NOD; w[:, b["body"]] += h * (1 - NOD); return w


def bark(P, C):
    """Grain down the wooden legs."""
    leg = (P[:, 2] < 0.27) * (P[:, 1] < 0.1); g = 0.5 + 0.5 * np.sin(np.arctan2(P[:, 0] - np.sign(P[:, 0]) * 0.128, -(P[:, 1] + 0.1)) * 7 + 9 * P[:, 2]); return mix(C, WOODD, leg * smoothstep(0.72, 0.95, g) * 0.6 * smoothstep(0.05, 0.09, P[:, 2]))


def holes(k):
    """The eyeholes: only darkness, the wood's thickness showing at their outer lower edge; shut, they are boarded in white."""
    D, W, L = srgb(HOLE), srgb(WOOD), srgb(WHITE)
    def look(u, v):
        c = np.tile(D, (len(u), 1)); return mix(c, W, smoothstep(0.0, 0.08, np.hypot(u + 0.13, v - 0.1) - 0.93))
    S = [(s, lu.steady(k, put((s * EYE[0] * A * 1.01, -depth(np.array(EYE[0]), np.array(EYE[1])), EYE[1] * B)), unit(*(M @ np.array((s * 0.16, -1, 0.05)))), (0, 0, 1), 0.0026)) for s in (1, -1)]
    def lay(state):
        f = eye_look(state, look, L, srgb("#4A2E1E"), line=0.17)
        for s, p in S:
            k.decal(p, unit(*(M @ np.array((s * 0.16, -1, 0.05)))), (EYEH[0] * A * 1.04, EYEH[1] * B * 1.04), lambda u, v, s=s: f(u * s, v), eps=0.0125, rings=20, segs=56)
    return lay


if __name__ == "__main__":
    mascaron(*args())
