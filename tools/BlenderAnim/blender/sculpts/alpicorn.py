# Alpicorn (No. 2673 of our own, grown from Gogoat) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/alpicorn.py -- <the export's Alpicorn.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2673-Alpicorn.jpg): Gogoat grown into an old ibex of the summits: a
# shaggy coat of deep green, brown and slate, a saddle-cloth of broad leaves over its back, a garland of moss at its neck
# with ferns hanging from it, a beard like lichen, hooves and pasterns rimmed with stone; and what a player must see
# first, two great ridged horns that sweep up, back and round, moss lying in their ridges. Everything is measured in the
# model's own height, horns and all.
# `leaf_on` (a broad leaf lying on any skin) and `ridged` (a ringed horn with moss on it) are used through
# sibling("alpicorn").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, frames, smoothstep, inside, outward, tri, facets, sibling, args

ex = sibling("excavabbit")
Bird, ramp, eyes_of, lick, so, solid, lit = ex.Bird, ex.ramp, ex.eyes_of, ex.lick, ex.so, ex.solid, ex.lit
Fur = sibling("dambarel").Fur
flap = sibling("muralist").flap
fern = sibling("tanglewood").fern
cling = sibling("prismaria").cling

GREEN, GREENDK, BROWN, BROWNDK, SLATE, SLATE2 = "#4D5E49", "#38463A", "#75603F", "#574731", "#68726C", "#838D86"
LEAF = ("#3B5832", "#54763F", "#769457"); MOSS = ("#414F27", "#5E7033", "#7F9048")
HORN = ("#33332D", "#54544A", "#737367"); STONE = ("#55564F", "#76786C", "#97988A")
HOOF, MUZZLE, RING, BEARD, INK = "#4B4943", "#91897A", "#A39E8B", "#8A9A7E", "#1A1814"
X, FY, HY = 0.106, -0.217, 0.236
H, HR = np.array([0, -0.392, 0.69]), np.array([0.066, 0.086, 0.07])


# --- shared with the lot ---------------------------------------------------------------------------------------------
def leaf_on(b, name, tree, root, way, L, w, lift, tones, bone, curl=0.02, n=11, thick=0.007, tone=1.0, cut=0.0):
    """A broad pointed leaf lying on a skin from root along way, lift clear of it, folded along its rib and lifting at its
    point; tones: its edge and shade, its blade, its rib and light."""
    p, d, P, N = np.array(root, float), np.array(way, float), [], []; last = None
    for i in range(n):
        q = tree.find_nearest(Vector(p)); m = np.array(q[1]); m = m if last is None else unit(*(m * 0.35 + last * 0.65)); last = m
        d = d - m * (d @ m); d = unit(*d); t = i / (n - 1); P.append(np.array(q[0]) + m * (lift + curl * max(t - 0.55, 0) ** 1.5 / 0.3)); N.append(m); p = np.array(q[0]) + d * L / (n - 1)
    P, N = np.array(P), np.array(N); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(N, T); S /= np.linalg.norm(S, axis=1, keepdims=True)
    t = np.linspace(0, 1, n); W = w / 2 * np.interp(t, [0, 0.12, 0.35, 0.55, 0.8, 0.93, 1], [0.3, 0.68, 1, 0.96, 0.58, 0.24, 0.01]); U = np.array([-1, -0.55, -0.07, 0, 0.07, 0.55, 1])
    drop = np.array([-0.18, 0.02, 0.05, 0.0, 0.05, 0.02, -0.18]); up, C = [], []
    for i in range(n):
        g = W[i] * (1 - cut * (i % 2)); up.append(P[i] + S[i] * (U * g)[:, None] + N[i] * (drop * W[i])[:, None])
        k = 0.78 + 0.3 * t[i]; C.append(np.array([srgb(tones[0]) * k, srgb(tones[1]) * k, srgb(tones[1]) * k * 1.04, srgb(tones[2]) * k, srgb(tones[1]) * k * 0.9, srgb(tones[1]) * k * 0.92, srgb(tones[0]) * k]))
    up = np.array(up); lo = up - N[:, None] * thick; m = len(U); R = np.concatenate([up, lo[:, ::-1]], 1); V, F = solid(R)
    C = np.array(C); col = np.concatenate([C, C[:, ::-1] * 0.6], 1).reshape(-1, 3); col = np.vstack([col, col[:1], col[-1:]]) * tone
    b.add(name, (V, F), None, bone, tint=np.clip(col, 0, 1), fuse=False, surface="leaf")


def ridged(b, name, pts, radii, rings, tones, moss, bone, seed=0, n=120, m=18, deep=0.16, mirror=False):
    """A ringed horn: rows of uneven ridges, dark behind each one, closer toward its point; moss lying in patches along its upper side."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); T, A, B = frames(L); rs = np.random.RandomState(seed)
    ks = np.concatenate([[0], np.cumsum(rs.uniform(0.75, 1.3, rings) * np.linspace(1.15, 0.8, rings))]); ks = ks / ks[-1] * 0.9; w = np.interp(t, np.append(ks, 1.0), np.append(np.arange(rings + 1), rings)); f = w % 1.0; r0 = np.interp(t, np.linspace(0, 1, len(radii)), radii)
    amp = deep * smoothstep(0.92, 0.75, t); r = r0 * (1 - amp * 0.6 + amp * (np.interp(f, [0, 0.1, 0.24, 0.55, 1], [0.0, 1.0, 1.0, 0.25, 0.0]))); a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    G = L[:, None] + (A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]; V, F = solid(G); base = lit(V, F, tones)
    s = np.interp(f, [0, 0.1, 0.3, 0.8, 1], [0.62, 0.95, 1.12, 0.9, 0.62]); s = 1 - (1 - s) * smoothstep(0.95, 0.75, t); s = np.append(np.repeat(s, m), [1, 1])
    o = np.append(np.repeat(t, m), [0, 1]); ang = np.append(np.tile(a, n), [0, 0]); z = (V - np.vstack([np.repeat(L, m, 0), L[:1], L[-1:]]))[:, 2] / np.append(np.repeat(r, m), [1, 1])
    q = np.sin(o * 31 + seed) * 0.5 + np.sin(o * 57 + 2 * np.sin(ang) + seed * 2) * 0.35 + np.sin(3 * ang + o * 20) * 0.3 + 0.55 * z + 0.45 * (1 - o) - 0.42; g = (smoothstep(0.28, 0.4, q) * smoothstep(0.82, 0.68, o))[:, None]
    M = ramp(np.clip(0.5 + 0.5 * np.sin(ang * 5 + o * 90), 0, 1) * 0.6 + 0.4 * np.clip(z, 0, 1), [(0, moss[0]), (0.5, moss[1]), (1, moss[2])])
    V = V + (V - np.vstack([np.repeat(L, m, 0), L[:1], L[-1:]])) * 0.09 * g
    b.add(name, (V, F), None, bone, tint=np.clip(base * s[:, None] * (1 - g) + M * g, 0, 1), fuse=False, surface="shell", mirror=mirror)


# --- the creature ----------------------------------------------------------------------------------------------------
def coat(P):
    """The coat's own patches, for the paint and for each lock alike: 0 green, 1 brown, 2 slate."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; j = 0.014 * np.sin(y * 41 + z * 23) + 0.011 * np.sin(z * 67 + x * 31)
    out = np.zeros(len(P))
    out[(np.abs(y - 0.02 + j) < 0.115) & (z < 0.47)] = 1                                                           # the flank
    out[(y < -0.2 + j) & (z > 0.38) & (z < 0.62) & (x > 0.045)] = 1                                                 # the side of the neck and the shoulder
    out[(y < -0.215 + j) & (x + j < 0.075) & (z < 0.6)] = 2                                                        # the breast
    out[(np.abs(y + 0.13 + j) < 0.05) & (z > 0.36) & (z < 0.52)] = 2
    out[z < 0.33 + j * 0.6] = np.where((np.abs(y[z < 0.33 + j * 0.6] - 0.02) < 0.115), 1, 0)
    return out


def add_body(b):
    b.add("chest", ell((0, -0.17, 0.42), (0.125, 0.145, 0.155)), GREEN, "body")
    b.add("barrel", ell((0, 0.03, 0.42), (0.13, 0.22, 0.138)), GREEN, "body")
    b.add("rump", ell((0, 0.185, 0.43), (0.125, 0.125, 0.135)), GREEN, "body")
    b.add("neck", tube([(0, -0.2, 0.46), (0, -0.275, 0.56), (0, -0.33, 0.65)], [0.125, 0.1, 0.074]), GREEN, "head")
    for nm, bone, y in (("fore", "leg{s}", FY), ("hind", "hind{s}", HY)):
        f = nm == "fore"
        b.add(nm + "mass", ell((X - 0.008, y + (0.012 if f else -0.012), 0.34), (0.078, 0.095 if f else 0.118, 0.142), rot=(-6 if f else 14, 0, 0)), GREEN, bone, mirror=True)
        if f:
            P, R = [(X, y, 0.32), (X + 0.004, y + 0.004, 0.235), (X + 0.006, y - 0.004, 0.17), (X + 0.007, y - 0.004, 0.09)], [0.074, 0.062, 0.043, 0.042]
        else:
            P, R = [(X, y - 0.016, 0.31), (X + 0.004, y + 0.022, 0.24), (X + 0.006, y + 0.05, 0.175), (X + 0.007, y + 0.028, 0.09)], [0.084, 0.064, 0.043, 0.042]
        b.add(nm + "leg", tube(P, R), BROWN, bone, mirror=True)
    j = lambda P: 0.012 * tri(np.arctan2(P[:, 1] - np.where(P[:, 1] < 0, FY, HY + 0.03), np.abs(P[:, 0]) - X) * 1.6)
    b.paint(lambda P: inside(0.225 - P[:, 2] + j(P), 0.007), GREEN, on=["foreleg", "hindleg"])
    b.paint(lambda P: 0.45 * inside(P[:, 2] - 0.255, 0.02) * inside(0.215 - P[:, 2], 0.02), GREENDK, on=["foreleg", "hindleg", "foremass", "hindmass"])
    body = ["chest", "barrel", "rump", "neck"]
    body.append("foremass"); b.paint(lambda P: (coat(P) == 1) * (P[:, 2] > 0.33), BROWN, on=body); b.paint(lambda P: (coat(P) == 2) * (P[:, 2] > 0.33), SLATE, on=body)
    b.paint(lambda P: 0.5 * smoothstep(0.36, 0.29, P[:, 2]), BROWNDK, on=["barrel", "chest"])
    # the head: long, roman-nosed, green above, brown at the cheek, a pale muzzle
    b.add("skull", ell(H, HR), GREEN, "head")
    b.add("snout", tube([H + (0, -0.03, -0.006), H + (0, -0.085, -0.035), H + (0, -0.128, -0.064)], [0.056, 0.048, 0.043]), GREEN, "head")
    b.add("jaw", tube([H + (0, 0.02, -0.045), H + (0, -0.05, -0.072), H + (0, -0.105, -0.094)], [0.05, 0.04, 0.031]), GREEN, "head")
    b.add("socket", ell(H + (0.046, -0.028, 0.022), (0.026, 0.034, 0.028)), GREEN, "head", mirror=True)
    q = lambda P: P - H; on = ["skull", "snout", "jaw", "socket"]
    b.paint(lambda P: inside(np.hypot((q(P)[:, 1] + 0.045) / 0.052, (q(P)[:, 2] + 0.028 + 0.35 * (q(P)[:, 1] + 0.045)) / 0.026) - 1, 0.14) * (np.abs(P[:, 0]) > 0.02), BROWN, on=on)
    b.paint(lambda P: inside(q(P)[:, 1] + 0.094 + 0.35 * (q(P)[:, 2] + 0.06), 0.005), MUZZLE, on=on)
    b.paint(lambda P: 0.5 * inside(np.abs(P[:, 0]) - 0.02, 0.012) * inside(q(P)[:, 1] + 0.05, 0.02) * (q(P)[:, 2] > -0.045) * (q(P)[:, 1] > -0.1), "#5F7855", on=on)


def add_face(b, tree):
    p = H + (0, -0.163, -0.048)
    b.add("nose", ell(p, (0.029, 0.017, 0.0175), deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), "#6E675C", "head", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(p + (0.0135 * s, -0.0125, -0.001), (0.0075, 0.007, 0.006), rot=(0, 30 * s, 0), sub=2), INK, "head", fuse=False, surface="skin")
        Q = spline([np.array(tree.find_nearest(Vector(H + np.array(c) * (s, 1, 1)))[0]) for c in ((0.0, -0.172, -0.078), (0.02, -0.165, -0.082), (0.036, -0.132, -0.08), (0.042, -0.1, -0.07))], n=12)
        b.add(f"mouth{s}", outward(tube(Q, np.interp(np.linspace(0, 1, 12), [0, 0.5, 1], [0.0035, 0.004, 0.0015]), seg=6, per=1)), "#352E27", "head", fuse=False, surface="skin")
        f = so.Face(tree, H + (0.062, -0.04, 0.018), EYEN, s)
        b.add(f"ring{s}", so.cutout(f.at, [(q[0] * (1 if s > 0 else 1), q[1]) for q in spline([(u * 0.04, v * 0.04, 0) for u, v in ((-1.15, -0.35), (-0.6, 0.45), (0.1, 0.85), (0.85, 0.75), (1.15, 0.1), (0.7, -0.6), (-0.1, -0.9), (-0.8, -0.8))], per=4, closed=True)[:, :2]], 0.0045, 0.009, 0.014), RING, "head", fuse=False)
        E = [(0.058, -0.345, 0.742), (0.098, -0.33, 0.752), (0.14, -0.318, 0.748), (0.178, -0.31, 0.73)]; m = np.array([s, 1, 1.0]); n = unit(0.05, -0.92, 0.35)
    V, F = flap(E, [0.016, 0.034, 0.032, 0.002], 0.0095, (0, 0.38, 1)); b.add("ear", (V, F), BROWN, "ear{s}", fuse=False, mirror=True)
    V, F = flap([np.array(e) + n * 0.0072 for e in ((0.074, -0.341, 0.746), (0.1, -0.33, 0.751), (0.138, -0.319, 0.747), (0.165, -0.313, 0.736))], [0.01, 0.0215, 0.02, 0.002], 0.006, (0, 0.38, 1)); b.add("earin", (V, F), RING, "ear{s}", fuse=False, mirror=True)
    # the beard, like lichen: a dozen long locks from the chin and the jaw
    for i, (x, y, l, w) in enumerate(((0, -0.478, 0.2, 0.024), (0.02, -0.47, 0.17, 0.022), (-0.02, -0.47, 0.18, 0.022), (0.034, -0.45, 0.14, 0.02), (-0.034, -0.45, 0.14, 0.02), (0.012, -0.445, 0.175, 0.022), (-0.012, -0.445, 0.165, 0.022), (0.036, -0.42, 0.11, 0.02), (-0.036, -0.42, 0.11, 0.02))):
        p = np.array([x, y, H[2] - 0.098]); c = 0.012 * math.sin(i * 2.6)
        V, F = lick([p + (0, 0.004, 0.025), p + (x * 0.25, 0, -l * 0.25), p + (x * 0.4 + c, 0.006, -l * 0.62), p + (x * 0.3 + c * 0.2, 0.0, -l)], [w * 0.75, w, w * 0.7, 0.0015], (0.4, -1, 0), 0.7)
        k = np.clip((p[2] - V[:, 2]) / l, 0, 1); b.add(f"beard{i}", (V, F), None, "head", tint=ramp(k, [(0, "#5C6B50"), (0.45, BEARD), (1, "#AAB79A")]), fuse=False)


def add_coat(b, tree):
    """Long hair on the neck and the breast, a fringe under the belly, all of it lying down; the moss down the nape."""
    F = Fur(b, tree); n = 0; T = {0: [(0, "#445440"), (0.5, GREEN), (1, "#586B53")], 1: [(0, "#66533A"), (0.5, BROWN), (1, "#806A48")], 2: [(0, "#5C6661"), (0.5, SLATE), (1, "#78837D")]}
    def put(p, way, L, w, bone, st=None, **kw):
        nonlocal n
        q = np.array(tree.find_nearest(Vector(p))[0])[None]; F.tuft("coat", p, way, L, w, st or T[int(coat(q)[0])], bone, **{**dict(flick=0.016, bend=0.3 * (-1) ** n, n=7), **kw}); n += 1
    for r, (z, y0, c, wide, L) in enumerate(((0.4, -0.2, 6, 1.0, 0.14), (0.45, -0.2, 7, 1.25, 0.16), (0.5, -0.215, 8, 1.35, 0.16), (0.55, -0.25, 7, 1.45, 0.15), (0.595, -0.28, 6, 1.5, 0.14))):
        for i in range(c):
            u = (i + 0.5) / c * 2 - 1; a = u * wide * 1.1; put((math.sin(a) * 0.15, y0 - math.cos(a) * 0.15, z), (u * 0.2, 0.05 + 0.35 * abs(u), -1), L * (1 + 0.14 * math.sin(n * 2.2)), 0.052, "head" if z > 0.52 else "body", flick=0.022)
    for i, y in enumerate(np.linspace(-0.1, 0.13, 6)):                                         # the belly's fringe, short and lying in
        for s in (1, -1):
            put((s * 0.09, y, 0.27), (-0.25 * s, 0.3, -1), 0.075, 0.05, "body", flick=0.012)
    moss = [(0, MOSS[0]), (0.5, MOSS[1]), (1, MOSS[2])]
    for i, (y, z) in enumerate(((-0.2, 0.62), (-0.225, 0.66), (-0.255, 0.7), (-0.29, 0.74), (-0.325, 0.77))):
        for x in ((-0.05, 0.0, 0.05) if i < 4 else (-0.03, 0.03)):
            put((x, y, z), (x * 5, 1, -0.35 + 0.05 * i), 0.1, 0.044, "head", st=moss, flick=0.03)
    for i, (x, l) in enumerate(((-0.022, 0.05), (0.022, 0.05), (0, 0.065), (-0.012, 0.04), (0.014, 0.045))):      # and over the brow, between the horns
        put((x, -0.385 - 0.008 * (i % 2), 0.78), (x * 8, -1, -0.5), l * 1.3, 0.034, "head", st=moss, flick=0.012)


HORNLINE = [(0.03, -0.375, 0.735), (0.04, -0.368, 0.8), (0.064, -0.32, 0.895), (0.1, -0.225, 0.965), (0.145, -0.11, 0.96), (0.182, -0.03, 0.88), (0.2, -0.022, 0.79), (0.202, -0.07, 0.725), (0.196, -0.115, 0.712)]


def add_saddle(b, tree):
    """The saddle-cloth: broad leaves from the withers to the rump, each row over the one below, hanging down both flanks."""
    n = 0
    for r, (a0, L, w, c, off, tn) in enumerate(((76, 0.23, 0.12, 6, 0.0, 0.8), (50, 0.24, 0.125, 6, 0.4, 0.93), (22, 0.235, 0.12, 7, 0.1, 1.06))):
        for i in range(c):
            y = 0.235 - (i + off) * (0.47 / c); a = math.radians(a0 + 5 * math.sin(n * 1.9))
            for s in (1, -1):
                z0 = 0.43 + 0.05 * smoothstep(-0.05, -0.2, y); g = L * (1 + 0.12 * math.sin(n * 2.4 + s))
                leaf_on(b, f"leaf{n}{s}", tree, (s * math.sin(a) * 0.25, y, z0 + math.cos(a) * 0.25), (s * 0.85, 0.75, -0.75), g, w, 0.006 + 0.009 * r + 0.0025 * (i % 2), LEAF, "body", tone=tn * (1, 0.93)[n % 2], curl=0.03, cut=0.12 if n % 3 == 0 else 0)
            n += 1
    for i, y in enumerate((0.26, 0.17, 0.08, -0.01, -0.1, -0.18)):                                 # along the spine
        leaf_on(b, f"spine{i}", tree, (0.012 * (-1) ** i, y, 0.75), (0.25 * (-1) ** i, 1, 0.0), 0.2, 0.1, 0.034 + 0.002 * i, LEAF, "body", tone=1.1, curl=0.05)


def add_garland(b, tree):
    """Moss round the base of the neck, in one lumpy piece, and what hangs from it."""
    rs = np.random.RandomState(4); P = [(0.128, -0.12, 0.575), (0.145, -0.19, 0.53), (0.128, -0.27, 0.475), (0.07, -0.33, 0.43), (0.0, -0.345, 0.41)]
    for s in (1, -1):
        L = spline([np.array(p) * (s, 1, 1) for p in P], n=15)
        for i, p in enumerate(L):
            q = tree.find_nearest(Vector(p)); m = np.array(q[1])
            for j in range(2):
                r = rs.uniform(0.025, 0.037); c = np.array(q[0]) + m * r * 0.45 + rs.uniform(-0.014, 0.014, 3) - (0, 0, 0.02 * j)
                b.add(f"moss{s}{i}{j}", ell(c, (r, r, r * 0.9), sub=2), MOSS[1] if (i + j) % 3 else MOSS[2], "body")
    b.paint(lambda Q: 0.75 * smoothstep(0.1, -0.5, np.sin(Q[:, 0] * 160) + np.sin(Q[:, 2] * 170 + 1) + np.sin(Q[:, 1] * 150)), MOSS[0])
    b.build(voxel=0.0095, smooth=2, band=0.012, wband=0.05, name="moss")


def add_hangings(b, tree):
    tn = ("#35521F", "#4F7A30", "#6F9A42"); at = lambda p, h=0.012: np.array(tree.find_nearest(Vector(p))[0]) + np.array(tree.find_nearest(Vector(p))[1]) * h
    for i, (P, W, f) in enumerate((([(0.175, -0.2, 0.5), (0.185, -0.205, 0.43), (0.19, -0.2, 0.36)], 0.032, (1, -0.4, 0.1)), ([(0.18, 0.02, 0.42), (0.185, 0.03, 0.35), (0.19, 0.03, 0.28)], 0.036, (1, -0.3, 0.1)), ([(0.06, 0.27, 0.42), (0.1, 0.36, 0.37), (0.12, 0.42, 0.29)], 0.042, (0.7, 0.6, 0.4)), ([(-0.05, 0.27, 0.42), (-0.075, 0.35, 0.36), (-0.085, 0.4, 0.27)], 0.04, (-0.5, 0.8, 0.4)),
                                       ([(-0.175, -0.2, 0.5), (-0.185, -0.205, 0.43), (-0.19, -0.2, 0.36)], 0.032, (-1, -0.4, 0.1)), ([(-0.18, 0.02, 0.42), (-0.185, 0.03, 0.35), (-0.19, 0.03, 0.28)], 0.036, (-1, -0.3, 0.1)))):
        Q = [at(p, 0.016) for p in P] if i not in (2, 3) else P
        fern(b, f"fern{i}", Q, W, "body", f, n=9, tones=tn)


def add_hooves(b):
    rs = np.random.RandomState(9)
    for nm, bone, y in (("fore", "leg{s}", FY - 0.006), ("hind", "hind{s}", HY + 0.022)):
        for g in (-1, 1):
            c = np.array([X + 0.007 + 0.0235 * g, y, 0]); O = [c + (u * 0.0255, v, z) for u, v, z in ((-1, 0.034, 0), (1, 0.034, 0), (-1, -0.052, 0), (0.75 * -g, -0.082, 0), (1, -0.05, 0), (-0.85, 0.024, 0.062), (0.85, 0.024, 0.062), (-0.8, -0.034, 0.064), (0.8, -0.034, 0.064))]
            b.add(f"{nm}hoof{g}", hull(O), HOOF, bone, fuse=False, mirror=True, surface="shell")
        # stone about the pastern: a ring of split blocks, two of them rising up the shin
        for i, a in enumerate(np.radians((-90, -35, 20, 75, 130, 185, 235))):
            o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0]); hgt = (0.105, 0.075, 0.09, 0.07, 0.1, 0.07, 0.085)[i]; c = np.array([X + 0.007, y + 0.006, 0.05]) + o * 0.036
            Q = [c + t * u * 0.0265 * (1 - 0.35 * (z > 0.6)) + o * v + (0, 0, z * hgt + rs.uniform(-0.006, 0.006)) for u in (-1, 1) for v, z in ((-0.018, 0), (0.0225, 0.0), (0.028, 0.35), (0.013, 0.8), (-0.012, 1.0))]
            V, Fc = hull(np.array(Q) + rs.uniform(-0.0035, 0.0035, (10, 3))); b.add(f"{nm}rock{i}", (V, Fc), None, bone, tint=lit(V, Fc, STONE), fuse=False, mirror=True, surface="shell")
        if nm == "fore":                                                                    # and a plate of it on each knee
            c = np.array([X + 0.006, FY - 0.049, 0.19]); V, Fc = hull([c + q for q in ((-0.024, 0, 0.026), (0.022, 0, 0.03), (0.028, 0.002, -0.012), (0.004, 0, -0.042), (-0.026, 0.002, -0.014), (0, -0.018, 0.006), (0.008, -0.014, -0.02), (0, 0.02, 0))])
            b.add("knee", (V, Fc), None, bone, tint=lit(V, Fc, STONE), fuse=False, mirror=True, surface="shell")


def add_tail(b):
    b.add("tailcore", outward(tube([(0, 0.24, 0.47), (0.012, 0.32, 0.455), (0.03, 0.385, 0.482), (0.038, 0.405, 0.53)], [0.034, 0.05, 0.049, 0.03], seg=16, per=5)), BROWN, "tail", fuse=False)
    P = [((0.02, 0.31, 0.475), (0.034, 0.385, 0.5), (0.044, 0.405, 0.55), (0.045, 0.392, 0.6)), ((0.03, 0.31, 0.45), (0.052, 0.385, 0.475), (0.064, 0.42, 0.52), (0.07, 0.418, 0.56)), ((0.0, 0.31, 0.45), (0.008, 0.385, 0.475), (0.016, 0.42, 0.52), (0.014, 0.42, 0.565)), ((0, 0.265, 0.45), (0.01, 0.33, 0.42), (0.025, 0.395, 0.415), (0.04, 0.44, 0.45))]
    for i, (Q, R, c) in enumerate(zip(P, ([0.04, 0.046, 0.032, 0.002], [0.032, 0.036, 0.024, 0.002], [0.032, 0.036, 0.024, 0.002], [0.026, 0.034, 0.025, 0.002]), (BROWN, "#6A5638", "#6A5638", "#8C8676"))):
        b.add(f"tail{i}", lick(Q, R, (1, 0, 0), 0.8), c, "tail", fuse=False)


EYEN = (0.74, -0.66, 0.12)
GOAT = [(-1.15, -0.5), (-0.6, 0.2), (0.0, 0.58), (0.6, 0.6), (1.1, 0.1), (0.65, -0.55), (0.0, -0.82), (-0.7, -0.78)]


def alpicorn(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.836)
    add_body(b); tree = b.skin(0.0095)
    add_face(b, tree); add_coat(b, tree)
    ridged(b, "horn", HORNLINE, [0.041, 0.043, 0.041, 0.037, 0.033, 0.027, 0.019, 0.01, 0.002], 13, HORN, MOSS, "head", seed=2, mirror=True)
    add_saddle(b, tree); add_hangings(b, tree); add_hooves(b); add_tail(b)
    parts = [p for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.06); cling(b, ob, parts, ("coat",))
    eyes_of(b, tree, H + (0.062, -0.043, 0.016), EYEN, (0.0275, 0.022), GOAT,
            [(None, lambda u, v: ramp(v, [(-0.8, "#D9C67A"), (0.2, "#A98F4A"), (0.8, "#5E4E2A")]), None), (so.oval(0.42, 0.36, (-0.02, 0.0), n=16, p=3), INK, None), (so.oval(0.17, 0.18, (0.14, 0.3), n=10), "#FFFFFF", None)], INK, brow=(0.2, 0.45), line=0.32, rim=1.25, base=0.0025)
    add_garland(b, tree)
    k.export(out)


if __name__ == "__main__":
    alpicorn(*args())
