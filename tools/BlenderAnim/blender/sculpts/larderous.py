# Larderous (No. 2820 of our own, grown from Greedent) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/larderous.py -- <the export's Larderous.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2820-Larderous.jpg) and its three views: Greedent gone from pink to the
# brown of a burrower and broader still: a pear of a body with a cream front, cheeks stuffed wider than its head, two chisel
# teeth, long dark claws and soil on its belly, knees and forearms; behind it the one great tail grown into two, each a brown
# shaft with a cream stripe down its back that curls over into a round brush of its own, side by side, and before them, on the
# side the game looks from, the basket heaped with red berries.
# Joints: body (0, 0, 0.306), arm (0.171, -0.088, 0.347), head (0, -0.044, 0.428), tail (0, 0.165, 0.235), leg (0.114, -0.022, 0.122).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, loop, srgb, unit, spline, spread, smoothstep, inside, outward, boxy, tri, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
so, ex = sibling("somnarna"), sibling("excavabbit")
loft = sibling("gulpereel").loft
noise = sibling("galleonghast").noise
tips = sibling("remedino").tips

COAT, COATL, COATD = "#93714A", "#A6845A", "#6F4E38"
CREAM, CREAMD = "#D8CAA8", "#B9A486"
SOIL, SOILL = "#57483A", "#75634E"
NOSE, INK, IRIS, TOOTH = "#7A5644", "#2A1D18", "#6A4A2C", "#F4EFE4"
CLAW = ("#2E2A32", "#433D47", "#77707C")
BERRY = ("#7C2028", "#B5303A", "#DD6A68")
BASKET = ("#5E452E", "#8A6A44", "#A98A5E")


# ==== the body =================================================================================================================
def add_body(b):
    b.add("belly", ell((0, -0.012, 0.215), (0.188, 0.185, 0.165)), COAT, "body")
    b.add("chest", ell((0, 0.004, 0.36), (0.152, 0.138, 0.13)), COAT, "body")
    b.add("rump", ell((0, 0.075, 0.18), (0.15, 0.115, 0.13)), COAT, "body")
    b.add("neck", ell((0, -0.03, 0.44), (0.125, 0.115, 0.07)), COAT, "body")
    b.add("delt", ell((0.13, -0.025, 0.375), (0.058, 0.07, 0.07)), COAT, "body", mirror=True)
    b.add("thigh", ell((0.142, -0.03, 0.145), (0.088, 0.118, 0.118)), COAT, "leg{s}", mirror=True)
    b.add("shin", tube([(0.15, -0.04, 0.08), (0.152, -0.05, 0.05)], [0.062, 0.05]), COAT, "leg{s}", mirror=True)
    b.add("foot", ell((0.155, -0.098, 0.027), (0.06, 0.086, 0.027), deform=boxy(2.4)), COAT, "leg{s}", mirror=True)
    for i, x in enumerate((-0.036, 0.0, 0.036)):
        b.add(f"toe{i}", ell((0.157 + x, -0.165 + abs(x) * 0.35, 0.024), (0.0205, 0.028, 0.022), sub=3), COAT, "leg{s}", mirror=True)
    # the cream front from the throat to between the thighs, its edge in points of fur; the soil it digs in
    def front(P):
        x, y, z = P.T; w = np.interp(z, [0.03, 0.09, 0.2, 0.3, 0.4, 0.46], [0.09, 0.135, 0.142, 0.118, 0.1, 0.1]) + 0.007 * tri(z * 17 + 0.3 * np.sign(x))
        return inside(np.abs(x) - w, 0.004) * inside(y + 0.01, 0.01) * inside(z - 0.46, 0.01)
    b.paint(front, CREAM, on=["belly", "chest", "neck", "rump"])
    def shade(P):
        return 0.55 * smoothstep(0.17, 0.05, P[:, 2])
    b.paint(shade, COATD, on=["thigh", "rump", "shin"])
    def soil(top, soft):
        return lambda P: smoothstep(-0.12, 0.12, noise(P, 0.75) * 0.8 + (top - P[:, 2]) / soft)
    for x, z, r in ((-0.066, 0.200, 0.0125), (0.048, 0.198, 0.0210), (0.066, 0.226, 0.0085)):      # splashes of it over the edge
        b.paint(lambda P, x=x, z=z, r=r: 0.75 * inside(np.hypot(P[:, 0] - x, (P[:, 2] - z) * 0.85) - r, 0.007) * inside(P[:, 1] + 0.03, 0.01), SOILL, on=["belly"])
    b.paint(lambda P: 0.94 * soil(0.16, 0.06)(P) * inside(P[:, 1] + 0.03, 0.01), SOIL, on=["belly"])
    b.paint(lambda P: 0.8 * soil(0.085, 0.05)(P) * inside(P[:, 1] + 0.02, 0.02), SOIL, on=["thigh", "shin"])
    b.paint(lambda P: 0.55 * soil(0.03, 0.04)(P), SOIL, on=["foot", "toe"])


def claw(b, name, p, d, down, L, r, bone):
    """A long digger's claw: from p along d, bending toward down."""
    p, d, down = np.array(p, float), unit(*d), np.array(down, float)
    V, F = lick([p - d * L * 0.12, p + d * L * 0.3, p + d * L * 0.66 + down * L * 0.1, p + d * L * 0.94 + down * L * 0.34], [r * 0.9, r, r * 0.68, 0.0014], unit(*np.cross(d, down + (0.001, 0, 0))), 0.86)
    b.add(name, (V, F), None, bone, tint=ex.lit(V, F, CLAW), fuse=False, mirror=True, surface="shell")


def add_soles(b):
    for i, x in enumerate((-0.036, 0.0, 0.036)):
        claw(b, f"toeclaw{i}", (0.157 + x, -0.184 + abs(x) * 0.35, 0.03), (x * 3, -1, -0.12), (0, 0, -1), 0.056, 0.0135, "leg{s}")


# ==== the head ==================================================================================================================
H, HR = np.array([0, -0.052, 0.532]), np.array([0.128, 0.122, 0.106])
CK, CKR = np.array([0.116, -0.1, 0.486]), np.array([0.096, 0.1, 0.088])


def add_head(b):
    b.add("skull", ell(H, HR), COAT, "head")
    b.add("snout", ell(H + (0, -0.1, 0.012), (0.058, 0.066, 0.05)), COAT, "head")
    b.add("cheek", ell(CK, CKR), CREAM, "head", mirror=True)
    b.add("chin", ell((0, -0.14, 0.455), (0.085, 0.066, 0.05)), CREAM, "head")
    b.add("muzzle", ell((0.0285, -0.192, 0.508), (0.037, 0.034, 0.03)), CREAM, "head", mirror=True)
    b.add("lip", ell((0, -0.165, 0.468), (0.045, 0.034, 0.027)), CREAM, "head")
    b.add("ear", ell((0.1, -0.012, 0.624), (0.032, 0.018, 0.034)), COAT, "head", mirror=True)
    # the cream round the eyes runs up in a flick of brow; brown comes down between them to the nose
    def brow(P):
        x, y, z = P.T; q = np.hypot((np.abs(x) - 0.066) / 0.034, (z - 0.565 - 0.25 * (np.abs(x) - 0.066)) / 0.034); return inside((q - 1) * 0.03, 0.004) * inside(y + 0.09, 0.01)
    b.paint(brow, CREAM, on=["skull", "snout"])
    b.paint(lambda P: 0.45 * smoothstep(0.02, 0.13, P[:, 1]), COATD, on=["skull"])
    b.paint(lambda P: 0.5 * inside(np.hypot((P[:, 0] - 0), (P[:, 2] - 0.405) / 0.5) - 0.12, 0.03) * inside(P[:, 1] + 0.05, 0.02), CREAMD, on=["cheek", "chin"])


def add_face(b, tree):
    at = caster(tree, lambda u, v: (np.array([u, -0.5, v]), np.array([0, 1.0, 0])))
    b.add("nose", ell((0, -0.217, 0.538), (0.025, 0.017, 0.0175), deform=lambda V: V * np.stack([1 + 0.34 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")
    b.add("noselight", ell((0.004, -0.229, 0.548), (0.01, 0.006, 0.0035), sub=2), "#A98470", "head", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"mouth{s}", cutout(at, so.stroke([(0.002 * s, 0.52), (0.006 * s, 0.496), (0.03 * s, 0.481), (0.056 * s, 0.488)], 0.0085), 0.003, 0.009, 0.008), INK, "head", fuse=False)
        x0, x1 = 0.0015 * s, 0.027 * s
        T = [(x, y + dy, z) for x, y, z in ((x0, -0.196, 0.494), (x1, -0.194, 0.494), (x0, -0.204, 0.432), (x1 * 0.86, -0.202, 0.43)) for dy in (-0.011, 0.012)]
        b.add(f"tooth{s}", hull(T), TOOTH, "head", fuse=False, surface="shell")
    for s in (1, -1):
        n = unit(0.45 * s, -1, 0.1); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); c = np.array([0.1 * s, -0.026, 0.625]); q = np.linspace(0, 2 * math.pi, 18, endpoint=False)
        R = np.array([[c + (x * math.cos(a) + y * math.sin(a)) * r + n * h for a in q] for r, h in ((0.012, -0.012), (0.0215, 0.0), (0.019, 0.005), (0.004, 0.003))]); V, F = ex.solid(R)
        b.add(f"earin{s}", (V, F), "#7E5644", "head", fuse=False, surface="skin")
    P = []
    for (x, y, z), d, l in (((0.2, -0.07, 0.455), (0.4, 0.6, -0.7), 0.04), ((0.17, -0.09, 0.42), (0.3, 0.3, -1), 0.036)):
        for s in (1, -1):
            q = tree.find_nearest(Vector((x * s, y, z))); P.append((np.array(q[0]), np.array(q[1]), (d[0] * s, d[1], d[2]), l))
    tips(b, "cheekfur", P, CREAM, "head", w=0.018, off=0.3)


# ==== the tails and the basket ==================================================================================================
CURLS = ((1, np.array([0.108, 0.326, 0.652]), 1.0), (-1, np.array([-0.100, 0.352, 0.660]), 0.97))
WIDE = [0.040, 0.054, 0.076, 0.085, 0.085, 0.080]; DEEP = [0.05, 0.06, 0.066, 0.068, 0.068, 0.066]                    # half a shaft's width and depth from its root up


def shaft(s, C):
    """The line of one tail from the rump up to under its brush, and at each place of it half its width and its depth."""
    L = spline([(0.014 * s, 0.07, 0.150), (0.034 * s, 0.21, 0.120), (0.072 * s, 0.325, 0.165), (0.088 * s, 0.366, 0.285), (0.089 * s, 0.358, 0.42), (C[0] * 0.90, 0.334, 0.565)], n=80); t = np.linspace(0, 1, 80)
    return L, np.interp(t, np.linspace(0, 1, 6), WIDE), np.interp(t, np.linspace(0, 1, 6), DEEP)


def add_tails(b):
    for s, C, g in CURLS:
        L, W, G = shaft(s, C); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = lambda i: unit(0, T[i][2], -T[i][1]); tag = "RL"[s < 0]
        b.add("shaft" + tag, loft([(L[i], (1.0, 0, 0), up(i), W[i], G[i]) for i in list(range(0, 78, 11)) + [79]], seg=30, per=4, n=2.15), COAT, "tail")
        # the brush: the tail goes on up before, over, and down behind, and rolls in; a round mass fills it
        ph = np.radians([-48, -10, 35, 80, 125, 170, 215, 265, 310]); rho = np.array([0.074, 0.073, 0.073, 0.073, 0.074, 0.075, 0.070, 0.054, 0.03]) * g
        M = [np.array([C[0] * 0.95, 0.334, 0.50])] + [C + r * np.array([0, -math.cos(p), math.sin(p)]) for p, r in zip(ph, rho)]
        V, F = tube(M, np.array([0.066, 0.070, 0.075, 0.078, 0.080, 0.080, 0.079, 0.072, 0.056, 0.036]) * g, seg=22); V[:, 0] = C[0] + (V[:, 0] - C[0]) * np.interp(V[:, 2], [0.5, 0.6], [1, 1.32])
        b.add("curl" + tag, (V, F), COAT, "tail"); b.add("core" + tag, ell(C, (0.092 * g, 0.086 * g, 0.086 * g)), COAT, "tail")
        # the cream down its back, brown left at each side of it; on +X it comes round to the flank, where the front sees it
        lo, hi = np.radians((14, 112) if s > 0 else (62, 122))
        def stripe(P, L=L, W=W, G=G, T=T, s=s, lo=lo, hi=hi):
            lo = lo + (np.radians(12) - lo) * smoothstep(0.44, 0.53, P[:, 2])                                                             # under the brush it bends to the flank, to the hook
            i = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); d = P - L[i]; a = np.arctan2((d[:, 1] * T[i][:, 2] - d[:, 2] * T[i][:, 1]) / G[i], d[:, 0] * s / W[i]); w = 0.07 * np.sin(P[:, 2] * 34 + s); return inside((np.maximum(lo + w - a, a - hi + w)) * 0.075, 0.010)
        b.paint(stripe, CREAM, on=["shaft" + tag])
        b.paint(lambda P: 0.6 * smoothstep(0.50, 0.57, P[:, 2]) * inside(0.33 - P[:, 1], 0.02), COATD, on=["shaft" + tag])               # the brush's shadow on it
    b.add("shaftjoin", ell((0.004, 0.322, 0.500), (0.050, 0.042, 0.115)), COAT, "tail")                                                     # nothing of the basket shows between them
    b.paint(lambda P: 0.35 * smoothstep(0.24, 0.12, P[:, 2]), COATD, on=["shaft"])
    b.paint(lambda P: 0.55 * inside(np.abs(P[:, 0]) - 0.012, 0.012) * inside(0.3 - P[:, 1], 0.02), COATD, on=["shaft", "curl"])             # the furrow between the two


def add_hooks(b, tree):
    """The cream of a tail's underside goes in with the curl and shows on its flank as a hook."""
    for s, C, g in CURLS:
        at = caster(tree, lambda u, v, s=s: (np.array([0.5 * s, u, v]), np.array([-1.0 * s, 0, 0])))
        L = spline([(0.052 - 0.022 * (s < 0), -0.134, 0), (0.014, -0.088, 0), (-0.02, -0.035, 0), (-0.006, 0.028, 0), (0.036, 0.034, 0), (0.05, -0.006, 0), (0.026, -0.03, 0)], n=44)[:, :2]
        w = np.interp(np.linspace(0, 1, 44), [0, 0.15, 0.45, 0.7, 0.9, 1], [0.006, 0.022, 0.023, 0.02, 0.015, 0.003]); D = np.gradient(L, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); N = np.stack([-D[:, 1], D[:, 0]], 1) * w[:, None]
        O = [tuple(q * g + C[1:]) for q in L + N] + [tuple(q * g + C[1:]) for q in (L - N)[::-1]]
        b.add(f"hook{s}", cutout(at, O, 0.004, 0.012, 0.022), CREAM, "tail", fuse=False)
    # a few locks that break the outline down the side of the brush both cameras see at the edge
    P = []; s, C, g = CURLS[0]
    for a, x, l in ((48, 0.8, 0.05), (92, 0.85, 0.056), (136, 0.85, 0.054), (176, 0.9, 0.05)):
        p = math.radians(a); d = unit(x * s, -math.cos(p), math.sin(p)); q = tree.find_nearest(Vector(C + d * 0.17 * g)); P.append((np.array(q[0]), np.array(q[1]), (0.4 * s, math.sin(p), math.cos(p)), l))
    tips(b, "tailfur", P, COAT, "tail", w=0.026, off=0.3)


BC, BA = np.array([0.09, 0.19, 0.468]), unit(0.1, -0.3, 1)


def add_basket(b):
    x = unit(*np.cross((0, 1.0, 0), BA)); y = np.cross(BA, x); m, n = 44, 24; a = np.linspace(0, 2 * math.pi, m, endpoint=False); foot = np.array([0.055, 0.235, 0.205])
    R, K = [], []
    for t in np.linspace(0, 1, n):
        r = np.interp(t, [0, 0.12, 0.4, 0.75, 1], [0.03, 0.055, 0.086, 0.106, 0.114]); c = foot + (BC - foot) * t
        f = np.sin(24 * t + 2.4 * np.sin(2 * a + 0.8) + 1.7 * np.sin(3 * a + 5 * t)) * (0.55 + 0.45 * np.sin(4 * a + 9 * t)); g = r * (1 + 0.045 * f)
        R.append(c + (np.cos(a) * g)[:, None] * x + (np.sin(a) * g * 0.94)[:, None] * y); K.append(0.5 + 0.24 * f + 0.25 * (t - 0.5))
    V, F = ex.solid(np.array(R)); C = ramp(np.clip(np.append(np.ravel(K), [0, 0.2]), 0, 1), [(0, BASKET[0]), (0.55, BASKET[1]), (1, BASKET[2])])
    b.add("basket", (V, F), None, "tail", tint=C, fuse=False)
    b.add("rim", loop([BC + x * math.cos(q) * 0.116 + y * math.sin(q) * 0.109 + BA * 0.004 * math.sin(3 * q) for q in np.linspace(0, 2 * math.pi, 16, endpoint=False)], [0.0165, 0.0185] * 8, seg=10, per=3), BASKET[2], "tail", fuse=False)
    b.add("heap", ell(BC, (0.1, 0.095, 0.05), rot=(17, 6, 0), sub=3), BERRY[0], "tail", fuse=False, surface="skin")
    rs = np.random.RandomState(7); k = 0
    for d in spread(84):
        if d[2] < -0.02:
            continue
        r = 0.0225 * rs.uniform(0.9, 1.12); p = BC + x * d[0] * 0.094 + y * d[1] * 0.089 + BA * (0.008 + d[2] * 0.055) + rs.uniform(-0.004, 0.004, 3)
        V, F = ell(p, (r, r, r), sub=2); N = (V - p) / r; q = unit(*(BA + rs.uniform(-0.6, 0.6, 3)))
        C = ramp(N @ unit(0.3, -0.5, 0.8), [(-0.6, BERRY[0]), (0.25, BERRY[1]), (0.8, BERRY[1]), (0.97, BERRY[2])]); C[N @ q > 0.96] = srgb(BERRY[0]) * 0.6
        b.add(f"berry{k}", (V, F), None, "tail", tint=C, fuse=False, surface="skin"); k += 1


# ==== the arms ====================================================================================================================
AW = np.array([0.178, -0.21, 0.262])


def add_arms(b):
    b.add("upper", tube([(0.146, -0.03, 0.382), (0.196, -0.075, 0.33), (0.206, -0.14, 0.286), AW], [0.056, 0.062, 0.054, 0.045], seg=20), COAT, "arm{s}", mirror=True)
    b.add("palm", ell(AW + (-0.006, -0.02, -0.018), (0.042, 0.036, 0.04)), COAT, "arm{s}", mirror=True)
    for i, (x, y) in enumerate(((-0.034, -0.018), (-0.006, -0.032), (0.022, -0.026))):
        p = AW + (x, y, -0.044); b.add(f"finger{i}", ell(p, (0.0165, 0.0175, 0.022), sub=3), COAT, "arm{s}", mirror=True)
    b.paint(lambda P: 0.88 * smoothstep(-0.1, 0.12, noise(P, 0.8, 1.0) * 0.85 + (0.236 - P[:, 2]) / 0.06 + (-0.19 - P[:, 1]) / 0.12), SOIL, on=["upper", "palm", "finger"])


def add_claws(b):
    for i, (x, y) in enumerate(((-0.034, -0.018), (-0.006, -0.032), (0.022, -0.026))):
        claw(b, f"claw{i}", AW + (x, y - 0.006, -0.054), (-0.05 + x, -0.45, -1), (0, 0.8, -0.3), 0.078, 0.0155, "arm{s}")


ROUND = [(1.0, 0.0), (0.88, 0.56), (0.42, 0.86), (-0.25, 0.8), (-0.8, 0.44), (-1.0, -0.12), (-0.72, -0.72), (0, -1.0), (0.72, -0.72)]


def larderous(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_head(b); tree = b.skin(0.0085)
    add_soles(b); add_face(b, tree)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.045)
    ex.eyes_of(b, tree, (0.062, -0.15, 0.56), (0.42, -0.9, 0.12), (0.0245, 0.0245), ROUND,
               [(None, "#3A2A20", None), (so.oval(0.76, 0.76, (0.0, -0.1), n=20), IRIS, None), (so.oval(0.5, 0.5, (0.0, -0.08), n=16), "#1A1210", None), (so.oval(0.27, 0.27, (0.24, 0.26), n=12), "#FFFFFF", None)], INK,
               brow=(0.02, 0.55), line=0.3, fine=0.012, rim=1.1, lashes=([(-0.98, 0.42), (-0.55, 0.78), (0.05, 0.98), (0.62, 0.88), (1.12, 0.5)], 0.0072))
    add_tails(b); tails = b.skin(0.0095)
    add_hooks(b, tails); add_basket(b)
    b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.04, name="tails")
    add_arms(b); add_claws(b)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.03, name="arms")
    k.export(out)


if __name__ == "__main__":
    larderous(*args())
