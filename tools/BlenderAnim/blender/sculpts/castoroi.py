# Castoroi (Carpathia No. 10150) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/castoroi.py -- <the export's Castoroi.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10150-Castoroi.jpg) and its brief (CP-dex-3b-river-and-caves-more.md,
# 150): the grown beaver, big and patient, sitting on its haunches under its own lodge: a dome of woven branches on its
# broad back, forked ends sprung out of it and green shoots growing from it; a great shaggy head carried low and forward,
# a tan muzzle under a teal nose, two orange chisels, a heavy-lidded kind eye; long arms that hang, with teal hands, a tan
# front, teal scales on the haunch, broad clawed webbed feet, and the paddle of a tail flat behind it like a spade.
#
# It sits up on a skeleton that goes on four legs: the arms hang on legL and legR, the haunches on hindL and hindR. Head,
# teeth, feet, scales and tail are Castorel's (sibling("castorel")).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, axes, spread, spline, outward, sibling, args

ca = sibling("castorel")
nv, ly, lu, ie, mu, Pic = ca.nv, ca.ly, ca.lu, ca.ie, ca.mu, ca.Pic
Fur, Frame, loft, lick, mix, tint, build, tuft = nv.Fur, nv.Frame, nv.loft, nv.lick, nv.mix, nv.tint, nv.build, nv.tuft
leaf = sibling("arichip").leaf

COAT, COATD, TAN, TAND, LINE = "#813B33", "#632A26", "#B4815F", "#9A6B4E", "#451D1C"
TEAL, TEALL, TEALD, NOSE, INK = "#2C5B63", "#47797F", "#173539", "#27535C", "#161518"
WOODS, HOLLOW, CUT = ("#8A6A4C", "#A08160", "#6C5039", "#957551"), "#3E2D22", "#C9A67C"
LEAF, LEAF2, STEM = "#7DB04E", "#5F9440", "#6E8C3E"

# Skeleton: body (0, 0.02, 0.34), head (0, -0.22, 0.44), forelegs (+-0.16, -0.16, 0.2), hind legs (+-0.16, 0.16, 0.2),
# tail (0, 0.28, 0.14).
VOXEL, SMOOTH = 0.0088, 3
PX = Pic(0.00101, 505, 900, yaw=-17)
m = PX.mid_


def add_body(k):
    k.add("seat", ell(m(556, 755), (0.205, 0.195, 0.125), rot=(0, 0, PX.yaw)), COAT, "body")
    rows = [(m(550, 712), 0.205, 0.195, 0.195), (m(530, 670), 0.216, 0.215, 0.215), (m(512, 590), 0.21, 0.21, 0.212), (m(490, 510), 0.195, 0.19, 0.2), (m(462, 440), 0.17, 0.165, 0.185), (m(436, 400), 0.14, 0.14, 0.15)]
    nv.body(k, "trunk", PX, rows, COAT, seg=54)
    k.add("neck", tube([m(440, 460), m(390, 440)], [0.15, 0.145], seg=30), COAT, "head")
    for s, side, c, q, f in ((1, "R", m(652, 722, 0.186), (0.098, 0.14, 0.13), (0.2, -0.005, 8)), (-1, "L", m(330, 744, -0.17), (0.09, 0.128, 0.118), (-0.17, -0.07, -10))):
        k.add(f"haunch{side}", ell(c, q, rot=(-8, 0, PX.yaw + 5 * s)), COAT, f"hind{side}")
        g = PX.T(f[0], f[1], 0.0); k.add(f"shin{side}", tube([c + (0, 0, -0.05), g + (0, 0, 0.075)], [0.075, 0.056], seg=20), COAT, f"hind{side}")
        ca.web_foot(k, side, g, f[2] + PX.yaw, 1.0, 0.178, 0.06, TEAL, TEALD, f"hind{side}", claws=TEALD, spread=40)
    # its shaggy outline: the back, behind the haunch, over the foot, the elbow
    for i, (x, y, o, d, L, w, b) in enumerate(((744, 560, 0.05, (0.35, 0.4, -1), 0.075, 0.044, "body"), (752, 640, 0.04, (0.3, 0.4, -1), 0.075, 0.044, "body"), (740, 716, 0.06, (0.2, 0.4, -1), 0.07, 0.042, "body"))):
        tuft(k, f"shag{i}", m(x - 12, y, o), PX.way(*d), L, w, COAT, b, PX.way(0.7, 0.7, 0) if i < 4 else PX.way(0.8, -0.6, 0), f=0.6)
    for s, side, P in ((1, "R", [m(515, 498, 0.15), m(515, 560, 0.2), m(488, 618, 0.215), PX.ahead(440, 672, -0.2)]), (-1, "L", [m(330, 500, -0.14), m(270, 560, -0.18), m(256, 618, -0.19), PX.ahead(250, 660, -0.235)])):
        k.add(f"arm{side}", tube(P, [0.095, 0.092, 0.075, 0.052], seg=24, per=8), COAT, f"leg{side}")
        f = unit(*(PX.way(-0.12 * s, -0.12, -1))); hand(k, side, P[-1] + f * 0.045, f)
        for i, a in enumerate((-100, -40, 20, 80)):
            o = PX.way(math.sin(math.radians(a)) * s, -math.cos(math.radians(a)), 0); tuft(k, f"cuff{side}{i}", P[-1] + o * 0.036 + (0, 0, 0.015), unit(*(o * 0.25 + (0, 0, -1))), 0.045, 0.026, COAT, f"leg{side}", o, f=0.6)


def hand(k, side, c, f):
    """A teal hand let hang: a palm, four long fingers a little bent, their claws dark."""
    w = PX.way(1, 0, 0); up = np.cross(w, f); up = up if up @ PX.fore > 0 else -up; r = 0.042
    k.add(f"palm{side}", ell(c, (1, 1, 1), deform=lambda V: V @ np.stack([w * r * 1.0, up * r * 0.72, f * r * 1.05])), TEAL, f"leg{side}")
    for i, x in enumerate((-0.72, -0.25, 0.25, 0.72)):
        q = 1 - 0.14 * abs(x); P = [c + w * r * x + f * r * 0.5, c + w * r * x * 1.2 + f * r * 1.35 * q + up * r * 0.14, c + w * r * x * 1.2 + f * r * 2.0 * q - up * r * 0.2]
        k.add(f"finger{side}{i}", tube(P, [r * 0.28, r * 0.27, r * 0.2], seg=12, per=4), TEAL, f"leg{side}")
        d = unit(*(P[2] - P[1])); k.add(f"nail{side}{i}", lick([P[2] - d * r * 0.1, P[2] + d * r * 0.3, P[2] + d * r * 0.62 - up * r * 0.1], [r * 0.18, r * 0.15, 0.001], w, 0.9), TEALD, f"leg{side}", fuse=False, surface="shell")


def head_frame(k):
    return Frame(k, m(326, 412), 0.146, yaw=-1, pitch=9, roll=0)


def add_head_fur(k, F):
    P = [((0.92, 0.0, 0.0), (0.75, 0.55, -0.8), 0.36), ((0.98, 0.02, -0.28), (0.6, 0.5, -1), 0.5), ((0.88, -0.02, -0.56), (0.4, 0.5, -1), 0.5), ((0.62, -0.1, -0.8), (0.2, 0.4, -1), 0.44), ((0.3, -0.12, -0.9), (0.05, 0.4, -1), 0.36)]
    for s in (1, -1):
        for i, (p, d, L) in enumerate(P):
            tuft(k, f"jowl{s}{i}", F.at(np.array(p) * (s, 1, 1)), F.way(np.array(d) * (s, 1, 1)), L * F.g, 0.24 * F.g, COAT, "head", F.way((s * p[0], -0.2, p[2])), f=0.6)
    for i, (x, y) in enumerate(((-0.3, 0.1), (0.05, 0.0), (0.36, 0.14))):
        tuft(k, f"crown{i}", F.at((x, y, 0.88)), F.way((x * 0.5, 1, 0.24)), 0.34 * F.g, 0.17 * F.g, COAT, "head", F.way((0, 0, 1)), f=0.6)


# ==== the lodge ==================================================================================================================
LODGE, TILT = PX.mid_(566, 402), 27
L_ = ie.Turn.on(LODGE, PX.way(0, -1, math.tan(math.radians(TILT)) * 0.0), PX.way(0, math.tan(math.radians(TILT)), 1))   # its own frame: up is the dome's axis, leaning back
DOME = np.array([0.198, 0.222, 0.196])


def on_dome(th, v, off=0.0):
    """The place th round the dome and v up it (0 its rim, 1 its crown), off clear of it."""
    a = v * math.pi / 2; d = np.array([math.cos(th) * math.cos(a), math.sin(th) * math.cos(a), math.sin(a)]); n = unit(*(d / DOME)); return L_(*(d * DOME + n * off))


def add_lodge(k):
    V, F = ell((0, 0, 0), (1, 1, 1), sub=4); w = lambda q: smoothstep(0.55, 0.95, np.sin(V @ np.array(q, float))); C = np.tile(srgb(HOLLOW), (len(V), 1))
    for q, c in (((19, 9, 24), "#5F4732"), ((-14, 21, 17), "#745841"), ((8, -23, 21), "#553F2D")):      # the twigs beneath, that only show between
        C = mix(C, c, w(q))
    tint(k, "core", outward(L_.put((V * np.where(V[:, 2:] < 0, (1, 1, 0.55), (1, 1, 1)) * DOME * 0.97, F))), C, "body", surface="wood")
    rs = np.random.RandomState(7); D = spread(112, 0.4); D = [d for d in D if d[2] > -0.1]
    # branches laid over it every way, each along a round of its own, over some and under others, their ends springing clear
    for i, d in enumerate(D):
        a, b = axes(d); q = i * 2.1 + rs.uniform(-0.5, 0.5); t_ = a * math.cos(q) + b * math.sin(q); half = math.radians(rs.uniform(34, 58)); r = rs.uniform(0.0092, 0.0138); out = rs.uniform(0.2, 2.0); bow = rs.uniform(-0.25, 0.25); n = np.cross(d, t_); P = []
        for t in np.linspace(-1, 1, 7):
            e = d * math.cos(half * t) + t_ * math.sin(half * t) + n * bow * (1 - t * t); e = e / np.linalg.norm(e); e = e if e[2] > -0.33 else unit(e[0], e[1], -0.33)
            f = r * (out + 0.5 * math.sin(i + 4 * t)) + (0.034 if i % 4 == 0 and e[2] > 0 else 0.007 if e[2] > -0.1 else 0.0) * max(0.0, (abs(t) - 0.66) / 0.34) ** 1.5; P.append(L_(*(e * DOME * (1 + f / DOME.mean()))))
        k.add(f"twig{i}", outward(tube(P, [r * g for g in (0.6, 0.95, 1, 1, 1, 0.95, 0.6)], seg=6, per=2)), WOODS[i % 4], "body", fuse=False, surface="wood")
    # the great ones that cross it, forked, as the picture has them: pixels, and how far before the middle
    for i, (P, R) in enumerate((([(482, 372, -0.17), (560, 348, -0.2), (640, 330, -0.2), (716, 340, -0.17)], (0.013, 0.0165, 0.016, 0.012)), ([(560, 372, -0.2), (620, 320, -0.21), (668, 252, -0.17)], (0.015, 0.0145, 0.011)), ([(398, 248, -0.1), (470, 262, -0.16), (540, 322, -0.2)], (0.011, 0.014, 0.013)),
                                ([(640, 380, -0.19), (700, 430, -0.15), (770, 470, -0.09)], (0.012, 0.0145, 0.0115)), ([(585, 392, -0.19), (612, 440, -0.2), (652, 474, -0.19)], (0.01, 0.0105, 0.0075)), ([(334, 240, -0.03), (392, 262, -0.1), (450, 258, -0.14)], (0.0095, 0.012, 0.011)), ([(500, 200, 0.0), (548, 200, -0.03), (594, 192, -0.02)], (0.01, 0.0115, 0.009)), ([(430, 196, 0.0), (394, 232, -0.04), (356, 282, -0.08)], (0.009, 0.0115, 0.011)))):
        Q = [PX.flat(*p) for p in P]; k.add(f"bough{i}", outward(tube(Q, R, seg=9, per=5)), WOODS[(i + 1) % 4], "body", fuse=False, surface="wood")
        for e, n in ((0, 1), (-1, -2)):
            d = unit(*(Q[e] - Q[n])); r = R[e]; k.add(f"cut{i}{e}", outward(ell(Q[e] + d * r * 0.55, (r * 0.92,) * 3, sub=2)), CUT, "body", fuse=False, surface="wood")
    # shoots: a green stem and a few large leaves to each
    for i, (P, L) in enumerate((([(372, 262, -0.05), (362, 230, -0.04), (356, 206, -0.04)], [((-1, 0.12), 0.062), ((0.25, 1), 0.066)]), ([(478, 210, 0.0), (480, 186, 0.0), (476, 166, 0.0)], [((-0.75, 0.75), 0.048), ((0.6, 0.85), 0.046)]), ([(636, 262, -0.06), (640, 216, -0.03), (636, 178, -0.03)], [((-0.5, 0.9), 0.062), ((0.55, 0.95), 0.056), ((0.95, 0.35), 0.05)]),
                                 ([(716, 336, -0.1), (742, 312, -0.08), (756, 296, -0.08)], [((-0.1, 1), 0.058), ((0.9, 0.45), 0.058), ((0.9, -0.5), 0.046)]), ([(716, 420, -0.12), (752, 404, -0.1), (770, 400, -0.1)], [((1, 0.1), 0.05), ((0.6, -0.9), 0.05)]), ([(660, 440, -0.19), (678, 474, -0.17), (690, 484, -0.17)], [((-0.35, -1), 0.05), ((0.35, -1), 0.062), ((1, -0.2), 0.046)]), ([(540, 350, -0.22), (540, 384, -0.23), (536, 396, -0.23)], [((-1, -0.35), 0.056), ((0.25, -1), 0.058)]))):
        Q = [PX.flat(*p) for p in P]; k.add(f"stem{i}", outward(tube(Q, [0.0085, 0.0075, 0.006], seg=8, per=4)), STEM, "body", fuse=False, surface="leaf")
        for j, ((dx, dz), n) in enumerate(L):
            d = Pic.R * dx + np.array([0, 0, 1.0]) * dz - Pic.A * 0.15; shape, C = leaf(Q[-1] - unit(*d) * 0.006, d, -Pic.A + np.array([0, 0, 0.5]), n * 1.18, n * 0.82, "plain", LEAF if (i + j) % 2 else LEAF2, seed=i * 5 + j)
            tint(k, f"leaf{i}{j}", shape, C, "body", surface="leaf")


def add_marks(k, F, tree):
    front = lambda P: (lambda q: smoothstep(0.006, -0.006, (np.hypot(q[:, 0] / 0.165, (q[:, 2] - 0.225) / np.where(q[:, 2] > 0.225, 0.155, 0.165)) - 1) * 0.15) * smoothstep(0.0, -0.03, q[:, 1]))(PX.own(P))
    k.paint(front, TAN, on=("trunk", "seat"))
    ca.scales(k, tree, PX, "scale", (0.29, 0.0, 0.235), [(2, 0.4), (3, 0.2), (4, 0.0), (3, 0.2), (2, 0.0)], 0.023, "#4C9096", "hind{s}")


def skin(F):
    def colour(P, C):
        q = PX.own(P); h = F.back(P); a = np.abs(h[:, 0]); hd = inside(np.linalg.norm(h * (0.85, 0.8, 0.9), axis=1) - 1.05, 0.05); teal = np.linalg.norm(C - srgb(TEAL), axis=1) < 0.02
        C = mix(C, TEAL, 0.85 * ca.flush(q, (0.28, 0.02, 0.23), 0.128) * (1 - hd) * (q[:, 2] > 0.06) * ~teal)
        # the tan of the muzzle runs up beside the nose and down round the chin
        top = np.interp(a, [0, 0.12, 0.3, 0.5, 0.62, 0.7], [0.0, 0.03, 0.08, -0.05, -0.3, -0.9]); return mix(C, TAN, smoothstep(0.03, -0.03, h[:, 2] - top) * smoothstep(1.05, 0.98, np.linalg.norm((h - (0, -1.0, -0.36)) / (0.76, 0.66, 0.62), axis=1)) * hd * smoothstep(-0.98, -0.94, h[:, 2]))
    return colour


def kind(u, v):
    """Patient: the lid a third of the way down a pale eye, a dark teal iris, a small glint."""
    c = np.tile(srgb("#EEF0EC"), (len(u), 1)); e = np.hypot((u + 0.12) / 0.62, (v + 0.04) / 0.72)
    c[e < 1] = srgb("#12262E"); c[(e < 0.8) & (v < -0.3)] = srgb("#2B5058"); c[np.hypot((u + 0.3) / 0.22, (v - 0.16) / 0.22) < 1] = (0.97, 0.97, 0.97); c[v > 0.32 + 0.04 * u - 0.28 * np.abs(u) ** 2] = srgb(INK)
    return c


EYE = [(-1.05, -0.12), (-0.8, 0.3), (-0.2, 0.5), (0.45, 0.48), (0.95, 0.22), (1.1, -0.15), (0.75, -0.72), (0.0, -0.95), (-0.75, -0.7)]


def castoroi(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k); ca.beaver(F, COAT, TAN, muzzle=1.28, jowl=1.06, snout=1.06); ca.ears(k, F, (0.82, 0.24, 0.6), 0.2, COAT, COATD); add_head_fur(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    ca.nose(F, NOSE, "#5C8F98", c=(0, -1.3, 0.0), r=(0.235, 0.14, 0.17))
    for c, n, r, o, col in k.__dict__.pop("earins"):
        k.decal(c, n, (r, r * 1.05), col, up=o, eps=0.0022, rings=5, segs=28)
    V, C = ie.strip(tree, F, [(-0.4, -0.38), (0, -0.44), (0.46, -0.33)], [(-0.4, -0.4), (0, -0.72), (0.46, -0.35)], lambda u, v: np.tile(srgb(ca.MOUTH), (len(u), 1)), n=33, m=9, lift=0.02); tint(k, "gape", V, C, "head")
    ie.mouth(F, tree, INK, r=0.02, split=0.1, line=((0.0, -0.4), (0.18, -0.49), (0.38, -0.42), (0.52, -0.3)))
    F.add("underlip", ell((0, -0.92, -0.76), (0.34, 0.24, 0.13), sub=3), TAN, fuse=False)
    ca.teeth(F, (0, -1.17, -0.44), 0.38, 0.33, 0.17, ca.TOOTH, ca.TOOTHD)
    for s in (1, -1):
        P = [ie.cast(tree, F, x * s, z) for x, z in ((0.32, 0.5), (0.45, 0.56), (0.6, 0.51))]; k.add(f"brow{s}", tube(P, [0.025 * F.g, 0.05 * F.g, 0.03 * F.g], seg=8, per=4), LINE, "head", fuse=False)
    add_marks(k, F, tree); add_lodge(k)
    tail = [PX.flat(x, y, a) for x, y, a in ((600, 800, 0.07), (676, 808, 0.14), (745, 800, 0.16), (816, 778, 0.17), (880, 752, 0.17), (932, 728, 0.17))]
    k.add("stump", tube([tail[0], tail[1], tail[1] * 0.45 + tail[2] * 0.55], [0.068, 0.058, 0.032], seg=20), COAT, "tail")
    ca.paddle(k, "tail", tail, -Pic.A * 0.75 + (0, 0, 0.66), [0.045, 0.052, 0.066, 0.08, 0.09, 0.094, 0.094, 0.094], 0.048, (TEAL, TEALL, TEALD, TEALD))
    build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.04)
    lu.eyes(k, F, (0.49, -0.82, 0.235), (0.5, -0.86, 0.12), (0.175, 0.19), EYE, kind, COAT, INK, rim=COATD, rimwide=1.24, line=0.19, lift=0.006)
    k.export(out)


if __name__ == "__main__":
    castoroi(*args())
