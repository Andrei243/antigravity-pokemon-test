# Liliacel (Carpathia No. 10139), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/liliacel.py -- <the export's Liliacel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10139-Liliacel.jpg) and its brief: a small brown bat HANGING HEAD
# DOWN. Two bony feet at the top, their hooked toes gripping, a tuft of tail between them; its wings wrapped about it,
# the one crossed over the other, each a skin stretched on long fingers that fan out from a wrist low beside the head,
# with a hooked thumb there; below, a round furry head upside down, a pug's nose between two fat lips, small black eyes;
# and hanging from it two huge round ears, their insides lit in pale violet, which is what it is known by.
#
# The skeleton is a bat's standing upright: its head joint is at the height of the neck here, so the head swings from its
# own root; the ears hang from the head, the feet hold still with the body, and the wings take a small share of theirs, so
# that the wrap breathes and never opens. Laid out on the picture: at(px, py) is a place of it.
# liliacon.py takes from here the line's ear (dish) and its colours through sibling("liliacel").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

hz = sibling("hatzlet")
lu, m = hz.lu, hz.m
Frame, Fur, loft, mix, ramp, build, tint, Turn = hz.Frame, hz.Fur, hz.loft, hz.mix, hz.ramp, hz.build, hz.tint, hz.Turn

FUR, FURLIGHT, FURDARK = "#5C4640", "#70574D", "#453430"
WING, WINGD, WINGL, RIB = "#574846", "#3F3432", "#6A5955", "#7A5F50"
NOSE, NOSELIT, NOSTRIL = "#7A5F56", "#927468", "#2C1D1C"
EARRIM, GLOW, GLOWHEART, SWIRL, EARGLOW = "#7A5D4F", "#B49CF2", "#EDBBF6", "#7F5CBE", "#8468D8"
CLAW, EYEINK, GLINT = "#54464A", "#120D0F", "#FFFFFF"

U, YAW, VOXEL = 0.00055, 22, 0.0046
T = Turn(YAW)
MID = 0.0055


def at(px, py):
    """A place of the picture: how far across and how high."""
    return (px - 515) * U, 0.49 - (py - 85) * U


# the wrap, by height: half its width, half its depth
HZ = [0.17, 0.212, 0.278, 0.347, 0.4, 0.449, 0.47]
HW = [0.092, 0.103, 0.104, 0.075, 0.052, 0.022, 0.016]
HD = [0.074, 0.08, 0.082, 0.068, 0.05, 0.026, 0.02]


def on(th, z, lift):
    """The wrap's surface at angles round it (nought ahead, toward +X), heights and lifts, before the turn."""
    w, d = np.interp(z, HZ, HW) + lift, np.interp(z, HZ, HD) + lift
    return np.stack([MID + w * np.sin(th), -d * np.cos(th), z], -1)


def pic(px, py, lift=0.0):
    """A place of the picture as (angle, height, lift) on the wrap; one that stands out past its side is lifted off it."""
    x, z = at(px, py); w = np.interp(z, HZ, HW); q = (x - MID) / (w + lift)
    return (math.asin(max(-1, min(1, q))), z, lift + max(0.0, abs(x - MID) - w - lift) * 1.0)


def rnd(deg, py, lift=0.0):
    return (math.radians(deg), at(0, py)[1], lift)


def wrap(rays, hem, billow, lift, per=14, nu=26, thick=0.0045):
    """A wing's skin wound about the body over rays that fan out from the wrist (each places of pic or rnd). Gives the
    shape, how far out each point lies, over which gap, which face, and each ray's own line on the surface."""
    A = 0.1; R = np.stack([spline(np.array(r, float) * (A, 1, 1), n=61) for r in rays]); n = len(R); nv = per * (n - 1) + 1
    g = np.linspace(0, n - 1, nv); i = np.minimum(g.astype(int), n - 2); f = g - i; us = np.linspace(0.02, 1, nu); G = np.zeros((nu, nv, 3))
    h, b = np.array(hem, float)[i], np.array(billow, float)[i]
    for a, u in enumerate(us):
        q = u * (1 - h * np.sin(np.pi * f) ** 0.8)
        s = np.stack([np.stack([np.interp(q * 60, np.arange(61), r[:, c]) for c in range(3)], -1) for r in R])
        p = s[i, np.arange(nv)] * (1 - f)[:, None] + s[i + 1, np.arange(nv)] * f[:, None]
        G[a] = on(p[:, 0] / A, p[:, 1], p[:, 2] + lift + b * np.sin(np.pi * f) * math.sin(math.pi * min(1, u * 0.7 + 0.06)))
    uu, gg = np.meshgrid(us, g, indexing="ij")
    V, F = sheet(lambda a, c: G, nu, nv, thick)
    L = [on(r[:, 0] / A, r[:, 1], r[:, 2] + lift + 0.0015) for r in R]
    return T.put(outward((V, F))), np.tile(uu.ravel(), 2), np.tile(gg.ravel(), 2), np.repeat([1, -1], nu * nv), [T.put((l, []))[0] for l in L]


def dish(k, name, bone, root, d, L, w, face, wide, tones, look, glow, share=None, cup=0.4, bend=0.0, thick=0.09, rim=0.8, foot=0.1, top=0.93, lean=0.0, nu=30, nv=25, blunt=0.6):
    """
    The line's ear: a great cupped leaf, coat behind and on its rim, lit within. root, d (its length L along it), w its half
    width, face: which way it opens; wide: its half width along it as shares of w (from foot to end); lean: how much
    fuller its first side is; bend: how far its end falls back; blunt: from where along it the end is rounded off; tones:
    coat, rim; look(u, v): the lining's colours, u from foot to end, v across; rim: how much of the width the lining takes.
    Gives the lining as a function of its u and v and how far off it: lines are laid on it so.
    """
    root, d = np.array(root, float), unit(*d); fc = np.array(face, float); fc = unit(*(fc - d * (fc @ d))); ac = np.cross(d, fc)
    E = spline([(i / (len(wide) - 1), x, 0) for i, x in enumerate(wide)], n=81)
    W = lambda u: np.interp(u, E[:, 0], np.maximum(E[:, 1], 0.0)) * w * np.sqrt(np.maximum(1 - (np.maximum(u - blunt, 0) / (1.0001 - blunt)) ** 2, 0))
    def leaf(u0, u1, g, off):
        def f(a, b):
            u = u0 + (u1 - u0) * np.asarray(1 - (1 - a) ** 1.4); v = (2 * b - 1); x = v * W(u) * g * (1 + lean * v)
            depth = cup * w * ((x / w) ** 2 - 0.62) * smoothstep(-0.02, 0.35, u) - bend * L * np.maximum(u, 0) ** 2 + cup * w * 0.5 * smoothstep(0.75, 1.02, u)
            return root + d * (L * u)[..., None] + ac * x[..., None] + fc * (depth + off)[..., None]
        return f
    V, Q = outward(sheet(leaf(-0.06, 1.0, 1, 0), nu, nv, thick * w)); q = (V - root) @ fc
    C = np.tile(srgb(tones[0]), (len(V), 1)); face_ = np.repeat([1, 0], nu * nv)
    if ((V[:nu * nv] - V[nu * nv:]) @ fc).mean() < 0:
        face_ = 1 - face_
    tint(k, name, (V, Q), mix(C, tones[1], face_ * 1.0), bone, share=share)
    a, b = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    V, Q = outward(sheet(leaf(foot, top, rim, thick * w * 0.62), nu, nv, thick * w * 0.3))
    C = look(foot + (top - foot) * (1 - (1 - a.ravel()) ** 1.4), 2 * b.ravel() - 1)
    tint(k, name + "lit", (V, Q), np.tile(C, (2, 1)), bone, share=share, glow=glow)
    return lambda u, v, off=0.0: leaf(0, 1, rim, thick * w * 0.77 + off)(1 - (1 - np.asarray(u, float)) ** (1 / 1.4), (np.asarray(v, float) + 1) / 2)


def ends(k, tag, L, r, colour, claw, bone, clawl, seg=9):
    """A long thin toe through L with a hooked claw at its end."""
    P = spline(L, n=9); k.add(tag, tube(P, np.interp(np.linspace(0, 1, 9), [0, 0.3, 0.5, 0.7, 1], [1.05, 0.9, 1.05, 0.9, 0.85]) * r, seg=seg, per=1), colour, bone)
    return P


def liliacel(src, out):
    k = Kit(src, coat="fur"); X = tuple(T.way(1, 0, 0)); back = T.way(0, 1, 0)
    # the body inside its wrap, and the tail's tuft between the feet
    k.add("core", loft([(T(MID, 0.004, z), w * 0.8, d * 0.82, d * 0.95) for z, w, d in ((0.17, 0.07, 0.066), (0.212, 0.088, 0.074), (0.278, 0.094, 0.08), (0.347, 0.068, 0.064), (0.4, 0.045, 0.048), (0.428, 0.028, 0.032))], back, side=X, seg=26), FUR, "body")
    # the legs, and the feet that hold on: a bony shank, three toes that climb, part and hook over
    for s, pts, toes in ((-1, ((512, 235), (503, 190), (492, 156), (484, 136)), (((482, 136), (458, 122), (459, 107), (455, 101)), ((484, 134), (476, 110), (478, 94), (468, 91)), ((487, 135), (490, 112), (497, 99), (507, 97)))),
                         (1, ((532, 235), (541, 190), (552, 156), (560, 136)), (((562, 136), (582, 120), (582, 105), (586, 99)), ((560, 134), (566, 110), (562, 94), (571, 90)), ((556, 135), (550, 112), (543, 99), (533, 97))))):
        P = [T(at(*p)[0], y, at(*p)[1]) for p, y in zip(pts, (0.006, -0.002, -0.004, -0.004))]
        k.add(f"shank{s}", tube(P, [0.0125, 0.0098, 0.0076, 0.0108], seg=14), FUR, "body")
        for i, L in enumerate(toes):
            Q = [T(at(*p)[0], y, at(*p)[1]) for p, y in zip(L, (-0.004, -0.012 - 0.003 * (i == 1), -0.013, -0.017))]
            k.add(f"toe{s}{i}", outward(tube(Q[:3], [0.0062, 0.0042, 0.0056, 0.0042, 0.0048], seg=10, per=6)), FURDARK, "body", fuse=False)
            a, b = np.array(Q[2]), np.array(Q[3]); e = b - a
            k.add(f"hook{s}{i}", outward(tube([a - unit(*e) * 0.002, a + e * 0.7 + (0, 0, 0.004), a + e * 1.6 - (0, 0, 0.003)], [0.0048, 0.0036, 0.0005], seg=8, per=4)), CLAW, "body", fuse=False, surface="shell")

    # the head, upside down: its own measures, z toward the crown
    hx, hz_ = at(545, 645); F = Frame(k, T(hx, -0.022, hz_), 0.0655, yaw=YAW + 13, pitch=4, roll=180)
    F.add("skull", ell((0, 0.02, 0.06), (1.0, 0.98, 0.95)), FUR); F.add("nape", ell((-0.1, 0.12, -0.55), (0.92, 0.85, 0.8)), FUR)
    F.add("snout", ell((0, -0.72, -0.42), (0.52, 0.42, 0.42)), FUR)
    F.add("lip", ell((0.33, -0.98, -0.5), (0.34, 0.27, 0.245), rot=(0, 24, -16)), NOSE, both=True)
    F.add("chin", ell((0, -0.84, -0.77), (0.3, 0.26, 0.17)), NOSE)
    F.add("nose", ell((0, -1.2, -0.22), (0.2, 0.19, 0.2)), NOSELIT); F.add("nosewing", ell((0.2, -1.17, -0.2), (0.15, 0.17, 0.17)), NOSELIT, both=True)
    fur = Fur(k, VOXEL, 3, 7)

    # the wings: A over B, each wound on its own fingers from a wrist beside the head
    TOP, BACK = 0.449, 0.0
    wa, wb = pic(368, 588, 0.012), pic(708, 596, 0.008)
    A = [[wa, rnd(-100, 520, .004), rnd(-138, 430, 0), rnd(-158, 330, 0)], [wa, pic(338, 480, .003), pic(362, 370, .002), pic(428, 255, .002), pic(492, 162, .001)],
         [wa, pic(388, 480, .002), pic(436, 370, .002), pic(520, 268, .002)], [wa, pic(440, 458, .003), pic(512, 372, .003), pic(662, 344, .004)],
         [wa, pic(456, 500, .003), pic(556, 437, .003), pic(714, 458, .006)], [wa, pic(462, 532, .003), pic(562, 489, .004), pic(655, 498, .008), pic(756, 578, .012)]]
    B = [[wb, rnd(100, 520, .004), rnd(138, 430, 0), rnd(158, 330, 0)], [wb, pic(722, 480, .003), pic(690, 370, .002), pic(616, 255, .002), pic(553, 160, .001)],
         [wb, pic(690, 480, 0), pic(630, 360, 0), pic(520, 272, 0)], [wb, pic(660, 490, 0), pic(590, 400, 0), pic(470, 380, 0)], [wb, pic(660, 560, .002), pic(612, 512, 0), pic(520, 470, 0)], [wb, pic(640, 548, .004), pic(592, 520, .001), pic(505, 528, 0)]]
    for tag, rays, lift, hem, s in (("B", B, 0.004, (0.1, 0.05, 0, 0.0, 0.0), 1), ("A", A, 0.0125, (0.1, 0.05, 0.13, 0.16, 0.13), -1)):
        shp, u, g, f, lines = wrap(rays, hem, (0.004, 0.006, 0.006, 0.006, 0.005), lift)
        w = np.abs(np.sin(np.pi * g)); c = np.tile(srgb(WING), (len(u), 1))
        c = mix(c, WINGL, 0.75 * smoothstep(0.5, 1, w) * smoothstep(0.2, 0.6, u) * smoothstep(0.98, 0.8, u)); c = mix(c, WINGD, 0.75 * smoothstep(0.5, 0.0, w) * smoothstep(0.1, 0.4, u)); c = mix(c, WINGD, 0.6 * smoothstep(0.55, 0.05, u))
        share = lambda P, b="wingR" if s > 0 else "wingL": (lambda e: {"body": 1 - e, b: e})(0.17 * smoothstep(0.02, 0.1, s * T.back(P)[:, 0]) * smoothstep(0.45, 0.3, P[:, 2]))
        tint(k, f"wing{tag}", shp, c, "body", share=share, surface="leather")
        for i, l in enumerate(lines):
            if tag == "B" and i == 2 or i == 2:
                continue
            n = len(l); r = np.interp(np.linspace(0, 1, n), [0, 0.1, 0.55, 1], [0.0078, 0.0064, 0.005, 0.0022]) * (1.15 if i == 1 else 1)
            V, Q = outward(tube(l[::3], r[::3], seg=9, per=1)); tint(k, f"rib{tag}{i}", (V, Q), np.tile(srgb(RIB), (len(V), 1)), "body", share=share)
        # the wrist, and its hooked thumb
        c0 = T.put((on(np.array([rays[0][0][0]]), np.array([rays[0][0][1]]), np.array([rays[0][0][2] + lift])), []))[0][0]
        shp = ell(c0, (0.0125, 0.0115, 0.0155), sub=3); tint(k, f"wrist{tag}", shp, np.tile(srgb(RIB), (len(shp[0]), 1)), "body", share=share)
        off = lambda *d: c0 + np.array(d) @ T.M.T
        th = [off(0.001 * s, -0.004, -0.006), off(0.003 * s, -0.007, -0.021), off(0.011 * s, -0.008, -0.031), off(0.022 * s, -0.006, -0.03)]
        V, Q = outward(tube(th, [0.008, 0.0066, 0.0044, 0.0006], seg=10, per=5)); tint(k, f"thumb{tag}", (V, Q), mix(np.tile(srgb(RIB), (len(V), 1)), CLAW, smoothstep(-0.021, -0.027, V[:, 2] - c0[2])), "body", share=share)

    # the ears, hung from the head: round, pale violet, lit
    hang = lambda b: (lambda P: (lambda e: {"head": 1 - e, b: e})(np.full(len(P), 0.1)))
    G, H, W_ = srgb(GLOW), srgb(GLOWHEART), srgb(SWIRL)
    def look(s):
        def f(u, v):
            v = v * s; c = mix(np.tile(G, (len(u), 1)), H, smoothstep(0.62, 0.1, np.hypot((u - 0.3) / 0.9, v * 0.62 + 0.05)))
            c = mix(c, "#9C80E6", 0.55 * smoothstep(0.55, 0.95, u))
            return c
        return f
    OVAL = (0.34, 0.74, 0.96, 1.06, 1.08, 1.05, 1.0, 0.95)
    for s, rt, tip, b in ((-1, (402, 640), (296, 916), "earL"), (1, (640, 652), (690, 922), "earR")):
        x, z = at(*rt); x1, z1 = at(*tip); r = T(x, -0.006, z); e = T(x1, -0.014, z1); d = e - r
        lay = dish(k, f"ear{s}", "head", r, d, np.linalg.norm(d), 0.056, T.way(-0.16 * s, -1, 0.14), OVAL, (FUR, EARRIM), look(s), EARGLOW, share=hang(b), cup=0.55, rim=0.85, foot=0.05, top=0.99, thick=0.085, blunt=0.5)
        for j, (cu, cv, ru, rv, a0, a1, wd) in enumerate(((0.16, 0.02, 0.36, 0.62, -100, 100, 0.0026), (0.34, 0.06, 0.4, 0.86, -62, 40, 0.0024))):            # two folds of the shell, curled round its heart
            a = np.radians(np.linspace(a0, a1, 25)); P = lay(cu + ru * np.cos(a), s * (cv - rv * np.sin(a)), 0.0006)
            V, Q = outward(tube(P, np.sin(np.linspace(0.1, math.pi - 0.1, 25)) ** 0.55 * wd, seg=7, per=1)); tint(k, f"curl{s}{j}", (V, Q), np.tile(W_, (len(V), 1)), "head", share=hang(b))

    # fur: the brow's and cheeks' edge, the tufts before the ears, the hackles at the flanks, the tail's tuft
    for i, (p, d, n, L, c) in enumerate((([(-0.98, -0.2, 0.1), (-0.62, -0.5, 0.72), (0, -0.62, 0.86), (0.62, -0.5, 0.72), (0.98, -0.2, 0.1)], [(-0.5, 0.1, 0.9), (0, 0.1, 1), (0.5, 0.1, 0.9)], 9, 0.3, FURLIGHT), ([(-1.0, 0.1, 0.3), (-0.6, 0.0, 0.88), (0, 0.0, 1.05), (0.6, 0.0, 0.88), (1.0, 0.1, 0.3)], [(-0.5, 0.2, 0.9), (0, 0.2, 1), (0.5, 0.2, 0.9)], 10, 0.34, FURDARK),
                                         ([(-0.6, 0.9, -0.2), (-0.3, 0.98, 0.1), (0.3, 0.98, 0.1), (0.6, 0.9, -0.2)], [(-0.2, 0, 1), (0.2, 0, 1)], 7, 0.3, FUR))):
        fur.tier(f"brow{i}", [F.at(q) for q in p], [F.way(w) for w in d], n, L * F.g, 0.06 * F.g, c, "head", lift=0.0006, ridge=0.16, flick=0.2, wild=0.45, sway=0.3, thick=0.0014)
    for i, (z, a, n) in enumerate(((0.41, 100, 6), (0.375, 80, 7), (0.337, 72, 8), (0.298, 68, 8), (0.258, 66, 8), (0.22, 66, 8))):                        # the back's fur, that hangs toward the head
        th = np.radians(np.linspace(180 - a, 180 + a, 9)); L = T.put((on(th, np.full(9, z), np.full(9, -0.012)), []))[0]
        fur.tier(f"back{i}", L, (0, 0, -1), n, 0.03, 0.02, (FURLIGHT, FUR)[i % 2], "body", lift=0.0008, ridge=0.14, flick=0.08, wild=0.4, sway=0.2, thick=0.0016)
    for s in (1, -1):
        for j, (p, d, L, w, c) in enumerate((((0.86, -0.42, -0.2), (0.35, -0.4, 1), 0.62, 0.12, FUR), ((0.94, -0.3, -0.05), (0.7, -0.3, 1), 0.55, 0.11, FURDARK), ((0.8, -0.55, 0.0), (0.2, -0.25, 1), 0.45, 0.1, FURLIGHT), ((0.75, -0.6, -0.42), (0.6, -0.2, 0.7), 0.4, 0.09, FURLIGHT))):
            q = np.array([s, 1, 1]); fur.lay(f"tuft{s}{j}", F.at(p * q), F.way(d * q), L * F.g, w * F.g, c, "head", flick=0.12, free=0.6)
    for i, (px, py, a, L) in enumerate(((520, 236, 0, 0.034), (508, 232, -0.35, 0.026), (533, 232, 0.35, 0.026))):
        x, z = at(px, py); fur.lay(f"tail{i}", T(x, -0.026, z), T.way(a, -0.1, 1), L, 0.0085, (FURLIGHT, FUR, FUR)[i], "body", flick=0.0, free=0.8)
    for i, (px, py, s, y) in enumerate(((436, 262, -1, 0.012), (424, 288, -1, 0.02), (445, 236, -1, 0.016), (608, 262, 1, 0.012), (622, 290, 1, 0.02), (600, 238, 1, 0.016), (345, 585, -1, 0.03), (712, 600, 1, 0.03))):
        x, z = at(px, py); fur.lay(f"hackle{i}", T(x, y, z), T.way(0.55 * s, 0.1, 1 if py < 500 else 0.6), 0.03, 0.0066, FUR if i % 2 else FURDARK, "body", flick=0.12, free=0.8)
    # the nostrils, the mouth's line and the lips' whisker spots
    for s in (1, -1):
        for nm, L, r, c in (("nostril", ((0.05, -0.3), (0.12, -0.27), (0.13, -0.18)), 0.04, NOSTRIL), ("mouth", ((0.0, -0.4), (0.08, -0.6), (0.34, -0.74), (0.62, -0.62), (0.72, -0.42)), 0.026, NOSTRIL), ("fold", ((0.22, -0.12), (0.46, -0.2), (0.68, -0.3)), 0.02, FURDARK), ("spot0", ((0.36, -0.46), (0.4, -0.47)), 0.02, NOSTRIL), ("spot1", ((0.46, -0.56), (0.5, -0.57)), 0.018, NOSTRIL), ("spot2", ((0.3, -0.58), (0.34, -0.59)), 0.018, NOSTRIL)):
            P = []
            for x, z in (spline([(a, b, 0) for a, b in L], n=11)[:, :2] if len(L) > 2 else np.array(L)):
                h = fur.tree.ray_cast(hz.Vector(F.at((x * s, -2.2, z))), hz.Vector(F.way((0, 1, 0))))
                if h[0] is not None:
                    P.append(np.array(h[0]) + np.array(h[1]) * 0.006 * F.g)
            if len(P) > 1:
                k.add(f"{nm}{s}", tube(P, np.maximum(np.sin(np.linspace(0.25, math.pi - 0.25, len(P))), 0.3) ** 0.6 * r * F.g, seg=6, per=1), c, "head", fuse=False)

    def skin(P, C):
        q = F.back(P); hd = inside(np.linalg.norm(q, axis=1) - 1.5, 0.1); up = P[:, 2]
        A = C.copy()
        A = mix(A, FURLIGHT, 0.6 * hd * smoothstep(-0.2, -0.9, q[:, 1]) * smoothstep(-0.2, 0.2, q[:, 2]) * smoothstep(0.75, 0.3, q[:, 2]) * inside(np.abs(q[:, 0]) - 0.55, 0.25))
        for s in (1, -1):
            A = mix(A, FURDARK, 0.8 * inside(np.linalg.norm((q - (0.52 * s, -0.8, 0.03)) / (0.3, 0.5, 0.26), axis=1) - 1, 0.35))
        return mix(A, CLAW, 0.5 * smoothstep(0.462, 0.482, up))
    build(k, skin, voxel=VOXEL, smooth=3, band=0.004, wband=0.02)
    K_, W = srgb(EYEINK), srgb(GLINT)
    def look_(u, v):
        c = np.tile(K_, (len(u), 1)); c = mix(c, "#33262A", smoothstep(0.62, 0.95, np.hypot(u + 0.1, v + 0.2)) * (v < 0.2) * 0.9)
        c[np.hypot((u + 0.3) / 0.33, (v + 0.32) / 0.33) < 1] = W
        return c
    lu.eyes(k, F, (0.54, -0.8, 0.04), (0.5, -0.85, 0.05), (0.18, 0.18), sibling("iepurel").ROUND, look_, FUR, EYEINK, rim="#2A1C1C", rimwide=1.2, line=0.2, lift=0.0034, shut=1.1)
    k.export(out)


if __name__ == "__main__":
    liliacel(*args())
