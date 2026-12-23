# Helioptera (No. 2637 of our own, grown from Volcarona) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/helioptera.py -- <the export's Helioptera.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2637-Helioptera.jpg), in whose own pixels the wings are written, and
# its three-view sheet: Volcarona grown into a moth of the sun. Eight wings stand round it like rays, each lit from its
# root, yellow through orange to red, with a bright net of veins from the eye in its middle; a corona of white fur; a red
# head with great blue eyes and two feathers of flame for antennae; a banded crimson abdomen and six dark legs that hang.
# `feather` (an antenna with a toothed edge) and the way of add_wings (WINGS' rows) are worth copying.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

cb = sibling("cobaltarch")
Bird, ramp, states, cutout, lick, so, Fur = cb.Bird, cb.ramp, cb.states, cb.cutout, cb.lick, cb.so, cb.Fur
vane = sibling("glacirune").vane
tinted = sibling("raitenko").tinted
ease_wings = sibling("ocellwing").ease_wings

WHITE, SHADE, DEEP = "#EEF1F6", "#BDB7CC", "#9D95B2"
HEAD, HEADL, BODY, BODYL, BODYD, LEG = "#98281F", "#B94A34", "#8C1F22", "#B8393A", "#4E1115", "#3B2D2F"
RIM, SPOT, VEIN, JAW, INK = "#86201E", "#CF2413", "#FFE365", "#C96B34", "#0E1C44"
Q = 0.683 / 814
GLOW = (1.0, 0.42, 0.08)

# --- the wings: each an outline in the drawing's pixels (its left side; 510 is the middle), how much of it is the leading edge, the
# eye and its heart, the loop of vein round that, the vein's hub, where its rays end, blotches, how far it stands before the next
WINGS = [
    ("wa", [(500, 440), (440, 374), (390, 300), (345, 240), (290, 185), (230, 145), (170, 122), (132, 114), (125, 130), (128, 165), (145, 205), (175, 250), (186, 290), (205, 330), (240, 370), (285, 396), (340, 410), (395, 428), (440, 450), (490, 470)], 8,
     [(273, 262), (290, 258), (330, 283), (370, 328), (397, 386), (385, 391), (345, 367), (305, 327), (280, 292)], [(312, 288), (345, 313), (376, 370), (350, 356), (322, 325)],
     [(445, 405), (370, 368), (310, 318), (278, 275), (282, 248), (305, 240), (345, 262), (390, 305), (425, 355), (448, 395)], (284, 250), [(140, 163), (225, 158), (165, 205), (186, 262), (196, 292), (216, 338), (258, 374), (312, 395)], [(236, 248, 24, 13), (212, 300, 12, 20), (196, 186, 14, 22), (262, 345, 22, 9)], 0.0),
    ("wb", [(500, 470), (440, 452), (400, 438), (340, 415), (260, 397), (180, 390), (100, 388), (45, 394), (32, 404), (50, 430), (85, 470), (130, 500), (165, 530), (200, 553), (250, 563), (310, 559), (360, 542), (420, 522), (490, 510)], 8,
     [(224, 441), (246, 429), (290, 431), (330, 444), (358, 462), (330, 471), (280, 469), (240, 459)], [(255, 445), (295, 443), (337, 458), (300, 463), (265, 457)],
     [(430, 470), (350, 438), (290, 420), (235, 420), (210, 440), (225, 468), (280, 482), (350, 481), (430, 474)], (211, 441), [(62, 415), (110, 402), (92, 455), (130, 488), (170, 524), (215, 548), (272, 554), (332, 545)], [(130, 448, 24, 9), (192, 502, 24, 8), (104, 424, 26, 7), (262, 526, 18, 7)], 0.012),
    ("wc", [(490, 490), (420, 520), (380, 535), (310, 565), (240, 610), (170, 665), (125, 705), (105, 734), (125, 741), (170, 736), (220, 715), (280, 713), (330, 695), (370, 660), (410, 620), (450, 575), (500, 540)], 8,
     [(263, 611), (285, 595), (320, 577), (368, 571), (350, 591), (310, 608), (280, 617)], [(290, 604), (330, 585), (348, 580), (315, 600)],
     [(450, 552), (360, 560), (300, 578), (253, 606), (258, 624), (310, 618), (370, 599), (450, 558)], (254, 617), [(125, 726), (165, 728), (175, 668), (203, 712), (246, 706), (292, 701), (332, 681), (368, 650)], [(200, 684, 26, 8), (258, 678, 22, 9), (308, 664, 16, 9), (160, 708, 16, 6)], 0.004),
    ("wd", [(470, 560), (395, 630), (365, 665), (330, 725), (305, 775), (289, 826), (294, 851), (315, 846), (345, 820), (380, 800), (400, 770), (420, 740), (442, 690), (480, 620)], 6,
     [(346, 731), (355, 707), (375, 688), (396, 679), (386, 706), (366, 726), (353, 736)], [(360, 717), (383, 690), (371, 714)],
     [(460, 640), (404, 668), (362, 694), (338, 730), (344, 746), (374, 730), (408, 698), (462, 650)], (340, 742), [(299, 836), (320, 836), (344, 814), (374, 796)], [(312, 800, 6, 18), (346, 786, 8, 16), (394, 734, 7, 14)], 0.016)]
EX, N = unit(0.994, 0.11, 0), unit(0.11, -0.994, 0)                     # the plane they stand in: nearly straight to the sides


def wing_at(off):
    """The middle plane of a wing in the drawing's pixels, bent back a little toward its tip."""
    def at(u, v, l):
        d = (510 - np.asarray(u, float)) * Q * 0.94; z = 0.083 + (918 - np.asarray(v, float)) * Q
        return np.array([0, 0.062, 0]) + np.outer(d, EX) + np.outer(z, (0, 0, 1.0)) + np.outer(np.asarray(l, float) - off - 0.16 * d * np.abs(d), N)
    return at


def add_wings(b):
    st = dict(fuse=False, mirror=True, surface="leaf"); smooth = lambda O, n=3: [tuple(p) for p in spline([(*q, 0) for q in O], per=n, closed=True)[:, :2]]
    for nm, O, lead, spot, heart, loop, hub, rays, blots, off in WINGS:
        at = wing_at(off); c = np.array([500.0, 480.0]); far = max(np.linalg.norm(np.array(p) - c) for p in O)
        def lay(name, P, l, colour, fine=60.0, glow=GLOW):
            V, F = cutout(at, P, l, 2 * l, fine); kw = dict(st, glow=glow) if glow else st
            if callable(colour):
                u, v = 510 - (V - (0, 0.062, 0)) @ EX / Q / 0.94, 918 - (V[:, 2] - 0.083) / Q; b.add(nm + name, (V, F), None, "wing{s}", tint=colour(np.hypot(u - c[0], v - c[1]) / far), **kw)
            else:
                b.add(nm + name, (V, F), colour, "wing{s}", **kw)
        line = spline([(*p, 0) for p in O[:lead]], per=4)[:, :2]
        lay("", smooth(O), 0.0042, lambda r: ramp(r, [(0, "#FFC43C"), (0.45, "#FBA028"), (0.66, "#F26A18"), (0.85, "#E0420F"), (1, "#CC2F0C")]), 34.0)
        for i, (x, y, w, h) in enumerate(blots):
            lay(f"blot{i}", so.oval(w, h, (x, y), n=12, p=1.7), 0.0054, "#D0340F")
        lay("spot", smooth(spot), 0.0062, SPOT); lay("heart", smooth(heart), 0.0072, "#F98D22")
        T = np.gradient(line, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); M = np.stack([T[:, 1], -T[:, 0]], 1); M *= np.sign(((np.mean(O, 0) - line.mean(0)) @ M.T).sum()); w = np.interp(np.linspace(0, 1, len(line)), [0, 0.3, 0.8, 1], [15, 14, 9, 2])[:, None]
        lay("rim", [tuple(p) for p in line - M * 3] + [tuple(p) for p in (line + M * w)[::-1]], 0.0088, RIM, 60.0, None)
        lay("loop", so.stroke(loop, 5.4), 0.008, VEIN, 40.0)
        L = spline([(*p, 0) for p in loop], per=6)[:, :2]; hub = np.array(hub, float)
        for i, q in enumerate(rays):                                                        # each ray leaves the loop where it is nearest, or the hub
            q = np.array(q, float); d = np.linalg.norm(L - q, axis=1); p = L[d.argmin()] if d.min() < np.linalg.norm(hub - q) * 0.86 else hub; m = (p + q) / 2 + np.array([-(q - p)[1], (q - p)[0]]) * (0.09 if i % 2 else -0.06)
            lay(f"ray{i}", so.stroke([tuple(p), tuple(m), tuple(q)], 4.6), 0.0078, VEIN, 60.0)


# --- the body ------------------------------------------------------------------------------------------------------------
F0, FR = np.array([0, 0.0, 0.448]), np.array([0.122, 0.096, 0.132])
H, HR = np.array([0, -0.098, 0.492]), np.array([0.066, 0.052, 0.068])


def add_body(b):
    b.add("fur", ell(F0, FR), WHITE, "body"); b.add("bib", ell(F0 + (0, -0.034, -0.078), (0.086, 0.07, 0.092)), WHITE, "body")
    b.add("head", ell(H, HR), HEAD, "head"); b.add("snout", ell(H + (0, -0.04, -0.05), (0.026, 0.026, 0.024)), HEAD, "head")
    b.add("eyebulge", ell(H + (0.042, -0.02, 0.0), (0.031, 0.036, 0.043), rot=(0, 0, 28)), HEAD, "head", mirror=True)
    b.paint(lambda P: 0.75 * smoothstep(F0[2] - 0.03, F0[2] - 0.14, P[:, 2]), SHADE, on=["fur", "bib"])
    b.paint(lambda P: 0.5 * smoothstep(0.52, 0.56, P[:, 2]), HEADL, on=["head"])


def add_fur(b, tree):
    """The corona: rows of thick locks from below and behind up to the brow, each over the one before, their points lifting."""
    f = Fur(b, tree); rs = np.random.RandomState(2637); n = 0
    lit = [(0, SHADE), (0.35, "#DDDCE8"), (0.75, WHITE), (1, "#FAFBFE")]; dim = [(0, DEEP), (0.45, SHADE), (1, "#DAD6E6")]
    for r, (e, count, L, w, turn) in enumerate(((-68, 12, 0.115, 0.037, 0), (-50, 19, 0.12, 0.038, 0.5), (-34, 24, 0.118, 0.038, 0), (-18, 26, 0.114, 0.038, 0.5), (-3, 26, 0.112, 0.038, 0), (12, 25, 0.108, 0.037, 0.5), (27, 22, 0.1, 0.036, 0), (43, 17, 0.09, 0.034, 0.5), (62, 11, 0.08, 0.032, 0))):
        for i in range(count):
            a = 2 * math.pi * (i + turn) / count; o = np.array([math.sin(a) * math.cos(math.radians(e)), -math.cos(a) * math.cos(math.radians(e)), math.sin(math.radians(e))]); front = -o[1]
            if front > 0.55 and e > -5:
                continue                                                                    # the face stands there
            p = F0 + o * FR; away = 1.0 if e > 0 else 0.4; d = np.array([o[0] * (0.9 + away), max(-o[1], -0.2) * -0.2 + (0.8 if front < 0 else 0.1), -1.0 + 0.55 * max(e, 0) / 30 * (0.4 if front < 0.2 else 0.7)])
            f.tuft("lock", p, d, L * rs.uniform(0.88, 1.18), w, dim if e < -50 else lit, "body", flick=0.046 if abs(o[0]) > 0.4 or front < 0 else 0.022, thick=0.42, bend=rs.uniform(-0.6, 0.6)); n += 1
    for i, (a, L) in enumerate(((-150, 0.075), (-118, 0.085), (-88, 0.085), (-60, 0.08), (60, 0.08), (88, 0.085), (118, 0.085), (150, 0.075), (180, 0.075), (-28, 0.07), (28, 0.07), (0, 0.075))):       # the ring about the face, 0 under the chin
        q = math.radians(a); o = np.array([math.sin(q), 0, -math.cos(q)]); f.tuft("ruff", H + (0, 0.045, 0) + o * (0.078, 0, 0.078), o + (0, -0.28, 0), L, 0.052, lit, "body", flick=0.018, thick=0.45, bend=0.4 * (-1) ** i)


def add_abdomen(b):
    P = [(0, 0.015, 0.37), (0, 0.05, 0.315), (0.004, 0.092, 0.24), (0.008, 0.126, 0.172), (0.01, 0.14, 0.135)]
    def tone(t, a):
        q = (t * 7.0) % 1.0; line = q < 0.1; lit = 0.5 + 0.5 * np.cos(2 * np.pi * (a - 0.18)); C = ramp(lit, [(0, "#6E171B"), (0.55, BODY), (1, BODYL)]); return np.where((line & (t > 0.1))[:, None], srgb(BODYD)[None], C)
    tinted(b, "abdomen", P, [0.082, 0.092, 0.087, 0.066, 0.036], tone, "body", seg=26, n=66, surface="shell")


def add_legs(b):
    for i, (P, r) in enumerate((([(0.05, -0.075, 0.385), (0.074, -0.1, 0.335), (0.048, -0.142, 0.35), (0.042, -0.14, 0.282)], 0.0135), ([(0.07, -0.045, 0.35), (0.108, -0.075, 0.298), (0.086, -0.085, 0.226), (0.093, -0.095, 0.182)], 0.0145), ([(0.05, -0.03, 0.32), (0.066, -0.058, 0.232), (0.047, -0.036, 0.148), (0.053, -0.05, 0.088)], 0.0155))):
        P = [np.array(p) for p in P]
        for j, (p, q) in enumerate(zip(P, P[1:])):
            R = [r * 0.8, r * 1.12, r * 0.92, r * 0.6] if j < 2 else [r * 0.7, r * 0.62, r * 0.5, 0.002]; d = q - p
            V, F = tube([p, p + d * 0.35 + (0, 0, 0.003), p + d * 0.7, q], R, seg=9, per=3); b.add(f"leg{i}{j}", outward((V, F)), None, "body", tint=ramp(np.clip(0.5 - (V[:, 1] - p[1]) / 0.04, 0, 1), [(0, "#241B1D"), (0.6, LEG), (1, "#5A4648")]), fuse=False, mirror=True, surface="shell")
        m = P[2] + (P[3] - P[2]) * 0.1; b.add(f"spur{i}", lick([m, m + (0.008, 0.01, -0.004), m + (0.014, 0.018, 0.002)], [0.0065, 0.005, 0.001], (0, 0, 1), 0.8), LEG, "body", fuse=False, mirror=True, surface="shell")


def feather(b, name, P, wide, face, bone, stops, n=25, thick=0.012):
    """A moth's antenna: a feather whose two edges are cut into teeth, with a pale rib."""
    L = spline(P, n=n); t = np.linspace(0, 1, n); w = wide * np.interp(t, [0, 0.12, 0.4, 0.7, 0.9, 1], [0.12, 0.55, 1, 0.85, 0.42, 0.02]); l, r = w.copy(), w.copy(); l[1:-1:2] *= 0.7; r[2:-1:2] *= 0.7
    (V, F), a, g, s = vane(L, l, r, face, thick); b.add(name, (V, F), None, bone, tint=ramp(a, stops) * np.where(g == 0, 1.0, np.where(g > 0, 0.86, 0.96))[:, None], fuse=False, mirror=True, surface="leaf", glow=GLOW)
    b.add(name + "rib", outward(tube(L[:n - 3], np.linspace(0.0058, 0.002, n - 3), seg=6, per=1)), "#C9541A", bone, fuse=False, mirror=True)


def add_face(b):
    feather(b, "antenna", [H + (0.02, -0.024, 0.058), H + (0.042, -0.026, 0.1), H + (0.072, -0.022, 0.146), H + (0.082, -0.016, 0.182), H + (0.077, -0.012, 0.212)], 0.0245, (0.25, -0.95, 0.2), "head", [(0, "#D9561A"), (0.5, "#F2802A"), (1, "#FFC046")])
    for s in (1, -1):
        p = H + np.array([0.016 * s, -0.06, -0.058]); V, F = tube([p, p + (0.013 * s, -0.008, -0.014), p + (0.011 * s, -0.012, -0.031), p + (-0.004 * s, -0.012, -0.037)], [0.0095, 0.0105, 0.0078, 0.001], seg=9, per=4)
        b.add(f"jaw{s}", outward((V, F)), None, "head", tint=ramp((p[2] - V[:, 2]) / 0.037, [(0, "#8C3A22"), (0.4, JAW), (1, "#E79A5A")]), fuse=False, surface="shell")


def helioptera(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0075)
    add_fur(b, tree); add_abdomen(b); add_legs(b); add_face(b); add_wings(b)
    b.build(voxel=0.0075, smooth=4, band=0.006, wband=0.03); ease_wings(k, 0.36)
    a, h = 0.0315, 0.041; E = [so.Face(tree, H + (0.05, -0.03, 0.002), (0.72, -0.69, 0.04), s) for s in (1, -1)]
    iris = lambda u, v: ramp(np.clip(np.hypot((u + 0.02 * a) / a, (v + 0.25 * h) / (1.2 * h)), 0, 1), [(0, "#7FE6FF"), (0.35, "#3DBBFB"), (0.7, "#2479E4"), (1, "#1B47B4")])
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            g = 1 - 2 * i
            so.eye(b, f, "eye" + sd, state, [(so.oval(a * 1.13, h * 1.11, n=30), INK, None, 0.0035), (so.oval(a, h, n=30), iris, (0.25, 0.6, 1.0), 0.0055), (so.oval(a * 0.27, h * 0.24, (-0.2 * a * g, 0.42 * h), n=14), "#FFFFFF", (1.0, 1.0, 1.0), 0.0074), (so.oval(a * 0.12, h * 0.1, (0.28 * a * g, 0.2 * h), n=10), "#E8FBFF", (1.0, 1.0, 1.0), 0.0074)], (a, h), INK, brow=(0.18, 0.5), line=0.2, fine=0.016)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    helioptera(*args())
