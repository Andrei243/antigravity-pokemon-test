# Glacichthys (No. 2883 of our own, grown from Arctovish) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glacichthys.py -- <the export's Glacichthys.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2883-Glacichthys.jpg) and its three views: Arctovish's head turned the
# right way up at last, a helm of deep blue plates parted by dark seams, its jaws open on four great fangs of its own
# bone, a pale eye under the brow; behind it a long whale of pale ice, two long torn flippers forward, two short ones
# behind, a tail that curls down to a torn fan; and what a player must see first, the frill of frost: a white mantle over
# the whole back, its hem hanging in icicles, tall crystals standing out of it all along.
# The head is abyssaurus.py's FishHead with rows of its own. For others: torn (a blade with a torn edge), berg (a crystal).
# Joints: body (0, 0.046, 0.261), tail (0, 0.23, 0.177), head (0, -0.023, 0.324), fin (0.136, -0.092, 0.261). It hovers.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, sheet, hull, srgb, inside, smoothstep, unit, axes, spline, frames, outward, sibling, args

ab = sibling("abyssaurus"); FishHead, line, Bird, ramp, cling, fang, cutout, so, ex = ab.FishHead, ab.line, ab.Bird, ab.ramp, ab.cling, ab.fang, ab.cutout, ab.so, ab.ex
side = ab.side
Limb = sibling("anomalorex").Limb
faced = sibling("regimonolith").faced

BLUE, BLUEDK, BLUELT, JOINT, MAW = "#3D72A2", "#2F5C88", "#5C97C2", "#1B3A5A", "#102B40"
ICE, ICEDK, ICELT = "#AED2E4", "#7FA8CA", "#CBE5EE"
FROST = [(0.0, "#D9E5F0"), (0.55, "#CADCEA"), (0.85, "#B3CFE2"), (1.0, "#D6E6F0")]
BERG = ("#CFEAF1", "#9CCFE2", "#6FA6C8")
BONE = ("#4583AF", "#7DB4D3", "#A6D2E3")
EYE, INK = "#CDEAF2", "#0C1826"


def torn(b, name, pts, w, face, colours, bone, left, right, thick=0.02, mirror=False, n=64, nv=11, deep=0.34, streak=4.5, seed=0):
    """A flipper: a thick blade along pts, w its half width at each, its two edges torn back in teeth that point to its
    tip (left and right: where along it each tooth ends), streaked along its length."""
    P = spline(pts, n=n); T, A, B = frames(P, face=face); t = np.linspace(0, 1, n); W = np.interp(t, np.linspace(0, 1, len(w)), w)
    def bite(ends):
        k = np.zeros(n); a = 0.0
        for e in ends:
            m = (t >= a) & (t < e); k[m] = np.clip((t[m] - max(a, e - 0.24)) / max(e - max(a, e - 0.24), 1e-6), 0, 1) if a else np.clip((t[m] - e + 0.2) / 0.2, 0, 1); a = e
        m = t >= a; k[m] = np.clip((t[m] - a) / (1.0001 - a) * 0.5, 0, 1); return 1 - deep * (1 - k) * smoothstep(ends[0] - 0.24, ends[0] - 0.18, t)
    L, R = W * bite(left), W * bite(right); H = thick / 2 * np.interp(t, [0, 0.15, 0.6, 1], [1.5, 1.25, 0.8, 0.25])
    s = np.linspace(-1, 1, nv); V, C = [], []; rs = np.random.RandomState(seed); ph = rs.uniform(0, 6)
    for sg in (1, -1):
        for x in s:
            wx = np.where(x < 0, L, R) * x; q = P + A * wx[:, None] + B * (sg * H * (1 - 0.86 * abs(x) ** 2.2) - 0.05 * W * x * x)[:, None]; V.append(q)
            k = 0.5 + 0.5 * np.sin(x * streak * 2 + 2.2 * t + ph); C.append(np.clip(0.18 + 0.5 * k + 0.32 * (t - 0.4) + (0.18 if sg > 0 else -0.05), 0, 1))
    V = np.stack(V, 1); C = np.stack(C, 1); m = 2 * nv; ring = list(range(nv)) + [nv + j for j in range(nv - 1, -1, -1)]; F = []
    for i in range(n - 1):
        for a, c in zip(ring, ring[1:] + ring[:1]):
            F.append([i * m + a, i * m + c, i * m + m + c, i * m + m + a])
    F += [ring[::-1], [(n - 1) * m + j for j in ring]]
    b.add(name, outward((V.reshape(-1, 3), F)), None, bone, tint=ramp(C.ravel(), colours), fuse=False, mirror=mirror, surface="skin")


def berg(b, name, p, d, L, r, bone, seed=0, tones=BERG, n=6, waist=0.42, sunk=0.2):
    """A crystal: six-sided, swelling a little, cut to a slanting point, a tone to each face."""
    p, d = np.array(p, float), unit(*d); e1, e2 = axes(d); rs = np.random.RandomState(seed); P = [p + d * L + e1 * r * 0.16]
    for t, g in ((-sunk, 0.8), (waist, 1.0), (0.72, 0.62)):
        P += [p + d * L * (t + (0.06 * rs.randn() if t > 0 else 0)) + (e1 * math.cos(a) + e2 * math.sin(a)) * r * g * (1 + 0.08 * rs.randn()) for a in np.arange(n) * 2 * math.pi / n + seed]
    V, F = hull(P, 6.0); b.add(name, (V, F), None, bone, tint=faced(V, F, tones, seed, at=(0.35, -0.2)), fuse=False, surface="shell")


# ==== the body: the sheet's side view under a grid (a corner at 445, 150, twice enlarged) ======================================
S = 0.00066
def px(X, Y, x=0.0):
    return np.array([x, (X - 400) * S - 0.06, (500 - Y) * S + 0.262])


bend = lambda y: 0.36 * np.clip(y - 0.02, 0, 1) ** 1.35 * 1.9                             # the rear swings toward +X
ROWS = [(330, 350, 128), (420, 352, 176), (520, 352, 200), (620, 358, 190), (720, 372, 158), (810, 400, 112), (885, 432, 80), (940, 482, 58), (968, 548, 43), (978, 612, 30)]
WIDE = [0.088, 0.122, 0.138, 0.132, 0.11, 0.08, 0.056, 0.041, 0.031, 0.024]
LINE = [px(X, Y) for X, Y, _ in ROWS]; LINE = [p + (bend(p[1]), 0, 0) for p in LINE]
BODY = Limb(LINE, [h * S for _, _, h in ROWS], WIDE, (0.0, 0.25, 1.0), n=120)


def add_body(b):
    b.add("trunk", BODY.solid(0.0, 0.66, nt=30, na=30), ICE, "body"); b.add("tail", BODY.solid(0.6, 1.0, nt=22, na=24), ICE, "tail")
    b.add("throat", ell(px(300, 440), (0.082, 0.07, 0.06)), ICE, "body")
    b.add("shoulder", ell(px(405, 455, 0.088), (0.05, 0.06, 0.05)), ICE, "body", mirror=True)
    L = BODY.P
    def under(P):
        j = np.concatenate([((P[a:a + 4000, None] - L[None]) ** 2).sum(2).argmin(1) for a in range(0, len(P), 4000)]); o = P - L[j]
        return (o * BODY.N[j]).sum(1) / BODY.rn[j]
    b.paint(lambda P: 0.85 * smoothstep(-0.25, -0.72, under(P)), ICEDK, on=["trunk", "tail", "throat", "shoulder"])
    b.paint(lambda P: 0.7 * inside(np.abs(under(P) - 0.12 - 0.05 * np.sin(P[:, 1] * 30)) - 0.1, 0.06) * inside(np.abs(P[:, 1] - 0.06) - 0.09, 0.03), ICELT, on=["trunk", "tail"])


def add_frost(b):
    """The frill of frost: two torn mantles over the back, one on the other, and the crystals that stand out of them."""
    g = np.random.RandomState(6)
    def mantle(tag, wide, lift, teeth, deep, tones, seed, t0, t1):
        rs = np.random.RandomState(seed); m = teeth * 2 + 1; nu = m * 4 + 1; u = np.linspace(0, 1, nu)
        for s in (1, -1):
            ku = np.linspace(0, 1, m); ku[1:-1] += rs.uniform(-0.25, 0.25, m - 2) / m; kv = np.where(np.arange(m) % 2 == 0, 0.8 + 0.5 * rs.rand(m), 1.0 - deep * (0.6 + 0.4 * rs.rand(m))); lean = np.where(np.arange(m) % 2 == 0, 0.018, 0.0)
            def at(a, v):
                h = np.interp(a, ku, kv); k = np.interp(a, ku, lean); t = t0 + (t1 - t0) * a + k * v ** 2; A = s * np.interp(a, np.linspace(0, 1, len(wide)), wide) * (v * h)
                bump = 0.5 + 0.5 * np.sin(a * 30 + v * 3 + seed) * np.sin(v * 5 + a * 9); return BODY.at(A, t, lift * (1 - 0.35 * v ** 2) * (0.85 + 0.25 * bump))
            V, F = outward(sheet(at, nu, 9, 0.014)); v = np.tile(np.linspace(0, 1, 9), nu * 2)
            b.add(f"frost{tag}{s}", (V, F), None, "body", tint=ramp(np.clip(v + 0.1 * np.sin(np.repeat(np.tile(u, 2), 9) * 26 + v * 3), 0, 1), tones), fuse=False, surface="skin")
    mantle("low", [66, 74, 70, 62, 56, 52, 50, 42], 0.012, 11, 0.46, [(0.0, "#B4D0E2"), (0.6, "#A9CBE0"), (1.0, "#D2E3EF")], 3, 0.03, 0.9)
    mantle("top", [44, 46, 42, 38, 36, 34, 32, 26], 0.025, 10, 0.5, [(0.0, "#DCE7F1"), (0.6, "#CFE0EC"), (1.0, "#E0ECF4")], 8, 0.02, 0.86)
    # a ruff of points standing up behind the helm
    for i, a in enumerate((-62, -40, -20, 3, 24, 44, 66)):
        p = BODY.at(a, 0.055, 0.006); n = BODY.at(a, 0.055, 0.1) - p; fang(b, f"ruff{i}", p, n / np.linalg.norm(n) + np.array([0, 0.25, 0]), 0.052 - 0.0003 * abs(a), 0.017, "body", (0, 0.4, 0), ("#B9D3E5", "#D3E2EE", "#E3EDF5"), m=5)
    # the crystals: seven great ones leaning back, none in line, small ones at their feet
    for i, (t, a, L, r) in enumerate(((0.12, 10, 0.1, 0.02), (0.205, -13, 0.135, 0.026), (0.3, 14, 0.105, 0.021), (0.4, -9, 0.14, 0.027), (0.5, 15, 0.1, 0.021), (0.6, -10, 0.085, 0.018), (0.7, 13, 0.075, 0.0165), (0.8, -6, 0.06, 0.0135))):
        p = BODY.at(a, t, 0.012); n = unit(*(BODY.at(a * 1.6, t, 0.12) - BODY.at(a, t, 0))); T = unit(*(BODY.at(0, t + 0.02) - BODY.at(0, t - 0.02)))
        berg(b, f"berg{i}", p, n + T * 0.62, L, r, "body", i + 1)
        for j, (dt, da, g_) in enumerate(((0.035, 16, 0.5), (-0.03, -20, 0.42))):
            q = BODY.at(a + da * np.sign(a), t + dt, 0.014); berg(b, f"chip{i}{j}", q, n + T * (0.5 + 0.3 * j) + np.array([0.3 * np.sign(a), 0, 0]), L * g_, r * 0.6, "body", i * 3 + j + 20)
    for i, (t, a) in enumerate([(t, a) for t in np.linspace(0.14, 0.76, 5) for a in (-30, 29)]):
        p = BODY.at(a + g.uniform(-5, 5), t + g.uniform(-0.02, 0.02), 0.016); T = unit(*(BODY.at(0, t + 0.02) - BODY.at(0, t - 0.02))); n = unit(*(BODY.at(a, t, 0.1) - BODY.at(a, t, 0)))
        fang(b, f"rime{i}", p, n * 0.8 + T, 0.036 * g.uniform(0.8, 1.2) * (1 - 0.35 * t), 0.0115, "body", (0, 0, 0), ("#BCD7E7", "#D5E5EF", "#E6EFF6"), m=5)


SKIN = [(0.0, "#88B2D0"), (0.35, ICE), (0.75, ICELT), (1.0, "#DCEFF5")]


def add_fins(b):
    R = px(400, 470, 0.112)
    torn(b, "flipper", [R - (0.03, 0.0, -0.03), R + (0.02, 0.012, -0.03), R + (0.068, 0.045, -0.085), R + (0.112, 0.09, -0.137), R + (0.152, 0.138, -0.19)], [0.034, 0.045, 0.054, 0.05, 0.034, 0.003], (0.42, -0.72, 0.5), SKIN, "fin{s}", (0.52, 0.72, 0.87), (0.6, 0.8, 0.92), thick=0.032, mirror=True, seed=2)
    Q = px(655, 480, 0.092); c = np.array([bend(Q[1]), 0, 0])
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        torn(b, f"hind{s}", [Q * m + c - np.array((0.02 * s, 0, -0.02)), Q * m + c + np.array((0.03 * s, 0.025, -0.026)), Q * m + c + np.array((0.066 * s, 0.075, -0.06)), Q * m + c + np.array((0.098 * s, 0.12, -0.088))], [0.026, 0.034, 0.038, 0.026, 0.003], (0.42 * s, -0.6, 0.62), SKIN, "body", (0.6, 0.82), (0.7,), thick=0.024, n=44, nv=9, seed=5 + s)
    # the tail's fan: five torn blades spread from its end, broad to both cameras
    o = BODY.P[-1]; e = np.array([0.86, 0.5, 0.0]); z = np.array([0, 0, -1.0])
    for i, (a, L, w) in enumerate(((-54, 0.11, 0.026), (-28, 0.108, 0.027), (-2, 0.1, 0.026), (23, 0.112, 0.028), (47, 0.112, 0.027))):
        q = math.radians(a); d = z * math.cos(q) + e * math.sin(q); f = np.cross(e, z)
        torn(b, f"fluke{i}", [o - d * 0.02 + f * 0.003 * (i % 2), o + d * L * 0.4 + f * 0.004 * (i % 2), o + d * L * 0.75 + z * 0.008, o + d * L + z * 0.024], [0.013, w, w * 0.9, 0.002], (0.5, -0.86, 0.1), SKIN, "tail", (0.62, 0.84), (0.7, 0.9), thick=0.017 - 0.002 * (i % 2), n=40, nv=9, seed=i + 9)


# ==== the head ==================================================================================================================
class Helm(FishHead):
    TOP = [(-0.965, 0.33, 0.15, 0.17), (-0.88, 0.43, 0.13, 0.215), (-0.74, 0.535, 0.09, 0.262), (-0.6, 0.575, 0.045, 0.292), (-0.45, 0.6, 0.0, 0.31), (-0.28, 0.61, -0.03, 0.315)]
    LOW = [(-0.95, -0.085, -0.18, 0.16), (-0.84, -0.095, -0.25, 0.215), (-0.7, -0.075, -0.255, 0.262), (-0.5, -0.02, -0.215, 0.29), (-0.3, 0.03, -0.16, 0.295)]

    def hd(self, X, Y):
        """The drawing's head enlarged three times (a corner at 100, 240)."""
        return self.o[1] + (X - 970) / 920 * self.L, self.o[2] + (720 - Y) / 920 * self.L


def add_head(b, H):
    H.masses("#326394", "#2C5A86", MAW, square=2.7); b.add("nape", ell(H.at(0, -0.17, 0.27), (0.31 * H.L, 0.19 * H.L, 0.355 * H.L)), JOINT, "head"); H.hollow()


def add_plates(b, H, tree):
    def turned(u, v, l):                                              # cast from ahead of the side, as the helm narrows to its snout
        return at0(u, v, l)
    at0 = side(tree); hd = H.hd
    def plate(name, P, lift, colour, mirror=True, sunk=0.014, bone="head"):
        O = [hd(*p) for p in P]; V, F = cutout(at0, O, lift, sunk, 0.02); b.add(name, (V, F), None, bone, tint=ex.lit(V, F, colour, (0.45, -0.25, 0.85)), fuse=False, mirror=mirror, surface="shell")
    mid, low = (BLUEDK, BLUE, BLUELT), ("#336A98", "#4A86B2", "#6FA8CC")
    plate("brow", [(78, 478), (84, 402), (150, 345), (300, 248), (400, 222), (520, 262), (655, 296), (690, 350), (682, 402), (570, 384), (490, 402), (420, 396), (345, 448), (290, 486), (250, 476), (150, 478)], 0.0095, mid)
    plate("lip", [(66, 505), (110, 494), (250, 500), (300, 520), (420, 588), (400, 620), (310, 610), (250, 590), (120, 585), (74, 590)], 0.0065, low)
    plate("cheek", [(318, 512), (470, 505), (500, 432), (580, 412), (690, 470), (792, 560), (795, 590), (690, 690), (630, 702), (480, 606)], 0.0095, low)
    plate("chin", [(150, 812), (270, 800), (330, 780), (440, 764), (436, 800), (395, 890), (290, 925), (205, 915), (160, 870)], 0.0065, low, bone="head")
    plate("chinback", [(470, 768), (560, 742), (670, 742), (640, 830), (580, 872), (430, 890)], 0.0065, low, bone="head")
    plate("crown", [(448, 212), (540, 192), (640, 232), (700, 282), (690, 310), (600, 268)], 0.004, ("#1F456A", "#2C5780", "#3B6C96"))
    # the seams between them, dark
    p3 = lambda P: [np.array([0.085, *hd(*q)]) for q in P]
    line(b, tree, "seambrow", p3([(80, 492), (160, 490), (258, 494), (300, 500), (345, 462), (425, 402), (500, 408), (575, 398), (690, 415), (705, 350), (662, 284)]), 0.0032, JOINT, "head", mirror=True, n=40, lift=0.0085)
    line(b, tree, "seamcheek", p3([(300, 516), (400, 575), (490, 622), (625, 716), (700, 700), (806, 590), (780, 530), (700, 460)]), 0.0032, JOINT, "head", mirror=True, n=40, lift=0.0085)
    y, z = hd(400, 464); b.add("socket", cutout(so.Face(tree, (0.08, y, z), (0.74, -0.66, 0.14)).at, so.oval(0.0275, 0.0265, n=24), 0.0118, 0.012, 0.012), JOINT, "head", fuse=False, mirror=True, surface="shell")
    # the crown between the brows, one plate over both
    def top(u, v, l):
        P = []
        for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            q = tree.ray_cast((a, c, 0.9), (0, 0, -1)); P.append(np.array(q[0]) + np.array(q[1]) * h)
        return np.array(P)
    y0, y1 = hd(110, 0)[0], hd(640, 0)[0]; w = H.L * H.w
    b.add("crownplate", cutout(top, [(-0.1 * w, y0), (0.1 * w, y0), (0.2 * w, y0 * 0.6 + y1 * 0.4), (0.235 * w, y1), (-0.235 * w, y1), (-0.2 * w, y0 * 0.6 + y1 * 0.4)], 0.0088, 0.014, 0.02), BLUE, "head", fuse=False, surface="shell")


def weigh(P, W, bi):
    """The long back bends toward its tail along its length, and passes to the head within the helm."""
    L = BODY.P; j = np.concatenate([((P[a:a + 4000, None] - L[None]) ** 2).sum(2).argmin(1) for a in range(0, len(P), 4000)]); hd = W[:, bi["head"]] / np.maximum(W.sum(1), 1e-9)
    t = 0.75 * smoothstep(50, 100, j); R = np.zeros_like(W); R[:, bi["head"]] = hd; R[:, bi["tail"]] = (1 - hd) * t; R[:, bi["body"]] = (1 - hd) * (1 - t)
    return R


def glacichthys(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    H = Helm(b, (0, -0.078, 0.334), 0.262, 1.06)
    add_body(b); add_head(b, H); tree = ab.only(b, ("skull", "jaw", "gullet"), 0.006)
    add_frost(b); add_plates(b, H, tree)
    H.collar(("#24486C", "#34668F", "#4E86B0"), seam="#17324D", mid=0.25, up=0.375, down=0.4, half=0.335, back=[(-1, -0.2), (-0.6, -0.1), (0.0, 0.0), (0.7, -0.03), (1, -0.1)])
    H.teeth([(-0.94, 0.2), (-0.8, 0.23)], [(-0.93, 0.16), (-0.72, 0.17), (-0.6, 0.08)], BONE, r=0.03)
    b.add("tongue", ell(H.at(0, -0.6, -0.05), (0.15 * H.L, 0.24 * H.L, 0.04 * H.L)), "#2B587E", "head", fuse=False, surface="skin")
    k.weigh = weigh; cling(b, voxel=0.0058, smooth=3, band=0.005, wband=0.03)
    P, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(P.tolist(), F)
    add_fins(b); b.build(name="fins")
    disc = lambda r, c=(0, 0), n=16: so.oval(r, r, c, n=n); y, z = H.hd(400, 464)
    ex.eyes_of(b, skin, (0.08, y, z), (0.74, -0.66, 0.14), (0.0215, 0.0215), [(-1, -0.12), (-0.62, 0.2), (0.0, 0.56), (0.62, 0.84), (0.95, 0.42), (1, -0.05), (0.72, -0.7), (0, -0.98), (-0.72, -0.7)], [(None, EYE, None), (disc(0.4, (-0.08, -0.05)), INK, None), (disc(0.15, (-0.2, 0.14), 9), "#FFFFFF", None)], INK, brow=(0.1, 0.55), line=0.26, rim=1.25, fine=0.008, base=0.0112, shut="#A9D6E8")
    k.export(out)


if __name__ == "__main__":
    glacichthys(*args())
