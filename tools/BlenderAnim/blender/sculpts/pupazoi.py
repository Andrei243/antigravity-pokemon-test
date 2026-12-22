# Pupazoi, the hoopoe (Carpathia No. 10048), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), on Acvilet's frame (acvilet.py, through sibling("acvilet")):
#   blender --background --factory-startup --python sculpts/pupazoi.py -- <the export's Pupazoi.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10048-Pupazoi.jpg) and its brief (CP-dex-1b, "48. Pupazoi"): a cross
# hoopoe in full cry: a terracotta bird, broad in the chest, its crest thrown open from the forehead over to the nape in
# nine round feathers with white and then black ends and a short row before them; a dark eye under a hard brow, a long thin
# bill curved down and wide open; a cream bib with a ragged hem; wings raised to threaten, the arm terracotta, a row of
# brown coverts and long round quills barred black and white right across; a black tail crossed by one white band; short
# trousers and stout grey feet. (The picture faces right; it is laid out here turned to the left, as the others are.)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, outward, args, sibling

av = sibling("acvilet")
m, gl, Fur, Dress, look, plume, Wing, coat, hood, leg, beak, mix = av.m, av.gl, av.Fur, av.Dress, av.look, av.plume, av.Wing, av.coat, av.hood, av.leg, av.beak, av.mix
ROUND, LEAF, UP = av.ROUND, av.LEAF, av.UP

BODY, BODYLT, BODYDK, CREAM, CREAMDK = "#D27D5C", "#E29470", "#A9604A", "#F0BE96", "#D79C76"
COVERT, COVERTDK, BLACK, BLACKLT, WHITE = "#A3614A", "#7E4736", "#25221F", "#3B3733", "#F3F1EA"
LEG, CLAW, BEAK, BEAKLT, MOUTH, TONGUE, INK, IRIS = "#857A74", "#4A423E", "#5B4F4D", "#7D706C", "#5A2C28", "#D9857C", "#15100E", "#5C3A22"
U = 0.00126                                                            # the picture's pixels on the model


def trunk(k):
    k.add("body", ell((0, 0.025, 0.315), (0.138, 0.148, 0.168), rot=(-22, 0, 0)), BODY, "body")
    k.add("chest", ell((0, -0.058, 0.415), (0.131, 0.116, 0.128), rot=(-8, 0, 0)), BODY, "body")
    k.add("rump", ell((0, 0.13, 0.27), (0.078, 0.095, 0.07), rot=(16, 0, 0)), BODY, "tail")
    k.add("neck", tube([(0, -0.05, 0.49), (0, -0.075, 0.57), (0, -0.085, 0.64)], [0.103, 0.083, 0.079]), BODY, "head")
    for s, b, y in ((1, "R", 0.022), (-1, "L", -0.03)):
        k.add(f"thigh{b}", tube([(0.066 * s, y + 0.015, 0.25), (0.076 * s, y + 0.012, 0.175), (0.08 * s, y + 0.012, 0.118)], [0.078, 0.064, 0.036]), BODY, f"leg{b}")


def head(k):
    H = m.Head((0, -0.088, 0.668), 0, 29, 1.0)
    k.add("skull", H.put(ell((0, 0.002, 0.0), (0.083, 0.092, 0.081))), BODY, "head")
    k.add("muzzle", H.put(ell((0, -0.068, -0.012), (0.046, 0.04, 0.04))), BODY, "head")
    for s, b in ((1, "R"), (-1, "L")):                                  # the brow, down hard over the eye
        k.add(f"brow{b}", H.put(tube([(0.018 * s, -0.099, 0.006), (0.046 * s, -0.084, 0.031), (0.073 * s, -0.046, 0.044), (0.083 * s, 0.0, 0.04)], [0.0095, 0.0135, 0.012, 0.004])), BODYLT, "head")
    beak(H, k, "beaklow", [(0, -0.066, -0.032), (0, -0.13, -0.072), (0, -0.187, -0.116), (0, -0.224, -0.16)], [0.0265, 0.0175, 0.0105, 0.001], [(0, BEAKLT), (0.5, BEAK), (1, CLAW)], wide=0.9)
    beak(H, k, "beak", [(0, -0.068, -0.006), (0, -0.145, 0.018), (0, -0.222, 0.008), (0, -0.294, -0.034)], [0.0315, 0.021, 0.0125, 0.001], [(0, BEAKLT), (0.4, BEAK), (1, CLAW)], wide=0.82)
    k.add("mouth", outward(H.put(tube([(0, -0.058, -0.019), (0, -0.108, -0.026), (0, -0.142, -0.036)], [0.0275, 0.0195, 0.003], seg=14))), MOUTH, "head", fuse=False, surface="shell")
    k.add("tongue", outward(H.put(tube([(0, -0.07, -0.038), (0, -0.118, -0.053), (0, -0.158, -0.078)], [0.0125, 0.0115, 0.003], seg=10))), TONGUE, "head", fuse=False, surface="shell")
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((0.019 * s, -0.112, 0.021), (0.0034, 0.0105, 0.0038), rot=(-12, 0, 0), sub=2)), CLAW, "head", fuse=False, surface="shell")
    return H


def skin(H):
    def f(P, C):
        x, y, z = P.T; q = (P - H.o) @ H.M; th = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); up = q[:, 2]; hd = (z > 0.58) & (np.linalg.norm(q, axis=1) < 0.115)
        t = np.arctan2(np.abs(x), -(y - 0.02)); D = np.array(C)
        bib = inside(t - np.interp(z, [0.27, 0.32, 0.42, 0.52, 0.6], [0.0, 0.42, 0.78, 0.85, 0.6]) - 0.06 * tri(z * 22), 0.02) * (y < 0.02) * inside(z - 0.612 - 0.012 * tri(np.arctan2(x, -(y + 0.08)) * 4), 0.004)
        D = mix(D, CREAM, bib)
        D = mix(D, BODYDK, smoothstep(0.24, 0.15, z) * smoothstep(0.075, 0.04, np.abs(x)) * 0.75)
        ring = np.hypot(np.hypot(q[:, 1] + 0.056, up - 0.004), (np.abs(q[:, 0]) - 0.062) * 0.6)                    # the pale skin round the eye
        D = mix(D, "#EDB48C", hd * inside(ring - 0.036, 0.005) * (up < 0.036))
        return mix(D, BODYDK, hd * smoothstep(-0.052, -0.075, up) * inside(th - 1.0, 0.2) * 0.45)
    return f


def feathers(F, H):
    w = dict(ridge=0.1, flick=0.1, wild=0.35, sharp=0.95, sway=0.06)
    coat(F, "belly", [(0.225, 0.235, 0.02, -100, 100, 8, 0.05, 0.045, BODY, "body"), (0.285, 0.295, 0.01, -108, 108, 8, 0.052, 0.046, BODYLT, "body"), (0.35, 0.355, 0.0, -110, 110, 8, 0.052, 0.046, BODY, "body")], **w)
    coat(F, "back", [(0.3, 0.3, 0.05, 104, 256, 7, 0.06, 0.045, BODYDK, "body"), (0.37, 0.37, 0.03, 102, 258, 7, 0.06, 0.045, BODY, "body"), (0.44, 0.44, 0.0, 100, 260, 7, 0.06, 0.045, BODYLT, "body"), (0.51, 0.51, -0.03, 98, 262, 7, 0.055, 0.04, BODY, "head"), (0.575, 0.575, -0.06, 96, 264, 7, 0.05, 0.036, BODYLT, "head")], **w)
    v = dict(ridge=0.13, flick=0.15, wild=0.4, sharp=0.95, sway=0.08)
    coat(F, "bib", [(0.385, 0.45, -0.03, -42, 42, 5, [0.05, 0.075, 0.1, 0.075, 0.05], 0.05, CREAM, "body"), (0.44, 0.49, -0.03, -52, 52, 6, 0.062, 0.05, "#E9B188", "body"), (0.5, 0.53, -0.04, -54, 54, 6, 0.06, 0.046, CREAM, "body"), (0.555, 0.57, -0.06, -52, 52, 6, 0.05, 0.036, "#F5CBA6", "head")], **v)
    for s, b, y in ((1, "R", 0.022), (-1, "L", -0.03)):
        for r, (z, R, n, L, col) in enumerate(((0.134, 0.041, 8, 0.042, BODYDK), (0.172, 0.062, 8, 0.045, BODY), (0.218, 0.074, 8, 0.045, BODYLT))):
            line = [np.array([0.078 * s + s * math.cos(q) * R, y + 0.013 + math.sin(q) * R, z]) for q in np.radians(np.linspace(-120, 130, 13))]
            F.tier(f"trouser{b}{r}", line, (0.05 * s, 0, -1), n, L, 0.03, col, f"leg{b}", **w)
        line = [H.at(s * 0.079, 0.012 + 0.01 * math.sin(3 * t), 0.01 - 0.06 * t) for t in np.linspace(0, 1, 7)]
        F.tier(f"cheek{b}", line, H.way(0.2 * s, 1, -0.7), 4, 0.034, 0.016, BODYLT, "head", ridge=0.16, flick=0.2, wild=0.4)
    hood(F, H, "nape", ((0.07, -160, 160, 8, 0.045, 0.03, 0.15, 0.9, BODY), (0.046, -140, 140, 8, 0.045, 0.03, 0.2, 0.5, BODYLT), (0.014, -112, 112, 7, 0.042, 0.028, 0.2, 0.2, BODY)), (0.083, 0.092, 0.081), ridge=0.1, flick=0.08, wild=0.2, sharp=1.0, sway=0.0)


def crest(d, H):
    def col(c, w0=0.64, w1=0.79):
        return look([(0, BODYDK), (0.2, c), (w0, c), (w1, BLACK), (0.93, BLACKLT), (1, BLACK)], bars=[(w0, w1, WHITE), (w1, 0.9, BLACK)], shade=0.1)
    A, B = col(BODY), col("#C97253"); mid = np.array([0, 0.0, 0.0])
    # the fan, from the forehead over to the nape: each feather's end on the head's own middle plane (back, up), its half breadth
    for i, (y, z, h) in enumerate(((-0.152, 0.176, 0.026), (-0.106, 0.258, 0.031), (-0.044, 0.31, 0.036), (0.032, 0.342, 0.04), (0.112, 0.322, 0.041), (0.182, 0.268, 0.039), (0.224, 0.194, 0.036), (0.238, 0.108, 0.032), (0.206, 0.034, 0.026))):
        e = unit(0, y, z); x = 0.008 * (-1) ** i; r = np.array([x, e[1] * 0.07, e[2] * 0.064]); t = np.array([x * 2.2, y, z]); s = np.array([0, e[2], -e[1]])
        plume(d, f"crest{i}", "head", [H.at(*(r + (t - r) * u + s * 0.012 * math.sin(math.pi * u) * (1 if y > 0.02 else -1))) for u in (0, 0.35, 0.7, 1)], h, (A, B)[i % 2], H.way(1, 0, 0.0), ((0, 0.42), (0.25, 0.68), (0.55, 0.95), (0.72, 1), (0.86, 0.84), (0.95, 0.5), (1, 0.08)), 0.0135, tilt=6, n=11)
    S = [look([(0, BODYDK), (0.5, c), (1, e)], heart=[(0, BODY), (1, "#F0A884")]) for c, e in ((BODY, BODYLT), (BODYLT, "#EBA17C"))]
    n = 0
    for sg in (1, -1):                                                  # the short row before it, on both sides
        for i, (y, z) in enumerate(((-0.098, 0.106), (-0.064, 0.152), (-0.014, 0.17), (0.038, 0.17), (0.09, 0.145), (0.128, 0.1), (0.142, 0.046))):
            e = unit(0, y, z); r = np.array([sg * 0.026, e[1] * 0.068, e[2] * 0.062])
            plume(d, f"short{n}", "head", [H.at(*r), H.at(sg * 0.03, (r[1] + y) / 2, (r[2] + z) / 2), H.at(sg * 0.021, y, z)], 0.022, S[i % 2], H.way(sg, 0, 0.1), ROUND, 0.014); n += 1


def wings(d):
    w = Wing(d, (0.108, -0.012, 0.485), U, sweep=20, lift=-3, cup=0.22, stretch=0.88)
    white = lambda *b: look([(0, BLACK), (0.8, BLACK), (0.95, BLACKLT), (1, BLACK)], bars=[(p, q, WHITE) for p, q in b], shade=0.1)
    A, C = ((104, 164), (206, 246)), ((56, 98), (134, 172), (204, 236)); B = ((82, 130), (170, 212), (246, 280))                 # the white bars, by how far they stand from the feather's end
    ends = (((226, 186), (398, 298), 46, A), ((226, 176), (456, 254), 50, A), ((214, 164), (450, 186), 52, B), ((200, 150), (446, 114), 54, B), ((184, 134), (404, 48), 54, B), ((166, 118), (364, -4), 54, C), ((150, 100), (322, -46), 54, C), ((134, 84), (288, -82), 54, C),
            ((116, 66), (250, -116), 54, C), ((96, 48), (208, -144), 54, C), ((76, 30), (158, -164), 54, C), ((54, 12), (100, -168), 54, C), ((30, -6), (44, -156), 52, C))
    for i, (r, e, wd, col) in enumerate(ends):
        v = np.subtract(e, r); L = float(np.hypot(*v)); col = white(*[(1 - q / L, 1 - p / L) for p, q in col if q < L * 0.92])
        w.feather(f"quill{i}", r, math.degrees(math.atan2(v[1], v[0])), L, wd, col, ROUND, off=(i - 6) * 0.0013, bow=0.09 if i < 5 else 0.04, thick=0.013, n=5)
    T = [look([(0, COVERTDK), (0.55, c), (1, e)], heart=[(0, COVERTDK), (1, "#B8745A")]) for c, e in ((COVERT, "#AE6A50"), ("#8E5240", COVERT))]
    O = [look([(0, BODYDK), (0.55, c), (1, e)]) for c, e in ((BODY, BODYLT), (BODYDK, BODY))]
    w.row("covert", 10, [(18, -8, -94, 74, 50), (76, 36, -80, 84, 52), (134, 90, -56, 86, 52), (182, 142, -30, 84, 48), (212, 176, 2, 84, 40)], T, ROUND, off=0.0155, faces=(1, -1), thick=0.013)
    w.row("small", 8, [(12, 6, -90, 40, 46), (74, 54, -74, 46, 48), (136, 112, -50, 46, 46), (190, 172, -12, 54, 40)], O, ROUND, off=0.0235, faces=(1, -1), thick=0.012)
    w.arm("arm", [(-34, -22), (22, 10), (72, 50), (112, 98), (146, 146), (190, 176), (238, 188)], [52, 43, 34, 29, 26, 21, 7], BODY)
    for i, (a, z, q, L) in enumerate(((96, 84, 104, 50), (128, 128, 92, 60), (160, 160, 66, 64), (196, 178, 38, 62))):
        w.feather(f"lead{i}", (a - 6, z + 2), q, L, 34, O[i % 2], LEAF, off=0.004 * (i % 2), bow=-0.12, thick=0.02)


def tail(d):
    Q = look([(0, BLACK), (0.9, BLACK), (1, BLACKLT)], bars=[(0.5, 0.67, WHITE)], shade=0.1)
    for i, (x, dx, dz, L) in enumerate(((-0.045, 0.06, -0.42, 0.33), (-0.026, 0.2, -0.36, 0.355), (-0.008, 0.34, -0.3, 0.37), (0.012, 0.49, -0.24, 0.375), (0.03, 0.65, -0.18, 0.365), (0.046, 0.83, -0.11, 0.34))):
        e = unit(dx, 0.85, dz); o = np.array([x, 0.15, 0.285])
        plume(d, f"tail{i}", "tail", [o, o + e * L * 0.5 + UP * 0.016, o + e * L], 0.0385, Q, (0.42, -0.5, 0.75), ROUND, 0.016, tilt=6, n=9)
    O = [look([(0, BODYDK), (0.6, c), (1, BODYLT)]) for c in (BODY, "#C06E50")]
    for i, (x, dx, dz, L) in enumerate(((-0.05, -0.15, -0.55, 0.13), (-0.028, 0.08, -0.42, 0.15), (-0.004, 0.3, -0.3, 0.16), (0.022, 0.52, -0.2, 0.16), (0.046, 0.8, -0.08, 0.145), (0.0, 0.3, -0.75, 0.13), (0.04, 0.7, -0.6, 0.13))):
        e = unit(dx, 0.85, dz); o = np.array([x, 0.145, 0.3 if i < 5 else 0.255])
        plume(d, f"cover{i}", "tail", [o, o + e * L * 0.5 + UP * 0.013 * (1 if i < 5 else -1), o + e * L], 0.033, O[i % 2], (0.3, -0.1, 1), ROUND, 0.018)


CUT = [(-1.0, -0.32), (-0.55, 0.12), (-0.05, 0.5), (0.45, 0.78), (0.85, 0.72), (1.02, 0.2), (0.9, -0.42), (0.52, -0.84), (0.0, -0.98), (-0.5, -0.9), (-0.86, -0.66)]


def pupazoi(src, out):
    k = Kit(src, coat="fur"); d = Dress(k, 0.0)
    trunk(k); H = head(k)
    F = Fur(k, 0.0085, 4, seed=48)
    feathers(F, H); crest(d, H); wings(d); tail(d)
    leg(d, "shin", "R", (0.08, 0.034, 0.135), (0.082, 0.042, 0.088), (0.088, 0.012, 0.02), [0.021, 0.019, 0.017, 0.0195], LEG, CLAW, L=0.1, r=0.0145, claw=0.036, turn=5)
    leg(d, "shin", "L", (-0.08, -0.018, 0.135), (-0.082, -0.01, 0.088), (-0.094, -0.056, 0.02), [0.021, 0.019, 0.017, 0.0195], LEG, CLAW, L=0.1, r=0.0145, claw=0.036, turn=-8)
    m.build(k, skin(H), voxel=0.0085, smooth=4, band=0.009, wband=0.045)
    E = av.eye_places(k, H, (0.056, -0.062, 0.002), (0.74, -0.66, 0.06))
    eye = av.round_eye([(0, "#6E4228"), (0.35, "#472A1A"), (1, INK)], INK, INK, at=(-0.12, 0.0), size=0.6, glint=((-0.36, 0.14, 0.23), (0.26, -0.46, 0.12)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (0.0315, 0.0305), CUT, eye, BODY, INK, rimwide=1.2, shut=1.0, line=0.17, rings=22, segs=66))
    k.export(out)


if __name__ == "__main__":
    pupazoi(*args())
