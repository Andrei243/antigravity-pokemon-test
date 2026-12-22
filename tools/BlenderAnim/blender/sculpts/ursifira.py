# Ursifira, the measurer (Carpathia No. 10237), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ursifira.py -- <the export's Ursifira.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10237-Ursifira.jpg) and its brief (CP-dex-6, "237. Ursifira: the
# measurer"): the second of the three Fates, in her prime. A tall hind with a stag's antlers hung with chains of gold beads,
# her head bent on a long neck, her eyes closed; ears like great leaves that droop; a robe of green woven with leaves and
# edged with gold, a mantle of leaves heaped on her shoulders, a high collar that runs down to a point; wide sleeves open
# on dark green, leaves that lap one over another from the waist, a train that sweeps away behind, all of it parted before
# one long hoofed leg. Between her hands, one raised and one low, she measures a golden thread whose knots shine like stars.
#
# The picture looks to the right and the game shows a model looking to the left: it is laid out mirrored (a place's px is
# 1024 less the picture's), in the sisters' frame (ursivia.py: Place, Drape, folds, sleeve, hand, thread).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spline, outward, sibling, args

u_ = sibling("ursivia")
c_ = sibling("cerbel")                       # its deer's head and Bunch of leaves
star = sibling("taleform").star
m, ramp, mix = u_.m, u_.ramp, u_.mix
TOWARD, RIGHT, UP = u_.TOWARD, u_.RIGHT, u_.UP

COAT, COATLT, COATDK, MUZZLE = "#7FA671", "#A9C596", "#557C54", "#5F8058"
ROBE, ROBELT, ROBEDK, LINING = "#4F7D3F", "#79A050", "#2C5139", "#24443A"
LEAF, LEAFLT, LEAFDK = "#5B8C46", "#8DB457", "#35633F"
GOLD, GOLDDK = "#DDB24A", "#A87E2C"
HORN, HORNLT, HORNDK = "#8B7F5C", "#B8AC84", "#5F5540"
HOOF, INK = "#5E7A44", "#1F3A2A"
AT = u_.Place(455, 1008, 0.00138)
X = lambda pts: [(1024 - p[0], *p[1:]) for p in pts]                       # the picture's own places, mirrored


def robe_tone(T, Y, s):
    C = mix(np.tile(srgb(ROBE), (len(T), 1)), ROBEDK, smoothstep(700, 960, Y) * 0.25); C = mix(C, ROBELT, 0.35 * smoothstep(0.3, 1.0, np.sin(np.radians(T * 2.0 + 40) + Y * 0.011)))
    return mix(C, ROBEDK, s * 0.95)


def leaf_on(k, name, D, th, py, dx, dy, width, lift, light, dark, bone="body", share=None, rib=None, n=11, thick=4.0):
    """A leaf of cloth laid over a drape: from (th, py) dx across it (to the picture's right on the side toward the camera) and
    dy down, in pixels, bowed and folded on its midrib, one half lighter; it lifts off as it goes."""
    L = math.hypot(dx, dy); a = np.linspace(0, 1, n); b = np.array([-1, -0.72, -0.3, 0, 0.3, 0.72, 1.0]); A, B = np.meshgrid(a, b, indexing="ij"); w = width / 2 * np.sin(np.pi * A ** 0.72) ** 0.85 * (1 - 0.12 * np.abs(np.sin(A * 13)) * (np.abs(B) > 0.9)) + 0.6
    l, r = D.row(py + dy * 0.5)[:2]; deg = 57.3 / max((r - l) / 2, 40)
    H = py + dy * A + (-dx / L) * w * B; T = th + (dx * A + (dy / L) * w * B + 0.1 * L * np.sin(np.pi * A)) * deg
    P = D.put(T, H, lift + 10 * np.sin(np.pi * np.clip(A, 0, 1)) * (1 - B * B) + 5 * A ** 3 * 2)
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    if (N * (P - D.put(T, H, 0))).sum() < 0:
        P, N, A, B = P[:, ::-1], -N[:, ::-1], A[:, ::-1], B[:, ::-1]
    C = np.where(B[..., None] > 0, srgb(light), srgb(dark) * 0.35 + srgb(light) * 0.65); C = C * (1 - 0.35 * smoothstep(0.35, 0.0, A))[..., None]
    C = np.where((np.abs(np.sin((A - np.abs(B) * 0.25) * 17)) < 0.16)[..., None] & (np.abs(B) > 0.05)[..., None], C * 0.8, C); C[(np.abs(B) > 0.95) | (np.abs(B) < 0.05)] = srgb(dark)
    c = u_.Cloth(P, N, C, D.at.U); c.lay(k, name, bone, share, thick=thick, lining=dark, step=(3, 3), surface="leaf")
    if rib:                                                                                               # else its midrib is only a dark line
        u_.cord_of(k, name + "rib", D.put(th + (dx * a + 0.1 * L * np.sin(np.pi * a)) * deg, py + dy * a, lift + 10 * np.sin(np.pi * a) + 10 * a ** 3 + 1.5)[1:-1], np.array([2.6, 2.4, 1.2]) * D.at.U, rib, bone, share=share, surface="metal", seg=5)


def add_robe(k, at):
    share = u_.grounded(at, 560, 900)
    D = Drape = u_.Drape(at, [(520, 378, 520, 0, 62, 60), (600, 356, 570, 0, 84, 84), (700, 340, 626, 0, 106, 112), (800, 330, 680, 0, 122, 144), (880, 322, 738, 0, 136, 178), (935, 314, 796, 0, 146, 206), (975, 306, 842, 0, 156, 232), (994, 300, 876, 0, 164, 250)])
    a, b = [(520, -8), (700, 3), (994, 2)], [(520, 352), (600, 330), (700, 317), (850, 313), (994, 309)]
    n = 15; f0, f1 = u_.fan(-6, 340, n, 7), u_.fan(2, 309, n, 7); L = [[(520, p), (740, p * 0.45 + q * 0.55), (994, q)] for p, q in zip(f0, f1)]
    hem = lambda T: 993 - 10 * np.sin(np.radians(T * 3.5)) ** 2 - 26 * smoothstep(290, 309, T)
    C = D.cloth((a, b), 540, hem, relief=u_.pleats(L, [(540, 3), (740, 9), (900, 15), (994, 18)], ref=16), tone=robe_tone, nu=132, nv=40).lay(k, "robe", share=share, thick=4, lining=LINING, step=(1, 9))
    # gold along its two front edges and its hem, and vines that climb slantwise over the train
    q = np.linspace(0.06, 1, 15)
    C.seam(k, "edgenear", [(0.0, v) for v in q], 4.6, GOLD, share=share, n=70, lift=0); C.seam(k, "edgefar", [(1.0, v) for v in q], 4.6, GOLD, share=share, n=70, lift=0); C.seam(k, "hemgold", [(v, 1.0) for v in np.linspace(0, 1, 90)], 4.2, GOLD, share=share, n=200, lift=0, seg=5)
    for i, V in enumerate(([(0.0, 0.34), (0.035, 0.5), (0.075, 0.66), (0.13, 0.8), (0.2, 0.88), (0.27, 0.87)], [(0.0, 0.58), (0.03, 0.7), (0.07, 0.82), (0.12, 0.91), (0.18, 0.96)], [(0.13, 0.42), (0.18, 0.6), (0.25, 0.74), (0.34, 0.82), (0.42, 0.8)], [(0.3, 0.58), (0.37, 0.72), (0.46, 0.83), (0.56, 0.87), (0.64, 0.83)], [(0.55, 0.56), (0.62, 0.7), (0.71, 0.81), (0.81, 0.85), (0.89, 0.8)], [(1.0, 0.5), (0.965, 0.66), (0.92, 0.8), (0.87, 0.9)])):
        C.seam(k, f"vine{i}", V, 4.4, GOLD, share=share, lift=8, n=30)
    # leaves woven at the foot of the train
    for i, (th, py, dx, dy, w, lt) in enumerate(((26, 872, 34, 92, 52, LEAFLT), (54, 896, 50, 78, 46, LEAF), (82, 872, 62, 104, 56, LEAFLT), (118, 886, 40, 92, 54, LEAF), (152, 872, 16, 104, 56, LEAFLT), (190, 886, -12, 92, 52, LEAF), (232, 868, -26, 100, 48, LEAFLT), (284, 850, -14, 100, 42, LEAF))):
        leaf_on(k, f"hemleaf{i}", D, th, py, dx, dy, w, 14, lt, LEAFDK, share=share, rib="#A5C25E")
    # rows of great leaves lapping from the waist, longer to the side the robe sweeps to
    rs = np.random.RandomState(3); j = 0
    for row, (y, ln, w, lift, T0, T1, num) in enumerate(((672, 158, 76, 13, 14, 312, 9), (594, 150, 72, 19, 8, 324, 9), (520, 136, 66, 25, 2, 352, 9))):
        for i in range(num):
            th = T0 + (T1 - T0) * (i + 0.35 * (row % 2)) / (num - 0.5); z = math.sin(math.radians(th)); lean = 0.42 * z + 0.12
            leaf_on(k, f"skirtleaf{j}", D, th, y + rs.uniform(-8, 8), ln * lean * (1 if math.cos(math.radians(th)) > -0.2 else -1) * (1 if math.cos(math.radians(th)) > -0.2 else 0.6), ln * (0.92 + 0.12 * max(z, 0)), w, lift, (LEAF, LEAFLT, "#6B9C4C")[(i + row) % 3], LEAFDK, share=share); j += 1
    # the long panel that hangs before her, gold at its edges, run to a point
    S = u_.Drape(at, [(500, 378, 520, 0, 74, 60), (600, 360, 560, 0, 104, 84), (700, 340, 620, 0, 128, 112), (830, 330, 690, 0, 142, 144)])
    f = lambda py: np.interp(py, [500, 600, 700, 760, 830], [22, 27, 24, 17, 1])
    c = [(500, -14), (600, -24), (700, -31), (830, -33)]; mid = u_.around(c); E = S.cloth((lambda y: mid(y) - f(y) * 0.8, lambda y: mid(y) + f(y) * 0.8), 505, 828, tone=lambda T, Y, s: mix(np.tile(srgb("#4C7A45"), (len(T), 1)), LEAFDK, 0.0 * s), nu=15, nv=34).lay(k, "panel", share=share, thick=4, lining=LINING, step=(2, 4))
    for e in (0, 1):
        E.seam(k, f"paneledge{e}", [(e, v) for v in np.linspace(0, 1, 12)], 4.4, GOLD, share=share, n=60, lift=0)
    E.seam(k, "panelstem", [(0.5, v) for v in np.linspace(0.12, 0.86, 8)], 3.0, "#8DB457", share=share, lift=2)
    for i, v in enumerate((0.2, 0.32, 0.44, 0.56, 0.67, 0.77)):
        for g in (1, -1):
            E.seam(k, f"panelleaf{i}{g}", [(0.5, v + 0.05), (0.5 + 0.2 * g, v - 0.012), (0.5 + 0.34 * g, v - 0.052)], 5.6, "#8DB457", share=share, lift=1.5, surface="leaf")


def add_bodice(k, at):
    D = u_.Drape(at, [(370, 392, 506, 0, 44, 42), (398, 372, 526, 0, 58, 52), (440, 372, 528, 1, 66, 56), (500, 380, 522, 1, 62, 58), (560, 366, 548, 0, 78, 74)])
    lines = [[(y, t + (y - 380) * 0.1) for y in (380, 470, 560)] for t in u_.fan(-180, 180, 13, 5)]
    C = D.cloth((-180, 180), [(-180, 376), (-62, 378), (-26, 420), (-4, 462), (14, 424), (46, 378), (180, 376)], 552, relief=u_.pleats(lines, [(380, 4), (560, 7)], ref=20), tone=robe_tone, nu=60, nv=20, closed=True).lay(k, "bodice", thick=4, lining=LINING, step=(4, 5))
    for i, (p, q) in enumerate((((62, 424), (-24, 540)), ((-86, 424), (-26, 520)), ((112, 424), (214, 540)), ((248, 424), (150, 540)))):
        a, b = np.array(p, float), np.array(q, float); P = D.put(*(np.stack([a + (b - a) * v + np.array([10, 0]) * math.sin(v * 3.1) for v in np.linspace(0, 1, 14)]).T), 9)
        u_.cord_of(k, f"lace{i}", P, 3.8 * at.U, GOLD, "body", surface="metal")
    # the collar: high round her nape, down before her to a point
    D = u_.Drape(at, [(236, 414, 502, -4, 42, 44), (300, 398, 506, -2, 54, 52), (350, 388, 516, 0, 66, 58), (400, 376, 530, 2, 82, 62), (460, 384, 520, 3, 90, 60), (500, 392, 508, 3, 88, 56)])
    top = [(-34, 470), (-10, 400), (20, 340), (60, 286), (110, 256), (180, 244), (250, 262), (290, 312), (312, 388), (326, 470)]; low = [(-34, 500), (-10, 478), (20, 430), (60, 400), (110, 384), (180, 376), (250, 388), (290, 420), (312, 468), (326, 500)]
    C = D.cloth((-34, 326), top, low, tone=lambda T, Y, s: mix(np.tile(srgb("#4E7F45"), (len(T), 1)), ROBELT, 0.5 * smoothstep(0.2, 1, np.sin(np.radians(T * 6)))), nu=72, nv=14).lay(k, "collar", thick=6, lining=ROBEDK, step=(2, 4))
    v = np.linspace(0, 1, 40); C.seam(k, "collartop", [(x, 0) for x in v], 5.4, GOLD, n=110, lift=0); C.seam(k, "collarlow", [(x, 1) for x in v], 5.0, GOLD, n=110, lift=0)
    C.seam(k, "collarvein", [(x, 0.5 + 0.28 * math.sin(x * 14)) for x in v], 3.6, GOLD, n=110, lift=1)


def add_mantle(k, at):
    """The mantle: leaves heaped thick on either shoulder, each layer over the one below."""
    rs = np.random.RandomState(11)
    for s, b, c, R in ((1, "R", (522, 342, 12), (66, 50, 58)), (-1, "L", (372, 340, -12), (54, 48, 56))):
        B = c_.Bunch(); o = at(*c); U = at.U
        r = np.array((R[0], R[2], R[1])) * U; B.add(ell(o, r * 0.8, sub=3), LEAFDK)
        for row in range(6):
            el = math.radians((-46, -22, 2, 26, 50, 74)[row]); n = (12, 14, 15, 13, 9, 5)[row]
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * (row % 2) + rs.uniform(-0.2, 0.2)) / n; h = np.array([math.cos(a), math.sin(a), 0]); d = h * math.cos(el) + UP * math.sin(el); fall = h * math.sin(el) - UP * math.cos(el)
                p = o + d * r * 0.74 - fall * 14 * U; w = unit(*(fall * 0.8 + d * (0.62 + 0.03 * row) + h * 0.2 + rs.normal(0, 0.13, 3))); g = rs.uniform(0.85, 1.2)                    # each hangs out over the row below
                B.leaf(p, w, 46 * U * g, 30 * U * g, (LEAFLT, "#7CAA50", LEAF)[rs.randint(3)], LEAFDK if row < 2 else "#4A7A40", face=d + UP * 0.35, curl=-0.12, fold=0.22, thick=0.005, n=4)
        B.put(k, f"mantle{b}", "body")


def add_sleeves(k, at):
    tone = lambda T, Y, s: mix(mix(np.tile(srgb(ROBE), (len(T), 1)), ROBELT, 0.35 * smoothstep(560, 420, Y)), ROBEDK, s)
    for b, st, path in (("R", [((506, 386, 28), 26, 26, 28, 0), ((550, 414, 34), 26, 44, 33, 0), ((590, 456, 42), 25, 84, 36, 6), ((622, 494, 56), 24, 122, 36, 10), ((646, 516, 68), 23, 150, 34, 14)], (0, 1)),
                        ("L", [((398, 386, -24), 26, 26, 28, 0), ((356, 420, -14), 26, 52, 33, 0), ((330, 432, 8), 25, 98, 34, 4), ((306, 418, 28), 26, 146, 34, 10), ((288, 402, 40), 25, 184, 32, 14)], (0, 1))):
        C = u_.sleeve(at, [(at(*p), *r) for p, *r in st], tone, folds=6, amp=7, seed=2 if b == "R" else 5).lay(k, f"sleeve{b}", f"arm{b}", thick=5, lining=LINING, step=(2, 5))
        C.seam(k, f"cuff{b}", [(v, 1.0) for v in np.linspace(0, 1, 45)], 5.0, GOLD, f"arm{b}", n=90, lift=0); C.seam(k, f"cuffin{b}", [(v, 0.8) for v in np.linspace(0, 1, 45)], 3.4, GOLD, f"arm{b}", n=90, lift=1.5)
        for i, v in enumerate((0.22, 0.3, 0.36, 0.42)):                                                     # leaves sewn in the band, and gold crossing at the shoulder
            for w in (v, 1 - v):
                C.seam(k, f"sew{b}{i}{w > 0.5}", [(w, 0.86), (w + 0.02, 0.91), (w, 0.97)], 6.0, "#A5C25E", f"arm{b}", lift=1, surface="leaf")
        for i, (p, q) in enumerate(((0.05, 0.3), (0.34, 0.08))):
            C.seam(k, f"cross{b}{i}", [(v, p + (q - p) * f + 0.03 * math.sin(6 * f)) for f, v in zip(np.linspace(0, 1, 30), np.linspace(-0.5, 0.5, 30))], 4.0, GOLD, f"arm{b}", n=60, lift=1.5)


HANDR, HANDL = (706, 546, 104), (226, 338, 66)                              # where finger and thumb hold the thread


def add_arms(k, at):
    U = at.U
    def tone(P):
        C = np.tile(srgb(COAT), (len(P), 1)); px, py, t = at.back(P); return mix(C, COATLT, smoothstep(-0.2, 0.9, np.sin(px * 0.08) * np.cos(py * 0.07)) * 0.3)
    L = at.line([(560, 430, 36), (604, 472, 50), (640, 502, 70), (662, 522, 84)]); W = at(662, 522, 84)
    H, _ = u_.hand(W, at(700, 542, 100) - W, UP * 0.8 + TOWARD * 0.7, 78 * U, [(52, 52, 30), (22, 24, 14), (6, 16, 12), (-10, 12, 10)], thumb=(0.1, 0.95), splay=0.13)
    u_.skin_piece(k, "armskinR", [tube(L, np.array([19, 17, 14, 12]) * U, seg=14, per=5)] + H, tone, "armR", 0.0058)
    L = at.line([(352, 432, -8), (312, 424, 18), (276, 396, 42), (252, 374, 54)]); W = at(252, 374, 54)
    H, _ = u_.hand(W, at(224, 336, 62) - W, RIGHT * 0.9 + TOWARD * 0.6, 80 * U, [(48, 50, 26), (18, 20, 12), (4, 14, 10), (-12, 10, 8)], thumb=(0.1, -0.95), splay=0.13)
    u_.skin_piece(k, "armskinL", [tube(L, np.array([19, 17, 14, 12]) * U, seg=14, per=5)] + H, tone, "armL", 0.0058)


def add_thread(k, at):
    n = unit(*(TOWARD + UP * 0.17)); A = [HANDL, (280, 402, 96), (350, 462, 118), (440, 506, 126), (530, 532, 124), (620, 546, 116), HANDR]
    S = [(0, {"armL": 1}), (0.12, {"armL": 0.8, "body": 0.2}), (0.5, {"armL": 0.2, "armR": 0.2, "body": 0.6}), (0.88, {"armR": 0.8, "body": 0.2}), (1, {"armR": 1})]
    u_.thread(k, "thread", at.line(A), 5.0 * at.U, S)
    u_.thread(k, "threadR", at.line([HANDR, (709, 600, 106), (708, 660, 108), (722, 734, 110), (752, 800, 112), (800, 862, 114)]), np.array([5, 5, 4.8, 3.6, 1.2]) * at.U, [(0, {"armR": 1}), (1, {"armR": 1})])
    u_.thread(k, "threadL", at.line([HANDL, (228, 400, 68), (226, 470, 70), (231, 560, 72), (228, 620, 72), (214, 676, 72)]), np.array([5, 5, 4.8, 3.6, 1.2]) * at.U, [(0, {"armL": 1}), (1, {"armL": 1})])
    P = spline(at.line(A), n=101)
    for i, (c, r, b, s) in enumerate(((P[48], 19, "armL", (0.23, 0.19, 0.58)), (P[66], 15, "armL", (0.12, 0.45, 0.43)), (at(708, 655, 110), 18, "armR", None), (at(226, 462, 72), 17, "armL", None))):
        for j, (g, col, th) in enumerate(((1.0, "#FFD65C", 0.007), (0.62, "#FFF6CC", 0.0125))):
            V, F = star(c, n, r * g * at.U, points=4, depth=0.34, thick=th); m.tint(k, f"knot{i}{j}", (V, F), np.tile(srgb(col), (len(V), 1)), b, share=None if s is None else (lambda P, s=s: {b: np.full(len(P), w) for b, w in zip(("armL", "armR", "body"), s)}), glow="#FFC23A" if j == 0 else "#FFE27A")


H0 = m.Head(AT(454, 186, 6), 27, 6, 0.222)                                 # her head, bent, in shares of its own length


def add_antlers(k, at):
    U = at.U; s_ = 1.06
    P = lambda pts, s: [at(1024 - (600 + (x - 600) * s_), 176 + (y - 176) * s_, 6 + t * s) for x, y, t in pts]
    near = [([(590, 176, 14), (568, 160, 20), (540, 147, 28), (515, 122, 38), (487, 88, 48), (468, 56, 54), (453, 24, 58)], (12, 11.5, 10.5, 9.5, 8, 6, 2.5)), ([(500, 104, 42), (494, 74, 52), (499, 48, 58), (512, 34, 60)], (8, 7, 5, 2)), ([(542, 147, 28), (524, 118, 22), (520, 88, 18), (529, 62, 16)], (8.5, 7.5, 5.5, 2)),
            ([(536, 146, 30), (508, 142, 44), (482, 130, 54), (464, 102, 60)], (9, 7.5, 5.5, 2)), ([(572, 160, 22), (560, 138, 14), (561, 118, 10), (566, 98, 8)], (7.5, 6.5, 4.5, 2)), ([(566, 166, 22), (546, 170, 32), (524, 164, 38)], (7, 5.5, 2))]
    far = [([(628, 176, -14), (642, 156, -22), (646, 130, -30), (652, 98, -40), (664, 62, -50), (682, 26, -56)], (11.5, 11, 9.5, 8, 6, 2.5)), ([(645, 134, -30), (632, 112, -22), (627, 90, -18), (631, 62, -16)], (8, 6.5, 5, 2)), ([(652, 100, -40), (664, 84, -52), (670, 70, -58)], (7, 5.5, 2)),
           ([(646, 140, -28), (662, 124, -40), (668, 106, -46), (667, 88, -48)], (7.5, 6, 4.5, 2)), ([(638, 160, -20), (624, 142, -12), (618, 122, -8)], (7, 5.5, 2))]
    for b, T, s in (("R", near, 1), ("L", far, 1)):
        S = [tube(P(p, s), np.array(r) * 1.12 * U, seg=10, per=4) for p, r in T]; V, F = m.join(S)
        r = np.concatenate([np.full(len(x[0]), i) for i, x in enumerate(S)]); L = np.concatenate([np.concatenate([u_.along(x[0], spline(P(p, s), per=6))]) for x, (p, _) in zip(S, T)])
        C = ramp(np.where(r == 0, L, 0.35 + 0.65 * L), [(0, HORNDK), (0.3, HORN), (0.8, HORNLT), (1, HORNLT)]); V, F = outward((V, F)); C = mix(C, HORNDK, smoothstep(0.5, 1, np.sin(V[:, 0] * 260 + V[:, 2] * 90)) * 0.35)
        m.tint(k, f"antler{b}", (V, F), C, "head", surface="shell")
    # chains of gold beads slung from tine to tine
    for i, (pts, beads) in enumerate((([(526, 84, 20), (548, 108, 30), (580, 121, 34), (612, 108, 26), (636, 80, -10)], (0.24, 0.5, 0.74)), ([(497, 100, 48), (497, 128, 58), (506, 164, 62), (528, 176, 58), (550, 166, 40)], (0.2, 0.52, 0.78)), ([(664, 106, -44), (664, 134, -48), (658, 160, -44), (646, 172, -30)], (0.3, 0.68)))):
        L = spline(P(pts, 1), n=31); u_.cord_of(k, f"chain{i}", L, 3.2 * U, GOLD, "head", surface="metal", seg=5)
        for j, q in enumerate(beads):
            k.add(f"bead{i}{j}", outward(ell(L[int(q * 30)], np.full(3, (8.5, 11, 8.5)[j % 3] * U), sub=2)), GOLD, "head", fuse=False, surface="metal")


def add_ears(k, H, at):
    """Ears like great leaves, drooping from the crown, their lower edge torn in lobes, a vein down them."""
    for s, b, line, up, dn in ((1, "R", [(476, 190, 28), (520, 196, 40), (566, 214, 48), (612, 246, 52), (644, 288, 52), (656, 330, 48)], (10, 24, 30, 26, 19, 3), (14, 34, 46, 38, 20, 3)), (-1, "L", [(414, 192, -22), (384, 202, -10), (350, 220, 0), (318, 244, 6), (292, 280, 8), (280, 318, 6)], (10, 20, 25, 23, 17, 3), (13, 28, 38, 32, 18, 3))):
        n = 29; P0 = spline(at.line(line), n=n); T = np.gradient(P0, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); face = unit(*(TOWARD + UP * 0.15)); W = np.cross(T, face); W *= np.sign((W @ UP))[:, None]; W /= np.linalg.norm(W, axis=1, keepdims=True); q = np.linspace(0, 1, n)
        g = np.array([-1, -0.8, -0.45, -0.12, 0, 0.12, 0.45, 0.8, 1.0]); lob = 1 - 0.42 * np.abs(((q * 3.4 + 0.15) % 1.0)) ** 2.2 * smoothstep(0.12, 0.3, q) * smoothstep(1.0, 0.8, q)
        a, d = np.interp(q, np.linspace(0, 1, 6), up) * at.U, np.interp(q, np.linspace(0, 1, 6), dn) * lob * at.U
        w = np.where(g[None] > 0, g[None] * a[:, None], g[None] * d[:, None]); P = P0[:, None] + W[:, None] * w[..., None] + face * (0.32 * np.abs(w))[..., None] - UP * 0
        N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); G = np.tile(g, (n, 1))
        if (N @ face).mean() < 0:
            P, N, G = P[:, ::-1], -N[:, ::-1], G[:, ::-1]
        C = np.where((G > 0)[..., None], srgb("#86B06C"), srgb("#4F8248")); C = C * (0.72 + 0.28 * smoothstep(0, 0.3, q))[:, None, None]; C[np.abs(G) < 0.05] = srgb("#2F5A3A"); C = np.where((np.abs(np.sin((q[:, None] + np.abs(G) * 0.12) * 21)) < 0.13)[..., None] & (np.abs(G) > 0.2)[..., None], C * 0.78, C)
        u_.Cloth(P, N, C, at.U).lay(k, f"earleaf{b}", "ear" + b, thick=6, lining=COAT, step=(2, 2), surface="leaf")


EYE, EYEN, EYEH = (0.29, -0.31, 0.09), (0.95, -0.42, 0.12), (0.028, 0.02)


def add_face(k, H, tree):
    c_.mouth(k, H, tree, INK, r=0.016)
    # the circlet drawn in gold on her brow: a point between the eyes, two arms that rise to the antlers, a leaf and three drops
    def crown(name, pts, r, col=GOLD):
        P = []
        for x, y, z in pts:
            d = H.way(x * 1.2, -0.35, 1.0); p = u_.cast(tree, H.at(x, y, z) + d * 0.2, -d)
            if p is not None:
                P.append(p + d * 0.001)
        if len(P) > 1:
            k.add(name, outward(tube(P, [r * 0.4] + [r] * (len(P) - 2) + [r * 0.4], seg=6, per=4)), col, "head", fuse=False, surface="metal")
    for s in (1, -1):
        crown(f"circlet{s}", [(0, -0.44, 0.2), (0.05 * s, -0.33, 0.25), (0.13 * s, -0.2, 0.3), (0.15 * s, -0.05, 0.3)], 0.0048); crown(f"circletin{s}", [(0, -0.3, 0.25), (0.055 * s, -0.2, 0.3), (0.0, -0.06, 0.3)], 0.0036)
        for i, (x, y) in enumerate(((0.2, -0.26), (0.25, -0.17), (0.27, -0.06))):
            crown(f"drop{s}{i}", [(x * s, y - 0.03, 0.25), (x * s, y, 0.25), (x * s, y + 0.035, 0.25)], 0.0062)
    crown("gem", [(0, -0.29, 0.27), (0, -0.2, 0.3), (0, -0.1, 0.3)], 0.0085, "#9CC25A")


def eyes(k, H):
    """Closed: her calm. A line that curves down under a lid, with lashes at its end; angry, two slits of gold light."""
    P, F, _ = k.surfaces[k.name]; tree = m.tree_of((P, F)); r = 0.0036
    LINES = {"Open": [(-1.15, 0.2), (-0.6, -0.36), (0.1, -0.55), (0.75, -0.3), (1.3, 0.12)], "Shut": [(-1.1, 0.0), (-0.5, -0.3), (0.1, -0.38), (0.7, -0.24), (1.25, 0.05)], "Smile": [(-1.1, -0.4), (-0.5, 0.2), (0.1, 0.36), (0.6, 0.18), (1.15, -0.35)]}
    def lay(state):
        if state == "Fierce":
            for s in (1, -1):
                n = H.way(EYEN[0] * s, *EYEN[1:]); c = m.steady(k, H.at(EYE[0] * s, *EYE[1:]), n, (0, 0, 1), reach=0.0024)
                o = u_.polygon([(q * s, v) for q, v in ([(-1.1, -0.3), (-0.3, 0.12), (0.5, 0.42), (1.2, 0.62), (0.7, -0.1), (0.1, -0.5), (-0.6, -0.55)][::s])])
                def look(a, b):
                    C = np.tile(srgb("#FFE27A"), (len(a), 1)); C[np.hypot((a * s - 0.05) / 0.22, (b + 0.05) / 0.6) < 1] = srgb("#8A5A14"); return C
                k.decal(c, n, (EYEH[0] * 1.25, EYEH[1] * 1.35), INK, eps=0.003, rings=8, segs=60, outline=o); k.decal(c, n, EYEH, look, eps=0.0046, rings=14, segs=60, outline=o)
            u_.mark(k, "lash", H, tree, EYE, EYEN, EYEH, [(-1.3, -0.3), (-0.3, 0.3), (0.6, 0.66), (1.5, 0.9)], r * 1.2, INK, lift=0.005)
        elif state == "Squeeze":
            u_.mark(k, "lash", H, tree, EYE, EYEN, EYEH, [(1.1, 0.6), (0.2, 0.2), (-0.9, -0.05)], r, INK); u_.mark(k, "lash_", H, tree, EYE, EYEN, EYEH, [(-0.9, -0.05), (0.2, -0.28), (1.1, -0.65)], r, INK)
        else:
            u_.mark(k, "lash", H, tree, EYE, EYEN, EYEH, LINES[state], r, INK)
            if state != "Smile":
                for i, (a, b) in enumerate(((0.75, -0.3), (1.25, 0.05))):
                    u_.mark(k, f"hair{i}", H, tree, EYE, EYEN, EYEH, [(a, b), (a + 0.25, b - 0.2), (a + 0.55, b - 0.3)], r * 0.75, INK)
        u_.mark(k, "brow", H, tree, EYE, EYEN, EYEH, [(-0.7, 1.5), (0.1, 1.95), (0.9, 1.75)] if state != "Fierce" else [(-1.1, 0.95), (0.1, 1.5), (1.1, 1.9)], r * 1.25, COATDK)
    k.eye_states(lay)


def ursifira(src, out):
    k = Kit(src, coat="skin"); at = AT; H = H0
    c_.deer_head(k, H, c_.FAWN, COAT, "#4A6B48", jowl=1.0, pad_r=0.82)
    k.add("neck", tube(at.line([(470, 206, 0), (466, 262, -2), (458, 326, 2), (452, 390, 10), (450, 470, 16)]), np.array([32, 33, 39, 46, 44]) * at.U, seg=18, per=5), COAT, "head", surface="skin")
    # the leg that steps through the parting: a hind's, thick at the thigh, then a long fine shank; the other behind it
    for n, L, r, h in (("near", [(450, 610, 14), (443, 676, 32), (446, 748, 52), (458, 806, 44), (446, 880, 48), (436, 932, 64), (430, 984, 86)], (44, 46, 34, 21, 16.5, 16, 16), 0.029), ("far", [(484, 620, 6), (492, 740, 0), (500, 826, -30), (490, 900, -26), (482, 984, -8)], (34, 25, 16, 13.5, 14), 0.025)):
        k.add(f"leg{n}", tube(at.line(X([(1024 - x, y, t) for x, y, t in L])), np.array(r) * at.U, seg=16, per=5), COAT, "root", surface="skin"); e = at(*L[-1]); m.cloven(k, f"hoof{n}", e[0], e[1] - 0.006, h, 0.045, HOOF, "root")
    tree = m.tree_of(k._fuse(0.0066, 3)); add_face(k, H, tree)
    add_bodice(k, at); add_robe(k, at); add_mantle(k, at); add_sleeves(k, at); add_arms(k, at); add_thread(k, at); add_antlers(k, at); add_ears(k, H, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; px, py, t = at.back(P); f = (q[:, 1] < 0.1) & (np.linalg.norm(q, axis=1) < 1.1); f = f * 1.0
        C = np.tile(srgb(COAT), (len(P), 1)); C = mix(C, COATLT, f * smoothstep(-0.06, -0.24, q[:, 2]) * 0.85)
        C = mix(C, COATLT, smoothstep(0.35, 0.8, ((P - at(455, 0, 0)) @ TOWARD) / (52 * at.U) + 0.0) * smoothstep(250, 300, py) * smoothstep(470, 440, py) * 0.9)                    # the pale throat
        C = mix(C, COATDK, f * smoothstep(0.11, 0.26, q[:, 2]) * 0.55); C = mix(C, COATDK, smoothstep(820, 960, py) * 0.7)
        for s in (1, -1):
            C = mix(C, COATDK, f * smoothstep(0.2, 0.08, np.linalg.norm((q - (0.28 * s, -0.31, 0.14)) * (1, 0.8, 1.6), axis=1)) * 0.6)
        return C
    u_.build(k, skin, voxel=0.0066, smooth=3, band=0.008, wband=0.03)
    eyes(k, H)
    k.export(out)


if __name__ == "__main__":
    ursifira(*args())
