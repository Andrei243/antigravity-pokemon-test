# Regirock sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regirock.py -- <the export's Regirock.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View): a cairn that got up.
# Every part is one boulder with flat faces and hard edges, near enough to the next to bear on it: a breast like a keystone
# with the blunt head grown out of it, seven pale lights set in its brow; a rust-red slab in the breast, one in the hip,
# one between the shoulders; on each shoulder a rust-red crag higher than the head; arms of flat stones piled down to
# fists as big as the breast; short legs, each a boulder on a slab.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, inside, smoothstep, unit, spline, hull, outward, args, sibling

hy = sibling("hypno"); lx, so, ex, Z = hy.lx, hy.so, hy.ex, hy.Z
STONE = ("#8E8480", "#BDB2AC", "#DAD2CC"); RUST = ("#8A3A0C", "#C8560F", "#E27426"); LIGHT, RIM, DIM = "#F8C680", "#6E564A", "#8A6A54"
q = 0.0017
V = hy.View(q, 238, 503)


def lit(V_, F_, tones, seed):
    """A tone a flat face, by how it lies to the light, no two alike."""
    c = np.zeros((len(V_), 3)); rnd = np.random.RandomState(seed); L = unit(-0.35, -0.55, 0.8)
    for f in F_:
        n = np.cross(V_[f[1]] - V_[f[0]], V_[f[2]] - V_[f[0]]); n = n / (np.linalg.norm(n) + 1e-12); t = float(np.clip(0.42 + 0.5 * (n @ L) + rnd.uniform(-0.09, 0.09), 0, 1)); a, m, h = (srgb(x) for x in tones); c[f] = a + (m - a) * t / 0.55 if t < 0.55 else m + (h - m) * (t - 0.55) / 0.45
    return c


def boulder(b, name, bone, outer, inner, d, front, back, tones=STONE, seed=0, small=0.78, tilt=None):
    """A stone from its outline and the outline of the face it turns to the viewer, in pixels: d the depth of its edge, front and
    back how far it stands out before that and behind; tilt(X, Y): more depth there."""
    O, I = np.array(outer, float), np.array(inner, float); c = O.mean(0); t = tilt or (lambda X, Y: 0.0); rnd = np.random.RandomState(seed + 50)
    P = [V(X, Y, d + t(X, Y) + rnd.uniform(-0.012, 0.012)) for X, Y in O] + [V(X, Y, d + front + t(X, Y)) for X, Y in I] + [V(*(c + (p - c) * small), d - back + rnd.uniform(-0.01, 0.01)) for p in O]
    W, F = hull(P, merge=9); b.add(name, (W, F), None, bone, tint=lit(W, F, tones, seed), fuse=False, surface="shell")


def slabs(b, name, bone, O, d, thick, tones, seed=0):
    """A flat stone let into a face that looks straight at the viewer."""
    O = np.array(O, float); c = O.mean(0); P = [V(X, Y, d - 0.03) for X, Y in O] + [V(X, Y, d + thick * 0.4) for X, Y in O] + [V(*(c + (p - c) * 0.93), d + thick) for p in O]
    W, F = hull(P, merge=4); b.add(name, (W, F), None, bone, tint=lit(W, F, tones, seed), fuse=False, surface="shell")


FACE = 0.148                # the depth of the plane the lights are set in
DOTS = [(193, 146), (192, 165), (191, 184), (208, 165), (229, 144), (229, 163), (230, 182)]


def add_trunk(b):
    boulder(b, "breast", "body", [(119, 216), (128, 201), (176, 184), (262, 184), (300, 181), (322, 214), (336, 262), (321, 300), (292, 326), (214, 330), (166, 314), (120, 262)], [(170, 238), (204, 239), (284, 227), (291, 268), (271, 300), (240, 306), (196, 322), (171, 300)], 0.0, 0.135, 0.13, seed=1)
    slabs(b, "breastred", "body", [(203, 240), (285, 228), (291, 268), (271, 300), (240, 304), (209, 277)], 0.137, 0.011, RUST, 2)
    boulder(b, "waist", "body", [(164, 306), (290, 306), (321, 322), (324, 372), (304, 402), (262, 414), (180, 408), (162, 368)], [(194, 326), (292, 312), (298, 366), (258, 396), (200, 396), (172, 366)], 0.0, 0.11, 0.105, seed=3)
    slabs(b, "hipred", "body", [(174, 340), (192, 338), (208, 372), (198, 400), (178, 401), (167, 373)], 0.112, 0.012, RUST, 4)
    boulder(b, "loins", "body", [(164, 410), (205, 392), (268, 394), (290, 410), (262, 434), (224, 440), (176, 436)], [(180, 412), (240, 410), (250, 424), (188, 428)], -0.01, 0.08, 0.08, seed=5)
    boulder(b, "ridge", "body", [(276, 144), (290, 126), (306, 124), (322, 150), (316, 188), (298, 186)], [(290, 146), (306, 140), (308, 172)], -0.095, 0.05, 0.05, RUST, 6)
    boulder(b, "backred", "body", [(178, 232), (262, 226), (284, 268), (256, 312), (196, 306)], [(200, 246), (250, 246), (244, 290), (206, 290)], -0.1, 0.03, 0.045, RUST, 7, small=0.86)


def add_head(b):
    boulder(b, "head", "head", [(177, 134), (206, 107), (232, 103), (263, 118), (277, 146), (291, 192), (290, 224), (206, 236), (170, 214), (172, 188)], [(203, 110), (226, 110), (248, 132), (263, 190), (284, 214), (240, 222), (180, 200), (183, 138)], 0.06, FACE - 0.06, 0.13, seed=11, small=0.86)


def add_arms(b):
    boulder(b, "cragR", "armR", [(294, 104), (304, 87), (324, 69), (357, 92), (381, 118), (409, 160), (421, 193), (410, 239), (386, 252), (352, 261), (312, 249), (298, 205), (304, 158)], [(322, 76), (372, 119), (395, 184), (358, 219), (357, 244), (334, 250), (312, 228), (300, 190), (302, 130)], 0.05, 0.1, 0.12, RUST, 21)
    boulder(b, "cragL", "armL", [(98, 154), (118, 139), (143, 94), (185, 91), (194, 118), (180, 134), (174, 187), (150, 220), (119, 243), (101, 239), (90, 216)], [(150, 97), (175, 94), (163, 122), (156, 165), (138, 192), (98, 180), (126, 134)], -0.03, 0.07, 0.1, RUST, 22)
    for i, (O, I, d) in enumerate((([(336, 260), (366, 244), (402, 243), (413, 255), (412, 276), (394, 286), (356, 300), (336, 286)], [(358, 258), (400, 252), (396, 278), (360, 290)], 0.05), ([(358, 298), (398, 281), (425, 290), (433, 306), (420, 323), (370, 335), (350, 328), (346, 312)], [(362, 302), (400, 290), (416, 296), (416, 314), (366, 326)], 0.055), ([(372, 334), (400, 326), (430, 322), (437, 340), (425, 356), (378, 359), (368, 346)], [(386, 336), (424, 330), (426, 348), (388, 352)], 0.06))):
        boulder(b, f"stoneR{i}", "armR", O, I, d, 0.055, 0.075, seed=23 + i)
    boulder(b, "fistR", "armR", [(366, 360), (394, 348), (428, 334), (438, 336), (456, 370), (473, 391), (476, 403), (471, 421), (460, 437), (408, 453), (378, 445), (366, 433)], [(394, 372), (431, 351), (463, 394), (455, 430), (411, 445), (393, 420)], 0.07, 0.07, 0.1, seed=27)
    for i, (O, I, d) in enumerate((([(100, 244), (124, 236), (140, 262), (124, 282), (102, 264)], [(108, 250), (122, 248), (122, 266), (108, 262)], -0.03), ([(100, 290), (114, 273), (142, 282), (150, 300), (116, 300)], [(112, 284), (132, 284), (130, 294), (114, 294)], -0.01), ([(80, 323), (90, 304), (108, 294), (140, 297), (163, 321), (160, 343), (148, 350), (112, 346), (88, 340)], [(96, 316), (104, 302), (138, 302), (150, 314), (142, 332), (104, 328)], 0.02))):
        boulder(b, f"stoneL{i}", "armL", O, I, d, 0.06, 0.07, seed=31 + i)
    boulder(b, "fistL", "armL", [(39, 378), (60, 360), (92, 341), (115, 327), (148, 350), (155, 380), (132, 446), (108, 454), (88, 454), (69, 450), (37, 421)], [(52, 382), (90, 352), (99, 393), (118, 424), (111, 450), (70, 448), (39, 420), (40, 396)], 0.045, 0.08, 0.1, seed=35)


def add_legs(b):
    boulder(b, "shinR", "legR", [(248, 408), (262, 384), (273, 371), (325, 370), (334, 395), (341, 428), (328, 463), (262, 461), (250, 444)], [(272, 375), (311, 375), (315, 423), (295, 437), (262, 430), (250, 408)], 0.06, 0.07, 0.11, seed=41)
    boulder(b, "footR", "legR", [(264, 460), (324, 462), (340, 484), (335, 501), (254, 504), (246, 486)], [(272, 466), (320, 467), (335, 485), (330, 500), (260, 502), (260, 486)], 0.05, 0.055, 0.1, seed=42)
    boulder(b, "shinL", "legL", [(172, 420), (182, 398), (240, 398), (258, 424), (246, 452), (184, 452)], [(188, 408), (232, 408), (242, 428), (190, 434)], -0.04, 0.06, 0.08, seed=43)
    boulder(b, "footL", "legL", [(184, 446), (242, 444), (260, 468), (252, 486), (182, 486), (172, 470)], [(188, 454), (236, 454), (248, 470), (240, 484), (184, 484), (180, 470)], -0.04, 0.06, 0.08, seed=44)


def disc(X, Y, r, d, squash=1.0, n=22):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); return [(X + r * math.cos(t), Y - r * squash * math.sin(t)) for t in a], d


def chip(b, name, O, d, colour, glow=None):
    """A thin flat piece on the plane of the face."""
    O = np.array(O, float); P = [V(X, Y, d - 0.004) for X, Y in O] + [V(X, Y, d) for X, Y in O]; n = len(O)
    F = [list(range(n, 2 * n)), list(range(n))[::-1]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]; W, F = outward((np.array(P), F))
    b.add(name, (W, F), colour, "head", fuse=False, surface="shell", **({"glow": glow} if glow else {}))


def add_lights(b):
    """The seven lights, which are its eyes: whole, a line, crossed lines, cut by a brow, arched."""
    def bent(X, Y, up, wide=6.6, thick=1.5):
        T = np.linspace(-1, 1, 9); return [(X + wide * t, Y - up * (1 - t * t) * 4 - thick) for t in T] + [(X + wide * t, Y - up * (1 - t * t) * 4 + thick) for t in T[::-1]]
    def lay(state):
        for i, (X, Y) in enumerate(DOTS):
            O, d = disc(X, Y, 7.4, FACE + 0.004); L, _ = disc(X, Y, 5.6, 0)
            if state == "Open":
                chip(b, f"rim{i}", O, d, RIM); chip(b, f"light{i}", L, d + 0.004, LIGHT, "#E8A85A")
            elif state == "Fierce":
                cut = lambda Q, h: so.clip([(x - X, -(y - Y)) for x, y in Q], h, 0.0); back = lambda Q: [(X + u, Y - v) for u, v in Q]
                chip(b, f"rim{i}", back(cut(O, 2.8)), d, RIM); chip(b, f"light{i}", back(cut(L, 1.0)), d + 0.004, LIGHT, "#E8A85A")
            else:
                chip(b, f"rim{i}", O, d, DIM); chip(b, f"line{i}", bent(X, Y, {"Shut": -0.35, "Smile": 0.8, "Squeeze": 0.0}[state], thick=2.4 if state == "Squeeze" else 1.5), d + 0.004, "#33241C")
    for state in ("Open", "Shut", "Squeeze", "Fierce", "Smile"):      # nothing here is fused, so there is no skin for the kit to lay them on
        lay(state); b.build(name=f"eyes.{state}")


def regirock(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_trunk(b); add_head(b); add_arms(b); add_legs(b); b.build()
    add_lights(b); k.export(out)


if __name__ == "__main__":
    regirock(*args())
