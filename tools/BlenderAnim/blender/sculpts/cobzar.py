# Cobzar, the lute that plays itself (Carpathia No. 10220), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cobzar.py -- <the export's Cobzar.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10220-Cobzar.jpg, read mirrored) and its brief (CP-dex-4b, "220.
# Cobzar: a masked minstrel"): the short-necked lute of the old fiddlers, gone masked by night to sing under windows. Its
# belly is the lute itself, a great bowl of bent staves with its board, its rose and its bridge; its neck is its face, a trunk
# of bare wood with a black mask across it and two pale eyes; the head of the neck, bent back and hung with pegs, comes up
# through the crown of a wide hat. A night-blue cloak with a high collar is thrown over it, two long wooden arms reach round
# to its own strings, and it stands on a pair of thin crooked legs with its weight on one of them.
#
# Its measures are its own: x across, y back, both from the middle, and the picture's height, all in the picture's pixels.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, torus, srgb, smoothstep, unit, spline, outward, sibling, args

fr, fl = sibling("frescanta"), sibling("felinaroi")
v_, u_, m, mix, flat, noise, Face, grid = fr.v_, fr.u_, fr.m, fr.mix, fr.flat, fr.noise, fr.Face, fr.grid
TOWARD, RIGHT, UP, eye_states, around = fr.TOWARD, fr.RIGHT, fr.UP, fl.eye_states, fr.around

BOWL, BOWLLT, BOWLDK, SEAM = "#B47838", "#CB9250", "#8A5629", "#5B3519"
HATC, HATLT, HATDK, GROOVE = "#9A6431", "#BE8748", "#6E4522", "#3D2716"
LEG, LEGLT, LEGDK = "#5E3E2B", "#7D5839", "#3F281C"
BOARD, BOARDDK, ROSE, ROSEDK, BRIDGE, STRING = "#E2BE8E", "#C39A66", "#8A5836", "#4A2C1B", "#7D4F2F", "#EFE3C6"
CAPE, CAPEDK, CAPELT, VIOLET, LINING = "#201D45", "#131129", "#2F2B5C", "#4E3F80", "#1A1735"
MASK, EYE, EYELT = "#16131A", "#C2D2B4", "#F1F8E2"
AT = fr.Place(500, 985, 0.00139, 0.0)
U = AT.U
G1, G2, G3 = noise(3, 9, 4), noise(6, 60, 25), noise(11, 40, 17)


def w(x, y, py):
    """A place by its own measures."""
    x, y, py = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, py))); return np.stack([x * U, y * U, (985 - py) * U], -1)


class Own:
    """Its own frame for ursivia's Drape: across, the height, and out before it."""
    U = U

    def __call__(self, x, py, t=0.0):
        return w(x, -np.asarray(t, float), py)


def lay(k, name, shape, tone, bone="body", share=None, surface="shell"):
    V, F = shape; m.tint(k, name, (V, F), tone(V) if callable(tone) else flat(tone, len(V)), bone, share=share, surface=surface)


def wood(base, light, dark, along=UP, seed=0.0):
    """Wood with its grain along one way."""
    a = np.asarray(along, float); s = unit(*np.cross(a, (0.31, -0.93, 0.2))); t = np.cross(a, s)
    def f(P):
        P = np.asarray(P) / U; q, r, l = P @ s, P @ t, P @ a; n = G1(q + 0.05 * l + seed, r + 0.04 * l); b = G2(q * 0.6 + r + seed, l * 0.5); C = mix(flat(base, len(P)), light, smoothstep(0.0, 0.9, n) * 0.55 + smoothstep(0.1, 0.9, b) * 0.35); return mix(C, dark, smoothstep(0.25, 0.95, -n) * 0.6 + smoothstep(0.2, 0.9, -b) * 0.3)
    return f


# ---- the lute ----------------------------------------------------------------------------------------------------------------------------
_B = np.array([(386, 40, 46, 44), (428, 66, 56, 66), (470, 98, 64, 88), (520, 130, 74, 110), (580, 157, 88, 130), (640, 167, 99, 140), (690, 158, 106, 133), (725, 136, 102, 115), (755, 98, 82, 86), (776, 54, 48, 48), (788, 12, 12, 12)], float)
BW, BF, BK = (around(_B[:, [0, i]]) for i in (1, 2, 3))
front = lambda py: -np.interp(py, (420, 715), (70, 124))                                    # the board's own plane: it leans out as it goes down


def bowl(a, py):
    """The bowl at an angle round it (degrees, 0 before it, 90 at its left hand) and a height."""
    a = np.radians(np.asarray(a, float)); s, c = np.sin(a), np.cos(a); e = lambda q, n: np.sign(q) * np.abs(q) ** (2 / n); f = c > 0; return w(BW(py) * np.where(f, e(s, 2.5), s), np.where(f, -BF(py) * e(c, 2.5), -BK(py) * c), py)


def add_lute(k):
    A, Y = np.meshgrid(np.linspace(0, 360, 80, endpoint=False), np.concatenate([np.linspace(386, 740, 27), np.linspace(748, 788, 8)]), indexing="ij"); P = bowl(A, Y); stave = np.floor((A + 9) / 18); r = np.random.RandomState(3).uniform(-1, 1, 21)[stave.astype(int) % 21]; g = G1(A * 0.9, Y * 0.06 + stave * 9)
    C = mix(flat(BOWL, A.size), BOWLLT, (np.clip(r, 0, 1) * 0.45 + smoothstep(0.1, 0.9, g) * 0.4).ravel()); C = mix(C, BOWLDK, (np.clip(-r, 0, 1) * 0.4 + smoothstep(0.2, 0.9, -g) * 0.45 + smoothstep(735, 785, Y) * 0.35).ravel()); grid(k, "bowl", P, C, "body", surface="shell", out=w(0, 0, 640), closed=True)
    S = Face(k, bowl, w(0, 0, 640), step=0.8, lift=0.0, tag="bowl")
    for i, a in enumerate(np.arange(45, 320, 18)):
        S.line(f"seam{i}", [(a, y) for y in np.linspace(400, 779, 22)], 1.5 * U, SEAM, lift=0.0002, per=1, raw=True, surface="shell", seg=5)
    t = np.linspace(0, 1, 90, endpoint=False); O = spline([(0, 422, 0), (36, 442, 0), (72, 482, 0), (101, 538, 0), (118, 600, 0), (117, 646, 0), (94, 688, 0), (52, 710, 0), (0, 716, 0), (-52, 710, 0), (-94, 688, 0), (-117, 646, 0), (-118, 600, 0), (-101, 538, 0), (-72, 482, 0), (-36, 442, 0)], per=6, closed=True)[:, :2]; c = np.array([0, 590.0])
    board = lambda a, b: w(a, front(b) - 7 + 9 * np.clip(((np.asarray(a) / 120) ** 2 + ((np.asarray(b) - 590) / 150) ** 2), 0, 1.2), b)
    B = Face(k, board, w(0, 60, 590), step=1.0, lift=0.0, tag="board"); hue = lambda Q: mix(mix(flat(BOARD, len(Q)), "#EDD2A8", smoothstep(0, 0.9, G1(Q[:, 0] * 1.2, Q[:, 1] * 0.05)) * 0.6), BOARDDK, smoothstep(0.1, 0.9, G1(Q[:, 0] * 1.1 + 80, Q[:, 1] * 0.05)) * 0.35); B.patch("top", O, hue, centre=c, rings=8, surface="shell")
    E = board(O[:, 0], O[:, 1]); q = [E, E + w(0, 10, 985), E + w(0, 44, 985) + (w(c[0], 0, c[1]) - E) * (1, 0, 1) * 0.1]; grid(k, "boardside", np.stack(q, 1), flat(BOWLDK, len(O) * 3), "body", surface="shell", out=w(0, -60, 590), closed=True)
    B.line("binding", O, 3.4 * U, "#6B4123", closed=True, per=1, raw=True, seg=7); B.line("purfling", c + (O - c) * 0.94, 1.1 * U, "#A57B4B", lift=0.0004, closed=True, per=1, raw=True, seg=5)
    # the rose: rings, a ring of little points, a knot of six cut in the dark of it
    B.disc("rosehole", (0, 541), 45, ROSE, 0.0014, n=44, rings=2); B.disc("rosedark", (0, 541), 31, ROSEDK, 0.0021, n=36, rings=2)
    for i, (R, h, col) in enumerate(((45, 1.7, ROSEDK), (32, 2.2, "#B98C5C"), (9, 1.8, "#C79A66"))):
        B.line(f"rosering{i}", [(math.cos(a) * R, 541 + math.sin(a) * R) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], h * U, col, lift=0.0016, closed=True, per=1, raw=True)
    for i in range(18):
        a = 2 * math.pi * i / 18; e, f = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); B.patch(f"rosepoint{i}", [np.array([0, 541]) + e * p + f * q for p, q in ((36, -4.6), (42, 0), (36, 4.6))], "#E3C08E", 0.0022, rings=1)
    for i in range(6):
        a = math.pi * i / 3; B.line(f"knot{i}", [(math.cos(a + d) * R, 541 + math.sin(a + d) * R) for R, d in ((9, 0), (20, 0.42), (31, 0.0))], 1.8 * U, "#B98C5C", lift=0.0022, per=4); B.line(f"knot_{i}", [(math.cos(a + d) * R, 541 + math.sin(a + d) * R) for R, d in ((9, 0), (20, -0.42), (31, 0.0))], 1.8 * U, "#B98C5C", lift=0.0022, per=4)
    # the bridge like a moustache, and the strings up from it
    y = 641; O = [(0, 17), (13, 12), (28, 7), (44, 8), (55, 2), (58, -8), (50, -13), (43, -8), (34, -8), (0, -9)]; O = [(a, y + b) for a, b in O] + [(-a, y + b) for a, b in O[-2:0:-1]]; F_, K_ = (np.array([board(np.array(a), np.array(b)) + w(0, -h, 985) for a, b in spline([(a, b, 0) for a, b in O], per=3, closed=True)[:, :2]]) for h in (9, -3))
    n = len(F_); mid = board(np.array(0.0), np.array(float(y))) + w(0, -9.5, 985); V = np.vstack([F_, K_, mid[None]]); lay(k, "bridge", outward((V, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[2 * n, (i + 1) % n, i] for i in range(n)])), wood(BRIDGE, "#9A6840", "#57341D", (1, 0, 0)))
    for s in (1, -1):
        lay(k, f"bridgecurl{s}", torus(board(np.array(56.0 * s), np.array(y - 5.0)) + w(0, -4, 985), (0, -1, 0), 6.5 * U, 3.4 * U, seg=18, rseg=7), BRIDGE)
    N = Face(k, board, w(0, 60, 590), step=1.0, lift=0.0, tag="neck"); N.patch("board", [(-17, 404), (17, 404), (22, 474), (0, 480), (-22, 474)], "#6E4527", 0.0024, rings=4)
    for i in range(7):
        x = i - 3; p = board(np.array(x * 8.6), np.array(636.0)) + w(0, -13, 985); a = w(x * 4.6, -66, 398); lay(k, f"string{i}", outward(tube([a, a + (p - a) * 0.5, p, p + w(0, 9, 991)], [1.5 * U] * 4, seg=6, per=1)), STRING, surface="metal"); lay(k, f"tie{i}", ell(p + w(0, 3, 988), np.array([2.8, 4, 4]) * U, sub=1), "#D9C49A", surface="metal")


# ---- the neck that is its face ------------------------------------------------------------------------------------------------------------
_N = np.array([(196, 53, 50), (250, 57, 54), (300, 57, 54), (345, 53, 50), (385, 46, 45), (420, 42, 44)], float)
NW, ND = around(_N[:, [0, 1]]), around(_N[:, [0, 2]])
neck = lambda a, py: w(NW(py) * np.sin(np.radians(a)), -ND(py) * np.cos(np.radians(a)), py)
EYEA, EYEY, EYEH = 29.0, 266.0, (20.0, 12.5)


def add_neck(k):
    for bone, y0, y1 in (("head", 240, 314), ("body", 302, 420)):
        k.add("neck" + bone, m.loft([(w(0, 0, y), NW(y) * U, ND(y) * U, ND(y) * U) for y in np.linspace(y0, y1, 5)], (0, -1, 0), per=4, seg=36), BOWL, bone, surface="shell")


def add_mask(k):
    F = Face(k, neck, w(0, 0, 280), "head", step=0.6, lift=0.0016, tag="mask"); O = [(-84, 256), (-62, 246), (-32, 243), (0, 249), (32, 243), (62, 246), (84, 256), (68, 280), (46, 292), (22, 288), (8, 278), (0, 276), (-8, 278), (-22, 288), (-46, 292), (-68, 280)]
    O = spline([(a, b, 0) for a, b in O], per=5, closed=True)[:, :2]; P = []
    for a, b in ((-84, 0), (0, 84)):                                                             # star-shaped about each eye, so laid in two halves
        H = np.array([q for q in O if a - 1e-6 <= q[0] <= b + 1e-6]); H = H[np.argsort(np.arctan2((H[:, 1] - 266) * 1.0, H[:, 0] - (a + b) / 2))]; F.patch(f"half{a}", H, MASK, centre=((a + b) / 2, 267), rings=6, surface="cloth")
    F.band("tie", [(a, 257 + 3 * math.sin(math.radians(a - 82))) for a in np.linspace(80, 280, 34)], 8.5, MASK, 0.0018, per=1, raw=True)
    lay(k, "knot", ell(neck(180, 260) + w(0, 5, 985), np.array([9, 6, 10]) * U, sub=2), MASK, "head", surface="cloth")

    G = Face(k, neck, w(0, 0, 300), "head", share=lambda P: (lambda t: {"head": t, "body": 1 - t})(smoothstep(330, 296, 985 - P[:, 2] / U)), step=0.6, lift=0.0, tag="grain")
    for i, (a, y0, y1) in enumerate(((-62, 294, 372), (-48, 306, 350), (-30, 300, 344), (-14, 330, 392), (-4, 292, 330), (10, 306, 372), (26, 298, 330), (37, 318, 384), (55, 296, 366), (120, 292, 380), (150, 300, 372), (176, 338, 384), (205, 296, 374), (240, 300, 376))):
        G.line(f"{i}", [(a + 2.5 * math.sin(y / 19 + i), y) for y in np.linspace(y0, y1, 9)], 1.35 * U, SEAM, lift=0.0002, per=2, surface="shell", ends=0.1, seg=5)


# ---- the hat: a wide brim, and the head of the lute's neck for its crown ------------------------------------------------------------------
def add_hat(k):
    hold = "head"; T = np.linspace(0, 2 * math.pi, 84, endpoint=False); c, s = np.cos(T), np.sin(T)                     # T runs from its left hand (+x) by its back (+y)
    wave = 5 * np.sin(2 * T + 0.6) + 4.5 * np.sin(3 * T + 2.1) + 2 * np.sin(5 * T); R0 = 131 + 6 * np.sin(2 * T + 1.2) + 4 * np.sin(3 * T); cut = np.exp(-((T - math.radians(214)) / 0.035) ** 2) * 26 + np.exp(-((T - math.radians(222)) / 0.09) ** 2) * 9
    def ring(r, y, g=1.0):
        q = (r - 44) / 88; ahead = np.maximum(-s, 0) ** 1.5; R = r + (R0 - 131) * q - cut * smoothstep(0.7, 1.0, q) - 9 * ahead * q; return w(R * c, R * s * 0.96, y + (wave - (c * 0.35 + s) * 9 - 9 * ahead) * q * g)               # ahead: a little shorter and higher before the eyes, which show under it when he bows
    top = [ring(r, y) for r, y in ((30, 200), (42, 201), (54, 206), (70, 213), (90, 219), (112, 224), (126, 228), (131, 231))]; low = [ring(r, y) for r, y in ((131, 235), (124, 237), (104, 233), (80, 228), (56, 224), (40, 222))]; P = np.stack(top + low, 0); n, q = P.shape[:2]; V = P.reshape(-1, 3); F = [[i * q + j, i * q + (j + 1) % q, ((i + 1) % n) * q + (j + 1) % q, ((i + 1) % n) * q + j] for i in range(n) for j in range(q)]
    r = np.hypot(V[:, 0], V[:, 1]) / U; a = np.arctan2(V[:, 1], V[:, 0]); g = G1(a * 34, r * 0.09); C = mix(mix(flat(HATC, len(V)), HATLT, smoothstep(0, 0.9, g) * 0.5 + smoothstep(105, 128, r) * 0.35), HATDK, smoothstep(0.1, 0.9, -g) * 0.45 + smoothstep(75, 42, r) * 0.4); C[len(top) * q:] = mix(flat(HATDK, (n - len(top)) * q), GROOVE, smoothstep(110, 60, r[len(top) * q:]) * 0.6); m.tint(k, "brim", outward((V, F)), C, hold, surface="shell")
    # the pegbox, bent back over it and curled
    B = np.array([0.3, 0.954, 0]); S = np.array([0.954, -0.3, 0]); L = spline([(0, 214, 0), (0, 180, 0), (3, 146, 0), (13, 112, 0), (34, 82, 0), (64, 62, 0), (97, 58, 0), (122, 72, 0), (122, 94, 0), (104, 101, 0), (94, 90, 0)], per=7)[:, :2]; n = len(L); t = np.linspace(0, 1, n); Q = B * (L[:, :1] * U) + UP * ((985 - L[:, 1:]) * U); D = np.gradient(Q, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); N = np.cross(D, S);
    if N[0] @ -B < 0:
        N = -N
    hw = np.interp(t, np.linspace(0, 1, 11), (58, 42, 35, 30, 27, 25, 23, 21, 18, 15, 11)); hd = np.interp(t, np.linspace(0, 1, 11), (55, 39, 32, 27, 23, 20, 18, 16, 13, 11, 9)); op = smoothstep(0.05, 0.09, t) * smoothstep(0.62, 0.55, t)
    X = [(-1, 0.86), (-0.9, 1), (-0.68, 1), (-0.64, None), (-0.3, None), (0.3, None), (0.64, None), (0.68, 1), (0.9, 1), (1, 0.86), (1, 0.3), (1, -0.4), (0.86, -0.86), (0.45, -1), (-0.45, -1), (-0.86, -0.86), (-1, -0.4), (-1, 0.3)]; P = np.stack([Q + S * (hw * a * U)[:, None] + N * (hd * (np.where(True, 1 - 0.7 * op, 0) if b is None else b) * U)[:, None] for a, b in X], 1)
    f = wood(HATC, HATLT, HATDK); C = f(P.reshape(-1, 3)).reshape(P.shape)
    for j, (a, b) in enumerate(X):
        if b is None:
            C[:, j] = C[:, j] * (1 - op[:, None]) + srgb(GROOVE) * op[:, None]
    q = len(X); V = np.vstack([P.reshape(-1, 3), Q[:1], Q[-1:]]); C = np.vstack([C.reshape(-1, 3), C[0, :1], C[-1, :1]]); F = [[i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j] for i in range(n - 1) for j in range(q)] + [[n * q, (j + 1) % q, j] for j in range(q)] + [[n * q + 1, (n - 1) * q + j, (n - 1) * q + (j + 1) % q] for j in range(q)]; m.tint(k, "pegbox", outward((V, F)), C, hold, surface="shell")
    lay(k, "curl", ell(Q[-1], np.array([13, 13, 13]) * U, sub=2), f, hold)
    on = lambda u, a, d: np.array([np.interp(u, t, (Q + S * (hw * a * U)[:, None] + N * (hd * d * U)[:, None])[:, i]) for i in range(3)])
    for i in range(6):
        a = (i - 2.5) * 0.2; e = (0.56, 0.5, 0.44, 0.38, 0.31, 0.25)[i]; lay(k, f"hatstring{i}", outward(tube([on(u, a, 0.84 if u < e else 0.62) for u in np.linspace(0.07, e, 14)], [1.2 * U] * 14, seg=5, per=1)), STRING, hold, surface="metal")
    lay(k, "nut", hull([on(u, a, d) for u in (0.084, 0.102) for a in (-0.66, 0.66) for d in (0.7, 0.98)], merge=0), "#CBB285", hold)
    for i, (u, s_, z) in enumerate(((0.2, 1, 1), (0.4, 1, 1), (0.16, -1, 1), (0.29, -1, 1), (0.42, -1, 1))):
        o = on(u, 0, 0.15); d = unit(*(S * s_ + UP * 0.1)); h = np.interp(u, t, hw); a = o + d * (h - 4) * U; lay(k, f"pegshaft{i}", outward(tube([o, a, a + d * 26 * U], [4.6 * U, 5.6 * U, 5 * U], seg=9, per=1)), wood(HATC, HATLT, HATDK, d), hold); lay(k, f"pegcollar{i}", torus(a + d * 5 * U, d, 6.5 * U, 2.6 * U, seg=14, rseg=6), HATDK, hold)
        e = a + d * 34 * U; x = unit(*np.cross(d, TOWARD)); lay(k, f"peghead{i}", outward(m.loft([(e - d * 9 * U, 6 * U, 5 * U, 5 * U), (e, 15 * U, 7.5 * U, 7.5 * U), (e + d * 10 * U, 13 * U, 7 * U, 7 * U), (e + d * 16 * U, 6 * U, 5 * U, 5 * U)], TOWARD, per=4, seg=16, side=x)), wood("#A8703A", "#C68E50", HATDK, d), hold); lay(k, f"pegtip{i}", ell(e + d * 20 * U, np.full(3, 4.6 * U), sub=1), HATDK, hold)


# ---- the cloak --------------------------------------------------------------------------------------------------------------------------------
CLOAK = [(346, -70, 70, 0, 48, 62), (364, -92, 92, 0, 56, 76), (388, -120, 120, 0, 66, 92), (418, -142, 142, 0, 78, 104), (455, -161, 161, 0, 90, 115), (500, -180, 180, 0, 101, 128), (560, -198, 198, 0, 108, 150), (640, -208, 208, 0, 113, 168), (720, -206, 206, 0, 112, 180), (800, -198, 198, 0, 106, 184), (900, -186, 186, 0, 98, 180)]


def add_cloak(k):
    D = u_.Drape(Own(), CLOAK); near = around([(368, 4), (384, 9), (410, 18), (450, 27), (485, 38), (506, 56), (526, 70), (620, 76), (740, 78), (900, 70)]); far = around([(368, 4), (384, 9), (410, 22), (440, 36), (490, 50), (535, 66), (580, 66), (700, 58), (800, 50), (900, 42)])
    hem = around([(40, 893), (52, 872), (66, 896), (78, 868), (92, 836), (118, 812), (180, 800), (240, 806), (268, 826), (288, 852), (304, 874), (318, 890), (330, 896)])
    def phase(T, Y):
        x = np.where(T > 180, T - 360, T); d = np.abs(x); r = np.degrees(np.arctan2(d * 2.1, np.maximum(Y - 340, 1))) * np.sign(x) * 0.074; v = x / 24.0; q = np.maximum(smoothstep(500, 700, Y), smoothstep(50, 160, d)); return r * (1 - q) + v * q + 0.1 * np.sin(Y / 170 + np.radians(x) * 2), d
    def shape(T, Y):
        p, d = phase(T, Y); f = p % 1.0; h = np.sin(np.pi * f ** 0.75) ** 0.8; a = np.interp(Y, (350, 400, 480, 600, 760, 900), (1.5, 6, 11, 14, 19, 23)); return (h - 0.55) * a, h
    def tone(T, Y, s):
        p, d = phase(T, Y); f = p % 1.0; C = mix(flat(CAPE, len(T)), CAPELT, smoothstep(0.55, 1.0, s) * 0.7); C = mix(C, CAPEDK, smoothstep(0.42, 0.05, s) * 0.85); C = mix(C, VIOLET, smoothstep(0.15, 0.03, np.abs(f - 0.64)) * smoothstep(370, 420, Y) * 0.8); return C
    trail = lambda P: (lambda q: {"body": 1 - q, "root": q})(smoothstep(660, 930, 985 - P[:, 2] / U) * 0.75)
    c = D.cloth((near, lambda y: 360 - far(y)), [(0, 377), (25, 371), (55, 355), (110, 347), (250, 347), (305, 355), (335, 371), (360, 377)], hem, relief=lambda T, Y: shape(T, Y), tone=tone, nu=156, nv=50); c.lay(k, "cloak", "body", trail, thick=5, lining=LINING, step=(3, 3))
    for i, u in enumerate((0.0, 1.0)):                                                           # its two front edges, piped in violet
        c.seam(k, f"piping{i}", [(u, q) for q in np.linspace(0.0, 1.0, 14)], 2.6, VIOLET, "body", trail, lift=-1.5, surface="cloth", n=60)
    c.seam(k, "hemline", [(u, 1.0) for u in np.linspace(0, 1, 40)], 2.4, VIOLET, "body", trail, lift=-1.5, surface="cloth", n=170)
    # the collar stands up round it like a horn, open before
    C = u_.Drape(Own(), [(226, -120, 120, -8, 100, 108), (262, -110, 110, -6, 91, 98), (300, -98, 98, -3, 80, 86), (335, -84, 84, 0, 66, 74), (360, -78, 78, 0, 54, 68), (392, -90, 90, 0, 56, 80)])
    e = around([(226, 58), (262, 47), (300, 36), (340, 24), (372, 7), (392, 4)]); rim = around([(20, 300), (40, 268), (56, 251), (74, 254), (110, 246), (180, 238), (250, 246), (286, 254), (304, 251), (320, 268), (340, 300)]); stand = lambda P: (lambda q: {"head": q, "body": 1 - q})(smoothstep(370, 250, 985 - P[:, 2] / U) * 0.4)
    ct = lambda T, Y, s: mix(mix(flat(CAPE, len(T)), CAPEDK, smoothstep(330, 380, Y) * 0.6 + smoothstep(0.2, 0.9, np.sin(T / 7.0)) * 0.3), CAPELT, smoothstep(300, 245, Y) * 0.6 + smoothstep(0.5, 1, np.sin(T / 9.0 + 2)) * 0.4); q = C.cloth((e, lambda y: 360 - e(y)), rim, [(0, 390), (30, 382), (60, 368), (180, 362), (300, 368), (330, 382), (360, 390)], relief=lambda T, Y: (3.0 * np.sin(np.radians(T) * 7) * smoothstep(380, 290, Y), np.zeros_like(T)), tone=ct, nu=110, nv=26); q.lay(k, "collar", "body", stand, thick=6, lining="#2B2553", step=(2, 3))
    q.seam(k, "collarrim", [(0, a) for a in np.linspace(0.96, 0, 8)] + [(u, 0) for u in np.linspace(0.02, 0.98, 40)] + [(1, a) for a in np.linspace(0, 0.96, 8)], 2.8, VIOLET, "body", stand, lift=-2.5, surface="cloth", n=200)
    lay(k, "clasp", ell(w(0, -60, 382), np.array([13, 8, 12]) * U, sub=2), CAPE, surface="cloth"); lay(k, "clasppin", lathe(w(0, -66, 382), (0, -1, 0.05), [(0, 5 * U), (4 * U, 4.5 * U), (7.5 * U, 2 * U), (8 * U, 0), (0, 0)], seg=16), "#A98A52", surface="metal")


# ---- limbs -------------------------------------------------------------------------------------------------------------------------------------
def add_arms(k):
    for bone, L, R, fw, side, size, curls, thumb in (("armR", [(108, 6, 440), (130, -4, 490), (134, -46, 509), (112, -106, 515), (74, -146, 511)], (15, 15.5, 14.5, 11, 7.2), (-0.95, 0.0, -0.3), (-0.25, 0.1, 1.0), 132, ((6, 14, 14), (10, 18, 14), (14, 20, 16), (18, 22, 18)), (0.35, 0.5)),
                                                    ("armL", [(-120, -6, 460), (-146, -30, 545), (-150, -66, 572), (-152, -106, 512), (-138, -122, 446)], (14, 14, 14, 11, 7.2), (0.95, 0.02, -0.06), (0.1, 0.05, -1.0), 132, ((10, 26, 20), (16, 28, 20), (22, 28, 22), (30, 30, 22)), (0.3, 0.6))):
        P = [w(*p) for p in L]; H, _ = u_.hand(P[-1], fw, side, size * U, curls, thumb=thumb, splay=0.26, fat=0.6); share = lambda V, b=bone: {b: np.full(len(V), 0.22), "body": np.full(len(V), 0.78)}
        W = P[-1]; bump = [ell(W - unit(*(W - P[-2])) * 6 * U, np.array([9.5, 9, 9]) * U, sub=2), tube([W + unit(*fw) * size * g * U for g in (0.1, 0.26, 0.42)], np.array([7.5, 9.5, 8]) * U, seg=10, per=3)]; u_.skin_piece(k, bone + "skin", [tube(P, np.array(R) * U, seg=14, per=6)] + H + bump, wood("#AD743A", "#C99252", "#80512A", unit(*(P[-1] - P[-2]))), bone, 0.004, smooth=2, share=share, surface="shell")


def add_legs(k):
    for bone, L, R, toe in (("legR", [(52, 14, 722), (60, 6, 772), (76, -18, 846), (92, 6, 900), (104, 14, 944), (107, 12, 966)], (31, 28, 19, 15.5, 12, 13), (0.22, -1, 0)), ("legL", [(-46, 10, 722), (-46, -2, 772), (-50, -26, 844), (-56, 2, 900), (-58, 16, 944), (-58, 14, 966)], (30, 27, 18.5, 15, 12, 13), (-0.16, -1, 0))):
        P = [w(*p) for p in L]; d = unit(*toe); s = np.cross(d, UP); a = P[-1]; g = lambda f, z, x=0.0: a + (d * f + s * x) * U + UP * ((985 - z) * U - a[2]); S = [tube(P, np.array(R) * U, seg=16, per=6), ell(P[2] + w(0, -6, 987), np.array([19, 17, 21]) * U, sub=2), m.loft([(g(-20, 971), 14 * U, 12 * U, 10 * U), (g(2, 966), 16 * U, 17 * U, 17 * U), (g(36, 971), 17 * U, 13 * U, 13 * U), (g(66, 975), 19 * U, 9 * U, 8.5 * U)], UP, per=4, seg=18, side=s)]
        for i, (x, l, r) in enumerate(((-13, 28, 6.4), (-4.5, 33, 6.2), (4.5, 31, 6), (12.5, 25, 5.6))):
            S.append(tube([g(60, 976, x), g(74, 975, x * 1.12), g(66 + l, 979, x * 1.2)], [r * U * 1.1, r * U, r * U * 0.66], seg=9, per=3))
        V = u_.skin_piece(k, bone + "skin", S, wood(LEG, LEGLT, LEGDK), bone, 0.0062, smooth=2, surface="shell")


def cobzar(src, dest):
    k = Kit(src, coat="shell"); add_neck(k); add_lute(k); add_mask(k); add_hat(k); add_cloak(k); add_arms(k); add_legs(k)
    f = wood(BOWL, BOWLLT, BOWLDK)
    def skin(P, C):
        py = 985 - P[:, 2] / U; return mix(f(P), BOWLDK, smoothstep(262, 236, py) * 0.6 + smoothstep(352, 392, py) * 0.35)
    u_.build(k, skin, voxel=0.0062, smooth=2, band=0.012, wband=0.04)
    almond = v_.soft([(-1.0, -0.3), (-0.5, 0.42), (0.15, 0.78), (0.72, 0.72), (1.06, 0.5), (0.7, -0.16), (0.1, -0.52), (-0.55, -0.56)]); narrow = v_.soft([(-1.02, -0.56), (-0.45, 0.02), (0.2, 0.44), (0.75, 0.66), (1.12, 0.8), (0.72, 0.0), (0.1, -0.56), (-0.55, -0.76)]); from sculptkit import polygon
    def look(u, v):
        C = np.tile(srgb(EYE), (len(u), 1)); q = smoothstep(0.75, 0.1, np.hypot((u - 0.08) / 0.8, (v - 0.12) / 0.7)); C = mix(C, EYELT, q * 0.9); C[np.hypot((u - 0.32) / 0.17, (v - 0.32) / 0.22) < 1] = srgb("#FFFFFF"); return C
    def lay_(state):
        F = Face(k, neck, w(0, 0, 280), "head", step=0.6, lift=0.0026, tag="eye")
        for s in (1, -1):
            if state in ("Open", "Fierce"):
                O = almond if state == "Open" else narrow; O = [(a * s, b) for a, b in O]; O = O if s > 0 else O[::-1]; n = np.array([math.sin(math.radians(EYEA)) * s, -math.cos(math.radians(EYEA)), 0]); k.decal(m.steady(k, neck(EYEA * s, EYEY), n, (0, 0, 1), reach=0.0026), n, np.array(EYEH) * U, lambda u, v, s=s: look(u * s, v), eps=0.0046, rings=12, segs=52, outline=polygon(O))
            else:
                Q = {"Shut": [[(-18, -3), (-8, 4), (4, 5), (18, -2)]], "Smile": [[(-18, 7), (-8, -4), (4, -5), (18, 5)]], "Squeeze": [[(17, -8), (-15, 1)], [(-15, 1), (17, 9)]]}[state]
                for i, a in enumerate(Q):
                    F.line(f"{s}{i}", [((EYEA + x * 1.05) * s, EYEY + y) for x, y in a], 3.0 * U, EYE, per=5, lift=0.0024, surface="shell", ends=0.35)
    eye_states(k, lay_); fr.steady_head(k, 0.12); k.export(dest)


if __name__ == "__main__":
    cobzar(*args())
