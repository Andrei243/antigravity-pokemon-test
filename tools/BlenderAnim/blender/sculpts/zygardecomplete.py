# Zygarde's Complete Forme sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zygardecomplete.py -- <the export's Zygarde-Complete.glb> <out.glb>
#
# Another body: an armoured giant, dark taupe and green, kin to zygarde.py and zygardemega.py by its colours, its
# hexagons and its cyan eyes (zygardemega.py's eye, through sibling). From the references, the masses by size: (1) two
# great wings from the back of the shoulders, flat fins peaking a little over the head, widest in their middle and
# tapering to a notched end near the ground, the +X one splashed red and salmon, the -X one blue; (2) the trunk: a broad chest plate swelling into
# high shoulders, a rainbow zigzag across it (blue at one end, white, orange at the other), a green hexagon over it, a
# narrow waist with a green bone-shaped mark down it and a white hexagon; (3) thick legs set wide, green hexagon plates
# with a white one at the knee and the ankle; (4) arms hanging forward with great green hexagon gauntlets and three white
# claws each; (5) a tail curling down behind toward +X with green hexagons; (6) a small head under a crown of dark spikes,
# a green face with cyan eyes and a white streak between them.
# Bones: body (0, 0, 0.48); head (0, -0.01, 0.66); armR/L (+-0.09, 0, 0.6); capeR/L (+-0.04, 0.04, 0.6);
# legR/L (+-0.07, 0, 0.36).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, slab, ribbon, spline, frames, on_ell, srgb, inside, tri, unit, eye_look,
                       polygon, sibling, args)

z_ = sibling("zygarde")
zm = sibling("zygardemega")
HEX = z_.HEX
GREEN, GREEN2, WHITE, RED, BLUE, SALMON, CYAN = zm.GREEN, zm.GREEN2, zm.WHITE, zm.RED, zm.BLUE, zm.SALMON, zm.CYAN
TAUPE, DARK, ORANGE = "#544848", "#3A322E", "#F0902A"

CHEST_C, CHEST_R = np.array([0.0, -0.02, 0.588]), np.array([0.138, 0.097, 0.105])
WAIST_C, WAIST_R = np.array([0.0, -0.005, 0.47]), np.array([0.066, 0.055, 0.075])
HEAD_C, HEAD_R = np.array([0.0, -0.05, 0.716]), np.array([0.06, 0.06, 0.062])


def hexo(r, turn=30):
    return [(r * math.cos(math.radians(60 * i + turn)), r * math.sin(math.radians(60 * i + turn))) for i in range(6)]


def claw(base, d, length, w):
    base = np.array(base, float); d = unit(*d)
    side = np.cross(d, (0, 0, 1.0))
    if np.linalg.norm(side) < 1e-3:
        side = np.array([1.0, 0, 0])
    side /= np.linalg.norm(side)
    face = np.cross(d, side)
    return hull([base + side * w, base - side * w, base + face * w * 0.8, base - face * w * 0.8,
                 base + d * length * 0.6 + side * w * 0.45 + face * w * 0.2, base + d * length * 0.6 - side * w * 0.45,
                 base + d * length])


def trunk(k):
    k.add("chest", ell(CHEST_C, CHEST_R), TAUPE, "body")
    k.add("pauldron", ell((0.125, -0.005, 0.638), (0.08, 0.078, 0.072)), TAUPE, "arm{s}", mirror=True)
    k.add("collar", ell((0.0, 0.02, 0.665), (0.095, 0.066, 0.055)), TAUPE, "body")
    k.add("waist", ell(WAIST_C, WAIST_R), TAUPE, "body")
    k.add("hips", ell((0.0, 0.0, 0.39), (0.095, 0.065, 0.06)), TAUPE, "body")
    # the rainbow zigzag across the chest: white in the middle, orange toward +X, blue toward -X
    def zig(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        line = 0.598 + 0.014 * (2 * np.abs(((x / 0.06) % 1) - 0.5) - 0.5) + 0.06 * (np.abs(x) / 0.13) ** 2
        return inside(np.abs(z - line) - 0.007, 0.0025) * (y < -0.04) * (np.abs(x) < 0.15)
    k.paint(zig, WHITE, on=["chest", "pauldron"])
    k.paint(lambda P: zig(P) * inside(0.07 - P[:, 0], 0.01), ORANGE, on=["chest", "pauldron"])
    k.paint(lambda P: zig(P) * inside(P[:, 0] + 0.07, 0.01), BLUE, on=["chest", "pauldron"])
    # the green hexagon over the zigzag, and the bone-shaped mark down the waist with a white hexagon beside it
    p, n = on_ell(CHEST_C, CHEST_R, (0, -1, 0.42))
    k.decal(p, n, (0.04, 0.026), GREEN, outline=HEX, eps=0.003, rings=8, segs=48)
    for z, h in ((0.535, 0.026), (0.425, 0.026)):
        p, n = on_ell(WAIST_C if z < 0.5 else CHEST_C, WAIST_R if z < 0.5 else CHEST_R, (0, -1, (z - 0.47) * 4))
        k.decal(p, n, (h, h * 0.8), GREEN, outline=HEX, eps=0.003, rings=8, segs=48)
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.014, 0.002) * inside(np.abs(P[:, 2] - 0.48) - 0.06, 0.002)
            * (P[:, 1] < -0.03), GREEN, on=["waist", "chest", "hips"])
    p, n = on_ell(WAIST_C, WAIST_R, (0.75, -1, 0.1))
    k.decal(p, n, (0.012, 0.012), WHITE, outline=HEX, eps=0.004, rings=6, segs=48)


def legs(k):
    for s, sn in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        P = [np.array(p) * m for p in ((0.07, 0.0, 0.39), (0.105, -0.03, 0.23), (0.12, -0.01, 0.08))]
        k.add("thigh" + sn, ell(np.array((0.078, 0.0, 0.33)) * m, (0.07, 0.072, 0.09)), TAUPE, "leg" + sn)
        k.add("leg" + sn, tube(P, [0.066, 0.052, 0.05], seg=20), TAUPE, "leg" + sn)
        k.add("foot" + sn, ell(np.array((0.125, -0.05, 0.034)) * m, (0.062, 0.08, 0.034)), TAUPE, "leg" + sn)
        # the ankle's green band
        k.paint(lambda Q, s=s: inside(np.abs(Q[:, 2] - 0.085) - 0.02, 0.002) * (s * Q[:, 0] > 0.04), GREEN,
                on=["leg" + sn, "foot" + sn])
        # the knee's plates: green hexagons and a white one
        kn = P[1]
        for d, h, col, e in (((0.2 * s, -1, 0.0), 0.034, GREEN, 0.003), ((0.9 * s, -0.6, 0.15), 0.026, GREEN, 0.003),
                             ((0.25 * s, -1, 0.75), 0.019, WHITE, 0.005)):
            p, nn = on_ell(kn, (0.046, 0.046, 0.046), d)
            k.decal(p, nn, (h, h), col, outline=HEX, eps=e, rings=6, segs=48)
        # a white hexagon on the toe, a green one above the heel
        p, nn = on_ell(np.array((0.125, -0.05, 0.034)) * m, (0.062, 0.08, 0.034), (0, -1, 0.6))
        k.decal(p, nn, (0.024, 0.02), WHITE, outline=HEX, eps=0.003, rings=6, segs=48)


def arms(k):
    for s, sn in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        sh, el, wr = (np.array(p) * m for p in ((0.14, -0.01, 0.61), (0.19, -0.05, 0.495), (0.195, -0.125, 0.415)))
        k.add("arm" + sn, tube([sh, el, wr], [0.05, 0.042, 0.036], seg=18), TAUPE, "arm" + sn)
        g = wr + np.array((0.0, -0.01, -0.02))
        k.add("gauntlet" + sn, ell(g, (0.055, 0.05, 0.062), rot=(-25, 0, 0)), GREEN, "arm" + sn)
        # a darker green hexagon on its outer face
        p, n = on_ell(g, (0.055, 0.05, 0.062), (0.8 * s, -0.6, 0.1))
        k.decal(p, n, (0.022, 0.022), "#5E9E22", outline=HEX, eps=0.003, rings=6, segs=48)
        p, n = on_ell(g, (0.055, 0.05, 0.062), (0.2 * s, -1, 0.35))
        k.decal(p, n, (0.017, 0.017), WHITE, outline=HEX, eps=0.004, rings=6, segs=48)
        # three white claws out of the gauntlet, curving down and forward
        for j, dx in enumerate((-0.025, 0.0, 0.025)):
            b = g + np.array((dx * s, -0.04, -0.03))
            k.add(f"claw{sn}{j}", claw(b, (0.15 * s, -0.55, -1), 0.07 - 0.012 * abs(j - 1), 0.012), WHITE,
                  "arm" + sn, fuse=False, surface="shell")


def tail(k):
    T = [(0.0, 0.06, 0.38), (0.06, 0.17, 0.27), (0.13, 0.22, 0.13), (0.21, 0.21, 0.05), (0.28, 0.15, 0.035)]
    k.add("tail", tube(T, [0.052, 0.045, 0.037, 0.028, 0.016], seg=18), TAUPE, "body")
    for t in (1.6, 2.6, 3.4):
        i0 = int(t); f = t - i0
        c = np.array(T[i0]) * (1 - f) + np.array(T[i0 + 1]) * f
        r = 0.052 - 0.009 * t
        d = unit(0.3, -0.5, 0.8)
        k.decal(c + d * r, d, (0.017, 0.017), GREEN, outline=HEX, eps=0.003, rings=6, segs=48)


def head(k):
    k.add("head", ell(HEAD_C, HEAD_R), TAUPE, "head")
    k.add("jaw", ell(HEAD_C + (0, -0.012, -0.036), (0.038, 0.041, 0.029)), TAUPE, "head")
    # the crown of dark spikes, raying up and back
    for j, (ax, h) in enumerate(((0, 0.1), (22, 0.084), (-22, 0.084), (45, 0.065), (-45, 0.065))):
        a = math.radians(ax)
        d = unit(math.sin(a), 0.38, math.cos(a))
        b = HEAD_C + np.array((0.036 * math.sin(a), 0.006, 0.036 * math.cos(a)))
        side = unit(math.cos(a), 0, -math.sin(a))
        fwd = np.cross(d, side)
        k.add(f"crown{j}", hull([b + side * 0.017, b - side * 0.017, b + fwd * 0.014, b - fwd * 0.014,
                                 b + d * h * 0.55 + side * 0.008, b + d * h * 0.55 - side * 0.008, b + d * h]),
              DARK, "head", fuse=False, surface="shell")
    # the green face, and the white streak up its middle
    k.decal(on_ell(HEAD_C, HEAD_R, (0, -1, 0.05))[0], (0, -1, 0.05), (0.05, 0.036), GREEN, eps=0.0025, rings=10, outline=polygon([(-1, 0.75), (1, 0.75), (0.45, -0.85), (-0.45, -0.85)]),
            segs=48)
    k.decal(on_ell(HEAD_C, HEAD_R, (0, -1, 0.42))[0], unit(0, -1, 0.42), (0.006, 0.019), WHITE, eps=0.004,
            rings=6, segs=40)


CW, CK, CC = srgb(WHITE), srgb("#141012"), srgb(CYAN)
EYE_D = (0.45, -0.88, 0.02)


def eyes(k, state):
    p, n = on_ell(HEAD_C, HEAD_R, EYE_D)
    look = eye_look(state, zm.eye_open, srgb(GREEN), CK, line=0.18)
    k.decal(p, n, (0.0162, 0.0144), look, eps=0.0045, rings=20, segs=56, mirror=True)


# The wing's outline in its own plane: a along it, out and back from the shoulder; b up it. It leaves the back at the
# shoulder, peaks a little over the head, is widest in its middle (some 0.23, a quarter of the height) and tapers to a
# ragged, notched lower end near the ground.
WING = [(0.0, -0.12), (0.0, 0.06), (0.05, 0.16), (0.1, 0.2), (0.16, 0.17), (0.24, 0.06), (0.31, -0.12), (0.36, -0.32),
        (0.4, -0.52), (0.38, -0.6), (0.345, -0.55), (0.31, -0.62), (0.275, -0.55), (0.24, -0.6), (0.21, -0.5),
        (0.17, -0.36), (0.11, -0.24), (0.05, -0.17)]
WING_THICK = 0.035


def capes(k):
    """The great wings: flat fins from the back of the shoulders, peaking over the head and falling behind and out.
    Each stands upright in a plane turned out and back, so the front camera sees the +X one's face and the back camera
    both; the -X one a little smaller and further back."""
    for s, sn in ((1, "R"), (-1, "L")):
        if s > 0:
            ex, sa, sb = unit(0.85, 0.5, 0), 1.0, 1.0
            marks = [((0.25, -0.2), 0.036, RED), ((0.31, -0.27), 0.033, RED), ((0.22, -0.31), 0.032, RED),
                     ((0.28, -0.38), 0.035, RED), ((0.33, -0.46), 0.03, RED), ((0.29, -0.53), 0.03, SALMON)]
        else:
            ex, sa, sb = unit(-1, 0.15, 0), 0.85, 0.95     # out to the side: a wing turned back would be edge-on to the back camera
            marks = [((0.2, -0.24), 0.032, BLUE), ((0.25, -0.34), 0.03, BLUE), ((0.19, -0.42), 0.028, BLUE)]
        ez = unit(0, 0.2, 1)
        o = np.array((0.07 * s, 0.08 if s > 0 else 0.1, 0.64))
        k.add("cape" + sn, slab([(a * sa, b * sb) for a, b in WING], o, ex, ez, WING_THICK), TAUPE, "cape" + sn,
              fuse=False, surface="shell")
        # the splashes of colour on both faces
        exn = np.array(ex, float)
        ezn = ez - exn * (ez @ exn); ezn /= np.linalg.norm(ezn)
        n = np.cross(exn, ezn)
        for j, ((a, b), r, col) in enumerate(marks):
            c = o + exn * a * sa + ezn * b * sb
            for side in (1, -1):
                k.add(f"capemark{sn}{j}{'f' if side > 0 else 'b'}",
                      slab(hexo(r), c + n * side * (WING_THICK / 2 + 0.002), exn, ezn, 0.005), col, "cape" + sn,
                      fuse=False, surface="shell")


def zygardecomplete(src, dst):
    k = Kit(src, coat="scales")
    trunk(k)
    legs(k)
    arms(k)
    tail(k)
    head(k)
    capes(k)
    k.build(voxel=0.0058, smooth=4, band=0.004, wband=0.05)
    k.eye_states(lambda state: eyes(k, state))
    k.export(dst)


if __name__ == "__main__":
    zygardecomplete(*args())
