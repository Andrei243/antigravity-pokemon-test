# Kelpdrake (No. 2691 of our own, grown from Dragalge) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kelpdrake.py -- <the export's Kelpdrake.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2691-Kelpdrake.jpg): Dragalge grown into a sea serpent, olive and
# violet black, its chest carried high, its body run back into a long tail that curls under it; a crest of poisoned spines
# lit violet at their points; webbed fins on two arms and at the hips, torn and rimmed in violet; and a forest of kelp
# streaming from the back of its head, from all along its back and from its tail.
# Places are the drawing's own pixels (px): its front stands in the plane x = 0 and the rest bends 45 degrees toward +X, so
# that both of the game's cameras see the coil and the streamers broad. There is no bone behind the chest: all of it is
# body's; the neck ramps to the head and the head's kelp follows it in part.
# For others: kelp (a torn, waving streamer in four tones), sailed (a torn fin between rays with lit tips).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, boxy, spline, outward, sibling, args

cr, rt, g = sibling("cranialith"), sibling("raitenko"), sibling("glacirune")
Bird, ramp, steady, lay_eyes, Rocks, tone = cr.Bird, cr.ramp, cr.steady, cr.lay_eyes, cr.Rocks, cr.tone
talon, cling, webbed = sibling("rimeripper").talon, sibling("prismaria").cling, sibling("prismaria").web

BODY, DARK, BREAST, SEAM = "#4A4233", "#322A34", "#564A39", "#261F2A"
VIOLET, LIT, DEEP = "#6B45B4", "#A873F6", "#3E2C5C"
SCALE = ("#4C4435", "#6C634A", "#2E2932")
THORN = ("#6A5F62", "#978AA0", "#41374A")
KELP = (("#33291F", "#4E4526", "#6A6A33"), ("#2E2724", "#443824", "#5B4E2B"), ("#33371F", "#4F552A", "#6B7237"), ("#2C222C", "#40303A", "#574458"))
INK = "#120E16"
GLOW = (0.45, 0.25, 0.7)
FRONT = unit(0.52, -0.85, 0.17)

S, X0, Y0, LOW, BEND, OVER = 0.00074, 430, 990, 0.064, math.radians(45), 0.09


def px(x, y, n=0.0):
    """A place of the drawing, n out of its plane toward the front camera."""
    s = (x - X0) * S; z = (Y0 - y) * S + LOW; k = BEND / OVER
    if s <= 0:
        p, a = np.array([0, s, z]), 0.0
    elif s < OVER:
        a = k * s; p = np.array([(1 - math.cos(a)) / k, math.sin(a) / k, z])
    else:
        a = BEND; p = np.array([(1 - math.cos(a)) / k + (s - OVER) * math.sin(a), math.sin(a) / k + (s - OVER) * math.cos(a), z])
    return p + np.array([math.cos(a), -math.sin(a), 0]) * n


ROWS = [(272, 238, 50), (292, 300, 55), (290, 370, 66), (268, 450, 84), (276, 530, 92), (345, 575, 88), (430, 552, 80), (520, 520, 76), (615, 500, 74), (705, 502, 69), (785, 540, 63), (838, 612, 58), (848, 695, 53), (810, 775, 49), (735, 828, 44), (655, 832, 38),
        (598, 795, 33), (580, 740, 28), (610, 698, 23), (665, 692, 18.5), (712, 716, 14), (752, 706, 9.5), (770, 668, 4)]
LINE = spline([px(x, y) for x, y, _ in ROWS], n=420)
ARC = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))]); LONG = ARC[-1]
KEY = np.array([((LINE - px(x, y)) ** 2).sum(1).argmin() for x, y, _ in ROWS]); RAD = np.interp(np.arange(420), KEY, [r * S for *_, r in ROWS])
TAN = np.gradient(LINE, axis=0); TAN /= np.linalg.norm(TAN, axis=1, keepdims=True)
OUTW = np.array([np.cross(TAN[i], np.array([1.0, 0, 0]) if i < KEY[5] else unit(1, -1, 0)) for i in range(420)]); OUTW /= np.linalg.norm(OUTW, axis=1, keepdims=True)
if OUTW[KEY[8]][2] < 0:                                                    # the back's side all the way along
    OUTW = -OUTW
GROW = 1.3
HC = np.array([0, -0.158, 0.622])


def nearest(P):
    return np.concatenate([((Q[:, None] - LINE[None]) ** 2).sum(2).argmin(1) for Q in np.array_split(P, max(len(P) // 3000, 1))])


def kelp(b, name, pts, wide, tones, bone, seed, face=FRONT, wave=0.012, tilt=0.0, turns=2.2):
    """A streamer of kelp along pts: its line waves more toward its end, its edges are nicked, its middle darker than its rim."""
    r = np.random.RandomState(seed); m = 30; P = spline(pts, n=m); t = np.linspace(0, 1, m); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross(T, unit(*face)); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    P = P + N * (wave * np.sin(t * turns * 2 * math.pi + r.uniform(0, 6.28)) * smoothstep(0.08, 0.6, t))[:, None] + unit(*face) * (wave * 0.7 * np.sin(t * turns * 5 + r.uniform(0, 6.28)) * t)[:, None]
    w = wide * np.interp(t, [0, 0.12, 0.4, 0.7, 0.9, 1], [0.62, 0.9, 1.0, 0.82, 0.42, 0.03]); l, q = w.copy(), w.copy()
    for _ in range(3):
        a, side = r.uniform(0.3, 0.88), r.randint(2); cut = np.where((t >= a) & (t < a + 0.085), 0.55 * (1 - (t - a) / 0.085), 0)
        if side:
            l = l * (1 - cut)
        else:
            q = q * (1 - cut)
    shp, f, c, s = g.vane(P, l, q, face, 0.0125, tilt + r.uniform(-14, 14)); C = ramp(f, [(0, tones[0]), (0.35, tones[1]), (1, tones[2])]) * r.uniform(0.88, 1.12); C[c == 0] *= 0.72; C[c > 0.5] *= 1.12
    b.add(name, shp, None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="leaf")


def sailed(b, name, rays, bone, lit=0.68, cut=0.42, thick=0.011, mirror=False, w=0.0072, stops=((0, BODY), (0.52, "#443A3C"), (0.78, "#40305A"), (0.94, VIOLET), (1, LIT)), nu=12):
    """A torn fin: a web bitten back between its rays, and along the end of every ray a stroke of violet light."""
    webbed(b, name, rays, bone, list(stops), cut=cut, n=4, nu=nu, thick=thick, mirror=mirror, ribs=False)
    for i, r in enumerate(rays):
        P = spline(r, n=13); j = int(12 * lit); Q = P[j:]; d = unit(*(Q[-1] - Q[-2])); Q = np.vstack([Q, Q[-1] + d * 0.024]); t = np.linspace(0, 1, len(Q))
        V, F = outward(tube(Q, w * np.interp(t, [0, 0.3, 0.6, 1], [0.4, 0.78, 0.66, 0.05]), seg=6, per=1)); f = np.linalg.norm(V - Q[0], axis=1) / np.linalg.norm(Q[-1] - Q[0])
        b.add(f"{name}lit{i}", (V, F), None, bone, tint=ramp(np.clip(f, 0, 1), [(0, DEEP), (0.4, VIOLET), (1, "#BE8CFF")]), fuse=False, mirror=mirror, glow=GLOW, surface="skin")


def add_body(k):
    k.add("trunk", tube(LINE[::7], RAD[::7], seg=20, per=1), BODY, "body")
    k.add("breast", ell(px(262, 500), (0.066, 0.058, 0.078), rot=(-8, 0, 0)), BODY, "body")
    k.add("arm", tube([px(330, 520, 0.045), px(352, 585, 0.082), px(345, 645, 0.09), px(338, 690, 0.092)], [0.034, 0.027, 0.0225, 0.0185]), BODY, "arm{s}", mirror=True)
    # the head, long and horse-like under its crest
    k.add("skull", ell(HC, (0.038, 0.05, 0.04)), BODY, "head")
    k.add("snout", tube([HC + (0, -0.02, -0.008), HC + (0, -0.066, -0.03), HC + (0, -0.104, -0.049)], [0.032, 0.0255, 0.0205]), BODY, "head")
    k.add("jaw", tube([HC + (0, -0.004, -0.032), HC + (0, -0.05, -0.052), HC + (0, -0.088, -0.066)], [0.026, 0.0185, 0.0145]), BREAST, "head")
    k.add("nose", ell(HC + (0.0105, -0.112, -0.042), (0.012, 0.0135, 0.012)), BODY, "head", mirror=True)
    k.add("cheek", ell(HC + (0.026, 0.0, -0.018), (0.02, 0.032, 0.026)), BODY, "head", mirror=True)


def paints(k):
    def where(P):
        j = nearest(P); o = P - LINE[j]; o = o - TAN[j] * (o * TAN[j]).sum(1, keepdims=True); o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9
        return j, (o * OUTW[j]).sum(1)                             # 1 on the back, -1 beneath
    on = ["trunk", "breast"]
    k.paint(lambda P: 0.85 * smoothstep(0.25, 0.8, where(P)[1]), DARK, on=on)
    k.paint(lambda P: 0.8 * smoothstep(-0.4, -0.72, where(P)[1]), BREAST, on=on)
    k.paint(lambda P: (lambda j, c: 0.55 * smoothstep(-0.62, -0.9, c) * smoothstep(KEY[5], KEY[7], j))(*where(P)), DARK, on=on)
    def plates(P):
        j, c = where(P); s = ARC[j] / LONG * 46 + 0.85 * np.abs(c + 1) ** 1.3 * 0.9; e = np.abs(s - np.round(s))
        return inside(e - 0.1, 0.12)
    k.paint(lambda P: 0.6 * plates(P), SEAM, on=on)


def add_scales(b, tree):
    """Thorns in two rows down the flanks, a violet fin along the back, spines at the neck and breast."""
    n = 0
    for i in range(KEY[1], KEY[17], 14):
        o, T = OUTW[i], TAN[i]; x = np.cross(o, T); z = RAD[i] / 0.055
        for s in (1, -1):
            d = unit(*(o * 0.45 + x * s)); h = tree.ray_cast(Vector(LINE[i] + d * 0.12), Vector(-d))
            if h[0] is None:
                continue
            p = np.array(h[0]); w = unit(*(T + d * 1.0)); L = 0.036 * z ** 0.7
            V, F = hull([p - d * 0.004 + T * q * 0.011 * z + np.cross(d, T) * r * 0.0075 * z for q in (-1, 1) for r in (-1, 1)] + [p + w * L, p + d * 0.006])
            b.add(f"thorn{n}", (V, F), None, "body", tint=tone(V, F, THORN), fuse=False, surface="shell"); n += 1
    # the fin: its rays lean back; three stretches of it
    for nm, a, c, tall, count in (("napefin", KEY[2] - 14, KEY[3], 0.05, 5), ("backfin", KEY[6] - 6, KEY[12], 0.075, 15), ("tailfin", KEY[16], KEY[20], 0.03, 8)):
        R = []
        for q, i in enumerate(np.linspace(a, c, count).astype(int)):
            h = tall * (0.75 + 0.45 * math.sin(math.pi * (q + 0.5) / count)) * (1.12 if q % 2 else 0.86); p = LINE[i] + OUTW[i] * RAD[i] * 0.86; d = unit(*(OUTW[i] + TAN[i] * 0.55))
            R.append([p, p + d * h * 0.55, p + unit(*(d + TAN[i] * 0.4)) * h * 1.1])
        sailed(b, nm, R, "body", cut=0.5, w=0.0042, lit=0.82, nu=8, stops=((0, DARK), (0.45, "#3C2F48"), (0.8, "#4A3474"), (1, VIOLET)))
    for i, (x, y, s, L) in enumerate(((192, 470, 0.02, 0.034), (200, 520, 0.03, 0.038), (218, 420, 0.02, 0.03), (214, 562, 0.035, 0.032), (232, 372, 0.025, 0.026))):
        p = px(x + 14, y, s); d = unit(0.55, -0.5, 0.75 if y < 540 else 0.3); x_ = np.cross(d, (0, 0, 1.0)); x_ /= np.linalg.norm(x_)
        V, F = hull([p + x_ * 0.008, p - x_ * 0.008, p + np.cross(d, x_) * 0.007, p - np.cross(d, x_) * 0.007, p - d * 0.01, p + d * L]); b.add(f"breastthorn{i}", (V, F), None, "body", tint=tone(V, F, THORN), fuse=False, mirror=True, surface="shell")


def add_fins(b):
    # the hands: seven rays from the wrist, down, out and back
    w = px(340, 672, 0.092); R = []
    for x, y, n in ((322, 800, 0.1), (362, 850, 0.118), (415, 872, 0.128), (468, 862, 0.13), (500, 806, 0.128), (506, 738, 0.12), (482, 676, 0.108)):
        e = px(min(x, 429), y, n) + np.array([0, max(x - 429, 0) * S, 0]); e = w + (e - w) * 1.2; m = w + (e - w) * 0.5 + np.array([0.012, -0.012, 0.004]); R.append([w + (e - w) * 0.07, m, e])
    sailed(b, "hand", R, "arm{s}", cut=0.4, mirror=True, w=0.0078)
    q = px(352, 590, 0.09); R = [[q + np.array((0.002, 0.004, z * 0.12)), q + np.array((0.014, 0.03, z * 0.5)), q + np.array((0.02, 0.066, z))] for z in (0.034, 0.01, -0.018)]
    sailed(b, "elbow", R, "arm{s}", cut=0.45, mirror=True, w=0.0055, lit=0.66, nu=8)
    # the hips' fins, one a side of the bent body
    for s in (1, -1):
        r = px(600, 545, 0.045 * s); R = []
        for x, y, n in ((560, 625, 0.07), (598, 672, 0.09), (652, 690, 0.105), (712, 672, 0.112), (762, 628, 0.1)):
            e = px(x, y, n * s); R.append([r + (e - r) * 0.05, r + (e - r) * 0.5 + (0, 0, 0.01), e])
        sailed(b, f"hip{s}", R, "body", cut=0.4, w=0.007)


def add_streamers(b):
    n = 0
    def run(pts, wide, tone_, bone, wave=0.011, face=FRONT, turns=2.0):
        nonlocal n
        name = "manekelp" if bone == "head" else "backkelp"; r = np.random.RandomState(500 + n); A = np.array(pts, float); up = A[-1, 1] < A[0, 1] + 190 and A[0, 1] < 520
        far = 1.24 if up else 1.0                                  # the drawing's streamers, their reach drawn out a quarter for the cameras' slant
        A = A[0] + (A - A[0]) * np.array([far, 1.06 if up else 1.0, 1.0])
        kelp(b, f"{name}{n}", [px(*p) for p in A], wide * 0.88, KELP[tone_], bone, 100 + n, face, wave if up else wave * 0.7, turns=turns if up else 1.6)
        f = np.linspace(0, 1, len(A))[:, None]; B = A + np.array([[r.uniform(-14, 14), r.uniform(-8, 12), r.uniform(-0.03, 0.02)]]) + f * np.array([[r.uniform(-110, -10), r.uniform(-38, 38), r.uniform(-0.03, 0.02)]])
        B[:, 1] = np.minimum(B[:, 1], 978)                         # and a thinner one beside each
        kelp(b, f"{name}{n}b", [px(*p) for p in B], wide * 0.62, KELP[(tone_ + r.randint(1, 4)) % 4], bone, 300 + n, face, wave * (1.1 if up else 0.5), turns=turns + 0.4 if up else 1.4); n += 1
    # the head's: from the back of the skull and the nape, streaming back over the body
    for pts, w, c in (([(262, 178, 0.0), (360, 128, 0.02), (450, 112, 0.03), (545, 84, 0.03)], 0.0125, 1), ([(270, 170, 0.025), (400, 142, 0.035), (540, 132, 0.045), (690, 150, 0.04)], 0.0165, 0), ([(270, 190, 0.035), (410, 180, 0.05), (590, 205, 0.055), (830, 172, 0.05)], 0.0185, 2),
                      ([(275, 200, 0.0), (430, 195, 0.0), (610, 172, 0.0), (765, 205, 0.0)], 0.0165, 3), ([(275, 215, 0.04), (420, 225, 0.055), (540, 250, 0.06), (655, 262, 0.055)], 0.0175, 0), ([(278, 235, 0.03), (400, 262, 0.05), (510, 285, 0.055), (630, 292, 0.05)], 0.0165, 2),
                      ([(280, 250, 0.04), (375, 290, 0.055), (450, 330, 0.06), (528, 352, 0.05)], 0.015, 1), ([(272, 185, -0.03), (400, 165, -0.03), (520, 175, -0.03), (640, 118, -0.02)], 0.015, 1), ([(276, 220, -0.035), (400, 235, -0.04), (520, 262, -0.04), (600, 240, -0.03)], 0.016, 0),
                      ([(282, 262, -0.02), (360, 318, -0.03), (410, 370, -0.03), (440, 420, -0.02)], 0.014, 3), ([(285, 262, 0.045), (345, 325, 0.06), (380, 372, 0.062), (400, 425, 0.055)], 0.0135, 3), ([(272, 178, 0.045), (390, 158, 0.06), (500, 172, 0.07), (590, 158, 0.065)], 0.0145, 1), ([(270, 205, -0.02), (430, 212, -0.02), (590, 235, -0.01), (720, 238, 0.0)], 0.0155, 2)):
        run(pts, w, c, "head", 0.013)
    # the back's: rooted along the fin, swept up and back
    for pts, w, c in (([(520, 462, 0.0), (548, 400, 0.0), (590, 345, 0.0), (612, 305, 0.0)], 0.014, 1), ([(545, 455, 0.03), (590, 388, 0.04), (650, 325, 0.045), (712, 285, 0.04)], 0.0165, 0), ([(570, 450, 0.0), (640, 380, 0.0), (720, 320, 0.0), (820, 268, 0.0)], 0.0175, 3),
                      ([(600, 445, 0.035), (690, 372, 0.045), (800, 330, 0.05), (945, 265, 0.045)], 0.0195, 2), ([(635, 442, 0.01), (730, 395, 0.01), (830, 385, 0.015), (922, 338, 0.01)], 0.0175, 0), ([(665, 440, 0.04), (760, 415, 0.05), (840, 435, 0.055), (912, 412, 0.05)], 0.0165, 1),
                      ([(700, 445, 0.0), (790, 440, 0.0), (870, 465, 0.0), (950, 438, 0.0)], 0.0165, 3), ([(735, 455, 0.03), (820, 470, 0.04), (895, 505, 0.045), (975, 490, 0.04)], 0.0165, 2), ([(765, 475, 0.0), (850, 510, 0.0), (920, 540, 0.0), (988, 566, 0.0)], 0.0165, 0),
                      ([(795, 500, 0.03), (870, 545, 0.04), (925, 590, 0.04), (970, 628, 0.035)], 0.0155, 1), ([(585, 450, -0.035), (665, 385, -0.04), (760, 350, -0.04), (850, 345, -0.035)], 0.0165, 1), ([(650, 445, -0.035), (750, 425, -0.04), (860, 410, -0.04), (940, 385, -0.03)], 0.016, 2)):
        run(pts, w, c, "body", 0.012)
    # the tail's: hanging from its outer side and sweeping back under it
    for pts, w, c in (([(872, 590, 0.02), (912, 640, 0.03), (930, 690, 0.03), (942, 740, 0.02)], 0.0135, 3), ([(882, 640, 0.0), (915, 710, 0.0), (905, 780, 0.0), (900, 835, 0.0)], 0.0145, 1), ([(880, 690, 0.03), (895, 770, 0.04), (868, 850, 0.04), (850, 912, 0.03)], 0.0165, 0),
                      ([(865, 735, 0.0), (858, 820, 0.0), (810, 895, 0.0), (752, 955, 0.0)], 0.0165, 3), ([(840, 775, 0.035), (815, 850, 0.045), (750, 920, 0.045), (668, 982, 0.035)], 0.0175, 2), ([(800, 805, 0.0), (750, 865, 0.0), (680, 915, 0.0), (590, 955, 0.0)], 0.0165, 1),
                      ([(765, 825, 0.03), (700, 880, 0.04), (600, 930, 0.04), (490, 985, 0.03)], 0.0175, 0), ([(715, 845, 0.0), (650, 885, 0.0), (590, 910, 0.0), (532, 915, 0.0)], 0.0145, 2), ([(850, 750, -0.035), (835, 830, -0.04), (790, 890, -0.04), (715, 940, -0.03)], 0.0155, 1), ([(675, 815, 0.03), (700, 795, 0.04), (740, 800, 0.045), (780, 795, 0.04)], 0.011, 3)):
        run(pts, w, c, "body", 0.010)


def add_head(b, tree, rocks):
    k = b.k; H = HC; cast = lambda o, d: np.array(tree.ray_cast(Vector(o), Vector(unit(*d)))[0])
    st = [(0, BODY), (0.42, "#4A3F46"), (0.74, "#5C3E98"), (1, "#A873F6")]
    # the crest: a fan of spines, those of the midline leaning toward +X in turn so that both cameras see them apart
    for i, (p, d, L, w, s) in enumerate((((0.0, -0.034, 0.028), (0.0, -0.1, 1), 0.055, 0.017, 0), ((0.004, -0.018, 0.034), (0.1, 0.12, 1), 0.085, 0.022, 0), ((0.0, 0.004, 0.036), (-0.05, 0.75, 1), 0.12, 0.026, 0), ((0.006, 0.022, 0.032), (0.14, 1.35, 1), 0.15, 0.028, 0),
                                              ((0.018, -0.014, 0.03), (0.45, 0.45, 1), 0.07, 0.0195, 1), ((0.022, 0.01, 0.028), (0.5, 1.05, 1), 0.105, 0.0235, 1), ((0.028, 0.026, 0.016), (0.6, 1.25, 0.6), 0.105, 0.022, 1))):
        a = H + np.array(p); d = unit(*d); u = unit(0, -0.35, 1); L *= 0.74; w *= 0.86; talon(b, f"spine{i}", [a - d * 0.012, a + d * L * 0.5 - u * 0.003, a + d * L + u * L * 0.16], w, unit(0.62, -0.7, 0.35), "head", st, thick=0.7, mirror=bool(s), m=9)
        V, F = outward(tube([a + d * L * 0.72 + u * 0.001, a + d * L * 0.87 + u * L * 0.08, a + d * L * 1.0 + u * L * 0.165], [w * 0.24, w * 0.26, w * 0.05], seg=6, per=3)); b.add(f"spinelit{i}", (V, F), "#B884FF", "head", fuse=False, mirror=bool(s), glow=GLOW, surface="skin")
    # an ear of a fin behind each cheek, thorns under the jaw and along the cheek
    r = H + np.array((0.034, 0.018, 0.0)); R = [[r + np.array(q) * 0.08, r + np.array(q) * 0.5 + (0.004, 0, 0), r + np.array(q)] for q in ((0.03, 0.042, 0.056), (0.042, 0.06, 0.03), (0.046, 0.066, 0.0), (0.04, 0.058, -0.03), (0.028, 0.04, -0.052))]
    sailed(b, "ear", R, "head", cut=0.38, mirror=True, w=0.0055, lit=0.62, nu=8, thick=0.009)
    for i, (p, d, L) in enumerate((((0.014, -0.05, -0.068), (0.3, 0.3, -1), 0.026), ((0.02, -0.022, -0.056), (0.4, 0.5, -1), 0.034), ((0.026, 0.008, -0.044), (0.5, 0.75, -1), 0.036), ((0.04, -0.002, -0.028), (1, 0.8, -0.35), 0.026), ((0.0, -0.09, -0.078), (0, 0.1, -1), 0.018))):
        rocks.spike(H + np.array(p), d, L, 0.0075, (VIOLET, LIT, DEEP), "head", sides=5, mirror=p[0] > 0, blunt=0.08, name="barb")
    for s in (1, -1):
        P = [H + np.array(q) * (s, 1, 1) for q in ((0.008, -0.062, -0.006), (0.01, -0.044, 0.012), (0.03, -0.03, 0.02), (0.046, 0.002, 0.024), (0.044, 0.012, 0.014), (0.041, -0.012, 0.0065), (0.028, -0.046, -0.003), (0.01, -0.024, 0.018))]
        rocks.put("brow", P, SCALE, "head", merge=4.0)
        for q, L in (((0.034, -0.02, 0.018), 0.024), ((0.02, -0.036, 0.014), 0.018)):
            rocks.spike(H + np.array(q) * (s, 1, 1), (0.35 * s, 0.2, 1), L, 0.0062, THORN, "head", sides=5, blunt=0.08, name="browthorn")
    P = [cast((x, -0.6, H[2] - 0.0625), (0, 1, 0)) for x in (0.0, 0.01)] + [cast((0.3, H[1] + y, H[2] + z), (-1, 0, 0)) for y, z in ((-0.094, -0.0595), (-0.07, -0.0525), (-0.044, -0.0465), (-0.018, -0.0395))]
    for s in (1, -1):
        k.add(f"mouth{s}", outward(tube([p * (s, 1, 1) for p in P], [0.003, 0.003, 0.0032, 0.0032, 0.0032, 0.0018], seg=6, per=3)), INK, "head", fuse=False)
    k.decal(H + (0.0145, -0.121, -0.039), unit(0.7, -1, 0.3), (0.0052, 0.0036), INK, eps=0.002, mirror=True, rings=5, segs=20)
    big = b.grow((0, -0.112, 0.592), GROW)
    for d in k.decals:
        d["c"] = big(d["c"]); d["half"] = tuple(GROW * h for h in d["half"])
    return big


EYE = [(-1.0, -0.25), (-0.4, 0.2), (0.3, 0.55), (1.0, 0.6), (1.0, 0.0), (0.65, -0.55), (0.1, -0.78), (-0.6, -0.62)]


def look(u, v):
    r = np.hypot(u + 0.02, v + 0.08); c = ramp(np.clip(r, 0, 1), [(0, "#F0E2FF"), (0.45, "#CDA8FF"), (1, "#8A5AE0")]); c[np.hypot((u + 0.04) / 0.17, (v + 0.08) / 0.5) < 1] = srgb("#23123E")
    c[np.hypot(u - 0.3, v - 0.12) < 0.13] = 1.0
    return c


def kelpdrake(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k); paints(k)
    tree = b.skin(0.0066, 3); rocks = Rocks(b, tree, 5)
    big = add_head(b, tree, rocks); add_scales(b, tree); add_fins(b); add_streamers(b)
    def weigh(P, W, bones):                                     # the neck passes from the body to the head along its length
        j = nearest(P); a = smoothstep(KEY[3], KEY[0] + 6, j) * inside(P[:, 1] + 0.05, 0.03); q = W[:, bones["body"]].copy(); W[:, bones["body"]] = q * (1 - a); W[:, bones["head"]] += q * a
        return W
    k.weigh = weigh
    parts = [p for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0066, smooth=3, band=0.006, wband=0.035)
    cling(b, ob, parts, ("thorn", "napefin", "breastthorn"))
    at = len(k.surfaces[k.name][0])                             # the head's kelp follows it only in part
    for p in parts:
        n = len(p["V"])
        if p["name"].startswith("manekelp"):
            f = smoothstep(0.0, 0.3, np.linalg.norm(p["V"] - p["V"][:6].mean(0), axis=1)) * 0.5
            for i in range(n):
                ob.vertex_groups["head"].add([at + i], float(1 - f[i]), "REPLACE"); ob.vertex_groups["body"].add([at + i], float(f[i]), "REPLACE")
        at += n
    N = [unit(0.84 * s, -0.52, 0.12) for s in (1, -1)]
    E = [(steady(k, big(HC + np.array((0.034 * s, -0.0275, -0.0035))), n, reach=0.0022), n) for s, n in zip((1, -1), N)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0245, 0.021), EYE, look, BODY, INK, rimwide=1.34, shut=1.0, line=0.19, rings=24, segs=72, lift=-0.0012))
    k.export(out)


if __name__ == "__main__":
    kelpdrake(*args())
