# Prismaria (No. 2350 of our own, grown from Milotic) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/prismaria.py -- <the export's Prismaria.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2350-Prismaria.jpg): Milotic grown longer and cream from end to end:
# a neck that rises from the front of its coil, the coil arching high behind it and coming down on the +X side to a
# tail whose fan is doubled, two great webs that run from blue through rose to gold; a fin in blue and lilac down the
# neck and over the arch; its red feelers grown into two thick brows that stream back from over the eyes, two long
# ribbons of the fan's colours behind them and two more falling from the jaw; fins for ears, small fins along the
# flanks and a scatter of opal scales. (This is the male; the female's brows are longer.)
# The joints: body (0.054, 0.302, 0.161), seg1 (0.043, 0.356, 0.15) round the back, seg2 (-0.184, 0.173, 0.161), seg3
# (-0.13, -0.086, 0.172), seg4 (0.097, -0.13, 0.193) round the front, seg5 to seg7 up the neck, head (0, -0.065, 0.83);
# tail and tailFin (0.259, 0.302, 0.139). The arch stands 0.18 over the joints of the coil's back, as it is drawn.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl, ca = sibling("glacirune"), sibling("carillone")
Bird, vane, ramp, steady, share = gl.Bird, gl.vane, gl.ramp, gl.steady, ca.share
lay_eyes, cutout, caster = sibling("pincerex").lay_eyes, sibling("totemsight").cutout, sibling("cerberhound").caster

CREAM, CREAM_LT, CREAM_DK = "#EBDCB6", "#F8EFD6", "#CDB892"
RED, RED_DK, RED_LT = "#B53A50", "#8A2840", "#CE5A6C"
BLUE, SKY, LILAC, ROSE, GOLD, MINT, RIB = "#5FA6E8", "#8CCBF2", "#A48EE4", "#EE92C4", "#F0C67C", "#9ADCC8", "#4A64B4"
INK, IRIS, IRIS_LT = "#241A34", "#4C3A78", "#8C78C8"

LINE = np.array([(0.338, -0.055, 0.118), (0.386, 0.05, 0.078), (0.375, 0.185, 0.088), (0.285, 0.295, 0.15), (0.16, 0.348, 0.25), (0.02, 0.352, 0.325), (-0.115, 0.29, 0.3),
                 (-0.205, 0.17, 0.215), (-0.205, 0.025, 0.142), (-0.135, -0.09, 0.114), (-0.02, -0.145, 0.116), (0.088, -0.125, 0.17), (0.13, -0.045, 0.31), (0.085, 0.008, 0.47),
                 (0.025, 0.0, 0.635), (0.0, -0.035, 0.775), (0.0, -0.062, 0.85)])
RADS = np.array([0.015, 0.032, 0.043, 0.056, 0.065, 0.07, 0.074, 0.081, 0.091, 0.1, 0.102, 0.099, 0.084, 0.07, 0.062, 0.056, 0.052])
BONES = ["tailFin", "tailFin", "tail", "body", "body", "seg1", "seg1", "seg2", "seg3", "seg3", "seg4", "seg4", "seg5", "seg6", "seg7", "head"]
PER = 16
CRV = spline(LINE, per=PER); SEG = np.arange(len(CRV)) / PER; RAD = np.interp(SEG, np.arange(len(LINE)), RADS)
TAN = np.gradient(CRV, axis=0); TAN /= np.linalg.norm(TAN, axis=1, keepdims=True)
CAM = (0.52, -0.85, 0.17)


def back_of(s):
    """Which way the ridge of the back looks at a place along the line: behind the neck, over the arch, up along the tail;
    always leaning a little to +X, where the front camera stands."""
    D = np.stack([np.interp(s, [0, 3, 5, 7, 8.6, 10, 11, 12, 13, 14.5, 16], q) for q in ([0.1, 0.25, 0.1, -0.35, -0.55, -0.35, 0.3, 0.75, 0.62, 0.5, 0.4], [0.1, 0.3, 0.12, 0.05, -0.1, 0.1, 0.55, 0.62, 0.85, 1.0, 1.0], [1, 1, 1, 1, 1, 1, 0.8, 0.35, 0.05, 0.05, 0.5])], -1)
    T = np.stack([np.interp(s, SEG, TAN[:, c]) for c in range(3)], -1); D = D - T * (D * T).sum(-1, keepdims=True)
    return D / np.linalg.norm(D, axis=-1, keepdims=True)


def on(s):
    return np.stack([np.interp(s, SEG, CRV[:, c]) for c in range(3)], -1), np.interp(s, SEG, RAD)


def add_body(b):
    for i, bone in enumerate(BONES):
        sel = (SEG >= i - 0.15) & (SEG <= i + 1.15)
        b.add(f"seg{i}", tube(CRV[sel][::2], RAD[sel][::2], seg=18, per=2), CREAM, bone)
    # the throat a tone lighter down its front
    def front(P):
        j = np.concatenate([((q[:, None] - CRV[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(len(P) // 4000, 1))])
        d = P - CRV[j]; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        return smoothstep(0.35, 0.75, -(d * back_of(SEG[j])).sum(1)) * smoothstep(9.0, 13.0, SEG[j]) * 0.8
    b.paint(front, CREAM_LT, on=["seg"])


H = np.array([0.0, -0.09, 0.885])


def add_head(b):
    b.add("skull", ell(H, (0.06, 0.078, 0.058)), CREAM, "head")
    b.add("muzzle", tube([H + (0, -0.03, -0.006), H + (0, -0.095, -0.032), H + (0, -0.142, -0.046)], [0.05, 0.036, 0.0265]), CREAM, "head")
    b.add("jaw", tube([H + (0, 0.02, -0.03), H + (0, -0.06, -0.05), H + (0, -0.128, -0.063)], [0.043, 0.032, 0.019]), CREAM, "head")
    b.add("cheek", ell(H + (0.034, -0.012, -0.018), (0.032, 0.044, 0.036)), CREAM, "head", mirror=True)
    b.add("poll", ell(H + (0, 0.035, 0.02), (0.046, 0.052, 0.046)), CREAM, "head")


def strip(b, name, pts, wide, stops, bone="head", face=CAM, thick=0.011, twist=None, n=34, mirror=True, dark=0.82):
    """A streamer of the fan's colours: a ridged ribbon whose colour runs along it, one edge in its own shade."""
    L = spline(pts, n=n); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(wide)), wide) / 2
    (V, F), t, u, f = vane(L, w, w, face, thick)
    b.add(name, (V, F), None, bone, tint=ramp(t, stops) * np.where(u < -0.5, dark, 1.0)[:, None], fuse=False, mirror=mirror, surface="skin")


OPAL = [(0, SKY), (0.22, BLUE), (0.45, LILAC), (0.68, ROSE), (0.9, GOLD), (1, GOLD)]


def streamers(b):
    # the brows: thick, red, from over each eye across the crown and away behind, a second point beside each end
    B = [(0.024, -0.178, 0.902), (0.044, -0.132, 0.937), (0.056, -0.06, 0.965), (0.085, 0.05, 0.955), (0.14, 0.16, 0.918), (0.21, 0.25, 0.922), (0.275, 0.31, 0.985)]
    for name, P, R in (("brow", B, [0.009, 0.0205, 0.0235, 0.0215, 0.0195, 0.0145, 0.002]), ("browtip", [(0.12, 0.13, 0.928), (0.17, 0.205, 0.9), (0.225, 0.25, 0.895), (0.27, 0.275, 0.925)], [0.011, 0.014, 0.0095, 0.002])):
        L = spline(P, n=30 if name == "brow" else 14); W = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, len(R)), R)
        V, F = outward(tube(L, W, seg=10, per=1)); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); g = np.clip(((V - L[j]) / W[j][:, None])[:, 2], -1, 1)[:, None]
        b.add(name, (V, F), None, "head", tint=np.where(g > 0.55, srgb(RED_LT), np.where(g < -0.35, srgb(RED_DK), srgb(RED))), fuse=False, mirror=True, surface="skin")
    strip(b, "back1", [(0.046, -0.02, 0.905), (0.085, 0.08, 0.872), (0.15, 0.2, 0.795), (0.24, 0.285, 0.755), (0.33, 0.33, 0.785), (0.392, 0.345, 0.855)], [0.018, 0.028, 0.034, 0.038, 0.044, 0.002], OPAL)
    strip(b, "back2", [(0.03, 0.0, 0.88), (0.06, 0.1, 0.81), (0.1, 0.22, 0.72), (0.18, 0.32, 0.675), (0.28, 0.375, 0.7), (0.335, 0.39, 0.755)], [0.016, 0.026, 0.032, 0.036, 0.04, 0.002], OPAL)
    strip(b, "fall", [(0.032, -0.122, 0.822), (0.066, -0.175, 0.775), (0.13, -0.225, 0.665), (0.19, -0.25, 0.54), (0.185, -0.262, 0.42), (0.215, -0.262, 0.31), (0.262, -0.25, 0.235)], [0.016, 0.023, 0.027, 0.03, 0.036, 0.046, 0.002], OPAL)


def ears(b):
    """A fin for an ear: three rays and the web between them, rose within and blue at its edge."""
    o = H + np.array([0.05, 0.012, 0.004]); R = [spline([o + (0, 0, 0.012 - 0.012 * i), o + np.array(d) * L * 0.5 + (0, 0, 0.006), o + np.array(d) * L], n=9) for i, (d, L) in enumerate(((unit(0.72, 0.62, 0.42), 0.17), (unit(0.74, 0.66, 0.12), 0.135), (unit(0.68, 0.68, -0.22), 0.105), (unit(0.52, 0.62, -0.6), 0.07)))]
    web(b, "ear", R, "head", [(0, ROSE), (0.45, "#F4B4C8"), (0.75, LILAC), (1, SKY)], mirror=True, cut=0.22, n=5, nu=7, thick=0.01)


def web(b, name, rays, bone, stops, cut=0.2, n=6, nu=12, thick=0.012, mirror=False, ribs=True, glints=None):
    """A fin: rays as lines, the web between them bitten back from tip to tip, coloured along each ray, a fine dark rib in
    the mesh itself down every ray."""
    R = np.array(rays); m = len(R); k = R.shape[1]; e = 0.055
    v = np.unique(np.concatenate([[0], np.concatenate([[j + g for g in [e] + list(np.linspace(e + 0.012, 1 - e - 0.012, n)) + [1 - e]] for j in range(m - 1)]), np.arange(m)])); v = np.sort(v); nv = len(v)
    u = np.linspace(0, 1, nu); j = np.minimum(v.astype(int), m - 2); f = v - j; f[-1] = 1.0
    G = np.zeros((nu, nv, 3)); q = u[:, None] * (1 - cut * np.sin(np.pi * f)[None] ** 0.7) * (k - 1)
    for c in range(3):
        A = np.stack([np.interp(q[:, i], np.arange(k), R[j[i], :, c]) for i in range(nv)], 1); B = np.stack([np.interp(q[:, i], np.arange(k), R[j[i] + 1, :, c]) for i in range(nv)], 1)
        G[..., c] = A + (B - A) * f[None]
    nr = np.cross(R[-1, k // 2] - R[0, 0], R[0, k // 2] - R[0, 0]); nr /= np.linalg.norm(nr) + 1e-9
    G += nr * (0.004 * np.cos(2 * np.pi * f)[None] * np.clip(u * 3, 0, 1)[:, None])[..., None]
    V, F = outward(sheet(lambda a, c: G, nu, nv, thick))
    C = ramp(np.repeat(u, nv), stops).reshape(nu, nv, 3)
    if ribs:
        line = (np.minimum(f, 1 - f) < e * 0.5)[None] * (u[:, None] < 0.97); C = np.where(line[..., None], C * 0.45 + srgb(RIB) * 0.55, C)
    C = C.reshape(-1, 3); b.add(name, (V, F), None, bone, tint=np.vstack([C, C]), fuse=False, mirror=mirror, surface="skin")
    return G, nr


def tail_fan(b):
    """The doubled fan: two webs from the tail's end, one raised and one along the ground, turned to the front camera."""
    o = np.array([0.328, -0.066, 0.12]); X, Z = unit(0.86, 0.5, 0), np.array([0, 0, 1.0]); N = np.cross(X, Z)
    BAND = [(0, LILAC), (0.16, BLUE), (0.32, ROSE), (0.5, GOLD), (0.64, ROSE), (0.78, LILAC), (0.9, BLUE), (1, SKY)]
    for name, A, L, bow, lean in (("fanA", (116, 104, 93, 82, 72, 63, 55), (0.25, 0.33, 0.375, 0.395, 0.385, 0.35, 0.29), -0.12, 0.035), ("fanB", (38, 30, 22, 14, 6, -1, -7), (0.28, 0.35, 0.39, 0.4, 0.38, 0.33, 0.26), 0.1, -0.035)):
        R = []
        for i, (a, l) in enumerate(zip(A, L)):
            t = math.radians(a); d = math.cos(t) * X + math.sin(t) * Z; s = -math.sin(t) * X + math.cos(t) * Z
            R.append(spline([o + s * 0.006 * (3 - i) * 0.6, o + d * l * 0.35 + s * l * bow * 0.7 + N * lean * 0.4, o + d * l * 0.72 + s * l * bow * 0.75 + N * lean * 0.9, o + d * l + N * lean], n=15))
        for r in R:
            r[:, 2] = np.maximum(r[:, 2], 0.016)
        G, nr = web(b, name, R, "tailFin", BAND, cut=0.1, n=5, nu=22, thick=0.013)
        # light on its scales: a few pale lozenges, on both faces
        for i, (p, q) in enumerate(((0.42, 0.2), (0.6, 0.36), (0.5, 0.55), (0.72, 0.62), (0.36, 0.72), (0.66, 0.84), (0.82, 0.3), (0.56, 0.08))):
            c = G[int(p * 21), int(q * (G.shape[1] - 1))]; r = 0.0085 if i % 2 else 0.0065; x = unit(*np.cross(nr, Z)); z = np.cross(x, nr)
            from sculptkit import hull
            b.add(f"{name}glint{i}", hull([c + x * g * r * 0.6 + nr * h for g in (-1, 1) for h in (-0.0085, 0.0085)] + [c + z * g * r + nr * h for g in (-1, 1) for h in (-0.0085, 0.0085)]), "#FBF3FA", "tailFin", fuse=False, surface="skin")


def back_fin(b):
    """The fin of the spine in two lengths: a crest down the neck and one over the arch, their edge in swept points."""
    for name, s0, s1, tall, k in (("crest", 15.95, 11.5, (0.05, 0.085, 0.105, 0.09, 0.075, 0.05, 0.014), 8), ("ridge", 9.3, 2.6, (0.016, 0.05, 0.085, 0.112, 0.115, 0.1, 0.075, 0.045, 0.016), 13)):
        n = k * 6 + 1; w = np.linspace(0, 1, n); s = s0 + (s1 - s0) * w; c, r = on(s); d = back_of(s); T = np.stack([np.interp(s, SEG, TAN[:, q]) for q in range(3)], -1) * np.sign(s1 - s0)
        h = np.interp(w, np.linspace(0, 1, len(tall)), tall); g = (w * k) % 1.0; g[-1] = 0.0
        saw = 0.62 + 0.38 * np.where(g == 0, 1.0, (g ** 1.5)); saw[0] = 0.7                       # each point rises slowly and drops at once
        U = np.array([0, 0.25, 0.5, 0.75, 1.0]); G = np.zeros((5, n, 3))
        for i, q in enumerate(U):
            G[i] = c + d * (r - 0.012 + (h * saw + 0.012) * q)[:, None] + T * (h * 0.42 * q ** 1.6)[:, None]
        V, F = outward(sheet(lambda a, e: G, 5, n, 0.0115))
        C = ramp(np.repeat(U, n), [(0, LILAC), (0.3, "#8E9CEC"), (0.65, BLUE), (1, SKY)]).reshape(5, n, 3)
        rib = np.isin(np.arange(n) % 6, (0,)); C[:4, rib] = C[:4, rib] * 0.5 + srgb(RIB) * 0.5; C = C.reshape(-1, 3)
        b.add(name, (V, F), None, "body", tint=np.vstack([C, C]), fuse=False, surface="skin")


def side_fins(b):
    """Small fins along its sides, rose and mint, laid back along the body."""
    S = [(10.75, 118, 0.14), (9.6, 122, 0.14), (8.4, 112, 0.13), (4.3, 105, 0.14), (3.2, 118, 0.13), (2.3, 95, 0.12), (1.3, 80, 0.1)]
    for i, (s, a, L) in enumerate(S):
        c, r = on(np.array([s])); c, r = c[0], r[0]; T = -np.array([np.interp(s, SEG, TAN[:, q]) for q in range(3)]); D = back_of(np.array([s]))[0]; X = np.cross(T, D)
        for g in (1, -1):
            t = math.radians(a) * g; o = D * math.cos(t) + X * math.sin(t); d = unit(*(T * 0.8 + o * 0.75)); n = unit(*(o - d * (o @ d) + D * 0.4)); p = c + o * (r - 0.008)
            if (p + d * L)[2] < 0.03:
                d = unit(d[0], d[1], max(d[2], 0.0) + 0.12)
            P = spline([p, p + d * L * 0.5 + n * L * 0.06, p + d * L + n * L * 0.12], n=8); w = np.interp(np.linspace(0, 1, 8), [0, 0.3, 0.6, 1], [0.4, 1.0, 0.85, 0.02]) * L * 0.2
            (V, F), q, u, f = vane(P, w, w, n, 0.0115)
            C = np.where((u > 0.5)[:, None], ramp(q, [(0, ROSE), (1, "#F2B2CC")]), np.where((u < -0.5)[:, None], ramp(q, [(0, MINT), (1, SKY)]), ramp(q, [(0, "#F4C4D4"), (1, LILAC)])))
            b.add(f"sidefin{i}{g}", (V, F), None, "body", tint=C, fuse=False, surface="skin")


def scales(b, tree):
    """Opal lozenges let into the skin of the breast, the rising coil and the tail, large among small."""
    S = [(11.55, 62, 0.021), (11.15, 74, 0.017), (10.85, 58, 0.025), (10.5, 72, 0.02), (10.2, 56, 0.023), (9.8, 68, 0.019), (9.45, 54, 0.024), (9.05, 66, 0.017), (8.6, 52, 0.022), (8.1, 60, 0.017),
         (4.1, 70, 0.017), (3.7, 62, 0.02), (3.3, 74, 0.016), (2.9, 62, 0.018), (2.5, 72, 0.014), (2.1, 62, 0.014)]
    for i, (s, a, z) in enumerate(S):
        c, r = on(np.array([s])); c, r = c[0], r[0]; T = np.array([np.interp(s, SEG, TAN[:, q]) for q in range(3)]); D = back_of(np.array([s]))[0]; X = np.cross(T, D)
        for g in (1, -1):
            t = math.radians(a) * g; o = D * math.cos(t) + X * math.sin(t); y = np.cross(T, o)
            at = caster(tree, lambda u, v, c=c, o=o, y=y, r=r: (c + o * (r + 0.05) + T * u + y * v, -o))
            b.add(f"scale{i}{g}", cutout(at, [(-z * 0.95, 0), (0, -z * 0.62), (z * 0.95, 0), (0, z * 0.62)], 0.0028, sunk=0.007, fine=0.014), (SKY, ROSE, LILAC, BLUE)[i % 4], "body", fuse=False, surface="shell")


def mouth(b, tree):
    P = []
    for a in np.linspace(-1, 1, 31):
        t = a * math.radians(150); d = np.array([math.sin(t), -math.cos(t), 0]); y = H[1] - 0.075 + 0.0 * a; z = H[2] - 0.054 + 0.006 * abs(a) ** 2 + 0.012 * max(abs(a) - 0.75, 0) * 4 * 0.25
        o = np.array([0, y, z]); h = tree.ray_cast(Vector(o + d * 0.25), Vector(-d))[0]
        if h is not None:
            P.append(np.array(h))
    b.add("mouth", outward(tube(P, [0.0012] + [0.0032] * (len(P) - 2) + [0.0012], seg=6, per=1)), "#6E5848", "head", fuse=False)
    for s in (1, -1):
        n = unit(s * 0.6, -0.7, 0.45); h = tree.ray_cast(Vector(H + np.array([s * 0.013, -0.152, -0.036]) + n * 0.1), Vector(-n))[0]
        b.add(f"nostril{s}", ell(np.array(h), (0.0042, 0.0058, 0.0036), sub=2), "#5A4640", "head", fuse=False)


ALMOND = [(-1.0, -0.4), (-0.75, 0.08), (-0.35, 0.5), (0.1, 0.78), (0.55, 0.86), (0.95, 0.78), (1.0, 0.3), (0.85, -0.25), (0.5, -0.7), (0.05, -0.88), (-0.45, -0.8), (-0.8, -0.62)]


def look(u, v):
    c = np.tile(srgb(IRIS), (len(u), 1))
    c[(u / 0.7) ** 2 + ((v + 0.5) / 0.34) ** 2 < 1] = srgb(IRIS_LT)
    c[((u - 0.05) / 0.32) ** 2 + ((v - 0.02) / 0.5) ** 2 < 1] = srgb(INK); c[v > 0.52] = srgb(INK)
    c[((u - 0.3) / 0.21) ** 2 + ((v - 0.3) / 0.23) ** 2 < 1] = srgb("#FFFFFF"); c[((u + 0.28) / 0.12) ** 2 + ((v + 0.32) / 0.13) ** 2 < 1] = srgb("#F2EAFF")
    return c


def cling(b, ob, parts, names):
    """Loose pieces along a bending body given the weights of the skin nearest each of their points."""
    P, _, W = b.k.surfaces[b.k.name]; kd = KDTree(len(P))
    for i, p in enumerate(P.tolist()):
        kd.insert(p, i)
    kd.balance(); at = len(P); G = [ob.vertex_groups[n] for n in b.k.bones]
    for p in parts:
        n = len(p["V"])
        if p["name"].startswith(names):
            for g in ob.vertex_groups:
                g.remove(list(range(at, at + n)))
            for i, q in enumerate(p["V"].tolist()):
                w = W[kd.find(q)[1]]; top = np.argsort(-w)[:4]; s = w[top].sum()
                for j in top.tolist():
                    if w[j] / s > 0.01:
                        G[j].add([at + i], float(w[j] / s), "REPLACE")
        at += n


def prismaria(src, out):
    b = Bird(Kit(src, coat="scales"))
    add_body(b); add_head(b)
    tree = b.skin(0.0078, 4)
    mouth(b, tree); scales(b, tree); streamers(b); ears(b); tail_fan(b); back_fin(b); side_fins(b)
    parts = [dict(q) for q in b.k.parts if not q["fuse"]]
    ob = b.build(voxel=0.0078, smooth=4, wband=0.06)
    cling(b, ob, parts, ("scale", "crest", "ridge", "sidefin"))
    up = lambda P: 0.35 + 0.65 * np.clip(1 - np.linalg.norm(P - H, axis=1) / 0.45, 0, 1)
    share(b, ob, parts, ("brow", "back", "fall"), {"head": up, "seg7": lambda P: 1 - up(P)})
    from mathutils.bvhtree import BVHTree
    S, F, _ = b.k.surfaces[b.k.name]; t = BVHTree.FromPolygons(S.tolist(), F); E = []
    for s in (1, -1):
        n = unit(s * 0.76, -0.63, 0.14); h = t.ray_cast(Vector(H + np.array([s * 0.05, -0.042, 0.006]) + n * 0.1), Vector(-n))[0]
        E.append((steady(b.k, np.array(h), n, reach=0.0026), n))
    b.k.eye_states(lambda st: lay_eyes(b.k, st, E, (0.031, 0.0265), ALMOND, look, CREAM, INK, rimwide=1.16, line=0.22))
    b.k.export(out)


if __name__ == "__main__":
    prismaria(*args())
