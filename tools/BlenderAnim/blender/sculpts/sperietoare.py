# Sperietoare, the scarecrow (Carpathia No. 10230), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sperietoare.py -- <the export's Sperietoare.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10230-Sperietoare.jpg) and its brief (CP-dex-4b, "230. Sperietoare: a
# scarecrow"): a scarecrow the maize has grown up into until it pulled its own pole out of the field. An old linen shirt with
# a red worked breast, thrown over a crooked bough for arms, its sleeves hanging in rags; a battered straw hat over nothing
# but the dark, and two lights in it; a rope for a belt with an ear of maize stuck in it, straw at the hem and at the neck;
# the pole between two limbs of twisted root, wound with vines and ending in claws; and three crows, who are not afraid.
#
# Its measures are its own: x across, y back, both from the middle, and the picture's height, all in the picture's pixels.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, srgb, smoothstep, unit, spline, outward, sibling, args

fr, fl, st = sibling("frescanta"), sibling("felinaroi"), sibling("strigoion")
v_, u_, m, mix, flat, noise, Face, grid = fr.v_, fr.u_, fr.m, fr.mix, fr.flat, fr.noise, fr.Face, fr.grid
TOWARD, RIGHT, UP, eye_states, around = fr.TOWARD, fr.RIGHT, fr.UP, fl.eye_states, fr.around

LINEN, LINENLT, LINENDK, LINENIN = "#CABEA8", "#DDD2BE", "#968A75", "#746A5A"
RED, REDDK, BLACK = "#B23A34", "#7E2723", "#33291F"
STRAWS, STRAWDK, STRAWIN = ("#D6AC5C", "#C79A4B", "#E2BE74", "#B5873D", "#CDA556"), "#7E5C2B", "#5E4422"
HATC, HATLT, HATDK, HATIN = "#AC8E57", "#C7AB70", "#7B6039", "#463723"
BARK, BARKLT, BARKDK = "#73583F", "#94765A", "#4A3728"
VINE, VINELT, HUSK, HUSKLT, HUSKDRY = "#5F7237", "#83924A", "#747C3C", "#A3A458", "#BC9D58"
MAIZE, MAIZEDK, ROPE, ROPEDK = "#E3B048", "#B57F2C", "#B9A27A", "#77623F"
CROW, CROWLT, CROWDK, DARK, GLOW, AMBER = "#4B4A5C", "#6C6B80", "#2F2E3B", "#17110D", "#FFF1C0", "#FFB648"
AT = fr.Place(510, 990, 0.0013, 0.0)
U = AT.U
W1, W2, W3 = noise(4, 12, 5), noise(7, 55, 22), noise(9, 30, 11)
PAL = dict(rope=ROPE, ropedk=ROPEDK)


def w(x, y, py):
    x, y, py = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, py))); return np.stack([x * U, y * U, (990 - py) * U], -1)


class Own:
    U = U

    def __call__(self, x, py, t=0.0):
        return w(x, -np.asarray(t, float), py)


def arms(P):
    """Whatever hangs on the bough goes a little with the arms, more the further out it is: bough, sleeves and crows alike."""
    x = np.asarray(P)[:, 0] / U; t = 0.4 * smoothstep(70, 200, np.abs(x)); return {"armR": t * (x > 0), "armL": t * (x <= 0), "body": 1 - t}


def lay(k, name, shape, tone, bone="body", share=None, surface="shell"):
    V, F = shape; m.tint(k, name, (V, F), tone(V) if callable(tone) else flat(tone, len(V)), bone, share=share, surface=surface)


def bark(along=UP, seed=0.0):
    a = np.asarray(along, float); s = unit(*np.cross(a, (0.31, -0.93, 0.2))); t = np.cross(a, s)
    def f(P):
        P = np.asarray(P) / U; q, r, l = P @ s, P @ t, P @ a; n = W1(q * 1.5 + 0.12 * l + seed, r * 1.5 + 0.09 * l); C = mix(flat(BARK, len(P)), BARKLT, smoothstep(0.05, 0.8, n) * 0.75); return mix(C, BARKDK, smoothstep(0.1, 0.8, -n) * 0.8)
    return f


class Straws:
    """Many blades of straw as one piece: each flat, broad by r (pixels), its face turned to out, tapering to its tip."""

    def __init__(self, seed):
        self.V, self.F, self.C, self.r = [], [], [], np.random.RandomState(seed)

    def add(self, pts, r, out=TOWARD, colour=None, tip=0.25, root=0.35, n=5):
        P = spline(np.asarray(pts, float), n=n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.cross(T, np.asarray(out, float)); X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-6); N = np.cross(X, T); g = np.interp(np.linspace(0, 1, n), (0, 0.25, 0.7, 1), (0.75, 1, 0.9, tip)) * r * U; o = sum(len(v) for v in self.V)
        R = np.stack([P + X * g[:, None], P + N * g[:, None] * 0.42, P - X * g[:, None], P - N * g[:, None] * 0.42], 1); self.V.append(R.reshape(-1, 3)); c = srgb(colour or STRAWS[self.r.randint(len(STRAWS))]) * self.r.uniform(0.86, 1.08); d = 1 - root * np.linspace(1, 0, n) ** 1.5; self.C.append(np.repeat(c[None] * d[:, None], 4, 0) * np.tile([[0.94], [1.06], [0.94], [0.7]], (n, 1)))
        F = [[o + i * 4 + j, o + i * 4 + (j + 1) % 4, o + i * 4 + 4 + (j + 1) % 4, o + i * 4 + 4 + j] for i in range(n - 1) for j in range(4)] + [[o + 3, o + 2, o + 1, o], [o + n * 4 - 4, o + n * 4 - 3, o + n * 4 - 2, o + n * 4 - 1]]; f = F[4]; V = self.V[-1]; q = [i - o for i in f]
        if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]) @ (V[q].mean(0) - P[1]) < 0:
            F = [f[::-1] for f in F]
        self.F += F

    def lay(self, k, name, bone, share=None):
        m.tint(k, name, (np.vstack(self.V), self.F), np.clip(np.vstack(self.C), 0, 1), bone, share=share, surface="leaf")


# ---- the bough and the pole ------------------------------------------------------------------------------------------------------------------
bough = lambda x: 321 - (np.asarray(x, float) + 363) * 0.106 + 4 * np.sin(np.asarray(x, float) / 60)


def add_wood(k):
    def limb(name, L, R, share, seed, seg=11):
        P = spline([w(*p) for p in L], n=max(10, len(L) * 6)); q = np.linspace(0, 1, len(P)); r = np.interp(q, np.linspace(0, 1, len(R)), R) * U; V, F = tube(P, r, seg=seg, per=1); c = P[np.argmin(((V[:, None] - P[None]) ** 2).sum(2), 1)]; d = unit(*(P[-1] - P[0])); V = c + (V - c) * (1 + 0.19 * W1(V @ d / U * 0.35 + seed, np.arctan2(V[:, 2] - c[:, 2], V[:, 1] - c[:, 1]) * 13 + seed))[:, None]; lay(k, name, outward((V, F)), bark(d, seed), "body", share); return P
    limb("bough", [(-366, 0, bough(-366)), (-300, 2, bough(-300)), (-180, -2, bough(-180)), (0, 0, bough(0)), (190, 3, bough(190)), (330, -2, bough(330)), (392, 0, 243), (442, -4, 239)], (15, 16, 15, 16, 15, 14.5, 18, 17), arms, 0); limb("fork", [(352, 0, 250), (384, 4, 232), (404, 6, 208), (432, 8, 194), (444, 9, 180)], (13, 11, 9, 7, 3.6), arms, 5, seg=9)
    for s, x, r in ((-1, -366, 13.5), (1, 443, 15)):                                                                    # its sawn ends
        lay(k, f"end{s}", lathe(w(x, 0 if s < 0 else -4, bough(x) if s < 0 else 239), (s, 0, 0.1), [(0, 2.4 * U), (r * 0.5 * U, 2.2 * U), (r * U, 0.5 * U), (r * U, -5 * U), (0, -5 * U)], seg=12), "#B99B72", "body", arms)
    Q = [(x, y) for x, y in ((-15, -11), (13, -13), (16, 11), (-12, 13))]; V, F = [], []                                     # the pole is hewn square, and broken off below
    H = (300, 420, 540, 620, 700, 780, 860)
    for i, h in enumerate(H):
        V += [w(x + 4 + 2 * math.sin(h / 60 + j), y + 2 * math.cos(h / 45 + j), h + (0 if i < len(H) - 1 else (26, 4, -14, 8)[j])) for j, (x, y) in enumerate(Q)]
    n = len(H); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(n - 1) for j in range(4)] + [[3, 2, 1, 0], [n * 4 - 4, n * 4 - 3, n * 4 - 2, n * 4 - 1]]; V, F = outward((np.array(V), F)); lay(k, "pole", (V, F), lambda P: mix(flat(BARK, len(P)), BARKLT, (P[:, 0] > 0.004) * 0.6), "body")
    G = Face(k, lambda a, b: w(a, -12.6, b), w(0, 60, 700), step=1.0, lift=0.0, tag="polegrain")
    for i, L in enumerate(([(-4, 600), (-2, 660), (-6, 720)], [(8, 640), (7, 720), (10, 800), (8, 850)], [(0, 740), (-2, 800), (1, 862)])):
        G.line(f"{i}", L, 1.3 * U, BARKDK, lift=0.0002, per=4, surface="shell")


def root_limb(k, bone, L, R, claws, seed):
    """A crooked limb of root and the claw it ends in: claws as lists of places from the ankle out."""
    S = [tube([w(*p) for p in L], np.array(R) * U, seg=12, per=5)]
    P = spline([w(*p) for p in L], n=40); t = np.linspace(0, 1, 40); th = t * 9 + seed; d = unit(*(P[-1] - P[0])); a = unit(*np.cross(d, (0, 1, 0))); b = np.cross(d, a); r = np.interp(t, np.linspace(0, 1, len(R)), R); S.append(tube(P + (a * np.cos(th)[:, None] + b * np.sin(th)[:, None]) * (r * 0.62 * U)[:, None], r * 0.62 * U, seg=9, per=1))          # a second root wound into it
    for c in claws:
        n = len(c); S.append(tube([w(*p) for p in c], np.interp(np.linspace(0, 1, n), (0, 0.35, 0.75, 1), (12.5, 10, 7.5, 4.2)) * U, seg=9, per=4))
    u_.skin_piece(k, bone + "root", S, bark(UP, seed), bone, 0.0073, smooth=1, surface="shell")


# ---- the shirt ---------------------------------------------------------------------------------------------------------------------------------
SHIRT = u_.Drape(Own(), [(258, -60, 60, 0, 46, 48), (272, -88, 88, 0, 55, 56), (300, -103, 103, 0, 66, 64), (350, -98, 98, 0, 75, 70), (400, -96, 96, 0, 80, 74), (438, -93, 93, 0, 78, 74), (460, -76, 76, 0, 64, 62), (478, -76, 76, 0, 64, 62), (505, -100, 100, 0, 86, 84), (535, -122, 122, 0, 106, 104), (575, -138, 138, 0, 122, 118)])


def pull(T, Y):
    """How far the linen stands out: gathered into the belt from above and below, and drawn in long creases from the shoulders."""
    T, Y = np.asarray(T, float), np.asarray(Y, float); g = np.radians(T); b = np.interp(Y, (380, 440, 462, 476, 500, 560), (0, 5, 1.2, 1.2, 7, 11)); d = np.interp(Y, (270, 310, 400, 440), (0, 3.5, 3.5, 0)); return b * (np.abs(np.sin(g * 6.5 + 0.5 * np.sin(Y / 40))) ** 0.8 - 0.6) + d * np.sin(g * 5 + (Y - 300) / 34 * np.sign(np.sin(g)))


breast = lambda T, Y: SHIRT.put(np.asarray(T, float), np.asarray(Y, float), pull(T, Y))


def linen(C, h, x, y):
    C = mix(C, LINENLT, smoothstep(0.1, 0.8, h) * 0.8); C = mix(C, LINENDK, smoothstep(-0.15, -0.9, h) * 0.75); return mix(C, "#B7A98F", smoothstep(0.35, 1.0, W3(x, y)) * 0.5)


def patch_on(F, name, c, a, b, colour, turn=0.0, stitch=BLACK, ra=1.0, rb=1.0):
    """A patch sewn on with big stitches: c its middle, a and b its half sizes in the surface's own measures."""
    co, si = math.cos(turn), math.sin(turn); g = lambda x, y: (c[0] + (x * co - y * si) * a, c[1] + (x * si + y * co) * b); O = [g(x, y) for x, y in ((-1, -0.9), (0, -1), (0.95, -0.95), (1, 0), (0.9, 1), (0, 0.92), (-1, 1), (-0.94, 0))]; F.patch(name, O, colour, 0.0012, centre=c, rings=3)
    for i, (x, y, X, Y) in enumerate([(t, -0.95, 0, 1) for t in (-0.7, -0.2, 0.3, 0.8)] + [(t, 0.95, 0, 1) for t in (-0.7, -0.2, 0.3, 0.8)] + [(-0.95, t, 1, 0) for t in (-0.5, 0.1, 0.6)] + [(0.95, t, 1, 0) for t in (-0.5, 0.1, 0.6)]):
        F.line(f"{name}st{i}", [g(x - X * 0.17, y - Y * 0.2), g(x + X * 0.17, y + Y * 0.2)], 1.7 * U, stitch, lift=0.0015, per=1, surface="cloth", seg=4)


def diamond(F, name, c, a, b, colour, inner=None, lift=0.0034):
    F.patch(name, [(c[0], c[1] - b), (c[0] + a, c[1]), (c[0], c[1] + b), (c[0] - a, c[1])], colour, lift, centre=c, rings=1)
    if inner:
        F.patch(name + "_", [(c[0], c[1] - b * 0.4), (c[0] + a * 0.4, c[1]), (c[0], c[1] + b * 0.4), (c[0] - a * 0.4, c[1])], inner, lift + 0.0007, centre=c, rings=1)


def add_shirt(k):
    teeth = around([(0, 548), (9, 562), (15, 540), (28, 552), (36, 545), (50, 566), (58, 536), (74, 530), (84, 544), (98, 520), (112, 548), (125, 532), (140, 560), (156, 540), (170, 552), (184, 566), (196, 536), (214, 546), (226, 562), (240, 530), (256, 520), (268, 538), (280, 512), (292, 540), (304, 524), (316, 520), (326, 546), (336, 552), (344, 536), (352, 544), (360, 548)])
    A, Q = np.meshgrid(np.linspace(0, 360, 128, endpoint=False), np.linspace(0, 1, 32), indexing="ij"); Y = 258 + (teeth(A) - 258) * Q; P = breast(A, Y); N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); h = pull(A, Y) / np.maximum(np.interp(Y, (270, 440, 560), (3.5, 4, 8)), 1); C = linen(flat(LINEN, A.size), h.ravel(), A.ravel(), Y.ravel()); C = mix(C, LINENDK, (smoothstep(452, 463, Y) * smoothstep(492, 478, Y)).ravel() * 0.7 + smoothstep(16, 0, teeth(A) - Y).ravel() * 0.35)
    c = u_.Cloth(P, N, C.reshape(P.shape), U, True); c.lay(k, "shirt", "body", arms, thick=4, lining=LINENIN, step=(1, 3))
    F = Face(k, breast, w(0, 0, 380), "body", arms, step=0.8, tag="b"); V = [(-12.5, 262), (-9, 300), (0, 366), (9, 300), (12.5, 262)]
    F.patch("open", [(-13, 262), (0, 258), (13, 262), (9, 300), (0, 366), (-9, 300)], "#8A6430", 0.0008, centre=(0, 300), rings=4)
    for i, (a, b) in enumerate((((-9, 262), (-2, 350)), ((-4, 260), (0, 356)), ((1, 262), (1.5, 352)), ((6, 262), (2, 346)), ((10, 262), (5, 318)), ((-12, 264), (-6, 312)))):
        F.line(f"strand{i}", [a, ((a[0] + b[0]) / 2 + 1, (a[1] + b[1]) / 2), b], 3.4 * U, STRAWS[i % 5], lift=0.0004, per=4, surface="leaf")
    panel = [(-25, 268), (-23.5, 330), (-22.5, 398), (22.5, 398), (23.5, 330), (25, 268)]
    F.patch("panelL", [(-25, 268), (-13, 264), (-9.5, 300), (-0.5, 368), (0, 398), (-22.5, 398), (-23.5, 330)], "#EFE6D3", 0.0022, centre=(-14, 345), rings=5); F.patch("panelR", [(25, 268), (23.5, 330), (22.5, 398), (0, 398), (0.5, 368), (9.5, 300), (13, 264)], "#EFE6D3", 0.0022, centre=(14, 345), rings=5)
    F.band("panelrim", panel, 1.5, RED, 0.0032, per=8); F.band("vee", V, 1.55, RED, 0.0034, per=8); F.band("veein", [(a * 0.8, min(b, 357)) for a, b in V], 0.55, REDDK, 0.0036, per=8)
    for s in (1, -1):
        for i in range(6):
            y = 283 + i * 20.5; a = (18, 17.4, 16.4, 15.2, 13.6, 12.5)[i]; diamond(F, f"dia{s}{i}", (a * s, y), 4.2, 8.6, RED, "#EFE6D3" if i % 2 else REDDK)
            if i < 5:
                for d in (-3.8, 3.8):
                    diamond(F, f"dot{s}{i}{d}", ((a - 0.5 + d) * s, y + 10.3), 1.2, 2.6, BLACK)
        for i in range(9):                                                                      # little loops along the panel's outer edge
            diamond(F, f"loop{s}{i}", (26.6 * s - 0.25 * i * s, 280 + i * 14), 1.3, 3.2, RED, lift=0.0016)
        F.line(f"lace{s}", [(13 * s, 276), (17 * s, 300), (22 * s, 330), (26 * s, 352), (27 * s, 368)], 1.9 * U, ROPE, lift=0.0034, per=4, surface="cloth"); lay(k, f"lacetip{s}", ell(breast(27.0 * s, 374.0) + w(0, -5, 990), np.array([4.5, 4, 8]) * U, sub=1), ROPEDK, "body", arms, "cloth")
    F.patch("pendant", [(0, 402), (2.6, 408), (6, 409), (2.4, 414), (0, 424), (-2.4, 414), (-6, 409), (-2.6, 408)], RED, 0.0016, centre=(0, 411), rings=1)
    patch_on(F, "mend", (-58, 402), 9, 22, "#BDAE94", 0.05); patch_on(F, "mendback", (196, 372), 13, 24, "#BDAE94", -0.2)
    for i, L in enumerate(([(40, 300), (44, 322), (42, 340)], [(-40, 292), (-46, 312), (-44, 330)], [(206, 440), (202, 420), (210, 400)])):
        F.patch(f"tear{i}", [L[0], (L[1][0] + 3.2, L[1][1]), L[2], (L[1][0] - 2.6, L[1][1] + 4)], LINENIN, 0.001, rings=2)
    # the standing collar, worked in red
    D = u_.Drape(Own(), [(236, -60, 60, 2, 52, 50), (256, -58, 58, 0, 50, 49), (282, -66, 66, 0, 54, 52)]); q = D.cloth((around([(236, 34), (256, 26), (282, 14)]), lambda y: 360 - np.interp(y, (236, 256, 282), (34, 26, 14))), [(14, 262), (40, 250), (90, 240), (180, 236), (270, 240), (320, 250), (346, 262)], [(14, 278), (60, 272), (180, 266), (300, 272), (346, 278)], tone=lambda T, Y, s: flat("#E9DFCB", len(T)), nu=64, nv=8); q.lay(k, "collar", "body", None, thick=5, lining=LINENDK, step=(2, 2)); G = Face(k, lambda a, b: q.on(a, b), w(0, 0, 262), step=0.02, tag="c")
    for y in (0.08, 0.92):
        G.band(f"edge{y}", [(u, y) for u in np.linspace(0.01, 0.99, 50)], 0.075, RED, 0.0014, per=1, raw=True)
    for i in range(15):
        diamond(G, f"dia{i}", ((i + 0.5) / 15, 0.5), 0.02, 0.27, RED, lift=0.0016)


def add_sleeve(k, s):
    """Its sleeve along the bough: a tube as far as the elbow would be, then thrown over the bough and hanging in rags."""
    if s < 0:
        x1, cut = 270.0, 184.0; f = [(184, 372), (190, 452), (197, 498), (203, 532), (208, 496), (216, 470), (222, 484), (231, 466), (240, 436), (247, 468), (255, 456), (262, 420), (270, 452)]; b = [(184, 372), (196, 430), (206, 470), (214, 440), (226, 452), (238, 502), (246, 450), (258, 430), (270, 402)]; low = [(66, 396), (95, 392), (130, 380), (165, 366), (184, 364), (330, 364)]
    else:
        x1, cut = 332.0, 240.0; f = [(240, 350), (246, 440), (252, 476), (260, 462), (268, 474), (277, 512), (284, 470), (292, 448), (300, 462), (308, 430), (316, 396), (324, 410), (332, 372)]; b = [(240, 350), (252, 410), (262, 440), (272, 420), (286, 452), (298, 486), (308, 450), (320, 420), (332, 440)]; low = [(66, 392), (95, 388), (140, 372), (190, 356), (240, 346), (330, 346)]
    f, b = (np.array(q, float) for q in (f, b)); low = around(low); X = np.concatenate([np.linspace(66, cut - 12, 18, endpoint=False), np.linspace(cut - 12, x1, 46)]); V = np.linspace(0, 1, 37); A, Q = np.meshgrid(X, V, indexing="ij"); q = np.abs(2 * Q - 1); side = np.where(Q < 0.5, -1.0, 1.0); c = smoothstep(cut - 14, cut + 4, A); d = np.interp(A, (66, 95, 130, 170, 240), (44, 47, 43, 36, 32)); T = bough(A * s) - 25
    B = np.where(side < 0, np.interp(A, f[:, 0], f[:, 1]), np.interp(A, b[:, 0], b[:, 1])); g = math.pi * q; ruck = 5.5 * np.sin(A / 8.5 + 2.2 * q + s) * smoothstep(80, 120, A) * (1 - c) * np.sin(g) + 6.5 * np.sin(A / 9.5 + 1.2 * side + 0.8 * q) * c * smoothstep(0.1, 0.6, q)
    y = side * ((1 - c) * (d * np.sin(g) ** 0.75) + c * (24 * np.sin(np.minimum(q * 7, 1) * math.pi / 2) + 12 * q ** 0.8) + ruck); z = T + (1 - c) * (low(A) - T) * (1 - np.cos(g)) / 2 + c * (B - T) * q + 3 * (1 - np.cos(np.minimum(q * 7, 1) * math.pi / 2)); P = w(A * s, y, z)
    C = linen(flat(LINEN, A.size), (ruck / 5.5).ravel(), (A * s + 300 * (side > 0)).ravel(), z.ravel()); C = mix(C, LINENDK, ((1 - c) * smoothstep(0.62, 0.95, q) * 0.45 + c * smoothstep(22, 2, B - z) * 0.45).ravel()).reshape(P.shape); N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); o = P - w(A * s, 0, (T + np.minimum(low(A), T + 60)) / 2)
    if (N * o).sum() < 0:
        P, N, C = P[::-1], -N[::-1], C[::-1]; X = X[::-1]
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); K = u_.Cloth(P, N, C, U); K.lay(k, f"sleeve{s}", "body", arms, thick=3.6, lining=LINENIN, step=(1, 4)); n = len(X); u = lambda x: np.interp(x, np.sort(X), (np.arange(n) if X[0] < X[-1] else np.arange(n)[::-1]) / (n - 1))
    F = Face(k, lambda a, b: K.on(u(np.asarray(a, float)), np.asarray(b, float)), w(150 * s, 0, 330), "body", arms, step=0.9, tag=f"s{s}")
    F.put = lambda Q, lift=None: put(K, u, Q, 0.0016 if lift is None else lift)                                              # its own way out is the cloth's
    # the worked band over the shoulder, front and back
    x0, x1_ = (104, 134) if s < 0 else (110, 142); xm = (x0 + x1_) / 2
    F.band("bandground", [(xm, v) for v in np.linspace(0.23, 0.77, 40)], (x1_ - x0) / 2, "#EFE6D3", 0.0012, per=1, raw=True, across=5)
    for x in (x0, x1_):
        F.band(f"bandedge{x}", [(x, v) for v in np.linspace(0.22, 0.78, 44)], 2.7, RED, 0.002, per=1, raw=True)
    for i in range(9):
        v = 0.262 + i * 0.0595; diamond(F, f"dia{i}", (xm, v), 6.6, 0.024, RED, "#EFE6D3" if i % 2 else REDDK)
        for d_ in (-9, 9):
            if i < 8:
                diamond(F, f"dot{i}{d_}", (xm + d_, v + 0.03), 2.2, 0.007, BLACK)
    if s > 0:
        patch_on(F, "mend", (186, 0.14), 17, 0.075, "#BDAE94", 0.1); patch_on(F, "mendtop", (196, 0.44), 13, 0.045, "#B0A288"); H = ((262, 0.16, 4.5, 0.05), (284, 0.2, 5, 0.035), (301, 0.13, 4, 0.04), (276, 0.1, 5.5, 0.03)); HB = ((262, 0.8, 5, 0.05), (300, 0.86, 5, 0.05))
    else:
        patch_on(F, "mendback", (150, 0.8), 14, 0.06, "#BDAE94", 0.1); H = ((238, 0.14, 5, 0.04), (252, 0.22, 4, 0.03), (222, 0.08, 4.5, 0.03)); HB = ((232, 0.84, 5.5, 0.05), (212, 0.9, 4, 0.03))
    for i, (x, v, a, b_) in enumerate(H + HB):
        F.patch(f"hole{i}", [(x, v - b_), (x + a, v - b_ * 0.3), (x + a * 0.5, v + b_ * 0.5), (x - a * 0.1, v + b_), (x - a, v + b_ * 0.2), (x - a * 0.7, v - b_ * 0.5)], "#574C3F", 0.0012, centre=(x, v), rings=1)


def put(K, u, Q, lift):
    Q = np.asarray(Q, float); a, b = u(Q[..., 0]), Q[..., 1]; P = K.on(a, b); N = K.on(a, b, 1.0) - P; N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12); return P + N * lift, N


# ---- maize --------------------------------------------------------------------------------------------------------------------------------------------
def leaf(k, name, pts, width, bone="body", share=None, c=(HUSK, HUSKLT), face=TOWARD, cup=0.25, prof=((0, 0.35), (0.25, 0.95), (0.55, 0.9), (0.85, 0.45), (1, 0.04)), na=12, wave=0.0):
    def tone(a, b):
        C = mix(flat(c[0], len(a)), c[1], (0.5 + 0.5 * np.sin(b * 7.5)) * 0.5 + smoothstep(0.55, 1, a) * 0.35); return mix(C, "#3F4A24" if c[0] == HUSK else "#7C6330", smoothstep(0.16, 0.0, np.abs(b)) * 0.5 + smoothstep(0.25, 0, a) * 0.25)
    v_.petal(k, AT, name, None, face, width, tone, bone, share, prof=prof, cup=cup, points=[np.asarray(p, float) for p in pts], thick=2.6, lining=c[0], na=na, nb=5, wave=wave, under=0.7)


def cob(k, name, c, d, L, r, bone="body", share=None):
    """An ear of maize, bare: c its foot, d the way it points, L long and r thick in pixels; its grains in rows."""
    d = unit(*d); a = unit(*np.cross(d, (0.2, 0.9, 0.3))); b = np.cross(d, a); n, q = 22, 24; t = np.linspace(0, 1, n); R = np.interp(t, (0, 0.12, 0.45, 0.8, 0.94, 1), (0.72, 0.95, 1, 0.78, 0.48, 0.12)); th = np.linspace(0, 2 * math.pi, q, endpoint=False); T, H = np.meshgrid(t, th, indexing="ij"); row = np.floor(H / (2 * math.pi) * 8); g = np.abs(np.sin(H * 4)) ** 0.6 * np.abs(np.sin((T * 9 + 0.5 * (row % 2)) * math.pi)) ** 0.6; rr = R[:, None] * (0.9 + 0.16 * g) * r * U; P = np.asarray(c, float) + d * (T * L * U)[..., None] + a * (np.cos(H) * rr)[..., None] + b * (np.sin(H) * rr)[..., None]; C = mix(flat(MAIZEDK, T.size), MAIZE, smoothstep(0.15, 0.6, g).ravel()); C = mix(C, "#F2CE74", smoothstep(0.75, 1, g).ravel() * 0.6); grid(k, name, P.transpose(1, 0, 2), C.reshape(n, q, 3).transpose(1, 0, 2), bone, share, "leaf", out=np.asarray(c) + d * L * U * 0.5, closed=True); lay(k, name + "tip", ell(np.asarray(c) + d * (L + 0.5) * U, np.full(3, r * 0.17 * U), sub=1), MAIZEDK, bone, share, "leaf")


def ear(k, name, c, d, L, r, husks, bone="body", share=None, c_=(HUSK, HUSKLT), face=TOWARD):
    """An ear and the husks drawn back from it: each (how far aside, how long, how it droops), in shares of its length."""
    d = unit(*d); face = np.asarray(face, float); s = unit(*np.cross(d, face)); c = np.asarray(c, float); cob(k, name, c, d, L, r, bone, share)
    for i, (a, l, g, z) in enumerate(husks):
        q = L * U; P = [c - d * q * 0.1, c + (d * 0.25 * l + s * a * 0.32 + face * z * 0.22) * q, c + (d * 0.62 * l + s * a * 0.62 + face * z * 0.26) * q, c + (d * (0.95 * l - g * 0.4) + s * a * 1.15 + face * z * 0.2) * q - UP * g * 0.35 * q]; leaf(k, f"{name}husk{i}", P, r * 0.85, bone, share, c_, face=unit(*(face + s * a * 0.6)))


# ---- rope, straw, limbs --------------------------------------------------------------------------------------------------------------------------------
def add_belt(k):
    for i, (y, o) in enumerate(((463, 4.5), (475, 4.8))):
        t = np.linspace(0, 360, 90); st.rope(k, f"belt{i}", SHIRT.put(t, y + 3 * np.sin(np.radians(t + 40 * i)), pull(t, np.full(90, float(y))) + o), 5.6 * U, PAL, "body", pitch=6.6)
    c = SHIRT.put(54.0, 470.0, 10.0); n = unit(*(c * (1, 1, 0))); s = np.cross(UP, n)
    for i, (a, b) in enumerate(((0.5, 1), (-0.8, 1), (1, 0.1))):
        d = unit(*(s * a + UP * b)); e = np.cross(n, d); t = np.linspace(0, 2 * math.pi, 26); st.rope(k, f"knot{i}", c + (np.cos(t)[:, None] * d * 13 + np.sin(t)[:, None] * e * 7.5 + np.sin(t * 2)[:, None] * n * 3 + n * 2) * U, 4.8 * U, PAL, "body", pitch=6.6)
    S = Straws(3)
    for i, (x, L) in enumerate(((-9, 96), (12, 84))):
        P = [c + n * 5 * U, c + (n * 13 + s * x * 0.7 - UP * 18) * U, c + (n * 33 + s * x - UP * L * 0.6) * U, c + (n * 46 + s * x * 1.25 - UP * L) * U]; st.rope(k, f"tail{i}", spline(P, n=22), 4.6 * U, PAL, "body", pitch=6.6); lay(k, f"tailbind{i}", ell(P[-1], np.array([6.5, 6.5, 5.5]) * U, sub=1), ROPEDK, "body")
        for j in range(7):
            a = 2 * math.pi * j / 7; S.add([P[-1], P[-1] + (s * math.cos(a) * 5 + n * math.sin(a) * 5 - UP * 14) * U, P[-1] + (s * math.cos(a) * 8 + n * math.sin(a) * 8 - UP * 29) * U], 2.6, n, "#C9B48C", tip=0.4, n=4)
    S.lay(k, "tassels", "body")
    ear(k, "beltear", c + (n * 10 + UP * 4) * U, UP * 1.0 + s * 0.42 + n * 0.12, 66, 13.5, ((-1.0, 1.0, 0.1, 0.5), (-0.45, 1.15, 0.0, 0.9), (0.6, 1.1, 0.05, 0.9), (1.25, 1.05, 0.35, 0.3), (1.7, 0.7, 0.75, 0.4), (0.25, 1.25, 0, -0.6)), face=unit(*(n + TOWARD * 0.6)))


def add_straw(k):
    # a dark sheaf under the shirt, then two rows of straw over it
    A, Q = np.meshgrid(np.linspace(0, 2 * math.pi, 60, endpoint=False), np.linspace(0, 1, 8), indexing="ij"); r = np.random.RandomState(8).uniform(-1, 1, 60)[:, None]; R = 68 + 47 * Q + 3 * np.sin(A * 15); P = w(R * 1.05 * np.sin(A), -R * 0.92 * np.cos(A), 492 + (104 + 13 * r) * Q); C = mix(mix(flat(STRAWDK, A.size), STRAWS[0], (0.5 + 0.5 * np.sin(A * 15)).ravel() * 0.6), STRAWIN, smoothstep(0.5, 0, Q).ravel() * 0.6); c = u_.Cloth(P, np.stack([np.sin(A), -np.cos(A), -0.4 * np.ones_like(A)], -1) / 1.08, C.reshape(P.shape), U, True); c.lay(k, "sheaf", "body", thick=4, lining=STRAWIN, step=(1, 4)); S = Straws(5); g = S.r
    for row, (n, y0, y1, r0, r1, wd) in enumerate(((40, 512, 612, 84, 128, 7.4), (34, 520, 590, 92, 142, 6.2), (15, 524, 566, 100, 176, 4.6))):
        for i in range(n):
            a = 2 * math.pi * (i + g.uniform(-0.35, 0.35)) / n; b = a + g.uniform(-0.16, 0.16); L = g.uniform(0.75, 1.25); f = lambda R, t, y: w(R * 1.05 * math.sin(t), -R * 0.92 * math.cos(t), y); R1 = r0 + (r1 - r0) * L * g.uniform(0.8, 1.15); y = y0 + (y1 - y0) * L; o = unit(math.sin(a), -math.cos(a), 0.35); S.add([f(r0 - 12, a, y0 - 14), f((r0 + R1) / 2 + 3, (a + b) / 2, (y0 + y) / 2 - 4), f(R1, b, y), f(R1 + g.uniform(-2, 7), b, y + g.uniform(4, 16))], wd * g.uniform(0.8, 1.25), o, n=6)
    S.lay(k, "skirt", "body")
    # the neck: a sheaf tied under where a chin would be, its ears standing up round the dark
    N = Straws(7); g = N.r; neck = lambda P: (lambda t: {"head": t, "body": 1 - t})(smoothstep(284, 258, 990 - P[:, 2] / U)); lay(k, "neckcore", lathe(w(0, -4, 300), UP, [(q * U, h * U) for q, h in ((0, 0), (34, 0), (29, 16), (30, 30), (42, 56), (0, 58))], seg=22), STRAWDK, "body", neck, "leaf")
    for i in range(44):
        a = 2 * math.pi * (i + g.uniform(-0.3, 0.3)) / 44; f = lambda R, y, d=0.0: w(R * math.sin(a + d), -4 - R * 0.95 * math.cos(a + d), y); t = abs((a + math.pi) % (2 * math.pi) - math.pi); h = g.uniform(222, 240) if t < 0.8 else g.uniform(206, 232); d = g.uniform(-0.12, 0.12); N.add([f(33, 300), f(29.5, 279), f(39, 255, d * 0.5), f(g.uniform(50, 60), h, d)], g.uniform(4.4, 6.4), unit(math.sin(a), -math.cos(a), 0), n=6)
    N.lay(k, "neck", "body", neck); t = np.linspace(0, 2 * math.pi, 40); st.rope(k, "necktie", w(34.5 * np.sin(t), -4 - 33.5 * np.cos(t), np.full(40, 281.0)), 4.4 * U, PAL, "body", pitch=6.6)
    # hair of straw out from under the hat
    H = Straws(11); g = H.r
    for i in range(54):
        a = math.radians(66 + 248 * (i + g.uniform(-0.4, 0.4)) / 53); e = abs((math.degrees(a) - FACEA + 180) % 360 - 180); y = np.interp(e, (50, 62, 76, 100, 180), (200, 228, 244, 250, 240)) + g.uniform(-24, 20); f = lambda R, y, d=0.0: w(R * math.sin(a + d), 2 - R * 0.98 * math.cos(a + d), y); d = g.uniform(-0.1, 0.1); R1 = g.uniform(66, 84); H.add([f(42, 128), f(55, 148), f(62, (148 + y) / 2 + 4, d * 0.5), f(R1, y, d)], g.uniform(4.8, 8.0), unit(math.sin(a), -math.cos(a), 0.2), n=5)
    for i, (a, y) in enumerate(((-50, 186), (-43, 172), (43, 170), (50, 184))):
        a = math.radians(a + FACEA); f = lambda R, y: w(R * math.sin(a), 2 - R * 0.98 * math.cos(a), y); H.add([f(44, 126), f(56, 142), f(60, y)], 4.8, unit(math.sin(a), -math.cos(a), 0.2), n=4)
    H.lay(k, "hair", "head")
    for i, P in enumerate(([(-52, -34, 196), (-66, -40, 216), (-78, -46, 240), (-86, -50, 256)], [(-60, -14, 190), (-84, -18, 208), (-104, -20, 214), (-122, -22, 206)], [(58, -26, 190), (76, -36, 208), (100, -44, 212), (124, -50, 206)])):
        leaf(k, f"hairleaf{i}", [w(*p) for p in P], 7.5, "head")
    cob(k, "haircob", w(84, -40, 212), (0.8, -0.35, -0.42), 27, 8.5, "head")


def add_limbs(k):
    root_limb(k, "legL", [(-62, 6, 560), (-78, 2, 610), (-122, -22, 688), (-104, -20, 740), (-66, -6, 800), (-60, -4, 842)], (17, 16, 15, 13.5, 13, 14), [[(-60, -4, 836), (-84, -26, 866), (-104, -46, 896), (-102, -58, 936), (-112, -66, 976)], [(-60, -6, 840), (-66, -36, 880), (-72, -62, 914), (-62, -78, 948), (-68, -90, 984)], [(-58, -6, 840), (-46, -36, 872), (-34, -58, 908), (-40, -70, 944), (-26, -82, 982)], [(-56, 0, 836), (-34, -8, 858), (-18, -16, 884), (-22, -20, 926), (-14, -24, 964)], [(-60, 4, 840), (-66, 26, 880), (-60, 40, 926), (-66, 50, 978)]], 1.0)
    root_limb(k, "legR", [(58, 8, 560), (60, 4, 620), (58, -18, 690), (76, -14, 742), (92, -2, 800), (92, -2, 850)], (16, 15, 14.5, 13.5, 13, 14), [[(90, -4, 846), (64, -24, 872), (46, -42, 898), (50, -52, 936), (38, -60, 980)], [(92, -6, 848), (82, -36, 886), (74, -60, 920), (84, -76, 952), (76, -90, 988)], [(94, -6, 848), (104, -34, 884), (114, -56, 918), (106, -70, 950), (114, -82, 988)], [(96, 0, 846), (124, -12, 872), (144, -22, 902), (138, -28, 938), (150, -34, 980)], [(92, 4, 848), (92, 28, 888), (100, 42, 930), (94, 52, 984)]], 2.4)
    for bone, c, y, r, seed in (("legL", (-65, -6), 806, 15, 1), ("legR", (92, -2), 818, 17, 2)):                                  # straw bound round each ankle
        S = Straws(20 + seed); g = S.r
        for i in range(24):
            a = 2 * math.pi * (i + g.uniform(-0.3, 0.3)) / 24; o = np.array([math.sin(a), -math.cos(a)]); f = lambda R, h: w(c[0] + o[0] * R, c[1] + o[1] * R, h); u, d = g.uniform(38, 62), g.uniform(26, 44); S.add([f(r + g.uniform(16, 26), y - u), f(r + 7, y - u * 0.45), f(r + 2.5, y), f(r + 9, y + d * 0.55), f(r + g.uniform(14, 22), y + d)], g.uniform(4.2, 5.6), (o[0], o[1], 0), root=0.1, tip=0.6, n=7)
        S.lay(k, "cuff" + bone, bone); t = np.linspace(0, 2 * math.pi, 34)
        for j in (-0.5, 0.5):
            st.rope(k, f"cufftie{bone}{j}", w(c[0] + (r + 6.5) * np.sin(t), c[1] - (r + 6.5) * np.cos(t), y + j * 9.5 + 2 * np.sin(t)), 4.2 * U, PAL, bone, pitch=6.6)


def add_vines(k):
    def wind(name, L, r, turns, phase, bone, share=None, c=VINE, R=4.6, end=None):
        P = spline([w(*p) for p in L], n=44); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.cross(T, (0, 1.0, 0)); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(T, a); t = np.linspace(0, 1, 44); q = phase + turns * 2 * math.pi * t; g = np.interp(t, np.linspace(0, 1, len(r)), r) * U; P = P + a * (np.cos(q) * g)[:, None] + b * (np.sin(q) * g)[:, None]; P = np.vstack([P, [w(*p) for p in end]]) if end else P; V, F = outward(tube(P, np.interp(np.linspace(0, 1, len(P)), (0, 0.8, 1), (R, R * 0.85, R * 0.3)) * U, seg=8, per=1)); lay(k, name, (V, F), lambda P: mix(flat(c, len(P)), VINELT, smoothstep(0, 0.8, W1(P[:, 0] / U, P[:, 2] / U)) * 0.8), bone, share, "leaf"); return P
    wind("vineL", [(-64, 6, 575), (-80, 2, 620), (-118, -20, 690), (-102, -18, 745), (-70, -6, 790)], (20, 22, 20, 17), 1.7, 0.6, "legL"); wind("vineL2", [(-64, 6, 575), (-80, 2, 620), (-118, -20, 690), (-102, -18, 745), (-74, -6, 780)], (18, 24, 21, 19), 1.4, 3.6, "legL", c="#6E7B3C", R=4.0)
    wind("vineR", [(58, 8, 575), (60, 4, 630), (59, -18, 695), (78, -14, 748), (90, -2, 790)], (18, 22, 21, 17), 1.8, 2.2, "legR"); wind("vineR2", [(58, 8, 580), (60, 4, 630), (59, -18, 695), (76, -14, 745)], (18, 20, 19, 18), -1.2, 0.2, "legR", c="#6B5438", R=3.6)
    wind("vineP", [(4, 0, 575), (4, 0, 640), (4, 0, 720), (4, 0, 800)], (21, 24, 23, 24), 1.35, 1.0, "body", end=[(30, -28, 822), (36, -30, 846)])
    k.add("stemL", tube([w(-84, 0, 632), w(-122, -14, 652), w(-150, -18, 676)], [4.6 * U, 4.4 * U, 5.5 * U], seg=8, per=5), VINE, "legL", fuse=False, surface="leaf"); ear(k, "earL", w(-152, -18, 680), (-0.72, -0.1, -0.78), 66, 14.5, ((-1.1, 0.95, -0.15, 0.3), (-0.5, 1.0, 0.05, 0.9), (0.55, 1.05, 0.1, 0.8), (1.15, 0.8, 0.5, 0.4), (0.0, 1.1, 0.2, -0.8)), "legL")
    k.add("stemM", tube([w(-34, -40, 590), w(-34, -44, 620), w(-30, -46, 652)], [3.4 * U] * 3, seg=7, per=4), HUSKDRY, "body", fuse=False, surface="leaf"); ear(k, "earM", w(-30, -46, 654), (0.04, -0.05, -1), 50, 9.0, ((-0.85, 0.85, 0, 0.5), (0.85, 0.8, 0, 0.5), (0.3, 0.8, 0.0, 1.0), (0, 0.9, 0, -0.9)), "body", c_=("#A98B47", "#CDB06A"))
    P = [w(92, -30, 560), w(128, -40, 594), (w(158, -44, 622)), w(178, -44, 632)]; k.add("stemR", tube(P, [4.6 * U, 4.4 * U, 4.2 * U, 5.2 * U], seg=8, per=5), VINE, "body", fuse=False, surface="leaf"); ear(k, "earR", w(182, -44, 631), (1.0, -0.12, -0.16), 66, 14.0, ((-0.8, 1.0, 0.15, 0.6), (-1.35, 0.7, -0.5, 0.3), (0.5, 1.0, 0.0, 0.9), (1.2, 0.85, 0.4, 0.4), (0, 1.1, 0, -0.8)), "body")
    P = [w(120, -38, 588), w(150, -46, 640), w(182, -50, 690), w(214, -52, 726)]; k.add("stemR2", tube(P, [4.4 * U, 4.0 * U, 3.4 * U, 2.6 * U], seg=8, per=5), VINE, "body", fuse=False, surface="leaf")
    leaf(k, "leafR0", [w(156, -47, 648), w(166, -56, 690), w(150, -62, 730), w(132, -60, 758)], 12, wave=0.1); leaf(k, "leafR1", [w(168, -48, 666), w(200, -54, 676), w(230, -56, 664), w(256, -52, 654)], 10.5, c=("#A2A152", "#C9C07A")); leaf(k, "leafR2", [w(100, -34, 568), w(110, -52, 610), w(122, -60, 650), w(118, -60, 690)], 11); leaf(k, "leafR3", [w(58, -46, 600), w(48, -56, 660), w(38, -54, 706), w(52, -52, 744)], 8.5, "legR", c=("#B99449", "#D9BB74"))
    leaf(k, "leafB0", [w(40, 74, 580), w(60, 92, 620), w(56, 98, 664), w(74, 96, 702)], 11); leaf(k, "leafB1", [w(-56, 72, 580), w(-70, 90, 616), w(-88, 94, 648), w(-84, 92, 690)], 10.5, c=("#A2A152", "#C9C07A"))
    G = Straws(31); a = np.array(w(214, -52, 726)); d = unit(0.55, -0.05, -0.83)
    for i in range(10):
        p = a + d * (i * 7) * U; s = 1 if i % 2 else -1; e = unit(*(d * 0.8 + np.cross(d, TOWARD) * s * 0.75)); G.add([p, p + e * 10 * U, p + e * 21 * U], 3.8, TOWARD, "#C9A964", tip=0.3, root=0.15, n=4)
    G.add([a, a + d * 40 * U, a + d * 84 * U], 2.4, TOWARD, "#B08F4C", n=5); G.lay(k, "panicle", "body")


# ---- hat, dark, lights ---------------------------------------------------------------------------------------------------------------------------------------
def add_hat(k):
    n = 96; T = np.linspace(0, 2 * math.pi, n, endpoint=False); deg = np.degrees(T); rim = around([(0, 142), (30, 148), (62, 172), (92, 187), (130, 186), (180, 182), (232, 188), (270, 185), (300, 170), (332, 147), (360, 142)])((deg - FACEA * 1.5) % 360); far = around([(0, 124), (30, 134), (64, 152), (95, 156), (180, 150), (262, 158), (300, 150), (330, 134), (360, 124)])((deg - FACEA * 1.5) % 360)
    cut = sum(np.exp(-(((deg - a + 180) % 360 - 180) / b) ** 2) * d for a, b, d in ((8, 3.4, 26), (47, 2.6, 22), (53, 2.2, 12), (108, 3, 24), (205, 3.5, 30), (258, 2.4, 14), (290, 2.4, 26), (297, 2.2, 16), (340, 2, 10))) + 2.5 * np.sin(T * 9); far = far - cut; s, c = np.sin(T), np.cos(T); lump = W2(s * 60, c * 60)
    ring = lambda r, y, e=1.0: w(r * s, 4 - r * 0.98 * c, y); dent = np.exp(-((deg - 35) / 40) ** 2) * 9; top = [ring(np.full(n, 6.0), 84 + dent), ring(np.full(n, 24.0), 80 + dent + 2 * lump), ring(np.full(n, 38.0), 77 + dent * 0.8 + 3 * lump), ring(46 + lump, 80 + dent * 0.6 + 3 * lump), ring(49 + lump * 2, 92 + dent * 0.2), ring(52 + lump * 1.5, 108.0), ring(55.0 + 0 * s, 124.0), ring(58.0 + 0 * s, 134.0)]
    y0 = 134.0
    for q in (0.12, 0.3, 0.5, 0.7, 0.86, 0.96, 1.0):
        r = 58 + (far - 58) * q; top.append(ring(r, y0 + (rim - y0) * q ** 1.15 + 3.0 * W3(deg * 0.9, r) * q))
    low = []
    for q in (1.0, 0.94, 0.7, 0.4, 0.1):
        r = 58 + (far - 58) * q; low.append(ring(r - 1, y0 + 7 + (rim - y0) * q ** 1.15 + 3.0 * W3(deg * 0.9, r) * q))
    low.append(ring(np.full(n, 40.0), 138.0)); P = np.stack(top + low, 1); m_ = P.shape[1]; y = 990 - P[..., 2] / U; R = np.hypot(P[..., 0], P[..., 1]) / U; g = W1(np.tile(deg[:, None] * 0.7, (1, m_)), R * 0.9 + y); weave = 0.5 + 0.5 * np.sin(R * 0.9 + y * 0.9); C = mix(flat(HATC, g.size), HATLT, (smoothstep(0, 0.8, g) * 0.6 + weave * 0.15).ravel()); C = mix(C, HATDK, (smoothstep(0.05, 0.8, -g) * 0.6 + (np.arange(m_)[None] == len(top) - 1) * 0.5).ravel()).reshape(n, m_, 3); C[:, len(top):] = srgb(HATIN); C[:, len(top):] *= np.linspace(1.25, 0.6, len(low))[None, :, None]
    V = np.vstack([P.reshape(-1, 3), P[:, 0].mean(0)[None], P[:, -1].mean(0)[None]]); K = np.vstack([C.reshape(-1, 3), C[0, :1], C[0, -1:]]); F = [[i * m_ + j, ((i + 1) % n) * m_ + j, ((i + 1) % n) * m_ + j + 1, i * m_ + j + 1] for i in range(n) for j in range(m_ - 1)] + [[n * m_, ((i + 1) % n) * m_, i * m_] for i in range(n)] + [[n * m_ + 1, i * m_ + m_ - 1, ((i + 1) % n) * m_ + m_ - 1] for i in range(n)]; m.tint(k, "hat", outward((V, F)), K, "head", surface="cloth")
    t = np.linspace(0, 2 * math.pi, 60)
    for i, (h, r) in enumerate(((120, 57.5), (129, 59.5))):
        st.rope(k, f"hatband{i}", w(r * np.sin(t), 4 - r * 0.98 * np.cos(t), h + 1.5 * np.sin(t * 2)), 4.6 * U, PAL, "head", pitch=6.6)
    crown = Face(k, lambda a, y: (lambda L: w(L * np.sin(np.radians(a)), 4 - L * 0.98 * np.cos(np.radians(a)), y))(np.interp(y, (80, 92, 108, 124), (47.5, 50.5, 53, 55.5))), w(0, 4, 100), "head", step=0.8, tag="crown")
    for i, (a, y) in enumerate(((-24, 100), (30, 104), (160, 100), (236, 98))):
        for d in (-1, 0, 1):
            crown.line(f"darnA{i}{d}", [(a + d * 5 - 2, y - 9), (a + d * 5 + 2, y + 9)], 1.4 * U, "#5E4826", lift=0.0014, per=2, surface="cloth", seg=5); crown.line(f"darnB{i}{d}", [(a - 11, y + d * 5.5 + 1.5), (a + 11, y + d * 5.5 - 1.5)], 1.4 * U, "#5E4826", lift=0.0022, per=2, surface="cloth", seg=5)
    patch_on(crown, "mend", (78, 101), 15, 10, "#9C8354", 0.05, "#4B3820"); S = Straws(41)
    for i, (a, y, L, b) in enumerate(((112, 96, 20, 0.9), (222, 92, 22, -0.6))):
        o = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]); p = w(o[0] * 46, 4 + o[1] * 46, y + 6); S.add([p, p + (np.array([o[0], o[1], 0.5]) * L * 0.5) * U, p + (np.array([o[0] * 0.8, o[1] * 0.8, 0.9]) * L) * U], 2.2, TOWARD, n=4)
    S.lay(k, "hatstraws", "head")


FACEA = 12.0                                                                                       # its face is turned a little to its left, where the picture looks into it
FACEC, FACER = w(0, -2, 196), np.array([50, 47, 55]) * U


def dark_at(a, y):
    a = np.radians(np.asarray(a, float)); z = (np.asarray(y, float) - 196) / 55; r = np.sqrt(np.maximum(1 - z * z, 0.02)); return w(50 * r * np.sin(a), -2 - 47 * r * np.cos(a), y)


def add_crow(k, name, x, y, face, size=1.0, bow=0.0):
    """A crow on the bough at x, y off its middle, looking the way face goes, level; bow: how far it leans down."""
    f = unit(*face); s = np.cross(f, UP); g = 990 - (bough(x) - 15 - (0 if abs(x) > 290 else 9)); o = np.array([x * U, y * U, g * U]); c, n = math.cos(bow), math.sin(bow); q = lambda a, b, z: o + ((f * (a * c + (z - 14) * n)) + s * b + UP * (14 + (z - 14) * c - a * n)) * U * size
    B = [m.loft([(q(-19, 0, 22), 11.5 * U * size, 10 * U * size, 11 * U * size), (q(-7, 0, 28), 16.5 * U * size, 15 * U * size, 15 * U * size), (q(4, 0, 43), 18.5 * U * size, 16.5 * U * size, 17.5 * U * size), (q(11, 0, 57), 14.5 * U * size, 13.5 * U * size, 14 * U * size), (q(14, 0, 67), 13 * U * size, 12.5 * U * size, 12.5 * U * size)], f, per=4, seg=18, side=s), ell(q(16, 0, 71), np.full(3, 14.2 * U * size), sub=3)]
    V, F = m.melt(k, B, 0.0056, 2); d = (V - q(0, 0, 40)) / U / size; t = W1(d @ f * 2, d[:, 2] * 2); C = mix(mix(flat(CROW, len(V)), CROWLT, smoothstep(0.2, 0.9, t) * 0.35 + smoothstep(2, 14, d @ f - 0.25 * d[:, 2]) * 0.45), CROWDK, smoothstep(0, 0.9, -t) * 0.35); m.tint(k, name, (V, F), C, "body", share=arms, surface="shell")
    for i, (h, L, z) in enumerate(((0, 23, 1.0), (1, 19, -1.0))):                                       # its bill, in two halves
        a = q(26, 0, 71 - 2 - 2 * i); e = q(26 + L, 0, 66.5 - i * 1.0 if i == 0 else 67); lay(k, f"{name}bill{i}", outward(m.loft([(a, 7 * U * size, (3.5 if i else 6) * U * size, (6.5 if not i else 3.5) * U * size), (a + (e - a) * 0.5, 5 * U * size, 3.6 * U * size, 4.8 * U * size), (e, 1.0 * U * size, 1.0 * U * size, 1.0 * U * size)], UP, per=4, seg=10, side=s)), CROWDK, "body", arms)
    for b in (1, -1):                                                                                 # wings folded down over the back, each in three rows of feathers
        for j, (z, L, wd) in enumerate(((0, 48, 13.5), (1, 38, 10), (2, 25, 8))):
            P = [q(7, b * (15 + j), 55 - j), q(-2, b * (19 + j * 0.9), 44), q(-14, b * (15.5 + j), 31), q(6 - L * 0.82, b * (6.5 + j), 55 - L * 0.88)]; v_.petal(k, AT, f"{name}wing{b}{j}", None, unit(*(s * b + f * 0.1 + UP * 0.35)), wd * size, lambda a, e, j=j: mix(flat((CROWDK, CROW, CROWLT)[j], len(a)), CROWDK, smoothstep(0.55, 1, a) * 0.5), "body", arms, prof=((0, 0.55), (0.3, 1.0), (0.65, 0.8), (1, 0.08)), points=P, thick=3.0, lining=CROWDK, na=8, nb=5, cup=-0.18, surface="shell")
        lay(k, f"{name}leg{b}", outward(tube([q(-1, b * 5.5, 28), q(0, b * 6, 13), q(1, b * 6.5, 2)], [3.4 * U * size, 2.0 * U * size, 1.9 * U * size], seg=7, per=2)), "#25232C", "body", arms)
        for t in (-0.5, 0, 0.5):
            lay(k, f"{name}toe{b}{t}", outward(tube([q(1, b * 6.5, 2.5), q(8, b * 6.5 + t * 9, 2.5), q(13, b * 6.5 + t * 14, -3)], [2.1 * U * size, 1.9 * U * size, 1.0 * U * size], seg=6, per=2)), "#25232C", "body", arms)
        e = q(20.5, b * 12.6, 75); lay(k, f"{name}eye{b}", ell(e, np.full(3, 3.2 * U * size), sub=1), "#BDB69E", "body", arms); lay(k, f"{name}pupil{b}", ell(e + s * b * 1.7 * U * size, np.full(3, 2.5 * U * size), sub=1), "#121016", "body", arms)
    for j, b in enumerate((0, -4.5, 4.5)):
        v_.petal(k, AT, f"{name}tail{j}", None, unit(*(UP * 0.8 - f * 0.3)), 6.5 * size, lambda a, e: mix(flat(CROW if j else CROWDK, len(a)), CROWDK, a * 0.5), "body", arms, prof=((0, 0.6), (0.6, 1.0), (0.9, 0.9), (1, 0.4)), points=[q(-16, b * 0.6, 25), q(-28, b, 11), q(-40, b * 1.5, -4)], thick=3.0, lining=CROWDK, na=7, nb=5, cup=-0.1, surface="shell")


EYEA, EYEY, EYEH = 26.0, 190.0, 17.0


def sperietoare(src, dest):
    from sculptkit import polygon
    k = Kit(src, coat="cloth"); k.add("dark", ell(FACEC, FACER, sub=4), DARK, "head", surface="cloth"); add_wood(k); add_shirt(k); add_sleeve(k, -1); add_sleeve(k, 1); add_belt(k); add_straw(k); add_limbs(k); add_vines(k); add_hat(k)
    add_crow(k, "crowA", -318, 0, (0.93, -0.36, 0), 0.98); add_crow(k, "crowB", -196, 0, (-0.86, -0.5, 0), 1.04, 0.05); add_crow(k, "crowC", 236, 0, (-0.9, -0.43, 0), 1.02)
    def skin(P, C):
        py = 990 - P[:, 2] / U; a = np.degrees(np.arctan2(P[:, 0], -P[:, 1])); return mix(mix(mix(flat(DARK, len(P)), STRAWDK, smoothstep(80, 100, np.abs((a - FACEA + 180) % 360 - 180))), "#5A421F", smoothstep(206, 250, py) * 0.85), "#3A2410", np.maximum(smoothstep(1.0, 0.3, np.hypot((a - FACEA - EYEA) / 40, (py - EYEY) / 34)), smoothstep(1.0, 0.3, np.hypot((a - FACEA + EYEA) / 40, (py - EYEY) / 34))) * 0.8)
    u_.build(k, skin, voxel=0.0062, smooth=2, band=0.012, wband=0.04); ember = srgb("#C4691E")
    slant = v_.soft([(-0.95, -0.42), (-0.4, 0.0), (0.2, 0.42), (0.75, 0.78), (0.98, 0.3), (0.7, -0.4), (0.05, -0.8), (-0.6, -0.8)])
    def look(state):
        def f(u, v):
            r = np.hypot(u, v); C = mix(np.tile(srgb(DARK), (len(u), 1)), ember, smoothstep(1.0, 0.72, r)); C = mix(C, AMBER, smoothstep(0.78, 0.6, r)); C = mix(C, GLOW, smoothstep(0.6, 0.42, r)); return C if state == "Open" else mix(mix(flat("#FF8A2A", len(u)), AMBER, smoothstep(0.75, 0.4, np.hypot(u - 0.1, v))), GLOW, smoothstep(0.42, 0.24, np.hypot(u - 0.1, v)))
        return f
    def lay_(state):
        F = Face(k, dark_at, FACEC, "head", step=0.6, lift=0.0016, tag="eye")
        for s in (1, -1):
            if state in ("Open", "Fierce"):
                g = FACEA + EYEA * s; n = np.array([math.sin(math.radians(g)), -math.cos(math.radians(g)), 0.05]); kw = dict(outline=polygon([(a * s, b) for a, b in slant][::s])) if state == "Fierce" else {}; k.decal(m.steady(k, dark_at(g, EYEY), n, (0, 0, 1), reach=0.0026), n, np.array([EYEH, EYEH * (1.0 if state == "Open" else 0.86)]) * U, (lambda u, v, s=s: look(state)(u * s, v)), eps=0.003, rings=18, segs=48, **kw)
            else:
                Q = {"Shut": [[(-17, 0), (-7, 6), (7, 6), (17, 0)]], "Smile": [[(-17, 6), (-7, -5), (7, -5), (17, 6)]], "Squeeze": [[(16, -9), (-14, 0)], [(-14, 0), (16, 9)]]}[state]
                for i, a in enumerate(Q):
                    F.line(f"{s}{i}", [(FACEA + (EYEA + x * 1.15) * s, EYEY + y) for x, y in a], 3.6 * U, AMBER if state != "Smile" else "#FFD27A", per=5, lift=0.0016, surface="cloth", ends=0.35)
    eye_states(k, lay_); fr.steady_head(k, 0.15); k.export(dest)


if __name__ == "__main__":
    sperietoare(*args())
