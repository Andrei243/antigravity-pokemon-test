# Panusel, the corn-husk doll (Carpathia No. 10041), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/panusel.py -- <the export's Panusel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10041-Panusel.jpg) and its brief (CP-dex-1b, "41. Panusel: the
# corn-husk doll"): a child's doll of dry corn husks. A big round head wrapped in husks from crown to neck, their seams
# running down it, two dark seeds for eyes and no mouth; the silk of the cob for hair, gold at its root and burnt at its ends,
# standing up in tufts and falling to all sides; twine wound at its neck and at its waist, knotted, its ends frayed; thin arms
# of twisted husk tied at the wrists, one lifted; and a skirt of long husks, each by itself and torn, over two husk legs.
#
# torn and dry (a husk's torn end and its colours) are for whoever needs them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

c_ = sibling("clopotel"); s_ = sibling("strigoion")
v_, u_, m, mix, flat = c_.v_, c_.u_, c_.m, c_.mix, c_.flat
TOWARD, RIGHT, UP, Place = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place

HUSK, HUSKLT, TAN, GREEN, HUSKDK, SEAM = "#D8B97E", "#F0DAA6", "#CDA06A", "#BDB970", "#9C7A4A", "#6A4C30"
TWINE = {"rope": "#9A7E58", "ropedk": "#5E4630"}
SILK, SILKLT, SILKDK, BURNT, SEED = "#F0BE46", "#FFE38A", "#DC8E2A", "#A24E1E", "#3E261A"
AT = Place(512, 941, 0.0007, 0.0)


def head(P):
    n = len(P); return {"head": np.full(n, 0.9), "body": np.full(n, 0.1)}


def wrapped(k, at, name, rows, cols, bone, share=None, turn=0.0, swirl=0.4, ribs=5, deep=5.0, nu=150, nv=30):
    """Something wrapped in husks: rows are (px, py, t, how broad across, how deep) down its middle, cols the husks round it, each
    (where its edge is, in degrees from the front toward the picture's right; its colour). Returns its skin."""
    R = np.array(rows, float); q = np.linspace(0, 1, len(R)); T = np.linspace(0, 1, nv); fine = np.linspace(0, 1, 241); L = np.stack([np.interp(T, q, R[:, i]) for i in range(5)], 1)
    for i in (3, 4):                                                                                                         # its sides rounded over its measures
        g = np.interp(fine, q, R[:, i])
        for _ in range(3):
            e = np.pad(g, 12, mode="reflect", reflect_type="odd"); g = np.convolve(e, np.ones(25) / 25, "valid")
        L[:, i] = np.maximum(np.interp(T, fine, g), 1)
    a = np.linspace(-180, 180, nu, endpoint=False); G, H = np.meshgrid(T, a, indexing="ij"); w = (H - turn - swirl * 40 * (G - 0.4) * np.sign(np.sin(np.radians(H * 1.5 + 30)))) ; E = np.array([c[0] for c in cols], float)
    d = (w[..., None] - E + 180) % 360 - 180; past = np.where(d >= 0, d, 999).min(-1); until = np.where(d < 0, -d, 999).min(-1); i = np.where(d >= 0, d, 999).argmin(-1)                   # degrees past a husk's edge, and to the next one
    ply = smoothstep(0, 5, past) * (0.6 + 0.4 * smoothstep(0, 30, until)); fib = np.sin(np.radians(w * 27 + 25 * np.sin(np.radians(G * 200 + i * 80)))) * smoothstep(0, 6, past)
    r = deep * (ply - 0.6) + deep * 0.16 * fib; th = np.radians(H); X, Y, Z = (L[:, j][:, None] for j in range(3)); P = np.array([at(x, y, t) for x, y, t in zip((X + (L[:, 3][:, None] + r) * np.sin(th)).ravel(), np.broadcast_to(Y, th.shape).ravel(), (Z + (L[:, 4][:, None] + r) * np.cos(th)).ravel())])
    C = np.array([srgb(c[1]) for c in cols])[i.ravel()]; f, ps, un = fib.ravel(), past.ravel(), until.ravel(); C = mix(C, HUSKLT, smoothstep(0.35, 0.95, f) * 0.5); C = mix(C, HUSKDK, smoothstep(-0.55, -1, f) * 0.45); C = mix(C, SEAM, np.maximum(smoothstep(6.5, 2.0, ps), smoothstep(2.5, 0, un)) * 0.95); g = G.ravel(); C = mix(C, HUSKDK, np.maximum(smoothstep(0.1, 0, g), smoothstep(0.86, 1, g)) * 0.6)
    F = [[j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu)]; V = np.vstack([P, at(*L[0, :3]), at(*L[-1, :3])]); C = np.vstack([C, srgb(HUSKDK), srgb(HUSKDK)]); n = len(P)
    F += [[n, (i + 1) % nu, i] for i in range(nu)] + [[n + 1, n - nu + i, n - nu + (i + 1) % nu] for i in range(nu)]; S = outward((V, F)); m.tint(k, name, S, C, bone, share=share, surface="leaf"); return S


def twine(k, at, name, y0, y1, w, d, bone, share, tilt=4):
    """Three turns of twine, a knot on the picture's right and two frayed ends."""
    U = at.U
    for j in range(3):
        y = y0 + (y1 - y0) * j / 2; s = 1 + 0.03 * (j == 1); s_.rope(k, f"{name}{j}", [at(511 + w * s * math.sin(q), y + tilt * math.sin(q * 1 + j * 2.1), d * s * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 33)], 9.5 * U, TWINE, bone, share=share)
    x, y = 511 + w * 0.93, (y0 + y1) / 2; t = d * 0.5; V, F = ell(at(x + 8, y, t), (15 * U, 15 * U, 14 * U), sub=2); m.tint(k, name + "knot", (V, F), flat("#7E6242", len(V)), bone, share=share, surface="cloth")
    for j, (L, e) in enumerate((([(x + 6, y - 4, t), (x + 26, y - 14, t + 5), (x + 46, y - 17, t + 6)], -1), ([(x + 6, y + 6, t), (x + 24, y + 16, t + 9), (x + 40, y + 26, t + 12)], 1))):
        P = spline(at.line(L), n=11); s_.rope(k, f"{name}end{j}", P, 7.5 * U, TWINE, bone, share=share)
        for i in (-1, 0, 1):
            V, F = outward(tube([P[-1] - (P[-1] - P[-3]) * 0.3, P[-1] + unit(*(P[-1] - P[-3])) * 9 * U + UP * i * 7 * U, P[-1] + unit(*(P[-1] - P[-3])) * 17 * U + UP * i * 13 * U], np.array((4.2, 3.6, 1.4)) * U, seg=6, per=2)); m.tint(k, f"{name}fray{j}{i}", (V, F), flat("#8A6E4A", len(V)), bone, share=share, surface="cloth")


def add_hair(k, at):
    """The silk: a thatch laid from the crown over the sides and the back of the head, and tufts that spring out of it."""
    rs = np.random.RandomState(8)
    def tone(i, burn=0.72):
        def f(t, g, th):
            C = mix(flat(SILK, len(t)), SILKLT, smoothstep(0.25, 0.0, g) * smoothstep(0.75, 0.3, t) * 0.8); C = mix(C, SILKDK, smoothstep(0.3, 0.9, g) * 0.75 + smoothstep(0.35, burn, t) * 0.5); return mix(C, BURNT, smoothstep(burn, 1.0, t) * 0.9)
        return f
    O = (524, 216, -14)
    def fall(a, out, low, rise):                                                                                               # from the crown over the head's round to its side
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); return [O, (O[0] + s * 52 * out, O[1] - rise, -14 + c * 52 * out), (O[0] - 6 + s * 112 * out, O[1] + 14 - rise * 0.4, -10 + c * 108 * out), (O[0] - 8 + s * 142 * out, O[1] + (low - O[1]) * 0.5, -6 + c * 138 * out), (O[0] - 6 + s * 150 * out, low, -4 + c * 146 * out)]
    for i, a in enumerate(np.concatenate([np.linspace(-62, -292, 19), [-52, -304]])):
        q = abs(a + 177) / 115; low = 392 - 96 * q ** 1.6 + (34 if a < -230 else 0) + rs.uniform(-20, 20); rise = rs.uniform(16, 30); w = rs.uniform(0.85, 1.15)
        v_.stream(k, at, f"thatch{i}", fall(a + rs.uniform(-3, 3), rs.uniform(0.97, 1.05), low, rise), np.array((12, 24, 28, 19, 2)) * w, np.array((11, 16, 15, 10, 1.6)) * w, tone(i, 0.8), "head", share=head, flutes=7, amp=0.3, twist=0.5, n=17, seg=16, surface="fur", full=0.1, face=RIGHT * math.sin(math.radians(a)) + TOWARD * math.cos(math.radians(a)) + UP * 0.5, seed=i * 1.3)
    T = [# tufts: the way they go in the picture, their depth at the end, how broad
         ([(446, 176), (384, 188), (350, 172)], 26, 13), ([(430, 178), (372, 214), (318, 246)], 34, 14), ([(436, 196), (384, 246), (346, 296)], 60, 13), ([(424, 218), (376, 306), (347, 368)], 46, 13), ([(462, 148), (404, 130), (372, 206)], -30, 13), ([(486, 142), (468, 118), (458, 92)], 10, 12), ([(516, 146), (518, 108), (484, 82)], 30, 13), ([(542, 160), (552, 126), (576, 108)], 6, 12), ([(556, 150), (606, 92), (648, 142)], 20, 14), ([(578, 158), (632, 136), (690, 162)], 14, 13), ([(594, 176), (660, 172), (680, 206)], 40, 13),
         ([(604, 188), (676, 214), (721, 186)], 16, 13), ([(608, 196), (680, 218), (738, 254)], 26, 14), ([(612, 206), (690, 236), (730, 298)], 20, 14), ([(618, 216), (690, 262), (704, 352)], 40, 14), ([(622, 228), (668, 300), (652, 410)], 58, 14), ([(626, 226), (654, 340), (704, 384)], 60, 13), ([(574, 206), (606, 262), (642, 318)], 96, 11), ([(470, 196), (430, 222), (408, 268)], 92, 12)]
    T = [([(x * 1.0, y) for x, y in L], z, w * 0.86) for L, z, w in T] + [([(L[j][0] + rs.uniform(-20, 20), L[j][1] + rs.uniform(-16, 22)) for j in range(3)], z - rs.uniform(30, 90), w * 0.74) for L, z, w in T[:17]]
    for i, (L, z, w) in enumerate(T):
        t0 = -14; P = [(O[0] + (L[0][0] - O[0]) * 0.1, O[1], t0), (*L[0], t0 + (z - t0) * 0.35), (*L[1], t0 + (z - t0) * 0.75), (*L[2], z)]; v_.stream(k, at, f"tuft{i}", P, (w * 0.7, w, w * 0.72, 1.4), (w * 0.55, w * 0.72, w * 0.5, 1.2), tone(i + 3), "head", share=head, flutes=5, amp=0.18, twist=0.4, n=17, seg=10, surface="fur", full=0.1, seed=i * 0.9)
    for i, (a, up, r, w) in enumerate(((180, 112, 90, 12), (150, 96, 150, 12), (206, 100, 150, 12), (128, 60, 190, 11), (232, 60, 190, 11), (170, 40, 200, 12), (196, 30, 196, 11), (162, 74, 176, 11), (218, 72, 172, 11), (188, 78, 150, 11), (140, 26, 206, 11), (222, 24, 204, 11))):                                                             # and out behind
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); P = [O, (O[0] + s * r * 0.35, O[1] - up * 0.8, -14 + c * r * 0.35), (O[0] + s * r * 0.8, O[1] - up, -14 + c * r * 0.8), (O[0] + s * r * 1.15, O[1] - up * 0.1 + 20, -14 + c * r * 1.15)]
        v_.stream(k, at, f"spray{i}", P, (w * 0.7, w * 1.1, w * 0.8, 1.4), (w * 0.55, w * 0.75, w * 0.5, 1.2), tone(i + 5), "head", share=head, flutes=5, amp=0.18, twist=0.4, n=17, seg=10, surface="fur", full=0.1, seed=i * 0.7)


def add_arms(k, at):
    U = at.U
    for b, L, cuff, wrist in (("armL", [(470, 474, 22), (432, 500, 44), (402, 540, 60), (368, 540, 74), (346, 512, 84), (338, 502, 88)], [(338, 502, 88), (326, 486, 92), (314, 466, 96)], (339, 503, 88)), ("armR", [(546, 474, 22), (590, 494, 40), (634, 524, 52), (656, 552, 60), (665, 578, 64)], [(664, 578, 64), (674, 600, 67), (683, 630, 70)], (665, 580, 64))):
        x0, x1 = (462, 420) if b == "armL" else (556, 600); share = lambda P, b=b, x0=x0, x1=x1: (lambda q: {b: q, "body": 1 - q})(0.94 * smoothstep(x0, x1, at.back(P)[0]) + 0.02)
        f = lambda t, g, th: mix(mix(flat(HUSK, len(t)), HUSKLT, smoothstep(0.2, 0, g) * 0.5), SEAM, smoothstep(0.35, 0.95, g) * 0.8)
        W = np.interp(np.linspace(0, 1, 6), [0, 0.4, 0.75, 1], [24, 26, 21, 14]); v_.stream(k, at, "sleeve" + b, L, W, W * 0.9, f, b, share=share, flutes=8, amp=0.16, twist=1.5, n=26, seg=28, surface="leaf", full=0.1)
        D = np.array(at(*cuff[-1])) - np.array(at(*cuff[0])); L_ = np.linalg.norm(D); D /= L_; e1 = unit(*np.cross(D, TOWARD)); e2 = np.cross(D, e1); nu = 40; a = np.linspace(0, 2 * math.pi, nu, endpoint=False); rows = []; fold = np.sin(a * 5 + 1) * 0.16 + np.sin(a * 11) * 0.07; hem = 1 + 0.07 * np.sin(a * 3 + 2) + 0.08 * np.sin(a * 7 + 1)
        for q, r in ((-0.06, 13), (0.2, 16), (0.5, 24), (0.8, 31), (1.0, 34), (0.97, 30), (0.6, 20), (0.3, 8)):
            rows.append(np.array(at(*cuff[0])) + D * (L_ * q * np.where(q > 0.4, hem, 1))[:, None] + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None] * 0.8) * (r * U * (1 + fold * min(1, max(0, q)) * 1.6))[:, None])
        P = np.vstack(rows); F = [[j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i] for j in range(7) for i in range(nu)] + [[7 * nu + i for i in range(nu)]]; j = np.repeat(np.arange(8), nu); fo = np.tile(fold, 8); C = mix(mix(flat(HUSK, len(P)), HUSKLT, smoothstep(0.05, 0.2, fo) * 0.6), SEAM, smoothstep(-0.04, -0.2, fo) * 0.7); C = mix(C, SEAM, (j >= 6) * 0.85); C = mix(C, HUSKDK, (j == 0) * 0.6); m.tint(k, "cuff" + b, outward((P, F)), C, b, share=share, surface="leaf")
        o = np.array(at(*wrist)); s_.rope(k, "tie" + b, [o + D * (i * 0.0016 - 0.003) + (e1 * math.cos(i) + e2 * math.sin(i)) * 17 * U for i in np.linspace(0, 4 * math.pi, 40)], 6.5 * U, TWINE, b, share=share)


def torn(seed):
    """A husk's torn end: it splits into points, and nicks run up its edges."""
    rs = np.random.RandomState(seed); c = [(rs.uniform(0.6, 0.93), rs.uniform(0.08, 0.13), rs.uniform(0.3, 0.6), i % 2) for i in range(4)]
    def f(A, B):
        r = np.ones_like(A)
        for a, w, d, side in c:
            r -= np.where((B > 0) == bool(side), d * np.clip(1 - np.abs(A - a) / w * np.where(A > a, 2.2, 0.9), 0, 1) * smoothstep(0.4, 0.8, np.abs(B)), 0)
        return np.clip(r, 0.25, 1)
    return f


def dry(base, seed):
    """A husk's colours: fibres down it, its edges in shadow, darker at its foot and its torn end."""
    def f(a, b):
        s = np.sin(b * 11 + 0.8 * np.sin(a * 5 + seed) + seed); C = mix(flat(base, len(a)), HUSKLT, smoothstep(0.2, 0.95, s) * 0.6); C = mix(C, HUSKDK, smoothstep(-0.4, -0.95, s) * 0.6); C = mix(C, HUSKDK, smoothstep(0.3, 0.0, a) * 0.6 + smoothstep(0.8, 1.0, a) * 0.4); return mix(C, SEAM, smoothstep(0.78, 0.96, np.abs(b)) * 0.75)
    return f


def add_skirt(k, at):
    rs = np.random.RandomState(4); U = at.U; face = lambda th: RIGHT * math.sin(math.radians(th)) + TOWARD * math.cos(math.radians(th)) + UP * 0.35

    def lay(name, th, y0, foot, r0, r1, w, col, seed, kick=0.0, turn=0.0):
        t = np.linspace(0, 1, 7); Y = y0 + (foot - y0) * t; R = r0 + (r1 - r0) * t ** 1.05 + kick * t ** 4; T = np.radians(th + turn * t ** 2); P = [at(508 + r * math.sin(a), y, r * 0.92 * math.cos(a)) for r, y, a in zip(R, Y, T)]; v_.petal(k, at, name, None, face(th + turn * 0.4), w, dry(col, seed * 1.7), "body", points=np.array(P), prof=((0, 0.4), (0.25, 0.78), (0.5, 1.0), (0.72, 0.94), (0.86, 0.66), (0.95, 0.3), (1, 0.03)), cup=-0.24, edge=torn(seed), na=30, nb=11, thick=5, lining=HUSKDK, step=(3, 5), surface="leaf", wave=0.05, under=0.45)
    for i in range(10):                                                                                                       # the under husks
        th = 18 + 36 * i + rs.uniform(-5, 5); lay(f"under{i}", th, 590, 888 + rs.uniform(-26, 24), 48, 168 + rs.uniform(-10, 10), 46, (TAN, HUSKDK, HUSK)[i % 3], i + 3)
    for i, (th, foot, r1, w, col, kick, turn) in enumerate(((-24, 876, 150, 54, HUSK, 0, -10), (14, 938, 96, 46, GREEN, 0, 4), (44, 886, 178, 56, TAN, 0, 8), (74, 804, 226, 52, GREEN, 26, 6), (-58, 872, 218, 54, HUSK, 14, -8), (-88, 762, 206, 44, HUSK, 40, -6), (104, 852, 236, 50, HUSK, 26, 10), (134, 866, 206, 56, TAN, 10, 6), (164, 900, 178, 56, HUSK, 0, 4), (196, 912, 172, 56, GREEN, 0, -4), (227, 878, 200, 56, HUSK, 8, -6), (-110, 846, 226, 52, TAN, 20, -8))):
        lay(f"over{i}", th, 582, foot, 58, r1, w, col, i + 21, kick, turn)
    for i, (th, L) in enumerate(((66, [(560, 640), (650, 770), (706, 850), (724, 912)]), (84, [(576, 640), (690, 780), (738, 840), (788, 857)]), (-64, [(440, 760), (368, 850), (348, 894), (304, 911)]), (-40, [(450, 780), (414, 872), (376, 906), (330, 904)]))):                     # strands torn off them
        z = 70 * math.cos(math.radians(th)) + 12; v_.stream(k, at, f"strand{i}", [(x, y, z + 20 * j) for j, (x, y) in enumerate(L)], (9, 9, 7, 1.4), (6, 6, 5, 1.2), lambda t, g, a: mix(flat(HUSK, len(t)), HUSKDK, smoothstep(0.4, 1, t) * 0.8), "body", flutes=3, amp=0.05, twist=0.2, n=16, seg=8, surface="leaf")
    for b, L in (("legL", [(478, 640, 10), (470, 760, 24), (460, 870, 36), (456, 922, 42)]), ("legR", [(548, 640, 6), (572, 760, 16), (600, 870, 26), (622, 924, 32)])):
        f = lambda t, g, th: mix(mix(flat(TAN, len(t)), HUSKLT, smoothstep(0.2, 0, g) * 0.4), SEAM, np.maximum(smoothstep(0.35, 0.95, g) * 0.75, smoothstep(0.96, 1, t) * 0.6)); v_.stream(k, at, "shin" + b, L, (30, 28, 25, 24), (28, 26, 23, 22), f, b, share=lambda P, b=b: (lambda q: {b: q, "body": 1 - q})(smoothstep(660, 760, at.back(P)[1]) * 0.95), flutes=9, amp=0.2, twist=0.3, n=20, seg=36, surface="leaf", full=0.1)


def look(u, v):
    C = mix(flat("#38200F", len(u)), "#7A4A2C", smoothstep(-0.1, -0.95, v) * 0.9); C[np.hypot(u, v) > 0.88] = srgb("#24140B"); C[np.hypot((u + 0.3) / 0.27, (v - 0.4) / 0.25) < 1] = (1, 1, 1); return C


def panusel(src, out):
    k = Kit(src, coat="leaf"); at = AT; U = at.U
    H = wrapped(k, at, "wrap", [(518, 208, 0, 24, 22), (518, 218, 0, 66, 60), (518, 240, 0, 98, 90), (518, 278, 0, 120, 112), (518, 322, 0, 127, 119), (518, 362, 0, 116, 110), (516, 398, 0, 90, 86), (513, 426, 0, 64, 62), (511, 452, 0, 56, 54)],
                [(-66, HUSK), (-17, HUSKLT), (27, HUSK), (50, TAN), (78, HUSK), (112, GREEN), (150, HUSK), (190, TAN), (228, HUSK), (258, GREEN)], "head", head, swirl=0.35, deep=7)
    wrapped(k, at, "trunk", [(511, 440, 0, 54, 52), (510, 462, 0, 66, 60), (508, 500, 0, 80, 72), (507, 545, 0, 83, 76), (508, 580, 0, 74, 70), (509, 606, 0, 68, 64)], [(-62, HUSK), (-34, HUSKLT), (-8, HUSK), (16, GREEN), (40, HUSK), (78, TAN), (120, HUSK), (165, GREEN), (205, HUSK), (250, TAN)], "body", swirl=0.2, deep=4, nv=18, nu=120)
    tree = m.tree_of(H); neck = lambda P: {"head": np.full(len(P), 0.55), "body": np.full(len(P), 0.45)}
    twine(k, at, "neck", 434, 458, 62, 60, "body", neck); twine(k, at, "waist", 584, 610, 78, 74, "body", None)
    add_skirt(k, at); add_arms(k, at); add_hair(k, at); u_.build(k, None)
    c_.round_eyes(k, tree, at, ((436, 336), (531, 340)), (21, 28), look, "#E3CA94", SEED, "head", line=0.17, share=head)
    k.export(out)


if __name__ == "__main__":
    panusel(*args())
