# Dunaroi, the great delta dune (Carpathia No. 10173), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dunaroi.py -- <the export's Dunaroi.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10173-Dunaroi.jpg) and its brief: Dunel grown old. The same sand
# (dunel.py: its Dune, whose folds are real lips), now a huge low beast at rest: a blunt head as broad as its body, heavy
# folds over sleepy, half-shut eyes with bags under them, a long sagging mouth between jowls; forearms in rings of sand on
# broad soft paws with one cleft; its back a ridge of deep terraces that fall away along the flanks, over scoops the wind
# has pressed in rows; a thick tail brought round to +X. On the ridge stand five windswept old trees, their trunks
# bent, forked and gnarled, roots gripping the sand, crowns of many small layered clouds of leaves, and between them moss,
# grass, tongues of fern and vines that hang down over the folds.
#
# The picture is the game's own front view, so its lines and its trees are laid out in its pixels (VIEW). The body is drawn
# a little shorter from nose to tail than the picture has it, or the long beast would be small in the game's cell.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, srgb, smoothstep, unit, outward, spline, frames, tube, spread, sibling, args

du = sibling("dunel"); gr = sibling("grotle")
Dune, ramp, mix, share, round_table, signed = du.Dune, du.ramp, du.mix, du.share, du.round_table, gr.signed
INK = du.INK
TONES = SAND, LIT, SHADE, DEEP = "#DFBC7B", "#F0D79C", "#B78E54", "#8C683A"                       # Dunel's sand, darker with age
CREASE = "#7E5D33"
BARK, BARKLT, BARKDK = "#574733", "#7D6B52", "#33281B"
LEAF = [(-1.0, "#222A15"), (-0.35, "#333E20"), (0.1, "#465329"), (0.5, "#5A6A33"), (1.0, "#758647")]
FERN = [(0.0, "#36431F"), (0.45, "#53652C"), (1.0, "#7A8E47")]

SIZE, Q = 2.4, 0.00165
VIEW = gr.Photo(31.5, 10.5, Q, 474, 797)
d3 = lambda pts: [(X / 2 + 40, Y / 2 + 460) for X, Y in pts]


# ==== the plain body: one low mound, blunt in front, its ridge drawn back =================================================
PROFILE = [(0, .845), (.1, .842), (.22, .828), (.35, .795), (.5, .745), (.66, .675), (.80, .575), (.92, .45), (.985, .34), (1.0, .26), (.985, .17), (.93, .09), (.84, .04), (.72, .012), (.6, .0)]
LINE = spline([(r * .5, 0, z) for r, z in PROFILE], n=400); SPAN = float(np.linalg.norm(np.diff(LINE, axis=0), axis=1).sum())


def ridge(z):
    return .08 * smoothstep(.3, .8, z)


def dune(th, t):
    f = np.clip(np.asarray(t, float) / SPAN, 0, 1) * 399; s, z = np.interp(f, np.arange(400), LINE[:, 0]) / .5, np.interp(f, np.arange(400), LINE[:, 2]); c, q = np.cos(th), np.sin(th)
    s = np.where(c < 0, s + (s ** .7 - s) * smoothstep(0, .5, -c), s); R = (np.abs(q / .46) ** 2.5 + np.abs(c / np.where(c > 0, .58, .62)) ** 2.5) ** (-1 / 2.5); y = -R * c * s + ridge(z); return np.stack([R * q * s, y, z * (1 - .1 * smoothstep(0, .6, y))], -1)


# the lips from the crown down, in degrees round from the front (+X first), height and depth: the front as the picture has
# them, the far side and the back carried round. Where a depth is nought two folds have run into one.
LIPS = [
    [(-52, .775, .014), (-25, .825, .02), (0, .828, .02), (18, .815, .016), (34, .79, .01), (62, .78, .008), (85, .72, .012), (107, .61, .022), (135, .53, .024), (158, .60, .016), (180, .63, .022), (204, .58, .024), (226, .53, .012), (246, .62, .008), (268, .73, .012), (290, .78, .014)],
    [(-52, .735, .022), (-30, .785, .024), (-14, .798, .022), (4, .785, .02), (25, .745, .018), (38, .715, .012), (62, .725, .0), (85, .64, .0), (107, .55, .0), (135, .485, .004), (158, .52, .022), (180, .555, .026), (202, .50, .014), (226, .475, .0), (246, .54, .0), (268, .66, .0), (288, .715, .012)],
    [(-53, .69, .026), (-30, .745, .028), (-6, .757, .028), (10, .745, .026), (24, .715, .022), (38, .68, .016), (55, .66, .02), (74, .585, .03), (93, .485, .034), (118, .43, .034), (138, .415, .028), (158, .42, .022), (180, .46, .034), (203, .41, .034), (226, .405, .028), (246, .44, .032), (268, .50, .034), (288, .60, .03)],
    [(-53, .62, .028), (-28, .695, .032), (-9, .705, .032), (5, .695, .03), (18, .655, .03), (29, .61, .026), (40, .585, .014), (55, .585, .0), (74, .53, .0), (93, .44, .0), (118, .39, .0), (138, .38, .0), (158, .355, .02), (180, .37, .026), (203, .345, .010), (226, .37, .0), (246, .40, .0), (268, .455, .0), (290, .54, .012)],
    [(-54, .515, .022), (-32, .60, .034), (-16, .635, .036), (-3, .635, .036), (9, .605, .034), (20, .57, .032), (30, .535, .024), (40, .52, .008), (55, .52, .0), (74, .49, .0), (93, .405, .0), (118, .355, .0), (138, .345, .0), (158, .30, .004), (180, .29, .014), (203, .30, .016), (226, .335, .0), (246, .365, .0), (268, .42, .0), (290, .485, .008)],
    [(-44, .285, .010), (-36, .272, .022), (-28, .27, .03), (-17, .30, .032), (-10, .311, .032), (0, .306, .032), (9, .286, .032), (16, .283, .03), (22, .30, .022), (28, .335, .008), (40, .37, .0), (54, .385, .016), (66, .33, .032), (93, .275, .034), (125, .275, .034), (150, .245, .026), (180, .235, .014), (205, .235, .026), (232, .27, .034), (262, .275, .034), (288, .33, .028), (304, .34, .008)],
    [(-44, .235, .014), (-36, .238, .022), (-28, .235, .026), (-18, .245, .024), (-8, .268, .024), (4, .254, .026), (13, .235, .026), (20, .238, .024), (26, .27, .016), (32, .31, .006), (45, .30, .0), (66, .26, .0), (93, .20, .010), (125, .20, .014), (180, .17, .010), (232, .20, .012), (262, .20, .010), (300, .25, .0)],
    [(-40, .175, .014), (-23, .15, .02), (-14, .125, .02), (-3, .125, .02), (9, .145, .02), (18, .17, .018), (27, .215, .012), (40, .22, .0), (66, .16, .006), (93, .11, .016), (125, .105, .014), (180, .09, .010), (232, .105, .014), (270, .11, .014), (300, .17, .004)],
]
EYES = [d3([(643, 278)])[0], d3([(333, 262)])[0]]                                # the picture's pixels, the +X one first
LOOK, BIG = (11, -22), 0.00092                                                              # the degrees each stands round at; metres to a pixel of the drawing's double
#  the folds about the +X eye, from its middle in the doubled drawing's pixels, v up; the other eye's are these turned over
SOCKET = [(-78, 0), (-82, 44), (-58, 72), (-10, 84), (42, 70), (76, 38), (108, 20), (142, 20), (182, 54), (176, 24), (150, 2), (108, -8), (60, -6), (0, -14), (-48, -12)]
BAG = [(-66, -22), (-42, -58), (0, -86), (56, -104), (112, -92), (158, -52), (110, -64), (60, -70), (10, -58), (-26, -36), (-48, -14)]
UNDER = [(10, -118), (56, -124), (108, -110), (100, -122), (56, -138), (16, -130)]
BROW = [(-92, 132), (-40, 146), (24, 128), (66, 96), (24, 112), (-40, 128)]


def patch(k, D, name, p, n, half, paint, step, lift, out=0):
    """The skin again over a small place, in finer points: its own colour there with paint(C, u, v) laid on it (metres aside and up)."""
    n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); a, b = half; nu, nv = int(2 * a / step) + 1, int(2 * b / step) + 1; V, C, ok = [], [], []
    u, v = np.meshgrid(np.linspace(-a, a, nu), np.linspace(-b, b, nv), indexing="ij"); s = np.sqrt(np.clip(1 - 0.5 * (v / b) ** 2, 0, 1)), np.sqrt(np.clip(1 - 0.5 * (u / a) ** 2, 0, 1)); u, v = (u * s[0]).ravel(), (v * s[1]).ravel()
    rise = lift * (1.15 * smoothstep(1.0, .8, out * u / (a * s[0].ravel())) - .15) if out else np.full(len(u), lift)     # its side toward out sinks into the skin, or its edge is seen from behind
    for q, w, up in zip(u, v, rise):
        o = np.array(p) + x * q + y * w; h = D.fold.ray_cast(Vector(o + n * 0.3), Vector(-n)); g = h[0] is not None; ok.append(g); c = np.array(h[0]) if g else o; V.append(c + n * up); C.append(D.colour(h[2], c) if g else srgb(SAND))
    F = [[i * nv + j, i * nv + nv + j, i * nv + nv + j + 1, i * nv + j + 1] for i in range(nu - 1) for j in range(nv - 1)]; F = [f for f in F if all(ok[i] for i in f)]
    k.add(name, (np.array(V), F), paint(np.array(C), u, v), "under", fuse=False)


def crease(k, tree, name, L, r, colour=CREASE, view=None, n=16):
    """A line of the drawing pressed into the skin: a thin cord half sunk along it, fading at both ends. L: pixels."""
    P = np.array([(view or VIEW).hit(tree, X, Y)[0] for X, Y in spline([(*q, 0) for q in L], n=n)[:, :2]]); w = np.interp(np.linspace(0, 1, n), [0, .25, .75, 1], [.3, 1, 1, .3])
    k.add(name, outward(tube(P, r * w, seg=6, per=1)), colour, "under", fuse=False)


# ==== limbs ================================================================================================================
def limb(k, name, pts, radii, lips, bone, seed, n=24, cap=.55, size=SIZE * .82, tone=None):
    """A thick limb of sand round a line, in rings that lap one over the next toward its foot: lips are (share of its length, depth, tilt)."""
    P = spline(pts, n=200); R = np.interp(np.linspace(0, 1, 200), np.linspace(0, 1, len(radii)), radii); L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); T, A, B = frames(P)
    R = R * np.sqrt(np.clip(1 - np.clip(1 - np.linspace(0, L, 200) / (cap * radii[0]), 0, 1) ** 2, .0004, 1)) * np.sqrt(np.clip(1 - np.clip(1 - np.linspace(L, 0, 200) / (cap * radii[-1]), 0, 1) ** 2, .0004, 1))
    at = lambda M, t: np.stack([np.interp(np.clip(t / L, 0, 1) * 199, np.arange(200), M[:, i]) for i in range(3)], -1)
    base = lambda a, t: at(P, t) + np.interp(np.clip(t / L, 0, 1) * 199, np.arange(200), R)[:, None] * (np.cos(a)[:, None] * at(A, t) + np.sin(a)[:, None] * at(B, t))
    D = Dune(base, L, np.radians(np.arange(n) * 360 / n), inner=lambda P_, a, t: at(P, t), size=size, tones=(SAND, "#E9CB8E", SHADE, DEEP)); rs = np.random.RandomState(seed); M = []
    for f, d, tilt in lips:
        p = rs.uniform(0, 6.28); M.append((f * L + tilt * np.sin(D.th + p) + .3 * tilt * np.sin(2 * D.th + 2 * p), d * (1 + .25 * np.sin(D.th + p + 2))))
    V, F, C = D.skin(M, tone=tone, seed=seed, mid=1, crown=3, streaks=(1, 2, 3), foot=.0); k.add(name, (V, F), C, bone, fuse=False)


def paw(k, name, c, r, yaw, cleft, bone, m=44, n=15):
    """A broad soft paw, flat under, with one cleft that parts a small toe from the rest: cleft in degrees from the way it points."""
    a = np.linspace(0, 2 * np.pi, m, endpoint=False); a = a - .55 * np.sin(a - cleft) * .8; b = np.linspace(-np.pi / 2, np.pi / 2, n + 2)[1:-1]; A, Bt = np.meshgrid(a, b); A, Bt = A.ravel(), Bt.ravel()
    e = np.degrees((A - cleft + np.pi) % (2 * np.pi) - np.pi); low = smoothstep(1.25, .4, Bt); dent = np.exp(-.5 * (e / 8) ** 2) * smoothstep(.62, -.05, Bt); w = 1 - .24 * dent + .07 * np.exp(-.5 * ((e - 27) / 15) ** 2) * low + .05 * np.exp(-.5 * ((e + 30) / 18) ** 2) * low
    x, y, z = np.cos(Bt) * np.sin(A) * w, -np.cos(Bt) * np.cos(A) * w, np.sin(Bt); y = y * (1 + .10 * (y < 0)); z0 = z; z = z * (1 + 1.05 * smoothstep(-.25, .8, y) * (z > 0)); q, s = math.radians(yaw), np.array(r, float); V = np.stack([x * s[0], y * s[1], z * s[2] * np.where(z < 0, .92, 1)], 1)
    V = np.stack([V[:, 0] * math.cos(q) - V[:, 1] * math.sin(q), V[:, 0] * math.sin(q) + V[:, 1] * math.cos(q), V[:, 2]], 1) + np.array(c, float); V[:, 2] = np.maximum(V[:, 2], 0)
    C = np.tile(srgb(SAND), (len(V), 1)); C = mix(C, SHADE, smoothstep(-.18, -.34, z0)); C = mix(C, DEEP, smoothstep(.45, .85, dent) * .75); C = mix(C, LIT, smoothstep(1.12, .9, np.hypot((x + .12) / .5, (Bt - .72) / .26)) * (y < .1) * smoothstep(.5, .3, dent))
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [[(j + 1) % m, j, n * m] for j in range(m)] + [[n * m - m + j, n * m - m + (j + 1) % m, n * m + 1] for j in range(m)]
    V = np.vstack([V, V[:m].mean(0)[None], V[-m:].mean(0)[None] + (0, 0, .004)]); C = np.vstack([C, C[:1], C[-1:]]); k.add(name, outward((V, F)), C, bone, fuse=False)


# ==== the old wood =========================================================================================================
def bough(k, name, P, radii, bone, seed=0, n=None, m=10):
    """A gnarled bough, trunk or root along a line: ridged bark that winds round it, dark in its furrows; its end drawn out."""
    P = spline(P, n=n or max(5, 3 * len(P))); c = len(P); t = np.linspace(0, 1, c); R = np.interp(t, np.linspace(0, 1, len(radii)), radii); _, A, B = frames(P); a = np.arange(m) * 2 * np.pi / m; V, C = [], []
    for i in range(c):
        f = np.cos(a * 4 + 2.6 * t[i] + seed); knob = 1 + .10 * math.sin(7 * t[i] + seed); V.append(P[i] + (R[i] * knob * (1 + .15 * f))[:, None] * (np.cos(a)[:, None] * A[i] + np.sin(a)[:, None] * B[i])); C.append(ramp(f, [(-1, BARKDK), (-.1, BARK), (1, BARKLT)]))
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(c - 1) for j in range(m)] + [[(j + 1) % m, j, c * m] for j in range(m)] + [[c * m - m + j, c * m - m + (j + 1) % m, c * m + 1] for j in range(m)]
    V = np.vstack(V + [P[:1], P[-1:] + (P[-1] - P[-2]) * .3]); C = np.vstack(C + [srgb(BARK)[None]] * 2); k.add(name, outward((V, F)), C, bone, fuse=False, surface="shell")


def cloud(k, name, c, r, bone, seed, sub=3, n=13, tones=LEAF):
    """A clump of a crown: a flattened cloud of leaves, many small rounds run together, dark in its creases and below, lit on top."""
    from sculptkit import ell
    V, F = ell((0, 0, 0), (1, 1, 1), sub=sub); rs = np.random.RandomState(seed); b = spread(n, turn=rs.uniform(0, 6)); b = b * rs.uniform(.50, .66, (n, 1)); p = rs.uniform(.36, .50, n)
    h = V @ b.T; g = h ** 2 - (b ** 2).sum(1)[None] + p[None] ** 2; far = np.where(g > 0, h + np.sqrt(np.maximum(g, 0)), .55); R = np.sort(far, 1); top, second = R[:, -1], R[:, -2]; crease_ = smoothstep(0, .16, top - second)
    W = V * top[:, None]; W[:, 2] *= np.where(W[:, 2] < 0, .72, 1); q = .75 * V[:, 2] + .55 * (crease_ - .6) + 1.0 * (top - .92) + .12 * rs.uniform(-1, 1, n)[np.argmax(far, 1)]
    k.add(name, (W * np.array(r) + np.array(c, float), F), ramp(q, tones), bone, fuse=False, surface="leaf")


#  each tree in the picture's pixels: where it stands on the back (x, y), its trunk, its boughs and roots (lines with their radii in
#  pixels at the root and the end), its crown's clumps (X, Y, half width, half height, how far this way)
TREES = {
    "main": dict(at=(.03, .10), foot=(545, 318), trunk=([(548, 322), (534, 292), (552, 268), (578, 252), (580, 228), (572, 206)], (30, 23, 19, 17, 13, 9)),
                 boughs=[([(576, 240), (548, 242), (522, 232), (502, 204)], 11, 6, .02), ([(580, 236), (556, 216), (540, 190)], 10, 6, -.03), ([(576, 222), (584, 198), (594, 170)], 10, 6, .02), ([(582, 250), (598, 222), (622, 212), (648, 204)], 11, 6, -.02), ([(584, 258), (606, 256), (622, 250)], 7, 4, .04)],
                 roots=[([(536, 304), (508, 302), (484, 308)], 15, 5, (-.10, -.10)), ([(552, 312), (562, 330), (572, 350)], 15, 6, (.05, -.13)), ([(548, 312), (546, 330), (556, 345)], 14, 5, (.13, -.02)), ([(545, 312), (530, 325), (520, 330)], 14, 5, (-.09, .10))],
                 crown=[(478, 196, 45, 25, .03), (522, 172, 47, 32, -.05), (566, 150, 46, 34, .05), (606, 140, 50, 36, -.04), (650, 166, 42, 33, .04), (576, 188, 50, 25, .07), (636, 200, 48, 24, -.05)]),
    "front": dict(at=(.215, -.01), foot=(628, 372), trunk=([(630, 378), (622, 342), (638, 320), (672, 314), (698, 298), (706, 270), (700, 244)], (30, 26, 23, 20, 17, 13, 8)),
                  boughs=[([(678, 312), (674, 286), (668, 258)], 11, 6, .03), ([(702, 290), (728, 300), (764, 304)], 11, 5, .0), ([(672, 322), (704, 334), (734, 348)], 11, 6, .05), ([(706, 270), (720, 252), (738, 236)], 9, 5, -.04)],
                  roots=[([(626, 338), (586, 340), (548, 348), (508, 368)], 17, 5, (-.17, -.12)), ([(622, 356), (608, 390), (606, 424), (616, 460)], 18, 4, (.05, -.22)), ([(638, 356), (652, 392), (668, 412), (684, 428)], 17, 5, (.19, -.13)), ([(640, 356), (655, 372), (668, 380)], 14, 5, (.13, .12))],
                  crown=[(650, 244, 36, 27, .05), (690, 218, 46, 32, -.02), (736, 214, 44, 34, .04), (772, 246, 40, 30, -.03), (778, 288, 34, 24, .03), (722, 260, 48, 28, .07), (764, 344, 36, 18, .05)]),
    "far": dict(at=(-.20, .02), foot=(335, 346), trunk=([(332, 356), (344, 322), (366, 302), (346, 290), (324, 292), (308, 274), (302, 246)], (24, 21, 19, 17, 15, 12, 8)),
                boughs=[([(324, 288), (328, 268), (352, 252)], 10, 5, .03), ([(314, 288), (292, 296), (268, 292)], 9, 5, .02), ([(308, 270), (290, 256), (276, 244)], 8, 5, -.03)],
                roots=[([(362, 304), (392, 304), (420, 302)], 14, 5, (.14, .02)), ([(338, 336), (322, 352), (312, 362)], 14, 5, (-.10, -.07)), ([(338, 336), (330, 350), (330, 356)], 13, 5, (-.05, .12))],
                crown=[(278, 214, 40, 30, .03), (252, 244, 32, 24, -.02), (314, 232, 36, 26, .05), (352, 224, 36, 25, -.03), (244, 288, 31, 19, .02)]),
    "small": dict(at=(-.06, .27), foot=(448, 292), trunk=([(448, 298), (450, 280), (446, 262)], (13, 10, 6)), boughs=[([(449, 280), (434, 270), (424, 262)], 7, 4, .02), ([(449, 278), (464, 270), (476, 264)], 7, 4, -.02)], roots=[],
                  crown=[(444, 250, 40, 26, .0), (476, 262, 32, 19, -.02)]),
    "rear": dict(at=(.24, .36), foot=(806, 446), trunk=([(806, 452), (806, 424), (824, 404), (844, 390), (846, 368)], (17, 15, 13, 10, 7)),
                 boughs=[([(840, 394), (858, 394), (874, 384)], 7, 4, .02), ([(828, 402), (826, 384), (822, 370)], 7, 4, -.02)], roots=[([(808, 416), (784, 410), (758, 412)], 10, 4, (-.13, .0)), ([(806, 432), (816, 450), (822, 458)], 10, 4, (.07, .07)), ([(804, 432), (798, 448), (796, 456)], 10, 4, (.05, -.09))],
                 crown=[(828, 350, 33, 22, .02), (872, 346, 32, 25, -.02), (882, 378, 27, 22, .03)]),
}


def add_trees(k, D):
    d = VIEW.d; level = unit(d[0], d[1], 0)
    for j, (nm, T) in enumerate(TREES.items()):
        x, y = T["at"]; root = np.array(D.fold.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1.0)))[0]); a0, c0 = VIEW.plane(*T["foot"])
        def put(X, Y, off=0.0):
            a, c = VIEW.plane(X, Y); p = root + VIEW.r * (a - a0) + level * off; p[2] = root[2] + (c - c0 - off * (VIEW.u @ level)) / VIEW.u[2]; return p
        sway = share(trees=lambda V, z=root[2]: .8 * smoothstep(z + .02, z + .22, V[:, 2]), body=lambda V, z=root[2]: 1 - .8 * smoothstep(z + .02, z + .22, V[:, 2]))
        L, R = T["trunk"]; P = [put(*q) for q in L]; P[0] = P[0] - (0, 0, .03); bough(k, nm + "trunk", P, np.array(R) * Q * 1.15, sway, j, n=4 * len(L), m=12)
        for i, (L, r0, r1, off) in enumerate(T["boughs"]): bough(k, f"{nm}bough{i}", [put(*q, off * g) for q, g in zip(L, np.linspace(0, 1, len(L)))], (r0 * Q * 1.2, r1 * Q * 1.2), sway, j + i + 1, m=8)
        for i, (L, r0, r1, (ex, ey)) in enumerate(T["roots"]):
            s = put(*L[0]); e = root + (ex, ey, 0); W = [s]                     # out of the trunk's foot and down onto the sand, gripping it to its end
            for g in np.linspace(0, 1, 6)[1:]:
                p = s + (e - s) * g; h = D.fold.ray_cast(Vector((p[0], p[1], 3.0)), Vector((0, 0, -1.0)))[0]; z = (h[2] if h is not None else p[2]) + r0 * Q * (.45 - .55 * g); p[2] = max(z, z + (s[2] - z) * (1 - g) ** 2.6); p[:2] += np.array([-(e - s)[1], (e - s)[0]]) * .16 * math.sin(g * 5 + i * 2); W.append(p)
            bough(k, f"{nm}root{i}", W, (r0 * Q, r0 * .8 * Q, r1 * Q), "body", j + i, n=12, m=8)
        for i, (X, Y, rx, ry, off) in enumerate(T["crown"]): cloud(k, f"{nm}crown{i}", put(X, Y, off * 1.1), np.array((rx * 1.12, rx * .92, ry * 1.18)) * Q * 1.06, sway, 31 * j + i, sub=3)


# ==== the greenery ==========================================================================================================
def over(D, L, n, lift):
    """A line through places on the skin, laid over its folds: its points and the way out at each."""
    P = spline(L, n=n); N = np.zeros((n, 3)); h = np.zeros(n)
    for i, p in enumerate(P):
        g = D.tree.find_nearest(Vector(p)); N[i] = np.array(g[1]) * np.sign(np.dot(g[1], p - np.array((0, .05, .2)))); P[i] = np.array(g[0]); f = D.fold.ray_cast(Vector(P[i] + N[i] * .25), Vector(-N[i])); h[i] = np.dot(np.array(f[0]) - P[i], N[i]) if f[0] is not None else 0
    e = np.r_[h[:1], h, h[-1:]]; h = np.maximum(h, .5 * (np.maximum(e[:-2], e[2:]) + h)); return P + N * (h + lift)[:, None], N


def tongue(k, name, D, L, w0, w1, bone="under", tones=FERN, high=.02, n=13, seed=0):
    """Fern or moss that hangs down over the folds: a cushioned strip through places on the skin, ragged at both its edges, to a point."""
    P, N = over(D, L, n, high * .25)
    Tn = np.gradient(P, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True); A = np.cross(Tn, N); A /= np.linalg.norm(A, axis=1, keepdims=True); t = np.linspace(0, 1, n); rs = np.random.RandomState(seed); w = np.interp(t, [0, .12, .7, 1], [w0 * .5, w0, (w0 + w1) * .5, w1 * .3]); V, C = [], []
    for i in range(n):
        l, r = w[i] * (1 + rs.uniform(-.45, .1) + (.55 if (i + seed) % 2 else 0)), w[i] * (1 + rs.uniform(-.45, .1) + (0 if (i + seed) % 2 else .55)); h = high * (1 - .5 * t[i])
        for a, b, c in ((-l, .15, .05), (-l * .5, .8, .6), (0, 1.1, 1), (r * .5, .8, .5), (r, .15, 0), (r * .5, -.8, 0), (-l * .5, -.8, 0)): V.append(P[i] + A[i] * a + N[i] * h * b); C.append(c)
    F = [[i * 7 + j, i * 7 + (j + 1) % 7, i * 7 + 7 + (j + 1) % 7, i * 7 + 7 + j] for i in range(n - 1) for j in range(7)] + [list(range(6, -1, -1)), [7 * n - 7 + j for j in range(7)]]; k.add(name, outward((np.array(V), F)), ramp(np.array(C), tones), bone, fuse=False, surface="leaf")


def vine(k, name, D, L, leaves, size, r=.0065):
    """A vine down the sand, its leaves in pairs."""
    P, _ = over(D, L, 20, r * .7); k.add(name, outward(tube(P, np.linspace(r, r * .6, 20), seg=6, per=1)), "#53652C", "under", fuse=False, surface="leaf")
    for i in range(leaves):
        f = (i + .8) / leaves * 19; j = min(int(f), 18); p = P[j] + (P[j + 1] - P[j]) * (f - j); t = unit(*(P[j + 1] - P[j])); h = D.tree.find_nearest(Vector(p)); n = np.array(h[1]) * np.sign(np.dot(h[1], p - np.array((0, .05, .2)))); a = unit(*np.cross(t, n))
        for s in (1, -1):
            e = unit(*(a * s + t * .5 + n * .25)); g = size * (1 - .3 * i / leaves); (V, F), C = du.blade([p, p + e * g * .5 + n * .006, p + e * g], g * .55, n, near=[(0, "#53652C"), (.5, "#74883F"), (1, "#93A65A")], far=[(0, "#42522A"), (1, "#6C803C")], n=5, thick=.3); k.add(f"{name}{i}{s}", (V, F), C, "under", fuse=False, surface="leaf")


def grass(k, name, p, high, seed, count=6, bone="body", wide=.018):
    """A little tuft of Dunel's grass."""
    rs = np.random.RandomState(seed); face = VIEW.d; r = VIEW.r
    for i in range(count):
        g = (i - (count - 1) / 2) / count * 2; h = high * (1 - .3 * abs(g)) * rs.uniform(.62, 1.15); lean = r * (g * .7 + .26 + rs.uniform(-.15, .15)) * h + face * rs.uniform(-.25, .25) * h; b = np.array(p) + r * g * .012; (V, F), C = du.blade([b - (0, 0, .015), b + lean * .4 + (0, 0, h * .62), b + lean * 1.1 + (0, 0, h)], wide, unit(*(face + r * rs.uniform(-.5, .5))), near=[(0, "#3E4C24"), (.5, "#5F7335"), (1, "#8C9E58")], far=[(0, "#333F20"), (1, "#6C803C")], n=6); k.add(f"{name}{i}", (V, F), C, bone, fuse=False, surface="leaf")


def add_greens(k, D):
    on = lambda X, Y: VIEW.hit(D.fold, X, Y)[0]
    def at(g, z):
        a = math.radians(g); t = D.high(g, z); p = D.base(np.array([a]), np.array([t]))[0]; n = D.normal(np.array([a]), np.array([t]))[0]; h = D.fold.ray_cast(Vector(p + n * .3), Vector(-n))[0]; return np.array(h) if h is not None else p
    # moss lies about the trees' feet, and its tongues hang from it down both sides
    for i, (x, y, rx, ry) in enumerate(((.02, .02, .13, .09), (.15, .06, .13, .10), (.20, -.06, .10, .08), (-.09, .14, .13, .10), (.19, .24, .12, .13), (.02, .30, .14, .12), (-.17, .07, .10, .10), (-.05, .40, .13, .09), (-.17, .24, .10, .11))):
        h = np.array(D.fold.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1.0)))[0]); cloud(k, f"moss{i}", h - (0, 0, .012), (rx, ry, .036), "body", 90 + i, sub=3, n=17, tones=[(-1, "#344120"), (0, "#4C5E2B"), (1, "#6E8240")])
    T = [([(560, 366), (540, 392), (524, 436)], 30, 8), ([(588, 372), (578, 414), (572, 466)], 26, 7), ([(622, 376), (652, 416), (680, 456), (690, 512)], 34, 7), ([(668, 380), (712, 420), (752, 462), (780, 512)], 32, 6), ([(462, 304), (474, 326), (480, 352)], 18, 6), ([(520, 330), (498, 356), (486, 396)], 20, 6), ([(716, 392), (764, 440), (806, 478)], 26, 9)]
    for i, (L, a, b) in enumerate(T): tongue(k, f"fern{i}", D, [on(*q) for q in L], a * Q * .62, b * Q * .8, seed=i)
    T = [([(201, .74), (211, .62), (207, .52), (212, .46)], 44, 9, 17), ([(232, .76), (236, .66), (242, .57)], 38, 8, 13), ([(146, .67), (139, .55), (142, .45)], 34, 8, 15), ([(172, .74), (167, .64), (170, .55)], 38, 9, 13), ([(263, .78), (268, .69), (262, .58)], 32, 9, 13)]
    T += [([(g, .75 - .02 * (i % 3)), (g + 4 * (-1) ** i, .75 - .5 * h), (g + 1, .75 - h)], w, 9, 8) for i, (g, h, w) in enumerate(((158, .14, 34), (186, .12, 40), (221, .13, 38), (249, .16, 34), (279, .13, 32), (132, .16, 28)))]
    for i, (L, a, b, n) in enumerate(T): tongue(k, f"back{i}", D, [at(*q) for q in L], a * Q * .62, b * Q * .8, n=n, seed=20 + i)
    vine(k, "vineA", D, [on(*q) for q in ((536, 398), (518, 436), (522, 470), (538, 504))], 4, .058, r=.008); vine(k, "vineB", D, [on(*q) for q in ((572, 420), (580, 452), (574, 492))], 3, .055, r=.008)
    vine(k, "vineC", D, [at(*q) for q in ((222, .60), (227, .50), (222, .38))], 4, .058, r=.008); vine(k, "vineD", D, [at(*q) for q in ((184, .60), (189, .52), (183, .43))], 3, .055, r=.008)
    for i, (nm, L, off) in enumerate((('main', ((494, 212), (498, 238), (510, 252), (520, 238), (518, 212)), .05), ('front', ((706, 336), (708, 364), (720, 380), (730, 366), (730, 344)), .07), ('far', ((262, 296), (268, 318), (278, 332), (286, 318), (288, 296)), .04))):
        x, y = TREES[nm]["at"]; root = np.array(D.fold.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1.0)))[0]); a0, c0 = VIEW.plane(*TREES[nm]["foot"]); W = []
        for q in L: a, c = VIEW.plane(*q); W.append(root + VIEW.r * (a - a0) + unit(VIEW.d[0], VIEW.d[1], 0) * off + (0, 0, c - c0))
        k.add(f"garland{i}", outward(tube(W, [.010] * len(W), seg=6, per=5)), "#6C803C", share(trees=.8, body=.2), fuse=False, surface="leaf")
    for i, (x, y, h, c) in enumerate(((-.13, -.03, .10, 6), (.10, -.05, .10, 6), (.13, .12, .12, 7), (.28, .20, .12, 7), (.30, .42, .13, 7), (-.26, -.04, .13, 7), (-.12, .30, .12, 7), (-.02, .42, .11, 6), (-.29, .10, .12, 6))):
        p = D.fold.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1.0)))[0]; grass(k, f"tuft{i}", p, h, 50 + i, c)


# ==== the face ==============================================================================================================
def add_face(k, D, eyes):
    for s, (p, n) in zip((1, -1), eyes):
        wide = 1.0 if s > 0 else .82
        def paint(C, u, v, s=s, wide=wide):
            q = np.stack([u * s / BIG / wide, v / BIG], 1); a, b = signed(q, SOCKET), signed(q, BAG); C = mix(C, SHADE, smoothstep(8, -8, a) * .95); C = mix(C, SHADE, smoothstep(8, -8, b)); C = mix(C, LIT, smoothstep(8, -8, signed(q, UNDER))); C = mix(C, LIT, smoothstep(8, -8, signed(q, BROW)))
            top = smoothstep(7, 2, np.abs(a + 2)) * smoothstep(8, 22, q[:, 1]); low = smoothstep(7, 2, np.abs(b + 2)) * smoothstep(-.52, -.62, q[:, 1] / 100 + .0022 * np.abs(q[:, 0] - 40)); return mix(C, CREASE, np.maximum(top, low) * .9)
        # the folds are wider away from the nose, so the patch stands out that way
        x = unit(*np.cross((0, 0, 1.0), n)); o = np.array(p) + x * s * .045 * wide + np.array((0, 0, .004)); f = lambda C, u, v, paint=paint, s=s, wide=wide: paint(C, u + s * .045 * wide, v + .004)
        patch(k, D, f"folds{s}", o, n, (.150 * wide, .146), f, .0058, .004, out=s)
    # the mouth: one long dark line under the lip, curling up at its corner, and the lines of age about it
    crease(k, D.fold, "mouth", d3([(236, 404), (250, 422), (275, 430), (300, 426), (345, 411), (400, 403), (450, 407), (505, 420), (560, 442), (620, 463), (680, 470), (730, 460), (770, 436), (798, 408), (806, 396)]), .0095, "#4A3318", n=40)
    for i, L in enumerate(([(360, 498), (430, 490), (505, 512)], [(800, 352), (860, 312), (908, 262)], [(712, 590), (790, 540), (846, 448)], [(720, 642), (800, 590), (852, 528)], [(300, 128), (350, 92), (420, 84)], [(602, 97), (668, 108), (724, 140), (800, 184), (895, 190)], [(372, 594), (470, 636), (622, 626)])):
        crease(k, D.fold, f"line{i}", d3(L), .0055)


def scoops(k, D):
    """The scoops the wind has pressed along both flanks: each a shaded crescent on its upper side with the light on the lip below it."""
    P = [(46, .505), (55, .545), (56, .475), (66, .525), (67, .455), (68, .395), (78, .485), (79, .42), (81, .36), (91, .43), (92, .37), (94, .315), (104, .39), (106, .335), (117, .36), (120, .31)]
    for s in (1, -1):
        for i, (g, z) in enumerate(P):
            if s < 0 and (g < 56 or i % 4 == 3): continue
            a = math.radians(s * g); t = D.high(s * g, z); p = D.base(np.array([a]), np.array([t]))[0]; n = D.normal(np.array([a]), np.array([t]))[0]; h = D.fold.ray_cast(Vector(p + n * .2), Vector(-n)); r = .025 * (1 - .010 * i)
            if h[0] is None: continue
            def paint(C, u, v, r=r, s=s):
                u = u * s / r; v = v / r; d = np.hypot(u, v); e = np.hypot(u - .42, v + .48); C = mix(C, SHADE, smoothstep(1.05, .93, d) * smoothstep(.66, .80, e)); C = mix(C, CREASE, smoothstep(1.06, .98, d) * smoothstep(.80, .90, d) * smoothstep(.1, -.3, u - v) * .75)
                return mix(C, LIT, smoothstep(1.32, 1.22, d) * smoothstep(1.05, 1.13, d) * smoothstep(.75, 1.0, (u - v) / 1.5) * .6)
            patch(k, D, f"scoop{s}{i}", np.array(h[0]), n, (r * 1.4, r * 1.4), paint, r / 4.6, .004)


def dunaroi(src, out):
    k = Kit(src, coat="skin"); th = np.radians(np.r_[np.arange(-60, 52, 1.85), np.linspace(52, 300, 62)[:-1]]); D = Dune(dune, SPAN, th, inner=lambda P, a, t: np.stack([P[:, 0] * 0, ridge(P[:, 2]), P[:, 2] * .85], 1), size=SIZE, tones=TONES)
    L = D.lips([[(g, D.high(g, z), d) for g, z, d in M] for M in LIPS], gap=.018, soft=4.0)
    E = []
    for (X, Y), g in zip(EYES, LOOK):
        p, _ = VIEW.hit(D.tree, X, Y); a = math.radians(g * .85); E.append((p, unit(math.sin(a), -math.cos(a), .14)))
    def relief(P, a, t):
        d = np.zeros(len(P)); y = P[:, 1] < -.15
        for p, n in E:
            q = P - p; x = np.hypot(q[:, 0], q[:, 1]) * np.sign(q[:, 0]); s = np.sign(p[0] + .06)
            for ox, oz, wx, wz, h in ((.02, .0, .060, .038, -.026), (.02, .088, .100, .032, .030), (.02, -.078, .070, .024, .018)): d += h * np.exp(-.5 * (((x - s * ox) / wx) ** 2 + ((q[:, 2] - oz) / wz) ** 2)) * y
        for g, z, w, wz, h in ((-36, .20, 15, .07, .030), (34, .22, 15, .07, .030), (-5, .36, 20, .05, .012)): d += h * np.exp(-.5 * ((((np.degrees(a) - g + 180) % 360 - 180) / w) ** 2 + ((P[:, 2] - z) / wz) ** 2))
        return d
    V, F, C = D.skin(L, relief=relief, seed=11, mid=2, shade=.0165, fine=.019)
    D.fold = BVHTree.FromPolygons(V.tolist(), F); fan = [np.array(f) for f in F]
    def colour(i, p):
        f = fan[i]; w = 1 / (np.linalg.norm(V[f] - p, axis=1) + 1e-5) ** 2; return (C[f] * w[:, None]).sum(0) / w.sum()
    D.colour = colour; nod = lambda P: .22 * smoothstep(-.12, -.50, P[:, 1]) * smoothstep(.72, .50, P[:, 2]); hold = share(head=nod, body=lambda P: 1 - nod(P))
    k.add("dune", (V, F), C, hold, fuse=False); k.surfaces["dune"] = (V, F, hold(V, len(k.bones), {b: i for i, b in enumerate(k.bones)}))
    for s in (1, -1):
        c = "R" if s > 0 else "L"; m = np.array([s, 1, 1.0]); leg, hind = share(**{"leg" + c: .55, "body": .45}), share(**{"hind" + c: .55, "body": .45}); f = .015 if s < 0 else .02
        A, R = (((.30, -.20, .36), (.378, -.30 + f, .285), (.397, -.39 + f, .195), (.390, -.46 + f, .10)), (.155, .162, .150, .128)) if s > 0 else (((.26, -.20, .22), (.36, -.31 + f, .21), (.40, -.40 + f, .17), (.40, -.46 + f, .128)), (.125, .142, .132, .104))
        limb(k, "arm" + c, [np.array(q) * m for q in A], R, ((.45, .026, .014), (.64, .030, .016), (.82, .028, .012)), leg, 3 + s)
        paw(k, "paw" + c, np.array((.385 if s > 0 else .356, -.555 + f, .090)) * m, (.156, .172, .098), 6 * s, math.radians(-6 if s > 0 else 34), leg)
        limb(k, "haunch" + c, [np.array(q) * m for q in ((.24, .33, .36), (.355, .40, .27), (.39, .41, .16), (.39, .395, .02))], (.14, .165, .148, .140), ((.30, .014, .04), (.52, .020, .025), (.76, .026, .012)), hind, 7 + s)
        paw(k, "foot" + c, np.array((.40, .28, .066)) * m, (.126, .148, .072), 4 * s, math.radians(4 if s > 0 else 30), hind)
    limb(k, "tail", [(0, .40, .25), (.05, .58, .19), (.16, .73, .14), (.28, .81, .095), (.37, .835, .062), (.445, .84, .036)], (.25, .222, .178, .128, .082, .030), ((.34, .018, .05), (.54, .020, .05), (.75, .014, .04)), "body", 5, cap=1.0)
    add_face(k, D, E); scoops(k, D); add_trees(k, D); add_greens(k, D); k.build(surface="dune")
    # the eyes: dark, half shut under a level lid that falls away outward
    lids = [(-1, -.10), (-.72, .42), (-.2, .60), (.35, .56), (.78, .30), (1.08, -.06), (.72, -.62), (.2, -.96), (-.35, -.94), (-.8, -.6)]; O = spline([(*q, 0) for q in lids], n=40, closed=True)[:, :2]
    du.lay_eyes(k, "dune", [(p, n, (.0500 * w, .0550 * w)) for (p, n), w in zip(E, (1, .96))], [tuple(q) for q in O], du.sand_eye((-.26, .16, .22)), .0062, lift=.0092, cut=(.18, .5)); k.export(out)


if __name__ == "__main__":
    dunaroi(*args())
