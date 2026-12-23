# Stimel (Carpathia No. 10180, Dragon) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stimel.py -- <the export's Stimel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10180-Stimel.jpg) and its brief (CP-dex-4, "180"): the hatchling of a
# lake dragon, still in the top of its egg: a big round head turned up in wonder under a cap of broken shell, great shining
# dark eyes with a rim of white, brows raised in worry, a pale lip and throat that run down into a pale belly; webbed fins
# for ears; it stands up on two stubby legs with two little arms hung before it, and all the rest of it is tail: over a hump
# with a fin on it, down along the ground and up again in a hook to a small fluke.
#
# The picture is mirrored (it faces right) and laid on the plane the game's front camera sees: at. The body is one line from
# the tip of the tail to the head (stimara.py's Cord), run into one skin with its legs, arms and head; the pale of its belly
# is painted by how far round the line a place is, the pale of its lip where the picture has it (viperin.py's Snout). Drawn a
# unit high and made to the skeleton's size last; it sways about half as far as the export's chain would have it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

v = sibling("viperin")
b, Snout, off = v.b, v.Snout, v.off
SEEN, UPZ, Cord, veil, claw = b.SEEN, b.UPZ, b.Cord, b.veil, b.claw
ramp, mix, tint, build, surface_of, steady, lay_eyes = b.ramp, b.mix, b.tint, b.build, b.surface_of, b.steady, b.lay_eyes

BLUE, DEEP, BELLY, BELLYD, FIN, FINLIT, FINDARK, VEIN = "#2A6077", "#1E495C", "#C3E3EE", "#98BDCA", "#86BFCB", "#A9D8DF", "#5C98A8", "#3C7688"
SHELL, SHELLD, RIM, CLAW, INK = "#F6F0DF", "#D6CDB9", "#A79D8C", "#DDF0F5", "#0F2230"
SCALE, MID, GROUND, SIZE, STILL = 708.0, 523.0, 880.0, 0.6, 0.5


def at(px, py, e=0.0):
    """A place of the mirrored picture as the front camera sees it, e px toward it."""
    return SEEN((px - MID) / SCALE, (GROUND - py) / SCALE, e / SCALE)


# from the tip of its tail to its head: place, half as thick, depth
LINE = [(842, 622, 9, -20), (872, 672, 21, -32), (866, 730, 31, -42), (820, 768, 39, -56), (762, 748, 46, -74), (672, 668, 53, -94), (592, 646, 63, -100), (504, 692, 80, -82), (424, 720, 93, -36), (362, 714, 100, 0), (322, 650, 93, 10), (326, 570, 80, 6), (340, 500, 71, 0), (338, 430, 68, 0)]
BACK = {0: (-1, 0.4, 0.2), 1: (-1, 0.1, 0.2), 2: (-0.9, 0.5, 0.2), 3: (0.0, 1, 0.2), 4: (0.6, 0.8, 0.2), 5: (0.4, 1, 0.2), 7: (0.1, 1, 0.1), 8.2: (0.45, 1, -0.3), 9.2: (0.8, 0.5, -0.75), 10.5: (0.66, 0, -0.8), 13: (0.62, 0, -0.8)}
FACING, SIDE = SEEN(-0.6, 0, 0.8), SEEN(0.8, 0, 0.6)                                          # the way its body faces, and its near side


def limbs(k):
    for s, b_, foot, arm in ((1, "R", (424, 868, 52), ((372, 604, 74), (352, 648, 98), (330, 690, 104))), (-1, "L", (296, 868, -12), ((262, 600, -10), (232, 640, 4), (232, 686, 22)))):
        x, y, e = foot; f = at(x, 880, e); up = lambda h, d=0.0, w=0.0: f + UPZ * h / SCALE + FACING * d / SCALE + SIDE * w * s / SCALE
        k.add(f"leg{b_}", tube([up(126, -14, -14), up(84, -4, 0), up(44, 2, 2), up(30, 4, 2)], [0.076, 0.069, 0.06, 0.055], seg=18), BLUE, f"leg{b_}")
        k.add(f"foot{b_}", ell(up(23, 22, 2), (0.058, 0.07, 0.034), rot=(0, 0, math.degrees(math.atan2(FACING[0], -FACING[1])))), BLUE, f"leg{b_}")
        for i, a in enumerate((-30, 0, 30)):
            a = math.radians(a); d = unit(*(FACING * math.cos(a) + SIDE * math.sin(a))); p = up(14, 22, 2) + d * 0.064
            k.add(f"claw{b_}{i}", ell(p, (0.0165, 0.0165, 0.0175)), CLAW, f"leg{b_}", fuse=False, surface="shell")
        P = [at(*p) for p in arm]; k.__dict__.setdefault("limbs", []).append((np.array([P[0] - SIDE * 0.03 * s, *P]), 0.05))
        k.limbs.append((np.array([up(128, -14, -14), up(84, -4, 0), up(44, 2, 2), up(20, 6, 2)]), 0.079))
        k.add(f"arm{b_}", tube([P[0] - SIDE * 0.03 * s, P[0], P[1], P[2]], [0.044, 0.046, 0.041, 0.034], seg=16), BLUE, "seg4")
        d0 = unit(*(P[2] - P[1] + FACING * 0.03))
        for i, a in enumerate((-32, 0, 32)):
            a = math.radians(a); d = unit(*(d0 * math.cos(a) + SIDE * math.sin(a))); k.add(f"nail{b_}{i}", ell(P[2] + d * 0.036, (0.0125, 0.0125, 0.0135)), CLAW, "seg4", fuse=False, surface="shell")


LIP = [(40, 690), (150, 690), (262, 678), (330, 702), (420, 735), (500, 745), (560, 772), (612, 830), (642, 905), (640, 1000), (628, 1200), (40, 1200)]


def head(k):
    f = Snout(at(336, 308, 6), 170, 160, 3, -1, 9, ground=GROUND, scale=SCALE, mid=MID, off=(0, 0)); h = f.h
    k.add("skull", h.put(ell(f.own(500, 435, 0), (0.198, 0.19, 0.19))), BLUE, "head")
    o = f.own(500, 435, 0)
    k.add("muzzle", h.put(ell(o + (0, -0.105, -0.142), (0.158, 0.138, 0.108), rot=(-6, 0, 0))), BLUE, "head")
    k.add("snout", h.put(ell(o + (0, -0.13, -0.078), (0.12, 0.118, 0.1))), BLUE, "head")
    k.add("bridge", h.put(ell(o + (0, -0.09, 0.0), (0.12, 0.12, 0.12))), BLUE, "head")
    for s in (1, -1):
        k.add(f"cheek{s}", h.put(ell(o + (0.1 * s, -0.045, -0.095), (0.093, 0.115, 0.09))), BLUE, "head")

    def paint(P, C):
        q = (P - h.c) @ h.M - o; e = np.interp(np.abs(q[:, 0]), [0, 0.03, 0.07, 0.115, 0.15, 0.2], [-0.093, -0.098, -0.118, -0.128, -0.146, -0.2])       # its lip: a low peak in the middle, falling to the cheeks
        return mix(C, BELLY, inside(q[:, 2] - e, 0.0042) * inside(q[:, 1] + 0.045 - 0.3 * np.clip(-0.16 - q[:, 2], 0, 1), 0.006) * (P[:, 2] > at(0, 478)[2]) * (np.linalg.norm(q, axis=1) < 0.34))
    return f, paint


def features(k, f):
    h, tree = f.h, surface_of(k, 0.0068, 4)
    for s in (1, -1):
        o = f.own(500, 435, 0)
        def on(x, z, lift=0.0):                                                                 # the skin of the face, met from before it
            d = unit(x * 3.0 * s, -1, 0); p = h(o + np.array((x * s, -0.1, z)) + d * 0.4); q = tree.ray_cast(Vector(p), Vector(-h.way(d)))[0]; return np.array(q) + h.way(d) * lift
        L = spline([(0, -0.095, 0), (0.03, -0.1, 0), (0.07, -0.12, 0), (0.115, -0.13, 0), (0.15, -0.146, 0)], n=22)
        k.add(f"lip{s}", outward(tube([on(p[0], p[1]) for p in L], np.interp(np.linspace(0, 1, 22), [0, 0.7, 1], [0.0036, 0.0036, 0.001]), seg=7, per=1)), INK, "head", fuse=False)
        k.add(f"nostril{s}", outward(tube([on(0.031, -0.052), on(0.038, -0.043), on(0.048, -0.042)], [0.004, 0.0092, 0.0035], seg=8, per=3)), INK, "head", fuse=False)
        k.add(f"browline{s}", outward(tube([on(0.05, 0.075), on(0.068, 0.066), on(0.095, 0.061), on(0.12, 0.044)], [0.003, 0.0085, 0.0085, 0.002], seg=8, per=5)), INK, "head", fuse=False)
        R = [[(850, 560, 118), (940, 500, 142), (1040, 470, 160), (1140, 458, 172)], [(850, 640, 122), (950, 638, 146), (1040, 655, 160), (1128, 676, 170)], [(840, 715, 112), (900, 760, 130), (960, 795, 142), (1032, 822, 150)]]
        rays = [[h(f.own(x, y, q) * (s, 1, 1)) for x, y, q in r] for r in R]
        S, C, _ = veil(rays, (FINDARK, FIN, FINLIT, VEIN), cut=0.34, valley=None, thick=0.018, nq=11, fold=0.1); tint(k, f"ear{s}", S, C, "head", surface="skin")
        for i, r in enumerate(rays):
            k.add(f"rib{s}{i}", outward(tube(r, [0.026, 0.019, 0.0125, 0.0025], seg=10, per=5)), BLUE, "head", fuse=False, surface="scales")


def shell(k, f):
    """The top of its egg: a dome with a wall of its own, broken off along a jagged edge."""
    h = f.h; o = f.own(500, 435, 0); r = np.array((0.198, 0.19, 0.19)); ax = unit(0.05, 0.42, 1.0); X = unit(*np.cross((0, 1.0, 0), ax)); Y = np.cross(ax, X)
    # (degrees round from the front toward its near side, how far down the edge comes there)
    E = [(-180, 94), (-160, 78), (-138, 93), (-118, 74), (-100, 92), (-82, 70), (-58, 88), (-34, 62), (-10, 86), (6, 75), (18, 74), (38, 60), (60, 87), (76, 68), (94, 93), (110, 72), (130, 95), (152, 78), (180, 94)]
    A = np.unique(np.concatenate([np.linspace(-180, 180, 73)[:-1], [a for a, _ in E[:-1]]])); n = len(A); rim = np.interp(A, [a for a, _ in E], [q for _, q in E])
    V, C, rings = [], [], []
    T = np.concatenate([np.linspace(0.12, 1, 10)]); lift = 0.02
    def ring(g, l, col, dn=0.0):
        rings.append(len(V))
        for a, z in zip(A, rim):
            a, t = math.radians(a), math.radians(z * g + dn); d = -Y * math.cos(a) * math.sin(t) + X * math.sin(a) * math.sin(t) + ax * math.cos(t); V.append(o + d * (r + l)); C.append(srgb(col))
    for g in T: ring(g, lift + 0.012 * math.cos(g * 1.5), SHELL)
    ring(1.0, lift - 0.011, RIM); ring(0.9, lift - 0.02, SHELLD)
    for g in (0.6, 0.2): ring(g, lift - 0.02, SHELLD)
    F = [[rings[i] + j, rings[i] + (j + 1) % n, rings[i + 1] + (j + 1) % n, rings[i + 1] + j] for i in range(len(rings) - 1) for j in range(n)]
    V += [o + ax * (r + lift + 0.012), o + ax * (r + lift - 0.02)]; C += [srgb(SHELL), srgb(SHELLD)]; m = len(V)
    F += [[m - 2, rings[0] + (j + 1) % n, rings[0] + j] for j in range(n)] + [[m - 1, rings[-1] + j, rings[-1] + (j + 1) % n] for j in range(n)]
    V = np.array(V); C = np.array(C); q = (V - o) @ unit(0.75, 0.75, -0.2) / 0.2; k0 = len(T) * n
    C[:k0] = mix(C[:k0], SHELLD, 0.75 * smoothstep(0.55, 0.75, q[:k0]))
    tint(k, "shell", outward((h(V), F)), C, "head", surface="shell")
    # the broken edge, a darker lip along it that the eye can find
    P = [h(o + (-Y * math.cos(a) * math.sin(t) + X * math.sin(a) * math.sin(t) + ax * math.cos(t)) * (r + lift + 0.0)) for a, t in ((math.radians(a), math.radians(z)) for a, z in zip(A, rim))]
    from sculptkit import loop
    k.add("edge", loop(P, 0.0052, seg=6, per=1), "#6E6558", "head", fuse=False, surface="shell")


def big_eye(u, w):
    """A dark pool with a rim of white low and behind, slate in its foot and a great glint."""
    c = np.tile(srgb("#F2FAFC"), (len(u), 1)); r = np.hypot((u + 0.2) / 0.8, (w - 0.14) / 0.84)
    c[r < 1] = srgb("#141C28"); c[(r < 0.88) & (w < -0.12 + 0.12 * np.sin((u + 0.2) * 9))] = srgb("#4C586C"); c[np.hypot((u + 0.2) / 0.4, (w - 0.2) / 0.5) < 1] = srgb("#0C121B")
    c[np.hypot((u - 0.16) / 0.25, (w - 0.46) / 0.25) < 1] = 1.0
    return c


EYE = [(p[0], p[1]) for p in spline([(-0.98, -0.25, 0), (-0.9, 0.42, 0), (-0.45, 0.94, 0), (0.15, 0.96, 0), (0.7, 0.6, 0), (0.97, 0.0, 0), (0.86, -0.62, 0), (0.4, -0.94, 0), (-0.2, -0.98, 0), (-0.75, -0.7, 0)], per=5, closed=True)]


def stimel(src, out):
    k = Kit(src, coat="scales")
    cord = Cord([at(x, y, e) for x, y, _, e in LINE], [r / SCALE for _, _, r, _ in LINE], {q: SEEN(*w) for q, w in BACK.items()}, [], n=301)
    names = ["body", "seg1", "seg2", "seg3", "seg4", "head"];
    cord.stops = [(1.5, "body"), (4.0, "seg1"), (6.4, "seg2"), (8.6, "seg3"), (11.0, "seg4"), (12.6, "head")]                # each bone of the export's chain in its order, evenly down the line
    k.add("trunk", cord.tube(0, 13, seg=26, step=4), BLUE, "seg3")
    limbs(k); f, face = head(k); features(k, f); shell(k, f)
    pal = (FINDARK, FIN, FINLIT, VEIN); place = lambda x, y, _: at(x, y)
    fin = lambda nm, spec, **kw: b.add_fin(k, nm, spec, pal, cord=cord, place=place, **{**dict(valley=None, thick=0.02, nq=9), **kw})
    fin("dorsal", [(7.6, 502, 606, 0), (7.0, 552, 548, 0), (6.35, 612, 512, 0), (5.9, 646, 548, 0), (5.6, 676, 556, 0), (5.0, 722, 578, 0), (4.6, 736, 622, 0)], cut=(0.03, 0.05, 0.1, 0.3, 0.06, 0.08))
    fin("nape", [(12.8, 420, 456, -0.05), (12.1, 458, 510, -0.05), (11.6, 436, 546, -0.05)], cut=0.05); fin("nape2", [(11.45, 436, 550, -0.05), (10.95, 460, 594, -0.05), (10.4, 424, 622, -0.05)], cut=0.05)
    T = lambda x, y, e=0.0: at(x + 36, y - 8, -24 + e)
    for i, R in enumerate(([[T(834, 690), T(850, 672), T(858, 656), T(864, 640)], [T(822, 668), T(846, 640), T(860, 612), T(868, 588)], [T(812, 650), T(828, 612), T(838, 580), T(842, 548)], [T(807, 640), T(812, 610), T(812, 590), T(808, 574)]],
                          [[T(806, 638), T(790, 620), T(774, 610), T(748, 602)], [T(808, 652), T(786, 640), T(768, 636), T(742, 640)], [T(816, 672), T(800, 672), T(786, 676), T(772, 688)]])):
        S, C, _ = veil(R, pal, cut=0.09, valley=None, thick=0.024, nq=9); w = cord.share(np.zeros(len(S[0]))); tint(k, f"fluke{i}", S, C, "body", share=lambda P, w=w: w, surface="skin")

    def skin(P, C):
        j, a, d = cord.near(P); kk = cord.k[j]; a = np.abs(a); C = np.tile(srgb(BLUE), (len(P), 1))
        edge = np.interp(kk, [0, 3, 7.5, 9, 11, 13], [128, 128, 126, 122, 113, 108]); r = cord.R[j]
        low = inside((edge - a) * math.pi / 180 * r, 0.0045) * (P[:, 2] < at(0, 470)[2]) * (P[:, 2] > at(0, 836)[2])
        for Q, rr in k.limbs:
            Q = spline(Q, per=10); low = low * smoothstep(rr, rr + 0.008, np.linalg.norm(P[:, None] - Q[None], axis=2).min(1))
        C = mix(C, DEEP, 0.45 * smoothstep(60, 122, a) * (1 - low) * (P[:, 2] < at(0, 480)[2])); C = mix(C, BELLY, low)
        C = mix(C, BELLYD, low * 0.75 * inside(np.abs(P[:, 2] - at(0, 484)[2]) - 0.018, 0.012) * (kk > 11))                         # the shade under its chin
        return face(P, C)
    k.weigh = cord.weigh(names[:-1])
    build(k, skin=skin, voxel=0.0072, smooth=6, band=0.006, wband=0.03)
    E = []; o = f.own(500, 435, 0)
    for s in (1, -1):
        n = f.h.way(np.array((0.52, -0.85, 0.06)) * (s, 1, 1)); E.append((steady(k, f.h(o + np.array((0.106 * s, -0.155, -0.012))), n, reach=0.0025), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.057, 0.061), EYE, big_eye, BLUE, INK, up=f.h.way((0, 0, 1)), rimwide=1.12, shut=1.02, line=0.16, rings=32, segs=100))
    v.serpel.stilled(k, STILL)
    v.at_size(k, SIZE); k.export(out)


if __name__ == "__main__":
    stimel(*args())
