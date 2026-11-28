# Babadochia sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/babadochia.py -- <the export's Babadochia.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10206-Babadochia.jpg) and brief (CP-dex-4-folk-
# and-legends, 206): Dochita grown, the same bundle of sheepskin coats twice its size and taller than wide: the white
# hood over the top, its outermost coat slipping off the left shoulder in a fall of white fleece, four tiers of coats
# under it (cream, grey, cream, pale cream) hung with icicles; out of the hood a sheep's long pale-blue face, stern but
# kind, small navy eyes under a curly cream fringe, ears out to the sides, a darker blue nose; a long white braid down
# her front tied in grey near its end; a blue hand on the right holding a tall grey-brown crook whose hook rises over
# her head, frost and icicles on it; blue hooves under the lowest hem.
# Reference ratios (the picture): the bundle 0.89 of its own height wide; the crook 1.05 of the bundle's height; the
# face 0.19 of the height tall and 0.16 wide, its middle at 0.72 of the height; the braid 0.36 of the height long.
#
# Grown from dochita.py (sibling("dochita")): its frame scaled by 1.9 and its coats, hood, scarf, icicles, feet,
# sleeves and crook; the face, ears, fringe, braid and the slipping coat are this species' own.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, inside, unit, eye_look, args, outward, polygon, sibling

d = sibling("dochita")
HOOD, CREAM, CREAM_PALE, CREAM_LOW, GREY = d.HOOD, d.CREAM, d.CREAM_PALE, d.CREAM_LOW, d.GREY
SKIN = "#B5C8EA"                         # her face is a deeper blue than the child's
SKIN_DARK, NOSE, MOUTH = "#93AADB", "#6F84B8", "#5C6B94"
HAND, HOOF = "#9CB2E0", "#8299CE"
BRAID, BRAID_SHADE, TIE = "#F4F6F8", "#D9E0E8", "#8E949E"
EAR_IN = "#DCE5F4"


def frame():
    S = 1.9
    F = d.frame(S)
    F.FACE, F.FACE_R = np.array([0, -0.335, 0.775]), np.array([0.1, 0.08, 0.108])
    F.MUZZLE, F.MUZZLE_R = np.array([0, -0.39, 0.7]), np.array([0.074, 0.064, 0.064])
    F.WINDOW = np.array([0, -0.31, 0.765])
    F.RIM_R, F.LINING_R = 0.215, 0.158
    F.TIERS = [(0.44, (0.32, 0.29), 0.12, CREAM_PALE, 12),
               (0.315, (0.33, 0.295), 0.122, GREY, 12),
               (0.2, (0.325, 0.29), 0.118, CREAM, 13),
               (0.105, (0.305, 0.275), 0.11, CREAM_LOW, 13)]
    F.STAFF_TOP, F.HOOK = 1.0, 0.085
    F.MITTEN, F.MITTEN_R = np.array([0.415, -0.25, 0.46]), np.array([0.05, 0.05, 0.055])
    F.EYE_D = unit(0.5, -0.8, 0.32)
    F.EYE_HALF = (0.028, 0.024)
    F.VOXEL = 0.0112
    return F


def sheep_face(k, F):
    """The long pale-blue face out of the hood, its muzzle lower and forward, the cream fringe over its brow, the
    ears out to the sides."""
    k.add("face", ell(F.FACE, F.FACE_R), SKIN, "head", surface="skin")
    k.add("muzzle", ell(F.MUZZLE, F.MUZZLE_R, rot=(-15, 0, 0)), SKIN, "head", surface="skin")
    rs = np.random.RandomState(4)
    for i, x in enumerate((-0.075, -0.04, 0.0, 0.04, 0.075)):
        z = 0.868 - 1.6 * x * x
        s = 0.036 * rs.uniform(0.92, 1.08)
        k.add(f"fringe{i}", ell((x, -0.37 + 2.2 * x * x, z), (s, s * 0.85, s * 0.8), sub=3), CREAM, "head")
    k.add("ear", ell((0.215, -0.375, 0.78), (0.078, 0.026, 0.038), rot=(0, 14, -8)), SKIN, "ear{s}", mirror=True,
          surface="skin")
    k.add("earin", outward(ell((0.225, -0.4, 0.777), (0.055, 0.006, 0.022), rot=(0, 14, -8), sub=3)), EAR_IN,
          "ear{s}", fuse=False, mirror=True, surface="skin")
    # her skin painted back over whatever fleece colour washed onto the face's front
    k.paint(lambda P: inside(np.linalg.norm((P - F.FACE) / (F.FACE_R * 1.03), axis=1) - 1, 0.003)
            * inside(P[:, 1] + 0.35, 0.004) * inside(P[:, 2] - 0.85, 0.004), SKIN)


def nose(k, F):
    """The darker blue nose at the muzzle's tip and a short stern mouth under it, one patch."""
    p, n = d.on_ell(F.MUZZLE, F.MUZZLE_R, (0, -1, -0.15))
    N_, M_, S_ = srgb(NOSE), srgb(MOUTH), srgb(SKIN)
    def look(u, v):
        col = np.tile(S_, (len(u), 1))
        col[((u / 0.55) ** 2 + ((v - 0.3) / 0.34) ** 2 < 1) & (v > 0.3 - 0.6 + 0.62 * np.abs(u))] = N_
        col[(np.abs(v + 0.08) < 0.1) & (np.abs(u) < 0.07)] = M_
        col[(np.abs(v - (-0.42 + 0.12 * u * u)) < 0.09) & (np.abs(u) < 0.5)] = M_
        return col
    k.decal(p, n, (0.034, 0.04), look, eps=0.0022, rings=18, segs=56)


def braid(k, F, n=9):
    """The long white braid from her chin down her front, tied in grey near its end, a tuft below the tie."""
    top, bot = np.array([0.03, -0.43, 0.63]), np.array([0.05, -0.445, 0.33])
    for i in range(n):
        t = i / (n - 1)
        p = top + (bot - top) * t + np.array([0, -0.025 * math.sin(math.pi * t), 0])
        s = 1 if i % 2 else -1
        k.add(f"braid{i}", outward(ell(p + np.array([0.008 * s, 0, 0]), (0.038, 0.026, 0.042), rot=(0, 28 * s, 0),
                                       sub=3)), BRAID if i % 3 else BRAID_SHADE, "body", fuse=False, surface="hair")
    k.add("braidtie", outward(ell(bot + np.array([0, -0.008, -0.03]), (0.024, 0.02, 0.012), sub=3)), TIE, "body",
          fuse=False, surface="cloth")
    for j, (dx, rz) in enumerate(((-0.012, 10), (0.012, -10), (0.0, 0))):
        k.add(f"braidtuft{j}", outward(ell(bot + np.array([dx, -0.01, -0.075]), (0.018, 0.016, 0.042),
                                           rot=(0, rz, 0), sub=3)), BRAID, "body", fuse=False, surface="hair")


def slipping_coat(k, F):
    """The outermost coat slipping off her left shoulder: a fall of white fleece down that side."""
    pts = d.path([(-0.3, -0.16, 0.8), (-0.38, -0.12, 0.66), (-0.42, -0.05, 0.5), (-0.4, 0.04, 0.4)], 6)
    d.puffs_on(k, "slip", pts, 0.085, HOOD, "body", seed=9)
    r0, lo, hi = F.ICICLE
    for i, p in enumerate(pts[-3:]):
        d.icicle(k, f"slipice{i}", p + np.array([0.01, -0.02, -0.07]), lo, r0 * 0.9)


def stern_eyes(k, F):
    """The family's navy eyes, smaller and cut flat on top by her lids sloping a little toward the nose."""
    E, N = d.on_ell(F.FACE, F.FACE_R, F.EYE_D)
    cut = polygon([(-1.4, 0.18), (1.4, 0.42), (1.4, -1.4), (-1.4, -1.4)])
    def lay(state):
        k.decal(E, N, F.EYE_HALF, eye_look(state, d.eye_open, srgb(SKIN), d.SHUT_LINE, line=0.16), eps=0.0018,
                rings=20, segs=56, mirror=True, outline=lambda th: min(1.0, cut(th)))
    return lay


def babadochia(src, out_path):
    F = frame()
    k = Kit(src, coat="fur")
    d.coats(k, F)
    d.hood(k, F)
    d.scarf(k, F)
    slipping_coat(k, F)
    sheep_face(k, F)
    nose(k, F)
    braid(k, F)
    d.sleeves(k, F, mitten_col=HAND)
    k.add("lefthand", ell(F.SLEEVE + np.array([0.02, -0.1, -0.075]), (0.04, 0.035, 0.032)), HAND, "armL",
          surface="skin")
    d.feet(k, F, col=HOOF)
    d.crook(k, F)
    d.shade_folds(k, F)
    k.build(voxel=F.VOXEL, smooth=4, band=0.007, wband=0.06)
    k.eye_states(stern_eyes(k, F))
    k.export(out_path)


if __name__ == "__main__":
    babadochia(*args())
