# Racoroi, the armoured crayfish (Carpathia No. 10154, Water / Steel), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/racoroi.py -- <the export's Racoroi.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10154-Racoroi.jpg) and its brief (CP-dex-3b-river-and-caves-more,
# "154. Racoroi: an armoured crayfish"): Racut grown into a knight. Its shell is plates of dull dark bronze with bright worn
# edges and rivets, lapped down its back to a tail lifted behind it and spread in a fan; a helmet with a slotted visor over a
# folded brown face with two short tusks, a black eye, three thorned orange feelers; one claw a huge hammer of three blocks
# over dark red flesh, raised; the others small, one lifted, one held low before it; legs like blades.
#
# The frame of the crayfish (sweep, rings, teeth) is racut.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

r_ = sibling("racut"); s_ = r_.s_
u_, m, mix, flat, noise = r_.u_, r_.m, r_.mix, r_.flat, r_.noise
TOWARD, RIGHT, UP, Place, ACROSS, sweep, rings, teeth = r_.TOWARD, r_.RIGHT, r_.UP, r_.Place, r_.ACROSS, r_.sweep, r_.rings, r_.teeth

BRONZE, BRONZELT, EDGE, BRONZEDK, BRONZEDP = "#73623F", "#8E7B52", "#A28D5E", "#51432C", "#30271A"
FLESH, FLESHLT, FLESHDK, FACE, FACELT, FACEDK, TUSK = "#6A322C", "#8E4A3E", "#3E1D1A", "#7C6346", "#9A8060", "#4E3C2A", "#D8C69C"
FEELER, FEELERDK, INK = "#DE8030", "#A85520", "#0F0C0A"
AT = Place(590, 835, 0.000988)
U = AT.U
BOX = [(-1, -1), (1, -1), (1, 1), (-1, 1)]


def plated(k, name, at, pts, wide, deep, bone, poly=BOX, cut=0.12, tones=(BRONZE, BRONZELT, BRONZEDK, EDGE), face=TOWARD, bevel=5.0, lean=(0, 0), light=(-0.25, -0.35, 0.9), share=None, surface="metal"):
    """
    A block of armour with flat faces along pts (px, py, t): its section poly (corners across and toward face, each -1 to 1)
    with every corner cut, its ends bevelled; wide and deep, half its breadth and half its depth at each of pts. Each face has
    one tone, by how it looks to the light, and every cut edge is worn bright. lean tilts its two ends in the plane.
    """
    X = np.array(at.line(pts), float); T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = np.array(face, float); A = np.cross(T, f); A /= np.linalg.norm(A, axis=1, keepdims=True); D = np.cross(A, T); poly = np.array(poly, float); n = len(poly); S, edge = [], []
    for i in range(n):
        p, a, b = poly[i], poly[i - 1], poly[(i + 1) % n]; S += [p + (a - p) * cut / 2, p + (b - p) * cut / 2]; edge += [True, False]                          # the short face after a corner's first point is the cut
    S = np.array(S); q = len(S); R = []; W, Z = pairs(wide), np.array(deep, float); L = len(X); mid = S.mean(0)
    def ring(i, off, inset):
        w, z = (W[i, 0] + W[i, 1]) / 2, Z[i]; o = (W[i, 1] - W[i, 0]) / 2; g = 1 - inset / max(min(w, z), 1); B = mid + (S - mid) * g; tilt = lean[0] if i == 0 else lean[1] if i == L - 1 else 0
        return X[i] + T[i] * off * at.U + ((B[:, 0] * w + o)[:, None] * A[i] + (B[:, 1] * z)[:, None] * D[i] + (B[:, 0] * tilt)[:, None] * T[i]) * at.U
    R.append((ring(0, 0, bevel), 1)); R += [(ring(i, bevel if i == 0 else -bevel if i == L - 1 else 0, 0), 0) for i in range(L)]; R.append((ring(L - 1, 0, bevel), 1)); V, F, C = [], [], []; l = unit(*light); c0 = X.mean(0)
    def put(Q, worn):
        Q = np.array(Q); e = np.cross(Q[1] - Q[0], Q[2] - Q[0]); e = e / max(np.linalg.norm(e), 1e-12); e = e if e @ (Q.mean(0) - c0) > 0 else -e; h = e @ l; c = srgb(tones[3]) if worn else m.ramp([h], [(-1.0, tones[2]), (-0.1, tones[2]), (0.35, tones[0]), (0.95, tones[1])])[0]; F.append(list(range(len(V), len(V) + len(Q)))); V.extend(Q); C.extend([c] * len(Q))
    for (a, ea), (b, eb) in zip(R, R[1:]):
        for j in range(q):
            put([a[j], a[(j + 1) % q], b[(j + 1) % q], b[j]], bool(ea or eb) or edge[j])
    put(R[0][0][::-1], False); put(R[-1][0], False); m.tint(k, name, outward((np.array(V), F)), np.array(C), bone, share=share, surface=surface); return X, A, D


def pairs(w):
    return r_.pairs(w)


def rivets(k, name, places, r, bone, share=None):
    """Round heads of bronze, each at a place."""
    V, F = m.join([ell(p, (r * U, r * U, r * U), sub=2) for p in places]); m.tint(k, name, (V, F), flat(EDGE, len(V)), bone, share=share, surface="metal")


def small_claw(k, tag, at, cuff, wide, big, thumb, bone, side, share=None):
    """A gauntlet and the two dark red fingers that come out of it."""
    plated(k, tag + "cuff", at, cuff, wide, [w * 0.86 for w in wide], bone, share=share, bevel=6)
    red = lambda b: (lambda u, c, s: mix(mix(mix(flat(FLESH, len(u)), FLESHLT, smoothstep(0.2, 0.9, c * b) * 0.7), FLESHDK, smoothstep(0.2, 0.9, -c * b) * 0.7), BRONZEDP, smoothstep(0.15, 0.0, u) * 0.7))
    sweep(k, tag + "big", at, big[0], big[1], [w * 0.8 if np.ndim(w) == 0 else max(w) * 0.8 for w in big[1]], red(-side), bone, n=30, ring=18, bump=teeth(0.3, 0.95, 3, 0.4, side), share=share); sweep(k, tag + "thumb", at, thumb[0], thumb[1], [w * 0.8 for w in thumb[1]], red(side), bone, n=24, ring=16, bump=teeth(0.3, 0.95, 2, 0.4, -side), share=share)


def blade_leg(k, name, L, bone, near):
    """A leg in armour: a jointed thigh out from under the body, a cap on the knee and a shin like a blade."""
    a, b, c = (np.array(p, float) for p in L); plated(k, name + "thigh", AT, [a, (a + b) / 2 + (0, -5, 0), b], [19, 20, 17], [16, 17, 15], bone, bevel=4)
    d = (c - b) / np.linalg.norm(c - b); DIA = [(-1, 0), (0, -1), (1, 0), (0, 1)]; plated(k, name + "shin", AT, [b - d * 26, b + d * 24, b + (c - b) * 0.55, c], [15, 25, 18, 2.2], [13, 20, 14, 2.2], bone, poly=DIA, cut=0.16, bevel=3); plated(k, name + "knee", AT, [b - d * 34, b - d * 4, b + d * 26], [10, 27, 29], [10, 22, 24], bone, poly=DIA, cut=0.2, bevel=4)


def thorned(k, name, L, r, bone="head"):
    """A feeler: straight between its bends, tapering, with thorns on its outer side."""
    P = np.array(AT.line(L)); Q = [tube(P, np.array(r) * U, seg=8, per=3)]; a, b = P[-2], P[-1]; d = unit(*(b - a)); o = unit(*np.cross(d, TOWARD))
    for i, q in enumerate((0.16, 0.36, 0.56, 0.74)):
        p = a + (b - a) * q; h = np.interp(q, [0, 1], [r[-2], r[-1]]) * U; z = -1 if i % 2 else 1; Q.append(tube([p, p + o * z * h * 1.4 + d * 8 * U, p + o * z * (h + 13 * U) + d * 24 * U], [h * 0.9, h * 0.7, 0.8 * U], seg=6, per=2))
    V, F = m.join(Q); e = np.linalg.norm(V - P[0], axis=1); m.tint(k, name, (V, F), mix(flat(FEELER, len(V)), FEELERDK, smoothstep(0.35, 0.0, e / e.max()) * 0.8), bone, surface="shell")


def racoroi(src, out):
    k = Kit(src, coat="metal"); far_ = lambda L: [(446 + (x - 446) * 0.78, y, t) for x, y, t in L]; back = lambda L: [(620 + (x - 620) * 0.74, y, t) for x, y, t in L]                  # the hammer and the tail drawn in a little, for the cell
    # what is under the armour
    k.add("trunk", tube(AT.line(back([(700, 580, -80), (640, 566, -10), (570, 550, 70), (510, 520, 120)])), np.array([58, 80, 80, 60]) * U, seg=22), BRONZEDP, "body"); k.add("head", ell(AT(506, 440, 142), (58 * U, 64 * U, 56 * U)), FACEDK, "head")
    # the back and the tail: lapped plates with bright rims
    hard = lambda c, s: (np.sign(c) * np.abs(c) ** 0.72, np.sign(s) * np.abs(s) ** 0.72)
    def plate(i, v, c, s):
        C = mix(flat(BRONZE, len(v)), BRONZELT, smoothstep(0.35, 0.95, c) * 0.7); C = mix(C, BRONZEDK, smoothstep(0.2, -0.5, c) * 0.85); C = mix(C, BRONZEDP, smoothstep(0.2, 0.0, v) * 0.7); return mix(C, EDGE, smoothstep(0.88, 0.93, v) * smoothstep(-0.6, -0.1, c) * 0.9)
    LINE = back([(560, 530, 84), (622, 548, 14), (694, 574, -66), (764, 572, -118), (814, 524, -138), (828, 462, -132), (828, 410, -122)]); H = [92, 98, 84, 66, 55, 46, 40]; B = [92, 96, 82, 66, 56, 48, 42]
    _, on = rings(k, "plate", AT, LINE, H, B, 7, plate, "tail", low=0.6, lap=0.22, flare=(0.9, 1.07), angle=hard, ring=36, steps=12, face=ACROSS, share=lambda P: tail_share(P), surface="metal")
    rivets(k, "studs", [on((i + 0.66) / 7, *x) for i in range(7) for x in ((0.52, 0.95), (0.52, -0.95))], 7, "tail", share=lambda P: tail_share(P))
    # the points under the tail, and its fan
    for i, z in enumerate((0.5, 0.6, 0.7, 0.8)):
        for s in (1, -1):
            p, q = on(z, -0.28, 0.92 * s), on(z + 0.03, -1.05, 1.0 * s); d = q - p; V, F = tube([p, p + d * 0.6, q + d * 0.5], np.array([16, 11, 1]) * U, seg=6, per=2); m.tint(k, f"barb{i}{s}", (V, F), flat(BRONZEDK, len(V)), "tail", share=lambda P: tail_share(P), surface="metal")
    root = np.array(back([(832, 424, -126)])[0]); LOBE = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i, (a, long, w, dt) in enumerate(((-50, 124, 30, -14), (-25, 134, 33, -7), (0, 140, 35, 0), (28, 132, 33, -7), (56, 120, 30, -14))):
        t = math.radians(a + 6); d = np.array([math.sin(t), -math.cos(t), 0.0]); d[0] *= 0.92; plated(k, f"fan{i}", AT, [root + (0, 0, dt), root + d * long * 0.55 + (0, 0, dt), root + d * long + (0, 0, dt + 6)], [9, w * 0.8, w], [9, 10, 8], "tail", bevel=3, cut=0.2, share=lambda P: tail_share(P))
    plated(k, "fanroot", AT, [root + (-4, 46, 4), root + (0, 6, 6), root + (3, -36, 8)], [44, 46, 30], [40, 34, 18], "tail", bevel=4, cut=0.26, share=lambda P: tail_share(P))
    # the breastplate and the gorget
    plated(k, "breast", AT, [(520, 652, 118), (512, 590, 150), (498, 536, 158)], [54, 74, 70], [44, 50, 46], "body", poly=[(-1, -0.5), (0, -1), (1, -0.5), (1, 1), (-1, 1)], cut=0.14, bevel=7); plated(k, "collar", AT, [(486, 554, 176), (500, 524, 170)], [66, 72], [44, 50], "body", poly=[(-1, -0.4), (0, -1), (1, -0.4), (1, 1), (-1, 1)], cut=0.14, bevel=6)
    rivets(k, "breastrivets", [AT(x, 545, 224) for x in (462, 498, 534)], 6.5, "body")
    # the face under the visor, and its two tusks
    face_t = lambda u, c, s: mix(mix(flat(FACE, len(u)), FACELT, smoothstep(0.1, 0.9, s) * 0.6), FACEDK, smoothstep(0.55, 1.0, np.abs(c)) * 0.7)
    for i, (L, w) in enumerate((([(438, 452, 196), (468, 462, 210), (508, 462, 204)], [14, 19, 14]), ([(446, 480, 196), (474, 492, 210), (512, 490, 200)], [12, 17, 13]), ([(458, 506, 190), (482, 518, 200), (514, 514, 190)], [10, 15, 11]))):
        sweep(k, f"fold{i}", AT, L, w, [15, 18, 14], face_t, "head", n=18, ring=16)
    for i, (x, y) in enumerate(((470, 508), (500, 512))):
        V, F = tube([AT(x, y + 14, 212), AT(x - 3, y - 6, 222), AT(x + 1, y - 28, 222)], np.array([11, 9, 1]) * U, seg=10, per=3); m.tint(k, f"tusk{i}", (V, F), flat(TUSK, len(V)), "head", surface="shell")
    # the helmet: a skull piece, a peak over the visor with its slots, and a cheek plate; ribbed rings at the nape
    helm = lambda u, c, s: mix(mix(mix(flat(BRONZE, len(u)), BRONZELT, smoothstep(0.1, 0.9, c) * 0.8), BRONZEDK, smoothstep(0.1, -0.7, c) * 0.8), EDGE, np.maximum(smoothstep(0.09, 0.06, u), smoothstep(0.9, 0.94, u)) * 0.9)
    for i in range(2):
        sweep(k, f"nape{i}", AT, [(606 - i * 20, 462 - i * 8, 60 + i * 18), (586 - i * 20, 454 - i * 8, 78 + i * 18)], [(66, 66), (70, 70)], [70, 72], lambda u, c, s: mix(flat(BRONZEDK, len(u)), EDGE, smoothstep(0.55, 0.8, u) * 0.7), "head", face=ACROSS, n=8, ring=32, sq=2.6)
    sweep(k, "helmet", AT, [(566, 446, 96), (528, 428, 132), (486, 416, 168), (446, 410, 200)], [(58, 72), (56, 68), (40, 52), (18, 30)], [74, 74, 62, 40], helm, "head", face=ACROSS, n=28, ring=36, sq=2.7); shell = k.parts[-1]["V"], k.parts[-1]["F"]
    plated(k, "cheek", AT, [(552, 440, 186), (548, 486, 184), (536, 516, 180)], [30, 27, 16], [16, 16, 12], "head", bevel=5); plated(k, "cheekF", AT, [(452, 440, 88), (452, 480, 92), (456, 506, 100)], [22, 20, 12], [14, 14, 10], "head", bevel=5)
    rivets(k, "helmrivets", [AT(560, 462, 204), AT(536, 494, 199), AT(566, 408, 176)], 6.5, "head")
    thorned(k, "feelerA", [(446, 432, 212), (408, 388, 236), (446, 250, 226)], [7.5, 7, 1.6]); thorned(k, "feelerB", [(472, 440, 222), (446, 384, 244), (546, 244, 216)], [7.5, 7, 1.6]); thorned(k, "feelerC", [(442, 450, 206), (396, 420, 232), (362, 362, 236)], [7, 6.5, 1.6])
    # the hammer: an arm in plates, a great cuff, dark red flesh, and three blocks over it
    calm = lambda P: {"armL": np.full(len(P), 0.6), "body": np.full(len(P), 0.4)}
    flesh = lambda u, c, s: mix(mix(flat(FLESH, len(u)), FLESHLT, smoothstep(0.3, 0.95, s) * 0.5), FLESHDK, smoothstep(0.5, 1.0, np.abs(c)) * 0.7)
    G = lambda n, L, w, d, **kw: plated(k, n, AT, far_(L), w, d, "armL", share=calm, **kw); bar = lambda n, L, w, d: sweep(k, n, AT, far_(L), w, d, flesh, "armL", n=16, ring=20, share=calm)
    bar("armflesh", [(470, 556, 96), (400, 556, 124), (330, 520, 142)], [24, 34, 38], [24, 32, 34]); G("armA", [(456, 552, 108), (412, 558, 124), (372, 548, 136)], [40, 42, 44], [38, 40, 42], bevel=4, cut=0.26); G("armB", [(366, 548, 134), (336, 520, 142), (322, 484, 146)], [44, 54, 48], [42, 48, 44], bevel=4, cut=0.28)
    G("vambrace", [(316, 536, 146), (284, 478, 152), (254, 396, 156)], [50, 82, 100], [48, 70, 82], bevel=6, cut=0.2, lean=(0, -14)); rivets(k, "cuffrivets", [AT(*far_([p])[0]) for p in ((186, 440, 216), (250, 402, 240), (322, 398, 222))], 8, "armL", share=calm)
    bar("wrist", [(244, 420, 150), (212, 340, 150), (200, 270, 154)], [66, 66, 62], [62, 66, 62]); bar("neck", [(130, 300, 158), (210, 262, 158), (300, 232, 158)], [68, 62, 44], [60, 58, 44])
    G("blockA", [(66, 338, 160), (118, 312, 160), (172, 288, 160)], [70, 82, 80], [70, 80, 78], bevel=9, cut=0.2); G("blockB", [(190, 280, 160), (222, 262, 160), (252, 246, 160)], [80, 78, 72], [76, 74, 68], bevel=7, cut=0.2); G("blockC", [(270, 236, 158), (310, 214, 156), (342, 212, 154), (362, 238, 152)], [62, 50, 34, 14], [60, 50, 36, 16], bevel=6, cut=0.24)
    thumb = lambda u, c, s: mix(mix(flat(FLESH, len(u)), FLESHLT, smoothstep(0.2, 0.9, -c) * 0.7), FLESHDK, smoothstep(0.2, 0.9, c) * 0.7)
    sweep(k, "thumb", AT, far_([(312, 410, 190), (330, 358, 194), (320, 306, 194), (280, 254, 190)]), [30, 27, 20, 3], [28, 26, 18, 4], thumb, "armL", n=28, ring=18, bump=teeth(0.35, 0.95, 3, 0.4, -1), share=calm)
    # the near arm: a pauldron, plates, a gauntlet lifted beside the head
    over = lambda L: [(x, y, t - 40) for x, y, t in L]; up = lambda P: {"armR": np.full(len(P), 0.35), "body": np.full(len(P), 0.65)}                    # beside the eye: it swings little
    k.add("pauldron", ell(AT(594, 528, 158), (46 * U, 42 * U, 46 * U)), BRONZE, "body", fuse=False, surface="metal"); plated(k, "armC", AT, over([(612, 526, 196), (652, 506, 200), (690, 474, 200)]), [30, 34, 34], [28, 32, 32], "armR", bevel=4, cut=0.26, share=up); rivets(k, "armrivets", [AT(*p) for p in over([(630, 506, 236), (664, 488, 238)])], 6.5, "armR", share=up)
    small_claw(k, "up", AT, over([(698, 482, 198), (694, 432, 196), (680, 380, 194)]), [36, 42, 38], (over([(684, 392, 194), (682, 350, 194), (650, 314, 192), (596, 296, 190)]), [30, 31, 23, 3]), (over([(652, 398, 206), (622, 372, 208), (590, 316, 204)]), [21, 20, 3]), "armR", -1, share=up)
    low_ = lambda P: {"legR": np.full(len(P), 0.35), "body": np.full(len(P), 0.65)}; plated(k, "armD", AT, [(600, 588, 150), (640, 606, 178), (650, 646, 200)], [28, 32, 30], [26, 30, 28], "body", bevel=4, cut=0.26, share=low_)
    small_claw(k, "low", AT, [(664, 640, 212), (624, 668, 222), (578, 696, 228)], [42, 48, 42], ([(594, 690, 228), (552, 696, 232), (520, 716, 232), (490, 752, 230)], [32, 30, 21, 3]), ([(604, 724, 226), (562, 744, 230), (506, 762, 228)], [18, 17, 3]), "body", -1, share=low_)
    # its legs
    for i, L in enumerate(([(660, 632, 60), (704, 676, 108), (712, 833, 130)], [(690, 628, 0), (764, 676, 40), (790, 833, 52)], [(690, 622, -50), (770, 650, -92), (806, 833, -118)])):
        blade_leg(k, f"near{i}", back(L), "legR", True)
    for i, L in enumerate(([(500, 616, 90), (404, 624, 120), (356, 833, 142)], [(520, 626, 40), (446, 660, 24), (440, 833, 30)], [(540, 626, -20), (500, 664, -52), (500, 833, -70)])):
        blade_leg(k, f"far{i}", L, "legL", False)
    joint = AT(*back([(664, 560, -30)])[0])

    def tail_share(P):
        q = smoothstep(-0.02, 0.12, (P - joint) @ unit(0.3, 1, 0)); q = np.maximum(q, 0); return {"tail": q * 0.8, "body": 1 - q * 0.8}
    m.build(k, None, voxel=0.008, smooth=3, band=0.008, wband=0.04)
    # the visor's slots and rim, and the eye that looks out beside them, are drawn on the helmet, on both its sides
    tree = m.tree_of(shell)
    for s in (1, -1):
        mark = Sided(k, tree, s); mark.band("rim", [(428, 420), (470, 428), (520, 430), (566, 424)], [3, 5, 5, 3], EDGE)
        for i, (x, y) in enumerate(((452, 396), (468, 392), (484, 389)) if s > 0 else ()):                 # the slots stand across its middle, once
            mark.band(f"slot{i}", [(x - 2, y + 17), (x, y), (x + 3, y - 15)], [3.6, 4.4, 3.6], INK)
    m.build(k, None, name="marks")

    def lay(state):
        for s in (1, -1):
            mark = Sided(k, tree, s); mark.disc("socket", (514, 398), 25, lambda u, v: flat(EDGE, len(u)), 3); mark.disc("eye", (514, 398), 20, lambda u, v: s_.eye_look(state, visor_eye, srgb(BRONZELT), srgb(INK), line=0.2)(u, v), 5)
    s_.c_.eye_states(k, lay)
    k.export(out)


def visor_eye(u, v):
    C = np.tile(srgb(INK), (len(u), 1)); C[((u + 0.25) / 0.34) ** 2 + ((v - 0.12) / 0.36) ** 2 < 1] = (1, 1, 1); return C


class Sided:
    """Marks drawn on the helmet as the picture shows its near side, and the same turned over for its far one."""

    def __init__(self, k, tree, side):
        self.k, self.tree, self.side = k, tree, side

    def lay(self, name, Q, F, C, lift):
        P, ok = [], []; flip = np.array([self.side, 1, 1.0]); d = TOWARD * flip
        for x, y in Q:
            h = self.tree.ray_cast(u_.Vector(AT(x, y, 420) * flip), u_.Vector(-d)); ok.append(h[0] is not None); P.append(np.array(h[0]) + np.array(h[1]) * (1 if np.array(h[1]) @ d > 0 else -1) * lift * U if ok[-1] else np.zeros(3))
        P = np.array(P); F = [f for f in F if all(ok[i] for i in f)]
        if not F:
            print("LOT: a mark missed", name); return
        g = sum(float(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ d) for f in F); F = [f[::-1] for f in F] if g < 0 else F; m.tint(self.k, f"{name}{self.side}", (P, F), C, "head", surface="metal")

    def band(self, name, pts, half, colour, lift=2.0):
        Q = spline([(x, y, 0) for x, y in pts], per=8)[:, :2]; d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.stack([-d[:, 1], d[:, 0]], 1); h = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(half)), half); G = (Q[:, None] + o[:, None] * (h[:, None] * np.linspace(-1, 1, 3))[..., None]).reshape(-1, 2); n = len(Q)
        self.lay(name, G, [[i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1] for i in range(n - 1) for j in range(2)], flat(colour, len(G)), lift)

    def disc(self, name, c, r, tone, lift, rows=14, n=44):
        rr = np.linspace(0, 1, rows + 1)[1:]; th = np.linspace(0, 2 * math.pi, n, endpoint=False); u = np.concatenate([[0], np.outer(rr, np.cos(th)).ravel()]); v = np.concatenate([[0], np.outer(rr, np.sin(th)).ravel()])
        F = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)] + [[1 + a * n + j, 1 + (a + 1) * n + j, 1 + (a + 1) * n + (j + 1) % n, 1 + a * n + (j + 1) % n] for a in range(rows - 1) for j in range(n)]; self.lay(name, np.stack([c[0] + u * r, c[1] - v * r], 1), F, tone(u, v), lift)

if __name__ == "__main__":
    racoroi(*args())
