# Patisserene (No. 2869 of our own, grown from Alcremie) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/patisserene.py -- <the export's Patisserene.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2869-Patisserene.jpg) and its three views: Alcremie, once a lady of
# whipped cream, grown into a wedding cake of three tiers, which is what a player must see first: the lowest a wide skirt
# hung with great swags of cream over a rolled hem, the middle her body with two small arms, the top her head with a
# smiling face, its foot in a frill of pink cream; piped pink hearts, ribbons and red berries round each, and on her head a
# crown of cream kisses round a pink heart (Alcremie's Love Sweet) heaped with berries.
# `piping` (a rope of cream piped in waves round any ring), `kiss` (a twisted dollop), `heart` and `berry` are of use to
# others.
# Joints: body (0, 0, 0.22), head (0, 0, 0.26), arm (0.1, -0.02, 0.21).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, lathe, srgb, unit, axes, smoothstep, outward, spline, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
ex, so = sibling("excavabbit"), sibling("somnarna")
cutout = sibling("totemsight").cutout
brush = sibling("lelenui").brush
eased = sibling("mephitarch").eased

CREAM, LIGHT, SHADE, DEEP = "#DED4C2", "#EBE4D5", "#BCAFA4", "#A3938E"
PINK, PINKL, PINKD = "#F2A3B9", "#FAC8D4", "#CF6E8C"
ROSE, ROSEL, ROSED = "#E8618D", "#F79AB8", "#B93A66"
RED, REDL, REDD = "#C42D40", "#EC6A74", "#841A2C"
INK, IRIS, WHITE, BLUSH = "#3B1520", "#6E2A3C", "#FFFFFF", "#F4A9A4"
WHIP, ICING, SUGAR, FRUIT = (SHADE, CREAM, LIGHT), (PINKD, PINK, PINKL), (ROSED, ROSE, ROSEL), (REDD, RED, REDL)


def lit(b, name, shape, tones, bone, mirror=False, dim=None, surface="skin"):
    V, F = outward(shape); C = ex.lit(V, F, tones)
    b.add(name, (V, F), None, bone, tint=C if dim is None else np.clip(C * dim[:, None], 0, 1), fuse=False, mirror=mirror, surface=surface)


def ring(R):
    """Rings of points round an axis (n x m x 3), the last joined to the first, as one closed piece."""
    n, m = R.shape[:2]
    return outward((R.reshape(-1, 3), [[i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j] for i in range(n) for j in range(m)]))


def piping(b, name, z, R, r, tones, bone, waves=10, sway=0.5, lift=0.5, twist=30, ridges=3, n=150, m=12, phase=0.0, flat=1.0):
    """A rope of cream piped round a ring of radius R at height z: r its half breadth, sway and lift how far, in r, its waves
    go out and up, ridges the strands it is twisted of and twist how many times they turn on the way round."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); f = np.linspace(0, 2 * math.pi, m, endpoint=False); w = waves * a + phase
    A, G = np.meshgrid(a, f, indexing="ij"); p = ridges * G + twist * A; g = np.abs(np.cos(p / 2)) ** 0.7; q = r * (0.8 + 0.28 * g)
    c = R + r * sway * np.sin(w)[:, None]; h = z + r * lift * np.sin(w + 1.1)[:, None]; e = c + np.cos(G) * q
    P = np.stack([e * np.sin(A), -e * np.cos(A), h + np.sin(G) * q * flat], -1); V, F = ring(P)
    lit(b, name, (V, F), tones, bone, dim=(0.8 + 0.22 * g).ravel())


def kiss(b, name, p, d, r, h, tones, bone, out=(0, 0, 1), ridges=6, turn=1.6, n=15, m=36, bend=0.25):
    """A dollop of cream: a drop h tall along d from p, ribbed and twisted, its point bent toward out."""
    d = unit(*d); x, y = axes(d); t = np.linspace(0, 1, n); o = np.array(out, float); f = np.linspace(0, 2 * math.pi, m, endpoint=False)
    w = r * np.interp(t, [0, 0.12, 0.3, 0.5, 0.72, 0.88, 1], [0.7, 0.95, 1.0, 0.84, 0.48, 0.2, 0.025]); T, G = np.meshgrid(t, f, indexing="ij"); g = np.abs(np.cos(ridges * (G + turn * T) / 2)) ** 0.75
    q = w[:, None] * (0.8 + 0.24 * g); P = np.array(p, float) + d * (T * h)[..., None] + o * (bend * h * T ** 2.4)[..., None] + x * (np.cos(G) * q)[..., None] + y * (np.sin(G) * q)[..., None]
    V, F = ex.solid(P); lit(b, name, (V, F), tones, bone, dim=np.concatenate([(0.84 + 0.2 * g).ravel(), [0.8, 1]]))


def heart(b, name, p, n, size, tones, bone, thick=0.3, up=(0, 0, 1.0), groove=None, m=28, tilt=0.0):
    """A plump heart, size its half breadth, its face to n."""
    n = unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); c, s = math.cos(tilt), math.sin(tilt); x, y = x * c + y * s, y * c - x * s
    a = np.linspace(0, 2 * math.pi, m, endpoint=False); O = np.stack([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a) + 2.5], 1) / 16
    S = [0.0, 0.35, 0.6, 0.7, 0.8, 0.93, 1.0]; H = [1.0, 0.95, 0.82, 0.74, 0.64, 0.36, 0.0]; V, dim = [], []
    for sg in (1, -1):
        for q, h in zip(S[1:] if sg > 0 else S[1:-1], H[1:] if sg > 0 else H[1:-1]):
            dip = 0.12 if groove and abs(q - 0.7) < 0.01 else 0
            V += list(np.array(p) + (O[:, :1] * x + O[:, 1:] * y) * size * q + n * size * thick * (h - dip) * sg); dim += [0.72 if dip else 1.0] * m
    k = len(S) - 1; V += [np.array(p) + n * size * thick, np.array(p) - n * size * thick]; dim += [1, 1]; F = []; top = [i * m for i in range(k)]; bot = [(k + i) * m for i in range(k - 1)] + [(k - 1) * m]
    for i in range(k - 1):
        for j in range(m):
            q = (j + 1) % m; F += [[top[i] + j, top[i + 1] + j, top[i + 1] + q, top[i] + q], [bot[i] + q, bot[i + 1] + q, bot[i + 1] + j, bot[i] + j]]
    e = len(V) - 2; F += [[e, top[0] + j, top[0] + (j + 1) % m] for j in range(m)] + [[e + 1, bot[0] + (j + 1) % m, bot[0] + j] for j in range(m)]
    lit(b, name, (np.array(V), F), tones, bone, dim=np.array(dim))


def berry(b, name, p, r, bone, tones=FRUIT):
    V, F = ell(p, (r, r, r * 0.95), sub=2 if r < 0.012 else 3); V, F = outward((V, F)); C = ex.lit(V, F, tones); g = (V - np.array(p)) @ unit(0.32, -0.62, 0.72) / r
    C = C + (srgb("#FFD9DC") - C) * smoothstep(0.86, 0.95, g)[:, None]; b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="skin")


def thread(b, name, at, pts, r, tones, bone, seg=8):
    """A piped line on a tier, through (degrees round, height)."""
    L = spline([(*p, 0) for p in pts], per=6)[:, :2]; P = at(L[:, 0], L[:, 1], np.max(r) * 0.45); lit(b, name, tube(P, np.broadcast_to(r, (len(P),)) if np.isscalar(r) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r), seg=seg, per=1), tones, bone)


# ==== the three tiers =======================================================================================================
SKZ, SKR = [0.0, 0.03, 0.07, 0.11, 0.15, 0.19], [0.179, 0.179, 0.166, 0.147, 0.125, 0.104]
MID, TOP = 0.103, 0.082                                                              # the radius of her body and of her head
Z1, Z2, Z3 = 0.186, 0.286, 0.392                                                       # where each tier but the first begins, and the top


def on(R):
    """Places on a tier: degrees round from the front toward +X, a height, and how far off its side."""
    def at(a, z, l):
        a, z = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(z, float)); r = (np.interp(z, SKZ, SKR) if R is None else R) + l
        return np.stack([r * np.sin(a), -r * np.cos(a), z], -1)
    return at


skirt, mid, top = on(None), on(MID), on(TOP)
side = lambda a, up=0.0: unit(math.sin(math.radians(a)), -math.cos(math.radians(a)), up)


def add_tiers(b):
    b.add("skirt", lathe((0, 0, 0), (0, 0, 1), [(0, 0.004), (0.172, 0.004)] + [(r, z) for r, z in zip(SKR[1:], SKZ[1:])] + [(0, 0.19)], seg=64), CREAM, "body")
    b.add("mid", lathe((0, 0, 0), (0, 0, 1), [(0, 0.17), (MID, 0.17), (MID, Z2 - 0.012), (MID - 0.004, Z2 - 0.004), (MID - 0.013, Z2), (0, Z2)], seg=64), CREAM, "body")
    b.add("top", lathe((0, 0, 0), (0, 0, 1), [(0, 0.27), (TOP, 0.27), (TOP, Z3 - 0.012), (TOP - 0.004, Z3 - 0.004), (TOP - 0.013, Z3), (0, Z3)], seg=64), CREAM, "head")
    b.paint(lambda P: 0.55 * smoothstep(0.085, 0.045, P[:, 2]), SHADE); b.paint(lambda P: 0.5 * smoothstep(0.022, 0.0, np.abs(P[:, 2] - 0.185)), SHADE); b.paint(lambda P: 0.35 * smoothstep(0.02, 0.0, np.abs(P[:, 2] - 0.292)), PINKL)


def fold(b, name, a0, a1, sag, r, l=0.012, top_=0.181, skew=0.0, curl=False, n=26):
    """One roll of a swag, hung on the skirt from a0 to a1."""
    t = np.linspace(0, 1, n); a = a0 + (a1 - a0) * (0.5 - 0.5 * np.cos(math.pi * t)) if not curl else a0 + (a1 - a0) * t
    s = np.sin(math.pi * np.clip(t ** (1 + skew), 0, 1)) ** 0.75; z = top_ - sag * s; R = r * np.interp(t, [0, 0.14, 0.32, 0.5, 0.68, 0.86, 1], [0.22, 0.52, 0.92, 1.05, 0.92, 0.52, 0.22])
    P = skirt(a, z, l * (0.25 + 0.75 * s) + R * 0.3 + 0.004 * (1 - s)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = np.array([side(q, 0.35) for q in a]); O -= T * (O * T).sum(1, keepdims=True); O /= np.linalg.norm(O, axis=1, keepdims=True); N = np.cross(T, O)
    f = np.linspace(0, 2 * math.pi, 14, endpoint=False); Q = P[:, None] + O[:, None] * (np.cos(f)[None] * R[:, None] * 0.78)[..., None] + N[:, None] * (np.sin(f)[None] * R[:, None] * 1.18)[..., None]
    V, F = ex.solid(Q); w = (V - np.vstack([np.repeat(P, 14, 0), P[:1], P[-1:]]))[:, 2] / np.append(np.repeat(R, 14), [1, 1])
    lit(b, name, (V, F), (DEEP, CREAM, LIGHT), "body", dim=0.7 + 0.33 * smoothstep(-1.05, 0.0, w))


def add_skirt(b):
    piping(b, "hem", 0.02, 0.181, 0.0185, WHIP, "body", waves=11, sway=0.42, lift=0.32, twist=22, ridges=3, n=190, m=14)
    G = [12, 84, 156, 228, 300]                                                       # where the swags are gathered up
    for i, g in enumerate(G):
        q = (1.0, 0.86, 1.06, 0.92, 0.95)[i]                                            # its rolls run together at one gather and part toward the other
        for j, (a0, a1, sg, r, l, k) in enumerate(((g - 71, g - 1, 0.099, 0.025, 0.004, -0.22), (g - 60, g - 4, 0.07, 0.027, 0.012, 0.12), (g - 42, g - 7, 0.04, 0.022, 0.02, 0.3), (g - 71, g - 30, 0.052, 0.021, 0.014, -0.2))):
            if i % 2:                                                                   # every other one the other way round
                a0, a1, k = 2 * g - 72 - a1, 2 * g - 72 - a0, -k
            fold(b, f"swag{i}_{j}", a0, a1, sg * (1 if j else q), r, l, skew=k)
        P = skirt(np.array([g, g + 2, g + 1]), np.array([0.183, 0.15, 0.112]), np.array([0.012, 0.017, 0.012])); lit(b, f"tail{i}", tube(P, [0.009, 0.013, 0.004], seg=10), (DEEP, CREAM, LIGHT), "body")
    for i in range(10):                                                                # hearts and berries by turns over the hem
        a = 18 + 36 * i; heart(b, f"hemheart{i}", skirt(a, 0.05, 0.007), side(a, 0.3), 0.0202, SUGAR2, "body", thick=0.42, tilt=0.16 * (-1) ** i)
        berry(b, f"hemberry{i}", skirt(a + 18, 0.041, 0.006), 0.0098, "body")
        thread(b, f"hemline{i}", skirt, [(a - 18, 0.041), (a - 9, 0.034), (a, 0.045), (a + 9, 0.034), (a + 18, 0.041)], 0.0028, ICING, "body", seg=6)


SUGAR2 = ("#C65A7C", "#EE86A4", "#FABACB")


def add_body(b):
    piping(b, "waist", 0.186, 0.112, 0.0135, WHIP, "body", waves=10, sway=0.5, lift=0.45, twist=20, ridges=3, n=150)
    for i in range(8):
        a = 22.5 + 45 * i; berry(b, f"waistberry{i}", mid(a, 0.2, 0.013), 0.0095, "body")
        heart(b, f"midheart{i}", mid(a, 0.247, 0.004), side(a), 0.0175, SUGAR2, "body", thick=0.36, groove=True)
        thread(b, f"ribbon{i}", mid, [(a, 0.24), (a + 11, 0.226), (a + 22.5, 0.221), (a + 34, 0.226), (a + 45, 0.24)], 0.0048, ICING, "body")
    for i, a in enumerate((0, 45, -45)):
        berry(b, f"dot{i}", mid(a, 0.256, 0.001), 0.0055, "body", tones=ICING)


def add_head(b):
    piping(b, "frill", 0.287, 0.089, 0.0125, ICING, "head", waves=8, sway=0.5, lift=0.45, twist=16, ridges=3, n=130)
    for i, a in enumerate((-28, 32, 92, 150, 210, 268)):
        berry(b, f"frillberry{i}", top(a, 0.299, 0.013), 0.0085, "head")
    for i, (a0, a1) in enumerate(((52, 120), (124, 178), (182, 236), (240, 308))):                    # ribbons round the sides and the back
        m = (a0 + a1) / 2; q = (a1 - a0) / 2; h = 0.026 if i in (0, 3) else 0.022
        thread(b, f"loop{i}", top, [(a0 + 3, 0.366), (a0, 0.374), (a0 - 3 if i == 0 else a0, 0.366), (m - q * 0.55, 0.372 - h), (m, 0.368 - h), (m + q * 0.55, 0.372 - h), (a1, 0.366), (a1, 0.374), (a1 - 3, 0.366)], [0.003, 0.0042, 0.0048, 0.0058, 0.0062, 0.0058, 0.0048, 0.0042, 0.003], ICING, "head")
    for i, a in enumerate((38, -38)):
        berry(b, f"headdot{i}", top(a, 0.374, 0.0), 0.0052, "head", tones=ICING)
    # the pink rose of cream on her brow
    c, n = top(-7, 0.373, 0.004), side(-7, 0.12); x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x)
    q = np.linspace(0, 1, 34); r = 0.0165 * (1 - q) ** 0.75; P = c + (x * np.cos(q * 13 + 2.2)[:, None] + y * np.sin(q * 13 + 2.2)[:, None]) * r[:, None] + n * (0.002 + 0.011 * q)[:, None]
    lit(b, "rose", tube(P, np.interp(q, [0, 0.12, 0.8, 1], [0.0022, 0.0062, 0.0062, 0.0035]), seg=9, per=1), ICING, "head")
    # the crown: kisses of cream round a heart, berries heaped on it
    for i in range(8):
        a = 22.5 + 45 * i; o = side(a); p = o * 0.054 + (0, 0, Z3 - 0.004); kiss(b, f"kiss{i}", p, o * 0.3 + (0, 0, 1), 0.0235, 0.05 if i % 2 else 0.044, WHIP, "head", out=o)
    for i in range(6):
        a = 12 + 60 * i; berry(b, f"topberry{i}", side(a) * 0.0755 + (0, 0, Z3 + 0.001), 0.0085 if i % 2 else 0.0068, "head")
    heart(b, "sweet", (0, 0, 0.427), side(18, 0.05), 0.037, SUGAR, "head", thick=0.52, m=40)
    g = side(18); x = np.array([-g[1], g[0], 0]); w = np.array([0, 0, 0.4565])
    for i, (u, v, h) in enumerate(((-0.012, -0.006, 0.0), (0.0125, -0.004, 0.0), (0.0, -0.013, 0.001), (0.0, 0.011, 0.001), (0.0, 0.0, 0.0095))):
        berry(b, f"heap{i}", w + x * u - g * v + (0, 0, h), 0.0088, "head")


def add_face(b, tree):
    f = so.Face(tree, (0, -TOP, 0.32), (0, -1, 0)); at = f.at
    for s in (1, -1):                                                                  # a blush that fades, as three rounds of it
        g = so.Face(tree, (0.052 * s, -0.062, 0.319), side(40 * s))
        for i, (r, c) in enumerate(((1.0, "#E6C6B8"), (0.76, "#EBB2A8"), (0.5, "#EC9A98"))):
            b.add(f"blush{s}{i}", cutout(g.at, [(0.0145 * r * math.cos(q), 0.009 * r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 18, endpoint=False)], 0.0016 + 0.0007 * i, 0.004, 0.01), c, "head", fuse=False)
    b.add("nose", cutout(at, [(0.0032 * math.cos(q), 0.0064 + 0.0021 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 10, endpoint=False)], 0.002, 0.004, 0.01), PINKD, "head", fuse=False)
    M = [(-0.0085, 0.0005), (-0.004, -0.0012), (0.0, 0.0008), (0.004, -0.0012), (0.0085, 0.0005), (0.0066, -0.007), (0.0, -0.0118), (-0.0066, -0.007)]
    b.add("mouth", cutout(at, M, 0.0022, 0.004, 0.006), INK, "head", fuse=False)
    b.add("tongue", cutout(at, [(-0.0046, -0.0062), (0.0, -0.0042), (0.0046, -0.0062), (0.003, -0.0092), (0, -0.0102), (-0.003, -0.0092)], 0.0032, 0.004, 0.006), "#EE7F88", "head", fuse=False)
    b.add("lip", cutout(at, brush([(-0.0115, 0.0036), (-0.006, -0.0012), (0.0, 0.002), (0.006, -0.0012), (0.0115, 0.0036)], 0.0026, 16), 0.0034, 0.004, 0.006), INK, "head", fuse=False)


def add_arms(b):
    """Two small arms of cream, each with a mitten of three soft lobes: the one toward the camera forward, the other out."""
    for nm, bone, P, d in (("R", "armR", [(0.085, -0.045, 0.238), (0.112, -0.062, 0.228), (0.135, -0.075, 0.226)], (0.8, -0.5, 0.16)), ("L", "armL", [(-0.085, -0.035, 0.232), (-0.116, -0.045, 0.232), (-0.14, -0.05, 0.243)], (-0.85, -0.25, 0.4))):
        b.add("arm" + nm, tube(P, [0.02, 0.0205, 0.021], seg=16), CREAM, bone); p, d = np.array(P[-1]), unit(*d); u = unit(*np.cross(d, unit(0.3, -0.9, 0.2))); u = u if u[2] > 0 else -u
        for j, (q, l, r) in enumerate(((-0.8, 0.004, 0.0145), (0.05, 0.0125, 0.0155), (0.85, 0.007, 0.0125))):
            b.add(f"lobe{nm}{j}", ell(p + d * l + u * q * 0.0155, (r, r, r), sub=3), CREAM, bone)
    b.paint(lambda P: 0.6 * smoothstep(0.226, 0.206, P[:, 2]), SHADE); b.paint(lambda P: 0.5 * smoothstep(0.106, 0.098, np.hypot(P[:, 0], P[:, 1])), SHADE)


def patisserene(src, dst):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_tiers(b); tree = b.skin(0.0052, 3)
    add_skirt(b); add_body(b); add_head(b); add_face(b, tree)
    ob = b.build(voxel=0.0052, smooth=3, band=0.004, wband=0.02)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    O = [(0.86, 0.35), (0.62, 0.8), (0, 1.0), (-0.62, 0.8), (-0.86, 0.3), (-0.84, -0.35), (-0.5, -0.86), (0, -1.0), (0.5, -0.86), (0.84, -0.35)]
    dark = lambda u, v: ramp(-v, [(-1, INK), (-0.1, INK), (0.75, IRIS), (1.0, "#8A3A4C")])
    dot = lambda x, y, r, h: [(x + r * math.cos(q), y + h * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    a = 24.5; ex.eyes_of(b, tree, tuple(top(a, 0.3385, 0)), tuple(side(a)), (0.0128, 0.0168), O, [(None, dark, None), (dot(0.26, 0.42, 0.34, 0.32), WHITE, None), (dot(-0.34, -0.4, 0.2, 0.17), "#F3C9D0", None)], INK, brow=(0.3, 0.45), line=0.26, fine=0.006, rim=1.06,
                         lashes=([(0.35, 1.0), (0.95, 0.88), (1.6, 1.12)], 0.0036))
    add_arms(b); b.build(name="arms", voxel=0.0052, smooth=3, band=0.004, wband=0.02)
    for o in [ob] + [q for q in bpy.data.objects if q.name.startswith("eyes.")]:               # she bows by six tenths, or her chin goes under the frill
        eased(o, "head", "body", 0.6)
    k.export(dst)


if __name__ == "__main__":
    patisserene(*args())
