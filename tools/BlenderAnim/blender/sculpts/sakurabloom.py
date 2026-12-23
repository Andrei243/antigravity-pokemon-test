# Sakurabloom (No. 2421 of our own, grown from Cherrim) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sakurabloom.py -- <the export's Sakurabloom.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2421-Sakurabloom.jpg) and its three views: Cherrim open in the sun and
# open for good. Its small face, now the palest pink, lies deep in a great cherry blossom of three rows of puffed, notched
# petals: a pale collar cupped round the chin, the great ring, and the second ring, deeper, behind it. A crown of small
# blossoms sits on the brow; at the blossom's back a star of green sepals with curling vines; under it a pink egg of a body
# in a skirt of leaves, on two legs like leafy boots.
# Cherrim's notched petals, its laughing mouth and its tall eyes with their glint are kept; its yellow and its cherries go.
# Joints: body (0, 0, 0.33), petals (0, 0.055, 0.374), leg (0.05, -0.022, 0.22).
# blossom (one puffed, notched petal) is for other scripts too.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, on_ell, polygon, spline, outward, inside, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
leaf = sibling("musadon").petal
bloom = sibling("pastorine").bloom

PINK, PINK2, PINK3, ROOT = "#F687AE", "#FBA3C1", "#E96E99", "#D4557F"
DEEP, DEEP2, DEEP3 = "#DD6590", "#EA7CA3", "#B9436C"
PALE, PALE2, PALE3 = "#FBB4CB", "#FECADA", "#EE8FB1"
FACE, BODY, BODY2, BLUSH = "#FACFCE", "#F9CDD0", "#EDAFB8", "#FB9F98"
LEAF, LEAF2, LEAF3, MOSS, MOSS2 = "#5E9A4C", "#437C3E", "#86B865", "#9CB862", "#7A9A48"
YELLOW, INK, MAW, TONGUE = "#F4CE4E", "#38181E", "#7A2430", "#F08A84"

C = np.array([0.0, 0.03, 0.455])                                            # the blossom's middle
H, HR = np.array([0.0, -0.082, 0.447]), np.array([0.113, 0.1, 0.104])


def blossom(b, name, p, d, n, L, W, front, back, bone, cup=0.12, curl=0.1, thick=0.046, lean=0.0, nu=13, nv=9, tooth=1.0, tone=1.0):
    """
    A cherry petal from p along d, its face along n: broad, puffed, notched at the tip between two smaller teeth; its tip
    lifts by cup of its length and its sides by curl of its width. front: the colours of its face from root to tip.
    """
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(d, n)
    a = np.sin(np.linspace(-1, 1, nu) * math.pi / 2); t = np.linspace(0, 1, nv) ** 0.85
    A, T = np.meshgrid(a, t, indexing="ij")
    w = np.interp(T, [0, 0.12, 0.35, 0.62, 0.82, 1.0], [0.3, 0.52, 0.86, 1.0, 0.93, 0.6])
    end = 1.02 - tooth * (0.15 * np.exp(-(A / 0.2) ** 2) + 0.1 * np.abs(A) ** 2.5)
    x = A * w * W / 2 + lean * W * T ** 2; y = L * T * (1 + (end - 1) * T ** 3)
    mid = p + x[..., None] * s + y[..., None] * d + (cup * L * T ** 2 + curl * W * (A * w) ** 2 - 0.05 * L * np.sin(np.pi * T))[..., None] * n
    h = thick / 2 * np.sqrt(np.clip(1 - A ** 4, 0, 1)) * np.sqrt(np.clip(1 - T ** 7, 0, 1)) * np.interp(T, [0, 0.25, 1], [0.6, 1, 1])
    h = h - 0.16 * thick * np.exp(-(A / 0.16) ** 2) * np.clip(np.sin(np.pi * np.clip(T * 1.25, 0, 1)), 0, 1)          # a soft fold down its middle
    V = np.vstack([(mid + h[..., None] * n).reshape(-1, 3), (mid - h[..., None] * n).reshape(-1, 3)]); m = nu * nv
    F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            q = [i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1]
            F += [q, [m + r for r in q[::-1]]]
    F += [[i * nv, m + i * nv, m + (i + 1) * nv, (i + 1) * nv] for i in range(nu - 1)]
    F += [[j + 1, m + j + 1, m + j, j] for j in range(nv - 1)] + [[(nu - 1) * nv + j, m + (nu - 1) * nv + j, m + (nu - 1) * nv + j + 1, (nu - 1) * nv + j + 1] for j in range(nv - 1)]
    F += [[(i + 1) * nv + nv - 1, m + (i + 1) * nv + nv - 1, m + i * nv + nv - 1, i * nv + nv - 1] for i in range(nu - 1)]
    crease = 1 - 0.16 * np.exp(-(A / 0.12) ** 2) * np.clip(1 - T / 0.75, 0, 1)
    shade = (tone * crease * (1 - 0.13 * np.abs(A) ** 6)).ravel()[:, None]                                          # and its edge a tone down, so each stands off the next
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([ramp(T.ravel(), front), ramp(T.ravel(), back)]) * np.vstack([shade, shade]), fuse=False, surface="leaf")


def add_flower(b):
    way = lambda a: np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))])
    great = [(0, ROOT), (0.35, PINK3), (0.7, PINK), (1, PINK2)]; under = [(0, DEEP3), (0.6, DEEP), (1, DEEP2)]
    # the great ring; every other petal a little to the fore
    for i, (a, L, W) in enumerate(((3, 0.262, 0.2), (45, 0.258, 0.19), (80, 0.255, 0.195), (127, 0.25, 0.205), (181, 0.255, 0.21), (234, 0.25, 0.205), (281, 0.255, 0.195), (317, 0.258, 0.19))):
        # every other petal to the fore; the lower ones start before the neck and hang over the breast
        e = way(a); fore = (-0.03 if i % 2 == 0 else 0.006) - 0.085 * max(-e[2], 0)
        blossom(b, f"great{i}", C + e * 0.045 + (0, fore, 0), e + (0, 0.13 * e[2] - 0.1, 0), (0, -1, 0.06), L, W, great, under, "petals", cup=0.1, curl=0.13, tone=1.0 if i % 2 == 0 else 0.95)
    # the second ring, behind it and deeper, in its gaps
    for i, (a, L, W) in enumerate(((0, 0.225, 0.17), (24, 0.272, 0.18), (62, 0.262, 0.19), (100, 0.265, 0.185), (147, 0.25, 0.18), (213, 0.25, 0.18), (260, 0.265, 0.185), (298, 0.262, 0.19), (336, 0.272, 0.18))):
        e = way(a)
        blossom(b, f"second{i}", C + e * 0.04 + (0, 0.055 + (0.03 if i in (0, 2, 7) else 0.016 * (i % 2)), 0), e + (0, 0.16 + 0.08 * e[2], 0), (0, -1, 0.0), L, W, [(0, DEEP3), (0.5, DEEP), (1, DEEP2)], [(0, DEEP3), (0.4, DEEP), (1, PINK)], "petals", cup=0.02, curl=0.12, thick=0.044, tone=1.06 if i in (0, 2, 7) else 0.92 + 0.07 * (i % 2))
    # the pale collar cupped round the face, open over the brow
    pale = [(0, PALE3), (0.45, PALE), (1, PALE2)]; back = [(0, PINK3), (1, PALE3)]
    for i, (a, L, W, f) in enumerate(((-37, 0.145, 0.115, 0.35), (37, 0.145, 0.115, 0.35), (72, 0.13, 0.112, 0.62), (107, 0.12, 0.115, 0.8), (-72, 0.13, 0.112, 0.62), (-107, 0.12, 0.115, 0.8), (157, 0.108, 0.14, 1.15), (203, 0.108, 0.14, 1.15))):
        e = way(a); o = np.array([0, -0.045 if abs(a) < 40 else -0.075, H[2] - 0.006]) + e * (0.1, 0, 0.088)
        blossom(b, f"collar{i}", o, e + (0, -f, 0), np.array([0, -1.0, 0]) - e * 0.7, L, W, pale, back, "body", cup=0.05 if abs(a) < 40 else 0.16, curl=0.12, thick=0.036, nu=11, nv=8, tooth=0.8, tone=0.96 if i in (3, 5, 7) else 1.0)
    b.k.add("cup", ell(C + (0, 0.05, 0), (0.14, 0.055, 0.14)), DEEP, "petals", fuse=False, surface="leaf")


def add_body(b):
    k = b.k
    k.add("face", ell(H, HR), FACE, "body")
    k.add("egg", ell((0, 0.02, 0.215), (0.122, 0.104, 0.112)), BODY, "body")
    k.add("neck", tube([(0, 0.0, 0.29), (0, -0.03, 0.4)], [0.065, 0.07]), BODY, "body")
    k.add("arm", tube([(0.095, 0.035, 0.262), (0.128, 0.035, 0.22), (0.14, 0.03, 0.18)], [0.032, 0.029, 0.024]), BODY, "body", mirror=True)
    # the boots: fat at the thigh, a leaf's lobes round the top, down to a small foot turned out
    k.add("leg", tube([(0.062, 0.012, 0.155), (0.07, 0.008, 0.105), (0.078, 0.0, 0.05), (0.082, -0.012, 0.027)], [0.053, 0.044, 0.03, 0.025]), MOSS, "leg{s}", mirror=True)
    k.add("foot", ell((0.086, -0.026, 0.021), (0.03, 0.043, 0.022), rot=(0, 0, 14)), MOSS, "leg{s}", mirror=True)
    # a fringe of deeper pink, its point between the eyes
    X, Z = np.array([-0.2, -0.105, -0.078, -0.052, -0.026, 0.0, 0.026, 0.052, 0.078, 0.105, 0.2]), np.array([0.0, 0.0, 0.026, 0.044, 0.054, 0.022, 0.054, 0.044, 0.026, 0.0, 0.0])
    k.paint(lambda P: inside(H[2] + np.interp(P[:, 0], X, Z) - P[:, 2], 0.004), PINK, on=["face"])
    k.paint(lambda P: 0.6 * np.clip((0.17 - P[:, 2]) / 0.06, 0, 1), BODY2, on=["egg"])


def add_face(b):
    k = b.k
    # the laughing mouth, its upper line dipped in the middle, a dark line all round it
    def lips(g):
        return polygon([(u * g, v * g) for u, v in [(-1.0, 0.62), (-0.82, 0.78), (-0.4, 0.46), (0, 0.72), (0.4, 0.46), (0.82, 0.78), (1.0, 0.62), (0.78, 0.0), (0.42, -0.62), (0, -0.85), (-0.42, -0.62), (-0.78, 0.0)]])
    q, n = on_ell(H, HR, (0.0, -1.0, -0.4))
    k.decal(q, n, (0.0275, 0.024), INK, eps=0.003, rings=10, segs=72, outline=lips(1.18))
    maw, tongue = srgb(MAW), srgb(TONGUE)
    def inner(u, v):
        c = np.tile(maw, (len(u), 1)); c[(u / 0.62) ** 2 + ((v + 0.62) / 0.62) ** 2 < 1] = tongue; return c
    k.decal(q, n, (0.0275, 0.024), inner, eps=0.0045, rings=16, segs=72, outline=lips(0.84))
    q, n = on_ell(H, HR, (0.66, -0.9, -0.2))
    k.decal(q, unit(n[0] * 0.8, n[1], n[2] * 0.5), (0.0215, 0.0135), BLUSH, eps=0.003, rings=8, segs=36, mirror=True)


def add_crown(b):
    # five small blossoms across the brow, the largest in the middle, sprigs standing up behind them
    k = b.k
    for i, (a, z, r) in enumerate(((0, 0.088, 0.046), (-40, 0.076, 0.033), (40, 0.076, 0.033), (-66, 0.054, 0.026), (66, 0.054, 0.026))):
        q, n = on_ell(H, HR, (math.sin(math.radians(a)) * 0.9, -math.cos(math.radians(a)) * 0.9, z / 0.104 * 1.05))
        bloom(b, f"crown{i}", q + n * 0.008, unit(n[0], n[1], n[2] * 0.35), r, 5, "#FDC9D8", 0.31 + i, heart="#D2557E")
    for s in (1, -1):
        for i, (x, L, lean) in enumerate(((0.048, 0.085, 0.12), (0.082, 0.08, 0.55))):
            o = np.array([x * s, H[1] - 0.045, H[2] + 0.082]); d = unit(lean * s, -0.12, 1)
            k.add(f"sprig{i}{s}", tube([o, o + d * L * 0.5, o + d * L], [0.0055, 0.0045, 0.002], seg=6, per=2), LEAF, "body", fuse=False, surface="leaf")
            for j, t in enumerate((0.42, 0.62, 0.82, 1.0)):
                w = np.array([1.0, 0, 0]) * (1 if j % 2 else -1) if j < 3 else np.zeros(3)
                leaf(b, f"sprigleaf{i}{j}{s}", o + d * L * t, d + w * 0.9, (0.1, -1, 0.1), 0.03, 0.019, [(0, LEAF), (1, LEAF3)], "body", curl=0.05, thick=0.007, m=4)


def add_leaves(b):
    k = b.k; G, D, M = [(0, LEAF2), (0.5, LEAF), (1, LEAF3)], [(0, LEAF2), (0.6, "#4E8A45"), (1, LEAF)], [(0, MOSS2), (0.45, MOSS), (1, "#B2CB76")]
    L = lambda n, p, d, f, l, w, st, bone="body", **kw: leaf(b, n, p, d, f, l, w, st, bone, mirror=True, **kw)
    # the skirt: a broad pale leaf of three lobes at each side, dark ones under and between, two great ones down the back
    L("side0", (0.09, -0.005, 0.255), (1.0, -0.12, -0.32), (0.2, -0.75, 0.75), 0.2, 0.085, M, curl=-0.06, thick=0.016)
    L("side1", (0.1, -0.012, 0.25), (0.8, -0.2, -0.75), (0.3, -0.8, 0.5), 0.13, 0.062, M, curl=-0.05, thick=0.015)
    L("side2", (0.1, 0.0, 0.268), (1.0, 0.0, 0.08), (0.2, -0.75, 0.75), 0.13, 0.06, M, curl=-0.04, thick=0.015)
    L("dark0", (0.085, 0.045, 0.235), (0.62, 0.12, -0.85), (0.65, -0.6, 0.4), 0.175, 0.082, D, curl=0.05, thick=0.015)
    L("back0", (0.012, 0.112, 0.268), (0.6, 0.4, -0.85), (0.25, 1.0, 0.4), 0.21, 0.135, D, curl=0.0, thick=0.018)
    L("back1", (0.012, 0.125, 0.285), (0.5, 0.15, 0.9), (0.2, 1.0, 0), 0.06, 0.036, G, curl=0.05, thick=0.011)
    # the boots' leafy tops
    for i, (x, y, dx, dy, l) in enumerate(((0.1, 0.0, 0.7, -0.1, 0.085), (0.078, -0.042, 0.25, -0.7, 0.08), (0.03, -0.028, -0.6, -0.5, 0.06), (0.075, 0.048, 0.2, 0.75, 0.075))):
        L(f"boot{i}", (x, y, 0.088), (dx * 0.34, dy * 0.34, 1), (dx, dy, 0.1), l * 1.25, 0.068, M, bone="leg{s}", curl=0.14, thick=0.014)
    # behind the blossom: the star of sepals and two curling vines
    S = C + (0, 0.15, -0.03)
    for i in range(7):
        a = 2 * math.pi * i / 7; e = np.array([math.sin(a), 0, math.cos(a)])
        leaf(b, f"sepal{i}", S + e * 0.012, e + (0, 0.12, 0), (0, 1, 0), 0.16 if i in (0,) else 0.135, 0.075, G, "petals", curl=0.08, thick=0.016)
    k.add("sepalknot", ell(S + (0, 0.008, 0), (0.024, 0.02, 0.024), sub=3), LEAF2, "petals", fuse=False, surface="leaf")
    for s in (1, -1):
        q = np.linspace(0, 1.55 * math.pi, 9); R = np.linspace(0.05, 0.022, 9); m = S + (0.105 * s, 0.045, 0.052)
        ring = [m + (-math.cos(t) * r * s, 0.0, -math.sin(t) * r * -1) for t, r in zip(q, R)]
        k.add(f"vine{s}", tube([S + (0.0, 0.01, 0.0), S + (0.03 * s, 0.035, 0.01)] + ring, [0.009] * 3 + [0.0085] * 6 + [0.005, 0.004], seg=7, per=3), LEAF, "petals", fuse=False, surface="leaf")
    # at the blossom's edge: a leafy shoot and a curl on either side, and yellow stamens
    for s in (1, -1):
        P = [C + (0.2 * s, 0.075, -0.02), C + (0.29 * s, 0.07, 0.0), C + (0.335 * s, 0.065, 0.045), C + (0.345 * s, 0.06, 0.1)] if s > 0 else [C + (0.2 * s, 0.075, -0.0), C + (0.285 * s, 0.07, 0.01), C + (0.325 * s, 0.065, 0.045), C + (0.31 * s, 0.06, 0.082), C + (0.285 * s, 0.06, 0.07)]
        k.add(f"shoot{s}", tube(P, [0.009, 0.0085, 0.007, 0.0035, 0.003][:len(P)], seg=7, per=4), LEAF, "petals", fuse=False, surface="leaf")
        J = spline(P, n=9)
        for j, (i, w, l) in enumerate(((3, (0.6, 0, -1), 0.075), (5, (1, 0, -0.2), 0.055), (6, (-1, 0, 0.7), 0.05), (8, (0.15, 0, 1), 0.055) if s > 0 else (6, (-1, 0, 0.4), 0.045))):
            leaf(b, f"shootleaf{j}{s}", J[i], (w[0] * s, w[1], w[2]), (0.25, -1, 0.15), l, l * 0.55, G, "petals", curl=0.08, thick=0.012, m=5)
        for j, (x, z, L0) in enumerate(((0.2, 0.17, 0.085), (0.19, -0.165, 0.085))):
            o = C + (x * s, 0.05, z)
            for i, (dx, dz) in enumerate(((0.5, 1.0), (1.0, 0.75), (1.1, 0.25)) if z > 0 else ((1.0, -0.2), (1.0, -0.8), (0.5, -1.0))):
                e = o + unit(dx * s, 0, dz) * L0
                k.add(f"stamen{j}{i}{s}", tube([o, (o + e) / 2 + (0, 0, 0.004), e], [0.004, 0.0035, 0.003], seg=5, per=2), LEAF3, "petals", fuse=False, surface="leaf")
                k.add(f"bead{j}{i}{s}", ell(e, (0.0125, 0.0125, 0.0125), sub=2), YELLOW, "petals", fuse=False, surface="shell")


def add_eyes(b):
    k = b.k; places = []
    p, n = on_ell(H, HR, (0.45, -0.9, 0.08))
    for s in (1, -1):
        q = p * (s, 1, 1); m = unit(n[0] * s * 0.9, n[1], n[2] * 0.5)
        places.append((steady(k, q, m, reach=0.0026), m))
    dark, wine, white = srgb("#2C1218"), srgb("#8C3448"), np.array([1.0, 1.0, 1.0])
    def look(u, v):
        c = np.tile(dark, (len(u), 1))
        c[(u / 0.6) ** 2 + ((v + 0.55) / 0.34) ** 2 < 1] = wine
        c[((u + 0.18) / 0.4) ** 2 + ((v - 0.42) / 0.32) ** 2 < 1] = white
        return c
    oval = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    def lay(state):
        shape = [(u, min(v, 0.25 + 0.5 * u)) for u, v in oval] if state == "Fierce" else oval
        lay_eyes(k, "Open" if state == "Fierce" else state, places, (0.0215, 0.0285), shape, look, FACE, INK, rimwide=0.96, line=0.2)
        if state in ("Open", "Fierce"):                                          # two lashes at the outer corner
            for s, (p, n) in zip((1, -1), places):
                x = unit(*np.cross((0, 0, 1.0), n)) * s
                for dz, dx in ((0.012, 0.0265), (0.002, 0.029)):
                    q = p + x * dx * 0.86 + (0, 0, dz * 0.8); o = polygon([(s * 1.1, 0.75), (s * 0.2, 0.42), (-s * 1.0, 0.1), (-s * 1.0, -0.55), (s * 0.2, -0.32)])
                    k.decal(q, unit(*(n + x * 0.35)), (0.0105, 0.007), INK, eps=0.004, rings=4, segs=36, outline=o)
    k.eye_states(lay)


def sakurabloom(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); add_face(b); add_flower(b); add_crown(b); add_leaves(b)
    b.build(voxel=0.0062, smooth=4, band=0.005)
    add_eyes(b)
    k.export(out)


if __name__ == "__main__":
    sakurabloom(*args())
