# Duskphoenix (No. 5146 of our own, grown from Galarian Moltres) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/duskphoenix.py -- <the export's Duskphoenix.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/5146-Duskphoenix.jpg) and its three views: Moltres's fire gone out into
# dusk: a tall bird of black feathers with a violet light on its breast, a crown of long black feathers swept up and back
# off its head, a violet slit of an eye that burns, a great hooked violet beak, wings raised at the wrist whose black
# feathers end in long torn veils of dark red and violet flame, and for a tail a train of smoke with embers in it.
# The wing is traced in the drawing's own pixels (Veil); the head is glacirune.py's, whose Bird carries it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

g = sibling("glacirune")
ramp, vane = g.ramp, g.vane
Fur = sibling("dambarel").Fur
cutout = sibling("totemsight").cutout
smoke = sibling("hexmagistra").smoke
pr = sibling("prismaria")
eyes5 = sibling("pharaurum").eyes5
ease_wings = sibling("ocellwing").ease_wings

COAL, DARK, NIGHT, DUSK, LILAC = "#14131C", "#1E1C2B", "#2A2740", "#3D3560", "#5A4B88"
BEAK, BEAKLT, BEAKDK = "#5B3B96", "#7C58BE", "#2F1F56"
LEG, CLAW, INK = "#55546A", "#1B1A24", "#0E0A18"
RED, WINE, PLUM, VIOLET, MAUVE = "#A02438", "#5E1730", "#3A1A4C", "#5C34A0", "#8C62CC"
BODY = [(0, COAL), (0.4, DARK), (0.8, NIGHT), (1, DUSK)]
LITUP = [(0, DARK), (0.35, NIGHT), (0.75, DUSK), (1, LILAC)]

Q = 0.0019                                                              # metres to a pixel of the sheet's side view
S = lambda X, Y, x=0.0: np.array([x, (775 - X) * Q, 0.127 + (635 - Y) * Q])
H = S(798, 198)
HEAD = 0.86                                                             # the head's measures against glacirune's
HR = np.array([0.081, 0.095, 0.081])
CAM = (0.5, -0.85, 0.2)


def add_body(b):
    b.add("breast", ell(S(803, 335), (0.092, 0.092, 0.118), rot=(-8, 0, 0)), NIGHT, "body")
    b.add("trunk", ell(S(768, 388), (0.088, 0.106, 0.135), rot=(-26, 0, 0)), DARK, "body")
    b.add("rump", ell(S(712, 408), (0.066, 0.08, 0.07)), DARK, "tail")
    b.add("neck", tube([S(792, 300), S(778, 262), S(778, 232), H + (0, 0.012, -0.01)], [0.078, 0.057, 0.05, 0.056]), NIGHT, "head")
    b.add("head", ell(H, HR * HEAD), DARK, "head")
    b.paint(lambda P: 0.8 * inside(np.hypot((P[:, 1] - H[1] + 0.035) / 0.075, (P[:, 2] - H[2] - 0.008 - 0.45 * (P[:, 1] - H[1] + 0.05)) / 0.026) - 1, 0.35) * (np.abs(P[:, 0]) > 0.02), "#4B2C86", on=["head"])

    def weigh(P, W, bi):
        """The neck bends along its length: the body's at its root, the head's under the skull."""
        t = smoothstep(0.75, 0.92, P[:, 2]); h = W[:, bi["head"]].copy()
        W[:, bi["head"]] = h * t; W[:, bi["body"]] += h * (1 - t)
        return W
    b.k.weigh = weigh


def add_coat(b, tree):
    """Broad feathers lying down the body, a violet light on those of the throat and the breast."""
    f = Fur(b, tree)

    def row(name, X, Y, xs, d, L, w, stops, bone="body", flick=0.012, wide=0.3):
        for i, x in enumerate(xs):
            for s in ((1, -1) if x else (1,)):
                f.tuft(name, S(X, Y + 5 * (i % 2), x * s) + np.array([0.0, 0, 0]), np.array([d[0] * s, d[1], d[2]]), L * (1 + 0.12 * math.sin(3.1 * i + Y)), w, stops, bone.format(s="R" if s > 0 else "L"), flick=flick, thick=wide, stem=0.7)
    # breast and throat, from below up
    for r, (X, Y, xs, L, w) in enumerate(((838, 395, (0, 0.05, 0.09), 0.11, 0.062), (850, 355, (0.025, 0.07, 0.1), 0.125, 0.064), (850, 318, (0, 0.05, 0.09), 0.125, 0.062), (838, 285, (0.025, 0.065), 0.11, 0.054),
                                          (818, 258, (0, 0.045), 0.1, 0.048), (806, 236, (0.022,), 0.085, 0.042))):
        row(f"bib{r}_", X, Y, xs, (0.12, 0.05, -1), L, w, LITUP)
    # the flanks and the back
    for r, (X, Y, x, d, L, w) in enumerate(((790, 390, 0.1, (0, 0.6, -1), 0.11, 0.06), (760, 370, 0.1, (0, 0.8, -1), 0.12, 0.06), (735, 400, 0.09, (0, 1, -0.9), 0.12, 0.056), (760, 415, 0.1, (0, 0.7, -1), 0.11, 0.056))):
        row(f"flank{r}_", X, Y, (x,), d, L, w, BODY)
    for r, (X, Y, x, d, L, w) in enumerate(((772, 425, 0.12, (0, 0.5, -1), 0.12, 0.058), (752, 440, 0.12, (0, 0.6, -1), 0.12, 0.058), (735, 455, 0.12, (0, 0.7, -1), 0.11, 0.05), (770, 455, 0.1, (0, 0.7, -1), 0.11, 0.054), (752, 475, 0.1, (0, 0.8, -1), 0.1, 0.048))):
        row(f"thigh{r}_", X, Y, (x,), d, L, w, BODY, bone="leg{s}")
    for r, (X, Y, xs) in enumerate(((742, 318, (0, 0.05)), (722, 352, (0.03, 0.07)), (700, 385, (0, 0.05)))):
        row(f"back{r}_", X, Y, xs, (0.1, 0.7, -0.8), 0.125, 0.064, BODY)
    # the ragged nape, its points standing a little off the neck
    for r, (Y, xs, L) in enumerate(((258, (0, 0.045), 0.1), (232, (0.022, 0.05), 0.1), (210, (0, 0.045), 0.1))):
        row(f"nape{r}_", 748, Y, xs, (0.22, 0.45, -1), L, 0.05, BODY, flick=0.035)
    for r, (X, Y, x) in enumerate(((776, 262, 0.06), (780, 238, 0.055), (782, 285, 0.075))):
        row(f"side{r}_", X, Y, (x,), (0.1, 0.35, -1), 0.1, 0.05, LITUP, flick=0.015)


class Veil:
    """The wing in the drawing's pixels on an upright plane that looks half out: at(u, v, lift) for cutout. Each layer is
    thicker than the one it lies on, so that it shows on both faces."""
    SH = np.array([0.07, 0.012, 0.735]); EX = unit(0.96, 0.27, 0); N = unit(-0.27, 0.96, 0) * -1; WD, LEAN = 0.00093, 0.2

    def __init__(self, b):
        self.b, self.n = b, 0

    @classmethod
    def at(cls, u, v, l):
        u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); d, z = (650 - u) * cls.WD, (432 - v) * 0.00116; d = d + cls.LEAN * np.clip(z + 0.05, 0, 1)
        return cls.SH + cls.EX * d[..., None] + np.array([0, 0, 1.0]) * z[..., None] + cls.N * (l - 0.35 * np.clip(d - 0.08, 0, 1) ** 2 + 0.035 * np.sin(np.clip(z, -0.5, 0) * 7))[..., None]

    @classmethod
    def px(cls, V):
        z = V[:, 2] - cls.SH[2]; d = (V - cls.SH) @ cls.EX - cls.LEAN * np.clip(z + 0.05, 0, 1); return 650 - d / cls.WD, 432 - z / 0.00116

    def lay(self, O, thick, colour, fine=38, glow=None):
        V, F = cutout(self.at, O, thick / 2, thick, fine)
        self.b.add(f"wing{self.n}", (V, F), None, "wing{s}", tint=colour(*self.px(V)), fuse=False, mirror=True, glow=glow, surface="fur"); self.n += 1

    def quill(self, r, t, w, thick, stops, bend=0.08, glow=None, fine=34, shape=((0, 0.55), (0.2, 0.86), (0.45, 1), (0.7, 0.9), (0.86, 0.62), (0.95, 0.3), (1, 0.0)), nick=True):
        r, t = np.array(r, float), np.array(t, float); d = t - r; L = np.linalg.norm(d); d /= L; s = np.array([-d[1], d[0]]); A, B = [], []
        for f, q in shape:
            c = r + d * L * f + s * L * bend * (f * f - f); A.append(c + s * w / 2 * q); B.append(c - s * w / 2 * q)
            if nick and f == 0.7:
                A += [c + s * w / 2 * 0.5 + d * L * 0.02, c + s * w / 2 * 0.84 + d * L * 0.035]

        def colour(X, Y):
            q = np.stack([X, Y], 1) - r; f = np.clip(q @ d / L, 0, 1); a = q @ s / (w / 2) - 2 * L * bend * (f * f - f) / w
            return ramp(f, stops) * (1 - 0.26 * (a > 0.15) + 0.22 * (np.abs(a) < 0.12))[:, None]
        self.lay(A + B[:-1][::-1], thick, colour, fine, glow)


VEIL = [(545, 170), (420, 225), (330, 285), (285, 332), (225, 400), (172, 475), (132, 565), (100, 630), (52, 688), (112, 640), (150, 585), (170, 545), (168, 610), (158, 680), (142, 716), (118, 752), (50, 815), (125, 782),
        (172, 722), (196, 640), (200, 664), (226, 592), (262, 548), (244, 625), (222, 690), (213, 772), (240, 706), (282, 632), (318, 558), (345, 505), (362, 548), (402, 520), (392, 566), (446, 540), (478, 594), (516, 552),
        (520, 598), (566, 566), (602, 510), (640, 440), (600, 400), (540, 300)]
HAND = [(566, 215), (572, 152), (560, 168), (528, 123), (532, 150), (468, 128), (488, 151), (427, 160), (478, 164), (382, 187), (420, 194), (345, 243), (392, 236), (345, 280), (306, 335), (290, 380), (335, 372), (330, 410), (378, 372), (392, 412),
        (440, 372), (490, 330), (545, 270)]
COVER = [(548, 232), (500, 262), (462, 320), (440, 352), (452, 366), (438, 380), (443, 404), (464, 404), (446, 441), (478, 435), (468, 467), (505, 456), (493, 489), (540, 478), (543, 519), (585, 496), (602, 516), (655, 470), (690, 430), (640, 402), (600, 383), (570, 350),
         (552, 308)]
VLIT = (0.06, 0.02, 0.46)


def flame_tint(X, Y):
    """Dark red at the roots, violet at the points, in streaks that run down the feathers."""
    c = np.arctan2(600 - X, Y - 60) * 330                                                      # round the wrist, across the feathers
    t = np.clip((Y - 330) / 330.0, 0, 1); n = np.sin(c / 11.0 + 0.9 * np.sin(Y / 60.0)) * 0.5 + 0.5; m = np.sin(c / 5.0 + 2 + Y / 120.0) * 0.5 + 0.5
    C = ramp(np.clip(t + 0.16 * (m - 0.5), 0, 1), [(0, "#4A1228"), (0.35, "#581A3E"), (0.62, "#46256E"), (1, "#5E3C9E")])
    R = ramp(t, [(0, "#94202E"), (0.5, "#8A2140"), (1, "#7C48B0")]); D = srgb(PLUM)
    C = C + (R - C) * (0.85 * smoothstep(0.62, 0.9, n))[:, None]
    return C + (D - C) * (0.75 * smoothstep(0.3, 0.08, n))[:, None]


def add_wings(b):
    w = Veil(b)
    w.lay(VEIL, 0.010, flame_tint, 30, VLIT)
    flat = lambda c: (lambda X, Y: np.tile(srgb(c), (len(X), 1)))
    w.lay(HAND, 0.016, flat(DARK), 44); w.lay(COVER, 0.018, flat(COAL), 44)
    long = [(0, DARK), (0.5, NIGHT), (0.82, "#2A2036"), (1, "#3A1C34")]
    for i, (r, t, q) in enumerate((((545, 185), (287, 248), 40), ((535, 200), (274, 330), 56), ((530, 215), (268, 406), 62), ((535, 225), (307, 449), 64), ((540, 235), (384, 440), 62), ((545, 245), (440, 398), 58))):
        w.quill(r, t, q, (0.021, 0.025, 0.022, 0.026, 0.023, 0.027)[i], long, bend=-0.07)
    row = [(0, COAL), (0.5, DARK), (1, NIGHT)]
    for i, (r, t) in enumerate((((520, 330), (446, 441)), ((540, 360), (468, 467)), ((560, 385), (493, 489)), ((585, 400), (543, 519)), ((620, 420), (602, 520)), ((515, 290), (438, 378)))):
        w.quill(r, t, 58, 0.0255 + 0.003 * (i % 2), row, nick=False)
    row = [(0, DARK), (0.5, NIGHT), (1, DUSK)]
    for i, (r, t) in enumerate((((545, 260), (490, 345)), ((550, 300), (492, 382)), ((562, 335), (508, 418)), ((580, 365), (535, 446)), ((610, 385), (572, 464)), ((645, 400), (618, 472)))):
        w.quill(r, t, 52, 0.032 + 0.003 * (i % 2), row, nick=False)
    # the arm, rising from the shoulder to the wrist, and the points that stand on it
    A = [(700, 440), (645, 425), (590, 392), (556, 335), (540, 265), (552, 190)]; P = [w.at(*p, 0.0) for p in A]
    b.add("arm", tube(P, [0.06, 0.047, 0.036, 0.031, 0.03, 0.02]), NIGHT, "wing{s}", mirror=True)
    for i, (r, t) in enumerate((((548, 205), (574, 146)), ((540, 200), (528, 116)), ((525, 195), (468, 124)), ((520, 200), (425, 156)), ((515, 205), (380, 188)))):
        w.quill(r, t, 34, 0.031 + 0.004 * (i % 2), [(0, DARK), (0.6, NIGHT), (1, DUSK)], bend=-0.1, nick=False)
    # loose ends of the flame, drifting off its edge
    for i, (L, r) in enumerate((([(300, 318), (245, 308), (198, 332), (180, 372), (118, 398)], 8), ([(215, 425), (160, 452), (122, 500), (112, 532)], 6), ([(395, 540), (392, 585), (404, 622), (372, 655), (335, 668)], 8), ([(535, 575), (486, 606), (452, 625), (432, 650)], 6))):
        L = spline([(*p, 0) for p in L], n=12)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); h = r * np.interp(np.linspace(0, 1, 12), [0, 0.3, 0.7, 1], [0.8, 1.1, 0.8, 0.05])[:, None]
        w.lay(np.vstack([L + N * h, (L - N * h)[::-1]]), 0.012, lambda X, Y: np.tile(srgb(MAUVE), (len(X), 1)) * (0.75 + 0.25 * np.sin(X / 17))[:, None], 24, VLIT)


CROWN = [  # where each feather of the crown ends, from the head's middle: aside, back, up; how wide it is
    ((0.02, 0.135, 0.255), 0.05), ((0.085, 0.09, 0.225), 0.046), ((-0.075, 0.1, 0.22), 0.046), ((0.13, 0.13, 0.165), 0.046), ((-0.125, 0.14, 0.16), 0.046), ((0.02, 0.045, 0.19), 0.04), ((0.15, 0.15, 0.085), 0.044),
    ((-0.145, 0.15, 0.08), 0.044), ((0.15, 0.14, 0.01), 0.042), ((-0.14, 0.14, 0.005), 0.042), ((0.12, 0.13, -0.06), 0.04), ((-0.115, 0.13, -0.06), 0.04), ((0.06, 0.02, 0.15), 0.036), ((-0.045, 0.02, 0.15), 0.036), ((0.012, -0.012, 0.125), 0.03)]


def add_crown(b):
    """The crown of black feathers: each leaves the brow lying back on the skull and flicks up at its end."""
    prof = ((0, 0.45), (0.15, 0.8), (0.4, 1.0), (0.62, 0.92), (0.63, 0.66), (0.72, 0.74), (0.85, 0.46), (0.95, 0.18), (1, 0.02))
    for i, (e, w) in enumerate(CROWN):
        e = np.array(e); r = np.array([e[0] * 0.28, -0.03 + 0.25 * e[1], 0.045 + 0.1 * max(e[2], 0) - 0.03 * (e[2] < 0.05)]); r = r * HEAD
        c = r + (e - r) * 0.45 + np.array([e[0] * 0.16, 0.07, -0.045]); d = r + (e - r) * 0.8 + np.array([e[0] * 0.1, 0.045, -0.035])
        L = spline([H + r, H + c, H + d, H + e], n=22); t = np.linspace(0, 1, 22); q = np.interp(t, [p[0] for p in prof], [p[1] for p in prof]) * w * 0.68; full = np.interp(t, [0, 0.15, 0.4, 0.7, 0.88, 1], [0.6, 0.95, 1, 0.82, 0.42, 0.02]) * w * 0.68
        shp, f, a, s = vane(L, *((full, q) if i % 2 else (q, full)), CAM, 0.019)
        C = ramp(f, [(0, NIGHT), (0.3, DARK), (0.75, COAL), (1, "#211F2E")]); C = C * (1 - 0.25 * (a > 0.5))[:, None]; C[np.abs(a) < 0.3] = C[np.abs(a) < 0.3] * 0.45 + srgb("#4A4668") * 0.55
        b.add(f"crown{i}", shp, None, "head", tint=C, fuse=False)
    # the feathers that lie on the skull and bind the crown's roots
    for i, (x, y, z, d, L) in enumerate(((0.0, -0.06, 0.066, (0, 1, 0.25), 0.15), (0.032, -0.055, 0.058, (0.3, 1, 0.25), 0.15), (-0.032, -0.055, 0.058, (-0.3, 1, 0.25), 0.15), (0.0, 0.0, 0.085, (0, 1, 0.1), 0.14), (0.05, 0.01, 0.055, (0.35, 1, 0), 0.13), (-0.05, 0.01, 0.055, (-0.35, 1, 0), 0.13),
                                         (0.0, 0.07, 0.045, (0, 0.8, -0.5), 0.12), (0.04, 0.065, 0.02, (0.35, 0.8, -0.6), 0.12), (-0.04, 0.065, 0.02, (-0.35, 0.8, -0.6), 0.12), (0.0, 0.085, 0.0, (0, 0.6, -0.9), 0.12))):
        b.add(f"cap{i}", g.lock(H + np.array((x, y, z)) * HEAD, d, L, 0.06, 0.03, up=(x * 8, y * 6, 1), flick=0.1), (DARK, NIGHT, COAL)[i % 3], "head", fuse=False)
    for i, (p, d, L) in enumerate((((0.066, -0.01, -0.03), (0.5, 1, -0.35), 0.09), ((0.06, -0.015, -0.055), (0.4, 1, -0.75), 0.085), ((0.069, 0.0, 0.0), (0.5, 1, 0.0), 0.1))):
        b.add(f"cheek{i}", g.lock(H + np.array(p) * HEAD, d, L, 0.036, 0.02, up=(1, 0, 0.3), flick=0.12), (NIGHT, DUSK, DARK)[i], "head", fuse=False, mirror=True)


RIGHT, TOWARD = unit(0.82, 0.57, 0), unit(0.52, -0.85, 0)
def train(r, z, o=0.0):
    return np.array([0, 0.11, 0]) + RIGHT * r + np.array([0, 0.05, 0]) * (1 - math.exp(-abs(r) / 0.1)) + TOWARD * o + np.array([0, 0, z])


def add_train(b):
    """The train of smoke: broad strands that fall from the rump, turn along under it and curl up at their ends."""
    ST = [(0, DARK), (0.35, "#1B1624"), (0.65, "#33203F"), (0.88, "#3E2A50"), (1, "#57457A")]
    SD = [(0, COAL), (0.4, "#17131F"), (0.75, "#281A33"), (1, "#3E2F56")]
    for i, (P, R, st) in enumerate((
            ([(0.0, 0.57, 0.0), (0.045, 0.45), (0.06, 0.33), (0.14, 0.245), (0.27, 0.225), (0.38, 0.19), (0.47, 0.2), (0.485, 0.25)], [0.05, 0.058, 0.06, 0.058, 0.052, 0.044, 0.026, 0.004], ST),
            ([(-0.03, 0.56, 0.02), (-0.01, 0.42, 0.025), (0.02, 0.29, 0.03), (0.09, 0.2, 0.03), (0.2, 0.175, 0.03), (0.3, 0.16, 0.03), (0.37, 0.168, 0.03), (0.39, 0.215, 0.03)], [0.045, 0.052, 0.054, 0.05, 0.042, 0.032, 0.02, 0.004], SD),
            ([(0.02, 0.57, -0.02), (0.09, 0.47, -0.02), (0.13, 0.37, -0.02), (0.21, 0.305, -0.02), (0.31, 0.3, -0.02), (0.39, 0.26, -0.02), (0.44, 0.28, -0.02), (0.44, 0.325, -0.02)], [0.045, 0.048, 0.048, 0.042, 0.034, 0.026, 0.016, 0.003], SD),
            ([(-0.05, 0.55, 0.0), (-0.055, 0.42, 0.01), (-0.045, 0.29, 0.02), (-0.01, 0.2, 0.035), (0.06, 0.155, 0.04), (0.12, 0.15, 0.04), (0.14, 0.185, 0.04)], [0.038, 0.042, 0.042, 0.038, 0.028, 0.018, 0.003], ST),
            ([(0.05, 0.56, 0.01), (0.12, 0.5, 0.01), (0.175, 0.42, 0.01), (0.25, 0.4, 0.01), (0.3, 0.425, 0.01)], [0.032, 0.034, 0.028, 0.016, 0.003], ST))):
        smoke(b, f"train{i}", [train(*p) for p in P], R, st, "tail", f=0.62, n=30, seg=10, face=TOWARD)
    # pale wisps along its edges
    for i, P in enumerate(([(0.3, 0.27, 0.02), (0.36, 0.3, 0.02), (0.43, 0.285, 0.02), (0.47, 0.31, 0.02)], [(0.16, 0.17, 0.05), (0.23, 0.14, 0.05), (0.31, 0.135, 0.05), (0.33, 0.16, 0.05)], [(0.13, 0.42, 0.02), (0.2, 0.36, 0.02), (0.27, 0.36, 0.02), (0.31, 0.385, 0.02)])):
        smoke(b, f"wisp{i}", [train(*p) for p in P], [0.012, 0.014, 0.011, 0.002], [(0, "#4C4266"), (1, "#6F6390")], "tail", f=0.7, n=14, seg=7, face=TOWARD)
    # embers, few and large, on both sides of it
    for i, (r, z, s, c) in enumerate(((0.03, 0.42, 0.016, 0), (0.065, 0.31, 0.02, 0), (0.0, 0.32, 0.014, 1), (0.15, 0.24, 0.021, 0), (0.24, 0.215, 0.015, 1), (0.3, 0.235, 0.017, 0), (0.37, 0.185, 0.018, 0), (0.12, 0.17, 0.014, 0), (0.44, 0.205, 0.013, 1), (0.2, 0.31, 0.014, 0), (0.1, 0.44, 0.013, 0))):
        for sd in (1, -1):
            p = train(r, z, 0.0) + TOWARD * sd * 0.043 + TOWARD * (0.018 if sd > 0 else -0.004); d = unit(*(RIGHT * 0.7 + np.array([0, 0, 0.45 - 0.9 * (i % 2)]))); u = np.cross(d, TOWARD); C = ("#FF3A2A", "#9A5CFF")[c]
            b.add(f"ember{i}{sd}", hull([p + d * s, p - d * s, p + u * s * 0.4, p - d * s * 0.3 - u * s * 0.36, p + TOWARD * 0.012, p - TOWARD * 0.012], merge=0), C, "tail", fuse=False, glow=C)
    for i, (x, d, L) in enumerate(((0.0, (0.05, 0.6, -1), 0.17), (0.045, (0.4, 0.6, -0.9), 0.18), (-0.045, (-0.3, 0.55, -1), 0.17), (0.06, (0.9, 0.7, -0.5), 0.15))):
        b.add(f"cover{i}", g.lock((x, 0.15, 0.6), d, L, 0.066, 0.026, up=(0, 0.6, 1), flick=0.06), (DARK, NIGHT)[i % 2], "tail", fuse=False)


EYE = [(-1.0, -0.62), (-0.5, -0.02), (0.0, 0.36), (0.55, 0.62), (1.0, 0.78), (0.92, 0.12), (0.5, -0.5), (-0.05, -0.8), (-0.6, -0.86)]


def look(u, v):
    """A violet light with a slit in it, white at its heart."""
    r = np.hypot((u + 0.02) / 0.95, (v + 0.08) / 0.85)
    C = ramp(np.clip(r, 0, 1), [(0, "#F6DCFF"), (0.4, "#DB94FF"), (0.8, "#A650F4"), (1, "#8434D8")])
    return C


class Slit(g.Bird):
    """Lays a slit of a pupil over each glass of the eyes: a piece of its own, so that its edge is clean."""
    def add(self, name, shape, colour, bone, **kw):
        super().add(name, shape, colour, bone, **kw)
        if name.startswith("glass"):
            p, n = self.eye[name[5:]]; V = shape[0]; q = V[((V - p) ** 2).sum(1).argmin()] + n * 0.0015; x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
            self.k.add("slit" + name[5:], hull([q + y * 0.023, q - y * 0.026, q + x * 0.0085, q - x * 0.0085, q + n * 0.0055], merge=0), "#24083E", bone, fuse=False)


def duskphoenix(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k); h = g.Bird(k, HEAD, H - H * HEAD)
    add_body(b)
    g.legs(b, (DARK, NIGHT, "#24213A"), LEG, CLAW, hip=S(752, 432, 0.058), knee=S(716, 512, 0.066), foot=S(733, 578, 0.074), r=0.0195, toes=0.088, thigh=0.062)
    tree = b.skin(0.0085)
    add_coat(b, tree)
    add_wings(b)
    add_crown(b)
    beak = [(0, BEAKLT), (0.45, BEAK), (0.8, "#48308A"), (1, BEAKDK)]
    big = g.Bird(k, HEAD * 1.16, H - H * HEAD * 1.16 + np.array([0, 0.004, -0.004])); g.beak(big, H, lambda t: ramp(t, beak), BEAKDK)
    g.brow(h, H, HR, "#2F2C44", tip=0.03)
    add_train(b)
    parts = [dict(p) for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(voxel=0.0078, band=0.006, wband=0.035)
    pr.cling(b, ob, parts, ("nape", "bib", "side"))
    ease_wings(k, 0.5)
    n = unit(0.62, -0.77, 0.1); p = h.out(on_ell(H, HR, n)[0])
    e = Slit(k); e.eye = {t: (p * (s, 1, 1), n * (s, 1, 1)) for s, t in ((1, "R"), (-1, "L"))}
    eyes5(e, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.045, 0.036), EYE, look, "#2E2148", "#B070F0", rim=INK, rimwide=1.22, glass=look, glow=(0.3, 0.1, 0.6), cut=(0.14, 0.5), shut=1.0, gfine=0.4, lw=0.17)
    k.export(out)


if __name__ == "__main__":
    duskphoenix(*args())
