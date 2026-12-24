# Raikou sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/raikou.py -- <the export's Raikou.glb> <out.glb>
# From its 3D picture, a side view whose pixels all of it is traced in: a sabre-toothed tiger, all shoulder and jowl, one
# forepaw lifted. A great white ruff of cheeks with two curls on the crown, a grey helmet that comes down in a point on the
# nose and out in a horn over either cheek, a red eye under its edge; across the muzzle a pale blue X, under it two sabres
# as long as the face. Black brushstrokes down yellow flanks; thick legs on paws with three great claws. A violet cloud
# lies over the back in ropes that roll up at the rump, one great ball on them; the tail a stroke of lightning to a star.
# On suicune.py's frame for the three beasts (Side, limb, mass).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, slab, outward, args, sibling

su = sibling("suicune"); lx, lock, so, ex, cutout, limb, mass, swept, crumbs, shared = su.lx, su.lock, su.so, su.ex, su.cutout, su.limb, su.mass, su.swept, su.crumbs, su.shared
YELLOW, WHITE, HELM, HELMLT, CLOUD, CLOUDDK, CLOUDLT = "#EEC418", "#D6DEE5", "#4C565F", "#66727C", "#A58DBC", "#86709F", "#BCA6D0"
BLUE, CREAM, STRIPE, RED, INK = "#56C2E8", "#DDD5AA", "#23272B", "#D8232E", "#17181C"

S = su.Side(0.0024, 248)
FORE = {"R": [(192, 292, 0.095, 44), (200, 345, 0.112, 33), (176, 382, 0.118, 27), (140, 408, 0.118, 23), (124, 426, 0.118, 23)],
        "L": [(172, 300, -0.085, 42), (166, 360, -0.105, 29), (164, 415, -0.11, 21), (165, 458, -0.11, 20.5), (164, 474, -0.11, 21)]}
HIND = {"R": [(345, 296, 0.085, 46), (362, 345, 0.107, 36), (380, 392, 0.112, 20.5), (382, 436, 0.112, 17), (381, 472, 0.112, 19)],
        "L": [(322, 300, -0.08, 44), (312, 352, -0.1, 31), (324, 396, -0.108, 21), (336, 436, -0.108, 18.5), (334, 466, -0.108, 20)]}
HEAD = 1.06


def add_body(b):
    mass(b, S, "chest", "body", 184, 286, 0, (0.13, 50, 54), YELLOW, rot=(-12, 0, 0))
    b.add("middle", tube(S.line([(190, 280), (250, 288), (310, 288), (342, 290)]), np.array([50, 46, 43, 46]) * S.q, seg=24), YELLOW, "body")
    mass(b, S, "rump", "body", 342, 290, 0, (0.122, 42, 46), YELLOW)
    b.add("neck", tube(S.line([(182, 262), (150, 235)]), np.array([48, 42]) * S.q), WHITE, "head")
    limb(b, S, "fore", "leg{s}", FORE, YELLOW); limb(b, S, "hind", "hind{s}", HIND, YELLOW)
    for i, (X, X2, Y2) in enumerate(((232, 233, 353), (248, 249, 357), (272, 277, 360), (290, 300, 362))):
        lock(b, f"tuft{i}", S.line([(X, 322, 0.07), ((X + X2) / 2, 340, 0.078), (X2, Y2, 0.076)]), np.array([11, 6.5, 0.8]) * S.q, (1, 0, 0), YELLOW, "body", f=0.7, mirror=True, seg=10)
    THROAT = [(40, 225), (150, 225), (166, 254), (180, 277), (190, 287), (183, 318), (171, 352), (150, 380), (40, 400)]
    b.paint(lambda P: lx.poly_mask(*S.pic(P), THROAT, edge=1.8), WHITE, on=["chest", "neck", "middle"])
    b.paint(lambda P: inside(P[:, 2] - S(0, 332)[2] - 0.004, 0.004) * inside(np.abs(P[:, 0]) - 0.062, 0.004), WHITE, on=["middle", "chest", "rump"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.072 + 0.4 * np.maximum(0.3 - P[:, 2], 0), 0.004), WHITE, on=["hind"])


STROKES = ([(222, 243), (246, 261), (257, 274), (263, 292), (262, 314), (254, 294), (249, 278)], [(252, 275), (264, 250), (293, 271), (291, 284), (265, 264), (258, 282)], [(289, 278), (305, 256), (302, 278), (283, 315), (290, 291)],
           [(208, 274), (203, 294), (190, 302), (201, 330), (219, 323), (222, 304), (217, 280), (228, 298), (230, 313), (224, 335), (194, 347), (180, 297)], [(174, 337), (185, 359), (204, 360), (194, 374), (171, 377), (179, 362)],
           [(331, 295), (344, 325), (368, 340), (365, 311), (341, 281), (372, 306), (377, 361), (337, 334)], [(359, 369), (378, 373), (383, 356), (386, 391)])


def add_strokes(b):
    for O in STROKES:
        c = np.mean(O, axis=0); O = [tuple(c + (np.array(q) - c) * 1.1) for q in O]
        b.paint(lambda P, O=O: lx.poly_mask(*S.flank(P, 0.12), O, edge=1.4) * inside(0.066 - np.abs(P[:, 0]), 0.004), STRIPE)


def add_paws(b):
    """A broad paw whose three toes are great horn claws; the lifted one hangs from its wrist."""
    AT = {("fore", "R"): (S(114, 440, 0.118), 32), ("fore", "L"): (S.foot(148, -0.11) + (0, 0, 0.034), 0), ("hind", "R"): (S.foot(366, 0.112) + (0, 0, 0.034), 0), ("hind", "L"): (S.foot(321, -0.108) + (0, 0, 0.034), 0)}
    for leg, bone in (("fore", "leg{s}"), ("hind", "hind{s}")):
        def turn(s, p):
            c, a = AT[leg, s]; a = math.radians(a); y, z = p[1], p[2]; return np.array([abs(c[0]) + p[0], c[1] + y * math.cos(a) + z * math.sin(a) * -1, c[2] + y * math.sin(a) + z * math.cos(a)])
        b.each(leg + "paw", lambda s: ell(turn(s, (0, 0.012, 0)), (0.054, 0.06, 0.036), rot=(AT[leg, s][1], 0, 0)), YELLOW, bone)
        for i in range(3):
            q = i - 1
            b.each(f"{leg}toe{i}", lambda s: ell(turn(s, (q * 0.033, -0.026 + 0.008 * q * q, 0.002)), (0.021, 0.036, 0.027), rot=(AT[leg, s][1], 0, 0)), YELLOW, bone)
            def nail(s):
                return outward(tube([turn(s, (q * 0.034, y + 0.01 * q * q, z)) for y, z in ((-0.028, 0.004), (-0.056, 0.003), (-0.08, -0.012), (-0.092, -0.031))], [0.0185, 0.0195, 0.0145, 0.002], seg=14, per=5))
            b.each(f"{leg}claw{i}", nail, CREAM, bone, fuse=False, surface="shell")


def add_head(b):
    b.look(S(172, 238), yaw=-12, size=HEAD)
    mass(b, S, "skull", "head", 112, 206, 0, (0.086, 36, 32), WHITE)
    mass(b, S, "ruff", "head", 146, 212, 0, (0.112, 40, 39), WHITE)
    mass(b, S, "jowl", "head", 128, 222, 0.062, (0.05, 32, 27), WHITE, mirror=True)
    b.add("snout", tube(S.line([(104, 216), (80, 224), (66, 228)]), np.array([28, 21, 14]) * S.q), WHITE, "head")
    mass(b, S, "chin", "head", 86, 246, 0, (0.046, 23, 14), WHITE)
    b.add("curl", outward(tube(S.line([(150, 184), (143, 164), (150, 145), (165, 141), (172, 152), (165, 160), (158, 154)]), np.array([13, 11, 10, 9.5, 8.5, 7, 5]) * S.q, seg=14)), WHITE, "head")
    b.add("curl2", tube(S.line([(128, 180), (122, 160), (126, 146)]), np.array([13, 10.5, 8.5]) * S.q, seg=14), WHITE, "head")
    b.paint(lambda P: lx.poly_mask(*S.pic(P), [(108, 192), (142, 190), (128, 200), (112, 210)], edge=1.6) * inside(0.03 - np.abs(P[:, 0]), 0.004), YELLOW, on=["skull", "jowl", "ruff"])


def add_helm(b):
    """The helmet, one hard mass: the bridge down to its point on the nose, the brow, a horn over either cheek, five studs."""
    b.add("bridge", tube(S.line([(67, 228), (68, 212), (76, 194), (92, 180), (112, 176)]), np.array([3, 9, 15, 19, 17]) * S.q, seg=18), HELM, "head")
    b.add("brow", ell(S(98, 175, 0), (0.088, 28 * S.q, 13 * S.q), rot=(-16, 0, 0)), HELM, "head")
    lock(b, "wing", S.line([(84, 184, 0.045), (106, 178, 0.082), (134, 172, 0.108), (174, 157, 0.13)]), np.array([10, 13, 11, 0.8]) * S.q, (0.3, 0.2, 1), HELM, "head", f=0.75, mirror=True)
    mass(b, S, "stud", "head", 92, 164, 0, (0.017, 8, 6.5), HELMLT); mass(b, S, "studb", "head", 97, 168, 0.043, (0.017, 8, 6.5), HELMLT, mirror=True); mass(b, S, "studc", "head", 112, 172, 0.078, (0.015, 7, 5.5), HELMLT, mirror=True)
    b.build(voxel=0.0078, smooth=2, name="helm", band=0.004, surface="shell")


def add_cross(b):
    """The X over the muzzle: four points, the upper ones long and laid back along the cheeks."""
    c = (56, 227, 0.0)
    for nm, P, R in (("up", [c, (84, 214, 0.06), (112, 203, 0.112), (146, 190, 0.15)], [8, 10.5, 7, 0.6]), ("down", [c, (74, 235, 0.045), (90, 246, 0.08), (108, 260, 0.107)], [8, 9.5, 6, 0.6])):
        lock(b, nm, S.line(P), np.array(R) * S.q, unit(0.42, -0.9, 0.0), BLUE, "head", f=0.42, mirror=True, seg=14)
    b.build(voxel=0.0062, smooth=3, name="cross", surface="shell")


def add_fangs(b):
    F = [np.array([0.046, y, S(0, Y)[2]]) for y, Y in ((-0.4, 244), (-0.425, 262), (-0.43, 284), (-0.418, 310))]
    F = [p * (1, 1, 1) + (0, 0, 0.02) for p in F]
    b.add("fang", outward(tube(F, np.array([8.5, 8.5, 6.5, 0.8]) * S.q, seg=14)), CREAM, "head", fuse=False, mirror=True, surface="shell")


def add_cloud(b):
    def rope(name, pts, r, mirror=False, colour=CLOUD):
        V, F = tube(S.line(pts), np.array(r) * S.q, seg=20, per=6)
        for t, m in (("R", 1), ("L", -1)) if mirror else (("", 1),):
            b.add(name + t, (swept(V * (m, 1, 1), 0.2), F if m > 0 else [f[::-1] for f in F]), colour, "body")
    rope("spine", [(168, 206), (220, 200), (280, 194), (325, 190)], [18, 21, 22, 24])
    rope("side", [(168, 214, 0.04), (215, 221, 0.075), (270, 230, 0.095), (325, 239, 0.1), (366, 236, 0.1), (382, 218, 0.1), (366, 204, 0.105)], [12, 18, 20, 21, 20, 19, 21], True)
    for name, X, Y, x, r in (("great", 330, 166, 0, 39), ("small", 284, 182, 0.03, 19), ("back", 356, 178, 0.0, 28), ("core", 326, 212, 0.0, 36)):
        V, F = ell(S(X, Y, x), np.array([1.0, 1, 1]) * r * S.q); b.add(name, (swept(V, 0.2), F), CLOUD, "body")
    rope("roll", [(290, 196, 0.06), (314, 184, 0.075), (336, 176, 0.084)], [14, 18, 24], True)
    b.paint(lambda P: 0.7 * smoothstep(S(0, 190)[2], S(0, 150)[2], P[:, 2]), CLOUDLT)
    b.paint(lambda P: 0.75 * smoothstep(S(0, 224)[2], S(0, 256)[2], P[:, 2]), CLOUDDK)
    b.k.weigh = shared(lambda P: 1 - smoothstep(-0.26, -0.12, P[:, 1]), "body", "head", 0.8)
    crumbs(b.k.build(voxel=0.0092, smooth=2, name="cloud", wband=0.05))


def add_tail(b):
    a = math.radians(38); along = np.array([math.sin(a), math.cos(a), 0]); q = S.q * 1.02
    O = [(352, 256), (400, 290), (406, 184), (417, 184), (472, 298), (463, 303), (416, 214), (411, 312), (401, 310), (350, 274)]
    b.add("bolt", outward(slab([((X - 352) * q, (Y - 265) * -q) for X, Y in O], np.array([0.012, 0.3, S(352, 265)[2]]), along, np.array([0, 0, 1.0]), 0.022)), BLUE, "tail", fuse=False, surface="shell")
    b.add("spark", lx.star(np.array([0.012, 0.3, S(352, 265)[2]]) + along * (466 - 352) * q + np.array([0, 0, -(300 - 265) * q]), (along[1], -along[0], 0), (0, 0, 1), 0.066, 0.021, 0.022, points=7, turn=0.2), BLUE, "tail", fuse=False, surface="shell")


EYE = [(-1.15, -0.75), (-0.5, 0.25), (0.3, 0.75), (1.25, 1.05), (0.95, 0.0), (0.5, -0.65), (-0.1, -0.95), (-0.7, -1.0)]


def add_eyes(b, tree):
    ex.eyes_of(b, tree, S(98, 201, 0.066), unit(0.74, -0.66, 0.06), (0.033, 0.0255), EYE, [(None, "#F2F5F7", None), (so.oval(0.5, 0.74, (-0.16, -0.14)), RED, None), (so.oval(0.22, 0.4, (-0.18, -0.14)), INK, None), (so.oval(0.13, 0.16, (-0.36, 0.12)), "#FFFFFF", None)],
               INK, brow=(-0.06, 0.72), rim=1.14, line=0.3, fine=0.024, base=0.006)


def raikou(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_strokes(b); add_paws(b); add_head(b); tree = b.skin(0.0078); add_fangs(b); b.ahead()
    b.build(voxel=0.0084, smooth=5, band=0.004, wband=0.055)
    b.again(); add_helm(b); add_cross(b); b.ahead(); add_cloud(b); add_tail(b); b.build(name="tail")
    b.again(); add_eyes(b, tree); b.ahead()
    k.export(out)


if __name__ == "__main__":
    raikou(*args())
