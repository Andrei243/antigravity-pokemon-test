# Rhyhorn (No. 111) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rhyhorn.py -- <the export's Rhyhorn.glb> <out.glb>
# From its two pictures: a boulder on four columns, all of one blue-grey stone. Its head is half of it: a wedge whose face is
# a hollow shield between two ridges that rise from the snout into two blunt horns, each with a black mark on its end; red
# eyes under the ridges, slit nostrils, one fang a side and a great horn on the nose. Behind it a tall crest with a round
# notch, a torn plate on each flank and points along the back; two pale claws a foot.
# rhyhorn(src, out, horn=(length, thickness)): the female's horn is smaller (rhyhornf.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, boxy, inside, smoothstep, unit, spline, torus, outward, args, sibling

D = sibling("rhydon"); C = sibling("clefairy"); g = D.g
eyes5 = D.eyes5
HIDE, HIDELT, HIDEDK, SEAM, INK, BLACK = "#93A4BC", "#AEBDD1", "#6F7F98", "#4C566A", "#1C1E26", "#15161C"


def soft(P, per=5):
    """A closed outline through the points P, eased between them; a point given a third value of 1 stays a corner."""
    n = len(P); c = [i for i in range(n) if len(P[i]) > 2]; O = []
    for i, a in enumerate(c):
        e = c[(i + 1) % len(c)]; run = [P[(a + j) % n][:2] for j in range((e - a) % n + 1)]; O += [tuple(p[:2]) for p in (spline([(*q, 0) for q in run], per=per) if len(run) > 2 else [(*q, 0) for q in run])][:-1]
    return O


def add_body(b):
    A = lambda n, s, bone="body", **kw: b.add(n, s, HIDE, bone, **kw)
    A("trunk", ell((0, 0.1, 0.275), (0.205, 0.3, 0.175), deform=boxy(2.4))); A("hump", ell((0, -0.06, 0.32), (0.178, 0.17, 0.15))); A("rump", ell((0, 0.27, 0.27), (0.18, 0.14, 0.15)))
    for t, y, x in (("leg", -0.1, 0.142), ("hind", 0.235, 0.145)):
        A(t, ell((x, y, 0.2), (0.092, 0.115, 0.12)), bone=t + "{s}", mirror=True); A(t + "shin", tube([(x + 0.012, y - 0.012, 0.17), (x + 0.018, y - 0.022, 0.092)], [0.086, 0.08], seg=24), bone=t + "{s}", mirror=True)
        A(t + "foot", ell((x + 0.018, y - 0.03, 0.046), (0.086, 0.094, 0.046), deform=boxy(2.6)), bone=t + "{s}", mirror=True)
        b.add(t + "ring", torus((x + 0.018, y - 0.021, 0.09), (0, 0.1, 1), 0.0795, 0.0034, seg=44, rseg=8), SEAM, t + "{s}", mirror=True, fuse=False)
        for s, w in ((1, "R"), (-1, "L")):
            for i, q in enumerate((-0.036, 0.04)):
                D.claw(b, f"{t}{w}{i}", t + w, ((x + 0.018 + q) * s, y - 0.112 + 0.012 * abs(q) / 0.04, 0.032), ((0.25 if q > 0 else -0.12) * s, -1, 0.0), 0.062, 0.026)
    A("tail", tube([(0, 0.33, 0.27), (0, 0.42, 0.245), (0, 0.475, 0.255)], [0.075, 0.045, 0.02]), bone="tail")


def add_plates(b):
    A = lambda n, s, **kw: b.add(n, s, HIDE, "body", **kw)
    # the crest: two prongs and the round notch between them, in the middle plane
    O = soft([(-0.12, -0.12, 1), (-0.105, 0.12), (-0.1, 0.235, 1), (-0.062, 0.25, 1), (-0.022, 0.19), (0.02, 0.172), (0.062, 0.2), (0.1, 0.272, 1), (0.142, 0.275, 1), (0.172, 0.16), (0.225, 0.07), (0.3, 0.02, 1), (0.26, -0.12, 1)])
    A("crest", slab(O, (0, 0.0, 0.405), (0.0, 1, 0), (0, 0, 1), 0.08))
    # a torn plate on each flank, its edges hollow between four corners, leaning out
    O = soft([(-0.13, 0.13, 1), (-0.095, 0.155, 1), (-0.02, 0.1), (0.05, 0.105), (0.135, 0.17, 1), (0.165, 0.15, 1), (0.14, 0.05), (0.15, -0.03), (0.185, -0.1, 1), (0.1, -0.125, 1), (0.04, -0.09), (-0.03, -0.05), (-0.08, 0.02)])
    O = O if len(O) else O
    A("flank", slab(O, (0.212, 0.2, 0.255), (0.16, 1, 0), (0.36, -0.06, 0.93), 0.05), mirror=True)
    for i, (P, r) in enumerate((([(0.105, 0.07, 0.38), (0.142, 0.11, 0.44), (0.158, 0.15, 0.49)], (0.06, 0.036, 0.008)), ([(0.115, 0.23, 0.36), (0.155, 0.29, 0.415), (0.168, 0.34, 0.455)], (0.06, 0.036, 0.008)), ([(0.1, 0.33, 0.3), (0.132, 0.39, 0.34), (0.142, 0.435, 0.372)], (0.055, 0.034, 0.008)))):
        A(f"point{i}", tube(P, r, seg=16), mirror=True)


def add_head(b):
    A = lambda n, s, **kw: b.add(n, s, HIDE, "head", **kw)
    A("skull", ell((0, -0.27, 0.255), (0.172, 0.16, 0.15))); A("snout", ell((0, -0.43, 0.17), (0.11, 0.105, 0.085), rot=(12, 0, 0))); A("jaw", ell((0, -0.41, 0.105), (0.094, 0.1, 0.05)))
    A("cheek", ell((0.13, -0.285, 0.205), (0.092, 0.13, 0.108), rot=(0, 0, 0)), mirror=True)
    A("wall", ell((0.135, -0.27, 0.33), (0.078, 0.125, 0.14), rot=(-25, -14, 0)), mirror=True)
    # the shield, hollow along its top, and the two ridges that frame it
    O = soft([(-0.175, 0.255, 1), (-0.12, 0.215), (-0.055, 0.186), (0.0, 0.178), (0.055, 0.186), (0.12, 0.215), (0.175, 0.255, 1), (0.16, 0.0, 1), (0.08, -0.08, 1), (-0.08, -0.08, 1), (-0.16, 0.0, 1)])
    A("shield", slab(O, (0, -0.362, 0.265), (1, 0, 0), (0, 0.45, 0.89), 0.078))
    A("ridge", tube([(0.058, -0.49, 0.225), (0.1, -0.43, 0.31), (0.148, -0.345, 0.405), (0.178, -0.275, 0.468), (0.186, -0.255, 0.487)], [0.036, 0.052, 0.06, 0.056, 0.047], seg=24), mirror=True)


def rhyhorn(src, out, horn=(1.0, 1.0)):
    k = Kit(src, coat="skin"); b = g.Bird(k); add_body(b); add_plates(b); add_head(b)
    b.paint(lambda P: 0.6 * smoothstep(0.2, 0.03, P[:, 2]), HIDEDK); b.paint(lambda P: 0.45 * smoothstep(0.36, 0.52, P[:, 2]), HIDELT)
    b.paint(lambda P: 0.4 * np.exp(-(P[:, 0] / 0.085) ** 2 - ((P[:, 2] - 0.36) / 0.07) ** 2) * (P[:, 1] < -0.24), HIDEDK, on=["shield", "skull", "ridge"])
    tree = b.skin(0.0085, 4); ray = lambda o, d: np.array(tree.ray_cast(Vector(o), Vector(unit(*d)))[0])
    for s in (1, -1):
        # the black mark on each horn's end, the nostril, the crease from the eye up the cheek, a fang
        n = unit(0.5 * s, -0.85, 0.12); p = ray(np.array([0.188 * s, -0.27, 0.476]) + n * 0.3, -n); C.patch(k, tree, p, n, (0.03, 0.026), [(u * s, v) for u, v in ((-0.9, 0.75), (0.95, 0.95), (0.35, -0.95))][::s], BLACK, eps=0.003, rings=10, segs=60)
        L = [ray((x * s, -0.8, z), (0, 1, 0)) for x, z in ((0.032, 0.142), (0.04, 0.165), (0.056, 0.182), (0.072, 0.205))]; b.add(f"nostril{s}", outward(tube(L, [0.0065, 0.005, 0.0042, 0.0016], seg=8, per=3)), INK, "head", fuse=False)
        L = [ray((0.6 * s, y, z), (-s, 0, 0)) for y, z in ((-0.4, 0.272), (-0.37, 0.305), (-0.33, 0.335), (-0.29, 0.38))]; b.add(f"crease{s}", outward(tube(L, [0.0018, 0.0036, 0.0036, 0.0012], seg=8, per=4)), SEAM, "head", fuse=False)
        p = ray((0.6 * s, -0.4, 0.13), (-s, 0, 0)); b.add(f"fang{s}", outward(tube([p + (-0.006 * s, 0, 0.018), p + (0.004 * s, -0.002, -0.008), p + (0.002 * s, -0.004, -0.032)], [0.013, 0.0105, 0.002], seg=12)), "#F0F1EE", "head", fuse=False)
    A = np.linspace(-1.35, 1.35, 41); L = [ray((0.5 * math.sin(a), -0.38 - 0.5 * math.cos(a), 0.128 - 0.012 * math.cos(a * 2)), (-math.sin(a), math.cos(a), 0)) for a in A]; b.add("lips", outward(tube(L, 0.0034 * np.interp(np.abs(A), [0, 1.2, 1.35], [1, 1, 0.3]), seg=8, per=1)), SEAM, "head", fuse=False)
    h, w = horn; P = np.array([(0, -0.455, 0.2), (0, -0.492, 0.265), (0, -0.503, 0.335), (0, -0.487, 0.4)]); P = P[0] + (P - P[0]) * h; V, F = outward(tube(P, np.array([0.062, 0.048, 0.025, 0.004]) * w, seg=28, per=8)); b.add("horn", (V, F), None, "head", tint=D.ramp(np.clip((V[:, 2] - 0.2) / (0.2 * h), 0, 1), [(0, HIDE), (0.5, HIDELT), (1, "#C6D1E0")]), fuse=False, surface="shell")
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.035)
    E = [(ray((0.6 * s, -0.86, 0.225), (-s * 0.95, 0.86, 0)), unit(0.72 * s, -1, 0.05)) for s in (1, -1)]
    eyes5(b, k.name, E, (0.033, 0.031), D.EYE, D.look, HIDE, INK, rim=INK, rimwide=1.17, cut=(0.12, 0.5), shut=1.0, lw=0.22)
    k.export(out)


if __name__ == "__main__":
    rhyhorn(*args())
