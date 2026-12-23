# Nocturmoth (No. 2414 of our own, grown from Mothim) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nocturmoth.py -- <the export's Nocturmoth.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2414-Nocturmoth.jpg): Mothim grown into a great silk moth of the
# night: a heart of deep fur, cream before and burnt orange below, a small face with round golden eyes, two tall
# feathers of antennae, broad wings of rust and dark brown with a pale gold eye on each that shines, the hind pair
# running out into tails, a fat ringed belly and three pairs of short furred legs.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, spread, eye_look, outward, sibling, args

g = sibling("glacirune"); Bird, ramp, steady = g.Bird, g.ramp, g.steady
cutout = sibling("totemsight").cutout
Fur = sibling("dambarel").Fur
ease_wings = sibling("ocellwing").ease_wings

DARK, RUST, ORANGE, LINE = "#40231A", "#8E4420", "#BD672B", "#EBCB84"
GOLD, GLOW = "#F6D988", "#FFF3B8"
CREAM, FUR, EMBER = "#F0DCB0", "#DB8A40", "#A84A1C"
BELLY, LEG, CLAW, INK = "#875231", "#B47C4E", "#38211A", "#1C1008"
S, Z0, OX = 0.00096, 0.094, 482.0                          # the drawing's pixels to the model: a pixel, its foot, the wing's root
EX, UP = unit(0.968, 0.25, 0), np.array([0, 0, 1.0]); N = np.cross(EX, UP)            # the wing's plane; N looks ahead
ROOT = np.array([0.045, 0.045, 0.0])


def wing(face, off):
    """A wing's face (1 before, -1 behind) in the drawing's own pixels, swept back a little toward its tip."""
    def at(u, v, l):
        d = np.maximum(OX - np.asarray(u, float), -60) * S * 0.975; z = Z0 + (918 - np.asarray(v, float)) * S
        return ROOT + np.outer(d, EX) + np.outer(z, UP) + np.outer(face * np.asarray(l, float) + off - 0.22 * d * np.abs(d), N)
    return at


FORE = [(500, 408), (400, 320), (300, 240), (200, 177), (130, 146), (75, 137), (43, 152), (35, 195), (46, 250), (74, 310), (103, 370), (119, 430), (138, 490), (165, 535), (205, 560), (260, 560), (320, 538), (400, 517), (500, 500)]
FORE_IN = [(490, 420), (395, 332), (296, 253), (196, 190), (128, 160), (82, 151), (57, 164), (50, 197), (60, 246), (88, 305), (117, 365), (133, 426), (152, 484), (176, 525), (209, 547), (258, 547), (316, 526), (398, 505), (490, 488)]
FORE_BAND = [(150, 172), (112, 170), (84, 192), (84, 232), (108, 262), (110, 300), (134, 330), (136, 372), (158, 402), (160, 446), (188, 478), (196, 514), (232, 530), (258, 546), (330, 522), (288, 490), (250, 440), (228, 370), (206, 312), (184, 262), (180, 226), (204, 192)]
FORE_LINE = [(212, 190), (184, 212), (178, 250), (196, 298), (214, 344), (228, 396), (246, 446), (282, 494), (328, 526)]
FORE_EYE = ([(202, 294), (258, 291), (314, 308), (344, 350), (358, 412), (300, 403), (252, 378), (224, 336)], [(228, 309), (268, 305), (312, 324), (334, 358), (338, 398), (292, 391), (250, 366)], (291, 352, 33, 27))
HIND = [(500, 500), (400, 515), (320, 531), (250, 560), (200, 600), (172, 640), (172, 700), (194, 758), (226, 790), (240, 822), (214, 860), (196, 890), (206, 916), (236, 915), (256, 889), (266, 853), (292, 834), (340, 834), (380, 800), (410, 740), (432, 680), (455, 620), (500, 570)]
HIND_IN = [(490, 514), (402, 529), (326, 544), (258, 572), (212, 609), (187, 645), (187, 697), (207, 750), (238, 781), (255, 822), (270, 836), (288, 820), (334, 819), (368, 790), (396, 734), (418, 675), (442, 612), (490, 556)]
HIND_BAND = [(262, 576), (218, 612), (196, 648), (206, 672), (202, 704), (222, 722), (226, 752), (250, 764), (262, 792), (288, 798), (310, 814), (340, 806), (368, 782), (384, 742), (362, 752), (340, 766), (316, 754), (292, 752), (274, 732), (252, 720), (246, 694), (232, 676), (238, 646), (252, 612), (288, 584)]
HIND_EYE = ([(272, 700), (288, 642), (310, 602), (350, 586), (388, 596), (390, 636), (366, 674), (326, 690)], [(292, 682), (304, 640), (324, 611), (354, 599), (376, 608), (374, 638), (352, 664), (322, 675)], (342, 634, 26, 29))
HIND_TAIL = [(252, 848), (228, 872), (210, 892), (214, 906), (232, 904), (244, 884), (256, 862)]
VEINS = {"fore": [[(470, 424), (330, 300), (215, 215)], [(465, 440), (400, 380), (352, 352)], [(460, 460), (420, 445), (356, 410)], [(460, 475), (380, 470), (252, 440)], [(466, 488), (400, 494), (300, 506)]],
         "hind": [[(470, 532), (430, 545), (388, 594)], [(470, 540), (440, 620), (390, 700)], [(462, 534), (380, 540), (270, 592)], [(330, 690), (318, 720), (316, 752)], [(290, 690), (270, 706), (254, 716)]]}


def strip(L, w, n=24):
    P = spline([(*p, 0) for p in L], n=n)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); M = np.stack([-T[:, 1], T[:, 0]], 1)
    w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)[:, None]
    return np.vstack([P + M * w, (P - M * w)[::-1]])


def add_wings(b):
    smooth = lambda O, per=2: spline([(*p, 0) for p in O], per=per, closed=True)[:, :2]
    st = dict(fuse=False, mirror=True, surface="leaf")
    for nm, off, O, inner, band, line, eye, tail in (("fore", 0.008, FORE, FORE_IN, FORE_BAND, FORE_LINE, FORE_EYE, None), ("hind", -0.006, HIND, HIND_IN, HIND_BAND, None, HIND_EYE, HIND_TAIL)):
        b.k.add(nm, outward(cutout(wing(1, off), smooth(O), 0.006, 0.012, 42.0)), DARK, "wing{s}", **st)
        for f in (1, -1):
            at = wing(f, off); t = f"{nm}{'a' if f > 0 else 'b'}"
            # rust, darker to the root and along the leading edge
            V, F = cutout(at, smooth(inner), 0.0078, 0.006, 44.0); d = OX - (OX - (V - ROOT) @ EX / S); d = OX - (V - ROOT) @ EX / S
            q = np.clip((d - 60) / 400, 0, 1); C = ramp(q, [(0, "#C8702E"), (0.3, "#B55F29"), (0.62, "#AE5A28"), (0.85, RUST), (1, "#5E2E1A")] if nm == "fore" else [(0, "#C06A2C"), (0.7, "#BC662C"), (1, "#6E381D")])
            b.add(t + "field", (V, F), None, "wing{s}", tint=C, **st)
            b.k.add(t + "band", cutout(at, smooth(band, 2), 0.0092, 0.006, 42.0), DARK, "wing{s}", **st)
            if line:
                b.k.add(t + "line", cutout(at, strip(line, [2.0, 6.5, 7.5, 6.5, 3.0]), 0.0106, 0.006, 42.0), LINE, "wing{s}", **st)
            if tail:
                b.k.add(t + "tail", cutout(at, smooth(tail), 0.0078, 0.005, 42.0), ORANGE, "wing{s}", **st)
            for i, L in enumerate(VEINS[nm]):
                b.k.add(f"{t}vein{i}", cutout(at, strip(L, [3.4, 2.6, 1.4], 9), 0.0088, 0.004, 90.0), "#6A3219", "wing{s}", **st)
            ring, pale, (cx, cy, rx, ry) = eye
            b.k.add(t + "ring", cutout(at, smooth(ring), 0.0104, 0.006, 42.0), DARK, "wing{s}", **st)
            b.k.add(t + "pale", cutout(at, smooth(pale), 0.0118, 0.006, 42.0), GOLD, "wing{s}", glow=GOLD, **st)
            b.k.add(t + "core", cutout(at, [(cx + rx * math.cos(h), cy + ry * math.sin(h)) for h in np.linspace(0, 2 * math.pi, 22, endpoint=False)], 0.0132, 0.006, 42.0), GLOW, "wing{s}", glow=GLOW, **st)


HC, HR = np.array([0, -0.096, 0.542]), np.array([0.076, 0.056, 0.055])
TC, TR = np.array([0, -0.01, 0.468]), np.array([0.129, 0.104, 0.122])


def add_body(b):
    k = b.k
    heart = lambda V: V * np.stack([1 + 0.18 * V[:, 2] - 0.18 * np.clip(-V[:, 2], 0, 1) ** 2, np.ones(len(V)), np.ones(len(V))], 1)
    k.add("thorax", ell(TC, TR, deform=heart), FUR, "body")
    k.add("waist", ell((0, 0.004, 0.382), (0.062, 0.06, 0.055)), "#4E2C1C", "body")
    k.add("head", ell(HC, HR), "#BC7434", "head")
    k.add("nose", tube([(0, -0.14, 0.542), (0, -0.158, 0.52), (0, -0.16, 0.497)], [0.023, 0.018, 0.007]), "#70442A", "head")
    # the belly, fat and ringed, its end a blunt point
    L = spline([(0, 0.004, 0.4), (0, 0.03, 0.33), (0, 0.042, 0.25), (0, 0.03, 0.17), (0, 0.022, 0.148)], n=66); t = np.linspace(0, 1, 66); w = np.abs(np.sin(t * math.pi * 6.0))
    r = np.interp(t, [0, 0.15, 0.4, 0.65, 0.85, 1], [0.05, 0.074, 0.086, 0.076, 0.053, 0.026]) * (0.93 + 0.07 * w ** 0.4)
    V, F = tube(L, r, seg=24, per=1); n = (len(V) - 2) // 24; q = np.concatenate([np.repeat(np.clip((np.arange(n) - 2) / 65, 0, 1), 24), [0, 1]])
    side = smoothstep(0.02, 0.07, V[:, 1])[:, None]
    C = (srgb("#96613E") * (1 - side) + srgb("#7D4526") * side) * (0.5 + 0.5 * np.abs(np.sin(q * math.pi * 6.0)) ** 0.35)[:, None]
    b.add("belly", outward((V, F)), None, "body", tint=C, fuse=False, surface="fur")


def coat(q):
    """The colours of a tuft from its root to its tip, by the root's place alone: cream round the face, then orange, burnt
    orange at the heart's foot; plain orange over the back."""
    q = np.array(q); far = float(np.linalg.norm((q - HC) * (1.0, 0.85, 1.0))); foot = float(smoothstep(0.47, 0.375, q[2]))
    def at(d):
        c = ramp([d], [(0.085, "#F3E2B8"), (0.112, "#EFCF98"), (0.14, "#DF9248"), (0.17, "#D57F38")])[0]
        return c * (1 - 0.85 * foot) + srgb("#BE5A22") * 0.85 * foot
    hx = lambda c: "#%02X%02X%02X" % tuple(int(round(255 * (1.055 * x ** (1 / 2.4) - 0.055 if x > 0.0031308 else 12.92 * x))) for x in np.clip(c, 0, 1))
    return [(0, hx(at(far) * 0.92)), (0.45, hx(at(far + 0.008))), (1, hx(at(far + 0.03)))]


def add_ruff(b, tree):
    fur = Fur(b, tree); rng = np.random.RandomState(9)
    for j, (e, n, L, w) in enumerate(((-68, 7, 0.07, 0.046), (-50, 13, 0.075, 0.048), (-32, 17, 0.082, 0.05), (-10, 21, 0.084, 0.052), (12, 21, 0.08, 0.052), (34, 17, 0.076, 0.052), (56, 11, 0.07, 0.05), (76, 5, 0.06, 0.05))):
        for i in range(n):
            a, h = 2 * math.pi * (i + 0.5 * (j % 2)) / n + rng.uniform(-0.05, 0.05), math.radians(e + rng.uniform(-3, 3))
            d = np.array([math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h)]); q = tree.ray_cast(Vector(TC + d * 0.4), Vector(-d))[0]
            if np.linalg.norm((np.array(q) - HC) / (HR * 1.06)) < 1.0 or (q[1] < -0.035 and math.hypot(q[0], q[2] - HC[2]) < 0.1):       # not over the face, nor where the mane is
                continue
            lower = 1.0 if e < -20 and abs(d[0]) < 0.3 and d[1] < 0 else 0.0
            out_ = np.array([d[0], d[1], 0]) * 0.55 if e > 40 else np.array([-d[0] * 0.25, 0, 0]) if e < 0 else np.array([d[0], d[1], 0]) * 0.3
            fur.tuft("ruff", q, out_ + (0, 0, -1.0), L * rng.uniform(0.9, 1.15) * (1 + 0.3 * lower), w * rng.uniform(0.9, 1.1), coat(q), "body", flick=0.013, bend=rng.uniform(-0.4, 0.4), sink=0.012, n=7)


    for j, (r, n, L, w) in enumerate(((0.1, 21, 0.062, 0.044), (0.082, 19, 0.06, 0.044), (0.064, 15, 0.056, 0.042))):        # the cream mane that springs from the edge of its face, outermost first
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n + rng.uniform(-0.05, 0.05); d = np.array([math.sin(a), 0, math.cos(a)])
            lower = float(smoothstep(0.1, -0.5, d[2])); r_ = r * (1 - 0.13 * lower)
            q = tree.ray_cast(Vector(HC + d * r_ * np.array([1.12, 0, 0.95]) + (0, -0.4, 0)), Vector((0, 1, 0)))[0]
            if q is None:
                continue
            fur.tuft("mane", q, (d[0], 0.5, d[2] - 0.35), L * rng.uniform(0.9, 1.2) * (1 - 0.2 * lower), w * rng.uniform(0.9, 1.1), coat(q), "body", flick=0.015, bend=rng.uniform(-0.3, 0.3), sink=0.01, n=7)


def add_antennae(b):
    line = [(618, 412), (612, 352), (580, 285), (530, 215), (484, 145), (457, 82)]
    P = spline([(*p, 0) for p in line], n=61)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); M = np.stack([-T[:, 1], T[:, 0]], 1); t = np.linspace(0, 1, 61)
    wide = np.interp(t, [0, 0.1, 0.3, 0.55, 0.8, 1], [6, 38, 62, 60, 40, 5])
    def at(u, v, l):
        x = 0.024 + (618 - np.asarray(u, float)) * S * 0.92; z = Z0 + 0.004 + (918 - np.asarray(v, float)) * S; h = z - 0.58
        return np.stack([x, -0.098 + 0.18 * h - 0.55 * h * h + 0.1 * (x - 0.024), z], -1) + np.outer(np.asarray(l, float), unit(0.12, -0.98, 0.16))
    O = {1: [], -1: []}; teeth = 18
    for s in (1, -1):
        for i in range(teeth):
            a = 4 + int(i * 52 / teeth); c = min(a + 5, 60)                                        # a barb: out and up to its point, back to the web
            O[s] += [tuple(P[a] + s * M[a] * wide[a] * 0.58), tuple(P[c] + s * M[c] * wide[c]), tuple(P[min(a + 3, 60)] + s * M[min(a + 3, 60)] * wide[min(a + 3, 60)] * 0.62)]
    out_ = [tuple(P[2] + M[2] * 5)] + O[1] + [tuple(P[60])] + O[-1][::-1] + [tuple(P[2] - M[2] * 5)]
    V, F = cutout(at, out_, 0.0055, 0.011, 40.0)
    px = np.stack([618 - (V[:, 0] - 0.024) / (S * 0.92), 918 - (V[:, 2] - Z0 - 0.004) / S], 1); i = ((px[:, None] - P[None]) ** 2).sum(2).argmin(1); o = np.abs(((px - P[i]) * M[i]).sum(1)) / np.maximum(wide[i], 6)
    b.add("plume", (V, F), None, "ear{s}", tint=ramp(np.clip(o, 0, 1), [(0, "#4A2415"), (0.4, "#7A3D1D"), (0.72, "#B4602F"), (1, "#D58546")]), fuse=False, mirror=True, surface="leaf")
    b.k.add("rib", outward(tube(at(P[::6, 0], P[::6, 1], np.full(11, 0.0)), np.interp(np.linspace(0, 1, 11), [0, 0.3, 1], [0.0125, 0.0098, 0.003]), seg=8, per=2)), "#3A1C12", "ear{s}", fuse=False, mirror=True, surface="leaf")


def add_legs(b):
    for i, P in enumerate(([(0.045, -0.055, 0.375), (0.092, -0.088, 0.366), (0.094, -0.118, 0.336), (0.083, -0.126, 0.312)], [(0.05, -0.04, 0.35), (0.106, -0.062, 0.332), (0.11, -0.092, 0.294), (0.098, -0.1, 0.266)], [(0.045, -0.02, 0.325), (0.098, -0.036, 0.297), (0.106, -0.062, 0.254), (0.097, -0.07, 0.228)])):
        L = spline(P, n=25); t = np.linspace(0, 1, 25); r = np.interp(t, [0, 0.3, 0.6, 0.85, 1], [0.015, 0.0205, 0.019, 0.017, 0.0095]) * (0.88 + 0.17 * np.abs(np.sin(t * math.pi * 3)) ** 0.5)
        V, F = tube(L, r, seg=9, per=1); m = (len(V) - 2) // 9; q = np.concatenate([np.repeat(np.clip((np.arange(m) - 2) / 24, 0, 1), 9), [0, 1]])
        b.add(f"leg{i}", outward((V, F)), None, "leg{s}", tint=ramp(q, [(0, "#8E5B38"), (0.3, LEG), (0.8, "#C08A5C"), (1, "#8A5A3A")]) * (0.72 + 0.28 * np.abs(np.sin(q * math.pi * 3)) ** 0.5)[:, None], fuse=False, mirror=True, surface="fur")
        e = np.array(P[-1]); b.k.add(f"claw{i}", outward(tube([e + (0.002, 0.004, 0.01), e + (-0.004, -0.006, -0.014), e + (-0.004, 0.0, -0.032)], [0.0105, 0.0085, 0.0018], seg=7, per=3)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def nocturmoth(src, dest):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    k.paint(lambda P: smoothstep(0.5, 0.42, P[:, 2]) * 0.8, EMBER, on=["thorax"])
    k.paint(lambda P: smoothstep(-0.03, -0.07, P[:, 1]) * smoothstep(0.47, 0.5, P[:, 2]), CREAM, on=["thorax"])
    k.paint(lambda P: smoothstep(0.516, 0.5, P[:, 2]), CREAM, on=["head"])
    tree = b.skin(0.0056, 3)
    add_ruff(b, tree); add_antennae(b); add_legs(b); add_wings(b)
    b.build(voxel=0.0056, smooth=3, band=0.007); ease_wings(k, 0.6)
    d = unit(0.6, -0.79, 0.08); places = []
    for s in (1, -1):
        n = d * (s, 1, 1); p = HC + np.array([0.0465 * s, -0.045, 0.004]); places.append((steady(k, p, n, reach=0.002), n))
    def look(u, v):
        r = np.hypot(u, v); t = np.clip(0.42 - 0.75 * v, 0, 1)[:, None]; c = srgb("#2A1705") * (1 - t) + srgb("#B9831C") * t
        c[np.hypot(u, v - 0.12) < 0.5] = srgb("#1E1006"); c[r > 0.85] = srgb("#E9B44A")
        c[np.hypot((u + 0.22) / 0.27, (v - 0.38) / 0.24) < 1] = (1, 1, 1); c[np.hypot(u - 0.3, v + 0.38) < 0.12] = srgb("#FFE9A8")
        return c
    def lay(state):
        f = eye_look(state, look, srgb("#B06A30"), srgb(INK), line=0.15)
        for s, (p, n) in zip((1, -1), places):
            if state == "Open":
                k.decal(p, n, (0.0375, 0.0435), INK, eps=0.002, rings=7, segs=64)
            k.decal(p, n, (0.0345, 0.0405), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.0034, rings=34, segs=96)
    k.eye_states(lay)
    k.export(dest)


if __name__ == "__main__":
    nocturmoth(*args())
