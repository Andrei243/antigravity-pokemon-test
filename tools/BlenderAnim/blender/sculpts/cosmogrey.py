# Cosmogrey (No. 2606 of our own, grown from Beheeyem) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cosmogrey.py -- <the export's Cosmogrey.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2606-Cosmogrey.jpg) and its three-view sheet: Beheeyem's bell of a
# head hardened to a grey steel skull, a silver band round its brow and a ridge over its crown, two great almond eyes of
# pale light over a small chin; its robe become a long brown cape with a high collar, open on a lean dark body in lilac
# plates; and round its shoulders the new thing, a ring of lamps, red, yellow and green, tilted up behind its head, their
# colours again at its fingers' ends. Its toes hang as if it floated.
# The bones: armR and armL stand at this body's elbows, so the forearms hang on them and the upper arms on the body; it
# has no leg bones: the legs are the body's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, loop, srgb, inside, smoothstep, unit, spline, outward, sheet, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
grid = sibling("hexmagistra").grid
share = sibling("carillone").share
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
dr, rt = sibling("dryadeon"), sibling("raitenko")
seen, stroke, clip = dr.seen, dr.stroke, sibling("somnarna").clip

SKULL, SKULLDK, SKULLLT, FACE = "#79828C", "#5C616B", "#9AA3AC", "#98A0A7"
SILVER, SILVERDK, SILVERLT = "#ACB1B9", "#747882", "#D3D8DD"
SUIT, SUITDK, PLATE, PLATELT, PLATEDK = "#4A4A51", "#35353C", "#7A717E", "#968C9B", "#5A5360"
CAPE, CAPELT, CAPEDK, LINING, LININGDK = "#87715C", "#A08A72", "#62503E", "#5E4A3B", "#44352B"
CAPEFOLD = "#705C49"
RING, RINGLT, RINGDK = "#767360", "#9FA08A", "#4C4A3E"
RED, YELLOW, GREEN = ("#E8203C", "#FF9A9A"), ("#FFD21E", "#FFF6A8"), ("#5CE636", "#D8FFB8")
INK, EYE, EYELT, EYEDK = "#23282E", "#BFEFF4", "#F4FFFF", "#5E98A6"

H = np.array([0.0, 0.0, 0.578])                                          # the head's middle


# ==== the skull ==============================================================================================================
def add_head(b):
    k = b.k
    b.add("skull", ell((0, 0.022, 0.598), (0.092, 0.112, 0.078), rot=(8, 0, 0)), SKULL, "head", surface="metal")
    b.add("brow", ell((0, -0.038, 0.573), (0.078, 0.06, 0.056)), FACE, "head")
    b.add("cheek", tube([(0.034, -0.052, 0.56), (0.024, -0.066, 0.518)], [0.036, 0.024]), FACE, "head", mirror=True)
    b.add("chin", tube([(0, -0.052, 0.545), (0, -0.074, 0.503), (0, -0.08, 0.489)], [0.046, 0.027, 0.0165]), FACE, "head")
    b.add("nape", tube([(0, 0.04, 0.565), (0, 0.012, 0.5), (0, 0.006, 0.45)], [0.058, 0.033, 0.027]), SUIT, "head")
    k.paint(lambda P: 0.75 * inside(P[:, 2] - (0.545 + 0.25 * np.clip(P[:, 1], 0, 0.2)), 0.03) * smoothstep(-0.02, 0.03, P[:, 1]), SKULLDK, on=["skull"])
    k.paint(lambda P: 0.55 * smoothstep(0.63, 0.67, P[:, 2]), SKULLLT, on=["skull"])


def bar(b, tree, name, pts, wide, high, closed=False, c0=(0, 0.02, 0.585)):
    """A band of bright metal on the skull: its line brought down to the skin, its section a low round moulding."""
    from mathutils import Vector
    P = spline(pts, per=7, closed=closed); c = np.array(c0, float); Q = []
    for p in P:
        d = unit(*(p - c)); q = tree.ray_cast(Vector(c + d * 0.4), Vector(-d)); Q.append(np.array(q[0]) if q[0] is not None else p)
    Q = np.array(Q)
    for _ in range(3):
        Q = (np.roll(Q, 1, 0) + 2 * Q + np.roll(Q, -1, 0)) / 4 if closed else np.vstack([Q[:1], (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4, Q[-1:]])
    m = len(Q); T = np.roll(Q, -1, 0) - np.roll(Q, 1, 0) if closed else np.gradient(Q, axis=0)
    N = Q - c; N = N - T * ((N * T).sum(1) / (T * T).sum(1))[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True); S = np.cross(N, T); S /= np.linalg.norm(S, axis=1, keepdims=True)
    w = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(wide))), np.atleast_1d(wide)) / 2
    a = np.linspace(0, 2 * math.pi, 12, endpoint=False); V = np.concatenate([Q[i] + np.outer(np.cos(a) * w[i], S[i]) + np.outer(np.sin(a) * high, N[i]) for i in range(m)])
    F = [[i * 12 + j, i * 12 + (j + 1) % 12, ((i + 1) % m) * 12 + (j + 1) % 12, ((i + 1) % m) * 12 + j] for i in range(m if closed else m - 1) for j in range(12)]
    if not closed:
        F += [list(range(12))[::-1], [(m - 1) * 12 + j for j in range(12)]]
    n = np.concatenate([np.outer(np.cos(a), S[i]) + np.outer(np.sin(a), N[i]) for i in range(m)]); t = 0.5 + 0.5 * (n @ unit(0.2, -0.4, 0.9))
    b.add(name, outward((V, F)), None, "head", tint=ramp(t, [(0, SILVERDK), (0.45, SILVER), (0.8, SILVER), (1, SILVERLT)]), fuse=False, surface="metal")


def add_bands(b, tree):
    # round the brow: dipping to a point between the eyes, up over each and level round the back
    B = [(0, -0.12, 0.572), (0.03, -0.11, 0.594), (0.062, -0.085, 0.612), (0.09, -0.03, 0.613), (0.098, 0.03, 0.612), (0.075, 0.1, 0.613), (0, 0.14, 0.614)]
    bar(b, tree, "band", B + [(-x, y, z) for x, y, z in B[-2:0:-1]], 0.0265, 0.0135, closed=True)
    bar(b, tree, "ridge", [(0, -0.115, 0.575), (0, -0.1, 0.62), (0, -0.05, 0.68), (0, 0.03, 0.7), (0, 0.1, 0.67), (0, 0.14, 0.61)], [0.04, 0.036, 0.034, 0.034, 0.032, 0.03], 0.0145)
    # the mouth: a small hard line, turned down
    at = seen(tree, (0, -0.1, 0.508), (0, -1, 0))
    b.add("mouth", cutout(at, stroke([(-0.0165, -0.0035), (0, 0.0015), (0.0165, -0.0035)], 0.0024), 0.002, 0.006, 0.01), INK, "head", fuse=False)


# ==== the body in its suit ===================================================================================================
LEG = [(0.032, 0.0, 0.292), (0.04, -0.012, 0.225), (0.041, -0.02, 0.158), (0.038, -0.006, 0.1), (0.037, 0.004, 0.05), (0.036, -0.004, 0.026), (0.035, -0.017, 0.0065)]
LEGR = [0.036, 0.0365, 0.026, 0.026, 0.0185, 0.0155, 0.0055]


def add_body(b):
    b.add("chest", ell((0, 0.0, 0.405), (0.063, 0.046, 0.047)), SUIT, "body")
    b.add("ribs", tube([(0, 0.0, 0.4), (0, 0.001, 0.345), (0, 0.001, 0.31)], [0.05, 0.039, 0.041]), SUIT, "body")
    b.add("hips", ell((0, 0.002, 0.294), (0.053, 0.042, 0.033)), SUIT, "body")
    b.add("leg", tube(LEG, LEGR, seg=18), SUIT, "body", mirror=True)
    b.add("clav", ell((0.045, 0.004, 0.432), (0.04, 0.03, 0.022)), SUIT, "body", mirror=True)


def add_plates(b, tree):
    """The lilac plates of its suit, cut to lie on it: breastplate, girdle, thighs, knees and shins."""
    f = seen(tree, (0, -0.02, 0.0), (0, -1, 0)); back = seen(tree, (0, 0.02, 0), (0, 1, 0))
    def put(n, O, c=PLATE, l=0.0045, at=f, both=False, fine=0.013):
        for s in ((1, -1) if both else (1,)):
            b.add(f"{n}{s}", cutout(at, [(x * s, z) for x, z in O][::s], l, 0.009, fine), c, "body", fuse=False, surface="metal")
    put("breast", [(0, 0.372), (0.013, 0.384), (0.017, 0.4), (0.045, 0.418), (0.05, 0.437), (0.02, 0.432), (0, 0.44), (-0.02, 0.432), (-0.05, 0.437), (-0.045, 0.418), (-0.017, 0.4), (-0.013, 0.384)])
    put("rib", [(0.02, 0.39), (0.052, 0.41), (0.05, 0.386), (0.034, 0.372), (0.021, 0.366)], PLATELT, both=True)
    put("rib2", [(0.021, 0.36), (0.042, 0.372), (0.039, 0.352), (0.028, 0.345)], PLATE, 0.004, both=True)
    put("girdle", [(0, 0.262), (0.014, 0.27), (0.03, 0.293), (0.05, 0.31), (0.05, 0.328), (0.032, 0.318), (0.013, 0.301), (0, 0.297), (-0.013, 0.301), (-0.032, 0.318), (-0.05, 0.328), (-0.05, 0.31), (-0.03, 0.293), (-0.014, 0.27)], PLATELT)
    put("thigh", [(0.02, 0.262), (0.042, 0.278), (0.054, 0.262), (0.056, 0.22), (0.05, 0.185), (0.033, 0.185), (0.024, 0.215)], both=True)
    put("knee", [(0.028, 0.178), (0.041, 0.185), (0.055, 0.178), (0.056, 0.158), (0.042, 0.146), (0.028, 0.157)], PLATELT, 0.0065, both=True)
    put("shin", [(0.03, 0.14), (0.042, 0.134), (0.053, 0.14), (0.052, 0.09), (0.042, 0.045), (0.031, 0.085)], both=True)
    put("calf", [(-0.03, 0.17), (-0.052, 0.17), (-0.055, 0.12), (-0.04, 0.07), (-0.027, 0.115)], at=back, both=True)


# ==== the cape ===============================================================================================================
def cape_at(a, v):
    """a: degrees from the front toward +X, v: 0 at the neck to 1 at the hem. It leaves the shoulders and hangs, blown a
    little back and to +X, its folds deeper as it falls."""
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); q = np.radians(a)
    z = 0.452 - 0.375 * v
    rx = np.interp(v, [0, 0.07, 0.14, 0.24, 0.45, 0.7, 1], [0.05, 0.088, 0.117, 0.134, 0.152, 0.178, 0.212]); ry = np.interp(v, [0, 0.07, 0.14, 0.24, 0.45, 0.7, 1], [0.043, 0.06, 0.072, 0.082, 0.1, 0.124, 0.15])
    d = np.clip((v - 0.12) / 0.88, 0, 1); f = 0.092 * d * np.cos(7 * q + 0.7 * np.sin(q) + 0.5) + 0.036 * d * np.cos(12 * q + 1.0)
    p = np.stack([rx * (1 + f) * np.sin(q), 0.006 - ry * (1 + f) * np.cos(q), z], -1)
    p[..., 1] += 0.03 * d ** 1.6; p[..., 0] += 0.034 * d ** 1.6
    return p


def cloth_tones(G, stops, axis=(0, 0.01)):
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    c = G - np.array([*axis, 0]); s = np.sign((n[..., 0] * c[..., 0] + n[..., 1] * c[..., 1]).mean()) or 1.0; r = np.hypot(G[..., 0], (G[..., 1] - 0.01) * 1.4)
    k = np.ones(11) / 11; m = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 5, mode="edge"), k, "valid"), 0, r); fold = np.clip((r - m) / 0.004, -1, 1)
    return ramp(np.clip(0.55 + 0.34 * fold + 0.2 * s * n[..., 2], 0, 1).ravel(), stops).reshape(*G.shape)


OUT = [(0, CAPEDK), (0.4, CAPE), (0.72, CAPE), (1, CAPELT)]


def add_cape(b):
    nu, nv = 120, 34; v = np.linspace(0, 1, nv); t = np.linspace(0, 1, nu)
    gap = np.interp(v, [0, 0.06, 0.14, 0.3, 0.6, 1], [24, 14, 14, 34, 52, 56])
    # how far each part of the hem falls: two long points at the front edges, bites beside them, uneven waves behind
    A = [0, 0.03, 0.1, 0.19, 0.3, 0.41, 0.52, 0.63, 0.74, 0.84, 0.91, 0.965, 1.0]; L = [0.99, 1.03, 0.92, 0.77, 0.87, 0.77, 0.9, 0.78, 0.85, 0.73, 0.82, 0.98, 1.0]
    k = np.array(spline([(x, y, 0) for x, y in zip(A, L)], per=12)); reach = np.interp(t, k[:, 0], k[:, 1])
    G = np.zeros((nu, nv, 3))
    for j in range(nv):
        a = gap[j] + (360 - 2 * gap[j]) * t; G[:, j] = cape_at(a, v[j] * reach)
    # the front edges are blown aside, their points drawn out
    e = np.exp(-t / 0.05) + np.exp(-(1 - t) / 0.05); w = np.outer(e, np.clip(v - 0.35, 0, 1) ** 1.5)
    G[..., 1] -= 0.045 * w; G[..., 0] += np.sign(G[..., 0]) * 0.012 * w
    grid(b, "cape", G, cloth_tones(G, OUT), cloth_tones(G, [(0, LINING), (0.5, LINING), (1, LININGDK)]), "body", thick=0.011)
    for s, i in (("R", 0), ("L", -1)):
        P = G[i, 3:]; b.add("edge" + s, outward(tube(P[::3], [0.0056] * (len(P[::3]) - 1) + [0.002], seg=8, per=3)), CAPELT, "body", fuse=False, surface="cloth")
    P = G[:, -1]; b.add("hem", outward(tube(P[::3], [0.0056] * len(P[::3]), seg=8, per=2)), CAPE, "body", fuse=False, surface="cloth")
    # the folds drawn as long dark strokes, from the shoulders down into the hem
    c = lambda u, w, l: np.array([cape_at(q * 400, h) + unit(math.sin(math.radians(q * 400)), -math.cos(math.radians(q * 400)), 0.1) * m for q, h, m in zip(np.ravel(u), np.ravel(w), np.ravel(l))])
    FOLDS = [([(180, 0.2), (184, 0.45), (178, 0.72)], 1.1), ([(150, 0.16), (147, 0.4), (153, 0.62)], 0.9), ([(212, 0.18), (216, 0.42), (210, 0.68)], 1.0), ([(124, 0.24), (119, 0.5), (124, 0.74)], 1.1), ([(240, 0.26), (245, 0.5), (240, 0.72)], 1.0),
             ([(98, 0.3), (93, 0.52), (98, 0.72)], 1.0), ([(268, 0.3), (273, 0.5), (267, 0.66)], 0.9), ([(72, 0.34), (67, 0.58), (73, 0.82)], 1.1), ([(290, 0.36), (296, 0.6), (290, 0.8)], 1.0), ([(166, 0.5), (164, 0.62), (167, 0.78)], 0.7), ([(198, 0.5), (200, 0.62), (197, 0.76)], 0.7)]
    for i, (Q, w) in enumerate(FOLDS):
        b.add(f"fold{i}", cutout(c, [(x / 400, y) for x, y in np.array(stroke([(x / 60, y) for x, y in Q], 0.042 * w)) * (60, 1)], 0.0072, 0.005, 0.03), CAPEFOLD, "body", fuse=False, surface="cloth")
    # the collar: high behind, its two sides crossing down to the breast, its lip turned out
    nu, nv = 64, 13; a = np.linspace(17, 343, nu); q = np.radians(a); G = np.zeros((nu, nv, 3)); h = np.interp(a, [17, 50, 100, 180, 260, 310, 343], [0.03, 0.062, 0.082, 0.082, 0.082, 0.062, 0.03])
    for j, w in enumerate(np.linspace(0, 1, nv)):
        r = 0.055 + 0.022 * w + 0.02 * np.clip(w - 0.72, 0, 1) / 0.28; fr = np.clip(np.cos(q), 0, 1)
        G[:, j] = np.stack([r * np.sin(q) * 1.08, 0.006 - r * np.cos(q) * (0.95 + 0.12 * fr), 0.43 - 0.02 * fr + h * w - 0.012 * np.clip(w - 0.8, 0, 1) / 0.2], -1)
    grid(b, "collar", G, cloth_tones(G, OUT), np.tile(srgb(LINING), (nu * nv, 1)), "body", thick=0.0105)
    P = G[:, -1]; b.add("collarlip", outward(tube(P[::3], [0.0058] * len(P[::3]), seg=8, per=2)), CAPELT, "body", fuse=False, surface="cloth")


# ==== shoulders and arms =====================================================================================================
def rod(b, name, pts, radii, bone, stops=((0, SUITDK), (0.5, SUIT), (1, SUIT)), seg=14, per=5, plate=None):
    L = spline(pts, per=per); m = len(L); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(radii)), radii)
    V, F = tube(L, r, seg=seg, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); n = V - L[j]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    t = np.clip(0.5 + 0.5 * (n @ unit(0.2, -0.5, 0.8)), 0, 1); C = ramp(t, stops)
    if plate:
        o, lo, hi, w = plate; u = j / (m - 1); g = smoothstep(-0.12, 0.12, n @ unit(*o) - w) * smoothstep(lo - 0.02, lo + 0.02, u) * smoothstep(hi + 0.02, hi - 0.02, u)
        C = C * (1 - g[:, None]) + ramp(t, [(0, PLATEDK), (0.5, PLATE), (1, PLATELT)]) * g[:, None]
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="metal")


def lamp(b, name, p, n, r, hue, bone):
    b.add(name, lathe(p, n, [(0, -0.6 * r), (r, -0.6 * r), (r, 0.1 * r), (0.84 * r, 0.5 * r), (0.5 * r, 0.74 * r), (0, 0.84 * r)], seg=20), hue[0], bone, fuse=False, glow=hue[0], surface="shell")
    p = np.array(p) + np.array(n) * r * 0.62 + np.array([0, 0, r * 0.16])
    b.add(name + "h", lathe(p, n, [(0, 0), (0.46 * r, 0), (0.3 * r, 0.26 * r), (0, 0.33 * r)], seg=14), hue[1], bone, fuse=False, glow=hue[1], surface="shell")


SH = np.array([0.101, 0.006, 0.424])
ARMS = {"R": ((0.139, -0.022, 0.348), (0.124, -0.1, 0.262), (0.02, -0.42, -1.0)),            # hanging
        "L": ((-0.136, -0.012, 0.346), (-0.136, -0.112, 0.378), (-0.22, -1.0, 0.16))}         # held out before it


def add_arms(b):
    for A, (E, W, way) in ARMS.items():
        s = 1 if A == "R" else -1; S = SH * (s, 1, 1); E, W = np.array(E), np.array(W); bone = "arm" + A
        rod(b, "upper" + A, [S, (S + E) / 2 + (0.004 * s, 0, 0), E], [0.025, 0.021, 0.019], "body")
        # the pauldron, a lilac cup with a silver rim
        n = unit(0.9 * s, -0.12, 0.42); c = S + (0.004 * s, 0, 0.008)
        dome = [(0, -0.01), (0.041, -0.012), (0.041, 0.0), (0.037, 0.016), (0.026, 0.029), (0.012, 0.0355), (0, 0.037)]
        V, F = lathe(c, n, dome, seg=30); b.add("pauldron" + A, (V, F), None, "body", tint=ramp(np.clip(0.5 + (V - c) @ unit(0.2, -0.4, 0.85) / 0.075, 0, 1), [(0, PLATEDK), (0.5, PLATE), (1, PLATELT)]), fuse=False, surface="metal")
        from sculptkit import torus
        V, F = torus(c - n * 0.008, n, 0.0415, 0.0082, seg=34, rseg=10); b.add("rim" + A, (V, F), None, "body", tint=ramp(np.clip(0.5 + (V - c) @ unit(0.2, -0.4, 0.85) / 0.09, 0, 1), [(0, SILVERDK), (0.5, SILVER), (1, SILVERLT)]), fuse=False, surface="metal")
        # the forearm, its plate on the outside
        o = (s, -0.5, 0.1) if s > 0 else (-0.6, 0.0, 0.9)
        rod(b, "fore" + A, [E, E * 0.6 + W * 0.4 + (0.004 * s, 0.004, 0), W], [0.02, 0.0215, 0.0145], bone, plate=(o, 0.08, 0.86, 0.1))
        b.add("elbow" + A, outward(ell(E, (0.0215, 0.0215, 0.0215), sub=3)), PLATE, bone, fuse=False, surface="metal")
        # the hand: a slim palm, three long fingers and a thumb, a light at each one's end and over its knuckles
        d = unit(*way); out_ = unit(s, -0.25, 0) if s > 0 else unit(-0.25, 0.1, 1.0); out_ = unit(*(out_ - d * (out_ @ d))); side = np.cross(d, out_)          # out_: the back of the hand
        P = W + d * 0.021
        R = np.stack([side, out_, d], 1); V, F = ell((0, 0, 0), (0.0185, 0.0125, 0.0245), sub=3); V = V @ R.T + P
        b.add("palm" + A, outward((V, F)), PLATE, bone, fuse=False, surface="metal")
        for i, (u, l, hue) in enumerate(((-0.0135, 0.052, YELLOW), (0.0, 0.058, GREEN), (0.0135, 0.052, RED if s < 0 else YELLOW))):
            p = P + d * 0.014 + side * u; bow = out_ * 0.008
            q = p + d * l * 0.45 + side * u * 0.55 + bow; e = p + d * l + side * u * 1.0 - out_ * 0.006
            rod(b, f"finger{A}{i}", [p, q, e], [0.0084, 0.0078, 0.0066], bone, [(0, PLATEDK), (0.5, PLATE), (1, PLATELT)], seg=10, per=4)
            w = unit(*(e - q)); b.add(f"tip{A}{i}", outward(ell(e, (0.0088, 0.0088, 0.0088), sub=2)), hue[0], bone, fuse=False, glow=hue[0], surface="shell")
            lamp(b, f"stud{A}{i}", P + d * 0.004 + side * u * 0.95 + out_ * 0.0125, out_, 0.0054, (RED, YELLOW, GREEN)[i], bone)
        th = -1 if s > 0 else 1                                                          # the thumb, before the hand
        fwd = side if side @ np.array([0, -1, 0.25 if s < 0 else 0]) > 0 else -side
        if s < 0:
            fwd = side if side[0] > 0 else -side
        p = P - d * 0.004 + fwd * 0.014; q = p + fwd * 0.018 + d * 0.012; e = q + d * 0.024 + fwd * 0.003
        rod(b, "thumb" + A, [p, q, e], [0.0086, 0.008, 0.0066], bone, [(0, PLATEDK), (0.5, PLATE), (1, PLATELT)], seg=10, per=4)
        b.add("thumbtip" + A, outward(ell(e, (0.0088, 0.0088, 0.0088), sub=2)), RED[0], bone, fuse=False, glow=RED[0], surface="shell")


# ==== the ring of lamps ======================================================================================================
def ring_at(a):
    """Round the shoulders: a degrees from the front toward +X; low on the breast, high behind the head."""
    q = np.radians(a); c = np.cos(q)
    return np.stack([0.172 * np.sin(q), 0.026 - 0.128 * c + 0.0, 0.476 - 0.044 * c + 0.004 * np.cos(3 * q)], -1)


def add_ring(b):
    L = [ring_at(a) for a in np.linspace(17, 343, 40)]
    # its two ends turn in and down on the breast like the prongs of a clasp
    L = [np.array((0.016, -0.066, 0.392)), np.array((0.018, -0.082, 0.411)), np.array((0.03, -0.095, 0.43))] + L + [np.array((-0.03, -0.095, 0.43)), np.array((-0.018, -0.082, 0.411)), np.array((-0.016, -0.066, 0.392))]
    n = len(L); r = np.full(n, 0.0098); r[[0, -1]] = 0.002; r[[1, -2]] = 0.007; r[[2, -3]] = 0.0095
    r = r * (1 + 0.1 * np.cos(np.arange(n) * 2.1))
    rod(b, "ring", L, r, "body", [(0, RINGDK), (0.45, RING), (0.8, RING), (1, RINGLT)], seg=12, per=3)
    for i, (a, hue) in enumerate(((36, RED), (72, GREEN), (108, GREEN), (140, RED), (166, YELLOW), (194, RED), (222, GREEN), (254, RED), (290, YELLOW), (324, YELLOW))):
        p = ring_at(a); q = math.radians(a); n = unit(math.sin(q) * 0.128, -math.cos(q) * 0.172, 0.05)
        c = ell(p, (0.0205, 0.0205, 0.0205), sub=3); V, F = c; b.add(f"boss{i}", outward((V, F)), None, "body", tint=ramp(np.clip(0.5 + (V - p) @ unit(0.2, -0.4, 0.85) / 0.04, 0, 1), [(0, RINGDK), (0.45, RING), (1, RINGLT)]), fuse=False, surface="metal")
        lamp(b, f"lamp{i}", p + n * 0.0135, n, 0.0165, hue, "body")


ALMOND = [(-0.98, -0.5), (-0.78, 0.08), (-0.3, 0.6), (0.3, 0.92), (0.8, 0.94), (1.02, 0.52), (0.92, -0.12), (0.52, -0.66), (0.0, -0.92), (-0.62, -0.88)]


def look(u, v):
    r = np.hypot(u + 0.05, (v + 0.02) * 1.05); return ramp(r, [(0, EYELT), (0.42, EYELT), (0.72, EYE), (0.92, "#8CC8D2"), (1.1, EYEDK)])


def cosmogrey(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_head(b); head = b.skin(0.0055, 3)
    add_bands(b, head)
    hp = k.parts; k.parts = []
    add_body(b); body = b.skin(0.0055, 3); add_plates(b, body)
    k.parts = hp + k.parts
    add_cape(b); add_arms(b); add_ring(b)
    loose = [p for p in k.parts if not p["fuse"] and not p["carve"]]
    b.build(voxel=0.0055, smooth=3, band=0.004, wband=0.03)
    # the elbows lie outside their joints: each upper arm goes over from the body to the arm's bone along its length
    ELBOWS = {A: (SH * (1 if A == "R" else -1, 1, 1), v[0]) for A, v in ARMS.items()}
    for A, (S_, E_) in ELBOWS.items():
        bend = lambda P, S_=np.array(S_), E_=np.array(E_): smoothstep(0.15, 0.95, (P - S_) @ (E_ - S_) / ((E_ - S_) @ (E_ - S_)))
        share(b, k.ob, loose, ("upper" + A,), {"body": lambda P, f=bend: 1 - f(P), "arm" + A: bend})
    n = unit(0.5, -0.86, 0.1); p = np.array([0.041, -0.09, 0.552])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0022), n * (s, 1, 1)) for s in (1, -1)]
    half = (0.0315, 0.0235)
    def lay(state):
        # a glower is the open eye cut by the brow's slope
        O, st = (clip(ALMOND, 0.3, 0.5), "Open") if state == "Fierce" else (ALMOND, state)
        lay_eyes(k, st, E, half, O, look, FACE, INK, rimwide=1.15, shut=1.0, line=0.19, rings=32, segs=112)
        rt.glass(b, st, E, half, O, look, scale=0.95)
    rt.states(b, lay)
    k.export(out)


if __name__ == "__main__":
    cosmogrey(*args())
