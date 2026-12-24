# Jolteon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/jolteon.py -- <the export's Jolteon.glb> <out.glb>
# From its 3D picture: a yellow fox on wire. A wedge of a head with a long fine muzzle and spikes at its jaw, ears as long as
# the head and half again, laid back, black within; a white collar burst open all round the neck, its points down over the
# breast and back over the shoulders; and no tail, but the whole of the loins and the rump standing in long yellow spikes.
# The family's frame, face and eyes are umbreon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, unit, args, sibling

um = sibling("umbreon"); lx, so, ex = um.lx, um.so, um.ex
COAT, WHITE, INK = "#EDB90C", "#D4DAE1", "#141210"
F = um.Frame(0.24, fore=((0.052, -0.15), (0.052, -0.085)), hind=((0.056, 0.195), (0.056, 0.1)), head=(0, -0.15, 0.2), s=1.0)
ALMOND = [(-1.2, -0.45), (-0.75, 0.28), (-0.1, 0.8), (0.55, 1.0), (1.15, 0.9), (0.95, 0.1), (0.5, -0.75), (-0.05, -0.95), (-0.65, -0.75)]


def add_collar(b):
    """One white mesh: a low mass about the neck and two rows of points, the lower long, the upper short, that fall and fly back."""
    c = np.array([0, -0.088, 0.305]); b.add("collar", ell(c, (0.09, 0.095, 0.08), rot=(26, 0, 0)), WHITE, "body"); b.add("breast", ell((0, -0.13, 0.265), (0.07, 0.06, 0.07)), WHITE, "body")
    S = []; rs = np.random.RandomState(135)
    for n, z, L, w, lift, fall, half in ((13, -0.022, 0.13, 0.034, 0.0, -0.95, 0.0), (12, 0.03, 0.115, 0.031, 0.01, -0.38, 0.5)):
        for i in range(n):
            a = 2 * math.pi * (i + half) / n; front = math.cos(a); o = np.array([math.sin(a), -front, 0]); side = 1 - abs(front)
            root = c + o * (0.06, 0.06, 0) + (0, 0, z + lift - 0.022 * front); d = unit(*(o * (0.42 + 0.2 * side) + np.array([0, 0.62 * side + 0.35 * (front < 0), fall * (1 if front > -0.3 else 0.1) * (1 - 0.35 * side) + 0.12 * (front < -0.3)])))
            S.append((root, root + d * (0.05 + L * rs.uniform(0.85, 1.15) * (0.7 if front < -0.6 else 1)), w))
    um.burst(b, "point", S, WHITE, "body", mid=0.66)
    b.k.weigh = um.neck_share(0.3, 0.42, 0.35); b.k.build(voxel=0.0056, smooth=2, name="collar", wband=0.05)


def add_spikes(b, f):
    j = f.j; S = []
    for x, y, z, dx, dy, dz, L, r in ((0, 0.06, 0.06, 0, 0.6, 1, 0.13, 0.026), (0, 0.105, 0.055, 0, 0.75, 1, 0.175, 0.03), (0, 0.15, 0.03, 0, 1, 0.62, 0.19, 0.031), (0, 0.16, 0.0, 0, 1, 0.12, 0.17, 0.029), (0, 0.155, -0.02, 0, 1, -0.32, 0.14, 0.025),
                                      (0.036, 0.075, 0.05, 0.42, 0.7, 1, 0.145, 0.026), (0.042, 0.12, 0.035, 0.5, 0.95, 0.75, 0.175, 0.029), (0.045, 0.14, 0.012, 0.6, 1, 0.3, 0.165, 0.028), (0.045, 0.145, -0.012, 0.55, 1, -0.12, 0.145, 0.026), (0.046, 0.135, -0.035, 0.5, 0.9, -0.5, 0.115, 0.022),
                                      (0.05, 0.075, 0.03, 0.85, 0.9, 0.7, 0.125, 0.023), (0.054, 0.1, 0.0, 0.9, 0.95, 0.2, 0.125, 0.023), (0.03, 0.03, 0.055, 0.3, 0.7, 0.85, 0.105, 0.021)):
        for m in ((1, -1) if x else (1,)):
            p = np.array([x * m, y, j + 0.02 + z]); S.append((p, p + unit(dx * m, dy, dz) * L * 1.1, r * 1.22))
    um.burst(b, "rumpspike", S, COAT, "tail", mid=0.6)


def add_ears(b, f):
    d, n = unit(0.42, 0.74, 0.62), (0.72, -0.62, 0.1); O = f.at(0.034, 0.012, 0.05)
    A = [(0, 0), (-0.03, 0.05), (-0.05, 0.12), (-0.044, 0.18), (-0.022, 0.24), (0, 0.285)]; B = [(-a, v) for a, v in A]
    k = [(0, 0.03), (-0.022, 0.07), (-0.036, 0.125), (-0.031, 0.175), (-0.012, 0.23), (0, 0.258), (0.012, 0.23), (0.031, 0.175), (0.036, 0.125), (0.022, 0.07)]
    um.vane(b, "ear", O, d, n, A, B, um.fields(COAT, (k, INK)), "head", high=0.008, low=0.017, mirror=True, back=COAT, bend=lambda v: 0.018 * np.sin(np.clip(v / 0.285, 0, 1) * math.pi))
    um.burst(b, "earspike", [(f.at(0.05, 0.035, 0.05), f.at(0.105, 0.11, 0.07), 0.013), (f.at(0.045, 0.045, 0.06), f.at(0.075, 0.125, 0.09), 0.012)], COAT, "head", mirror=True)


def jolteon(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); f = F
    um.trunk(b, f, COAT); add_spikes(b, f)
    b.look((0, -0.115, 0.37), yaw=-24, pitch=-3)
    um.head(b, f, COAT, snout=2.6)
    um.burst(b, "jaw", [(f.at(x, y, z), f.at(x + dx, y + dy, z + dz), 0.015) for x, y, z, dx, dy, dz in ((0.058, 0.0, 0.0, 0.05, 0.075, 0.012), (0.062, -0.005, -0.022, 0.048, 0.07, -0.022), (0.058, -0.012, -0.044, 0.036, 0.06, -0.045), (0.045, -0.02, -0.058, 0.022, 0.05, -0.058), (0.028, -0.025, -0.062, 0.008, 0.036, -0.062))], COAT, "head", mirror=True)
    add_ears(b, f); tree = b.skin(0.0058); um.face(b, tree, f, "#7A5A0A", y=-0.145, z=-0.024, wide=0.024, smile=0.5); b.ahead()
    b.build(voxel=0.0060, smooth=4, band=0.004, wband=0.04)
    b.again(); um.gaze(b, tree, f, (0.06, -0.07, 0.002), (0.82, -0.57, 0.06), (0.034, 0.0225), ALMOND, [(None, INK, None), (so.oval(0.28, 0.32, (-0.22, 0.34)), "#FFFFFF", None)], INK, rim=1.02); b.ahead()
    add_collar(b); k.export(out)


if __name__ == "__main__":
    jolteon(*args())
