# Terrakhan (No. 2639 of our own, grown from Terrakion) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/terrakhan.py -- <the export's Terrakhan.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2639-Terrakhan.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Terrakion grown into a great black-maned bison of stone, its horns a crown of
# four, eyes like coals in a face half fur and half rock, and on its back a fortress: tiles of ochre, rust and slate laid
# over one another like a roof, spires at their corners and a broken keep standing in the middle.
# The frame (Sheet, Limb, metal) is cobaltarch.py's. `crag` (a faceted horn or tooth of rock along a curve), `slate` (a
# bevelled tile cut to any convex outline on a sloping roof) and `spire` are used through sibling("terrakhan").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, boxy, frames, outward, sibling, args

cb = sibling("cobaltarch")
Bird, ramp, states, cutout, caster, lick, tone, Fur, so = cb.Bird, cb.ramp, cb.states, cb.cutout, cb.caster, cb.lick, cb.tone, cb.Fur, cb.so
Sheet, Limb = cb.Sheet, cb.Limb
flap = sibling("muralist").flap

HIDE, BELLY = "#56544E", "#4A3B30"
FUR, FURD, FURL = "#2C2C2D", "#1B1B1D", "#4C4D50"
HORN, BOOT, HOOF = ("#81776A", "#ABA195", "#4F473D"), ("#625446", "#877763", "#3C3229"), ("#756B5E", "#978C7D", "#453D35")
OCHRE, RUST, SLATE, KEEP, BRICK = ("#94682F", "#BC8C49", "#5A3C1C"), ("#7F4232", "#A6614B", "#4C241C"), ("#4B4B46", "#6F6E67", "#2B2B2A"), ("#4A4843", "#6B6860", "#2C2B29"), ("#614436", "#83614E", "#392720")
TAN, COAL, INK = "#6F5943", "#F07A1C", "#121011"
Q = 0.871 / 460
S = Sheet(755, 605, Q, -1)
HC, BIG = np.array([565.0, 385.0]), 1.13
hd = lambda X, Y, x=0.0: S(HC[0] + (X - HC[0]) * BIG, HC[1] + (Y - HC[1]) * BIG, x * BIG)

TRUNK = Limb(S, [(598, 402, 62, 0, 54), (640, 396, 98, 0, 84), (700, 398, 104, 0, 92), (760, 394, 96, 0, 92), (812, 394, 90, 0, 86), (850, 396, 72, 0, 66), (874, 400, 40, 0, 42)], ref=(0, 0, 1))
FORE = Limb(S, [(658, 412, 56, 66, 46), (656, 465, 47, 78, 42), (652, 510, 40, 83, 38), (648, 550, 36, 85, 35), (645, 578, 35, 85, 35)])
HIND = Limb(S, [(842, 428, 56, 58, 48), (838, 470, 50, 68, 45), (852, 510, 38, 75, 37), (866, 545, 31, 77, 32), (862, 578, 31, 77, 32)])


# --- stone -------------------------------------------------------------------------------------------------------------
def stony(b, name, shape, tones, bone, mirror=False):
    """Flat-faced stone: one tone a face."""
    V, F = shape; b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, mirror=mirror, surface="shell")


def crag(b, name, pts, radii, tones, bone, mirror=False, seg=7, seed=0, flat=0.86, rough=0.09, n=None):
    """A horn or tooth of rock along a curve: rings of a few uneven corners, every face flat."""
    rs = np.random.RandomState(seed); P = spline(pts, per=3) if n is None else spline(pts, n=n); m = len(P); R = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(radii)), radii); T, X, Y = frames(P); turn = rs.uniform(0, 6)
    G = [[P[i] + R[i] * (1 + rs.uniform(-rough, rough)) * (X[i] * math.cos(a) + Y[i] * math.sin(a) * flat) for a in turn + np.linspace(0, 2 * math.pi, seg, endpoint=False)] for i in range(m)]
    V, F = [], []
    def face(*q):
        F.append(list(range(len(V), len(V) + len(q)))); V.extend(q)
    for i in range(m - 1):
        for j in range(seg):
            c = (j + 1) % seg; face(G[i][j], G[i][c], G[i + 1][c]); face(G[i][j], G[i + 1][c], G[i + 1][j])
    face(*G[0][::-1]); face(*G[-1])
    stony(b, name, outward((np.array(V), F)), tones, bone, mirror)


def boulder(b, name, c, n, up, w, h, t, tones, bone, mirror=False, seed=0, k=7):
    """A lump of rock set on a surface: c its place, n the way out of it, w and h its half sizes, t how far it stands."""
    rs = np.random.RandomState(seed); c, n = np.array(c, float), unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); pts = []
    for i in range(k):
        a = 2 * math.pi * (i + rs.uniform(-0.25, 0.25)) / k; g = rs.uniform(0.88, 1.1); d = x * math.cos(a) * w * g / max(abs(math.cos(a)), abs(math.sin(a))) ** 0.5 + y * math.sin(a) * h * g / max(abs(math.cos(a)), abs(math.sin(a))) ** 0.5
        pts += [c + d * 0.95 - n * t * 0.8, c + d + n * t * 0.25, c + d * rs.uniform(0.6, 0.74) + n * t * rs.uniform(0.85, 1.05)]
    stony(b, name, hull(pts, merge=9.0), tones, bone, mirror)


def roof(Y):
    """How far out the back's roof stands at a height of the sheet."""
    return np.interp(Y, [225, 250, 280, 320, 370, 410], [26, 44, 66, 88, 102, 108])


def slate(b, name, O, tones, bone="body", s=1, lift=0.0, thick=13.0, tilt=0.16, seed=0):
    """A tile of stone with the outline O (X, Y in the sheet's pixels), lying on the roof with its foot standing off it."""
    rs = np.random.RandomState(seed + len(O)); O = np.array(O, float); c = O.mean(0); y0 = O[:, 1].min(); pts = []
    for g, l in ((1.0, -thick * 0.9), (1.0, thick * 0.3), (0.86, thick)):
        for X, Y in c + (O - c) * g:
            x = roof(Y) + tilt * (Y - y0) + lift + l * (1 + 0.12 * rs.uniform(-1, 1)); pts.append(S(X, Y, x) * (s, 1, 1))
    stony(b, name, hull(pts, merge=7.0), tones, bone)


def spire(b, name, base, w, d, tip, tones, bone="body", seed=0, knee=0.45, blunt=0.16, mirror=False):
    """A standing splinter of rock: base its foot (X, Y, x) in the sheet's pixels, w and d its half sizes across and along, tip its point."""
    rs = np.random.RandomState(seed); base, tip = np.array(base, float), np.array(tip, float); pts = []
    for f, g in ((0.0, 1.0), (knee, 0.78), (0.8, 0.42), (1.0, blunt)):
        m = base + (tip - base) * f
        for a in np.linspace(0, 2 * math.pi, 5, endpoint=False) + 0.5:
            q = g * rs.uniform(0.82, 1.12); pts.append(S(m[0] + math.cos(a) * d * q, m[1] + 5 * rs.uniform(-1, 1) * (f in (knee, 0.8)), m[2] + math.sin(a) * w * q))
    stony(b, name, hull(pts, merge=6.0), tones, bone, mirror)


def wall(b, name, O, X0, X1, tones, bone="body", lean=0.0):
    """A broken wall across the back: O its outline (x, Y), from X0 to X1 along it."""
    from sculptkit import earclip
    p = [np.array(q, float) for q in O]; m = len(p)
    if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(p, p[1:] + p[:1])) < 0:
        p = p[::-1]
    y1 = max(q[1] for q in p); f = lambda q, X, g: S(X + lean * (y1 - q[1]), q[1], q[0] * g); A, B = [f(q, X0, 1.0) for q in p], [f(q, X1, 0.94) for q in p]; V, F = [], []
    def face(*q):
        F.append(list(range(len(V), len(V) + len(q)))); V.extend(q)
    for a, c, e in earclip(np.array(p)):
        face(A[a], A[c], A[e]); face(B[e], B[c], B[a])
    for i in range(m):
        j = (i + 1) % m; face(A[i], B[i], B[j], A[j])
    stony(b, name, outward((np.array(V), F)), tones, bone)


# --- the beast ---------------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("trunk", TRUNK.shape(28), HIDE, "body"); b.add("fore", FORE.shape(22), HIDE, "leg{s}", mirror=True); b.add("hind", HIND.shape(22), HIDE, "hind{s}", mirror=True)
    b.add("shoulder", ell(S(650, 395, 60), np.array((40, 52, 56)) * Q), HIDE, "body", mirror=True); b.add("haunch", ell(S(842, 412, 52), np.array((42, 46, 56)) * Q), HIDE, "body", mirror=True)
    for i, (X, Y, r, bn) in enumerate(((640, 332, (72, 66, 78), "body"), (598, 372, (68, 56, 88), "body"), (590, 330, (58, 52, 60), "head"), (578, 420, (46, 38, 62), "body"))):
        b.add(f"mane{i}", ell(S(X, Y), np.array(r) * Q), FUR, bn)
    b.add("skull", ell(hd(534, 372), np.array((44, 44, 44)) * Q * BIG), FUR, "head")
    b.add("snout", ell(hd(508, 408), np.array((31, 40, 27)) * Q * BIG, rot=(-42, 0, 0), deform=boxy(3)), FUR, "head")
    b.add("muzzle", ell(hd(493, 430), np.array((32, 20, 19)) * Q * BIG, rot=(-20, 0, 0), deform=boxy(3)), "#5E564C", "head")
    b.add("jaw", ell(hd(509, 449), np.array((33, 28, 14)) * Q * BIG, rot=(-14, 0, 0), deform=boxy(3)), BOOT[0], "head")
    b.paint(lambda P: inside(P[:, 2] - S(0, 484)[2] - 0.006 * np.sin(P[:, 1] * 70), 0.005) * inside(np.abs(P[:, 0]) - 0.13, 0.01), BELLY, on=["trunk"])
    for nm, L, bn, X in (("fore", FORE, "leg{s}", 634), ("hind", HIND, "hind{s}", 850)):               # cloven hooves, pale in front
        x0 = 85 if nm == "fore" else 77
        b.add(nm + "foot", ell(S(X + 4, 590, x0), np.array((35, 34, 18)) * Q), HIDE, bn, mirror=True)
        for g in (-1, 1):
            xs = lambda f: x0 + 17.5 * g + 16.5 * f
            pts = [S(X + a, Y, xs(f)) for a, Y, f in ((22, 605, -1), (22, 605, 1), (-40, 605, -0.9), (-40, 605, 0.75 * -g), (-52, 605, 0.3 * -g), (-30, 583, -0.8), (-30, 583, 0.8), (18, 570, -0.85), (18, 570, 0.85), (-12, 566, -0.7), (-12, 566, 0.7))]
            stony(b, f"{nm}hoof{g}", hull(pts, merge=8.0), HOOF, bn, True)


def add_patches(b, tree):
    side = caster(tree, lambda X, Y: (S(X, Y, 170), np.array([-1.0, 0, 0])))
    for i, (O, bn) in enumerate((([(603, 398), (612, 366), (645, 346), (686, 350), (700, 385), (693, 420), (676, 434), (664, 424), (654, 446), (641, 424), (624, 434), (612, 416)], "body"), ([(664, 446), (690, 424), (698, 462), (690, 500), (674, 516), (662, 486), (668, 468)], "leg{s}"), ([(804, 396), (868, 398), (874, 440), (864, 478), (850, 490), (840, 456), (826, 440), (806, 428)], "hind{s}"))):
        b.add(f"patch{i}", cutout(side, O, 0.0045, 0.02, 16.0), TAN, bn, fuse=False, mirror=True)


def add_mane(b, tree):
    f = Fur(b, tree); rs = np.random.RandomState(2639); st = [(0, FURD), (0.45, FUR), (0.85, "#3A3A3D"), (1, FURL)]
    # back over the shoulders, in rows from the hindmost
    for r, (row, L, w) in enumerate((([(650, 400, 72), (672, 356, 70), (688, 318, 50)], 0.11, 0.056), ([(628, 420, 72), (642, 380, 74), (656, 336, 66), (664, 296, 42)], 0.125, 0.06), ([(604, 430, 66), (616, 390, 74), (630, 350, 74), (636, 306, 56), (640, 274, 24)], 0.13, 0.062), ([(585, 400, 64), (596, 362, 70), (604, 322, 60), (610, 286, 36), (612, 268, 10)], 0.125, 0.06), ([(572, 372, 62), (578, 336, 56), (582, 300, 36), (584, 284, 10)], 0.11, 0.056), ([(556, 340, 44), (558, 322, 26), (560, 314, 8)], 0.09, 0.05))):
        for i, (X, Y, x) in enumerate(row):
            for s in (1, -1):
                f.tuft("mane", S(X, Y, x * s), (0.25 * s, 1.0, 0.1 - 0.35 * (Y > 340)), L * rs.uniform(0.9, 1.18), w * 1.15, st, "head" if r > 3 else "body", flick=0.026, thick=0.42)
    # the beard, hanging to a point between the fore legs
    for r, (Y, X, wide, count, L, w) in enumerate(((455, 578, 26, 4, 0.12, 0.054), (430, 566, 46, 5, 0.135, 0.062), (404, 560, 58, 6, 0.14, 0.064), (376, 560, 62, 6, 0.13, 0.062))):
        for i in range(count):
            q = (i + 0.4 * (r % 2)) / (count - 1 + 0.4 * (r % 2)) * 2 - 1; f.tuft("beard", S(X + 26 * q * q, Y, wide * q * 1.12), (-0.25 * q, 0.12, -1), L * rs.uniform(0.92, 1.15), w * 1.15, st, "body" if r < 2 else "head", flick=0.02, thick=0.42)
    # the shock over the brow, and points down the breast's edge
    for i, (X, Y, x, d, L) in enumerate(((530, 334, 0, (0, -0.9, -0.5), 0.075), (532, 334, 12, (0.4, -0.9, -0.5), 0.07), (532, 334, -12, (-0.4, -0.9, -0.5), 0.07), (528, 340, 24, (0.5, -0.8, -0.8), 0.065), (528, 340, -24, (-0.5, -0.8, -0.8), 0.065), (542, 322, 8, (0.1, 0.6, 1), 0.07), (544, 324, -14, (-0.2, 0.6, 1), 0.07))):
        f.tuft("shock", hd(X, Y, x), d, L, 0.042, st, "head", flick=0.02, thick=0.5)


# --- the fortress ------------------------------------------------------------------------------------------------------
TILES = [("O", [(697, 360), (738, 372), (776, 372), (770, 394), (752, 410), (708, 398)], -3), ("O", [(776, 374), (802, 380), (864, 380), (873, 402), (858, 411), (800, 399)], -3), ("R", [(646, 316), (692, 324), (699, 332), (698, 354), (690, 367), (654, 359)], 0),
         ("R", [(699, 332), (722, 346), (762, 360), (802, 356), (800, 374), (738, 376), (702, 360)], 4), ("R", [(800, 350), (848, 352), (861, 378), (854, 386), (806, 376)], 4), ("S", [(702, 322), (712, 314), (742, 326), (802, 338), (801, 353), (772, 362), (718, 349)], 9), ("S", [(803, 338), (842, 336), (848, 357), (812, 359)], 9),
         ("R", [(706, 286), (740, 296), (782, 298), (779, 326), (752, 332), (712, 318)], 9), ("O", [(634, 272), (646, 264), (682, 262), (708, 284), (710, 311), (700, 324), (654, 321), (634, 301)], 12), ("O", [(779, 308), (800, 292), (824, 298), (825, 326), (808, 340), (784, 330)], 13), ("S", [(703, 270), (715, 262), (742, 272), (784, 282), (784, 297), (768, 304), (738, 302), (712, 287)], 13),
         ("R", [(622, 236), (650, 226), (672, 250), (668, 270), (638, 270)], 8), ("S", [(654, 226), (674, 215), (702, 242), (714, 264), (702, 274), (680, 260)], 12)]


def add_fortress(b, tree):
    T = {"O": OCHRE, "R": RUST, "S": SLATE}
    for s in (1, -1):
        for i, (c, O, l) in enumerate(TILES):
            slate(b, f"tile{i}{s}", O, T[c], s=s, lift=l, seed=i * 3 + (s < 0))
        spire(b, f"front{s}", (684, 306, 78 * s), 15, 19, (685, 218, 80 * s), OCHRE, seed=3 + s); spire(b, f"rear{s}", (800, 318, 82 * s), 13, 17, (803, 234, 84 * s), OCHRE, seed=6 + s)
        spire(b, f"thorn{s}", (828, 322, 70 * s), 10, 12, (852, 306, 82 * s), OCHRE, seed=9, knee=0.5)
        # a low wall of battlements down each side
        for j, X in enumerate((716, 744, 772)):
            stony(b, f"merlon{s}{j}", hull([S(X + a, Y, (46 + e) * s) for a in (-11, 11) for Y, e in ((286, 14), (286, -6), (250 + 5 * (j % 2), 6), (250 + 5 * (j % 2), -6))]), RUST if j % 2 else BRICK, "body")
        stony(b, f"parapet{s}", hull([S(X, Y, (44 + e) * s) for X in (704, 786) for Y, e in ((292, 18), (292, -10), (264, 9), (264, -8))]), BRICK, "body")
    # behind, the roof goes on round the haunches to the tail: rows of tiles, the lowest first
    for i, (X, Y, x, w, h, m) in enumerate(((866, 386, 62, 0.066, 0.036, OCHRE), (874, 396, 26, 0.05, 0.034, OCHRE), (858, 362, 70, 0.056, 0.03, RUST), (870, 372, 40, 0.056, 0.03, RUST), (850, 342, 64, 0.05, 0.028, SLATE), (860, 350, 28, 0.052, 0.03, SLATE), (832, 318, 60, 0.05, 0.03, OCHRE), (846, 324, 30, 0.048, 0.03, RUST), (800, 292, 40, 0.05, 0.034, SLATE), (742, 288, 34, 0.09, 0.03, SLATE))):
        for s in (1, -1):
            q = tree.find_nearest(Vector(S(X, Y, x * s))); n = unit(*(np.array(q[1]) + (0, 0.1, 0.25))); boulder(b, f"rumptile{i}{s}", np.array(q[0]) + n * 0.012, n, (0, -0.4, 1), w, h, 0.018, m, "body", seed=90 + i, k=6)
    # the ridge: tiles over the withers and the tail's root
    for i, (X, Y, x, w, h, t, m) in enumerate(((640, 236, 0, 27, 16, 9, RUST), (662, 226, 0, 25, 14, 9, SLATE), (858, 338, 0, 22, 17, 9, SLATE), (872, 366, 0, 17, 21, 8, BOOT))):
        n = (0, -0.3, 1) if i < 2 else (0, 0.75, 0.6); boulder(b, f"ridge{i}", S(X, Y, x), n, (0, 1, 0.2) if i < 2 else (0, -0.5, 1), w * Q * 1.4, h * Q * 1.2, t * Q * 1.5, m, "body", seed=20 + i, k=6)
    # the keep: a tall broken wall of two peaks before, another behind, brick between, a red gable at either end
    wall(b, "keep0", [(-52, 292), (-50, 236), (-40, 226), (-35, 168), (-26, 142), (-15, 145), (-8, 180), (4, 178), (10, 150), (20, 130), (31, 139), (38, 196), (46, 214), (52, 292)], 700, 727, KEEP, lean=0.02)
    wall(b, "keep1", [(-48, 306), (-46, 250), (-38, 238), (-32, 200), (-22, 188), (-12, 196), (-6, 222), (8, 220), (14, 192), (24, 180), (32, 188), (38, 240), (46, 254), (50, 306)], 783, 805, KEEP, lean=-0.02)
    for s in (1, -1):
        stony(b, f"hall{s}", hull([S(X, Y, (22 + e) * s) for X in (724, 787) for Y, e in ((292, 16), (292, -8), (212, 10), (212, -8))]), BRICK, "body")
        for j, X in enumerate((735, 756, 777)):
            stony(b, f"hallmerlon{s}{j}", hull([S(X + a, Y, (22 + e) * s) for a in (-8, 8) for Y, e in ((216, 11), (216, -8), (197 + 4 * (j % 2), 7), (197 + 4 * (j % 2), -6))]), BRICK, "body")
        spire(b, f"flank{s}", (694, 270, 46 * s), 15, 13, (695, 190, 40 * s), RUST, seed=12 + s)
    spire(b, "gable0", (690, 268, 4), 34, 13, (696, 178, 0), RUST, seed=15, knee=0.4); spire(b, "gable1", (820, 338, 0), 34, 13, (814, 236, 2), RUST, seed=17, knee=0.55, blunt=0.3); spire(b, "gable2", (836, 340, 4), 16, 9, (832, 286, 6), RUST, seed=18)


def add_boots(b, tree):
    """Lumps of rock grown round each shank, three rows of them, the largest at the knee."""
    for nm, L, bn, rows in (("fb", FORE, "leg{s}", ((67, 4, 0.068, 0.05, 0.026), (86, 4, 0.068, 0.04, 0.024))), ("hb", HIND, "hind{s}", ((68, 4, 0.062, 0.056, 0.024), (89, 4, 0.06, 0.036, 0.021)))):
        for r, (v, count, w, h, t) in enumerate(rows):
            for i in range(count):
                a = 2 * math.pi * (i + 0.5 * (r % 2)) / count + 0.15; c, o = L.ring(a, v / 100); n = unit(*o); up = -L.T[min(int(v / 100 * (len(L.T) - 1)), len(L.T) - 1)]
                boulder(b, f"{nm}{r}{i}", c + o + n * 0.002 + up * 0.006 * (-1) ** i, n, up, w, h * (1 + 0.16 * (-1) ** i), t, BOOT, bn, True, seed=31 * r + i)
        a = 0.5 if nm == "fb" else 2.6; c, o = L.ring(a, 0.5 if nm == "fb" else 0.48); boulder(b, nm + "peak", c + o * 1.02, unit(*o), (0, 0, 1), 0.036, 0.05, 0.022, BOOT, bn, True, seed=77)


# --- the head ----------------------------------------------------------------------------------------------------------
def add_head(b, tree):
    crag(b, "horn", [hd(550, 356, 32), hd(547, 362, 78), hd(538, 344, 118), hd(526, 292, 132), hd(516, 240, 112), hd(509, 188, 104)], np.array([26, 28, 27, 22, 14, 2.5]) * Q, HORN, "head", True, seg=7, seed=2, n=12)
    crag(b, "tine", [hd(550, 344, 22), hd(546, 318, 50), hd(540, 280, 62), hd(533, 240, 50), hd(528, 206, 50)], np.array([16, 16, 14, 10, 2]) * Q, HORN, "head", True, seg=6, seed=5, n=9)
    # the ears, small and held out under the horns
    P = [hd(552, 382, 36), hd(552, 380, 56), hd(556, 382, 74), hd(560, 386, 88)]; V, F = flap(P, [0.008, 0.018, 0.014, 0.0015], 0.007, (0, 0.2, 1)); b.add("ear", (V, F), "#3B3D3C", "head", fuse=False, mirror=True)
    front = caster(tree, lambda x, Y: (hd(430, Y, x), unit(0, 1, 0))); quarter = caster(tree, lambda x, Y: (hd(470, Y, x) + (0.14, -0.14, 0), unit(-0.55, 0.85, 0)))
    smooth = lambda L: [tuple(p) for p in spline([(*q, 0) for q in L], per=3, closed=True)[:, :2]]
    # rock that shows through the fur: brows, cheekbones, jaw
    for s in (1, -1):
        g = lambda O: [(x * s, y) for x, y in O]
        b.add(f"brow{s}", cutout(front, g([(12, 382), (24, 376), (44, 366), (38, 352), (30, 336), (24, 356), (10, 366)]), 0.012, 0.03, 9.0), BOOT[0], "head", fuse=False, surface="shell")

        b.add(f"cheek{s}", cutout(front, g([(18, 396), (30, 399), (42, 388), (45, 398), (36, 407), (24, 408)]), 0.006, 0.02, 9.0), "#A85A22", "head", fuse=False)
        b.add(f"bone{s}", cutout(front, g([(14, 398), (22, 406), (27, 420), (24, 436), (17, 424)]), 0.007, 0.02, 9.0), "#7A6856", "head", fuse=False, surface="shell")
        for i, (X, Y, x, w, h) in enumerate(((541, 408, 41, 0.028, 0.03), (529, 432, 38, 0.03, 0.022), (511, 450, 34, 0.026, 0.017))):
            boulder(b, f"jawrock{i}{s}", hd(X, Y, x * s), (0.9 * s, -0.45, -0.1), (0, 0, 1), w, h, 0.016, BOOT, "head", seed=50 + i)
        # tusks up out of the lower lip, nostrils in a broad nose
        crag(b, f"tusk{s}", [hd(496, 452, 26 * s), hd(484, 442, 34 * s), hd(478, 424, 37 * s), hd(482, 408, 33 * s)], [0.014, 0.0145, 0.0105, 0.001], ("#A69A88", "#CFC5B4", "#6E6456"), "head", seg=6, seed=8, n=6, rough=0.04)
        b.add(f"nostril{s}", cutout(front, g(smooth([(7, 426), (15, 421), (21, 425), (18, 432), (10, 432)])), 0.0045, 0.016, 6.0), INK, "head", fuse=False)
    b.add("lip", outward(tube([front(np.array([x]), np.array([Y]), np.array([0.001]))[0] for x, Y in ((-31, 452), (-22, 446), (-10, 443), (0, 444), (10, 443), (22, 446), (31, 452))], [0.003, 0.0055, 0.006, 0.006, 0.006, 0.0055, 0.003], seg=6, per=2)), INK, "head", fuse=False)
    f = Fur(b, tree)
    for x, L in ((0, 0.055), (12, 0.045), (-12, 0.045)):                                  # the tuft of its chin
        p = hd(498, 459, x); b.add(f"chin{x}", lick([p + (0, 0.012, 0.012), p - (0, 0, L * 0.4), p - (0, -0.004, L)], [0.017, 0.017, 0.001], (0, 1, 0), 0.7), FUR, "head", fuse=False)


def add_tail(b):
    P = [S(870, 392), S(890, 428, 6), S(912, 456, 20), S(934, 462, 42), S(950, 446, 60), S(956, 424, 68)]
    b.add("tail", outward(tube(P, np.array([17, 12, 10, 9, 8, 7]) * Q, seg=12, per=5)), HIDE, "tail", fuse=False)
    e = P[-1]
    for i, (off, d, L, w) in enumerate((((0, 0, 0), (0.12, 0.1, 1), 0.115, 0.024), ((0.012, 0.01, 0.0), (0.65, 0.5, 0.75), 0.08, 0.021), ((-0.008, -0.004, -0.006), (-0.6, -0.3, 0.75), 0.07, 0.02), ((0.01, 0.006, -0.012), (0.9, 0.5, 0.1), 0.055, 0.018))):
        d = unit(*d); o = e + np.array(off); crag(b, f"tailrock{i}", [o - d * 0.02, o + d * L * 0.35, o + d * L * 0.7, o + d * L], [w * 0.8, w * 1.5, w * 1.25, w * 0.35], BOOT, "tail", seg=5, seed=60 + i, n=4)


def terrakhan(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0105); whole = k.parts[:]; k.parts = [p for p in whole if not p["name"].startswith("mane")]; bare = b.skin(0.0105); k.parts = whole
    add_patches(b, bare); add_mane(b, tree); add_fortress(b, bare); add_boots(b, bare); add_head(b, tree); add_tail(b)
    b.build(voxel=0.0105, smooth=4, band=0.008, wband=0.05)
    ahead = caster(tree, lambda x, Y: (hd(430, Y, x), unit(0, 1, 0)))
    a, h = 0.0305, 0.019; E = [so.Face(tree, hd(505, 385, 27), (0.5, -0.86, 0.05), s) for s in (1, -1)]
    coal = lambda g: [(x * a * g, y * h * g) for x, y in [(-1.1, -0.7), (-0.6, 0.0), (0.0, 0.4), (0.6, 0.8), (1.1, 0.95), (1.0, 0.1), (0.5, -0.65), (-0.1, -0.95), (-0.7, -0.95)]]
    fire = lambda u, v: ramp(np.clip(np.hypot((u + 0.05 * a) / a, (v + 0.1 * h) / h), 0, 1), [(0, "#FFF0A0"), (0.35, "#FFC040"), (1, "#F0701C")])
    def lay(state):
        for f, sd in zip(E, "RL"):
            lit = state in ("Open", "Fierce"); V, F = cutout(ahead, [((1 if sd == "R" else -1) * x, y) for x, y in [(15, 372), (22, 364), (24, 352), (18, 358), (12, 366)]], 0.0155, 0.01, 9.0)      # the brow's fire dies down with the eye
            b.add("flame" + sd, (V, F), COAL if lit else "#5E3420", "head", fuse=False, **(dict(glow="#F07A1C") if lit else {}))
            b.add("socket" + sd, cutout(f.at, coal(1.4), 0.009 if state in ("Open", "Fierce") else 0.0012, 0.014, 0.02), INK, "head", fuse=False)
            so.eye(b, f, "eye" + sd, state, [(coal(1.0), fire, (1.0, 0.6, 0.15), 0.015)], (a, h), INK if state == "Fierce" else COAL, brow=(0.05, 0.68), line=0.36, fine=0.014)

    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    terrakhan(*args())
