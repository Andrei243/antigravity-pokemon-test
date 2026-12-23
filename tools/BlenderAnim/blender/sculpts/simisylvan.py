# Simisylvan (No. 2512 of our own, grown from Simisage) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/simisylvan.py -- <the export's Simisylvan.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2512-Simisylvan.jpg) and its three views: Simisage's crest of leaf
# grown into a crown of branches, its ruff into a mantle of leaves that covers the shoulders to a point before the belly;
# an old man of a monkey with a tan face in cream fur, stooped on bent dark green legs, sage arms to the ground in
# bracers of split bark, a tan belly; the tail a whole bough, back and up on its +X side, with leaves and small fruit.
# The frame of the three apes is here: simiscorch.py and simitorrent.py take it through sibling("simisylvan") with their
# own table of places: add_trunk, add_legs, add_arms (a mesh of its own), hand, and marks cut to lie on a limb.
# Measures are the drawing's (a thousand of its pixels to one), brought to the skeleton by SCALE.
# Joints: body (0, 0, 0.354), arm (0.064, -0.009, 0.347), tail (0, 0.052, 0.165), head (0, -0.009, 0.396),
# ear (0.084, -0.018, 0.529), leg (0.052, 0, 0.165).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, polygon, srgb, inside, unit, tri, on_ell, spline, frames, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
tress = sibling("omenblade").tress
petal = sibling("musadon").petal
ball = sibling("riolu").ball

GREEN, GREEN2, SAGE, SAGE2 = "#24513A", "#1B3E2D", "#7C9878", "#64806A"
CREAM, CREAM2, CREAM3, SKIN, SKIN2, SKINDK = "#EFE6BC", "#D9CB97", "#FBF6DC", "#B29474", "#C6A986", "#8C6F56"
BARK, BARK2, BARKDK, HAND = "#7A6245", "#94795A", "#4E3D2B", "#8E775C"
LEAF, LEAF2, LEAF3, LEAFDK = "#42772C", "#588F38", "#7BAE4C", "#28521F"
RED, ORANGE, INK, WHITE = "#C43A30", "#EC842C", "#1F1712", "#FFFFFF"
SCALE = 0.78
CAM = unit(0.52, -0.85, 0.12)

# ==== the apes' frame ==========================================================================================================
SYLVAN = dict(
    hips=((0, 0.032, 0.268), (0.092, 0.078, 0.072)), waist=[(0, 0.03, 0.28), (0, 0.022, 0.35), (0, 0.0, 0.43)], waist_r=[0.084, 0.076, 0.092],
    chest=((0, -0.006, 0.475), (0.13, 0.092, 0.098)), neck=[(0, -0.012, 0.53), (0, -0.045, 0.58), (0, -0.06, 0.62)], neck_r=[0.074, 0.062, 0.06],
    S=(0.142, 0.0, 0.492), E=(0.206, 0.02, 0.325), W=(0.222, -0.05, 0.158), arm_r=[0.054, 0.051, 0.044, 0.044, 0.034],
    hand=(0.05, -0.32, -1), hand_size=0.041,
    hip=(0.066, 0.02, 0.262), knee=(0.122, -0.062, 0.168), ankle=(0.13, 0.022, 0.062), leg_r=[0.074, 0.056, 0.046, 0.034], foot=0.046, yaw=20,
)


def add_trunk(b, P, col):
    b.add("hips", ell(*P["hips"]), col, "body")
    b.add("waist", tube(P["waist"], P["waist_r"], seg=24), col, "body")
    b.add("chest", ell(*P["chest"]), col, "body")
    b.add("neck", tube(P["neck"], P["neck_r"], seg=20), col, "head")


def add_legs(b, P, col, footcol, toes=True):
    """Bent legs set wide: a haunch, a thigh to the knee, a shin back to the ankle, a long foot with a thumb of a great toe."""
    h, n, a = (np.array(P[q], float) for q in ("hip", "knee", "ankle")); r = P["leg_r"]
    b.add("haunch", ball(h + (0, 0.004, 0.0), (r[0], r[0] * 1.08, r[0] * 1.05), (1, 0, 0), n - h), col, "leg{s}", mirror=True)
    b.add("thigh", tube([h, h * 0.45 + n * 0.55 + (0.004, -0.004, 0.006), n], [r[0] * 0.95, r[1] * 1.08, r[2] * 1.06], seg=18), col, "leg{s}", mirror=True)
    b.add("shin", tube([n, n * 0.5 + a * 0.5 + (0.0, 0.012, 0), a, a - (0, 0, 0.02)], [r[2] * 1.03, r[2] * 0.95, r[3], r[3]], seg=16), col, "leg{s}", mirror=True)
    q = math.radians(P["yaw"]); f = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); s = P["foot"]; c = np.array([a[0], a[1], 0])
    b.add("heel", ball(c + (0, 0, s * 0.62) + f * s * 0.1, (s * 0.72, s * 0.95, s * 0.6), e, (0, 0, 1)), footcol, "leg{s}", mirror=True)
    b.add("sole", ball(c + f * s * 1.25 + (0, 0, s * 0.5), (s * 0.88, s * 1.2, s * 0.48), e, (0, 0, 1)), footcol, "leg{s}", mirror=True)
    if not toes:
        return
    for i, (t, L, w) in enumerate(((-0.82, 1.05, 0.31), (-0.3, 1.25, 0.27), (0.16, 1.2, 0.26), (0.56, 1.05, 0.25), (0.88, 0.8, 0.23))):
        g = unit(*(f + e * t * 0.42)); p = c + f * s * 1.85 + e * t * s * 0.82 + (0, 0, s * 0.42)
        if i == 0:
            p -= f * s * 0.5; g = unit(*(f - e * 0.75))
        b.add(f"toe{i}", outward(tube([p, p + g * s * L * 0.55 + (0, 0, s * 0.06), p + g * s * L - (0, 0, s * 0.14)], [s * w, s * w * 0.98, s * w * 0.86], seg=10, per=3)), footcol, "leg{s}", fuse=False, mirror=True)


def hand(b, W, d, size, col, face=(-1, 0.25, 0), curl=0.5, nail=None, web=None):
    """A hanging hand: a palm from the wrist W along d, four thick fingers rolled toward face, a thumb set forward."""
    W, d = np.array(W, float), unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); x = np.cross(f, d)          # x: across the palm, to the front
    x = x if x[1] < 0 else -x
    c = W + d * size * 0.95
    b.add("palm", ball(c, (size * 0.95, size * 0.62, size * 1.1), x, d), col, "arm{s}", mirror=True)
    for i, (t, L) in enumerate(((-0.72, 1.35), (-0.24, 1.6), (0.24, 1.62), (0.7, 1.42))):
        p = c + x * t * size + d * size * 0.72; L *= size; g = unit(*(d + x * t * 0.16))
        b.add(f"digit{i}", outward(tube([p - g * size * 0.2, p + g * L * 0.45 - f * size * 0.04, p + g * L * 0.8 + f * L * curl * 0.28, p + g * L * 0.98 + f * L * curl * 0.8], np.array([0.29, 0.285, 0.265, 0.225]) * size, seg=10, per=3)), col, "arm{s}", fuse=False, mirror=True)
    p = c + x * size * 0.72 - d * size * 0.2
    b.add("thumb", outward(tube([p, p + x * size * 0.55 + d * size * 0.42, p + x * size * 0.5 + d * size * 1.12 + f * size * 0.15], np.array([0.33, 0.3, 0.235]) * size, seg=10, per=4)), col, "arm{s}", fuse=False, mirror=True)


def arm_line(P):
    S, E, W = (np.array(P[q], float) for q in "SEW")
    return [S, S * 0.5 + E * 0.5 + (0.008, 0.004, 0), E, E * 0.45 + W * 0.55 + (0.006, 0, 0), W]


def add_arms(b, P, col, handcol, **kw):
    """The arms, to be built as a mesh of their own after the eyes: nothing of them drags on the trunk's skin."""
    r = P["arm_r"]
    b.add("shoulder", ell(np.array(P["S"]) + (-0.008, 0, 0.0), (r[0] * 1.12, r[0] * 1.1, r[0] * 1.15)), col, "arm{s}", mirror=True)
    b.add("arm", tube(arm_line(P), r, seg=18), col, "arm{s}", mirror=True)
    hand(b, P["W"], P["hand"], P["hand_size"], handcol, **kw)


def round_limb(tree, A, B, out, reach=0.12):
    """Places round a limb from A to B: u the angle from out in degrees toward the front, v the share of its length."""
    A, B = np.array(A, float), np.array(B, float); d = unit(*(B - A)); o = np.array(out, float); o = unit(*(o - d * (o @ d))); x = np.cross(d, o); x = x if x[1] < 0 else -x
    def ray(u, v):
        q = o * math.cos(math.radians(u)) + x * math.sin(math.radians(u))
        return A + (B - A) * v + q * reach, -q
    return caster(tree, ray)


def front_of(tree, y, R, reach=0.2, x0=0.0):
    """Places on a head or a breast seen from ahead: u metres round an upright axis at y from its front, v the height."""
    def ray(u, v):
        q = np.array([math.sin(u / R), -math.cos(u / R), 0]); return np.array([x0, y, v]) + q * (R + reach), -q
    return caster(tree, ray)


def line(b, at, name, pts, w, colour, bone, lift=0.006, fine=0.012, mirror=False, n=14, **kw):
    """A drawn line, thick in its middle and pointed at its ends, lying on a surface."""
    L = spline([(u, v, 0) for u, v in pts], n=n)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
    g = w * (0.22 + 0.78 * np.sin(np.linspace(0, math.pi, n)) ** 0.6)
    b.add(name, cutout(at, list(L + N * g[:, None]) + list((L - N * g[:, None])[::-1]), lift, 0.011, fine), colour, bone, fuse=False, mirror=mirror, **kw)


def ragged(P, A, B, at, points, deep, side=1):
    """How far each place lies past a torn edge round a limb from A to B, at a share of it (over nought: past it)."""
    A, B = np.array(A, float), np.array(B, float); d = B - A; L = np.linalg.norm(d); d = d / L; Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]) * side
    q = Q - A; h = q @ d; e = unit(*np.cross(d, (0, 1.0, 0.1))); g = np.cross(d, e); a = np.arctan2(q @ e, q @ g)
    return h - L * at - deep * tri(a * points / (2 * math.pi))


# ==== wood =======================================================================================================================
def bough(b, name, pts, radii, bone, ribs=5, twist=1.6, deep=0.09, n=40, seg=20, tones=(BARKDK, BARK, BARK2), mirror=False, phase=0.0):
    """A limb of living wood: ribs that wind along it, dark in their valleys and pale on their backs."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); R = np.interp(t, np.linspace(0, 1, len(radii)), radii); T, A, B = frames(L)
    an = np.arange(seg) * 2 * math.pi / seg; V, H = [], []
    for i in range(n):
        w = np.sin(ribs * an + twist * 6 * t[i] + 0.5 * math.sin(9 * t[i] + phase) + phase) * 0.7 + np.sin((ribs + 3) * an - twist * 3 * t[i] + phase) * 0.3
        r = R[i] * (1 + deep * w + 0.035 * math.sin(23 * t[i] + phase)); V.append(L[i] + np.outer(np.cos(an) * r, A[i]) + np.outer(np.sin(an) * r, B[i])); H.append(w)
    V = np.vstack(V + [L[:1] - T[:1] * R[0] * 0.4, L[-1:] + T[-1:] * R[-1] * 0.7]); H = np.concatenate(H + [[0.0, 0.3]])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    b.add(name, outward((V, F)), None, bone, tint=ramp(H, [(-0.7, tones[0]), (-0.25, tones[1]), (0.35, tones[1]), (0.85, tones[2])]), fuse=False, mirror=mirror)
    return L, R, T, A, B


def splints(b, name, A, B, r0, r1, bone, count=8, seed=0, tones=(BARKDK, BARK, BARK2)):
    """A bracer of split bark: long shards side by side round a limb, their upper ends torn to points of all lengths."""
    A, B = np.array(A, float), np.array(B, float); d = unit(*(B - A)); L = np.linalg.norm(B - A); e = unit(*np.cross(d, (0, 1.0, 0.1))); g = np.cross(d, e); rs = np.random.RandomState(seed)
    for i in range(count):
        a = 2 * math.pi * (i + rs.uniform(-0.1, 0.1)) / count; o = e * math.cos(a) + g * math.sin(a); x = np.cross(d, o); hw = math.pi / count * rs.uniform(1.12, 1.42)
        up, low = rs.uniform(-0.26, 0.06) - 0.2 * (o @ unit(1, 0.4, 0) > 0.6), rs.uniform(-0.1, 0.06); lift = 0.005 * (i % 3) + rs.uniform(0.0, 0.003); mid = rs.uniform(0.3, 0.5); lean = rs.uniform(-0.12, 0.12)
        t = np.array([up, up * 0.5 + 0.06, mid, 0.86, 1.0 + low]); w = np.array([0.04, 0.6, 1.0, 1.0, rs.uniform(0.3, 0.75)]); V, C = [], []
        prof = ((-1, 0.0, 0), (-0.72, 0.0045, 1), (-0.36, 0.0055, 2), (-0.1, -0.001, 0), (0.2, 0.0065, 2), (0.66, 0.0045, 1), (1, 0.0, 0)); m_ = len(prof) + 2
        for q, h in zip(t, w):
            r = r0 + (r1 - r0) * np.clip(q, 0, 1) + lift + 0.014 * max(-q, 0) / 0.3; c = A + d * L * q; tw = lean * (0.5 - q)
            for f, k_, tone in prof:
                V.append(c + o * (r + k_) * math.cos(f * hw * h + tw) + x * (r + k_) * math.sin(f * hw * h + tw)); C.append(tone)
            for f in (0.8, -0.8):
                V.append(c + o * (r - 0.016) * math.cos(f * hw * h + tw) + x * (r - 0.016) * math.sin(f * hw * h + tw)); C.append(0)
        F = [[j * m_ + m, j * m_ + (m + 1) % m_, j * m_ + m_ + (m + 1) % m_, j * m_ + m_ + m] for j in range(4) for m in range(m_)] + [list(range(m_))[::-1], [4 * m_ + m for m in range(m_)]]
        T = np.array([srgb(tones[c]) for c in C]) * rs.uniform(0.86, 1.1)
        b.add(f"{name}{i}", outward((np.array(V), F)), None, bone, tint=np.clip(T, 0, 1), fuse=False, mirror=True)


# ==== Simisylvan's own ===========================================================================================================
H, HR = np.array([0, -0.085, 0.632]), np.array([0.096, 0.098, 0.098])


def add_head(b):
    b.add("head", ell(H, HR), CREAM, "head")
    b.add("jowl", ell(H + (0, -0.03, -0.045), (0.086, 0.076, 0.062)), CREAM, "head")
    b.add("brow", ell(H + (0, -0.06, 0.05), (0.066, 0.036, 0.02)), CREAM, "head")
    b.add("muzzle", ell(H + (0, -0.093, -0.048), (0.05, 0.046, 0.041)), SKIN2, "head")
    b.add("nose", tube([H + (0, -0.095, 0.012), H + (0, -0.12, -0.016), H + (0, -0.126, -0.026)], [0.014, 0.0165, 0.0185], seg=12), SKIN, "head")
    b.add("ear", ell((0.108, -0.05, 0.637), (0.0155, 0.033, 0.041), rot=(0, 8, -42)), SKIN, "ear{s}", mirror=True)


def add_face(b, tree):
    at = front_of(tree, H[1] + 0.01, 0.1); z = H[2]; st = dict(fuse=False)
    half = [(0.0, z + 0.024), (0.02, z + 0.038), (0.046, z + 0.043), (0.071, z + 0.032), (0.084, z + 0.006), (0.077, z - 0.028), (0.068, z - 0.054), (0.054, z - 0.082), (0.026, z - 0.095), (0.0, z - 0.097)]
    O = spline([(x, y, 0) for x, y in half], per=4)[:, :2].tolist()
    b.add("mask", cutout(at, O + [(-x, y) for x, y in O[-2:0:-1]], 0.0025, 0.01, 0.018), SKIN2, "head", **st)
    line(b, at, "mouth", [(-0.04, z - 0.056), (-0.022, z - 0.062), (0.0, z - 0.063), (0.022, z - 0.062), (0.04, z - 0.055)], 0.0036, INK, "head", 0.006)
    for s in (1, -1):
        b.add(f"nostril{s}", cutout(at, [(s * u, z + v) for u, v in ((0.004, -0.036), (0.011, -0.03), (0.0175, -0.034), (0.011, -0.0395))], 0.0065, 0.01, 0.01), INK, "head", **st)
        line(b, at, f"crease{s}", [(s * 0.03, z - 0.024), (s * 0.044, z - 0.04), (s * 0.055, z - 0.062)], 0.0026, SKINDK, "head", 0.0055)
        line(b, at, f"lidline{s}", [(s * 0.012, z + 0.022), (s * 0.03, z + 0.033), (s * 0.054, z + 0.035), (s * 0.072, z + 0.022)], 0.0034, SKINDK, "head", 0.0055)
        n = np.array([s * 0.74, -0.67, 0.0]); side = np.array([0.67 * s, 0.74, 0]); c = np.array([s * 0.11, -0.05, 0.637])
        ear = caster(tree, lambda u, v, n=unit(*n), side=unit(*side), c=c: (c + side * u + np.array([0, 0, v]) + n * 0.07, -n))
        b.add(f"earin{s}", cutout(ear, [(0.0175 * math.cos(t) + 0.004, 0.0245 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.003, 0.008, 0.014), SKINDK, "ear" + ("R" if s > 0 else "L"), **st)


def add_hair(b):
    """The cream fur: a beard and cheeks round the face, a brush back over the crown and down the nape."""
    n, tones = 0, (CREAM2, CREAM, CREAM3)
    for s in (1, -1):
        for a, z, L, d in ((62, 0.045, 0.07, (0.55, 0.5, 0.25)), (68, 0.016, 0.062, (0.7, 0.35, -0.25)), (64, -0.02, 0.07, (0.72, 0.15, -0.5)), (60, -0.052, 0.074, (0.55, 0.05, -0.8)), (50, -0.08, 0.07, (0.36, -0.05, -1)), (30, -0.098, 0.06, (0.16, -0.12, -1)), (10, -0.104, 0.062, (0.04, -0.16, -1)),
                          (88, -0.045, 0.075, (0.5, 0.4, -0.7)), (100, 0.0, 0.08, (0.4, 0.8, -0.45))):
            q = math.radians(a); p = H + np.array([s * 0.086 * math.sin(q), 0.01 - 0.09 * math.cos(q), z]); up = np.array([s * math.sin(q), -math.cos(q), 0.1])
            for m, (w, o, g) in enumerate(((0.034, 0.0, 1.0), (0.026, 0.011, 0.8))):          # a broad lock and a slim one over its edge
                e = np.array([0, 0, 1.0]) if abs(z) < 0.07 else np.array([s * 1.0, 0, 0])
                tress(b, f"cheek{n}", p - up * 0.02 + e * o, np.array(d) * (s, 1, 1) + up * (0.12 + 0.1 * m), L * g + 0.012, w, up, "head", tones=(CREAM, CREAM, CREAM3) if m else (CREAM2, CREAM, CREAM), bend=0.4, flick=0.02, thick=0.62); n += 1
    for r, (e, count, L) in enumerate(((66, 7, 0.085), (38, 9, 0.085), (8, 9, 0.085), (-22, 7, 0.08))):
        for i in range(count):
            a = math.radians(-105 + 210 * (i + 0.5) / count); c = math.cos(math.radians(e)); d = np.array([math.sin(a) * c, math.cos(a) * c, math.sin(math.radians(e))])
            p, nr = on_ell(H, HR, d); t = np.array([0, 0.5, -0.4]) + d * 0.25; t = t - nr * (t @ nr) + nr * 0.12 * np.linalg.norm(t)
            tress(b, f"crown{r}_{i}", p - nr * 0.004, t, L, 0.05, nr, "head", tones=tones, bend=0.8, flick=0.05, thick=0.45)


def add_crown(b):
    """Two great branches from the brow's corners, each parting four times, a pair of leaves at every end."""
    z = H[2]
    main = [(0.03, -0.115, z + 0.056), (0.074, -0.108, z + 0.098), (0.13, -0.092, z + 0.142), (0.166, -0.075, z + 0.2), (0.196, -0.065, z + 0.262), (0.186, -0.055, z + 0.312)]
    tines = [([(0.07, -0.108, z + 0.096), (0.07, -0.1, z + 0.158), (0.1, -0.092, z + 0.212), (0.098, -0.088, z + 0.262)], [0.02, 0.0185, 0.016, 0.011]),
             ([(0.125, -0.094, z + 0.136), (0.19, -0.085, z + 0.158), (0.236, -0.07, z + 0.2), (0.262, -0.062, z + 0.246)], [0.02, 0.018, 0.0155, 0.011]),
             ([(0.06, -0.11, z + 0.082), (0.125, -0.115, z + 0.086), (0.19, -0.108, z + 0.078), (0.236, -0.098, z + 0.102)], [0.02, 0.0185, 0.016, 0.011]),
             ([(0.034, -0.112, z + 0.062), (0.026, -0.106, z + 0.118), (0.042, -0.1, z + 0.16)], [0.017, 0.0145, 0.0105])]
    bough(b, "beam", main, [0.033, 0.029, 0.0255, 0.0215, 0.0175, 0.012], "head", ribs=4, n=26, seg=12, mirror=True)
    for i, (p, r) in enumerate(tines):
        bough(b, f"tine{i}", p, r, "head", ribs=3, n=14, seg=9, mirror=True, phase=i * 1.7)
    for i, P in enumerate([main] + [t[0] for t in tines]):
        e, d = np.array(P[-1]), unit(*(np.array(P[-1]) - np.array(P[-2])))
        for j, (lean, L) in enumerate(((0.45, 0.056), (-0.8, 0.048))):
            petal(b, f"bud{i}{j}", e - d * 0.006, d + np.array([lean, 0.1, 0.0]), CAM, L, 0.031, [(0, LEAF), (0.5, LEAF2), (1, LEAF3)], "head", curl=0.08, thick=0.01, mirror=True)
    for i, (P, t, lean) in enumerate(((main, 0.55, -0.9), (tines[1][0], 0.45, 0.4), (tines[2][0], 0.6, -0.2))):
        L = spline(P, n=21); petal(b, f"sprig{i}", L[int(t * 20)], (lean, 0.0, 0.9), CAM, 0.046, 0.028, [(0, LEAF), (0.5, LEAF2), (1, LEAF3)], "head", thick=0.01, mirror=True)


MZ = np.array([0.33, 0.4, 0.46, 0.51, 0.55, 0.58, 0.6])
MX = np.array([0.185, 0.212, 0.215, 0.195, 0.152, 0.108, 0.082]); MF = np.array([0.112, 0.132, 0.142, 0.14, 0.126, 0.104, 0.082]); MB = np.array([0.142, 0.155, 0.156, 0.142, 0.116, 0.086, 0.06])


def drape(a, z, lift=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.radians(a); ry = np.where(np.cos(q) > 0, np.interp(z, MZ, MF), np.interp(z, MZ, MB))
    r = ((np.abs(np.sin(q)) / np.interp(z, MZ, MX)) ** 2.2 + (np.abs(np.cos(q)) / ry) ** 2.2) ** (-1 / 2.2) + lift
    return np.stack([r * np.sin(q), 0.004 - r * np.cos(q), z], -1)


def hem(a):
    return np.interp(np.abs(a), [0, 14, 35, 65, 95, 125, 155, 180], [0.362, 0.385, 0.43, 0.462, 0.462, 0.435, 0.385, 0.362])


def add_mantle(b):
    """Leaves in seven rows over the shoulders like a thatch, broad and pale above, long and dark at the hem."""
    top = 0.595; A = np.linspace(-180, 180, 48, endpoint=False); rows = [(v, 0.0) for v in np.linspace(0, 1, 10)] + [(v, -0.025) for v in np.linspace(1, 0, 5)]; m = len(rows)
    V = np.array([drape(a, top + (hem(a) + 0.012 - top) * v, l) for a in A for v, l in rows]); F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % 48) * m + (j + 1) % m, ((i + 1) % 48) * m + j] for i in range(48) for j in range(m)]
    b.add("thatch", outward((V, F)), LEAFDK, "body", fuse=False, surface="leaf")
    rs = np.random.RandomState(4)
    for r, (v, count, L, w) in enumerate(((0.88, 22, 0.105, 0.06), (0.71, 22, 0.105, 0.062), (0.55, 21, 0.1, 0.062), (0.4, 19, 0.096, 0.06), (0.26, 16, 0.088, 0.057), (0.13, 13, 0.08, 0.052), (0.02, 10, 0.072, 0.046))):
        g = v; tones = [(0, ramp_hex(LEAFDK, LEAF, 1 - g * 0.55)), (0.45, ramp_hex(LEAF, LEAF2, 1 - g)), (1, ramp_hex(LEAF2, LEAF3, 1 - g * 0.75))]
        for i in range(count):
            a = -180 + 360 * (i + 0.5 * (r % 2) + rs.uniform(-0.12, 0.12)) / count; z = top + (hem(a) - top) * np.clip(v + rs.uniform(-0.03, 0.03), 0, 1); p = drape(a, z)
            t = drape(a, z - 0.025) - p; s = drape(a + 3, z) - p; n = unit(*np.cross(t, s)); n = n if n @ np.array([p[0], p[1], 0.05]) > 0 else -n
            petal(b, f"leaf{r}_{i}", p + n * (0.004 + 0.002 * (i % 3)), unit(*t) + unit(*s) * rs.uniform(-0.2, 0.2), n, L * rs.uniform(0.9, 1.15), w * rs.uniform(0.92, 1.1), tones, "body", curl=0.1 if r else 0.02, thick=0.011, shape=(0.4, 0.92, 1.0, 0.72, 0.03))


def ramp_hex(a, c, t):
    q = srgb(a) * (1 - t) + srgb(c) * t; q = np.where(q <= 0.0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - 0.055)
    return "#" + "".join(f"{int(round(x * 255)):02X}" for x in np.clip(q, 0, 1))


TAIL = [(0.0, 0.07, 0.262), (0.045, 0.155, 0.212), (0.13, 0.26, 0.196), (0.225, 0.335, 0.256), (0.262, 0.35, 0.36), (0.236, 0.325, 0.46), (0.2, 0.298, 0.555), (0.215, 0.3, 0.645), (0.275, 0.33, 0.7), (0.34, 0.362, 0.7)]
TAILR = [0.03, 0.034, 0.038, 0.042, 0.043, 0.041, 0.038, 0.038, 0.037, 0.026]


def add_bough(b):
    L, R, T, _, _ = bough(b, "bough", TAIL, TAILR, "tail", ribs=5, twist=1.2, n=64, seg=22, deep=0.08)
    across = unit(0.853, 0.522, 0); n = 0
    for i, (t, s, two) in enumerate(((0.2, -1, 1), (0.3, 1, 0), (0.37, -1, 1), (0.44, 1, 1), (0.51, -1, 1), (0.58, 1, 1), (0.64, -1, 1), (0.7, 1, 1), (0.76, -1, 1), (0.82, 1, 0), (0.86, -1, 1), (0.92, -1, 1), (0.95, 1, 1))):
        j = int(t * 63); out_ = np.cross(np.cross(T[j], across if abs(T[j][2]) > 0.55 else np.array([0, 0, 1.0])), T[j]); out_ = unit(*out_) * s
        for q in range(1 + two):
            for f in (1,):
                d = out_ + T[j] * (0.75 - 1.0 * q) + CAM * 0.25; petal(b, f"twig{n}", L[j] + out_ * R[j] * 0.72 + T[j] * 0.012 * q, d, CAM + np.array([0, 0, 0.35]), 0.088 - 0.012 * q, 0.043, [(0, LEAFDK), (0.4, LEAF), (1, LEAF2)], "tail", curl=0.1, thick=0.012); n += 1
    for i, (t, s, cols) in enumerate(((0.4, 1, (RED, ORANGE)), (0.5, 1, (ORANGE, ORANGE, RED)), (0.6, 1, (RED, RED, ORANGE)), (0.68, -1, (RED, RED, ORANGE)), (0.8, -1, (RED, ORANGE, RED, RED)), (0.9, 1, (ORANGE, RED)), (0.97, -1, (ORANGE,)))):
        for sg in (1, -1):
            j = int(t * 63); o = unit(*(CAM * sg * 0.85 + across * s * 0.75)); o = unit(*(o - T[j] * (o @ T[j]))); x = np.cross(T[j], o); r = 0.0205
            for q, c in enumerate(cols):
                e = L[j] + o * (R[j] + r * 0.45) + (T[j] * math.cos(q * 2.1 + i) + x * math.sin(q * 2.1 + i)) * r * (0.98 if len(cols) > 1 else 0)
                b.add(f"berry{i}{sg}{q}", ell(e, (r,) * 3, sub=2), c, "tail", fuse=False, surface="shell")


def add_belly(b, tree):
    at = front_of(tree, 0.015, 0.085, 0.12)
    half = [(0.0, 0.232), (0.03, 0.24), (0.052, 0.27), (0.062, 0.32), (0.066, 0.38), (0.068, 0.42)]
    O = spline([(x, z, 0) for x, z in half], per=4)[:, :2]; O[1:, 0] += 0.004 * tri(np.arange(len(O) - 1) / 3.0); O = O.tolist()
    b.add("bellymark", cutout(at, O + [(-x, z) for x, z in O[:0:-1]], 0.004, 0.012, 0.018), SKIN2, "body", fuse=False)


EYE = [(-1.0, -0.12), (-0.7, 0.42), (-0.1, 0.74), (0.5, 0.68), (0.92, 0.28), (1.0, -0.1), (0.6, -0.62), (0.0, -0.8), (-0.6, -0.6)]
EYE = [tuple(q) for q in spline([(u, v, 0) for u, v in EYE], per=5, closed=True)[:, :2]]


def look(u, v):
    q = np.hypot(u / 0.72, (v + 0.02) / 0.86); c = np.tile(srgb("#F4EEDF"), (len(u), 1)); c[q < 1] = srgb("#5E3A20"); c[q < 0.6] = srgb("#1D110A")
    c[np.hypot((u + 0.2) / 0.2, (v - 0.26) / 0.22) < 1] = 1
    return c


def enlarge(b, about, big):
    """All of the head but its neck made larger about a place, once every piece of it is laid (a face under a tall crown is
    small in the game, which stands the whole model at one height); gives the new place of any place on it."""
    c = np.array(about, float)
    for p in b.k.parts:
        if p["bone"].startswith(("head", "ear")) and not p["name"].startswith("neck"):
            p["V"] = b.out(c + (b.back(p["V"]) - c) * big)
    return lambda q: c + (np.asarray(q, float) - c) * big


def eyes_at(b, x, z, turn, tilt=0.05, reach=0.0026):
    """Each eye's middle on the built head and the way it looks, in the model's own measures."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    P, F, _ = b.k.surfaces[b.k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); E = []
    for s in (1, -1):
        n = unit(s * math.sin(math.radians(turn)), -math.cos(math.radians(turn)), tilt); o = b.out(np.array([s * x, -0.6, z])); h = tree.ray_cast(Vector(o), Vector((0, 1, 0)))
        E.append((steady(b.k, np.array(h[0]), n, reach=reach), n))
    return E


def simisylvan(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, SCALE); P = SYLVAN
    add_trunk(b, P, GREEN)
    add_legs(b, P, GREEN, HAND)
    add_head(b)
    n, a = np.array(P["knee"]), np.array(P["ankle"])
    b.paint(lambda Q: inside(-ragged(Q, n, a, 0.93, 7, 0.012), 0.004) * (Q[:, 2] < 0.1), HAND, on=["shin", "heel", "sole"])
    tree = b.skin(0.0085)
    add_face(b, tree); add_belly(b, tree); add_hair(b); add_crown(b); add_mantle(b); add_bough(b)
    for i, (p, d) in enumerate(((n + (0.014, 0.024, 0.004), (0.25, 0.45, -0.9)), (n + (0.022, 0.008, -0.012), (0.35, 0.1, -0.9)))):
        tress(b, f"legfur{i}", p, d, 0.055, 0.05, (0.7, 0.6, 0.2), "leg{s}", tones=(GREEN, GREEN, GREEN), mirror=True, thick=0.5)
    big = enlarge(b, (0, -0.05, 0.56), 1.1)
    b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.024)
    E = eyes_at(b, 0.0485, big((0, 0, H[2] + 0.005))[2], 21)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0325 * SCALE, 0.0295 * SCALE), EYE, look, SKIN2, INK, rimwide=1.24, line=0.24, lift=0.0032, rings=26, segs=80))
    # the arms, a mesh of their own: sage, their elbows shaggy, the forearms in bark
    add_arms(b, P, SAGE, HAND)
    S, E_, W = (np.array(P[q], float) for q in "SEW")
    b.paint(lambda Q: inside(ragged(Q, E_, W, 1.02, 7, 0.014), 0.004), SAGE, on=["arm", "palm"])
    splints(b, "bark", E_ * 0.86 + W * 0.14 + (0.004, 0, 0), E_ * 0.06 + W * 0.94, 0.048, 0.046, "arm{s}", count=8, seed=5)
    for i, (t, d) in enumerate(((0.62, (0.5, 0.6, -0.8)), (0.8, (0.7, 0.3, -0.8)), (0.9, (0.2, 0.9, -0.7)))):
        tress(b, f"armfur{i}", S * (1 - t) + E_ * t + (0.024, 0.024, 0), d, 0.062, 0.038, (0.7, 0.7, 0.1), "arm{s}", tones=(SAGE2, SAGE, SAGE), mirror=True, thick=0.5)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.024, name="arms")
    k.export(out)


if __name__ == "__main__":
    simisylvan(*args())
