# Dogunarch (No. 2344 of our own, grown from Claydol) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dogunarch.py -- <the export's Dogunarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2344-Dogunarch.jpg): the black clay doll grown into an idol. The bowl
# of Claydol's head has become the lid of a great urn, its ring of eight eyes now red stones set in a dark slit, a crown
# of clay on it with a palmette before and behind and horns that end in scrolls; the round body an urn with a mantle over
# its shoulders, painted in ochre and red, two great scrolls on its belly where Claydol had two ringed marks, a red belt
# with a wave, and a foot like a spade it never sets down. Round it float four hands in clay cuffs.
# Bones: body (0, 0, 0.435), head (0, 0, 0.504), arm{s} (+-0.12, 0, 0.366) the raised hands, arm2{s} the lowered ones.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, srgb, unit, spline, frames, eye_look, outward, sibling, args

Bird = sibling("glacirune").Bird

CLAY, CLAY_DARK, CLAY_LIGHT = "#403B36", "#24201D", "#57504A"
STONE, STONE2 = "#7C7060", "#8E7C64"                                   # the raised scrolls; the crown
OCHRE, RED, SLIT = "#B07F3E", "#93402C", "#3A1210"
GEM, GEM_LIGHT, GEM_GLOW = "#E4382E", "#FF9A86", (0.62, 0.05, 0.04)
KY = 0.88                                                               # the urn is a little shallower than wide


def turned(z, r, even=None):
    """A surface of turning: at(u, z, lift) from its half width by height, u metres round it from the front toward +X (even:
    metres of this one half width at every height, so that a mark far round it is not sheared)."""
    z, r = np.array(z, float), np.array(r, float); o = np.argsort(z); z, r = z[o], r[o]
    def at(u, h, lift=0.0):
        u, h, lift = np.broadcast_arrays(np.asarray(u, float), np.asarray(h, float), np.asarray(lift, float))
        R = np.interp(h, z, r); a = u / (even or np.maximum(R, 0.02))
        g = (np.interp(h + 0.008, z, r) - np.interp(h - 0.008, z, r)) / 0.016
        n = np.stack([np.sin(a), -np.cos(a) / KY, -g], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        return np.stack([R * np.sin(a), -KY * R * np.cos(a), h], -1) + n * lift[..., None], n
    at.r = lambda h: float(np.interp(h, z, r))
    return at


def pot(b, name, rows, bone, fuse=False, seg=56):
    """A part of the urn thrown on a wheel: rows of (height, half width, colour) from its foot to its top."""
    V, F = lathe((0, 0, 0), (0, 0, 1), [(0, rows[0][0])] + [(r, z) for z, r, _ in rows] + [(0, rows[-1][0])], seg=seg)
    V = V * (1, KY, 1)
    C = np.vstack([srgb(rows[0][2])[None]] + [np.tile(srgb(c), (seg, 1)) for _, _, c in rows] + [srgb(rows[-1][2])[None]])
    b.add(name, (V, F), None, bone, tint=C, fuse=fuse, surface="shell")


def relief(at, line, half, lift=0.004, sunk=0.006, per=4, sharp=False, closed=False):
    """A line of clay or paint laid on a surface: a low strip with sloped sides along line (u, z), half its half width at
    each place; it follows the surface and keeps its edges."""
    L = np.array([(u, z, 0) for u, z in line], float)
    if not sharp:
        n = (len(L) - 1) * per + 1; L = spline(L, per=per)
    else:
        L = np.concatenate([p + (q - p) * np.linspace(0, 1, per, endpoint=False)[:, None] for p, q in zip(L, L[1:])] + [L[-1:]])
    m = len(L); w = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, np.size(half)), np.atleast_1d(half)) if np.size(half) > 1 else np.full(m, float(half))
    T = np.gradient(L[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
    V = []
    for g, h in ((-1, -sunk), (-0.95, lift * 0.45), (-0.62, lift), (0.62, lift), (0.95, lift * 0.45), (1, -sunk)):
        Q = L[:, :2] + N * (w * g)[:, None]; V.append(at(Q[:, 0], Q[:, 1], h)[0])
    V = np.stack(V, 1).reshape(-1, 3); k = 6
    F = [[i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j] for i in range(m - 1) for j in range(k)]
    F += [list(range(k))[::-1], [(m - 1) * k + j for j in range(k)]]
    return outward((V, F))


def panel(at, outline, lift, sunk=0.02, rings=5, per=5, bevel=0.955):
    """A plate lying on the urn (its outline in u, z, star-shaped about its middle), its rim rounded over."""
    o = spline([(*p, 0) for p in outline], per=per, closed=True)[:, :2]; c = o.mean(0); m = len(o)
    G = [(t, lift) for t in np.linspace(0.04, bevel, rings)] + [(0.985, lift * 0.8), (1.0, lift * 0.45), (1.0, -sunk), (0.5, -sunk), (0.04, -sunk)]
    V = np.vstack([at(*(c + (o - c) * t).T, h)[0] for t, h in G]); F = []
    for i in range(len(G) - 1):
        F += [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for j in range(m)]
    F += [list(range(m))[::-1], [(len(G) - 1) * m + j for j in range(m)]]
    return outward((V, F))


def curl(c, r, turns, a0, hand=1, n=30, r0=0.1):
    """The line of a scroll in u, z: from its heart out to r, ending at the angle a0 (degrees from +u)."""
    t = np.linspace(0, 1, n); q = math.radians(a0) - hand * 2 * math.pi * turns * (1 - t); s = r * (r0 + (1 - r0) * t)
    return [(c[0] + s_ * math.cos(a), c[1] + s_ * math.sin(a)) for s_, a in zip(s, q)]


# the urn's own line, and the plates laid over it
ROWS = [(0.188, 0.05, CLAY_DARK), (0.2, 0.052, CLAY), (0.218, 0.058, CLAY), (0.224, 0.082, CLAY_LIGHT), (0.23, 0.104, CLAY_LIGHT), (0.236, 0.106, CLAY),
        (0.262, 0.115, CLAY), (0.266, 0.128, CLAY_LIGHT), (0.272, 0.131, RED), (0.306, 0.142, RED), (0.311, 0.15, CLAY_LIGHT), (0.318, 0.156, CLAY_LIGHT), (0.326, 0.159, CLAY), (0.35, 0.172, CLAY),
        (0.372, 0.184, CLAY), (0.382, 0.192, CLAY_LIGHT), (0.392, 0.191, CLAY), (0.42, 0.193, CLAY), (0.45, 0.19, CLAY), (0.48, 0.178, CLAY), (0.505, 0.158, CLAY), (0.525, 0.134, CLAY), (0.545, 0.115, CLAY_DARK)]
URN = turned([z for z, _, _ in ROWS], [r for _, r, _ in ROWS])
MANTLE = turned([0.36, 0.42, 0.45, 0.48, 0.505, 0.525, 0.55], [0.194, 0.197, 0.192, 0.181, 0.162, 0.141, 0.112])
HEAD = [(0.53, 0.098, CLAY_DARK), (0.535, 0.116, CLAY), (0.546, 0.131, CLAY), (0.562, 0.139, CLAY), (0.585, 0.142, CLAY), (0.607, 0.139, CLAY), (0.622, 0.13, CLAY), (0.634, 0.112, CLAY), (0.64, 0.09, CLAY)]
LID = turned([z for z, _, _ in HEAD], [r for _, r, _ in HEAD], even=0.142)
EYE_Z = 0.5845


def add_urn(b):
    pot(b, "urn", ROWS, "body")
    st = dict(fuse=False, surface="shell")
    for side in (0, 1):                                                            # before, and the same behind
        T = "fb"[side]
        def on(at):
            half = lambda h: math.pi * at.r(h)
            if not side:
                return at
            def g(u, h, lift=0.0):
                return at(np.asarray(u, float) + math.pi * np.interp(h, Z_, [at.r(z) for z in Z_]), h, lift)
            Z_ = np.linspace(0.18, 0.7, 260); g.r = at.r
            return g
        S, M = on(URN), on(MANTLE)
        # the mantle's bib: a wide apron of clay from under the head to the breast, its lip rolled
        bib = [(-0.105, 0.527), (0.0, 0.533), (0.105, 0.527), (0.172, 0.502), (0.166, 0.487), (0.105, 0.448), (0.05, 0.431), (0.0, 0.427), (-0.05, 0.431), (-0.105, 0.448), (-0.166, 0.487), (-0.172, 0.502)]
        b.add(f"bib{T}", panel(M, bib, 0.024, sunk=0.03), CLAY, "body", **st)
        b.add(f"biblip{T}", relief(M, [(-0.17, 0.498), (-0.105, 0.452), (-0.05, 0.435), (0, 0.431), (0.05, 0.435), (0.105, 0.452), (0.17, 0.498)], 0.0055, 0.0285, per=6), CLAY_LIGHT, "body", **st)
        for i, u in enumerate(np.linspace(-0.1, 0.1, 8)):                          # a row of ochre pegs under the head
            b.add(f"peg{T}{i}", relief(M, [(u, 0.523), (u * 1.08, 0.506)], 0.0052, 0.027, sunk=0.004, sharp=True), OCHRE, "body", **st)
        for s in (1, -1):
            key = [(0.012, 0.449), (0.012, 0.49), (0.053, 0.49), (0.053, 0.462), (0.031, 0.462), (0.031, 0.475)]
            b.add(f"key{T}{s}", relief(M, [(u * s, z) for u, z in key], 0.0052, 0.0275, sunk=0.004, sharp=True, per=3), OCHRE, "body", **st)
            b.add(f"sash{T}{s}", relief(M, [(s * 0.076, 0.462), (s * 0.095, 0.481), (s * 0.125, 0.492), (s * 0.152, 0.508)], [0.0045, 0.0085, 0.0085, 0.003], 0.0275, sunk=0.004), RED, "body", **st)
            b.add(f"sash2{T}{s}", relief(M, [(s * 0.07, 0.483), (s * 0.09, 0.499), (s * 0.118, 0.51), (s * 0.134, 0.516)], [0.003, 0.0055, 0.005, 0.002], 0.0275, sunk=0.004), OCHRE, "body", **st)
            # the belly's two great scrolls, a sweep running off each to the flank
            c = (0.052 * s, 0.372)
            L = curl(c, 0.034, 1.6, 90 if s > 0 else 90, hand=-s, n=34)
            L += [(s * 0.075, 0.402), (s * 0.12, 0.374), (s * 0.17, 0.357), (s * 0.23, 0.352)]
            b.add(f"scroll{T}{s}", relief(S, L, [0.0045, 0.0062, 0.0062, 0.006, 0.0045], 0.0065, per=2), STONE, "body", **st)
            b.add(f"sweep{T}{s}", relief(S, [(s * 0.012, 0.345), (s * 0.05, 0.332), (s * 0.12, 0.33), (s * 0.2, 0.333)], [0.002, 0.005, 0.005, 0.0025], 0.006), STONE, "body", **st)
        for i, u in enumerate(np.linspace(-0.125, 0.125, 6)):                      # teeth under the belt
            b.add(f"tooth{T}{i}", relief(S, [(u, 0.258), (u * 0.95, 0.241)], 0.0085, 0.005, sharp=True), CLAY_LIGHT, "body", **st)
        U = np.linspace(-0.205, 0.205, 25)
        b.add(f"wave{T}", relief(S, [(u, 0.2885 + 0.0085 * math.sin(u * 62)) for u in U], 0.0044, 0.0045, per=2), OCHRE, "body", **st)
        for i, u in enumerate((-0.028, 0.0, 0.028)):
            b.add(f"foottooth{T}{i}", relief(S, [(u, 0.216), (u * 0.92, 0.2)], 0.0048, 0.004, sharp=True), RED, "body", **st)
    # the shoulders: a plate each side, a scroll before and behind on it, red rings over its crown
    for s, sn in ((1, "R"), (-1, "L")):
        Z_ = np.linspace(0.18, 0.7, 260); R_ = [MANTLE.r(z) for z in Z_]
        def M(u, h, lift=0.0, s=s):
            return MANTLE(np.asarray(u, float) * s + s * math.pi / 2 * np.interp(h, Z_, R_), h, lift)
        P = [(-0.275, 0.437), (-0.2, 0.415), (-0.11, 0.396), (0, 0.4), (0.11, 0.396), (0.2, 0.415), (0.275, 0.437), (0.2, 0.468), (0.1, 0.515), (0, 0.527), (-0.1, 0.515), (-0.2, 0.468)]
        b.add(f"pauldron{sn}", panel(M, P, 0.0125, rings=6), CLAY, "body", **st)
        b.add(f"pauldronlip{sn}", relief(M, [(-0.268, 0.437), (-0.2, 0.419), (-0.11, 0.4), (0, 0.404), (0.11, 0.4), (0.2, 0.419), (0.268, 0.437)], 0.0055, 0.0165, per=6), CLAY_LIGHT, "body", **st)
        for f in (1, -1):
            c = (-0.125 * f, 0.445)
            L = curl(c, 0.0235, 1.5, 250 if f > 0 else 290, hand=f, n=28) + [(-0.09 * f, 0.422), (-0.045 * f, 0.436), (-0.012 * f, 0.458)]
            b.add(f"whorl{sn}{f}", relief(M, L, [0.0045, 0.0055, 0.0062, 0.0062, 0.003], 0.0165, sunk=0.004, per=2), OCHRE, "body", **st)
            b.add(f"dart{sn}{f}", relief(M, [(-0.172 * f, 0.441), (-0.205 * f, 0.434)], [0.0095, 0.0012], 0.0155, sunk=0.004, sharp=True), RED, "body", **st)
        for i, (f, r) in enumerate(((1, 0.008), (1, 0.022), (-1, 0.008), (-1, 0.022))):
            q = np.linspace(-0.45, math.pi + 0.45, 15)
            b.add(f"ring{sn}{i}", relief(M, [(-0.048 * f + r * math.cos(a), 0.476 + 0.85 * r * math.sin(a)) for a in q], 0.005, 0.0162, sunk=0.004, per=2), RED, "body", **st)


def add_foot(b):
    """The spade it stands on air by: a flat shield of clay, a raised rim, two scrolls and a stud on its face."""
    O = [(0.034, 0.196), (0.036, 0.186), (0.05, 0.172), (0.078, 0.168), (0.103, 0.16), (0.105, 0.148), (0.097, 0.128), (0.07, 0.105), (0.03, 0.09), (0, 0.087)]
    O = [tuple(p[:2]) for p in spline([(x, z, 0) for x, z in O], per=3)]; O = O + [(-x, z) for x, z in O[-2::-1]]
    c = np.array([0, 0.14]); W = np.array(O); m = len(W)
    V = np.vstack([np.stack([c[0] + (W[:, 0] - c[0]) * t, np.full(m, y), np.maximum(c[1] + (W[:, 1] - c[1]) * t, 0.087)], 1) for t, y in ((0.86, -0.052), (1.0, -0.04), (1.0, 0.04), (0.86, 0.052))])
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(3) for j in range(m)]
    from sculptkit import earclip
    pts = V[:m][:, [0, 2]]; sgn = (pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1]).sum()
    idx = list(range(m)) if sgn > 0 else list(range(m))[::-1]; T = earclip(pts[idx])
    if sgn > 0:
        F = [f[::-1] for f in F]
    F += [[idx[a] for a in t] for t in T] + [[3 * m + idx[a] for a in t[::-1]] for t in T]
    b.add("spade", outward((V, F)), CLAY, "body", fuse=False, surface="shell")
    for y, T in ((-0.052, "f"), (0.052, "b")):
        g = -1 if y < 0 else 1
        def at(u, z, lift=0.0, y=y, g=g):
            u, z, lift = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float), np.asarray(lift, float))
            return np.stack([u, y + g * lift, z], -1), None
        rim = [(0.03, 0.188), (0.045, 0.166), (0.074, 0.16), (0.09, 0.15), (0.08, 0.13), (0.055, 0.11), (0.0, 0.0965), (-0.055, 0.11), (-0.08, 0.13), (-0.09, 0.15), (-0.074, 0.16), (-0.045, 0.166), (-0.03, 0.188)]
        b.add(f"spaderim{T}", relief(at, rim, 0.0055, 0.006, per=3), CLAY_LIGHT, "body", fuse=False, surface="shell")
        for s in (1, -1):
            b.add(f"spadecurl{T}{s}", relief(at, curl((0.045 * s, 0.141), 0.0165, 1.2, 110 if s > 0 else 70, hand=s, n=20), 0.0042, 0.006, per=2), STONE, "body", fuse=False, surface="shell")
        b.add(f"spadebar{T}", relief(at, [(0, 0.186), (0, 0.112)], [0.006, 0.0105], 0.006, sharp=True), STONE, "body", fuse=False, surface="shell")


def eye_place(i):
    a = math.radians(45.0 * i); (p,), (n,) = LID([a * LID.r(EYE_Z)], [EYE_Z])
    return p, unit(n[0], n[1], n[2] * 0.6), a


def add_head(b):
    pot(b, "lid", HEAD, "head", fuse=True)
    st = dict(fuse=False, surface="shell")
    R = LID.r(EYE_Z); step = R * math.pi / 4
    # the slit that runs from eye to eye, a round socket at each, and the toothed half rings over and under them
    U = np.linspace(-math.pi * R, math.pi * R, 65)
    b.add("slit", relief(LID, [(u, EYE_Z) for u in U], 0.0078, 0.0022, per=1), SLIT, "head", **st)
    for i in range(8):
        u0 = step * i
        q = np.linspace(0, 2 * math.pi, 23)
        b.add(f"socket{i}", panel(LID, [(u0 + 0.0315 * math.cos(a), EYE_Z + 0.0315 * math.sin(a)) for a in q[:-1:2]], 0.0036, sunk=0.006, rings=3, per=2), SLIT, "head", **st)
        for h in (1, -1):
            q = np.linspace(0.3, math.pi - 0.3, 11) * h
            b.add(f"arch{i}{h}", relief(LID, [(u0 + 0.0415 * math.cos(a), EYE_Z + 0.0385 * math.sin(a)) for a in q], 0.0058, 0.0055, per=2), STONE, "head", **st)
    # the painted band and the crown's own ring over the lid
    pot(b, "collar", [(0.63, 0.1, CLAY), (0.637, 0.1, CLAY_LIGHT), (0.642, 0.09, CLAY), (0.66, 0.086, CLAY), (0.664, 0.094, STONE), (0.669, 0.096, STONE), (0.673, 0.089, CLAY_LIGHT), (0.692, 0.0885, CLAY_LIGHT), (0.696, 0.099, STONE2), (0.703, 0.1, STONE2), (0.707, 0.092, STONE2), (0.7075, 0.07, CLAY_DARK)], "head")
    C = turned([0.63, 0.642, 0.66, 0.673, 0.692, 0.7], [0.1, 0.09, 0.086, 0.089, 0.0885, 0.09])
    U = np.linspace(-math.pi * 0.088, math.pi * 0.088, 65)
    b.add("collarwave", relief(C, [(u * C.r(0.651) / 0.088, 0.651 + 0.0055 * math.sin(u / 0.088 * 8)) for u in U], 0.0036, 0.004, per=1), OCHRE, "head", **st)
    b.add("ringwave", relief(C, [(u, 0.6825 + 0.0065 * (1 if math.sin(u / 0.088 * 9) > 0 else -1) * min(1, abs(math.sin(u / 0.088 * 9)) * 2)) for u in U], 0.003, 0.004, per=1), STONE2, "head", **st)


def add_crown(b):
    st = dict(fuse=False, surface="shell")
    o = np.array([0, 0, 0.7])
    # horns of clay round the ring, each rolled outward into a scroll at its end; the taller toward the front and the back
    for i, (a, H, lean, r) in enumerate(((36, 0.088, 0.018, 0.0165), (68, 0.074, 0.03, 0.0175), (112, 0.074, 0.03, 0.0175), (144, 0.088, 0.018, 0.0165))):
        for s in (1, -1):
            q = math.radians(a * s); d = np.array([math.sin(q), -KY * math.cos(q), 0]); d /= np.linalg.norm(d); z = np.array([0, 0, 1.0])
            p0 = o + np.array([math.sin(q) * 0.08, -KY * math.cos(q) * 0.08, 0.0])
            c = d * (lean + r) + z * (H - r)                                   # the scroll's heart, seen along the ring
            L = [d * 0 + z * -0.006, d * 0.001 + z * H * 0.3, d * lean * 0.45 + z * H * 0.62]
            t = np.linspace(0, 1, 15); g = math.pi - 2 * math.pi * 1.15 * t; rr = r * (1 - 0.72 * t)
            L += [c + d * x * math.cos(y) + z * x * math.sin(y) for x, y in zip(rr, g)]
            P = p0 + np.array(L); T, A, B = frames(P, face=np.cross(d, z))
            w = np.interp(np.linspace(0, 1, len(P)), [0, 0.15, 0.4, 1], [0.021, 0.0155, 0.0135, 0.0105]); h = np.interp(np.linspace(0, 1, len(P)), [0, 0.2, 1], [0.0085, 0.0068, 0.005])
            V = np.concatenate([[p + e * h_ * x + f * w_ * y for x, y in ((-1, -0.8), (-1, 0.8), (-0.6, 1), (0.6, 1), (1, 0.8), (1, -0.8), (0.6, -1), (-0.6, -1))] for p, e, f, w_, h_ in zip(P, A, B, w, h)])
            m = len(P); F = [[j * 8 + x, j * 8 + (x + 1) % 8, j * 8 + 8 + (x + 1) % 8, j * 8 + 8 + x] for j in range(m - 1) for x in range(8)] + [list(range(8))[::-1], [m * 8 - 8 + x for x in range(8)]]
            k = np.repeat(np.linspace(0, 1, m), 8)[:, None]
            b.add(f"horn{i}{s}", outward((V, F)), None, "head", tint=srgb(CLAY_LIGHT) * (1 - k ** 0.5) + srgb(STONE2) * k ** 0.5, **st)
    # the palmettes before and behind: a fluted leaf of clay with a lifted rib, a low scroll each side of its foot
    leaf = [(-0.026, 0.0), (-0.034, 0.03), (-0.047, 0.066), (-0.043, 0.078), (-0.031, 0.081), (-0.024, 0.096), (-0.011, 0.103), (0, 0.114)]
    leaf = leaf + [(-x, z) for x, z in leaf[-2::-1]]
    for f, T in ((-1, "f"), (1, "b")):
        y0 = f * KY * 0.08; ez = unit(0, f * 0.16, 1); ex = np.array([1.0, 0, 0])
        org = np.array([0, y0, 0.7])
        b.add(f"palm{T}", slab(leaf, org, ex, ez, 0.02), "#6E6254", "head", **st)
        n = np.array([0, f, 0]) - ez * ez[1] * f; n = unit(*n)
        def at(u, z, lift=0.0, org=org, ez=ez, n=n):
            u, z, lift = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float), np.asarray(lift, float))
            return org + u[..., None] * ex + z[..., None] * ez + n * (0.01 + lift)[..., None], None
        rim = [(-0.022, 0.0), (-0.03, 0.03), (-0.041, 0.066), (-0.036, 0.074), (-0.026, 0.076), (-0.019, 0.09), (-0.009, 0.097), (0, 0.107)]
        rim = rim + [(-x, z) for x, z in rim[-2::-1]]
        b.add(f"palmrim{T}", relief(at, rim, 0.005, 0.005, per=3), STONE2, "head", **st)
        for i, x in enumerate((-0.0135, 0, 0.0135)):
            b.add(f"rib{T}{i}", relief(at, [(x * 0.7, 0.004), (x * 1.0, 0.04), (x * 1.7, 0.066 + 0.018 * (i == 1))], [0.003, 0.0042, 0.0045], 0.0045), STONE2, "head", **st)
    for i, a in enumerate((52, 90, 128)):                                            # low scrolls lying on the ring between the horns
        for s in (1, -1):
            q = math.radians(a * s); d = unit(math.sin(q), -math.cos(q), 0); t = np.array([math.cos(q), math.sin(q), 0]) * s
            p = o + np.array([math.sin(q) * 0.078, -KY * math.cos(q) * 0.078, 0.022])
            def at(u, z, lift=0.0, p=p, t=t, d=d):
                u, z, lift = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float), np.asarray(lift, float))
                return p + u[..., None] * t + z[..., None] * np.array([0, 0, 1.0]) + d * lift[..., None], None
            b.add(f"lowcurl{i}{s}", relief(at, curl((0, 0), 0.0185, 1.3, 250, n=22), 0.0052, 0.011, sunk=0.006, per=2), STONE2, "head", **st)
    b.add("cap", outward(ell(o + (0, 0, 0.0), (0.074, 0.074 * KY, 0.02), sub=3)), CLAY_DARK, "head", **st)


# ---- the hands ------------------------------------------------------------------------------------------------------------------
def gem(b, name, p, n, r, bone, mirror=True):
    p, n = np.array(p, float), unit(*n)
    x = np.cross(n, (0.1, 0.2, 1.0)); x /= np.linalg.norm(x); M = np.stack([x, np.cross(n, x), n])
    V, F = ell((0, 0, 0), (r, r, r * 0.62), sub=2)
    k = np.clip((V @ M @ unit(0.3, -0.5, 0.8)) / r, 0, 1)[:, None] ** 3
    b.add(name, (p + V @ M, F), None, bone, tint=srgb(GEM) * (1 - k) + srgb(GEM_LIGHT) * k, fuse=False, mirror=mirror, glow=GEM_GLOW, surface="shell")


def add_hand(b, tag, bone, wrist, d, palm, curlup, gems):
    """A clay hand in its cuff: d the way it points, palm the way its palm looks, its thumb on the urn's side."""
    w, d = np.array(wrist, float), unit(*d); palm = np.array(palm, float); palm = unit(*(palm - d * (palm @ d))); t = np.cross(d, palm)
    if t[0] > 0:
        t = -t                                                               # toward the urn from the +X side
    at = lambda f, u, h: w + d * f + t * u + palm * h
    # the cuff, open behind with a dark floor
    prof = [(0, -0.012), (0.03, -0.012), (0.041, -0.014), (0.0435, -0.02), (0.041, -0.026), (0.042, -0.032), (0.049, -0.072), (0.053, -0.076), (0.0545, -0.083), (0.051, -0.089), (0.044, -0.088), (0.04, -0.07), (0, -0.07)]
    V, F = lathe(w, d, prof, seg=36); cs = [CLAY, CLAY, STONE, STONE, STONE, CLAY, CLAY, STONE, STONE, STONE, CLAY_LIGHT, CLAY_DARK, CLAY_DARK]
    C = np.vstack([srgb(cs[0])[None]] + [np.tile(srgb(c), (36, 1)) for c in cs[1:-1]] + [srgb(cs[-1])[None]])
    b.add(f"cuff{tag}", (V, F), None, bone, tint=C, fuse=False, mirror=True, surface="shell")
    def cuff(u, z, lift=0.0):                                                # u round it from the side away from the palm
        u, z, lift = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float), np.asarray(lift, float))
        R = 0.042 + 0.007 * (-z - 0.032) / 0.04 + lift; a = u / 0.045
        return w + d * z[..., None] + (t * np.sin(a)[..., None] - palm * np.cos(a)[..., None]) * R[..., None], None
    for i, u in enumerate((-0.047, 0.047, 0.141)):
        b.add(f"cuffcurl{tag}{i}", relief(cuff, curl((u, -0.052), 0.0145, 1.2, 90, n=18), 0.0036, 0.0045, sunk=0.004, per=2), STONE, bone, fuse=False, mirror=True, surface="shell")
    for i, u in enumerate((0.0, 0.094, -0.094)):
        p = cuff([u], [-0.053], [0.001])[0][0]; q = w - d * 0.053
        gem(b, f"cuffgem{tag}{i}", p, p - q, 0.0105, bone)
    # palm, fingers half closed, thumb
    b.add(f"palm{tag}", tube([at(-0.016, 0, 0), at(0.012, 0, 0.0), at(0.036, -0.002, 0.002)], [0.029, 0.034, 0.031]), CLAY, bone, mirror=True)
    b.add(f"heel{tag}", ell(at(0.016, 0.016, 0.012), (0.021, 0.021, 0.021)), CLAY, bone, mirror=True)
    for i, (u, L, bend) in enumerate(((0.032, 0.088, 0.75), (0.011, 0.1, 0.5), (-0.0105, 0.092, 0.85), (-0.031, 0.076, 1.15))):
        q = bend * curlup; f = at(0.034 - 0.004 * abs(i - 1.3), u * 0.86, 0.0); P = [f]
        for j, g in enumerate((0.1, 0.55, 1.0)):
            e = q * g * 1.5; P.append(P[-1] + (d * math.cos(e) + palm * math.sin(e) + t * u * 7.5 * (1.1 - g)) * L * (0.4, 0.34, 0.26)[j])
        b.add(f"finger{tag}{i}", outward(tube(P, [0.0132, 0.0137, 0.013, 0.0108], seg=12, per=4)), CLAY, bone, fuse=False, mirror=True, surface="shell")
        if gems:
            gem(b, f"nail{tag}{i}", P[1] - palm * 0.0125 + d * 0.004, -palm + d * 0.25, 0.0085, bone)
    P = [at(0.0, 0.02, 0.008), at(0.02, 0.048, 0.018), at(0.043, 0.063, 0.026), at(0.062, 0.062, 0.03)]
    b.add(f"thumb{tag}", outward(tube(P, [0.0165, 0.0155, 0.0142, 0.0118], seg=12, per=4)), CLAY, bone, fuse=False, mirror=True, surface="shell")
    if gems:
        gem(b, f"seal{tag}", at(0.018, 0.0, -0.032), -palm, 0.0165, bone)


def add_hands(b):
    # raised beside the head, palms to whoever stands before it; and lowered, the backs with their stones outward
    add_hand(b, "up", "arm{s}", (0.288, 0.0, 0.545), (0.16, -0.05, 1), (-0.25, -1, 0.1), 0.7, False)
    add_hand(b, "low", "arm2{s}", (0.272, -0.02, 0.316), (0.16, -0.12, -1), (-0.6, 0.8, -0.1), 0.75, True)


# ---- the eyes --------------------------------------------------------------------------------------------------------------------
def dogunarch(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_urn(b); add_foot(b); add_head(b); add_crown(b); add_hands(b)
    b.build(voxel=0.0055, smooth=3, band=0.006, wband=0.03)

    R = 0.0226
    def eyes(state):
        for i in range(8):
            p, n, a = eye_place(i); s = 0 if i in (0, 4) else (1 if i < 4 else -1)
            x = unit(-n[1], n[0], 0); z = np.cross(n, x); z = z if z[2] > 0 else -z
            M = np.stack([x, z, n]); c = p + n * 0.0035
            if state in ("Open", "Fierce"):
                V, F = ell((0, 0, 0), (R, R, R * 0.62), sub=3)
                if state == "Fierce":                                          # a lid of clay down over it, toward the front
                    m = np.minimum(0.3 * R + 0.5 * s * V[:, 0] * (1 if i != 4 else 0) + (0.42 * np.abs(V[:, 0]) if s == 0 else 0), R)
                    V = np.stack([V[:, 0], np.minimum(V[:, 1], m), V[:, 2]], 1)
                h = np.exp(-(((V[:, 0] + 0.28 * R) / (0.24 * R)) ** 2 + ((V[:, 1] - (0.34 if state == "Open" else -0.05) * R) / (0.24 * R)) ** 2)) * (V[:, 2] > 0)
                lo = np.clip(-V[:, 1] / R, 0, 1) * 0.35
                C = srgb(GEM)[None] * (1 - lo[:, None]) * (1 - h[:, None]) + srgb("#FFD8CC")[None] * h[:, None]
                b.add(f"gem{i}", outward((c + V @ M, F)), None, "head", tint=C, fuse=False, glow=GEM_GLOW, surface="shell")
                if state == "Fierce":
                    q = np.linspace(-1.15, 1.15, 7) * R; m = 0.36 * R + (0.5 * s * q if s else 0.42 * np.abs(q))
                    L = [c + M[0] * u + M[1] * v + M[2] * R * 0.5 * math.sqrt(max(1.35 - (u / R) ** 2, 0.02)) for u, v in zip(q, m)]
                    b.add(f"lid{i}", outward(tube(L, [0.003, 0.006, 0.0068, 0.0068, 0.0068, 0.006, 0.003], seg=8, per=3)), STONE, "head", fuse=False, surface="shell")
            else:
                f = {"Shut": lambda u: -0.02 - 0.32 * (1 - u * u), "Smile": lambda u: -0.2 + 0.5 * (1 - u * u)}.get(state)
                V, F = ell((0, 0, 0), (R * 1.02, R * 1.02, R * 0.3), sub=3)
                b.add(f"shut{i}", (c + V @ M, F), CLAY_LIGHT, "head", fuse=False, surface="shell")
                U = np.linspace(-0.86, 0.86, 9)
                lines = [[(u, f(u)) for u in U]] if f else [[(-0.8 * (s or 1), 0.0), (0, 0.24), (0.8 * (s or 1), 0.5)], [(-0.8 * (s or 1), 0.0), (0, -0.24), (0.8 * (s or 1), -0.5)]]
                for j, L in enumerate(lines):
                    P = [c + M[0] * u * R + M[1] * v * R + M[2] * (R * 0.3 * math.sqrt(max(1 - u * u - v * v, 0)) + 0.0015) for u, v in L]
                    b.add(f"line{i}{j}", outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 0.7, 1], [0.002, 0.0058, 0.0058, 0.002]), seg=8, per=2)), GEM, "head", fuse=False, glow=GEM_GLOW, surface="shell")
    # each state is built by the bird's own build, so that the stones keep their light
    plain = k.build
    def coloured(**kw):
        k.build = plain; ob = b.build(**kw); k.build = coloured
        return ob
    k.build = coloured; k.eye_states(eyes); k.build = plain
    k.export(out)


if __name__ == "__main__":
    dogunarch(*args())
