# Farigigiraf (No. 2981 of our own, grown from Farigiraf) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/farigigiraf.py -- <the export's Farigigiraf.glb> <out.glb>
#
# From its drawing: Farigiraf grown taller, its tail's head come off its own and grown a neck (the new feature): a dark neck that rises
# from the rump and curls over the back to look at the giraffe's, armoured, with lit violet eyes and long straight horns; the
# giraffe's own head free of its hood, a calm eye, brown patches on the cheek, waved horns lit at their tips; one pattern of zigzags,
# brown, gold and violet, runs down the first neck, along the flanks and up the second.
# The side view's own pixels are the measure (it faces right): P(X, Y, x) is a place from them; both heads stand a quarter larger, and
# the first neck is drawn out a little for it (PN). The pattern lies on the flank as the side view has it, and goes round the neck and the
# breast, round the rump and round each foreleg by angle and height (Round), or a camera before or behind it would see it as streaks.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args
_g = sibling("glacirune"); Bird, ramp = _g.Bird, _g.ramp
Limb = sibling("anomalorex").Limb
_v = sibling("voltcourser"); side, poly = _v.side, _v.poly
from mathutils.kdtree import KDTree
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
oval = sibling("somnarna").oval
eyes_of = sibling("excavabbit").eyes_of
build_worn = sibling("scimitail").build_worn
only = sibling("abyssaurus").only

# Its shiny parts what is one gold here: the bands', the neck's and breast's own, the shanks'; and the second neck from its head and the horns
GOLD, TAN, TAN_DK, BROWN, BROWN_DK, MANE = "#E8BE4E", "#A3642F", "#85501F", "#553522", "#3E2618", "#74461F"
THROAT, SHANK, BELLY = "#E0B038", "#EFCB68", "#C2943F"
MAGENTA, DUSK, DUSK_LT, DUSK_DK, LIT, HOOF = "#C04BB4", "#3D3156", "#5A4E78", "#272036", "#F08BF2", "#3A3350"
NAPE, HORN_LO, HORN_MID, HORN_HI = "#4C2B45", "#30203F", "#402A5C", "#5E4280"
INK, IVORY, EARIN = "#17111A", "#F4F0E6", "#D9B8A0"
Q = 0.00194


def P(X, Y, x=0.0):
    return np.array([x, (738 - X) * Q - 0.15, (725 - Y) * Q])


def yz(X, Y):
    return P(X, Y)[1:]


RISE = 0.075


def PN(X, Y, x=0.0):
    """A place on the first neck, drawn out upward from the withers: the head on it is a third larger than the drawing's and hides its top."""
    return P(X, Y, x) + np.array([0, 0, RISE * np.clip((372 - Y) / 180, 0, 1)])


HN, HB = PN(842, 192), 1.38                                                         # the giraffe's head about the top of its neck


def H(X, Y, x=0.0):
    return HN + (P(X, Y, x) - P(842, 192)) * HB


# The second neck: from the rump back and up, over, and forward again, leaning out to +X
CURL = [(590, 412, 0.0), (548, 392, 0.006), (505, 348, 0.022), (478, 295, 0.042), (474, 240, 0.058), (500, 202, 0.066), (548, 186, 0.066), (590, 190, 0.062)]
TAIL = Limb([P(*c) for c in CURL], np.array([38, 39, 37, 32, 28.5, 27, 27, 26]) * Q, np.array([34, 34, 33, 30, 27, 26, 26, 25]) * Q, (0, 0.8, 0.6))


def tail_ref():
    """The neck's outer side: away from the middle of the curl, all the way round it."""
    c = P(560, 300)[1:]; D = TAIL.P[:, 1:] - c; R = np.concatenate([np.zeros((len(D), 1)), D], 1); N = R - TAIL.T * (R * TAIL.T).sum(1, keepdims=True); TAIL.N = N / np.linalg.norm(N, axis=1, keepdims=True); TAIL.S = np.cross(TAIL.T, TAIL.N); s = np.sign(TAIL.S[:, :1].mean()); TAIL.sx = s


tail_ref()


NECK = [(752, 400, 56), (774, 354, 44), (793, 304, 32), (803, 253, 25.5), (815, 207, 23), (833, 179, 23)]


def add_body(b):
    V, F = tube([P(592, 424), P(622, 436), P(668, 440), P(712, 434), P(750, 424)], np.array([56, 62, 66, 68, 60]) * Q, seg=28)
    b.add("trunk", (V * (0.98, 1, 1), F), TAN, "body")
    b.add("breast", ell(P(764, 420), (0.104, 0.078, 0.13), rot=(18, 0, 0)), TAN, "body")
    b.add("neck", tube([PN(X, Y) for X, Y, _ in NECK], np.array([w for *_, w in NECK]) * Q, seg=22), THROAT, "head")
    for tag, bone, mass, L, R in (("fore", "leg{s}", (P(735, 446, 0.064), (0.05, 0.078, 0.125), (0, 0, 0)), [(738, 478, 0.07), (737, 520, 0.075), (738, 556, 0.078), (742, 582, 0.08), (737, 607, 0.08), (735, 640, 0.08), (734, 674, 0.08), (737, 698, 0.08), (741, 712, 0.08)], [33, 25, 17, 22.5, 14, 11.5, 11.5, 16.5, 13]),
                                  ("hind", "hind{s}", (P(585, 440, 0.062), (0.054, 0.088, 0.13), (-10, 0, 0)), [(590, 484, 0.072), (579, 526, 0.078), (551, 562, 0.082), (552, 590, 0.081), (555, 630, 0.08), (553, 674, 0.08), (556, 698, 0.08), (562, 712, 0.08)], [39, 27, 21.5, 14, 11.5, 11.5, 16.5, 13])):
        b.add(tag + "mass", ell(mass[0], mass[1], rot=mass[2]), TAN, bone, mirror=True)
        b.add(tag, tube([P(*c) for c in L], np.array(R) * Q, seg=18), TAN, bone, mirror=True)
        o = P(L[-1][0] + 2, 725, 0.08)
        for i, s in enumerate((1, -1)):                                            # a cloven hoof
            pts = [o + np.array([s * x, y, z]) for x, y, z in ((0.0015, 0.028, 0.0), (0.03, 0.024, 0.0), (0.034, -0.012, 0.0), (0.018, -0.052, 0.0), (0.0015, -0.05, 0.0), (0.0015, 0.024, 0.036), (0.025, 0.02, 0.038), (0.027, -0.01, 0.036), (0.012, -0.03, 0.03), (0.0015, -0.03, 0.03))]
            b.add(f"{tag}hoof{i}", hull(pts), HOOF, bone, fuse=False, mirror=True, surface="shell")
    b.add("tailneck", TAIL.solid(0.0, 1.0, nt=56, na=24), NAPE, "tail")


def add_head(b):
    r = lambda *a: tuple(np.array(a) * HB)
    b.add("skull", ell(H(856, 172), r(0.054, 0.062, 0.058), rot=(8, 0, 0)), GOLD, "head")
    V, F = tube([H(866, 180), H(890, 193), H(910, 203), H(918, 208)], np.array([0.05, 0.0385, 0.031, 0.026]) * HB, seg=20); b.add("muzzle", ((V - HN) * (0.98, 1, 1) + HN, F), GOLD, "head")
    b.add("nose", ell(H(915, 206), r(0.031, 0.026, 0.024), rot=(24, 0, 0)), TAN, "head")
    b.add("chin", ell(H(902, 216), r(0.024, 0.03, 0.014), rot=(14, 0, 0)), TAN, "head")
    # ossicones with their tufts
    b.add("knob", tube([H(850, 150, 0.024), H(846, 134, 0.031), H(844, 120, 0.035)], np.array([0.016, 0.0125, 0.0135]) * HB, seg=12), TAN, "head", mirror=True)
    for i, (dx, dy) in enumerate(((0, 0), (0.007, -0.006), (-0.007, 0.007))):
        p = H(844, 119, 0.035); b.add(f"tuft{i}", lick([p - (0, 0, 0.014), p + (dx * 0.8, dy * 0.8, 0.006), p + (dx * 1.8, dy * 1.8, 0.03)], [0.012, 0.014, 0.0015], (1, 0, 0), 0.85), BROWN, "head", fuse=False, mirror=True, surface="fur")
    # The crown and the ridge of the nose are tan down to the muzzle
    b.paint(lambda V: poly([(836, 165), (838, 152), (850, 157), (866, 158), (884, 172), (896, 186), (902, 200), (905, 240), (960, 240), (940, 160), (880, 90), (836, 90)], lambda X, Y: H(X, Y)[1:], 0.004)(V) * inside(np.abs(V[:, 0]) - np.interp(V[:, 1], [H(910, 0)[1], H(890, 0)[1], H(850, 0)[1]], [0.2, 0.034, 0.05]), 0.005), TAN, on=["skull", "muzzle"])
    # Ears: leaf-shaped, laid back and out
    def ear(u, v, l):
        o = H(836, 164, 0.052); ex, ey = unit(0.8, 0.5, 0.34), unit(-0.32, -0.1, 0.94); f = np.cross(ex, ey); f = f if f[1] < 0 else -f; u, v, l = (np.asarray(q, float) for q in (u, v, l)); return o + np.multiply.outer(u, ex) + np.multiply.outer(v, ey) + np.multiply.outer(l + 9 * v ** 2, f)
    E = [(-0.02, -0.012), (0.02, -0.03), (0.06, -0.029), (0.095, -0.014), (0.118, 0.006), (0.09, 0.024), (0.05, 0.03), (0.01, 0.022), (-0.02, 0.012)]
    b.add("ear", cutout(ear, E, 0.006, 0.012, 0.02), GOLD, "ear{s}", fuse=False, mirror=True, surface="fur"); b.add("earin", cutout(ear, [(0.012 + u * 0.78, v * 0.62) for u, v in E], 0.0085, 0.006, 0.02), EARIN, "ear{s}", fuse=False, mirror=True, surface="fur")
    # The waved horns, lit at their tips
    o = H(838, 152, 0.026); pts = [o + (P(X, Y, x) - P(838, 152, 0.026)) * (1.38, 1.08, 1.02) for X, Y, x in ((838, 152, 0.026), (822, 132, 0.034), (802, 114, 0.044), (775, 102, 0.054), (752, 88, 0.06), (737, 68, 0.064), (716, 48, 0.068))]
    lit_horn(b, "horn", pts, np.array([0.0215, 0.0195, 0.0175, 0.016, 0.0145, 0.0115, 0.002]) * HB, "head", 0.66)


def lit_horn(b, name, pts, R, bone, at):
    """A dark horn whose last part is light: two pieces of one curve, since light is a material of its own."""
    L = spline(pts, n=61); r = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(R)), R); c = int(at * 60)
    V, F = outward(tube(L[:c + 1:3], r[:c + 1:3], seg=10, per=2)); b.add(name, (V, F), None, bone, tint=ramp(np.clip((V[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2]), 0, 1), [(0, HORN_LO), (0.5, HORN_MID), (0.85, HORN_HI), (1, "#8C4C94")]), fuse=False, mirror=True, surface="shell")
    V, F = outward(tube(L[c - 2::3], r[c - 2::3] * 1.02, seg=10, per=2)); t = np.clip((V[:, 2] - L[c][2]) / (L[-1][2] - L[c][2]), 0, 1); b.add(name + "lit", (V, F), None, bone, tint=ramp(t, [(0, "#A251A6"), (0.4, LIT), (1, "#FBC4FA")]), fuse=False, mirror=True, glow=LIT, surface="skin")


# --- the pattern: traced on the side view ----------------------------------------------------------------------------------
class Round:
    """Places on the hide told by their angle about an upright line through the body and the drawing's height: (g, Y), g 0 on the
    middle line in front (or behind), 1 at the flank, 2 on the far side. mid gives the line's X at a height; x its place across."""

    def __init__(self, mid, to=-1.0, x=0.0):
        self.mid, self.to, self.x = np.array(mid, float), to, x
        ys = np.arange(100.0, 760.0); self.zs, self.ys = np.array([PN(0, y)[2] for y in ys])[::-1], ys[::-1]

    def __call__(self, V):
        Y = np.interp(V[:, 2], self.zs, self.ys); yc = (738 - np.interp(Y, self.mid[:, 1], self.mid[:, 0])) * Q - 0.15
        return np.degrees(np.arctan2(np.abs(V[:, 0]) - self.x, self.to * (V[:, 1] - yc))) / 90, Y

    def patch(self, O, edge=0.004):
        m = poly(O, lambda g, Y: (g * 0.1, Y * Q), edge)
        def mask(V):
            g, Y = self(V); return m(np.stack([g, g * 0.1, Y * Q], 1))
        return mask


BREAST = Round([(833, 179), (815, 207), (803, 253), (793, 304), (774, 354), (754, 400), (750, 760)])
RUMP = Round([(600, 100), (600, 760)], to=1.0)
KNEE = Round([(738, 100), (738, 760)], x=0.074)
GOLDS = [(562, 440), (566, 402), (584, 384), (604, 392), (640, 372), (690, 356), (735, 330), (770, 300), (792, 330), (806, 360), (800, 400), (790, 440), (770, 480), (758, 486), (752, 474), (742, 494), (725, 460), (712, 442), (698, 436), (690, 452), (668, 424), (660, 440), (640, 420), (622, 448), (606, 480), (592, 508), (576, 480)]


def zigzag(L, w):
    """A band that turns at each point of L, w deep, its corners straight above one another."""
    return [(x, y - w / 2) for x, y in L] + [(x, y + w / 2) for x, y in L[::-1]]


# Few and large: at the game's size the outline inks every small one, and the flank was noise.
BROWNS = [zigzag([(562, 418), (600, 478), (642, 396), (684, 446), (728, 356), (766, 400), (806, 326)], 40)]
VIOLETS = [[(576, 398), (604, 380), (640, 372), (600, 440)], [(652, 374), (706, 354), (684, 408)], [(690, 470), (728, 396), (764, 430), (744, 478)]]
# Round the neck and the breast (g, Y): a brown band down either side of the throat, toothed on both its edges, violet points between
# it and the mane; at the shoulder it turns into the flank's, and a violet tongue runs in over the breast beneath it
COLLAR = [[(1.5, 160), (0.7, 160), (0.26, 188), (0.68, 211), (0.24, 238), (0.68, 262), (0.22, 290), (0.68, 316), (0.2, 348), (0.62, 376), (0.34, 412), (1.02, 409), (1.02, 362), (0.92, 346), (1.12, 326), (1.6, 300), (1.12, 276), (1.62, 250), (1.12, 226), (1.62, 200)]]
COLLARV = [[(1.9, 204), (1.27, 226), (1.9, 246)], [(1.9, 254), (1.27, 276), (1.9, 296)], [(1.9, 306), (1.24, 330), (1.9, 340)], [(1.02, 424), (0.66, 428), (0.2, 452), (0.56, 459), (0.34, 494), (0.76, 480), (1.02, 482)]]
# Round the rump: the flank's last tooth comes about the thigh, a violet patch over it and two tongues under it
HAUNCH = [[(1.02, 458), (0.74, 482), (0.44, 418), (0.2, 418), (0.3, 462), (0.7, 530), (1.02, 498)]]
HAUNCHV = [[(1.02, 440), (0.76, 452), (0.54, 404), (1.02, 396)], [(1.1, 520), (0.72, 556), (0.3, 494), (0.34, 520), (0.72, 584), (1.1, 540)]]


def add_marks(b):
    # Painted into the hide, not laid on it: the game's outline follows every raised edge, and the flank was all ink.
    fore = lambda V: (lambda g, Y: np.maximum(inside(g - 1, 0.03), inside((Y - 338) * Q, 0.004)) * inside((Y - 505) * Q, 0.006) * inside(yz(690, 0)[0] * -1 + V[:, 1], 0.004))(*BREAST(V))
    aft = lambda V: inside(RUMP(V)[0] - 1, 0.03)
    def mark(m, colour, zone): b.paint(lambda V: m(V) * zone(V), colour, on=["trunk", "breast", "neck", "fore", "hind"])
    flank = lambda V: (1 - fore(V)) * (1 - aft(V)) * inside((BREAST(V)[1] - 540) * Q, 0.004)
    # The grounds: the throat's gold runs down the breast between the shoulders; the thigh's inner side is gold as the shank is
    mark(BREAST.patch([(-1, 100), (3, 100), (3, 345), (1.1, 400), (0.62, 430), (0.3, 470), (0.2, 560), (-1, 560)], 0.007), THROAT, lambda V: inside(V[:, 1] + 0.12, 0.01))
    mark(poly(GOLDS, yz, 0.004), GOLD, flank)
    mark(BREAST.patch([(1.05, 352), (0.86, 372), (0.52, 414), (0.12, 450), (0.44, 470), (0.24, 508), (0.8, 494), (1.05, 496)], 0.005), GOLD, fore)
    mark(RUMP.patch([(1.05, 386), (0.12, 386), (0.18, 474), (0.7, 546), (1.05, 511)], 0.005), GOLD, aft)
    for O in VIOLETS: mark(poly(O, yz, 0.004), MAGENTA, flank)
    for O in COLLARV: mark(BREAST.patch(O), MAGENTA, fore)
    for O in HAUNCHV: mark(RUMP.patch(O), MAGENTA, aft)
    for O in BROWNS: mark(poly(O, yz, 0.004), BROWN, flank)
    for O in COLLAR: mark(BREAST.patch(O), BROWN, fore)
    for O in HAUNCH: mark(RUMP.patch(O), BROWN, aft)
    # Two chevrons above the knee, their points down on the leg's outer front
    def chevron(at, w, wide, rise=44):
        def m(V):
            g, Y = KNEE(V); a = np.abs(g - 0.5); return inside((np.abs(Y - at + rise * a) - w / 2) * Q, 0.004) * inside(a - wide, 0.05)
        return m
    for at, w, wide, c in ((526, 24, 1.05, BROWN), (554, 16, 0.75, MAGENTA)): b.paint(chevron(at, w, wide), c, on=["fore"])
    tree = b.skin(0.009, 4)
    # Patches on the cheek, as far as the eye
    hs = side(only(b, ("skull", "muzzle"), 0.009))
    for i, O in enumerate(([(846, 170), (852, 163), (856, 170), (850, 176)], [(841, 182), (846, 175), (850, 186), (846, 196), (841, 192)], [(853, 182), (858, 176), (867, 188), (856, 191)], [(849, 200), (856, 194), (860, 204), (852, 204)], [(862, 200), (870, 192), (874, 202), (864, 206)], [(872, 190), (878, 188), (882, 196), (875, 198)], [(884, 194), (890, 192), (892, 199), (886, 199)])):
        b.add(f"patch{i}", cutout(hs, [tuple(H(*p)[1:]) for p in O], 0.003, 0.009, 0.03), BROWN, "head", fuse=False, mirror=True)
    hs = side(only(b, ("skull", "muzzle", "nose", "chin"), 0.009))                 # nostril and mouth
    for nm, O in (("nostril", [(914, 201), (918, 199), (921, 203), (918, 206)]), ("mouth", [(894, 212), (902, 213), (912, 215.5), (922, 214.5), (922, 216.5), (912, 218), (901, 215.5), (894, 214)])):
        b.add(nm, cutout(hs, [tuple(H(*p)[1:]) for p in O], 0.003, 0.009, 0.03), BROWN_DK, "head", fuse=False, mirror=True, surface="skin")
    # The second neck's: gold down its outer side, a zigzag of brown over it, violet points along the ridge
    A, U = np.meshgrid(np.linspace(-1.2, 1.2, 61), np.linspace(0.06, 1.0, 160)); G = TAIL.at(A.ravel() * 100, U.ravel(), 0.0); kd = KDTree(len(G))
    for i, g in enumerate(G): kd.insert(g, i)
    kd.balance(); memo = {}
    def place(V):                                                                  # where a point of the skin lies on the neck: round it and along it
        if len(V) not in memo:
            f = [kd.find(v) for v in V]; n = np.array([q[1] for q in f]); memo[len(V)] = A.ravel()[n], U.ravel()[n], np.array([q[2] for q in f])
        return memo[len(V)]
    ts = np.linspace(0.1, 0.985, 11)
    def band(wide):                                                                # its half width goes in and out at every turn
        def m(V):
            a, t, d = place(V); return inside(np.abs(a) - np.interp(t, ts, wide), 0.03) * inside(d - 0.02, 0.006) * inside(ts[0] - t, 0.01)
        return m
    b.paint(band([0.66 + 0.2 * (i % 2) for i in range(11)]), GOLD); b.paint(band([0.26 + 0.33 * ((i + 1) % 2) for i in range(11)]), BROWN)
    def gems(V):
        a, t, d = place(V); return np.max([inside(np.abs(a) / 0.24 + np.abs(t - ts[i]) / 0.08 - 1, 0.1) for i in range(1, 10, 2)], axis=0) * inside(d - 0.02, 0.006)
    b.paint(gems, MAGENTA)
    return tree


def paints(b):
    b.paint(poly([(500, 540), (545, 540), (560, 556), (578, 576), (640, 600), (640, 740), (500, 740)], yz, 0.005), SHANK, on=["hind"])
    b.paint(poly([(690, 497), (800, 497), (800, 740), (690, 740)], yz, 0.008), GOLD, on=["fore"]); b.paint(poly([(690, 560), (800, 560), (800, 740), (690, 740)], yz, 0.012), SHANK, on=["fore"])
    b.paint(lambda V: inside(V[:, 2] - (0.475 - 0.35 * np.abs(V[:, 0]) ** 1.2), 0.01), BELLY, on=["trunk", "breast"])


def add_mane(b, tree):
    """Rough hair down the back of the neck to the withers: a ridge and locks that lie back from it."""
    pts = [PN(838, 156), PN(822, 168), PN(798, 192), PN(785, 232), PN(776, 275), PN(757, 308), PN(722, 330), PN(692, 352)]
    V, F = tube(pts, [0.022, 0.03, 0.03, 0.028, 0.026, 0.026, 0.022, 0.008], seg=12, per=4); b.add("mane", outward((V * (0.8, 1, 1), F)), MANE, "head", fuse=False, surface="hair"); L = spline(pts, n=40); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for i, j in enumerate((2, 6, 10, 13, 16, 19, 22, 26, 30, 34)):
        o = L[j]; back = np.cross(T[j], (1.0, 0, 0)); back = back if back[1] > 0 else -back; d = unit(*(back * 0.55 + T[j] * 0.9 + np.array([((i % 3) - 1) * 0.25, 0, 0]))); W = 0.062 if i < 7 else 0.05
        b.add(f"mlock{i}", lick([o - d * 0.01, o + d * W * 0.35 + back * 0.014, o + d * W * 0.75 + back * 0.022, o + d * W * 1.25 + back * 0.018], [0.018, 0.02, 0.0135, 0.0015], (1, 0, 0), 0.7), MANE if i % 2 else TAN_DK, "head" if j < 26 else "body", fuse=False, surface="hair")


# --- the second head: plates over a dark skull, written looking ahead from the end of its neck ------------------------------
TB = 1.42
TO = P(588, 190, 0.062)
YAW = math.radians(-6)


def T(X, Y, x=0.0):
    p = (P(X, Y, x) - P(588, 190)) * TB; c, s = math.cos(YAW), math.sin(YAW); return TO + np.array([p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]])


def plates(b, name, L, tones=(DUSK_DK, DUSK, DUSK_LT), glow=None, bone="tail", mirror=True):
    """A flat-faced plate a side from its corners (X, Y, x), each face toned by the light on it."""
    for s in ((1, -1) if mirror else (1,)):
        V, F = hull([T(X, Y, x * s) for X, Y, x in L]); C = np.zeros((len(V), 3))
        for f in F:
            n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n /= max(np.linalg.norm(n), 1e-9); C[f] = ramp([0.5 + 0.5 * n @ unit(0.3, -0.45, 0.84)], [(0, tones[0]), (0.6, tones[1]), (1, tones[2])])[0]
        b.add(f"{name}{s}", (V, F), None, bone, tint=C, fuse=False, glow=glow, surface="shell")


def add_second(b):
    b.add("tskull", ell(T(600, 184), np.array([0.04, 0.05, 0.043]) * TB), DUSK, "tail")
    b.add("tsnout", ell(T(626, 192), np.array([0.027, 0.036, 0.022]) * TB), DUSK, "tail")
    b.add("tjaw", tube([T(588, 206), T(606, 222), T(620, 234)], np.array([0.03, 0.021, 0.014]) * TB, seg=14), DUSK, "tail")
    b.add("tmouth", ell(T(606, 210), np.array([0.022, 0.034, 0.015]) * TB), "#C9A13E", "tail")
    plates(b, "tcrown", [(582, 160, 0.0), (582, 164, 0.034), (590, 148, 0.0), (612, 160, 0.0), (612, 168, 0.03), (604, 178, 0.045), (584, 178, 0.046), (590, 170, 0.02)])
    plates(b, "tbrow", [(596, 168, 0.036), (610, 166, 0.028), (628, 178, 0.012), (632, 186, 0.02), (614, 182, 0.044), (598, 180, 0.05), (612, 176, 0.02)], (DUSK_DK, DUSK_LT, "#76608A"))
    plates(b, "tnose", [(622, 174, 0.0), (636, 182, 0.0), (646, 196, 0.0), (645, 206, 0.0), (643, 204, 0.02), (630, 206, 0.028), (622, 194, 0.034), (626, 182, 0.02)])
    plates(b, "tcheek", [(580, 188, 0.044), (594, 184, 0.054), (602, 192, 0.054), (598, 206, 0.05), (586, 220, 0.04), (576, 208, 0.04), (590, 200, 0.03)])
    plates(b, "tchin", [(596, 220, 0.03), (612, 230, 0.024), (624, 230, 0.014), (632, 218, 0.006), (630, 238, 0.004), (620, 246, 0.004), (598, 234, 0.018)])
    for i, (X, Y, x, L_) in enumerate(((641, 204, 0.013, 0.034), (627, 206, 0.026, 0.024), (615, 206, 0.031, 0.02))):
        p = T(X, Y, x)
        for s in (1, -1):
            q = T(X, Y, x * s); b.add(f"tfang{i}{s}", hull([q + (0.009, 0, 0.006), q + (-0.009, 0, 0.006), q + (0, 0.01, 0.006), q + (0, -0.01, 0.006), q + (0, 0.002, -L_)]), IVORY if i else DUSK_LT, "tail", fuse=False, surface="shell")
    # Eyes and marks that give light: loose glowing slivers standing on the plates
    G = lambda name, L, c, s: b.add(name, hull([T(X, Y, x * s) for X, Y, x in L]), c, "tail", fuse=False, glow=c, surface="skin")
    for s in (1, -1):
        G(f"teye{s}", [(600, 184, 0.049), (606, 178, 0.05), (617, 181, 0.047), (622, 189, 0.036), (613, 191, 0.045), (604, 189, 0.05), (609, 185, 0.058), (616, 186, 0.053)], LIT, s)
        G(f"tstreak{s}", [(582, 176, 0.049), (590, 178, 0.054), (598, 186, 0.0565), (590, 184, 0.057), (586, 180, 0.054)], LIT, s)
        b.add(f"tgold{s}a", hull([T(X, Y, x * s) for X, Y, x in ((592, 164, 0.034), (598, 163, 0.034), (608, 170, 0.037), (600, 170, 0.041), (597, 166, 0.042))]), GOLD, "tail", fuse=False, surface="skin")
        b.add(f"tgold{s}b", hull([T(X, Y, x * s) for X, Y, x in ((584, 192, 0.05), (589, 190, 0.053), (591, 202, 0.053), (586, 214, 0.045), (588, 202, 0.055), (584, 200, 0.05))]), GOLD, "tail", fuse=False, surface="skin")
    b.add("tgem", hull([T(X, Y, x) for X, Y, x in ((612, 160, 0.0), (618, 166, 0.013), (618, 166, -0.013), (628, 174, 0.0), (620, 164, 0.0), (618, 172, 0.0))]), LIT, "tail", fuse=False, glow=LIT, surface="skin")
    pts = [T(592, 172, 0.026), T(574, 158, 0.034), T(530, 128, 0.044), T(488, 98, 0.052), T(452, 72, 0.058)]
    for s in (1, -1):
        Q_ = [TO + (p - TO) * (1, 1, 1) for p in ([T(*a) for a in ((592, 172, 0.026 * s), (574, 158, 0.034 * s), (534, 131, 0.044 * s), (497, 104, 0.052 * s), (466, 82, 0.058 * s))])]
        one_horn(b, f"thorn{s}", Q_, np.array([0.024, 0.021, 0.0155, 0.0105, 0.0015]) * TB, "tail", 0.64)


def one_horn(b, name, pts, R, bone, at):
    plain = b.add
    def once(n, shape, c, bn, **kw):
        kw.pop("mirror", None); plain(n, shape, c, bn, **kw)
    b.add = once; lit_horn(b, name, pts, R, bone, at); b.add = plain


ALMOND = [(-1.1, -0.2), (-0.7, 0.4), (-0.2, 0.74), (0.3, 0.8), (0.8, 0.56), (1.1, 0.12), (0.7, -0.45), (0.15, -0.82), (-0.45, -0.8)]


def farigigiraf(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_head(b); add_second(b); paints(b); tree = add_marks(b); add_mane(b, tree)
    q0 = lambda V: ((V[:, None] - TAIL.P[None]) ** 2).sum(2)
    def weigh(V, W, bi):                                                           # the curl follows its bone in half, from the rump on
        t = W[:, bi["tail"]].copy(); W[:, bi["tail"]] = t * SHARE; W[:, bi["body"]] += t * (1 - SHARE); return W
    k.weigh = weigh
    ob = build_worn(b, ("mgold", "mark", "nmark", "mane", "mlock"), voxel=0.009, smooth=4, band=0.006, wband=0.05)
    n0 = len(k.surfaces[k.name][0]); ease_loose(ob, n0, "tail", SHARE)
    n = unit(0.8, -0.58, 0.12); o = H(869, 172, 0.05); q = tree.ray_cast(tuple(o + n * 0.4), tuple(-n))[0]
    look = lambda u, v: ramp(np.clip((np.asarray(v) + 0.8) / 1.5, 0, 1), [(0, "#8A7392"), (0.6, "#4A3654"), (1, "#2B1E33")])
    eyes_of(b, tree, np.array(q), n, (0.039, 0.032), ALMOND, [(None, IVORY, None), (oval(0.56, 0.84, (0.02, 0.0), n=20), look, None), (oval(0.26, 0.44, (0.02, 0.0), n=16), INK, None), (oval(0.16, 0.2, (-0.16, 0.3), n=12), "#FFFFFF", None)], INK, brow=(0.12, 0.4), line=0.24, fine=0.012, rim=1.18,
            lashes=([(-1.16, -0.16), (-0.68, 0.5), (0.1, 0.92), (0.95, 0.58), (1.34, 0.5)], 0.009))
    k.export(out)


SHARE = 0.5


def ease_loose(ob, first, bone, share):
    """The loose pieces of a bone follow it in part and the body for the rest."""
    g, body = ob.vertex_groups[bone], ob.vertex_groups["body"]
    for v in ob.data.vertices:
        if v.index >= first:
            for q in v.groups:
                if q.group == g.index and q.weight > 0:
                    w = q.weight; g.add([v.index], w * share, "REPLACE"); body.add([v.index], w * (1 - share), "REPLACE"); break


if __name__ == "__main__":
    farigigiraf(*args())
