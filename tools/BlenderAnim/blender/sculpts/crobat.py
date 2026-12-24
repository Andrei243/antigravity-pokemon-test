# Crobat (No. 169) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/crobat.py -- <the export's Crobat.glb> <out.glb>
# From its two pictures: a violet egg with four wings. Two long ears like horns laid back from the brow, yellow eyes cut
# slantwise with red pupils, a wide bared grin of white; the upper wings long and raised, a thick violet arm with two thorns
# at the wrist over teal skin; the lower pair short, violet, scalloped; two small clawed feet. The wings are drawn in the
# picture's own pixels with Golbat's Wing (golbat.py), shortened a third so that the body is seen in the game.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, inside, smoothstep, unit, spline, outward, srgb, args, sibling

B = sibling("golbat")
g, ramp, claw, over, eyes5, cutout, Wing, ease_root = B.g, B.ramp, B.claw, B.over, B.eyes5, B.cutout, B.Wing, B.ease_root
cast_on = sibling("pharaurum").cast_on

VIOLET, VIOLETLT, VIOLETDK = "#A561C6", "#C482E4", "#74418F"
TEAL, TEALLT, TEALDK = "#6CB4D2", "#8CD0EA", "#4A8CAC"
YELLOW, RED, INK = "#F7DC22", "#D42236", "#231430"

C, R = np.array([0, 0.0, 0.345]), np.array([0.142, 0.138, 0.172])


def add_body(b):
    A = lambda n, s, c=VIOLET, bone="body", **kw: b.add(n, s, c, bone, **kw)
    def egg(V):
        V = V.copy(); V[:, 0] *= 1 - 0.1 * V[:, 2]; V[:, 1] *= 1 - 0.1 * V[:, 2]; return V
    A("egg", ell(C, R, deform=egg)); A("crown", ell(C + (0, -0.004, 0.085), (0.112, 0.112, 0.085)))
    A("brow", tube([C + (0.016, -0.126, 0.098), C + (0.05, -0.117, 0.121), C + (0.086, -0.088, 0.143)], [0.012, 0.017, 0.015]), mirror=True)
    b.paint(lambda P: 0.6 * smoothstep(0.0, -0.13, P[:, 2] - C[2]), VIOLETDK, on=["egg"]); b.paint(lambda P: 0.6 * smoothstep(0.03, 0.13, P[:, 2] - C[2]), VIOLETLT, on=["egg", "crown", "brow"])
    # the ears: thick at the root, laid back and out, their points a little up
    for s, t in ((1, "R"), (-1, "L")):
        P = [C + over(p, s) for p in ((0.056, 0.0, 0.118), (0.092, 0.03, 0.172), (0.132, 0.082, 0.215), (0.168, 0.15, 0.238))]
        V, F = outward(blade(P, [0.05, 0.043, 0.0285, 0.004], (0.5 * s, 0.3, -0.8), 0.72)); v = np.clip((V[:, 2] - P[0][2]) / 0.12, 0, 1)
        b.add("ear" + t, (V, F), None, "ear" + t, tint=ramp(v, [(0, VIOLET), (1, VIOLETLT)]), fuse=False, surface="fur")
    for s, t in ((1, "R"), (-1, "L")):                                               # small feet of three claws
        h = C + (0.052 * s, -0.03, -0.155); A("shank" + t, tube([h, h + (0.004 * s, -0.004, -0.028)], [0.022, 0.017]))
        for i, a in enumerate((-0.55, 0.05, 0.6)):
            d = unit(math.sin(a) * 0.8 + 0.12 * s, -0.45, -0.85); p = h + (0.004 * s, -0.004, -0.028); L = 0.05 if i == 1 else 0.041
            b.add(f"claw{t}{i}", outward(tube([p, p + d * L * 0.5, p + d * L + (0, 0.004, -0.004)], [0.0135, 0.0105, 0.0015], seg=9, per=3)), VIOLETDK, "body", fuse=False, surface="fur")


GRIN = [(-0.092, 0.006), (-0.07, 0.027), (-0.04, 0.043), (0.0, 0.05), (0.04, 0.043), (0.07, 0.027), (0.092, 0.006), (0.086, -0.012), (0.06, -0.012), (0.03, -0.006), (0, -0.004), (-0.03, -0.006), (-0.06, -0.012), (-0.086, -0.012)]


def add_grin(b, tree):
    """The bared teeth: one white field under an arched lip, a dark line round it and three between the teeth."""
    f = cast_on(tree, (0, -1, 0.12), o=C + (0, 0, -0.004)); gx = 1.12
    b.add("lip", cutout(f, [(x * gx, 0.018 + (z - 0.018) * 1.32) for x, z in GRIN], 0.0022, 0.006, 0.02), INK, "body", fuse=False, surface="skin"); b.add("teeth", cutout(f, GRIN, 0.0058, 0.0075, 0.02), "#EFEFEF", "body", fuse=False, surface="shell")
    for i, x in enumerate((-0.042, 0.0, 0.042)):
        P = f(np.array([x, x * 1.02, x * 1.04]), np.array([0.046 - abs(x) * 0.25, 0.02, -0.007]), 0.0066); b.add(f"gap{i}", outward(tube(P, [0.0012, 0.0032, 0.0014], seg=6, per=3)), INK, "body", fuse=False, surface="skin")


def add_wings(b):
    q = 0.00152
    w = Wing(b, "wing{s}", (250, 240), C + (0.12, 0.022, 0.05), q, up=0.00192, back=9, cup=0.07)
    O = [(236, 238), (222, 214), (206, 196), (192, 172), (178, 150), (160, 132), (138, 120), (110, 112), (80, 110), (45, 113), (14, 120), (58, 130), (88, 142), (108, 158), (122, 182), (129, 204), (133, 228), (155, 228), (185, 233), (236, 245)]
    w.skin("web", O, [((178, 146), (133, 228)), ((178, 146), (14, 120)), ((178, 146), (240, 242))], (TEALDK, TEAL, TEALLT))
    w.arm("arm", [(262, 244), (240, 238), (220, 210), (203, 182), (191, 156), (180, 141)], [0.026, 0.0235, 0.0215, 0.0205, 0.021, 0.0245], (VIOLETDK, VIOLET, VIOLETLT))
    w.arm("finger", [(182, 144), (163, 127), (132, 113), (95, 106), (50, 109), (12, 121)], [0.0245, 0.022, 0.018, 0.0145, 0.0105, 0.003], (VIOLETDK, VIOLET, VIOLETLT))
    for i, (p, e) in enumerate((((186, 146), (196, 121)), ((169, 131), (177, 103)))):
        w.arm(f"thorn{i}", [p, ((p[0] + e[0]) / 2 - 1, (p[1] + e[1]) / 2 + 1), e], [0.0185, 0.011, 0.0012], (VIOLET, VIOLET, VIOLETLT), seg=10, per=4)
    l = Wing(b, "lowerWing{s}", (258, 278), C + (0.118, 0.03, -0.045), q * 1.02, up=0.00195, back=16, cup=0.05)
    O = [(256, 273), (228, 277), (196, 279), (165, 283), (143, 290), (125, 300), (112, 316), (104, 336), (97, 365), (116, 349), (134, 336), (152, 329), (168, 332), (179, 339), (187, 348), (194, 330), (205, 312), (220, 298), (234, 288), (256, 285)]
    l.skin("fan", O, [((190, 282), (187, 348)), ((190, 282), (97, 365)), ((190, 282), (256, 280))], (VIOLETDK, VIOLET, VIOLETLT), thick=0.01)
    l.arm("limb", [(264, 279), (232, 280), (196, 282), (160, 286), (128, 299), (108, 328), (97, 364)], [0.02, 0.0175, 0.016, 0.0145, 0.0125, 0.0095, 0.002], (VIOLETDK, VIOLET, VIOLETLT))


EYE = [(-1.0, -0.36), (-0.4, 0.06), (0.25, 0.52), (0.95, 1.0), (1.0, 0.35), (0.86, -0.3), (0.45, -0.8), (-0.05, -0.95), (-0.55, -0.8)]


def look(u, v):
    c = np.tile(srgb(YELLOW), (len(u), 1)); m = inside(np.hypot((u - 0.08) / 0.34, (v - 0.12) / 0.42) - 1, 0.12)[:, None]; return c * (1 - m) + srgb(RED) * m


def crobat(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    add_body(b); add_grin(b, b.skin(0.0062, 4)); add_wings(b)
    ob = b.build(voxel=0.0062, smooth=4, band=0.005, wband=0.03); ease_root(ob, ("wingR", "wingL", "lowerWingR", "lowerWingL"), 0.12, 0.24)
    P = [C + (0.062 * s, -0.12, 0.106) for s in (1, -1)]; N = [unit(0.48 * s, -1, 0.34) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.0385, 0.0335), EYE, look, "#B46FD6", INK, rim=INK, rimwide=1.17, cut=(0.16, 0.42), shut=0.95, lw=0.21, bone="body")
    k.export(out)


if __name__ == "__main__":
    crobat(*args())
