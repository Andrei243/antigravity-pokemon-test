# Espeon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/espeon.py -- <the export's Espeon.glb> <out.glb>
# From its 3D picture: a lilac cat of a fox that sits very straight on two forelegs: a long slope of a back, a small round
# head on a slender neck, a red gem on the brow, and round it four long shapes that lie out to the sides, two great ears,
# blue within, and under each a tuft of cheek fur parted in two; violet eyes with a pale heart, half shut; and a thin tail
# that rises in one line and forks. The family's seat, face and eyes are umbreon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, unit, inside, smoothstep, args, sibling

um = sibling("umbreon"); lx, so, ex, lock = um.lx, um.so, um.ex, um.lock
COAT, BLUE, GEM, VIOLET, PALE, INK = "#DDB6D0", "#4C86B4", "#E02040", "#6C5AA0", "#ECE6EE", "#2A1A30"
F = um.Frame(0.24, fore=((0.043, -0.115), (0.043, -0.09)), head=(0, -0.085, 0.195), s=0.98)
ALMOND = [(-1.12, -0.3), (-0.55, 0.32), (0.1, 0.72), (0.7, 0.86), (1.2, 0.74), (0.85, -0.12), (0.4, -0.78), (-0.2, -0.95), (-0.75, -0.75)]


def add_ears(b, f):
    d, n = unit(0.8, 0.16, 0.58), (0.25, -0.92, -0.05); O = f.at(0.046, 0.008, 0.045)
    A = [(0, -0.01), (-0.024, 0.045), (-0.03, 0.095), (-0.022, 0.15), (-0.01, 0.2), (0, 0.247)]; B = [(0, -0.01), (0.032, 0.04), (0.046, 0.085), (0.038, 0.14), (0.016, 0.2), (0, 0.247)]
    k = [(0.0, 0.03), (-0.017, 0.06), (-0.02, 0.1), (-0.013, 0.15), (0.0, 0.212), (0.012, 0.185), (0.029, 0.135), (0.036, 0.085), (0.024, 0.045)]
    um.vane(b, "ear", O, d, n, A, B, um.fields(COAT, (k, BLUE)), "head", high=0.007, low=0.016, mirror=True, back=COAT, bend=lambda v: 0.02 * np.sin(np.clip(v / 0.247, 0, 1) * math.pi) + 0.02 * np.clip(v / 0.247, 0, 1) ** 3)
    # the cheek's fur, in two points
    lock(b, "tuft", [f.at(0.07, -0.012, 0.004), f.at(0.112, -0.012, -0.022), f.at(0.15, -0.005, -0.052), f.at(0.178, 0.004, -0.092)], np.array([0.022, 0.029, 0.02, 0.0025]) * f.s, (0.1, 1, 0), COAT, "head", f=0.55, mirror=True)
    lock(b, "tuftb", [f.at(0.07, -0.012, -0.012), f.at(0.095, -0.012, -0.04), f.at(0.108, -0.006, -0.076)], np.array([0.02, 0.019, 0.0025]) * f.s, (0.1, 1, 0), COAT, "head", f=0.55, mirror=True)


def add_tail(b):
    """One line up from the rump that parts in two, in a plane that runs back and to the right; its foot stays with the body."""
    q = 0.00152; A = lambda x, y, o=0.0: np.array([0, 0.165, 0]) + unit(0.62, 0.78, 0) * (x - 330) * q + np.array([0, 0, (500 - y) * q]) + unit(0.78, -0.62, 0) * o
    r = 0.0155; P = [A(300, 455), A(340, 452), A(368, 424), A(382, 382), A(382, 332), A(376, 285)]
    b.add("tail", tube(P + [A(378, 240), A(392, 206), A(424, 190)], [0.026, 0.019] + [r] * 7, seg=14, per=6), COAT, "tail")
    b.add("fork", tube([A(377, 300), A(383, 268), A(405, 245), A(440, 236), A(470, 235)], [r * 0.95, r * 0.9, r * 0.95, r, r], seg=14, per=6), COAT, "tail")
    b.k.weigh = sibling("ponyta").shared(lambda P: 1 - smoothstep(0.07, 0.24, P[:, 2]), "tail", "body", 1.0)
    b.k.build(voxel=0.0055, smooth=4, name="tail")


def espeon(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); f = F
    um.seat(b, f, COAT)
    b.look((0, -0.07, 0.36), yaw=4, pitch=3)
    um.head(b, f, COAT, snout=0.7, cheek=0.95); add_ears(b, f)
    tree = b.skin(0.0055); um.face(b, tree, f, INK, nose="#8A5A78", y=-0.1, z=-0.03, wide=0.014, smile=0.35, size=0.7)
    b.add("gem", ell(f.at(0, -0.0835, 0.036), (0.0165, 0.013, 0.0165), sub=3), GEM, "head", fuse=False, surface="shell"); b.ahead()
    b.build(voxel=0.0055, smooth=6, band=0.004, wband=0.04)
    add_tail(b)
    b.again(); um.gaze(b, tree, f, (0.05, -0.077, -0.008), (0.62, -0.78, 0.0), (0.032, 0.024), ALMOND, [(None, VIOLET, None), (so.oval(0.42, 0.68, (-0.12, 0.05)), PALE, None)], INK, rim=1.14, brow=(0.02, 0.45), line=0.3); b.ahead()
    k.export(out)


if __name__ == "__main__":
    espeon(*args())
