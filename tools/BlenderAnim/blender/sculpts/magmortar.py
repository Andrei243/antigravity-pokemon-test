# Magmortar (No. 467) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/magmortar.py -- <the export's Magmortar.glb> <out.glb>
# From its two pictures: an egg of fire as wide as it is high. A red hood low between two balls of shoulders that burn, a
# yellow streak and a yellow knot of flame on it, hard eyes in a dark band over a heavy pink mouth, a broad grey collar;
# red and yellow running into one another round the body; pink balls for thighs on short dark legs, red feet; the left arm
# a cannon, its yellow petals open round a black bore, the right one hanging shut; a pink spike and a burning tail behind.
# Fields of colour are the picture's outlines, laid on the body along the front camera's line (seen).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, lathe, axes, inside, smoothstep, unit, srgb, spline, outward, args, sibling

el = sibling("electivire"); g = el.g; ramp = el.ramp; eyes5 = el.eyes5; claw = el.claw; ease = el.ease; poly = el.poly
Flame = sibling("ponyta").Flame

RED, REDDK, YELLOW, YELLOWDK, YELLOWLT = "#D43C2A", "#A32A20", "#E0B02A", "#B4861C", "#EBC64A"
PINK, PINKDK, GREY, GREYDK, INK = "#E09AA8", "#B96F80", "#4A4B50", "#303136", "#18131A"
Q = 0.00197
R_, A_ = np.array([0.853, 0.522, 0]), np.array([-0.522, 0.853, 0])


def seen(O, edge=0.003, near=None):
    """A field of colour whose outline is the picture's, right through the body, so that its back wears it turned over."""
    m = poly(O, lambda X, Y: ((X - 210) * Q, (503 - Y) * Q), edge)
    return lambda P: m(np.stack([P[:, 1], P @ R_, P[:, 2]], 1)) * (1 if near is None else (P @ A_ < near))


BANDS = ([(150, 226), (158, 262), (180, 263), (191, 267), (172, 271), (157, 264), (155, 283), (141, 290), (132, 309), (136, 288), (126, 300), (112, 324), (100, 310), (110, 270), (130, 236)],
         [(243, 225), (247, 250), (245, 280), (231, 302), (215, 297), (201, 299), (200, 307), (208, 319), (205, 335), (190, 343), (160, 344), (147, 352), (146, 361), (157, 373), (157, 388), (150, 393), (143, 392), (162, 406), (186, 411), (189, 399), (180, 385), (180, 371), (191, 366), (210, 374), (222, 381), (229, 371), (226, 355), (240, 325), (265, 308), (300, 304), (310, 285), (300, 250), (285, 225)])
HC = np.array([0, -0.12, 0.634])


def add_body(b):
    A = lambda n, s, c=RED, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("egg", ell((0, 0.0, 0.35), (0.193, 0.178, 0.178)))
    A("chest", ell((0, 0.004, 0.46), (0.16, 0.142, 0.12)))
    A("neck", tube([(0, -0.02, 0.5), (0, -0.09, 0.6)], [0.09, 0.062]), GREY, "head")
    for O in BANDS:
        b.paint(seen(O), YELLOW, on=["egg", "chest"])
    b.paint(lambda P: 0.45 * inside(P[:, 2] - 0.215, 0.05), REDDK, on=["egg"])
    # the collar: a thick roll of grey, low in front
    t = np.linspace(0, 2 * math.pi, 49); L = [(0.1 * math.sin(q), -0.055 - 0.092 * math.cos(q), 0.548 - 0.018 * math.cos(q)) for q in t]
    A("collar", outward(tube(L, [0.036] * 49, seg=14, per=1)), GREY, "body", fuse=False, surface="leather")
    for s, tag, y in ((1, "R", -0.012), (-1, "L", -0.05)):
        A("thigh" + tag, ell((0.158 * s, y - 0.028, 0.262), (0.096, 0.1, 0.103), sub=4), PINK, "leg" + tag, fuse=False, surface="skin")
        A("shin" + tag, tube([(0.168 * s, y - 0.018, 0.19), (0.182 * s, y - 0.01, 0.12), (0.188 * s, y - 0.012, 0.075)], [0.038, 0.036, 0.04], seg=18), GREY, "leg" + tag, fuse=False, surface="leather")
        A("foot" + tag, ell((0.194 * s, y - 0.042, 0.043), (0.063, 0.08, 0.048)), RED, "leg" + tag)
        for i, q in enumerate((-0.028, 0.032)):
            A(f"toe{tag}{i}", ell((0.196 * s + q, y - 0.092, 0.032), (0.032, 0.04, 0.032)), RED, "leg" + tag); claw(b, f"toeclaw{tag}{i}", "leg" + tag, (0.196 * s + q * 1.05, y - 0.113, 0.036), (q * 6 + 0.12 * s, -1, -0.02), 0.08, 0.02, droop=0.34)
        A("ball" + tag, ell((0.172 * s, -0.002, 0.592), (0.094, 0.094, 0.094), sub=4), RED, "body", fuse=False, surface="skin")
    d = unit(0.6, 0.74, 0.42); p = np.array([0.045, 0.12, 0.42]); W, F = outward(tube([p - d * 0.03, p + d * 0.08, p + d * 0.185], [0.05, 0.034, 0.002], seg=16, per=5)); A("spike", (W, F), None, tint=ramp((W - p) @ d / 0.185, [(0, PINKDK), (0.6, PINK), (1, PINK)]), fuse=False, surface="skin")
    A("tail", tube([(0, 0.1, 0.27), (0.05, 0.185, 0.25), (0.12, 0.235, 0.262)], [0.075, 0.06, 0.045], seg=18), RED, "tail")


def add_head(b):
    A = lambda n, s, c=PINK, **kw: b.add(n, s, c, "head", **kw)
    A("face", ell(HC + (0, -0.008, -0.03), (0.082, 0.084, 0.064)))
    A("lipup", tube([HC + (-0.066, -0.052, -0.046), HC + (-0.036, -0.096, -0.047), HC + (0, -0.108, -0.043), HC + (0.036, -0.096, -0.047), HC + (0.066, -0.052, -0.046)], [0.014, 0.021, 0.022, 0.021, 0.014]))
    A("liplow", tube([HC + (-0.062, -0.05, -0.066), HC + (-0.034, -0.088, -0.076), HC + (0, -0.099, -0.076), HC + (0.034, -0.088, -0.076), HC + (0.062, -0.05, -0.066)], [0.013, 0.019, 0.021, 0.019, 0.013]))
    b.paint(lambda P: inside(np.abs(P[:, 2] - HC[2] + 0.006) - 0.02, 0.003) * (P[:, 1] < HC[1]), GREYDK, on=["face", "lipup"])
    # the hood: a shell of red over brow and crown, its rim low over the eyes; a point of it stands behind
    W, F = ell((0, 0, 0), (1, 1, 1), sub=5); a = np.arctan2(W[:, 0], -W[:, 1]); rim = np.interp(np.abs(a), [0, 0.35, 0.9, 1.5, math.pi], [-0.18, -0.1, 0.0, -0.5, -0.75]); z = np.where(W[:, 2] < rim, rim + (W[:, 2] - rim) * 0.12, W[:, 2]); k = np.where(W[:, 2] < rim, 0.93, 1.0)
    P = np.stack([W[:, 0] * 0.1 * k, W[:, 1] * 0.103 * k, z * 0.092], 1) + HC + (0, 0.0, 0.016)
    C = np.tile(srgb(RED), (len(P), 1)); m = seen([(176, 112), (208, 118), (201, 146), (184, 170), (166, 194), (154, 180), (147, 162), (152, 142)], 0.0035)(P)[:, None]; m = m * (P @ A_ < HC @ A_ + 0.02)[:, None]
    A("hood", outward((P, F)), None, tint=C * (1 - m) + srgb(YELLOW) * m, fuse=False, surface="skin")
    for s in (1, -1):
        A(f"hoodpoint{s}", tube([HC + (0.075 * s, 0.045, 0.02), HC + (0.1 * s, 0.062, 0.075), HC + (0.107 * s, 0.07, 0.125)], [0.036, 0.021, 0.002], seg=12), RED, fuse=False, surface="skin")


def add_mouth(b):
    tree = b.skin(0.007, 3); L = []
    for x, z in ((-0.062, -0.055), (-0.036, -0.0605), (0.0, -0.0585), (0.036, -0.0605), (0.062, -0.055)):
        d = unit(x * 9, -1, 0); h = tree.ray_cast(Vector(HC + (0, -0.03, z) + d * 0.3), Vector(-d)); L.append(np.array(h[0]) + d * 0.0012)
    b.add("mouth", outward(tube(L, [0.0008, 0.0034, 0.0034, 0.0034, 0.0008], seg=6, per=5)), "#6E3240", "head", fuse=False)


def petal(b, name, bone, o, d, x, y, a, L0, L1, r0, r1, wide, thick=0.013):
    """One plate of the cannon's mouth: it lies along the barrel, then opens; amber without, paler within."""
    def at(u, v):
        w = a + (2 * u - 1) * wide * (1 - 0.18 * v ** 2); r = r0 + (r1 - r0) * v ** 1.6; l = L0 + (L1 - L0) * v - 0.012 * (2 * u - 1) ** 2 * v
        return o + d * l[..., None] + x * (np.cos(w) * r)[..., None] + y * (np.sin(w) * r)[..., None]
    V, F = sheet(at, 11, 10, thick); q = V - o; q = np.linalg.norm(q - np.outer(q @ d, d), axis=1); n = 110; inner = (q[:n].mean() < q[n:].mean()); v = np.tile(np.tile(np.linspace(0, 1, 10), 11), 2)
    C = np.concatenate([ramp(v[:n], [(0, YELLOWLT), (1, YELLOWLT)] if inner else [(0, YELLOW), (1, YELLOW)]), ramp(v[:n], [(0, YELLOW), (1, YELLOW)] if inner else [(0, YELLOWLT), (1, YELLOWLT)])]); b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="shell")


def add_arms(b):
    A = lambda n, s, bone, c, **kw: b.add(n, s, c, bone, fuse=False, **kw)
    # the left one: levelled, its petals open round the bore
    o, d = np.array([0.205, -0.03, 0.592]), unit(0.93, -0.36, -0.01); x, y = axes(d)[:2]; bone = "armR"
    A("stub", outward(tube([o, o + d * 0.075], [0.056, 0.056], seg=20, per=4)), bone, YELLOW, surface="skin")
    A("cuff", lathe(o, d, [(0, 0.04), (0.06, 0.04), (0.067, 0.05), (0.069, 0.092), (0.062, 0.104), (0, 0.104)], seg=32), bone, GREY, surface="leather")
    A("barrel", lathe(o, d, [(0, 0.09), (0.056, 0.09), (0.06, 0.12), (0.07, 0.2), (0.069, 0.215), (0, 0.215)], seg=32), bone, YELLOW, surface="shell")
    A("bore", lathe(o, d, [(0, 0.2), (0.061, 0.2), (0.063, 0.223), (0.058, 0.226), (0.0, 0.219)], seg=32), bone, "#1D1917", surface="shell")
    for i in range(5):
        petal(b, f"petal{i}", bone, o, d, x, y, 2 * math.pi * (i + 0.25) / 5, 0.17, 0.29, 0.071, 0.112, 0.5)
    # the right one: hanging, shut to a blunt end with the points of its claws
    o, d = np.array([-0.205, -0.018, 0.53]), unit(-0.4, -0.2, -0.9); x, y = axes(d)[:2]; bone = "armL"
    A("stubL", outward(tube([o - d * 0.02, o + d * 0.06], [0.048, 0.044], seg=18, per=4)), bone, YELLOW, surface="skin")
    A("cuffL", lathe(o, d, [(0, 0.02), (0.05, 0.02), (0.056, 0.03), (0.057, 0.072), (0.052, 0.082), (0, 0.082)], seg=30), bone, GREY, surface="leather")
    A("barrelL", lathe(o, d, [(0, 0.07), (0.045, 0.07), (0.05, 0.11), (0.062, 0.18), (0.066, 0.235), (0.058, 0.252), (0, 0.252)], seg=30), bone, YELLOW, surface="shell")
    for i in range(5):
        a = 2 * math.pi * (i + 0.25) / 5; petal(b, f"petalL{i}", bone, o, d, x, y, a, 0.1, 0.272, 0.052, 0.071, 0.5, thick=0.011)
        q = x * math.cos(a) + y * math.sin(a); claw(b, f"clawL{i}", bone, o + d * 0.252 + q * 0.05, d + q * 0.1, 0.05, 0.0125, droop=0.0)


def add_fires(b):
    """Meshes of their own: the shoulders' flames, the knot on the hood, the tail's."""
    f = Flame(b, "shoulderfire", (0.45, -0.88, 0.1), 0.62)
    for s in (1, -1):
        B = np.array([0.185 * s, 0.0, 0.64]); u = lambda a, z, o=0.0, s=s, B=B: B + np.array([0.94 * s, 0.3 if s > 0 else -0.1, 0]) * a + np.array([0, o, z])
        f.lick([u(0, 0), u(0.022, 0.06), u(0.062, 0.105), u(0.088, 0.15), u(0.082, 0.19), u(0.058, 0.232)], [0.07, 0.066, 0.056, 0.038, 0.022, 0.0015], "body", (1.05, 0.42))
        f.lick([u(-0.015, 0.03), u(-0.02, 0.085), u(-0.034, 0.112), u(-0.075, 0.13)], [0.055, 0.038, 0.021, 0.0015], "body", (1.0, 0.6))
        f.lick([u(0.05, 0.06), u(0.1, 0.08), u(0.125, 0.115), u(0.118, 0.155)], [0.045, 0.031, 0.018, 0.0015], "body", (0.95, 0.5))
        f.lick([u(0.03, 0.09), u(0.03, 0.135), u(0.042, 0.162), u(0.028, 0.195)], [0.04, 0.026, 0.0155, 0.0015], "body", (0.85, 0.45))
    f.build(voxel=0.0085)
    f = Flame(b, "knot", (0.5, -0.86, 0.1), 0.8); B = HC + np.array([-0.004, -0.012, 0.094]); u = lambda a, z: B + R_ * a + np.array([0, 0, z])
    f.lick([u(0.0, -0.012), u(0.006, 0.02), u(0.004, 0.042), u(0.006, 0.07), u(0.006, 0.092), u(-0.012, 0.112), u(-0.042, 0.122)], [0.034, 0.046, 0.042, 0.023, 0.02, 0.0125, 0.0015], "head", (0.1, -0.1))
    f.lick([u(0.012, 0.012), u(0.042, 0.03), u(0.052, 0.052), u(0.034, 0.07)], [0.034, 0.024, 0.014, 0.0015], "head", (0.7, 0.55))
    f.build(voxel=0.007)
    f = Flame(b, "tailfire", (0.45, -0.88, 0.1), 0.6); B = np.array([0.115, 0.232, 0.262]); u = lambda a, z: B + R_ * a + np.array([0, 0, z])
    f.lick([u(-0.02, 0), u(0.05, -0.012), u(0.11, 0.03), u(0.13, 0.095), u(0.17, 0.142), u(0.226, 0.156)], [0.05, 0.066, 0.064, 0.046, 0.027, 0.0015], "tail", (1.05, 0.5))
    f.lick([u(0.07, -0.02), u(0.125, -0.012), u(0.162, 0.016), u(0.176, 0.055)], [0.048, 0.035, 0.02, 0.0015], "tail", (1.0, 0.6))
    f.lick([u(0.09, 0.05), u(0.08, 0.1), u(0.098, 0.14), u(0.09, 0.18)], [0.042, 0.031, 0.0175, 0.0015], "tail", (0.9, 0.5))
    f.build(voxel=0.0085)


EYE = [tuple(p[:2]) for p in spline(np.array([(-1.0, -0.42, 0), (-0.4, -0.02, 0), (0.3, 0.45, 0), (0.95, 0.95, 0), (1.0, 0.3, 0), (0.75, -0.45, 0), (0.15, -0.85, 0), (-0.55, -0.8, 0)], float), per=4, closed=True)]


def look(u, v):
    c = np.tile(srgb("#E9EAEE"), (len(u), 1)); c[np.hypot((u + 0.05) / 0.2, (v + 0.2) / 0.44) < 1] = srgb("#17131A"); c[v > 0.16 + 0.62 * u] = srgb("#17131A")
    return c


def magmortar(src, out):
    k = Kit(src, coat="skin"); b = g.Bird(k)
    add_body(b); add_head(b); add_mouth(b); add_arms(b)
    ob = b.build(voxel=0.0076, smooth=4, band=0.005, wband=0.03); ease(ob, {"arm": 0.7})
    p, n = HC + (0.042, -0.083, -0.003), unit(0.42, -1, 0.0)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.031, 0.0235), EYE, look, GREYDK, "#E6E7EC", rim=INK, rimwide=1.13, cut=(0.12, 0.6), shut=0.9, lw=0.22)
    add_fires(b)
    k.export(out)


if __name__ == "__main__":
    magmortar(*args())
