# Dryadeon (No. 2470 of our own, grown from Leafeon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dryadeon.py -- <the export's Dryadeon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2470-Dryadeon.jpg): Leafeon grown into a grove: its fawn gone to
# sage, a mane of real leaves from the nape to the breast, deep green with here and there a yellow one, open at the throat;
# ears as long as its head with a leaf's green inside; three vines for a tail, each ending in a long torn leaf, with small
# pink and yellow flowers along them; feet that darken to moss with a leaflet at each heel, and twigs drawn on its brow.
# One of the family of the eight: its frame, its trunk and its eyes' make are naiadeon.py's. Borealeon takes from here
# (sibling("dryadeon")) painted (a thick sheet with a colour of its own at every point of both faces), ear and marks.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, on_ell, spline, tri, polygon, outward, sibling, args

n8 = sibling("naiadeon")
g_ = sibling("glacirune")
Bird, ramp, vane = g_.Bird, g_.ramp, g_.vane
petal = sibling("musadon").petal
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout

COAT, BACK, CREAM, MOSS, MOSS2 = "#BDBB8C", "#858C62", "#E9E6C4", "#69744D", "#535E42"
LEAVES = ("#48664E", "#5E8059", "#789766", "#92AD86", "#9DB07A", "#DFDB9C")
EARLEAF, EARIN, EARLOW, EARVEIN = "#587858", "#B4C4A0", "#9AB07F", "#7C996F"
VINE, FROND = "#6F7A48", ("#5A7B58", "#7C9A6A", "#99B485")
MARK, INK, NOSE = "#6B7149", "#17170F", "#3B3B38"
PINK, PINK2, YELLOW, YELLOW2 = "#EF8FAA", "#C9486C", "#F6D65C", "#D9902E"

F = n8.Frame(leg_x=0.056, fore_y=-0.098, hind_y=0.156, back=0.398, belly=0.206, girth=0.078, head=(0, -0.2, 0.535), size=0.94, stout=0.8, snout=(1.12, 0.84, 1.02))
CAM = unit(0.52, -0.85, 0.17)
EYE_D = (0.6, -0.79, 0.07)
CALM = [(-1.0, -0.42), (-0.62, 0.22), (-0.1, 0.64), (0.45, 0.72), (1.0, 0.5), (0.86, -0.02), (0.45, -0.55), (-0.1, -0.76), (-0.62, -0.72)]
CALM = [tuple(q) for q in spline([(*q, 0) for q in CALM], closed=True, n=40)[:, :2]]


# ==== what Borealeon takes too ================================================================================================
def painted(b, name, at, nu, nv, thick, front, back, bone, mirror=False, surface="skin"):
    """A thick sheet, at(u, v) its middle for u, v in 0..1, whose two faces are coloured point by point: front(u, v) and
    back(u, v) give N x 3 linear colours. front is the face that looks along du x dv."""
    V, Fc = sheet(at, nu, nv, thick)
    u, v = (x.ravel() for x in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"))
    b.add(name, outward((V, Fc)), None, bone, tint=np.clip(np.vstack([front(u, v), back(u, v)]), 0, 1), fuse=False, mirror=mirror, surface=surface)


def ear(b, line, wide, face, cup, front, back, bone="ear{s}", thick=0.011, nu=41, nv=49, name="ear"):
    """A tall cupped ear along line, wide its half width by share of its length, open toward face: front and back(across, -1
    inside to 1 outside; along, 0 to 1) are its colours."""
    L = spline(line, n=nv); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.array(face, float) - T * (T @ np.array(face, float))[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True); S = np.cross(N, T)
    S = S * np.sign(S[nv // 2, 0]); q = np.linspace(0, 1, nv); w = np.interp(q, *spline([(*x, 0) for x in wide], per=6)[:, :2].T)
    def at(u, v):
        i = np.rint(v * (nv - 1)).astype(int); a = np.sin((2 * u - 1) * math.pi / 2)
        return L[i] + S[i] * (a * w[i])[..., None] + N[i] * (cup * w[i] * (a * a - 0.5))[..., None]
    A = lambda u: np.sin((2 * u - 1) * math.pi / 2)
    f, g = (lambda u, v: front(A(u), v)), (lambda u, v: back(A(u), v))
    probe = np.cross(at(np.array([[1.0]]), np.array([[0.5]])) - at(np.array([[0.0]]), np.array([[0.5]])), at(np.array([[0.5]]), np.array([[0.6]])) - at(np.array([[0.5]]), np.array([[0.4]])))[0, 0]
    if probe @ N[nv // 2] < 0:
        f, g = g, f
    painted(b, name, at, nu, nv, thick, f, g, bone, mirror=True, surface="fur")


def seen(tree, c, d, up=(0, 0, 1.0)):
    """The built surface as it is seen along -d about a place c: u to the right of whoever looks, v up; for cutout."""
    c, d = np.array(c, float), unit(*d); x = unit(*np.cross(up, d)); y = np.cross(d, x)
    def at(u, v, lift):
        out = []
        for a, h, l in zip(np.ravel(u), np.ravel(v), np.ravel(lift)):
            q = tree.ray_cast(Vector(c + x * a + y * h + d * 0.3), Vector(-d)); out.append((np.array(q[0]) if q[0] is not None else c + x * a + y * h) + d * l)
        return np.array(out)
    return at


def stroke(pts, half):
    """The outline of a tapering line through (u, v) points: half its half width at the widest."""
    L = spline([(*p, 0) for p in pts], n=9)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([-T[:, 1], T[:, 0]], 1); w = half * np.interp(np.linspace(0, 1, 9), [0, 0.35, 0.7, 1], [0.35, 1, 0.8, 0.04])[:, None]
    return np.vstack([L + N * w, (L - N * w)[::-1]])


def toes(b, tree, f, ink):
    """The two lines between the toes of each foot, laid on the built paw."""
    for nm, bone, y in (("toe", "leg{s}", f.fore_y - 0.018), ("htoe", "hind{s}", f.hind_y + 0.002)):
        for i, a in enumerate((-15, 15)):
            x = f.leg_x + 0.006 + 0.0007 * a
            P = [np.array(tree.ray_cast(Vector((x, y - 0.09, z)), Vector((0, 1, 0)))[0]) for z in (0.034, 0.023, 0.011)]
            b.add(f"{nm}line{i}", outward(tube(P, [0.0018, 0.0028, 0.0028], seg=6, per=3)), ink, bone, fuse=False, mirror=True)


# ==== Dryadeon's own ==========================================================================================================
def add_coat(b):
    k = b.k
    legs = ["leg", "paw", "hind", "hpaw"]
    k.paint(lambda P: smoothstep(F.back - 0.05, F.back - 0.022, P[:, 2] + 0.008 * tri(P[:, 1] * 14)), BACK, on=["middle", "chest", "rump"])
    k.paint(lambda P: inside(P[:, 2] - F.belly - 0.05 + 0.008 * tri(P[:, 1] * 22), 0.005) * inside(np.abs(P[:, 0]) - 0.075, 0.01), CREAM, on=["middle"])
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.05, 0.006) * (P[:, 1] < F.fore_y - 0.0) * (P[:, 2] < F.H[2] - 0.05), CREAM, on=["neck", "chest"])
    top = lambda P: 0.128 + 0.016 * tri(np.arctan2(P[:, 1] - np.where(P[:, 1] > 0.03, F.hind_y + 0.03, F.fore_y), np.abs(P[:, 0]) - F.leg_x) / (2 * math.pi) * 5)
    k.paint(lambda P: inside(P[:, 2] - top(P), 0.004), MOSS, on=legs)
    k.paint(lambda P: 0.85 * smoothstep(0.1, 0.03, P[:, 2]), MOSS2, on=legs)


MC, MR = np.array([0, -0.118, 0.405]), np.array([0.12, 0.107, 0.135])


def add_mane(b):
    """The mane: a mass over neck, withers and breast, and rows of leaves laid on it from the hem up."""
    b.add("mane", ell(MC, MR, rot=(16, 0, 0)), LEAVES[0], "body")
    b.add("maneup", ell((0, -0.118, 0.525), (0.088, 0.08, 0.085)), LEAVES[0], "head")
    b.add("manefront", ell((0, -0.172, 0.35), (0.085, 0.055, 0.1)), LEAVES[0], "body")
    # the throat between its two sides, pale down to a point on the breast
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.055 * np.clip((P[:, 2] - 0.335) / 0.12, 0, 1), 0.0075) * (P[:, 1] < -0.13) * (P[:, 2] < 0.53), CREAM, on=["mane", "neck", "chest"])
    tree = b.skin(0.007)
    rs = np.random.RandomState(2470); n = 0
    # (height, the axis's place, leaves all round, length, width, how far they stand off, from what angle the throat is open)
    rows = ((0.29, -0.13, 17, 0.112, 0.05, 0.10, 0), (0.33, -0.125, 19, 0.11, 0.05, 0.14, 0), (0.368, -0.12, 20, 0.106, 0.05, 0.18, 9), (0.405, -0.115, 20, 0.104, 0.05, 0.2, 20),
            (0.44, -0.112, 19, 0.1, 0.049, 0.22, 30), (0.472, -0.112, 18, 0.096, 0.048, 0.24, 42), (0.502, -0.112, 16, 0.09, 0.046, 0.26, 56), (0.532, -0.115, 15, 0.086, 0.045, 0.28, 76), (0.562, -0.115, 13, 0.08, 0.043, 0.3, 92), (0.588, -0.108, 11, 0.075, 0.042, 0.32, 100), (0.606, -0.09, 8, 0.07, 0.04, 0.3, 118))
    for r, (z, y0, count, L, w, off, gap) in enumerate(rows):
        for i in range(count):
            a = 360.0 * (i + 0.5 * (r % 2) + rs.uniform(-0.16, 0.16)) / count; a = (a + 180) % 360 - 180
            roll, yel, tone, sway = rs.uniform(0.9, 1.16), rs.rand(), rs.uniform(0, 1), rs.uniform(-0.12, 0.12)
            if abs(a) < gap or (r < 1 and abs(a) > 112) or (r < 2 and abs(a) > 150):
                continue
            q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); h = z + rs.uniform(-0.007, 0.007)
            hit = tree.ray_cast(Vector(np.array([0, y0, h]) + d * 0.5), Vector(-d))
            if hit[0] is None:
                continue
            p, m = np.array(hit[0]), np.array(hit[1]); back = max(0.0, -math.cos(q))
            fall = unit(d[0] * 0.18, d[1] * 0.1 + 0.55 * back, -1.0); way = unit(*(fall - m * (fall @ m) + m * off - np.array([0, 0, 0.55]) * max(m[2], 0)))
            c = LEAVES[5] if yel < 0.13 and r > 0 else LEAVES[min(int(tone * 3.2 + r * 0.22), 4)]
            C = srgb(c); s = C * 0.62; e = np.clip(C * 1.16, 0, 1)
            hexed = lambda x: "#%02X%02X%02X" % tuple(int(round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))) for v in x)
            petal(b, f"leaf{n}", p + m * 0.002 - way * 0.012, way, m + np.array([0, 0, 0.25]), L * roll, w * (0.94 + 0.1 * roll), [(0, hexed(s)), (0.35, c), (1, hexed(e))], "head" if r > 6 else "body",
                  curl=0.12 + 0.1 * tone, thick=0.0085, shape=(0.3, 0.86, 1.0, 0.66, 0.03), sway=sway, m=6)
            n += 1


def add_face(b):
    k, f, s = b.k, F, F.size
    at = f.at
    # the pale lower face: muzzle and cheeks below a line that runs from the nose under the eye and out to the cheek
    def low(P):
        q = (P - f.H) / s
        line = np.interp(-q[:, 1], [-0.02, 0.03, 0.075, 0.12, 0.2], [-0.006, -0.02, -0.034, -0.036, -0.044])
        return inside(q[:, 2] - line, 0.004) * (q[:, 1] < 0.03)
    k.paint(low, CREAM, on=["muzzle", "cheek", "head"])
    k.add("nose", ell(at(0, -0.181, -0.018), (0.0165 * s, 0.0115 * s, 0.0125 * s), sub=3), NOSE, "head", fuse=False, surface="skin")
    n8.add_mouth(k, f, INK, wide=0.045, z=-0.053, smile=0.5)

    # points of fur at the cheeks
    for i, (z, d, L, c) in enumerate(((-0.026, (0.85, 0.5, -0.25), 0.062, CREAM), (-0.05, (0.7, 0.4, -0.65), 0.055, CREAM))):
        p = at(0.078, -0.02, z); d = unit(*d)
        k.add(f"cheekpt{i}", lick([p - d * 0.012, p + d * L * 0.4, p + d * L], [0.021, 0.0175, 0.0012], (0.6, -0.9, 0.1), 0.55), c, "head", fuse=False, mirror=True, surface="fur")
    # the ears
    E = [at(0.05, 0.004, 0.045), at(0.075, 0.008, 0.1), at(0.118, 0.014, 0.185), at(0.158, 0.018, 0.274)]
    b.add("earroot", ell(at(0.054, 0.008, 0.052), (0.036, 0.024, 0.03)), COAT, "ear{s}", mirror=True)
    wide = [(0, 0.026), (0.14, 0.037), (0.36, 0.0455), (0.6, 0.042), (0.8, 0.029), (0.92, 0.0155), (1, 0.0035)]
    lin = lambda c, n: np.tile(srgb(c), (n, 1))
    def back(a, t):
        edge = 0.56 + 0.07 * np.abs(tri(a * 1.4)) + 0.08 * np.abs(a)
        C = lin(COAT, len(a)); C[t > edge] = srgb(EARLEAF); return C
    def front(a, t):
        C = lin(EARIN, len(a)); low_ = t < 0.62 - 0.4 * np.abs(a) + 0.03 * tri(a * 3)
        C[low_] = srgb(EARLOW)
        vein = (np.abs(a) < 0.05 + 0.02 * (1 - t)) | (np.abs(tri((t - 0.24 * np.abs(a)) * 4.0)) > 0.74) & (np.abs(a) < 0.6)
        C[vein & (t > 0.1)] = srgb(EARVEIN)
        rim = np.abs(a) > np.interp(t, [0, 0.3, 0.8, 1], [0.7, 0.84, 0.76, 0.2])
        C[rim] = srgb(COAT); C[rim & (t > 0.42 + 0.1 * (a < 0))] = srgb(EARLEAF)
        return C
    ear(b, E, wide, (0.34, -1, 0.1), 0.34, front, back, thick=0.0105)
    for i, (d, L) in enumerate((((-0.5, 0.0, 1), 0.03), ((1.0, 0.1, 0.55), 0.04))):
        p = at(0.028 + 0.052 * i, -0.004, 0.074 - 0.026 * i); d = unit(*d)
        k.add(f"wisp{i}", lick([p - d * 0.008, p + d * L * 0.5, p + d * L], [0.0125, 0.0105, 0.0012], (0.3, -1, 0), 0.5), COAT, "ear{s}", fuse=False, mirror=True, surface="fur")


def add_marks(b, tree):
    """The twigs of its brow and the leaf behind each eye, laid on as thin pieces."""
    at = seen(tree, F.at(0, -0.08, 0.045), (0, -0.8, 0.6))
    S = [([(0.0, -0.036), (0.0, -0.01), (0.0, 0.034)], 0.0085), ([(0.002, -0.018), (0.013, -0.002), (0.013, 0.022)], 0.0052), ([(0.003, -0.026), (0.019, -0.014), (0.03, -0.012)], 0.0052),
         ([(0.022, 0.008), (0.031, 0.012), (0.036, 0.03)], 0.0056), ([(0.03, 0.024), (0.024, 0.034), (0.027, 0.048)], 0.0046), ([(0.031, -0.008), (0.041, 0.0), (0.054, 0.0)], 0.0064)]
    for i, (P, w) in enumerate(S):
        b.add(f"mark{i}", cutout(at, stroke(P, w), 0.0022, sunk=0.006, fine=0.012), MARK, "head", fuse=False, mirror=bool(i), surface="fur")
    at = seen(tree, F.at(0.09, -0.02, 0), (0.95, -0.3, 0.05))
    for i, (P, w) in enumerate((([(-0.016, -0.008), (0.004, -0.018), (0.032, -0.008)], 0.0062), ([(-0.006, -0.012), (0.012, -0.004), (0.026, 0.01)], 0.0048))):
        b.add(f"temple{i}", cutout(at, stroke(P, w), 0.0022, sunk=0.006, fine=0.012), MARK, "head", fuse=False, mirror=True, surface="fur")


def flower(b, name, c, n, r, kind, bone="tail"):
    """A small flower: five round petals and a heart."""
    n = unit(*n); x = unit(*np.cross((0, 0.2, 1), n)); y = np.cross(n, x); c = np.array(c, float)
    col, heart = (PINK, PINK2) if kind else (YELLOW, YELLOW2)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3; d = x * math.cos(a) + y * math.sin(a)
        petal(b, f"{name}p{i}", c, d + n * 0.12, n, r, r * 0.92, [(0, heart), (0.35, col), (1, col)], bone, curl=0.18, thick=0.007, shape=(0.4, 0.8, 1.0, 0.94, 0.4), m=5)
    b.add(name + "h", outward(ell(c + n * 0.004, (r * 0.3,) * 3, sub=2)), heart, bone, fuse=False)


TO = np.array([0, 0.185, 0.355]); TB = unit(0.62, 0.78, 0)


def tail_at(a, z, o=0.0):
    """A place in the tail's own upright plane: a back along it, z the height, o out of it toward the front camera."""
    return TO * (1, 1, 0) + TB * a + np.array([0, 0, z]) + np.cross(TB, (0, 0, 1.0)) * o


def frond(b, name, P, w, teeth, tone=1.0, face=CAM, one=0.0):
    """A long torn leaf: its edges cut into teeth that lie toward its tip, a rib down its middle."""
    n = 6 * teeth + 1; L = spline(P, n=n); t = np.linspace(0, 1, n)
    env = np.interp(t, [0, 0.12, 0.4, 0.65, 0.88, 1], [0.12, 0.55, 1, 0.86, 0.42, 0.01]) * w / 2
    saw = lambda ph: 0.66 + 0.34 * ((t * teeth + ph) % 1.0)
    (V, Fc), s, u, f = vane(L, env * saw(0.0), env * (saw(0.5) if one < 0.5 else 0.8), face, 0.0115)
    b.add(name, (V, Fc), None, "tail", tint=np.clip(ramp(s, [(0, FROND[0]), (0.45, FROND[1]), (1, FROND[2])]) * tone * np.where(u < -0.5, 0.78, 1.0)[:, None], 0, 1), fuse=False, surface="leaf")
    b.add(name + "rib", outward(tube(L[:-n // 5:4], np.linspace(0.0085, 0.0055, len(L[:-n // 5:4])), seg=6, per=1)), VINE, "tail", fuse=False, surface="leaf")


def add_tail(b):
    k = b.k
    k.add("tailroot", ell((0, 0.175, 0.362), (0.04, 0.045, 0.036)), COAT, "tail")
    V = [[(0.0, 0.362), (0.07, 0.31), (0.13, 0.225), (0.2, 0.165), (0.275, 0.165), (0.318, 0.215)],
         [(0.0, 0.35), (0.06, 0.28), (0.12, 0.19), (0.19, 0.135), (0.255, 0.135)],
         [(0.0, 0.37), (0.085, 0.33), (0.155, 0.255), (0.215, 0.205), (0.262, 0.215)]]
    for i, (Q, r, o) in enumerate(zip(V, (0.0155, 0.0145, 0.0135), (0.0, 0.016, -0.014))):
        P = [tail_at(a, z, o * min(j / 2, 1)) for j, (a, z) in enumerate(Q)]
        b.add(f"vine{i}", outward(tube(P, np.linspace(r * 1.25, r * 0.7, len(P)), seg=9, per=5)), (VINE, "#7E8A54", "#626D40")[i], "tail", fuse=False, surface="leaf")
    # the three long leaves at their ends
    frond(b, "frondA", [tail_at(0.305, 0.195), tail_at(0.335, 0.265), tail_at(0.325, 0.345), tail_at(0.29, 0.415), tail_at(0.235, 0.452)], 0.098, 5)
    frond(b, "frondB", [tail_at(0.225, 0.13, 0.016), tail_at(0.285, 0.112, 0.016), tail_at(0.345, 0.125, 0.016), tail_at(0.385, 0.165, 0.016)], 0.075, 4, tone=1.05)
    frond(b, "frondC", [tail_at(0.25, 0.205, -0.014), tail_at(0.268, 0.265, -0.014), tail_at(0.25, 0.33, -0.014), tail_at(0.205, 0.372, -0.014)], 0.062, 4, tone=0.88)
    # leaves that hang from the vines, and lie at their root
    for i, (a, z, d, L, w, o) in enumerate(((0.06, 0.29, (0.05, -1), 0.13, 0.036, 0.022), (0.1, 0.245, (0.25, -1), 0.125, 0.036, 0.02), (0.03, 0.33, (0.1, -1), 0.12, 0.034, 0.02), (0.15, 0.255, (0.75, 0.9), 0.06, 0.028, 0.0), (0.09, 0.325, (0.9, 0.5), 0.07, 0.03, 0.0), (0.05, 0.352, (1, 0.45), 0.065, 0.03, 0.0), (0.21, 0.15, (0.4, -1), 0.05, 0.03, 0.01))):
        p = tail_at(a, z, o); q = tail_at(a + d[0], z + d[1], o) - p
        petal(b, f"hang{i}", p, q, CAM, L, w, [(0, FROND[0]), (0.5, FROND[1]), (1, FROND[2])], "tail", curl=0.12, shape=(0.3, 0.9, 1.0, 0.62, 0.03), sway=0.08)
    for i, (a, z, o, kind, r) in enumerate(((0.165, 0.262, 0.012, 1, 0.021), (0.12, 0.292, 0.012, 0, 0.018), (0.262, 0.185, 0.026, 0, 0.022), (0.305, 0.2, 0.026, 1, 0.021), (0.338, 0.3, 0.018, 1, 0.017), (0.2, 0.158, 0.034, 1, 0.017), (0.25, 0.135, 0.036, 0, 0.018), (0.29, 0.122, 0.034, 1, 0.017), (0.325, 0.232, 0.03, 0, 0.015))):
        flower(b, f"bloom{i}", tail_at(a, z, o), CAM, r, kind)

    # and two that show from behind
    for i, (a, z, kind, r) in enumerate(((0.3, 0.2, 1, 0.02), (0.245, 0.17, 0, 0.02), (0.17, 0.25, 1, 0.018))):
        flower(b, f"bloomb{i}", tail_at(a, z, -0.03), -CAM, r, kind)


def add_leaflets(b, tree):
    """The leaflets that grow at its heels and knees."""
    toes(b, tree, F, "#343B28")
    for i, (bone, x, y, z, d, L) in enumerate((("leg{s}", 0.082, -0.09, 0.075, (0.5, 0.35, 1), 0.05), ("leg{s}", 0.082, -0.08, 0.062, (0.9, 0.5, 0.5), 0.035), ("hind{s}", 0.082, 0.205, 0.08, (0.45, 0.5, 1), 0.052), ("hind{s}", 0.07, 0.22, 0.125, (0.1, 0.55, 1), 0.045), ("leg{s}", 0.084, -0.115, 0.155, (0.18, 0.05, -1), 0.05), ("hind{s}", 0.09, 0.17, 0.165, (0.12, 0.35, -1), 0.05))):
        c = LEAVES[2] if i < 4 else MOSS
        petal(b, f"sprig{i}", (x - 0.006, y, z), d, (0.9, -0.5, 0.2), L, 0.022, [(0, LEAVES[1] if i < 4 else MOSS), (1, c)], bone, curl=0.16, mirror=True, thick=0.009)


def look(u, v):
    """A dark brown-grey eye: a paler ring low in it, a round pupil, one glint."""
    C = np.tile(srgb("#4A4A40"), (len(u), 1))
    C[v < -0.2 + 0.2 * u * u] = srgb("#7A7A62")
    C[np.hypot(u / 0.98, (v + 0.02) / 0.92) > 0.88] = srgb("#26261E")
    C[np.hypot((u - 0.0) / 0.42, (v - 0.05) / 0.58) < 1] = srgb("#10100C")
    C[np.hypot((u + 0.24) / 0.2, (v - 0.34) / 0.23) < 1] = (1, 1, 1)
    return C


def dryadeon(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    n8.add_trunk(k, F, COAT)
    n8.add_paws(k, F, MOSS2, "#2E3226", claws=False)
    n8.add_head(k, F, COAT)
    add_coat(b)
    face = b.skin(0.0068)
    add_marks(b, face)
    add_mane(b)
    add_face(b)
    add_tail(b)
    add_leaflets(b, face)
    b.build(voxel=0.0068, smooth=4, band=0.006, wband=0.04)
    def pale(state):
        """A pale line over and round each open eye."""
        if state in ("Open", "Fierce"):
            k.decal(on_ell(F.H, F.HR, EYE_D)[0] + np.array((0.002, 0, 0.002)), unit(*EYE_D), (0.045 * F.size, 0.037 * F.size), CREAM, eps=0.0022, rings=10, segs=60, mirror=True, mirror_outline=True, outline=polygon(CALM))
    n8.family_eyes(k, F, look, COAT, INK, half=(0.031, 0.0262), d=EYE_D, outline=CALM, rimwide=1.2, line=0.15, also=pale)
    k.export(out)


if __name__ == "__main__":
    dryadeon(*args())
