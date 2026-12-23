# Luxray sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/luxray.py -- <the export's Luxray.glb> <out.glb>
# From its 3D picture: a black cat stalking, the head carried low before the shoulders under a mane that stands up and back
# in great split spikes, taller than all the rest of it: its hair falls in one mass down the brow to a small red nose, and
# out of it look a narrow blue face, a red eye with a yellow iris and two round ears, blue about yellow. A burst of
# feathered fur back over each shoulder, a blue flank and belly, black forelegs whose backs are blue barred with yellow,
# blue hind legs under black haunches, a crown of spikes on the rump, and a long thin tail that rises, turns over and
# hangs a yellow star. Luxio grown: the kit with a turned head, the locks, the paws and the star are luxio.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, inside, unit, tri, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout = lx.lock, lx.so, lx.ex, lx.cutout
BLUE, BLACK, YELLOW, STAR = "#72BCE4", "#29282B", "#F4C222", "#F8CE34"
NOSE, INK, RED, RING = "#DE3038", "#19181C", "#E02A36", "#8A4A12"

H, HR, R = np.array([0, -0.365, 0.635]), np.array([0.142, 0.15, 0.155]), 0.142
FORE = {"R": (0.125, -0.345, 0.0), "L": (0.125, -0.2, 0.0)}
HIND = {"R": (0.128, 0.35, 0.0), "L": (0.128, 0.19, 0.0)}


def add_body(b):
    b.add("chest", ell((0, -0.17, 0.42), (0.145, 0.165, 0.165), rot=(-10, 0, 0)), BLACK, "body")
    b.add("middle", ell((0, 0.05, 0.405), (0.122, 0.22, 0.108)), BLUE, "body")
    b.add("rump", ell((0, 0.235, 0.41), (0.13, 0.14, 0.14)), BLACK, "body")
    b.add("neck", tube([(0, -0.18, 0.47), (0, -0.26, 0.55), (0, -0.34, 0.62)], [0.135, 0.128, 0.12]), BLACK, "head")
    A = lambda t, s: np.array(t[s])
    b.each("foremass", lambda s: ell((0.105, -0.185, 0.385), (0.08, 0.1, 0.14)), BLACK, "leg{s}")
    b.each("fore", lambda s: tube([(0.11, -0.18, 0.37), (0.122, -0.17 + 0.35 * (FORE[s][1] + 0.18), 0.245), A(FORE, s) + (0, 0.05, 0.115), A(FORE, s) + (0, 0.02, 0.062)], [0.082, 0.061, 0.05, 0.055]), BLACK, "leg{s}")
    b.each("thigh", lambda s: ell((0.102, 0.235 + 0.3 * (HIND[s][1] - 0.26), 0.34), (0.09, 0.135, 0.165), rot=(-14, 0, 0)), BLACK, "hind{s}")
    b.each("hind", lambda s: tube([(0.115, 0.23 + 0.3 * (HIND[s][1] - 0.26), 0.29), (0.128, HIND[s][1] + 0.065, 0.185), A(HIND, s) + (0, 0.045, 0.1), A(HIND, s) + (0, 0.02, 0.06)], [0.088, 0.064, 0.054, 0.056]), BLUE, "hind{s}")
    lx.paw(b, "forepaw", FORE, (0.074, 0.096, 0.046), BLACK, "leg{s}")
    lx.paw(b, "hindpaw", HIND, (0.072, 0.092, 0.044), BLUE, "hind{s}")
    # the flank and the belly blue, the back black over them; the haunch comes down in a slanting point
    b.paint(lambda P: inside(0.468 + 0.01 * tri(P[:, 1] / 0.07) - P[:, 2], 0.0045), BLACK, on=["middle", "chest", "rump"])
    b.paint(lambda P: inside(-0.03 - 0.25 * (0.42 - P[:, 2]) - P[:, 1], 0.0045) * inside(P[:, 1] - 0.12 - 0.3 * (0.42 - P[:, 2]), 0.0045) * inside(P[:, 2] - 0.462, 0.0045), BLUE, on=["middle", "chest", "rump"])
    for s in ("R", "L"):
        y0 = HIND[s][1]
        b.paint(lambda P, y0=y0: inside(P[:, 2] - (0.215 + 0.55 * (P[:, 1] - y0 + 0.02)), 0.0045), BLUE, on=["thigh" + s, "hind" + s])
        b.paint(lambda P, y0=y0: inside((0.215 + 0.55 * (P[:, 1] - y0 + 0.02)) - P[:, 2], 0.0045), BLACK, on=["thigh" + s, "hind" + s])
        # the back of each foreleg: blue barred with yellow, from the elbow to a torn end over the ankle
        y1 = FORE[s][1]
        line = lambda P, y1=y1: np.interp(P[:, 2], [0.06, 0.115, 0.245, 0.37], [y1 + 0.02, y1 + 0.05, -0.17 + 0.35 * (y1 + 0.18), -0.18])
        back = lambda P, line=line: inside(line(P) - 0.012 - P[:, 1], 0.0045) * inside(P[:, 2] - 0.315, 0.0045) * inside(0.1 + 0.03 * tri(P[:, 0] / 0.05) - P[:, 2], 0.003)
        b.paint(back, BLUE, on=["fore" + s, "foremass" + s])
        b.paint(lambda P, back=back: back(P) * inside(np.min(np.abs(P[:, 2][:, None] - np.array([0.285, 0.232, 0.179, 0.126])[None]), axis=1) - 0.0145, 0.0045), YELLOW, on=["fore" + s, "foremass" + s])


def spike(b, name, pts, radii, axis, f=0.7, tips=True, mirror=False, bone="head"):
    """A great spike of the mane: one fused mass, its end split in three sharp points."""
    lock(b, name, pts, radii, axis, BLACK, bone, f=f, mirror=mirror)
    if tips:
        p = np.array(pts, float); d = unit(*(p[-1] - p[-2])); s = unit(*np.cross(d, axis)); L = np.linalg.norm(p[-1] - p[-2]); r = radii[-2]
        for i, (o, k, h) in enumerate(((0.0, 1.06, 0.6), (0.62, 0.9, 0.5), (-0.62, 0.8, 0.5))):
            q = p[-2] + s * r * o * 0.75
            lock(b, f"{name}tip{i}", [q - d * L * 0.25, q + d * L * 0.35 + s * r * o * 0.1, q + d * L * k + s * r * o * 0.35], [r * h * 0.9, r * h * 0.75, 0.002], axis, BLACK, bone, f=0.7, fuse=False, mirror=mirror, seg=8)


def add_head(b, mane=1.0):
    """mane: how far of his length the spikes on the crown reach."""
    b.look((0, -0.22, 0.52), yaw=-20, size=1.09)
    b.add("head", ell(H, HR), BLACK, "head")
    b.add("snout", ell((0, -0.462, 0.525), (0.075, 0.07, 0.068)), BLUE, "head")
    b.add("cheeks", ell((0, -0.41, 0.535), (0.118, 0.095, 0.09)), BLUE, "head")
    b.add("bang", ell((0, -0.47, 0.625), (0.074, 0.056, 0.125), rot=(-6, 0, 0)), BLACK, "head")
    b.add("hood", ell((0, -0.3, 0.7), (0.152, 0.16, 0.13)), BLACK, "head")
    def to(P):
        P = np.array(P, float); return P[0] + (P - P[0]) * mane
    spike(b, "front", to([(0, -0.38, 0.72), (0, -0.4, 0.86), (0, -0.4, 0.95), (0, -0.385, 1.025)]), [0.125, 0.094, 0.052, 0.004], (1, 0.0, 0), f=0.8)
    spike(b, "back", to([(0, -0.27, 0.72), (0, -0.19, 0.85), (0, -0.135, 0.935), (0, -0.09, 1.0)]), [0.13, 0.098, 0.054, 0.004], (1, 0, 0), f=0.8)
    spike(b, "wing", to([(0.075, -0.24, 0.68), (0.165, -0.15, 0.735), (0.235, -0.09, 0.79), (0.3, -0.03, 0.845)]), [0.115, 0.086, 0.05, 0.004], (0.35, -0.75, 0.55), f=0.72, mirror=True)
    spike(b, "side", to([(0.09, -0.36, 0.72), (0.155, -0.355, 0.8), (0.2, -0.35, 0.865), (0.235, -0.34, 0.93)]), [0.08, 0.06, 0.034, 0.004], (0.6, -0.7, 0.2), f=0.72, mirror=True)
    spike(b, "nape", to([(0.0, -0.16, 0.62), (0.0, -0.05, 0.66), (0.0, 0.03, 0.69), (0.0, 0.1, 0.735)]), [0.11, 0.08, 0.044, 0.004], (0, -0.4, 1), f=0.75)
    # the fur behind the cheek, to a few points under the ear
    lock(b, "jowl", [(0.095, -0.35, 0.56), (0.155, -0.315, 0.52), (0.185, -0.26, 0.485)], [0.075, 0.05, 0.004], (1, 0.5, 0), BLACK, "head", f=0.6, mirror=True)
    lock(b, "jowl2", [(0.09, -0.32, 0.51), (0.135, -0.28, 0.46), (0.15, -0.23, 0.42)], [0.07, 0.046, 0.004], (1, 0.4, 0), BLACK, "head", f=0.6, mirror=True)
    lx.ear(b, "ear", (0.162, -0.392, 0.69), (0.032, 0.086, 0.102), (-12, 8, -38), 0, (0.08, -0.06), (0.56, 0.6), BLUE, YELLOW)
    FACE = lx.mirrored([(0.0, 0.503), (0.035, 0.52), (0.07, 0.552), (0.105, 0.6), (0.128, 0.64), (0.155, 0.63), (0.158, 0.575), (0.14, 0.56), (0.146, 0.525), (0.12, 0.505), (0.118, 0.47), (0.06, 0.445), (0.0, 0.44)])
    def around(P):
        return np.arctan2(P[:, 0], -(P[:, 1] - H[1])) * R, P[:, 2]
    b.paint(lambda P: inside(P[:, 1] - H[1] - 0.02, 0.01) * (P[:, 2] > 0.4), BLACK, on=["head", "snout", "cheeks", "bang", "hood"])
    b.paint(lambda P: lx.poly_mask(*around(P), FACE) * (P[:, 1] < H[1] + 0.02), BLUE, on=["head", "snout", "cheeks", "bang"])
    b.paint(lambda P: np.ones(len(P)), BLACK, on=["jowl", "hood"])
    b.ahead()


def add_fur(b):
    # the burst over each shoulder, back and down
    for i, (P, r) in enumerate((([(0.1, -0.2, 0.47), (0.155, -0.1, 0.505), (0.175, 0.03, 0.54)], 0.06), ([(0.115, -0.2, 0.43), (0.168, -0.08, 0.45), (0.182, 0.075, 0.455)], 0.066),
                                ([(0.12, -0.19, 0.39), (0.172, -0.075, 0.395), (0.18, 0.06, 0.375)], 0.064), ([(0.12, -0.18, 0.355), (0.168, -0.085, 0.34), (0.172, 0.015, 0.305)], 0.058),
                                ([(0.12, -0.18, 0.32), (0.16, -0.105, 0.295), (0.162, -0.04, 0.262)], 0.048))):
        lock(b, f"burst{i}", P, [r * 0.95, r * 0.9, 0.003], (1, -0.2, 0.15), BLACK, "body", f=0.5, fuse=False, mirror=True, seg=12)
    # the crown on the rump
    for i, (P, r, a, m) in enumerate((([(0, 0.08, 0.48), (0, 0.13, 0.56), (0, 0.17, 0.625)], 0.045, (1, 0, 0), False), ([(0, 0.17, 0.48), (0, 0.25, 0.6), (0, 0.345, 0.7)], 0.065, (1, 0, 0), False),
                                      ([(0.05, 0.22, 0.48), (0.09, 0.32, 0.57), (0.13, 0.42, 0.64)], 0.055, (1, -0.4, 0.4), True), ([(0.075, 0.26, 0.44), (0.13, 0.365, 0.485), (0.175, 0.465, 0.515)], 0.05, (1, -0.4, 0.4), True),
                                      ([(0.095, 0.27, 0.38), (0.15, 0.36, 0.39), (0.195, 0.44, 0.385)], 0.044, (1, -0.4, 0), True))):
        lock(b, f"crown{i}", P, [r, r * 0.74, 0.003], a, BLACK, "body", f=0.62, fuse=False, mirror=m, seg=12)


def add_tail(b):
    T = [(0, 0.31, 0.46), (0.015, 0.41, 0.585), (0.06, 0.5, 0.675), (0.13, 0.565, 0.68), (0.18, 0.59, 0.6), (0.185, 0.575, 0.48), (0.18, 0.56, 0.4)]
    b.add("tail", outward(tube(T, [0.03, 0.024, 0.022, 0.0215, 0.021, 0.02, 0.019], seg=14, per=6)), BLACK, "tail", fuse=False)
    b.add("star", lx.star((0.175, 0.535, 0.315), (0.45, -0.88, 0.1), (0, 0, 1), 0.112, 0.045, 0.042, turn=math.radians(-20)), STAR, "tail", fuse=False, surface="shell")


def add_face(b, tree):
    f = so.Face(tree, (0, -0.53, 0.505), (0, -1, 0.1))
    b.add("nose", cutout(f.at, [(-0.021, 0.011), (0, 0.015), (0.021, 0.011), (0.013, -0.008), (0, -0.013), (-0.013, -0.008)], 0.0085, 0.012, 0.01), NOSE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        m = so.Face(tree, (0.045, -0.51, 0.485), (0.55, -1, -0.05), s)
        b.add(f"mouth{s}", cutout(m.at, so.stroke([(-0.05, 0.004), (-0.02, -0.006), (0.015, -0.007), (0.042, 0.006)], 0.007), 0.004, 0.008, 0.012), INK, "head", fuse=False, surface="skin")


def add_eyes(b, tree):
    top = lambda O: so.clip(O, 0.3, 0.78)
    c = (-0.2, -0.22)
    layers = [(None, RED, None), (top(so.oval(0.66, 0.66, c)), INK, None), (top(so.oval(0.57, 0.57, c)), YELLOW, None), (top(so.oval(0.26, 0.3, c)), RING, None), (top(so.oval(0.12, 0.15, c)), YELLOW, None)]
    ex.eyes_of(b, tree, (0.088, -0.475, 0.565), unit(0.7, -0.72, 0.05), (0.047, 0.05), top(so.oval(1, 0.95, n=60)), layers, INK, brow=(0.02, 0.8), rim=1.06, line=0.24, fine=0.02)


def luxray(src, out, mane=1.0):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_head(b, mane); add_fur(b); add_tail(b)
    b.again(); tree = b.skin(0.0097); add_face(b, tree); b.ahead()
    b.build(voxel=0.0097, band=0.005)
    b.again(); add_eyes(b, tree); b.ahead()
    k.export(out)


if __name__ == "__main__":
    luxray(*args())
