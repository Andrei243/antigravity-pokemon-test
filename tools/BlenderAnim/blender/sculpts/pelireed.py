# Pelireed, the pelican of the reeds (Carpathia No. 10008), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py), on the pelicans' frame (pelicub.py, through sibling("pelicub")):
#   blender --background --factory-startup --python sculpts/pelireed.py -- <the export's Pelireed.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10008-Pelireed.jpg) and its brief (CP-dex-1, "8. Pelireed: the pelican
# of the reeds"): the chick grown lean and sure of itself: a long neck, a small round head with a bold brown eye, on it a wild
# crest of green reed blades blown back; the long yellow bill with its hook, and under it a full pouch striped in blue and
# cream like a woven bag; pale green-white above and blue-grey beneath; one wing folded, its long feathers reeds, the other
# thrown up behind the bill with its green fingers spread; an upright tail and broad webbed feet.
#
# buciumbill.py takes from here: trunk, breast, cuffs, stripes, feet, OneSide.
import os, sys, math
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

L_ = sibling("pelicub")
C, av, m, Fur, look, plume, mix, I = L_.C, L_.av, L_.m, L_.Fur, L_.look, L_.plume, L_.mix, L_.I
Picture, Fold, ROUND, LEAF, FINGER, UP, bag, bill, lip, webfoot = L_.Picture, L_.Fold, L_.ROUND, L_.LEAF, L_.FINGER, L_.UP, L_.bag, L_.bill, L_.lip, L_.webfoot
ease = sibling("starcel").ease
REED = ((0, 0.62), (0.1, 0.84), (0.3, 1), (0.52, 0.86), (0.72, 0.58), (0.88, 0.28), (0.96, 0.1), (1, 0.01))
CUT = [(-1.0, -0.3), (-0.72, 0.3), (-0.3, 0.66), (0.2, 0.8), (0.68, 0.76), (1.02, 0.52), (1.0, -0.06), (0.74, -0.56), (0.3, -0.82), (-0.2, -0.86), (-0.7, -0.7)]        # its upper lid runs down to the bill

BODY, BODYLT, SHADE, LOW, LOWDK = "#E3EFDF", "#EDF5E8", "#C6D8D6", "#AFC6CB", "#97B1B9"
GREEN, GREENDK, GREENLT, REEDC, REEDDK, REEDLT = "#6FA374", "#527C56", "#8DBA88", "#94AB66", "#6D8450", "#B0C280"
BILL, BILLLT, BILLDK, BLUE, BLUEDK, CREAM, CREAMDK, LINE = "#ECD8A6", "#F7E8BE", "#C2A668", "#5D93BA", "#4678A0", "#F2E6C4", "#D6C294", "#7E6536"
FOOT, FOOTDK, FOOTLT, INK, IRIS = "#C79D5C", "#9C7840", "#DDB878", "#17120F", "#5A3A26"
U, X0, GROUND, YAW = 0.00102, 470, 880, 8


# ==== the grown pelican =========================================================================================================
class OneSide:
    """A Dress that puts a mirrored pair's piece on one side only (s: 1 for +X, -1 for -X)."""

    def __init__(self, d, s=1):
        self.d, self.s = d, s

    def add(self, name, shape, colour, bone, mirror=False, **kw):
        if self.s < 0:
            V, F = shape; shape = (np.asarray(V, float) * (-1, 1, 1), [list(f)[::-1] for f in F])
        self.d.add(name + "LR"[self.s > 0], shape, colour, bone.format(s="LR"[self.s > 0]), **kw)


def one(p, s=1):
    return SimpleNamespace(d=OneSide(p.d, s), at=p.at, u=p.u, w=p.w)


def trunk(p, neck, body, tail, hips=76):
    """Its body, leaning a little back, the rump that carries the tail, and the neck through (px, py, radius)."""
    p.ball("body", 1024 - 566, 632, (134, 204, 122), body, "body", rot=(-10, 0, 0))
    p.ball("breast", 1024 - 486, 626, (106, 106, 112), body, "body")
    p.ball("rump", 1024 - 706, 622, (70, 72, 56), body, "tail", rot=(24, 0, 0))
    N = [(1024 - a, b, r) for a, b, r in neck]
    p.d.add("neck", tube([p.at(a, b) for a, b, _ in N], [r * p.u for _, _, r in N]), body, "head")
    p.d.add("neckroot", tube([p.at(a, b) for a, b, _ in N[-2:]], [(r + 1) * p.u for _, _, r in N[-2:]]), body, "body")
    for s, b in ((1, "R"), (-1, "L")):
        p.d.add(f"thigh{b}", ell(np.array([hips * s, 0, 0]) * p.u + p.at(X0, 728), np.array([46, 56, 46]) * p.u), tail, f"leg{b}")


def breast(p, F, upper, low, edge=690):
    """Where the pale down ends over the darker belly: torn falls."""
    c = 1024 - 566
    for r, (px, f0, b0, rx, ry, n, L, col) in enumerate(((c, edge - 6, edge - 16, 136, 200, 22, 40, upper), (c, edge - 40, edge - 60, 138, 204, 18, 42, upper))):
        q = [x + UP * p.u * (12 * math.sin(i * 0.8 + r * 2) + 6 * math.sin(i * 1.7)) for i, x in enumerate(p.ring(px, f0, b0, rx, ry, -180, 179.9, 41))]
        p.fall(F, f"breast{r}", q, (0, 0.14, -1), n, L, 20, col, "body", flick=0.12, wild=0.6, sway=0.24, ridge=0.1, sharp=1.2, per=5, m=6)



def cuffs(p, F, colours, hips=76):
    for s, b in ((1, "R"), (-1, "L")):
        for r, (R_, py, n) in enumerate(((36, 764, 8), (48, 742, 9))):
            line = [p.d.out(p.at(X0, py) + np.array([hips * s + s * math.cos(q) * R_, math.sin(q) * R_ * 1.1, 0]) * p.u) for q in np.radians(np.linspace(-170, 175, 15))]
            p.fall(F, f"cuff{b}{r}", line, (0.05 * s, 0, -1), n, 28, 16, colours[r], f"leg{b}", flick=0.16, wild=0.5, sharp=1.1)


def feet(p, colour, dark, lit, x=76, L=196):
    for side, s, px, turn in (("R", 1, 1024 - 618, 16), ("L", -1, 1024 - 452, -24)):
        t = p.at(X0 * 0.6 + px * 0.4, 742) + np.array([x * s, 0, 0]) * p.u; g = p.at(px, p.g, x * s)
        webfoot(p.d, "web", side, g, turn, L, 46, colour, dark, lit, top=t, r=20, spread=35, u=p.u)


def stripes(H, k, rows, n, cols, darks, shine, first=1, bone="jaw", grey=0.0, **kw):
    """The full pouch, n bands across it in two colours by turns, their edges on rings of its own, darker at the bottom."""
    (V, F_), t, b, o = bag(rows, **{**dict(seg=40, per=5, sq=2.1, sqt=1.3, cuts=[i / n for i in range(1, n)]), **kw})
    i = np.minimum((t * n).astype(int), n - 1); A = (i + first) % 2 == 0; D = np.where(A[:, None], srgb(cols[0]), srgb(cols[1])); K = np.where(A[:, None], srgb(darks[0]), srgb(darks[1]))
    q = np.clip(smoothstep(-0.35, -1.0, b) * 0.8 + smoothstep(0.5, 0.0, np.abs(o)) * 0.15, 0, 1)[:, None]; D = D * (1 - q) + K * q
    a, c, r1, r2 = shine; D = mix(D, "#FFFFFF", 0.55 * (np.hypot((t - a - 0.12 * (b - c)) / r1, (b - c) / r2) < 1) * (o > 0))
    m.tint(k, "pouch", outward(H.put((V, F_))), D, bone, surface="skin")


def folded(p, tone, quills, coverts, off=0):
    """The folded wing: a full shoulder, long flight feathers running out past the tail, broad coverts over their roots."""
    w = Fold(p, I((600, 566))[0], I((836, 716))[0], (126, 146, 136, 88), 74, sag=(8, 30))
    w.pad("wingmass", I((664, 616))[0], (26, 98, 60), tone, off=-4)
    w.row("quill", 6, I((716, 676), (756, 612)), I((760, 734), (812, 738), (872, 730), (860, 706), (832, 672), (796, 636)), 27, quills, 6, step=2.0, thick=12)
    return w


# ==== Pelireed ==================================================================================================================
NECK = ((546, 326, 74), (532, 392, 56), (512, 454, 52), (502, 516, 66), (510, 584, 98))


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(1024 - 541, 300)), 4, 14, p.u)
    k.add("skull", H.put(ell((0, 2, 0), (90, 102, 84))), BODY, "head")
    for s in (1, -1):
        k.add(f"cheek{s}", H.put(ell((34 * s, -40, -34), (54, 58, 46))), BODY, "head")
    B = [(-56, -16, 78, 14, 14), (-92, -20, 72, 16, 30), (-128, -24, 56, 18, 33), (-184, -36, 44, 18, 26), (-262, -58, 37, 19, 22), (-342, -80, 35, 22, 22), (-398, -96, 36, 30, 24), (-436, -108, 27, 30, 18)]
    bill(H, k, B, [(0, BILLDK), (0.1, BILL), (0.5, BILL), (0.82, BILLLT), (1, "#EBD49E")], sqt=1.8)
    stripes(H, k, [(-52, -34, 66, 44, 8), (-88, -40, 66, 118, 10), (-128, -46, 66, 178, 10), (-176, -56, 66, 210, 10), (-228, -68, 62, 212, 10), (-280, -82, 54, 182, 10), (-326, -94, 42, 122, 10), (-360, -102, 29, 44, 9)], 8, (BLUE, CREAM), (BLUEDK, CREAMDK), (0.58, -0.62, 0.035, 0.2), skew=-0.16)
    lip(H, k, "lip", [(82, -50, -14)] + [(w * 0.985, y, z - l * 0.42) for y, z, w, l, _ in B[1:-1]], 3.8, LINE)
    for s in (1, -1):
        k.add(f"corner{s}", H.put(ell((71 * s, -62, -19), (9, 15, 9), rot=(-14, 0, 0))), BILL, "head", fuse=False, surface="shell")
        k.add(f"nostril{s}", H.put(ell((21 * s, -130, 1), (3, 11, 3.6), rot=(16, 0, -14 * s), sub=2)), LINE, "head", fuse=False, surface="shell")
    return H


def crest(p):
    """Blades of reed standing in a fan along the crown and down the nape, the long ones blown back."""
    S = [look([(0, REEDDK), (0.35, a), (1, b)], heart=[(0, REEDDK), (0.7, a), (1, b)], shade=0.2) for a, b in ((REEDC, REEDLT), ("#83A05C", "#9DB673"), ("#A2B671", REEDLT), (REEDDK, REEDC))]
    T = (((482, 246), (452, 178), 9, -24), ((490, 240), (482, 106), 11, 16), ((505, 236), (520, 150), 9, -34), ((512, 234), (568, 82), 13, -14), ((524, 234), (577, 122), 11, 34), ((534, 236), (640, 118), 12, -40), ((536, 238), (695, 82), 15, 8), ((554, 238), (664, 138), 12, 46), ((560, 242), (733, 146), 15, -18),
         ((572, 246), (706, 186), 13, 40), ((580, 250), (762, 219), 15, 6), ((590, 256), (736, 260), 14, -38), ((598, 264), (724, 286), 12, 30), ((606, 268), (711, 312), 13, -8), ((612, 278), (698, 330), 11, 44), ((618, 284), (685, 342), 12, -34), ((624, 296), (667, 392), 12, 12), ((622, 306), (640, 376), 11, -26), ((620, 312), (654, 372), 10, 40))
    for i, (r, t, h, x) in enumerate(T):
        a, b = np.array(I(r)[0], float), np.array(I(t)[0], float); e = b - a; n = np.array([-e[1], e[0]]) / np.linalg.norm(e); bow = 0.1 * np.linalg.norm(e) * (1 if t[0] > 500 else -0.5)
        P = [p.at(*(a + e * q + n * bow * 4 * q * (1 - q)), x * (0.7 + 1.9 * q)) for q in np.linspace(0, 1, 6)]
        plume(p.d, f"reed{i}", "head", P, h * p.u, S[i % 4], (1, 0.0, 0.25), REED, 7 * p.u, tilt=8 * (-1) ** i, surface="leaf")


def raised(p):
    """The far wing thrown up: its green fingers spread, the pale coverts of its inner side over them."""
    Q = [look([(0, GREENDK), (0.5, c), (1, e)], heart=[(0, GREENDK), (1, c)], shade=0.2) for c, e in ((GREEN, GREENLT), ("#648F66", "#7FAE7E"))]
    K = [look([(0, LOWDK), (0.5, c), (1, e)], shade=0.12) for c, e in ((LOW, SHADE), (SHADE, BODY))]
    p.d.add("arm", outward(tube([p.at(*I(q)[0], -x) for q, x in (((470, 590), 96), ((416, 520), 140), ((350, 400), 186), ((306, 306), 214), ((284, 256), 222))], [46 * p.u, 42 * p.u, 32 * p.u, 23 * p.u, 9 * p.u], seg=14)), BODY, "wingL")
    def feather(n, r, t, xs, h, col, off, shape=FINGER, bow=0.05, th=11):
        a, b = np.array(I(r)[0], float), np.array(I(t)[0], float); e = b - a; s = np.array([-e[1], e[0]])
        for g in ((1, -1) if off else (1,)):
            P = [p.at(*(a + e * q + s * bow * 4 * q * (1 - q)), -(xs[0] + (xs[1] - xs[0]) * q)) + np.array([0.25, -1, 0.1]) * off * g * p.u for q in np.linspace(0, 1, 6)]
            plume(p.d, f"{n}{'fb'[g < 0]}", "wingL", P, h * p.u, col, (0.25 * g, -g, 0.1 * g), shape, th * p.u, 6)
    for i, (r, t, x, h) in enumerate((((282, 290), (200, 84), 320, 33), ((286, 330), (123, 154), 330, 35), ((296, 368), (126, 268), 320, 32), ((310, 408), (157, 364), 304, 29), ((330, 452), (196, 440), 286, 27), ((348, 484), (228, 500), 268, 27), ((366, 520), (254, 552), 248, 27), ((384, 550), (304, 594), 226, 26), ((404, 574), (346, 612), 200, 24))):
        feather(f"finger{i}", r, t, (208 - 8 * i, x), h, Q[i % 2], 0)
    for i, (r, t, h) in enumerate((((302, 316), (258, 226), 25), ((318, 362), (234, 292), 29), ((336, 402), (226, 366), 29), ((358, 440), (248, 426), 29), ((380, 480), (278, 486), 29), ((404, 516), (312, 540), 28), ((424, 550), (354, 584), 26))):
        feather(f"under{i}", r, t, (210 - 9 * i, 232 - 9 * i), h, K[i % 2], 13, ROUND)
    for i, (r, t, h) in enumerate((((310, 340), (272, 276), 21), ((326, 380), (264, 336), 24), ((344, 412), (274, 392), 24), ((366, 446), (298, 440), 24), ((390, 484), (328, 488), 24), ((412, 520), (358, 532), 23))):
        feather(f"small{i}", r, t, (206 - 9 * i, 220 - 9 * i), h, K[1], 21, ROUND)


def wing(p):
    Q = [look([(0, GREENDK), (0.45, c), (1, e)], heart=[(0, GREENDK), (1, c)], shade=0.2) for c, e in ((GREEN, GREENLT), ("#648F66", "#7FAE7E"))]
    S = [look([(0, SHADE), (0.35, c), (1, e)], shade=0.08) for c, e in ((BODY, BODYLT), ("#D8E6DA", BODY))]
    w = folded(one(p), BODY, Q, S)
    w.row("covert", 6, I((640, 646), (700, 576)), I((676, 706), (706, 690), (734, 672), (756, 650), (750, 612), (722, 582)), 29, S, 16, step=1.2, thick=12)
    w.row("lesser", 6, I((582, 596), (640, 540)), I((602, 644), (636, 668), (670, 656), (694, 630), (702, 594), (682, 556)), 33, S[::-1], 25, step=0.8, thick=11)


def tail(p, cols, T):
    for i, (r, t, h, x0, x1) in enumerate(T):
        a, b = np.array(I(r)[0], float), np.array(I(t)[0], float)
        plume(p.d, f"tail{i}", "tail", [p.at(*(a + (b - a) * q + np.array([0, 10]) * 4 * q * (1 - q)), x0 + (x1 - x0) * q) for q in np.linspace(0, 1, 5)], h * p.u, cols[i % len(cols)], (1, -0.4, 0.3), ROUND, 15 * p.u, 5)


def skin(p, H, upper, light, low, edge=690):
    def f(P, D):
        x, px, py = p.seen(P); hd = np.linalg.norm((P - H.o) / p.u, axis=1) < 108
        D = mix(D, light, hd * smoothstep(320, 250, py) * 0.7)
        D = mix(D, low, (~hd) * smoothstep(edge - 10, edge + 8, py + 9 * np.sin(px / 17) + 6 * np.sin(x / 11)))
        return mix(D, low, (~hd) * smoothstep(-30, 20, px - (1024 - 560) + 0) * smoothstep(610, 560, py) * smoothstep(400, 440, py) * 0.35)          # the pouch's shade on neck and breast
    return f


def hold(p, H, top, foot):
    """How much of the neck goes with the head: all of it at the skull, none where it leaves the body."""
    return lambda P: np.where(np.linalg.norm((P - H.o) / p.u, axis=1) < 100, 1.0, smoothstep(foot, top, p.seen(P)[2]))


def slack(p, H, depth):
    """How much of the pouch goes with the bill: all of it at its edge, less the deeper it hangs, so that it stays before the
    breast when the head swings down."""
    def f(P):
        q = (P - H.o) @ H.M / H.s; return 1 - 0.72 * smoothstep(0.25 * depth, depth, -q[:, 2] + 0.25 * q[:, 1])
    return f


def pelireed(src, out_path):
    k = Kit(src, coat="fur"); p = Picture(k, U, X0, GROUND, YAW)
    trunk(p, NECK, BODY, LOW); H = head(p)
    F = Fur(k, 0.0066, 5, seed=8)
    breast(p, F, BODY, LOW); cuffs(p, F, (LOWDK, LOW)); crest(p); wing(p); raised(p)
    T = [look([(0, SHADE), (0.4, c), (1, e)], shade=0.1) for c, e in ((SHADE, BODY), ("#D3E3D4", BODYLT))]
    tail(p, T, (((704, 606), (760, 488), 27, -10, -34), ((716, 612), (816, 452), 31, 0, 0), ((724, 624), (836, 508), 28, 10, 30), ((712, 604), (790, 474), 27, -4, -54), ((726, 634), (828, 550), 25, 14, 50)))
    feet(p, FOOT, FOOTDK, FOOTLT)
    for r, (y, a0, a1, n, L, c) in enumerate(((60, -170, 170, 13, 46, SHADE), (86, -176, 176, 10, 44, SHADE))):                        # the nape's torn edge under the reeds
        av.hood(F, H, f"nape{r}", ((y, a0, a1, n, L * p.u, 18 * p.u, 0.3, 0.6, BODY),), (90, 102, 84), flick=0.2, wild=0.5, sharp=1.1, sway=0.2, ridge=0.12, per=4, m=6)
    m.build(k, skin(p, H, BODY, BODYLT, LOW), voxel=0.0066, smooth=5, band=0.01, wband=0.04)
    E = av.eye_places(k, H, (62, -70, 22), (0.66, -0.74, 0.1))
    eye = av.round_eye([(0, "#7A5236"), (0.5, IRIS), (1, "#2E1C14")], INK, INK, at=(-0.04, 0.0), size=0.5, glint=((-0.3, 0.3, 0.22), (0.22, -0.34, 0.12)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (23 * p.u, 20 * p.u), CUT, eye, BODY, INK, rimwide=1.2, shut=1.05, line=0.17, rings=24, segs=72))
    ease(k, hold(p, H, 350, 540)); ease(k, slack(p, H, 230), "jaw")
    k.export(out_path)


if __name__ == "__main__":
    pelireed(*args())
