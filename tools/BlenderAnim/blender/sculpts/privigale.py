# Privigale, the nightingale (Carpathia No. 10012), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py), on Acvilet's frame (acvilet.py, through sibling("acvilet")):
#   blender --background --factory-startup --python sculpts/privigale.py -- <the export's Privigale.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10012-Privigale.jpg) and its brief (CP-dex-1, "12. Privigale"): a
# singer in the middle of its song: slim and upright, the head thrown back and turned aside with the bill wide open, a pale
# brow over a dark round eye, a crest of thin feathers blown back to silver points; a great ruff over the breast, cream at
# the throat and silver at its hem, strewn with white; a speckled cream belly; wings raised like a singer's arms, russet,
# their long parted fingers barred and tipped dark or silver; long thin dark legs under feathered thighs; and the train,
# eight long plumes, russet with paired dark bars or all silver, that fall behind it, sweep round over the ground and curl
# up at their ends. (The rings of light its song draws in the picture are no part of it.)
#
# privigaletale.py builds it in another palette (PAL, handed to privigale as pal) and lights the silver feathers.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, outward, args, sibling

av = sibling("acvilet")
m, gl, Fur, Dress, look, plume, Wing, coat, hood, leg, beak, mix = av.m, av.gl, av.Fur, av.Dress, av.look, av.plume, av.Wing, av.coat, av.hood, av.leg, av.beak, av.mix
FINGER, ROUND, LEAF, UP = av.FINGER, av.ROUND, av.LEAF, av.UP

PAL = dict(brown="#B0703F", brownlt="#C98A55", browndk="#8A5230", cream="#F4E8C8", creamdk="#CDA884", blush="#EBB58C", rufflt="#F8F2DC", ruff="#C6CFD6", ruffdk="#9BA8B4", dot="#FFFFFF",
           rus="#A85A30", ruslt="#C47A44", rusdk="#7C3D22", dark="#43291E", silver="#D3DBE0", silverdk="#98A6B2", silverlt="#F0F4F6", spot="#7E6450",
           leg="#57463F", claw="#3A2D2A", beak="#54474A", beaklt="#7A6A6A", mouth="#8E3E36", tongue="#D9826E", ink="#160F0E", iris="#3A2018", glow=None)
U = 0.00104                                                            # the picture's pixels on the model
HEAD = ((0, -0.066, 0.757), -20, 27, 1.14)                             # where it is, thrown back, turned aside, its size
TRAIN = ((0, 0.35), (0.2, 0.6), (0.5, 0.86), (0.74, 1), (0.88, 0.82), (0.95, 0.5), (1, 0.03))


def trunk(k, c):
    k.add("body", ell((0, 0.02, 0.45), (0.088, 0.092, 0.142), rot=(-14, 0, 0)), c["brown"], "body")
    k.add("chest", ell((0, -0.045, 0.565), (0.107, 0.098, 0.105), rot=(-10, 0, 0)), c["ruff"], "body")
    k.add("rump", ell((0, 0.095, 0.41), (0.056, 0.085, 0.05), rot=(-28, 0, 0)), c["brown"], "tail")
    k.add("neck", tube([(0, -0.03, 0.62), (0, -0.052, 0.68), (0, -0.062, 0.73)], [0.078, 0.062, 0.058]), c["cream"], "head")
    for s, b, y in ((1, "R", 0.012), (-1, "L", -0.03)):
        k.add(f"thigh{b}", tube([(0.052 * s, 0.03, 0.4), (0.062 * s, y + 0.012, 0.33), (0.068 * s, y + 0.022, 0.262)], [0.062, 0.051, 0.026]), c["brown"], f"leg{b}")


def head(k, c):
    H = m.Head(*HEAD)
    k.add("skull", H.put(ell((0, 0.004, 0.0), (0.066, 0.075, 0.065))), c["brown"], "head")
    k.add("muzzle", H.put(ell((0, -0.056, -0.01), (0.034, 0.032, 0.031))), c["brown"], "head")
    beak(H, k, "beaklow", [(0, -0.05, -0.024), (0, -0.09, -0.05), (0, -0.124, -0.081)], [0.0215, 0.0145, 0.0012], [(0, c["beaklt"]), (1, c["beak"])], wide=0.95)
    beak(H, k, "beak", [(0, -0.052, -0.002), (0, -0.09, 0.009), (0, -0.126, 0.008), (0, -0.15, -0.008)], [0.0255, 0.019, 0.0115, 0.0012], [(0, c["beaklt"]), (0.4, c["beak"]), (1, c["claw"])], wide=0.88)
    k.add("mouth", outward(H.put(tube([(0, -0.044, -0.013), (0, -0.076, -0.021), (0, -0.098, -0.03)], [0.0205, 0.0125, 0.003], seg=12))), c["mouth"], "head", fuse=False, surface="shell")
    k.add("tongue", outward(H.put(tube([(0, -0.056, -0.03), (0, -0.086, -0.036), (0, -0.108, -0.045)], [0.008, 0.0075, 0.002], seg=8))), c["tongue"], "head", fuse=False, surface="shell")
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((0.0165 * s, -0.082, 0.014), (0.003, 0.0075, 0.0032), sub=2)), c["claw"], "head", fuse=False, surface="shell")
    return H


def skin(H, c):
    def f(P, C):
        x, y, z = P.T; q = (P - H.o) @ H.M / H.s; th = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); up = q[:, 2]; hd = (z > 0.655) & (np.linalg.norm(q, axis=1) < 0.098)
        turn = np.arctan2(np.abs(x), -(y - 0.02))
        D = mix(C, c["brown"], (z > 0.2) * 1.0)
        # the cream belly between brown flanks, warm and dark toward the legs
        belly = inside(turn - np.interp(z, [0.3, 0.38, 0.5, 0.66], [0.35, 0.72, 1.0, 1.25]) - 0.05 * tri(z * 36), 0.03) * (y < 0.06)
        D = mix(D, c["cream"], belly * (z > 0.3)); D = mix(D, c["creamdk"], belly * smoothstep(0.43, 0.33, z) * (z > 0.28))
        # the face: crown and ear brown, a pale brow running back, cream from the bill down the throat
        D = mix(D, c["brown"], hd * 1.0)
        pale = inside(up + 0.022 - 0.035 * np.clip(0.75 - th, 0, 1), 0.006) * inside(th - 1.5 - 0.1 * tri(up * 28), 0.05)
        D = mix(D, c["cream"], hd * pale); D = mix(D, c["blush"], hd * pale * smoothstep(-0.03, -0.055, up) * 0.55)
        D = mix(D, c["cream"], (~hd) * (z > 0.63) * inside(turn - 1.9, 0.1) * (np.hypot(x, y + 0.05) < 0.084))
        brow = inside(np.abs(up - 0.031 - 0.012 * np.sin(np.clip(th, 0, 1.7) * 1.6)) - 0.0085 * np.interp(th, [0.15, 0.5, 1.2, 1.75], [0.3, 1, 1, 0]), 0.0025) * inside(th - 1.75, 0.04)
        D = mix(D, c["cream"], hd * brow)
        lore = inside(np.abs(up - 0.004 - 0.01 * th) - 0.007, 0.003) * inside(th - 0.62, 0.05)                              # a dark line from the bill to the eye
        return mix(D, c["browndk"], hd * lore * 0.9)
    return f


def feathers(k, F, H, c):
    w = dict(ridge=0.1, flick=0.1, wild=0.35, sharp=0.95, sway=0.06)
    coat(F, "back", [(0.44, 0.43, 0.02, 108, 252, 7, 0.05, 0.035, c["browndk"], "body"), (0.5, 0.49, 0.02, 108, 252, 7, 0.05, 0.035, c["brown"], "body"), (0.56, 0.55, 0.01, 104, 256, 7, 0.05, 0.035, c["browndk"], "body"), (0.62, 0.61, 0.0, 100, 260, 7, 0.05, 0.035, c["brown"], "body"), (0.68, 0.67, -0.02, 105, 255, 7, 0.045, 0.03, c["brownlt"], "head")], **w)
    # the ruff: silver at its hem, cream toward the throat, each fall longer in front than at the shoulders
    long_ = lambda a: [a * 0.55, a * 0.8, a * 1.15, a * 0.8, a * 0.55]
    v = dict(ridge=0.16, flick=0.16, wild=0.3, sharp=0.95, sway=0.1)
    coat(F, "ruff", [(0.528, 0.575, -0.02, -108, 108, 11, long_(0.085), 0.04, c["ruffdk"], "body"), (0.558, 0.6, -0.02, -112, 112, 11, long_(0.075), 0.042, c["ruff"], "body"), (0.592, 0.625, -0.02, -112, 112, 11, long_(0.07), 0.042, c["ruffdk"], "body"),
                     (0.622, 0.645, -0.03, -110, 110, 10, long_(0.068), 0.04, c["cream"], "body"), (0.652, 0.665, -0.04, -104, 104, 9, long_(0.062), 0.036, c["rufflt"], "head"), (0.68, 0.685, -0.05, -90, 90, 8, long_(0.05), 0.03, c["cream"], "head")], **v)
    for s, b, y in ((1, "R", 0.012), (-1, "L", -0.03)):
        for r, (z, R, n, L, col) in enumerate(((0.278, 0.032, 7, 0.036, c["browndk"]), (0.316, 0.047, 7, 0.036, c["brown"]), (0.358, 0.056, 7, 0.036, c["brownlt"]))):
            line = [np.array([0.064 * s + s * math.cos(q) * R, y + 0.016 + math.sin(q) * R, z]) for q in np.radians(np.linspace(-120, 130, 13))]
            F.tier(f"trouser{b}{r}", line, (0.05 * s, 0, -1), n, L, 0.02, col, f"leg{b}", **w)
    # the ear and nape
    hood(F, H, "nape", ((0.052, -150, 150, 9, 0.03, 0.022, 0.2, 0.6, c["browndk"]), (0.024, -140, 140, 9, 0.034, 0.02, 0.25, 0.25, c["brown"]), (-0.012, -100, 100, 7, 0.032, 0.018, 0.25, 0.0, c["brownlt"]), (-0.04, -62, 62, 5, 0.026, 0.016, 0.2, 0.0, c["brown"])), (0.066, 0.075, 0.065), **w)
    # the speckles: white on the ruff, brown on the belly
    R = np.random.RandomState(12)
    for r, (z, n, wide, col, sz) in enumerate(((0.62, 5, 52, c["dot"], 0.0066), (0.588, 7, 70, c["dot"], 0.0072), (0.555, 7, 66, c["dot"], 0.0068), (0.522, 5, 40, c["dot"], 0.006), (0.462, 5, 40, c["spot"], 0.0076), (0.43, 5, 36, c["spot"], 0.0072), (0.398, 4, 26, c["spot"], 0.0062))):
        for i in range(n):
            a = (i + 0.5 + R.uniform(-0.2, 0.2)) / n * 2 * wide - wide; p, q = gl.cast(F.tree, a, z + R.uniform(-0.007, 0.007), -0.02 if col == c["dot"] else 0.01)
            if p is None:
                continue
            off = 0.0125 if col == c["dot"] else 0.0
            e1 = unit(*np.cross((0, 0, 1.0), q)); e2 = np.cross(q, e1); V, G = ell((0, 0, 0), (1, 1, 1), sub=2); V = np.asarray(V)
            k.add(f"dot{r}{i}", (p + q * off + V[:, :1] * e1 * sz + V[:, 1:2] * e2 * sz * 1.35 + V[:, 2:] * q * 0.0055, G), col, "body", fuse=False)


def crest(d, H, c):
    S = [look([(0, c["browndk"]), (0.35, c["brown"]), (0.55, c["silverdk"]), (0.75, c["silver"]), (1, c["silverlt"])], heart=[(0, c["brown"]), (0.6, c["silver"]), (1, c["silverlt"])]), look([(0, c["browndk"]), (0.5, c["brownlt"]), (1, c["brownlt"])])]
    # (across, back, up) of root, middle and end on the level head; half width; which look
    for i, (P, h, j) in enumerate((([(0.0, -0.036, 0.055), (0.004, 0.008, 0.092), (0.01, 0.046, 0.138)], 0.0095, 0), ([(0.012, -0.012, 0.062), (0.024, 0.05, 0.092), (0.034, 0.098, 0.158)], 0.0125, 0), ([(-0.012, -0.004, 0.062), (-0.022, 0.062, 0.078), (-0.034, 0.13, 0.128)], 0.0125, 0),
                                   ([(0.018, 0.02, 0.06), (0.036, 0.09, 0.056), (0.056, 0.155, 0.088)], 0.0125, 0), ([(0.0, 0.034, 0.052), (0.0, 0.1, 0.038), (-0.006, 0.17, 0.052)], 0.012, 0), ([(-0.024, 0.03, 0.05), (-0.044, 0.094, 0.03), (-0.064, 0.15, 0.034)], 0.0115, 0),
                                   ([(0.026, 0.036, 0.04), (0.046, 0.09, 0.012), (0.066, 0.142, 0.002)], 0.0115, 0), ([(0.0, 0.058, 0.03), (0.002, 0.104, 0.0), (0.004, 0.142, -0.022)], 0.0105, 1),
                                   ([(0.008, -0.03, 0.058), (0.014, 0.022, 0.076), (0.02, 0.07, 0.1)], 0.011, 1), ([(-0.008, 0.016, 0.062), (-0.014, 0.07, 0.066), (-0.02, 0.115, 0.082)], 0.0115, 1), ([(0.014, 0.034, 0.052), (0.024, 0.08, 0.034), (0.034, 0.12, 0.03)], 0.011, 1))):
        plume(d, f"crest{i}", "head", [H.at(*p) for p in P], h * H.s, S[j], H.way(1, -0.2, 0.25), ((0, 0.55), (0.25, 0.9), (0.55, 1), (0.8, 0.7), (0.93, 0.32), (1, 0.03)), 0.01, n=8)


def wings(d, c):
    w = Wing(d, (0.082, -0.012, 0.575), U, sweep=20, lift=-4, cup=0.24, stretch=0.93)
    tip = ((0.76, c["dark"]), (1, c["dark"])); sil = ((0.7, c["silverdk"]), (0.78, c["silver"]), (1, c["silverlt"]))
    bars = [(0.42, 0.5, c["dark"]), (0.57, 0.66, c["dark"])]
    A = look([(0, c["rusdk"]), (0.35, c["rus"]), (0.66, c["ruslt"]), (0.68, c["dark"]), (1, c["dark"])], bars=bars, heart=[(0, c["rusdk"]), (0.66, c["ruslt"]), (0.75, c["ruslt"]), (1, c["dark"])])
    B = look([(0, c["rusdk"]), (0.4, c["rus"]), (0.68, c["ruslt"]), *sil], bars=bars)
    D = look([(0, c["rusdk"]), (0.4, c["rus"]), (0.8, c["ruslt"]), (0.81, c["dark"]), (1, c["dark"])], bars=[(0.5, 0.57, c["dark"]), (0.64, 0.72, c["dark"])])
    # each long feather by its root and its end, (out, up) from the shoulder on the picture
    ends = (((222, 146), (334, 262), 38, A), ((232, 138), (412, 256), 42, A), ((232, 126), (434, 158), 42, B), ((222, 114), (418, 74), 42, B), ((206, 102), (374, 4), 42, B), ((188, 92), (336, -44), 42, D), ((168, 80), (292, -84), 42, D),
            ((148, 70), (250, -118), 42, D), ((128, 58), (212, -146), 42, D), ((108, 46), (170, -168), 42, D), ((88, 34), (130, -180), 42, D), ((66, 20), (92, -182), 42, D), ((44, 6), (56, -172), 42, D), ((22, -8), (24, -150), 40, D))
    for i, (r, e, wd, col) in enumerate(ends):
        v = np.subtract(e, r); w.feather(f"quill{i}", r, math.degrees(math.atan2(v[1], v[0])), float(np.hypot(*v)), wd, col, FINGER, off=(i - 7) * 0.0011, bow=0.1 if i < 7 else 0.05, thick=0.011, n=5)
    C1 = [look([(0, c["rusdk"]), (0.7, c["rus"]), (1, c["dark"])]), look([(0, c["rusdk"]), (0.7, c["ruslt"]), (0.86, c["rus"]), (1, c["dark"])])]
    C2 = [look([(0, c["browndk"]), (0.7, c["brown"]), (1, c["rusdk"])]), look([(0, c["browndk"]), (0.7, c["brownlt"]), (1, c["rusdk"])])]
    w.row("covert", 11, [(16, -4, -92, 88, 44), (70, 30, -78, 98, 46), (140, 74, -58, 104, 46), (200, 112, -30, 96, 42), (222, 138, 14, 84, 32)], C1, ROUND, off=0.0125, faces=(1, -1), thick=0.01)
    w.row("small", 9, [(10, 8, -88, 48, 40), (70, 44, -72, 54, 42), (140, 88, -50, 58, 42), (204, 134, -10, 54, 34)], C2, ROUND, off=0.0195, faces=(1, -1), thick=0.009)
    w.arm("arm", [(-30, -30), (20, 10), (70, 52), (130, 96), (190, 134), (232, 152)], [40, 33, 26, 21, 16, 6], c["brown"])
    for i, (a, z, q, L) in enumerate(((60, 52, 62, 56), (104, 84, 52, 60), (150, 114, 44, 60), (188, 136, 38, 56))):
        w.feather(f"lead{i}", (a - 6, z + 2), q, L, 26, C2[i % 2], LEAF, off=0.003 * (i % 2), bow=-0.12, thick=0.016)


# the train, on the model's own ground: each plume's places, its half breadth, whether it is a silver one
PLUMES = (([(0.02, 0.15, 0.43), (0.13, 0.3, 0.33), (0.28, 0.4, 0.17), (0.42, 0.34, 0.05), (0.47, 0.16, 0.03), (0.4, 0.02, 0.05)], 0.043, 0),
          ([(0.03, 0.14, 0.44), (0.17, 0.27, 0.38), (0.34, 0.33, 0.25), (0.47, 0.25, 0.12), (0.52, 0.1, 0.06), (0.49, -0.02, 0.09)], 0.043, 2),
          ([(0.0, 0.16, 0.42), (0.08, 0.31, 0.28), (0.18, 0.4, 0.11), (0.3, 0.34, 0.035), (0.33, 0.17, 0.028), (0.24, 0.04, 0.045)], 0.044, 1),
          ([(-0.01, 0.16, 0.41), (0.03, 0.31, 0.24), (0.08, 0.38, 0.09), (0.17, 0.3, 0.035), (0.2, 0.15, 0.026), (0.13, 0.04, 0.04)], 0.04, 0),
          ([(-0.02, 0.16, 0.42), (-0.05, 0.31, 0.29), (-0.12, 0.39, 0.13), (-0.24, 0.35, 0.04), (-0.35, 0.22, 0.035), (-0.38, 0.08, 0.075)], 0.04, 2),
          ([(0.03, 0.13, 0.455), (0.16, 0.22, 0.44), (0.31, 0.27, 0.39), (0.44, 0.24, 0.31), (0.5, 0.17, 0.22)], 0.03, 1),
          ([(-0.02, 0.17, 0.42), (-0.02, 0.34, 0.33), (-0.05, 0.48, 0.21), (-0.12, 0.56, 0.1), (-0.22, 0.56, 0.055), (-0.31, 0.5, 0.085)], 0.042, 1),
          ([(0.01, 0.17, 0.43), (0.07, 0.36, 0.36), (0.14, 0.49, 0.23), (0.24, 0.55, 0.11), (0.36, 0.5, 0.06), (0.43, 0.39, 0.085)], 0.043, 0))


def train(d, c, ground=0.0):
    pair = [e for t in (0.36, 0.5, 0.64, 0.78) for e in ((t, t + 0.028, c["dark"]), (t + 0.045, t + 0.075, c["dark"]))]
    R = look([(0, c["browndk"]), (0.2, c["rus"]), (0.6, c["ruslt"]), (0.86, c["ruslt"]), (0.93, c["rusdk"]), (1, c["dark"])], bars=pair, heart=[(0, c["rusdk"]), (1, c["rusdk"])], shade=0.12)
    M = look([(0, c["browndk"]), (0.2, c["rus"]), (0.58, c["ruslt"]), (0.66, c["silver"]), (1, c["silverlt"])], bars=pair[:4] + [(0.76, 0.79, c["rusdk"]), (0.85, 0.88, c["rusdk"])], heart=[(0, c["rusdk"]), (0.6, c["rusdk"]), (0.7, c["silverdk"]), (1, c["silverdk"])], shade=0.12)
    W = look([(0, c["browndk"]), (0.12, c["silverdk"]), (0.35, c["silver"]), (0.8, c["silver"]), (1, c["silverlt"])], bars=[(t, t + 0.022, c["silverdk"]) for t in (0.46, 0.6, 0.74, 0.86)], heart=[(0, c["silverdk"]), (0.5, c["silverdk"]), (1, c["silverdk"])], shade=0.2)
    for i, (P, h, j) in enumerate(PLUMES):
        kw = dict(glow=c["glow"]) if j == 1 and c["glow"] else {}
        plume(d, f"train{i}", "tail", P, h, (R, W, M)[j], (0.42, -0.42, 0.8), TRAIN, 0.014, n=30, **kw)
    short = look([(0, c["browndk"]), (0.6, c["rus"]), (1, c["rusdk"])])
    for i, (x, dx, dy, dz, L) in enumerate(((0.03, 0.9, 1.0, -0.15, 0.17), (0.0, 0.35, 1.0, -0.3, 0.19), (-0.03, -0.3, 1.0, -0.3, 0.17), (0.02, 0.6, 1.0, -0.7, 0.18), (-0.02, 0.0, 1.0, -0.8, 0.17), (0.04, 0.75, 0.6, -0.9, 0.16))):
        e = unit(dx, dy, dz); o = np.array([x, 0.115, 0.435])
        plume(d, f"cover{i}", "tail", [o, o + e * L * 0.5 + UP * 0.008, o + e * L], 0.026, short, (0.4, -0.2, 0.9), LEAF, 0.018)


def privigale(src, out, pal=None):
    c = dict(PAL, **(pal or {})); k = Kit(src, coat="fur"); d = Dress(k, 0.0)
    trunk(k, c); H = head(k, c)
    F = Fur(k, 0.006, 4, seed=12)
    feathers(k, F, H, c); crest(d, H, c)
    wings(d, c); train(d, c)
    leg(d, "shin", "R", (0.068, 0.03, 0.295), (0.072, 0.074, 0.168), (0.082, -0.01, 0.016), [0.0165, 0.0175, 0.012, 0.0138], c["leg"], c["claw"], L=0.088, r=0.0105, claw=0.034, turn=4)
    leg(d, "shin", "L", (-0.068, -0.012, 0.295), (-0.074, 0.026, 0.168), (-0.09, -0.068, 0.016), [0.0165, 0.0175, 0.012, 0.0138], c["leg"], c["claw"], L=0.088, r=0.0105, claw=0.034, turn=-8)
    m.build(k, skin(H, c), voxel=0.006, smooth=4, band=0.007, wband=0.035)
    E = av.eye_places(k, H, (0.044, -0.046, 0.012), (0.8, -0.58, 0.12))
    O = [(math.cos(a) * (1 + 0.1 * math.cos(a)), math.sin(a) * 0.96) for a in np.linspace(0, math.tau, 24, endpoint=False)]
    eye = av.round_eye([(0, c["iris"]), (0.5, c["ink"]), (1, c["ink"])], c["ink"], c["ink"], at=(-0.05, 0.05), size=0.6, glint=((-0.3, 0.36, 0.26), (0.28, -0.4, 0.13)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (0.0235, 0.0235), O, eye, c["brown"], {"Open": c["cream"], "Fierce": c["brown"]}.get(s, c["ink"]), rimwide=1.34, shut=1.0, line=0.17, rings=20, segs=60))
    k.export(out)


if __name__ == "__main__":
    privigale(*args())
