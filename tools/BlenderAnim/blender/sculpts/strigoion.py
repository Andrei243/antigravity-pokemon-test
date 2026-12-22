# Strigoion, the risen strigoi (Carpathia No. 10175), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/strigoion.py -- <the export's Strigoion.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10175-Strigoion.jpg): what climbs out of the grave when a strigoi is
# left too long. A gaunt wraith under a deep hood whose point hangs down behind; a face that is all but a skull, violet
# lights for eyes under white hair that blows out before it; burial clothes in layers, each torn worse than the one above:
# a cape tied on with a rope, an open cloak, an old robe with a rope for a belt. Two long black arms are held out with
# the claws hanging, dead twigs have caught in the cloth, and under the rags it has no legs, only smoke that winds away.
#
# Laid out by the picture's own pixels in the frame of ursivia.py (Place, Drape, folds, sleeve). strigoiontale.py runs it
# in other colours (pal) with a cape of its own (own).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, frames, srgb, smoothstep, unit, spline, outward, sibling, args

u_ = sibling("ursivia")
c_ = sibling("cerbel")                       # its Bunch of leaves
m, ramp, mix = u_.m, u_.ramp, u_.mix
TOWARD, RIGHT, UP = u_.TOWARD, u_.RIGHT, u_.UP

PALE = dict(hood="#3D4342", hoodlt="#566059", hooddk="#1B1C1F", inside="#17161B", cape="#373C3B", capelt="#505854", cloak="#454C4A", cloaklt="#616A66", cloakdk="#212226", lining="#1E1D23",
            sleeve="#74766C", sleevelt="#919284", sleevedk="#403F40", robe="#7D7C68", robelt="#99977E", robedk="#4B4943", stain="#7A5F4E", skin="#38333D", skinlt="#575160", claw="#1D1A20",
            face="#C6C4BC", facedk="#8B8790", socket="#2C2030", hair="#E4E4EA", hairdk="#A6A5B0", light="#E545D6", core="#FFD6F8", glow="#D832C8", rope="#A08F62", ropedk="#6D6142", smoke="#55535A", smokelt="#75727A", smokedk="#29282E", leaf="#7E6344", leafdk="#54422F")
AT = u_.Place(505, 975, 0.001214, 0.138)


# ---- torn cloth --------------------------------------------------------------------------------------------------------------------
def torn(base, a, b, step, deep, seed, long_=()):
    """A torn hem: base gives its height at an angle; between a and b, about every step degrees, a point hangs down and a rent runs
    up beside it, deep pixels between them at most. long_: rags that hang lower still, as (angle, how far, how wide)."""
    f = u_.fn(base); rs = np.random.RandomState(seed); X, Y = [], []; x = a
    while x < b:
        w = step * rs.uniform(0.6, 1.4); d = deep * rs.uniform(0.35, 1.0); X += [x, x + w * rs.uniform(0.3, 0.55)]; Y += [d * 0.45, -d * 0.55]; x += w
    X, Y = np.array(X), np.array(Y)
    def hem(T):
        y = f(T) + np.interp(T, X, Y)
        for c, far, wide in long_:
            y = y + far * np.clip(1 - np.abs(T - c) / wide, 0, 1) ** 1.3
        return y
    return hem


def ragged(C, cut):
    """A cloth cut short along its own length: cut(share across) is how much of each line is left."""
    nu, nv = C.P.shape[:2]; q = np.linspace(0, 1, nv); L = [cut(i / nu) for i in range(nu)]
    r = lambda A: np.stack([np.stack([np.interp(q * L[i], q, A[i, :, j]) for j in range(3)], 1) for i in range(nu)]); return u_.Cloth(r(C.P), r(C.N), r(C.C), C.U, C.closed, C.T, C.Y)


def cloth_tone(base, light, dark, seed=0.0, grime=None):
    def f(T, Y, s):
        w = np.sin(np.radians(T * 2.3) + Y * 0.013 + seed) + 0.6 * np.sin(np.radians(T * 5.1) - Y * 0.021 + seed * 2); C = mix(np.tile(srgb(base), (len(T), 1)), light, 0.65 * smoothstep(0.1, 1.2, w)); C = mix(C, dark, s)
        return mix(C, grime[0], smoothstep(grime[1], grime[2], Y + 22 * np.sin(np.radians(T * 7))) * grime[3]) if grime else C
    return f


def trail(at, high=560, low=880, most=0.7):
    """The share of what hangs low: from high down it goes more and more with the smoke."""
    def f(P):
        w = smoothstep(high, low, at.back(P)[1]) * most; return {"body": 1 - w, "tail": w}
    return f


def rope(k, name, P, r, pal, bone="body", share=None, pitch=5.2):
    """Two strands laid round one another along P, r thick together."""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(8, int(s[-1] / r / pitch * 7)); q = np.linspace(0, s[-1], n); P = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1); T, A, B = frames(P); w = 2 * math.pi * q / (r * pitch * 1.3)
    for i, c in enumerate((pal["rope"], pal["ropedk"])):
        o = A * np.cos(w + i * math.pi)[:, None] + B * np.sin(w + i * math.pi)[:, None]; V, F = outward(tube(P + o * r * 0.45, np.full(n, r * 0.62), seg=5, per=1)); m.tint(k, f"{name}{i}", (V, F), np.tile(srgb(c), (len(V), 1)), bone, share=share, surface="cloth")


# ---- hood, cape, cloak, robe ---------------------------------------------------------------------------------------------------------
def add_hood(k, at, pal):
    D = u_.Drape(at, [(36, 440, 474, -26, 6, 8), (46, 408, 512, -22, 36, 40), (78, 380, 542, -14, 78, 78), (130, 366, 568, -8, 98, 98), (190, 360, 592, -2, 98, 112), (240, 366, 604, 0, 90, 114), (285, 384, 590, 2, 80, 100), (312, 398, 574, 2, 74, 88)])
    a = [(36, -34), (66, -34), (72, -20), (92, -4), (135, 5), (190, 3), (245, -12), (300, -25)]; b = [(36, 326), (66, 326), (72, 314), (92, 298), (135, 288), (190, 291), (245, 306), (300, 325)]
    share = lambda P: (lambda w: {"head": 1 - w, "body": w})(smoothstep(215, 285, at.back(P)[1]))
    def rel(T, Y):                                                                                                 # heavy rolls sinking on the shoulders, long creases that run up to the crown
        z = Y + 40 * np.cos(np.radians(T - 175)) + 6 * np.sin(np.radians(T * 3)); f = np.sin(z / 12.5); w = smoothstep(165, 240, Y); g = np.sin(np.radians(T * 7 + 22 * np.sin(Y / 60))); v = smoothstep(70, 130, Y) * (1 - 0.7 * w)
        return f * w * 9 + g * v * 5, np.clip(smoothstep(-0.45, -1.0, f) * w + smoothstep(-0.55, -1.0, g) * v * 0.8, 0, 1)
    C = D.cloth((a, b), 37, 310, relief=rel, tone=cloth_tone(pal["hood"], pal["hoodlt"], pal["hooddk"], 0.4), nu=76, nv=44).lay(k, "hood", "head", share=share, thick=9, lining=pal["inside"], step=(2, 2))
    v = np.linspace(0.14, 0.93, 16)
    for e in (0.0, 1.0):
        C.seam(k, f"brim{int(e)}", [(e, x) for x in v], 7.5, pal["hood"], "head", share=share, lift=0, n=44, surface="cloth")
    # its point, fallen over behind
    s, q, w = m.tress(at.line([(480, 74, -50), (508, 66, -64), (532, 70, -72), (548, 84, -76), (550, 102, -76), (562, 116, -76)]), np.array([26, 23, 16, 10, 5, 1.0]) * at.U, TOWARD, 0.8, seg=12, per=5); m.tint(k, "hoodpoint", s, mix(np.tile(srgb(pal["hood"]), (len(q), 1)), pal["hooddk"], smoothstep(0.2, -0.9, w) * 0.7), "head", surface="cloth")


def add_clothes(k, at, pal):
    low = trail(at)
    # the old robe, laced with rope at the waist
    D = u_.Drape(at, [(300, 414, 560, 0, 58, 58), (420, 416, 552, 0, 70, 62), (470, 412, 552, 0, 70, 64), (560, 388, 576, 0, 84, 78), (680, 364, 616, 0, 98, 94), (800, 352, 650, 0, 104, 106)])
    lines = [[(300, p * 0.9), (470, p * 0.86 - 4), (640, p), (800, p * 1.08)] for p in np.linspace(-104, 88, 12)]
    hem = torn([(-110, 650), (-70, 640), (-46, 700), (-20, 610), (10, 640), (40, 700), (90, 690)], -112, 96, 17, 78, 3, ((-52, 60, 12), (22, 70, 13)))
    D.cloth((-112, 96), 304, hem, relief=u_.pleats(lines, [(300, 3), (470, 3), (620, 10), (800, 14)], ref=15), tone=cloth_tone(pal["robe"], pal["robelt"], pal["robedk"], 1.0, (pal["stain"], 570, 720, 0.75)), nu=112, nv=30).lay(k, "robe", share=low, thick=4, lining=pal["robedk"], step=(1, 3))
    for i, L in enumerate(([(-96, 446), (-60, 452), (-20, 442), (20, 436), (80, 440)], [(-96, 462), (-60, 470), (-20, 474), (20, 466), (80, 458)], [(-96, 476), (-58, 454), (-20, 460), (20, 478), (80, 480)])):
        a = np.array(L, float); rope(k, f"belt{i}", spline(D.put(a[:, 0], a[:, 1], 9 + 2 * i), n=60), 8.5 * at.U, pal)
    # the cloak, open before it, torn worst
    D = u_.Drape(at, [(300, 384, 622, 0, 76, 94), (420, 360, 640, 0, 92, 108), (540, 350, 662, 0, 104, 122), (660, 346, 704, 0, 112, 136), (780, 356, 744, 0, 112, 142), (900, 372, 772, 0, 104, 136)])
    a = [(300, -10), (420, -4), (520, 3), (650, 14), (760, 24), (900, 34)]; b = [(300, 326), (420, 324), (520, 322), (650, 312), (760, 300), (900, 292)]; n = 17
    lines = [[(300, p), (560, p * 0.6 + q * 0.4), (900, q)] for p, q in zip(u_.fan(-10, 326, n, 6), u_.fan(30, 294, n, 6))]
    hem = torn([(0, 690), (24, 730), (60, 770), (90, 786), (140, 800), (200, 806), (260, 760), (284, 720), (326, 690)], -12, 330, 12, 96, 12, ((70, 110, 10), (32, 60, 9), (118, 50, 10), (164, 80, 11), (212, 60, 10), (276, 140, 11), (246, 60, 9)))
    C = D.cloth((a, b), 304, hem, relief=u_.pleats(lines, [(300, 4), (480, 10), (900, 17)], ref=16), tone=cloth_tone(pal["cloak"], pal["cloaklt"], pal["cloakdk"], 0.0, (pal["cloakdk"], 690, 900, 0.6)), nu=206, nv=30).lay(k, "cloak", share=low, thick=5, lining=pal["lining"], step=(2, 3))
    # the cape over the shoulders
    D = u_.Drape(at, [(236, 398, 590, 0, 72, 96), (276, 372, 626, 0, 94, 112), (322, 350, 684, 0, 108, 122), (376, 330, 736, 0, 114, 126), (430, 318, 770, 0, 116, 128)]); lines = [[(236, p), (430, p + 5 * math.sin(p))] for p in u_.fan(-16, 324, 15, 3)]
    hem = torn([(-24, 340), (0, 346), (30, 352), (60, 344), (90, 338), (140, 356), (200, 362), (250, 350), (270, 338), (300, 346), (330, 340)], -30, 336, 13, 46, 21, ((80, 26, 12), (98, 22, 9), (264, 44, 11), (24, 34, 11), (150, 28, 10), (206, 32, 10)))
    self_ = D.cloth(([(236, -16), (430, -14)], [(236, 328), (430, 330)]), 246, hem, relief=u_.pleats(lines, [(236, 3), (300, 9), (430, 15)], ref=20), tone=cloth_tone(pal["cape"], pal["capelt"], pal["hooddk"], 2.0), nu=180, nv=20); self_.lay(k, "cape", thick=6, lining=pal["lining"], step=(1, 3))
    # the rope that ties it: out from under the hood on either side and down to a knot at the throat
    T = np.linspace(-26, 334, 90); y = u_.around([(-26, 300), (0, 294), (30, 270), (62, 240), (100, 224), (180, 222), (240, 230), (280, 262), (310, 286), (334, 300)])(T); P = D.put(T, y, 10 + 5 * smoothstep(300, 330, T) + 5 * smoothstep(4, -26, T) - 4 * smoothstep(52, 74, T) * smoothstep(290, 272, T))
    for side, q in (("near", T < 84), ("far", T > 266)):
        rope(k, f"tie{side}", P[q], 9.5 * at.U, pal)
    c = D.put(-26, 300, 22)
    for i, (d, r) in enumerate((((0, 0), (15, 12, 12)), ((-9, 5), (11, 9, 10)), ((9, 6), (11, 9, 10)))):
        k.add(f"knot{i}", outward(ell(c + (RIGHT * d[0] + UP * d[1]) * at.U, np.array(r) * at.U, sub=2)), pal["rope"] if i else pal["ropedk"], "body", fuse=False, surface="cloth")
    for i, (L, f) in enumerate((([(-28, 306, 20), (-32, 340, 14), (-33, 372, 12), (-35, 392, 12)], 0), ([(-24, 306, 20), (-20, 342, 14), (-18, 382, 14), (-17, 416, 12)], 1))):
        P = np.array([D.put(*q) if q[1] < 360 else D.put(q[0], q[1], q[2] - 14) for q in L]); rope(k, f"cordend{i}", spline(P, n=30), 7.5 * at.U, pal); e = P[-1]; k.add(f"endknot{i}", outward(ell(e, np.array((10, 9, 9)) * at.U, sub=2)), pal["rope"], "body", fuse=False, surface="cloth")
        for j in range(5):
            s, q, _ = m.tress([e, e + (RIGHT * (j - 2) * 3.5 - UP * 12) * at.U, e + (RIGHT * (j - 2) * 6 - UP * (24 + 6 * (j % 2))) * at.U], np.array([4, 4, 0.8]) * at.U, TOWARD, 0.7, seg=6, per=3); m.tint(k, f"fray{i}{j}", s, ramp(q, [(0, pal["ropedk"]), (1, pal["rope"])]), "body", surface="cloth")


def add_sleeves(k, at, pal):
    for b, st, seed in (("R", [((604, 346, -4), 24, 40, 42, 0), ((640, 366, 4), 32, 70, 42, 0), ((680, 398, 14), 34, 116, 42, 4), ((716, 432, 24), 34, 158, 40, 10), ((738, 456, 32), 32, 176, 38, 14)], 2),
                        ("L", [((410, 346, 0), 24, 40, 40, 0), ((384, 362, 8), 30, 64, 40, 0), ((350, 394, 20), 32, 108, 40, 4), ((322, 428, 32), 32, 146, 38, 10), ((306, 450, 40), 30, 160, 36, 14)], 5)):
        rs = np.random.RandomState(seed); x = np.linspace(0, 1, 23); y = np.where(np.arange(23) % 2, rs.uniform(0.9, 1.0, 23), rs.uniform(0.66, 0.86, 23)); y[-1] = y[0]
        C = u_.sleeve(at, [(at(*p), *r) for p, *r in st], cloth_tone(pal["sleeve"], pal["sleevelt"], pal["sleevedk"], seed, (pal["sleevedk"], 440, 560, 0.7)), folds=7, amp=9, seed=seed, nu=92, nv=20); ragged(C, lambda u: float(np.interp(u, x, y))).lay(k, f"sleeve{b}", f"arm{b}", thick=5, lining=pal["lining"], step=(1, 4))


# ---- arms --------------------------------------------------------------------------------------------------------------------------
def add_arms(k, at, pal):
    """Long and dry, the joints thicker than the bones; four fingers and a thumb that hang from the wrist, drawn out into claws."""
    U = at.U; tone = lambda P: mix(np.tile(srgb(pal["skin"]), (len(P), 1)), pal["skinlt"], smoothstep(-0.1, 1.0, np.sin(at.back(P)[1] * 0.06) * 0.6 + (P - P.mean(0)) @ TOWARD / 0.03 * 0.5) * 0.75)
    ARM = {"R": ([(600, 352, -6), (660, 396, 6), (716, 446, 22), (746, 492, 36), (770, 540, 48), (780, 562, 54)], (16, 15, 17, 13.5, 11.5, 13), [(780, 556, 54), (790, 580, 60), (794, 594, 64)],
                 [([(794, 572, 52), (822, 604, 56), (842, 650, 64), (856, 694, 74), (858, 726, 82)], 1), ([(792, 582, 60), (816, 624, 70), (826, 668, 80), (816, 712, 88)], 1), ([(788, 588, 68), (804, 630, 82), (804, 668, 94), (784, 698, 98)], 0.95), ([(782, 586, 74), (786, 624, 90), (778, 652, 100), (756, 672, 102)], 0.85), ([(776, 562, 60), (756, 584, 74), (754, 616, 84), (764, 646, 90)], 1.05)]),
           "L": ([(408, 352, 0), (356, 394, 14), (308, 442, 32), (280, 484, 48), (254, 524, 62), (246, 546, 68)], (16, 15, 17, 13.5, 11.5, 13), [(246, 540, 68), (238, 566, 74), (236, 582, 78)],
                 [([(234, 558, 66), (208, 594, 70), (188, 642, 78), (182, 688, 88), (190, 722, 96)], 1), ([(238, 570, 74), (214, 614, 84), (208, 660, 94), (222, 704, 102)], 1), ([(244, 576, 82), (232, 620, 96), (238, 658, 108), (262, 688, 112)], 0.95), ([(250, 572, 88), (250, 610, 104), (262, 638, 114), (286, 656, 116)], 0.85), ([(254, 548, 72), (276, 570, 86), (280, 602, 96), (270, 634, 102)], 1.05)])}
    for b, (L, r, palm, fingers) in ARM.items():
        S = [tube(at.line(L), np.array(r) * U, seg=14, per=5), tube(at.line(palm), np.array([13, 20, 15]) * U, seg=14, per=4)]
        for i, (p, g) in enumerate(fingers):
            Q = at.line(p); w = [11, 9.5, 8.6, 7.2, 3][:len(Q) - 1] + [2.4]; S.append(tube(Q, np.array(w) * g * U, seg=9, per=4))
            for j in range(1, len(Q) - 1):
                S.append(ell(Q[j], np.full(3, (11.2 - 1.1 * j) * g * U), sub=2))
            T = spline(Q, per=4); d = unit(*(T[-1] - T[-3])); s, q, _ = m.tress([T[-4], T[-1], T[-1] + d * 20 * U], np.array([7.2, 6.0, 0.8]) * g * U, None, 1.0, seg=8, per=3); m.tint(k, f"claw{b}{i}", s, np.tile(srgb(pal["claw"]), (len(q), 1)), f"arm{b}", surface="shell")
        S.append(ell(at(*L[2]), np.array((19, 19, 19)) * U, sub=2)); u_.skin_piece(k, f"armskin{b}", S, tone, f"arm{b}", 0.0054, smooth=1)


# ---- the head -------------------------------------------------------------------------------------------------------------------------
H0 = m.Head(AT(432, 158, 2), 6, -21, 0.152)
EYE, EYEN, EYEH = (0.2, -0.42, 0.04), (0.42, -1.0, 0.0), (0.0215, 0.0145)


def add_skull(k, H, pal):
    f = pal["face"]
    k.add("cranium", H.put(ell((0, 0.02, 0.2), (0.4, 0.46, 0.4), sub=4)), f, "head"); k.add("mask", H.put(m.loft([((0, -0.2, 0.3), 0.3, 0.16, 0.2), ((0, -0.24, 0.08), 0.33, 0.16, 0.2), ((0, -0.26, -0.12), 0.29, 0.15, 0.17), ((0, -0.3, -0.32), 0.2, 0.13, 0.15), ((0, -0.32, -0.5), 0.16, 0.11, 0.14), ((0, -0.32, -0.6), 0.11, 0.08, 0.1)], (0, -1, 0), sq=2.2, seg=24)), f, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"brow{b}", tube([H.at(0.03 * s, -0.46, 0.13), H.at(0.17 * s, -0.45, 0.185), H.at(0.33 * s, -0.33, 0.2)], np.array([0.05, 0.065, 0.045]) * H.s, seg=10, per=4), f, "head"); k.add(f"cheekbone{b}", tube([H.at(0.13 * s, -0.4, -0.14), H.at(0.27 * s, -0.36, -0.12), H.at(0.36 * s, -0.16, -0.02)], np.array([0.035, 0.066, 0.04]) * H.s, seg=10, per=4), f, "head")
        k.add(f"jaw{b}", tube([H.at(0.3 * s, -0.04, -0.16), H.at(0.24 * s, -0.1, -0.42), H.at(0.1 * s, -0.33, -0.58)], np.array([0.05, 0.055, 0.05]) * H.s, seg=10, per=4), f, "head")
    k.add("bridge", tube([H.at(0, -0.44, 0.14), H.at(0, -0.49, 0.02), H.at(0, -0.49, -0.1)], np.array([0.045, 0.04, 0.03]) * H.s, seg=10, per=4), f, "head"); k.add("teeth", H.put(ell((0, -0.4, -0.3), (0.13, 0.08, 0.1))), f, "head")
    k.add("neck", tube(AT.line([(446, 188, -20), (452, 240, -8), (462, 310, 0)]), np.array([34, 34, 48]) * AT.U, seg=14, per=5), pal["skin"], "head")


def add_face(k, H, tree, pal):
    dark = pal["socket"]
    def on(x, y, z, d, lift=0.0007):
        d = H.way(*d); p = u_.cast(tree, H.at(x, y, z) + d * 0.12, -d); return None if p is None else p + d * lift
    def line(name, L, r, d=(0, -1, 0), c=dark):
        P = [on(x, y, z, d) for x, y, z in L]; P = [p for p in P if p is not None]
        if len(P) > 1:
            k.add(name, outward(tube(P, [r * 0.4] + [r] * (len(P) - 2) + [r * 0.4], seg=6, per=4)), c, "head", fuse=False)
    line("mouth", [(-0.13, -0.4, -0.385), (-0.08, -0.42, -0.36), (0, -0.44, -0.35), (0.08, -0.42, -0.36), (0.13, -0.4, -0.385)], 0.0026)
    for i, x in enumerate((-0.075, -0.025, 0.025, 0.075)):
        line(f"tooth{i}", [(x, -0.44, -0.31), (x, -0.44, -0.35), (x * 0.97, -0.44, -0.4)], 0.0012, c=pal["facedk"])
    for s in (1, -1):
        line(f"nostril{s}", [(0.022 * s, -0.5, -0.06), (0.034 * s, -0.49, -0.115), (0.052 * s, -0.47, -0.17)], 0.0046); line(f"hollow{s}", [(0.21 * s, -0.36, -0.22), (0.19 * s, -0.36, -0.32), (0.15 * s, -0.36, -0.42)], 0.0016, (0.5 * s, -1, 0), pal["facedk"])


def _lens(R, n, front, back):
    """Rings of n points closed before and behind: a smooth bead."""
    V = np.array(list(R) + [front, back]); m_ = len(R) // n
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m_ - 1) for j in range(n)]
    F += [[(m_ - 1) * n + j, (m_ - 1) * n + (j + 1) % n, m_ * n] for j in range(n)] + [[(j + 1) % n, j, m_ * n + 1] for j in range(n)]
    return outward((V, F))


def eyes(k, H, pal):
    """Two violet lights far back under the brow; they go out behind dark lids, and narrow when it is angry."""
    whole, k.name = k.name, k.name; P, F, _ = k.surfaces[whole]; tree = m.tree_of((P, F)); E = [(s, H.way(EYEN[0] * s, *EYEN[1:])) for s in (1, -1)]; E = [(s, n, m.steady(k, H.at(EYE[0] * s, *EYE[1:]), n, (0, 0, 1), reach=0.0022)) for s, n in E]
    LINES = {"Shut": [[(-0.95, 0.1), (-0.45, -0.24), (0.1, -0.34), (0.55, -0.22), (0.95, 0.14)]], "Smile": [[(-0.95, -0.3), (-0.45, 0.2), (0.0, 0.36), (0.45, 0.2), (0.95, -0.3)]], "Squeeze": [[(0.85, 0.6), (0.1, 0.24), (-0.65, 0.0)], [(-0.65, 0.0), (0.1, -0.24), (0.85, -0.6)]]}
    def lay(state):
        for s, n, p in E:
            x = unit(*np.cross(UP, n)); y = np.cross(n, x); h = u_.cast(tree, p + n * 0.05, -n); q = (p if h is None else h) + n * 0.003; th = np.linspace(0, 2 * math.pi, 26, endpoint=False); a, b = np.cos(th), np.sin(th); b = np.minimum(b, (0.6 + 0.3 * a * s) if state != "Fierce" else (0.12 + 0.42 * a * s))
            ring = lambda gx, gy, lift, dx=0.0, dy=0.0: np.array([q + x * (u * EYEH[0] * g * gx + dx) + y * (v * EYEH[1] * g * gy + dy) + n * (z + lift) for g, z in ((1, -0.007), (0.95, 0.0008), (0.6, 0.004)) for u, v in zip(a, b)])
            if state in ("Open", "Fierce"):
                k.add(f"light{s}", _lens(ring(1, 1, 0), 26, q + n * 0.005, q - n * 0.009), pal["light"], "head", fuse=False, glow=pal["glow"]); c = 0.34 if state == "Open" else 0.34; o = -y * EYEH[1] * (0.05 if state == "Open" else 0.24); th2 = [q + o + x * u * EYEH[0] * c * g + y * v * EYEH[1] * c * g + n * (z + 0.0026) for g, z in ((1, 0.001), (0.95, 0.0024), (0.6, 0.003)) for u, v in zip(np.cos(th), np.sin(th))]
                k.add(f"core{s}", _lens(np.array(th2), 26, q + o + n * 0.0061, q + o + n * 0.001), pal["core"], "head", fuse=False, glow=pal["core"]); continue
            k.add(f"lid{s}", _lens(ring(1, 1, 0), 26, q + n * 0.005, q - n * 0.009), pal["facedk"], "head", fuse=False)
            for i, L in enumerate(LINES[state]):
                k.add(f"crease{i}{s}", outward(tube([q + x * u * s * EYEH[0] + y * v * EYEH[1] + n * (0.0062 - 0.005 * (u * u + v * v)) for u, v in L], [0.0012] + [0.0021] * (len(L) - 2) + [0.0012], seg=6, per=4)), pal["light"], "head", fuse=False, glow=pal["glow"])
    k.eye_states(lay)


def add_hair(k, at, pal):
    k.add("scalp", outward(H0.put(ell((0, 0.05, 0.27), (0.425, 0.475, 0.385), sub=3))), pal["hairdk"], "head", fuse=False, surface="fur")
    B = [([(452, 84, 70), (424, 92, 88), (394, 104, 94), (366, 104, 92), (346, 92, 90), (334, 92, 90)], 9), ([(446, 86, 74), (414, 100, 94), (382, 124, 98), (352, 132, 96), (332, 146, 94), (322, 158, 94)], 9), ([(414, 86, 80), (384, 106, 94), (362, 136, 96), (342, 160, 96), (326, 186, 94), (322, 208, 94)], 10),
         ([(402, 90, 74), (374, 120, 88), (362, 160, 92), (346, 188, 92), (338, 222, 92)], 10), ([(396, 96, 66), (370, 138, 82), (364, 180, 88), (356, 216, 90), (366, 250, 92)], 10), ([(392, 104, 58), (376, 150, 72), (378, 200, 80), (372, 232, 86), (384, 262, 92)], 9),
         ([(460, 84, 66), (444, 92, 92), (424, 100, 102), (404, 108, 104), (388, 120, 102)], 9), ([(458, 86, 68), (450, 98, 94), (438, 108, 104), (428, 120, 106)], 8), ([(464, 88, 62), (468, 112, 84), (466, 134, 94), (460, 146, 96)], 8), ([(468, 92, 58), (478, 126, 78), (478, 156, 94), (472, 182, 102), (474, 204, 106)], 10), ([(474, 96, 52), (488, 136, 70), (486, 162, 92), (481, 182, 100), (483, 198, 104)], 9), ([(466, 98, 60), (472, 138, 86), (470, 178, 94), (463, 210, 98)], 7)]
    for i, (L, r) in enumerate(B):
        n = len(L); s, q, w = m.tress(at.line(L), np.array(([0.6, 1, 0.95, 0.7, 0.42, 0.08] if n == 6 else [0.6, 1, 0.9, 0.55, 0.08] if n == 5 else [0.6, 1, 0.7, 0.08])) * r * 1.15 * at.U, TOWARD, 0.5, seg=8, per=5); m.tint(k, f"hair{i}", s, mix(ramp(q, [(0, pal["hairdk"]), (0.25, pal["hair"]), (1, pal["hair"])]), pal["hairdk"], smoothstep(0.3, 1.0, w) * 0.6), "head", surface="fur")


# ---- smoke and what has caught in the rags ------------------------------------------------------------------------------------------------
def add_smoke(k, at, pal):
    U = at.U; M = [(496, 560, 6), (504, 630, 14), (524, 700, 20), (552, 764, 22), (566, 822, 22), (546, 868, 20), (504, 896, 18), (474, 918, 16), (488, 940, 16), (530, 950, 16), (574, 938, 14), (596, 914, 12), (596, 896, 10), (614, 888, 10)]; R = np.array([70, 84, 84, 74, 62, 52, 42, 34, 28, 21, 14, 8, 4, 0.8]); n = 53
    P = spline(at.line(M), n=n); q = np.linspace(0, 1, n); r = np.interp(q, np.linspace(0, 1, len(R)), R) * U; T, A, B = frames(P); share = lambda V: (lambda w: {"body": 1 - w, "tail": w})(smoothstep(540, 690, at.back(V)[1]))
    def lay(name, L, rr, c0, c1, c2, flat=0.8, seg=12, ax=None):
        s, f, w = m.tress(L, rr, TOWARD if ax is None else ax, flat, seg=seg, per=1); C = ramp(f, [(0, pal["smokedk"]), (0.18, c0), (0.7, c1), (1, c2)]); C = mix(C, pal["smokedk"], smoothstep(0.45, 1.0, np.abs(w)) * 0.55); m.tint(k, name, s, C, "tail", share=share, surface="fur")
    lay("smokecore", P, r * 0.72, pal["smoke"], pal["smoke"], pal["smokedk"], 0.9, 14)
    for i in range(6):                                                                                                                                                      # streams that wind about one another
        a = i * math.pi / 3 + q * 7.0; o = A * np.cos(a)[:, None] + B * np.sin(a)[:, None]; g = 0.36 + 0.1 * np.sin(q * 9 + i * 2); lay(f"stream{i}", P + o * (r * 0.56)[:, None], np.maximum(r * g * 1.12, 0.0009), (pal["smoke"], pal["smokelt"], pal["smokedk"])[i % 3], (pal["smokelt"], pal["smoke"], pal["smoke"])[i % 3], pal["smoke"], 0.75, 9)
    W = [([(548, 620, 40), (592, 690, 58), (640, 742, 54), (652, 800, 40), (630, 846, 30), (650, 878, 26), (672, 868, 24)], 24), ([(450, 620, 40), (428, 690, 58), (440, 752, 54), (424, 800, 44), (398, 826, 36), (390, 858, 32)], 22), ([(540, 620, -50), (600, 700, -66), (682, 748, -64), (712, 806, -54), (694, 846, -46), (706, 872, -44)], 24), ([(560, 700, 30), (612, 790, 44), (606, 850, 40), (640, 900, 34), (668, 902, 30)], 18), ([(480, 640, -50), (470, 730, -66), (500, 800, -60), (478, 850, -50), (440, 866, -44)], 22), ([(530, 790, 40), (500, 840, 50), (448, 852, 48), (424, 886, 42), (438, 912, 40)], 13)]
    for i, (L, w) in enumerate(W):
        L = spline(at.line(L), n=29); z = np.linspace(0, 1, 29); lay(f"wisp{i}", L, np.maximum(w * U * np.sin(np.pi * np.clip(0.18 + z * 0.82, 0, 1)) ** 0.9 * (1 - z * 0.45), 0.0009), pal["smoke"], pal["smokelt"], pal["smoke"], 0.55, 9)
    rs = np.random.RandomState(4)
    for i, (x, y, t) in enumerate(((448, 812, 50), (420, 872, 44), (404, 918, 40), (640, 930, 30), (664, 830, 40), (706, 900, -30), (744, 760, 30), (772, 800, 20), (780, 716, 20), (520, 984, 14), (618, 700, 70), (470, 764, 70), (560, 880, 52), (612, 962, 20), (386, 890, 30))):               # crumbs of the dark adrift
        g = rs.uniform(3.5, 7.5); k.add(f"crumb{i}", outward(ell(at(x, min(y, 970), t), np.array((g, g, g * rs.uniform(0.7, 1.5))) * U, rot=(rs.uniform(0, 90), rs.uniform(0, 90), 0), sub=1)), pal["smokedk"], "tail", fuse=False)


def add_twigs(k, at, pal):
    U = at.U; low = trail(at); rs = np.random.RandomState(6); face = unit(*(TOWARD + UP * 0.2))
    def twig(name, L, leaves, share):
        c = c_.Bunch(); P = spline(at.line(L), n=25); c.stalk(P[::3], [4.2 * U, 4 * U, 3.8 * U, 3.4 * U, 3 * U, 2.6 * U, 2.2 * U, 1.8 * U, 1.2 * U], pal["leafdk"], seg=6, per=2)
        for q, side, g in leaves:
            i = int(q * 24); d = unit(*(P[min(i + 1, 24)] - P[max(i - 1, 0)])); s = np.cross(d, face) * side; e = P[i] + (d * 0.4 + s * 0.8) * 14 * U; c.stalk([P[i], e], 1.8 * U, pal["leafdk"], seg=5, per=2); c.leaf(e, d * 0.6 + s * 0.8 - UP * 0.5, 34 * U * g, 19 * U * g, pal["leaf"], pal["leafdk"], face=face + rs.normal(0, 0.2, 3), curl=0.2, fold=0.3, n=5)
        c.put(k, name, "body", share=share)
    twig("twigR", [(566, 462, 104), (588, 508, 112), (622, 552, 114), (658, 576, 106), (690, 588, 92), (720, 602, 76)], ((0.16, -1, 0.8), (0.3, -1, 1.1), (0.36, 1, 0.8), (0.5, -1, 1.25), (0.56, 1, 0.9), (0.7, -1, 1.2), (0.84, 1, 0.9), (0.98, -1, 0.9)), low)
    twig("twigR2", [(600, 520, 114), (606, 560, 118), (598, 600, 118), (606, 632, 118)], ((0.3, 1, 0.9), (0.55, -1, 1.0), (0.98, 1, 1.0)), low)
    twig("twigL", [(382, 590, 92), (360, 636, 100), (344, 682, 100), (340, 730, 96), (352, 776, 92)], ((0.12, -1, 1.0), (0.3, 1, 0.9), (0.45, -1, 1.2), (0.6, 1, 1.0), (0.72, -1, 1.2), (0.86, 1, 1.1), (0.98, -1, 1.0)), low); c = c_.Bunch()
    for x, y, t, g in ((466, 700, 92, 1.1), (612, 800, 72, 1.1), (540, 884, 62, 1.0), (684, 884, 30, 1.2), (442, 930, 40, 1.1), (338, 826, 60, 0.9)):                                                               # leaves blown along in the smoke
        c.leaf(at(x, y, t), unit(*(rs.normal(0, 1, 3) * (1, 0.5, 1) + RIGHT * 0.4)), 34 * U * g, 20 * U * g, pal["leaf"], pal["leafdk"], face=face, curl=0.3, fold=0.35, n=5)
    c.put(k, "blown", "tail")


def strigoion(src, out, pal=PALE, own=None):
    k = Kit(src, coat="cloth"); at = AT; H = H0
    add_skull(k, H, pal); tree = m.tree_of(k._fuse(0.0046, 2)); add_face(k, H, tree, pal); add_hood(k, at, pal); add_hair(k, at, pal); add_clothes(k, at, pal); add_sleeves(k, at, pal); add_arms(k, at, pal); add_smoke(k, at, pal); add_twigs(k, at, pal)
    if own:
        own(k, at, pal)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; C = np.tile(srgb(pal["face"]), (len(P), 1)); f = smoothstep(-0.02, -0.16, q[:, 1]); C = mix(C, pal["facedk"], smoothstep(0.4, 0.62, q[:, 2]) * 0.4)
        for s in (1, -1):
            C = mix(C, pal["facedk"], smoothstep(0.17, 0.05, np.linalg.norm((q - (0.24 * s, -0.33, -0.27)) * (0.9, 0.7, 0.75), axis=1)) * 0.95); e = np.linalg.norm((q - (0.2 * s, -0.42, 0.03)) * (0.8, 0.4, 1.12), axis=1); C = mix(C, pal["socket"], smoothstep(0.215, 0.125, e))
        C = mix(C, pal["skin"], smoothstep(-0.6, -0.68, q[:, 2])); return mix(C, pal["skin"], (1 - f) * smoothstep(-0.2, -0.4, q[:, 2]))
    u_.build(k, skin, voxel=0.0046, smooth=2, band=0.006, wband=0.03)
    eyes(k, H, pal)
    k.export(out)


if __name__ == "__main__":
    strigoion(*args())
