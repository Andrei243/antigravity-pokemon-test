# Xatu (No. 178) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/xatu.py -- <the export's Xatu.glb> <out.glb>
# From its two pictures: a still green bird wrapped in its own wings. A round head with a hooked beak and long dark-lined eyes,
# a black collar cut in points, folded white wings that close before it like a pleated cloak with a red and a black hem, a
# green breast with two red eyes painted on it, a red and yellow bar on each shoulder, a green back striped yellow, two long
# red plumes that hang from the nape, and red feet with white toes.
# xatu(src, out, bars=3): the female has one stripe fewer on the back (xatuf.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, inside, smoothstep, unit, outward, srgb, args, sibling

C = sibling("clefairy"); D = sibling("rhydon"); g = D.g
GREEN, GREENLT, GREENDK, WHITE, SHADE = "#6CBB2E", "#8AD044", "#4C921F", "#E8EBF0", "#B9C0CE"
RED, REDDK, BLACK, YELLOW, BEAK, BEAKDK, INK = "#DB3F5C", "#A92A45", "#23242C", "#F2BE2C", "#F2B327", "#C98A18", "#17181D"
DEEP = 0.86
ROWS = [(0.105, 0.0), (0.108, 0.13), (0.125, 0.187), (0.2, 0.192), (0.3, 0.181), (0.4, 0.16), (0.48, 0.133), (0.55, 0.102), (0.6, 0.083), (0.64, 0.0)]
H, R = np.array([0, -0.01, 0.725]), 0.128


def round_(P):
    """A point's way round the body, 0 straight ahead, in radians, right (+X) above nought."""
    return np.arctan2(P[:, 0], -P[:, 1] / DEEP)


def xatu(src, out, bars=3):
    k = Kit(src, coat="skin"); b = g.Bird(k)
    b.add("body", C.pear(ROWS, deep=DEEP), WHITE, "body"); b.add("head", ell(H, (R, R * 0.98, R), sub=6), GREEN, "head")
    for s, t in ((1, "R"), (-1, "L")):
        b.add("leg" + t, tube([(0.062 * s, -0.01, 0.13), (0.07 * s, -0.018, 0.06), (0.078 * s, -0.045, 0.026)], [0.03, 0.026, 0.026], seg=18), RED, "leg" + t)
        for i, a in enumerate((-0.35, 0.3)):
            d = unit(math.sin(a + 0.35 * s), -math.cos(a + 0.35 * s), -0.06); p = np.array([0.08 * s, -0.05, 0.026]); V, F = outward(tube([p, p + d * 0.05, p + d * 0.098], [0.026, 0.0235, 0.005], seg=18, per=8)); h = (V - p) @ d / 0.098; b.add(f"toe{t}{i}", (V, F), None, "leg" + t, tint=np.where((h > 0.55)[:, None], srgb("#F1F1F3")[None], srgb(RED)[None]), fuse=False, surface="skin")
    # the back is green to the flanks, the wings white before it; the stripes, the hems, the pleats
    W = lambda P: np.interp(P[:, 2], [0.1, 0.3, 0.45, 0.6], [1.95, 1.85, 1.7, 1.5]); green = lambda P: inside(W(P) - np.abs(round_(P)), 0.03)
    b.paint(lambda P: 0.5 * smoothstep(0.3, 0.1, P[:, 2]) + 0.35 * smoothstep(0.9, 1.6, np.abs(round_(P))), SHADE, on=["body"]); b.paint(green, GREEN, on=["body"]); b.paint(lambda P: 0.5 * green(P) * smoothstep(0.35, 0.1, P[:, 2]), GREENDK, on=["body"])
    for i in range(bars):
        z = 0.15 + 0.052 * i; b.paint(lambda P, z=z: green(P) * inside(np.abs(P[:, 2] - z) - 0.0125, 0.003), YELLOW, on=["body"])
    front = lambda P: 1 - green(P)
    b.paint(lambda P: front(P) * inside(P[:, 2] - 0.197, 0.003) * inside(0.152 - P[:, 2], 0.003), RED, on=["body"]); b.paint(lambda P: front(P) * inside(P[:, 2] - 0.152, 0.003), BLACK, on=["body"])
    for a, z in ((0.0, 0.42), (0.42, 0.3), (-0.42, 0.3), (0.85, 0.27), (-0.85, 0.27), (1.28, 0.25), (-1.28, 0.25)):
        b.paint(lambda P, a=a, z=z: 0.75 * front(P) * inside(np.abs(round_(P) - a) - 0.017 * smoothstep(z + 0.01, z - 0.1, P[:, 2]), 0.008) * inside(P[:, 2] - z, 0.01), "#7F8798", on=["body"])
    # the green breast between the wings, a point below, and the shoulder bars
    def breast(P):
        a = np.abs(round_(P)); return inside(a - np.interp(P[:, 2], [0.4, 0.44, 0.5, 0.56], [0.0, 0.42, 0.78, 0.95]), 0.035) * inside(0.4 - P[:, 2], 0.004)
    b.paint(breast, GREEN, on=["body"])
    for s in (1, -1):
        for w, l, c in ((0.036, 0.075, RED), (0.0165, 0.054, YELLOW)):
            def bar(P, w=w, l=l, s=s):
                u, v = (round_(P) * s - 1.12) * 0.15, P[:, 2] - 0.43; q = 0.62; x, y = u * math.cos(q) + v * math.sin(q), -u * math.sin(q) + v * math.cos(q); return inside(np.abs(x) - w * 0.8, 0.003) * inside(np.abs(y) - l, 0.003)
            b.paint(bar, c, on=["body"])
    # the collar: black, its lower edge cut in points
    def collar(P):
        a = round_(P) / (2 * math.pi) * 10; t = np.abs((a % 1.0) - 0.5) * 2; return inside(0.532 + 0.042 * t - P[:, 2], 0.003)
    b.paint(collar, BLACK, on=["body"]); b.paint(lambda P: inside(P[:, 2] - 0.622, 0.004), BLACK, on=["head"])
    b.paint(lambda P: 0.6 * np.exp(-((P[:, 2] - 0.8) / 0.045) ** 2 - ((P[:, 0] + 0.03) / 0.07) ** 2), GREENLT, on=["head"]); b.paint(lambda P: 0.45 * smoothstep(0.71, 0.62, P[:, 2]), GREENDK, on=["head"])
    # the beak, its line, and the two plumes from the nape
    L = [H + (0, -0.095, 0.004), H + (0, -0.155, 0.012), H + (0, -0.205, 0.002), H + (0, -0.232, -0.036)]; V, F = outward(tube(L, [0.052, 0.045, 0.032, 0.003], seg=26, per=10)); V[:, 0] *= 0.86
    b.add("beak", (V, F), None, "head", tint=D.ramp(np.clip((V[:, 2] - H[2] + 0.05) / 0.1, 0, 1), [(0, BEAKDK), (0.45, BEAK), (1, "#F9CC55")]), fuse=False, surface="shell")
    for s in (1, -1):
        P = np.array([(0.03 * s, 0.1, 0.71), (0.085 * s, 0.155, 0.58), (0.15 * s, 0.185, 0.43), (0.205 * s, 0.2, 0.27)]) + (0, 0, 0.02 * (s < 0)); O = [(-0.018, 0.0), (0.018, 0.0), (0.036, 1.0), (-0.036, 1.0)]
        n = 26; S = C.spline([tuple(p) for p in P], per=9); m = len(S); d = np.gradient(S, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; w = np.array([unit(*np.cross(q, (0.35 * s, 1.0, 0.1))) for q in d]); f = np.cross(w, d); t = np.linspace(0, 1, m)[:, None]; hw, th = 0.017 + 0.021 * t, 0.0085
        V = np.concatenate([S - w * hw - f * th, S + w * hw - f * th, S + w * hw + f * th, S - w * hw + f * th]); F = [[i + a * m, i + 1 + a * m, i + 1 + ((a + 1) % 4) * m, i + ((a + 1) % 4) * m] for i in range(m - 1) for a in range(4)] + [[0, m, 2 * m, 3 * m], [4 * m - 1, 3 * m - 1, 2 * m - 1, m - 1]]
        b.add(f"plume{s}", outward((V, F)), None, "head", tint=D.ramp(np.tile(t[:, 0], 4), [(0, REDDK), (0.3, RED), (1, "#E65874")]), fuse=False, surface="skin")
    # the two painted eyes of the breast
    tree = b.skin(0.0068, 4); ray = lambda o, d: np.array(tree.ray_cast(Vector(o), Vector(unit(*d)))[0])
    for s in (1, -1):
        a = 0.36; d = unit(math.sin(a) * s, -math.cos(a) * 1.0, 0.18); p = ray(np.array([0, 0, 0.487]) + d * 0.5 * np.array([1, 1, 0]), -d * np.array([1, 1, 0])); O = [(-1, 0), (-0.5, 0.62), (0.1, 0.78), (0.65, 0.5), (1, 0), (0.6, -0.55), (0, -0.75), (-0.6, -0.5)]
        def red(u, v):
            c = np.tile(srgb(RED), (len(u), 1)); c[np.abs(u) / 0.17 + np.abs(v) / 0.75 < 1] = srgb(BLACK); return c
        C.patch(k, tree, p, d, (0.0275, 0.02), [(u * 1.14, v * 1.18) for u, v in O], BLACK, eps=0.003, rings=12, segs=60); C.patch(k, tree, p, d, (0.0275, 0.02), O, red, eps=0.0045, rings=20, segs=72)
    b.build(voxel=0.0068, smooth=4, band=0.004, wband=0.03)
    EYE = [(-1.0, -0.12), (-0.55, 0.42), (0.0, 0.68), (0.5, 0.5), (1.0, -0.05), (0.5, -0.5), (0.0, -0.62), (-0.55, -0.45)]
    def look(u, v):
        c = np.tile(srgb("#F4F5F7"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.42, (v - 0.04) / 0.62); c[q < 1] = srgb(INK); c[np.hypot((u - 0.1) / 0.12, (v - 0.26) / 0.17) < 1] = 1.0; return c
    E = [(ray(H + np.array([0.86 * s, -0.5, 0.16]) * 0.5, (-0.86 * s, 0.5, -0.16)), unit(0.86 * s, -0.5, 0.16)) for s in (1, -1)]
    D.eyes5(b, k.name, E, (0.046, 0.03), EYE, look, GREEN, INK, rim=INK, rimwide=1.13, cut=(0.14, 0.35), shut=1.0, lw=0.2)
    k.export(out)


if __name__ == "__main__":
    xatu(*args())
