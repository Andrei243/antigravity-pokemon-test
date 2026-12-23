# Somnikoala (No. 2775 of our own, grown from Komala) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/somnikoala.py -- <the export's Somnikoala.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2775-Somnikoala.jpg) and its three views: Komala grown up and still
# asleep, its log grown into a whole leafy bough that it lies along on its belly, its cheek on the bark, all four paws
# hanging: a lilac grey koala with great furred ears, pale closed lids, a broad nose, a ruff, and a nightcap of midnight
# blue with stars on it that falls over one ear and past its cheek to a pompon.
# Joints: the export sits upright (body at 0.266, head at 0.362); the drawing lies along the bough (X), so what hangs
# follows its limb's bone in part, and the bough is on body. The eyes are shut in every state, as Komala's are.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, spread, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g_ = sibling("glacirune"); Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout; so = sibling("somnarna"); states = sibling("raitenko").states; eased = sibling("mephitarch").eased
seen = sibling("dryadeon").seen; lick = sibling("kirinine").lick; Fur = sibling("dambarel").Fur; petal = sibling("sporepugil").petal
wood = sibling("glaciarbor").wood; normals = sibling("guillotyne").normals

FUR, FURL, FURD, BELLY = "#8287A6", "#ABAFCB", "#6B6789", "#9A8AB8"
RUFF, LID, MUZZLE, NOSE, NOSED, INK = "#A596C4", "#ABABCD", "#ADA3C6", "#74668C", "#54476A", "#2B2440"
EAR, EARD = "#B588BC", "#8A6699"
CAP, CAPD, CAPL, STAR = "#474E80", "#343A66", "#5D6597", "#A9C4D2"
BARK, BARKL, BARKD = "#8B866C", "#A8A285", "#57513F"
GREEN, TEAL, PLUM, SLATE = ("#2F7D72", "#46A78F", "#62C0A2"), ("#326E7E", "#4C98A2", "#6DB4B4"), ("#5D4585", "#8160A6", "#A583C4"), ("#3B5478", "#55759C", "#7596B6")
VOXEL = 0.0047


def D(X, Y, y=0.0):
    """A place of the drawing (its pixels) in the model: x along the bough, z up, y toward the back."""
    return np.array([(X - 520) * 0.000745, y, (866 - Y) * 0.000625])


BOUGH = [D(868, 843, -0.012), D(838, 740, -0.006), D(772, 645), D(640, 594), D(500, 566), D(380, 552), D(268, 512), D(196, 440, 0.004), D(156, 362, 0.008), D(122, 312, 0.012)]
HC = D(436, 424, -0.052)                                                              # the head's middle
YAW, ROLL, NOD = math.radians(17), math.radians(24), math.radians(4)
ez0 = np.array([-math.sin(ROLL), 0, math.cos(ROLL)]); f0 = unit(math.sin(YAW), -math.cos(YAW), -math.sin(NOD))
EY = unit(*(f0 - ez0 * (f0 @ ez0))); EZ = ez0; EX = np.cross(EZ, -EY); EX = EX if EX[0] > 0 else -EX    # its right (+X), the way it faces, its up


def h(u, f, v):
    """A place on the head: u toward +X, f forward out of the face, v up toward the crown."""
    return HC + EX * u + EY * f + EZ * v


def hw(u, f, v):
    return unit(*(EX * u + EY * f + EZ * v))


def hp(c, r, deform=None, sub=4):
    """An ellipsoid in the head's own frame."""
    V, F = ell((0, 0, 0), r, deform=deform, sub=sub); M = np.stack([EX, -EY, EZ], 1); return outward((V @ M.T + h(*c), F))


def back(P):
    Q = P - HC; return Q @ EX, Q @ EY, Q @ EZ


def add_body(k):
    a, c = D(585, 440, 0.0), D(765, 452, 0.004)
    k.add("chest", ell(D(588, 440, -0.002), (0.07, 0.073, 0.07)), FUR, "body")
    k.add("back", tube([D(585, 432), D(660, 408), D(735, 425), D(775, 452)], [0.066, 0.076, 0.078, 0.066], seg=24), FUR, "body")
    k.add("rump", ell(D(765, 452, 0.002), (0.064, 0.086, 0.08)), FUR, "body")
    k.add("stub", ell(D(842, 506, 0.02), (0.022, 0.024, 0.03)), FUR, "body")
    k.add("neck", ell(D(530, 440, -0.014), (0.062, 0.066, 0.062)), FUR, "body")
    # the arms: the near one hangs before the bough, the far one behind it
    k.add("shoulderR", ell(D(566, 500, -0.05), (0.046, 0.034, 0.055)), FUR, "armR")
    k.add("armR", tube([D(566, 500, -0.056), D(552, 590, -0.068), D(534, 676, -0.07)], [0.042, 0.037, 0.033], seg=18), FUR, "armR")
    k.add("pawR", ell(D(530, 706, -0.074), (0.0365, 0.031, 0.027)), FUR, "armR")
    k.add("armL", tube([D(470, 480, 0.04), D(430, 580, 0.05), D(412, 670, 0.05)], [0.036, 0.034, 0.03], seg=18), FUR, "armL")
    k.add("pawL", ell(D(414, 700, 0.045), (0.032, 0.029, 0.026)), FUR, "armL")
    # the legs
    k.add("haunchR", ell(D(728, 500, -0.05), (0.057, 0.036, 0.064)), FUR, "legR")
    k.add("legR", tube([D(730, 540, -0.062), D(748, 620, -0.066), D(740, 670, -0.066)], [0.046, 0.036, 0.032], seg=18), FUR, "legR")
    k.add("footR", ell(D(733, 705, -0.075), (0.035, 0.034, 0.026)), FUR, "legR")
    k.add("legL", tube([D(720, 500, 0.05), D(672, 600, 0.055), D(650, 660, 0.055)], [0.044, 0.035, 0.03], seg=18), FUR, "legL")
    k.add("footL", ell(D(646, 698, 0.05), (0.032, 0.03, 0.026)), FUR, "legL")
    for nm, bone, X, Y, y, r in (("pawR", "armR", 530, 722, -0.092, 1.0), ("footR", "legR", 733, 722, -0.094, 1.0), ("pawL", "armL", 414, 716, 0.028, 0.9), ("footL", "legL", 646, 712, 0.032, 0.9)):
        for j, dx in enumerate((-36, -12, 12, 36)):
            k.add(f"{nm}toe{j}", ell(D(X + dx * r, Y - 0.006 * dx * dx, y + 0.000006 * dx * dx), (0.0112, 0.0125, 0.0145), sub=3), FUR, bone)
    k.paint(lambda P: 0.75 * inside(P[:, 2] - 0.192, 0.014) * inside(np.abs(P[:, 1]) - 0.04, 0.012), BELLY, on=["back", "rump", "chest"])
    k.paint(lambda P: 0.7 * inside(0.345 - P[:, 2], 0.03) * (P[:, 0] > 0.02), FURL, on=["back", "rump", "chest"])
    k.paint(lambda P: 0.5 * inside(P[:, 2] - 0.112, 0.025), FURD, on=["paw", "foot", "arm", "leg"])


def add_head(k):
    k.add("skull", hp((0, 0, 0), (0.082, 0.074, 0.0715)), FUR, "head")
    k.add("jowls", hp((0, 0.012, -0.03), (0.084, 0.064, 0.044)), FUR, "head")
    k.add("muzzle", hp((0, 0.062, -0.034), (0.041, 0.028, 0.0255)), FUR, "head")
    for s, side in ((1, "R"), (-1, "L")):
        k.add("lip" + side, hp((0.015 * s, 0.079, -0.0425), (0.0205, 0.0155, 0.0135)), MUZZLE, "head")
        k.add("ear" + side, hp((0.108 * s, -0.012, 0.048), (0.052, 0.0235, 0.051)), FUR, "ear" + side)
        k.add("earroot" + side, hp((0.07 * s, -0.006, 0.03), (0.034, 0.03, 0.034)), FUR, "head")
    k.paint(lambda P: 0.85 * inside(np.hypot(back(P)[0] / 0.05, (back(P)[2] + 0.055) / 0.02) - 1, 0.2) * (back(P)[1] > 0.02), MUZZLE, on=["jowls", "muzzle", "skull"])


def add_face(b, tree):
    k = b.k
    at = seen(tree, h(0, 0.07, -0.02), hw(0, 1, 0.0), up=EZ)
    # the broad nose, dark below and lit above
    V, F = hp((0, 0.083, -0.0085), (0.0205, 0.0165, 0.0295), deform=lambda V: V * np.stack([1 + 0.14 * -V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=4); l = normals(V, F) @ unit(0.15, -0.35, 0.92)
    b.add("nose", (V, F), None, "head", tint=ramp(l, [(-1, NOSED), (-0.1, NOSED), (0.3, NOSE), (0.65, NOSE), (0.9, "#9C8FB4")]), fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"nostril{s}", hp((0.0088 * s, 0.0955, -0.0265), (0.0042, 0.003, 0.0036), sub=2), INK, "head", fuse=False, surface="skin")
        # a contented mouth
        b.add(f"mouth{s}", cutout(at, so.stroke([(0.0, -0.0225), (0.012 * s, -0.0305), (0.026 * s, -0.0285), (0.037 * s, -0.0185)], 0.0042), 0.0022, 0.006, 0.01), INK, "head", fuse=False, surface="skin")
        # the ear's lining, darker deep in it, ragged at its rim
        n = 34; g = np.random.RandomState(5).uniform(-0.0028, 0.0028, n) + np.where(np.arange(n) % 2, 0.0385, 0.0352)
        O = [((0.112 + g[i] * math.cos(t)) * s, 0.046 + g[i] * math.sin(t)) for i, t in enumerate(np.linspace(0, 2 * math.pi, n, endpoint=False))]
        e = seen(tree, h(0, 0.03, 0), hw(0, 1, 0), up=EZ); V, F = cutout(e, O, 0.0028, 0.008, 0.012); u, _, v = back(V); r = np.hypot(u - 0.1 * s, v - 0.036) / 0.048
        b.add(f"lining{s}", (V, F), None, "ear" + ("R" if s > 0 else "L"), tint=ramp(r, [(0, EARD), (0.5, EAR), (1, "#C79DCB")]), fuse=False)


def eye_place(s):
    return h(0.0435 * s, 0.056, 0.01), hw(0.42 * s, 0.9, 0.12)


def add_lids(b, tree):
    for s in (1, -1):
        p, n = eye_place(s); f = seen(tree, p, n, up=EZ)
        b.add(f"lid{s}", cutout(f, [(0.0245 * math.cos(t), 0.0235 * math.sin(t) + 0.002) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 0.0032, 0.008, 0.012), LID, "head", fuse=False)


def add_fur(b, tree):
    fur = Fur(b, tree); base, lit, dark = [(0, FUR), (0.6, FUR), (1, "#8D92B0")], [(0, FUR), (0.5, "#8D92B0"), (1, "#9CA1BF")], [(0, FUR), (0.5, FURD), (1, FURD)]
    # round each ear
    for s, side in ((1, "R"), (-1, "L")):
        for i, t in enumerate(np.linspace(-0.8, 2.75, 15)):
            u, v = 0.108 + 0.0445 * math.cos(t), 0.048 + 0.0435 * math.sin(t); d = hw((0.55 * math.cos(t) + math.sin(t)) * s, 0.0, 0.55 * math.sin(t) - math.cos(t)); p = h(u * s, -0.008 + 0.006 * (i % 2), v); l = 0.019 + 0.005 * (i % 3)
            b.add(f"earfur{s}{i}", lick([p - d * l * 0.5, p + d * l * 0.05, p + d * l * 0.55, p + d * l + hw(math.cos(t) * s, 0, math.sin(t)) * 0.004], [0.012, 0.0135, 0.0095, 0.001], EY, 0.85), FUR if i % 3 else "#8D92B0", "ear" + side, fuse=False)
        # the cheeks
        for i, (v, l) in enumerate(((0.0, 0.034), (-0.02, 0.038), (-0.042, 0.036), (-0.06, 0.03))):
            fur.tuft("cheek", h(0.072 * s, 0.022, v), hw(1 * s, -0.25, -0.45 - 0.2 * i), l, 0.022, base, "head", flick=0.008, n=6)
    # along the back and over the rump
    for i, X in enumerate((590, 625, 660, 695, 728, 758, 786, 806)):
        for j, y in enumerate((-0.028, 0.0, 0.03)):
            fur.tuft("back", D(X + 9 * (j % 2), 330 + 40 * (X > 760) + 60 * (X > 780), y), (1, 0.1 * (j - 1), -0.15 - 0.9 * (X > 750)), 0.046, 0.022, lit if (i + j) % 3 == 1 else base, "body", flick=0.0085, n=7, thick=0.3)
    for i, (Y, y) in enumerate(((478, -0.02), (496, 0.012), (515, 0.03), (525, -0.004), (540, 0.02))):
        fur.tuft("stub", D(842, Y, y), (0.7, 0.2, -1), 0.03, 0.022, base, "body", flick=0.01, n=6)
    # the ruff at its throat, pale lilac, and the hem of its elbows and knees
    for i, (X, Y, y) in enumerate(((556, 385, -0.055), (562, 412, -0.062), (556, 440, -0.066), (543, 466, -0.068), (524, 488, -0.066), (502, 505, -0.06), (536, 425, -0.066), (522, 455, -0.068), (560, 372, -0.03))):
        fur.tuft("ruff", D(X - 14, Y, y), (0.75, -0.3, -0.8), 0.042, 0.026, [(0, RUFF), (0.6, RUFF), (1, "#BDB0D6")], "body", flick=0.012, n=6)
    for i, (X, Y, y, w, bone) in enumerate(((604, 560, -0.066, (0.8, 0, -1), "armR"), (598, 592, -0.07, (0.7, 0, -1), "armR"), (588, 624, -0.072, (0.6, 0, -1), "armR"), (800, 575, -0.06, (0.7, 0.1, -1), "legR"), (796, 610, -0.064, (0.5, 0.1, -1), "legR"), (690, 560, -0.07, (-0.5, 0, -1), "legR"), (695, 590, -0.07, (-0.5, 0, -1), "legR"))):
        fur.tuft("hem", D(X, Y, y), w, 0.034, 0.022, dark if i % 2 else base, bone, flick=0.008, n=6)


def add_claws(b):
    for nm, bone, X, Y, y, r in (("a", "armR", 530, 734, -0.1, 1.0), ("b", "legR", 733, 734, -0.102, 1.0), ("c", "armL", 414, 727, 0.02, 0.9), ("d", "legL", 646, 723, 0.024, 0.9)):
        for j, dx in enumerate((-36, -12, 12, 36)):
            p = D(X + dx * r, Y - 0.006 * dx * dx, y + 0.000006 * dx * dx)
            b.add(f"claw{nm}{j}", lick([p + (0, 0.003, 0.004), p + (0, -0.006, -0.006), p + (0, -0.005, -0.0175)], [0.0052, 0.0052, 0.0008], (1, 0, 0), 0.9), INK, bone, fuse=False, surface="shell")


def add_bough(b):
    wood(b, "bough", BOUGH, [0.017, 0.033, 0.0335, 0.0285, 0.0285, 0.0285, 0.03, 0.0225, 0.0175, 0.0135], "body", ridges=8, twist=1.1, seg=34, per=8, tones=(BARKD, BARK, BARKL), seed=3, blunt=True)
    for i, (P, R) in enumerate((([D(262, 560, -0.01), D(232, 590, -0.018), D(204, 614, -0.026), D(176, 618, -0.03)], [0.017, 0.012, 0.009, 0.004]), ([D(806, 700, -0.01), D(790, 742, -0.024), D(764, 780, -0.034)], [0.018, 0.012, 0.008]),
                              ([D(176, 400, 0.004), D(182, 340, -0.012), D(176, 296, -0.022)], [0.014, 0.009, 0.006]), ([D(800, 610, 0.0), D(842, 612, -0.006), D(882, 624, -0.012)], [0.026, 0.018, 0.01]), ([D(214, 470, 0.0), D(180, 480, -0.012), D(150, 486, -0.02)], [0.016, 0.011, 0.007]))):
        wood(b, f"twig{i}", P, R, "body", ridges=5, twist=0.4, seg=16, per=5, tones=(BARKD, BARK, BARKL), seed=5 + i)
    p = D(352, 578, -0.0275)                                                               # a knot in the bark
    for i, (r, c) in enumerate(((0.017, BARKD), (0.013, BARKL), (0.0075, BARKD))):
        b.add(f"knot{i}", outward(ell(p + (0, -0.0008 * i, 0), (r * 1.25, 0.0045 + 0.001 * i, r * 0.72), sub=3)), c, "body", fuse=False, surface="shell")


def add_leaves(b):
    """Clusters of broad pointed leaves in teal, green, plum and slate, each turning its face to whoever looks."""
    rs = np.random.RandomState(7); n = 0; cam = unit(0.25, -0.93, 0.3)
    for (X, Y, y), count, L, start, end in (((136, 292, -0.004), 15, 0.066, 0, 360), ((146, 482, -0.014), 17, 0.069, 60, 330), ((882, 640, -0.016), 19, 0.072, -135, 125), ((764, 786, -0.03), 7, 0.054, 110, 330)):
        c = D(X, Y, y)
        for ring, (m, g, tilt) in enumerate(((count * 3 // 5, 1.0, 0.12), (count - count * 3 // 5, 0.74, 0.55))):
            for i in range(m):
                a = math.radians(start + (end - start) * (i + 0.5 * ring + rs.uniform(-0.18, 0.18)) / (m if end - start >= 360 else max(m - 1, 1)))
                x = unit(*np.cross((0, 0, 1), cam)); z = np.cross(cam, x); d = x * math.cos(a) + z * math.sin(a); l = L * g * rs.uniform(0.88, 1.16); d = unit(*(d + cam * (tilt + rs.uniform(-0.12, 0.12)) - np.array([0, 0, 0.12])))
                t = (GREEN, PLUM, TEAL, GREEN, SLATE, PLUM, GREEN)[n % 7]
                petal(b, f"leaf{n}", c + d * 0.006 - cam * 0.004 * ring, d, unit(*(cam + d * -0.3 + np.array(rs.uniform(-0.25, 0.25, 3)))), l, l * 0.47, [(0, t[0]), (0.35, t[1]), (1, t[2])], "body", curl=rs.uniform(-0.12, 0.08), thick=0.008, shape=(0.3, 0.8, 1.0, 0.7, 0.04)); n += 1
        for i in range(5):                                                      # and a few behind, for whoever stands there
            a = math.radians(start + (end - start) * (i + 0.5) / 5); d = unit(math.cos(a), 0.75, math.sin(a)); t = (TEAL, PLUM, GREEN)[i % 3]
            petal(b, f"leaf{n}", c + (0, 0.01, 0), d, unit(d[0] * -0.3, 1, 0.3), L * 0.85, L * 0.42, [(0, t[0]), (0.35, t[1]), (1, t[2])], "body", curl=-0.06, thick=0.008, shape=(0.3, 0.8, 1.0, 0.7, 0.04)); n += 1


def add_cap(b):
    """The nightcap: a crown drawn down over one side of the head and a long tail that falls past its cheek; a mesh of
    its own, with its stars and its pompon."""
    k = b.k; T = [h(-0.012, -0.012, 0.085), h(-0.054, 0.004, 0.09), D(290, 300, -0.082), D(272, 380, -0.108), D(272, 480, -0.108), D(279, 590, -0.102), D(284, 700, -0.098)]
    k.add("capdome", hp((-0.012, -0.014, 0.03), (0.0775, 0.0745, 0.0635)), CAP, "head")
    k.add("capfold", hp((-0.03, -0.004, 0.064), (0.054, 0.056, 0.036)), CAP, "head")
    k.add("captail", tube(T, [0.038, 0.041, 0.0385, 0.034, 0.0265, 0.0185, 0.0115], seg=20), CAP, "head")

    k.paint(lambda P: 0.6 * smoothstep(0.3, 1.0, np.sin(95 * P[:, 0] + 26 * P[:, 2] + 0.5)) * inside(P[:, 2] - 0.345, 0.03) * inside(P[:, 0] + 0.13, 0.02), CAPD)
    k.paint(lambda P: 0.7 * inside(0.352 - P[:, 2], 0.03), CAPL)
    surface = b.skin(0.0052, 4)
    # the furred hem
    fur = Fur(b, surface)
    for i, a in enumerate(np.linspace(-118, 100, 22)):
        d = math.radians(a); last = None
        for e in np.radians(np.arange(55, -30, -2.5)):                            # down the crown to where it meets the brow
            q = np.array([-0.012 + 0.0775 * math.sin(d) * math.cos(e), -0.014 + 0.0745 * math.cos(d) * math.cos(e), 0.03 + 0.0635 * math.sin(e)])
            if ((q / (0.082, 0.074, 0.0715)) ** 2).sum() < 1.12 or q[2] < 0.012:
                break
            last = q
        if last is not None:
            fur.tuft("hem", h(*(last + np.array([0, 0, 0.007]))), hw(0.35, 0.0, -1), 0.026 + 0.007 * (i % 3), 0.021, [(0, CAP), (0.6, CAP), (1, CAPL)] if i % 2 else [(0, CAP), (0.5, CAPD), (1, CAPD)], "head", flick=0.007, n=6)
    cam = (0.3, -0.92, 0.2); r = np.random.RandomState(3)
    for i, (X, Y, big) in enumerate(((306, 262, 1.0), (268, 300, 0.75), (246, 352, 0.85), (290, 385, 1.25), (404, 258, 1.05), (350, 246, 0.75), (246, 440, 0.8), (284, 466, 0.95), (262, 545, 0.8), (290, 610, 0.75), (276, 660, 0.6), (346, 300, 0.7))):
        p = D(X, Y, -0.13); q = surface.ray_cast(Vector(p + np.array([0, -0.3, 0])), Vector((0, 1, 0)))
        if q[0] is None:
            continue
        m = np.array(q[1]); at = seen(surface, np.array(q[0]), unit(*(m + np.array([0, -0.4, 0])))); R = 0.0135 * big; b.add(f"star{i}", cutout(at, so.star(R, 0.46, 5, 90 + r.uniform(-18, 18)), 0.0026, 0.006, R * 0.8), STAR, "head", fuse=False, surface="cloth")
    for i, (a, z) in enumerate(((20, 0.052), (-28, 0.06), (62, 0.03), (-70, 0.05), (0, 0.02), (-105, 0.02))):               # and on its back
        d = EX * math.sin(math.radians(a)) - EY * math.cos(math.radians(a)); q = surface.ray_cast(Vector(h(-0.012, -0.014, z) + d * 0.3), Vector(-d))
        if q[0] is not None:
            at = seen(surface, np.array(q[0]), np.array(q[1])); b.add(f"starb{i}", cutout(at, so.star(0.0125, 0.46, 5, 90 + 20 * i), 0.0026, 0.006, 0.01), STAR, "head", fuse=False, surface="cloth")
    c = D(284, 756, -0.098); b.add("pompon", outward(ell(c, (0.029, 0.029, 0.029), sub=3)), "#777BAB", "head", fuse=False)
    for i, q in enumerate(spread(64, turn=0.4)):
        q = unit(*(q + r.uniform(-0.12, 0.12, 3))); s = unit(*(q + np.array([0.25 * math.sin(3 * i), 0, -0.55]))); l = r.uniform(0.85, 1.2)
        b.add(f"pom{i}", lick([c + q * 0.02, c + q * 0.0285 + s * 0.003 * l, c + q * 0.03 + s * 0.01 * l, c + q * 0.032 + s * 0.0165 * l], [0.0105, 0.012, 0.0085, 0.001], q, 0.8), ("#9BA0C5", "#8A8FB8", "#AEB3D2")[i % 3], "head", fuse=False)
    b.build(voxel=0.0052, smooth=4, band=0.004, wband=0.03, name="cap")


def somnikoala(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k); add_head(k)
    tree = b.skin(VOXEL, 4)
    add_face(b, tree); add_lids(b, tree); add_fur(b, tree); add_claws(b); add_bough(b); add_leaves(b)
    ob = b.build(voxel=VOXEL, smooth=4, band=0.005, wband=0.03)
    body = k.surfaces[k.name]; add_cap(b); cap = k.ob; k.surfaces[k.name] = body
    meshes = [ob, cap]
    P, F, _ = body; tree = BVHTree.FromPolygons(P.tolist(), F); w = 0.0052
    LINES = {"Open": [[(-0.019, 0.0), (-0.009, -0.0085), (0.004, -0.0105), (0.0135, -0.006), (0.02, 0.0025)]],
             "Shut": [[(-0.019, -0.004), (-0.009, -0.0105), (0.004, -0.012), (0.0135, -0.009), (0.02, -0.003)]],
             "Smile": [[(-0.019, -0.0115), (-0.009, -0.0025), (0.002, 0.0005), (0.0125, -0.0025), (0.02, -0.0105)]],
             "Squeeze": [[(0.0185, 0.0085), (0.002, 0.0015), (-0.0165, -0.004)], [(0.0185, -0.0145), (0.002, -0.0085), (-0.0165, -0.004)]],
             "Fierce": [[(-0.0195, -0.0125), (-0.006, -0.0075), (0.007, -0.0015), (0.0205, 0.0065)]]}
    def lay(state):
        for s in (1, -1):
            p, n = eye_place(s); at = seen(tree, p, n, up=EZ)
            for j, L in enumerate(LINES[state]):
                b.add(f"line{s}{j}", cutout(at, so.stroke([(u * s, v) for u, v in L], w), 0.0056 + 0.0006 * j, 0.006, 0.008), INK, "head", fuse=False, surface="skin")
    n0 = set(o.name for o in __import__("bpy").data.objects)
    states(b, lay)
    import bpy
    meshes += [o for o in bpy.data.objects if o.name not in n0 and o.type == "MESH"]
    for o in meshes:
        for bone, share in (("armR", 0.3), ("armL", 0.3), ("earR", 0.5), ("earL", 0.4), ("head", 0.55)):
            eased(o, bone, "head" if bone.startswith("ear") else "body", share)
    k.export(out)


if __name__ == "__main__":
    somnikoala(*args())
