# Bulunui (No. 2787 of our own, from Tapu Bulu) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bulunui.py -- <the export's Bulunui.glb> <out.glb>
#
# From its drawing: Tapu Bulu grown into a great bull of the forest, a body of brown wood and green moss under plates of its
# forebear's red. Its red hat is split into the two halves of a painted totem mask, tan at the rim, gold and cream lines, that
# stand either side of a broad brown muzzle, pale lit eyes in their sockets; from behind them two long horns of living wood
# sweep out and up, hung with vines; moss mantles its neck and back; the ring of broad feathers, wine and green with golden
# tips, lies round its shoulders (the new feature); red bark plates on breast, back, loins and thighs; arms wrapped in roots
# down to great wooden hands; crouched mossy legs on cloven hooves.
# The skeleton: body (0, 0, 0.456), head (0, -0.023, 0.525), armR (0.046, -0.023, 0.514): it has no leg bones, and the export
# hovers, 0.098 to 0.888, so the legs hang short and bent under it. plume, brush and smooth are lelenui.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, unit, spline, smoothstep, outward, sibling, args
le = sibling("lelenui")
Bird, ramp, cutout, plume, brush, ring, smooth, cast_on, clip = le.Bird, le.ramp, le.cutout, le.plume, le.brush, le.ring, le.smooth, le.cast_on, le.clip
_sy = sibling("simisylvan")
bough, hand = _sy.bough, _sy.hand
_tw = sibling("tanglewood")
ropes, foliage = _tw.ropes, _tw.foliage
ease = sibling("aurelias").ease

WOOD, WOOD2, WOODDK, SNOUT, SNOUT2 = "#7C624C", "#947A5E", "#4E3D30", "#927265", "#6B4F46"
MOSS, MOSS2, MOSSDK, LEGS = "#64702F", "#7E8C3E", "#3F4A22", "#4B4F2D"
RED, RED2, REDDK, TAN, GOLD, CREAM, INK = "#863424", "#9E442F", "#582017", "#B08E5C", "#CF9C38", "#DCCFAE", "#2A1C16"
VINES = ("#5F7A32", "#4F6A2C", "#738E3C")


def bark(tone, dark, seed=0, k=64.0, low="#4A2A1E", high="#7A4230"):
    """Weathered red bark, near the wood's own depth of tone so that the plates are no garment: long cracks that run down it, lighter toward its upper edge."""
    def f(u, v, v0, v1):
        g = np.sin(k * u * 2.2 + 3 * np.sin(17 * v + seed) + seed); c = ramp(np.clip((v - v0) / (v1 - v0), 0, 1), [(0, low), (0.25, tone), (1, high)])
        m = smoothstep(0.55, 0.95, g)[:, None]; return c * (1 - 0.55 * m) + srgb(dark) * 0.55 * m
    return f


def plate(b, name, at, P, bone="body", lift=0.013, seed=0, o=None, n=None, fine=0.022, rim=True):
    """A plate of bark on the body: a tan-edged under layer and the red over it; at's own u and v."""
    c = np.mean(P, 0)
    if rim:
        b.add(name + "rim", cutout(at, P, lift - 0.004, lift + 0.006, 0.03), "#8A5138", bone, fuse=False, surface="shell")
    Q = [tuple(c + (np.array(q) - c) * 0.93) for q in P]; V, F = cutout(at, Q, lift, 0.008, fine)
    X, Y = o; d = V - n; v = d @ Y; u = d @ X
    b.add(name, (V, F), None, bone, tint=bark("#64382A", "#3C2A20", seed)(u, v, v.min(), v.max()), fuse=False, surface="shell")


def add_trunk(b):
    b.add("chest", ell((0, -0.008, 0.498), (0.138, 0.098, 0.098)), WOOD, "body"); b.add("belly", tube([(0, 0.0, 0.47), (0, 0.004, 0.41), (0, 0.01, 0.35)], [0.104, 0.095, 0.095], seg=24), "#5A483A", "body")
    b.add("hips", ell((0, 0.012, 0.335), (0.108, 0.084, 0.062)), LEGS, "body")
    b.add("mantle", ell((0, 0.052, 0.588), (0.138, 0.098, 0.092), rot=(-12, 0, 0)), MOSS, "body"); b.add("nape", tube([(0, 0.05, 0.62), (0, -0.01, 0.655), (0, -0.06, 0.69)], [0.09, 0.078, 0.06], seg=22), MOSS, "body")
    b.add("throat", tube([(0, -0.03, 0.54), (0, -0.075, 0.6)], [0.078, 0.06], seg=20), MOSS, "body"); b.add("shoulder", ell((0.142, 0.012, 0.556), (0.06, 0.07, 0.062)), MOSS, "body", mirror=True)
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.034 - 0.018 * np.sin(70 * P[:, 2]), 0.004) * smoothstep(0.02, 0.05, P[:, 1]) * smoothstep(0.38, 0.4, P[:, 2]), MOSS, on=["chest", "belly"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.026 - 0.013 * np.sin(80 * P[:, 2]), 0.004) * smoothstep(-0.03, -0.05, P[:, 1]) * smoothstep(0.425, 0.44, P[:, 2]), MOSS, on=["chest", "belly"])
    b.paint(lambda P: 0.75 * inside(np.abs(np.abs(P[:, 0] + 0.004 * np.sin(60 * P[:, 2])) - 0.032) - 0.0022, 0.003) * smoothstep(-0.02, -0.04, P[:, 1]) * smoothstep(0.43, 0.42, P[:, 2]), "#3E3026", on=["belly"])
    for i, z in enumerate((0.445, 0.418)):
        b.paint(lambda P, z=z: 0.8 * inside(np.abs(P[:, 2] - z - 0.35 * np.abs(P[:, 0]) + 0.006 * np.sin(90 * P[:, 0])) - 0.0045, 0.003) * smoothstep(-0.02, -0.04, P[:, 1]) * inside(np.abs(np.abs(P[:, 0]) - 0.05) - 0.03, 0.006), MOSSDK if i else MOSS, on=["belly", "chest"])


def add_legs(b):
    """Crouched, the hocks behind the knees, cloven hooves: all on the body, since the skeleton has no legs."""
    b.add("thigh", tube([(0.07, 0.014, 0.33), (0.108, -0.024, 0.275), (0.128, -0.044, 0.226)], [0.07, 0.068, 0.05], seg=20), LEGS, "body", mirror=True)
    b.add("shank", tube([(0.128, -0.04, 0.226), (0.13, 0.012, 0.19), (0.13, 0.034, 0.168)], [0.048, 0.042, 0.037], seg=18), LEGS, "body", mirror=True)
    b.add("cannon", tube([(0.13, 0.034, 0.17), (0.134, 0.012, 0.148), (0.136, 0.0, 0.142)], [0.036, 0.037, 0.0385], seg=18), LEGS, "body", mirror=True)
    b.paint(lambda P: 0.7 * smoothstep(0.02, -0.05, P[:, 1]) * smoothstep(0.25, 0.2, P[:, 2]), "#6F7A40", on=["thigh", "shank", "cannon"])
    for i, x in enumerate((-1, 1)):
        c = np.array([0.137 + 0.0225 * x, -0.012, 0.0]); P = []
        for z, g, y in ((0.0985, 1.0, 0.0), (0.112, 0.98, 0.002), (0.143, 0.68, 0.012)):
            P += [c + (0.022 * g * a, y + 0.052 * g * q, z) for a, q in ((-1, 0.6), (1, 0.6), (1, -0.35), (0.35 - 0.6 * x * 0.0, -1.05), (-0.5, -1.0), (-1, -0.4))]
        V, F = hull(P, merge=6); b.add(f"hoof{i}", (V, F), None, "body", tint=ramp((V[:, 2] - 0.098) / 0.045, [(0, "#4E3B2E"), (1, "#7E6650")]), fuse=False, mirror=True, surface="shell")


def add_plates(b, tree):
    """Bark over breast, ribs, loins and thighs, and down the back, cast on the body as it will be."""
    F_ = (np.array([1.0, 0, 0]), np.array([0, 0, 1.0])); z0 = np.zeros(3)
    PEC = [(0.009, 0.478), (0.011, 0.535), (0.034, 0.564), (0.09, 0.584), (0.13, 0.572), (0.146, 0.53), (0.134, 0.486), (0.084, 0.456), (0.03, 0.453)]
    RIB = [(0.022, 0.445), (0.08, 0.448), (0.133, 0.476), (0.124, 0.426), (0.082, 0.41), (0.056, 0.422)]
    LOIN = [(0.0, 0.384), (0.03, 0.392), (0.052, 0.378), (0.088, 0.394), (0.09, 0.37), (0.058, 0.335), (0.036, 0.29), (0.012, 0.272), (-0.012, 0.276), (-0.036, 0.29), (-0.058, 0.335), (-0.09, 0.37), (-0.088, 0.394), (-0.052, 0.378), (-0.028, 0.39)]
    at = cast_on(tree, (0, -1, 0.0), o=(0, -0.05, 0)); mir = lambda P: [(-u, v) for u, v in P]
    for s, side in ((1, "R"), (-1, "L")):
        for nm, P, l in (("pec", PEC, 0.0125), ("rib", RIB, 0.009)):
            plate(b, nm + side, at, P if s > 0 else mir(P), lift=l, seed=2 * s + len(P), o=F_, n=z0)
        # The thigh's plate, cast from before and outside it
        n = unit(0.5 * s, -0.86, 0.12); c = np.array([0.112 * s, -0.05, 0.27]); at_t = cast_on(tree, n, o=c); x = unit(*np.cross((0, 0, 1.0), n))
        T = [(-0.046, 0.052), (0.012, 0.06), (0.058, 0.044), (0.064, -0.022), (0.038, -0.052), (0.016, -0.022), (-0.004, -0.07), (-0.038, -0.064), (-0.056, -0.01)]
        plate(b, "thighp" + side, at_t, T if s > 0 else mir(T), lift=0.012, seed=5, o=(x, np.array([0, 0, 1.0])), n=c)
    plate(b, "loin", at, LOIN, lift=0.014, seed=3, o=F_, n=z0)
    # The back: two pairs of plates beside the moss, a broad belt over the rump
    atb = cast_on(tree, (0, 1, 0.0), o=(0, 0.05, 0)); B = (np.array([-1.0, 0, 0]), np.array([0, 0, 1.0]))
    for s, side in ((1, "R"), (-1, "L")):
        for nm, P in (("bku", [(0.036, 0.492), (0.04, 0.53), (0.09, 0.54), (0.134, 0.53), (0.136, 0.496), (0.09, 0.478)]), ("bkl", [(0.04, 0.476), (0.09, 0.468), (0.13, 0.482), (0.118, 0.44), (0.082, 0.412), (0.05, 0.43)])):
            plate(b, nm + side, atb, P if s > 0 else mir(P), lift=0.0125, seed=7 * s, o=B, n=z0)
    plate(b, "belt", atb, [(-0.106, 0.39), (-0.05, 0.384), (0, 0.39), (0.05, 0.384), (0.106, 0.39), (0.1, 0.33), (0.07, 0.296), (0.02, 0.288), (0.0, 0.3), (-0.02, 0.288), (-0.07, 0.296), (-0.1, 0.33)], lift=0.0125, seed=4, o=B, n=z0)


MX, MZ, EYEZ = 0.000222, 0.000262, 0.676        # metres a pixel of the drawing's mask (four times enlarged) across and up; its eyes' height


def mask_at(u, v, l):
    """The mask's surface: u from the midline round the face, v up from the eyes, l out of it; its crown leans back."""
    u, v, l = (np.asarray(q, float) for q in (u, v, l)); a = u / 0.102; r = 0.1 + l
    return np.stack([np.sin(a) * r, -0.082 - np.cos(a) * r + 0.34 * np.clip(v - 0.02, 0, 1) + 0.12 * np.clip(-v - 0.03, 0, 1), EYEZ + v], -1)


def mask_px(P):
    return [((x - 440) * MX, (600 - y) * MZ) for x, y in P]


def add_mask(b):
    H = [(550, 28), (670, 45), (690, 78), (735, 65), (850, 145), (930, 270), (960, 400), (915, 430), (840, 475), (815, 530), (815, 640), (890, 710), (880, 800), (840, 920), (760, 1030), (690, 1085), (640, 1075), (612, 860), (545, 710), (508, 640), (508, 420), (525, 240)]
    n = [0]
    def lay(P, col, h, w=None, sunk=0.006, fine=0.026, tint=None, m=11, surface="shell"):
        Q = brush(P, w, m) if w else P; V, F = cutout(mask_at, mask_px(Q), h, sunk, fine); t = None
        if tint:
            t = tint(V)
        b.add(f"mask{n[0]}", (V, F), None if t is not None else col, "head", tint=t, fuse=False, mirror=True, surface=surface); n[0] += 1
    c = np.array([700, 560.0])
    lay(H, REDDK, 0.0, sunk=0.022, fine=0.03)
    grain = lambda V: ramp((V[:, 2] - 0.55) / 0.28, [(0, "#8E3324"), (1, RED2)]) * (1 - 0.16 * smoothstep(0.6, 0.95, np.sin(260 * V[:, 0] + 3 * np.sin(30 * V[:, 2]))))[:, None]
    lay([tuple(c + (np.array(q) - c) * (0.93, 0.965)) for q in H], None, 0.004, tint=grain)
    lay([(548, 24), (668, 42), (690, 78), (735, 60), (854, 142), (936, 268), (966, 404), (902, 410), (866, 285), (806, 196), (722, 130), (662, 112), (544, 92)], None, 0.0105, sunk=0.03, tint=lambda V: ramp((V[:, 2] - 0.68) / 0.15, [(0, "#8E6E46"), (1, TAN)]))
    lay([(528, 268), (600, 238), (648, 182), (656, 118)], GOLD, 0.0075, w=[40, 42, 42, 40]); lay([(674, 128), (676, 285), (704, 330), (766, 318), (842, 250)], GOLD, 0.0078, w=[40, 42, 44, 42, 38])
    lay([(570, 118), (612, 122), (592, 184), (570, 168)], CREAM, 0.0075); lay([(632, 246), (634, 304), (590, 290)], CREAM, 0.0075)
    lay([(522, 300), (620, 332), (652, 370), (590, 432), (518, 490)], CREAM, 0.0075); lay([(548, 344), (606, 372), (544, 430)], REDDK, 0.0098)
    lay(smooth([(524, 600), (544, 520), (604, 446), (704, 400), (738, 425), (730, 480), (640, 495), (575, 550), (530, 660)], 2), GOLD, 0.0085)
    lay(smooth([(512, 706), (526, 600), (580, 524), (650, 480), (730, 474), (752, 448), (764, 412), (780, 450), (766, 508), (700, 538), (630, 550), (570, 600), (538, 660)], 2), None, 0.0165, sunk=0.014, tint=lambda V: ramp((V[:, 2] - 0.65) / 0.07, [(0, "#A08C66"), (0.6, "#C6B48C"), (1, "#D8CAA4")]))
    lay([(742, 424), (735, 370), (774, 326), (862, 290), (872, 324), (804, 354), (768, 390), (764, 424)], CREAM, 0.0078)
    lay([(540, 704), (616, 726), (712, 704), (780, 636), (790, 570)], GOLD, 0.0078, w=[20, 34, 38, 36, 22])
    lay([(606, 890), (622, 772), (704, 756), (784, 706), (812, 650)], CREAM, 0.0078, w=[24, 28, 28, 28, 18]); lay([(662, 1070), (680, 900), (712, 800), (790, 746), (822, 690)], CREAM, 0.0078, w=[36, 34, 32, 30, 18])
    lay([(738, 905), (732, 836), (752, 804), (800, 800), (812, 850), (776, 878), (762, 846)], GOLD, 0.0078, w=[10, 28, 26, 26, 24, 20, 14], m=16)
    # The socket the eye is set in, in every state
    lay(smooth([(528, 650), (580, 568), (660, 535), (764, 536), (764, 622), (700, 684), (596, 696)], 3), INK, 0.0088)


def add_head(b):
    b.add("skull", ell((0, -0.088, 0.672), (0.078, 0.076, 0.078)), MOSSDK, "head"); b.add("bridge", tube([(0, -0.126, 0.7), (0, -0.166, 0.665), (0, -0.194, 0.638)], [0.024, 0.031, 0.037], seg=20), "#6A6844", "head")
    b.add("muzzle", ell((0, -0.2, 0.625), (0.05, 0.042, 0.036), rot=(12, 0, 0)), SNOUT, "head"); b.add("poll", ell((0, -0.118, 0.728), (0.03, 0.044, 0.034)), MOSS2, "head"); b.add("jaw", ell((0, -0.178, 0.591), (0.042, 0.043, 0.023)), SNOUT2, "head"); b.add("neckf", tube([(0, -0.08, 0.575), (0, -0.15, 0.6)], [0.052, 0.038], seg=16), WOODDK, "head")
    b.paint(lambda P: smoothstep(0.652, 0.638, P[:, 2] - 0.35 * (P[:, 1] + 0.2)) * smoothstep(-0.15, -0.165, P[:, 1]), SNOUT, on=["bridge"])
    b.add("nostril", ell((0.023, -0.2375, 0.632), (0.0085, 0.006, 0.0125), rot=(0, 24, 0), sub=3), INK, "head", fuse=False, mirror=True, surface="skin")
    L = [(-0.043, -0.196, 0.6), (-0.024, -0.2255, 0.6035), (0, -0.2335, 0.605), (0.024, -0.2255, 0.6035), (0.043, -0.196, 0.6)]; b.add("lips", outward(tube(L, [0.003, 0.0052, 0.0055, 0.0052, 0.003], seg=8, per=4)), INK, "head", fuse=False, surface="skin")
    # The ears, broad leaves under the horns; the horns themselves, living wood
    d = unit(0.86, 0.1, -0.28); p = np.array([0.086, -0.06, 0.678]); n = unit(0.1, -0.75, 0.66); V, F = outward(tube([p, p + d * 0.04, p + d * 0.085, p + d * 0.118], [0.017, 0.027, 0.02, 0.002], seg=14, per=4)); V = V - np.outer((V - p) @ n * 0.68, n)
    b.add("ear", (V, F), None, "head", tint=ramp((V - p) @ d / 0.118, [(0, WOOD), (0.7, "#8A7060"), (1, "#6E5A40")]), fuse=False, mirror=True, surface="skin")
    e = p + d * 0.018 + n * 0.0065; V, F = outward(tube([e, e + d * 0.03, e + d * 0.07], [0.006, 0.013, 0.002], seg=10, per=4)); V = V - np.outer((V - e) @ n * 0.6, n); b.add("earin", (V, F), "#A87868", "head", fuse=False, mirror=True, surface="skin")
    HP = [(0.045, -0.035, 0.708), (0.105, -0.03, 0.722), (0.175, -0.018, 0.715), (0.245, -0.016, 0.7), (0.305, -0.026, 0.72), (0.345, -0.04, 0.782), (0.356, -0.052, 0.888)]
    return bough(b, "horn", HP, [0.034, 0.034, 0.031, 0.0295, 0.025, 0.015, 0.0015], "head", ribs=5, twist=0.9, deep=0.1, n=34, seg=16, tones=(WOODDK, "#6C5440", "#8A6E54"), mirror=True)


def sprouts(places, seed):
    """Little leaves (place, way, length) in one mesh, a crease down each."""
    rs = np.random.RandomState(seed); Vs, Fs, Cs, at = [], [], [], 0
    for p, w, l in places:
        p, w = np.array(p, float), unit(*w); f = unit(0.35, -0.8, 0.45); x = unit(*np.cross(w, f)); u = np.cross(x, w); u = u * np.sign(u @ f); h = l * 0.3
        V = np.array([p, p + w * l * 0.32 + x * h, p + w * l * 0.32 - x * h, p + w * l * 0.66 + x * h * 0.75, p + w * l * 0.66 - x * h * 0.75, p + w * l, p + w * l * 0.45 + u * l * 0.13, p + w * l * 0.45 - u * l * 0.1])
        F = [[0, 1, 6], [1, 3, 6], [3, 5, 6], [5, 4, 6], [4, 2, 6], [2, 0, 6], [1, 0, 7], [3, 1, 7], [5, 3, 7], [4, 5, 7], [2, 4, 7], [0, 2, 7]]; V, F = outward((V, F))
        c = srgb(VINES[2]) * rs.uniform(0.8, 1.25); Vs.append(V); Fs += [[q + at for q in f_] for f_ in F]; at += 8; Cs.append(np.stack([c * 0.7, c, c, c, c, c * 1.15, c * 0.85, c * 0.7]))
    return (np.vstack(Vs), Fs), np.clip(np.vstack(Cs), 0, 1)


def add_vines(b, horn):
    """A vine wound along each horn, two slack loops under it and three ends that hang, with leaves."""
    L, R, T, A, B = horn; at = lambda t, a, k=1.0: L[int(t * 33)] + (A[int(t * 33)] * math.cos(a) + B[int(t * 33)] * math.sin(a)) * (R[int(t * 33)] * k + 0.003)
    lines = [([at(t, 26 * t) for t in np.linspace(0.22, 0.86, 26)], [0.0052] * 26)]; low = lambda t: L[int(t * 33)] + np.array([0, -0.008, -R[int(t * 33)] * 1.02]); lv = []
    for t0, t1, sag in ((0.3, 0.52, 0.062), (0.54, 0.76, 0.05)):
        p, q = low(t0), low(t1); P = [p + (q - p) * k + np.array([0, -0.008 * math.sin(math.pi * k), -sag * 4 * k * (1 - k)]) for k in np.linspace(0, 1, 7)]; lines.append((P, [0.0048] * 7)); lv += [(P[2], (-0.4, -0.2, -1), 0.026), (P[3], (0.5, -0.2, -1), 0.028), (P[4], (0.7, -0.3, -0.6), 0.024)]
    for i, (t, D) in enumerate(((0.44, 0.085), (0.7, 0.15), (0.8, 0.105))):
        p = low(t); P = [p + np.array([0.007 * math.sin(2.6 * k + i), 0.004 * math.cos(3 * k), -D * k]) for k in np.linspace(0, 1, 6)]; lines.append((P, [0.005, 0.005, 0.0047, 0.0045, 0.004, 0.0025]))
        for k in range(1, 6):
            lv.append((P[k], ((1 if k % 2 else -1) * 0.8, -0.3, -0.75), 0.029)); lv.append((P[k], ((-1 if k % 2 else 1) * 0.7, -0.3, -0.9), 0.024))
    for t in (0.34, 0.5, 0.64, 0.84):
        lv += [(at(t, 1.6), (0.5, -0.2, 0.9), 0.03), (at(t, 1.6), (-0.5, -0.2, 0.9), 0.026)]
    ropes(b, "vine", lines, "head", VINES, seg=6, per=1, mirror=True); S, C = sprouts(lv, 3); b.add("vleaf", S, None, "head", tint=C, fuse=False, mirror=True, surface="leaf")


def add_feathers(b):
    """The ring of feathers: three broad ones on each shoulder, wine, green and wine, tipped with gold."""
    def tint(a, a2):
        def f(t, s):
            c = ramp(t, [(0, a2), (0.2, a), (0.62, a)]) * (1 - 0.2 * smoothstep(0.5, 1, np.sin(34 * t - 9 * np.abs(s))))[:, None]
            x = t + 0.05 * np.abs(s) * np.sin(5 * s); k = smoothstep(0.735, 0.75, x)[:, None]; j = (smoothstep(0.66, 0.672, x) * smoothstep(0.705, 0.693, x))[:, None]
            return (c * (1 - j) + srgb("#C9662E") * j) * (1 - k) + ramp(t, [(0.72, "#C98E30"), (1, "#DDB45A")]) * k
        return f
    W, G = tint("#7E1F3A", "#4E1426"), tint("#2C6B40", "#1C4629"); kw = dict(shaft="#C6A35E", thick=0.0155, surface="leaf", fine=0.026)
    wide = ((0, 0.12), (0.08, 0.4), (0.25, 0.84), (0.5, 1.0), (0.7, 0.92), (0.86, 0.55), (0.95, 0.22), (1, 0.03))
    for nm, o, d, L, w, c, u, v in (("topf", (0.076, 0.004, 0.628), (0.95, 0.12, -0.1), 0.232, 0.036, W, (0.42, 0.66), (0.3, 0.6)), ("midf", (0.076, -0.03, 0.608), (0.89, -0.16, -0.36), 0.232, 0.037, G, (0.36, 0.62), (0.46, 0.68)), ("lowf", (0.066, -0.062, 0.586), (0.7, -0.36, -0.62), 0.186, 0.034, W, (0.4, 0.64), (0.34, 0.58)), ("backf", (0.08, 0.05, 0.626), (0.86, 0.42, -0.26), 0.2, 0.034, G, (0.4, 0.62), (0.36, 0.6))):
        plume(b, nm, o, d, (0.3, 0.55, 0.78) if nm == "backf" else (0.34, -0.62, 0.7), L, w, c, (), up=u, dn=v, bow=0.12, wide=wide, **kw)
    # The twisted twig they are bound to, tied with cord
    P = [(0.034, -0.142, 0.578), (0.068, -0.108, 0.59), (0.096, -0.05, 0.616), (0.1, 0.02, 0.644), (0.07, 0.075, 0.668)]; bough(b, "twig", P, [0.009, 0.0115, 0.0125, 0.0115, 0.006], "body", ribs=3, twist=2.4, deep=0.16, n=22, seg=10, tones=(WOODDK, WOOD, WOOD2), mirror=True)
    L = spline(P, n=40)
    for i, h in enumerate((9, 16, 23)):
        d = unit(*(L[h + 1] - L[h])); b.add(f"tie{i}", outward(tube([L[h] - d * 0.005, L[h] + d * 0.005], [0.0155, 0.0155], seg=12, per=2)), "#B28A4E", "body", fuse=False, mirror=True, surface="cloth")


S_, E_, W_ = np.array([0.166, 0.004, 0.532]), np.array([0.248, 0.018, 0.416]), np.array([0.252, -0.052, 0.302])


def add_arms(b):
    a = "arm{s}"; m = dict(mirror=True)
    b.add("root", ell((0.13, 0.006, 0.53), (0.058, 0.058, 0.06)), WOOD, a, **m); b.add("delt", ell(S_ + (0.012, 0, 0.0), (0.066, 0.068, 0.07)), WOOD, a, **m)
    b.add("upper", tube([S_, S_ * 0.5 + E_ * 0.5 + (0.006, 0, 0.0), E_], [0.064, 0.06, 0.05], seg=20), WOOD, a, **m); b.add("biceps", ell((0.212, -0.024, 0.462), (0.048, 0.044, 0.06), rot=(0, 26, 0)), WOOD2, a, **m)
    b.add("fore", tube([E_, E_ * 0.5 + W_ * 0.5 + (0.004, 0, 0), W_, W_ + (0, -0.006, -0.03)], [0.05, 0.057, 0.045, 0.04], seg=20), WOOD, a, **m)
    b.paint(lambda P: smoothstep(0.56, 0.575, P[:, 2] + 0.008 * np.sin(120 * P[:, 1])), MOSS, on=["delt", "root"]); b.paint(lambda P: inside(np.abs(P[:, 2] - 0.428 - 0.3 * (P[:, 1])) - 0.014 - 0.007 * np.sin(150 * P[:, 1] + 90 * P[:, 0]), 0.004) * smoothstep(0.03, 0.0, P[:, 1]), MOSS, on=["upper", "fore", "biceps"])
    hand(b, W_ + (0, -0.008, -0.026), (-0.12, -0.22, -1), 0.044, WOOD, face=(-0.8, 0.55, 0), curl=0.62)
    # Roots wound down the forearm, their upper ends broken off as horns of wood; a green vine round the wrist
    X, Y = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]); ax = lambda t, w, r: E_ + (W_ - E_) * t + (X * math.cos(w) + Y * math.sin(w)) * r
    bough(b, "rootA", [(0.312, 0.018, 0.5), (0.31, 0.012, 0.455)] + [ax(t, w, r) for t, w, r in ((0.08, 0.1, 0.054), (0.32, -0.6, 0.056), (0.56, -1.4, 0.056), (0.8, -2.2, 0.05), (1.02, -3.0, 0.044))], [0.003, 0.021, 0.031, 0.032, 0.029, 0.023, 0.013], a, ribs=3, twist=1.0, deep=0.12, n=26, seg=13, tones=(WOODDK, WOOD, WOOD2), **m)
    bough(b, "rootB", [(0.292, 0.076, 0.455), (0.286, 0.066, 0.42)] + [ax(t, w, r) for t, w, r in ((0.2, 1.0, 0.052), (0.45, 0.2, 0.056), (0.7, -0.6, 0.054), (0.95, -1.3, 0.046))], [0.003, 0.016, 0.026, 0.028, 0.025, 0.013], a, ribs=3, twist=1.0, deep=0.12, n=22, seg=12, tones=("#443426", "#6E5642", WOOD2), phase=1.0, **m)
    bough(b, "rootC", [ax(t, w, r) for t, w, r in ((0.02, -1.6, 0.05), (0.3, -2.4, 0.055), (0.62, -3.3, 0.054), (0.9, -4.2, 0.047), (1.05, -4.8, 0.042))], [0.012, 0.0225, 0.0235, 0.02, 0.01], a, ribs=3, twist=1.0, deep=0.12, n=20, seg=12, tones=(WOODDK, "#86694F", "#A08664"), phase=2.0, **m)
    v = [ax(t, w, r) for t, w, r in zip(np.linspace(0.62, 1.16, 15), np.linspace(-0.4, -9.4, 15), np.linspace(0.07, 0.047, 15))]; ropes(b, "wrist", [(v, [0.0065] * 14 + [0.003])], a, (VINES[0],), seg=7, per=2, mirror=True)
    S, C = sprouts([((0.312, 0.018, 0.5), (0.5, -0.1, 0.9), 0.034), ((0.312, 0.018, 0.5), (-0.6, -0.1, 0.8), 0.03), (v[3], (0.9, -0.3, 0.5), 0.034), (v[3], (0.7, -0.4, -0.4), 0.03), (v[8], (0.9, -0.3, 0.3), 0.032), ((0.292, 0.076, 0.455), (0.6, 0.6, 0.6), 0.03)], 5); b.add("aleaf", S, None, a, tint=C, fuse=False, mirror=True, surface="leaf")


def bulunui(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_trunk(b); add_legs(b)
    tree = b.skin(0.0075, 4); add_plates(b, tree)
    horn = add_head(b); add_mask(b); add_vines(b, horn)
    # The moss: leaves of it over the mantle, the shoulders and the hips
    tones = (MOSSDK, MOSS, MOSS2)
    foliage(b, "moss", tree, lambda p, m: p[2] > 0.545 and p[1] > -0.02 and not (abs(p[0]) > 0.17), "body", 4, size=0.029, gap=0.0125, tries=4200, tones=tones, lift=0.5, most=460)
    foliage(b, "mossd", tree, lambda p, m: 0.4 < p[2] <= 0.545 and p[1] > 0.03 and abs(p[0]) < 0.03 + 0.4 * max(p[2] - 0.5, 0), "body", 5, size=0.028, gap=0.013, tries=2600, tones=tones, lift=0.45)
    foliage(b, "mossh", tree, lambda p, m: 0.292 < p[2] < 0.36 and abs(p[0]) > 0.075 and p[1] > -0.045, "body", 6, size=0.031, gap=0.0125, tries=3000, tones=tones, lift=0.6)
    foliage(b, "mosst", tree, lambda p, m: 0.555 < p[2] < 0.63 and p[1] < -0.05 and abs(p[0]) < 0.09, "body", 7, size=0.027, gap=0.0135, tries=2600, tones=tones, lift=0.4)
    add_feathers(b)
    b.build(voxel=0.0075, smooth=4, band=0.005, wband=0.045)

    # The eyes: pale and lit in the mask's dark sockets, cut by its cream brows
    EY = np.array([654, 614.0]); O = [(-84, 24), (-52, -20), (0, -42), (54, -46), (74, -26), (62, 14), (24, 38), (-36, 42)]
    def lay(state):
        def put(nm, P, h, col, glow):
            b.add(nm, cutout(mask_at, mask_px([tuple(EY + q) for q in np.array(P, float)]), h, 0.005, 0.012), col, "head", fuse=False, mirror=True, glow=glow, surface="skin")
        if state in ("Open", "Fierce"):
            P = smooth(O, 3)
            if state == "Fierce":
                P = [(x, -y) for x, y in clip([(x, -y) for x, y in P], 6, 0.42)]
            put("eye", P, 0.0125, "#F2F4A8", "#F2F4A8")
            return
        for i, L in enumerate({"Shut": [[(-92, 0), (-40, 26), (20, 30), (84, 2)]], "Smile": [[(-92, 30), (-40, -8), (20, -14), (84, 22)]], "Squeeze": [[(84, -40), (0, -14), (-84, 8)], [(84, 48), (0, 26), (-84, 8)]]}[state]):
            put(f"lid{i}", brush(L, 25, 13), 0.0115 + 0.0005 * i, "#EBD9A0", "#EBD9A0")
    k.eye_states(lay)
    add_arms(b); ob = b.build(voxel=0.0075, smooth=4, band=0.005, wband=0.05, name="arms"); ease(ob, {"arm": 0.5})
    k.export(out)


if __name__ == "__main__":
    bulunui(*args())
