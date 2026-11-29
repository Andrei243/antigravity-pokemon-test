# Flapple's Gigantamax form sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/flapplegmax.py -- <Flapple-Gmax.glb> <out.glb>
# The Gigantamax Appletun is drawn by the games exactly as this form: appletungmax.py imports this script and calls
# flapplegmax(src, out) on its own export.
#
# The design, from the two pictures: a great apple with the little dragon on its stalk. Largest mass first: the apple,
# two thirds of the height and as wide, its lower half peach, its upper half deep red cut into the peach in tall sharp
# points, cream teardrops on the red; over its top a thick cap of orange nectar whose edge runs down in fat drips; a
# fat yellow-green crescent of a tail curled round the apple's +X side from high behind to its foot in front, its
# outer edge dark olive; out of the cap's middle a tan stalk curving up into the dragon's head under a mushroom hood
# of red apple skin, pink underneath, its jaw open forward; two little yellow wings standing up behind the hood.
# Flapple's own yellow eyes under the hood's rim. Crimson clouds beside the stalk. The skeleton is root and body
# (0, 0, 0.36) alone: everything is on the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, ribbon, slab, lathe, srgb, inside, smoothstep, unit, tri, eye_look, polygon, args,
                       sibling, on_ell, lumpy, max_clouds, MAX_RED)

fl = sibling("flapple")

MAROON, PEACH, CREAM = "#8E1C38", "#F2C49E", "#F8E2C6"
NECTAR, NECTAR_HI = "#F09A36", "#FCCB6A"
TAIL, TAIL_DK = "#D8DC6A", "#4E5A26"
STALK, STALK_DK = "#D2AE7E", "#6A5A2C"
HOOD, HOOD_UNDER, HOOD_SPOT = "#8A1E36", "#E26A7A", "#E894A0"
MOUTH, TONGUE = "#B03048", "#E2707E"
WING, WING_RIM = "#F6D648", "#E88A2A"
YELLOW, YELLOW_RIM, INK = fl.YELLOW, fl.YELLOW_RIM, fl.INK

APPLE_C, APPLE_R = np.array([0.0, 0.0, 0.35]), np.array([0.36, 0.345, 0.33])
STALK_PTS = [(0.0, 0.02, 0.63), (0.03, 0.04, 0.76), (0.025, 0.01, 0.86), (-0.005, -0.04, 0.925)]
STALK_RAD = [0.08, 0.055, 0.045, 0.045]
HEAD_C, HEAD_R = np.array([0.0, -0.075, 0.945]), np.array([0.07, 0.085, 0.052])
JAW_C, JAW_R = np.array([0.0, -0.1, 0.9]), np.array([0.058, 0.08, 0.026])
HOOD_C = np.array([0.0, -0.04, 0.975])
LIFT = 0.07                                    # how much higher the head stands than it was first built
HOOD_TILT = math.radians(18)                   # the hood's top tipped back, its front rim raised over the open jaw


def apple(k):
    k.add("apple", ell(APPLE_C, APPLE_R), PEACH, "body", surface="shell")
    # the red upper half, cut down into the peach in tall sharp points
    def red(P):
        th = np.arctan2(P[:, 1], P[:, 0])
        edge = 0.2 + 0.2 * (0.5 + 0.5 * tri(th * 7 / (2 * math.pi)))
        return inside(edge - P[:, 2], 0.004)
    k.paint(red, MAROON, on=["apple"])
    # cream teardrops on the red, pointing up
    drop = polygon([(0, 1), (0.55, 0.1), (0.5, -0.5), (0.0, -0.8), (-0.5, -0.5), (-0.55, 0.1)])
    for th, z in ((-120, 0.33), (-95, 0.37), (-70, 0.32), (-150, 0.37), (-40, 0.36), (-10, 0.31), (160, 0.34),
                  (60, 0.36), (110, 0.32), (-180, 0.31)):
        t = math.radians(th)
        d = (math.cos(t), math.sin(t), (z - APPLE_C[2]) / APPLE_R[2] * 1.1)
        p, n = on_ell(APPLE_C, APPLE_R, d)
        k.decal(p, n, (0.018, 0.038), CREAM, up=(0, 0, 1), eps=0.003, rings=6, segs=28, outline=drop)


def cap_edge(th):
    """The nectar's wavy lower edge, in the apple's unit height (z of its unit sphere) about the angle th."""
    return 0.52 + 0.1 * np.sin(5 * th + 0.4) + 0.05 * np.sin(3 * th + 1.3)


def cap(k):
    """The nectar: a lumpy dome over the apple's top that keeps rising to the stalk's foot, its lower edge wavy and
    running down over the red in long fat drips of unequal length. Its shell lies just outside the apple's and is
    drawn in under it below the wavy edge, so the edge is the surface's own and no rim stands out."""
    def shape(V):
        V = lumpy(6, 3, 0.045)(V)
        th = np.arctan2(V[:, 1], V[:, 0])
        z = V[:, 2] / np.linalg.norm(V, axis=1)
        under = smoothstep(cap_edge(th) - 0.12, cap_edge(th) + 0.04, z)
        V = V * (0.88 + 0.12 * under)[:, None]
        V[:, 2] *= 1 + 0.22 * smoothstep(0.35, 1.0, z)
        return V
    k.add("cap", ell(APPLE_C, APPLE_R * (1.075, 1.075, 1.07), deform=shape), NECTAR, "body", surface="shell")
    rs = np.random.RandomState(4)
    for i in range(13):
        th = 2 * math.pi * (i + 0.35 * rs.rand()) / 13
        drop = (0.05, 0.16, 0.09, 0.2, 0.07, 0.13, 0.06, 0.18, 0.1, 0.05, 0.15, 0.08, 0.12)[i]
        z0 = float(cap_edge(th)) * 0.95
        p, n = on_ell(APPLE_C, APPLE_R, (math.cos(th), math.sin(th), z0))
        top = p + n * 0.016 + np.array([0, 0, 0.02])
        q, m = on_ell(APPLE_C, APPLE_R, (math.cos(th), math.sin(th), z0 - drop / APPLE_R[2] * 1.05))
        bot = q + m * 0.022
        mid = (top + bot) / 2
        k.add(f"drip{i}", tube([top, mid, bot], [0.042, 0.036, 0.04]), NECTAR, "body", surface="shell")
    # light where the nectar bulges: a few soft blotches on the dome's shoulders
    for th in (-110, -40, 30, 150, 220):
        t = math.radians(th)
        c = np.array([math.cos(t) * 0.22, math.sin(t) * 0.21, 0.64])
        k.paint(lambda P, c=c: inside(np.linalg.norm((P - c) / (0.09, 0.08, 0.05), axis=1) - 1, 0.25),
                NECTAR_HI, on=["cap"])


def tail(k):
    """The broad crescent of a tail curled round the apple's front right: from its foot low on the front up the +X
    side, its tip rising to the nectar's edge; its pale face, a third of the apple's width at its widest, stands a
    little proud and is turned to the front camera; olive only along its inner edge."""
    pts, olive = [], []
    face = unit(0.52, -0.85, 0.17)
    for t in np.linspace(0, 1, 9):
        th = math.radians(-95 + 75 * t)                      # from the front round to the +X side
        z = 0.06 + 0.42 * t ** 0.9
        p, n = on_ell(APPLE_C, APPLE_R, (math.cos(th), math.sin(th), (z - APPLE_C[2]) / APPLE_R[2]))
        pts.append(p + n * (0.05 + 0.02 * math.sin(math.pi * t)))
        olive.append(p + n * 0.035 + unit(-0.55, -0.3, 0.78) * 0.035)
    widths = [0.05, 0.15, 0.21, 0.24, 0.23, 0.2, 0.15, 0.09, 0.03]
    k.add("tailrim", ribbon(olive, [w * 0.95 for w in widths], thick=0.03, face=face), TAIL_DK, "body", fuse=False,
          surface="shell")
    k.add("tail", ribbon(pts, widths, thick=0.045, face=face), TAIL, "body", fuse=False, surface="shell")


def stalk(k):
    k.add("stalk", tube(STALK_PTS, STALK_RAD), STALK, "body", surface="shell")
    def back(P):
        return inside(0.018 - P[:, 1], 0.004) * (P[:, 2] > 0.6) * (P[:, 2] < 0.86 + LIFT)
    k.paint(back, STALK_DK, on=["stalk"])
    k.add("head", ell(HEAD_C, HEAD_R), STALK, "body", surface="shell")
    k.add("jaw", ell(JAW_C, JAW_R, rot=(12, 0, 0)), STALK, "body", surface="shell")
    # the mouth open between the hood and the jaw: pink inside, a tongue on the jaw
    def mouth(P):
        q = (P - (0, -0.125, 0.85 + LIFT)) / (0.05, 0.05, 0.022)
        return inside(np.sqrt((q ** 2).sum(1)) - 1, 0.1)
    k.paint(mouth, MOUTH, on=["head", "jaw"])
    def tongue(P):
        q = (P - (0, -0.13, 0.845 + LIFT)) / (0.03, 0.05, 0.012)
        return inside(np.sqrt((q ** 2).sum(1)) - 1, 0.1)
    k.paint(tongue, TONGUE, on=["jaw"])


def hood(k):
    """The mushroom hood of red apple skin over the head, pink underneath, tipped back."""
    d = np.array([0.0, math.sin(HOOD_TILT), math.cos(HOOD_TILT)])
    k.add("hood", lathe(HOOD_C, d, [(0.0, 0.07), (0.05, 0.066), (0.1, 0.05), (0.135, 0.028), (0.15, 0.008),
                                     (0.148, -0.004), (0.0, -0.002)], seg=48), HOOD, "body", fuse=False,
          surface="shell")
    k.add("hoodunder", lathe(HOOD_C - d * 0.004, d, [(0.0, -0.002), (0.142, -0.002), (0.14, -0.012), (0.09, -0.022),
                                                     (0.0, -0.024)], seg=48), HOOD_UNDER, "body", fuse=False,
          surface="shell")
    rs = np.random.RandomState(8)
    a = np.array([1.0, 0, 0]); b = np.cross(d, a)
    for i in range(7):
        th = rs.rand() * 2 * math.pi
        rr = 0.04 + 0.08 * rs.rand()
        h = 0.07 * (1 - (rr / 0.15) ** 2) ** 1.1
        c = HOOD_C + d * (h + 0.002) + rr * (math.cos(th) * a + math.sin(th) * b)
        k.add(f"spot{i}", ell(c, (0.012, 0.012, 0.004), sub=2), HOOD_SPOT, "body", fuse=False, surface="shell")


def wings(k):
    """Two little yellow wings standing up behind the hood, turned to the front camera, in a shallow V."""
    leaf = [(0.0, 0.0), (0.03, 0.02), (0.045, 0.06), (0.04, 0.1), (0.018, 0.125), (0.0, 0.13), (-0.016, 0.11),
            (-0.022, 0.06), (-0.015, 0.02)]
    for s in (1, -1):
        root = np.array([s * 0.035, 0.0, 0.93 + LIFT])
        up = unit(s * 0.35, 0.15, 1.0)
        across = unit(0.85, 0.52, 0.0) if s > 0 else unit(0.85, 0.52, 0.0)
        k.add(f"wingrim{'R' if s > 0 else 'L'}", slab([(x * 1.2, y * 1.08 - 0.004) for x, y in leaf], root, across,
                                                       up, 0.012), WING_RIM, "body", fuse=False, surface="shell")
        k.add(f"wing{'R' if s > 0 else 'L'}", slab(leaf, root + np.cross(across, up) * 0.0 + unit(-0.52, -0.85, 0) * 0.007,
                                                    across, up, 0.012), WING, "body", fuse=False, surface="shell")


def clouds(k):
    for i, sh in enumerate(max_clouds((0.0, 0.02, 0.84), 0.22, 0.048, n=2, arc=360, turn=50, sweep=90, rise=0.2)):
        k.add(f"maxcloud{i}", sh, MAX_RED, "body", fuse=False, glow=MAX_RED)


EYE_D = (0.7, -0.62, -0.12)
EYE_HALF = (0.019, 0.023)


def lay_eyes(k, state):
    p, n = on_ell(HEAD_C, HEAD_R, EYE_D)
    k.decal(p, n, EYE_HALF, eye_look(state, fl.eye, srgb(STALK), srgb(INK)), up=(0, 0.25, 1), eps=0.002,
            rings=20, segs=56, mirror=True)


def flapplegmax(src, out):
    k = Kit(src, coat="shell")
    apple(k)
    cap(k)
    stalk(k)
    tail(k)
    hood(k)
    wings(k)
    clouds(k)
    k.build(voxel=0.0075, band=0.006, wband=0.05)
    k.eye_states(lambda state: lay_eyes(k, state))
    k.export(out)


if __name__ == "__main__":
    src, out_path = args()
    flapplegmax(src, out_path)
