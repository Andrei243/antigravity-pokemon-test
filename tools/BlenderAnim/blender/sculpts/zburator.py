# Zburator, the night flyer (Carpathia No. 10179), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zburator.py -- <the export's Zburator.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10179-Zburator.jpg) and its brief (CP-dex-4, "179. Zburator: the
# night flyer"): a firebird climbing through the night. A slender body of coal split by glowing cracks, on a long neck a
# small proud head of orange flame with a hooked beak and a gold eye, white-hot fire streaming back off its crown; two
# long wings raised and cupped, coal at the arm, dark ember feathers under it and then flame, gold where it leaves the
# arm and red at its points; dark legs trailing with fire at the ankles and claws that glow; and from its rump the
# comet's tail, a broad river of flame that falls, runs back under it and curls up at its end, glowing stones carried in
# it. The sparks and stars in the air are a drawn effect and are left out.
#
# The picture looks to the right and the game shows a model looking to the left, so it is laid out on the picture
# mirrored: at(px, py, t) is the place that the game's front camera sees at the picture's (px, py), t nearer to it. The
# skeleton has a body, two wings, a tail and a head and no legs, so the legs go with the body. Heights are taken from the
# body's joint, so the Tale Form, whose skeleton stands a little higher, needs nothing moved. zburatortale.py takes
# Place, PALE and flame from here, and hands the base its own palette.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spline, outward, sibling, args

m = sibling("murgila")                       # its tint, build, Head and steady
fire = sibling("pyrevant")                   # its plume
Dress = sibling("maiastra").Dress
lay_eyes = sibling("pincerex").lay_eyes
stone = sibling("zburel").stone
held = sibling("furtunaur").held             # a long wing kept in the game's cell as it beats
ramp, mix = m.ramp, m.mix

TOWARD, RIGHT, UP = np.array([0.522, -0.853, 0.0]), np.array([0.853, 0.522, 0.0]), np.array([0, 0, 1.0])
U = 0.00098
PALE = dict(coal="#3E3533", dark="#2A2322", ridge="#5C4A44", crack="#FF9A2A", crackglow="#FF7A1E", claw="#F08A2C",
            covert=("#46211C", "#6E2C20", "#C8481C"), edge="#F07A22", face="#FA8E26", facelt="#FFB23E", beak="#E9A648", iris="#FFCE4A", ink="#2A1410", stone="#8E3A1C")
# fire, along it from its root: at its edges and down its middle
QUILL = [(0, "#FFC21E"), (0.3, "#FDA51E"), (0.6, "#F7761E"), (1, "#EE4520")]
QUILLH = [(0, "#FFE264"), (0.4, "#FFD23A"), (0.7, "#FFA02A"), (1, "#F65A20")]
WHITE = [(0, "#FFF3AE"), (0.4, "#FFE56A"), (0.75, "#FFCB3C"), (1, "#F9A72A")]
WHITEH = [(0, "#FFFEF0"), (0.6, "#FFF9CC"), (1, "#FFE67A")]
RIVER = [(0, "#FFC030"), (0.25, "#F8981E"), (0.6, "#F2711E"), (1, "#EC4A20")]
RIVERH = [(0, "#FFE874"), (0.4, "#FFD23A"), (0.75, "#FFB02C"), (1, "#F4641E")]
LEAF = ((0, 0.42), (0.18, 0.78), (0.42, 1), (0.66, 0.86), (0.85, 0.46), (1, 0.02))


class Place:
    """The picture laid over the skeleton: its (700, 540) is the body's joint."""

    def __init__(self, k):
        self.z = float((k.arm.matrix_world @ k.arm.data.bones["body"].head_local)[2])

    def __call__(self, px, py, t=0.0):
        return RIGHT * (700 - px) * U + TOWARD * t + UP * (self.z + (540 - py) * U)

    def line(self, pts, dt=0.0):
        return [self(x, y, (q[0] if q else 0) + dt) for x, y, *q in pts]


def flame(d, at, name, bone, pts, half, stops=QUILL, heart=QUILLH, dt=0.0, n=15, thick=0.02, shape=LEAF, dark=0.1, face=None, glow=None):
    fire.plume(d, name, bone, at.line(pts, dt), half * U, stops, face=TOWARD + UP * 0.1 if face is None else face, thick=thick, dark=dark, n=n, shape=shape, heart=heart, cool=0.12, glow=glow)


# ==== the wings ====================================================================================================================
# the near wing: its arm, and every feather of flame from its root on the arm to its point, with its half width
ARM = [(672, 462, 0.03), (606, 402, 0.07), (536, 326, 0.1), (478, 276, 0.115), (402, 250, 0.12), (326, 228, 0.118)]
QUILLS = [([(420, 256, 0.118), (296, 214, 0.118), (196, 152, 0.112), (133, 70, 0.1)], 29), ([(424, 276, 0.112), (280, 266, 0.116), (172, 234, 0.112), (102, 180, 0.1)], 32), ([(428, 300, 0.118), (296, 316, 0.122), (196, 312, 0.116), (118, 290, 0.104)], 32),
          ([(444, 326, 0.112), (332, 368, 0.118), (246, 386, 0.114), (166, 375, 0.102)], 31), ([(466, 350, 0.116), (386, 420, 0.12), (326, 452, 0.114), (264, 450, 0.102)], 29), ([(494, 374, 0.108), (446, 444, 0.112), (424, 486, 0.106), (384, 489, 0.096)], 27),
          ([(526, 398, 0.1), (492, 470, 0.104), (468, 508, 0.098), (414, 516, 0.088)], 26), ([(560, 424, 0.086), (538, 490, 0.09), (512, 526, 0.086), (464, 538, 0.076)], 24), ([(596, 446, 0.07), (584, 502, 0.074), (566, 532, 0.07), (524, 545, 0.062)], 22), ([(630, 462, 0.052), (630, 500, 0.054), (618, 526, 0.052), (578, 548, 0.046)], 20)]
# the far wing, seen from its edge
FARM = [(768, 458, -0.05), (808, 398, -0.09), (838, 320, -0.115), (862, 240, -0.125), (876, 170, -0.125)]
FQUILLS = [([(866, 220, -0.125), (884, 170, -0.13), (886, 128, -0.13), (868, 85, -0.125)], 19), ([(858, 236, -0.12), (892, 226, -0.128), (910, 196, -0.13), (912, 150, -0.13)], 19), ([(850, 268, -0.124), (892, 284, -0.132), (912, 252, -0.134), (916, 204, -0.132)], 21), ([(842, 300, -0.118), (884, 332, -0.128), (900, 316, -0.13), (908, 278, -0.13)], 21),
           ([(832, 334, -0.114), (862, 380, -0.124), (884, 372, -0.128), (894, 338, -0.128)], 21), ([(820, 368, -0.106), (840, 420, -0.116), (862, 420, -0.12), (876, 388, -0.12)], 20), ([(806, 402, -0.094), (816, 456, -0.106), (842, 462, -0.11), (858, 434, -0.112)], 19), ([(790, 432, -0.08), (792, 486, -0.09), (816, 488, -0.096), (834, 468, -0.098)], 17)]


def wing(d, at, pal, tag, bone, arm, quills, r, size, away):
    """An arm of coal, a fan of flame under it, and two rows of dark ember feathers over their roots on both faces."""
    A = spline(at.line(arm), n=41); rr = np.interp(np.linspace(0, 1, 11), np.linspace(0, 1, len(r)), r) * U
    P, F = tube(A[::4], rr, seg=12, per=3)
    d.add(f"{tag}arm", outward((P, F)), None, bone, tint=mix(np.tile(srgb(pal["coal"]), (len(P), 1)), pal["ridge"], smoothstep(0.2, 0.9, np.cos(P[:, 2] * 90 + P[:, 0] * 60)) * 0.5), fuse=False, surface="leaf")
    S = spline([tuple(p) for p in arm], n=41)                                       # the arm on the picture: every feather starts from it
    quills = [([tuple(S[int((0.94 - 0.86 * i / (len(quills) - 1)) * 40)])] + L[(1 if tag == "f" else 0):], w) for i, (L, w) in enumerate(quills)]
    for i, (L, w) in enumerate(quills):
        flame(d, at, f"{tag}quill{i}", bone, L, w, dt=0.004 * (-1) ** i, n=21, thick=0.016, shape=((0, 0.5), (0.2, 0.8), (0.45, 1), (0.68, 0.86), (0.86, 0.46), (1, 0.02)))
        # a lick that leaves its trailing edge on the way
        Q = spline([(*p,) for p in L], n=21); t = Q[12] - Q[8]; t = t / np.linalg.norm(t[:2]); s = np.array([-t[1], t[0], 0]) * away; ln = np.linalg.norm(np.diff(Q[:, :2], axis=0), axis=1).sum() * 0.3; o = Q[10] + s * w * 0.35
        flame(d, at, f"{tag}lick{i}", bone, [o, o + t * ln * 0.4 + s * w * 0.45, o + t * ln * 0.75 + s * w * 0.62, o + t * ln * 1.05 + s * w * 0.95], w * 0.42, [(0, "#F98A1E"), (1, "#F0521E")], [(0, "#FFB82A"), (1, "#F56A1E")], n=9, thick=0.013)
    lo, mid, hi = pal["covert"]
    for row, (n, reach, w, off, c) in enumerate(((9, 100, 24, 0.0125, [(0, lo), (0.5, mid), (0.85, hi), (1, pal["edge"])]), (8, 58, 22, 0.0195, [(0, pal["dark"]), (0.6, lo), (1, mid)]))):
        for i in range(n):
            q = 0.86 - 0.72 * i / (n - 1); p = A[int(q * 40)]
            j = np.interp(i / (n - 1), np.linspace(0, 1, len(quills)), np.arange(len(quills))); a, b = (at.line(quills[int(v)][0]) for v in (math.floor(j), math.ceil(j))); e = (a[1] - a[0]) * (1 - j % 1) + (b[1] - b[0]) * (j % 1)
            e = e / np.linalg.norm(e) * reach * U * size; root = p + UP * 0.004; w_ = w * (1 if tag == "w" else 0.8)
            for sg in (1, -1):
                L = [root + TOWARD * off * sg, root + e * 0.4 + TOWARD * (off + 0.003) * sg, root + e * 0.8 + TOWARD * off * sg, root + e * 1.12 + UP * 0.006 + TOWARD * off * 0.7 * sg]
                fire.plume(d, f"{tag}covert{row}{i}{sg}", bone, L, w_ * U, c, face=TOWARD * sg + UP * 0.15, thick=0.012, dark=0.2, n=9, shape=fire_shape, heart=[(0, lo), (0.55, mid), (0.9, pal["edge"]), (1, "#FFB02C")] if row == 0 else [(0, pal["dark"]), (0.7, mid), (1, hi)])
    return A


fire_shape = ((0, 0.5), (0.2, 0.86), (0.5, 1), (0.75, 0.74), (0.92, 0.32), (1, 0.02))


# ==== the body =====================================================================================================================
def add_body(d, at, pal):
    k = d.k; c = pal["coal"]
    part = lambda name, s, bone="body": k.add(name, s, c, bone, surface="leaf")
    part("trunk", tube(at.line([(738, 402, 0.0), (728, 452, 0.004), (712, 508, 0.004), (676, 560, 0.0), (628, 598, -0.004)]), np.array([42, 62, 68, 58, 40]) * U, seg=18, per=5))
    part("breast", ell(at(734, 478, 0.012), np.array([54, 62, 70]) * U))
    part("rump", ell(at(612, 604, -0.004), np.array([36, 40, 32]) * U), "tail")
    part("neck", tube(at.line([(736, 420, 0.0), (738, 384, 0.0), (728, 350, 0.0), (728, 322, 0.0)]), np.array([44, 34, 29, 32]) * U, seg=16, per=5), "head")
    for q in ((676, 456, 0.036), (766, 452, -0.046)):
        part(f"shoulder{q[0]}", ell(at(*q), np.array([40, 42, 40]) * U))
    # the legs: thigh, a shank bent back at the hock, a foot of three claws and a spur
    for nm, thigh, hock, foot, toes, spur in (("near", (630, 606, 0.036), (604, 688, 0.044), (658, 798, 0.058), ((650, 846), (682, 858), (700, 832)), (622, 812)), ("far", (694, 606, -0.034), (656, 662, -0.044), (736, 732, -0.05), ((740, 778), (766, 782), (774, 756)), (706, 748))):
        T = thigh[2]
        part(f"thigh{nm}", tube(at.line([(thigh[0] + 6, thigh[1] - 34, T * 0.8), thigh, ((thigh[0] + hock[0]) / 2, (thigh[1] + hock[1]) / 2 + 6, T), hock]), np.array([42, 45, 32, 18]) * U, seg=14, per=4))
        P, F = tube(at.line([hock, ((hock[0] + foot[0]) / 2 - 2, (hock[1] + foot[1]) / 2 + 2, foot[2]), foot]), np.array([18.5, 14, 15.5]) * U, seg=12, per=5)
        k.add(f"shank{nm}", outward((P, F)), pal["dark"], "body", fuse=False, surface="scales")
        for i, (x, y) in enumerate((*toes, spur)):
            f = np.array(foot); tip = np.array([x, y, foot[2] + (-0.026, 0.0, 0.026, 0.0)[i]]); b = f * 0.45 + tip * 0.55 + (6 if i < 3 else 0, -10 if i < 3 else -6, 0)
            k.add(f"toe{nm}{i}", outward(tube(at.line([f, b, tip]), np.array([14, 13, 9.5]) * U, seg=10, per=3)), pal["dark"], "body", fuse=False, surface="scales")
            e = tip - b; e = e / np.linalg.norm(e[:2])
            k.add(f"claw{nm}{i}", outward(tube(at.line([tip - e * 3, tip + e * 13 + (0, 3, 0), tip + e * 26 + (-6 if i < 3 else 0, 8, 0)]), np.array([10.5, 7.5, 1.2]) * U, seg=8, per=3)), pal["claw"], "body", fuse=False, surface="shell", glow="#F0702A")
        x, y, t = foot
        for i, (pts, w) in enumerate((([(x - 4, y - 10, t + 0.012), (x - 30, y - 14, t + 0.018), (x - 48, y - 30, t + 0.016), (x - 60, y - 54, t + 0.01)], 13), ([(x - 6, y - 22, t + 0.006), (x - 24, y - 34, t + 0.006), (x - 30, y - 52, t + 0.004), (x - 28, y - 74, t)], 9), ([(x + 4, y - 18, t - 0.014), (x - 18, y - 22, t - 0.02), (x - 36, y - 32, t - 0.02), (x - 44, y - 56, t - 0.018)], 11))):
            flame(d, at, f"ankle{nm}{i}", "body", pts, w, n=9, thick=0.013)
    # flames that stand off the shoulders and the root of the neck
    for i, (pts, w) in enumerate((([(690, 440, 0.05), (660, 420, 0.054), (644, 396, 0.05), (632, 362, 0.044)], 15), ([(712, 432, 0.044), (688, 408, 0.05), (672, 398, 0.046), (662, 372, 0.04)], 12), ([(664, 462, 0.066), (640, 440, 0.072), (628, 426, 0.07), (618, 400, 0.066)], 11),
                                  ([(700, 440, -0.05), (672, 420, -0.056), (660, 398, -0.054), (650, 366, -0.05)], 15), ([(722, 432, -0.044), (700, 410, -0.05), (690, 394, -0.05), (684, 368, -0.046)], 12), ([(772, 470, 0.02), (786, 444, 0.02), (782, 424, 0.016), (774, 398, 0.012)], 9))):
        flame(d, at, f"collar{i}", "body", pts, w, n=11, thick=0.016)


def cracks(k, at, pal):
    """Lines of fire split open in the coal, laid on the skin as each of the two cameras meets it."""
    P, F = k._fuse(0.0085, 3); tree = BVHTree.FromPolygons(P.tolist(), [list(f) for f in F])
    LINES = [([(708, 420), (728, 438), (742, 462), (762, 486), (776, 458), (784, 436)], 8.5, 1), ([(744, 496), (734, 520), (750, 540), (742, 566), (764, 546), (786, 512)], 9, 1), ([(742, 464), (730, 484), (744, 498)], 7, 1), ([(690, 474), (700, 500), (690, 520), (704, 548)], 6.5, 1), ([(700, 370), (716, 392), (712, 410)], 6, 1), ([(742, 352), (752, 376)], 5, 1),
             ([(604, 574), (618, 596), (612, 616), (626, 640)], 7.5, 1), ([(640, 580), (630, 600), (642, 618)], 6, 1), ([(664, 540), (656, 562), (668, 584)], 5.5, 1),
             ([(690, 450), (704, 486), (690, 512), (706, 548), (694, 574)], 8.5, -1), ([(704, 486), (728, 498), (742, 526)], 7, -1), ([(690, 512), (668, 522), (656, 546)], 7, -1), ([(712, 380), (726, 402), (718, 426)], 6.5, -1), ([(690, 590), (680, 612), (692, 636)], 7, -1), ([(636, 582), (650, 598), (642, 620)], 6, -1), ([(748, 440), (758, 470), (748, 494)], 6.5, -1)]
    for i, (pts, r, sg) in enumerate(LINES):
        L = []
        for x, y in np.array(spline([(*p, 0) for p in pts], n=max(9, 4 * len(pts))))[:, :2]:
            h = tree.ray_cast(Vector(at(x, y, 0.4 * sg)), Vector(-TOWARD * sg))
            if h[0] is not None:
                L.append(np.array(h[0]) + TOWARD * sg * 0.0012)
        if len(L) < 4 or np.linalg.norm(np.diff(L, axis=0), axis=1).max() > 0.05:
            print("DBG a crack lost", i, len(L)); continue
        r *= 0.82; q = np.linspace(0, 1, len(L)); q = np.clip(np.minimum(q / 0.25, (1 - q) / 0.3), 0.12, 1) * (1 + 0.2 * np.sin(q * 17 + i))
        k.add(f"crack{i}", outward(tube(L, r * U * q, seg=6, per=1)), pal["crack"], "head" if np.mean([p[1] for p in pts]) < 400 else "body", fuse=False, glow=pal["crackglow"])


# ==== the head =====================================================================================================================
def add_head(d, at, pal):
    H = m.Head(at(734, 306, 0.002), 4, 24 + 16, 1.12); k = d.k; put = H.put
    k.add("skull", put(ell((0, 0.004, 0.004), (0.043, 0.054, 0.043))), pal["face"], "head", surface="skin")
    k.add("cheeks", put(ell((0, -0.018, -0.014), (0.036, 0.04, 0.029))), pal["facelt"], "head", surface="skin")
    k.add("beak", outward(put(tube([(0, -0.034, -0.002), (0, -0.068, 0.0), (0, -0.096, -0.012), (0, -0.106, -0.034), (0, -0.101, -0.047)], [0.022, 0.0185, 0.0125, 0.0065, 0.001], seg=16, per=5))), pal["beak"], "head", fuse=False, surface="shell")
    k.add("jaw", outward(put(tube([(0, -0.032, -0.022), (0, -0.062, -0.0235), (0, -0.084, -0.0225)], [0.015, 0.011, 0.002], seg=12, per=4))), "#B9742E", "head", fuse=False, surface="shell")
    for s in (1, -1):
        k.add(f"brow{s}", outward(put(hull([(0.012 * s, -0.052, 0.014), (0.028 * s, -0.045, 0.017), (0.043 * s, -0.012, 0.024), (0.046 * s, 0.012, 0.034), (0.034 * s, -0.036, 0.026), (0.04 * s, -0.004, 0.034)]))), pal["face"], "head", fuse=False, surface="skin")
    # feathers of the face drawn back into flame
    for i, (pts, w) in enumerate((([(752, 286, 0.026), (716, 264, 0.03), (688, 246, 0.026), (664, 212, 0.018)], 15), ([(766, 278, 0.02), (742, 256, 0.026), (720, 250, 0.022), (704, 232, 0.016)], 12), ([(736, 304, 0.036), (700, 296, 0.04), (672, 290, 0.034), (648, 264, 0.026)], 13), ([(724, 326, 0.036), (694, 326, 0.038), (672, 318, 0.034), (656, 300, 0.028)], 11),
                                  ([(752, 286, -0.026), (716, 264, -0.03), (688, 246, -0.028), (664, 212, -0.022)], 15), ([(736, 304, -0.034), (700, 296, -0.04), (672, 290, -0.036), (648, 264, -0.03)], 13), ([(724, 326, -0.034), (694, 326, -0.038), (672, 318, -0.034), (656, 300, -0.03)], 11), ([(782, 274, 0.0), (770, 250, 0.004), (762, 244, 0.004), (748, 222, 0.004)], 9))):
        flame(d, at, f"mask{i}", "head", pts, w, [(0, pal["face"]), (0.6, "#F47A1E"), (1, "#EE5A1E")], [(0, pal["facelt"]), (1, "#F9861E")], n=11, thick=0.015)
    # and the white fire that streams off the crown
    for i, (pts, w) in enumerate((([(748, 276, 0.0), (690, 216, 0.0), (632, 178, 0.004), (596, 120, 0.006), (550, 104, 0.004), (508, 74, 0.0)], 40), ([(764, 272, 0.012), (738, 212, 0.016), (706, 172, 0.018), (672, 164, 0.016), (655, 126, 0.012)], 34), ([(780, 274, 0.004), (784, 224, 0.006), (762, 186, 0.008), (732, 164, 0.008), (706, 122, 0.006)], 31), ([(784, 278, -0.006), (802, 244, -0.008), (796, 224, -0.008), (780, 200, -0.006)], 17),
                                  ([(728, 288, 0.014), (664, 248, 0.022), (606, 216, 0.022), (576, 190, 0.018), (556, 160, 0.014)], 31), ([(716, 306, 0.006), (656, 284, 0.01), (600, 252, 0.01), (570, 246, 0.008), (538, 202, 0.004)], 28), ([(712, 330, 0.0), (672, 326, 0.004), (628, 306, 0.004), (600, 296, 0.002), (566, 282, 0.0)], 22), ([(708, 344, 0.0), (690, 352, 0.002), (668, 344, 0.002), (640, 330, 0.0)], 13),
                                  ([(748, 278, -0.02), (700, 226, -0.026), (650, 200, -0.026), (610, 160, -0.022), (588, 128, -0.018)], 34), ([(728, 294, -0.02), (668, 262, -0.028), (612, 236, -0.026), (572, 218, -0.02)], 30), ([(770, 272, -0.016), (752, 210, -0.02), (722, 180, -0.02), (690, 150, -0.016)], 31))):
        flame(d, at, f"crest{i}", "head", pts, w, WHITE, WHITEH, n=17, thick=0.028, dark=0.04, shape=((0, 0.5), (0.2, 0.9), (0.45, 1), (0.7, 0.66), (0.88, 0.34), (1, 0.02)), glow="#FFD04A")
    return H


# ==== the tail =====================================================================================================================
TAIL = [([(612, 602, -0.004), (536, 668, -0.012), (454, 764, -0.016), (356, 834, -0.014), (250, 850, -0.01), (152, 794, -0.006), (102, 698, -0.006), (106, 598, -0.012)], 62, ((0, 0.42), (0.14, 0.86), (0.32, 1), (0.55, 0.84), (0.72, 0.82), (0.86, 0.5), (1, 0.02))),
        ([(600, 632, 0.012), (552, 728, 0.014), (478, 822, 0.012), (384, 880, 0.01), (284, 896, 0.008), (206, 872, 0.006)], 36, LEAF), ([(590, 606, 0.01), (500, 640, 0.016), (430, 690, 0.014), (352, 724, 0.006)], 26, LEAF), ([(574, 630, 0.022), (470, 698, 0.028), (394, 752, 0.024), (308, 778, 0.014)], 27, LEAF), ([(588, 650, 0.026), (556, 722, 0.028), (536, 780, 0.024), (506, 832, 0.016)], 20, LEAF),
        ([(572, 614, -0.03), (520, 626, -0.032), (516, 632, -0.03), (488, 624, -0.026)], 13, LEAF), ([(262, 884, 0.012), (176, 848, 0.014), (118, 780, 0.01), (78, 704, 0.002)], 26, LEAF), ([(350, 846, 0.02), (290, 826, 0.024), (256, 800, 0.022), (240, 764, 0.016)], 20, LEAF), ([(250, 846, 0.024), (212, 800, 0.028), (192, 752, 0.024), (184, 696, 0.016)], 23, LEAF), ([(372, 884, 0.02), (430, 884, 0.022), (464, 868, 0.02), (496, 842, 0.014)], 16, LEAF),
        ([(320, 896, 0.0), (252, 912, 0.0), (206, 908, 0.0), (156, 884, 0.0)], 13, LEAF), ([(180, 800, 0.02), (140, 746, 0.024), (124, 690, 0.02), (118, 640, 0.012)], 17, LEAF),
        ([(588, 632, -0.036), (500, 716, -0.044), (410, 800, -0.042), (310, 826, -0.036), (232, 798, -0.03), (200, 726, -0.026)], 38, LEAF), ([(586, 616, -0.04), (490, 660, -0.048), (410, 712, -0.046), (330, 752, -0.036)], 27, LEAF), ([(300, 870, -0.034), (200, 838, -0.036), (136, 770, -0.034), (92, 716, -0.028)], 30, LEAF), ([(570, 680, -0.04), (520, 770, -0.044), (450, 838, -0.04), (430, 884, -0.032)], 24, LEAF)]


def add_tail(d, at, pal):
    for i, (P, w, shape) in enumerate(TAIL):
        flame(d, at, f"tail{i}", "tail", P, w, RIVER, RIVERH, n=33 if i == 0 else 19, thick=0.034 if i == 0 else 0.022, shape=shape)
    for i, (x, y, t, r) in enumerate(((212, 828, 0.034, 20), (410, 822, 0.03, 20), (334, 880, 0.026, 17), (138, 826, 0.024, 18), (146, 694, 0.01, 19), (300, 800, -0.05, 20), (470, 742, -0.056, 20), (170, 800, -0.048, 18))):
        d.k.add(f"stone{i}", outward(stone(at(x, y, t), r * U, 20 + i)), pal["stone"], "tail", fuse=False, surface="shell")


ALMOND = [(-1.0, -0.3), (-0.55, 0.3), (0.0, 0.56), (0.55, 0.62), (1.06, 0.62), (0.9, 0.05), (0.45, -0.52), (-0.1, -0.66), (-0.65, -0.58)]


def flight(k, pal, at):
    """All of it on a kit: what the Tale Form builds on too."""
    d = Dress(k, 0)
    add_body(d, at, pal)
    H = add_head(d, at, pal)
    cracks(k, at, pal)
    wing(d, at, pal, "w", "wingR", ARM, QUILLS, (40, 33, 28, 24, 13, 2), 1.0, 1)
    flame(d, at, "spur", "wingR", [(486, 288, 0.12), (476, 266, 0.122), (466, 256, 0.12), (460, 238, 0.116)], 10, [(0, pal["coal"]), (0.6, pal["covert"][1]), (1, pal["edge"])], [(0, pal["coal"]), (1, pal["edge"])], n=9)
    flame(d, at, "lead", "wingR", [(376, 246, 0.124), (302, 206, 0.126), (252, 166, 0.12), (230, 114, 0.112)], 15, n=13)
    wing(d, at, pal, "f", "wingL", FARM, FQUILLS, (38, 30, 24, 18, 7), 0.62, -1)
    # fire in the coal of each arm
    for tag, arm, bone, sg in (("w", ARM, "wingR", 1), ("w_", ARM, "wingR", -1), ("f", FARM, "wingL", 1), ("f_", FARM, "wingL", -1)):
        A = spline(at.line(arm), n=41); r = np.interp(np.linspace(0, 1, 41), np.linspace(0, 1, 6), (40, 34, 30, 27, 19, 6)) * U * (1 if tag[0] == "w" else 0.92)
        for i, (a, b) in enumerate(((5, 13), (15, 22), (24, 31))):
            q = np.arange(a, b + 1); L = [A[j] + TOWARD * sg * r[j] * 0.93 + UP * r[j] * 0.28 * math.sin(j * 1.9) for j in q]; e = np.linspace(0, 1, len(q))
            k.add(f"{tag}vein{i}", outward(tube(L, 6 * U * np.clip(np.minimum(e, 1 - e) / 0.3, 0.12, 1), seg=6, per=1)), pal["crack"], bone, fuse=False, glow=pal["crackglow"])
    add_tail(d, at, pal)
    return H


def zburator(src, out, pal=PALE):
    k = Kit(src, coat="leaf")
    at = Place(k)
    H = flight(k, pal, at)
    def skin(P, C):
        n = (np.sin(61 * P[:, 0] + 2 * np.sin(47 * P[:, 2])) + np.sin(53 * P[:, 2] + 2 * np.sin(59 * P[:, 1]))) / 2
        coal = np.linalg.norm(C - srgb(pal["coal"]), axis=1) < 0.02
        D = mix(mix(C, pal["ridge"], smoothstep(0.2, 0.9, n) * 0.5), pal["dark"], smoothstep(-0.2, -0.9, n) * 0.6)
        return np.where(coal[:, None], D, C)
    m.build(k, skin, voxel=0.0075, smooth=4, band=0.008, wband=0.04)
    E = [(m.steady(k, H.at(0.0385 * s, -0.024, 0.009), H.way(0.84 * s, -0.54, 0.08), reach=0.0026), H.way(0.84 * s, -0.54, 0.08)) for s in (1, -1)]
    def eye(u, v):
        C = ramp(np.clip((v + 0.7) / 1.4, 0, 1), [(0, "#FFF0A0"), (0.5, pal["iris"]), (1, "#D97A1C")])
        C[np.hypot((u + 0.1) / 0.3, (v - 0.02) / 0.5) < 1] = srgb(pal["ink"])
        C[np.hypot((u - 0.06) / 0.15, (v - 0.22) / 0.18) < 1] = srgb("#FFFBEA")
        return C
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0245, 0.0205), ALMOND, eye, pal["face"], pal["ink"], rimwide=1.28, shut=1.0, line=0.18, rings=24, segs=72))
    held(k, {"wingR": (0.14, 0.64, 0.78), "wingL": (0.12, 0.42, 0.35)})
    k.export(out)


if __name__ == "__main__":
    zburator(*args())
