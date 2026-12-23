# Ulcior, the walking pitcher (Carpathia No. 10208), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ulcior.py -- <the export's Ulcior.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10208-Ulcior.jpg) and its brief (CP-dex-4b-towns-more, "208. Ulcior: a walking
# pitcher"): a wine jug grown into a brawler. A great round belly glazed cream, painted by a village potter in a few bold
# strokes with a cockerel and scrolls of brown and green; a short neck with a scowl on it, a rolled lip, and a kiln's fire
# lying in its mouth. Its shoulders are jug handles: each arm hangs from a loop of clay one could take hold of, over a thick
# forearm and a fist as wide as its neck; behind its neck is the pitcher's own handle. It stands on two short legs of bare
# brown clay, set wide. It is what Ulcel becomes, whose glaze, brown and green it keeps.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, smoothstep, unit, spline, outward, sibling, args

c_ = sibling("clopotel")
fr, u_, m, mix, flat, noise = c_.fr, c_.u_, c_.m, c_.mix, c_.flat, c_.noise
TOWARD, RIGHT, UP, Place, around = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place, c_.around

GLAZE, GLAZELT, GLAZESH, WARM = "#EFE3C6", "#FBF4E0", "#CDB692", "#F3CFA4"
CLAY, CLAYLT, CLAYDK = "#B07E5B", "#C99A74", "#8A6042"
BROWN, GREEN, GREENDK, RED, COCK, WING, GOLD, INK = "#99582F", "#5F8A3C", "#47702F", "#BC3B26", "#B0693C", "#7D4526", "#D99A34", "#3A2017"
AT = Place(512, 880, 0.0016); U = AT.U
W1 = noise(6, 0.16, 0.06)


def nod(P):
    """The neck and lip go with the head's bone, easing out of the belly."""
    w = smoothstep(0.69, 0.84, P[:, 2]); return {"head": w, "body": 1 - w}


# ==== the jug ======================================================================================================================
JUG = [(0, 787), (70, 785), (132, 768), (180, 728), (209, 664), (218, 588), (208, 516), (178, 456), (137, 416), (107, 386), (92, 352), (93, 324), (107, 298), (124, 279), (128, 266), (121, 254), (107, 249), (94, 254), (87, 268), (80, 300), (66, 330)]


FLAME = [(0, 0), (0.5, 0.03), (0.88, 0.15), (1.0, 0.3), (0.95, 0.46), (0.82, 0.38), (0.78, 0.52), (0.52, 0.66), (0.3, 0.8), (0.34, 1.0), (-0.06, 0.9), (-0.36, 0.74), (-0.42, 0.45), (-0.64, 0.62), (-0.78, 0.44), (-0.95, 0.3), (-0.9, 0.14), (-0.5, 0.03)]
LICK = [(0, 0), (0.62, 0.05), (0.95, 0.24), (0.8, 0.46), (0.42, 0.68), (0.3, 1.0), (-0.08, 0.76), (-0.42, 0.56), (-0.9, 0.36), (-0.86, 0.12)]


def add_jug(k, at):
    J = spline([(r, y, 0) for r, y in JUG], per=6)[:, :2]; J[:, 0] = np.maximum(J[:, 0], 0); q = 88; a = np.linspace(0, 2 * math.pi, q, endpoint=False); C0 = at(512, 880, 0)
    P = np.stack([C0 + (RIGHT * math.cos(t) + TOWARD * math.sin(t)) * (J[:, :1] * U) + UP * ((880 - J[:, 1:]) * U) for t in a]); px, py, t = at.back(P); inner = np.arange(len(J)) > np.argmin(J[len(J) // 2:, 1]) + len(J) // 2
    C = mix(flat(GLAZE, px.size), GLAZESH, (smoothstep(690, 780, py) * 0.75 + smoothstep(0.3, 0.9, W1(px * 0.0016, py * 0.0016 + t * 0.001)) * 0.12).ravel()); C = mix(C, WARM, (smoothstep(330, 262, py) * 0.7).ravel()); C = mix(C, "#A33A1A", (inner[None] * smoothstep(252, 276, py)).ravel())
    e = np.hypot((px - 392) * 0.94 + (py - 465) * 0.72, ((py - 465) * 0.94 - (px - 392) * 0.72) * 0.3); C = mix(C, GLAZELT, (smoothstep(15, 8, e) * (t > 0)).ravel())                       # the light on its shoulder
    fr.grid(k, "jug", P, C, "body", share=nod, surface="shell", out=C0 + UP * 0.45, closed=True); p = k.parts[-1]; V, F = lathe(at(512, 268, 0), UP, [(0, -6 * U), (89 * U, -6 * U), (88 * U, 2 * U), (76 * U, 12 * U), (54 * U, 22 * U), (28 * U, 28 * U), (0, 30 * U)], seg=36)
    r = np.hypot((V - C0) @ RIGHT, (V - C0) @ TOWARD) / U; K = mix(flat("#FF7A22", len(V)), "#FFC93E", smoothstep(66, 34, r)); K = mix(K, "#FFF0A0", smoothstep(30, 8, r)); K = mix(K, "#E84A18", smoothstep(72, 90, r)); m.tint(k, "embers", (V, F), K, "body", share=nod, glow="#FF9A3A")
    for i, (x, y, t, w, h, col, g) in enumerate(((512, 236, 4, 30, 84, "#FF9A2E", "#FF9A40"), (466, 248, 22, 15, 46, "#FF7A22", "#FF8A30"), (558, 248, -14, 16, 54, "#FF7A22", "#FF8A30"), (512, 236, 4, 15, 46, "#FFE27A", "#FFE080"))):      # and the fire that lies on them
        L = spline([(a, b, 0) for a, b in (FLAME if i == 0 else LICK)], per=2, closed=True)[:, :2]; Q = np.array([at(x + a * w, y - b * h, t) for a, b in L]); V, F = c_.pillow(Q, at(x, y - 0.3 * h, t), TOWARD * (10 if i < 3 else 17) * U, rings=3); m.tint(k, f"fire{i}", (V, F), flat(col, len(V)), "body", share=nod, glow=g)
    return m.tree_of((p["V"], p["F"]))



# ==== the potter's brush ===========================================================================================================
def cockerel(k, tree, at, tag, o, g, bone="body", share=None, back=False):
    """A cockerel in a few strokes: o where its middle stands on the picture, g its size against the picture's own."""
    f = -g if back else g; z = lambda L: [(o[0] + (x - 436) * f, o[1] + (y - 600) * g) for x, y in L]; kw = dict(back=back, share=share)
    for i, L in enumerate(([(458, 600), (466, 574), (482, 556), (498, 560), (502, 576)], [(460, 604), (474, 584), (492, 576), (506, 588), (508, 604)], [(460, 610), (478, 598), (494, 600), (502, 614), (498, 628)], [(458, 614), (474, 612), (486, 622), (486, 636)])):
        c_.brush(k, tree, at, f"{tag}tail{i}", z(L), [6 * g, 8.5 * g, 9 * g, 7 * g, 1.5 * g], GREEN if i % 2 == 0 else GREENDK, bone, lift=0.0013 + i * 0.0004, **kw)
    for i, (x, d) in enumerate(((424, -4), (442, 2))):
        c_.brush(k, tree, at, f"{tag}leg{i}", z([(x, 636), (x + d * 0.4, 652), (x + d, 668)]), 3.6 * g, WING, bone, **kw); c_.brush(k, tree, at, f"{tag}toe{i}", z([(x + d - 13, 670), (x + d, 665), (x + d + 10, 671)]), 3.4 * g, WING, bone, **kw)
    c_.stamp(k, tree, at, tag + "comb", z([(396, 556), (389, 542), (400, 546), (404, 530), (412, 543), (424, 535), (424, 553), (412, 562)]), RED, bone, lift=0.0020, centre=z([(409, 552)])[0], **kw)
    c_.stamp(k, tree, at, tag + "beak", z([(398, 568), (380, 563), (397, 554)]), GOLD, bone, lift=0.0022, **kw); c_.stamp(k, tree, at, tag + "wattle", c_.oval(z([(398, 580)])[0], (7 * g, 11 * g), 16), RED, bone, lift=0.0024, **kw)
    c_.stamp(k, tree, at, tag + "bird", z([(400, 553), (416, 551), (424, 574), (442, 590), (466, 588), (470, 606), (458, 630), (434, 643), (410, 636), (396, 616), (391, 594), (395, 570)]), COCK, bone, lift=0.0028, centre=z([(424, 604)])[0], smooth=True, rings=6, **kw)
    c_.stamp(k, tree, at, tag + "wing", z([(410, 604), (428, 594), (450, 598), (468, 612), (446, 624), (422, 622)]), WING, bone, lift=0.0036, smooth=True, **kw); c_.stamp(k, tree, at, tag + "eye", c_.oval(z([(407, 564)])[0], (4.6 * g, 4.6 * g), 12), INK, bone, lift=0.0036, **kw)


def scrolls(k, tree, at, tag, L, bone="body", share=None, back=False):
    for i, (pts, w, col) in enumerate(L):
        c_.brush(k, tree, at, f"{tag}{i}", pts, w, col, bone, share=share, back=back, per=4, lift=0.0012 + 0.00025 * (i % 4))


S_, L_ = [5, 6.5, 7, 7, 6.5, 2], [1.5, 8, 9, 1.5]
FRONT = [(c_.coil((606, 528), 9, 41, 1.3, 288, -1, [(566, 560), (570, 606), (560, 642)]), S_, BROWN), (c_.coil((640, 640), 8, 39, 1.3, -18, 1, [(596, 684), (548, 712), (492, 730), (430, 722)]), S_, BROWN),
         (c_.coil((346, 662), 7, 28, 1.25, 180, -1, [(366, 698), (400, 712)]), S_, GREEN), ([(654, 584), (662, 552), (684, 526)], L_, GREEN), ([(604, 592), (636, 582), (676, 594)], L_, GREEN), (c_.coil((342, 534), 7, 27, 1.2, 270, -1, [(314, 562), (320, 598), (342, 626)]), S_, BROWN), ([(570, 748), (614, 734), (652, 704)], L_, GREEN)]
turned = lambda L: [([(1024 - x, y) for x, y in p], w, c) for p, w, c in L]


# ==== its limbs ====================================================================================================================
def clay(P, seed=0.0):
    z = P[:, 2] / U; return mix(flat(GLAZE, len(P)), GLAZELT, smoothstep(0.2, 0.9, W1(P[:, 0] * 1.4 + seed, P[:, 2] * 1.4)) * 0.4)


def fist(at, c, r, s, turn=0.0):
    """A closed hand hanging from its wrist: c the middle of it on the picture, r its half breadth, s the side its thumb is on."""
    x, y, t = c; S = [ell(at(x, y, t), np.array([0.95, 0.86, 0.86]) * r * U, sub=3)]; g = lambda a, b, d: at(x + a * r, y + b * r, t + d * r)
    for i, a in enumerate((-0.66, -0.22, 0.22, 0.66)):
        e = 0.06 * abs(i - 1.4); S.append(tube([g(a, -0.12 + e, 0.72), g(a * 1.04, 0.36 + e, 0.92), g(a * 1.02, 0.78 - e, 0.62), g(a * 0.98, 0.86 - e, 0.12)], np.array([0.235, 0.255, 0.25, 0.23]) * r * U, seg=12, per=4))
    S.append(tube([g(s * 0.82, -0.5, 0.3), g(s * 1.02, -0.02, 0.62), g(s * 0.8, 0.28, 0.96), g(s * 0.36, 0.34, 1.12)], np.array([0.27, 0.29, 0.27, 0.22]) * r * U, seg=12, per=4)); return S


ARMS = {"armR": dict(loop=[(628, 442, 10), (668, 408, 30), (724, 398, 50), (776, 424, 62), (804, 482, 68), (812, 548, 70)], bar=[(650, 500, 20), (712, 506, 48), (770, 534, 64), (808, 580, 70)], fore=[(808, 556, 70), (818, 620, 72), (816, 690, 76), (806, 742, 82)], hand=((800, 780, 90), 74, -1)),
        "armL": dict(loop=[(394, 442, 0), (352, 406, 8), (296, 402, 12), (248, 430, 14), (222, 486, 16), (214, 548, 18)], bar=[(376, 496, 10), (316, 502, 14), (258, 530, 16), (220, 574, 18)], fore=[(216, 552, 18), (206, 612, 22), (208, 676, 30), (218, 722, 38)], hand=((226, 756, 48), 70, 1))}


def add_arms(k, at):
    """Handles for shoulders: a loop over, a bar under, daylight between them, and the forearm hung from both."""
    for i, (bone, A) in enumerate(ARMS.items()):
        S = [tube(at.line(A["loop"]), np.array([27, 26, 26, 27, 33, 48]) * U, seg=16, per=5), tube(at.line(A["bar"]), np.array([30, 26, 30, 46]) * U, seg=16, per=5), tube(at.line(A["fore"]), np.array([50, 66, 68, 56]) * U, seg=20, per=5)] + fist(at, *A["hand"]); P, F = m.melt(k, S, 0.0086, 3); (x, y, t), r, s = A["hand"]; px, py, _ = at.back(P); C = clay(P, i * 3.0); C = mix(C, GLAZESH, smoothstep(y + r * 0.5, y + r * 1.05, py) * 0.6); q = at.back(P)[2] - t; a = (px - x) / r; w = sum(smoothstep(0.1, 0.04, np.abs(a - e)) for e in (-0.44, 0.0, 0.44)) * smoothstep(0.2, 0.4, q / r) * smoothstep(-0.2, 0.05, (py - y) / r) * (a * s < 0.5); C = mix(C, "#8E714F", w * 0.85)
        m.tint(k, bone, (P, F), C, bone, surface="shell"); tree = m.tree_of((P, F)); f = lambda L, g=1: [(x + (a - 806) * g, y + (b - 780)) for a, b in L]; g = 1 if bone == "armR" else -1
        for back in (False, True):
            h = g if not back else -g; d = 14 * h
            scrolls(k, tree, at, f"{bone}{'b' if back else 'f'}", [(f(c_.coil((806, 604), 7, 31, 1.25, 270, -1, [(778, 634), (786, 668), (800, 690)]), h), [4.5, 6, 6.5, 6, 2], BROWN), (f([(816, 674), (836, 656), (846, 626)], h), L_, GREEN), (f([(818, 696), (838, 690), (856, 672)], h), [1.5, 6.5, 7, 1.5], GREEN)], bone, back=back)


def add_legs(k, at):
    for bone, L, f, seed in (("legL", [(426, 730, 14), (396, 776, 34), (388, 822, 40)], ((388, 850, 40), (-0.72, 0.69)), 1), ("legR", [(598, 730, 6), (634, 786, 10), (640, 836, 8)], ((640, 862, 8), (0.42, 0.91)), 2)):
        (x, y, t), (a, b) = f; d = RIGHT * a + TOWARD * b; o = at(x, 880, t); s = np.cross(d, UP); p = lambda u, v, h: o + (d * u + s * v + UP * h) * U
        S = [tube(at.line(L), np.array([74, 64, 53]) * U, seg=18, per=5), tube([p(-8, 0, 40), p(28, 0, 33), p(62, 0, 28)], np.array([48, 41, 34]) * U, seg=16, per=4), tube([p(58, -24, 25), p(58, 24, 25)], np.array([29, 29]) * U, seg=14, per=3)]; P, F = m.melt(k, S, 0.0078, 3); P[:, 2] = np.maximum(P[:, 2], 0.0)
        n = W1(P[:, 0] * 1.4 + seed, P[:, 2] * 1.6); C = mix(flat(CLAY, len(P)), CLAYLT, smoothstep(0.1, 0.8, n) * 0.6); C = mix(C, CLAYDK, smoothstep(0.2, 0.8, -n) * 0.4 + smoothstep(16, 2, P[:, 2] / U) * 0.6 + smoothstep(128, 160, P[:, 2] / U) * 0.7); m.tint(k, bone, (P, F), C, bone, surface="skin")


def add_handle(k, at):
    P = spline(at.line([(536, 380, -10), (572, 352, -56), (614, 332, -96), (676, 326, -138), (724, 362, -160), (728, 424, -160), (690, 478, -142), (610, 506, -76)]), per=6); V, F = outward(tube(P, np.array([25, 25, 26, 26, 25, 26, 30, 32] * 1)[np.minimum(np.arange(len(P)) * 8 // len(P), 7)] * U, seg=14, per=1)); m.tint(k, "handle", (V, F), clay(V, 7.0), "body", surface="shell")


# ==== its scowl ====================================================================================================================
def eye(u, v):
    C = np.tile(srgb("#FFFDF4"), (len(u), 1)); C[((u + 0.12) / 0.66) ** 2 + ((v - 0.02) / 0.74) ** 2 < 1] = srgb(INK); C[((u + 0.12) / 0.44) ** 2 + ((v + 0.34) / 0.2) ** 2 < 1] = srgb("#7E4526"); C[((u + 0.34) / 0.22) ** 2 + ((v - 0.1) / 0.24) ** 2 < 1] = (1, 1, 1); return C


EYES = ((458, 354), (533, 356))
BROWS = {"Open": ((-37, -29), (0, -20), (31, 2)), "Shut": ((-32, -20), (0, -19), (28, -8)), "Squeeze": ((-32, -14), (0, -10), (30, 9)), "Fierce": ((-37, -29), (0, -14), (33, 15)), "Smile": ((-32, -16), (0, -27), (28, -21))}


def ulcior(src, out):
    k = Kit(src, coat="shell"); at = AT; tree = add_jug(k, at); cockerel(k, tree, at, "cock", (448, 590), 1.42, share=nod); scrolls(k, tree, at, "paint", FRONT, share=nod); cockerel(k, tree, at, "kcock", (576, 590), 1.42, share=nod, back=True); scrolls(k, tree, at, "kpaint", turned(FRONT), share=nod, back=True)
    add_handle(k, at); add_arms(k, at); add_legs(k, at); u_.build(k, None)
    def brows(state):
        for i, (x, y) in enumerate(EYES):
            g = 1 if i == 0 else -1; c_.brush(k, tree, at, f"brow{i}", [(x + g * a, y + b) for a, b in BROWS[state]], [5, 8.5, 9.5, 8], INK, "head", lift=0.0046, share=nod, per=5)
    c_.round_eyes(k, tree, at, EYES, (32, 30), eye, GLAZE, INK, "head", line=0.17, share=nod, lift=0.0028, extra=brows); k.export(out)


if __name__ == "__main__":
    ulcior(*args())
