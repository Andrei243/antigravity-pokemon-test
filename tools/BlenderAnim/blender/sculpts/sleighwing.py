# Sleighwing (No. 2225 of our own, grown from Delibird) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sleighwing.py -- <the export's Sleighwing.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2225-Sleighwing.jpg) and its three views: Delibird grown up into the
# post's own flier: a tall crimson bird, white in the face and down the breast as Delibird's beard was, with a hooked
# beak, orange at its root and slate at its point, black eyes under a white brow, a shock of crest swept back; flying
# goggles pushed up over its brow; a thick scarf in blue and white, its ends hanging at one side; wings half open whose
# long feathers turn to ice below a ragged line; a brown satchel on its hip, where Delibird dragged its tail for a sack,
# on a strap from the other shoulder; a fan of a tail tipped with white; and orange feet with claws.
# The skeleton: body (0, 0, 0.354), arm (0.13, 0, 0.425), head (0, 0, 0.496), tail (0, 0.12, 0.26), leg (0.08, 0, 0.153).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, hull, loop, sheet, srgb, inside, smoothstep, unit, spline, on_ell, boxy, tri, outward, sibling, args

g_ = sibling("glacirune")
vane, ramp, Wing, cast = g_.vane, g_.ramp, g_.Wing, g_.cast
lock = sibling("lancerow").lock
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

CRIMSON, DEEP, LIGHT, WHITE, SHADE = "#AE4052", "#832D43", "#C65C66", "#EDF5F9", "#C4C9DE"
ICE, ICE2, ICE3, FROST = "#8FC9E6", "#BDE3F2", "#6FAFD6", "#F4FCFF"
BLUE, SCARFW = "#4C80BC", "#EAF4F8"
BAG, BAG2, STRAP, BUCKLE = "#8F745A", "#77604E", "#4B463F", "#9A9CA6"
LEG, CLAW, SLATE, SLATE2, ROOT = "#E9994E", "#8A4E32", "#8296A2", "#5E7080", "#EFA44A"
LENS, LENS2, RIM, LEATHER, BRASS, INK = "#4E9C8A", "#9FDCC4", "#8F919E", "#6E5434", "#C69A52", "#17151C"

H, HR = np.array([0, -0.012, 0.708]), np.array([0.116, 0.112, 0.108])


class Post(g_.Bird):
    """The birds' kit on a skeleton whose wings hang on its arms."""

    def add(self, name, shape, colour, bone, tint=None, **kw):
        g_.Bird.add(self, name, shape, colour, bone.replace("wing", "arm"), tint=tint, **kw)


def add_body(b):
    b.add("trunk", ell((0, 0.018, 0.35), (0.152, 0.142, 0.195)), CRIMSON, "body")
    b.add("breast", ell((0, -0.026, 0.4), (0.137, 0.122, 0.165)), CRIMSON, "body")
    b.add("hip", ell((0, 0.03, 0.245), (0.142, 0.13, 0.105)), CRIMSON, "body")
    b.add("neck", tube([(0, 0.0, 0.5), (0, -0.006, 0.6), H], [0.115, 0.1, 0.1], seg=20), CRIMSON, "head")
    b.add("head", ell(H, HR), CRIMSON, "head")
    b.add("cheek", ell(H + (0.043, -0.042, -0.038), (0.066, 0.064, 0.056)), CRIMSON, "head", mirror=True)
    b.add("shoulder", ell((0.122, 0.018, 0.49), (0.06, 0.07, 0.07)), CRIMSON, "arm{s}", mirror=True)
    b.add("thigh", ell((0.083, 0.012, 0.19), (0.07, 0.078, 0.078)), CRIMSON, "leg{s}", mirror=True)
    b.add("shin", tube([(0.086, 0.01, 0.15), (0.09, 0.012, 0.09), (0.091, 0.008, 0.045)], [0.05, 0.031, 0.026]), WHITE, "leg{s}", mirror=True)
    b.add("rump", ell((0, 0.13, 0.25), (0.07, 0.06, 0.05)), CRIMSON, "tail")
    # the white of the breast, falling to ragged points
    def bib(P):
        th = np.arctan2(P[:, 0], -(P[:, 1] - 0.02))
        q = np.hypot(th / (0.92 + 0.05 * tri(P[:, 2] * 16)), (P[:, 2] - 0.42) / 0.185)
        return inside(q - 1 - 0.035 * tri(th * 2.6 + 0.2) * (P[:, 2] < 0.36), 0.022) * (P[:, 1] < 0.02)
    b.paint(bib, WHITE, on=["trunk", "breast", "hip", "neck", "shoulder"])
    b.paint(lambda P: 0.5 * bib(P) * inside(P[:, 2] - 0.3 + 0.5 * np.abs(P[:, 0]), 0.03), SHADE, on=["trunk", "breast", "hip"])
    # the white of the face: round the cheeks, pointed in between the eyes by the red of the brow
    def face(P):
        q = P - H; th = np.arctan2(q[:, 0], -(q[:, 1] - 0.02)); a = np.abs(th)
        side = a - (1.06 + 0.07 * tri(q[:, 2] * 21 + 0.3))
        top = q[:, 2] - (0.041 - 0.05 * inside(a - 0.17, 0.11) + 0.012 * tri(th * 3.2) + 0.012 * smoothstep(0.4, 0.8, a) - 0.05 * smoothstep(0.85, 1.1, a))
        return inside(side, 0.045) * inside(top, 0.0055) * (q[:, 1] < 0.0)
    b.paint(face, WHITE, on=["head", "cheek", "neck"])
    b.paint(lambda P: 0.45 * face(P) * inside(P[:, 2] - H[2] + 0.075, 0.02), SHADE, on=["cheek", "neck", "head"])
    b.paint(lambda P: 0.7 * inside(0.05 - P[:, 1], 0.05) * inside(P[:, 2] - 0.3, 0.05), DEEP, on=["trunk", "hip"])


def add_coat(b, tree):
    n = 0
    def row(z, a0, a1, count, L, w, colours, bone="body", flick=0.09, lift=0.05):
        nonlocal n
        for i in range(count):
            a = a0 + (a1 - a0) * i / max(count - 1, 1); p, nr = cast(tree, a, z + 0.008 * math.sin(2.3 * i), 0.02)
            if p is None:
                continue
            d = np.array([0, 0, -1.0]); d = unit(*(d - nr * (nr @ d)))
            b.add(f"coat{n}", lock(p - d * L * 0.35 - nr * 0.0055, d + nr * lift, L * (1 + 0.16 * math.sin(1.9 * i + n)), w, 0.02, up=nr, flick=flick), colours[i % len(colours)], bone, fuse=False); n += 1
    # the breast's ragged foot and one row over it
    row(0.27, -30, 30, 5, 0.09, 0.058, (WHITE, "#E2EAF2"))
    row(0.345, -46, 46, 6, 0.095, 0.062, ("#E6EEF5", WHITE))
    # feathered cuffs over the shins
    for i in range(8):
        q = 2 * math.pi * i / 8 + 0.2; o = np.array([math.sin(q), -math.cos(q), 0])
        b.add(f"cuff{i}", lock(np.array([0.087, 0.01, 0.148]) + o * 0.041, (o[0] * 0.18, o[1] * 0.18, -1), 0.062, 0.04, 0.02, up=o, flick=0.06), (CRIMSON, DEEP)[i % 2], "leg{s}", fuse=False, mirror=True)
        b.add(f"sock{i}", lock(np.array([0.091, 0.009, 0.072]) + o * 0.025, (o[0] * 0.3, o[1] * 0.3, -1), 0.04, 0.026, 0.014, up=o, flick=0.04), (WHITE, "#D3DBE8")[i % 2], "leg{s}", fuse=False, mirror=True)
    # points of white at the cheeks' edge
    for i, (z, L) in enumerate(((0.012, 0.05), (-0.022, 0.055))):
        p, nr = cast(tree, 62 - 4 * i, H[2] + z, H[1])
        d = unit(0.55, 0.75, -0.25 - 0.3 * i)
        b.add(f"cheekpt{i}", lock(p - d * 0.02 - nr * 0.004, d, L, 0.036, 0.014, up=nr, flick=0.1), WHITE, "head", fuse=False, mirror=True)
    # the shock of the crest, swept back off the crown
    for i, (x, y, z, d, L, w) in enumerate(((0.0, -0.03, 0.096, (0.05, 1, 0.16), 0.17, 0.085), (0.036, -0.01, 0.086, (0.22, 1, 0.1), 0.165, 0.08), (-0.036, -0.01, 0.086, (-0.18, 1, 0.12), 0.155, 0.08), (0.0, 0.045, 0.08, (0.08, 1, -0.12), 0.15, 0.085),
                                            (0.068, 0.02, 0.054, (0.32, 1, -0.05), 0.145, 0.074), (-0.068, 0.02, 0.054, (-0.28, 1, -0.05), 0.14, 0.074), (0.034, 0.072, 0.042, (0.2, 1, -0.3), 0.125, 0.078), (-0.034, 0.072, 0.04, (-0.2, 1, -0.32), 0.12, 0.078),
                                            (0.074, 0.05, 0.004, (0.4, 1, -0.45), 0.1, 0.062), (-0.074, 0.05, 0.004, (-0.4, 1, -0.45), 0.1, 0.062))):
        b.add(f"crest{i}", lock(H + (x, y, z), d, L, w, 0.03, up=(0, -0.3, 1), flick=0.2), (CRIMSON, "#9A364A", LIGHT)[i % 3 if i < 3 else i % 2], "head", fuse=False)


def add_beak(b):
    P = [H + np.array(p) for p in ((0, -0.088, 0.004), (0, -0.132, 0.006), (0, -0.168, -0.014), (0, -0.184, -0.05), (0, -0.177, -0.086))]
    V, F = tube(P, [0.043, 0.0395, 0.031, 0.0175, 0.002], seg=18, per=6)
    L = spline(P, per=8); t = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1)
    b.add("beak", outward((V * (0.95, 1, 1), F)), None, "head", tint=ramp(t, [(0, ROOT), (0.36, ROOT), (0.44, "#A3A7A2"), (0.55, SLATE), (0.85, SLATE), (1, SLATE2)]), fuse=False, surface="shell")
    b.add("lowbeak", outward(tube([H + np.array(p) for p in ((0, -0.085, -0.034), (0, -0.125, -0.043), (0, -0.152, -0.054))], [0.034, 0.027, 0.011], seg=14, per=4)), SLATE2, "head", fuse=False, surface="shell")
    b.add("nostril", ell(H + (0.026, -0.134, 0.028), (0.0045, 0.0055, 0.0045), sub=2), "#6E431C", "head", fuse=False, mirror=True)
    # the brow: a white feather over each eye, its under edge in shadow
    for i, (off, r, c) in enumerate((((0, 0, 0), 1.0, WHITE), ((0, 0.0015, -0.0105), 0.62, "#3B3646"))):
        B = [H + np.array(p) + off for p in ((0.026, -0.108, 0.018), (0.05, -0.104, 0.032), (0.08, -0.083, 0.047), (0.108, -0.045, 0.056), (0.122, -0.012, 0.066))]
        b.add(f"brow{i}", outward(tube(B, np.array([0.006, 0.0125, 0.0135, 0.0095, 0.0015]) * r, seg=10, per=4)), c, "head", fuse=False, mirror=True)


def add_goggles(b):
    n = unit(0.36, -0.76, 0.5); c = H + np.array([0.053, -0.077, 0.083])
    k = b.k
    k.add("cup", lathe(c, n, [(0, -0.024), (0.044, -0.024), (0.0475, -0.012), (0.0475, -0.002), (0, -0.002)], seg=28), LEATHER, "head", fuse=False, mirror=True, surface="leather")
    k.add("rim", lathe(c, n, [(0.0315, 0.0), (0.0465, -0.003), (0.0465, 0.009), (0.042, 0.0155), (0.034, 0.0155), (0.0315, 0.008), (0.0315, 0.0)], seg=30), RIM, "head", fuse=False, mirror=True, surface="metal")
    V, F = lathe(c, n, [(0, 0.0), (0.033, 0.0), (0.033, 0.009), (0.02, 0.0125), (0, 0.0135)], seg=30)
    x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); u, v = (V - c) @ x / 0.033, (V - c) @ y / 0.033
    # finer glass, for its two streaks of light
    r, a = np.meshgrid(np.linspace(0.001, 1, 11), np.linspace(0, 2 * math.pi, 40, endpoint=False), indexing="ij")
    top = c + (r * np.cos(a) * 0.0325)[..., None] * x + (r * np.sin(a) * 0.0325)[..., None] * y + (0.0135 - 0.0045 * r ** 2)[..., None] * n
    G = [[i * 40 + j, (i + 1) * 40 + j, (i + 1) * 40 + (j + 1) % 40, i * 40 + (j + 1) % 40] for i in range(10) for j in range(40)]
    m = 440; V2 = np.vstack([top.reshape(-1, 3), c[None], ]); G += [[400 + (j + 1) % 40, 400 + j, m] for j in range(40)] + [[j for j in range(40)]]
    q = (np.cos(a) * r * 0.75 - np.sin(a) * r * 0.65).ravel(); q = np.concatenate([q, [9]])
    t = np.maximum(inside(np.abs(q + 0.28) - 0.15, 0.07), inside(np.abs(q - 0.12) - 0.05, 0.05))[:, None]
    b.add("glass", outward((V2, G)), None, "head", tint=srgb(LENS) * (1 - t) + srgb(LENS2) * t, fuse=False, mirror=True, surface="plastic")
    k.add("bridge", tube([H + (-0.02, -0.107, 0.077), H + (0, -0.112, 0.082), H + (0.02, -0.107, 0.077)], [0.0095, 0.0085, 0.0095], seg=10), BRASS, "head", fuse=False, surface="leather")
    # the strap round the head, a brass slide where it meets each cup
    def at(u, v):
        th = 0.75 + (2 * math.pi - 1.5) * u
        z = 0.052 + 0.022 * np.cos(th) + (v - 0.5) * 0.026
        s = np.sqrt(np.clip(1 - (z / HR[2]) ** 2, 0.05, 1))
        return H + np.stack([np.sin(th) * (HR[0] * s + 0.003), -np.cos(th) * (HR[1] * s + 0.003), z], -1)
    k.add("strap", outward(sheet(at, 41, 4, 0.0085)), STRAP, "head", fuse=False, surface="leather")
    k.add("slide", ell(H + (0.1005, -0.043, 0.068), (0.008, 0.0165, 0.0185), rot=(0, 0, 12), deform=boxy(5), sub=3), BRASS, "head", fuse=False, mirror=True, surface="metal")


def add_scarf(b):
    """Two thick turns of a striped scarf, its two ends hanging at the front of the -X side with a fringe."""
    def turn(name, z, R, r, tall, tilt, ph, stripes=9):
        nv = 14; V = []; T = []
        cuts = [(i / 2 + e - ph) / stripes for i in range(2 * stripes) for e in (-0.004, 0.004, 0.13, 0.25, 0.37)]     # a pair of rings at each edge of a stripe
        nu = len(cuts)
        for i in range(nu):
            a = 2 * math.pi * cuts[i]; o = np.array([math.sin(a), -math.cos(a) * 0.98, 0])
            c = np.array([0, -0.006, z + tilt * math.cos(a - 0.5)]) + o * (R + 0.004 * math.sin(3 * a + ph))
            for j in range(nv):
                q = 2 * math.pi * j / nv
                V.append(c + o * math.cos(q) * r + np.array([0, 0, math.sin(q) * tall])); T.append(((a / (2 * math.pi) * stripes + ph) % 1) < 0.5)
        F = [[i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv] for i in range(nu) for j in range(nv)]
        T = np.array(T, float)[:, None]
        b.add(name, outward((np.array(V), F)), None, "body", tint=srgb(BLUE) * T + srgb(SCARFW) * (1 - T), fuse=False, surface="cloth")
    turn("scarf0", 0.572, 0.112, 0.037, 0.034, 0.012, 0.0)
    turn("scarf1", 0.608, 0.101, 0.036, 0.036, -0.014, 0.12)
    for e, (P, w) in enumerate((([(-0.055, -0.128, 0.565), (-0.085, -0.158, 0.51), (-0.112, -0.166, 0.45), (-0.142, -0.176, 0.402)], 0.062), ([(-0.05, -0.128, 0.56), (-0.07, -0.158, 0.49), (-0.078, -0.162, 0.41), (-0.088, -0.17, 0.335)], 0.06))):
        m = 41; L = spline(P, n=m); f = unit(0.25, -0.95, 0.1); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        S = np.cross(T, f); S /= np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(S, T); N *= np.sign(N[:, 1:2]) * -1
        wd = w / 2 * np.linspace(0.75, 1, m)
        sec = [(-1, -0.6), (-1, 0.6), (0, 1.0), (1, 0.6), (1, -0.6), (0, -1.0)]
        V = np.array([L[i] + N[i] * (0.008 * e) + S[i] * wd[i] * a + N[i] * 0.0085 * c for i in range(m) for a, c in sec])
        F = [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for i in range(m - 1) for j in range(6)] + [[5, 4, 3, 2, 1, 0], [m * 6 - 6 + j for j in range(6)]]
        t = ((np.repeat(np.arange(m), 6) / (m - 1) * 2.5 + 0.15) % 1 < 0.5)[:, None]
        b.add(f"end{e}", outward((V, F)), None, "body", tint=srgb(BLUE) * t + srgb(SCARFW) * (1 - t), fuse=False, surface="cloth")
        for i, a in enumerate((-0.78, -0.26, 0.26, 0.78)):
            q = L[-1] + S[-1] * wd[-1] * a + N[-1] * (0.008 * e)
            b.add(f"fringe{e}{i}", outward(tube([q - T[-1] * 0.006, q + T[-1] * 0.016, q + T[-1] * 0.034 + S[-1] * a * 0.006], [0.007, 0.0068, 0.004], seg=7, per=2)), (BLUE, SCARFW)[i % 2] if e else (SCARFW, BLUE)[i % 2], "body", fuse=False, surface="cloth")


def add_bag(b, tree):
    k = b.k
    # the strap: from the hip at +X over the breast to the other shoulder, and down the back
    m = 73; P, N = [], []
    for i in range(m):
        a = 2 * math.pi * i / (m - 1); d = np.array([math.sin(a), -math.cos(a), 0]); z = 0.4 - 0.155 * math.sin(a + 0.12)
        h = tree.ray_cast(Vector(np.array([0, 0.01, z]) + d * 0.6), Vector(-d)); q = np.array(h[0]); r = np.linalg.norm((q - (0, 0.01, z))[:2])
        P.append(np.array([0, 0.01, z]) + d * min(r, 0.172)); N.append(d)
    P = np.array(P); P[1:-1] = (P[:-2] + P[1:-1] * 2 + P[2:]) / 4
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.array(N); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(S, T)
    N *= np.sign((N * (P - P.mean(0))).sum(1, keepdims=True))
    k.add("bagstrap", outward(sheet(lambda u, v: P[np.round(u * (m - 1)).astype(int)] + S[np.round(u * (m - 1)).astype(int)] * ((v - 0.5) * 0.036)[..., None] + N[np.round(u * (m - 1)).astype(int)] * 0.006, m, 3, 0.011)), STRAP, "body", fuse=False, surface="leather")
    j = int((m - 1) * 0.9)                                      # its buckle, high on the breast
    q = P[j] + N[j] * 0.0135
    k.add("bigbuckle", loop([q + T[j] * x + S[j] * y for x, y in ((-0.018, -0.024), (0.018, -0.024), (0.018, 0.024), (-0.018, 0.024))], 0.005, seg=8, per=4), BUCKLE, "body", fuse=False, surface="metal")
    # the satchel: its body, a flap over its top and front, a pocket at its end, two straps with buckles
    c, f = np.array([0.168, -0.125, 0.222]), unit(0.42, -0.9, 0.04)
    s = unit(*np.cross((0, 0, 1.0), f)); u = np.cross(f, s); M = np.stack([s, f, u], 1)
    def box(at, r, n=4.5, sub=4):
        V, F = ell((0, 0, 0), r, deform=boxy(n), sub=sub); return outward(((V + np.array(at, float)) * 1.2 @ M.T + c, F))
    k.add("bag", box((0, 0, 0), (0.093, 0.05, 0.07)), BAG, "body", fuse=False, surface="leather")
    k.add("flap", box((0, 0.004, 0.03), (0.097, 0.056, 0.046)), "#9A7E62", "body", fuse=False, surface="leather")
    k.add("flaplip", box((0, 0.012, -0.007), (0.098, 0.05, 0.009), sub=3), BAG2, "body", fuse=False, surface="leather")
    for i, x in enumerate((-0.046, 0.046)):
        k.add(f"belt{i}", box((x, 0.008, 0.002), (0.0105, 0.056, 0.079), n=6, sub=3), STRAP, "body", fuse=False, surface="leather")
        o = c + M @ np.array([x, 0.0655, -0.022]) * 1.2
        k.add(f"buckle{i}", loop([o + s * a + u * e for a, e in ((-0.0155, -0.0135), (0.0155, -0.0135), (0.0155, 0.0135), (-0.0155, 0.0135))], 0.0042, seg=8, per=4), BUCKLE, "body", fuse=False, surface="metal")
    k.add("pocket", box((-0.094, 0.004, -0.018), (0.017, 0.034, 0.036), sub=3), BAG2, "body", fuse=False, surface="leather")
    k.add("pocketflap", box((-0.096, 0.004, 0.004), (0.0185, 0.037, 0.015), sub=3), BAG, "body", fuse=False, surface="leather")


def add_wings(b):
    w = Wing(b, (0.112, 0.022, 0.5), grow=0.66)
    w.arm(CRIMSON, radii=(0.085, 0.082, 0.064, 0.054, 0.05, 0.03))
    turn = [0]
    def long(f, g, s):
        """Red to a ragged line, and below it ice, broken into pale and deep facets that differ from feather to feather."""
        cut = 0.41 + 0.035 * np.where(np.abs(g) > 0.5, -1, 1.0)
        i = f[:, None] > cut[:, None]; q = turn[0]; turn[0] += 1
        facet = np.sin(f * 21 + g * 2.2 + 2.4 * q) * 0.5 + 0.5
        C = srgb("#6DB1DB") * (1 - facet[:, None]) + srgb("#C4E9F6") * facet[:, None]
        t = smoothstep(0.84, 1.0, f)[:, None]; C = C * (1 - t) + srgb(FROST) * t
        C = C * (1 - 0.14 * (g > 0.5) + 0.1 * (g == 0))[:, None]
        R = srgb(CRIMSON) * (1 - 0.25 * (g > 0.5))[:, None]
        return np.clip(np.where(i, C, R), 0, 1)
    def red(a, c):
        return lambda f, g, s: ramp(f, [(0, c), (0.7, a), (1, a)]) * (1 - 0.18 * (g > 0.5) + 0.1 * (g == 0))[:, None]
    SHARP = ((0, 0.5, 0.5), (0.2, 0.86, 0.86), (0.42, 1, 1), (0.55, 0.95, 1), (0.7, 0.86, 0.84), (0.83, 0.6, 0.66), (0.93, 0.34, 0.3), (1, 0.02, 0.02))
    RAGGED = tuple(sorted(SHARP + tuple((a, float(np.interp(a, [p[0] for p in SHARP], [p[1] for p in SHARP])), float(np.interp(a, [p[0] for p in SHARP], [p[2] for p in SHARP]))) for a in (0.372, 0.379, 0.442, 0.449, 0.62, 0.76))))
    w.quills(long, RAGGED, long=0.78, width=0.094, far=25.0, near=-3.0, primaries=9, secondaries=6, thick=0.024)
    w.coverts((0.2, 0.44), 0.104, red(CRIMSON, DEEP), 10, 0.019, SHARP, far=17.0, near=-4.0, thick=0.026)
    w.coverts((0.13, 0.24), 0.1, red("#B94A5B", "#9A374B"), 9, 0.034, SHARP, far=14.0, near=-4.0, thick=0.026)
    # the wrist's own tuft, turned out
    for i, (d, L) in enumerate((((0.75, 0, 0.75), 0.1), ((1.0, 0, 0.35), 0.1), ((1.0, 0, -0.1), 0.09))):
        q = w.at(0.285, 0.18 - 0.02 * i); d = w.EX * d[0] + np.array([0, 0, d[2]])
        b.add(f"wrist{i}", lock(q - d * 0.02, d, L * 0.72, 0.046, 0.026, up=w.n, flick=0.08), (CRIMSON, LIGHT, CRIMSON)[i], "arm{s}", fuse=False, mirror=True)


def add_tail(b):
    TT = (0, 0.2, 0.42, 0.6, 0.6165, 0.6235, 0.7165, 0.7235, 0.8, 0.9, 1.0)
    for i, (a, L) in enumerate(((-26, 0.2), (-10, 0.235), (6, 0.255), (22, 0.25), (38, 0.22))):
        q = math.radians(a + 14); d = unit(math.sin(q), math.cos(q), -0.62)
        P = np.array([0.018 * (i - 1.5), 0.125, 0.262]) + np.array([d * L * t + (0, 0, -0.02 * math.sin(math.pi * t)) for t in TT])
        W = np.interp(TT, [0, 0.2, 0.42, 0.62, 0.78, 0.9, 1.0], [0.018, 0.028, 0.035, 0.037, 0.032, 0.02, 0.002])
        shp, f, g, s = vane(P, W, W, (0.15, 0.55, 0.85), 0.018, 5)
        b.add(f"tail{i}", shp, None, "tail", tint=np.where((f > 0.72 - 0.1 * (np.abs(g) > 0.5))[:, None], srgb(WHITE) * (1 - 0.1 * (g > 0.5))[:, None], srgb(CRIMSON) * (1 - 0.22 * (g > 0.5))[:, None]), fuse=False)


def add_feet(b):
    c = np.array([0.091, 0.004, 0.032])
    b.add("ankle", ell(c + (0, -0.004, 0.0), (0.026, 0.03, 0.027), sub=3), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, (a, L) in enumerate(((-34, 0.082), (2, 0.094), (38, 0.082), (182, 0.05))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        P = [c, c + d * L * 0.45 + (0, 0, -0.002), c + d * L * 0.8 + (0, 0, -0.012), c + d * L + (0, 0, -0.016)]
        b.add(f"toe{i}", outward(tube(P, [0.019, 0.0165, 0.017, 0.0125], seg=10, per=4)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
        e = P[3]
        b.add(f"claw{i}", outward(tube([e + d * 0.004 + (0, 0, 0.002), e + d * 0.019 + (0, 0, 0.0), e + d * 0.031 - (0, 0, 0.0125)], [0.0112, 0.0082, 0.0015], seg=8, per=3)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


EYE = [(-1.0, -0.12), (-0.55, 0.32), (0.0, 0.62), (0.55, 0.86), (0.92, 0.8), (1.0, 0.15), (0.78, -0.6), (0.3, -0.98), (-0.3, -0.98), (-0.82, -0.6)]


def eye(u, v):
    c = np.tile(srgb(INK), (len(u), 1))
    c[np.hypot((u + 0.22) / 0.27, (v - 0.08) / 0.27) < 1] = 1.0
    c[np.hypot((u - 0.3) / 0.16, (v + 0.45) / 0.16) < 1] = srgb("#6A6A7E")
    return c


def add_eyes(k):
    n = unit(0.55, -0.83, 0.03); p = on_ell(H + (0.02, -0.02, 0), HR * 0.92, (0.52, -0.84, 0.05))[0]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0275, 0.0295), EYE, eye, WHITE, INK, rimwide=1.08, shut=1.2, rings=24, segs=72))


def sleighwing(src, out):
    k = Kit(src, coat="fur"); b = Post(k)
    add_body(b)
    tree = b.skin(0.0076, 4)
    add_coat(b, tree)
    add_beak(b)
    add_goggles(b)
    add_scarf(b)
    add_bag(b, tree)
    add_wings(b)
    add_tail(b)
    add_feet(b)
    b.build(voxel=0.0076, smooth=4, band=0.006, wband=0.04)
    add_eyes(k)
    k.export(out)


if __name__ == "__main__":
    sleighwing(*args())
