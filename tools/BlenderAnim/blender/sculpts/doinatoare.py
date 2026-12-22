# Doinatoare, the lament singer (Carpathia No. 10194), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/doinatoare.py -- <the export's Doinatoare.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10194-Doinatoare.jpg) and its brief (CP-dex-4, "194. Doinatoare: the
# lament singer"): a spirit who sings the doina, the free song of longing. A pale face with closed eyes and grieving brows,
# its mouth open in song, inside a widow's dark headscarf, embroidered along its edges, knotted under the chin and falling to
# a point on her back; thin hands laid one over the other at her breast; a shroud of dusk blue mist that swells below them
# and is drawn away under her in one long tail curled back on itself; a thin cape over it that hangs open and goes to rags.
# From her mouth two pale ribbons of melody unroll into the air (the brief's own, and the game's `song` bone is theirs).
#
# The picture looks to the right and the game shows a model looking to the left: it is laid out mirrored (a place's px is
# 1024 less the picture's), in the spirits' frame of valvoara.py.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, ribbon, srgb, smoothstep, unit, spline, outward, sibling, args

v_ = sibling("valvoara")
u_, m, ramp, mix, flat = v_.u_, v_.m, v_.ramp, v_.mix, v_.flat
TOWARD, RIGHT, UP = v_.TOWARD, v_.RIGHT, v_.UP

FACE, FACELT, FACEDK, INK = "#C3DDE2", "#DCEDEE", "#8FB2C0", "#2E3A4C"
MIST, MISTLT, MISTDK, MISTEND = "#86B4B8", "#B2DAD5", "#557F96", "#B4CDD6"
SCARF, SCARFLT, SCARFDK, THREAD = "#3E4653", "#56606E", "#262B36", "#A9BCC2"
SONG = "#E6F5F1"
AT = v_.Place(510, 285, 0.001454, 1.149)


def add_shroud(k, at):
    """The body: one long fall of mist, swelling, then drawn away and curled back on itself."""
    L = [(514, 326, 0), (528, 410, 2), (542, 490, 4), (520, 580, 6), (482, 660, 6), (462, 736, 4), (496, 806, 0), (580, 812, -6), (660, 782, -14), (728, 798, -14), (746, 852, -4), (694, 900, 10), (608, 892, 18), (536, 880, 22), (496, 906, 22), (518, 946, 20), (560, 964, 16)]
    W = [54, 64, 82, 102, 100, 82, 62, 52, 50, 49, 42, 33, 23, 18, 14, 9, 2]; Z = [40, 52, 66, 80, 80, 68, 54, 48, 46, 44, 38, 30, 21, 16, 12, 8, 2]
    def tone(t, g, a):
        C = ramp(t, [(0, "#7FA9B2"), (0.3, MIST), (0.62, "#93BFC0"), (1, MISTEND)]); C = mix(C, MISTLT, smoothstep(0.3, 0.95, np.sin(a * 2 + 4 * t + 0.8)) * 0.8); C = mix(C, MISTDK, smoothstep(0.45, 1.0, np.sin(a * 2 + 4 * t + 3.9)) * 0.5); return mix(C, MISTDK, smoothstep(0.1, 0.75, g) * 0.9)
    share = v_.reach(at, "tail", 640, 800)
    v_.stream(k, at, "shroud", L, W, Z, tone, share=share, flutes=6, amp=0.13, twist=1.5, n=84, seg=56, full=0.16)
    # wisps that part from its near side
    for i, (P, w) in enumerate((([(430, 560, 20), (382, 640, 28), (346, 700, 26), (338, 752, 20), (354, 806, 16)], (6, 32, 21, 11, 2)), ([(430, 590, -20), (394, 690, -26), (384, 760, -24), (404, 826, -14), (446, 858, -4)], (6, 30, 22, 13, 2)), ([(560, 460, -40), (600, 560, -52), (596, 650, -56), (560, 720, -50)], (6, 34, 24, 2)))):
        v_.stream(k, at, f"wisp{i}", P, w, [q * 0.6 for q in w], lambda t, g, a: tone(0.2 + 0.7 * t, g, a), share=share, flutes=6, amp=0.16, twist=0.8, n=24, seg=20)


def add_cape(k, at):
    D = v_.Drape(at, [(296, 462, 584, 0, 48, 48), (330, 432, 622, -4, 60, 62), (400, 414, 664, -12, 58, 78), (480, 394, 712, -22, 54, 92), (560, 378, 752, -30, 52, 104), (640, 378, 768, -36, 52, 110), (740, 384, 770, -40, 50, 112)])
    a, b = [(296, 6), (400, 26), (520, 36), (740, 40)], [(296, 326), (400, 300), (520, 294), (740, 292)]
    n = 13; f0, f1 = u_.fan(6, 326, n, 3), u_.fan(40, 292, n, 8, wob=0.5); L = [[(296, p), (450, p * 0.5 + q * 0.5), (700, q)] for p, q in zip(f0, f1)]
    low = u_.around([(26, 690), (40, 752), (52, 688), (62, 712), (74, 640), (86, 604), (100, 584), (125, 604), (150, 640), (180, 632), (210, 652), (240, 610), (262, 580), (280, 604), (300, 566)])
    def tone(T, Y, s):
        q = smoothstep(330, 640, Y); C = mix(mix(flat("#7BA5AE", len(T)), "#A3C6CB", smoothstep(0.2, 0.9, np.sin(np.radians(T * 6) + Y * 0.006)) * 0.8), "#CADBE0", q * 0.75); return mix(C, MISTDK, s * (0.9 - 0.35 * q))
    share = lambda P: (lambda w: {"body": 1 - w * 0.4, "tail": w * 0.4})(smoothstep(500, 700, at.back(P)[1]))
    D.cloth((a, b), 300, lambda T: low(T) + 6 * np.sin(np.radians(T * 11)), relief=u_.pleats(L, [(296, 3), (430, 9), (560, 15), (700, 17)], ref=17), tone=tone, nu=126, nv=44).lay(k, "cape", share=share, thick=3.5, lining="#6E98A4", step=(1, 7))



def add_arms(k, at):
    tone = lambda P: mix(flat(FACE, len(P)), FACELT, smoothstep(0, 1, np.sin(P[:, 2] * 60)) * 0.4)
    c = ((14, 22, 14), (8, 18, 12), (8, 18, 12), (14, 24, 14))
    v_.arm(k, at, "armskinR", [(570, 336, 4), (590, 400, 20), (598, 456, 40), (560, 424, 66), (520, 390, 80)], (18, 16.5, 15, 13, 10), tone, "armR", share=v_.part("armR", 0.55), fw=-RIGHT * 0.95 + UP * 0.2 + TOWARD * 0.1, side=UP * 0.8 + TOWARD * 0.5, size=80, curls=c, thumb=(0.3, 0.5), splay=0.1)
    v_.arm(k, at, "armskinL", [(456, 336, 4), (440, 400, 24), (434, 452, 48), (416, 408, 76), (412, 372, 88)], (18, 16.5, 15, 13, 10), tone, "armL", share=v_.part("armL", 0.55), fw=UP * 0.72 + RIGHT * 0.62 + TOWARD * 0.12, side=RIGHT * 0.6 - UP * 0.6 + TOWARD * 0.4, size=78, curls=tuple(tuple(-q for q in r) for r in c), thumb=(0.3, -0.5), splay=0.1)


def add_scarf(k, H, at):
    D = v_.Drape(at, [(103, 470, 498, -2, 14, 14), (113, 442, 530, -2, 42, 44), (138, 428, 552, -2, 58, 62), (180, 422, 566, -3, 64, 72), (225, 422, 584, -5, 64, 76), (262, 428, 604, -8, 62, 78), (300, 424, 624, -10, 64, 80), (352, 420, 640, -14, 70, 86), (430, 414, 662, -20, 82, 100)])
    a, b = [(103, -24), (118, -18), (136, 2), (165, 19), (210, 21), (245, 8), (270, -16), (284, -26), (352, 12)], [(103, 335), (118, 328), (136, 306), (165, 289), (210, 287), (245, 300), (270, 322), (284, 333), (352, 296)]
    low = u_.around([(-26, 288), (0, 292), (30, 306), (60, 324), (90, 337), (130, 356), (165, 394), (180, 408), (195, 394), (230, 350), (270, 318), (310, 298), (334, 288)])
    lines = [[(-26, 262), (30, 262), (90, 246), (180, 232), (260, 256), (334, 262)], [(-26, 280), (30, 288), (90, 282), (180, 270), (260, 286), (334, 280)], [(-26, 300), (30, 318), (90, 330), (180, 320), (260, 322), (334, 300)]]
    fa, fb = u_.around(a), u_.around(b)
    def tone(T, Y, s):
        C = mix(flat(SCARF, len(T)), SCARFLT, smoothstep(0.3, 1.0, np.sin(np.radians(T * 3 + 30) + Y * 0.02)) * 0.5); C = mix(C, SCARFDK, s * 0.9)
        band = lambda x, c, w: smoothstep(w + 1.6, w - 0.8, np.abs(x - c))
        def border(h, u, p):                                                                                                  # a line, and a row of diamonds within it
            return np.maximum(band(h, 8, 2.6), band(np.abs(((u / p) % 1.0) - 0.5) * p + np.abs(h - 27) * 0.95, 7.5, 3.4))
        h = low(T) - Y; edge = np.minimum((T - fa(Y)), (fb(Y) - T)) * 1.25; q = np.maximum(border(h, T * 1.35, 31) * (Y > 296), border(edge, Y * 1.0, 31) * (Y < 262))
        x, y = ((T * 1.3 + 14) % 84) - 42, ((Y - 116) % 88) - 44; r = np.hypot(x, y); a = np.arctan2(y, x)                                       # flowers sewn over the rest
        return mix(C, THREAD, np.maximum(q, smoothstep(1.5, -1.5, r - 11 - 6 * np.cos(4 * a)) * smoothstep(40, 46, h) * smoothstep(42, 50, edge)))
    share = lambda P: (lambda w: {"head": 1 - w, "body": w})(smoothstep(258, 320, at.back(P)[1]))
    D.cloth((a, b), 104, low, relief=u_.swags(lines, 5.5, ref=40), tone=tone, nu=184, nv=92).lay(k, "scarf", "head", share=share, thick=5, lining="#4A5260", step=(3, 5))
    U = at.U; o = (470, 284, 74); k.add("knot", outward(ell(at(*o), np.array([19, 17, 16]) * U, rot=(0, 20, 0), sub=3)), SCARF, "body", fuse=False, surface="cloth")
    for i, (P, w) in enumerate((([(468, 288, 78), (492, 312, 90), (510, 342, 92), (524, 372, 86)], 24), ([(466, 290, 80), (456, 318, 92), (452, 348, 94), (446, 376, 88)], 20))):
        def end(a, b):
            C = flat(SCARF, len(a)); q = ((np.abs(np.abs(b) - 0.72) < 0.13) & (a > 0.25)) | (np.abs(np.abs(b) * 0.9 + np.abs(((a * 3.2) % 1) - 0.5) * 0.9 - 0.32) < 0.1) & (a > 0.3); return np.where(q[:, None], srgb(THREAD), C)
        v_.petal(k, at, f"scarfend{i}", P, TOWARD + UP * 0.2, w, end, prof=((0, 0.35), (0.3, 0.8), (0.7, 1.0), (0.85, 0.8), (1, 0.06)), cup=-0.3, na=19, nb=17, thick=5, lining=SCARFDK, surface="cloth")


def add_song(k, at):
    """Two ribbons of melody that unroll from her lips."""
    A = ([(452, 238, 76), (404, 226, 80), (348, 194, 80), (288, 158, 74), (232, 148, 66), (188, 168, 60), (172, 206, 60), (194, 240, 64), (234, 246, 68), (256, 224, 70), (242, 204, 70), (222, 212, 70)], (1.5, 5, 11, 17, 21, 22, 20, 16, 13, 10, 7, 2)), ([(452, 242, 76), (404, 250, 82), (340, 246, 82), (276, 264, 76), (244, 310, 70), (262, 362, 68), (312, 392, 72), (340, 430, 74), (322, 468, 74), (282, 468, 72), (266, 442, 70), (286, 426, 70)], (1.5, 5, 9, 14, 17, 18, 17, 15, 12, 9, 6, 2))
    for i, (P, w) in enumerate(A):
        v_.stream(k, at, f"song{i}", P, w, [max(1.4, q * 0.24) for q in w], lambda t, g, a: mix(ramp(t, [(0, "#F4FBF8"), (0.5, SONG), (1, "#CFE6E4")]), "#A8CBD0", smoothstep(0.8, 1.0, np.abs(np.cos(a))) * 0.75), "song", flutes=1, amp=0.0, n=60, seg=14, surface="cloth")


EYE, EYEN, EYEH = (0.2, -0.44, -0.04), (0.38, -1, 0.0), (0.15, 0.11)


def doinatoare(src, out):
    k = Kit(src, coat="cloth"); at = AT; H = m.Head(at(482, 194, 6), -4, -5, 121 * at.U)
    v_.visage(k, H, FACE, rows=((0.5, 0.17, 0.14, 0.22), (0.45, 0.28, 0.27, 0.36), (0.33, 0.385, 0.395, 0.48), (0.14, 0.425, 0.45, 0.5), (-0.06, 0.41, 0.455, 0.44), (-0.24, 0.355, 0.445, 0.3), (-0.42, 0.265, 0.425, 0.12), (-0.55, 0.17, 0.4, -0.02), (-0.62, 0.09, 0.365, -0.12)))
    k.add("neck", tube(at.line([(492, 240, -4), (502, 280, -2), (508, 330, 0)]), np.array([21, 19, 30]) * at.U, seg=16, per=5), FACE, "head", surface="skin")
    v_.body(k, at, "yoke", ((510, 306, -2, 30, 22, 26), (512, 334, -2, 58, 32, 36), (516, 362, 0, 40, 28, 28)), "#7FA9B2", surface="cloth")
    tree = m.tree_of(k._fuse(0.0068, 3))
    hair = lambda P: mix(flat("#A9C6D0", len(P)), FACEDK, smoothstep(0.3, 0.9, np.sin(((P - H.o) @ H.M)[:, 0] / H.s * 34)) * 0.7)
    v_.cap(k, H, hair, line=((0, 0.52), (0.2, 0.46), (0.36, 0.24), (0.42, -0.1), (0.5, -0.4)), size=(0.46, 0.55, 0.53))
    for i, (Q, w) in enumerate((([(-0.02, -0.4, 0.47), (0.1, -0.43, 0.36), (0.24, -0.4, 0.22), (0.33, -0.33, 0.06)], (0.02, 0.05, 0.05, 0.004)), ([(-0.03, -0.4, 0.47), (-0.13, -0.43, 0.36), (-0.25, -0.39, 0.22), (-0.33, -0.32, 0.06)], (0.02, 0.05, 0.05, 0.004)))):        # her hair, parted under the scarf
        V, s, b = m.tress([H.at(*q) for q in Q], np.array(w) * H.s * 1.2, H.way(0, 1, 0), 0.5, seg=8, per=5); m.tint(k, f"part{i}", V, mix(flat("#8FB0BF", len(V[0])), "#B9D2DA", smoothstep(-0.2, 0.6, b)), "head", surface="fur")
    k.add("crown", outward(ell(at(484, 109, -2), np.array([24, 24, 9]) * at.U, sub=3)), SCARF, "head", fuse=False, surface="cloth")
    # the open mouth: a dark round with a lip of its own round it
    c = np.array([0, -0.3, -0.385]); d = H.way(0, 1, 0); th = np.linspace(0, 2 * math.pi, 17); ring = [u_.cast(tree, H.at(0.075 * math.cos(t), 0, -0.385 + 0.098 * math.sin(t)) - d * 1.2 * H.s, d) for t in th]
    k.add("lip", outward(tube(np.array(ring) - d * 0.0008, [0.021 * H.s] * 17, seg=6, per=2)), "#6E8BA0", "head", fuse=False, surface="skin"); mid = u_.cast(tree, H.at(0, 0, -0.385) - d * 1.2 * H.s, d)
    k.decal(mid, -d, np.array([0.076, 0.1]) * H.s, "#2C2A40", eps=0.0032, rings=5, segs=36)
    add_shroud(k, at); add_cape(k, at); add_arms(k, at); add_scarf(k, H, at); add_song(k, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; f = (np.linalg.norm(q * (1, 1, 0.9), axis=1) < 0.76) * 1.0; px, py, _ = at.back(P); C = mix(flat(FACE, len(P)), "#7FA9B2", smoothstep(296, 312, py)); C = mix(C, FACELT, f * smoothstep(-0.2, -0.45, q[:, 1]) * 0.8); C = mix(C, FACEDK, f * smoothstep(-0.52, -0.66, q[:, 2]) * 0.7)
        for s in (1, -1):
            C = mix(C, "#7FA3B6", f * smoothstep(1.0, 0.35, np.linalg.norm((q - (0.2 * s, -0.42, 0.0)) / (0.19, 0.4, 0.12), axis=1)) * 0.75); C = mix(C, "#A3C3D8", f * smoothstep(1.0, 0.3, np.linalg.norm((q - (0.27 * s, -0.38, -0.22)) / (0.12, 0.4, 0.09), axis=1)) * 0.8)
        return mix(C, "#A9C6D0", f * smoothstep(-0.01, 0.02, q[:, 2] - np.interp(np.abs(q[:, 0]), (0, 0.12, 0.26, 0.36, 0.42, 0.5), (0.47, 0.4, 0.28, 0.1, -0.12, -0.4))))        # her hair, up under the scarf
    u_.build(k, skin, voxel=0.0068, smooth=3, band=0.008, wband=0.03)
    v_.shut_eyes(k, H, EYE, EYEN, EYEH, INK, "#EAFBF6", brow=[(-1.05, 2.2), (-0.4, 1.9), (0.4, 1.45), (1.15, 0.95)], browink="#5A7486")          # closed in grief
    k.export(out)


if __name__ == "__main__":
    doinatoare(*args())
