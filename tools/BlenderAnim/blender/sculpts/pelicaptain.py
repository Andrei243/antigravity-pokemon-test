# Pelicaptain (No. 2279 of our own, grown from Pelipper) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pelicaptain.py -- <the export's Pelicaptain.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2279-Pelicaptain.jpg) and its three views: Pelipper stood up into a
# harbour captain: a tall white pelican, pale blue below, its great yellow bill grown deeper with a band of blue round its
# rim; on its head, where Pelipper's blue crest was, a peaked cap of dark navy feathers with a black band and peak and a
# gold leaf; stern eyes under black brows; a navy collar and two lapels edged in pale blue, gold epaulettes, a grey bib
# under the white of the breast; wings as wide again, white at the arm, navy below and black at their points, held half
# open; a navy tail; orange legs on broad webbed feet. Its export hovers, and so does this.
# Joints: body (0, 0.08, 0.46), wing (0.11, 0.08, 0.52), head (0, 0, 0.56), leg (0.06, 0.06, 0.34), tail (0, 0.25, 0.42).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, loop, sheet, slab, srgb, inside, smoothstep, tri, unit, spline, on_ell, outward, sibling, args

g_ = sibling("glacirune")
Bird, Wing, vane, ramp, cast, coat = g_.Bird, g_.Wing, g_.vane, g_.ramp, g_.cast, g_.coat
lock = sibling("lancerow").lock
cutout = sibling("totemsight").cutout
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

WHITE, PALE, SHADE, GREY = "#EEF4F8", "#A8C2D6", "#C9DAE6", "#6B757B"
NAVY, NAVY2, NAVY3, TRIM = "#24344F", "#33496B", "#1C2940", "#A9C4D8"
BLACK, YELLOW, OCHRE, BLUE, MOUTH = "#1D2026", "#EFB847", "#D08E38", "#2C6CA2", "#7A3524"
GOLD, GOLD2, ORANGE, ORANGE2, INK = "#EDB83E", "#F6D676", "#D9753A", "#B85E31", "#15171C"

HC, HR = np.array([0, 0.025, 0.7]), np.array([0.084, 0.087, 0.08])


def add_body(b):
    b.add("trunk", ell((0, 0.02, 0.385), (0.13, 0.116, 0.15), rot=(-6, 0, 0)), WHITE, "body")
    b.add("breast", ell((0, -0.012, 0.42), (0.105, 0.098, 0.105)), WHITE, "body")
    b.add("belly", ell((0, 0.045, 0.3), (0.12, 0.11, 0.092)), WHITE, "body")
    b.add("neck", tube([(0, 0.02, 0.48), (0, 0.032, 0.56), (0, 0.03, 0.64), HC], [0.085, 0.063, 0.06, 0.066], seg=20), WHITE, "head")
    b.add("head", ell(HC, HR), WHITE, "head")
    b.add("shoulder", ell((0.098, 0.04, 0.47), (0.045, 0.05, 0.05)), WHITE, "body", mirror=True)
    b.add("thigh", ell((0.062, 0.05, 0.262), (0.054, 0.062, 0.068)), PALE, "leg{s}", mirror=True)
    # pale blue below and behind, its edge ragged
    def low(P):
        a = np.arctan2(P[:, 0], -(P[:, 1] - 0.03))
        return inside(P[:, 2] - (0.318 + 0.009 * tri(a * 3.1) - 0.012 * np.clip(np.abs(a) - 1.6, 0, 1.4)), 0.005)
    b.paint(low, PALE, on=["trunk", "belly", "breast", "shoulder"])
    b.paint(lambda P: 0.55 * inside(P[:, 1] + 0.005 - 0.2 * (P[:, 2] - 0.5), 0.02) * inside(P[:, 2] - 0.655, 0.02) * (P[:, 2] > 0.47), PALE, on=["neck"])       # in the bill's shadow


def add_coat(b, tree):
    # the breast: white points over a grey bib that ends in one
    coat(b, tree, "bib", [(0.395, 0, -24, 24, 4, 0.085, 0.05), (0.425, 0, -30, 30, 4, 0.085, 0.05)], lambda a, z, r, i: (GREY, "#5B646A")[(i + r) % 2], "body", flick=0.1)
    coat(b, tree, "ruff", [(0.465, 0, -30, 30, 5, 0.075, 0.044), (0.5, 0, -34, 34, 5, 0.075, 0.042)], lambda a, z, r, i: (WHITE, SHADE)[(i + r) % 2], "body", flick=0.12)
    # ragged cuffs over the legs
    for i in range(8):
        q = 2 * math.pi * i / 8 + 0.2; o = np.array([math.sin(q), -math.cos(q), 0])
        b.add(f"cuff{i}", lock(np.array([0.064, 0.046, 0.23]) + o * 0.03, (o[0] * 0.2, o[1] * 0.2, -1), 0.05, 0.036, 0.018, up=o, flick=0.05), (PALE, "#8FAEC6")[i % 2], "leg{s}", fuse=False, mirror=True)
    # the head's back edge, tufted under the cap
    for i, (y, z, d, L) in enumerate(((0.055, 0.018, (0.4, 1, -0.35), 0.05), (0.05, -0.012, (0.4, 1, -0.6), 0.05), (0.04, -0.04, (0.35, 0.9, -0.9), 0.046))):
        b.add(f"nape{i}", lock(HC + (0.073 - 0.004 * i, y - 0.02, z), d, L, 0.032, 0.014, up=(1, 0.2, 0.2), flick=0.14), WHITE if i != 1 else SHADE, "head", fuse=False, mirror=True)
    # white over the root of the tail
    n = 0
    for z, angs, L in ((0.3, (138, 160, 183, 206, 226), 0.1), (0.335, (148, 172, 195, 216), 0.1)):
        for a in angs:
            p, nr = cast(tree, a, z + 0.006 * math.sin(a), 0.04); d = np.array([0, 0, -1.0]); d = unit(*(d - nr * (nr @ d)))
            b.add(f"rump{n}", lock(p - d * L * 0.3 - nr * 0.0095, d + nr * 0.1, L, 0.056, 0.02, up=nr, flick=0.1), (WHITE, "#DDE8F0")[n % 2], "body", fuse=False); n += 1
    # the black of the nape, crisp: from the cap down the neck, and under the collar to a point between the wings
    def back(u, v, lift):
        Q = []
        for a, z, l in zip(np.atleast_1d(u), np.atleast_1d(v), np.atleast_1d(lift)):
            p, nr = cast(tree, 180 - a * 500, z, 0.035); Q.append(p + nr * l)
        return np.array(Q)
    half = [(0.775, 0.09), (0.74, 0.088), (0.7, 0.08), (0.65, 0.072), (0.6, 0.07), (0.55, 0.066), (0.51, 0.06)]
    b.add("napeblack", cutout(back, [(a, z) for z, a in half] + [(-a, z) for z, a in half[::-1]], 0.0035, sunk=0.007), BLACK, "head", fuse=False)
    b.add("backblack", cutout(back, [(0.052, 0.515), (0.046, 0.47), (0.034, 0.455), (0.03, 0.435), (0.014, 0.425), (0, 0.385), (-0.014, 0.425), (-0.03, 0.435), (-0.034, 0.455), (-0.046, 0.47), (-0.052, 0.515)], 0.0035, sunk=0.007), BLACK, "body", fuse=False)


# ---- the bill: how far forward (0 at the cheeks, 1 at the tip), its rim's height, half its width and how deep it hangs ----------
ALONG = np.array([0.0, 0.12, 0.3, 0.5, 0.7, 0.86, 0.96, 1.0])
RIMZ = np.array([0.642, 0.656, 0.661, 0.65, 0.631, 0.613, 0.602, 0.598])
WIDE = np.array([0.074, 0.09, 0.1, 0.098, 0.082, 0.057, 0.032, 0.011])
DEEP = np.array([0.045, 0.1, 0.158, 0.178, 0.154, 0.095, 0.04, 0.014])
Y0, Y1 = 0.034, -0.262


def add_bill(b):
    m, nv = 30, 24
    t = np.linspace(0, 1, m); line = lambda A: spline([(a, z, 0.0) for a, z in zip(ALONG, A)], per=12)
    ev = lambda A: (lambda S: np.interp(t, S[:, 0], S[:, 1]))(line(A))
    z, w, d, y = ev(RIMZ), ev(WIDE), ev(DEEP), Y0 + (Y1 - Y0) * t
    # the pouch: a deep bag slung from the rim, its colour turning ochre under and behind
    V, C = [], []
    for i in range(m):
        for j in range(nv):
            q = math.pi * j / (nv - 1)
            V.append((w[i] * math.cos(q) * (1 + 0.1 * math.sin(q) ** 2), y[i] + 0.02 * math.sin(q) * (1 - t[i]), z[i] - d[i] * math.sin(q) ** 0.8))
            C.append(0.75 * max(0.0, math.sin(q) - 0.72) / 0.28 + 0.8 * max(0.0, 0.26 - t[i]) / 0.26)
    C = np.clip(np.array(C), 0, 1)[:, None]
    F = [[i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j] for i in range(m - 1) for j in range(nv - 1)]
    F += [[i * nv, (i + 1) * nv, (i + 1) * nv + nv - 1, i * nv + nv - 1] for i in range(m - 1)] + [[j for j in range(nv)], [(m - 1) * nv + j for j in range(nv)][::-1]]
    F[-2] = F[-2][::-1]; F[-1] = F[-1][::-1]
    b.add("pouch", outward((np.array(V), F)), None, "head", tint=srgb(YELLOW) * (1 - C) + srgb(OCHRE) * C, fuse=False, surface="shell")
    # the floor of the mouth, dark, just over the bag's top, and the blue band round the rim
    P = np.vstack([np.stack([w * 0.96, y, z], 1), np.stack([-w * 0.96, y, z], 1)[::-1]]); c = len(P)
    top = np.vstack([P + (0, 0, 0.003), P - (0, 0, 0.004)])
    F = [[i, i + 1, c - 2 - i, c - 1 - i] for i in range(m - 1)] + [[c + q for q in (i, c - 1 - i, c - 2 - i, i + 1)] for i in range(m - 1)] + [[i, c + i, c + (i + 1) % c, (i + 1) % c] for i in range(c)]
    b.add("mouth", outward((top, F)), MOUTH, "head", fuse=False)
    q = np.linspace(0, m - 1, 15).astype(int)
    b.add("rim", loop(np.vstack([np.stack([w, y, z], 1)[q], np.stack([-w, y, z], 1)[q][::-1]]) + (0, 0, -0.002), 0.0125, seg=10, per=3), BLUE, "head", fuse=False, surface="shell")
    # the upper bill: broad and flat, laid over the mouth, hooked at its point; its root spreads on to the brow
    L = spline([(-0.03, 0.7, 0), (-0.065, 0.697, 0), (-0.12, 0.684, 0), (-0.185, 0.66, 0), (-0.24, 0.636, 0), (-0.274, 0.618, 0), (-0.286, 0.588, 0)], n=31)[:, :2]
    s = np.linspace(0, 1, 31)
    wu = np.interp(s, [0, 0.14, 0.4, 0.7, 0.86, 0.95, 1], [0.034, 0.05, 0.077, 0.069, 0.049, 0.027, 0.003]); hu = np.interp(s, [0, 0.14, 0.4, 0.7, 0.86, 0.95, 1], [0.022, 0.026, 0.0215, 0.0165, 0.0165, 0.013, 0.002])
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); N *= np.sign(N[:, 1:]) + (N[:, 1:] == 0)
    N[-3:] = N[-4]
    V = [(wu[i] * math.cos(a), *(L[i] + N[i] * hu[i] * (math.sin(a) if math.sin(a) > 0 else 0.62 * math.sin(a)))) for i in range(31) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    F = [[i * 18 + j, i * 18 + (j + 1) % 18, i * 18 + 18 + (j + 1) % 18, i * 18 + 18 + j] for i in range(30) for j in range(18)] + [list(range(18))[::-1], [540 + j for j in range(18)]]
    b.add("bill", outward((np.array(V), F)), "#F3C04E", "head", fuse=False, surface="shell")
    # the lip that runs back from it over the cheek, and a nostril
    b.add("lip", outward(tube([(0.04, -0.068, 0.688), (0.066, -0.04, 0.68), (0.084, -0.004, 0.672), (0.09, 0.026, 0.663)], [0.011, 0.0125, 0.0115, 0.006], seg=10, per=4)), "#F3C04E", "head", fuse=False, mirror=True, surface="shell")
    b.add("nostril", ell((0.024, -0.1, 0.7075), (0.0035, 0.011, 0.0035), rot=(15, 0, 12), sub=2), "#8A5520", "head", fuse=False, mirror=True)


def add_cap(b):
    up = unit(0, 0.2, 1); fw = unit(0, -1, 0.2); c0 = np.array([0, 0.032, 0.771])
    b.add("band", lathe(c0, up, [(0, -0.012), (0.0835, -0.012), (0.086, 0.004), (0.089, 0.02), (0, 0.02)], seg=36), BLACK, "head", fuse=False, surface="leather")
    CC, CR = c0 + up * 0.036, np.array([0.118, 0.126, 0.043])
    M = np.stack([(1.0, 0, 0), -fw, up], 1)
    def crown(V):
        V = V.copy(); V[:, 2] *= np.where(V[:, 2] > 0, 1.0, 0.66); V[:, 2] += 0.32 * np.clip(-V[:, 1], 0, 1) * (V[:, 2] > 0) - 0.1 * np.clip(V[:, 1], 0, 1)
        return V
    V, F = ell((0, 0, 0), CR, deform=crown, sub=4)
    b.add("crown", outward((V @ M.T + CC, F)), NAVY, "head", fuse=False, surface="fur")
    def on(x, y):                                                             # the crown's top over a place on it
        q = np.array([x, y, math.sqrt(max(1 - x * x - y * y, 0.0))]); z = q[2] + 0.32 * max(-y, 0) - 0.1 * max(y, 0)
        n = unit(q[0] / CR[0], (q[1]) / CR[1] - 0.2 * (y < 0), q[2] / CR[2] * 0.8)
        return M @ (np.array([x, y, z]) * CR) + CC, M @ n
    # its feathers: from the front back over the top and out over the edge, each lying on the next
    n = 0
    for r, (y, xs, L, w) in enumerate(((0.62, (-0.5, -0.17, 0.17, 0.5), 0.085, 0.052), (0.25, (-0.78, -0.45, -0.15, 0.15, 0.45, 0.78), 0.09, 0.054), (-0.15, (-0.85, -0.55, -0.2, 0.12, 0.45, 0.8), 0.092, 0.054),
                                       (-0.52, (-0.68, -0.36, -0.04, 0.28, 0.62), 0.09, 0.052), (-0.82, (-0.42, -0.14, 0.14, 0.42), 0.082, 0.046))):
        for i, x in enumerate(xs):
            p, nr = on(x, y); d = M @ np.array([x * 0.75, 1.0, 0]); d = unit(*(d - nr * (d @ nr)))
            b.add(f"capfeather{n}", lock(p - nr * 0.0045, d - nr * (0.0, 0.03, 0.08, 0.14, 0.2)[r], L * 1.05, w * 1.15, 0.0155, up=nr, flick=(-0.1, -0.12, -0.14, -0.12, -0.08)[r]), (NAVY, NAVY2, NAVY3)[(i + 2 * r) % 3], "head", fuse=False); n += 1
    for i, a in enumerate(range(-165, 180, 26)):                                 # and short ones round its edge, standing out a little
        if abs(a) < 30:
            continue
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0.0])
        b.add(f"edge{i}", lock(M @ (o * CR * 0.9 + (0, 0, 0.004)) + CC, M @ (o * 0.3 + (0, 0.8, -0.35)), 0.052, 0.05, 0.018, up=up, flick=0.03), (NAVY3, NAVY)[i % 2], "head", fuse=False)
    for i, (x, d, L, w) in enumerate(((-0.034, (-0.3, 1, 0.62), 0.075, 0.052), (0.0, (-0.08, 1, 0.68), 0.085, 0.056), (0.034, (0.25, 1, 0.62), 0.08, 0.054), (0.066, (0.4, 1, 0.42), 0.072, 0.05), (-0.066, (-0.4, 1, 0.42), 0.072, 0.05))):   # the shock at its front
        p = M @ np.array([x, -math.sqrt(1 - (x / CR[0]) ** 2) * CR[1] * 0.84, 0.016]) + CC
        b.add(f"shock{i}", lock(p, d, L, w, 0.018, up=(x * 6, -1, 1.4), flick=-0.1), (NAVY2, NAVY, NAVY2, NAVY3, NAVY3)[i], "head", fuse=False)
    # the peak: a short black brim, bowed, its light along the front
    def brim(u, v):
        a = (u - 0.5) * 2 * 1.12; r = 0.082 + v * 0.046 * np.cos(a * 0.98) ** 0.8
        return c0 + np.stack([np.sin(a) * r, -np.cos(a) * r, -0.004 - 0.022 * v - 0.004 * np.sin(a) ** 2 + 0.2 * np.cos(a) * r], -1)
    V, F = sheet(brim, 25, 6, 0.0095)
    u, v = np.meshgrid(np.linspace(0, 1, 25), np.linspace(0, 1, 6), indexing="ij")
    g = (np.exp(-((v - 0.55) / 0.2) ** 2) * np.exp(-((u - 0.62) / 0.14) ** 2)).ravel(); g = np.concatenate([g, g])[:, None] * 0.6
    b.add("peak", outward((V, F)), None, "head", tint=srgb(BLACK) * (1 - g) + srgb("#77808A") * g, fuse=False, surface="leather")
    # the gold leaf on the band
    e = M @ unit(0.13, -1, 0.0); sd = unit(*np.cross(up, e)); o = c0 + e * 0.089 + up * 0.002
    leafy = [(-0.007, 0), (-0.013, 0.01), (-0.027, 0.018), (-0.019, 0.021), (-0.0235, 0.034), (-0.011, 0.031), (0, 0.054), (0.011, 0.031), (0.0235, 0.034), (0.019, 0.021), (0.027, 0.018), (0.013, 0.01), (0.007, 0)]
    b.add("leaf", slab(np.array(leafy) * 1.3, o + e * 0.006, sd, up * 0.8 + e * 0.62, 0.012), GOLD, "head", fuse=False, surface="metal")


def add_coatwear(b, tree):
    """The collar, the two lapels edged in pale blue, and the epaulettes."""
    def ring(th, z, r):
        return np.stack([np.sin(th) * r, 0.024 - np.cos(th) * r * 1.02, z], -1)
    def collar(u, v):
        th = 0.52 + (2 * math.pi - 1.04) * u; f = np.sin(th / 2) ** 2                     # tall behind, its corners drawn down in front
        return ring(th, 0.485 + 0.012 * f + v * (0.05 - 0.004 * f), 0.088 - 0.014 * v + 0.012 * v * v + 0.008 * (1 - f))
    b.add("collar", outward(sheet(collar, 45, 7, 0.011)), NAVY, "body", fuse=False, surface="cloth")
    U = np.linspace(0, 1, 33); E = [collar(np.array([[0.0]]), np.array([[q]]))[0, 0] for q in np.linspace(0.1, 0.9, 5)] + list(collar(U[:, None], np.ones((33, 1)))[:, 0]) + [collar(np.array([[1.0]]), np.array([[q]]))[0, 0] for q in np.linspace(0.9, 0.1, 5)]
    b.add("collartrim", outward(tube(E, [0.0062] * len(E), seg=8, per=2)), TRIM, "body", fuse=False, surface="cloth")
    for s, t in ((1, "R"), (-1, "L")):
        def at(u, v, lift):
            Q = []
            for a, z, l in zip(np.atleast_1d(u), np.atleast_1d(v), np.atleast_1d(lift)):
                p, n = cast(tree, s * a * 500, z, 0.0); Q.append(p + n * l)                    # u is a five hundredth of a degree's turn, so that it counts as a length
            return np.array(Q)
        panel = [(0.066, 0.505), (0.14, 0.5), (0.158, 0.44), (0.15, 0.385), (0.124, 0.335), (0.1, 0.292), (0.083, 0.345), (0.07, 0.388), (0.086, 0.412), (0.06, 0.446)]
        lapel = [(0.052, 0.505), (0.118, 0.506), (0.112, 0.47), (0.098, 0.452), (0.079, 0.462), (0.05, 0.452)]
        for nm, P, lift, col in (("panel", panel, 0.006, NAVY), ("lapel", lapel, 0.0135, NAVY2)):
            m = np.mean(P, axis=0); Q = np.array(P); o = Q - m; o /= np.linalg.norm(o, axis=1, keepdims=True)
            b.add(f"{nm}trim{t}", cutout(at, Q + o * 0.0085, lift - 0.002, sunk=0.0075), TRIM, "body", fuse=False, surface="cloth")
            b.add(f"{nm}{t}", cutout(at, Q, lift, sunk=0.006), col, "body", fuse=False, surface="cloth")
    c = np.array([0.112, 0.03, 0.512])
    b.add("epaulette", ell(c, (0.046, 0.036, 0.0155), rot=(0, 24, 8), sub=3), GOLD, "body", fuse=False, mirror=True, surface="metal")
    b.add("epaulettetop", ell(c + (0.0, 0.0, 0.0085), (0.033, 0.025, 0.0125), rot=(0, 24, 8), sub=3), GOLD2, "body", fuse=False, mirror=True, surface="metal")
    for i, a in enumerate((-78, -52, -26, 0, 26, 52, 78)):
        q = math.radians(a); d = np.array([math.cos(q), math.sin(q), 0])
        b.add(f"fringe{i}", lock(c + d * (0.037, 0.03, 0) + (0, 0, -0.42 * 0.037 * math.cos(q)), d * 0.75 + (0, 0, -0.8), 0.052 - 0.008 * abs(math.sin(q)), 0.0235, 0.014, up=d + (0, 0, 0.8), flick=0.04), (GOLD, "#D99F30")[i % 2], "body", fuse=False, mirror=True, surface="metal")


def add_wings(b):
    w = Wing(b, (0.098, 0.05, 0.462), grow=0.62)
    w.arm(WHITE, radii=(0.075, 0.074, 0.062, 0.05, 0.045, 0.03))
    turn = [0]
    def long(f, g, s):
        cut = 0.7 + 0.035 * math.sin(2.1 * turn[0]) + 0.03 * np.where(np.abs(g) > 0.5, -1, 1); turn[0] += 1
        C = ramp(f, [(0, NAVY2), (0.45, "#2B4060"), (0.68, NAVY), (1, NAVY)]) * (1 - 0.22 * (g > 0.5) + 0.12 * (g == 0))[:, None]
        return np.where((f > cut)[:, None], srgb(BLACK) * (1 + 0.25 * (g == 0))[:, None], C)
    def plain(a, c):
        return lambda f, g, s: ramp(f, [(0, c), (0.6, a), (1, a)]) * (1 - 0.1 * (g > 0.5) + 0.03 * (g == 0))[:, None]
    R = g_.ROUND
    FINE = tuple(sorted(R + tuple((a, float(np.interp(a, [p[0] for p in R], [p[1] for p in R])), float(np.interp(a, [p[0] for p in R], [p[2] for p in R]))) for a in (0.61, 0.632, 0.7, 0.722, 0.76))))
    w.quills(long, FINE, long=0.72, width=0.112, far=17.0, near=-4.0, primaries=7, secondaries=5, thick=0.022)
    w.coverts((0.23, 0.33), 0.12, plain("#8FA9BE", "#7E9AB2"), 7, 0.017, far=12.0, near=-4.0, thick=0.024)
    w.coverts((0.13, 0.27), 0.118, plain(WHITE, SHADE), 7, 0.039, far=12.0, near=-4.0, thick=0.026)
    for i, (d, L) in enumerate((((0.5, 0, 1.0), 0.036), ((1.0, 0, 0.5), 0.036))):
        q = w.at(0.265 + 0.02 * i, 0.225 - 0.02 * i); d = w.EX * d[0] + np.array([0, 0, d[2]])
        b.add(f"wrist{i}", lock(q, d, L, 0.044, 0.03, up=w.n, flick=0.1), (WHITE, SHADE)[i], "wing{s}", fuse=False, mirror=True)


def add_tail(b):
    TT = (0, 0.2, 0.45, 0.7, 0.86, 0.95, 1.0)
    for i, (a, L) in enumerate(((-30, 0.165), (-14, 0.19), (2, 0.205), (18, 0.2), (34, 0.18))):
        q = math.radians(a + 12); d = unit(math.sin(q), math.cos(q), -0.72)
        P = np.array([0.014 * (i - 2), 0.115, 0.285]) + np.array([d * L * t for t in TT])
        W = np.interp(TT, [0, 0.2, 0.45, 0.7, 0.86, 0.95, 1.0], [0.016, 0.024, 0.029, 0.029, 0.022, 0.012, 0.001])
        shp, f, g, s = vane(P, W, W, (0.15, 0.6, 0.8), 0.018, 6)
        b.add(f"tail{i}", shp, None, "body", tint=srgb((NAVY, NAVY2)[i % 2]) * (1 - 0.22 * (g > 0.5) + 0.1 * (g == 0))[:, None], fuse=False)


def add_feet(b):
    A = np.array([0.074, 0.035, 0.112])
    b.add("shank", outward(tube([(0.064, 0.046, 0.235), (0.07, 0.044, 0.17), A], [0.0225, 0.0195, 0.025], seg=14, per=4)), ORANGE, "leg{s}", fuse=False, mirror=True, surface="scales")
    tips = []
    for i, (a, L) in enumerate(((-22, 0.115), (12, 0.135), (46, 0.118))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); e = A + d * L - (0, 0, 0.0085); tips.append((A + d * L * 0.93, d))
        b.add(f"toe{i}", outward(tube([A + (0, 0, 0.002), A + d * L * 0.5 - (0, 0, 0.002), e], [0.0225, 0.0155, 0.0135], seg=10, per=4)), ORANGE, "leg{s}", fuse=False, mirror=True, surface="scales")
        b.add(f"claw{i}", outward(tube([e + (0, 0, 0.002), e + d * 0.014 + (0, 0, 0.001), e + d * 0.026 - (0, 0, 0.008)], [0.0105, 0.008, 0.0015], seg=8, per=3)), "#8E4A26", "leg{s}", fuse=False, mirror=True, surface="shell")
    b.add("heel", outward(tube([A, A + (0.004, 0.03, -0.008), A + (0.005, 0.048, -0.012)], [0.02, 0.0125, 0.006], seg=9, per=3)), ORANGE, "leg{s}", fuse=False, mirror=True, surface="scales")
    # the web between them, scalloped
    O = A[:2]; web = [(0.0, 0.012)]
    for i, (p, d) in enumerate(tips):
        web.append(tuple(p[:2] - O))
        if i < 2:
            m = (p + tips[i + 1][0]) / 2; web.append(tuple((m[:2] - O) * 0.76))
    b.add("web", slab(web, A - (0, 0, 0.012), (1, 0, 0), (0, 1, 0), 0.0115), ORANGE2, "leg{s}", fuse=False, mirror=True, surface="scales")


EYE = [(-1.0, -0.5), (-0.5, 0.05), (0.0, 0.42), (0.5, 0.7), (0.92, 0.84), (1.0, 0.25), (0.76, -0.45), (0.3, -0.82), (-0.25, -0.88), (-0.72, -0.78)]


def look(u, v):
    C = np.tile(srgb("#F8FBFC"), (len(u), 1))
    r = np.hypot((u + 0.06) / 0.5, (v + 0.12) / 0.66)
    C[r < 1] = srgb("#5D6E7E"); C[r < 0.62] = srgb(INK)
    C[np.hypot((u + 0.24) / 0.15, (v - 0.12) / 0.18) < 1] = (1, 1, 1)
    return C


def pelicaptain(src, out):
    k = Kit(src, coat="fur")
    b = Bird(k)
    add_body(b)
    tree = b.skin(0.0068, 4)
    add_coat(b, tree)
    add_coatwear(b, tree)
    add_bill(b)
    add_cap(b)
    add_wings(b)
    add_tail(b)
    add_feet(b)
    n = unit(0.8, -0.6, 0.02)
    p = on_ell(HC, HR, unit(0.76, -0.66, 0.2))[0]
    k.decal(p - (0, 0, 0.002), n, (0.036, 0.029), "#8397A8", up=(-0.12, 0.1, 1), eps=0.0028, rings=8, segs=48, mirror=True)      # the grey the eye lies in
    for i, (P, r) in enumerate((([(0.048, -0.056, 0.726), (0.066, -0.039, 0.739), (0.08, -0.012, 0.748), (0.087, 0.018, 0.75)], [0.0055, 0.0105, 0.0105, 0.002]), ([(0.079, -0.014, 0.745), (0.0885, 0.01, 0.742), (0.093, 0.028, 0.735)], [0.008, 0.0065, 0.0015]))):
        b.add(f"brow{i}", outward(tube(P, r, seg=9, per=4)), BLACK, "head", fuse=False, mirror=True)
    b.build(voxel=0.0068, smooth=4, band=0.006, wband=0.03)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0285, 0.0225), EYE, look, "#8397A8", INK, rimwide=1.18, shut=1.0, line=0.2, rings=40, segs=128, lift=0.002))
    k.export(out)


if __name__ == "__main__":
    pelicaptain(*args())
