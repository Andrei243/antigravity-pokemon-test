# Entei sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/entei.py -- <the export's Entei.glb> <out.glb>
# From its 3D picture, seen three quarters from before: a lion like a mountain, tallest at the crown and falling away to low
# hindquarters. The brown mane hangs from the crown to the elbows in two heavy curtains, torn at the hem and standing off the
# nape in spikes; between them a cream bib with torn grey plates under it. The face is armour: a golden brow in three
# flames, a red mask flung out in three points over either cheek, a grey moustache like an anchor over a pale chin. Shards
# of grey stone fan out of the back at either side of a column of pale smoke, and smoke is his tail. Pillars of legs, a
# black shackle on each, fur torn over round grey toes.
# On suicune.py's frame for the three beasts (limb by metres here: the picture is not a side view).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, outward, args, sibling

su = sibling("suicune"); lx, lock, so, ex, crumbs, shared = su.lx, su.lock, su.so, su.ex, su.crumbs, su.shared
BROWN, BROWNDK, CREAM, GREY, GREYDK, RED, REDDK, GOLD, GOLDDK = "#9A5E22", "#7C4818", "#E6DDAA", "#9FB0BF", "#7F909F", "#CE1836", "#A81029", "#F2CC22", "#D9A818"
SMOKE, SMOKEDK, IRON, IRONLT, ORANGE, INK = "#CBD8CB", "#A9BAAA", "#25272C", "#50545C", "#E8622A", "#17120F"
FORE = {"R": (0.15, -0.2), "L": (0.15, -0.265)}
HIND = {"R": (0.14, 0.225), "L": (0.14, 0.15)}


def add_body(b):
    b.add("chest", ell((0, -0.13, 0.5), (0.18, 0.17, 0.17)), BROWN, "body")
    b.add("middle", tube([(0, -0.1, 0.47), (0, 0.05, 0.435), (0, 0.17, 0.41)], [0.16, 0.142, 0.14], seg=24), BROWN, "body")
    b.add("rump", ell((0, 0.185, 0.4), (0.152, 0.135, 0.135)), BROWN, "body")
    for name, bone, AT, top, r in (("fore", "leg{s}", FORE, (0.125, -0.165, 0.42), (0.105, 0.088, 0.077, 0.068)), ("hind", "hind{s}", HIND, (0.105, 0.185, 0.37), (0.12, 0.096, 0.074, 0.066))):
        b.each(name, lambda s: tube([top, (0.142, 0.55 * AT[s][1] + 0.45 * top[1], 0.31), (AT[s][0], AT[s][1], 0.215), (AT[s][0], AT[s][1], 0.16)], r, seg=22), BROWN, bone)
        b.each(name + "fur", lambda s: tube([(AT[s][0], AT[s][1], 0.17), (AT[s][0], AT[s][1] - 0.004, 0.1), (AT[s][0], AT[s][1] - 0.008, 0.07)], [0.066, 0.081, 0.083], seg=22), BROWN, bone)
        b.each(name + "paw", lambda s: ell((AT[s][0], AT[s][1] - 0.022, 0.042), (0.08, 0.074, 0.042)), GREY, bone)
        for i in range(3):
            q = i - 1; b.each(f"{name}toe{i}", lambda s: ell((AT[s][0] + 0.067 * q, AT[s][1] - 0.094 + 0.02 * abs(q), 0.041), (0.0345, 0.054, 0.041), rot=(0, 0, 8 * q)), GREY, bone)
        for s, m in (("R", 1), ("L", -1)):
            def torn(P, c=AT[s], m=m):
                a = np.arctan2(m * P[:, 0] - c[0], -(P[:, 1] - c[1])) / (2 * math.pi); return inside(0.096 + 0.017 * tri(a * 9) - P[:, 2], 0.0035)
            b.paint(torn, BROWN, on=[name + "paw" + s, name + "fur" + s] + [f"{name}toe{i}{s}" for i in range(3)])
            b.paint(lambda P, t=torn: 1 - t(P), GREY, on=[name + "fur" + s])


def shade(b):
    """The forelegs lie in the mane's shadow, or curtain and leg run into one."""
    b.paint(lambda P: 0.85 * smoothstep(0.24, 0.34, P[:, 2]), BROWNDK, on=["fore"])


def shackles(b):
    PRO = [(0.7, -0.5), (0.93, -0.5), (1.0, -0.4), (1.03, 0.0), (1.0, 0.4), (0.93, 0.5), (0.7, 0.5)]
    for bone, AT, tilt in (("leg{s}", FORE, 0.0), ("hind{s}", HIND, 0.16)):
        def make(s):
            a = np.linspace(0, 2 * math.pi, 40, endpoint=False); c = np.array([*AT[s], 0.215]); return ex.solid(np.array([[c + (math.cos(t) * 0.1 * q, math.sin(t) * 0.1 * q, h * 0.07 + tilt * math.sin(t) * 0.1 * q) for t in a] for q, h in PRO]))
        n = len(make("R")[0]); Z = np.array([p[2] for p in make("R")[0]])
        b.each("shackle", lambda s: outward(make(s)), IRON, bone, fuse=False, surface="shell")


def add_mane(b):
    """The curtains and the bib. Everything hangs from the head and lies on the shoulders."""
    b.add("neck", tube([(0, -0.3, 0.92), (0, -0.265, 0.78), (0, -0.205, 0.62), (0, -0.16, 0.5)], [0.135, 0.155, 0.185, 0.17], seg=24), BROWN, "head")
    lock(b, "curtain", [(0.085, -0.375, 0.84), (0.125, -0.365, 0.7), (0.165, -0.325, 0.55), (0.178, -0.3, 0.44), (0.18, -0.29, 0.36)], [0.055, 0.08, 0.098, 0.072, 0.01], (0.8, -0.6, 0), BROWN, "body", f=0.75, mirror=True)
    lock(b, "drape", [(0.12, -0.26, 0.8), (0.155, -0.22, 0.66), (0.195, -0.19, 0.52), (0.21, -0.18, 0.4)], [0.08, 0.105, 0.1, 0.012], (1, -0.2, 0), BROWN, "body", f=0.7, mirror=True)
    for i, (p, m, q, r) in enumerate((((0.16, -0.34, 0.5), (0.158, -0.345, 0.42), (0.145, -0.345, 0.345), 0.036), ((0.185, -0.28, 0.5), (0.198, -0.27, 0.41), (0.2, -0.265, 0.335), 0.04), ((0.2, -0.2, 0.5), (0.215, -0.215, 0.42), (0.218, -0.225, 0.35), 0.038), ((0.2, -0.13, 0.53), (0.21, -0.11, 0.45), (0.205, -0.095, 0.385), 0.038))):
        lock(b, f"hem{i}", [p, m, q], [r, r * 0.8, 0.002], (0.9, -0.45, 0), BROWN, "body", f=0.7, mirror=True, seg=12)
    for i, (x, y, z, d, L, r) in enumerate(((0.0, -0.3, 1.01, (0, 1, 0.12), 0.2, 0.05), (0.05, -0.25, 0.97, (0.15, 1, -0.05), 0.19, 0.05), (0.0, -0.2, 0.93, (0, 1, 0.0), 0.17, 0.055), (0.08, -0.2, 0.89, (0.3, 1, -0.22), 0.19, 0.052), (0.02, -0.16, 0.84, (0.0, 1, -0.2), 0.18, 0.058), (0.1, -0.16, 0.8, (0.35, 1, -0.4), 0.19, 0.054), (0.05, -0.13, 0.74, (0.12, 1, -0.45), 0.18, 0.056), (0.13, -0.12, 0.69, (0.35, 1, -0.75), 0.18, 0.052))):
        p = np.array([x, y, z]); d = unit(*d); lock(b, f"spike{i}", [p - d * 0.05, p + d * L * 0.45, p + d * L + (0, 0, 0.012)], [r, r * 0.72, 0.002], (0.0, 0.2, 1), BROWN, "head", f=0.6, mirror=x > 0, seg=12)
    b.add("bib", tube([(0, -0.415, 0.8), (0, -0.425, 0.7), (0, -0.4, 0.57), (0, -0.365, 0.48)], [0.045, 0.062, 0.082, 0.07], seg=20), CREAM, "body")


def add_plates(b):
    for i, (x, z, r) in enumerate(((-0.06, 0.315, 0.05), (0.06, 0.32, 0.05), (0.0, 0.285, 0.054))):
        lock(b, f"plate{i}", [(x * 0.6, -0.4, 0.52), (x, -0.418, 0.42), (x * 1.1, -0.4, z)], [r * 0.8, r, 0.003], (x * 2, -1, 0), GREY, "body", f=0.45, fuse=False, seg=14, surface="shell")
    for i, (x, z, r) in enumerate(((-0.075, 0.44, 0.036), (0.075, 0.445, 0.036), (-0.025, 0.415, 0.036), (0.028, 0.405, 0.037))):
        lock(b, f"fringe{i}", [(x * 0.7, -0.43, 0.62), (x * 0.95, -0.462, 0.53), (x, -0.446, z)], [r * 0.8, r, 0.002], (x * 2, -1, 0), CREAM, "body", f=0.5, fuse=False, seg=14, surface="fur")


H = np.array([0, -0.345, 0.9])


def add_head(b):
    b.look((0, -0.26, 0.8), yaw=-8, size=1.08)
    b.add("skull", ell(H, (0.112, 0.118, 0.12)), BROWN, "head")
    b.add("chin", tube([(0, -0.4, 0.84), (0, -0.45, 0.815)], [0.062, 0.052]), CREAM, "head")
    b.add("jaw", ell((0, -0.425, 0.775), (0.047, 0.05, 0.036)), CREAM, "head")


def add_armour(b):
    # the red mask: a plate about the eye, flung out in three points
    N = (0.8, -0.6, 0.0)
    b.add("cheek", ell((0.07, -0.42, 0.895), (0.045, 0.04, 0.05)), RED, "head", mirror=True)
    for nm, P, R in (("back", [(0.07, -0.425, 0.895), (0.13, -0.35, 0.893), (0.19, -0.235, 0.902)], [0.043, 0.036, 0.002]), ("high", [(0.08, -0.41, 0.92), (0.13, -0.34, 0.945), (0.165, -0.265, 0.995)], [0.036, 0.03, 0.002]), ("low", [(0.078, -0.42, 0.88), (0.122, -0.425, 0.79), (0.158, -0.44, 0.67)], [0.045, 0.04, 0.002])):
        lock(b, nm, P, R, N, RED, "head", f=0.42, mirror=True, seg=14)
    b.paint(lambda P: 0.8 * smoothstep(0.012, 0.0, np.abs(P[:, 2] - 0.893 - 0.02 * (P[:, 1] + 0.42))) * (P[:, 1] > -0.4), REDDK)
    b.build(voxel=0.0076, smooth=1, name="mask", band=0.004, surface="shell")
    # the brow: three flames of gold from one root on the bridge
    b.add("root", ell((0, -0.462, 0.945), (0.04, 0.03, 0.038)), GOLD, "head")
    lock(b, "wing", [(0.0, -0.478, 0.932), (0.055, -0.455, 0.963), (0.115, -0.395, 0.978), (0.165, -0.32, 1.035)], [0.026, 0.034, 0.03, 0.002], (0.5, -0.8, 0.2), GOLD, "head", f=0.65, mirror=True, seg=14)
    lock(b, "flame", [(0, -0.46, 0.95), (0, -0.44, 1.0), (0, -0.4, 1.035), (0, -0.375, 1.095)], [0.042, 0.047, 0.032, 0.002], (0, -1, 0.4), GOLD, "head", f=0.7, seg=14)
    b.paint(lambda P: 0.8 * smoothstep(0.955, 0.93, P[:, 2]), GOLDDK)
    b.build(voxel=0.007, smooth=2, name="brow", surface="shell")
    # the moustache: an anchor from the nose down past the chin
    b.add("nose", ell((0, -0.485, 0.898), (0.036, 0.03, 0.032)), GREY, "head")
    lock(b, "arm", [(0.008, -0.49, 0.898), (0.052, -0.478, 0.876), (0.076, -0.458, 0.82), (0.066, -0.452, 0.735)], [0.026, 0.03, 0.027, 0.002], (0.5, -0.85, 0), GREY, "head", f=0.6, mirror=True, seg=14)
    b.build(voxel=0.006, smooth=2, name="moustache", surface="shell")


def add_smoke(b):
    B = [((0, 0.0, 0.58), 0.1), ((0.0, -0.01, 0.7), 0.092), ((0, 0.0, 0.8), 0.105), ((0.03, 0.07, 0.66), 0.07), ((0.0, 0.1, 0.555), 0.075)]
    B += [((0.075, 0.02, 0.75), 0.06), ((-0.075, 0.04, 0.7), 0.064), ((0.05, -0.03, 0.87), 0.062), ((0.07, 0.08, 0.57), 0.055), ((-0.06, 0.03, 0.83), 0.055)]
    for i, (c, r) in enumerate(B):
        b.add(f"puff{i}", ell(c, (r, r, r)), SMOKE, "body")
    T = [((0.02, 0.27, 0.47), 0.075), ((0.055, 0.345, 0.4), 0.078), ((0.09, 0.4, 0.31), 0.074), ((0.135, 0.445, 0.29), 0.05)]
    T += [((0.1, 0.315, 0.46), 0.054), ((-0.03, 0.34, 0.39), 0.058), ((0.15, 0.385, 0.37), 0.05), ((0.05, 0.42, 0.25), 0.05), ((0.16, 0.42, 0.24), 0.042)]
    for i, (c, r) in enumerate(T):
        b.add(f"tail{i}", ell(c, (r, r, r)), SMOKE, "tail")
    lock(b, "wisp", [(0.13, 0.44, 0.29), (0.165, 0.49, 0.345), (0.19, 0.525, 0.41), (0.225, 0.56, 0.42), (0.26, 0.6, 0.465)], [0.045, 0.034, 0.05, 0.024, 0.002], (0.8, -0.6, 0), SMOKE, "tail", f=0.9)
    b.paint(lambda P: 0.8 * smoothstep(0.42, 0.28, P[:, 2]) * (P[:, 1] > 0.2) + 0.7 * smoothstep(0.68, 0.56, P[:, 2]) * (P[:, 1] < 0.2), SMOKEDK)
    b.k.weigh = shared(lambda P: 1 - smoothstep(0.22, 0.4, P[:, 1]), "tail", "body", 0.8)
    crumbs(b.k.build(voxel=0.01, smooth=3, name="smoke", wband=0.05))


def add_shards(b):
    """Splinters of stone, a ridge down each: five at either side, the near ones toward both cameras."""
    for i, (p, q, w) in enumerate((((0.05, 0.03, 0.5), (0.27, 0.32, 0.86), 0.062), ((0.05, -0.02, 0.52), (0.13, 0.12, 0.85), 0.05), ((0.07, 0.06, 0.49), (0.34, 0.32, 0.67), 0.056), ((0.07, 0.1, 0.47), (0.31, 0.38, 0.55), 0.05), ((0.08, 0.0, 0.51), (0.2, 0.05, 0.7), 0.042))):
        p, q = np.array(p), np.array(q); d = q - p; n = unit(*np.cross(np.cross(d, (0.6, -0.8, 0.1)), d)); a = unit(*np.cross(d, n)); V = []; F = []
        for t, r in ((0.0, 0.75), (0.32, 1.0), (1.0, 0.03)):
            c = p + d * t; V += [c + a * w * r, c + n * w * r * 0.34, c - a * w * r, c - n * w * r * 0.34]
        F = [[3, 2, 1, 0], [8, 9, 10, 11]] + [[4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j] for k in range(2) for j in range(4)]
        # hard faces: each has corners of its own, the lower ones darker
        W, G, C = [], [], []
        V, F = outward((np.array(V), F))
        for f in F:
            G.append(list(range(len(W), len(W) + len(f)))); W += [V[j] for j in f]; m = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); C += [srgb(GREY if m[2] > 0 else GREYDK)] * len(f)
        b.add(f"shard{i}", (np.array(W), G), None, "body", tint=np.array(C), fuse=False, mirror=True, surface="shell")


EYE = [(-1.1, -0.65), (-0.45, 0.15), (0.3, 0.55), (1.15, 0.85), (1.1, 0.0), (0.65, -0.7), (0.0, -0.95), (-0.65, -0.95)]


def add_eyes(b, tree):
    ex.eyes_of(b, tree, (0.06, -0.46, 0.925), unit(0.6, -0.8, 0.02), (0.0315, 0.0225), EYE, [(None, "#F4F3EE", None), (so.oval(0.46, 0.8, (-0.12, -0.12)), ORANGE, None), (so.oval(0.2, 0.42, (-0.14, -0.12)), INK, None), (so.oval(0.13, 0.17, (-0.32, 0.14)), "#FFFFFF", None)],
               INK, brow=(-0.06, 0.62), rim=1.14, line=0.32, fine=0.022, base=0.004)


def entei(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); shade(b); shackles(b); add_mane(b); add_plates(b); add_head(b); b.ahead()
    b.build(voxel=0.0111, smooth=3, band=0.004, wband=0.07)
    b.again(); add_armour(b); b.ahead(); add_smoke(b); add_shards(b); b.build(name="shards")
    b.again(); V, F = ell((0, -0.385, 0.912), (0.127, 0.104, 0.115)); add_eyes(b, lx.g.BVHTree.FromPolygons(V.tolist(), F)); b.ahead()      # laid on one smooth curve just before the mask
    k.export(out)


if __name__ == "__main__":
    entei(*args())
