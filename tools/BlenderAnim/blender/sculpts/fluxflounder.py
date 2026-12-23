# Fluxflounder (No. 2618 of our own, grown from Stunfisk) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fluxflounder.py -- <the export's Fluxflounder.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2618-Fluxflounder.jpg) and its three-view sheet: Stunfisk grown broad
# and muddy, lying on its belly: a wide sly face with thick orange lips in a grin from side to side, two bulging eyes that
# look aside under heavy lids; a crust of dark dried mud over its back, ragged at its edge, with spots in it that light up
# yellow; cracks of the same light down its flanks; and all round it the new thing, a fringe of ribbed fins tipped in
# yellow, with a fan of a tail raised behind and turned to +X.
# Everything loose takes the weights of the skin under it, since the tail's bone swings by half a right angle.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, eye_look, polygon, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
pr = sibling("prismaria")
cling = sibling("gulpereel").cling
lit_tube = sibling("brawlhood").lit_tube
steady = sibling("tripluma").steady
dr = sibling("dryadeon")
seen, stroke = dr.seen, dr.stroke

SKIN, SKINLT, SKINDK, UNDER = "#B4965F", "#CDB27C", "#8C744A", "#7C6640"
MUD, MUDLT, MUDDK = "#75613C", "#927B50", "#4E4027"
FIN, FINDK, TIP = "#9C8453", "#6E5B38", "#EDF22A"
LIP, LIPLT, LIPDK = "#E79E22", "#F8C552", "#AE7220"
SPOT, HEART, HALO = "#FAF628", "#FFFFB0", "#B6A93A"
WHITE, INK, IRIS, MOUTH, TOOTH = "#FAF8EA", "#2A2014", "#4A3520", "#6A3E22", "#FBF6E0"


def flat(low):
    def f(V):
        V = V.copy(); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * low, V[:, 2]); return V
    return f


EYEC = np.array([0.079, -0.176, 0.158])


def add_body(b):
    k = b.k
    b.add("disc", ell((0, 0.0, 0.062), (0.19, 0.19, 0.068), deform=flat(0.85)), SKIN, "body")
    b.add("back", ell((0, 0.0, 0.092), (0.142, 0.162, 0.084), deform=flat(0.7)), SKIN, "body")
    b.add("head", ell((0, -0.137, 0.08), (0.146, 0.098, 0.078)), SKIN, "body")
    b.add("jaw", ell((0, -0.176, 0.05), (0.121, 0.083, 0.048)), SKIN, "body")
    b.add("cheek", ell((0.118, -0.155, 0.083), (0.036, 0.043, 0.037)), SKIN, "body", mirror=True)
    b.add("bulge", ell(EYEC, (0.0405, 0.0405, 0.0395)), SKIN, "body", mirror=True)
    b.add("stalk", tube([(0, 0.12, 0.078), (0.008, 0.17, 0.08), (0.022, 0.212, 0.09)], [0.07, 0.046, 0.027]), SKIN, "tail")
    k.paint(lambda P: 0.8 * smoothstep(0.05, 0.02, P[:, 2]), UNDER)
    k.paint(lambda P: 0.6 * inside(np.hypot(P[:, 0] / 0.09, (P[:, 2] - 0.055) / 0.035) - 1, 0.4) * inside(P[:, 1] + 0.18, 0.02), SKINLT)
    # the lids, darker over the eyes, and the brow between them
    k.paint(lambda P: 0.85 * smoothstep(0.156, 0.172, P[:, 2] + 0.35 * (P[:, 1] + 0.18)), MUD, on=["bulge", "head"])
    k.paint(lambda P: 0.7 * inside(np.abs(np.linalg.norm(P - EYEC * np.where(P[:, :1] > 0, 1, [-1, 1, 1]), axis=1) - 0.046) - 0.003, 0.004) * inside(0.115 - P[:, 2], 0.01) * inside(P[:, 1] + 0.14, 0.01), SKINDK, on=["head", "bulge"])


# ==== the crust of mud =======================================================================================================
def bump(x, y):
    return 0.5 * np.sin(61 * x + 2.1 * np.sin(37 * y)) * np.sin(53 * y + 1.7 * np.sin(41 * x) + 1.0) + 0.3 * np.sin(97 * x + 1.3) * np.sin(89 * y + 0.4) + 0.2 * np.sin(150 * x + 60 * y)


def edge_at(a):
    """How far the crust reaches round the back (a from +X toward the tail): ragged, drawn forward between the eyes."""
    c, s = np.cos(a), np.sin(a); r = 1 / np.sqrt((c / 0.136) ** 2 + ((s) / np.where(s > 0, 0.168, 0.158)) ** 2)
    return r * (1 + 0.06 * np.sin(7 * a + 1) + 0.045 * np.sin(13 * a + 2.2) + 0.025 * np.sin(23 * a)) * (1 - 0.1 * np.exp(-((np.abs(np.angle(np.exp(1j * (a + math.pi / 2)))) - 0.62) / 0.2) ** 2))


def top(tree, x, y):
    q = tree.ray_cast(Vector((x, y, 0.6)), Vector((0, 0, -1))); return (np.array(q[0]), np.array(q[1])) if q[0] is not None else (np.array([x, y, 0.05]), np.array([0, 0, 1.0]))


def add_crust(b, tree):
    na, nr = 132, 26; a = np.linspace(0, 2 * math.pi, na, endpoint=False); e = edge_at(a); V, C, W = [], [], []
    for layer in (0, 1):
        for i in range(na):
            for j, t in enumerate(np.linspace(0.02, 1, nr) ** 0.85):
                x, y = 0.004 + math.cos(a[i]) * e[i] * t, 0.012 + math.sin(a[i]) * e[i] * t; p, n = top(tree, x, y); g = float(bump(np.array(x), np.array(y))); lip = 1 - max(t - 0.9, 0) / 0.1 * 0.55
                h = (0.0125 + 0.0052 * g) * lip if layer == 0 else -0.006
                n = unit(*(n + np.array([0, 0, 0.6]))); V.append(p + n * h); C.append(0.45 + 0.42 * g + 0.25 * (t > 0.93) if layer == 0 else 0.1)
    m = na * nr; F = []
    for i in range(na):
        k = (i + 1) % na
        for j in range(nr - 1):
            F.append([i * nr + j, i * nr + j + 1, k * nr + j + 1, k * nr + j]); F.append([m + i * nr + j, m + k * nr + j, m + k * nr + j + 1, m + i * nr + j + 1])
        F.append([i * nr + nr - 1, m + i * nr + nr - 1, m + k * nr + nr - 1, k * nr + nr - 1])
    F += [[i * nr for i in range(na)], [m + i * nr for i in range(na)][::-1]]
    V, F = outward((np.array(V), F)); b.add("crust", (V, F), None, "body", tint=ramp(np.clip(C, 0, 1), [(0, MUDDK), (0.3, MUD), (0.62, MUD), (1, MUDLT)]), fuse=False, surface="scales")
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons(V.tolist(), F)
    # stones in the mud
    rs = np.random.RandomState(5)
    for i in range(20):
        q, r = rs.uniform(0, 2 * math.pi), math.sqrt(rs.rand()) * 0.86; s = edge_at(np.array(q)) * r; x, y = math.cos(q) * s, 0.012 + math.sin(q) * s
        if min(math.hypot(x - u, y - v) - w for u, v, w in SPOTS) < 0.016:
            continue
        p, n = top(T, x, y); d = 0.0095 + 0.007 * rs.rand(); b.add(f"stone{i}", outward(ell(p, (d * 1.25, d, d * 0.62), rot=(0, 0, rs.uniform(0, 180)), sub=2)), (MUDDK, MUD, MUDLT)[i % 3], "body", fuse=False, surface="scales")
    return T


SPOTS = [(0.012, -0.03, 0.0315), (-0.066, -0.052, 0.026), (0.082, -0.062, 0.0265), (-0.03, 0.045, 0.0245), (0.076, 0.022, 0.0225), (-0.098, 0.022, 0.0205), (0.034, 0.1, 0.0195), (-0.052, 0.118, 0.0155), (0.012, 0.165, 0.013), (0.118, -0.018, 0.0125), (0.098, 0.09, 0.0125), (-0.012, -0.1, 0.0155)]


def add_spots(b, T):
    for i, (x, y, r) in enumerate(SPOTS):
        p, n = top(T, x, y); n = unit(*(n * 0.4 + np.array([0, 0, 1.0]) * 0.4 + top(T, x + r, y)[1] * 0.2 + top(T, x - r, y)[1] * 0.2)); at = seen(T, p, n, up=(0, 1, 0))
        ring = lambda q, f=1.0: [(q * math.cos(t) * 1.06, q * f * math.sin(t) * 0.96) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
        # smooth domes, clear of the mud's bumps
        c = p + n * 0.0; x1 = unit(*np.cross((0, 1, 0), n)); y1 = np.cross(n, x1)
        dome = lambda u, v, l, R=r: np.array([c + x1 * a + y1 * d + n * (0.0045 + 0.0055 * (1 - min((a * a + d * d) / (R * R * 1.4), 1)) + h) for a, d, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))])
        b.add(f"halo{i}", cutout(at, ring(r * 1.17), 0.004, 0.008, 0.02), HALO, "body", fuse=False, surface="shell")
        b.add(f"spot{i}", cutout(dome, ring(r), 0.0, 0.016, 0.014), SPOT, "body", fuse=False, glow=SPOT, surface="shell")
        if r > 0.014:
            b.add(f"heart{i}", cutout(dome, ring(r * 0.55), 0.0022, 0.005, 0.014), HEART, "body", fuse=False, glow=HEART, surface="shell")


# ==== the flanks: plates of dry skin and the cracks that shine between them ==================================================
def add_cracks(b, tree):
    def side(s):
        def at(u, v, l):
            out = []
            for a, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                q = a * 5.0; d = np.array([math.cos(q) * s, math.sin(q), 0]); e = unit(d[0], d[1], 0.55); o = np.array([0, 0, 0.066]) + d * 0.1 + np.array([0, 0, z * 1.15]); h_ = tree.ray_cast(Vector(o + e * 0.3), Vector(-e))
                out.append((np.array(h_[0]) if h_[0] is not None else o) + e * h)
            return np.array(out)
        return at
    # (degrees round from the side toward the tail, height along the slope)
    U = lambda P: [(math.radians(a) / 5.0, z) for a, z in P]
    PL = [[(-34, 0.0), (-20, 0.018), (-6, 0.012), (-8, -0.014), (-24, -0.02)], [(4, 0.014), (20, 0.02), (28, 0.0), (18, -0.018), (4, -0.012)], [(36, 0.012), (52, 0.014), (56, -0.006), (42, -0.018), (33, -0.008)]]
    CR = [[(-44, -0.004), (-34, 0.012), (-26, 0.004), (-14, 0.026), (-4, 0.02), (0, -0.002), (-6, -0.02)], [(0, -0.002), (10, 0.0), (20, 0.028), (30, 0.022), (34, 0.004), (30, -0.016)], [(34, 0.004), (44, 0.02), (56, 0.012), (64, 0.022), (72, 0.008)]]
    for s in (1, -1):
        at = side(s)
        for i, P in enumerate(PL):
            b.add(f"plate{s}{i}", cutout(at, U(P), 0.0035, 0.007, 0.016), (MUDLT, SKINDK, MUDLT)[i], "body", fuse=False, surface="scales")
        for i, P in enumerate(CR):
            for j, (p, q) in enumerate(zip(P, P[1:])):
                a, c = np.array(U([p])[0]), np.array(U([q])[0]); d = c - a; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]]); w = 0.0044
                O = [a - d * w * 0.8, a + n * w - d * w * 0.3, c + n * w + d * w * 0.3, c + d * w * 0.8, c - n * w + d * w * 0.3, a - n * w - d * w * 0.3]
                b.add(f"crack{s}{i}{j}", cutout(at, O, 0.0062 + 0.0004 * (j % 2), 0.008, 0.016), "#E8E628", "body", fuse=False, glow="#E8E628", surface="shell")


# ==== the grin ===============================================================================================================
def add_face(b, tree):
    at = seen(tree, (0, -0.2, 0.085), (0, -1, 0.12))
    W = 0.118
    up = lambda t: 0.004 + 0.036 * np.abs(t) ** 2.2 - 0.0085 * np.exp(-(t / 0.13) ** 2) + 0.004 * np.exp(-((np.abs(t) - 0.33) / 0.2) ** 2)
    lo = lambda t: -0.0265 + 0.0665 * np.abs(t) ** 2.1
    t = np.linspace(-1, 1, 23)
    b.add("maw", cutout(at, [(x * W, up(x) + 0.002) for x in t] + [(x * W, lo(x) - 0.002) for x in t[::-1]], 0.002, 0.009, 0.012), MOUTH, "body", fuse=False)
    for i, (x, w, h, low) in enumerate(((-0.036, 0.0085, 0.0125, False), (0.03, 0.0095, 0.0125, True), (0.052, 0.008, 0.011, True))):
        z = (lo(x / W) + 0.004) if low else (up(x / W) - 0.004); g = 1 if low else -1
        b.add(f"tooth{i}", cutout(at, [(x - w, z), (x - w * 0.8, z + g * h), (x, z + g * h * 1.15), (x + w * 0.8, z + g * h), (x + w, z)][::g], 0.0055, 0.008, 0.012), TOOTH, "body", fuse=False, surface="shell")
    cols = [(0, LIPDK), (0.4, LIP), (0.72, LIP), (1, LIPLT)]
    t = np.linspace(-1.03, 1.03, 21)
    for n, f, r0, off in (("lipup", up, 0.0125, 0.006), ("liplow", lo, 0.0155, -0.0065)):
        z = f(np.clip(t, -1, 1)) + off * (1 - np.abs(t) ** 3); P = at(t * W, z, np.full(len(t), 0.0035)); P[1:-1] = P[:-2] * 0.25 + P[1:-1] * 0.5 + P[2:] * 0.25
        lit_tube(b, n, P, r0 * np.clip(1.04 - np.abs(t) ** 2.6, 0.2, 1) * (1 + (0.12 * np.cos(t * 9) if n == "lipup" else 0)), "body", cols, seg=14, per=4, surface="skin")
    # creases at the corners of the smile, nostrils, freckles
    for s in (1, -1):
        b.add(f"dimple{s}", cutout(at, stroke([(s * 0.121, 0.026), (s * 0.133, 0.044), (s * 0.127, 0.06)], 0.0038), 0.003, 0.007, 0.012), SKINDK, "body", fuse=False)
        b.add(f"nostril{s}", cutout(at, [(s * 0.02 + 0.0062 * math.cos(q) + s * 0.004 * math.sin(q), 0.045 + 0.0078 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.003, 0.007, 0.012), INK, "body", fuse=False)
    for i, (x, z, r) in enumerate(((-0.075, -0.032, 0.0062), (0.086, -0.018, 0.0072), (0.052, -0.052, 0.005), (-0.04, -0.056, 0.0055), (0.1, 0.03, 0.005))):
        b.add(f"freckle{i}", cutout(at, [(x + r * math.cos(q) * 1.2, z + r * math.sin(q) * 0.8) for q in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.0024, 0.007, 0.012), SKINDK, "body", fuse=False)


def bright(b, nu):
    """The fin just laid keeps its edge one clean yellow, its ribs ending below it."""
    p = b.k.parts[-1]; nv = len(p["V"]) // (2 * nu); u = np.tile(np.repeat(np.linspace(0, 1, nu), nv), 2); p["tint"] = p["tint"].copy(); p["tint"][u > 0.78] = srgb(TIP)


# ==== the fringe and the tail ================================================================================================
def add_fins(b):
    pr.RIB = FINDK
    ST = [(0, FINDK), (0.2, FIN), (0.7, FIN), (0.76, "#B5A83E"), (0.8, TIP), (1, TIP)]
    def ray(a, s, m):
        """One spine: rooted under the disc's edge, swept back, its end flicked up; the fringe ripples as it goes round."""
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); t = np.array([math.cos(q), math.sin(q), 0]); e = math.sin(math.pi * np.clip((a - 38) / 132, 0, 1)) ** 0.5
        L = (0.06 + 0.035 * e) * (1 + 0.045 * (-1) ** m); w = 0.0125 * math.sin(a * 0.125 + (0 if s > 0 else 1.3)); r = np.array([0.18 * d[0], 0.182 * d[1], 0.072])
        P = [r, r + d * (L * 0.42 + w * 0.4) + t * L * 0.1 - (0, 0, L * 0.14), r + d * (L * 0.72 + w) + t * L * 0.24 - (0, 0, L * 0.38), r + d * (L * 0.93 + w * 1.2) + t * L * 0.44 - (0, 0, L * 0.58)]
        return [p * (s, 1, 1) for p in P]
    for s in (1, -1):
        A = np.linspace(47, 164, 28); pr.web(b, f"fringe{s}", [ray(a, s, i) for i, a in enumerate(A)], "body", ST, cut=0.24, n=2, nu=11, thick=0.0105); bright(b, 11)
    # the tail: a fan raised and turned so that both cameras see its face
    o = np.array([0.026, 0.218, 0.092]); c = unit(0.34, 0.68, 0.62); x = unit(*np.cross(c, unit(0.36, -0.62, 0.66))); R = []
    for i, a in enumerate(np.linspace(-56, 56, 13)):
        q = math.radians(a); d = c * math.cos(q) + x * math.sin(q); L = 0.142 * (1 - 0.1 * abs(a) / 56) * (1 + 0.04 * (-1) ** i); p = o + x * math.sin(q) * 0.018 - c * 0.012; g = np.cross(c, x)
        R.append([p, p + d * L * 0.5 + g * 0.005 * math.sin(i * 1.4), p + d * L * 0.85 + g * 0.009 * math.sin(i * 1.4), p + d * L + x * 0.012])
    pr.web(b, "tailfan", R, "tail", ST, cut=0.2, n=3, nu=14, thick=0.0125); bright(b, 14)


OPEN = [(-1.0, -0.14), (-0.86, 0.2), (-0.4, 0.36), (0.2, 0.42), (0.72, 0.32), (1.0, 0.06), (0.94, -0.35), (0.62, -0.76), (0.1, -0.95), (-0.45, -0.86), (-0.85, -0.52)]


def fluxflounder(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); tree = b.skin(0.0062, 4)
    T = add_crust(b, tree); add_spots(b, T); add_cracks(b, tree); add_face(b, tree); add_fins(b)
    cling(b, voxel=0.0062, smooth=4, band=0.006, wband=0.05)
    E = []
    for s in (1, -1):
        n = unit(0.3 * s, -0.92, 0.26); p = EYEC * (s, 1, 1) + n * 0.04 + (0, 0, 0.002); E.append((steady(k, p, n, reach=0.0024), n))
    def lay(state):
        shown = state in ("Open", "Fierce")
        for s, (p, n) in zip((1, -1), E):
            # both look the same way, up and to +X: u is outward, so the pupil's place turns with the side
            def look(u, v, s=s):
                C = np.tile(srgb(WHITE), (len(u), 1)); r = np.hypot(u - 0.36 * s, (v - 0.02) * 1.0); C[r < 0.36] = srgb(IRIS); C[r < 0.26] = srgb(INK); C[np.hypot(u - 0.36 * s - 0.1, v - 0.14) < 0.1] = 1.0
                return C
            o = polygon([(s * u, v) for u, v in OPEN][::s]); f = eye_look(state, look, srgb("#8F7749"), srgb(INK), line=0.16)
            if shown:
                k.decal(p, n, (0.0345, 0.0335), INK, eps=0.0035, rings=8, segs=72, outline=o)
            h = (0.0305, 0.0295); k.decal(p, n, h, f if s > 0 else (lambda u, v, f=f: f(-u, v)), eps=0.0055, rings=32, segs=104, outline=o)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    fluxflounder(*args())
