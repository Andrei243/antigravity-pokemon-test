# Chingling (No. 433) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chingling.py -- <the export's Chingling.glb> <out.glb>
# From its two pictures: a round yellow bell, two small upright eyes, one line of a smile from side to side that ends in a
# dark round spot on each cheek, four short stubs for its arms and feet, a loop on its crown and out of it two short thick
# cords banded red, white and red, each ending in three round tassels.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, smoothstep, unit, spline, outward, args, sibling

C = sibling("clefairy")
GOLD, GOLDLT, GOLDDK, INK, SPOT, LINE = "#F5CB1C", "#FCE052", "#CE9A10", "#14110E", "#403E40", "#A8780C"
RED, WHITE = "#E63A5C", "#EDEFF4"
O, R = np.array([0.0, 0.0, 0.2]), 0.152


def cord(b, i, P, end, side):
    """A cord from the crown: thin at its root, thick beyond its middle, in three bands; its tassels fan about its end."""
    r = [0.024, 0.04, 0.05, 0.051, 0.043, 0.03]; S = spline([tuple(p) for p in P], per=22); n = len(S); V, F = outward(tube(S, np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r), seg=26, per=1))
    q = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1) / (n - 1); red, white = C.srgb(RED), C.srgb(WHITE); tint = np.where(((q > 0.33) & (q < 0.68))[:, None], white[None], red[None]) * (0.9 + 0.1 * np.clip((V - S[(q * (n - 1)).round().astype(int)])[:, 2:3] / 0.04, -1, 1))
    b.add(f"cord{i}", (V, F), None, "body", tint=np.clip(tint, 0, 1), fuse=False, surface="skin"); e = S[-1]; d = unit(*(S[-1] - S[-4])); w = unit(*(np.array(side, float) - d * (np.array(side) @ d)))
    for j, (a, c, L) in enumerate(((0.62, RED, 0.084), (0.0, WHITE, 0.098), (-0.62, RED, 0.084))):
        k = d * math.cos(a) + w * math.sin(a); s = e + w * 0.016 * np.sign(a) + np.array([0, 0.004 * (j == 1), 0]); b.add(f"tassel{i}{j}", outward(tube([s - d * 0.012, s + k * L * 0.5, s + k * L], [0.017, 0.0225, 0.0205], seg=18, per=6)), c, "body", fuse=False, surface="skin")


def chingling(src, out):
    k = Kit(src, coat="skin"); b = C.g.Bird(k)
    b.add("body", ell(O, (R, R, R * 0.965), sub=6), GOLD, "body"); b.add("knob", ell(O + (0.0, 0.03, R * 1.02), (0.035, 0.033, 0.03), sub=4), GOLD, "body")
    for s, t in ((1, "R"), (-1, "L")):
        b.add("arm" + t, tube([(0.12 * s, -0.004, 0.24), (0.168 * s, -0.016, 0.252), (0.212 * s, -0.03, 0.264)], [0.022, 0.025, 0.026], seg=20), GOLD, "arm" + t)
        b.add("foot" + t, tube([(0.06 * s, -0.06, 0.085), (0.076 * s, -0.1, 0.05), (0.086 * s, -0.142, 0.033)], [0.027, 0.03, 0.03], seg=20), GOLD, "leg" + t)
    b.paint(lambda P: 0.6 * smoothstep(0.17, 0.03, P[:, 2]), GOLDDK, on=["body"]); b.paint(lambda P: 0.7 * np.exp(-((P[:, 2] - 0.3) / 0.05) ** 2 - ((P[:, 0] + 0.03) / 0.08) ** 2) * (P[:, 1] < 0.03), GOLDLT, on=["body"])
    tree = b.skin(0.006, 4)
    def on(a, h):                                                                      # a point of the face by the way round and the height
        d = np.array([math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h)]); p = np.array(tree.ray_cast(Vector(O + d * 0.4), Vector(-d))[0]); return p, d
    H = lambda a: -0.3 + 0.24 * (abs(a) / 1.05) ** 2
    A = np.linspace(-0.79, 0.79, 41); S = [on(a, H(a))[0] for a in A]; b.add("smile", outward(tube(S, np.interp(A, [-0.79, 0, 0.79], [0.0044, 0.004, 0.0044]), seg=8, per=1)), LINE, "body", fuse=False, surface="skin")
    for s in (1, -1):
        p, d = on(1.03 * s, -0.12); C.patch(k, tree, p, d, (0.043, 0.038), None, SPOT, eps=0.0035, rings=12, segs=72)
    T0 = O + (0.0, 0.035, R * 1.1)
    cord(b, 0, [T0 + (-0.004, 0, 0.0), T0 + (-0.045, 0.02, 0.066), T0 + (-0.078, 0.03, 0.15), T0 + (-0.088, 0.03, 0.222)], None, (1, 0, 0))
    cord(b, 1, [T0 + (0.006, -0.002, 0.0), T0 + (0.082, 0.01, 0.036), T0 + (0.165, 0.016, 0.088), T0 + (0.228, 0.012, 0.14)], None, (0, 0, 1))
    k_ob = b.build(voxel=0.006, smooth=4, band=0.006, wband=0.02)
    for t in "RL":
        C.share(k_ob, "arm" + t, "body", 0.35); C.share(k_ob, "leg" + t, "body", 0.35)
    C.dots(b, k.name, [on(0.4 * s, 0.2) for s in (1, -1)], (0.0105, 0.0265), (0.026, 0.025), GOLD, glint=(5, 5), ink=INK)
    k.export(out)


if __name__ == "__main__":
    chingling(*args())
