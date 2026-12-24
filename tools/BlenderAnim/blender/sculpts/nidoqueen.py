# Nidoqueen (No. 31) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nidoqueen.py -- <the export's Nidoqueen.glb> <out.glb>
# From her two pictures: a broad blue mother of a dragon. A pear of a body on great thighs, a belt of two cream plates round
# the belly and two cream ovals on the breast; round shoulder plates and forearms as heavy as clubs, one held before her;
# a big blunt head thrown back in a roar, the mouth as wide as the head and its lower jaw cream, a short horn on the snout,
# a small one on the crown, two round ears, brown inside; plates down the back and a thick short tail to her left.
# Built with nidoking.py's helpers.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, blade, boxy, inside, smoothstep, unit, srgb, args, sibling

nk = sibling("nidoking"); rh = nk.rh
HIDE, HIDELT, HIDEDK, SEAM = "#5F9FD2", "#7DB7E4", "#41789F", "#4A6076"
CREAM, CREAMDK, MOUTH, TONGUE, EARIN, EARRIM = "#EFDC8E", "#CDB568", "#8E2A33", "#D7706C", "#7D6428", "#E2B795"

HC = np.array([0, -0.115, 0.7]); HY, HZ, OPEN = HC[1] + 0.03, HC[2] - 0.042, 0.62


class Queen(nk.Titan):
    hide = HIDE


def add_body(b):
    A = lambda n, s, bone="body", **kw: b.add(n, s, HIDE, bone, **kw)
    A("belly", ell((0, -0.02, 0.25), (0.185, 0.17, 0.17))); A("hips", ell((0, 0.03, 0.185), (0.188, 0.155, 0.115))); A("chest", ell((0, -0.005, 0.425), (0.163, 0.145, 0.15))); A("back", ell((0, 0.05, 0.4), (0.15, 0.125, 0.16))); A("nape", ell((0, -0.02, 0.57), (0.125, 0.125, 0.105)))
    A("breast", ell((0.075, -0.095, 0.435), (0.066, 0.06, 0.088), rot=(-6, 0, 0)), mirror=True)
    A("thigh", ell((0.19, 0.0, 0.195), (0.1, 0.13, 0.135), rot=(6, 0, -14)), bone="leg{s}", mirror=True); A("shin", tube([(0.21, -0.02, 0.15), (0.222, -0.035, 0.1), (0.226, -0.04, 0.088)], [0.092, 0.086, 0.084]), bone="leg{s}", mirror=True)
    A("foot", ell((0.238, -0.09, 0.044), (0.088, 0.11, 0.046), rot=(0, 0, 14), deform=boxy(2.4)), bone="leg{s}", mirror=True); A("shoulder", ell((0.205, -0.02, 0.5), (0.086, 0.086, 0.094)), bone="arm{s}", mirror=True)
    b.each("arm", lambda s: tube([(0.23, -0.03, 0.485), (0.272, -0.055, 0.455), (0.282, -0.095, 0.435)] if s == "R" else [(0.225, -0.03, 0.49), (0.29, -0.055, 0.46), (0.335, -0.095, 0.435)], [0.062, 0.058, 0.064]), HIDE, "arm{s}")
    b.each("fore", lambda s: tube([(0.285, -0.08, 0.436), (0.278, -0.155, 0.424), (0.242, -0.222, 0.42)] if s == "R" else [(0.32, -0.085, 0.445), (0.355, -0.155, 0.42), (0.36, -0.225, 0.39)], [0.07, 0.075, 0.062], seg=24), HIDE, "arm{s}")


def add_claws(b):
    for s, t in ((1, "R"), (-1, "L")):
        for i, q in enumerate((-0.05, 0.004, 0.056)):
            nk.talon(b, f"toe{t}{i}", "leg" + t, ((0.258 + q) * s, -0.186 + 0.5 * abs(q - 0.004), 0.034), ((0.28 + q * 6) * s, -1, -0.08), 0.056, 0.0225)
        e, f = (np.array([0.229, -0.243, 0.42]), unit(-0.35, -1, 0.0)) if s > 0 else (np.array([-0.36, -0.245, 0.382]), unit(0.1, -1, -0.45))
        up = unit(*(np.array([0, 0, 1.0]) - f * f[2])); side = np.cross(f, up)
        for i, (u, v) in enumerate(((0.036, 0.024), (0.006, 0.044), (-0.012, -0.022)) if s > 0 else ((0.034, 0.016), (-0.034, 0.016), (0.0, -0.034))):
            nk.talon(b, f"claw{t}{i}", "arm" + t, e + up * v + side * u + f * 0.02, f + (up * v + side * u) * 7, 0.05, 0.0195, droop=(0, 0, -1) if v > 0 else (0, 0, 1))


EAR = [(338, 126), (322, 102), (326, 84), (346, 70), (372, 65), (404, 69), (428, 64), (418, 84), (422, 112), (414, 142), (396, 156), (370, 153), (350, 142)]
RIM = [(340, 122), (332, 102), (338, 87), (356, 77), (380, 75), (404, 80), (411, 104), (406, 134), (392, 148), (370, 146), (352, 137)]
DARK = [(341, 120), (334, 102), (340, 88), (356, 79), (376, 77), (392, 86), (400, 108), (393, 132), (376, 141), (354, 136)]


def add_head(b):
    A = lambda n, s, c=HIDE, **kw: b.add(n, s, c, "head", **kw)
    b.look((0, -0.08, 0.63), yaw=-8, pitch=-21, size=1.06)
    A("skull", ell(HC, (0.128, 0.13, 0.11), deform=boxy(2.2))); A("snout", tube([HC + (0, -0.05, 0.0), HC + (0, -0.13, -0.004), HC + (0, -0.2, -0.012)], [0.108, 0.094, 0.062], seg=24))
    A("jaw", tube([HC + (0, 0.0, -0.095), HC + (0, -0.075, -0.142), HC + (0, -0.14, -0.182)], [0.112, 0.094, 0.066], seg=24)); A("cheek", ell(HC + (0.088, 0.015, -0.055), (0.05, 0.085, 0.075)), mirror=True)
    A("brow", tube([HC + (0.035, -0.135, 0.058), HC + (0.08, -0.11, 0.074), HC + (0.115, -0.05, 0.078)], [0.012, 0.018, 0.012]), mirror=True)
    A("horn", tube([HC + (0, -0.1, 0.06), HC + (0, -0.118, 0.11), HC + (0, -0.12, 0.165)], [0.046, 0.027, 0.0035], seg=18)); A("crown", tube([HC + (0, 0.02, 0.085), HC + (0, 0.035, 0.13), HC + (0, 0.05, 0.172)], [0.032, 0.019, 0.003]))
    w, f = 0.152, 0.32; W = [(s * w, HY + 0.004, HZ + z) for s in (1, -1) for z in (0.008, -0.008)] + [(s * w, HY - f, HZ + z) for s in (1, -1) for z in (0.004, -f * OPEN)]
    b.paint(lambda P: inside(P[:, 2] - (HZ - 0.03 - 0.34 * np.clip(HY + 0.02 - P[:, 1], 0, 1)), 0.006) * inside(P[:, 1] - (HY + 0.045), 0.004) * inside(HZ - 0.135 - 0.75 * np.clip(HY - P[:, 1], 0, 1) - P[:, 2], 0.004), CREAM, on=["skull", "jaw", "cheek", "nape"])
    b.gape("gape", hull(W), MOUTH)
    nk.dish(b, "ear", EAR, [(RIM, EARRIM), (DARK, EARIN)], 0.00205, (342, 128), HC + (0.082, 0.02, 0.06), (0.88, 0.46, 0.05), (0.0, 0.1, 1), HIDELT, HIDE, cup=0.026, centre=(372, 110))
    b.ahead()


def add_mouth(b, tree):
    b.add("tongue", ell(HC + (0, -0.075, -0.118), (0.062, 0.1, 0.022), rot=(33, 0, 0), sub=3), TONGUE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        p, n = nk.hit(tree, HC + (0.026 * s, -0.5, 0.012), (0, 1, 0)); b.add(f"nostril{s}", ell(p, (0.0075, 0.006, 0.006), sub=2), "#1C2A38", "head", fuse=False)


EYE = [(-1.0, -0.35), (-0.85, 0.2), (-0.2, 0.62), (0.6, 0.8), (1.0, 0.7), (1.0, -0.2), (0.75, -0.75), (0.0, -0.9), (-0.7, -0.8)]


def nidoqueen(src, out):
    k = Kit(src, coat="skin"); b = Queen(k); add_body(b); add_claws(b); add_head(b)
    b.paint(lambda P: 0.5 * smoothstep(0.2, 0.02, P[:, 2]), HIDEDK); b.paint(lambda P: 0.45 * smoothstep(0.5, 0.8, P[:, 2]), HIDELT, on=["back", "nape", "skull", "snout", "shoulder"])
    front = lambda P: inside(P[:, 1] + 0.01, 0.006)
    b.paint(lambda P: inside(np.hypot((np.abs(P[:, 0]) - 0.079) / 0.062, (P[:, 2] - 0.44) / np.where(P[:, 2] > 0.44, 0.105, 0.078)) - 1, 0.1) * front(P), CREAM, on=["breast", "chest", "belly", "nape"])
    band = lambda P: inside(np.abs(P[:, 2] - 0.2 - 0.35 * P[:, 0] ** 2) - 0.09, 0.0055) * inside(np.abs(P[:, 0]) - 0.165, 0.006) * front(P)
    b.paint(band, CREAM, on=["belly", "hips"]); b.paint(lambda P: 0.45 * band(P) * smoothstep(0.19, 0.11, P[:, 2]), CREAMDK, on=["belly", "hips"])
    tree = rh.only(b, ("belly", "hips", "chest", "back")); X = (-0.158, -0.08, 0, 0.08, 0.158)
    nk.seam(b, tree, "seam0", [(x, 0, 0.29 + 0.35 * x * x) for x in X], "body", colour=SEAM); nk.seam(b, tree, "seam1", [(x, 0, 0.218 + 0.9 * x * x) for x in X], "body", colour=SEAM)
    for i, (y, z, d, L, r) in enumerate(((0.115, 0.56, (0, 0.8, 0.6), 0.14, 0.055), (0.16, 0.435, (0, 0.95, 0.38), 0.145, 0.06), (0.165, 0.32, (0, 0.98, 0.2), 0.11, 0.05))):
        o, d = np.array([0, y, z]), unit(*d); b.add(f"spine{i}", blade([o - d * 0.03, o + d * L * 0.45, o + d * L], [r, r * 0.62, 0.003], (1, 0, 0), 0.5), HIDE, "body")
    nk.rings(b, "tail", [(0, 0.05, 0.205), (0.07, 0.2, 0.17), (0.165, 0.305, 0.14), (0.25, 0.365, 0.19), (0.28, 0.375, 0.285)], [0.14, 0.132, 0.1, 0.064, 0.008], (0.52, 0.74), hide=HIDE, light=HIDELT, dark=HIDEDK, line="#2F5677")
    b.again(); add_mouth(b, nk.head_tree(b)); b.ahead()
    b.form(voxel=0.0085, smooth=4, band=0.006, wband=0.035)
    b.again(); b.eyes(HC + (0.095, -0.105, 0.035), unit(0.8, -0.8, 0.1), (0.033, 0.0225), EYE, nk.fierce(nk.INK, r=(0.36, 0.72), at=(-0.4, -0.05), core=0.0), "#6CA8DA", cut=(0.15, 0.4), shut=1.0, lw=0.22, rimwide=1.15)
    k.export(out)


if __name__ == "__main__":
    nidoqueen(*args())
