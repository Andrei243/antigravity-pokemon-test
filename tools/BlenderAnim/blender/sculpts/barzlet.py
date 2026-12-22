# Barzlet, the stork chick in its nest (Carpathia No. 10025), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py), on the frame of the long-legged birds (starcel.py, through sibling("starcel")):
#   blender --background --factory-startup --python sculpts/barzlet.py -- <the export's Barzlet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10025-Barzlet.jpg) and its brief (CP-dex-1, "25. Barzlet: a stork
# chick"): a downy white chick with grey patches on its crown, its back and its breast, a round dark eye, a short orange bill,
# little wings tipped with black; it sits in a round nest of woven twigs that it carries about with it, ends sticking out
# all round and bits of leaf caught in it; and under the nest long thin pink legs, knobbed at the joint, one of them lifted
# with its toes hanging, on a step it hasn't grown into.
#
# barzanor.py takes from here (sibling("barzlet")): weave (twigs woven over any round thing) and down (short falls of fluff).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

W = sibling("starcel")
C, av, m, gl, Fur, look, plume, mix, I, wisps, stand, hung = W.C, W.av, W.m, W.gl, W.Fur, W.look, W.plume, W.mix, W.I, W.wisps, W.stand, W.hung
Picture, Fold, ROUND, LEAF, FINGER, WISP, UP = W.Picture, W.Fold, W.ROUND, W.LEAF, W.FINGER, W.WISP, W.UP

WHITE, SHADE, GREY, GREYDK, GREYLT, BLACK = "#E7E8E5", "#CCC9D3", "#A3A39F", "#858582", "#BDBDBA", "#2B2C2D"
BILL, BILLLT, BILLDK, SHIN, SHINDK, CLAWC, INK = "#E8935C", "#F4AE7C", "#C2734A", "#E3A1A2", "#C27F84", "#A8727A", "#17181A"
TWIGS = ("#A88D60", "#84704E", "#97804F", "#67543E", "#B89F70", "#76624A", "#8F8575")
NESTDK = "#4C3C2C"
U, X0, GROUND, YAW = 0.0009, 490, 935, 26


def weave(add, at, n, seed, r, bone, v=(0.0, 1.0), sweep=(55, 130), cols=TWIGS, loose=0.35, fly=5.0, name="twig", wander=0.16, seg=6):
    """n twigs woven over a round thing: at(theta, v, off) is the place theta round it, v (0 to 1) up its side and off
    clear of it. Each runs some way round, wanders up and down, and passes over some and under others; the ends of a share
    of them (loose) spring clear by fly thicknesses."""
    rs = np.random.RandomState(seed); up = rs.permutation(n)
    for i in range(n):
        a0 = i * 2.39996 + rs.uniform(-0.2, 0.2); L = math.radians(rs.uniform(*sweep)) * (1 if i % 2 else -1); v0 = v[0] + (v[1] - v[0]) * (up[i] + 0.5) / n
        tilt = rs.uniform(-1, 1) * wander * 1.6; ph, w = rs.uniform(0, 6.28), rs.uniform(1.2, 2.2); q = r * rs.uniform(0.75, 1.2); out = rs.uniform(0.2, 1.7); free = rs.uniform() < loose
        P = []
        for t in np.linspace(0, 1, 9):
            u = np.clip(v0 + tilt * (t - 0.5) + wander * 0.5 * math.sin(ph + w * t * 3.1), v[0], v[1])
            P.append(at(a0 + L * t, u, r * (out + 0.7 * math.sin(ph * 2 + t * 9)) + (fly * r * max(0, (t - 0.82) / 0.18) ** 1.3 if free else 0)))
        add(f"{name}{i}", outward(tube(P, [q * k for k in (0.55, 0.9, 1, 1, 1, 1, 1, 0.9, 0.5)], seg=seg, per=2)), cols[i % len(cols)], bone, fuse=False, surface="wood")


def down(p, F, name, rows, **kw):
    """Falls of short fluff round the bird: a row is (px, front, back, across, from and to in degrees, points, length, colour, bone)."""
    for r, (px, f0, b0, rx, a0, a1, n, L, c, b) in enumerate(rows):
        p.fall(F, f"{name}{r}", p.ring(px, f0, b0, rx, rx, a0, a1, 17), (0, 0.15, -1), n, L, 22, c, b, **{**dict(flick=0.22, wild=0.45, sway=0.12, ridge=0.14), **kw})


# ---- the nest ------------------------------------------------------------------------------------------------------------------
NEST = np.array([486, 0.0])                                             # its middle in the picture, and how high up its side runs
SIDE = ((0.0, 150, 596), (0.22, 196, 570), (0.5, 222, 526), (0.76, 220, 480), (0.92, 208, 450), (1.0, 192, 438))        # up its side: (v, radius, py)


def nest(p):
    c = p.at(NEST[0], 0); g = p.g * p.u
    V, R, Z = (np.array(q, float) for q in zip(*SIDE))
    def at(a, v, off=0.0):
        r = np.interp(v, V, R) * p.u + off; z = g - (np.interp(v, V, Z) + 6 * math.sin(a * 3 + 1) * v) * p.u
        return np.array([math.sin(a) * r, c[1] - math.cos(a) * r, z + off * (0.5 if v > 0.9 else -0.4 if v < 0.2 else 0)])
    z = lambda py: g - py * p.u
    k = lambda r, py: (r * p.u, z(py))
    prof = [(0, z(588)), k(120, 592), k(168, 580), k(200, 548), k(214, 522), k(212, 480), k(200, 452), k(184, 446), k(172, 456), k(160, 480), (0, z(486))]
    p.d.add("nestbowl", outward(lathe((0, c[1], 0), (0, 0, 1), prof, seg=36)), NESTDK, "body", fuse=False, surface="wood")
    weave(p.d.add, at, 76, 25, 7.4 * p.u, "body", v=(0.04, 0.98))
    # over the rim and down inside it
    rim = lambda a, v, off=0.0: np.array([math.sin(a) * (np.interp(v, (0, 1), (206, 166)) * p.u), c[1] - math.cos(a) * np.interp(v, (0, 1), (206, 166)) * p.u, z(444 + 6 * math.sin(a * 3 + 1) + 22 * v) + off + 10 * p.u * math.sin(math.pi * v)])
    weave(p.d.add, rim, 22, 26, 7.4 * p.u, "body", v=(0.0, 1.0), sweep=(70, 130), loose=0.15, name="rim", wander=0.5)
    rs = np.random.RandomState(7)
    for i, a in enumerate(np.radians((38, 66, 101, 128, 160, 200, 236, 262, 300, 330, 352))):             # ends that stick out
        v = (0.95, 0.5, 0.9, 0.3, 0.86, 0.62, 0.97, 0.4, 0.9, 0.24, 0.6)[i]; s = 1 if i % 2 else -1; b, e = at(a - 0.3 * s, v, 0), at(a + 0.05 * s, v, 48 * p.u) + UP * (26 if v > 0.55 else -14) * p.u
        p.d.add(f"stick{i}", outward(tube([b, (b + e) / 2 + UP * 3 * p.u, e], [6 * p.u, 5.4 * p.u, 3.4 * p.u], seg=6, per=3)), TWIGS[(i * 3) % 7], "body", fuse=False, surface="wood")
        if i % 3 == 0:
            f = (b + e) / 2; p.d.add(f"fork{i}", outward(tube([f, f + unit(*(e - b)) * 20 * p.u + UP * 24 * p.u], [4.4 * p.u, 2.6 * p.u], seg=6, per=2)), TWIGS[(i * 3) % 7], "body", fuse=False, surface="wood")
    for i, (a, v, c_) in enumerate(((22, 0.72, "#A7A294"), (62, 0.3, "#B9AF93"), (-30, 0.5, "#8D9A86"), (104, 0.7, "#A7A294"), (-84, 0.36, "#B9AF93"), (150, 0.55, "#A7A294"), (212, 0.4, "#8D9A86"))):     # leaves and bits of bark
        a = math.radians(a); q, n = at(a, v, 15 * p.u), np.array([math.sin(a), -math.cos(a), 0.1]); w = np.array([math.cos(a), math.sin(a), 0.35 * (1 if i % 2 else -1)])
        plume(p.d, f"bit{i}", "body", [q - w * 22 * p.u, q + n * 4 * p.u, q + w * 24 * p.u], 11 * p.u, look([(0, c_), (1, c_)]), n, LEAF, 5 * p.u, surface="leaf")


# ---- the chick -----------------------------------------------------------------------------------------------------------------
def trunk(p):
    p.ball("body", 474, 398, (88, 146, 92), WHITE, "body", rot=(6, 0, 0))
    p.ball("breast", 570, 402, (80, 78, 88), WHITE, "body")
    p.ball("rump", 362, 372, (54, 56, 54), WHITE, "body", rot=(20, 0, 0))
    N = ((584, 392, 70), (594, 330, 56), (590, 276, 50), (576, 224, 54)); p.d.add("neck", tube([p.at(a, b) for a, b, _ in N], [r * p.u for _, _, r in N]), WHITE, "head")
    p.d.add("neckroot", tube([p.at(a, b) for a, b, _ in N[:2]], [73 * p.u, 58 * p.u]), WHITE, "body")


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(566, 190)), 6, 30, p.u * 1.1)
    k.add("skull", H.put(ell((0, 4, 0), (62, 68, 62))), WHITE, "head")
    for s in (1, -1):
        k.add(f"cheek{s}", H.put(ell((28 * s, -28, -20), (36, 40, 34))), WHITE, "head")
    k.add("muzzle", H.put(ell((0, -52, -12), (30, 26, 24))), WHITE, "head")
    av.beak(H, k, "beaklow", [(0, -54, -28), (0, -92, -36), (0, -128, -40), (0, -146, -38)], [21, 17, 9, 2], [(0, BILLDK), (0.5, "#D3824F"), (1, "#DB8B58")], wide=1.05)
    av.beak(H, k, "beak", [(0, -54, -4), (0, -92, -6), (0, -132, -20), (0, -158, -38)], [27, 24, 15, 2.5], [(0, "#DD8650"), (0.3, BILLLT), (0.75, BILL), (1, "#D67E48")], wide=0.92)
    for s in (1, -1):
        k.add(f"gape{s}", outward(H.put(tube([(15 * s, -118, -28), (23 * s, -86, -23), (29 * s, -56, -21), (36 * s, -40, -15)], [2, 3.6, 5.4, 2], seg=10, per=4))), BILLLT, "head", fuse=False, surface="shell")
        k.add(f"nostril{s}", H.put(ell((18 * s, -92, 8), (3, 9, 3.4), rot=(10, 0, 0), sub=2)), "#8C4E2E", "head", fuse=False, surface="shell")
    return H


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); q = (P - H.o) @ H.M / H.s; hd = np.linalg.norm(q, axis=1) < 82
        edge = np.interp(np.arctan2(np.abs(q[:, 0]), -q[:, 1]), [0, 0.45, 0.9, 1.5, 2.2], [34, 22, 40, 18, -40]) + 5 * tri(np.arctan2(q[:, 0], -q[:, 1]) * 4)
        D = mix(D, GREY, hd * smoothstep(-3, 3, q[:, 2] - edge))
        D = mix(D, SHADE, (~hd) * smoothstep(270, 250, py) * 0.7)
        patch = (~hd) * inside(np.hypot((px - 604) / 52, (py - 418) / 50) - 1 - 0.1 * tri(px / 23), 0.08); back = (~hd) * inside(np.hypot((px - 462) / 66, (py - 306) / 34) - 1 - 0.1 * tri(px / 19), 0.1) * (py < 345)
        D = mix(D, GREY, np.maximum(patch, back)); return mix(D, SHADE, (~hd) * smoothstep(400, 470, py) * (1 - patch) * 0.7)
    return f


def feathers(p, F, H):
    down(p, F, "breast", ((600, 432, 436, 80, -100, 100, 11, 28, GREY, "body"), (604, 400, 402, 76, -94, 94, 11, 30, "#989894", "body"), (606, 368, 372, 72, -92, 92, 10, 32, GREY, "body"), (604, 328, 332, 64, -110, 110, 10, 30, "#E4E3E2", "head"), (598, 294, 296, 58, -120, 120, 10, 28, WHITE, "head"), (590, 262, 262, 56, -120, 120, 9, 24, "#DCDAE0", "head")))
    back = lambda px, py, r, t=0.5: [p.d.out(p.at(px, py) + np.array([x * r, 0, -abs(x) ** 2 * r * t]) * p.u) for x in np.linspace(-1, 1, 11)]
    for r, (px, py, w, n, c) in enumerate(((372, 330, 46, 6, WHITE), (398, 318, 58, 7, "#E4E3E2"), (428, 310, 64, 7, GREYLT), (456, 304, 66, 7, GREY), (486, 304, 66, 7, GREYDK), (518, 312, 62, 7, GREY), (546, 324, 54, 6, "#D9D7DB"))):
        p.fall(F, f"mantle{r}", back(px, py, w), (0, 1, -0.4), n, 30, 24, c, "body", flick=0.3, wild=0.5, sway=0.16)
    for s, b in ((1, "R"), (-1, "L")):                                    # its flanks, then the ragged edge of its cap round the white face
        for r, (px, py, dx, n, c) in enumerate(((560, 440, -40, 5, SHADE), (550, 404, -40, 5, "#DEDCE0"), (546, 368, -36, 5, WHITE))):
            p.fall(F, f"flank{b}{r}", [p.d.out(p.at(px + dx * t, py, 70 * s)) for t in np.linspace(1, -1, 7)], (0.1 * s, 0.4, -1), n, 30, 22, c, "body", flick=0.2, wild=0.45)
        F.tier(f"capside{b}", [H.at(s * x, y, z) for x, y, z in ((56, -10, 34), (62, 12, 16), (58, 26, -8), (50, 34, -34), (40, 40, -56))], H.way(0.3 * s, 1, -0.4), 7, 26 * H.s, 14 * H.s, GREY, "head", ridge=0.2, flick=0.4, wild=0.5)
        F.tier(f"capnape{b}", [H.at(s * x, y, z) for x, y, z in ((48, 34, 30), (46, 44, 4), (40, 50, -22), (28, 52, -50))], H.way(0.2 * s, 1, -0.6), 6, 26 * H.s, 14 * H.s, GREYDK, "head", ridge=0.2, flick=0.5, wild=0.5)
    h = H.s
    av.hood(F, H, "cap", ((36, -140, 140, 10, 28 * h, 20 * h, 0.4, 0.5, GREYDK), (10, -110, 110, 10, 28 * h, 20 * h, 0.42, 0.15, GREY), (-18, -80, 80, 8, 28 * h, 20 * h, 0.42, 0.0, "#ABABA7"), (-42, -46, 46, 5, 22 * h, 16 * h, 0.4, 0.0, GREY)), (62, 68, 62), flick=0.5, wild=0.5, sharp=0.95, sway=0.18, ridge=0.18)
    c = look([(0, GREYDK), (1, GREYDK)])
    wisps(p, "hair", "head", [(((536, 128), (522, 116), (514, 100)), 5, (4, 6)), (((556, 120), (548, 104), (552, 90)), 5, (-8, -10)), (((580, 120), (588, 104), (604, 98)), 5, (8, 10)), (((596, 128), (610, 118), (626, 118)), 5, (-6, -8)), (((512, 150), (496, 146), (484, 134)), 5, (10, 14)), (((506, 180), (490, 180), (478, 172)), 5, (-14, -18))], [c], thick=5)


def wing(p):
    dk = dict(shade=0.16)
    B = [look([(0, "#1C1D1F"), (0.6, c), (1, "#46474A")], heart=[(0, BLACK), (1, "#5A5C60")], **dk) for c in (BLACK, "#232427")]
    S = [look([(0, SHADE), (0.5, c), (1, WHITE)], **dk) for c in (WHITE, "#E2E1E2")]
    w = Fold(p, (522, 356), (340, 404), (74, 98, 108, 102, 84), 54, sag=(4, 26))
    w.pad("wingmass", (456, 384), (13, 74, 46), WHITE, off=-6)
    w.row("quill", 6, [(440, 402), (420, 362)], [(404, 446), (366, 438), (338, 418), (330, 394), (344, 370), (368, 352)], 18, B, 5, step=2.2, shape=ROUND, thick=10)
    w.row("second", 5, [(484, 392), (450, 350)], [(454, 442), (426, 434), (406, 412), (402, 386), (412, 362)], 21, S, 18, step=1.2)
    w.row("covert", 5, [(506, 378), (482, 340)], [(490, 426), (468, 426), (448, 410), (440, 382), (446, 356)], 20, S[::-1], 24, step=1.0)
    w.pad("shoulder", (498, 368), (11, 34, 32), WHITE, off=22)


def tail(p):
    S = [look([(0, SHADE), (0.5, WHITE), (1, WHITE)]), look([(0, SHADE), (1, "#E2E1E2")])]
    wisps(p, "tail", "body", [(((372, 372), (344, 336), (328, 300)), 16, (6, 10)), (((384, 360), (362, 328), (352, 300)), 16, (-12, -18)), (((366, 384), (336, 356), (326, 330)), 15, (24, 32)), (((392, 352), (378, 330), (376, 310)), 13, (18, 22)), (((362, 392), (338, 376), (328, 356)), 14, (-26, -34))], S, shape=ROUND, thick=12, tilt=6)


def barzlet(src, out_path):
    k = Kit(src, coat="fur"); p = Picture(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p)
    F = Fur(k, 0.0056, 4, seed=25)
    feathers(p, F, H); wing(p); tail(p); nest(p)
    r = (14.5, 20.5, 13, 15)
    stand(p, "shin", "R", 46, (462, 560), (438, 696), 468, r, SHIN, CLAWC, L=88, toe=12, claw=26, plates=0, turn=4)
    hung(p, "shin", "L", 46, (528, 566), (500, 672), (612, 784), r, [(((604, 812), (606, 850), (600, 880)), 16), (((622, 814), (634, 852), (624, 892)), -2), (((636, 806), (650, 838), (644, 876)), -20), (((594, 796), (584, 812), (586, 828)), 0)], 11.5, SHIN, CLAWC, claw=22, plates=0)
    for s, b, px, py in ((1, "R", 455, 600), (-1, "L", 522, 600)):         # a tuft of down where each leg leaves the nest
        o = p.at(px, py, 46 * s); Z = [look([(0, SHADE), (1, WHITE)]), look([(0, SHADE), (1, "#DDDBE0")])]
        for i in range(9):
            a = math.tau * i / 9; e = np.array([math.sin(a), -math.cos(a), 0]); plume(p.d, f"cuff{b}{i}", f"leg{b}", [o + e * 12 * p.u + UP * 14 * p.u, o + e * 23 * p.u - UP * 8 * p.u, o + e * (30 + 4 * (i % 2)) * p.u - UP * 26 * p.u], 11 * p.u, Z[i % 2], e, LEAF, 8 * p.u)
    m.build(k, skin(p, H), voxel=0.0056, smooth=4, band=0.006, wband=0.03)
    E = av.eye_places(k, H, (42, -44, 6), (0.74, -0.66, 0.06))
    def eye(u, v):
        D = np.tile(srgb(INK), (len(u), 1)); r_ = np.hypot(u, v)
        D[(r_ > 0.62) & (u * 0.5 - v * 0.7 > 0.1) & (r_ < 0.9)] = srgb("#5C6068"); D[np.hypot(u + 0.24, v - 0.34) < 0.27] = 1.0; D[np.hypot(u - 0.3, v + 0.36) < 0.13] = srgb("#C9CDD2")
        return D
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (15.5 * H.s, 18 * H.s), C.OVAL, eye, WHITE, INK, rimwide=1.08, shut=1.12, line=0.17, rings=22, segs=64))
    k.export(out_path)


if __name__ == "__main__":
    barzlet(*args())
