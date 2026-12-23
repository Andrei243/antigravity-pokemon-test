# Origamurai (No. 2798 of our own, grown from Kartana) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/origamurai.py -- <the export's Origamurai.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2798-Origamurai.jpg) and its three views: Kartana's folded paper
# swordsman, all flat facets and hard edges, folded anew in green and white into a warrior's armour: a helmet with a neck
# guard and two great horns for a crest, yellow eyes in the dark over a white mask, lamed shoulders and skirts, white shins
# that end in points; on each arm a long sword and a second blade behind the elbow; and what a player must see first, the
# scarf, wound at its throat and folded like a fan into a long tail that swings out behind it and ends in a torn flag.
# `fold` (a solid from its corners, toned by facet), `chevron` (a lame bent down its middle) and `paper` (a pleated strip,
# a facet a fold) serve whatever else is folded.
# Joints: body (0, 0, 0.576), head (0, 0, 0.648), arm (0.036, 0, 0.624), leg (0.03, 0, 0.516).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from sculptkit import Kit, ell, hull, srgb, unit, smoothstep, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
tone = sibling("guillotyne").tone
so = sibling("somnarna")

GREEN = ("#4B7F4D", "#6E9F6B", "#38663F")                       # as tone takes them: coat, light, shade
DEEP = ("#3F6F45", "#588C5C", "#2C5135")
WHITE = ("#CACAC5", "#E6E6E1", "#9C9B99")
STEEL = ("#A9AFB7", "#DFE3E8", "#6D737D")
YELLOW, INK = "#F2DE2C", "#14201A"
GLOW = (0.6, 0.55, 0.1)


def fold(b, name, pts, m, bone, mirror=False, merge=2.0, surface="cloth"):
    V, F = hull(pts, merge); b.add(name, (V, F), None, bone, tint=tone(V, F, m), fuse=False, mirror=mirror, surface=surface)


def plate(pts, n, thick):
    """The corners of a flat piece: pts and the same moved back along n."""
    n = unit(*n); P = [np.array(p, float) for p in pts]; return P + [p - n * thick for p in P]


def chevron(b, name, z0, z1, w0, w1, yc, ys, dip, m, bone="body", rise=0.0, back=False, thick=0.016):
    """A lame in two halves that meet in a ridge down the middle: from z0 to z1, w0 wide above and w1 below, its middle yc
    and its sides ys deep, its lower edge drawn down by dip; back: the same behind."""
    g = -1 if back else 1
    for s in (1, -1):
        P = [(0, yc[0] * g, z0), (w0 * s, ys[0] * g, z0 + rise), (w1 * s, ys[1] * g, z1), (0, yc[1] * g, z1 - dip)]; fold(b, f"{name}{'b' if back else ''}{s}", plate(P, (0.25 * s, -g, 0.1), thick), m, bone)


def paper(b, name, G, colours, bone, thick=0.009):
    """A pleated strip: G its two edges (n x 2 x 3), a facet from each fold to the next, colours in turn."""
    G = np.array(G, float)
    for i in range(len(G) - 1):
        q = [G[i, 0], G[i, 1], G[i + 1, 1], G[i + 1, 0]]; n = np.cross(q[1] - q[0], q[3] - q[0]); fold(b, f"{name}{i}", plate(q, n, thick), colours[i % len(colours)], bone, merge=0.5)


# ==== the body ======================================================================================================================
def add_body(b):
    b.add("core", ell((0, 0, 0.69), (0.062, 0.044, 0.09), deform=boxy(3)), DEEP[2], "body")
    # the breastplate, its white fold, and the lames of the belly
    fold(b, "breast", [(x * s, y, z) for s in (1, -1) for x, y, z in ((0.06, -0.05, 0.795), (0.1, -0.03, 0.775), (0.094, -0.036, 0.69), (0.0, -0.082, 0.745), (0.0, -0.076, 0.668), (0.1, 0.03, 0.78), (0.09, 0.034, 0.69), (0.05, 0.056, 0.79), (0.0, 0.062, 0.74), (0.0, 0.058, 0.67))], GREEN, "body")
    for s in (1, -1):
        fold(b, f"diamond{s}", plate([(0, -0.092, 0.728), (0.05 * s, -0.07, 0.697), (0.036 * s, -0.073, 0.681), (0, -0.087, 0.664)], (0.3 * s, -1, 0), 0.02), WHITE, "body")
        fold(b, f"strap{s}", plate([(0.07 * s, -0.058, 0.8), (0.092 * s, -0.05, 0.797), (0.082 * s, -0.063, 0.736), (0.064 * s, -0.069, 0.738)], (0.2 * s, -1, 0.1), 0.016), WHITE, "body")
        fold(b, f"stud{s}", [(0.074 * s + x, -0.071 + y, 0.752 + z) for x, y, z in ((0.007, 0, 0), (-0.007, 0, 0), (0, 0, 0.007), (0, 0, -0.007), (0, -0.007, 0), (0, 0.006, 0))], (YELLOW, "#F8EC80", "#9A8A20"), "body")
    for i, z in enumerate((0.694, 0.663, 0.632)):
        w = 0.083 - 0.007 * i; chevron(b, f"belly{i}", z, z - 0.036, w, w - 0.006, (-0.07 + 0.003 * i, -0.074 + 0.003 * i), (-0.03, -0.034), 0.02, GREEN if i != 1 else DEEP, back=False)
        chevron(b, f"belly{i}", z, z - 0.036, w, w - 0.006, (-0.052, -0.054), (-0.026, -0.03), 0.014, GREEN if i != 1 else DEEP, back=True)
    # the white sash about the waist, folded to a point before it
    chevron(b, "sash", 0.612, 0.572, 0.088, 0.096, (-0.082, -0.092), (-0.03, -0.034), 0.05, WHITE, rise=0.02, thick=0.02); chevron(b, "sash", 0.618, 0.578, 0.088, 0.094, (-0.066, -0.07), (-0.026, -0.03), 0.012, WHITE, rise=0.004, back=True, thick=0.02)
    for s in (1, -1):
        fold(b, f"sashside{s}", plate([(0.086 * s, -0.036, 0.634), (0.09 * s, 0.032, 0.622), (0.1 * s, 0.034, 0.576), (0.1 * s, -0.04, 0.57)], (s, 0, 0), 0.02), WHITE, "body")
        fold(b, f"sashknot{s}", plate([(0.084 * s, -0.046, 0.636), (0.106 * s, -0.036, 0.642), (0.108 * s, -0.04, 0.612), (0.09 * s, -0.05, 0.606)], (0.6 * s, -1, 0), 0.02), WHITE, "body")
    fold(b, "hips", [(x * s, y, z) for s in (1, -1) for x, y, z in ((0.082, -0.034, 0.585), (0.082, 0.036, 0.585), (0.05, -0.04, 0.47), (0.05, 0.04, 0.47))], DEEP, "body")
    # the skirts: two green lames and a white one before and behind, three stepped lames at each side
    for bk in (False, True):
        y = 0.0 if not bk else 0.018
        chevron(b, "tasset0", 0.578, 0.525, 0.046, 0.058, (-0.09 + y, -0.1 + y), (-0.072 + y, -0.084 + y), 0.03, GREEN, back=bk); chevron(b, "tasset1", 0.53, 0.47, 0.056, 0.066, (-0.094 + y, -0.106 + y), (-0.078 + y, -0.09 + y), 0.036, GREEN, back=bk)
        chevron(b, "tasset2", 0.478, 0.425, 0.062, 0.064, (-0.09 + y, -0.104 + y), (-0.074 + y, -0.088 + y), 0.062, WHITE, back=bk)
    for s in (1, -1):
        for y, tag in ((-0.022, "f"), (0.044, "r")):
            for i in range(3):
                t0, t1 = 0.052 * i, 0.052 * i + 0.064; o = unit(0.44 * s, 0, -1); n = unit(s, (-0.62 if tag == "f" else 0.55), 0.44); base = np.array([0.094 * s, y, 0.588]); x = unit(*np.cross(n, o)); g = 0.0035 * (3 - i); hw = 0.036 + 0.0035 * i
                q = [base + o * t0 + x * hw + n * g, base + o * t0 - x * hw + n * g, base + o * t1 - x * (hw + 0.003) + n * (g + 0.006), base + o * t1 + x * (hw + 0.003) + n * (g + 0.006)]; fold(b, f"side{tag}{i}{s}", plate(q, n, 0.014), GREEN if i % 2 == 0 else DEEP, "body")
            p = base + o * 0.145 + n * 0.022 + x * 0.018; fold(b, f"pin{tag}{s}", [p + x * u + o * v + n * w for u in (-0.005, 0.005) for v in (-0.012, 0.012) for w in (-0.01, 0.002)], WHITE, "body")


def add_legs(b):
    A = "leg{s}"
    fold(b, "thigh", [(0.018, -0.044, 0.5), (0.085, -0.036, 0.51), (0.018, 0.044, 0.5), (0.085, 0.044, 0.51), (0.052, -0.066, 0.41), (0.128, -0.044, 0.35), (0.12, 0.046, 0.36), (0.05, 0.044, 0.36), (0.058, -0.058, 0.325), (0.108, -0.05, 0.308), (0.086, 0.036, 0.31)], GREEN, A, True)
    fold(b, "kneeplate", [(0.084, -0.084, 0.362), (0.055, -0.064, 0.32), (0.122, -0.06, 0.33), (0.09, -0.078, 0.27), (0.088, -0.03, 0.33), (0.09, -0.04, 0.275)], WHITE, A, True)
    K, T = np.array((0.09, -0.01, 0.31)), np.array((0.142, -0.022, 0.0)); d = T - K
    fold(b, "shin", [K + (x, y, 0) for x, y in ((-0.032, -0.03), (0.033, -0.026), (0.03, 0.03), (-0.026, 0.028))] + [K + d * 0.32 + (x, y, 0) for x, y in ((-0.03, -0.034), (0.034, -0.03), (0.032, 0.034), (-0.022, 0.03), (0.0, -0.044))] + [K + d * 0.82 + (x, y, 0) for x, y in ((-0.015, -0.017), (0.017, -0.015), (0.014, 0.015), (-0.012, 0.015))], WHITE, A, True)
    fold(b, "point", [K + d * 0.8 + (x, y, 0) for x, y in ((-0.0165, -0.019), (0.0185, -0.017), (0.0155, 0.017), (-0.0135, 0.017))] + [K + d * 0.74 + (0, -0.026, 0), T + (0.006, -0.012, 0.0), T + (-0.007, -0.006, 0.004), T + (0, 0.008, 0.004)], STEEL, A, True, surface="metal")


# ==== the arms: a sword and a second blade on each =====================================================================================
SH, EL, WR = np.array((0.122, 0.0, 0.752)), np.array((0.18, 0.012, 0.628)), np.array((0.196, -0.056, 0.516))


def beam(P, Q, x, y, r0, r1):
    return [P + x * u * r0[0] + y * v * r0[1] for u, v in ((-1, -0.4), (-0.3, -1), (1, -0.5), (1, 0.6), (0.1, 1), (-1, 0.6))] + [Q + x * u * r1[0] + y * v * r1[1] for u, v in ((-1, -0.4), (-0.3, -1), (1, -0.5), (1, 0.6), (0.1, 1), (-1, 0.6))]


def add_arms(b):
    A = "arm{s}"; X, Y = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    fold(b, "upper", beam(SH, EL + (EL - SH) * 0.0, X, Y, (0.03, 0.034), (0.026, 0.028)), GREEN, A, True)
    fold(b, "elbow", beam(EL + (EL - SH) * -0.28 + (0.004, 0, 0), EL + (WR - EL) * 0.18, X, Y, (0.024, 0.026), (0.027, 0.029)), WHITE, A, True)
    fold(b, "fore", beam(EL, WR, X, Y, (0.024, 0.026), (0.017, 0.018)), WHITE, A, True)
    # the guard over the forearm, a long green leaf folded down its middle, its point above the elbow
    d = unit(*(WR - EL)); o = unit(0.86, -0.5, 0.0); o = unit(*(o - d * (o @ d))); x = np.cross(d, o); E = EL + o * 0.022
    for i, s in enumerate((1, -1)):
        fold(b, f"guard{i}", plate([E - d * 0.075 + o * 0.022 + x * 0.012, E - d * 0.012 + x * 0.042 * s + o * 0.0, E + d * 0.085 + x * 0.03 * s, E + d * 0.135 + o * 0.0, E + d * 0.03 + o * 0.022], unit(*(o + x * 0.5 * s)), 0.014), GREEN if s > 0 else DEEP, A, True)
    fold(b, "hand", [WR + p for p in ((0.026, -0.01, 0.02), (-0.024, -0.02, 0.02), (0.02, 0.022, 0.014), (-0.018, 0.022, 0.012), (0.024, -0.042, -0.026), (-0.02, -0.046, -0.022), (0.014, -0.01, -0.042), (-0.012, -0.012, -0.04))], GREEN, A, True)
    # the long sword, down and out before it, its face to the eye; the second blade up behind the elbow
    for name, p, d, L, w, face in (("sword", WR + (0.004, -0.03, -0.022), (0.46, -0.42, -0.86), 0.4, 0.024, (0.6, -0.72, 0.62)), ("blade", EL + (0.02, 0.016, -0.03), (0.42, 0.5, 0.86), 0.235, 0.026, (0.72, -0.62, 0.0))):
        d = unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); e = np.cross(d, n); e = e * (1 if e[2] > 0 else -1); q = lambda t, u, h=0.0: p + d * L * t + e * w * u + n * h
        fold(b, name, [q(0, 0.62), q(0, -0.62), q(0.45, 0.86), q(0.45, -1.0), q(0.84, 0.52), q(0.8, -0.95), q(1.0, -0.06)] + [q(t, u, h) for t, u in ((0.0, 0.1), (0.45, 0.12), (0.8, 0.05)) for h in (0.0105, -0.0105)], STEEL, A, True, surface="metal")
        fold(b, name + "root", [q(t, u, h) for t, u, z in ((-0.03, 0.8, 0.014), (-0.03, -0.8, 0.014), (0.05, 0.9, 0.014), (0.05, -0.9, 0.014), (0.26 if name == "sword" else 0.14, -0.1, 0.0125)) for h in (z, -z)], GREEN if name == "sword" else WHITE, A, True)
    # the shoulder: a white cap and three green lames that step outward
    for y0, tag in ((0.0, ""),):
        base = SH + (0.004, 0, 0.038); o_ = unit(0.62, 0, -0.78); n = unit(0.78, -0.14, 0.62)
        z_ = unit(*np.cross(n, o_))
        fold(b, "cap", [SH + p for p in ((-0.052, -0.05, 0.05), (-0.05, 0.05, 0.05), (0.022, -0.056, 0.05), (0.022, 0.056, 0.05), (0.034, -0.05, 0.016), (0.034, 0.05, 0.016), (-0.05, -0.05, 0.03), (-0.05, 0.05, 0.03))], WHITE, "body", True)
        for i in range(3):
            t0, t1 = 0.044 * i + 0.012, 0.044 * i + 0.07; hw = 0.064 + 0.005 * i; g = 0.004 * (3 - i) + 0.012; q = []
            for t, k_, h in ((t0, hw, g), (t1, hw + 0.004, g + 0.008)):
                q += [base + o_ * t + z_ * k_ * 0.55 + n * h, base + o_ * t - z_ * k_ * 0.55 + n * h, base + o_ * t + z_ * k_ + n * (h - 0.026), base + o_ * t - z_ * k_ + n * (h - 0.026), base + o_ * t + n * (h - 0.034)]
            fold(b, f"sode{i}", q, GREEN if i % 2 == 0 else DEEP, "body", True)
        p = base + o_ * 0.134 + n * 0.024 - z_ * 0.028; fold(b, "sodepin", [p + z_ * u + o_ * v + n * w for u in (-0.0065, 0.0065) for v in (-0.0065, 0.0065) for w in (-0.012, 0.003)], WHITE, "body", True)


# ==== the scarf ======================================================================================================================
def add_scarf(b):
    # wound twice about the throat: a green roll above, a white one that hangs in a point before the breast
    n = 9; a = np.linspace(0, 2 * math.pi, n); f = lambda r, z, dip, yo=0.0: [np.array([math.sin(q) * r * 1.06, yo - math.cos(q) * r, z - dip * max(math.cos(q), 0) ** 2]) for q in a]
    T, M, L, W, E = f(0.074, 0.838, 0.0, -0.004), f(0.106, 0.826, 0.012, -0.008), f(0.102, 0.79, 0.022, -0.006), f(0.118, 0.772, 0.034, -0.004), f(0.096, 0.758, 0.046, -0.004)
    for i in range(n - 1):
        fold(b, f"wrapa{i}", [q[j] for q in (T, M, L) for j in (i, i + 1)], GREEN if i % 2 else DEEP, "body", merge=0.5); fold(b, f"wrapb{i}", [q[j] for q in (L, W, E) for j in (i, i + 1)], WHITE, "body", merge=0.5)
    # the tail: pleats of green and white in a great bend behind its +X shoulder, broad to both of the game's cameras
    O = np.array((0.05, 0.062, 0.0)); e = unit(0.78, 0.62, 0); z = np.array([0, 0, 1.0]); nn = np.cross(e, z)
    C = np.array([(0.0, 0.8), (0.055, 0.842), (0.105, 0.862), (0.155, 0.86), (0.2, 0.84), (0.242, 0.805), (0.276, 0.762), (0.298, 0.712), (0.306, 0.66), (0.298, 0.608), (0.274, 0.562), (0.242, 0.522), (0.212, 0.48), (0.206, 0.43)])
    D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); S = np.stack([-D[:, 1], D[:, 0]], 1); G = []
    for i, (c, d, s) in enumerate(zip(C, D, S)):
        g = 1 if i % 2 else -1; w = 0.043 if i else 0.032; m = c + s * 0.013 * g; h = 0.02 * g * (i > 0); G.append([O + e * p[0] + z * p[1] + nn * h for p in (m + s * w + d * 0.008 * g, m - s * w - d * 0.008 * g)])
    paper(b, "tail", G, (GREEN, WHITE), "body")
    # its end, a broad flag torn into two points
    q = lambda u, v, h=0.0: O + e * u + z * v + nn * h; a0, a1 = G[-1]
    P = [(q(0.205, 0.43, 0.017), q(0.168, 0.4, 0.0)), (q(0.255, 0.385, -0.012), q(0.196, 0.316, 0.012)), (q(0.312, 0.372, 0.016), q(0.262, 0.264, -0.012)), (q(0.362, 0.392, -0.008), q(0.342, 0.256, 0.014))]
    P[0] = (a0 if a0[0] > a1[0] else a1, a1 if a0[0] > a1[0] else a0); paper(b, "flag", P, (GREEN, DEEP), "body", 0.01)
    u, v = P[-1]; m = u * 0.5 + v * 0.5 - e * 0.02
    fold(b, "flagup", plate([u, m, q(0.395, 0.452, 0.0)], np.cross(m - u, q(0.395, 0.452) - u), 0.01), GREEN, "body"); fold(b, "flagdown", plate([v, m, q(0.43, 0.262, 0.0)], np.cross(m - v, q(0.43, 0.262) - v), 0.01), GREEN, "body")


# ==== the head =======================================================================================================================
H = np.array([0.0, -0.012, 0.885])


def add_head(b):
    P = lambda *q: [H + np.array(p, float) for p in q]; S = lambda *q: [H + np.array([x * s, y, z]) for s in (1, -1) for x, y, z in q]
    b.add("face", ell(H + (0, -0.012, -0.012), (0.07, 0.066, 0.058), deform=boxy(2.6)), INK, "head")
    fold(b, "nape", S((0.05, 0.0, -0.07), (0.05, 0.05, -0.07), (0.06, 0.05, 0.0), (0.06, 0.0, 0.0)), DEEP, "head")
    # the mask: white, ridged down the middle, drawn to the chin
    for s in (1, -1):
        fold(b, f"mask{s}", [H + np.array([x * s, y, z]) for x, y, z in ((0, -0.098, -0.021), (0.066, -0.056, -0.013), (0.0, -0.1, -0.05), (0.058, -0.052, -0.04), (0.03, -0.07, -0.078), (0, -0.088, -0.084), (0.05, -0.02, -0.02), (0, -0.03, -0.05))], WHITE, "head")
    # the bowl: eight facets to a peak; its brow a green point with a white fold in it
    ring = lambda r, z, y=0.0, k=8: [H + np.array([math.sin(q) * r, y - math.cos(q) * r * 1.04, z]) for q in (np.arange(k) + 0.5) * 2 * math.pi / k]
    fold(b, "bowl", ring(0.098, 0.028) + ring(0.094, 0.062) + ring(0.066, 0.096) + ring(0.018, 0.118, 0.004), GREEN, "head", merge=0.5)
    for s in (1, -1):
        fold(b, f"brow{s}", [H + np.array([x * s, y, z]) for x, y, z in ((0, -0.134, 0.026), (0.052, -0.1, 0.034), (0.094, -0.056, 0.034), (0, -0.108, 0.082), (0.06, -0.08, 0.068), (0.09, -0.04, 0.056), (0, -0.09, 0.028), (0.07, -0.05, 0.03))], GREEN if s > 0 else DEEP, "head")
        fold(b, f"browfold{s}", [H + np.array([x * s, y, z]) for x, y, z in ((0, -0.14, 0.03), (0.022, -0.126, 0.052), (0, -0.118, 0.088), (0, -0.11, 0.03), (0.018, -0.106, 0.05))], WHITE if s > 0 else GREEN, "head")
    # the neck guard: a flared wall of facets from cheek to cheek, two lames deep
    A = np.radians(np.linspace(62, 298, 8)); g = lambda r, z, q: H + np.array([math.sin(q) * r, 0.004 - math.cos(q) * r * 1.02, z])
    for i, (a0, a1) in enumerate(zip(A, A[1:])):
        for j, (r0, z0, r1, z1) in enumerate(((0.096, 0.034, 0.12, -0.02), (0.112, -0.012, 0.136, -0.066))):
            q = [g(r0, z0, a0), g(r0, z0, a1), g(r1, z1, a1), g(r1, z1, a0)]; fold(b, f"nape{i}{j}", plate(q, np.cross(q[1] - q[0], q[3] - q[0]) * (1 if np.cross(q[1] - q[0], q[3] - q[0]) @ (q[0] - H) > 0 else -1), 0.013), GREEN if (i + j) % 2 else DEEP, "head", merge=0.5)
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); R = lambda *q: [H + np.array(p, float) * m for p in q]
        # the cheek pieces, and the turned-back flaps at the temples: white within, green behind
        fold(b, f"cheek{s}", R((0.084, -0.06, 0.03), (0.104, -0.03, 0.03), (0.076, -0.072, -0.045), (0.098, -0.044, -0.06), (0.086, -0.05, -0.08), (0.074, -0.05, 0.0)), GREEN, "head")
        fold(b, f"flap{s}", R((0.088, -0.074, 0.022), (0.098, -0.066, 0.066), (0.15, -0.066, 0.082), (0.158, -0.06, 0.036), (0.09, -0.062, 0.024), (0.148, -0.052, 0.05)), WHITE, "head")
        fold(b, f"flapback{s}", R((0.098, -0.064, 0.068), (0.15, -0.064, 0.084), (0.132, -0.058, 0.118), (0.158, -0.058, 0.038), (0.176, -0.05, 0.074), (0.12, -0.05, 0.07)), GREEN, "head")
        # the crest: a great horn a side, white with its inner edge folded over in green
        f = -0.108; W = ((0.006, f, 0.056), (0.046, f + 0.008, 0.064), (0.078, f + 0.022, 0.15), (0.16, f + 0.04, 0.27), (0.034, f - 0.014, 0.082), (0.09, f - 0.002, 0.18), (0.028, f + 0.018, 0.06), (0.084, f + 0.038, 0.16), (0.034, f + 0.004, 0.128))
        fold(b, f"horn{s}", R(*W), WHITE, "head", merge=0.5)
        fold(b, f"hornfold{s}", R((0.05, f + 0.008, 0.138), (0.034, f + 0.02, 0.196), (0.159, f + 0.039, 0.272), (0.074, f - 0.004, 0.17), (0.05, f + 0.034, 0.15), (0.046, f + 0.038, 0.19), (0.09, f + 0.002, 0.196)), GREEN, "head", merge=0.5)


def eyes(b, tree, g):
    """Slits of yellow light in the dark between the brow and the mask."""
    E = [so.Face(tree, g(H + np.array([0.0345, -0.07, 0.003])), (0.36, -0.93, 0.0), s) for s in (1, -1)]; half = (0.0365, 0.02); a, h = half
    O = [(u * a, v * h) for u, v in ((-1.0, -0.62), (-0.2, 0.2), (0.55, 0.85), (1.05, 1.05), (0.95, -0.2), (0.3, -0.85), (-0.5, -0.95))]
    look = lambda u, v: ramp(np.hypot(u / a, v / h * 0.8), [(0, "#FFF9B8"), (0.6, "#F8E63C"), (1.2, YELLOW)])
    def lay(state):
        for f, sd in zip(E, "RL"):
            so.eye(b, f, "eye" + sd, state, [(O, look, GLOW, 0.012)], half, INK if state in ("Open", "Fierce") else YELLOW, brow=(0.2, 0.55), line=0.36, fine=0.006, surface="shell")
    sibling("raitenko").states(b, lay)


def ease(ob, share):
    """The arms' and the head's joints lie a hand's breadth under this figure's shoulders and neck: each follows in a share."""
    sibling("aurelias").ease(ob, {"arm": share, "head": 0.7})


def origamurai(src, out):
    k = Kit(src, coat="cloth"); b = Bird(k)
    add_head(b)
    # the head a fifth larger, that its eyes be seen; the crest keeps its size and is carried up with the brow
    g = b.grow((0, 0.0, 0.8), 1.2)
    for p in k.parts:
        if p["name"].startswith("horn"):
            p["V"] = g(H + (0, -0.1, 0.07)) + (p["V"] - g(H + (0, -0.1, 0.07))) / 1.2
    add_body(b); tree = b.skin(0.0055); add_legs(b); add_arms(b); add_scarf(b)
    ease(b.build(voxel=0.0055, smooth=3, band=0.004, wband=0.03), 0.5)
    eyes(b, tree, g)
    for o in bpy.data.objects:
        if o.name.startswith("eyes."):
            ease(o, 0.5)
    k.export(out)


if __name__ == "__main__":
    origamurai(*args())
