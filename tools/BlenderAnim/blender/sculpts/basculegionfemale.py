# Basculegion-Female sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/basculegionfemale.py -- <the export's .glb> <out.glb>
#
# The male (basculegion.py) with changes, grown from that script's functions through sibling: the same long dome of
# a body with its dark back, the jaw held wide open with its teeth, the white fins, the flame of souls behind, the
# eyes brought forward onto the cheeks. What the pictures change: every pink is a pale ghostly mint (the line under
# the dark back, the flame of souls and its swirls, the wisps, the brow tufts, the spots); the green is a little
# lighter; the lightning along the flank is gone, and in its place a pale chevron frames the cheek behind the eye
# and the lower jaw's rim is pale; the spots are many and larger, over the whole flank; no barbs under the chin; the
# eye is half-lidded and smug, a pale lid over a grey iris. The joints: body (0, 0.04, 0.295), head (0, -0.12, 0.235),
# tail (0, 0.3, 0.295).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, inside, unit, args, sibling

m = sibling("basculegion_first")

GREEN, MINT, MINT_D, IRIS, LID = "#5C8A6A", "#CFEDE6", "#9ED2C6", "#8E9C9A", "#B9DDD4"
BACK, FIN, WHITE, INK, MOUTH = m.BACK, m.FIN, m.WHITE, m.INK, m.MOUTH
DOME_C, DOME_R, REAR_C, REAR_R = m.DOME_C, m.DOME_R, m.REAR_C, m.REAR_R


def seg_dist(y, z, pts):
    """Each point's distance from a polyline in the (y, z) plane."""
    best = np.full(len(y), 9.0)
    for (y0, z0), (y1, z1) in zip(pts[:-1], pts[1:]):
        dy, dz = y1 - y0, z1 - z0
        t = np.clip(((y - y0) * dy + (z - z0) * dz) / (dy * dy + dz * dz), 0, 1)
        best = np.minimum(best, np.hypot(y - (y0 + t * dy), z - (z0 + t * dz)))
    return best


def body(k):
    k.add("dome", ell(DOME_C, DOME_R, sub=5), GREEN, "body")
    k.add("rear", ell(REAR_C, REAR_R, sub=5), GREEN, "body")
    k.add("waist", ell((0, -0.01, 0.31), (0.103, 0.12, 0.128), sub=5), GREEN, "body")
    k.add("upper", ell((0, -0.19, 0.275), (0.088, 0.1, 0.045), deform=m.boxy(2.6)), GREEN, "head")
    k.add("jaw", ell((0, -0.16, 0.175), (0.085, 0.12, 0.042), deform=m.boxy(2.6)), GREEN, "head")
    k.add("chin", ell((0, -0.06, 0.2), (0.088, 0.1, 0.06)), GREEN, "head")
    k.add("mouth", ell((0, -0.17, 0.225), (0.07, 0.09, 0.05)), MOUTH, "head")
    top = m.top_edge
    # the pale line under the dark back, and the dark back
    k.paint(lambda P: inside((top(P[:, 1]) - 0.013) - P[:, 2], 0.0025) * inside(P[:, 2] - top(P[:, 1]), 0.0025)
            * (P[:, 1] < 0.18), MINT, on=["dome", "rear", "waist"])
    k.paint(lambda P: inside(top(P[:, 1]) - P[:, 2], 0.0025), BACK, on=["dome", "rear", "waist", "upper"])
    # the pale chevron framing the cheek behind the eye, and the lower jaw's pale rim
    chevron = [(-0.165, 0.395), (-0.1, 0.31), (-0.13, 0.215)]
    k.paint(lambda P: inside(seg_dist(P[:, 1], P[:, 2], chevron) - 0.011, 0.0022) * (np.abs(P[:, 0]) > 0.05)
            * inside(P[:, 2] - top(P[:, 1]) + 0.012, 0.002), MINT, on=["dome", "waist", "chin", "upper", "jaw"])
    k.paint(lambda P: inside(P[:, 2] - 0.205, 0.0022) * inside(0.16 - P[:, 2], 0.0022) * inside(P[:, 1] + 0.08, 0.003),
            MINT, on=["jaw"])


def spots(k):
    # many pale spots over the flank, before the flame (larger than the male's few)
    S = ((-0.04, 0.33, 0.014), (-0.03, 0.27, 0.016), (0.01, 0.3, 0.017), (0.02, 0.36, 0.013), (0.005, 0.225, 0.015),
         (0.06, 0.32, 0.018), (0.09, 0.27, 0.016), (0.1, 0.36, 0.013), (0.155, 0.285, 0.015), (0.14, 0.24, 0.013),
         (-0.07, 0.29, 0.012))
    for y, z, r in S:
        dy = (y - REAR_C[1]) / REAR_R[1]; dz = (z - REAR_C[2]) / REAR_R[2]
        dx = math.sqrt(max(1 - dy * dy - dz * dz, 0.05))
        for s in (1, -1):
            dd = np.array([dx * s, dy, dz])
            p = REAR_C + dd * REAR_R
            n = dd / REAR_R; n /= np.linalg.norm(n)
            k.decal(p, n, (r, r), MINT, eps=0.0032, rings=8, segs=32)


def teeth_and_brows(k):
    # the male's teeth; the brow tufts pale; no barbs under the chin
    for i, (x, y) in enumerate(((0.0, -0.285), (0.035, -0.275), (0.062, -0.25), (0.078, -0.21), (0.085, -0.17))):
        for s in ((1,) if x == 0 else (1, -1)):
            b = np.array([x * s, y + 0.01, 0.248])
            k.add(f"tooth{i}{'R' if s > 0 else 'L'}", m.spike(b, b + (0, -0.004, -0.04), 0.013), WHITE, "head",
                  fuse=False, surface="shell")
    for i, (x, y) in enumerate(((0.05, -0.25), (0.075, -0.2))):
        for s in (1, -1):
            b = np.array([x * s, y + 0.012, 0.2])
            k.add(f"lower{i}{'R' if s > 0 else 'L'}", m.spike(b, b + (0, -0.004, 0.03), 0.011), WHITE, "head",
                  fuse=False, surface="shell")
    for s in (1, -1):
        side = "R" if s > 0 else "L"
        for j, (b, t_) in enumerate((((0.06, -0.19, 0.39), (0.1, -0.23, 0.47)), ((0.075, -0.15, 0.39), (0.13, -0.12, 0.45)))):
            k.add(f"brow{side}{j}", m.spike(np.array(b) * [s, 1, 1], np.array(t_) * [s, 1, 1], 0.017), MINT, "head",
                  fuse=False, surface="scales")


CW, CK, CI, CL = srgb(WHITE), srgb(INK), srgb(IRIS), srgb(LID)


def eye_open(u, v):
    """Half-lidded: a pale lid over the top, a grey iris and a dark pupil under it, a dark line along the lid."""
    c = np.tile(CW, (len(u), 1))
    c[((u + 0.05) / 0.6) ** 2 + ((v + 0.12) / 0.6) ** 2 < 1] = CI
    c[((u + 0.05) / 0.24) ** 2 + ((v + 0.15) / 0.3) ** 2 < 1] = CK
    c[u * u + v * v > 0.86 ** 2] = CK
    lid = 0.12 - 0.12 * u
    c[v > lid + 0.12] = CL
    c[np.abs(v - lid - 0.06) < 0.07] = CK
    return c


if __name__ == "__main__":
    src, dest = args()
    m.PINK, m.PINKDARK, m.GREEN, m.CG = MINT, MINT_D, GREEN, srgb(LID)
    m.eye_open = eye_open
    k = Kit(src, coat="scales")
    body(k)
    spots(k)
    m.flame(k)
    teeth_and_brows(k)
    m.fins(k)
    k.build(voxel=0.005, smooth=4, band=0.004)
    k.eye_states(lambda state: m.eyes(k, state))
    k.export(dest)
