# Gimmighoul (Roaming Form) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gimmighoulroaming.py -- <Gimmighoul-Roaming.glb> <out.glb>
#
# Another body: the ghost of gimmighoul.py out of its chest, its kin by the same grey-lavender skin, the same yellow and
# ink and the same gold. From the references (largest mass first): a great round head, a little wider over the eyes
# than at the chin (0.45 of the height, twice and a half as wide as the trunk); the gold coin it carries in both hands at
# its side, standing on edge, as tall as the head and more (0.6 of the height), thick, with a raised rim and a ring and
# three small rings engraved on its face; a slim trunk on a slim neck with two black stripes of a belt at the waist; two
# short thick legs in a wide straddle, the trunk flaring into them like an arch. Two goggle eyes, yellow, ringed thick
# black and joined across the nose by a black bridge; a small frown under them. Two black wire feelers bent at an angle
# with yellow balls at their ends, and a third wire with a ball rising from its back (the tail bone). The pictures
# overrule the game's older sculptor, which hung the coin on its tail against its back: the coin is held in the hands,
# on the +X side in front, its face to the front camera.
# The skeleton: body (0, 0, 0.09), head (0, 0, 0.12), arms (+-0.024, 0, 0.104), tail (0, 0.02, 0.078),
# legs (+-0.018, 0, 0.07) on the root.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, torus, srgb, inside, unit, eye_look, args, outward, on_ell, axes, sibling

g = sibling("gimmighoul")
YELLOW, INK, GOLD = g.YELLOW, g.INK, g.COIN
SKIN = "#B3BADB"                      # the pictures' grey-lavender (the chest's ghost is a paler one)
LENS = "#D8AE22"                      # the darker gold ring inside each goggle
COIN, COIN_RIM, COIN_MARK = "#E9B72C", "#D3A120", "#A87A14"

HC = np.array([0.0, -0.004, 0.167])   # the head
HR = np.array([0.058, 0.052, 0.055])
COIN_C = np.array([0.076, -0.052, 0.074])
COIN_N = unit(0.7, -0.68, 0.14)      # its face, to the front camera and a little to +X
COIN_R = 0.06
EYE_D, EYE_HALF = (0.52, -1.0, 0.24), (0.0158, 0.0158)


def bulb(V):
    """A head a little wider over the eyes than at the chin."""
    V = V.copy()
    V[:, :2] *= (1 + 0.07 * np.clip(V[:, 2], -1, 1))[:, None]
    return V


def coin(k):
    """The gold coin on edge: a thick drum with a raised rim, a ring and three small rings engraved on both faces."""
    n = COIN_N
    t = 0.0065
    R = COIN_R
    k.add("coin", lathe(COIN_C, n, [(0.0, -t + 0.002), (R - 0.008, -t + 0.002), (R - 0.006, -t), (R, -t + 0.0015),
                                    (R + 0.001, 0.0), (R, t - 0.0015), (R - 0.006, t), (R - 0.008, t - 0.002),
                                    (0.0, t - 0.002)], seg=64), COIN, "armR", fuse=False, surface="metal")
    k.add("coinrim", torus(COIN_C, n, R - 0.003, 0.0045, seg=64, rseg=10), COIN_RIM, "armR", fuse=False, surface="metal")
    a, b = axes(n)[:2]
    diag = unit(*(a * 0.6 + b * 0.8))
    for side in (1, -1):
        face = COIN_C + n * side * (t - 0.0015)
        k.add(f"coinring{side}", torus(face, n, R * 0.6, 0.0032, seg=56), COIN_MARK, "armR", fuse=False, surface="metal")
        for j in (-1, 0, 1):
            k.add(f"coindot{side}{j}", torus(face + diag * j * R * 0.3, n, R * 0.11, 0.003, seg=24), COIN_MARK, "armR",
                  fuse=False, surface="metal")


def wire(k, name, pts, ball, bone):
    """A black wire feeler ending in a yellow ball."""
    k.add(name, tube(pts, [0.0037] * len(pts), seg=10), INK, bone, fuse=False)
    k.add(name + "ball", outward(ell(ball, (0.0095, 0.0095, 0.0095), sub=3)), YELLOW, bone, fuse=False, surface="skin")


def goggle(u, v):
    c = np.tile(srgb(YELLOW), (len(u), 1))
    rr = np.sqrt(u * u + v * v)
    c[(rr > 0.36) & (rr < 0.5)] = srgb(LENS)
    return c


def ringed(f):
    def look(u, v):
        c = f(u, v)
        c[u * u + v * v > 0.72 ** 2] = srgb(INK)
        return c
    return look


def lay_eyes(k, state):
    p, n = on_ell(HC, HR, EYE_D)
    look = ringed(eye_look(state, goggle, srgb(YELLOW), srgb(INK), line=0.16))
    k.decal(p, n, EYE_HALF, look, up=(0, 0, 1), eps=0.0015, rings=20, segs=56, mirror=True)


def roaming(src, out):
    k = Kit(src, coat="skin")
    # --- the head on its slim neck --------------------------------------------------------------------------------
    k.add("head", ell(HC, HR, deform=bulb), SKIN, "head")
    k.add("neck", tube([(0, 0.002, 0.098), (0, 0.0, 0.118), (0, -0.002, 0.134)], [0.018, 0.017, 0.024]), SKIN, "head")
    # --- the trunk, flaring into two short thick legs in a straddle -------------------------------------------------
    k.add("trunk", ell((0, 0.002, 0.09), (0.025, 0.024, 0.027)), SKIN, "body")
    k.add("leg", tube([(0.01, 0.002, 0.08), (0.03, -0.002, 0.045), (0.047, -0.008, 0.015)], [0.022, 0.0205, 0.019]),
          SKIN, "leg{s}", mirror=True)
    k.add("foot", ell((0.052, -0.016, 0.0125), (0.02, 0.026, 0.012), rot=(0, 0, -12)), SKIN, "leg{s}", mirror=True)
    # the two black stripes of the belt
    k.paint(lambda P: (inside(np.abs(P[:, 2] - 0.081) - 0.0028, 0.0012) + inside(np.abs(P[:, 2] - 0.091) - 0.0028, 0.0012))
            * inside(np.hypot(P[:, 0], P[:, 1]) - 0.032, 0.002), INK, on=["trunk"])
    # --- the arms, both to the coin's inner rim -------------------------------------------------------------------
    a, b = axes(COIN_N)[:2]
    up = unit(*(np.array([0, 0, 1.0]) - COIN_N * COIN_N[2]))
    inward = np.cross(up, COIN_N)
    if inward[0] > 0:
        inward = -inward
    hand_hi = COIN_C + COIN_R * (0.72 * inward + 0.62 * up) - COIN_N * 0.006
    hand_lo = COIN_C + COIN_R * (0.95 * inward - 0.22 * up) - COIN_N * 0.004
    k.add("armR", tube([(0.02, -0.002, 0.108), (0.036, -0.03, 0.112), hand_hi], [0.0095, 0.009, 0.009]), SKIN, "armR")
    k.add("handR", ell(hand_hi, (0.0115, 0.011, 0.0115)), SKIN, "armR")
    k.add("armL", tube([(-0.02, -0.002, 0.106), (-0.008, -0.034, 0.092), hand_lo], [0.0095, 0.009, 0.009]), SKIN, "armL")
    k.add("handL", ell(hand_lo, (0.0115, 0.011, 0.0115)), SKIN, "armL")
    coin(k)
    # --- the feelers and the tail's wire ----------------------------------------------------------------------------
    wire(k, "feelerR", [(0.01, -0.002, 0.216), (0.014, 0.0, 0.231), (0.016, 0.002, 0.237), (0.04, 0.004, 0.239),
                        (0.056, 0.004, 0.239)], (0.064, 0.004, 0.239), "head")
    wire(k, "feelerL", [(-0.012, -0.002, 0.215), (-0.022, 0.0, 0.228), (-0.03, 0.002, 0.236), (-0.044, 0.004, 0.225),
                        (-0.054, 0.004, 0.212)], (-0.059, 0.004, 0.205), "head")
    wire(k, "tailwire", [(-0.004, 0.018, 0.084), (-0.014, 0.03, 0.098), (-0.024, 0.036, 0.118), (-0.028, 0.038, 0.13)],
         (-0.029, 0.039, 0.138), "tail")
    # --- the goggles' bridge and the frown, in every eye state -------------------------------------------------------
    cb, cs = srgb(INK), srgb(SKIN)
    def bridge(u, v):
        c = np.tile(cb, (len(u), 1))
        c[np.abs(v) < 0.3] = cs
        return c
    p, n = on_ell(HC, HR, (0, -1, 0.26))
    k.decal(p, n, (0.012, 0.0065), bridge, up=(0, 0, 1), eps=0.0012, rings=8, segs=36)
    def frown(u, v):
        c = np.tile(cs, (len(u), 1))
        c[(np.abs(v - (0.35 - 0.95 * u * u)) < 0.3) & (np.abs(u) < 0.8)] = cb
        return c
    p, n = on_ell(HC, HR, (0.1, -1, -0.32))
    k.decal(p, n, (0.009, 0.0055), frown, up=(0, 0, 1), eps=0.0012, rings=8, segs=40)
    k.build(voxel=0.0024, smooth=4, band=0.004, wband=0.02)
    k.eye_states(lambda state: lay_eyes(k, state))
    k.export(out)


if __name__ == "__main__":
    roaming(*args())
