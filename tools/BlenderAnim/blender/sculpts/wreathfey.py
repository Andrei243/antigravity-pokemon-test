# Wreathfey (No. 2764 of our own, grown from Comfey) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/wreathfey.py -- <the export's Wreathfey.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2764-Wreathfey.jpg) and its three views: Comfey's lei grown into a
# garland: a great ring of green vines wound on one another, set with flowers of four colours on both its faces; what a
# player must see first, the second ring that hangs within the first; three tails of vine that trail from its foot; and
# at its top the little sprite, a pale green face with lit pink eyes in a ruff of leaves, its hands on the inner ring.
# Joints: body (0, 0, 0.631), head (-0.067, 0, 0.757). It hovers: its lowest point is the export's, 0.097.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, loop, srgb, unit, spline, axes, scroll, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster, petal = sibling("totemsight").cutout, sibling("cerberhound").caster, sibling("musadon").petal
so, ex = sibling("somnarna"), sibling("excavabbit")

VINES = ("#5C8C49", "#6F9F58", "#4B783D", "#659651")
VINES2 = ("#7FA653", "#97BC66", "#6A9146", "#8AB05C")                      # the inner ring's, a lighter and yellower green
CORE, LEAFD, LEAF, LEAFL = "#2E5029", "#44723A", "#5F9450", "#8CBF6C"
FACE, FACEL, INK = "#A6CF88", "#C2E0A4", "#2A3A26"
PINKF, YELLOW, BLUE, WHITEF = ("#DE8291", "#F2AFB6"), ("#EFCB62", "#F8E6A2"), ("#7F82C6", "#ADAEE2"), ("#DDE3E6", "#EEF2F2")
HEARTS = {PINKF: "#F0D060", YELLOW: "#C98A34", BLUE: "#F0D870", WHITEF: "#E9C552"}
C1, R1, T1 = np.array([0.0, 0.0, 0.572]), 0.221, 0.028                    # the great ring: its middle, its line, half its thickness
C2, R2, T2 = np.array([-0.012, 0.0, 0.566]), 0.108, 0.0175                 # and the lesser within it
SHORT = [(0, LEAFD), (0.45, LEAF), (1, LEAFL)]


def on_ring(C, R, deg, y=0.0):
    a = math.radians(deg); return C + np.array([math.cos(a) * R, y, math.sin(a) * R])


def garland(b, name, C, R, T, count, seed, n=66, seg=7, cols=VINES):
    """A ring of vines wound on one another round a dark heart, some one way and some the other, each at its own pace."""
    rs = np.random.RandomState(seed); A = 2 * math.pi * np.arange(n) / n; Vs, Fs, Cs, o = [], [], [], 0
    b.add(name + "core", loop([on_ring(C, R, d) for d in range(0, 360, 12)], T * 0.72, seg=10, per=1), CORE, "body", fuse=False, surface="leaf")
    for i in range(count):
        k = (3, 4, 3, -2, 4, 3, -3, 5)[i % 8]; ph = 2 * math.pi * i / count + rs.uniform(-0.15, 0.15); w = k * A + ph + 0.35 * np.sin(2 * A + i); r = T * (0.8 + 0.1 * np.sin(3 * A + 2 * i) + (0.12 if i % 4 == 3 else 0)); g = T * rs.uniform(0.25, 0.33) if i % 4 else T * 0.38
        P = [C + np.array([math.cos(a) * (R + q * math.cos(x)), q * math.sin(x), math.sin(a) * (R + q * math.cos(x))]) for a, x, q in zip(A, w, r)]
        V, F = loop(P, g, seg=seg, per=1); out_ = np.stack([np.hypot(V[:, 0] - C[0], V[:, 2] - C[2]) - R, V[:, 1]], 1); q = np.hypot(out_[:, 0], out_[:, 1]) / T
        Vs.append(V); Fs += [[j + o for j in f] for f in F]; o += len(V); Cs.append(srgb(cols[i % 4]) * np.clip(0.42 + 0.62 * (q - 0.45) / 0.6, 0.4, 1.12)[:, None])
    b.add(name, (np.vstack(Vs), Fs), None, "body", tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="leaf")


def flower(b, name, p, n, r, col, bone="body", turn=0.0):
    """Five broad round petals, pale at their edge, about a golden heart."""
    p, n = np.array(p, float), unit(*n); x, y = axes(n); Vs, Fs, Cs, o = [], [], [], 0; dark, pale = srgb(col[0]), srgb(col[1])
    for i in range(5):
        a = turn + 2 * math.pi * i / 5; d = x * math.cos(a) + y * math.sin(a); s = np.cross(n, d); d2 = unit(*(d + n * 0.28)); m = np.cross(d2, s)
        V, F = ell((0, 0, 0), (0.37, 0.115, 0.46), sub=2); notch = 1 - 0.16 * np.exp(-(V[:, 0] / 0.13) ** 2) * (V[:, 2] > 0.2); V[:, 2] *= notch
        W = p + d2 * r * 0.5 + (V[:, :1] * s + V[:, 1:2] * m + V[:, 2:] * d2) * r; t = np.clip((V[:, 2] + 0.46) / 0.92, 0, 1)[:, None]
        q = outward((W, F)); Vs.append(q[0]); Fs += [[j + o for j in f] for f in q[1]]; o += len(W); Cs.append(dark * (0.82 + 0.18 * t) * (1 - t ** 2) + pale * t ** 2)
    V, F = outward(ell(p + n * r * 0.12, (r * 0.2,) * 3, sub=2)); Vs.append(V); Fs += [[j + o for j in f] for f in F]; Cs.append(np.tile(srgb(HEARTS[col]), (len(V), 1)))
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="leaf")


def bud(b, name, p, d, r, bone="body"):
    """A closed pink bud on a short stalk, in a green cup."""
    p, d = np.array(p, float), unit(*d); e = p + d * r * 2.4
    b.add(name + "stalk", outward(tube([p - d * r, p + d * r, e], [r * 0.42, r * 0.36, r * 0.42], seg=6, per=2)), VINES[0], bone, fuse=False, surface="leaf")
    V, F = tube([e - d * r * 0.2, e + d * r * 0.7, e + d * r * 1.7, e + d * r * 2.7], [r * 0.5, r * 0.98, r * 0.8, r * 0.1], seg=9, per=3); t = (V - e) @ d / r
    b.add(name, outward((V, F)), None, bone, tint=ramp(t, [(0.2, LEAFD), (0.75, LEAF), (0.9, "#D9798D"), (2.6, "#F0AEB8")]), fuse=False, surface="leaf")


def add_flowers(b):
    P, Y, B, W = PINKF, YELLOW, BLUE, WHITEF
    # on the great ring: where round it, how far in (-1) or out (1) on its face, its size
    front = [(50, 0.1, 0.05, P), (27, 0.2, 0.042, Y), (4, -0.55, 0.031, W), (-14, 0.35, 0.044, B), (-46, 0.0, 0.05, P), (-61, 0.35, 0.034, W), (-78, -0.35, 0.03, B), (-101, 0.1, 0.048, P), (-139, 0.15, 0.044, Y), (-162, 0.0, 0.044, B), (177, 0.35, 0.046, Y), (157, -0.35, 0.033, W), (139, 0.2, 0.04, B), (127, 0.05, 0.04, P), (69, 0.35, 0.03, Y)]
    back = [(104, 0.0, 0.038, W), (78, 0.1, 0.044, P), (48, 0.2, 0.034, B), (14, 0.1, 0.046, Y), (-18, 0.2, 0.046, B), (-40, -0.2, 0.034, P), (-66, 0.1, 0.042, W), (-92, 0.3, 0.038, B), (-118, 0.0, 0.046, P), (-148, 0.2, 0.042, Y), (178, 0.0, 0.044, P), (150, 0.2, 0.036, B), (128, 0.1, 0.046, Y)]
    for tag, L, s in (("f", front, -1), ("k", back, 1)):
        for i, (deg, q, r, c) in enumerate(L):
            a = math.radians(deg); o = np.array([math.cos(a), 0, math.sin(a)]); w = q * math.radians(58); n = o * math.sin(w) + np.array([0, s * math.cos(w), 0]); flower(b, f"{tag}{i}", C1 + o * R1 + n * (T1 * 1.08 + r * 0.1), n, r * 0.86, c, turn=i * 1.3)
    # out on its rim, seen edge on from both sides
    for i, (deg, r, c, y) in enumerate(((33, 0.034, B, 0.2), (12, 0.034, P, 0.3), (-75, 0.034, B, 0.0), (-126, 0.036, Y, -0.2), (-152, 0.036, P, -0.2), (-172, 0.032, B, 0.3))):
        a = math.radians(deg); o = np.array([math.cos(a), y, math.sin(a)]); flower(b, f"rim{i}", C1 + unit(*o) * (R1 + T1 * 0.95), o, r * 0.85, c, turn=i)
    small = [(48, 0.031, P), (-50, 0.028, Y), (-150, 0.03, B)]
    for tag, s in (("s", -1), ("t", 1)):
        for i, (deg, r, c) in enumerate(small if s < 0 else [(20, 0.03, B), (118, 0.03, P), (-90, 0.03, Y)]):
            a = math.radians(deg); o = np.array([math.cos(a), 0, math.sin(a)]); n = unit(*(o * 0.2 + np.array([0, s, 0]))); flower(b, f"{tag}{i}", C2 + o * R2 + n * (T2 * 1.08 + r * 0.1), n, r * 0.92, c, turn=i * 0.9)


def add_sprigs(b):
    """Small leaves, buds and curled tendrils standing out of both rings."""
    rs = np.random.RandomState(21)
    for tag, C, R, T, degs, L in (("a", C1, R1, T1, (62, 40, 20, -4, -27, -36, -70, -88, -112, -131, -146, -167, 169, 148, 60, 12), 0.05),):
        for i, deg in enumerate(degs):
            a = math.radians(deg + rs.uniform(-4, 4)); inner = i >= len(degs) - 0; o = np.array([math.cos(a), 0, math.sin(a)]) * (-1 if inner else 1); t = np.array([-math.sin(a), 0, math.cos(a)]); s = -1 if i % 2 else 1
            p = C + np.array([math.cos(a), 0, math.sin(a)]) * R + o * T * 0.85 + np.array([0, s * T * 0.35, 0]); d = o + t * rs.uniform(-0.7, 0.7) + np.array([0, s * 0.25, 0])
            petal(b, f"leaf{tag}{i}", p, d, (0.3, -1, 0.2), L * rs.uniform(0.85, 1.15), L * 0.52, SHORT, "body", curl=0.06, thick=0.009)
    for i, (deg, d) in enumerate(((44, (0.12, 0, 1)), (118, (-0.05, 0, 1)), (-38, (1, 0, 0.35)), (-148, (-1, 0, -0.1)))):
        a = math.radians(deg); bud(b, f"bud{i}", C1 + np.array([math.cos(a), 0, math.sin(a)]) * (R1 + T1 * 0.9), d, 0.0125)
    a = math.radians(-60); bud(b, "budin", C2 + np.array([math.cos(a), 0, math.sin(a)]) * (R2 - T2 * 0.8), (-0.1, -0.2, 1), 0.009)
    for i, (deg, h) in enumerate(((66, 1), (170, -1), (-32, 1), (-112, -1), (-128, 1))):
        a = math.radians(deg); o = np.array([math.cos(a), 0, math.sin(a)]); p = C1 + o * (R1 + T1 + 0.028); b.add(f"curl{i}", scroll(p, (0.15 * h, -1, 0), -o, 0.0045, 0.0235, 1.35, (0.0042, 0.006), hand=h), VINES[1], "body", fuse=False, surface="leaf")


TAILS = [([(0.17, 0.006, 0.44), (0.196, 0.012, 0.37), (0.178, 0.014, 0.285), (0.105, 0.0, 0.232), (0.0, -0.012, 0.242), (-0.095, -0.018, 0.266), (-0.175, -0.016, 0.24), (-0.212, -0.01, 0.17)], 0.0125, ((0.18, 1), (0.33, 1), (0.47, 1), (0.58, -1), (0.7, 1), (0.8, -1), (0.9, 1)), (0.62, 0.78)),
         ([(0.15, 0.0, 0.425), (0.165, -0.008, 0.35), (0.12, -0.014, 0.275), (0.02, -0.012, 0.216), (-0.07, -0.006, 0.172), (-0.098, 0.0, 0.126), (-0.07, 0.004, 0.111), (-0.042, 0.004, 0.127)], 0.0135, ((0.2, -1), (0.36, 1), (0.5, -1), (0.63, 1)), (0.68,)),
         ([(0.186, 0.0, 0.462), (0.232, 0.006, 0.38), (0.228, 0.01, 0.285), (0.18, 0.012, 0.205), (0.112, 0.004, 0.158), (0.038, 0.0, 0.142), (-0.0, -0.004, 0.152)], 0.0125, ((0.14, 1), (0.3, 1), (0.46, 1), (0.62, 1), (0.76, -1), (0.88, 1)), (0.55, 0.7))]


def add_tails(b):
    for i, (P, r, leaves, buds) in enumerate(TAILS):
        n = 60; L = spline(P, n=n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = r * np.interp(np.linspace(0, 1, n), [0, 0.6, 1], [1.15, 0.95, 0.55])
        V, F = tube(L, R, seg=8, per=1); near = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); up = (V - L[near])[:, 2] / r; b.add(f"tail{i}", outward((V, F)), None, "body", tint=np.clip(srgb(VINES[i]) * (0.92 + 0.2 * np.clip(up, -1, 1))[:, None], 0, 1), fuse=False, surface="leaf")
        for j, (t, s) in enumerate(leaves):
            q = int(t * (n - 1)); o = np.array([-T[q][2], 0, T[q][0]]) * s; petal(b, f"tail{i}leaf{j}", L[q] + o * r * 0.4, T[q] * 0.75 + o * 0.8, (0.2, -1, 0.25), 0.058, 0.028, SHORT, "body", curl=0.05, thick=0.0095)
        for j, t in enumerate(buds):
            q = int(t * (n - 1)); o = np.array([T[q][2], 0, -T[q][0]]); bud(b, f"tail{i}bud{j}", L[q] + o * r * 0.5, T[q] * 0.5 + o, 0.0095)
        e = L[-1]; d = T[-1]
        if i != 1:
            petal(b, f"tail{i}end", e - d * 0.004, d, (0.2, -1, 0.25), 0.05, 0.025, SHORT, "body", thick=0.0095); petal(b, f"tail{i}end2", e - d * 0.012, d + np.array([-d[2], 0, d[0]]) * 0.9, (0.2, -1, 0.25), 0.04, 0.021, SHORT, "body", thick=0.0095)


# ==== the sprite ===================================================================================================================
H, HR = np.array([-0.066, -0.076, 0.752]), np.array([0.075, 0.064, 0.066])


def add_sprite(b):
    P = lambda x, y, z: H + np.array([x, y, z])
    b.add("face", ell(H, HR, deform=lambda V: V * np.stack([1 + 0.07 * np.clip(-V[:, 2], 0, 1) * (V[:, 2] > -0.6), np.ones(len(V)), np.ones(len(V))], 1)), FACE, "head")
    b.add("body", tube([P(0, 0.026, -0.05), P(0.004, 0.034, -0.09), P(0.01, 0.036, -0.118)], [0.03, 0.03, 0.014]), FACE, "head")
    b.add("hand", tube([(0.03, -0.034, 0.678), (0.026, -0.052, 0.66), (0.014, -0.046, 0.643)], [0.013, 0.015, 0.009]), FACEL, "head", mirror=False)
    b.add("hand2", tube([(-0.09, -0.034, 0.678), (-0.076, -0.052, 0.66), (-0.056, -0.046, 0.643)], [0.013, 0.015, 0.009]), FACEL, "head")


def add_leaves(b):
    P = lambda x, y, z: H + np.array([x, y, z]); D = [(0, "#2F5A2C"), (0.5, "#437A3C"), (1, "#5E9A4C")]; M = [(0, LEAFD), (0.5, "#4F8A44"), (1, "#74AE5A")]
    # the crown: rows of broad leaves from the brow back, and round the cheeks and the nape
    for i, (x, a, l) in enumerate(((0.0, 0.0, 0.046), (0.034, 0.5, 0.044), (-0.034, -0.5, 0.044), (0.058, 0.85, 0.048), (-0.058, -0.85, 0.048))):
        petal(b, f"bang{i}", P(x, -0.046 + 0.3 * abs(x), 0.066 - 0.25 * abs(x)), (math.sin(a), -0.42, -math.cos(a)), (0.3 * math.sin(a), -1, 0.4), l, 0.05, M, "head", curl=-0.08, thick=0.012, shape=(0.7, 1.0, 0.95, 0.6, 0.03))
    rows = [("fringe", [(0, 0.045, -0.044, 0.0, 0.085, 0.068), (-0.6, 0.04, -0.038, -0.034, 0.078, 0.062), (0.6, 0.04, -0.038, 0.034, 0.078, 0.062), (-1.2, 0.026, -0.026, -0.056, 0.074, 0.056), (1.2, 0.026, -0.026, 0.056, 0.074, 0.056)], M, 0.1),
            ("crown", [(-0.32, 0.05, -0.012, -0.018, 0.092, 0.068), (0.32, 0.05, -0.012, 0.018, 0.092, 0.068), (-0.9, 0.034, -0.008, -0.048, 0.088, 0.062), (0.9, 0.034, -0.008, 0.048, 0.088, 0.062), (-1.6, 0.004, -0.008, -0.064, 0.076, 0.052), (1.6, 0.004, -0.008, 0.064, 0.076, 0.052)], D, 0.28),
            ("nape", [(0.0, 0.03, 0.036, 0.0, 0.105, 0.072), (-0.7, 0.016, 0.034, -0.034, 0.105, 0.066), (0.7, 0.016, 0.034, 0.034, 0.105, 0.066), (-1.9, -0.03, 0.012, -0.056, 0.084, 0.05), (1.9, -0.03, 0.012, 0.056, 0.084, 0.05)], D, 0.5)]
    for tag, L, tones, back in rows:
        for i, (a, z, y, x, l, w) in enumerate(L):
            d = np.array([math.sin(a), back, math.cos(a)]); n = (0.2 * math.sin(a), -1, 0.35) if back < 0.4 else (0.2 * math.sin(a), 1, 0.4)
            petal(b, f"{tag}{i}", P(x, y, z), d, n, l, w, tones, "head", curl=0.1 if back < 0.3 else 0.16, thick=0.014, shape=(0.55, 0.98, 1.0, 0.68, 0.03), m=7)
    # the back of the head, closed by broad leaves that lie down it
    for i, (x, z, a, l) in enumerate(((0.0, 0.05, 0.0, 0.12), (0.036, 0.04, 0.35, 0.11), (-0.036, 0.04, -0.35, 0.11), (0.0, 0.0, 0.0, 0.1))):
        petal(b, f"backleaf{i}", P(x, 0.052 + 0.006 * (i == 3), z), (math.sin(a), 0.2, -math.cos(a)), (0, 1, 0.2), l, 0.074, M if i == 3 else D, "head", curl=0.12, thick=0.014, shape=(0.5, 0.95, 1.0, 0.7, 0.03))
    # the collar under the chin, its little skirt, and two pale wings of leaf
    for i, (a, l, w) in enumerate(((0.0, 0.056, 0.042), (0.75, 0.054, 0.04), (-0.75, 0.054, 0.04), (1.35, 0.056, 0.038), (-1.35, 0.056, 0.038))):
        petal(b, f"collar{i}", P(math.sin(a) * 0.026, -0.018 + 0.016 * abs(a), -0.052 + 0.006 * abs(a)), (math.sin(a), -0.35, -math.cos(a) - 0.1), (0, -1, 0.5), l, w, D, "head", curl=0.12, thick=0.012)
    for s in (1, -1):
        petal(b, f"wing{s}", P(0.044 * s, 0.022, -0.05), (s, 0.12, -0.08), (0, -1, 0.35), 0.088, 0.05, [(0, LEAF), (0.6, "#8DBE72"), (1, "#B4D896")], "head", curl=0.08, thick=0.011)
    petal(b, "skirt0", P(0.014, 0.012, -0.1), (0.25, -0.25, -1), (0.1, -1, 0), 0.075, 0.044, [(0, LEAF), (0.6, "#8DBE72"), (1, "#B4D896")], "head", curl=0.1, thick=0.012); petal(b, "skirt1", P(0.05, 0.016, -0.096), (0.7, -0.2, -0.75), (0.1, -1, 0), 0.07, 0.042, [(0, LEAF), (0.6, "#8DBE72"), (1, "#B4D896")], "head", curl=0.1, thick=0.012)
    # two sprigs for feelers
    for s, (L, col) in {1: ([P(0.03, -0.01, 0.07), P(0.044, -0.006, 0.098), P(0.068, 0.0, 0.122), P(0.094, 0.004, 0.13)], VINES[1]), -1: ([P(-0.034, -0.01, 0.07), P(-0.05, -0.006, 0.096), P(-0.056, 0.0, 0.12), P(-0.05, 0.004, 0.138)], VINES[1])}.items():
        Q = spline(L, n=15); b.add(f"feeler{s}", outward(tube(Q, np.linspace(0.0095, 0.0065, 15), seg=7, per=1)), col, "head", fuse=False, surface="leaf"); T = np.gradient(Q, axis=0)
        for j, (t, g) in enumerate(((5, 1), (7, -1), (9, 1), (11, -1), (13, 1), (14, 0))):
            d = unit(*T[t]); o = np.array([-d[2], 0, d[0]]) * g; petal(b, f"feeler{s}leaf{j}", Q[t], d * (0.8 if g else 1) + o * 0.9, (0.2, -1, 0.1), 0.042 if g else 0.046, 0.0235, [(0, LEAF), (1, LEAFL)], "head", curl=0.05, thick=0.009)


def add_smile(b, tree):
    at = caster(tree, lambda u, v: (np.array([H[0] + u, -0.5, v]), np.array([0, 1.0, 0])))
    b.add("smile", cutout(at, so.stroke([(-0.016, H[2] - 0.03), (-0.007, H[2] - 0.0355), (0.004, H[2] - 0.0355), (0.013, H[2] - 0.029)], 0.0052), 0.0028, 0.007, 0.006), INK, "head", fuse=False, surface="skin")


OVAL = [(-0.72, 0.42), (-0.3, 0.86), (0.25, 0.94), (0.72, 0.62), (0.92, 0.05), (0.8, -0.56), (0.36, -0.93), (-0.2, -0.94), (-0.68, -0.6), (-0.86, -0.05)]


def eyes(b, tree):
    """The eyes, lit: a rose ring that pales to the middle, laid by hand on a head that stands off the midline."""
    at = [so.Face(tree, H + np.array([0.034 * s, -0.056, -0.002]), (0.44 * s, -0.9, 0.02), 1) for s in (1, -1)]; half = (0.0215, 0.0275); a, h = half
    pts = lambda O, g, s: [(u * a * g * s, v * h * g) for u, v in spline([(*q, 0) for q in O], per=3, closed=True)[:, :2]][::s]
    def look(u, v):
        q = np.hypot(u / a, v / h); return ramp(q, [(0.0, "#FFF6F8"), (0.35, "#FCE3EA"), (0.7, "#F2A6BE"), (1.0, "#E06F95")])
    def lay(state):
        for f, s, sd in zip(at, (1, -1), "RL"):
            L = [(pts(OVAL, 1.17, s), "#B24C74", None, 0.0028), (pts(OVAL, 0.98, s), look, (0.5, 0.36, 0.42), 0.0045), ([(-0.0045 + 0.0062 * math.cos(t), 0.0095 + 0.0072 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)], "#FFFFFF", (0.6, 0.6, 0.6), 0.0062)]
            so.eye(b, f, "eye" + sd, state, L, half, "#7A2C48" if state in ("Open", "Fierce") else INK, brow=(0.3, 0.45 * s), bone="head", line=0.26, fine=0.007)
            if state == "Open":
                w = [(q[0] * a * s, q[1] * h) for q in ((-0.9, 0.66), (-0.3, 1.06), (0.35, 1.12), (0.92, 0.78), (1.36, 0.72))]; b.add("lash" + sd, cutout(f.at, so.stroke(w, 0.0062), 0.0064, 0.006, 0.007), INK, "head", fuse=False, surface="skin")
    sibling("raitenko").states(b, lay)


def wreathfey(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k, 1.0, (0, 0, 0.005))
    add_sprite(b); tree = b.skin(0.0062)
    garland(b, "ring", C1, R1, T1, 13, 1); garland(b, "inner", C2, R2, T2, 9, 5, n=54, seg=6, cols=VINES2)
    add_flowers(b); add_sprigs(b); add_tails(b); add_leaves(b); add_smile(b, tree)
    b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.03)
    eyes(b, tree)
    k.export(out)


if __name__ == "__main__":
    wreathfey(*args())
