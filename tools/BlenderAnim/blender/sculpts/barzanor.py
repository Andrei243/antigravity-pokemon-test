# Barzanor, the great white stork (Carpathia No. 10026), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py), on the frame of the long-legged birds (starcel.py) and with Barzlet's twigs (barzlet.py), both through
# sibling; its spread wings are the birds' frame's (acvilet.py, Wing):
#   blender --background --factory-startup --python sculpts/barzanor.py -- <the export's Barzanor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10026-Barzanor.jpg) and its brief (CP-dex-1, "26. Barzanor: the great
# white stork"): the chick grown stately: a white stork in mid-dance on one long red leg, the other lifted with its toes
# hanging; its long neck bent in an S, a small head thrown up with the long red bill open to clatter; on its head, tipped back
# like a crown, a wreath of woven twigs with a few leaves still on them; its wings raised at the wrist and falling from there,
# white over lilac shade, to long black fingers; grey streaks that run in points down its breast; a short white tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

Z = sibling("barzlet")
W, C, av, m, gl, Fur, look, plume, mix, I, wisps, stand, hung = Z.W, Z.C, Z.av, Z.m, Z.gl, Z.Fur, Z.look, Z.plume, Z.mix, Z.I, Z.wisps, Z.stand, Z.hung
Picture, ROUND, LEAF, FINGER, WISP, UP = Z.Picture, Z.ROUND, Z.LEAF, Z.FINGER, Z.WISP, Z.UP

WHITE, SHADE, SHADEDK, GREY, GREYDK, BLACK, BLACKLT = "#E5E7E6", "#BDBBC8", "#A19FB0", "#A2A3A3", "#86878A", "#22242A", "#3C404A"
RED, REDLT, REDDK, SHIN, SHINDK, CLAWC, INK, LEAFC = "#CC4244", "#E06058", "#9C2F36", "#C24F4C", "#93363A", "#6E3034", "#16181C", "#7C8458"
STREAK = ((0, 0.02), (0.2, 0.4), (0.46, 1), (0.66, 0.84), (0.84, 0.44), (0.95, 0.14), (1, 0.01))
U, X0, GROUND, YAW = 0.00127, 524, 935, 13
BIG = 1.22                                                              # the head over the picture's, to be found at the game's size


def trunk(p):
    p.ball("body", 500, 456, (86, 142, 84), WHITE, "body", rot=(-24, 0, 0))
    p.ball("breast", 584, 440, (76, 74, 90), WHITE, "body", rot=(-14, 0, 0))
    p.ball("rump", 416, 520, (46, 62, 42), WHITE, "tail", rot=(-24, 0, 0))
    N = ((592, 436, 70), (612, 376, 50), (604, 312, 41), (578, 252, 37), (570, 200, 38)); p.d.add("neck", tube([p.at(a, b) for a, b, _ in N], [r * p.u for _, _, r in N]), WHITE, "head")
    p.d.add("neckroot", tube([p.at(a, b) for a, b, _ in N[:2]], [73 * p.u, 53 * p.u]), WHITE, "body")
    for s, b, L in ((1, "R", ((478, 500), (470, 560), (456, 606))), (-1, "L", ((536, 500), (534, 556), (524, 602)))):
        p.d.add(f"thigh{b}", tube([p.at(*q, x * s) for q, x in zip(L, (44, 46, 46))], [r * p.u for r in (52, 38, 20)]), WHITE, f"leg{b}")


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(574, 182)), -21, 36, p.u * BIG)
    k.add("skull", H.put(ell((0, 2, 0), (34, 46, 33))), WHITE, "head")
    k.add("muzzle", H.put(ell((0, -34, -2), (20, 22, 19))), WHITE, "head")
    # the bill, long and straight, open to clatter: its lower half on the jaw's own bone
    av.beak(H, k, "beak", [(0, -32, 4), (0, -80, 8), (0, -140, 13), (0, -196, 18)], [17.5, 13.5, 8, 1.2], [(0, REDDK), (0.2, RED), (0.6, REDLT), (1, RED)], wide=0.86)
    av.beak(H, k, "beaklow", [(0, -30, -11), (0, -78, -21), (0, -132, -31), (0, -182, -38)], [14, 10.5, 6.5, 1.2], [(0, REDDK), (0.25, "#B83A3E"), (0.7, RED), (1, RED)], wide=0.9, bone="jaw")
    k.add("throat", outward(H.put(tube([(0, -26, -5), (0, -58, -6), (0, -84, -7)], [11, 7.5, 1.5], seg=10, per=4))), "#6E1E26", "head", fuse=False, surface="skin")
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((12 * s, -66, 11), (1.6, 9, 2.2), rot=(-4, 0, 0), sub=2)), "#6E1E26", "head", fuse=False, surface="shell")
    return H


def crown(p, H):
    """The wreath of twigs, tipped back over the crown of the head."""
    k = p.k; a = math.radians(13); c = np.array([0, 9, 36.0]); e2, e3 = np.array([0, math.cos(a), -math.sin(a)]), np.array([0, math.sin(a), math.cos(a)]); R, r = 41, 21
    def at(t, v, off=0.0):
        q = math.tau * (v - 0.08); rr = R + (r + off / H.s) * math.cos(q); return H.at(*(c + np.array([math.sin(t) * rr, 0, 0]) - e2 * math.cos(t) * rr * 1.12 + e3 * (r + off / H.s) * 0.95 * math.sin(q)))
    add = p.w.add
    P = [at(t, 0.08) * 0 + H.at(*(c + np.array([math.sin(t) * R, 0, 0]) - e2 * math.cos(t) * R * 1.12)) for t in np.linspace(0, math.tau, 25)[:-1]]
    from sculptkit import loop
    add("wreath", loop(P, r * 0.92 * H.s, seg=12, per=2), Z.NESTDK, "head", fuse=False, surface="wood")
    add("wreathtop", outward(H.put(ell(c + e3 * 4, (R, R * 1.1, 12), rot=(-13, 0, 0), sub=3))), Z.NESTDK, "head", fuse=False, surface="wood")
    Z.weave(add, at, 54, 126, 4.6 * H.s, "head", v=(-0.12, 0.72), sweep=(60, 150), loose=0.4, wander=0.34, fly=4.0)
    for i, (t, v, L, up, lf) in enumerate(((3.5, 0.3, 26, 12, 1), (2.7, 0.2, 24, 4, 1), (4.3, 0.24, 22, 14, 0), (1.9, 0.3, 22, 16, 1), (0.9, 0.34, 20, 18, 0), (5.3, 0.36, 22, 20, 1), (3.1, 0.05, 26, -14, 1), (0.2, 0.36, 16, 18, 0))):        # ends that stick out, some with a leaf
        b = at(t, v); e = at(t + 0.2, v, L * H.s) + UP * up * H.s; mid = (b + e) / 2 + UP * 2 * H.s
        add(f"stick{i}", outward(tube([b, mid, e], [3.6 * H.s, 3.2 * H.s, 2 * H.s], seg=6, per=3)), Z.TWIGS[(i * 2) % 7], "head", fuse=False, surface="wood")
        if lf:
            d = unit(*(e - mid)); plume(p.w, f"leaf{i}", "head", [e - d * 3 * H.s, e + d * 7 * H.s + UP * 3 * H.s, e + d * 19 * H.s], 7 * H.s, look([(0, "#69704A"), (1, LEAFC)]), (0.3, -0.5, 0.8), LEAF, 3 * H.s, surface="leaf")


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); q = (P - H.o) @ H.M / H.s; hd = np.linalg.norm(q, axis=1) < 52
        t = np.arctan2(np.abs(x), (px - 560))
        D = mix(D, SHADE, (~hd) * smoothstep(470, 560, py + 0.2 * (520 - px)) * 0.9)
        D = mix(D, SHADE, (~hd) * (py < 420) * smoothstep(600, 560, px + (py - 312) * 0.05) * smoothstep(250, 330, py) * 0.6 * (px > 520))
        return mix(D, GREYDK, hd * 0.75 * np.exp(-(((np.abs(q[:, 0]) - 24) / 14) ** 2 + ((q[:, 1] + 22) / 22) ** 2 + ((q[:, 2] - 4 + 0.22 * (q[:, 1] + 20)) / 6.5) ** 2)))
    return f


def feathers(p, F, H):
    w = dict(flick=0.14, wild=0.4, sway=0.09)
    # grey streaks that run down the breast in points, over white
    G = [look([(0, c), (0.6, c), (1, e)], shade=0.1) for c, e in ((GREY, "#8E9092"), ("#B5B6B6", GREY), (WHITE, WHITE))]
    rs = np.random.RandomState(26)
    for r, (px, f0, b0, rx, n, L, h) in enumerate(((606, 486, 490, 74, 11, 84, 13), (612, 444, 448, 70, 11, 84, 13), (616, 404, 404, 60, 9, 78, 12.5), (614, 362, 360, 50, 8, 70, 11), (606, 322, 320, 44, 7, 58, 9.5))):
        a = np.linspace(-86 + 6 * (r % 2), 86 - 6 * (r % 2), n); line = p.ring(px, f0, b0, rx, rx, a[0], a[-1], n)
        for i, q in enumerate(line):
            c = 2 if abs(a[i]) > 74 or rs.uniform() < 0.24 else int(rs.uniform() < 0.4)
            if c == 2 and r > 1:
                continue
            p.lock(F, f"streak{r}_{i}", q + UP * rs.uniform(-20, 20) * p.u, (0.12 * math.sin(math.radians(a[i])), 0.12, -1), L * rs.uniform(1.1, 1.75), h * 0.8, G[c], "body" if r < 3 else "head", STREAK, flick=0.03, lift=0.02, sink=0.9, thick=5)
    back = lambda px, py, r, t=0.5: [p.d.out(p.at(px, py) + np.array([x * r, 0, -abs(x) ** 2 * r * t]) * p.u) for x in np.linspace(-1, 1, 11)]
    for r, (px, py, wd, n, L, c) in enumerate(((396, 456, 40, 5, 56, SHADE), (428, 420, 54, 6, 56, WHITE), (464, 390, 66, 6, 56, "#D9D9DE"), (502, 368, 70, 7, 54, WHITE), (540, 360, 62, 6, 46, "#E0E0E4"))):
        p.fall(F, f"mantle{r}", back(px, py, wd), (0, 1, -0.5), n, L, 30, c, "body", **w)
    for s, b in ((1, "R"), (-1, "L")):
        for i, (a, b_, y, L, h) in enumerate(((520, 540, 0.7, 60, 17), (488, 552, 0.8, 58, 17), (548, 514, 0.5, 62, 17), (514, 520, 0.7, 62, 17), (480, 528, 0.9, 60, 17))):
            p.lock(F, f"flank{b}{i}", p.at(a, b_, 86 * s), (0.08 * s, y, -1), L, h, [look([(0, SHADEDK), (0.6, SHADE), (1, "#D3D2DB")], shade=0.1), look([(0, SHADE), (0.6, "#D0CFD9"), (1, WHITE)], shade=0.1)][i % 2], "body", W.TEAR, flick=0.03, own=True)
        px = 460 if s > 0 else 528
        for r, (py, R, n, L, c) in enumerate(((598, 23, 6, 32, SHADE), (564, 36, 7, 40, "#DEDEE3"), (522, 48, 8, 44, WHITE))):
            line = [p.d.out(p.at(px + r * 6, py, 46 * s) + np.array([s * math.cos(a) * R, math.sin(a) * R, 0]) * p.u) for a in np.radians(np.linspace(-170, 175, 15))]
            p.fall(F, f"cuff{b}{r}", line, (0.05 * s, 0.05, -1), n, L, 20, c, f"leg{b}", lift=2 * p.u, ridge=0.16, **w)


def wings(p):
    w = av.Wing(p.d, p.at(530, 392) + np.array([64, 0, 0]) * p.u, p.u, sweep=8, lift=-4, cup=0.34, lean=0.1, stretch=0.93)
    B = [look([(0, "#17181C"), (0.5, c), (1, e)], heart=[(0, BLACK), (0.6, "#4A4F5B"), (1, BLACKLT)], shade=0.25) for c, e in ((BLACK, BLACKLT), ("#1C1E24", "#30343D"))]
    L1 = [look([(0, SHADEDK), (0.5, c), (1, e)], shade=0.12) for c, e in ((SHADE, "#D5D4DE"), ("#B2B0BF", "#C9C8D4"))]; W1 = [look([(0, SHADE), (0.35, c), (1, WHITE)], shade=0.1) for c in (WHITE, "#DFDFE4")]
    w.row("quill", 11, [(16, -16, -98, 146, 40), (70, 6, -94, 190, 42), (130, 56, -91, 236, 44), (186, 104, -89, 270, 46), (222, 126, -87, 292, 46)], B, FINGER, step=0.0011, bow=0.05, thick=0.013)
    w.row("finger", 6, [(238, 134, -88, 352, 44), (262, 134, -80, 384, 44), (286, 124, -72, 400, 42), (304, 110, -64, 396, 41), (318, 92, -56, 366, 38)], B[::-1], FINGER, step=0.0016, bow=0.07, thick=0.014)
    w.row("shadefall", 13, [(12, 6, -98, 92, 44), (86, 44, -94, 112, 46), (166, 112, -90, 134, 48), (234, 150, -84, 158, 48), (288, 142, -72, 176, 46), (314, 110, -60, 170, 40)], L1, ROUND, off=0.013, faces=(1, -1), thick=0.011)
    w.row("whitefall", 11, [(10, 18, -98, 58, 42), (86, 66, -92, 70, 46), (164, 136, -88, 90, 48), (230, 170, -80, 118, 48), (278, 152, -68, 132, 46), (300, 124, -56, 124, 40)], W1, ROUND, off=0.0215, faces=(1, -1), thick=0.011)
    w.row("small", 9, [(4, 30, -90, 40, 42), (90, 88, -80, 44, 44), (166, 158, -76, 54, 46), (226, 182, -62, 70, 44), (262, 166, -48, 72, 40)], W1[::-1], ROUND, off=0.028, faces=(1, -1), thick=0.01)
    w.arm("arm", [(-34, -24), (28, 26), (84, 66), (136, 118), (178, 158), (220, 170), (262, 146)], [50, 36, 28, 24, 22, 19, 7], WHITE)


def tail(p):
    S = [look([(0, SHADEDK), (0.5, c), (1, e)], shade=0.12) for c, e in ((SHADE, "#D3D2DC"), ("#B4B2C1", "#C8C7D3"))]
    wisps(p, "tail", "tail", [(((432, 530), (386, 574), (330, 616)), 21, (6, 10)), (((438, 540), (398, 592), (346, 646)), 21, (-10, -14)), (((444, 546), (412, 602), (376, 652)), 20, (18, 24)), (((428, 520), (378, 552), (324, 586)), 19, (-22, -30)), (((452, 546), (430, 596), (406, 636)), 18, (-26, -34)), (((430, 512), (392, 536), (346, 560)), 18, (24, 32))], S, shape=FINGER, tilt=5, thick=10)


CUT = [(-1.0, -0.2), (-0.56, 0.24), (0.0, 0.56), (0.5, 0.62), (1.0, 0.36), (1.06, 0.0), (0.8, -0.46), (0.4, -0.72), (-0.1, -0.78), (-0.6, -0.6)]


def barzanor(src, out_path):
    k = Kit(src, coat="fur"); p = Picture(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p); crown(p, H)
    F = Fur(k, 0.0078, 4, seed=26)
    feathers(p, F, H); wings(p); tail(p)
    r = (14, 20, 13, 15)
    stand(p, "shin", "R", 46, (458, 596), (436, 698), 468, r, SHIN, CLAWC, L=88, toe=12, claw=27, plates=6, plate=SHINDK, turn=8)
    hung(p, "shin", "L", 46, (526, 590), (498, 672), (612, 784), r, [(((604, 812), (606, 850), (600, 880)), 16), (((622, 814), (634, 852), (624, 892)), -2), (((636, 806), (650, 838), (644, 876)), -20), (((594, 796), (584, 812), (586, 828)), 0)], 11.5, SHIN, CLAWC, claw=24, plates=5, plate=SHINDK)
    m.build(k, skin(p, H), voxel=0.0078, smooth=4, band=0.008, wband=0.035)
    E = av.eye_places(k, H, (24, -24, 6), (0.82, -0.56, 0.1))
    eye = av.round_eye([(0, "#5A6068"), (0.5, "#3A3E45"), (1, INK)], INK, INK, at=(-0.08, 0.0), size=0.5, glint=((-0.34, 0.2, 0.24), (0.26, -0.36, 0.12)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (13.5 * H.s, 12.5 * H.s), CUT, eye, WHITE, INK, rimwide=1.24, shut=1.05, line=0.18, rings=24, segs=72))
    k.export(out_path)


if __name__ == "__main__":
    barzanor(*args())
