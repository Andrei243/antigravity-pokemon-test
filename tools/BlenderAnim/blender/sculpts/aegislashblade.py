# Aegislash in its Blade Forme, sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aegislashblade.py -- <Aegislash-Blade.glb> <out.glb>
#
# Another arrangement of the Shield Forme's own parts (aegislash.py, sibling): its hilt (the pommel spike, the guard
# and its horns, the black socket with the one eye) and its shield (the beige rim, the gold face, the dark triangle,
# the three rings and the spokes) are the base's own functions, the shield moved by the base's own frame (C); the
# base's arms are left out. From the pictures: the sword stands point down in front now, its whole blade bare and
# long: gold down its middle to a point two thirds of the way, silver at its edges, cut in steps near its tip. The
# cloth arm on +X reaches out from the guard and holds the shield out at the sword's side, its face to the front; the
# arm on -X reaches out and down and ends in a black hand that curls in a spiral over a fringe of six lavender
# strips hanging down, the Shield Forme's fans gathered into one hand.
# Skeleton: root (0, 0, 0) and body (0, 0, 0.426) alone.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, scroll, outward, srgb, unit, eye_look, args, sibling

ae = sibling("aegislash")
GOLD, GOLD_DARK, BEIGE, DARK, ARM = ae.GOLD, ae.GOLD_DARK, ae.BEIGE, ae.DARK, ae.ARM
SILVER, IRIS, RIM, INK = ae.SILVER, ae.IRIS, ae.RIM, ae.INK
FAN_ROOT, FAN = ae.FAN_ROOT, ae.FAN

SHIELD_AT = np.array([0.272, -0.07, 0.43])     # the shield held out at the sword's +X side
HAND = np.array([-0.232, -0.032, 0.47])        # the black hand on -X


def blade(k):
    out = [(0.052, 0.63), (0.06, 0.5), (0.068, 0.38), (0.076, 0.31), (0.06, 0.292), (0.072, 0.27), (0.05, 0.248),
           (0.058, 0.228), (0.034, 0.204), (0.04, 0.188), (0.0, 0.15)]
    pts = out + [(-x, z) for x, z in reversed(out[:-1])]
    k.add("blade", slab(pts, (0, -0.04, 0), (1, 0, 0), (0, 0, 1), 0.024), SILVER, "body", fuse=False)
    gold = [(0.038, 0.63), (0.046, 0.46), (0.047, 0.37), (0.0, 0.28)]
    gp = gold + [(-x, z) for x, z in reversed(gold[:-1])]
    for name, y in (("gold", -0.0545), ("goldback", -0.0255)):
        k.add(name, slab(gp, (0, y, 0), (1, 0, 0), (0, 0, 1), 0.006), GOLD, "body", fuse=False)


def arms(k):
    # +X: out from the guard and down to the shield's top edge
    k.add("armR", tube([(0.085, -0.02, 0.682), (0.16, -0.03, 0.69), (0.245, -0.05, 0.665), (0.27, -0.07, 0.62)],
                       [0.018, 0.018, 0.018, 0.017]), ARM, "body")
    # -X: out and down to the hand
    k.add("armL", tube([(-0.085, -0.02, 0.682), (-0.16, -0.025, 0.675), (-0.215, -0.03, 0.62), (-0.228, -0.032, 0.53)],
                       [0.018, 0.018, 0.018, 0.019]), ARM, "body")

    def bell(V):
        V = V.copy()
        t = np.clip((1 - V[:, 2]) / 2, 0, 1)          # 0 at the top, 1 at the bottom
        V[:, 0] *= 0.45 + 0.75 * t
        return V
    k.add("hand", ell(HAND, (0.05, 0.022, 0.058), deform=bell), ARM, "body")


def fringe(k):
    """Six lavender strips hanging from the hand, darker at their roots, fanning a little outward."""
    for i in range(6):
        f = (i - 2.5) / 2.5
        x0 = HAND[0] + f * 0.072
        d = unit(f * 0.18, 0.0, -1.0)
        across = np.array([1.0, 0, 0]) - d * d[0]
        root = np.array([x0, HAND[1] + 0.004 * (i % 2), HAND[2] - 0.02])
        L = 0.2 - 0.02 * abs(f)
        w = 0.0135
        k.add(f"fanroot{i}", slab([(0, -w), (0.07, -w), (0.07, w), (0, w)], root, d, across, 0.016), FAN_ROOT, "body",
              fuse=False)
        k.add(f"fan{i}", slab([(0.07, -w), (L - 0.012, -w), (L, w * 0.2 * (1 if i % 2 else -1)), (L - 0.012, w),
                               (0.07, w)], root, d, across, 0.016), FAN, "body", fuse=False)
    # the hand's spiral curl, over the strips' roots on the front
    k.add("curl", outward(scroll(HAND + (0.014, -0.03, -0.05), (0, -1, 0), (0, 0, 1), 0.006, 0.03, 1.25, 0.0062)),
          ARM, "body", fuse=False)


def aegislashblade(src, out_path):
    k = Kit(src, coat="metal")
    ae.C = SHIELD_AT
    rings = ae.shield(k)
    ae.hilt(k)
    k.parts = [p for p in k.parts if p["name"] not in ("armR", "armL")]     # the Shield Forme's arms
    blade(k)
    arms(k)
    fringe(k)
    CB, CK = srgb(BEIGE), srgb(DARK)
    def hole(u, v):
        c = np.tile(CK, (len(u), 1))
        c[np.hypot(u, v) > 0.58] = CB
        return c
    for c in rings:
        k.decal(c, (0, -1, 0), (0.032, 0.032), hole, eps=0.003, rings=14, segs=56)

    k.build(voxel=0.005, smooth=3, band=0.006)

    # the base's eye in the base's socket
    CI, CR, CKK, CD = srgb(IRIS), srgb(RIM), srgb(INK), srgb(DARK)
    def eye(u, v):
        r = np.hypot(u, v)
        c = np.tile(CI, (len(u), 1))
        c[r > 0.74] = CR
        c[r > 0.94] = CD
        c[(np.abs(u) < 0.13 * np.sqrt(np.clip(1 - (v / 0.66) ** 2, 0, 1)) + 0.03) & (np.abs(v) < 0.64)] = CKK
        c[((u - 0.3) / 0.14) ** 2 + ((v - 0.32) / 0.14) ** 2 < 1] = (1, 1, 1)
        return c
    def lay(state):
        ink = INK if state in ("Open", "Fierce") else "#D8D0E4"
        look = eye_look(state, eye, CD, srgb(ink), line=0.16)
        k.decal(ae.SOCKET + (0, -0.022, 0.0), (0, -1, 0), (0.027, 0.027), look, eps=0.003, rings=20, segs=56)
    k.eye_states(lay)
    k.export(out_path)


if __name__ == "__main__":
    aegislashblade(*args())
