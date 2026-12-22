# Cerbanor, the forest stag (Carpathia No. 10060), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cerbanor.py -- <the export's Cerbanor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10060-Cerbanor.jpg) and its brief (CP-dex-2-mountains.md, 60):
# Cerbel grown (cerbel.py, whose frame, spots, cream and mossy feet it keeps): a great russet stag, deep in the chest
# on long clean legs, the head held high and level on a heavy neck with a cream beard of a throat. Its antlers are
# boughs: they go out low and wide, then up, with three tines along them and a crown of four, moss on their upper sides,
# small white flowers, and ivy hanging from them; a faint ring of light lies level between their tines. Round its
# shoulders hangs a wreath: a roll of moss under pointed leaves that comes down to a peak on the breast, vines wound
# through it, sprays of ivy trailing from its edge.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, torus, srgb, smoothstep, unit, spline, sibling, args

c = sibling("cerbel")
m = c.m
mix = c.mix

COAT, BACK, SHADE, CREAM, SPOT = "#AF5C39", "#8E432B", "#8A462D", "#EDDFC2", "#F2E2D2"
NOSE, INK, HOOF, SOCK, GREYIN = "#41322D", "#2A1B18", "#463C32", "#74783F", "#B9A08E"
BARK, BARKD, TIP = "#6E5A46", "#4A3A2E", "#A08C76"
MOSS, MOSSL, MOSSD, LEAF, LEAFL, LEAFD, IVY, IVYL = "#4F6B2C", "#7E9A3E", "#364C22", "#4A6E30", "#6E9440", "#2F4C22", "#2F6040", "#4C8454"
HALO, PETAL = "#F4F6DC", "#FAF7F0"
HT = 0.7
FRONT, BACKC = np.array([0.52, -0.85, 0.3]), np.array([-0.52, 0.85, 0.3])

ROWS = ((-0.25, 0.57, 0.066, 0.115, 0.1), (-0.215, 0.572, 0.1, 0.155, 0.125), (-0.14, 0.568, 0.119, 0.172, 0.13), (-0.01, 0.572, 0.119, 0.148, 0.118), (0.11, 0.582, 0.112, 0.13, 0.12),
        (0.205, 0.583, 0.112, 0.13, 0.125), (0.265, 0.572, 0.092, 0.112, 0.108), (0.302, 0.562, 0.055, 0.074, 0.074))
NECK = [(-0.14, 0.58), (-0.205, 0.68), (-0.255, 0.79), (-0.3, 0.88)]
STAG = ((0.12, 0.17, 0.2, 0.13), (0.02, 0.26, 0.31, 0.21), (-0.12, 0.295, 0.36, 0.245), (-0.27, 0.285, 0.345, 0.225), (-0.41, 0.232, 0.29, 0.17), (-0.55, 0.182, 0.235, 0.13), (-0.69, 0.16, 0.195, 0.112), (-0.79, 0.138, 0.162, 0.1))
HEAD = m.Head((-0.012, -0.325, 0.895), 15, 16, 0.3)
EYE, NRM, HALF = (0.255, -0.33, 0.055), (0.88, -0.45, 0.12), (0.029, 0.0225)
AX = unit(0.96, 0.28, 0); AF = np.array([0.28, -0.96, 0])                       # the antlers' own side and front: a little toward the game's cameras


def lining(u, v):
    return GREYIN if abs(v - 0.05) < 0.34 - 0.12 * abs(((u * 9) % 2) - 1) and 0.2 < u < 0.72 else CREAM


def bough(s):
    """One antler's lines, its beam first: (points, radii), points as (out, ahead, up) from its burr."""
    L = [([(0.0, 0, -0.02), (0.03, -0.004, 0.025), (0.095, -0.014, 0.062), (0.175, -0.018, 0.1), (0.24, -0.01, 0.162), (0.28, 0.006, 0.235), (0.305, 0.016, 0.3), (0.35, 0.012, 0.39)], [0.031, 0.027, 0.0245, 0.0235, 0.0245, 0.027, 0.021, 0.004]),
         ([(0.012, 0.0, 0.012), (0.014, 0.035, 0.07), (0.022, 0.05, 0.125), (0.012, 0.05, 0.168)], [0.021, 0.017, 0.0125, 0.0035]),
         ([(0.075, -0.01, 0.055), (0.076, 0.02, 0.1), (0.066, 0.032, 0.145), (0.05, 0.032, 0.172)], [0.018, 0.015, 0.011, 0.0035]),
         ([(0.17, -0.018, 0.098), (0.155, 0.0, 0.15), (0.158, 0.01, 0.205), (0.172, 0.01, 0.248)], [0.0195, 0.016, 0.0115, 0.0035]),
         ([(0.275, 0.004, 0.225), (0.25, 0.02, 0.3), (0.222, 0.026, 0.365), (0.182, 0.02, 0.41)], [0.022, 0.0185, 0.013, 0.0035]),
         ([(0.285, 0.008, 0.245), (0.287, 0.0, 0.315), (0.278, -0.006, 0.372), (0.283, -0.008, 0.408)], [0.019, 0.016, 0.0115, 0.0035]),
         ([(0.318, 0.016, 0.325), (0.35, 0.02, 0.352), (0.388, 0.014, 0.362)], [0.0135, 0.0105, 0.0035]),
         ([(0.225, -0.012, 0.14), (0.275, -0.004, 0.155), (0.322, 0.006, 0.195), (0.34, 0.01, 0.235)], [0.0165, 0.0145, 0.011, 0.0035])]
    o = HEAD.at(0.115 * s, -0.02, 0.17)
    return [([o + AX * p[0] * s + AF * p[1] + (0, 0, p[2]) for p in P], R) for P, R in L]


def antlers(k):
    rs = np.random.RandomState(6)
    for s, b in ((1, "R"), (-1, "L")):
        L = bough(s)
        V, F = m.melt(k, [tube(P, R, seg=12, per=6) for P, R in L], 0.0085, 2)
        tips = np.array([P[-1] for P, _ in L]); near = np.linalg.norm(V[:, None] - tips[None], axis=2).min(1)
        C = m.ramp(near, [(0.0, TIP), (0.05, TIP), (0.12, BARK), (0.2, BARK)])
        C = mix(C, BARKD, 0.45 * smoothstep(0.2, 0.8, c.mottle(V, 0.05, 3)) + 0.5 * smoothstep(0.1, 0.02, np.linalg.norm(V - L[0][0][0], axis=1)))
        m.tint(k, f"antler{b}", (V, F), C, "head", surface="shell")
        # moss heaped along the upper sides of the bough and the lower half of its tines
        balls = []
        def heap(P, R, a0, a1, step, big):
            Q = spline(P, n=60); W = np.interp(np.linspace(0, len(R) - 1, 60), np.arange(len(R)), R); i = a0 * 59
            while i < a1 * 59:
                q = Q[int(i)]; w = W[int(i)]
                for _ in range(2):
                    d = unit(rs.uniform(-0.8, 0.8), rs.uniform(-0.8, 0.8), 0.75); balls.append((q + d * w * 0.72, w * rs.uniform(*big)))
                i += step
        heap(*L[0], 0.2, 0.86, 1.6, (0.62, 0.95))
        for j, (a0, a1) in ((1, (0.15, 0.5)), (2, (0.15, 0.5)), (3, (0.1, 0.55)), (4, (0.05, 0.4)), (5, (0.05, 0.3)), (7, (0.1, 0.5))):
            heap(*L[j], a0, a1, 3.5, (0.65, 0.9))
        V, F = m.melt(k, [ell(p, (r, r, r), sub=2) for p, r in balls], 0.0078, 1)
        g = c.mottle(V, 0.055, 5)
        C = mix(mix(np.tile(srgb(MOSS), (len(V), 1)), MOSSL, smoothstep(0.15, 0.75, g)), MOSSD, smoothstep(-0.3, -0.9, g))
        m.tint(k, f"moss{b}", (V, F), C, "head", surface="leaf")
        ivy(k, b, s, L)


def trail(b, P, size, light=IVYL, dark=IVY, r=0.0035, every=0.036, first=0.02):
    """A stem of ivy along P with leaves to either side of it, smaller toward its end, seen from both of the game's cameras."""
    Q = spline(P, per=8); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); at, i = first, 0
    b.stalk(P, [r] * (len(P) - 1) + [r * 0.5], LEAFD, seg=6, per=4)
    while at < s[-1] + 0.001:
        p = np.array([np.interp(at, s, Q[:, j]) for j in range(3)]); e = 1 if i % 2 else -1; z = size * (1 - 0.45 * at / s[-1])
        d = np.array([0.853, 0.522, 0]) * e * 0.9 + (0, 0, -0.65); f = FRONT if i % 4 < 2 else BACKC
        b.ivy(p, d, z, light if i % 3 else LEAFL, dark if i % 3 else LEAF, face=FRONT)
        b.ivy(p + BACKC * 0.004, d, z, light, dark, face=BACKC)
        at += every * (1 - 0.25 * at / s[-1]); i += 1
    return b


def ivy(k, b, s, L):
    """Ivy hanging from an antler, a loop of vine, and white flowers in the moss."""
    v = c.Bunch(); Q = spline(L[0][0], n=60); T3 = spline(L[7][0], n=20)
    for i, long, sway in ((40, 0.2, 0.02), (31, 0.27, -0.015)) if s > 0 else ((41, 0.27, -0.02), (30, 0.18, 0.02)):
        p = Q[i] + AF * 0.018 + AX * s * 0.018
        trail(v, [p, p + AX * s * 0.018 + (0, 0, -long * 0.3), p + AX * sway + (0, 0, -long * 0.68), p + AX * (s * 0.012 - sway) + (0, 0, -long)], 0.04, every=0.036)
    a, z = Q[38] + AF * 0.02, Q[22] + AF * 0.02
    trail(v, [a, a * 0.7 + z * 0.3 + (0, 0, -0.08), a * 0.3 + z * 0.7 + (0, 0, -0.085), z], 0.028, every=0.05)
    for j in (Q[18], Q[43], spline(L[1][0], n=20)[7], T3[10]):
        for f in (FRONT, BACKC):
            v.flower(j + unit(*f) * 0.028 + (0, 0, 0.006), f, 0.0235, None, PETAL, "#E6E6D8", "#E4C85A", count=5, wide=0.74)
    v.put(k, f"ivy{b}", "head")


def mantle(tree, turn, t):
    """A point on the hide of the shoulders under the wreath: turn degrees round from straight ahead, t from its upper
    edge (0) to its lower (1). It lies high at the withers and comes down to a peak on the breast."""
    a = math.radians(turn); front = max(math.cos(a), 0) ** 1.3
    z0 = 0.755 - 0.085 * (0.5 + 0.5 * math.cos(a)); z1 = 0.655 - 0.135 * front - 0.03 * abs(math.sin(a)) ** 2
    z = z0 + (z1 - z0) * t; y = float(np.interp(z, [0.45, 0.58, 0.68, 0.79], [-0.13, -0.14, -0.19, -0.245])) if front > 0 else float(np.interp(z, [0.6, 0.7, 0.79], [-0.12, -0.17, -0.22]))
    back = max(-math.cos(a), 0) ** 0.7                                          # behind, it is laid over the withers from above
    d = unit(math.sin(a) * (1 - 0.35 * back), -math.cos(a), 1.7 * back); o = np.array([0, y + back * (0.02 + 0.1 * t), z - 0.06 * back]); h = tree.ray_cast(Vector(o + d * 0.5), Vector(-d)); n = unit(*(np.array(h[1]) + d * 0.6))
    return np.array(h[0]), n


def wreath(k, tree):
    """The wreath: a roll of moss, pointed leaves over it row on row, vines and ivy."""
    rs = np.random.RandomState(11); balls = []
    for i in range(34):
        a = 360 * i / 34
        for t, r in ((0.12, 0.03), (0.42, 0.037), (0.72, 0.032)):
            p, n = mantle(tree, a + 5 * t, t); balls.append((p + n * r * 0.35, r * rs.uniform(0.85, 1.1)))
    V, F = m.melt(k, [ell(p, (r, r, r), sub=3) for p, r in balls], 0.011, 2)
    g = c.mottle(V, 0.075, 7)
    m.tint(k, "roll", (V, F), mix(mix(np.tile(srgb(MOSS), (len(V), 1)), MOSSL, smoothstep(0.25, 0.8, g) * 0.8), MOSSD, smoothstep(-0.25, -0.9, g)), "body", surface="leaf")
    b = c.Bunch()
    # leaves: the lowest row longest and hanging, each row above laid over it, the topmost standing off the neck
    for t, count, long, wide, lift, out in ((0.84, 26, 0.092, 0.05, -1.0, 0.16), (0.56, 24, 0.08, 0.046, -1.0, 0.34), (0.28, 24, 0.07, 0.042, -1.0, 0.42), (0.05, 22, 0.06, 0.036, 0.6, 0.6)):
        for i in range(count):
            a = 360 * (i + 0.5 * (count % 2) + rs.uniform(-0.25, 0.25)) / count; p, n = mantle(tree, a, t); w = unit(*np.cross((0, 0, 1.0), n))
            d = n * out + w * rs.uniform(-0.28, 0.28) + (0, 0, lift); q = i % 3
            b.leaf(p + n * (0.034 if t > 0.8 or t < 0.1 else 0.05), d, long * rs.uniform(0.9, 1.1) * (1.2 if t > 0.8 and (a < 24 or a > 336) else 1), wide, (LEAFL, MOSSL, LEAF)[q], (LEAF, MOSS, LEAFD)[q], face=n + (0, 0, 0.35), curl=0.15, n=5)
    for i, (a, t, z) in enumerate(((8, 0.62, 0.068), (-22, 0.38, 0.06), (34, 0.35, 0.062), (52, 0.68, 0.058), (78, 0.4, 0.06), (-48, 0.62, 0.058), (112, 0.55, 0.055), (-90, 0.45, 0.06), (-125, 0.6, 0.06), (-160, 0.4, 0.058), (165, 0.6, 0.06), (140, 0.3, 0.05))):
        p, n = mantle(tree, a, t); b.ivy(p + n * 0.062, np.cross((0, 0, 1.0), n) * (0.4 if i % 2 else -0.4) + (0, 0, -1) + n * 0.12, z, IVYL, IVY, face=n)
    for a0, a1, t0, t1, wave in ((-170, 60, 0.1, 0.5, 0.16), (-40, 190, 0.5, 0.08, 0.14)):                                                    # two vines wound through it
        P = [(lambda q: q[0] + q[1] * 0.057)(mantle(tree, a0 + (a1 - a0) * u, t0 + (t1 - t0) * u + wave * math.sin(u * 11))) for u in np.linspace(0, 1, 18)]
        b.stalk(P, 0.0058, LEAFL, seg=7, per=3)
    for a, long, side in ((62, 0.17, 1), (-52, 0.18, -1), (-118, 0.15, -1), (22, 0.13, 1)):                                                       # sprays that trail from its edge
        p, n = mantle(tree, a, 0.8); p = p + n * 0.045
        trail(b, [p, p + n * 0.035 + (0, 0, -long * 0.25), p + n * 0.045 + (0, 0, -long * 0.65), p + n * 0.03 + (0, 0.012 * side, -long)], 0.034, LEAFL, LEAF, every=0.03)
    for a in (74, -70, 128, -140):                                                                                                                      # and sprigs that stand off its shoulder
        p, n = mantle(tree, a, 0.15); p = p + n * 0.03
        b.fern(p, n * 0.8 + (0, 0, 0.75), 0.105, 0.032, LEAFL, LEAF, face=FRONT if n @ FRONT > 0 else BACKC, pairs=4, bend=0.25, r=0.0045)
    b.put(k, "leaves", "body")


def skin(P, C):
    x, y, z = P.T; ax = np.abs(x)
    C = np.tile(srgb(COAT), (len(P), 1))
    C = mix(C, BACK, smoothstep(0.62, 0.695, z) * smoothstep(-0.2, -0.08, y) * 0.8)
    C = mix(C, SHADE, smoothstep(0.46, 0.3, z) * 0.5)
    a = c.about(P, NECK); w = np.interp(z, [0.44, 0.6, 0.78, 0.86], [34, 44, 50, 40])
    C = mix(C, CREAM, smoothstep(w + 5, w - 5, a) * smoothstep(0.4, 0.44, z) * smoothstep(0.835, 0.81, z) * (y < -0.12))
    C = mix(C, CREAM, smoothstep(0.482, 0.455, z + 0.25 * ax) * (y > -0.16) * (y < 0.2) * smoothstep(0.36, 0.4, z) * (ax < 0.086))
    C = mix(C, CREAM, smoothstep(0.066, 0.052, ax) * smoothstep(0.31, 0.36, z) * smoothstep(0.46, 0.44, z))
    C = mix(C, CREAM, smoothstep(0.034, 0.018, ax - 0.5 * np.clip(0.6 - z, 0, 0.12)) * (y > 0.2) * smoothstep(0.37, 0.41, z) * smoothstep(0.625, 0.6, z))
    C = mix(C, SOCK, smoothstep(0.27, 0.17, z)); C = mix(C, HOOF, smoothstep(0.1, 0.04, z) * 0.35)
    q = c.drawn(HEAD, P); f = (q[:, 1] < 0.12) & (np.abs(q[:, 0]) < 0.42) & (q[:, 2] > -0.46) & (z > 0.72)
    C = mix(C, COAT, f * smoothstep(-0.4, -0.36, q[:, 2]))
    C = mix(C, BACK, f * smoothstep(0.1, 0.2, q[:, 2]) * 0.6)
    return mix(C, CREAM, f * smoothstep(-0.5, -0.58, q[:, 1]) * smoothstep(0.03, -0.02, q[:, 2]))


def calm_eye(dark="#1E1614", iris="#6E4A2C", low="#96683C", lid="#8E432B"):
    """A level gaze: a brown eye under a straight upper lid."""
    D, I, G, L = (srgb(q) for q in (dark, iris, low, lid))
    def look(u, v):
        q = np.tile(D, (len(u), 1)); e = np.hypot((u + 0.05) / 0.86, (v + 0.12) / 0.98)
        q[e < 0.88] = I; q[(e < 0.8) & (v < -0.35)] = G; q[np.hypot((u + 0.05) / 0.44, (v + 0.08) / 0.56) < 1] = D
        q[np.hypot((u + 0.3) / 0.2, (v - 0.2) / 0.22) < 1] = (0.94, 0.94, 0.94)
        t = 0.6 - 0.12 * u - 0.1 * u * u; q[v > t] = D; q[v > t + 0.22] = L
        return q
    return look


def cerbanor(src, out):
    k = Kit(src, coat="fur")
    k.add("trunk", c.loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in ROWS], (0, 0, 1), sq=2.15, seg=28), COAT, "body")
    k.add("breast", ell((0, -0.185, 0.525), (0.098, 0.102, 0.135)), COAT, "body")
    k.add("neck", c.loft([((0, -0.1, 0.54), 0.095, 0.11, 0.09), ((0, -0.15, 0.605), 0.1, 0.13, 0.115), ((0, -0.21, 0.7), 0.09, 0.114, 0.104), ((-0.003, -0.262, 0.8), 0.074, 0.092, 0.084)], (0, 1, 0.45)), COAT, "body")
    k.add("nape", c.loft([((-0.003, -0.262, 0.8), 0.074, 0.092, 0.084), ((-0.01, -0.308, 0.878), 0.066, 0.07, 0.068)], (0, 1, 0.45)), COAT, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"blade{b}", ell((s * 0.072, -0.18, 0.55), (0.053, 0.082, 0.14), rot=(-14, s * 4, 0)), COAT, f"leg{b}")
        k.add(f"haunch{b}", ell((s * 0.066, 0.2, 0.525), (0.06, 0.112, 0.146), rot=(14, s * 4, 0)), COAT, f"hind{b}")
    J = {"foreR": ((0.075, -0.175, 0.54), (0.08, -0.182, 0.262), (0.08, -0.174, 0.09), (0.08, -0.192, 0)), "foreL": ((-0.075, -0.19, 0.54), (-0.08, -0.25, 0.27), (-0.08, -0.272, 0.092), (-0.08, -0.294, 0)),
         "hindR": ((0.07, 0.21, 0.58), (0.084, 0.15, 0.445), (0.083, 0.302, 0.342), (0.083, 0.308, 0.097), (0.083, 0.29, 0)),
         "hindL": ((-0.07, 0.19, 0.58), (-0.084, 0.095, 0.445), (-0.083, 0.212, 0.33), (-0.083, 0.16, 0.097), (-0.083, 0.136, 0))}
    for n, j in J.items():
        bone = ("leg" if n[0] == "f" else "hind") + n[-1]
        c.leg(k, n, j, c.FORE if n[0] == "f" else c.HIND, HT, COAT, bone, low=0.048, fine=0.96)
        c.foot(k, "hoof" + n, j[-1], 0.034, 0.053, HOOF, bone)
        k.add("claw" + n, ell(np.array(j[-2]) + (0, 0.025, -0.03), (0.019, 0.0105, 0.017), sub=2), HOOF, bone, fuse=False, surface="shell")
    c.deer_head(k, HEAD, STAG, COAT, NOSE, jowl=0.95)
    tree = m.tree_of(k._fuse(0.0105, 4))
    c.ring(k, HEAD, (0.255, -0.335, 0.03), NRM, (0.0455, 0.037), CREAM, eps=0.003, shape=[(-1.5, -0.85), (-1.0, 0.1), (-0.6, 0.75), (0.0, 1.0), (0.62, 0.84), (1.0, 0.3), (0.98, -0.3), (0.6, -0.78), (0.0, -0.98), (-0.75, -1.0)])
    c.mouth(k, HEAD, tree, INK, line=((-0.815, -0.06), (-0.78, -0.1), (-0.69, -0.12), (-0.59, -0.115), (-0.53, -0.1)), r=0.0115)
    for s, b in ((1, "R"), (-1, "L")):
        o = HEAD.at(0.235 * s, 0.02, 0.09); to = c.abreast(HEAD) * s * 0.142 + (0, 0, 0.05)
        k.add(f"earfoot{b}", ell(o - to * 0.03, (0.024, 0.024, 0.024)), COAT, "head")
        c.ear(k, b, o, to, 0.086, HEAD.way(0.25 * s, -1, 0.1) + (0.3, 0, 0.1), ((COAT, SHADE), lining), f"ear{b}")
    # the beard of its throat, in locks that lie down into the wreath
    for i, (a, z, long) in enumerate(((0, 0.79, 0.11), (26, 0.785, 0.1), (-26, 0.785, 0.1), (13, 0.75, 0.1), (-13, 0.75, 0.1), (40, 0.75, 0.09), (-40, 0.75, 0.09))):
        d = unit(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); P = []
        for t in (0, 0.35, 0.7, 1.0):
            q = z - long * t; h = tree.ray_cast(Vector(np.array([0, np.interp(q, [0.58, 0.68, 0.79, 0.88], [-0.14, -0.205, -0.255, -0.3]), q]) + d * 0.4), Vector(-d)); P.append(np.array(h[0]) + d * (-0.007, -0.003, 0.0, 0.01)[(0, 0.35, 0.7, 1.0).index(t)])
        k.add(f"beard{i}", c.tress(P, [0.012, 0.025, 0.021, 0.002], d, 0.28, seg=10)[0], CREAM, "body", fuse=False)
    T, tt, _ = c.tress([(0, 0.285, 0.63), (0.012, 0.325, 0.622), (0.03, 0.352, 0.575), (0.034, 0.352, 0.52)], [0.026, 0.036, 0.034, 0.003], (0.35, 1, 0.3), 0.6, seg=14)
    V = T[0]; mid = np.stack([np.interp(tt, [0, 0.35, 0.7, 1], q) for q in ((0, 0.012, 0.03, 0.034), (0.285, 0.325, 0.352, 0.352), (0.63, 0.622, 0.575, 0.52))], 1)
    m.tint(k, "tail", T, mix(np.tile(srgb(COAT), (len(V), 1)), CREAM, smoothstep(0.004, -0.004, (V - mid) @ unit(0, 1, 0.5)) + smoothstep(0.8, 0.9, tt)), "tail")
    antlers(k)
    ring = torus(HEAD.at(0, -0.03, 0.2) + (0, 0, 0.185), unit(0.045, -0.07, 1.0), 0.16, 0.0058, seg=56, rseg=10)
    k.add("halo", ring, HALO, "head", fuse=False, glow=HALO)
    wreath(k, tree)
    S = [(-0.075, 24, 0.012, 1.2), (-0.055, 44, 0.0105, 1.2), (-0.03, 14, 0.0125, 1.3), (0.0, 34, 0.015, 1.3), (0.012, 58, 0.0115, 1.2), (0.045, 15, 0.0145, 1.3), (0.07, 40, 0.0165, 1.3), (0.095, 62, 0.012, 1.2), (0.12, 22, 0.016, 1.2),
         (0.15, 46, 0.0155, 1.2), (0.185, 27, 0.013, 1.1), (0.205, 60, 0.0145, 1.1), (0.155, 75, 0.011, 1.1), (-0.03, 64, 0.0105, 1.1), (0.225, 38, 0.012, 1.0)]
    c.spots(k, tree, S + [(y + 0.01, -a - 3, r, g) for y, a, r, g in S], 0.565, SPOT, eps=0.0035)
    m.build(k, skin=skin, voxel=0.0092, smooth=4, band=0.012, wband=0.055)
    c.eyes(k, HEAD, EYE, NRM, HALF, calm_eye(), COAT, INK, lash=0.0052, lift=0.0062)
    k.export(out)


if __name__ == "__main__":
    cerbanor(*args())
