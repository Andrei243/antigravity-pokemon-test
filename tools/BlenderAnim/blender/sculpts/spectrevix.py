# Spectrevix (No. 6571 of our own, grown from Zoroark-Hisui) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/spectrevix.py -- <the export's Spectrevix.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/6571-Spectrevix.jpg) and its sheet, whose side view is traced in its own
# pixels: the grudge fox stood up: a lean pale body with flames of red down its flanks and back, dark red hands and feet, a
# fox's red mask with lit eyes, over head and shoulders a great mane of white fire that streams up and back and burns red at
# its points, a brush of a tail swept round in front, red at its end, and behind it, broad to both of the game's cameras, a
# second tail that is a ghost: a flat stream of pale fire traced from the drawing, wide where it turns, that parts into
# tongues along both its sides, narrows to a last curl of smoke and lets sparks go.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, tri, sibling, args

gr = sibling("glacirune"); Bird, ramp = gr.Bird, gr.ramp
cutout = sibling("totemsight").cutout
eyes_of = sibling("excavabbit").eyes_of
so = sibling("somnarna")
pp = sibling("pyropaladin"); brush = pp.brush; swell = sibling("bossquawk").swell
lobe = sibling("uxinous").lobe
poly = sibling("voltcourser").poly
petal = sibling("fandangleaf").petal
mj = sibling("majesthound"); traced, pillow = mj.traced, mj.pillow

COAT, COATSH, RED, REDDK, HAND, CLAW = "#B9BFCC", "#8F95A8", "#96303A", "#6E2029", "#7C3A42", "#2E1C22"
FIRE = ("#CBD0DE", "#C2C8D7", "#AAB0C4")
PINK, ROSE, EMBER, INK = "#E8BCC0", "#E58C8C", "#CC4E52", "#1E1216"
Q = 1.035 / 682


def S(X, Y, x=0.0):
    """A place of the sheet's side view, x to its left flank's side."""
    return np.array([x, (X - 645) * Q, (722 - Y) * Q])


NAPE, G = S(604, 262), 1.38                                      # the head is grown from here


def hd(X, Y, x=0.0):
    return NAPE + (S(X, Y, x) - NAPE) * G


def add_body(b):
    b.add("chest", ell(S(636, 322), (0.074, 0.064, 0.082), rot=(8, 0, 0)), COAT, "body")
    b.add("waist", tube([S(638, 350), S(650, 402), S(658, 446)], [0.06, 0.0475, 0.056]), COAT, "body")
    b.add("hips", ell(S(664, 462), (0.068, 0.06, 0.064)), COAT, "body")
    b.add("neck", tube([S(628, 305), S(606, 272), S(596, 250)], [0.055, 0.047, 0.045]), COAT, "head")
    for s, sd in ((1, "R"), (-1, "L")):
        o = np.array([0, 0.018 * s, 0])                         # one foot a little before the other
        L = [S(664, 468, 0.05 * s), S(656, 535, 0.082 * s) + o * 0.5, S(664, 580, 0.093 * s) + o, S(704, 622, 0.1 * s) + o, S(700, 678, 0.106 * s) + o, S(690, 703, 0.11 * s) + o]
        b.add("leg" + sd, tube(L, [0.061, 0.055, 0.043, 0.0295, 0.0265, 0.026]), COAT, "leg" + sd)
        b.add("foot" + sd, tube([S(698, 698, 0.11 * s) + o, S(672, 705, 0.115 * s) + o, S(656, 709, 0.119 * s) + o], [0.028, 0.0275, 0.0205]), RED, "leg" + sd)
        for i, (dx, dy) in enumerate(((-0.022, 0.006), (-0.007, -0.004), (0.009, -0.003), (0.023, 0.007))):
            p = S(650, 710, 0.121 * s) + o + (dx, dy, 0)
            b.add(f"toe{i}{sd}", outward(tube([p + (0, 0.022, 0.006), p + (0, 0.002, 0.004), p + (0, -0.01, -0.003)], [0.0115, 0.0112, 0.0092], seg=9, per=3)), RED, "leg" + sd, fuse=False, surface="fur")
            b.add(f"nail{i}{sd}", hull([p + (0.0065, -0.01, 0.005), p + (-0.0065, -0.01, 0.005), p + (0.005, -0.012, -0.007), p + (-0.005, -0.012, -0.007), p + (0, -0.035, -0.012)]), CLAW, "leg" + sd, fuse=False, surface="shell")
    b.add("shoulder", ell(S(652, 300, 0.09), (0.041, 0.046, 0.05)), RED, "arm{s}", mirror=True)
    A = [S(654, 302, 0.095), S(676, 362, 0.142), S(660, 418, 0.166), S(640, 452, 0.178)]
    b.add("arm", tube(A, [0.036, 0.0315, 0.032, 0.0225]), COAT, "arm{s}", mirror=True)
    b.add("palm", ell(A[-1] + (0.004, -0.012, -0.022), (0.021, 0.027, 0.032), rot=(-20, 0, 0)), HAND, "arm{s}", mirror=True)
    w = A[-1] + (0.004, -0.014, -0.04)
    for i, (dx, dy, L) in enumerate(((0.012, 0.018, 0.075), (0.016, 0.003, 0.085), (0.01, -0.013, 0.08), (-0.004, -0.024, 0.06))):
        r = w + (dx * 0.8, dy, 0.012); P = [r, r + (dx * 0.7, dy * 0.5 - 0.004, -L * 0.42), r + (dx * 0.5 - 0.004, dy * 0.6 - 0.014, -L * 0.78), r + (dx * 0.1 - 0.012, dy * 0.6 - 0.026, -L * 1.12)]
        V, F = tube(P, [0.0125, 0.0115, 0.0098, 0.0012], seg=9, per=5); t = np.clip((r[2] - V[:, 2]) / (L * 1.12), 0, 1)
        b.add(f"finger{i}", outward((V, F)), None, "arm{s}", tint=ramp(t, [(0, HAND), (0.5, "#6A2E37"), (0.62, CLAW), (1, "#1A1014")]), fuse=False, mirror=True)
    # tufts at the elbow and the hip that break the outline
    for i, (p, d, L, r, bone) in enumerate(((S(686, 372, 0.146), (0.55, 0.75, 0.5), 0.075, 0.02, "arm{s}"), (S(690, 560, 0.1), (0.3, 1, -0.45), 0.05, 0.016, "leg{s}"), (S(690, 330, 0.06), (0.3, 1, -0.7), 0.06, 0.017, "body"))):
        d = unit(*d); b.add(f"tuft{i}", outward(tube([p - d * 0.02, p + d * L * 0.4, p + d * L], [r, r * 0.75, 0.001], seg=8, per=3)), COAT, bone, fuse=False, mirror=True)


def add_paint(b):
    side = lambda P, lo=0.0: smoothstep(lo, lo + 0.004, np.abs(P[:, 0]))
    at = lambda X, Y: tuple(S(X, Y)[1:])
    trunk = ["chest", "waist", "hips"]
    flank = poly([(622, 318), (668, 330), (700, 330), (700, 430), (704, 455), (696, 486), (686, 466), (674, 512), (666, 446), (652, 424), (642, 474), (630, 446), (640, 404), (622, 430), (632, 384), (612, 398), (624, 352)], at)
    b.paint(lambda P: flank(P) * side(P, 0.024), RED, on=trunk + ["leg"])
    b.paint(lambda P: inside(-(P[:, 1] - 0.012), 0.003) * inside(P[:, 2] - S(0, 330)[2]) * (1 - inside(P[:, 2] - S(0, 408)[2] - 0.03 * tri(P[:, 0] * 14 + 0.5) - 0.24 * np.abs(P[:, 0]), 0.003)), RED, on=trunk)
    streak = poly([(676, 500), (690, 455), (696, 500), (688, 548), (682, 520), (672, 540)], at); b.paint(lambda P: streak(P) * side(P, 0.05), RED, on=["leg"])
    # the arms: a pale band round the upper arm, red from the forearm down in long points
    ang = lambda P: np.arctan2(P[:, 1] - 0.03, np.abs(P[:, 0]) - 0.14)
    b.paint(lambda P: inside(S(0, 322)[2] + 0.02 * tri(ang(P) * 0.8) - P[:, 2], 0.0025), RED, on=["arm", "shoulder"])
    b.paint(lambda P: inside(P[:, 2] - S(0, 322)[2] - 0.02 * tri(ang(P) * 0.8), 0.0025), COAT, on=["shoulder"])
    v = poly([(640, 334), (660, 344), (682, 330), (684, 350), (662, 356), (644, 346)], at); b.paint(lambda P: v(P) * side(P, 0.11), RED, on=["arm"])
    b.paint(lambda P: inside(P[:, 2] - S(0, 398)[2] - 0.034 * tri(ang(P) * 0.95 + 0.2), 0.0025), RED, on=["arm"])
    b.paint(lambda P: smoothstep(S(0, 420)[2], S(0, 456)[2], P[:, 2]), HAND, on=["arm", "palm"])
    la = lambda P: np.arctan2(P[:, 1] - 0.05, np.abs(P[:, 0]) - 0.098)
    b.paint(lambda P: inside(P[:, 2] - S(0, 588)[2] - 0.024 * tri(la(P) * 0.95 + 0.3), 0.0025), RED, on=["leg", "foot"])
    b.paint(lambda P: 0.75 * smoothstep(0.075, 0.02, P[:, 2]), HAND, on=["leg", "foot"])
    b.paint(lambda P: 0.5 * smoothstep(0.03, -0.03, P[:, 2] - S(0, 440)[2]) * smoothstep(0.045, 0.02, np.abs(P[:, 0])), COATSH, on=["leg", "hips"])


def add_head(b):
    r = lambda *q: tuple(np.array(q) * G)
    b.add("skull", ell(hd(580, 226), r(0.049, 0.05, 0.046)), COAT, "head")
    b.add("brow", ell(hd(566, 216), r(0.04, 0.034, 0.028), rot=(28, 0, 0)), COAT, "head")
    b.add("muzzle", tube([hd(574, 238), hd(556, 246), hd(540, 256), hd(533, 260)], np.array([0.034, 0.0255, 0.0165, 0.0115]) * G), COAT, "head")
    b.add("jaw", tube([hd(580, 250), hd(560, 260), hd(545, 266)], np.array([0.026, 0.0185, 0.0105]) * G), COAT, "head")
    b.add("cheek", ell(hd(585, 240, 0.028), r(0.027, 0.032, 0.026)), COAT, "head", mirror=True)
    # the mask: red over brow and bridge down to the nose, its lower edge running back under the eye to the ear
    def mask(P):
        q = NAPE + (P - NAPE) / G; X, Y = q[:, 1] / Q + 645, 722 - q[:, 2] / Q; x = np.abs(q[:, 0])
        low = np.interp(X, [528, 540, 552, 566, 580, 594, 610], [262, 253, 243, 241, 238, 231, 224]) - 3.2 * tri(X / 11.0) * (X > 556)
        up = np.clip(1.0 - x / np.interp(X, [530, 545, 560], [0.012, 0.0165, 0.4]), -1, 1)
        stripe = x < np.interp(Y, [185, 205, 216, 222], [0.0165, 0.0105, 0.006, 0.0]) * (1 + 0.16 * tri(Y / 9))
        return inside(Y - low - 40 * np.clip(-up, 0, 1), 1.6) * (1 - stripe * (X > 546))
    b.paint(mask, RED, on=["skull", "brow", "muzzle", "cheek"])
    for s in (1, -1):                                         # the dark the lit eye lies in
        c = hd(556, 231, 0.031 * s); b.paint(lambda P, c=c: 0.8 * inside(np.linalg.norm((P - c) / (0.05, 0.05, 0.03), axis=1) - 1, 0.25), "#4A141C", on=["skull", "brow", "muzzle", "cheek"])
    b.add("nose", outward(ell(hd(530, 257), r(0.0118, 0.0112, 0.0098), sub=3)), "#1C1418", "head", fuse=False, surface="skin")
    for s, sd in ((1, "R"), (-1, "L")):
        def ear(t, u, face):
            g = np.abs(u)
            if face > 0:
                C = ramp(t, [(0, "#C8CBD6"), (0.4, "#B9A7B2"), (0.7, "#8A5560"), (0.95, REDDK)]); C[(g > 0.62 + 0.07 * tri(t * 6)) | (t > 0.82)] = srgb(REDDK); return C
            return ramp(t, [(0, RED), (0.55, RED), (0.8, REDDK), (1, "#3A141A")])
        petal(b, "ear" + sd, hd(586, 210, 0.027 * s), (0.32 * s, -0.02, 1), (0.42 * s, -0.9, 0.1), 0.104 * G, 0.066 * G, ear, "ear" + sd, arc=-14, cup=0.32, shape=(0.8, 1.0, 1.0, 0.84, 0.62, 0.36, 0.03), thick=0.012, nu=15, nv=13, surface="fur")
    # cheek fur: three points a side, swept back
    for i, (X, Y, x, d, L) in enumerate(((596, 228, 0.044, (0.75, 1, 0.12), 0.05), (596, 240, 0.046, (0.8, 1, -0.2), 0.055), (590, 252, 0.04, (0.6, 1, -0.62), 0.048))):
        p = hd(X, Y, x); d = unit(*d); L = L * G
        b.add(f"cheektuft{i}", outward(tube([p - d * 0.03, p + d * L * 0.3, p + d * L], [0.0165, 0.0135, 0.001], seg=8, per=3)), "#C6CBD7", "head", fuse=False, mirror=True)


def add_marks(b, tree):
    for s in (1, -1):
        f = so.Face(tree, hd(551, 222, 0.0215), (0.5, -0.85, 0.35), s).at
        b.add(f"browspot{s}", cutout(f, brush([(-0.014, -0.004), (-0.009, 0.007), (-0.001, 0.018)], 0.0056, (0.4, 1, 0.8, 0.1), n=9), 0.0022, 0.006, 0.01), "#CDD2DE", "head", fuse=False)
        m = [hd(536, 265, 0.004 * s), hd(548, 262, 0.0135 * s), hd(562, 258, 0.0235 * s), hd(572, 252, 0.032 * s)]; P = []
        for q in spline(m, n=12):
            h = tree.find_nearest(tuple(q)); P.append(np.array(h[0]) + np.array(h[1]) * 0.0008)
        b.add(f"lip{s}", outward(tube(P, np.interp(np.linspace(0, 1, 12), [0, 0.2, 0.8, 1], [0.0026, 0.003, 0.0028, 0.001]), seg=7, per=1)), INK, "head", fuse=False)


def flame(b, name, P, r, bone="head", f=0.72, mirror=False, n=24, start=0.5, glow=None, hot=EMBER, axis=None, seg=14):
    """One tongue of the mane: pale and shaded like cloth at its root, burning to red at its point."""
    P = np.array(P, float)
    if len(P) > 3:                                             # a broad combed lock that lies on the mane's mass and leaves it at its end
        L = spline(P, n=24); t = np.linspace(0, 1, 24); R = np.interp(t, np.linspace(0, 1, len(r)), r); c = np.stack([np.zeros(24), np.full(24, S(676, 0)[1]), L[:, 2] * 0.8 + S(0, 215)[2] * 0.2], 1)
        s, C = swell(L, L - c, R * 1.18, R * 0.62, [(0, "#AEB4C6"), (0.22, FIRE[1]), (start, FIRE[0]), (start + 0.16, PINK), (start + 0.32, ROSE), (1, hot)], tipcut=0.1, comb=0.14, m=11)
        b.add(name, s, None, bone, tint=C, fuse=False); return
    d = unit(*(P[-1] - P[0])); a = axis if axis is not None else unit(*np.cross(d, np.cross((1, 0.2, 0.3), d)))
    lobe(b, name, P, r, FIRE, bone, axis=a, f=f, along=((start, FIRE[1]), (start + (1 - start) * 0.35, PINK), (start + (1 - start) * 0.7, ROSE), (1.0, hot)), n=n, seg=seg, mirror=mirror)


WIDE = 1.24                                                      # the mane against the sheet's own depth: near two shoulders wide


def add_mane(b):
    for i, (X, Y, r) in enumerate(((652, 180, (0.122, 0.07, 0.088)), (694, 178, (0.158, 0.1, 0.112)), (712, 244, (0.158, 0.09, 0.105)), (694, 306, (0.128, 0.066, 0.07)), (632, 246, (0.09, 0.05, 0.07)))):
        b.add(f"mass{i}", ell(S(X, Y), r), FIRE[1], "head")
    b.paint(lambda P: 0.75 * smoothstep(S(0, 262)[2], S(0, 345)[2], P[:, 2]), PINK)
    b.paint(lambda P: 0.55 * smoothstep(S(742, 0)[1], S(812, 0)[1], P[:, 1]), PINK)
    b.paint(lambda P: 0.4 * smoothstep(-0.05, 0.12, P[:, 1]), COATSH)
    side = (("a", ((612, 160, 0.03), (662, 122, 0.07), (722, 112, 0.095), (768, 98, 0.1), (782, 62, 0.095), (848, 36, 0.115)), (0.042, 0.068, 0.06, 0.044, 0.025, 0.001)),
            ("b", ((622, 200, 0.07), (690, 166, 0.128), (752, 172, 0.142), (800, 164, 0.14), (814, 128, 0.14), (864, 98, 0.155)), (0.045, 0.07, 0.064, 0.047, 0.025, 0.001)),
            ("c", ((614, 252, 0.076), (682, 224, 0.138), (742, 226, 0.15), (786, 216, 0.148), (812, 182, 0.155), (854, 144, 0.175)), (0.04, 0.062, 0.056, 0.036, 0.019, 0.001)),
            ("d", ((640, 286, 0.082), (700, 268, 0.128), (750, 262, 0.136), (780, 246, 0.134), (802, 218, 0.14)), (0.04, 0.056, 0.047, 0.027, 0.001)),
            ("e", ((664, 326, 0.07), (712, 314, 0.1), (752, 302, 0.104), (776, 272, 0.11)), (0.038, 0.05, 0.034, 0.001)),
            ("f", ((600, 178, 0.06), (632, 132, 0.1), (668, 108, 0.122), (694, 112, 0.13), (722, 82, 0.14)), (0.03, 0.05, 0.042, 0.026, 0.001)))
    for nm, P, r in side:
        for s in (1, -1):
            k = 1.0 if s > 0 else 0.86                           # the far side's tongues are the shorter
            R = np.array(P[0]); W = [R + (np.array(p) - R) * (k, k, 1) + ((0, 0, 0) if s > 0 else (0, 5, 0)) for p in P]
            flame(b, nm + ("R" if s > 0 else "L"), [S(X, Y, x * s * WIDE) for X, Y, x in W], np.array(r) * 1.08, start=0.52)
    for nm, P, r in (("top", ((616, 150, 0.0), (650, 100, -0.01), (690, 82, -0.02), (728, 66, -0.03)), (0.036, 0.052, 0.034, 0.001)),
                     ("mid1", ((716, 262, 0.0), (770, 226, 0.012), (788, 168, -0.012), (772, 112, 0.006), (782, 62, 0.03), (812, 26, 0.02)), (0.05, 0.066, 0.066, 0.05, 0.026, 0.001)),
                     ("mid2", ((712, 300, 0.06), (766, 272, 0.082), (790, 224, 0.07), (786, 180, 0.096), (806, 132, 0.09), (836, 106, 0.1)), (0.045, 0.058, 0.055, 0.04, 0.022, 0.001)),
                     ("mid3", ((712, 300, -0.06), (766, 268, -0.085), (786, 212, -0.072), (780, 160, -0.095), (794, 112, -0.1), (822, 78, -0.09)), (0.045, 0.058, 0.055, 0.042, 0.022, 0.001)),
                     ("mid4", ((700, 330, 0.0), (750, 318, 0.0), (782, 284, 0.022), (788, 244, 0.006), (806, 206, 0.02)), (0.05, 0.056, 0.044, 0.026, 0.001)),
                     ("low1", ((690, 300, 0.0), (724, 340, 0.01), (720, 392, 0.0)), (0.064, 0.046, 0.001)),
                     ("low2", ((690, 300, 0.05), (722, 326, 0.07), (728, 362, 0.075)), (0.05, 0.037, 0.001)),
                     ("low3", ((690, 300, -0.05), (722, 330, -0.065), (724, 370, -0.07)), (0.05, 0.037, 0.001))):
        flame(b, nm, [S(X, Y, x * WIDE) for X, Y, x in P], np.array(r) * 1.12, start=0.45)
    # licks of clear light: before each shoulder, and round the mane's edge
    for s, sd in ((1, "R"), (-1, "L")):
        for i, (P, w) in enumerate((([(594, 318, 0.05), (604, 276, 0.084), (628, 246, 0.108), (650, 222, 0.118), (654, 190, 0.114), (668, 170, 0.118)], 0.024),
                                    ([(612, 300, 0.078), (634, 288, 0.12), (656, 272, 0.142), (664, 244, 0.144)], 0.0165),
                                    ([(604, 214, 0.092), (606, 178, 0.126), (614, 148, 0.13), (606, 112, 0.142)], 0.019))):
            lit_lick(b, f"lick{i}{sd}", [S(X, Y, x * s * WIDE) for X, Y, x in P], w * 1.1, (0.55 * s, -0.6, 0.3))
    for i, (P, w) in enumerate((([(742, 120, 0.06), (768, 104, 0.07), (766, 72, 0.075), (784, 44, 0.08)], 0.015), ([(770, 160, 0.12), (796, 140, 0.13), (794, 112, 0.13), (812, 84, 0.135)], 0.015), ([(770, 236, 0.13), (800, 226, 0.14), (812, 200, 0.145)], 0.013),
                                ([(760, 150, -0.1), (790, 130, -0.115), (786, 100, -0.12), (804, 70, -0.125)], 0.015), ([(730, 290, -0.1), (764, 286, -0.11), (786, 262, -0.12)], 0.013), ([(744, 296, 0.1), (778, 294, 0.112), (796, 268, 0.12)], 0.013))):
        lit_lick(b, f"edge{i}", [S(X, Y, x * WIDE) for X, Y, x in P], w * 1.15, (0.52, -0.85, 0.1))
    # the ruff: fire that runs down the breast to a point
    for i, (X, Y, x, X1, Y1, x1, r) in enumerate(((604, 282, 0.0, 592, 372, 0.0, 0.034), (606, 280, 0.034, 596, 350, 0.026, 0.03), (606, 280, -0.034, 596, 350, -0.026, 0.03), (616, 284, 0.062, 610, 334, 0.066, 0.027), (616, 284, -0.062, 610, 334, -0.066, 0.027))):
        flame(b, f"ruff{i}", [S(X, Y, x), S(X * 0.5 + X1 * 0.5 - 8, Y * 0.5 + Y1 * 0.5, (x + x1) / 2), S(X1, Y1, x1)], (r, r * 0.95, 0.001), f=0.6, start=0.35, hot=ROSE, axis=(0, 1, 0.2), n=14)


LIT = (0.5, 0.2, 0.2)


def lit_lick(b, name, P, w, face, bone="head", stops=((0, "#D9C4CC"), (0.35, "#EBC0C2"), (0.7, "#EA9391"), (1, "#D85A5C")), foot=0.35):
    L = spline(P, n=18); t = np.linspace(0, 1, 18); h = w * np.interp(t, [0, 0.2, 0.55, 0.82, 1], [foot, 0.5 * foot + 0.72, 1.0 - 0.25 * (foot > 0.5), 0.5, 0.03])
    s, C = swell(L, np.tile(unit(*face), (18, 1)), h, h * 0.42 + 0.0008, list(stops), comb=0.0, m=7); b.add(name, s, None, bone, tint=C, fuse=False, glow=LIT, surface="skin")


D, UP = unit(0.853, 0.522, 0), np.array([0, 0, 1.0])
BRUSH = [(0.0, 0.066, 0.452), (0.0, 0.142, 0.35), (-0.035, 0.196, 0.222), (-0.13, 0.19, 0.138), (-0.245, 0.115, 0.118), (-0.345, 0.03, 0.146), (-0.412, -0.045, 0.124), (-0.452, -0.095, 0.05)]
BRUSHR = [0.036, 0.05, 0.064, 0.074, 0.079, 0.07, 0.045, 0.004]
GPX = 0.00178                                                    # metres to a pixel of the drawing, for the ghost


def gh_at(u, v, h=0.0):
    """A place of the drawing's second tail, on an upright plane that both of the game's cameras see broad: it leaves the
    rump from behind and bellies a little away as it goes out; h stands off it toward the front."""
    u, v = np.asarray(u, float), np.asarray(v, float); far = 0.04 + 0.05 * smoothstep(470, 620, u) - 0.04 * smoothstep(440, 330, v)
    return D * ((u - 452) * GPX + 0.0536)[..., None] + UP * (0.46 - (v - 468) * GPX)[..., None] + np.array([0.522, -0.853, 0]) * (h - far)[..., None]


# its outline from the rump out along its inner side, up to the end of the curl, and back along the outer side (a third 1: a corner)
STREAM = [(430, 428), (463, 458), (490, 483), (517, 507), (546, 522), (572, 526), (588, 517), (596, 501), (594, 484), (606, 462, 1), (614, 484), (616, 504), (613, 521, 1), (627, 513), (636, 498), (641, 482), (646, 467), (643, 451), (632, 441), (612, 435), (592, 425),
          (578, 406), (575, 383), (583, 360), (603, 340, 1), (598, 362), (597, 376), (602, 386, 1), (608, 374), (616, 359), (631, 345), (650, 336), (668, 338), (682, 341), (692, 334), (696, 322), (692, 308), (698, 292), (726, 276, 1), (712, 299), (713, 318), (715, 340), (705, 358), (688, 365), (670, 363),
          (656, 367), (648, 378), (649, 394), (656, 405, 1), (664, 394), (686, 386, 1), (676, 401), (674, 415), (686, 427), (695, 442), (699, 462, 1), (705, 446), (706, 420, 1), (719, 448), (721, 476), (714, 500), (706, 518), (701, 535, 1), (716, 524), (738, 498, 1), (733, 530), (717, 552),
          (697, 565, 1), (716, 562), (742, 548, 1), (724, 577), (700, 592), (680, 598, 1), (694, 602), (714, 600, 1), (690, 614), (656, 619), (622, 617), (592, 611), (562, 602), (530, 585), (502, 562), (482, 536), (466, 510), (448, 491), (430, 478)]
SPARKS = [[(624, 338, 1), (630, 321), (654, 314, 1), (643, 329)], [(733, 398, 1), (736, 420), (752, 444, 1), (752, 419)], [(751, 500, 1), (760, 519), (751, 540, 1), (744, 520)], [(745, 252, 1), (747, 268), (734, 283, 1), (732, 267)]]
STREAKS = [[(560, 585), (600, 578), (640, 570), (690, 545)], [(612, 415), (606, 392), (616, 372), (640, 352)], [(632, 535), (650, 512), (664, 480), (668, 452)], [(675, 575), (702, 546), (712, 510)]]
GHOST = gh_at(*np.array([(440, 455), (480, 500), (530, 550), (600, 565), (665, 510), (672, 450), (612, 405), (625, 360), (690, 350), (704, 315), (720, 285)], float).T)


def along(L, P):
    j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); return j / (len(L) - 1)


def add_brush(b):
    """The living tail: a thick brush, its last third red in long points."""
    b.add("brush", tube(BRUSH, BRUSHR, seg=20), COAT, "body")
    P0 = np.array(BRUSH)
    for i, (j, o, d, ln, r) in enumerate(((5, (0.02, 0.0, 0.036), (-0.95, -0.5, 0.12), 0.115, 0.03), (4, (-0.03, -0.02, -0.03), (-0.8, -0.6, -0.42), 0.115, 0.03), (5, (0.02, 0.035, 0.012), (-1, -0.25, -0.05), 0.11, 0.028),
                                          (3, (0, 0.02, -0.045), (-0.85, -0.2, -0.32), 0.13, 0.03), (4, (0, 0, -0.045), (-0.9, -0.55, -0.22), 0.13, 0.03), (3, (0, 0.03, 0.045), (-0.9, 0.05, 0.42), 0.13, 0.03), (4, (0, 0.03, 0.04), (-0.9, -0.3, 0.45), 0.13, 0.03), (2, (0.02, 0.045, 0.0), (0.0, 0.45, -1), 0.12, 0.03), (2, (-0.045, 0.0, 0.01), (-0.6, 0.2, -0.75), 0.12, 0.028))):
        d = unit(*d); o = P0[j] + o; b.add(f"brushtip{i}", tube([o, o + d * ln * 0.5 + (0, 0, 0.004), o + d * ln], [r, r * 0.72, 0.003]), COAT, "body")
    L = spline(BRUSH, per=16); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, 8), BRUSHR)
    A = np.cross(T, UP); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(A, T)
    for i, (t, a, ln, w) in enumerate(((0.2, 20, 0.11, 0.02), (0.3, 200, 0.12, 0.021), (0.36, 95, 0.12, 0.022), (0.44, 330, 0.13, 0.024), (0.5, 60, 0.13, 0.024), (0.52, 180, 0.13, 0.024), (0.58, 250, 0.13, 0.024), (0.64, 110, 0.13, 0.024), (0.66, 10, 0.12, 0.023), (0.7, 300, 0.12, 0.022), (0.76, 160, 0.11, 0.022), (0.78, 70, 0.11, 0.021), (0.82, 230, 0.1, 0.02), (0.84, 350, 0.1, 0.019))):
        j = int(t * (len(L) - 1)); P, N = [], []
        for q in np.linspace(0, 1, 7):
            c = min(j + int(q * ln / 0.0095), len(L) - 1); o = A[c] * math.cos(math.radians(a)) + B[c] * math.sin(math.radians(a)); P.append(L[c] + o * (R[c] * 0.93 + 0.02 * max(q - 0.5, 0) ** 1.3 * 2)); N.append(o)
        h = w * np.interp(np.linspace(0, 1, 7), [0, 0.3, 0.7, 1], [0.5, 1, 0.7, 0.04]); red = t > 0.6
        s, C = swell(P, N, h, h * 0.34, [(0, RED), (1, RED)] if red else [(0, "#AEB4C3"), (0.5, "#C3C8D4"), (1, "#CFD4DF")] if t < 0.52 else [(0, "#B9BFCC"), (0.35, "#A8646C"), (0.55, RED), (1, REDDK)], comb=0.12, m=7)
        b.add(f"brushlock{i}", s, None, "body", tint=C, fuse=False)
    b.paint(lambda P: inside(0.63 + 0.045 * tri(np.arctan2(P[:, 2] - 0.13, P[:, 1] - 0.08) * 1.1) - along(L, P), 0.01), RED)
    b.paint(lambda P: 0.8 * smoothstep(0.86, 0.98, along(L, P)), REDDK)
    b.paint(lambda P: 0.55 * smoothstep(0.0, -0.06, P[:, 2] - np.interp(along(L, P), np.linspace(0, 1, len(L)), L[:, 2])) * (along(L, P) < 0.6), COATSH)


def add_ghost(b):
    """The second tail, a stream of pale light, rose in its folds and at the points of its tongues, and the sparks it lets go."""
    L = [spline([(*q, 0) for q in K], n=40)[:, :2] for K in STREAKS]
    def tone(u, v, k):
        P = np.stack([u, v], 1); C = ramp(np.clip((u - 430) / 90, 0, 1), [(0, "#CBC0CC"), (0.5, "#D6CAD6"), (1, "#DCCDD9")])
        near = np.min([np.sqrt(((P[:, None] - q[None]) ** 2).sum(2)).min(1) for q in L], axis=0); hot = 0.8 * smoothstep(13, 3, near)
        edge = 0.85 * smoothstep(0.42, 0.08, k) * smoothstep(500, 590, u); C = C + (srgb("#E3A2A8") - C) * np.maximum(hot, edge)[:, None]
        return C * (0.86 + 0.16 * smoothstep(0.1, 0.7, k))[:, None]
    pillow(b, "ghost", traced(STREAM), gh_at, 0.05, "body", tone, fine=7.0, glow=LIT, surface="skin")
    for i, O in enumerate(SPARKS):
        pillow(b, f"spark{i}", traced(O), gh_at, 0.013, "body", lambda u, v, k: np.tile(srgb("#E59298"), (len(u), 1)), fine=5.0, glow=LIT, surface="skin")


def add_trails(b):
    """What the claws leave: one thin line of light that climbs from each hand."""
    for s, sd in ((1, "R"), (-1, "L")):
        w = S(640, 452, 0.178 * s) + (0.036 * s, -0.012, -0.05)
        P = [w + np.array(p) * (s, 1, 1) for p in ((0.0, 0, -0.03), (0.02, 0.0, 0.015), (0.01, 0.002, 0.055), (0.03, 0.004, 0.095), (0.024, 0.004, 0.135))]
        lit_lick(b, "trail" + sd, P, 0.0082, (0.5, -0.86, 0.1), "arm" + sd, ((0, "#D86A6C"), (0.5, "#E9A4A4"), (1, "#E7CDD2")))


EYE = [(1.05, 0.62), (0.45, 0.6), (-0.15, 0.3), (-0.7, -0.22), (-1.05, -0.8), (-0.5, -0.78), (0.1, -0.7), (0.65, -0.35)]


def spectrevix(src, out):
    k = Kit(src, coat="fur"); b = Bird(k); lin = lambda P, a, c: smoothstep(a, c, P)
    add_body(b); add_paint(b); add_head(b)
    tree = b.skin(0.0062, 3); add_marks(b, tree); add_trails(b)
    # the neck passes from body to head along itself
    def weigh(P, W, bi):
        w = smoothstep(S(0, 300)[2], S(0, 262)[2], P[:, 2]) * (P[:, 1] < 0.03); h = bi["head"]; o = bi["body"]; was = W[:, h].copy(); W[:, h] = was * w; W[:, o] += was * (1 - w); return W
    k.weigh = weigh
    b.build(voxel=0.0066, smooth=3, band=0.004, wband=0.03)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    glare = lambda u, v: ramp(np.hypot((u + 0.05) / 0.75, (v + 0.1) / 0.75), [(0, "#FFC9C2"), (0.25, "#FF8A84"), (0.6, "#F0444A"), (1.0, "#C8202E")])
    eyes_of(b, tree, hd(556, 231, 0.031), (0.62, -0.76, 0.2), (0.0325, 0.0195), EYE, [(None, glare, (0.6, 0.05, 0.05))], INK, brow=(0.1, 0.5), line=0.32, fine=0.01, rim=1.24, shut="#E7B4B0")
    add_mane(b); mane = b.build(voxel=0.0125, smooth=3, name="mane")
    add_brush(b); br = b.build(voxel=0.0095, smooth=2, name="brush"); add_ghost(b); gh = b.build(name="ghost")
    # the mane rides on the head and sways with the back's bone; the tails, which spring from the rump, sway a little with it
    def give(ob, w):
        g = {n: ob.vertex_groups[n] for n in ("head", "tail", "body")}
        for v in ob.data.vertices:
            for n, q in w(np.array(v.co)).items():
                g[n].add([v.index], q, "REPLACE")
    def hair(p):
        a = float(smoothstep(-0.02, 0.2, p[1])); low = float(smoothstep(S(0, 262)[2], S(0, 330)[2], p[2])); h = (1 - 0.5 * a) * (1 - 0.85 * low); q = 0.32 * a; return {"head": h, "tail": q * (1 - low), "body": 1 - h - q * (1 - low)}
    give(mane, hair)
    for ob, L, big in ((br, spline(BRUSH, per=16), 0.16), (gh, spline(GHOST, per=16), 0.2)):
        def sway(p, L=L, big=big):
            q = big * float(along(L, p[None])[0]) ** 1.2; return {"head": 0.0, "tail": q, "body": 1 - q}
        give(ob, sway)
    k.export(out)


if __name__ == "__main__":
    spectrevix(*args())
