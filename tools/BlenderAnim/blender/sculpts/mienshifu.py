# Mienshifu (No. 2620 of our own, grown from Mienshao) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mienshifu.py -- <the export's Mienshifu.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2620-Mienshifu.jpg) and its three-view sheet: Mienshao grown old and
# upright, a master: cream before and violet behind, a small calm face with round ears, brows and a moustache that trail
# away in long hairs, and the new thing, a white beard that falls from its cheeks to its belt; its whips of fur are now
# wide hanging sleeves, lined and hemmed in violet, with a fringe to the knee; a red and black sash with a knotted cord
# and two tassels; a long tail that sweeps out to +X and up.
# The sleeves are a mesh of their own, so that raised arms drag no skin off the trunk; the beard passes from the head's
# bone to the body's along its length (share).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, loop, srgb, inside, smoothstep, unit, spline, on_ell, tri, outward, sibling, args

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
lick = sibling("kirinine").lick
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
painted = sibling("dryadeon").painted
th = sibling("throjutsu"); girdle, sash = th.girdle, th.sash
zo = sibling("zoromirage")

CREAM, CREAM2, VIOLET, VIOLET2, LINING = "#F1EACD", "#D9CBB4", "#66486E", "#543A5C", "#3E2747"
WHITE, SILVER, ASH, FRINGE, FRINGE2 = "#F4F3F0", "#DAD5DC", "#A9A0B2", "#C2B09F", "#A39184"
RED, BLACK, CORD, GOLD = "#8A3038", "#3A2F48", "#5A4170", "#E0B850"
INK, NOSE, EAR, IRIS = "#241428", "#5F445D", "#8E6478", "#57406A"
zo.MANEDARK, zo.MANE, zo.MANELIT = ASH, "#E9E6EA", "#FBFAF8"

H, HR = np.array([0, -0.022, 0.676]), np.array([0.061, 0.062, 0.055])


# ==== the body =============================================================================================================
def add_body(b):
    b.add("chest", ell((0, 0.004, 0.505), (0.062, 0.05, 0.062)), CREAM, "body")
    b.add("yoke", ell((0, 0.008, 0.535), (0.07, 0.044, 0.034)), CREAM, "body")
    b.add("waist", tube([(0, 0.004, 0.47), (0, 0.004, 0.41), (0, 0.006, 0.35), (0, 0.01, 0.3)], [0.054, 0.051, 0.055, 0.062], seg=24), CREAM, "body")
    b.add("hips", ell((0, 0.012, 0.275), (0.073, 0.063, 0.062)), CREAM, "body")
    b.add("neck", tube([(0, 0.01, 0.53), (0, 0.008, 0.6), (0, 0.0, 0.67)], [0.051, 0.049, 0.05], seg=20), CREAM, "head")
    b.add("skull", ell(H, HR), CREAM, "head")
    b.add("nape", ell((0, 0.012, 0.66), (0.053, 0.05, 0.058)), CREAM, "head")
    b.add("cheek", ell(H + (0.03, -0.024, -0.02), (0.034, 0.04, 0.031)), CREAM, "head", mirror=True)
    b.add("muzzle", tube([H + (0, -0.03, -0.012), H + (0, -0.07, -0.016), H + (0, -0.098, -0.017)], [0.036, 0.0265, 0.0165]), CREAM, "head")
    b.add("ear", ell(H + (0.049, 0.014, 0.048), (0.027, 0.0165, 0.029), rot=(8, 22, 14)), CREAM, "head", mirror=True)
    # bent legs, set wide
    b.add("thigh", tube([(0.043, 0.012, 0.27), (0.066, -0.006, 0.21), (0.079, -0.026, 0.158)], [0.058, 0.053, 0.037]), CREAM, "leg{s}", mirror=True)
    b.add("shin", tube([(0.079, -0.026, 0.158), (0.084, 0.002, 0.108), (0.088, 0.027, 0.064)], [0.036, 0.029, 0.0215]), CREAM, "leg{s}", mirror=True)
    b.add("meta", tube([(0.088, 0.026, 0.064), (0.09, 0.004, 0.038), (0.092, -0.024, 0.021)], [0.0215, 0.021, 0.02]), CREAM, "leg{s}", mirror=True)
    b.add("foot", ell((0.093, -0.042, 0.0165), (0.029, 0.037, 0.0165)), CREAM, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.017, 0.0, 0.017)):
        b.add(f"toe{i}", ell((0.093 + dx, -0.073 + abs(dx) * 0.4, 0.013), (0.0098, 0.015, 0.012)), CREAM, "leg{s}", mirror=True)
        b.add(f"nail{i}", outward(ell((0.093 + dx, -0.088 + abs(dx) * 0.4, 0.0115), (0.006, 0.0085, 0.0062), sub=2)), VIOLET2, "leg{s}", fuse=False, mirror=True, surface="shell")
    # violet behind: down the head, the back, the flanks and the outer legs, its edge in ragged points
    saw = lambda z, k=30.0: 0.0065 * tri(z * k)
    def back(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        e = np.interp(z, [0.2, 0.26, 0.31, 0.36, 0.44, 0.5, 0.54, 0.58, 0.64, 0.7, 0.722], [-0.002, -0.004, -0.006, -0.006, -0.004, -0.004, 0.0, 0.006, 0.012, 0.012, -0.03])
        return inside(e + saw(z) - y, 0.0035) * (z > 0.2)
    b.paint(back, VIOLET, on=["chest", "yoke", "waist", "hips", "neck", "nape", "skull", "thigh"])
    panel = lambda z: np.interp(z, [0.1, 0.118, 0.14, 0.165, 0.2, 0.235, 0.27, 0.31, 0.36], [0.0, 0.052, 0.068, 0.07, 0.062, 0.053, 0.05, 0.052, 0.08])
    b.paint(lambda P: inside(panel(P[:, 2]) + 0.8 * saw(P[:, 2], 24) - np.abs(P[:, 0]), 0.0035) * (P[:, 2] > 0.036) * inside(P[:, 2] - 0.34, 0.01), VIOLET, on=["thigh", "hips", "shin", "meta", "waist"])
    b.paint(lambda P: inside(0.012 - P[:, 1], 0.004) * (P[:, 2] > 0.1) * inside(P[:, 2] - 0.3, 0.01), VIOLET, on=["thigh", "hips", "shin"])
    # the crown's patch, two points over the brow
    b.paint(lambda P: inside((0.7125 + 0.01 * np.cos(np.abs(P[:, 0]) * 190)) - P[:, 2] + 0.08 * np.clip(P[:, 1] + 0.05, -0.05, 0.05), 0.003) * inside(np.abs(P[:, 0]) - 0.037 - 0.5 * np.clip(P[:, 1] + 0.01, 0, 0.04), 0.003), VIOLET, on=["skull", "nape"])
    ec = H + (0.052, -0.002, 0.05)
    b.paint(lambda P: inside(np.hypot((np.abs(P[:, 0]) - ec[0]) / 0.0165, (P[:, 2] - ec[2]) / 0.019) - 1, 0.14) * inside(P[:, 1] - (H[1] + 0.008), 0.003), EAR, on=["ear"])
    b.paint(lambda P: 0.45 * smoothstep(0.03, 0.0, np.abs(P[:, 2] - 0.262) + 0.4 * np.abs(P[:, 0])) * inside(P[:, 1] + 0.02, 0.01), CREAM2, on=["hips"])


def add_face(b):
    # nose and a quiet mouth
    b.add("nose", outward(ell(H + (0, -0.114, -0.0105), (0.0135, 0.0095, 0.0105), sub=3, deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, "head", fuse=False, surface="shell")
    # a moustache and brows, thick at the root and drawn out in long hairs
    def hair(name, P, r):
        V, F = lick([H + np.array(p) for p in P], [r * g for g in (0.55, 1, 0.92, 0.78, 0.6, 0.1)], (0.4, -0.9, 0.1), 0.75)
        d = np.linalg.norm(V - (H + np.array(P[0])), axis=1); d /= d.max()
        b.add(name, (V, F), None, "head", tint=ramp(d, [(0, CREAM2), (0.25, WHITE), (1, SILVER)]), fuse=False, mirror=True, surface="hair")
    hair("moustache", [(0.013, -0.092, -0.023), (0.036, -0.1, -0.028), (0.055, -0.098, -0.058), (0.056, -0.092, -0.1), (0.049, -0.094, -0.14), (0.055, -0.092, -0.172)], 0.0088)
    hair("brow", [(0.014, -0.062, 0.029), (0.031, -0.06, 0.0385), (0.055, -0.041, 0.034), (0.077, -0.018, 0.014), (0.1, -0.002, -0.006), (0.126, 0.008, -0.006)], 0.0082)


def add_beard(b):
    """The beard: one broad fall of white strands, wound a little on itself at its end, and thinner locks from the cheeks."""
    L = [(0, -0.066, 0.655), (0.0, -0.078, 0.61), (-0.004, -0.083, 0.55), (0.004, -0.081, 0.49), (0.014, -0.08, 0.44), (0.004, -0.083, 0.4), (0.012, -0.083, 0.365)]
    zo.rope(b, "beard", L, [0.03, 0.05, 0.056, 0.05, 0.036, 0.021, 0.001], "head", red=(3, 4), f=0.46, ridges=9, twist=0.22, seed=0.6)
    for s in (1, -1):
        for i, (P, w) in enumerate((([(0.043, -0.05, 0.655), (0.054, -0.054, 0.605), (0.056, -0.055, 0.545), (0.047, -0.062, 0.49), (0.053, -0.062, 0.445)], [0.012, 0.021, 0.022, 0.014, 0.001]),
                                    ([(0.052, -0.034, 0.655), (0.061, -0.034, 0.61), (0.066, -0.036, 0.56), (0.064, -0.043, 0.515), (0.074, -0.046, 0.488)], [0.01, 0.016, 0.016, 0.01, 0.001]),
                                    ([(0.028, -0.066, 0.645), (0.036, -0.082, 0.59), (0.037, -0.088, 0.52), (0.029, -0.089, 0.465), (0.037, -0.09, 0.42)], [0.012, 0.02, 0.021, 0.013, 0.001]))):
            zo.rope(b, f"beardside{s}{i}", [(x * s, y, z) for x, y, z in P], w, "head", red=(3, 4), f=0.55, ridges=4, twist=0.3, seed=i + s)


# ==== the sleeves ==========================================================================================================
ARM = [(0.05, 0.004, 0.532), (0.098, 0.014, 0.506), (0.14, 0.022, 0.468), (0.153, -0.024, 0.446), (0.153, -0.094, 0.434)]


def add_arms(b):
    """Each arm in its sleeve: a bag that hangs from the arm, open before it where the hand comes out."""
    A = np.array(ARM)
    b.add("delt", ell((0.06, 0.008, 0.523), (0.036, 0.036, 0.034)), CREAM, "arm{s}", mirror=True)
    b.add("upper", tube(A[:3], [0.034, 0.035, 0.036]), CREAM, "arm{s}", mirror=True)
    b.add("fore", tube(A[2:], [0.034, 0.026, 0.018]), CREAM, "arm{s}", mirror=True)
    b.add("palm", ell((0.153, -0.114, 0.429), (0.0205, 0.024, 0.0135)), CREAM, "arm{s}", mirror=True)
    for i, (dx, dz) in enumerate(((-0.013, 0.0), (0.0, 0.002), (0.013, 0.0))):
        b.add(f"fin{i}", tube([(0.153 + dx, -0.13, 0.428 + dz), (0.153 + dx * 1.3, -0.148, 0.421 + dz), (0.153 + dx * 1.35, -0.157, 0.408 + dz)], [0.0088, 0.0083, 0.0066]), CREAM, "arm{s}", mirror=True)
    b.add("thumb", tube([(0.137, -0.107, 0.426), (0.122, -0.122, 0.42), (0.118, -0.132, 0.411)], [0.0088, 0.008, 0.0065]), CREAM, "arm{s}", mirror=True)
    b.paint(lambda P: inside(0.514 + 0.006 * tri(P[:, 0] * 45) - 0.25 * np.clip(np.abs(P[:, 0]) - 0.05, 0, 0.1) - P[:, 2] + 0.0, 0.004) * inside(np.abs(P[:, 0]) - 0.105 + 0.006 * tri(P[:, 1] * 40), 0.004), VIOLET)
    T = spline(A[1:], n=60)
    def at(u, v):
        S = u.shape; P = np.zeros((*S, 3)); q = 0.02 + 0.98 * u
        a = 2 * math.pi * v                                       # 0 at the top, round by the outer side
        for i in np.ndindex(S):
            t = q[i]; j = min(int(t * 59), 58); g = t * 59 - j; c = T[j] * (1 - g) + T[j + 1] * g; d = T[j + 1] - T[j]
            o = unit(*np.cross((0, 0, 1.0), d))
            drop = np.interp(t, [0, 0.2, 0.45, 0.7, 0.88, 1], [0.016, 0.066, 0.125, 0.162, 0.18, 0.182]); w = np.interp(t, [0, 0.1, 0.3, 0.6, 1], [0.02, 0.037, 0.043, 0.045, 0.049]); up = np.interp(t, [0, 0.1, 0.5, 1], [0.02, 0.035, 0.034, 0.027])
            k = (1 - math.cos(a[i])) / 2                            # 0 top, 1 bottom
            z = up - (up + drop) * k ** 1.12; side = math.sin(a[i]) * w * (1 - 0.72 * k ** 1.6)
            back = np.interp(t, [0, 0.45, 1], [0.0, 0.012, 0.0]) * k
            P[i] = c + o * side + np.array([0.012 * k, back, z])
        return P
    cr, c2, vi, ln = (srgb(c) for c in (CREAM, CREAM2, VIOLET, LINING))
    k_ = lambda v: (1 - np.cos(2 * np.pi * v)) / 2
    def out_(u, v):
        m = smoothstep(0.55, 1.0, k_(v))[:, None] * 0.55 * (0.5 + 0.5 * np.sin(v * 95))[:, None]; C = cr * (1 - m) + c2 * m
        C[u > 0.855 + 0.02 * tri(v * 13)] = vi; return C
    painted(b, "sleeve", at, 26, 45, 0.0085, out_, lambda u, v: np.where((u > 0.9)[:, None], vi * 0.9, ln), "arm{s}", mirror=True, surface="fur")
    # locks of fur along the sleeve's hind edge, and the fringe
    e = lambda t: at(np.array([[t]]), np.array([[0.5]]))[0, 0]
    for i, (t, l) in enumerate(((0.13, 0.05), (0.25, 0.052), (0.36, 0.05))):
        p = e(t); V, F = lick([p + (0, -0.012, 0.03), p + (0.004, 0.004, 0.006), p + (0.008, 0.012, -l * 0.5), p + (0.008, 0.02, -l)], [0.016, 0.018, 0.012, 0.001], (1, 0.2, 0), 0.55)
        b.add(f"sl{i}", (V, F), CREAM, "arm{s}", fuse=False, mirror=True)
    for i, (t, l, x) in enumerate(((0.42, 0.125, 0.004), (0.52, 0.15, -0.006), (0.61, 0.152, 0.007), (0.7, 0.172, -0.005), (0.79, 0.165, 0.006), (0.88, 0.184, -0.004), (0.965, 0.165, 0.004))):
        p = e(t) + (x, 0, 0.012); w = 0.0135; wob = 0.006 * math.sin(i * 2.1)
        V, F = lick([p, p + (0.003, wob, -l * 0.3), p + (0.006, -wob, -l * 0.62), p + (0.005, wob, -l * 0.9), p + (0.003, wob * 1.5, -l)], [w * 0.8, w, w * 0.95, w * 0.8, w * 0.25], (1, 0.0, 0), 0.62)
        b.add(f"fringe{i}", (V, F), None, "arm{s}", tint=ramp((p[2] - V[:, 2]) / l, [(0, FRINGE2), (0.25, FRINGE), (0.8, FRINGE), (1, FRINGE2)]), fuse=False, mirror=True, surface="hair")


# ==== the sash =============================================================================================================
def tassel(b, name, p, L):
    p = np.array(p, float); d = np.array([0, 0, -1.0])
    b.add(name + "bead", outward(lathe(p, d, [(0, 0), (0.0075, 0.001), (0.0085, 0.005), (0.0075, 0.009), (0, 0.01)], seg=12)), GOLD, "body", fuse=False, surface="metal")
    b.add(name + "ball", outward(ell(p + d * 0.0185, (0.0115, 0.0115, 0.0105), sub=2)), CORD, "body", fuse=False, surface="cloth")
    b.add(name + "ring", outward(lathe(p + d * 0.027, d, [(0, 0), (0.0095, 0), (0.0095, 0.006), (0, 0.006)], seg=12)), GOLD, "body", fuse=False, surface="metal")
    n = 14; a = np.arange(n) / n * 2 * math.pi; V, F = lathe(p + d * 0.032, d, [(0, 0), (0.0085, 0), (0.0135, L * 0.35), (0.0125, L * 0.7), (0.0145, L), (0, L * 0.9)], seg=n)
    b.add(name + "tail", outward((V, F)), None, "body", tint=np.where((np.rint(np.arctan2(V[:, 1] - p[1], V[:, 0] - p[0]) / (2 * math.pi) * n).astype(int) % 2 == 0)[:, None], srgb(CORD), srgb(BLACK)), fuse=False, surface="cloth")


def add_sash(b, tree):
    c = (0, 0.004)
    girdle(b, "wrap", tree, c, 0.402, 0.05, RED, RED, lift=0.0075)
    girdle(b, "wraptop", tree, c, 0.43, 0.027, BLACK, BLACK, lift=0.012, slope=-0.004)
    girdle(b, "wraplow", tree, c, 0.373, 0.028, BLACK, BLACK, lift=0.0125, slope=0.006)
    K = np.array([0.03, -0.066, 0.404])
    for j, (z, sl) in enumerate(((0.41, 0.022), (0.399, -0.012))):
        P = []
        for a in np.linspace(0, 2 * math.pi, 28, endpoint=False):
            d = np.array([math.sin(a), -math.cos(a), 0]); P.append(np.array([0, 0.004, z + sl * 0.5 * math.cos(a) * (1 if j == 0 else 1)]) + d * (np.hypot(0.0665 * math.sin(a), 0.066 * math.cos(a))))
        b.add(f"cord{j}", loop(P, 0.0062, seg=8, per=2), CORD, "body", fuse=False, surface="cloth")
    b.add("knot", outward(ell(K, (0.0145, 0.011, 0.0125), sub=3)), CORD, "body", fuse=False, surface="cloth")
    for i, s in enumerate((1, -1)):
        b.add(f"loop{i}", loop([K + np.array(q) * (s, 1, 1) for q in ((0.002, -0.004, 0.0), (0.024, -0.007, -0.003), (0.033, -0.008, -0.028), (0.022, -0.01, -0.042), (0.012, -0.009, -0.026))], 0.0052, seg=8, per=5), CORD, "body", fuse=False, surface="cloth")
    sash(b, "end", [K + (0.012, 0.004, -0.006), K + (0.02, 0.004, -0.05), K + (0.026, 0.0, -0.1), K + (0.031, -0.004, -0.135)], [0.03, 0.036, 0.042, 0.046], BLACK, RED, face=(0.35, -1, 0), thick=0.011, edge=0.12)
    for i, (x, z) in enumerate(((0.004, -0.092), (0.028, -0.125))):
        P = [K + (0, -0.006, 0), K + (x * 0.6, -0.015, z * 0.5), K + (x, -0.018, z)]
        b.add(f"hang{i}", outward(tube(P, [0.0048] * 3, seg=8, per=4)), CORD, "body", fuse=False, surface="cloth"); tassel(b, f"tassel{i}", P[-1] + (0, 0, 0.003), 0.036)


TAIL = [(0, 0.03, 0.265), (0.03, 0.085, 0.195), (0.085, 0.15, 0.127), (0.15, 0.205, 0.108), (0.205, 0.235, 0.15), (0.215, 0.24, 0.215), (0.205, 0.245, 0.275), (0.23, 0.26, 0.335)]


def add_tail(b):
    L = spline(TAIL, n=60); V, F = tube(L, np.interp(np.linspace(0, 1, 60), [0, 0.2, 0.5, 0.75, 0.9, 1], [0.034, 0.03, 0.0225, 0.0185, 0.0135, 0.001]), seg=20, per=1)
    j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); t = j / 59.0
    side = np.cross(np.array([0.55, 0.83, 0.0]), (0, 0, 1.0)); N = np.cross(side, T); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(-N[20, 2]); o = V - L[j]; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-6)
    m = (o * N[j]).sum(1) + 0.9 * (o @ side) * 0.55; m = smoothstep(0.42, 0.5, m + 0.06 * tri(t * 9)) * (t > 0.14) * (t < 0.78 + 0.03 * tri(m))
    b.add("tail", outward((V, F)), None, "tail", tint=srgb(VIOLET) * (1 - m[:, None]) + srgb(CREAM) * m[:, None], fuse=False)


def share(ob, sel, w):
    """The loose beard's points: w(P) of the head's bone, the rest the body's."""
    hd, bd = ob.vertex_groups["head"], ob.vertex_groups["body"]
    for i in sel:
        q = float(w(ob.data.vertices[i].co)); hd.add([i], q, "REPLACE"); bd.add([i], 1 - q, "REPLACE")


ALMOND = [(-1.05, -0.62), (-0.55, 0.05), (0.0, 0.42), (0.55, 0.56), (1.05, 0.5), (0.8, -0.12), (0.4, -0.52), (-0.1, -0.74), (-0.65, -0.76)]


def look(u, v):
    C = np.tile(srgb(IRIS), (len(u), 1)); r = np.hypot((u - 0.02) / 0.62, (v + 0.12) / 0.72)
    C[r > 1] = srgb("#EDE6EC"); C[np.hypot((u - 0.02) / 0.3, (v + 0.14) / 0.42) < 1] = srgb(INK)
    C[np.hypot((u - 0.24) / 0.17, (v - 0.16) / 0.2) < 1] = 1.0
    return C


def mienshifu(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); al = k.parts[:]; k.parts = [p for p in al if p["fuse"] and p["bone"] == "body"]; trunk = b.skin(0.0066); k.parts = al
    add_face(b); add_sash(b, trunk); add_tail(b)
    n0 = sum(len(p["V"]) for p in k.parts if not p["fuse"]); add_beard(b); n1 = sum(len(p["V"]) for p in k.parts if not p["fuse"])
    # the mouth's line, in every state
    head = b.skin(0.0066); from mathutils import Vector
    M = [np.array(head.find_nearest(Vector(H + np.array(p)))[0]) for p in ((-0.03, -0.07, -0.024), (-0.018, -0.09, -0.032), (-0.006, -0.106, -0.029), (0, -0.112, -0.0265), (0.006, -0.106, -0.029), (0.018, -0.09, -0.032), (0.03, -0.07, -0.024))]
    b.add("mouth", outward(tube(M, [0.0012, 0.0026, 0.0028, 0.0026, 0.0028, 0.0026, 0.0012], seg=7, per=4)), INK, "head", fuse=False)
    ob = b.build(voxel=0.0066, smooth=4, band=0.005, wband=0.04)
    at = len(k.surfaces[k.name][0]); share(ob, range(at + n0, at + n1), lambda p: smoothstep(0.44, 0.6, p[2]))
    n = unit(0.62, -0.76, 0.2); p = on_ell(H, HR, unit(0.6, -0.8, 0.22))[0]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0225, 0.0165), ALMOND, look, CREAM, INK, rimwide=1.26, shut=1.0, line=0.24, rings=20, segs=72))
    add_arms(b); b.build(voxel=0.0062, smooth=4, band=0.005, wband=0.04, name="arms")
    k.export(out)


if __name__ == "__main__":
    mienshifu(*args())
