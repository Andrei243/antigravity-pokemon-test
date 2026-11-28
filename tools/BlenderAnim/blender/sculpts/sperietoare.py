# Sperietoare (No. 10230, Carpathia, Grass/Ghost), sculpted from nothing on the skeleton and clips of the game's own
# export:
#   blender --background --factory-startup --python sculpts/sperietoare.py -- <the export's Sperietoare.glb> <out.glb>
#
# From the picture (docs/art/reference/gemini/carpathia/10230-Sperietoare.jpg) and the brief (CP-dex-4b-towns-more.md,
# "230. Sperietoare: a scarecrow"): a scarecrow of the maize fields. A head of straw whose face is deep shadow under a
# battered wide straw hat with a dark band, two glowing amber pinpricks for eyes, locks of straw hanging round it from
# under the brim and a tuft of straw at its collar. An old embroidered shirt (the ie), off-white, a red placket edged
# in black down its chest and red bands on the shoulders, its hem and its sleeves torn into hanging rags; the sleeves
# hang from a crooked wooden pole of arms, the crossbar, its +X end forked. A rope belt with a knot and an ear of maize
# tucked in it on the +X side; a skirt of straw below. Two legs of bound straw tied at the ankles, a green maize vine
# wound round each and a maize ear on it, ending in root feet splayed on the ground; between them the wooden post it
# is mounted on. Three dark crows perch calmly on the crossbar (the picture's two on the viewer's left, one on the
# right: here two on +X, where the front camera sees them, one at -X).
#
# The crossbar is kept in its T as the picture draws it, since it IS the scarecrow (not arms), drooping and swept a
# little forward, and shorter than the picture's (0.77 of the height across, built 0.78 with the crows; the export's
# 1.25 drawn by the old sculpt): the height still sets the game's square, so the body is not drawn smaller (board check
# printed). Each half of the crossbar, its sleeve and its crows go on that side's arm bone from the joint.
#
# Skeleton: root, body (0, 0, 0.75), armL/armR (-+0.12, 0, 0.86), head (0, 0, 0.93), legL/legR (-+0.07, 0, 0.42).
#
# Reference ratios (picture): hat and head 0.21 of the height (built 0.23); the brim 0.33 of the height across (built
# 0.36); the shirt's shoulders 0.26 of the height across (built 0.27); shirt and skirt 0.39 of the height tall (built
# 0.38); the legs 0.40 of the height (built 0.42); a crow 0.09 of the height (built 0.10).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, slab, lathe, ring_band, outward, srgb, inside, unit, tri, eye_look,
                       smoothstep, args)

SHIRT, SHIRT_DK = "#E9E2CE", "#CFC6AE"
RED, BLACK = "#B3302C", "#2A1C18"
STRAW, STRAW_DK, STRAW_LT = "#D3AE5C", "#A9873F", "#E2C67C"
HAT, HAT_DK, BAND = "#C7A563", "#A8864A", "#6E5034"
FACE = "#2B2016"
WOOD, WOOD_DK = "#7A5A3C", "#5E4430"
ROPE = "#CDB37C"
VINE, LEAF = "#6E8A3C", "#87A04A"
CORN, CORN_DK = "#E8C24A", "#C99A2C"
CROW, CROW_DK, BEAK = "#474A5A", "#33353F", "#6C6E76"
GLOW, GLOW_LT = "#FFB43A", "#FFF2B0"

HEAD = np.array([0.0, -0.012, 1.005])
HR = np.array([0.112, 0.1, 0.118])
EYE_X, EYE_Z = 0.04, 1.0
TORSO = np.array([0.0, 0.0, 0.775])
TR = np.array([0.15, 0.105, 0.175])


def bar(k):
    """The crossbar, a half on each arm bone, drooping and swept a little forward; the +X end forked."""
    for s in (1, -1):
        bone = "armR" if s > 0 else "armL"
        pts = [(0.0, 0.0, 0.89), (s * 0.18, -0.03, 0.885), (s * 0.34, -0.07, 0.865), (s * 0.45, -0.1, 0.85)]
        k.add(f"bar{s}", outward(tube(pts, [0.03, 0.03, 0.028, 0.026], seg=14)), WOOD, bone, fuse=False,
              surface="leather")
        k.add(f"barknot{s}", ell((s * 0.27, -0.055, 0.877), (0.03, 0.03, 0.033), sub=2), WOOD_DK, bone, fuse=False,
              surface="leather")
    k.add("barfork", outward(tube([(0.4, -0.088, 0.855), (0.46, -0.1, 0.895), (0.5, -0.1, 0.915)],
                                  [0.022, 0.019, 0.017], seg=10)), WOOD, "armR", fuse=False, surface="leather")


def sleeves(k):
    for s in (1, -1):
        bone = "armR" if s > 0 else "armL"
        k.add(f"sleeve{s}", tube([(s * 0.1, 0.0, 0.88), (s * 0.2, -0.02, 0.87), (s * 0.31, -0.055, 0.85)],
                                 [0.07, 0.078, 0.088], seg=20), SHIRT, bone)
        # the cuff torn into hanging rags
        for j, (a, length) in enumerate([(-0.9, 0.16), (-0.35, 0.22), (0.2, 0.14), (0.75, 0.19), (1.4, 0.12)]):
            p = np.array([s * 0.33, -0.06 + math.sin(a) * 0.06, 0.835 + math.cos(a) * 0.02])
            k.add(f"sleeverag{s}{j}", tube([p, p + (s * 0.02, -0.005, -length * 0.5), p + (s * 0.03, 0, -length)],
                                           [0.034, 0.028, 0.017], seg=10), SHIRT, bone)
        # a rag at the elbow's underside
        k.add(f"sleeverag{s}u", tube([(s * 0.2, -0.02, 0.81), (s * 0.21, -0.02, 0.74), (s * 0.22, -0.025, 0.69)],
                                     [0.034, 0.026, 0.016], seg=10), SHIRT, bone)


def torso(k):
    def flare(V):
        V = V.copy()
        t = np.clip(-V[:, 2], 0, 1)
        V[:, 0] *= 1 + 0.18 * t
        V[:, 1] *= 1 + 0.15 * t
        return V
    k.add("shirt", ell(TORSO, TR, deform=flare), SHIRT, "body")
    for s in (1, -1):
        k.add(f"shirtshoulder{s}", ell((s * 0.1, 0.0, 0.88), (0.075, 0.08, 0.06)), SHIRT, "body")
    # the hem torn into rags all round
    for j in range(12):
        a = j / 12 * 2 * math.pi + 0.2
        r = np.array([math.sin(a) * 0.16, -math.cos(a) * 0.115, 0.63])
        L = 0.07 + 0.04 * ((j * 7) % 3) / 2
        k.add(f"shirthem{j}", tube([r, r * (1.08, 1.08, 1) + (0, 0, -L)], [0.035, 0.018], seg=10), SHIRT, "body")
    k.add("collar", tube([(0, 0.0, 0.93), (0, 0.0, 0.975)], [0.06, 0.05], seg=16), STRAW, "body")


def straw_skirt(k):
    rs = np.random.RandomState(230)
    for j in range(15):
        a = j / 15 * 2 * math.pi
        root = np.array([math.sin(a) * 0.13, -math.cos(a) * 0.095, 0.62])
        tip = np.array([math.sin(a) * 0.23, -math.cos(a) * 0.17, 0.44 + rs.uniform(-0.03, 0.02)])
        k.add(f"skirt{j}", tube([root, (root + tip) / 2 + (0, 0, -0.01), tip], [0.04, 0.032, 0.014], seg=10),
              STRAW if j % 2 else STRAW_DK, "body")


def legs(k):
    for s in (1, -1):
        bone = "legR" if s > 0 else "legL"
        hip, knee, ankle = (s * 0.075, 0.0, 0.52), (s * 0.09, -0.01, 0.3), (s * 0.105, -0.015, 0.12)
        k.add(f"leg{s}", tube([hip, knee, ankle], [0.058, 0.05, 0.046], seg=16), STRAW, bone)
        k.add(f"legflare{s}", tube([np.array(ankle) + (0, 0, -0.01), np.array(ankle) + (s * 0.01, -0.01, -0.06)],
                                   [0.05, 0.062], seg=14), STRAW_DK, bone)
        k.add(f"legtie{s}", ring_band(np.array(ankle) + (0, 0, 0.01), (s * 0.08, 0, 1), 0.05, 0.026, thick=0.012),
              ROPE, bone, fuse=False, surface="cloth")
        k.add(f"legtiek{s}", ring_band((s * 0.083, -0.005, 0.47), (s * 0.06, 0, 1), 0.06, 0.022, thick=0.012), ROPE,
              bone, fuse=False, surface="cloth")
        # root feet splayed on the ground
        foot = np.array(ankle) + (s * 0.01, -0.01, -0.07)
        for j, ang in enumerate((-125, -90, -55, -10, 60) if s > 0 else (-55, -90, -125, -170, 120)):
            a = math.radians(ang)
            d = np.array([math.cos(a), math.sin(a), 0])
            pts = [foot + (0, 0, 0.02), foot + d * 0.05 + (0, 0, 0.005), foot + d * 0.09 + d[[1, 0, 2]] * 0.01 + (0, 0, 0.02)]
            k.add(f"root{s}{j}", tube(pts, [0.026, 0.021, 0.016], seg=10), WOOD, bone)
        # a maize vine wound round, with a leaf and an ear
        th = np.linspace(0, 2.4 * math.pi, 14)
        z = np.linspace(0.5, 0.14, 14)
        vp = [np.array([s * (0.075 + 0.03 * (0.52 - zz)) + 0.06 * math.cos(t), -0.01 + 0.06 * math.sin(t), zz])
              for t, zz in zip(th, z)]
        k.add(f"vine{s}", outward(tube(vp, [0.017] * len(vp), seg=8)), VINE, bone, fuse=False, surface="leaf")
        for j, (zz, out) in enumerate([(0.42, (s * 1, -0.4, -0.35)), (0.25, (s * 0.8, -0.6, -0.5))]):
            o = np.array([s * 0.13, -0.03, zz]); d = unit(*out)
            side = np.cross(d, (0, 0, 1.0)); side /= np.linalg.norm(side)
            k.add(f"leaf{s}{j}", slab([(0, -0.012), (0.06, -0.022), (0.13, 0.0), (0.06, 0.018), (0, 0.012)], o, d,
                                      np.cross(side, d) * 0 + side, 0.008), LEAF, bone, fuse=False, surface="leaf")
        ec = np.array([s * 0.15, -0.045, 0.3 if s > 0 else 0.22])
        k.add(f"ear{s}", outward(ell(ec, (0.022, 0.022, 0.05), rot=(0, s * -28, 0), sub=3)), CORN, bone, fuse=False,
              surface="leaf")
        k.add(f"earhusk{s}", slab([(0, -0.02), (0.05, -0.012), (0.1, 0.0), (0.05, 0.012), (0, 0.02)],
                                  ec + (s * -0.01, -0.012, -0.04), unit(s * 0.35, -0.2, 0.9), (1, 0, 0), 0.008), LEAF,
              bone, fuse=False, surface="leaf")


def post(k):
    k.add("post", outward(tube([(0.0, 0.03, 0.62), (0.0, 0.03, 0.08)], [0.028, 0.027], seg=12)), WOOD, "body",
          fuse=False, surface="leather")


def belt(k):
    k.add("belt", ring_band((0, 0, 0.655), (0, 0, 1), lambda v: 0.162 + 0 * v, 0.03, thick=0.016), ROPE, "body",
          fuse=False, surface="cloth")
    k.add("beltknot", ell((0.06, -0.15, 0.652), (0.026, 0.02, 0.024), sub=2), ROPE, "body", fuse=False,
          surface="cloth")
    for j, dx in enumerate((0.05, 0.074)):
        k.add(f"beltend{j}", outward(tube([(dx, -0.155, 0.645), (dx + 0.01, -0.16, 0.57)], [0.016, 0.014], seg=8)),
              ROPE, "body", fuse=False, surface="cloth")
    # an ear of maize tucked in the belt on the +X side, its husk fanned
    ec = np.array([0.115, -0.115, 0.7])
    k.add("beltear", outward(ell(ec, (0.024, 0.024, 0.058), rot=(10, -22, 0), sub=3)), CORN, "body", fuse=False,
          surface="leaf")
    for j, d in enumerate([unit(0.5, -0.4, 0.75), unit(-0.15, -0.5, 0.85), unit(0.85, -0.2, 0.4)]):
        side = np.cross(d, (0, -1.0, 0)); side /= np.linalg.norm(side)
        k.add(f"beltleaf{j}", slab([(0, -0.015), (0.06, -0.02), (0.12, 0.0), (0.06, 0.016), (0, 0.015)],
                                   ec + (0, 0, -0.03), d, side, 0.008), LEAF, "body", fuse=False, surface="leaf")


def head(k):
    k.add("head", ell(HEAD, HR), STRAW, "head")
    # locks of straw hanging from under the brim, round the sides and the back, the face left clear
    for j in range(13):
        a = math.radians(-115 + j * (230 / 12))      # from the -X cheek round the back to the +X cheek
        d = np.array([math.sin(a), math.cos(a), 0])
        root = HEAD + d * np.array([0.1, 0.09, 0]) + (0, 0, 0.04)
        tip = root + d * 0.06 + (0, 0, -0.15 - 0.03 * (j % 3))
        k.add(f"lock{j}", tube([root, (root + tip) / 2 + d * 0.02, tip], [0.034, 0.028, 0.012], seg=10),
              STRAW_DK if j % 2 else STRAW, "head")
    # the straw tufting up out of the collar under the chin
    for j, x in enumerate((-0.06, -0.02, 0.02, 0.06)):
        k.add(f"chin{j}", tube([(x, -0.06, 0.93), (x * 1.3, -0.085, 0.885)], [0.03, 0.014], seg=10),
              STRAW_LT if j % 2 else STRAW, "head")
    # the face: deep shadow under the brim
    def face(P):
        q = (P - HEAD - np.array([0, -0.06, -0.012])) / np.array([0.085, 0.1, 0.085])
        return inside(np.linalg.norm(q, axis=1) - 1, 0.04) * (P[:, 1] < HEAD[1] - 0.02)
    k.paint(face, FACE, on=["head"])


def hat(k):
    """A battered wide straw hat, its brim tilted up at the front, a dark band round its crown, a dent in the top."""
    c = HEAD + np.array([0, 0.005, 0.075])
    ax = unit(0, 0.14, 1)
    prof = [(0, -0.004), (0.12, -0.004), (0.2, -0.018), (0.235, -0.028), (0.24, -0.012), (0.2, 0.004), (0.11, 0.012),
            (0.105, 0.09), (0.085, 0.118), (0.03, 0.108), (0, 0.112)]
    k.add("hat", lathe(c, ax, prof, seg=48), HAT, "head", fuse=False, surface="cloth")
    k.add("hatband", ring_band(c + ax * 0.03, ax, 0.11, 0.026, thick=0.012), BAND, "head", fuse=False,
          surface="cloth")
    k.add("hatpatch", ell(c + ax * 0.085 + (0.07, -0.04, 0), (0.035, 0.03, 0.02), rot=(0, 20, 30), sub=2), HAT_DK,
          "head", fuse=False, surface="cloth")
    # two ragged tears in the brim's rim
    for j, a in enumerate((2.2, -0.6)):
        p = c + np.array([math.cos(a) * 0.225, math.sin(a) * 0.225, -0.026])
        k.add(f"hattear{j}", outward(tube([p, p + (math.cos(a) * 0.02, math.sin(a) * 0.02, -0.035)], [0.018, 0.008],
                                          seg=8)), HAT_DK, "head", fuse=False, surface="cloth")


def embroidery(k):
    """The ie's red placket edged in black down its chest, and the red bands on its shoulders."""
    front = lambda P: P[:, 1] < -0.04
    def placket(P):
        x, z = np.abs(P[:, 0]), P[:, 2]
        return inside(x - 0.034, 0.004) * inside(z - 0.93, 0.004) * inside(0.74 - z, 0.004) * front(P)
    def edge(P):
        x, z = np.abs(P[:, 0]), P[:, 2]
        return inside(x - 0.044, 0.004) * inside(z - 0.935, 0.004) * inside(0.73 - z, 0.004) * front(P)
    def opening(P):
        x, z = np.abs(P[:, 0]), P[:, 2]
        return inside(x - 0.011 * (z - 0.82) / 0.1, 0.003) * inside(z - 0.93, 0.003) * inside(0.83 - z, 0.003) * front(P)
    k.paint(edge, BLACK, on=["shirt"])
    k.paint(placket, RED, on=["shirt"])
    k.paint(opening, FACE, on=["shirt"])
    def collar(P):
        r = np.hypot(P[:, 0] / 0.07, (P[:, 1] + 0.0) / 0.06)
        return inside(np.abs(P[:, 2] - 0.92) - 0.016, 0.004) * (r < 1.6)
    k.paint(collar, RED, on=["shirt"])
    def shoulder(P):
        x = np.abs(P[:, 0])
        return inside(np.abs(x - 0.2) - 0.028, 0.004) * (P[:, 2] > 0.83)
    k.paint(shoulder, RED, on=["sleeve", "shirtshoulder"])
    def shoulder_edge(P):
        x = np.abs(P[:, 0])
        return inside(np.abs(np.abs(x - 0.2) - 0.032) - 0.006, 0.003) * (P[:, 2] > 0.83)
    k.paint(shoulder_edge, BLACK, on=["sleeve", "shirtshoulder"])
    # a mended patch on the -X sleeve, a darker cloth
    def patch(P):
        return inside(np.abs(P[:, 0] + 0.26) - 0.03, 0.004) * inside(np.abs(P[:, 2] - 0.86) - 0.028, 0.004) * (P[:, 1] < 0)
    k.paint(patch, SHIRT_DK, on=["sleeve"])


def crow(k, name, at, bone, turn):
    """A crow at rest: a dark body leaning forward, a round head, a grey beak, a fan of a tail and folded wings."""
    at = np.array(at, float)
    f = unit(math.sin(turn), -math.cos(turn), 0)
    side = np.array([-f[1], f[0], 0])
    k.add(f"{name}body", outward(ell(at + (0, 0, 0.04), (0.036, 0.052, 0.042), rot=(-20, 0, math.degrees(turn)),
                                     sub=3)), CROW, bone, fuse=False, surface="hair")
    hp = at + f * 0.04 + (0, 0, 0.082)
    k.add(f"{name}head", outward(ell(hp, (0.028, 0.03, 0.028), sub=3)), CROW, bone, fuse=False, surface="hair")
    k.add(f"{name}beak", hull([hp + f * 0.022 + side * 0.011 + (0, 0, 0.004), hp + f * 0.022 - side * 0.011 + (0, 0, 0.004),
                               hp + f * 0.022 + (0, 0, -0.012), hp + f * 0.062 + (0, 0, -0.008)]), BEAK, bone,
          fuse=False, surface="shell")
    for sd in (1, -1):
        k.add(f"{name}eye{sd}", outward(ell(hp + f * 0.016 + side * sd * 0.022 + (0, 0, 0.007), (0.007, 0.007, 0.007),
                                            sub=1)), GLOW_LT, bone, fuse=False)
        k.add(f"{name}wing{sd}", outward(ell(at + side * sd * 0.03 + (0, 0, 0.045) - f * 0.01, (0.012, 0.05, 0.03),
                                             rot=(-25, 0, math.degrees(turn)), sub=2)), CROW_DK, bone, fuse=False,
              surface="hair")
    tail = at - f * 0.055 + (0, 0, 0.02)
    k.add(f"{name}tail", slab([(-0.022, 0), (0.022, 0), (0.03, 0.065), (0, 0.075), (-0.03, 0.065)], tail, side,
                              unit(-f[0], -f[1], -0.75), 0.012), CROW_DK, bone, fuse=False, surface="hair")
    for sd in (1, -1):
        k.add(f"{name}foot{sd}", outward(tube([at + side * sd * 0.012 + (0, 0, 0.012), at + side * sd * 0.012 + f * 0.012 + (0, 0, -0.012)],
                                              [0.008, 0.007], seg=6)), BEAK, bone, fuse=False, surface="shell")


def eye_open(u, v):
    r = np.hypot(u, v)
    c = np.tile(srgb(FACE), (len(u), 1))
    halo = smoothstep(1.0, 0.45, r)
    c = c * (1 - halo[:, None]) + srgb("#C9701E")[None] * halo[:, None]
    c[r < 0.62] = srgb(GLOW)
    c[r < 0.3] = srgb(GLOW_LT)
    return c


def sperietoare(src, dest):
    k = Kit(src, coat="cloth")
    torso(k)
    sleeves(k)
    straw_skirt(k)
    legs(k)
    head(k)
    embroidery(k)
    k.paint(lambda P: inside(P[:, 2] - 0.62, 0.01), STRAW, on=["skirt", "shirthem"])
    k.paint(lambda P: inside(0.62 - P[:, 2], 0.01), SHIRT, on=["shirthem"])
    post(k)
    belt(k)
    bar(k)
    hat(k)
    crow(k, "crowa", (0.4, -0.085, 0.876), "armR", 0.25)
    crow(k, "crowb", (0.19, -0.03, 0.955), "armR", 0.45)
    crow(k, "crowc", (-0.4, -0.085, 0.876), "armL", -0.3)
    k.build(voxel=0.0075, smooth=3)
    board(k.ob)
    def eyes(state):
        for s in (1, -1):
            f = eye_look(state, eye_open, srgb(FACE), srgb("#E08A28"), line=0.2)
            lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal((s * EYE_X + 0.0007 * s, HEAD[1] - HR[1] + 0.006, EYE_Z), unit(s * 0.3, -1, 0.05), (0.028, 0.028),
                    lk, eps=0.003, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(dest)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l) = %.2f of the square, shows %.3f = %.2f, in a square of %.3f"
          % (0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq, np.ptp(proj), np.ptp(proj) / sq, sq))


if __name__ == "__main__":
    sperietoare(*args())
