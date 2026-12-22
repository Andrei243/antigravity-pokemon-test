# Huhurez, the Ural owl (Carpathia No. 10065), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), on the frame of the standing birds (cocosel.py, through sibling("cocosel")):
#   blender --background --factory-startup --python sculpts/huhurez.py -- <the export's Huhurez.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10065-Huhurez.jpg) and its brief (CP-dex-2, "65. Huhurez: the Ural
# owl"): a tall sleek owl on a perch, its body slanting down and back from a great round head into a long tail; the head
# turned back over its shoulder until the game's front camera meets its face full: a flat pale heart sunk in a
# dark rim, two dark almond eyes, a small dark hook of a bill; ragged dark tufts; a coat of pale grey feathers streaked dark
# along their shafts, among them a crescent moon on its breast; long folded wings, row over row of barred feathers with a
# dark patch at their front edge; feathered shanks, grey toes and black talons; the tail long and barred.
#
# The picture faces left, so its px are turned round (I below) for the frame, whose pictures face right.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

C = sibling("cocosel")
av, m, Fur, look, plume, mix = C.av, C.m, C.Fur, C.look, C.plume, C.mix
ROUND, LEAF, FINGER, UP = C.ROUND, C.LEAF, C.FINGER, C.UP

PALE, PALELT, PALEDK, FACE, RIM, RIMLT = "#AFBAC3", "#C3CED5", "#7C8791", "#D3DCE1", "#45464E", "#7C828A"
STREAK, STREAKLT, BAR, PATCH, TIP, MOON = "#4B4C54", "#6A6D75", "#50545D", "#3C404C", "#262C3C", "#5B5E68"
BEAKC, BEAKDK, TOE, TOEDK, CLAW, INK, LID = "#3A4254", "#20263A", "#666977", "#4C4F5D", "#232A3A", "#0E0F15", "#BFCAD1"
U, X0, GROUND, YAW = 0.00137, 500, 790, 15                              # the picture's pixels on the model
I = lambda *q: [(1024 - a, b) for a, b in q]

HEART = [(0, 46), (13, 60), (32, 73), (54, 76), (77, 65), (95, 42), (104, 10), (101, -24), (88, -56), (66, -83), (36, -101), (0, -108)]


def heart(x, z):
    """How far places of the face are outside its heart (below nought within), by the head's own x and z."""
    Q = [(0, 46)] + HEART[1:] + [(-a, b) for a, b in HEART[1:-1][::-1]]; Q = spline([(a, 0, b) for a, b in Q[1:12]], per=6)
    R = np.concatenate([[(0, 46)], Q[:, [0, 2]]]); q = np.stack([np.abs(x), z], 1); d = np.full(len(q), 1e9); ins = np.zeros(len(q), bool)
    for a, b in zip(R[:-1], R[1:]):
        e = b - a; t = np.clip(((q - a) @ e) / (e @ e + 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[:, None] * e, axis=1))
    for a, b in zip(R, np.roll(R, -1, 0)):
        ins ^= ((a[1] > q[:, 1]) != (b[1] > q[:, 1])) & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(ins, -d, d)


# ==== the body =================================================================================================================
AXIS = I((440, 300), (446, 352), (460, 420), (484, 500), (518, 580), (564, 650))
GIRTH = (104, 122, 133, 128, 105, 66)


def trunk(p):
    V, G = tube([p.at(*q) for q in AXIS], [r * p.u for r in GIRTH], seg=40, per=6); p.d.add("body", (V, G), PALE, "body")
    p.d.add("neck", tube([p.at(*q) for q in I((452, 352), (440, 290), (440, 230))], [108 * p.u, 104 * p.u, 98 * p.u]), PALE, "head")
    p.ball("rump", 1024 - 590, 664, (52, 74, 46), PALE, "tail", rot=(-46, 0, 0))
    for s, b, px in ((1, "R", 536), (-1, "L", 520)):
        o = np.array([50 * s, 0, 0]) * p.u; q = 1024 - px
        p.d.add(f"thigh{b}", tube([p.at(q + 6, 600) + o * 0.8, p.at(q, 660) + o, p.at(q + 4, 716) + o, p.at(q + 10, 744) + o], [r * p.u for r in (62, 47, 31, 24)]), PALE, f"leg{b}")


def legs(p):
    for side, s, px, turn in (("R", 1, 536, 4), ("L", -1, 520, -6)):
        o = lambda q, x: q + np.array([x * s, 0, 0]) * p.u; q = 1024 - px
        C.shank(p, "shin", side, o(p.at(q + 6, 722), 50), o(p.at(q + 8, 742), 50), o(p.at(q + 16, p.g - 18), 52), [15, 15, 14, 16], TOE, CLAW, 0, None, 62, 14, 46, toes=(-34, 0, 34, 178), turn=turn, scutes=3, scute=TOEDK)


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(1024 - 443, 188)), 3, -40, p.u); H.M = H.M @ np.array([[0.9945, 0, -0.1045], [0, 1, 0], [0.1045, 0, 0.9945]])
    k.add("skull", H.put(ell((0, 8, -2), (124, 108, 110))), PALE, "head")
    k.add("disc", H.put(ell((0, -62, -14), (112, 56, 100))), FACE, "head")
    k.add("ridge", H.put(tube([(0, -106, 44), (0, -117, 4), (0, -123, -34)], [9, 12, 15])), FACE, "head")
    av.beak(H, k, "beaklow", [(0, -112, -52), (0, -124, -62), (0, -127, -72)], [11, 9, 2], [(0, BEAKDK), (1, BEAKDK)], wide=0.9)
    av.beak(H, k, "beak", [(0, -110, -28), (0, -130, -38), (0, -140, -58), (0, -138, -80), (0, -129, -94)], [15, 17, 14, 8, 1.2], [(0, "#4C566A"), (0.45, BEAKC), (1, BEAKDK)], wide=0.86)
    for s in (1, -1):                                                   # ragged tufts, thrown up and out
        T = [look([(0, PALEDK), (0.22, "#6C7079"), (0.5, a), (1, a)], heart=[(0, RIMLT), (1, "#6A6D77")], shade=0.2) for a in ("#4B4E57", "#3A3D47")]
        for i, (L, h) in enumerate((([(54, 4, 82), (78, 8, 108), (108, 14, 128), (146, 20, 140)], 15), ([(64, 12, 74), (92, 18, 94), (122, 26, 104)], 12), ([(44, 0, 86), (60, 2, 110), (80, 6, 128), (98, 10, 138)], 12))):
            plume(p.w, f"tuft{'ab'[s < 0]}{i}", "head", [H.at(s * x, y, z) for x, y, z in L], h * p.u, T[i % 2], H.way(0.25 * s, -1, 0.35), LEAF, 8 * p.u)
    return H


def skin(p, H):

    def f(P, D):
        q = (P - H.o) @ H.M / H.s; hd = (np.linalg.norm((q - (0, 0, -6)) / (134, 126, 122), axis=1) < 1.0)
        x, pm, py = p.seen(P); D = np.tile(srgb(PALE), (len(P), 1))
        D = mix(D, PALEDK, ~hd * smoothstep(0.1, 0.8, (np.interp(py, [b for _, b in AXIS], [a for a, _ in AXIS]) - pm) / 90) * 0.75)             # its back a shade darker
        D = mix(D, PALEDK, ~hd * smoothstep(330, 290, py) * smoothstep(250, 280, py) * 0.6)                                                      # and the shade under its face
        D = mix(D, PALEDK, hd * smoothstep(-20, 70, q[:, 1]) * 0.7)
        w = heart(q[:, 0], q[:, 2]); face = hd & (q[:, 1] < -20)
        D = mix(D, RIM, face * inside(w - 5, 3)); D = mix(D, FACE, face * inside(w + 4, 3))

        return D
    return f


# ==== the coat =================================================================================================================
def coat(p, F, H):
    k = p.k; r = np.random.RandomState(65)
    # torn falls: under the face, round the belly's hem, over the thighs, down the back, and at the root of the tail
    for i, (f0, b0, n, L, col, o) in enumerate(((354, 352, 16, 42, PALE, 0), (330, 322, 15, 42, "#A2ADB6", 9), (306, 286, 14, 42, PALE, -7), (290, 248, 13, 42, "#A2ADB6", 5), (290, 208, 12, 42, "#A9B4BC", -6), (290, 170, 11, 46, "#94A0A9", 6))):
        a0, a1 = (-186, 186) if i < 2 else (118, 352) if i == 2 else (140, 330)
        f0 = f0 if i < 2 else b0
        p.fall(F, f"ruff{i}", p.ring(1024 - (446 if i < 4 else 443), f0, b0, 118, 118, a0 + o, a1 + o, 27), (0, 0.06, -1), n, L, 22, col, "body" if i == 0 else "head", lift=3 * p.u)
    for i, (px, py, n, L, col) in enumerate(((556, 668, 9, 40, PALE), (540, 632, 10, 40, "#A9B4BC"))):
        p.fall(F, f"hem{i}", p.ring(1024 - px, py, py + 6, 96, 96, -96, 96, 17), (0, 0.4, -1), n, L, 24, col, "body")
    for s, b, px in ((1, "R", 536), (-1, "L", 520)):
        for j, (py, R, n, L, col) in enumerate(((728, 27, 7, 30, "#A2ADB6"), (690, 38, 8, 38, PALE), (652, 48, 8, 38, "#A9B4BC"))):
            line = [p.d.out(p.at(1024 - px + 4, py) + np.array([50 * s + math.cos(a) * R * s, math.sin(a) * R, 0]) * p.u) for a in np.radians(np.linspace(-170, 175, 15))]
            p.fall(F, f"cuff{b}{j}", line, (0.03 * s, 0.02, -1), n, L, 20, col, f"leg{b}", lift=2 * p.u, ridge=0.14)
    back = lambda px, py, w: [p.d.out(p.at(1024 - px, py) + np.array([x * w, 0, -abs(x) ** 2 * w * 0.4]) * p.u) for x in np.linspace(-1, 1, 13)]
    for i, (px, py, w, n) in enumerate(((652, 650, 46, 5), (638, 600, 60, 6), (622, 548, 72, 7), (604, 494, 82, 7), (586, 440, 88, 8), (566, 388, 88, 8))):
        p.fall(F, f"mantle{i}", back(px, py, w), (0, 0.7, -1), n, 40, 38, ("#848F99", "#A3AEB7")[i % 2], "tail" if i == 0 else "body")
    p.fall(F, "vent", p.ring(1024 - 606, 700, 690, 56, 66, -60, 240, 17), (0, 0.9, -0.55), 10, 46, 24, "#A9B4BC", "tail")
    # dark streaks along the shafts, longest on the breast, small on the crown
    S = [look([(0, STREAKLT), (0.3, a), (1, a)], shade=0.0) for a in (STREAK, "#5A5C65")]
    mx, my = MOONAT; n = 0
    def streak(P, way, L, h, bone):
        nonlocal n
        Q, w = F.path(P, way, L * p.u, 10 * p.u, 0.02, 0.3, 0.05, -0.1); plume(p.w, f"streak{n}", bone, Q, h * p.u, S[n % 2], w, DASH, 5 * p.u); n += 1
    for i, py in enumerate(range(342, 660, 32)):
        ax = np.interp(py, [b for _, b in AXIS], [a for a, _ in AXIS]); gr = np.interp(py, [b for _, b in AXIS], GIRTH)
        for a in np.arange(-80 + 10 * (i % 2), 90, 20.0):
            t = math.radians(a + r.uniform(-5, 5)); q = p.at(ax, py + r.uniform(-7, 7)) + np.array([math.sin(t), -math.cos(t), 0]) * gr * p.u
            x, pm, y = p.seen(p.d.out(q)[None]); sx = pm[0] - x[0] * p.c
            if math.hypot(sx - mx, y[0] + 14 - my) < 76:
                continue
            streak(p.d.out(q), p.d.out(np.array([0.05 * math.sin(t), 0.34, -1.0])), 70 * r.uniform(0.7, 1.12), 7.6, "head" if py < 340 else "body")
    for i, (e, c) in enumerate(((74, 5), (54, 10), (34, 13), (14, 13), (-6, 11), (-26, 11))):       # on the crown and round the back of the head
        for j in range(c):
            t = math.radians(-128 + 256 * (j + 0.5 * (i % 2) + 0.25) / c) + r.uniform(-0.06, 0.06); g = math.radians(e)
            q = np.array([math.sin(t) * math.cos(g) * 128, 8 + math.cos(t) * math.cos(g) * 112, -2 + math.sin(g) * 114])
            if q[1] < -28:
                continue
            streak(H.at(*q), H.way(0, 0.9 * math.cos(t) * math.sin(g), -1), 32 if e > 0 else 38, 5.8, "head")


DASH = ((0, 0.12), (0.3, 0.8), (0.55, 1), (0.8, 0.66), (1, 0.03))
MOONAT = (1024 - 404, 463)


def moon(p, F):
    """The crescent on its breast, opening up and toward its wing, laid on the skin a feather's thickness proud."""
    (mx, my), R = MOONAT, 61; G = np.zeros((41, 7, 3)); u = p.u

    for i, t in enumerate(np.linspace(-1, 1, 41)):
        a = math.radians(205 + 128 * t); w = 33 * max(1 - abs(t) ** 2.3, 0) ** 0.8 + 0.6                          # 205 degrees: down and to the breast's far side, counted from the picture's right
        for j, v in enumerate(np.linspace(0, 1, 7)):
            r = R - w * v; px, py = mx - math.cos(a) * r, my - math.sin(a) * r * 1.02
            o = p.d.out(p.at(px, py, 0)); d = VIEW; q, n = ray(F, o, d); G[i, j] = q + n * (5.0 * math.sin(math.pi * v) ** 0.5 - 1.6) * u
    V, f = sheet(lambda a, b: G, 41, 7, 5 * u); V = np.asarray(V)
    p.k.add("moon", outward((V, f)), MOON, "body", fuse=False)


VIEW = np.array([math.sin(math.radians(31.5)), -math.cos(math.radians(31.5)), 0.0])


def ray(F, o, d):
    """Where the skin is met, coming from the game's front camera, along the line through o."""
    q, n, _, _ = F.tree.ray_cast(tuple(o + d * 0.6), tuple(-d))
    return F.near(o + d * 0.1) if q is None else (np.array(q), np.array(n))


# ==== wings and tail ===========================================================================================================
def wing(p):
    w = C.Fold(p, (479, 372), (270, 772), (114, 134, 140, 126, 98, 62, 32), 92, sag=(10, 48))
    w.pad("wingmass", (418, 528), (11, 124, 42), "#8D98A2", off=-13, tint=lambda a, b: mix(np.tile(srgb("#98A3AC"), (len(a), 1)), BAR, 0.85 * smoothstep(0.5, 0.8, np.cos((a + 0.12 * b * b) * 15.7))))
    pale = lambda a, b, tip: (lambda bars: look([(0, PALEDK), (0.3, a), (0.93, b), (1, tip)], bars=bars, shade=0.1))
    B = lambda *c: [(a, a + h, BAR) for a, h in c]
    Q = [pale("#9DA8B1", "#A9B4BD", TIP), pale("#929DA7", "#9EA9B2", TIP)]
    w.row("quill", 9, I((560, 560), (650, 480)), I((618, 652), (662, 706), (704, 744), (742, 766), (752, 748), (748, 706), (738, 660), (730, 610)), 21, Q, 2, step=1.5, bars=B((0.52, 0.035), (0.62, 0.035), (0.72, 0.035), (0.82, 0.04), (0.92, 0.12)), shape=FINGER, thick=8)
    D = [look([(0, "#5C6069"), (0.4, a), (1, a)], heart=[(0, "#6A6E78"), (1, "#5A5E69")], shade=0.22) for a in (PATCH, "#4A4E5A")]
    w.row("patch", 4, I((520, 500), (572, 540)), I((562, 598), (584, 622), (606, 636), (628, 632)), 21, D, 13, step=1.2, thick=8)
    R2 = [pale("#A0ABB4", "#ABB6BF", "#62676F"), pale("#96A1AB", "#A2ADB6", "#62676F")]
    w.row("second", 8, I((520, 480), (650, 420)), I((556, 560), (590, 588), (624, 606), (658, 612), (690, 606), (712, 588), (716, 556), (706, 520)), 25, R2, 17, step=1.0, bars=B((0.3, 0.022), (0.375, 0.024), (0.45, 0.026)))
    R1 = [pale("#A8B3BC", "#B6C1C9", "#6E737C"), pale("#9DA8B1", "#ABB6BF", "#6E737C")]
    w.row("covert", 8, I((500, 430), (636, 380)), I((520, 494), (548, 520), (582, 534), (618, 536), (652, 526), (676, 504), (684, 472), (676, 440)), 26, R1, 25, step=1.0, bars=B((0.17, 0.022), (0.245, 0.022)))
    R0 = [look([(0, PALEDK), (0.4, a), (0.88, a), (1, "#868C95")], shade=0.12) for a in ("#B9C4CC", "#AEB9C2")]
    w.row("lesser", 7, I((492, 392), (600, 356)), I((500, 440), (522, 462), (552, 474), (586, 472), (616, 456), (636, 430), (640, 400)), 25, R0, 32, step=0.7, thick=7, tilt=-3)
    w.pad("shoulder", I((546, 382))[0], (13, 52, 50), "#BAC5CD", off=30, turn=10)
    for i, (x, y, t) in enumerate(((512, 376, 14), (534, 356, 12), (556, 372, 16), (534, 396, 14), (578, 358, 20), (560, 412, 16), (586, 392, 24), (514, 412, 10))):     # streaks on the shoulder
        a = math.radians(t); L = np.array([(x + math.sin(a) * s * 13, y + math.cos(a) * s * 13) for s in (-1, 0, 1)])
        pad = lambda q: 30 + 13 * math.sqrt(max(1 - ((q[0] - 546) / 52) ** 2 - ((q[1] - 382) / 52) ** 2, 0.02))
        plume(p.d, f"dash{i}", "wing{s}", [w.at(1024 - q[0], q[1], pad(q) + 0.6) for q in L], 6.6 * p.u, look([(0, STREAKLT), (0.3, STREAK), (1, STREAK)], shade=0), w.n, LEAF, 5 * p.u, mirror=True, n=4)
    return w


def tail(p):
    """Long feathers in two layers, run out behind it since they can't hang below its feet, turned to both of the cameras."""
    B = ((0.4, 0.45, BAR), (0.55, 0.61, "#3A4050"), (0.7, 0.77, "#2F3546"), (0.86, 0.95, "#293143"))
    T = [look([(0, PALEDK), (0.3, a), (1, b)], bars=B, shade=0.12) for a, b in ((PALE, PALELT), ("#AAB5BD", "#C6D0D6"))]
    for i, (tip, h, x, z) in enumerate((((872, 772), 26, 0, 0), ((846, 776), 25, 26, -4), ((862, 756), 25, -26, 4), ((808, 768), 24, 46, -8), ((826, 738), 24, -46, 8), ((764, 748), 22, 62, -12), ((782, 716), 22, -62, 12))):
        L = [p.at(1024 - (606 + (tip[0] - 606) * t), 668 + z + (tip[1] - 668 - z) * t ** 0.92, x * (0.3 + 0.7 * t)) for t in (0, 0.35, 0.7, 1)]
        plume(p.d, f"tail{i}", "tail", L, h * p.u, T[i % 2], (0.72, 0, 0.69), FINGER, 11 * p.u, tilt=5, n=9)


# ==== the face =================================================================================================================
def face(p, F, H):
    """The dark rim of the heart, a little proud of the face."""
    S = spline([(a, 0, b) for a, b in HEART[1:]], per=8)[:, [0, 2]]; S = np.concatenate([[HEART[0]], S])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]); on = lambda x, z: ray2(F, H, x, z)
    for s in (1, -1):
        rim = []
        for t in np.linspace(0, 1, 30):
            x, z = (np.interp(t * d[-1], d, S[:, j]) for j in (0, 1)); q, n = on(s * x, z); rim.append(q + n * 1.2 * p.u)
        p.k.add(f"rim{'ab'[s < 0]}", outward(tube(rim, [5.6 * p.u] * len(rim), seg=8, per=1)), RIM, "head", fuse=False)



def ray2(F, H, x, z):
    q, n, _, _ = F.tree.ray_cast(tuple(H.at(x, -400, z)), tuple(H.way(0, 1, 0)))
    if q is None:
        q, n = F.near(H.at(x, -60, z))
    return np.array(q), np.array(n)


ALMOND = [(-1.12, -0.5), (-0.7, 0.12), (-0.2, 0.62), (0.36, 0.78), (0.82, 0.52), (1.06, 0.06), (0.86, -0.46), (0.42, -0.78), (-0.12, -0.84), (-0.66, -0.76)]


def huhurez(src, out_path):
    k = Kit(src, coat="fur"); p = C.Picture(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p); F = Fur(k, 0.007, 4, seed=65)
    coat(p, F, H); moon(p, F); face(p, F, H); wing(p); tail(p); legs(p)
    m.build(k, skin(p, H), voxel=0.0086, smooth=4, band=0.006, wband=0.035)
    E = av.eye_places(k, H, (45, -100, -6), (0.24, -0.97, 0.02)); h = (26 * p.u, 22 * p.u)
    eye = av.round_eye([(0, "#3A3F55"), (0.45, "#1E212E"), (1, "#101119")], INK, INK, at=(-0.05, 0.05), size=0.55, glint=((-0.24, 0.3, 0.2), (0.3, -0.34, 0.12)))
    out = spline(ALMOND + ALMOND[:1], per=5)[:-1]
    k.eye_states(lambda s: av.lay_eyes(k, s, E, h, out, eye, LID, INK, rimwide=1.12, shut=1.0, line=0.2, rings=24, segs=72))
    k.export(out_path)


if __name__ == "__main__":
    huhurez(*args())
