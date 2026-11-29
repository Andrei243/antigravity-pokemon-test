# Gigantamax Copperajah sculpted from nothing on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/copperajahgmax.py -- <the export's Copperajah-Gmax.glb> <out.glb>
# Kin of copperajah.py and cufant.py (sibling("cufant")): the line's teal, cyan and copper, its zigzag cuffs over white
# nails, its sleepy almond eye under a heavy lid (copied from copperajah.py, which builds as a function), its square
# white tusks and its way of painting curling copper strokes.
#
# From the two pictures, largest mass first: the trunk, grown into a broad column out of the face that arches forward
# and comes down to the ground far in front of the body, curling back under itself at its end; its outer face is four
# great ridges side by side along its length (seen from the side they stack like plates), each with a pale cyan band
# low down and a white claw at its end, and copper stripes across its top near the face. Then the body, a tall block
# of dark teal (some 0.8 of the height), wider at its foot, a great patch of pale cyan with a ragged edge down the front
# half of each flank, curling copper strokes on the rear half and a copper stripe down its front corner; on its top at
# the front the head, small and high: copper marks over the crown, short pale square tusks out of the face beside the
# trunk's root, small sleepy eyes on its sides, small square ears at the back. It stands low on four short drums of
# feet, each dark at the top, an orange zigzag cuff, white zigzag nails. Gigantamax's red clouds over the head.
# (The game's old sculptor laid tiers of plates on the back: the pictures have none there; the tiers are the trunk's
# ridges.) Nothing drawn in the air is left out.
# Bones: body (0, 0.02, 0.42), head (0, -0.22, 0.48), ears (+-0.11, -0.27, 0.54), legs (+-0.12, -0.17, 0.28), hind
# legs (+-0.12, 0.2, 0.28), tail (0, 0.29, 0.47).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, lathe, srgb, inside, unit, eye_look, args, sibling, polygon, tri, boxy,
                       on_ell, max_clouds, MAX_RED)

cu = sibling("cufant")
TEAL, DEEP, CYAN, ORANGE, WHITE = "#1E4A4C", "#173A3C", "#3FBFAE", "#E0782C", "#E9EFEE"
TUSK, INK, SCLERA, GROOVE = "#D9C3C6", "#1A1A1E", "#E8DC96", "#0C1F20"
E_ = cu.E_

BODY, BODYR = np.array([0.0, 0.05, 0.46]), np.array([0.27, 0.3, 0.35])
H, HR = np.array([0.0, -0.2, 0.835]), np.array([0.174, 0.156, 0.138])   # a fifth larger than measured
TRUNK = [(0.0, -0.3, 0.8), (0.0, -0.48, 0.72), (0.0, -0.6, 0.56), (0.0, -0.65, 0.37), (0.0, -0.61, 0.2),
         (0.0, -0.51, 0.09), (0.0, -0.41, 0.115), (0.0, -0.37, 0.23)]
TRUNK_R = [0.12, 0.135, 0.14, 0.135, 0.12, 0.1, 0.085, 0.065]
CURL = np.array([0.0, -0.45, 0.42])            # the middle the trunk arches about
ROOT = np.array([0.0, -0.3, 0.0])
SWING = math.radians(-46)                      # the trunk swung toward -X: the art's own way, onto the boards' diagonal


def swing(V, a=SWING):
    """Points of the trunk as built straight ahead, turned about the upright through its root."""
    V = np.array(V, float) - ROOT
    c, s = math.cos(a), math.sin(a)
    return np.stack([V[:, 0] * c - V[:, 1] * s, V[:, 0] * s + V[:, 1] * c, V[:, 2]], axis=1) + ROOT


def swung(shape):
    V, F = shape
    return swing(V), F


def straight(mask):
    """A paint mask written for the trunk built straight ahead."""
    return lambda Q: mask(swing(Q, -SWING))
EYE_D = unit(0.82, -0.52, 0.22)


def block(V):
    """The body's block: a rounded box a little wider at its foot."""
    V = boxy(6)(V)
    s = 1 - 0.1 * V[:, 2]
    V[:, 0] *= s; V[:, 1] *= s
    return V


def copperajahgmax(src, out):
    k = Kit(src, coat="shell")
    # ---- the body: a tall block, the head high on its front
    k.add("body", ell(BODY, BODYR, deform=block), TEAL, "body")
    k.add("head", ell(H, HR, deform=boxy(3.2)), TEAL, "head")
    k.add("neck", ell((0, -0.2, 0.72), (0.16, 0.12, 0.1)), TEAL, "head")

    # ---- the trunk: a broad column arching forward to the ground, curling under; four ridges along its outer face
    k.add("trunk", swung(tube(TRUNK, TRUNK_R, seg=24)), TEAL, "head")
    P = np.array(TRUNK)
    RIDGES = (-0.18, -0.06, 0.06, 0.18)
    for i, x in enumerate(RIDGES):
        lift = 0.09 if abs(x) < 0.1 else 0.04
        pts, rad = [], []
        for j in range(1, 5):
            out_ = P[j] - CURL; out_[0] = 0; out_ /= np.linalg.norm(out_)
            pts.append(P[j] + out_ * lift + np.array([x, 0, 0]))
            rad.append(0.052 if j < 4 else 0.047)
        k.add(f"ridge{i}", swung(tube(pts, rad, seg=16)), TEAL, "head")
        # the ridge's white claw at its foot, pointing down along it
        end, prev = pts[-1], pts[-2]
        d = unit(*(end - prev)); o = unit(*(end - CURL - np.array([end[0], 0, 0])))
        side = np.array([1.0, 0, 0])
        base = end + d * 0.02
        claw = np.array([base + side * sx * 0.05 + o * so * 0.055 for sx in (-1, 1) for so in (-1, 1)]
                        + [base + d * 0.13 + o * 0.03 + side * sx * 0.026 for sx in (-1, 1)])
        claw[:, 2] += max(0.004 - claw[:, 2].min(), 0)          # standing on the ground, never under it
        k.add(f"claw{i}", hull(swing(claw)), WHITE, "head", fuse=False, surface="shell")
    # pale cyan low on the ridges and the curl
    # each ridge banded along its length: dark teal, then bright teal low down, then white at its end
    k.paint(straight(lambda Q: inside(Q[:, 2] - (0.4 + 0.03 * tri(Q[:, 0] * 8)), E_) * (Q[:, 1] < -0.33)), CYAN,
            on=["trunk", "ridge"])
    # copper stripes across the trunk's top near the face
    def stripes(Q):
        top = inside(np.abs(Q[:, 0]) - 0.13, E_) * (Q[:, 2] > 0.66) * (Q[:, 1] < -0.3) * (Q[:, 1] > -0.6)
        return top * inside(np.abs(((Q[:, 1] + 0.32) / 0.09) % 1 - 0.5) - 0.17, E_)
    k.paint(straight(stripes), ORANGE, on=["trunk", "ridge"])
    # and white at the ridges' feet, under the cyan
    k.paint(straight(lambda Q: inside(Q[:, 2] - (0.21 + 0.03 * tri(Q[:, 0] * 11 + 0.25)), E_) * (Q[:, 1] < -0.45)),
            WHITE, on=["ridge"])
    # the deep dark grooves between the ridges, the trunk's whole length
    def grooves(Q):
        d = np.min(np.abs(Q[:, 0][:, None] - np.array([-0.12, 0.0, 0.12])[None]), axis=1)
        return inside(d - 0.022, E_) * (Q[:, 1] < -0.32) * (Q[:, 2] < 0.76)
    k.paint(straight(grooves), GROOVE, on=["trunk", "ridge"])

    # ---- the flanks: pale cyan down the front half with a ragged edge, copper strokes behind, a stripe down the corner
    def patch(Q):
        side = inside(0.12 - np.abs(Q[:, 0]), E_)
        edge = 0.04 + 0.035 * tri(Q[:, 2] * 6) + 0.02 * tri(Q[:, 2] * 15 + 0.3)
        return side * inside(Q[:, 1] - edge, E_) * inside(Q[:, 2] - 0.74, E_) * inside(0.16 - Q[:, 2], E_)
    k.paint(patch, CYAN, on=["body"])
    strokes = [[(0.17, 0.7), (0.12, 0.62), (0.15, 0.55), (0.22, 0.54), (0.24, 0.6)],
               [(0.14, 0.44), (0.2, 0.4), (0.26, 0.44), (0.27, 0.36), (0.22, 0.3)],
               [(0.28, 0.72), (0.3, 0.64), (0.26, 0.6)]]
    def flanks(Q):
        m = np.zeros(len(Q))
        side = inside(0.12 - np.abs(Q[:, 0]), E_)
        q = np.stack([Q[:, 1], Q[:, 2]], axis=1)
        for line in strokes:
            L = np.array(line)
            for a, b in zip(L[:-1], L[1:]):
                e = b - a
                t = np.clip(((q - a) @ e) / (e @ e), 0, 1)
                d = np.linalg.norm(q - (a + t[:, None] * e), axis=1)
                m = np.maximum(m, inside(d - 0.017, E_) * side)
        return m
    k.paint(flanks, ORANGE, on=["body"])
    def corner(Q):
        a = np.abs(Q[:, 0]) - 0.15 + (Q[:, 2] - 0.46) * 0.03
        return inside(np.abs(Q[:, 1] + 0.205 + (Q[:, 2] - 0.46) * 0.03) - 0.018, E_) * inside(-a, E_) \
            * inside(Q[:, 2] - 0.78, E_) * inside(0.15 - Q[:, 2], E_)
    k.paint(corner, ORANGE, on=["body"])

    # ---- the head: copper marks over the crown, patched with teal
    def crown(Q):
        return inside(0.955 + 0.02 * tri(Q[:, 0] * 8) - Q[:, 2], E_) * (Q[:, 1] < -0.1) * (Q[:, 1] > -0.37)
    k.paint(crown, ORANGE, on=["head"])
    cu.spots(k, [((0.0, -0.2, 0.975), 0.05), ((0.11, -0.28, 0.94), 0.034), ((-0.11, -0.28, 0.94), 0.034),
                 ((0.12, -0.12, 0.95), 0.032), ((-0.12, -0.12, 0.95), 0.032)], TEAL, on=["head"])

    # ---- four short drums of feet: dark at the top, an orange zigzag cuff, white zigzag nails
    for name, y, bone in (("leg", -0.17, "leg{s}"), ("hind", 0.2, "hind{s}")):
        x = 0.175
        k.add(name, lathe((x, y, 0.0), (0, 0, 1), [(0, 0), (0.105, 0), (0.105, 0.15), (0.09, 0.17), (0, 0.17)], seg=32),
              DEEP, bone, mirror=True)
    feet = [(sx * 0.175, y, 6) for sx in (1, -1) for y in (-0.17, 0.2)]
    cu.socks(k, feet, 0.065, 0.045, ORANGE, on=["leg", "hind"])
    cu.socks(k, feet, 0.005, 0.055, WHITE, on=["leg", "hind"])

    # ---- the tusks: short square pale blocks out of the face beside the trunk's root, forward and down
    d = unit(0.35, -1.0, -0.4)
    side = np.cross(d, (0, 0, 1.0)); side /= np.linalg.norm(side)
    up = np.cross(side, d)
    root = np.array([0.12, -0.34, 0.735])
    pts = [root + d * t + side * sx * 0.048 * sc + up * sz * 0.046 * sc
           for t, sc in ((0.0, 1.0), (0.16, 0.9)) for sx in (-1, 1) for sz in (-1, 1)]
    k.add("tusk", hull(pts), TUSK, "head", fuse=False, mirror=True, surface="shell")
    # small square ears at the head's back
    k.add("ear", cu.frame_ell((0.18, -0.12, 0.87), (0.08, 0.03, 0.075), unit(-0.2, -1, 0), unit(1, -0.2, 0),
                              deform=boxy(3.0)), DEEP, "ear{s}", fuse=False, mirror=True, surface="shell")
    # a short tail
    k.add("tail", tube([(0.0, 0.33, 0.6), (0.03, 0.37, 0.52), (0.05, 0.375, 0.45)], [0.028, 0.024, 0.022]), TEAL, "tail")
    k.add("tailball", ell((0.05, 0.375, 0.42), (0.036, 0.034, 0.04)), CYAN, "tail")

    # ---- the red clouds over the head
    for i, cl in enumerate(max_clouds((0.0, -0.1, 0.9), 0.24, 0.04, n=3, sweep=40, arc=120, turn=60, rise=0.0)):
        k.add(f"cloud{i}", cl, MAX_RED, "head", fuse=False, glow=MAX_RED)

    k.build(voxel=0.009, smooth=5, band=0.008)

    # ---- sleepy eyes: a pale almond under a heavy lid, a dark pupil looking forward (copperajah.py's)
    eye, _ = on_ell(H, HR, EYE_D)
    T_, K, Sc = srgb(TEAL), srgb(INK), srgb(SCLERA)
    def sleepy(u, v):
        c = np.tile(Sc, (len(u), 1))
        c[((u + 0.25) / 0.42) ** 2 + ((v + 0.1) / 0.75) ** 2 < 1] = K
        c[v > 0.18 - 0.12 * u] = T_
        c[np.abs(v - (0.18 - 0.12 * u)) < 0.13] = K
        return c
    lid = polygon([(-1.0, 0.05), (-0.6, -0.6), (0.0, -0.8), (0.6, -0.6), (1.0, 0.05), (0.7, 0.8), (-0.7, 0.8)])
    def lay(state):
        if state == "Fierce":
            def look(u, v):
                c = sleepy(u, v)
                c[v > 0.05 + 0.4 * u] = T_
                c[np.abs(v - (0.05 + 0.4 * u)) < 0.13] = K
                return c
        else:
            look = eye_look(state, sleepy, T_, K, line=0.17)
        k.decal(eye, EYE_D, (0.056, 0.039), look, eps=0.002, rings=20, segs=56, mirror=True, outline=lid)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    copperajahgmax(*args())
