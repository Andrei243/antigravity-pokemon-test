# Lunaroar (No. 3005 of our own, Dragon/Dark) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lunaroar.py -- <the export's Lunaroar.glb> <out.glb>
#
# From its own drawing: a dragon of midnight blue that stands on bent hind legs, its throat and belly plated in burning red, roaring
# under a crown of eight curling horns (its own feature); vast wings on long fingers, their dark red sails torn along the hem; long
# clawed arms, a tail that curls up behind it, and dark quills at nape, elbow, hock and tail, on its outline alone.
# Places are the side view's pixels (px), the head's drawn larger (hx) and the wing's the front view's (Wing). The skeleton has no
# bones for the legs: they go with the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, smoothstep, outward, sibling, args
_gr = sibling("glacirune"); Bird, ramp = _gr.Bird, _gr.ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
lit_eyes = sibling("lelenui").lit_eyes

HIDE, HIDE2, QUILL = "#262C40", "#1A1F30", "#2B2126"
RED, RED2, SEAM, SAIL, SAIL2 = "#CC3A1E", "#8E1F22", "#6E1518", "#7E1C28", "#4E1220"
HORN, HORN2, TOOTH, INK = "#3E363A", "#6A5D5C", "#CFC8B8", "#0D0D14"
S, HEAD, BASE = 0.0013, 1.42, 0.152


def px(X, Y):
    return np.array([(750 - X) * S, BASE + (690 - Y) * S])


def p3(x, X, Y):
    return np.array([x, *px(X, Y)])


def hx(x, X, Y):
    return np.array([x * HEAD, *px(822 + (X - 822) * HEAD, 262 + (Y - 262) * HEAD)])


def add_body(b):
    A = lambda n, P, sx, bone, c=HIDE: b.add(n, (lambda V, F: (V * (sx, 1, 1), F))(*tube([p3(0, x, y) for x, y, _ in P], [r * S for *_, r in P], seg=26, per=6)), c, bone)
    A("neck", [(832, 262, 33), (818, 300, 37), (804, 342, 46)], 1.05, "head")
    A("trunk", [(800, 360, 54), (806, 398, 64), (794, 440, 58), (772, 482, 49), (748, 522, 50)], 1.24, "body")
    b.add("shoulder", ell(p3(0.102, 790, 378), (0.05, 0.052, 0.056)), HIDE, "body", mirror=True)
    b.add("arm", tube([p3(0.118, 786, 388), p3(0.142, 768, 442), p3(0.144, 782, 486), p3(0.138, 806, 520)], [0.041, 0.034, 0.028, 0.026], seg=18), HIDE, "arm{s}", mirror=True)
    b.add("hand", ell(p3(0.137, 814, 532), (0.026, 0.031, 0.027)), HIDE, "arm{s}", mirror=True)
    for i, (dx, dy, dz) in enumerate(((0.017, -0.022, -0.052), (0.0, -0.033, -0.052), (-0.017, -0.026, -0.048), (-0.026, -0.004, -0.034))):
        p = p3(0.137, 818, 538) + (dx * 0.8, 0, 0); q = p + (dx * 0.35, dy * 0.62, dz * 0.5); e = p + (dx * 0.4, dy * 0.75, dz)
        b.add(f"finger{i}", tube([p, q, (q + e) / 2], [0.0125, 0.011, 0.0088], seg=10), HIDE, "arm{s}", mirror=True)
        b.add(f"nail{i}", outward(tube([(q + e) / 2, e, e + (-dx * 0.2, 0.008, -0.017)], [0.0092, 0.007, 0.0008], seg=8, per=3)), HORN, "arm{s}", fuse=False, mirror=True, surface="shell")
    b.add("haunch", ell(p3(0.07, 752, 548), (0.056, 0.068, 0.078), rot=(18, 0, 0)), HIDE, "body", mirror=True)
    b.add("thigh", tube([p3(0.082, 756, 555), p3(0.1, 782, 592), p3(0.102, 744, 610), p3(0.1, 722, 622), p3(0.103, 742, 658), p3(0.105, 758, 672)], [0.06, 0.05, 0.036, 0.029, 0.026, 0.027], seg=18), HIDE, "body", mirror=True)
    b.add("foot", ell(p3(0.107, 772, 676), (0.035, 0.044, 0.018)), HIDE, "body", mirror=True)
    for i, q in enumerate((-0.026, 0.002, 0.03)):
        p = p3(0.107 + q, 792 - abs(q) * 260, 678); b.add(f"toe{i}", ell(p, (0.0145, 0.026, 0.0145), sub=3), HIDE, "body", mirror=True)
        b.add(f"talon{i}", outward(tube([p + (0, -0.014, 0.002), p + (q * 0.12, -0.036, 0.0), p + (q * 0.2, -0.049, -0.0125)], [0.0105, 0.0078, 0.0008], seg=8, per=3)), HORN, "body", fuse=False, mirror=True, surface="shell")
    b.add("spur", outward(tube([p3(0.106, 742, 672), p3(0.106, 728, 680), p3(0.106, 722, 688)], [0.0095, 0.0065, 0.0008], seg=8, per=3)), HORN, "body", fuse=False, mirror=True, surface="shell")


E = unit(0.62, 0.785, 0)


def tx(X, Y):
    return np.array([0, px(712, 0)[0], 0]) + E * (712 - X) * S + np.array([0, 0, px(0, Y)[1]])


TAIL = [(736, 512, 44), (694, 545, 35), (646, 588, 28), (594, 622, 24), (542, 628, 20.5), (498, 598, 17), (480, 554, 13), (500, 514, 9), (536, 514, 5.5), (560, 546, 1.2)]


def add_tail(b):
    P = [tx(x, y) if x < 712 else p3(0, x, y) for x, y, _ in TAIL]; b.add("tail", tube(P, [r * S for *_, r in TAIL], seg=20, per=6), HIDE, "tail")


def add_paint(b, L, R):
    w = lambda z: np.interp(z, [px(0, y)[1] for y in (572, 552, 520, 474, 430, 392, 372, 350, 300, 262)], [0.0, 0.028, 0.043, 0.05, 0.066, 0.075, 0.066, 0.046, 0.036, 0.033])
    front = lambda P: inside(P[:, 1] - np.interp(P[:, 2], [px(0, y)[1] for y in (560, 480, 400, 340, 262)], [px(752, 0)[0], px(790, 0)[0], px(812, 0)[0], px(812, 0)[0], px(834, 0)[0]]), 0.006)
    belly = lambda P: inside(np.abs(P[:, 0]) - w(P[:, 2]), 0.0035) * front(P) * smoothstep(px(0, 574)[1], px(0, 568)[1], P[:, 2])
    b.paint(belly, RED2, on=["trunk", "neck", "haunch"]); b.paint(lambda P: belly(P) * inside(np.abs(P[:, 0]) - w(P[:, 2]) * 0.72, 0.014), RED, on=["trunk", "neck", "haunch"])
    b.paint(lambda P: 0.55 * belly(P) * inside(np.abs(P[:, 0]) - w(P[:, 2]) * 0.4, 0.016) * smoothstep(px(0, 480)[1], px(0, 420)[1], P[:, 2]), "#E8622A", on=["trunk", "neck"])
    def seams(P):
        q = (P[:, 2] - np.abs(P[:, 0]) * 0.62) / 0.037; return belly(P) * inside(np.abs(q - np.round(q)) * 0.037 - 0.0036, 0.0026)
    b.paint(seams, SEAM, on=["trunk", "neck"])
    def under(P):                                             # the red runs on beneath the tail
        i = np.concatenate([((P[a:a + 3000, None] - L[None]) ** 2).sum(2).argmin(1) for a in range(0, len(P), 3000)]); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); side = unit(*np.cross(E, (0, 0, 1.0))); N = np.cross(T, side); N *= np.sign(N[:3, 2].mean()) or 1
        return inside(((P - L[i]) * N[i]).sum(1) / R[i] + 0.52, 0.08) * smoothstep(len(L) * 0.72, len(L) * 0.6, i)
    b.paint(under, RED2, on=["tail"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.128, 0.006) * inside(P[:, 1] - px(776, 0)[0], 0.006) * smoothstep(px(0, 480)[1], px(0, 462)[1], P[:, 2]) * smoothstep(px(0, 404)[1], px(0, 418)[1], P[:, 2]), RED2, on=["arm"])


def quill(b, name, p, d, L, w, bone, mirror=False, up=(1, 0, 0)):
    d = unit(*d); p = np.array(p, float); b.add(name, lick([p - d * L * 0.2, p + d * L * 0.35, p + d * L * 0.7 + (0, 0, 0.0), p + d * L], [w, w * 0.95, w * 0.55, 0.0008], up, 0.62), QUILL, bone, fuse=False, mirror=mirror, surface="fur")


def add_quills(b, L, R):
    for i, (X, Y, d, l) in enumerate(((806, 232, (0, 0.8, 0.45), 0.07), (796, 258, (0, 0.95, 0.12), 0.078), (788, 288, (0, 0.95, -0.12), 0.078), (780, 318, (0, 0.95, -0.2), 0.072))):
        quill(b, f"nape{i}", p3(0, X, Y), d, l, 0.02, "head", up=(0.4, 0, 1))
    for i, (X, Y, d, l) in enumerate(((764, 344, (0.35, 0.8, 0.5), 0.066), (752, 356, (0.55, 0.85, 0.25), 0.06))):
        quill(b, f"scruff{i}", p3(0.03, X, Y), d, l, 0.018, "body", True)
    for i, (X, Y, d, l) in enumerate(((752, 436, (0.25, 0.7, 0.75), 0.062), (756, 456, (0.2, 0.95, 0.3), 0.058), (762, 476, (0.2, 0.95, 0.05), 0.05))):
        quill(b, f"elbow{i}", p3(0.144, X, Y), d, l, 0.0155, "arm{s}", True)
    for i, (X, Y, d, l) in enumerate(((716, 606, (0.1, 0.9, 0.45), 0.052), (708, 622, (0.1, 1, 0.0), 0.05))):
        quill(b, f"hock{i}", p3(0.1, X, Y), d, l, 0.015, "body", True)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); side = unit(*np.cross(E, (0, 0, 1.0)))
    for j, i in enumerate(np.linspace(8, len(L) - 9, 11).astype(int)):
        N = np.cross(T[i], side); N = N if j or N[2] > 0 else -N; N = N * np.sign(np.cross(T[8], side)[2]); quill(b, f"spine{j}", L[i] + N * R[i] * 0.72, N * 0.75 + T[i], 0.05 - 0.0018 * j, 0.0155 - 0.0005 * j, "tail", up=side)


WING = 1.3


def wing_at(u, v, l):
    """A place on the +X wing from the front view's pixels (its shoulder at 235, 350): spread out and a little back, bowed."""
    u, v, l = (np.ravel(np.asarray(q, float)) for q in (u, v, l)); a, z = (235 - u) * S * WING, (350 - v) * S * WING
    ex, n = unit(0.93, 0.37, 0), unit(0.37, -0.93, 0.0); return np.array([0.075, 0.03, 0.572]) + ex * a[:, None] + np.array([0, 0, 1.0]) * z[:, None] + n * (l + 0.035 * np.sin(np.clip(a / 0.35, 0, 1) * math.pi) - 0.05 * np.clip(-z, 0, 1))[:, None]


SAILS = [(160, 122), (112, 178), (66, 256), (38, 340), (32, 436), (46, 458), (51, 424), (61, 436), (66, 402), (74, 424), (84, 446), (92, 408), (100, 432), (104, 372), (112, 388), (118, 352), (125, 392), (133, 372), (140, 426), (150, 444), (158, 404), (172, 428), (186, 402), (198, 420), (214, 402), (234, 424), (240, 380), (238, 352), (205, 342), (178, 322), (190, 316), (212, 334), (226, 332), (200, 300), (184, 262), (178, 200), (176, 130)]
FINGERS = [([(160, 120), (100, 186), (50, 290), (28, 390), (28, 470), (46, 560)], 0.0165), ([(158, 126), (120, 200), (86, 300), (72, 420), (78, 536)], 0.0135), ([(162, 130), (138, 220), (126, 310), (124, 424)], 0.0125), ([(170, 326), (156, 380), (148, 462)], 0.0125)]


def add_wings(b):
    def shade(V, s):
        """Dark along the fingers and at the root, redder between, a few creases down the sails."""
        n = unit(0.37, -0.93, 0.0); q = V - np.array([0.075, 0.03, 0.572]); u = 235 - (q @ unit(0.93, 0.37, 0)) / (S * WING); v = 350 - q[:, 2] / (S * WING); d = np.full(len(V), 99.0)
        for P, _ in FINGERS:
            L = spline([(x, y, 0) for x, y in P], n=40)[:, :2]; d = np.minimum(d, np.sqrt(((np.stack([u, v], 1)[:, None] - L[None]) ** 2).sum(2)).min(1))
        return ramp(np.clip(d / 20, 0, 1) + 0.12 * np.sin(u * 0.5 + v * 0.05), [(0, SAIL2), (0.55, SAIL), (1, "#952430")])
    V, F = cutout(wing_at, SAILS, 0.004, 0.008, 15.0); b.add("sail", (V, F), None, "wing{s}", tint=np.clip(shade(V, 1), 0, 1), fuse=False, mirror=True, surface="skin")
    pt = lambda x, y: wing_at([x], [y], [0.0])[0]
    b.add("wingarm", outward(tube([pt(262, 372), pt(222, 350), pt(176, 328), pt(166, 250), pt(166, 180), pt(162, 116)], [0.036, 0.031, 0.026, 0.0205, 0.018, 0.023], seg=14, per=5)), HIDE, "wing{s}", fuse=False, mirror=True)
    for i, (P, w) in enumerate(FINGERS):
        b.add(f"ray{i}", outward(tube([pt(*q) for q in P], w * np.interp(np.linspace(0, 1, len(P)), [0, 0.4, 0.75, 1], [1, 0.8, 0.62, 0.05]), seg=9, per=4)), HIDE, "wing{s}", fuse=False, mirror=True)
    # The hooked claw at each wrist, and quills along the leading edge
    c = pt(162, 114); b.add("hook", outward(tube([c - (0, 0, 0.012), c + (-0.016, -0.014, 0.034), c + (-0.05, -0.034, 0.052), c + (-0.096, -0.056, 0.05)], [0.021, 0.0175, 0.011, 0.0008], seg=10, per=4)), HORN, "wing{s}", fuse=False, mirror=True, surface="shell")
    for i, (x, y) in enumerate(((132, 148), (96, 192), (62, 258), (36, 330))):
        p, q = pt(x, y), pt(x - 26, y + 6); quill(b, f"edge{i}", p, q - p, 0.052 - 0.005 * i, 0.0125, "wing{s}", True, up=(0.37, -0.93, 0))


def add_head(b):
    r = lambda *a: tuple(np.array(a) * HEAD)
    b.add("skull", ell(hx(0, 840, 236), r(0.032, 0.036, 0.0285)), HIDE, "head"); b.add("cheek", ell(hx(0.019, 838, 250), r(0.0165, 0.027, 0.0195)), HIDE, "head", mirror=True)
    V, F = tube([hx(0, 850, 240), hx(0, 870, 246), hx(0, 884, 249)], np.array([22, 16.5, 12.5]) * S * HEAD, seg=18); b.add("snout", (V * (1.1, 1, 1), F), HIDE, "head")
    b.add("nostril", ell(hx(0.008, 888, 241), r(0.0075, 0.008, 0.0065), sub=3), HIDE, "head", mirror=True)
    b.add("brow", tube([hx(0.009, 872, 233), hx(0.0195, 858, 227), hx(0.028, 838, 222)], np.array([5, 7, 5]) * S * HEAD, seg=12), HIDE, "head", mirror=True)
    V, F = tube([hx(0, 836, 262), hx(0, 852, 276), hx(0, 870, 286)], np.array([17, 13, 8.5]) * S * HEAD, seg=16); b.add("jaw", (V * (1.12, 1, 1), F), HIDE, "head")
    # The open mouth: dark red between the jaws, a tongue, a few teeth
    V, F = tube([hx(0, 842, 256), hx(0, 860, 266), hx(0, 872, 270)], np.array([13, 9.5, 5]) * S * HEAD, seg=14); b.add("maw", outward((V * (1.2, 1, 1), F)), "#5E1218", "head", fuse=False, surface="skin")
    V, F = tube([hx(0, 850, 268), hx(0, 864, 274), hx(0, 876, 275)], np.array([5, 4.5, 2]) * S * HEAD, seg=10); b.add("tongue", outward((V * (1.7, 1, 1), F)), "#B8403C", "head", fuse=False, surface="skin")
    for i, (x, X, Y, L) in enumerate(((0.0095, 886, 258, 0.0125), (0.0165, 872, 259, 0.0085), (0.0195, 859, 258, 0.0085))):
        p = hx(x, X, Y); b.add(f"fang{i}", outward(tube([p + (0, 0, 0.005), p - (0, 0, L * 0.4), p - (0, 0, L * HEAD)], [0.0046, 0.0038, 0.0006], seg=7, per=2)), TOOTH, "head", fuse=False, mirror=True, surface="shell")
    for i, (x, X, Y, L) in enumerate(((0.0072, 873, 280, 0.011), (0.0125, 860, 274, 0.008))):
        p = hx(x, X, Y); b.add(f"tooth{i}", outward(tube([p - (0, 0, 0.004), p + (0, 0, L * 0.4), p + (0, 0, L * HEAD)], [0.0044, 0.0036, 0.0006], seg=7, per=2)), TOOTH, "head", fuse=False, mirror=True, surface="shell")
    quill(b, "beard", hx(0, 862, 288), (0, -0.25, -1), 0.045, 0.0135, "head", up=(0, 1, 0)); quill(b, "chinl", hx(0.018, 838, 266), (0.45, 0.3, -0.8), 0.04, 0.0115, "head", True, up=(1, 0, 0)); quill(b, "jowl", hx(0.03, 828, 250), (0.75, 0.75, -0.1), 0.05, 0.013, "head", True, up=(0, 0, 1))
    # The crown: four pairs of ridged horns, the lowest sweeping out and forward round the face, the tallest rising over the brow
    for i, (P, w) in enumerate((([(0.026, 832, 236), (0.056, 818, 238), (0.082, 822, 236), (0.1, 838, 222), (0.104, 850, 204)], 9.5), ([(0.025, 828, 224), (0.052, 808, 214), (0.078, 797, 196), (0.088, 798, 168)], 9.5), ([(0.016, 834, 216), (0.032, 812, 200), (0.05, 797, 172), (0.05, 797, 138), (0.038, 805, 116)], 11), ([(0.007, 846, 212), (0.0135, 838, 194), (0.0175, 832, 172), (0.012, 834, 152)], 6.5))):
        L = spline([hx(*q) for q in P], n=40); t = np.linspace(0, 1, 40); R = w * S * HEAD * (1 - t ** 1.7 * 0.97) * (1 + 0.022 * np.sin(t * 2 * math.pi * 8) * (t < 0.72)); V, F = tube(L, R, seg=12, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
        b.add(f"horn{i}", outward((V, F)), None, "head", tint=ramp(t[j], [(0, HORN), (0.6, HORN), (1, HORN2)]) * (1 + 0.13 * np.sin(t[j] * 2 * math.pi * 8) * (t[j] < 0.72))[:, None], fuse=False, mirror=True, surface="shell")


EYE = [(-1.1, -0.5), (-0.6, 0.06), (0.1, 0.5), (0.7, 0.76), (1.1, 0.78), (0.95, 0.05), (0.5, -0.66), (-0.1, -0.86), (-0.7, -0.8)]


def look(u, v):
    """An ember of an eye: yellow at its heart, orange at its rim, a slit."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = ramp(np.clip(np.hypot(u, v), 0, 1.1), [(0, "#FFE06A"), (0.45, "#FFB031"), (1.1, "#D8571C")]); c[((u + 0.02) / 0.15) ** 2 + (v / 0.75) ** 2 < 1] = srgb(INK)
    return c


def lunaroar(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_tail(b); L = spline([tx(x, y) for x, y, _ in TAIL[1:]], n=70); R = np.interp(np.linspace(0, 1, 70), np.linspace(0, 1, len(TAIL) - 1), [r for *_, r in TAIL[1:]]) * S
    add_head(b); add_paint(b, L, R); add_quills(b, L, R); add_wings(b)
    # The arms are a mesh of their own, or raised they drag a web of skin from the hips
    mine = lambda p: p["fuse"] and p["name"].startswith(("arm", "hand", "finger")); arms = [p for p in k.parts if mine(p)]; k.parts = [p for p in k.parts if not mine(p)]; sleeve = [p for p in k.paints if p[2] == ["arm"]]; k.paints = [p for p in k.paints if p[2] != ["arm"]]
    b.build(voxel=0.0066, smooth=4, band=0.006, wband=0.045)
    k.parts, k.paints = arms, sleeve; b.build(voxel=0.0066, smooth=4, band=0.006, wband=0.02, name="arms", surface=k.name)
    lit_eyes(b, hx(0.026, 861, 238), (0.76, -0.64, 0.1), (0.0225, 0.0165), EYE, look, "#E08A34", rim=INK, rimwide=1.35, glow="#FFB031", cut=(0.24, 0.45), fine=0.17)
    k.export(out)


if __name__ == "__main__":
    lunaroar(*args())
