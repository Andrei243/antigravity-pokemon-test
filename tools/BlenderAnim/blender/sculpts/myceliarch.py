# Myceliarch (No. 2949 of our own, grown from Toedscruel) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/myceliarch.py -- <the export's Myceliarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2949-Myceliarch.jpg) and its three views: Toedscruel grown into a
# whole forest's root: the cap gone pale and broad as a tree's crown, tipped back so that its dark gills look forward, a
# ring of small caps crowded round its brim (what a player must see first); under it a trunk of twisted roots with two lit
# slits for eyes, and a skirt of dark tentacles that writhe out to all sides with threads of mycelium spun between them and
# spots of pale blue light along them. The spout, the pads and the two pink domes of its forebear are gone.
# Joints: body (0, 0, 0.704), head (0, 0, 0.792), arm (0.063, -0.021, 0.649), seven legs round (0, 0, 0.638).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, unit, spline, frames, smoothstep, inside, outward, sibling, args

gl, ra, so, ex = sibling("glacirune"), sibling("raitenko"), sibling("somnarna"), sibling("excavabbit")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
normals = sibling("atlascross").normals
eased = sibling("mephitarch").eased

CREAM, CREAML, CREAMD, CREAMS = "#CDC4B2", "#DCD4C5", "#AC9F8A", "#8C7F6E"
GILL, GILLD, GILLS = "#8E7A64", "#57483A", "#3E342B"
BARK, BARKL, BARKD, CRACK = "#36322B", "#4A463C", "#211E1A", "#12110F"
ROOT, TIP, WEB = "#3B362D", "#5B4E39", "#CBC5B8"
LIGHT, LIT, GLOW = "#C4F6F8", "#4CB9CC", "#7FE4F0"

CC, R = np.array([0.0, 0.012, 0.708]), 0.425                                   # the cap's rim: its middle and its breadth
LEAN = math.radians(20)                                                      # tipped back, its brim lifted in front
CU, CF, CX = np.array([0, math.sin(LEAN), math.cos(LEAN)]), np.array([0, -math.cos(LEAN), math.sin(LEAN)]), np.array([1.0, 0, 0])
OUT = [(0.0, 0.595), (0.16, 0.582), (0.34, 0.53), (0.52, 0.44), (0.68, 0.33), (0.82, 0.212), (0.93, 0.095), (0.995, 0.0)]


class Facing(Bird):
    """The trunk and its face, turned a little toward the front camera; a mirrored pair is mirrored before the turn."""
    M = np.array([[math.cos(0.23), -math.sin(0.23), 0], [math.sin(0.23), math.cos(0.23), 0], [0, 0, 1.0]])

    def out(self, V):
        return np.asarray(V, float) @ self.M.T

    def back(self, P):
        return np.asarray(P, float) @ self.M

    def add(self, name, shape, colour, bone, mirror=False, **kw):
        if mirror:
            V, F = shape; super().add(name + "L", (np.asarray(V) * (-1, 1, 1), [f[::-1] for f in F]), colour, bone, **kw); name += "R"
        super().add(name, shape, colour, bone, **kw)


def cap_at(r, a, h):
    """A place of the cap: r and h in shares of its breadth, a round it from its front toward +X."""
    r, a, h = np.broadcast_arrays(np.asarray(r, float), np.asarray(a, float), np.asarray(h, float)); w = 1 + 0.022 * np.sin(5 * a + 0.6) * r ** 3; y = h + 0.018 * np.sin(4 * a + 2.0) * r ** 4
    return CC + R * ((r * w * np.sin(a))[..., None] * CX + (r * w * np.cos(a))[..., None] * CF + y[..., None] * CU)


def top_at(r, a):
    """A place on the cap's top and the way out of it."""
    H = lambda q: np.interp(q, [p[0] for p in OUT], [p[1] for p in OUT]); p = cap_at(r, a, H(r)); e = 0.03
    n = np.cross(cap_at(r + e, a, H(r + e)) - cap_at(r - e, a, H(r - e)), cap_at(r, a + e, H(r)) - cap_at(r, a - e, H(r))); n = unit(*n)
    return p, n * (1 if n @ CU > 0 else -1)


def add_cap(b):
    m = 144; A = np.linspace(-math.pi, math.pi, m, endpoint=False); rows, C = [], []
    def ring(r, h, c):
        rows.append(cap_at(r, A, h)); C.append(np.broadcast_to(c, (m, 3)))
    for r, h, _ in spline([(r, h, 0) for r, h in OUT], per=3)[1:]:
        blot = 0.5 + 0.5 * np.sin(4 * A + 7 * r) * np.sin(3 * A - 5 * r + 1.0); ring(r, h, ramp(np.clip(r + 0.16 * (blot - 0.5) * smoothstep(0.15, 0.5, r), 0, 1), [(0, CREAML), (0.35, CREAML), (0.62, CREAM), (0.9, CREAM), (1, CREAMD)]))
    ring(1.012, -0.04, srgb(CREAM)); ring(1.0, -0.078, srgb(CREAMD)); ring(0.955, -0.098, srgb(CREAMS)); ring(0.905, -0.078, srgb(GILLD))
    # the gills: pleats that run in from the brim to the trunk, every other fold in shadow
    k = np.arange(m) % 4; g = np.where((k == 0)[:, None], srgb(GILLS), np.where((k == 2)[:, None], srgb(GILL), srgb(GILLD) * 0.5 + srgb(GILL) * 0.5)); lift = np.where(k == 0, 0.018, np.where(k == 2, -0.012, 0.0))
    for r, h in ((0.88, -0.05), (0.74, 0.012), (0.58, 0.07), (0.42, 0.115), (0.28, 0.14)):
        ring(r, h + lift, g * (0.55 + 0.5 * r))
    ring(0.1, 0.15, srgb(GILLS))
    V, F = ex.solid(np.array(rows)); b.add("cap", (V, F), None, "head", tint=np.clip(np.vstack([np.vstack(C), srgb(CREAML)[None], srgb(GILLS)[None]]), 0, 1), fuse=False, surface="leaf")


def small_cap(b, name, p, n, r, tall, seed, seg=16):
    """A small mushroom in one mesh: a stem out of the brim and a domed cap over pale gills, standing up as it can."""
    rs = np.random.RandomState(seed); z = unit(*(n * 0.55 + np.array([0, -0.06, 1.0]) + rs.uniform(-0.14, 0.14, 3))); x = unit(*np.cross((0.2, 1, 0), z)); y = np.cross(z, x); s = r * 0.27
    rows = [(s * 1.3, -0.3 * tall, CREAMS), (s, 0.15 * tall, CREAMD), (s * 0.92, tall, CREAMS), (r * 0.5, tall + r * 0.06, GILLD), (r * 0.9, tall - r * 0.1, GILL), (r * 1.0, tall - r * 0.12, CREAMD), (r * 1.03, tall - r * 0.03, CREAMD), (r * 0.93, tall + r * 0.2, CREAM), (r * 0.68, tall + r * 0.44, CREAM), (r * 0.36, tall + r * 0.6, CREAML)]
    a = np.arange(seg) * 2 * math.pi / seg; w = 1 + 0.06 * np.sin(2 * a + seed) + 0.04 * np.sin(3 * a); V, C = [], []
    for q, h, c in rows:
        V.append(p + (np.outer(np.cos(a) * w, x) + np.outer(np.sin(a) * w, y)) * q + z * h); C.append(np.tile(srgb(c), (seg, 1)))
    V = np.vstack(V + [p[None] - z * 0.3 * tall, p[None] + z * (tall + r * 0.65)]); C = np.vstack(C + [srgb(CREAMS)[None], srgb(CREAML)[None]]); m = len(rows)
    F = [[i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j] for i in range(m - 1) for j in range(seg)] + [[m * seg, (j + 1) % seg, j] for j in range(seg)] + [[m * seg + 1, (m - 1) * seg + j, (m - 1) * seg + (j + 1) % seg] for j in range(seg)]
    b.add(name, outward((V, F)), None, "head", tint=C, fuse=False, surface="leaf")


def add_ring(b):
    """The ring of small caps round the brim, thickest at the two sides, the greatest of them toward the front camera."""
    D = [(58, 0.7, 0.068, 0.085), (-62, 0.68, 0.066, 0.08), (118, 0.72, 0.056, 0.065), (-122, 0.72, 0.054, 0.06), (178, 0.78, 0.05, 0.05), (36, 0.8, 0.045, 0.05), (82, 0.72, 0.05, 0.065), (-40, 0.8, 0.044, 0.05), (-88, 0.74, 0.05, 0.062), (98, 0.88, 0.042, 0.045), (-104, 0.88, 0.043, 0.045),
         (66, 0.9, 0.041, 0.042), (-70, 0.9, 0.041, 0.04), (142, 0.82, 0.044, 0.048), (-148, 0.82, 0.045, 0.048), (20, 0.88, 0.032, 0.034), (-22, 0.88, 0.033, 0.034), (0, 0.9, 0.028, 0.028), (48, 0.93, 0.03, 0.03), (-52, 0.93, 0.03, 0.028), (82, 0.95, 0.029, 0.026), (-86, 0.95, 0.03, 0.026),
         (112, 0.95, 0.03, 0.026), (-118, 0.94, 0.03, 0.028), (130, 0.93, 0.03, 0.028), (-134, 0.93, 0.03, 0.028), (158, 0.9, 0.034, 0.032), (-164, 0.9, 0.034, 0.032), (10, 0.94, 0.02, 0.02), (-10, 0.86, 0.022, 0.024), (30, 0.95, 0.021, 0.02), (-32, 0.95, 0.021, 0.02)]
    for i, (a, r, s, t) in enumerate(D):
        p, n = top_at(r, math.radians(a)); small_cap(b, f"small{i}", p, n, s * 1.16, t, i + 3)


def add_trunk(b):
    b.add("trunk", tube([(0, 0.0, 0.79), (0, 0.0, 0.7), (0, -0.004, 0.62), (0, 0.0, 0.53), (0, 0.004, 0.45), (0, 0.006, 0.4)], [0.1, 0.082, 0.077, 0.071, 0.056, 0.03], seg=24), BARK, "body")
    # the face: two roots that come down either side of a cleft and swell over the eyes
    b.add("brow", tube([(0.055, -0.052, 0.76), (0.043, -0.066, 0.7), (0.03, -0.074, 0.655), (0.022, -0.078, 0.6), (0.024, -0.072, 0.54), (0.034, -0.05, 0.46)], [0.026, 0.025, 0.02, 0.021, 0.02, 0.012]), BARK, "body", mirror=True)
    b.add("cheek", tube([(0.092, -0.02, 0.76), (0.077, -0.035, 0.69), (0.071, -0.04, 0.63), (0.062, -0.048, 0.57), (0.062, -0.041, 0.49), (0.06, -0.03, 0.43)], [0.026, 0.022, 0.018, 0.021, 0.02, 0.01]), BARK, "body", mirror=True)
    for i, a in enumerate((95, 130, 165, 200, 235, 265)):
        r = math.radians(a); o = np.array([math.sin(r), -math.cos(r), 0]); w = math.radians(a + 25); q = np.array([math.sin(w), -math.cos(w), 0])
        b.add(f"rib{i}", tube([o * 0.095 + (0, 0, 0.76), o * 0.075 + (0, 0, 0.67), (o + q) * 0.034 + (0, 0, 0.57), q * 0.066 + (0, 0, 0.47), q * 0.06 + (0, 0, 0.41)], [0.026, 0.021, 0.023, 0.02, 0.01]), BARK, "body")


# the tentacles: how far round (degrees from the front toward +X), its line as (out, up), its girth, its bone
ARMS = [(66, [(0.03, 0.55), (0.1, 0.5), (0.19, 0.505), (0.245, 0.47), (0.255, 0.4), (0.235, 0.355)], 0.021, "armR"),
        (-64, [(0.03, 0.52), (0.09, 0.44), (0.155, 0.425), (0.19, 0.475), (0.24, 0.525), (0.285, 0.5), (0.288, 0.44)], 0.022, "armL"),
        (88, [(0.03, 0.48), (0.1, 0.4), (0.19, 0.385), (0.275, 0.365), (0.325, 0.295), (0.32, 0.22), (0.29, 0.185)], 0.023, "legR"),
        (-86, [(0.03, 0.47), (0.1, 0.385), (0.18, 0.37), (0.265, 0.38), (0.33, 0.325), (0.34, 0.25)], 0.023, "legL.001"),
        (40, [(0.03, 0.44), (0.09, 0.33), (0.165, 0.27), (0.215, 0.2), (0.21, 0.12), (0.235, 0.05)], 0.022, "legR"),
        (-42, [(0.03, 0.43), (0.09, 0.32), (0.18, 0.27), (0.25, 0.2), (0.275, 0.12), (0.272, 0.05)], 0.022, "legL"),
        (14, [(0.03, 0.43), (0.07, 0.3), (0.085, 0.2), (0.06, 0.12), (0.075, 0.05), (0.12, 0.014)], 0.021, "legR.001"),
        (-14, [(0.03, 0.42), (0.08, 0.3), (0.075, 0.22), (0.105, 0.14), (0.1, 0.07), (0.055, 0.012)], 0.022, "legL"),
        (112, [(0.03, 0.46), (0.11, 0.39), (0.19, 0.4), (0.26, 0.42), (0.325, 0.39)], 0.019, "hindR.001"),
        (-112, [(0.03, 0.46), (0.1, 0.36), (0.18, 0.31), (0.235, 0.24), (0.225, 0.16)], 0.02, "hindL"),
        (136, [(0.03, 0.43), (0.1, 0.32), (0.18, 0.25), (0.225, 0.17), (0.215, 0.09), (0.245, 0.035)], 0.022, "hindR.001"),
        (-140, [(0.03, 0.43), (0.1, 0.33), (0.17, 0.28), (0.24, 0.225), (0.265, 0.15), (0.24, 0.08)], 0.022, "hindL"),
        (164, [(0.03, 0.42), (0.08, 0.3), (0.13, 0.21), (0.125, 0.12), (0.16, 0.05)], 0.021, "hindR"),
        (-168, [(0.03, 0.42), (0.08, 0.29), (0.1, 0.19), (0.14, 0.12), (0.135, 0.05), (0.095, 0.02)], 0.021, "hindR"),
        (60, [(0.03, 0.4), (0.08, 0.27), (0.11, 0.18), (0.15, 0.13), (0.185, 0.15), (0.18, 0.185)], 0.018, "legR"),
        (-64, [(0.03, 0.39), (0.08, 0.26), (0.12, 0.18), (0.11, 0.1), (0.14, 0.04)], 0.018, "legL.001"),
        (76, [(0.05, 0.6), (0.11, 0.575), (0.16, 0.595), (0.205, 0.565)], 0.014, "armR"), (-80, [(0.05, 0.58), (0.105, 0.54), (0.15, 0.535), (0.175, 0.495)], 0.014, "armL"), (140, [(0.05, 0.56), (0.12, 0.54), (0.17, 0.555), (0.21, 0.52)], 0.014, "body")]


def add_arms(b):
    lines = []; sw = np.random.RandomState(9)
    for i, (a, P, r, bone) in enumerate(ARMS):
        u = 0.13 if P[0][1] < 0.5 else 0.075; P = [(0.05, P[0][1] + u), (0.062, P[0][1] + 0.035)] + P[1:] if r > 0.015 else P      # it leaves the trunk as one of its roots
        P = [(o if o < 0.07 else 0.07 + (o - 0.07) * 1.32, z) for o, z in P]; t = np.linspace(0, 1, len(P)); w = a + 16 * np.sin(5.0 * t + i * 1.7) * t; Q = np.array([(o * math.sin(math.radians(g)), -o * math.cos(math.radians(g)), z) for (o, z), g in zip(P, w)])
        n = 30; L = spline(Q, n=n); s = np.linspace(0, 1, n); rr = r * np.interp(s, [0, 0.12, 0.3, 0.7, 0.95, 1], [0.75, 1.2, 1.12, 0.78, 0.46, 0.24]); L[:, 2] = np.maximum(L[:, 2], rr + 0.001); T, A, B = frames(L); seg = 12; e = np.arange(seg) * 2 * math.pi / seg
        N = A[:, None] * np.cos(e)[None, :, None] + B[:, None] * np.sin(e)[None, :, None]; V = (L[:, None] + N * rr[:, None, None]).reshape(-1, 3); F = [[j * seg + q, j * seg + (q + 1) % seg, j * seg + seg + (q + 1) % seg, j * seg + seg + q] for j in range(n - 1) for q in range(seg)]
        V = np.vstack([V, L[:1], L[-1:] + T[-1:] * rr[-1]]); F += [[n * seg, (q + 1) % seg, q] for q in range(seg)] + [[n * seg + 1, (n - 1) * seg + q, (n - 1) * seg + (q + 1) % seg] for q in range(seg)]
        l = np.append(N.reshape(-1, 3) @ unit(0.2, -0.5, 0.8), [0, 0]); C = ramp(np.append(np.repeat(s, seg), [0, 1]), [(0, BARK), (0.35, ROOT), (1, TIP)]) * (0.9 + 0.42 * l)[:, None]
        b.add(f"arm{i}", outward((V, F)), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="scales"); lines.append((L, rr, bone))
        # spots of light along its outer, upper side
        k = 3 if r > 0.018 else 1
        for j in range(k):
            q = int(n * (0.3 + 0.22 * j + sw.uniform(-0.04, 0.05))); d = unit(*(np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.7]) + np.array([0.25, -0.35, 0]))); d = unit(*(d - T[q] * (d @ T[q]))); c = r * (0.34 if j != 1 else 0.5); x = np.cross(d, T[q])
            W, G = ell((0, 0, 0), (c * 0.75, c * 1.35, c * 0.6), sub=2); b.add(f"spot{i}_{j}", outward((W @ np.stack([x, T[q], d]) + L[q] + d * rr[q] * 0.86, G)), LIGHT, bone, fuse=False, glow=GLOW, surface="skin")
    return lines


def add_webs(b, lines):
    """Threads of mycelium spun from tentacle to tentacle: each web a few strands, broad where they take hold, tied across."""
    ties = {}; n = 0
    def strand(P, r, ends):
        nonlocal n
        L = spline(P, n=9); s = np.linspace(-1, 1, 9); V, F = tube(L, r * (0.62 + 1.1 * np.abs(s) ** 3), seg=6, per=1); b.add(f"web{n}", outward((V, F)), WEB, "body", fuse=False, surface="skin"); ties[f"web{n}"] = (L[0], L[-1], ends); n += 1
    for i, j, U in ((1, 3, ((0.42, 0.42), (0.55, 0.6), (0.72, 0.78))), (3, 5, ((0.45, 0.42), (0.62, 0.6), (0.8, 0.74))), (0, 2, ((0.4, 0.36), (0.58, 0.52), (0.78, 0.68))), (2, 4, ((0.42, 0.4), (0.62, 0.58), (0.82, 0.74))), (6, 7, ((0.3, 0.3), (0.45, 0.42))), (4, 6, ((0.4, 0.42), (0.6, 0.55))), (8, 10, ((0.45, 0.4), (0.7, 0.6))), (9, 11, ((0.45, 0.42), (0.7, 0.62))), (10, 12, ((0.4, 0.42), (0.6, 0.6)))):
        A, B = lines[i], lines[j]; mids = []
        for u, v in U:
            p, q = A[0][int(u * 29)], B[0][int(v * 29)]; m = (p + q) / 2; m = m + (np.array([0, 0, 0.45]) - m) * 0.13; strand([p, m, q], 0.0046, (A[2], B[2])); mids.append((p * 0.3 + m * 0.7, m, q * 0.3 + m * 0.7))
        for g, h in zip(mids, mids[1:]):
            strand([g[1], (g[1] + h[1]) / 2 + (0, 0, 0.004), h[1]], 0.004, ("body", "body")); strand([g[0], (g[0] + h[2]) / 2, h[2]], 0.0034, ("body", "body"))
    return ties


def add_marks(b, tree):
    """The cleft of the face and the bark's furrows, the roots that run out over the gills, the small lights about the eyes."""
    front = caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    b.add("cleft", cutout(front, [(-0.004, 0.72), (0.004, 0.72), (0.006, 0.67), (0.0025, 0.64), (0.0075, 0.6), (0.004, 0.55), (0.001, 0.47), (-0.002, 0.47), (-0.0045, 0.55), (-0.002, 0.6), (-0.0065, 0.64), (-0.003, 0.68)], 0.0025, 0.006, 0.014), CRACK, "body", fuse=False, surface="skin")
    for i, P in enumerate(([(0.05, 0.72), (0.056, 0.66), (0.052, 0.6), (0.043, 0.52)], [(0.02, 0.7), (0.014, 0.655), (0.018, 0.61)], [(0.03, 0.57), (0.022, 0.52), (0.028, 0.46)])):
        b.add(f"furrow{i}", cutout(front, so.stroke(P, 0.006), 0.0022, 0.006, 0.014), BARKD, "body", fuse=False, mirror=True, surface="skin")
    for i, a in enumerate(range(-165, 180, 30)):
        g = math.radians(a + 7 * math.sin(i * 2.1)); q = 0.5 + 0.12 * math.sin(i * 1.7); P = [cap_at(0.2, g, 0.06), cap_at(0.32, g + 0.05, 0.095), cap_at(q, g - 0.04, 0.066), cap_at(q + 0.14, g + 0.07, 0.022)]
        V, F = tube(P, [0.024, 0.018, 0.0115, 0.002], seg=9, per=4); b.add(f"over{i}", outward((V, F)), BARK if i % 2 else ROOT, "head", fuse=False, surface="scales")
    for i, (x, z, r) in enumerate(((0.024, 0.672, 0.0062), (0.06, 0.689, 0.0068), (0.063, 0.7, 0.0042), (0.05, 0.6, 0.0048), (0.079, 0.69, 0.0055))):
        for s in (1, -1):
            b.add(f"mote{i}{s}", cutout(front, so.oval(r * 0.8, r * 1.2, (x * s, z), n=10), 0.004, 0.006, 0.01), LIGHT, "body", fuse=False, glow=GLOW, surface="skin")


HALF = (0.0265, 0.0315)
q_ = math.radians(-24)
EYE = [(u * math.cos(q_) - v * math.sin(q_) * 1.5, u * math.sin(q_) / 1.5 + v * math.cos(q_)) for u, v in ((0.0, 1.05), (0.42, 0.62), (0.72, 0.1), (0.66, -0.4), (0.3, -0.85), (0.0, -1.05), (-0.42, -0.62), (-0.72, -0.1), (-0.66, 0.4), (-0.3, 0.85))]


def myceliarch(src, out):
    k = Kit(src, coat="scales"); b = Bird(k); t = Facing(k)
    add_trunk(t)
    b.paint(lambda P: 0.55 * smoothstep(0.62, 0.45, P[:, 2]), ROOT, on=None)
    tree = t.skin(0.0075)
    # the hollows between the roots are dark, their backs lit
    add_cap(b); add_ring(b); add_marks(t, tree); lines = add_arms(b); ties = add_webs(b, lines)
    b.paint(lambda P: smoothstep(0.075, 0.066, np.hypot(P[:, 0], P[:, 1])) * (P[:, 2] < 0.7) * 0.8, BARKD)
    b.paint(lambda P: smoothstep(0.09, 0.1, np.hypot(P[:, 0], P[:, 1])) * (P[:, 2] < 0.69) * 0.6, BARKL)
    kept = [p for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0074, smooth=4, band=0.008, wband=0.05)
    for n in ("legR", "legR.001", "legL", "legL.001", "hindL", "hindR", "hindR.001"):
        eased(ob, n, "body", 0.55)
    for n in ("armL", "armR"):
        eased(ob, n, "body", 0.35)
    eased(ob, "head", "body", 0.3)
    # each thread goes with the two tentacles it ties, by how far along it a place is
    at = len(k.surfaces[k.name][0]); G = {g.name: g for g in ob.vertex_groups}; share = lambda n: 0 if n == "body" else 0.35 if n.startswith("arm") else 0.55
    for p in kept:
        n = len(p["V"])
        if p["name"] in ties:
            A, B, (x, y) = ties[p["name"]]; d = B - A; f = np.clip((p["V"] - A) @ d / (d @ d), 0, 1)
            for i in range(n):
                w = {"body": 0.0}
                for m, q in ((x, 1 - f[i]), (y, f[i])):
                    w[m] = w.get(m, 0) + q * share(m) if m != "body" else w["body"]; w["body"] += q * (1 - share(m))
                for m, q in w.items():
                    G[m].add([at + i], float(q), "REPLACE")
        at += n
    P, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(t.back(P).tolist(), F); a, h = HALF; E = [(so.Face(skin, (0.0385, -0.085, 0.64), (0.34, -1, 0.0), s), "RL"[s < 0]) for s in (1, -1)]
    def lay(state):
        for f, s in E:
            big = lambda O, q: [(u * a * q, v * h * q) for u, v in O]
            so.eye(t, f, "eye" + s, state, [(big(EYE, 1.38), CRACK, None, 0.0035), (big(EYE, 1.12), LIT, "#4CB9CC", 0.005), (big(EYE, 0.84), LIGHT, GLOW, 0.007)], (a * 1.15, h), "#5FB8C6" if state not in ("Open", "Fierce") else CRACK, brow=(0.16, 0.75), bone="body", line=0.28, fine=0.009)
    ra.states(t, lay)
    k.export(out)


if __name__ == "__main__":
    myceliarch(*args())
