# Incineroar sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/incineroar.py -- <the export's Incineroar.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View; solgaleo.py's flat, roll
# and line): the heel of the wrestling ring, playing to the crowd. One great arm flung up with its claws spread, the other
# fist cocked at the hip, one knee driven forward and the other leg braced far back. Shoulders like barrels over a
# narrow waist, a grey chest cut with black, a belt of living flame with a golden buckle; red limbs hooped in black; a
# sneering tiger's face in a red and black mane, yellow eyes with green in them, every tooth on show.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

so_ = sibling("solgaleo"); hy, lx, lock, so, ball, limb, Z, plume, Head, pane, laid, Flank, flat, line, oval, roll = so_.hy, so_.lx, so_.lock, so_.so, so_.ball, so_.limb, so_.Z, so_.plume, so_.Head, so_.pane, so_.laid, so_.Flank, so_.flat, so_.line, so_.oval, so_.roll
RED, REDDK, BLACK, GREY, GREYDK, FLAME, AMBER, GOLD, PAD, WHITE, YELLOW, GREEN, INK = "#E8343C", "#B01F28", "#2C2A2B", "#5E6369", "#46494E", "#F0692C", "#F8A838", "#F6D91E", "#F4803C", "#F4F4F2", "#F3DE1C", "#0F9A5C", "#171516"
q = 0.00166
V = hy.View(q, 222, 497)
H = Head(V, V(196, 207, 0.085), 60, 2)
FACE = Flank(V, H)
O = unit(*(V.N + 0.17 * Z))
BANDS = {"armR": [(0.27, 0.47), (0.6, 0.71), (0.83, 0.97)], "legL": [(0.36, 0.64), (0.86, 0.96)], "legR": [(0.44, 0.67), (0.84, 0.95)], "tail": [(0.24, 0.42)], "armL": [(0.5, 0.72)]}
LIMBS = {"armR": [(256, 243, 0.02, 40), (276, 236, 0.05, 33), (296, 214, 0.08, 27), (307, 190, 0.09, 20), (314, 164, 0.1, 14.5), (318, 138, 0.105, 11.5), (318, 122, 0.105, 15)],
         "armL": [(176, 252, -0.03, 32), (158, 270, -0.03, 25), (155, 296, 0.0, 20), (166, 320, 0.04, 15.5), (172, 336, 0.075, 13)],
         "legL": [(214, 384, 0.02, 33), (186, 398, 0.055, 29), (162, 418, 0.085, 25), (172, 430, 0.05, 19), (196, 430, 0.0, 14), (214, 432, -0.03, 11.5), (221, 446, -0.045, 13)],
         "legR": [(242, 388, -0.01, 36), (272, 402, -0.025, 33), (303, 420, -0.045, 25), (326, 440, -0.055, 17.5), (344, 460, -0.065, 13), (356, 476, -0.065, 13)],
         "tail": [(262, 368, -0.075, 14), (290, 364, -0.11, 14), (312, 346, -0.13, 14.5), (325, 324, -0.135, 15.5), (336, 306, -0.135, 13)]}


def add_body(b):
    limb(b, V, "torso", "body", [(228, 384, -0.012, 38), (226, 360, -0.01, 35), (224, 336, -0.008, 36), (220, 306, -0.004, 47), (214, 270, 0.0, 56), (216, 238, 0.0, 47), (212, 214, 0.02, 32)], GREY, seg=30)
    blob_ = lambda n, X, Y, d, r, c, bone="body": b.add(n, ball(V(X, Y, d), (r[0] * q, r[2], r[1] * q), V.E, Z), c, bone); blob_("trunks", 228, 384, -0.012, (43, 24, 0.062), RED); blob_("pecR", 206, 264, 0.052, (30, 27, 0.05), GREY); blob_("pecL", 172, 268, 0.02, (25, 27, 0.05), GREY)
    for t, L in LIMBS.items():
        limb(b, V, t, t, L, RED, seg=24)
        C = spline([V(*p[:3]) for p in L], n=121); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); s /= s[-1]
        def hoops(P, C=C, s=s, t=t):
            m = np.zeros(len(P)); a = np.zeros(len(P))
            for i in range(0, len(P), 4000):
                a[i:i + 4000] = s[np.argmin(((P[i:i + 4000, None] - C[None]) ** 2).sum(2), 1)]
            for u, v in BANDS[t]:
                m = np.maximum(m, smoothstep(u - 0.013, u + 0.013, a) * smoothstep(v + 0.013, v - 0.013, a))
            return m
        b.paint(hoops, BLACK, on=[t])
    b.paint(lambda P: 0.95 * smoothstep(250, 236, V.pic(P)[1]) , BLACK, on=["torso"]); b.paint(lambda P: 0.95 * smoothstep(-0.01, -0.04, P @ V.N + 0.25 * (P @ V.E)), BLACK, on=["torso"])
    b.paint(lambda P: smoothstep(366, 372, V.pic(P)[1]), RED, on=["torso"])
    b.paint(lambda P: 0.55 * smoothstep(385, 408, V.pic(P)[1]) * (V.pic(P)[1] < 420), REDDK, on=["trunks", "leg"])


def add_chest(b, tree):
    at = lambda X, Y, l: flat(V, X, Y, np.full(np.size(X), 0.1)); D = unit(*(O - V.E * 0.25))
    M = [[(184, 266), (190, 284), (198, 291), (211, 287), (226, 277), (223, 292), (212, 303), (201, 307), (199, 312), (212, 308), (225, 306), (219, 322), (208, 331), (203, 336), (200, 336), (197, 332), (186, 331), (176, 326), (192, 322), (190, 313), (172, 313), (166, 303), (176, 301), (181, 296), (182, 284)]]
    laid(b, "cut", "body", tree, at, O, [(M[0], BLACK)], lift=0.0026, fine=8)


def add_belt(b):
    n = 30; c = lambda a, Y, k=1.0: V(227 + 39 * k * math.sin(a), Y, -0.01 + 0.062 * k * math.cos(a))
    b.add("belt", outward(tube([c(0, 346, 0.6), c(0, 351, 0.6)], [0.03, 0.03], seg=8)), FLAME, "body", fuse=False)
    from sculptkit import loop
    b.add("ringA", outward(loop([c(2 * math.pi * i / n, 354, 1.0) for i in range(n)], 9.5 * q, seg=10, per=2)), AMBER, "body", fuse=False, surface="glow" if False else "fur"); b.add("ringB", outward(loop([c(2 * math.pi * i / n, 366, 1.04) for i in range(n)], 9.5 * q, seg=10, per=2)), FLAME, "body", fuse=False, surface="fur")
    up = [27, 14, 34, 18, 24, 13]; dn = [18, 9, 22, 12]
    for i in range(18):
        a = 2 * math.pi * i / 18 + 0.1; e = V.E * math.sin(a) + V.N * math.cos(a); h = up[i % 6]; w = 12.5 if h > 16 else 9.5; s = (0.34, -0.2, 0.26, 0.4, -0.12, 0.3)[i % 6]
        lock(b, f"lick{i}", [c(a, 358, 1.05), c(a - s * 0.35, 347, 1.17), c(a + s * 0.25, 343 - h * 0.45, 1.18), c(a + s, 343 - h, 1.1)], np.array([w, w * 0.95, w * 0.5, 0.6]) * q, e, (AMBER, GOLD, "#F58A32")[i % 3], "body", f=0.5, fuse=False, seg=10)
    for i in range(16):
        a = 2 * math.pi * i / 16; e = V.E * math.sin(a) + V.N * math.cos(a); h = dn[i % 4]; s = -0.14 if i % 2 else 0.12
        lock(b, f"lap{i}", [c(a, 360, 1.06), c(a + s * 0.5, 370, 1.16), c(a + s, 374 + h, 1.18)], np.array([10, 7.5, 0.6]) * q, e, FLAME if i % 2 else AMBER, "body", f=0.5, fuse=False, seg=10)
    a = -0.28; b.add("buckle", outward(tube([c(a, 344, 1.32), c(a, 356, 1.36), c(a, 367, 1.38), c(a, 376, 1.32)], np.array([1, 6, 10.5, 4]) * q, seg=16)), GOLD, "body", fuse=False, surface="shell")


def add_hands(b):
    r = lambda n, t, L, c=RED, **kw: roll(b, V, n, t, L, c, seg=14, **kw); f = 0.105
    b.add("palmR", ball(V(319, 112, f), (22 * q, 0.026, 24 * q), V.E, Z), RED, "armR")
    F = [([(304, 104, f, 9.5), (299, 86, f + 0.012, 10), (290, 75, f + 0.024, 10), (281, 77, f + 0.034, 8.5)], (268, 85, f + 0.04)), ([(312, 100, f - 0.004, 10), (310, 80, f + 0.008, 10.5), (306, 67, f + 0.024, 10.5), (299, 66, f + 0.036, 8.5)], (289, 71, f + 0.044)), ([(323, 100, f - 0.006, 10.5), (328, 82, f + 0.006, 11), (326, 70, f + 0.022, 11), (317, 69, f + 0.036, 8.5)], (306, 76, f + 0.044)), ([(334, 108, f - 0.006, 10.5), (340, 94, f + 0.004, 10.5), (338, 83, f + 0.02, 10), (331, 86, f + 0.034, 8)], (325, 97, f + 0.04)), ([(308, 122, f, 11), (292, 127, f + 0.012, 11), (278, 125, f + 0.022, 10.5), (269, 120, f + 0.028, 8)], (262, 109, f + 0.034))]
    for i, (L, c) in enumerate(F):
        r(f"fingerR{i}", "armR", L); X, Y, d, w = L[-1]; r(f"clawR{i}", "armR", [(X * 1.15 - c[0] * 0.15, Y * 1.15 - c[1] * 0.15, d, 5), ((X + c[0]) / 2, (Y + c[1]) / 2 - 1, (d + c[2]) / 2 + 0.004, 5.2), (*c, 0.8)], WHITE)
    b.add("pad", outward(ball(V(313, 118, f + 0.021), (9 * q, 0.007, 12 * q), V.E, Z)), PAD, "armR", fuse=False, surface="skin")
    f = 0.09; b.add("fist", ball(V(165, 350, f), (24 * q, 0.033, 14 * q), unit(*(V.E - Z * 0.12)), Z), RED, "armL")
    for i, (X, Y) in enumerate(((147, 344), (157, 348), (167, 351), (177, 352))):
        r(f"fingerL{i}", "armL", [(X, Y - 10, f + 0.014, 8.5), (X - 2, Y - 1, f + 0.032, 9.5), (X, Y + 9, f + 0.026, 8.5), (X + 2, Y + 11, f + 0.01, 7)])
    r("thumbL", "armL", [(168, 338, f, 9), (158, 326, f + 0.008, 10), (149, 323, f + 0.014, 9.5)]); r("clawL", "armL", [(150, 322, f + 0.02, 4.5), (154, 328, f + 0.026, 5), (157, 337, f + 0.026, 1)], WHITE)
    # the feet: a tiger's, three toes to each
    for t, X, Y, d, k in (("legL", 219, 457, -0.05, 0.9), ("legR", 354, 488, -0.045, 1.12)):
        way = unit(*(V.N * 0.8 - V.E * 0.6)); c = V(X, Y, d); b.add("foot" + t, ball(c + way * 0.012, (17 * q * k, 0.04 * k, 13 * q * k), np.cross(Z, way) * -1, Z), RED, t)
        for i in (-1, 0, 1):
            s = np.cross(Z, way); p = c + way * (0.043 - 0.008 * abs(i)) * k + s * i * 11 * q * k - Z * 3 * q; b.add(f"toe{t}{i}", ball(p, (6.6 * q * k, 0.018 * k, 9 * q * k), s, Z), RED, t)


def add_tail(b):
    c = np.array(V(346, 303, -0.135)); e = unit(*(V.E * 0.96 + Z * 0.28))
    for i in range(16):
        a = 2 * math.pi * i / 8 + (0.2 if i > 7 else 0); u = Z * math.cos(a) + np.cross(e, Z) * math.sin(a); u = unit(*(u - e * (u @ e))); lean = 0.25 if i < 8 else -0.35; w = unit(*(u + e * lean)); lock(b, f"tuft{i}", [c + w * 0.006, c + w * 0.034, c + w * (0.064 if i % 2 else 0.054)], [0.018, 0.0145, 0.0009], np.cross(w, e), BLACK, "tail", f=0.6, fuse=False, seg=9)
    b.add("bob", outward(ball(V(357, 301, -0.14), (21.5 * q, 0.034, 19.5 * q), V.E, Z)), RED, "tail", fuse=False)


def add_head(b):
    b.add("skull", H.ball(0, -0.006, 0.004, (0.055, 0.062, 0.053)), RED, "head"); b.add("cheeks", H.ball(0, 0.012, -0.022, (0.056, 0.048, 0.034)), RED, "head"); b.add("muzzle", H.ball(0, 0.054, -0.008, (0.03, 0.032, 0.021), 12), BLACK, "head"); b.add("jaw", H.ball(0, 0.04, -0.043, (0.037, 0.036, 0.018), 6), RED, "head")
    def crown(P):
        s, f, z = H.back(P); return np.maximum(smoothstep(-0.002, 0.002, z - 0.034 + 0.25 * np.maximum(f - 0.01, 0)) * smoothstep(0.004, 0.0075, np.abs(np.abs(s) - 0.016)), smoothstep(-0.03, -0.045, f))
    b.paint(crown, BLACK, on=["skull"])


def add_mane(b):
    P = lambda n, L, c, f=0.5: plume(b, V, n, "head", L, c, f=f, fuse=False, seg=12)
    for i, (L, c) in enumerate((([(212, 212, 0.085, 20), (232, 194, 0.075, 22), (247, 174, 0.065, 12), (250, 147, 0.055, 0.8)], RED), ([(208, 194, 0.075, 14), (220, 180, 0.07, 11), (224, 160, 0.06, 0.8)], RED), ([(214, 228, 0.09, 13), (228, 224, 0.08, 9), (230, 227, 0.07, 0.8)], RED), ([(230, 224, 0.045, 20), (248, 200, 0.035, 18), (258, 163, 0.02, 0.8)], BLACK), ([(236, 236, 0.03, 18), (264, 212, 0.02, 12), (280, 189, 0.012, 0.8)], BLACK), ([(218, 216, 0.09, 9), (222, 204, 0.09, 7), (219, 189, 0.085, 0.8)], BLACK), ([(206, 204, -0.03, 15), (232, 186, -0.04, 12), (240, 164, -0.045, 0.8)], RED), ([(222, 220, -0.03, 16), (244, 206, -0.05, 12), (262, 190, -0.06, 0.8)], BLACK),
        ([(180, 214, 0.115, 6), (162, 224, 0.12, 6), (141, 222, 0.115, 0.8)], RED), ([(186, 232, 0.12, 8), (170, 242, 0.125, 6.5), (151, 243, 0.12, 0.8)], RED), ([(198, 236, 0.12, 10), (184, 246, 0.125, 8), (166, 252, 0.12, 0.8)], RED), ([(170, 204, 0.07, 5), (162, 211, 0.065, 4), (149, 213, 0.06, 0.8)], BLACK), ([(170, 262, 0.0, 12), (156, 256, 0.0, 8), (140, 244, 0.0, 0.8)], BLACK), ([(196, 238, 0.09, 14), (212, 250, 0.075, 10), (232, 246, 0.05, 0.8)], RED))):
        P(f"mane{i}", L, c)
    for s in (1, -1):
        W = [H(s * 0.028, -0.004, 0.044), H(s * 0.036, -0.01, 0.066), H(s * 0.036, -0.014, 0.088)]; lock(b, f"ear{s}", W, [0.02, 0.0165, 0.004], H.F, BLACK, "head", f=0.5, fuse=False, seg=14)
        W = [H(s * 0.012, 0.05, 0.024), H(s * 0.022, 0.044, 0.046), H(s * 0.032, 0.024, 0.074)]; lock(b, f"flash{s}", W, [0.0045, 0.006, 0.0006], H.F, RED, "head", f=0.6, fuse=False, seg=10)
    b.add("nose", outward(H.ball(0, 0.086, -0.002, (0.0085, 0.006, 0.0055))), "#D8566A", "head", fuse=False, surface="skin")


def add_grin(b, tree):
    at = lambda X, Y, l: flat(V, X, Y, np.full(np.size(X), 0.18)); G = [(169, 236), (176, 226), (188, 218), (199, 212), (204, 218), (204, 227), (194, 232), (182, 235), (174, 240)]
    laid(b, "grin", "head", tree, at, O, [(G, WHITE)], lift=0.0026, fine=5)
    Q = G[1:4] + [(204, 221)]; laid(b, "teeth", "head", tree, at, O, [(line((170, 235), (182, 228), (194, 223), (204, 222), w=1.2), INK)] + [(line((x, y), (x + dx, y + 8), w=1.0, n=5), INK) for x, y, dx in ((177, 226, 1), (184, 222, 1), (191, 218, 1), (197, 215, 1))], lift=0.0042, fine=4)
    far = lambda X, Y, l: FACE.turn(at(X, Y, l)); laid(b, "gring", "head", tree, far, unit(*(O - 2 * (O @ H.S) * H.S)), [(G, WHITE)], lift=0.0026, fine=5)


def incineroar(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); add_head(b); face = b.skin(0.0062); add_grin(b, face); add_body(b); add_hands(b); tree = b.skin(0.0078, 3); add_chest(b, tree); add_belt(b); add_tail(b); add_mane(b); b.build(voxel=0.0072, smooth=3, band=0.0036, wband=0.05)
    h = face.ray_cast(Vector(V(187, 203, 0.2) + 0.3 * O), Vector(-O)); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.4)); m = FACE.turn(p[None])[0]; nm = n - 2 * (n @ H.S) * H.S
    E = [(-1.0, -0.75), (-0.5, -0.05), (0.2, 0.55), (0.95, 1.0), (1.0, 0.1), (0.8, -0.72), (0.0, -0.9)]
    hy.gaze(b, face, [(p, n), (m, nm)], (0.0205, 0.0175), E, [(None, YELLOW, None), (so.oval(0.34, 0.5, (-0.3, -0.35)), GREEN, None), (so.oval(0.13, 0.24, (-0.34, -0.34)), INK, None), (so.oval(0.09, 0.09, (-0.42, -0.12)), "#FFFFFF", None)], INK, brow=(0.2, 0.5), rim=1.14, line=0.32, fine=0.009, base=0.004)
    k.export(out)


if __name__ == "__main__":
    incineroar(*args())
