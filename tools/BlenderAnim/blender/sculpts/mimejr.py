# Mime Jr. (No. 439) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mimejr.py -- <the export's Mime Jr..glb> <out.glb>
# From its two pictures: a small clown: a round pink face with a red ball of a nose, two upright black eyes and an open laugh;
# a dark blue bobble hat in three rolls whose point leans over to a white ball, with a blue puff at each side of the head;
# thin arms thrown wide that end in small mittens; a pink dome of a body with one red button, a ring of round pink frills and
# blue breeches that end in two points.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, args, sibling

C = sibling("clefairy")
PINK, PINKLT, PINKDK, BLUE, BLUELT, BLUEDK = "#EDBBDB", "#F7D3E8", "#C98BB4", "#14588A", "#2873A8", "#0D3D63"
RED, REDLT, WHITE, INK = "#E8475F", "#F27A8A", "#F3F2F0", "#100E10"
H, R = np.array([0.0, 0.0, 0.475]), 0.128


def mimejr(src, out):
    k = Kit(src, coat="skin"); b = C.g.Bird(k)
    # breeches ending in two points, then the dome of the body over them
    b.add("seat", ell((0, 0.002, 0.15), (0.086, 0.074, 0.062), sub=5), BLUE, "body")
    for s, t in ((1, "R"), (-1, "L")):
        b.add("leg" + t, tube([(0.036 * s, 0, 0.15), (0.056 * s, -0.008, 0.095), (0.078 * s, -0.022, 0.045), (0.094 * s, -0.036, 0.018)], [0.058, 0.05, 0.034, 0.016], seg=24), BLUE, "leg" + t)
    b.add("dome", C.pear([(0.19, 0.0), (0.194, 0.06), (0.21, 0.098), (0.25, 0.1), (0.3, 0.083), (0.345, 0.057), (0.37, 0.03), (0.378, 0.0)], deep=0.9), PINK, "body")
    for i in range(9):
        a = 2 * math.pi * i / 9; b.add(f"frill{i}", ell((0.09 * math.sin(a), -0.082 * math.cos(a), 0.204), (0.04, 0.04, 0.037), sub=3), PINK, "body")
    b.paint(lambda P: 0.45 * smoothstep(0.21, 0.165, P[:, 2]), PINKDK, on=["frill"]); b.paint(lambda P: 0.45 * smoothstep(0.1, 0.0, P[:, 2]), BLUEDK, on=["leg"])
    # the head, the puffs behind its sides and the rolls of the hat
    b.add("head", ell(H, (R, R * 0.96, R * 0.96), sub=6), PINK, "head"); b.paint(lambda P: 0.5 * np.exp(-((P[:, 2] - 0.45) / 0.07) ** 2 - (P[:, 0] / 0.08) ** 2) * (P[:, 1] < -0.05), PINKLT, on=["head"])
    b.add("puff{s}", ell((0.128, 0.03, 0.455), (0.06, 0.062, 0.075), rot=(0, -0.15, 0), sub=4), BLUE, "head", mirror=True); b.add("nape", ell((0, 0.055, 0.475), (0.118, 0.085, 0.108), sub=4), BLUE, "head")
    b.add("roll0", ell((0, 0.012, 0.575), (0.136, 0.134, 0.054), rot=(-0.1, 0, 0), sub=5), BLUE, "head"); b.add("roll1", ell((-0.008, 0.02, 0.634), (0.079, 0.078, 0.047), rot=(-0.05, -0.12, 0), sub=5), BLUE, "head")
    b.add("tip", tube([(-0.008, 0.02, 0.652), (0.012, 0.02, 0.69), (0.03, 0.02, 0.722), (0.02, 0.016, 0.752), (-0.006, 0.012, 0.776)], [0.05, 0.04, 0.029, 0.021, 0.013], seg=24), BLUE, "head")
    hat = ["roll", "tip", "puff", "nape"]; b.paint(lambda P: 0.55 * np.exp(-((P[:, 2] - 0.607) / 0.012) ** 2 - ((P[:, 2] > 0.7) * 9)), BLUEDK, on=["roll"]); b.paint(lambda P: 0.5 * smoothstep(-0.02, -0.12, P[:, 1]) * (P[:, 2] > 0.54), BLUELT, on=hat)
    b.add("bobble", ell((-0.03, 0.008, 0.806), (0.041, 0.041, 0.041), sub=4), WHITE, "head", fuse=False, surface="fur")
    tree = b.skin(0.0065, 4)
    def on(a, h):
        d = np.array([math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h)]); return np.array(tree.ray_cast(Vector(H + d * 0.4), Vector(-d))[0]), d
    p, d = on(0, 0.02); b.add("nose", ell(p + d * 0.01, (0.036, 0.031, 0.032), sub=4), RED, "head", fuse=False, surface="skin")
    p = np.array(tree.ray_cast(Vector((0, -0.5, 0.292)), Vector((0, 1, 0)))[0]); b.add("button", ell(p + (0, 0.001, 0), (0.026, 0.0125, 0.026), rot=(-0.35, 0, 0), sub=4), RED, "body", fuse=False, surface="skin")
    p, d = on(0, -0.55); O, f = C.laugh(); C.patch(k, tree, p, d, (0.049, 0.036), [(u * 1.09, v * 1.12) for u, v in O], "#4A1A24", eps=0.0025); C.patch(k, tree, p, d, (0.049, 0.036), O, f, eps=0.0042, rings=24)
    b.build(voxel=0.0065, smooth=4, band=0.005, wband=0.025)
    C.dots(b, k.name, [on(0.42 * s, 0.13) for s in (1, -1)], (0.0175, 0.0255), (0.028, 0.026), "#EEBFDD", glint=(0.0, 0.22), ink=INK)
    # thin arms thrown wide, a small mitten on each
    for t, P in (("R", [(0.045, -0.005, 0.33), (0.11, -0.02, 0.35), (0.175, -0.034, 0.4), (0.225, -0.044, 0.47)]), ("L", [(-0.045, -0.005, 0.33), (-0.11, -0.02, 0.33), (-0.18, -0.036, 0.342), (-0.25, -0.05, 0.372)])):
        b.add("arm" + t, tube(P, [0.0165, 0.0155, 0.0155, 0.0165], seg=16, per=10), PINK, "arm" + t); e = np.array(P[-1]); d = unit(*(e - np.array(P[-2]))); b.add("hand" + t, tube([e - d * 0.006, e + d * 0.024, e + d * 0.052], [0.019, 0.0265, 0.017], seg=18), PINK, "arm" + t)
    ob = b.build(voxel=0.0055, smooth=4, name="arms"); C.share(ob, "armR", "body", 0.65); C.share(ob, "armL", "body", 0.65)
    k.export(out)


if __name__ == "__main__":
    mimejr(*args())
