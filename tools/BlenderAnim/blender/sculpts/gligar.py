# Gligar (No. 207) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gligar.py -- <the export's Gligar.glb> <out.glb>
# From its two pictures: a grin with claws. The head is wider than the body is and nearly half of its height with the two
# horn-like ears; white half-moon eyes, a fang at each corner of the mouth and a great orange tongue hung to the belly; a
# ball of a body; two pincers each as large as the head, one held up and one let down; blue skin between arm and flank with
# a pink spur at its corner; short jointed legs that end in one hooked claw; a tail of beads with a stinger on its ball.
# Places are read off the 3D picture: at(X, Y) is its pixel, a depth given by hand.
# gligar(src, out, sting=1.0): the stinger's size (the female's is smaller, gligarf.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, boxy, torus, inside, smoothstep, unit, spline, outward, srgb, args, sibling

B = sibling("golbat")
g, ramp, claw, share, over, eyes5, cutout, Wing, ease_root = B.g, B.ramp, B.claw, B.share, B.over, B.eyes5, B.cutout, B.Wing, B.ease_root
Place = sibling("dialga").Place
strokes = sibling("buizel").strokes

PINK, PINKLT, PINKDK, LINE = "#D97BD9", "#EE9CEE", "#AC58A6", "#6A3569"
SKIN, SKINLT, SKINDK = "#6C9FDA", "#8DBDF2", "#4A78B2"
TONGUE, TONGUEDK = "#F49A78", "#D96E52"
FANG = [(0, "#C9C6CC"), (0.3, "#E9E7E9"), (1, "#F2F1F1")]
Q = 0.00188


def at(X, Y, y=0.0):
    return np.array([(X - 265) * Q, y, 0.1 + (497 - Y) * Q])


HC, YAW = np.array([0.0, -0.045, 0.575]), -9


def add_body(b):
    A = lambda n, s, c=PINK, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("ball", ell((0, 0.0, 0.336), (0.134, 0.124, 0.12))); A("breast", ell((0, 0.0, 0.425), (0.082, 0.078, 0.06)))
    A("neck", tube([(0, 0.0, 0.42), (0, -0.01, 0.5)], [0.07, 0.08]), bone="head")
    for s, t in ((1, "R"), (-1, "L")):
        h, k, f = np.array([0.075 * s, -0.01, 0.25]), np.array([0.116 * s, -0.025, 0.208]), np.array([0.132 * s, -0.03, 0.158])
        A("thigh" + t, tube([h, k], [0.036, 0.024]), bone="leg" + t); A("foot" + t, ell(f, (0.052, 0.056, 0.047)), bone="leg" + t)
        d = unit(*(f - k)); A("knee" + t, outward(torus(k + d * 0.002, d + np.array([0.25 * s, 0, 0]), 0.0215, 0.0165, seg=30, rseg=12)), bone="leg" + t, fuse=False, surface="fur")
        q = unit(0.62 * s, -0.78, 0); p = f + q * 0.03 - (0, 0, 0.006); sh, c = claw([p, p + q * 0.05 + (0, 0, 0.006), p + q * 0.1 - (0, 0, 0.012), p + q * 0.135 - (0, 0, 0.046)], 0.0335, [(0, PINKDK), (0.25, PINK), (1, PINKLT)], seg=16); A("hook" + t, sh, None, "leg" + t, tint=c, fuse=False, surface="fur")
    b.paint(lambda P: 0.6 * inside(P[:, 2] - 0.27, 0.07), PINKDK, on=["ball", "thigh"]); b.paint(lambda P: 0.45 * inside(P[:, 2] - 0.13, 0.03), PINKDK, on=["foot"])


def add_head(b):
    h = Place(b, HC, yaw=YAW, pitch=-2)
    h.add("skull", ell((0, 0.0, 0.03), (0.186, 0.148, 0.117), deform=boxy(2.25)), PINK, both=False)
    h.add("jaw", ell((0, 0.008, -0.062), (0.158, 0.122, 0.082)), PINK)
    h.add("cheek", ell((0.108, -0.045, -0.022), (0.074, 0.085, 0.062)), PINK, both=True)
    for s, t in ((1, "R"), (-1, "L")):
        P = [over(p, s) for p in ((0.112, 0.01, 0.075), (0.128, 0.01, 0.15), (0.146, 0.012, 0.24), (0.162, 0.018, 0.342))]; h.add("ear" + t, tube(P, [0.068, 0.054, 0.034, 0.0095], seg=20), PINK, bone="ear" + t)
    loc = lambda P: (P - h.c) @ h.M
    b.paint(lambda P: 0.5 * smoothstep(0.03, 0.12, loc(P)[:, 2]), PINKLT, on=["skull", "ear"])
    b.paint(lambda P: 0.75 * inside(loc(P)[:, 2] + 0.07 - 0.9 * loc(P)[:, 0] ** 2, 0.012) * (loc(P)[:, 1] < 0.05), PINKDK, on=["jaw", "cheek", "skull"])
    return h


def add_mouth(b, h, tree):
    lip = lambda x: -0.068 + 0.95 * x ** 2
    strokes(b, h, tree, "smile", [(a, lip(0.165 * math.sin(math.radians(a)))) for a in range(-70, 71, 10)], 0.0074, colour=LINE, y0=0.0, per=2)
    # the tongue: out of the mouth, down before the chin and out over the belly
    L = spline([(0, -0.1, -0.072), (0, -0.152, -0.09), (0, -0.166, -0.135), (0, -0.172, -0.185), (0, -0.18, -0.222)], n=26); w = np.interp(np.linspace(0, 1, 26), [0, 0.2, 0.55, 0.8, 0.93, 1], [0.082, 0.087, 0.086, 0.072, 0.045, 0.006])
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross(T, (1.0, 0, 0)); a = np.linspace(0, 2 * math.pi, 28, endpoint=False); V = np.concatenate([p + np.outer(np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.8 * r, (1.0, 0, 0)) + np.outer(np.sin(a) * min(0.0185, r * 0.6) - 0.006 * np.cos(a * 2) * 0, n) for p, r, n in zip(L, w, N)])
    F = [[i * 28 + j, i * 28 + (j + 1) % 28, i * 28 + 28 + (j + 1) % 28, i * 28 + 28 + j] for i in range(25) for j in range(28)] + [list(range(28))[::-1], [25 * 28 + j for j in range(28)]]; t = np.repeat(np.linspace(0, 1, 26), 28)
    h.add("tongue", outward((V, F)), None, tint=ramp(t, [(0, TONGUEDK), (0.25, TONGUE), (0.85, TONGUE), (1, "#EE8463")]), fuse=False, surface="skin")
    s_ = 1 if N[12][1] < 0 else -1; h.add("groove", outward(tube([L[i] + N[i] * s_ * 0.0185 for i in (4, 8, 12, 16)], [0.001, 0.0034, 0.0034, 0.001], seg=6, per=3)), "#B4523E", fuse=False, surface="skin")
    for s in (1, -1):                                                                    # a fang at each corner
        x = 0.122; q = tree.ray_cast(Vector(h.at((x * s, -0.4, lip(x) + 0.004))), Vector(h.way((0, 1, 0)))); p = np.array(q[0]) + h.way((0, 1, 0)) * 0.006; d = h.way((0.05 * s, -0.12, -1)); sh, c = claw([p + (0, 0, 0.006), p + d * 0.018, p + d * 0.042, p + d * 0.068], 0.019, FANG, seg=12); b.add(f"fang{s}", sh, None, "head", tint=c, fuse=False, surface="shell")
        strokes(b, h, tree, f"frown{s}", [(13 * s, 0.052), (14.5 * s, 0.07), (17.5 * s, 0.087)], 0.0036, colour=LINE, y0=0.0)


def pincer(b, t, P, palm, r, long, short, y=0.0):
    """A thin arm, a ball at the wrist, the palm and its two hooked fingers, in the picture's plane."""
    A = lambda n, s: b.add(n + t, s, PINK, "wing" + t)
    A("arm", tube(P, [0.026, 0.02, 0.023, 0.04], seg=16)); A("wrist", ell(P[-1], (0.044, 0.041, 0.044)))
    A("palm", ell(palm, (r, r * 0.72, r))); A("long", tube([palm] + long, [r * 0.96, r * 0.86, r * 0.56, 0.0085], seg=22)); A("short", tube([palm] + short, [r * 0.72, r * 0.6, r * 0.4, 0.0085], seg=20))


def add_wings(b):
    for s, t, O, spur, folds in ((-1, "L", [(205, 306), (176, 276), (150, 262), (134, 258), (126, 270), (113, 291), (92, 316), (80, 330), (90, 352), (112, 361), (132, 382), (146, 405), (156, 437), (180, 420), (200, 380), (215, 340)], [(98, 336), (76, 341), (50, 357)], [((205, 306), (80, 335)), ((205, 306), (156, 437)), ((205, 306), (134, 258))]),
                                 (1, "R", [(318, 312), (350, 326), (380, 350), (402, 384), (414, 420), (418, 450), (396, 440), (370, 438), (346, 450), (326, 428), (312, 400), (305, 350)], [(414, 438), (426, 456), (434, 486)], [((318, 312), (418, 450)), ((318, 312), (346, 450)), ((318, 312), (402, 384))])):
        w = Wing(b, "wing{s}", (265, 497), (0, 0.045, 0.1), Q, back=12, cup=0.0, sides=(s,)); w.skin("web", O, folds, (SKINDK, SKIN, SKINLT), thick=0.01, fine=11.0)
        w.arm("spur", spur, [0.0335, 0.03, 0.006], (PINKDK, PINK, PINKLT), seg=16)


def add_tail(b, sting):
    P = [np.array(p) for p in ((-0.01, 0.1, 0.262), (-0.03, 0.165, 0.2), (-0.085, 0.2, 0.166), (-0.15, 0.2, 0.17))]
    for i, (p, r) in enumerate(zip(P, (0.052, 0.049, 0.046, 0.043))):
        V, F = ell(p, (r, r, r * 0.92), sub=3); b.add(f"bead{i}", (V, F), None, "tail", tint=ramp((V[:, 2] - p[2]) / r * 0.5 + 0.5, [(0, PINKDK), (0.5, PINK), (1, PINKLT)]), fuse=False, surface="fur")
    c = np.array([-0.242, 0.165, 0.212]); V, F = ell(c, (0.076, 0.068, 0.068), sub=4); b.add("bulb", (V, F), None, "tail", tint=ramp((V[:, 2] - c[2]) / 0.14 + 0.5, [(0, "#9A4C98"), (0.5, "#C467C6"), (1, "#DB82DD")]), fuse=False, surface="fur")
    p = c + (-0.045, -0.012, 0.045); d = np.array([-0.05, -0.012, 0.042]) * sting; sh, t = claw([p, p + d * 0.5, p + d + (0, 0, 0.006 * sting), p + d * 1.55 + (0, 0, 0.022 * sting)], 0.026 * (0.4 + 0.6 * sting), [(0, "#C467C6"), (1, PINKLT)], seg=12); b.add("sting", sh, None, "tail", tint=t, fuse=False, surface="fur")


EYE = [(-1.0, -0.92), (-0.8, -0.4), (-0.5, 0.15), (-0.15, 0.64), (0.22, 0.95), (0.56, 0.98), (0.8, 0.68), (0.95, 0.1), (1.0, -0.5), (1.0, -0.8), (0.4, -0.86), (-0.4, -0.96)]
EYE = [tuple(p) for p in np.concatenate([spline([(*p, 0) for p in EYE[:10]], per=3)[:, :2], np.array(EYE[10:])])]


def look(u, v):
    mix = lambda c, d, col, e: c * (1 - inside(d - 1, e)[:, None]) + srgb(col)[None] * inside(d - 1, e)[:, None]
    c = mix(np.tile(srgb("#F2F1F0"), (len(u), 1)), np.hypot((u + 0.2 + 0.12 * v) / 0.21, (v + 0.06) / 0.5), "#141018", 0.12); return mix(c, np.hypot((u + 0.23) / 0.075, (v - 0.12) / 0.14), "#FFFFFF", 0.2)


def gligar(src, out, sting=1.0):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    add_body(b); h = add_head(b); tree = b.skin(0.008, 4); add_mouth(b, h, tree); add_tail(b, sting)
    b.build(voxel=0.008, smooth=4, band=0.006, wband=0.03)
    P = [h.at((0.107 * s, -0.13, 0.018)) for s in (1, -1)]; N = [h.way((0.42 * s, -1, 0.12)) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.0575, 0.047), EYE, look, "#DD83DD", LINE, rim=LINE, rimwide=1.13, cut=(0.18, 0.42), shut=0.9, lw=0.15)
    add_wings(b)
    pincer(b, "L", [np.array([-0.085, -0.01, 0.44]), np.array([-0.13, -0.02, 0.49]), np.array([-0.165, -0.035, 0.53]), at(160, 251, -0.05)], at(130, 206, -0.055), 0.071, [at(128, 152, -0.06), at(110, 113, -0.065), at(70, 90, -0.07)], [at(92, 206, -0.06), at(62, 198, -0.062), at(37, 172, -0.066)])
    pincer(b, "R", [np.array([0.085, -0.01, 0.44]), np.array([0.13, -0.02, 0.4]), np.array([0.165, -0.04, 0.365]), at(362, 368, -0.055)], at(398, 402, -0.06), 0.074, [at(440, 416, -0.065), at(461, 455, -0.07), at(438, 500, -0.075)], [at(392, 436, -0.064), at(390, 462, -0.066), at(402, 490, -0.07)])
    b.paint(lambda P: 0.5 * inside(P[:, 2] - 0.2, 0.06), PINKDK); b.paint(lambda P: 0.45 * smoothstep(0.68, 0.8, P[:, 2]), PINKLT)
    ob = b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.03, name="arms"); ease_root(ob, ("wingR", "wingL"), 0.09, 0.17)
    for t in "RL":
        share(ob, "wing" + t, "body", 0.5)
    k.export(out)


if __name__ == "__main__":
    gligar(*args())
