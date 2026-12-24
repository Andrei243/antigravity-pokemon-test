# Staraptor sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/staraptor.py -- <the export's Staraptor.glb> <out.glb>
# Staravia grown (staravia.py's helpers), held to the games' own 3D picture in its pixels: a deep-chested raptor that leans
# forward over strong legs, a white face and bib with long points under a dark mantle whose own points hang over a white
# breast, a brown-grey body and folded wings, a brow of grey over white that sweeps back off each side of the head into a
# horn, and over it the great crest, a thick dark blade that leans out past the beak and ends in a long red point; red eyes
# under the brow, a short yellow beak with a dark hook, a raised fan of grey feathers with dark ends, big yellow feet. The
# female is staraptorf.py, this function with a smaller white field on the brow (white=).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, outward, sibling, args

sv = sibling("staravia"); pr, g, Bird, ramp, so, plume = sv.pr, sv.g, sv.Bird, sv.ramp, sv.so, sv.plume
DARK, DARKDK, DARKLT = "#40453F", "#2B2F2A", "#555A52"
BODY_, BODYDK, BODYLT = "#776E63", "#5B5349", "#8D8478"
WHITE, SHADE, MASK, MASKDK = "#D6DDE5", "#B6C0CC", "#A39A8D", "#7E766B"
RED, REDDK, REDLT = "#EA5B48", "#B23C31", "#F57F69"
YELLOW, YELLOWDK, CLAW = "#F1B80E", "#C48E08", "#444842"

M = g.Photo(48, 10, 0.00295, 215, 470)
MH = g.Photo(62, 10, 0.00295, 209, 470)                            # the head is turned further than the body
BODY = [(0.165, 0.02, 0.05, 0.05), (0.19, 0.02, 0.15, 0.17), (0.25, 0.005, 0.217, 0.245), (0.34, -0.022, 0.258, 0.288), (0.44, -0.05, 0.268, 0.294), (0.54, -0.078, 0.254, 0.272), (0.64, -0.1, 0.226, 0.238), (0.74, -0.12, 0.196, 0.206), (0.83, -0.14, 0.172, 0.184),
        (0.92, -0.158, 0.156, 0.17), (1.0, -0.168, 0.14, 0.156), (1.06, -0.166, 0.11, 0.122), (1.095, -0.16, 0.06, 0.066), (1.105, -0.16, 0.02, 0.02)]


def add_body(b):
    b.add("body", pr.barrel(BODY), BODY_, "body")
    b.add("rump", ell((0, 0.19, 0.405), (0.19, 0.235, 0.165), rot=(8, 0, 0)), BODY_, "body")
    b.add("back", ell((0, 0.06, 0.56), (0.19, 0.2, 0.17), rot=(-38, 0, 0)), BODY_, "body")
    b.add("horn", tube([(0.07, -0.18, 0.965), (0.118, -0.125, 1.03), (0.152, -0.05, 1.13), (0.178, 0.03, 1.25)], [0.1, 0.082, 0.045, 0.004]), DARK, "head", mirror=True)
    b.add("thigh", ell((0.1, 0.01, 0.22), (0.088, 0.1, 0.075)), BODYDK, "leg{s}", mirror=True)
    # the mantle: over the breast in long points, down behind to a point between the wings
    X = [(60, 200), (60, 292), (96, 282), (104, 305), (118, 330), (137, 352), (152, 318), (163, 274), (172, 290), (184, 304), (186, 262), (200, 284), (222, 298), (250, 311), (252, 284), (244, 248), (238, 224), (262, 233), (247, 216), (275, 232), (308, 257), (292, 224), (262, 204), (240, 190), (222, 150), (262, 40), (60, 40)]
    b.paint(M.area(X, 0.007, near=(0, -0.02, 0.6)), DARK)
    b.paint(lambda P: inside(0.8 - 0.2 * np.clip(1 - np.abs(P[:, 0]) / 0.16, 0, 1) - P[:, 2], 0.008) * (P[:, 1] > -0.1), DARK)
    b.paint(lambda P: inside(0.965 - P[:, 2], 0.008) * inside(P[:, 1] + 0.19, 0.01) * (np.abs(P[:, 0]) < 0.14), MASK)
    b.paint(lambda P: 0.65 * smoothstep(0.36, 0.2, P[:, 2]), BODYDK)
    b.paint(lambda P: 0.45 * smoothstep(0.55, 0.75, P[:, 2]) * smoothstep(0.0, -0.2, P[:, 1]), DARKLT)


BIB = [(131, 160), (150, 150), (171, 159), (190, 184), (205, 204), (212, 224), (214, 246), (184, 234), (153, 217), (139, 247), (121, 279)]
BREAST = [(138, 354), (152, 318), (163, 275), (172, 291), (184, 304), (186, 263), (200, 285), (222, 298), (208, 316), (190, 342), (167, 378), (150, 378), (134, 372)]
# the crest between its upper and its lower edge, and the red field's outline on it, torn where it meets the black
CRESTA = [(188, 90), (180, 58), (168, 24), (157, 17), (140, 21), (118, 34), (85, 65), (66, 99), (52, 130), (49, 160), (57, 197)]
CRESTB = [(188, 90), (170, 101), (150, 111), (119, 127), (95, 141), (78, 160), (66, 180), (57, 197)]
REDP = [(124, 20), (117, 33), (104, 58), (94, 90), (122, 79), (111, 95), (103, 124), (128, 122), (118, 140), (95, 160), (60, 215), (30, 200), (30, 100), (80, 30)]
WINGA = [(-0.195, 0.66), (-0.165, 0.755), (-0.08, 0.8), (0.03, 0.75), (0.14, 0.655), (0.24, 0.53), (0.335, 0.4), (0.355, 0.345)]
WINGB = [(-0.195, 0.66), (-0.17, 0.53), (-0.1, 0.415), (0.01, 0.335), (0.13, 0.3), (0.26, 0.29), (0.335, 0.31), (0.355, 0.345)]


def side(u, v, l):
    u, v = np.asarray(u, float), np.asarray(v, float)
    x = 0.272 - 1.0 * np.maximum(u - 0.02, 0) ** 1.9 - 0.8 * np.maximum(-u - 0.06, 0) ** 1.7 - 0.95 * np.maximum(v - 0.46, 0) ** 1.8 - 1.2 * np.maximum(0.42 - v, 0) ** 2 + np.asarray(l); return np.stack([x, u, v], -1)


def add_crest(b):
    """The crest: one thick smooth blade in the midline, black behind and red before, a darker quill drawn down the red."""
    S = lambda O: [(float(p[1]), float(p[2])) for p in (MH.mid(X, Y) for X, Y in O)]
    def at(u, v, l):
        return np.stack([np.asarray(l, float) * np.interp(v, [0.88, 1.0, 1.2, 1.4], [0.4, 0.75, 1.05, 0.9]), u, v], -1)
    s, uv, d = pr.cushion(at, S(CRESTA), S(CRESTB), 0.078, 0.078, n=96, m=41, full=2.6)
    C = ramp(d, [(0, DARKDK), (0.4, DARK), (1, DARKLT)]); m = inside(g.signed(uv, S(REDP)), 0.004)[:, None]; C = C * (1 - m) + ramp(d, [(0, RED), (0.6, RED), (1, REDLT)]) * m
    Q = np.array(S([(60, 180), (63, 158), (71, 137), (83, 114)])); L = np.vstack([Q[i] + (Q[i + 1] - Q[i]) * f for i in range(3) for f in np.linspace(0, 1, 12)[:, None]]); q = 0.8 * inside(np.linalg.norm(uv[:, None] - L[None], axis=2).min(1) - 0.004, 0.004)[:, None]
    b.add("crest", s, None, "head", tint=C * (1 - q) + srgb(REDDK) * q, fuse=False)


def add_brows(b):
    """Over each eye a broad grey feather that sweeps up into the horn, and the white one under it."""
    kw = dict(mirror=True, dark=0.06, keel=0.0)
    plume(b, "brow", [(0.022, -0.345, 0.985), (0.075, -0.322, 0.992), (0.124, -0.255, 1.015), (0.158, -0.16, 1.075), (0.174, -0.06, 1.16), (0.184, 0.035, 1.262)], [0.014, 0.03, 0.04, 0.043, 0.032, 0.0006], [(0, MASKDK), (0.15, MASK), (1, "#B3AA9D")], "head", (0.75, -0.35, 0.56), thick=0.034, n=22, **kw)
    plume(b, "under", [(0.128, -0.225, 0.95), (0.154, -0.16, 1.0), (0.168, -0.085, 1.085), (0.185, 0.034, 1.256)], [0.02, 0.05, 0.043, 0.0006], [(0, WHITE), (1, WHITE)], "head", (0.93, -0.3, 0.05), thick=0.03, n=18, **kw)


EYE = [(-1.0, -0.12), (-0.4, 0.2), (0.3, 0.55), (1.0, 0.95), (1.05, 0.25), (0.8, -0.5), (0.3, -0.92), (-0.3, -0.92), (-0.8, -0.6)]


def staraptor(src, out, white=1.0):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); t = b.skin(0.0096, 4); lay = sv.Bust(b, M, t, -0.1)
    lay(BIB, WHITE, "#C7D0DA", (0.6, 0.8)); lay(BREAST, "#C7D0DA", SHADE, (0.28, 0.5))
    f = [(0.0, 1.085), (24 * white, 1.08), (45 * white, 1.055), (52 * white, 1.03), (46 * white, 1.0), (24 * white, 0.985), (0.0, 0.98)]
    lay.field(f, WHITE)
    add_brows(b)
    add_crest(b)
    sv.wing_pad(b, side, WINGA, WINGB, [(0, BODYDK), (0.45, "#7C7368"), (1, BODYLT)], h=0.055)
    sv.add_beak(b, -0.305, 0.905, 0.95, YELLOW, YELLOWDK, CLAW, bend=0.025)
    sv.ruffs(b, (0.108, 0.0), 0.088, 0.19, (BODYDK, "#6A6156"), n=10, L=0.09); sv.feet(b, (0.125, -0.045), (0.108, 0.0, 0.2), 0.0315, 0.17, 12, colour=YELLOW, dark=YELLOWDK, claw=CLAW)
    fe = [(0, BODYDK), (0.3, BODY_), (0.62, BODYLT), (0.63, DARKLT), (0.75, DARK), (1, DARK)]
    sv.add_tail(b, (0.02, 0.33, 0.42), (0.4, 0.8, 0.46), [(0.44, 0.45, 0.058, fe, -0.012), (0.18, 0.56, 0.068, fe, 0.0), (-0.12, 0.56, 0.068, fe, 0.012), (-0.42, 0.5, 0.062, fe, 0.02), (0.72, 0.34, 0.048, fe, -0.02)])
    b.build(voxel=0.0096, smooth=4, band=0.006, wband=0.03)
    g.follow(k.ob, lambda P: np.maximum(smoothstep(0.66, 0.86, P[:, 2]), P[:, 1] < -0.4) * (P[:, 1] < 0.3)); sv.ease_wings(k, 0.4)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); p, n = MH.hit(tree, 138, 164)
    sv.lay_eyes(b, tree, p, n, (0.05, 0.043), EYE, [(None, WHITE, None), (so.oval(0.4, 0.72, (0.02, -0.16), n=22), "#DD4338", None), (so.oval(0.17, 0.36, (0.02, -0.12), n=14), "#FBE9E4", None)], "#2A2624", brow=(-0.02, 0.5), line=0.3, fine=0.014, rim=1.1, base=0.007)
    sv.turn_head(k, 24, 0.68, 0.94, -0.12)
    k.export(out)


if __name__ == "__main__":
    staraptor(*args())
