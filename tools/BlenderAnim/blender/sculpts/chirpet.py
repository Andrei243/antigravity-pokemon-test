# Chirpet (Greierel, Carpathia No. 10015), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chirpet.py -- <the export's Chirpet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10015-Chirpet.jpg) and its brief (CP-dex-1, "15. Chirpet: a
# cricket"): a young green cricket. A big round head with wide dark eyes, short brows, yellow cheeks and an open laugh;
# two long feelers thrown up and swept back over it; a green collar, a yellow belly in rings under a dark green back; two
# leaf-shaped wing cases, dark, ribbed like a file and edged in yellow, raised off the back; one small hand laid on them as
# if tuning up, the other at the breast; two slender forelegs, and the great hind legs with a drumstick of a thigh, a high
# knee and a toothed shin.
#
# The insects of this line of scripts are laid out on their pictures here: Page.at(px, py, d) is the picture's pixel px, py,
# d pixels behind the picture's own plane, which faces the game's front camera, so that both cameras see the creature as it
# was drawn. rod (a jointed limb with a colour for every point), vane (a wing cut to an outline of the picture, its veins
# painted flush) and barrel (a body part from its rows) are taken through sibling("chirpet") by the ladybird, the bee queen,
# the fireflies and the cave spiders.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

lu = sibling("lupling")
m = lu.mu
Frame, Fur, loft, mix, ramp, build, tint, eyes, iris = lu.Frame, lu.Fur, m.loft, m.mix, m.ramp, m.build, m.tint, lu.eyes, lu.iris
R_, B_ = np.array((0.853, 0.522, 0.0)), np.array((-0.522, 0.853, 0.0))          # across the picture, and into it


# ==== the frame ==============================================================================================================
def tone(c, n):
    return np.tile(srgb(c), (n, 1)) if isinstance(c, str) else np.array(c, float)


def line_far(q, L):
    """How far each place q (N x 2) lies from a line drawn through the points L."""
    L = np.array(L, float); g = L[1:] - L[:-1]
    f = np.clip(((q[:, None] - L[None, :-1]) * g).sum(2) / ((g * g).sum(1) + 1e-12), 0, 1)
    return np.linalg.norm(q[:, None] - L[None, :-1] - f[..., None] * g, axis=2).min(1)


def curve(L, n=33):
    """A smooth line through the picture's points."""
    return spline([(a, b, 0) for a, b in L], n=n)[:, :2]


class Page:
    """The picture's own plane: U the size of a pixel, cx the pixel over the skeleton's middle, floor the ground's."""

    def __init__(self, k, U, cx, floor):
        self.k, self.U, self.cx, self.floor = k, U, cx, floor
        k.SCALE = U * 1000

    def at(self, px, py, d=0.0):
        return (R_ * (px - self.cx) + B_ * d + np.array((0, 0, self.floor - py))) * self.U

    def on(self, P):
        """Places of the model as pixels of the picture, and how far behind it."""
        P = np.asarray(P, float) / self.U
        return P @ R_ + self.cx, self.floor - P[:, 2], P @ B_

    def way(self, x, y, d=0.0):
        return unit(*(R_ * x + B_ * d - np.array((0, 0, 1.0)) * y))

    def barrel(self, name, rows, colour, bone, side=None, seg=26, sq=2.0, fuse=True, ref=None):
        """A body part: rows of (px, py, d, half its width into the picture, how far down, how far up)."""
        s = -B_ if side is None else side; u = (0, 0, 1) if ref is None else ref
        shp = loft([(self.at(x, y, d), w * self.U, a * self.U, b * self.U) for x, y, d, w, a, b in rows], u, side=tuple(s), seg=seg, sq=sq)
        if fuse:
            self.k.add(name, shp, colour, bone)
        return shp

    def rod(self, name, pts, colour, bone, seg=9, per=7, soft=1, fuse=False, share=None, tip=True, both=None, surface="shell", squash=None):
        """A limb through joints (px, py, d, half its thickness): straight from one to the next, the corners a little soft.
        colour: one, or f(j, V) with j each point's place in joints. squash: how deep it is into the picture against its height."""
        P = np.array([self.at(*p[:3]) for p in pts]); r = np.array([p[3] for p in pts], float) * self.U; n = len(P)
        t = np.concatenate([np.linspace(i, i + 1, per, endpoint=False) for i in range(n - 1)] + [[n - 1.0]])
        i = np.minimum(t.astype(int), n - 2); f = (t - i)[:, None]; Q = P[i] * (1 - f) + P[i + 1] * f; g = np.interp(t, np.arange(n), r)
        for _ in range(soft):
            Q[1:-1] = Q[1:-1] * 0.5 + 0.25 * (Q[2:] + Q[:-2]); g[1:-1] = g[1:-1] * 0.6 + 0.2 * (g[2:] + g[:-2])
        V, F = outward(tube(Q, g, seg=seg, per=1))
        near = np.argmin(((V[:, None] - Q[None]) ** 2).sum(2), 1); j = t[near]
        if squash is not None:
            d = (V - Q[near]) @ B_; V = V + np.outer(d * (squash - 1), B_)
        if fuse:
            self.k.add(name, (V, F), colour, bone); return
        c = colour(j, V) if callable(colour) else tone(colour, len(V))
        tint(self.k, name, (V, F), c, bone, share=share, surface=surface)

    def vane(self, name, outline, axis, depth, colour, bone, nu=64, nv=30, thick=2.6, belly=0.0, share=None, surface="glass", fit=True, puff=None):
        """A wing cut to an outline drawn on the picture (its points in order), from axis[0], its root, to axis[1]. depth(px, py):
        how far behind the picture it lies; belly: how far it bows toward the front; colour(x, y, edge): a colour for each point
                from its pixel and how far in from the outline it lies. One plate, everything on it painted flush. puff: (toward the front,
        toward the back, how far in from the rim) swells it to a cushion."""
        O = spline([(a, b, 0) for a, b in list(outline) + [outline[0]]], n=241)[:-1, :2] if fit else np.array(outline, float)
        a, b = np.array(axis[0], float), np.array(axis[1], float); D = b - a; L = np.linalg.norm(D); D /= L; X = np.array((-D[1], D[0]))
        p, q = (O - a) @ D, (O - a) @ X; lo, hi = p.min(), p.max(); e = np.linspace(0, 1, nu); e = 0.45 * e + 0.55 * (0.5 - 0.5 * np.cos(np.pi * e)); s = lo + (hi - lo) * (0.002 + 0.996 * e)
        p2, q2 = np.roll(p, -1), np.roll(q, -1); A, Z = np.zeros(nu), np.zeros(nu)
        for i, v in enumerate(s):
            c = np.nonzero((p - v) * (p2 - v) <= 0)[0]; w = q[c] + (q2[c] - q[c]) * np.where(p2[c] == p[c], 0, (v - p[c]) / np.where(p2[c] == p[c], 1, p2[c] - p[c])); A[i], Z[i] = w.min(), w.max()
        v = np.linspace(0, 1, nv); G = a + s[:, None, None] * D + (A[:, None] + (Z - A)[:, None] * v)[..., None] * X; x, y = G[..., 0], G[..., 1]
        d = depth(x, y) * np.ones_like(x) - belly * np.sin(np.pi * v)[None] * np.sin(np.pi * np.clip(e, 0, 1))[:, None]
        M = (R_ * (x - self.cx)[..., None] + B_ * d[..., None] + np.array((0, 0, 1.0)) * (self.floor - y)[..., None]) * self.U
        N = np.cross(np.gradient(M, axis=0), np.gradient(M, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); N *= np.sign((N @ -B_).sum() + 1e-9)
        xy = np.stack([x.ravel(), y.ravel()], 1); edge = line_far(xy, np.vstack([O, O[:1]])); h = thick * self.U * 0.5; g1 = g2 = 0
        if puff is not None:
            w = np.sqrt(1 - (1 - np.clip(edge / puff[2], 0, 1)) ** 2).reshape(nu, nv, 1); g1, g2 = -B_ * w * puff[0] * self.U, B_ * w * puff[1] * self.U
        V = np.vstack([(M + N * h + g1).reshape(-1, 3), (M - N * h + g2).reshape(-1, 3)]); o = nu * nv; I = np.arange(o).reshape(nu, nv); F = []
        for i in range(nu - 1):
            for j in range(nv - 1):
                f = [int(I[i, j]), int(I[i + 1, j]), int(I[i + 1, j + 1]), int(I[i, j + 1])]; F += [f, [t + o for t in f[::-1]]]
        rim = [int(t) for t in np.concatenate([I[:, 0], I[-1, 1:], I[-2::-1, -1], I[0, -2:0:-1]])]
        F += [[rim[i], rim[i - 1], rim[i - 1] + o, rim[i] + o] for i in range(len(rim))]
        c = colour(xy[:, 0], xy[:, 1], edge)
        shp = outward((V, F)); tint(self.k, name, shp, np.vstack([c, c]), bone, share=share, surface=surface)
        return shp


def within(x, y, poly, soft=2.0, fit=True):
    """1 inside a patch drawn on the picture by its points, eased over its edge."""
    O = spline([(a, b, 0) for a, b in list(poly) + [poly[0]]], n=8 * len(poly))[:, :2] if fit else np.array(list(poly) + [poly[0]], float)
    q = np.stack([x, y], 1); d = line_far(q, O); a, b = O[:-1], O[1:]; hit = (a[None, :, 1] > q[:, None, 1]) != (b[None, :, 1] > q[:, None, 1])
    at = a[None, :, 0] + (q[:, None, 1] - a[None, :, 1]) * (b[:, 0] - a[:, 0]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]); return inside(np.where((hit & (q[:, None, 0] < at)).sum(1) % 2 == 1, -d, d), soft)


def feather(a, b, w, teeth, thin=0.34):
    """The outline of a feeler from a to b with teeth down both sides, each leaning toward its tip."""
    a, b = np.array(a, float), np.array(b, float); D = b - a; n = np.array((-D[1], D[0])) / np.linalg.norm(D); side = []
    for i in range(teeth):
        t0, t1 = (0.12 + 0.88 * q / teeth for q in (i, i + 1)); g = w * (math.sin(math.pi * min(0.97, 0.22 + 0.72 * t1)) ** 0.7); side += [(t0, g * thin), (t1 - 0.012, g)]
    side = [(0.0, w * 0.2), (0.11, w * 0.2)] + side
    return [tuple(a + D * t + n * h) for t, h in side] + [tuple(b + D * 0.05)] + [tuple(a + D * t - n * h) for t, h in side[::-1]]


def veins(base, vein, lines, wide=3.2, rim=4.5, blots=(), blot=None, soft=1.6):
    """A clear wing's colours: its veins and its rim, and blots (px, py, half width, half height, turn) of another tone."""
    L = [curve(l) for l in lines]
    def f(x, y, edge):
        q = np.stack([x, y], 1); c = tone(base, len(x))
        for a, b, w, h, t in blots:
            t = math.radians(t); u, v = (x - a) * math.cos(t) + (y - b) * math.sin(t), -(x - a) * math.sin(t) + (y - b) * math.cos(t); c = mix(c, blot, inside(np.hypot(u / w, v / h) - 1, 0.25))
        for l in L:
            c = mix(c, vein, inside(line_far(q, l) - wide / 2, soft))
        return mix(c, vein, inside(edge - rim, soft))
    return f


def glossy(dark="#33201E", low="#5B4A44", ring=None, glint=(-0.2, 0.42, 0.3), second=(0.3, -0.52, 0.13), white="#FFFFFF"):
    """A young insect's eye: dark, a little light at its foot, one large glint and a small one."""
    def look(u, v):
        c = mix(tone(dark, len(u)), low, 0.8 * smoothstep(-0.25, -0.8, v) * inside(np.hypot(u, v) - 0.82, 0.08))
        if ring is not None:
            c = mix(c, ring, smoothstep(0.86, 0.93, np.hypot(u, v)))
        for a, b, r in (glint, second):
            c[np.hypot(u - a, v - b) < r] = srgb(white)
        return c
    return look


ROUND = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]


# ==== the cricket ============================================================================================================
GREEN, GREENL, GREEND, COLLAR, BACK, YELLOW, OLIVE, INK = "#96D44A", "#AEE24B", "#62A640", "#88CC46", "#3C8440", "#E6EA50", "#9DB23C", "#25401F"
CASE, CASED, RIB, EDGE, SHIN, BROW, CHEEK = "#43893C", "#2F6A35", "#9AD65C", "#F2D344", "#7CC244", "#3F7F36", "#F0F56A"
SLOPE = 0.9


def chirpet(src, out):
    k = Kit(src, coat="skin"); g = Page(k, 0.00072, 472, 855); at, U = g.at, g.U; mid = lambda x: SLOPE * (x - 472)
    side = unit(*(R_ * SLOPE - B_)); V = 0.0040
    # ---- the head, a big ball a little broad at the cheeks, on a green collar; the belly in one long drop
    F = Frame(k, at(384, 441, mid(384) - 6), 116 * U, yaw=13, pitch=0)
    F.add("head", ell((0, 0, 0.04), (1.0, 0.96, 0.93), sub=5), GREENL); F.add("jowl", ell((0, -0.06, -0.2), (0.96, 0.9, 0.74)), GREENL)
    g.barrel("collar", [(402, 520, mid(402), 48, 50, 50), (424, 560, mid(424), 66, 62, 62), (452, 594, mid(452), 72, 66, 66), (478, 612, mid(478), 66, 60, 64)], COLLAR, "body", side=side)
    R = [(452, 622, 58, 54, 58), (505, 645, 72, 72, 72), (560, 655, 74, 74, 74), (612, 662, 62, 60, 64), (650, 668, 40, 38, 44), (676, 672, 16, 15, 18)]
    g.barrel("belly", [(x, y, mid(x), w, a, b) for x, y, w, a, b in R], YELLOW, "body", side=side)
    # ---- the face
    F.patch((-0.02, -0.9, -0.42), (-0.02, -1, -0.24), (0.27, 0.19), laugh, outline=LAUGH, eps=0.0014, rings=10, segs=44)
    F.patch((0.44, -0.8, 0.5), (0.44, -0.8, 0.5), (0.13, 0.062), BROW, both=True, eps=0.0014, up=(0.24, 0, 1))
    F.patch((0.76, -0.6, -0.4), (0.76, -0.6, -0.36), (0.135, 0.1), CHEEK, both=True, eps=0.0014)
    # ---- the feelers, thrown up from the brow and swept back
    fe = lambda j, P: mix(tone(GREEN, len(P)), "#C3E07C", 0.55 * smoothstep(1, 6, j))
    g.rod("feelerR", [(x, y, d, r) for (x, y), d, r in zip(curve([(408, 356), (430, 312), (474, 274), (536, 252), (606, 256), (676, 284), (744, 318), (804, 336), (852, 331)], 15), np.linspace(-100, 60, 15), np.linspace(7.5, 3.6, 15))], fe, "head", per=3, soft=2)
    g.rod("feelerL", [(x, y, d, r) for (x, y), d, r in zip(curve([(352, 348), (361, 298), (388, 256), (434, 233), (490, 234), (546, 262), (602, 300), (652, 321), (690, 318)], 15), np.linspace(-90, 170, 15), np.linspace(7.5, 3.6, 15))], fe, "head", per=3, soft=2)
    # ---- the wing cases: ribbed like a file, edged in yellow
    comb = lambda a, b, n, w0, w1: [((x - w0 * dx, y - w0 * dy), (x + w1 * dx, y + w1 * dy)) for dx, dy in [np.array((-(b[1] - a[1]), b[0] - a[0])) / math.hypot(b[0] - a[0], b[1] - a[1])] for x, y in np.linspace(a, b, n)]     # the file's ribs, square to the case's length
    ribs = comb((542, 536), (690, 440), 8, 27, 14)
    g.vane("caseR", [(494, 586), (506, 546), (532, 502), (574, 460), (632, 422), (690, 403), (724, 406), (733, 428), (716, 474), (676, 528), (618, 572), (556, 591)], ((497, 585), (727, 408)), lambda x, y: mid(x) * 0.55 - 34 - 0.10 * (585 - y), case(ribs, ((520, 580), (600, 556), (668, 508), (712, 440)), 1), "body", nu=70, nv=36, thick=9, belly=16, surface="shell")
    ribs = comb((522, 494), (598, 410), 6, 20, 14)
    g.vane("caseL", [(486, 545), (504, 486), (536, 430), (580, 388), (612, 374), (625, 390), (618, 430), (592, 480), (552, 528), (512, 560)], ((492, 552), (618, 378)), lambda x, y: mid(x) * 0.7 + 34 + 0.16 * (550 - y), case(ribs, ((560, 512), (600, 452), (616, 398)), 1), "body", nu=60, nv=32, thick=9, belly=-14, surface="shell")
    # ---- the legs: the great hind pair, the slender forelegs, and two small arms
    leg = lambda dark: (lambda j, P: mix(tone(GREEN, len(P)), SHIN if not dark else GREEND, smoothstep(3.6, 4.2, j)))
    thigh = [(0, 30), (0.12, 42), (0.3, 45), (0.55, 31), (0.8, 19), (1.0, 15)]
    def hind(tag, bone, hip, knee, heel, foot):
        h, n, e = (np.array(q, float) for q in (hip, knee, heel)); T = [(*(h + (n - h) * t), r) for t, r in thigh] + [(*(n + (e - n) * t), r) for t, r in ((0.06, 14.5), (0.35, 11.5), (0.8, 11), (1.0, 10.5))] + [(*q, r) for q, r in foot]
        g.rod(f"hind{tag}", T, lambda j, P: mix(mix(tone(GREEN, len(P)), SHIN, smoothstep(5.0, 5.4, j)), GREEND, 0.9 * inside(np.abs(j - 5.15) - 0.16, 0.08)), bone, seg=14, soft=2)
        s = 1 if e[0] < n[0] else -1; w = unit(*(e - n))
        for i, t in enumerate((0.62, 0.8)):                                                       # the teeth down the back of the shin
            q = n + (e - n) * t; g.rod(f"tooth{tag}{i}", [(q[0] - 3 * s, q[1] - 5, q[2], 8.5), (q[0] - 27 * s, q[1] + 9, q[2], 1.6)], GREEND, bone, seg=6, per=2, soft=0)
    hind("R", "hindR", (548, 664, 2), (752, 520, 118), (668, 826, 126), [((700, 843, 122), 9.5), ((736, 846, 118), 8.5), ((772, 848, 114), 5)])
    hind("L", "hindL", (584, 640, 168), (664, 524, 262), (602, 822, 250), [((630, 842, 246), 9.5), ((664, 846, 242), 8.5), ((694, 848, 238), 5)])
    def fore(tag, bone, P):
        g.rod(f"fore{tag}", P, lambda j, Q: mix(mix(tone(GREEN, len(Q)), SHIN, smoothstep(2.9, 3.1, j)), GREEND, 0.9 * inside(np.abs(j - 3.0) - 0.12, 0.06)), bone, seg=11)
        a, b = np.array(P[3], float), np.array(P[5], float)
        for i, t in enumerate((0.62, 0.8)):
            q = a + (b - a) * t; g.rod(f"spur{tag}{i}", [(q[0] - 2, q[1] - 5, q[2], 7.5), (q[0] - 24, q[1] + 8, q[2], 1.6)], GREEND, bone, seg=6, per=2, soft=0)
    fore("R", "legR", [(488, 636, -46, 15), (494, 664, -58, 20), (506, 696, -70, 17), (513, 716, -76, 12.5), (506, 762, -80, 11.5), (494, 820, -84, 10), (504, 840, -92, 12), (512, 846, -100, 9)])
    fore("L", "legL", [(394, 640, -28, 15), (380, 664, -34, 19), (362, 692, -40, 16), (350, 712, -44, 12.5), (348, 762, -46, 11.5), (344, 826, -48, 10), (322, 844, -56, 10), (300, 847, -62, 8)])
    def arm(tag, P, up):
        g.rod(f"arm{tag}", P, lambda j, Q: mix(tone(GREENL, len(Q)), GREEND, 0.8 * inside(np.abs(j - 2) - 0.07, 0.05)), "body", seg=10)
        q = np.array(P[-1], float)
        for i, (a, b) in enumerate(up):
            g.rod(f"finger{tag}{i}", [(q[0], q[1], q[2], 7), (q[0] + a, q[1] + b, q[2] - 2, 5)], GREENL, "body", seg=7, per=2, soft=0)
    arm("R", [(474, 552, -62, 12), (506, 546, -86, 16), (538, 530, -84, 11), (549, 498, -84, 11.5), (561, 466, -82, 9.5)], ((-13, -10), (-2, -17), (12, -12)))
    arm("L", [(362, 572, -62, 12), (350, 606, -96, 15), (346, 638, -118, 11), (372, 630, -136, 11.5), (400, 612, -142, 9.5)], ((12, -9), (16, 1), (11, 9)))

    def skin(P, C):
        x, y, d = g.on(P); c = np.array(C); q = F.back(P); hd = inside(np.linalg.norm(q * (1, 1, 1.05), axis=1) - 1.06, 0.03)
        ax = np.interp(x, [r[0] for r in R], [r[1] for r in R]); up = (ax - y) / np.interp(x, [r[0] for r in R], [r[3] for r in R]); far = (d - mid(x)) / 74
        bod = (1 - hd) * smoothstep(-3.0, 5.0, (x - 430) * 0.62 + (y - 598) * 0.78 - 12 + 6 * np.abs(far))                     # behind the collar's edge
        belly = mix(tone(YELLOW, len(P)), "#A8C646", smoothstep(530, 620, x)); seam = np.min([np.abs(x + 0.25 * (y - 650) - s) for s in (486, 520, 554, 588, 622, 652)], 0)
        belly = mix(belly, OLIVE, inside(seam - 1.7, 1.6)); belly = mix(belly, BACK, inside(0.16 - up, 0.05)); belly = mix(belly, "#4C9440", inside(np.abs(up - 0.16) - 0.05, 0.03) * 0.6)
        c = mix(c, belly, bod); c = mix(c, GREEND, 0.85 * (1 - hd) * inside(np.abs((x - 430) * 0.62 + (y - 598) * 0.78 - 10 + 6 * np.abs(far)) - 4.5, 4.0))
        c = mix(c, GREEND, 0.55 * (1 - hd) * (1 - bod) * smoothstep(0.5, 0.95, -far + 0.0)); c = mix(c, "#7DBF3C", 0.7 * hd * smoothstep(-0.55, -0.95, q[:, 2]))
        return mix(c, "#BFEA6C", 0.6 * hd * inside(np.hypot((q[:, 0] + 0.1) / 0.32, (q[:, 1] + 0.28) / 0.26) - 1, 0.12) * (q[:, 2] > 0.4))
    build(k, skin, voxel=V, smooth=3, band=0.003, wband=0.02)
    eyes(k, F, (0.52, -0.84, 0.02), (0.52, -0.86, 0.02), (0.285, 0.325), ROUND, glossy(), GREENL, INK, lift=0.0018, line=0.15, shut=1.0)
    k.export(out)


def case(ribs, gold, way):
    """A wing case's colours: dark, its ribs pale, a yellow edge down its lower side."""
    G = curve(gold)
    def f(x, y, edge):
        q = np.stack([x, y], 1); c = tone(CASE, len(x)); c = mix(c, CASED, 0.8 * inside(edge - 12, 5))
        for r in ribs:
            c = mix(c, RIB, inside(line_far(q, r) - 3.4, 2.0))
        a, b = np.array(G[0]), np.array(G[-1]); low = ((x - a[0]) * (b[1] - a[1]) - (y - a[1]) * (b[0] - a[0])) < 40
        c = mix(c, EDGE, inside(edge - 17, 2.5) * low * smoothstep(-20, 10, (x - G[0][0])))
        return mix(c, "#1F4A27", inside(edge - 3.4, 1.4))
    return f


LAUGH = [(-1.0, 0.62), (-0.55, 0.42), (0.0, 0.34), (0.55, 0.46), (1.0, 0.8), (0.86, 0.1), (0.55, -0.55), (0.1, -0.95), (-0.35, -0.85), (-0.72, -0.3)]


def laugh(u, v):
    c = tone("#6E2420", len(u)); c[np.hypot((u - 0.08) / 0.52, (v + 0.78) / 0.62) < 1] = srgb("#F08B86"); return c


if __name__ == "__main__":
    chirpet(*args())
