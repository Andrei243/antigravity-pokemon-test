# Motanor (Carpathia No. 10032) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/motanor.py -- <the export's Motanor.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10032-Motanor.jpg) and its brief (CP-dex-1b-plateau-more.md, 32):
# the big old tomcat of the village tales, planted on four thick legs, heavy in the shoulder and deep in the breast, his
# broad scowling head low on a bull's neck; both ears bitten; eyes of old gold half under their lids; a muzzle, jowls and
# breast gone silver; dark stripes that run down from the ridge of the back and round the haunches and taper off, short
# bars on the legs, a mask of strokes on the brow; a frayed red cord knotted at his throat; scars; and a long, thick,
# ringed tail that hangs like a sash and turns out along the ground. (The brief sits him on a post: the picture and the
# skeleton stand.)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

ly = sibling("lynkit")
lu, f_, mu, ie = ly.lu, ly.f_, ly.mu, ly.ie
Fur, Frame, loft, lick, mix, tint, tuft = ly.Fur, ly.Frame, ly.loft, ly.lick, ly.mix, ly.tint, ly.tuft

COAT, COATD, STRIPE, SHADE = "#9D958D", "#8A827C", "#4F4A48", "#7A717A"
WHITE, WHITE2, GREY = "#CFCDC8", "#B4B0AC", "#A39C97"
CORD, CORD2, EARIN, NOSE, CLAW, SCAR = "#A33A34", "#7C2A2A", "#9A6E6A", "#A0706C", "#CFC8BA", "#B77A74"
GOLD, GOLD2, PUPIL, INK, LID = "#E8C44C", "#B8862A", "#1C150C", "#221D1D", "#B9B4AD"

# Skeleton: body (0, 0.02, 0.42), head (0, -0.22, 0.56), ears (+-0.07, -0.25, 0.74), forelegs (+-0.1, -0.17, 0.32),
# hind legs (+-0.1, 0.2, 0.32), tail (0, 0.28, 0.47).
VOXEL, SMOOTH, YAW, ZC = 0.0082, 3, -18, 0.45
TAILP = [(0, 0.255, 0.53), (0.012, 0.335, 0.485), (0.035, 0.378, 0.38), (0.05, 0.385, 0.265), (0.07, 0.4, 0.16), (0.115, 0.43, 0.085), (0.18, 0.462, 0.062), (0.262, 0.49, 0.058)]
TAILR = [0.062, 0.067, 0.066, 0.064, 0.061, 0.058, 0.053, 0.026]


def add_body(k, T):
    T.trunk([(-0.275, 0.455, 0.075, 0.09, 0.08), (-0.24, 0.455, 0.12, 0.15, 0.135), (-0.17, 0.46, 0.142, 0.185, 0.172), (-0.08, 0.466, 0.138, 0.178, 0.178), (0.02, 0.462, 0.126, 0.155, 0.158),
             (0.11, 0.455, 0.122, 0.142, 0.15), (0.2, 0.446, 0.122, 0.142, 0.142), (0.262, 0.44, 0.095, 0.115, 0.115), (0.295, 0.44, 0.055, 0.07, 0.07)], COAT, sq=2.2)
    T.add("neck", loft([((0, -0.13, 0.53), 0.13, 0.14, 0.125), ((0, -0.195, 0.6), 0.128, 0.128, 0.118), ((0, -0.232, 0.67), 0.118, 0.11, 0.11)], (0, 1, 0)), COAT, "body")
    for s, side, dy in ((1, "R", -0.01), (-1, "L", 0.03)):
        T.add(f"blade{side}", ell((0.075 * s, -0.125, 0.545), (0.058, 0.095, 0.115), rot=(18, 0, 0)), COAT, "body")
        T.limb(f"fore{side}", s, [((0.085, -0.165, 0.46), 0.07, 0.105, 0.105), ((0.112, -0.16, 0.36), 0.074, 0.092, 0.098), ((0.123, -0.138 + dy * 0.4, 0.27), 0.063, 0.068, 0.076), ((0.124, -0.152 + dy * 0.7, 0.185), 0.054, 0.056, 0.058),
                                  ((0.123, -0.172 + dy * 0.9, 0.11), 0.051, 0.051, 0.051), ((0.123, -0.18 + dy, 0.05), 0.053, 0.05, 0.05)], COAT, f"leg{side}")
        T.paw(f"f{side}", (0.126 * s, -0.206 + dy, 0), 0.142, 0.155, 0.08, COATD, INK, f"leg{side}", yaw=8 * s, claws=CLAW)
    for s, side, dy in ((1, "R", 0.02), (-1, "L", -0.045)):
        T.limb(f"hind{side}", s, [((0.075, 0.19, 0.47), 0.075, 0.115, 0.095), ((0.104, 0.18 + dy * 0.2, 0.375), 0.08, 0.118, 0.106), ((0.118, 0.16 + dy * 0.4, 0.285), 0.07, 0.088, 0.092), ((0.121, 0.188 + dy * 0.7, 0.2), 0.052, 0.055, 0.066),
                                  ((0.121, 0.226 + dy * 0.9, 0.135), 0.045, 0.045, 0.052), ((0.121, 0.228 + dy, 0.08), 0.045, 0.045, 0.046), ((0.121, 0.222 + dy, 0.045), 0.047, 0.047, 0.044)], COAT, f"hind{side}")
        T.paw(f"h{side}", (0.123 * s, 0.196 + dy, 0), 0.125, 0.14, 0.074, COATD, INK, f"hind{side}", yaw=6 * s)
    # points of the coat on the outline: along the spine, behind the elbows and the thighs, under the belly
    for i, (y, z, L) in enumerate(((-0.12, 0.638, 0.07), (-0.05, 0.638, 0.07), (0.05, 0.614, 0.065), (0.17, 0.585, 0.06))):
        T.tuft(f"ridge{i}", (0.01 * (-1) ** i, y, z - 0.012), (0, 1, 0.02), L * 1.3, 0.034, COAT, "body", n=(0, 0, 1), flick=0.24)
    for s, side in ((1, "R"), (-1, "L")):
        T.tuft(f"elbow{side}", (0.115 * s, -0.075, 0.3), (0, 0.45, -1), 0.075, 0.04, COAT, f"leg{side}", n=(0, 1, 0), f=0.5)
        T.tuft(f"wrist{side}", (0.124 * s, -0.112, 0.17), (0, 0.5, -1), 0.05, 0.026, COAT, f"leg{side}", n=(0, 1, 0), f=0.5)
        T.tuft(f"breech{side}", (0.1 * s, 0.272, 0.35), (0, 0.4, -1), 0.075, 0.045, COAT, f"hind{side}", n=(0, 1, 0), f=0.5)



def add_tail(k, T):
    """The tail in one crisp piece: seven dark rings with ragged edges, dark at its end."""
    V, t, _ = mu.tress(T.pts(TAILP), TAILR, None, 1.0, seg=26, per=14)
    P = np.asarray(V[0]); S = spline(T.pts(TAILP), n=99); j = np.argmin(np.linalg.norm(P[:, None] - S[None], axis=2), axis=1); d = P - S[j]
    a = np.arctan2(d[:, 2], d @ T.way(1, 0, 0)); q = t * 7.6 + 0.1 * np.sin(a * 2 + 0.6) + 0.07 * np.sin(a * 5 + j * 0.05)
    ring = smoothstep(0.42, 0.5, np.abs((q % 1) - 0.5) * 2 * 0.94) * (t > 0.06)
    C = mix(np.tile(srgb(COAT), (len(P), 1)), STRIPE, np.maximum(ring, smoothstep(0.9, 0.93, t)))
    C = mix(C, SHADE, 0.45 * smoothstep(-0.3, -0.9, np.sin(a)) * (ring < 0.5))
    tint(k, "tail", V, C, "tail")
    for i, (g, o, L) in enumerate(((0.27, (0.5, 0.8, 0), 0.07), (0.52, (0.5, 0.8, 0), 0.07), (0.74, (0, 0.3, 1), 0.06))):
        m = int(g * 98); w = unit(*(S[min(m + 3, 98)] - S[m])); r = np.interp(g * 7, range(8), TAILR); n = T.way(*o); n = unit(*(n - w * (n @ w)))
        c = STRIPE if g > 0.9 or (g * 7.6 % 1 - 0.5) ** 2 > 0.06 else COAT
        k.add(f"tailpoint{i}", ly.lock(S[m] + n * r * 0.72, w + n * 0.35, L, 0.022, n, flick=0.1, f=0.6, sink=0.4), c, "tail", fuse=False)


def head_frame(k, T):
    return Frame(k, T(0, -0.27, 0.722), 0.148, yaw=6, pitch=-4)


def add_head(k, F):
    F.add("skull", ell((0, 0.02, 0.04), (0.98, 0.94, 0.84)), COAT)
    F.add("brow", ell((0.36, -0.58, 0.38), (0.42, 0.26, 0.22), rot=(0, 14, 14)), COAT, both=True)
    F.add("cheek", ell((0.5, -0.16, -0.32), (0.56, 0.6, 0.5)), COAT, both=True)
    F.add("bridge", tube([(0, -0.7, 0.26), (0, -0.98, 0.04), (0, -1.1, -0.16)], [0.33, 0.27, 0.22]), COAT)
    F.add("muzzle", ell((0.21, -0.98, -0.38), (0.33, 0.32, 0.26)), WHITE, both=True)
    F.add("chin", ell((0, -0.86, -0.66), (0.32, 0.3, 0.2)), WHITE)
    F.add("nose", outward(ell((0, -1.31, -0.14), (0.185, 0.1, 0.12), sub=3, deform=lambda V: V * np.stack([1 + 0.45 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    # bitten ears, wide and low
    nick = lambda at, deep, wide: (lambda t, x: 1 - deep * np.exp(-((t - at) / wide) ** 2) * (x > 0))
    torn = lambda t, x: np.minimum(nick(0.42, 0.5, 0.06)(t, x), nick(0.72, 0.62, 0.07)(t, x))
    lu.ear(k, F, "earR", "earR", 1, (0.62, 0.12, 0.52), (0.42, 0.05, 1), 0.98, 0.47, (COAT, COATD, EARIN, (WHITE2, GREY)), tip=0.8, cup=0.34, bite=torn, thick=0.1)
    lu.ear(k, F, "earL", "earL", -1, (0.62, 0.12, 0.52), (0.52, 0.05, 1), 0.92, 0.45, (COAT, COATD, EARIN, (WHITE2, GREY)), tip=0.8, cup=0.34, bite=nick(0.55, 0.45, 0.07), thick=0.1)
    k.parts = [p for p in k.parts if p["name"] not in ("earRpoint", "earLpoint")]                          # blunt with age


def skin(F, T):
    def colour(P, C):
        p = T.back(P); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; q = F.back(P); a = np.abs(q[:, 0])
        hd = inside(np.linalg.norm(q * (0.95, 0.75, 0.9), axis=1) - 1.16, 0.05); body = 1 - hd
        C = mix(C, SHADE, smoothstep(0.33, 0.29, z) * (z > 0.24) * smoothstep(0.11, 0.095, x) * body)
        C = mix(C, SHADE, 0.55 * smoothstep(0.012, -0.012, x - 0.085) * smoothstep(0.3, 0.26, z) * (z > 0.02) * body)          # the legs' inner sides
        w = np.interp(z, [0.3, 0.36, 0.44, 0.54, 0.6], [0.03, 0.06, 0.09, 0.085, 0.08]) + 0.012 * tri(z * 15)
        C = mix(C, WHITE2, smoothstep(0.008, -0.008, x - w) * smoothstep(-0.21, -0.225, y) * (z > 0.3) * body)
        # silver lips, chin and jowls, a pale lid over and under each eye
        top = np.interp(a, [0.0, 0.14, 0.34, 0.52, 0.7, 0.9, 1.1], [-0.2, -0.14, -0.16, -0.32, -0.3, -0.2, -0.1])
        C = mix(C, WHITE, smoothstep(0.04, -0.04, q[:, 2] - top) * smoothstep(0.05, -0.05, q[:, 1] + 0.15) * hd)
        lid = np.hypot((a - 0.47) / 0.4, (q[:, 2] - 0.13 - 0.2 * (a - 0.47)) / 0.26)
        return mix(C, LID, smoothstep(1.06, 0.92, lid) * (q[:, 1] < -0.4) * hd)
    return colour


def add_fur(k, F, T):
    """Falls of the coat: jowls, the mane at the nape, the shaggy breast; few, thick and lying."""
    fur = Fur(k, VOXEL, SMOOTH, 11); g = F.g
    kw = dict(flick=0.09, thick=0.005, wild=0.25, ridge=0.16, sway=0.12, lift=0.003)
    at = lambda L, s: [F.at(np.array(p) * (s, 1, 1)) for p in L]; way = lambda W, s: [F.way(np.array(w, float) * (s, 1, 1)) for w in W]
    for s, side in ((1, "R"), (-1, "L")):
        fur.tier(f"ruffb{side}", at([(0.86, 0.3, 0.34), (1.04, 0.24, -0.08), (0.98, 0.2, -0.5), (0.6, 0.12, -0.84)], s), way(((0.5, 1, -0.5), (0.45, 0.8, -1), (0.3, 0.6, -1.2)), s), 4, 0.62 * g, 0.26 * g, COATD, "head", **kw)
        fur.tier(f"jowl{side}", at([(0.98, -0.02, 0.1), (1.04, -0.06, -0.22), (0.94, -0.1, -0.52), (0.72, -0.2, -0.74)], s), way(((0.7, 0.7, -0.8), (0.6, 0.6, -1.0), (0.45, 0.5, -1.0)), s), 4, 0.58 * g, 0.2 * g, WHITE2, "head", **kw)
        fur.tier(f"cheekfur{side}", at([(0.88, -0.4, -0.12), (0.84, -0.46, -0.38), (0.68, -0.56, -0.62)], s), way(((0.75, 0.5, -0.6), (0.6, 0.45, -0.9), (0.45, 0.35, -1)), s), 3, 0.5 * g, 0.2 * g, WHITE, "head", **kw)
        fur.tier(f"mane{side}", T.pts([(0.02 * s, -0.115, 0.7), (0.09 * s, -0.135, 0.68), (0.132 * s, -0.17, 0.62), (0.135 * s, -0.22, 0.54)]), [T.way(0.2 * s, 1, -0.25), T.way(0.4 * s, 0.8, -0.8), T.way(0.3 * s, 0.4, -1)], 4, 0.09, 0.04, COATD, "body", **kw)
    # the back of the head and the nape, a fall over a fall
    for j, (z, y, w, c) in enumerate(((-0.36, 0.86, 0.72, COATD), (0.06, 0.98, 0.7, COAT))):
        fur.tier(f"nape{j}", [F.at((x, y - 0.5 * x * x, z - 0.12 * x * x)) for x in np.linspace(-w, w, 7)], [F.way((-0.3, 0.5, -1)), F.way((0, 0.6, -1)), F.way((0.3, 0.5, -1))], 4, 0.52 * g, 0.26 * g, c, "head", **kw)
    # the beard under the chin
    fur.tier("beard", [F.at(p) for p in ((-0.42, -0.74, -0.76), (-0.2, -0.98, -0.8), (0, -1.04, -0.8), (0.2, -0.98, -0.8), (0.42, -0.74, -0.76))], F.way((0, 0.05, -1)), 5, 0.36 * g, 0.1 * g, WHITE, "head", **dict(kw, flick=0.05))
    front = lambda z, y, w: T.pts([(-w, y + 0.05, z + 0.012), (-w * 0.6, y + 0.014, z), (0, y, z - 0.006), (w * 0.6, y + 0.014, z), (w, y + 0.05, z + 0.012)])
    fan = [T.way(-0.35, 0.12, -1), T.way(0, 0.08, -1), T.way(0.35, 0.12, -1)]
    fur.tier("breastc", front(0.385, -0.28, 0.07), fan, 4, 0.1, 0.03, GREY, "body", **dict(kw, ridge=0.2))
    fur.tier("breast", front(0.485, -0.3, 0.1), fan, 5, 0.13, 0.04, WHITE2, "body", **dict(kw, ridge=0.2))
    return fur


def bars(s):
    """The stripes of one side: (y, degrees from the ridge) down the trunk, their half widths."""
    w = lambda m: [m * 0.55, m, m * 0.9, m * 0.06]
    L = [([(0.258, 8), (0.262, 34), (0.25, 60), (0.262, 84)], w(0.014)), ([(0.19, 5), (0.212, 32), (0.2, 62), (0.222, 96)], w(0.017)), ([(0.115, 6), (0.142, 32), (0.13, 62), (0.155, 98)], w(0.018)),
         ([(0.035, 6), (0.066, 32), (0.052, 62), (0.072, 92)], w(0.018)), ([(-0.045, 8), (-0.012, 32), (-0.028, 58), (-0.008, 84)], w(0.018)), ([(-0.12, 12), (-0.09, 32), (-0.108, 52), (-0.092, 72)], w(0.016)),
         # shoulder and haunch: strokes that run down and forward, tapering
         ([(-0.085, 78), (-0.125, 90), (-0.175, 102), (-0.2, 112)], [0.001, 0.013, 0.011, 0.001]), ([(-0.08, 100), (-0.12, 112), (-0.165, 122), (-0.2, 128)], [0.001, 0.014, 0.011, 0.001]),
         ([(0.265, 98), (0.22, 108), (0.165, 116), (0.115, 118)], [0.001, 0.014, 0.011, 0.001]), ([(0.27, 114), (0.225, 124), (0.17, 130), (0.12, 130)], [0.001, 0.013, 0.01, 0.001])]
    return [([(y, a * s) for y, a in P], h) for P, h in L]


def add_stripes(k, F, T):
    P, Q = k._fuse(VOXEL, SMOOTH)
    tree = BVHTree.FromPolygons(T.back(P).tolist(), Q)                                                    # the skin as it is before it is turned aside
    for s, side in ((1, "R"), (-1, "L")):
        for i, (pl, h) in enumerate(bars(s)):
            k.add(f"bar{side}{i}", T.put(f_.bar(tree, pl, h, ZC, thick=0.006, lift=0.0012)), STRIPE, "body", fuse=False)
        fore = lambda z, d=(-0.01 if s > 0 else 0.03): np.array([0.122 * s, np.interp(z, [0.11, 0.185, 0.27, 0.36], [-0.172 + d * 0.9, -0.152 + d * 0.7, -0.138 + d * 0.4, -0.16]), z])
        hind = lambda z, d=(0.02 if s > 0 else -0.045): np.array([0.12 * s, np.interp(z, [0.08, 0.135, 0.2, 0.285], [0.228 + d, 0.226 + d * 0.9, 0.188 + d * 0.7, 0.16 + d * 0.4]), z])
        #   (z, degrees round the limb from the front, + outward)
        for i, (z, a0, a1, dz, h) in enumerate(((0.3, 165, 30, -0.02, 0.0135), (0.235, 170, 20, -0.016, 0.013), (0.175, 170, 25, -0.012, 0.0115), (0.12, 165, 35, -0.008, 0.01))):
            k.add(f"barf{side}{i}", T.put(f_.hoop(tree, [(z, a0 * s), (z + dz * 0.2, (a0 * 0.65 + a1 * 0.35) * s), (z + dz * 0.6, (a0 * 0.3 + a1 * 0.7) * s), (z + dz, a1 * s)], [h * 0.8, h, h * 0.8, 0.001], fore, out=True, thick=0.006, lift=0.0012)), STRIPE, f"leg{side}", fuse=False)
        for i, (z, a0, a1, dz, h) in enumerate(((0.245, 160, 30, -0.02, 0.0135), (0.185, 165, 30, -0.016, 0.012), (0.13, 165, 40, -0.01, 0.0105))):
            k.add(f"barh{side}{i}", T.put(f_.hoop(tree, [(z, a0 * s), (z + dz * 0.2, (a0 * 0.65 + a1 * 0.35) * s), (z + dz * 0.6, (a0 * 0.3 + a1 * 0.7) * s), (z + dz, a1 * s)], [h * 0.8, h, h * 0.8, 0.001], hind, out=True, thick=0.006, lift=0.0012)), STRIPE, f"hind{side}", fuse=False)
        # shorter ones on the inner face, each where its leg shows it past the other
        for i, (z, a0, a1, h, ax, leg) in enumerate(((0.275, -8, -105, 0.012, fore, "leg"), (0.21, -12, -110, 0.0115, fore, "leg"), (0.15, -10, -100, 0.01, fore, "leg"), (0.215, -30, -125, 0.012, hind, "hind"), (0.155, -30, -125, 0.0105, hind, "hind"))):
            a0, a1 = (a0, a1) if s < 0 else (-172, -75)
            k.add(f"bari{side}{i}", T.put(f_.hoop(tree, [(z, a0 * s), (z - 0.006, (a0 * 0.6 + a1 * 0.4) * s), (z - 0.014, a1 * s)], [h * 0.7, h, 0.001], ax, out=True, thick=0.006, lift=0.0012)), STRIPE, f"{leg}{side}", fuse=False)


def add_marks(k, F, T, fur):
    # the brow's strokes, a spot over each eye, two strokes back over each cheek
    K = [(-0.6, 1), (0.6, 1), (1, 0.2), (0.3, -1), (-0.4, -0.9), (-0.9, 0.1)]
    F.patch((0.0, -0.6, 0.72), (0, -0.7, 0.8), (0.07, 0.26), STRIPE, up=(0, 0.7, 0.7), outline=K, eps=0.0026)
    F.patch((0.2, -0.58, 0.72), (0.18, -0.7, 0.8), (0.07, 0.28), STRIPE, up=(0.25, 0.7, 0.7), both=True, outline=K, eps=0.0026)
    F.patch((0.4, -0.5, 0.7), (0.36, -0.66, 0.8), (0.065, 0.22), STRIPE, up=(0.45, 0.7, 0.7), both=True, outline=K, eps=0.0026)
    for x, z, h in ((0.0, 0.62, 0.3), (0.3, 0.6, 0.26), (-0.3, 0.6, 0.26)):                            # and the nape's, seen from behind
        F.patch((x, 0.72, z), (x * 0.9, 0.8, 0.45), (0.075, h), STRIPE, up=(x * 0.5, -0.4, 0.9), outline=K, eps=0.0026)
    C = [(-1, 0.1), (-0.3, 1), (0.6, 0.6), (1, -0.4), (0.4, -0.2), (-0.4, 0.0)]
    F.patch((0.86, -0.38, 0.02), (0.9, -0.5, 0.05), (0.27, 0.09), STRIPE, up=(0.1, 0.1, 1), both=True, outline=C, eps=0.0026)
    F.patch((0.86, -0.36, -0.2), (0.92, -0.5, -0.05), (0.22, 0.08), STRIPE, up=(0.1, 0.1, 1), both=True, outline=C, eps=0.0026)
    line = lambda name, pts, r, c=INK: ly.ie.lu.sibling("speleurs").crease_line(fur, name, [F.at(p) for p in pts], r, c, way=F.way((0, -1, 0)))
    line("philtrum", ((0, -1.4, -0.22), (0, -1.4, -0.4)), [0.0035, 0.0035])
    for s, side in ((1, "R"), (-1, "L")):
        line(f"mouth{side}", [(x * s, -1.3, z) for x, z in ((0.0, -0.4), (0.12, -0.46), (0.27, -0.56), (0.4, -0.68))], [0.0038, 0.0045, 0.0042, 0.0015])
        for i, (x, z) in enumerate(((0.26, -0.3), (0.36, -0.38), (0.25, -0.42))):
            F.patch((x * s, -1.2, z), (0.35 * s, -1, 0), (0.026, 0.026), INK, eps=0.0026, rings=2, segs=10)
    # the scars: across the near eye's brow and cheek, and a cross on the shoulder
    F.patch((0.5, -0.8, 0.42), (0.42, -0.85, 0.35), (0.035, 0.17), SCAR, up=(-0.25, 0.2, 1), outline=K, eps=0.0034)
    tr = fur.tree; o = T(0.5, -0.12, 0.45); d = -T.way(1, -0.1, 0.05)
    h = tr.ray_cast(Vector(o), Vector(d))
    for a in (24, -38):
        r = math.radians(a); k.decal(np.array(h[0]), np.array(h[1]), (0.006, 0.05), SCAR, up=T.way(0, math.sin(r), math.cos(r)), eps=0.0085, outline=ly.ie.lu.polygon([(0, 1), (1, 0), (0, -1), (-1, 0)]), rings=4, segs=16)


def rope(k, T, tree, O, ax, r, colours, turns=11, off=0.006, far=0.13, reach=0.4):
    """Two strands twisted round a neck, lying on its skin: the ring's middle O and axis ax on the body facing front, r a
    strand's radius. Gives the ring's places, facing front too."""
    O, ax = np.array(O, float), unit(*ax); e1 = np.array([1.0, 0, 0]); e2 = np.cross(ax, e1); n = 72; R = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        d = T.way(*(e1 * math.cos(a) + e2 * math.sin(a))); o = T(*O); h = tree.ray_cast(Vector(o + d * reach), Vector(-d)); R.append((np.array(h[0]) - o) @ d if h[0] is not None else far)
    R = np.array(R); R = np.max([np.roll(R, i) for i in (-2, -1, 0, 1, 2)], axis=0); R = np.mean([np.roll(R, i) for i in range(-4, 5)], axis=0) + off
    L = [O + (e1 * math.cos(a) + e2 * math.sin(a)) * g for a, g in zip(np.linspace(0, 2 * math.pi, n, endpoint=False), R)]
    for j in (0, 1):
        P = []
        for i in range(n * 3 + 1):
            q = i / 3; m = int(q) % n; f = q - int(q); c = L[m] * (1 - f) + L[(m + 1) % n] * f; o = unit(*(c - O)); w = q * 2 * math.pi * turns / n + j * math.pi
            P.append(T(*(c + (o * math.cos(w) + ax * math.sin(w)) * r * 0.62)))
        V, Q = tube(P, [r] * len(P), seg=8, per=1); k.add(f"cord{j}", outward((V, Q)), colours[j], "body", fuse=False, surface="cloth")
    return L


def add_cord(k, T, fur):
    """The cord: twisted round the neck, lying on the fur, knotted in front, its two frayed ends hanging."""
    L = rope(k, T, fur.tree, (0, -0.19, 0.605), (0, -0.42, 0.9), 0.0125, (CORD, CORD2))
    m = int(np.argmin([p[1] for p in L])); c = L[m] + (0.012, -0.012, -0.004)
    k.add("knot", outward(T.put(ell(c, (0.03, 0.024, 0.026), sub=3))), CORD, "body", fuse=False, surface="cloth")
    k.add("knotloop", outward(T.put(ell(c + (0.004, -0.014, 0.002), (0.012, 0.014, 0.027), rot=(0, 20, 0), sub=3))), CORD2, "body", fuse=False, surface="cloth")
    for i, (dx, LL) in enumerate(((-0.036, 0.075), (0.022, 0.125))):
        P = [c + (0, 0, -0.012), c + (dx * 0.6, -0.018, -LL * 0.35), c + (dx, -0.014, -LL * 0.75)]
        k.add(f"end{i}", outward(T.put(tube(P, [0.0125, 0.0135, 0.0145], seg=10))), CORD, "body", fuse=False, surface="cloth")
        for j in (-1, 0, 1):                                                                              # the fray
            q = np.array(P[-1]) + (j * 0.008, 0, 0)
            k.add(f"fray{i}{j}", T.put(lick([q + (0, 0, 0.008), q + (j * 0.003, 0, -0.012), q + (j * 0.01, 0, -0.034)], [0.0085, 0.009, 0.001], (0, 1, 0), 0.8)), CORD2 if j else CORD, "body", fuse=False, surface="cloth")


EYE = [(p[0], p[1]) for p in spline([(-1.15, -0.55, 0), (-0.55, 0.1, 0), (0.15, 0.42, 0), (0.95, 0.55, 0), (1.0, 0.1, 0), (0.62, -0.62, 0), (0.0, -0.9, 0), (-0.65, -0.88, 0)], per=4, closed=True)]


def scowl(u, v):
    """Old gold under a heavy lid: u outward; the lid's dark edge slopes down to the nose and cuts the pupil's top."""
    c = mix(np.tile(srgb(GOLD), (len(u), 1)), GOLD2, smoothstep(-0.1, 0.4, v - 0.35 * u))
    c[np.hypot((u + 0.04) / 0.2, (v + 0.2) / 0.62) < 1] = srgb(PUPIL)
    c[np.hypot((u + 0.3) / 0.13, (v + 0.05) / 0.15) < 1] = (0.95, 0.94, 0.88)
    e = 0.22 + 0.3 * u
    c[v > e] = srgb(INK)
    return c


def motanor(src, out):
    k = Kit(src, coat="fur"); T = ly.Side(k, YAW)
    add_body(k, T)
    F = head_frame(k, T)
    add_head(k, F)
    add_stripes(k, F, T)
    fur = add_fur(k, F, T)
    add_tail(k, T)
    add_cord(k, T, fur)
    add_marks(k, F, T, fur)
    f_.follow(k, lambda: ly.build(k, skin(F, T), voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.045), ("bar",))
    lu.eyes(k, F, (0.47, -0.86, 0.1), (0.42, -0.9, 0.12), (0.26, 0.21), EYE, scowl, LID, INK, rim=INK, up=(-0.12, 0, 1), line=0.2, rimwide=1.18, lift=0.006)
    k.export(out)


if __name__ == "__main__":
    motanor(*args())
