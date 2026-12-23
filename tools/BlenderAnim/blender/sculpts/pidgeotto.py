# Pidgeotto sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pidgeotto.py -- <the export's Pidgeotto.glb> <out.glb>
# Pidgey grown (pidgey.py's helpers on a taller frame): a cream breast and belly, a brown nape that comes forward to a point
# at each shoulder, a long red crest that springs from the beak, cuts the eyes and streams back past the nape, a black
# bracket behind each eye, a short closed pink beak, wings half open, brown along the arm with cream feathers in two rows,
# a long fan of a tail in red and yellow, feathered thighs over strong pink feet. Pidgeot takes its wing and its tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

pg = sibling("pidgey")
gr, Bird, ramp, plume, lock = pg.gr, pg.Bird, pg.ramp, pg.plume, pg.lock
BROWN, BROWNDK, BROWNLT, CREAM, CREAMDK, CREAMLT, BLACK = pg.BROWN, pg.BROWNDK, pg.BROWNLT, pg.CREAM, pg.CREAMDK, pg.CREAMLT, pg.BLACK
RED, REDDK, REDLT, GOLD, GOLDLT = "#CF3F50", "#A32A3E", "#E2665F", "#E0B24C", "#EBCB74"

H, HR = np.array([0, -0.1, 0.565]), np.array([0.094, 0.1, 0.093])
DE = unit(0.74, -0.66, 0.06)


class Wing(gr.Wing):
    """A wing half open: the arm raised from the shoulder to a high wrist, the long feathers fanned out from it, in a plane
    near straight sideways that both of the game's cameras see. root, grow, EX and ARM are the bird's own."""
    EX = unit(0.95, 0.31, 0)
    ARM = [(-0.05, -0.08), (0.045, -0.01), (0.11, 0.09), (0.145, 0.21), (0.185, 0.31), (0.26, 0.335)]


def dress(w, long=0.5, width=0.082, far=78.0, near=2.0, primaries=8, secondaries=6, front=(CREAM, CREAMLT), back=(CREAMDK, CREAM), arm=BROWN, radii=(0.07, 0.052, 0.042, 0.036, 0.03, 0.01), high=0.16, up=0.0):
    """The wing's feathers: the long ones cream, over them a row of cream in front and brown behind, and the brown arm."""
    w.arm(arm, radii=radii)
    q = lambda f, g, s: np.where((s > 0)[:, None], ramp(f, [(0, CREAMDK), (0.45, front[0]), (1, front[1])]), ramp(f, [(0, CREAMDK), (0.5, back[0]), (1, back[1])])) * (1 - 0.13 * (g > 0.5) - 0.05 * (g == 0))[:, None]
    for i in range(secondaries):
        t = i / secondaries; r = w.on(0.02 + 0.93 * t); w.feather(r + (0, -0.01), near - 6 + (12 + up * 0.5) * t, long * (0.52 + 0.33 * t), width, q, off=-0.008 + 0.0013 * i, thick=0.02)
    for i in range(primaries):
        t = i / (primaries - 1); r = w.on(1.0) + np.array([-0.012 + 0.04 * t, -0.012 + 0.012 * t])
        w.feather(r, near + 10 + (far - near - 10) * t ** 1.05, long * (0.86 + 0.18 * math.sin(math.pi * (0.1 + 0.72 * t))), width * (1 - 0.12 * t), q, off=0.001 + 0.0017 * i, thick=0.02)
    pale = lambda f, g, s: ramp(f, [(0, CREAM), (1, CREAMLT)]) * (1 - 0.13 * (g > 0.5))[:, None]
    dark = lambda f, g, s: ramp(f, [(0, BROWNDK), (0.5, BROWN), (1, BROWNLT)]) * (1 - 0.13 * (g > 0.5))[:, None]
    w.coverts((high, high * 1.45), 0.082, pale, 8, 0.02, far=far * 0.72, near=near - 6, faces=(1,), thick=0.02, drop=-0.01)
    w.coverts((high * 1.15, high * 1.6), 0.09, dark, 8, 0.02, far=far * 0.72, near=near - 6, faces=(-1,), thick=0.02, drop=-0.02)


def poly(y, z, O, edge):
    """1 inside a side-view outline (y, z), eased over its edge."""
    O = np.array(O, float); inn = np.zeros(len(y), bool)
    for (a, c), (d, e) in zip(O, np.roll(O, -1, axis=0)):
        inn ^= ((c > z) != (e > z)) & (y < (d - a) * (z - c) / (e - c + 1e-12) + a)
    return inside(np.where(inn, -1, 1) * pg.edge_of(np.stack([y, z], 1), O), edge)


def fan(b, o, d, side, items, bone="tail", bend=0.04):
    """A tail: feathers from one root spread in the plane of d and side; items (sideways, length, half width, colours, notch)."""
    d = unit(*d); side = np.array(side, float); side = unit(*(side - d * (side @ d))); face = np.cross(d, side)
    for i, (a, L, w, st) in enumerate(items):
        e = unit(*(d + side * a)); q = np.array(o, float) + side * a * 0.05 + face * 0.0035 * (i % 3)
        P = [q, q + e * L * 0.35 + (0, 0, bend * 0.4), q + e * L * 0.75 + (0, 0, bend * 0.35), q + e * L]
        plume(b, f"tail{i}", P, np.array([0.42, 0.62, 0.86, 1.0, 0.94, 0.05]) * w, st, bone, tuple(face), thick=0.02, n=16, dark=0.16)
        for s, l in ((1, 0.1), (-1, 0.13)):                       # its torn end: two short points beside the middle one
            p = q + e * L * 0.93 + np.cross(face, e) * s * w * 0.55; b.add(f"tailend{i}{s}", lock(p - e * L * 0.2, e + np.cross(face, e) * s * 0.1, L * (0.2 + l), w * 0.86, 0.0165, up=face, flick=0.0), st[-1][1], bone, fuse=False)


def add_body(b):
    b.add("breast", ell((0, -0.07, 0.385), (0.124, 0.12, 0.15), rot=(-10, 0, 0)), CREAM, "body")
    b.add("belly", ell((0, -0.005, 0.27), (0.12, 0.13, 0.145), rot=(-14, 0, 0)), CREAM, "body")
    b.add("middle", ell((0, -0.045, 0.325), (0.123, 0.124, 0.12), rot=(-12, 0, 0)), CREAM, "body")
    b.add("back", ell((0, 0.05, 0.36), (0.1, 0.1, 0.14), rot=(22, 0, 0)), CREAM, "body")
    b.add("rump", ell((0, 0.125, 0.27), (0.07, 0.085, 0.065), rot=(-14, 0, 0)), CREAM, "body")
    b.add("neck", tube([(0, -0.055, 0.44), (0, -0.078, 0.505), H + (0, 0.004, 0)], [0.1, 0.09, 0.088]), CREAM, "head")
    b.add("head", ell(H, HR), CREAM, "head")
    b.add("thigh", ell((0.066, -0.018, 0.175), (0.055, 0.074, 0.075), rot=(-8, 0, 0)), CREAM, "leg{s}", mirror=True)
    b.paint(lambda P: 0.7 * smoothstep(0.28, 0.2, P[:, 2] - 0.4 * np.clip(P[:, 1], 0, 1)) * (P[:, 1] > -0.2), CREAMDK, on=["belly", "rump"])
    # brown: the nape, forward in a point at the shoulder, down the back to the tail
    b.paint(lambda P: poly(P[:, 1], P[:, 2], [(0.4, 0.1), (0.2, 0.17), (0.09, 0.27), (0.03, 0.34), (-0.07, 0.385), (-0.115, 0.42), (-0.11, 0.47), (-0.085, 0.51), (-0.08, 0.6), (-0.12, 0.7), (0.4, 0.7)], 0.004), BROWN)
    b.paint(lambda P: inside(H[2] + 0.03 - P[:, 2], 0.004) * inside(np.abs(P[:, 0]) - 0.075, 0.006) * inside(P[:, 1] - 0.05, 0.02), REDDK)
    b.paint(lambda P: 0.5 * smoothstep(0.03, 0.12, P[:, 1]), BROWNDK, on=["back", "neck"])


# the black bracket behind the eye, and the eye itself, in the drawing's pixels about the eye's middle
BRACKET = [(6, -16), (12, -12), (24, -8), (35, -3), (35, 12), (29, 26), (21, 38), (20, 22), (22, 9), (16, 5), (6, 3)]
EYE = [(-0.95, -0.5), (-0.5, 0.05), (0.1, 0.55), (0.6, 0.86), (0.98, 1.0), (1.0, 0.3), (0.72, -0.5), (0.2, -0.86), (-0.45, -0.88)]


def add_head(b, tree):
    p = on_ell(H, HR, DE)[0]; q = 0.0021; n = unit(0.93, -0.36, 0.0)
    pg.on_face(b, tree, p, n, [(X * q, -Y * q) for X, Y in BRACKET], "bracket", BLACK)
    pg.beak(b, H + (0, -0.09, -0.012), size=0.98, gape=0)
    # the crest: from between the eyes up over the crown and back in one sheaf, its ends free behind the nape
    S = [(0, REDDK), (0.18, RED), (0.5, REDLT), (0.75, RED), (1, REDDK)]; T = [(0, RED), (0.3, REDLT), (0.6, RED), (1, REDDK)]
    for i, (P, w, st) in enumerate((
            ([(0.0, -0.104, 0.012), (0.0, -0.088, 0.066), (0.004, -0.02, 0.118), (0.016, 0.08, 0.114), (0.045, 0.19, 0.078), (0.09, 0.3, 0.01)], [0.004, 0.02, 0.034, 0.034, 0.024, 0.0006], T),
            ([(0.012, -0.102, 0.008), (0.046, -0.085, 0.052), (0.06, -0.015, 0.1), (0.066, 0.07, 0.098), (0.1, 0.18, 0.06), (0.155, 0.285, 0.035)], [0.005, 0.021, 0.034, 0.034, 0.022, 0.0006], S),
            ([(-0.012, -0.102, 0.008), (-0.046, -0.085, 0.052), (-0.06, -0.015, 0.1), (-0.05, 0.07, 0.096), (-0.022, 0.165, 0.052), (0.02, 0.27, -0.02)], [0.005, 0.021, 0.034, 0.034, 0.024, 0.0006], S),
            ([(0.018, -0.1, 0.004), (0.068, -0.074, 0.03), (0.096, -0.01, 0.064), (0.1, 0.06, 0.062), (0.112, 0.14, 0.018), (0.142, 0.2, -0.035)], [0.004, 0.018, 0.03, 0.03, 0.02, 0.0006], T),
            ([(-0.018, -0.1, 0.004), (-0.068, -0.074, 0.03), (-0.096, -0.01, 0.064), (-0.098, 0.06, 0.06), (-0.082, 0.14, 0.014), (-0.05, 0.2, -0.045)], [0.004, 0.018, 0.03, 0.03, 0.02, 0.0006], T))):
        L = [H + np.array(a) for a in P]; m = np.mean([q_[0] for q_ in P[:4]]) / 0.09
        plume(b, f"crest{i}", L, w, st, "head", unit(m * 1.1 + 0.02, -0.12, 0.8), thick=0.034, n=24, dark=0.1)
    plume(b, "quiff", [H + np.array(a) for a in ((0.004, -0.112, 0.03), (0.01, -0.118, 0.075), (0.022, -0.105, 0.125))], [0.008, 0.012, 0.0006], [(0, REDDK), (1, RED)], "head", (0.6, -0.8, 0.1), thick=0.016, n=10)


def cuffs(b, top, r, colour=(CREAM, CREAMLT), n=7, L=0.07):
    """The thigh's feathers ending over the bare shank."""
    for i in range(n):
        a = 2 * math.pi * i / n + 0.35; o = np.array([math.sin(a), -math.cos(a), 0])
        b.add(f"cuff{i}", lock(np.array(top) + o * r * 0.62 + (0, 0, L * 0.5), (o[0] * 0.12, o[1] * 0.12, -1), L * 1.15, r * 1.05, 0.02, up=o, flick=0.06), colour[i % 2], "leg{s}", fuse=False, mirror=True)


def pidgeotto(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0078, 4)
    pg.foot(b, (0.082, -0.05), (0.075, -0.022, 0.13), r=0.0185, long=0.112, turn=9)
    cuffs(b, (0.075, -0.022, 0.118), 0.042)
    add_head(b, tree)
    dress(Wing(b, (0.105, -0.01, 0.405), 0.72), long=0.42, far=66)
    r, y = [(0, REDDK), (0.4, RED), (1, REDLT)], [(0, "#B98A34"), (0.4, GOLD), (1, GOLDLT)]
    fan(b, (0, 0.14, 0.265), (0.42, 0.8, -0.3), (0.62, -0.2, 0.7), [(-0.52, 0.26, 0.03, r), (0.52, 0.26, 0.03, r), (-0.27, 0.285, 0.03, y), (0.27, 0.285, 0.03, y), (0.0, 0.3, 0.032, r)])
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.035)
    pg.ease_wings(k, 0.5)
    pg.lay_eyes(b, on_ell(H, HR, DE)[0], DE, (0.034, 0.0275), outline=EYE, pupil=(0.34, 0.56, (0.1, -0.22)), brow=(0.05, 0.5))
    k.export(out)


if __name__ == "__main__":
    pidgeotto(*args())
