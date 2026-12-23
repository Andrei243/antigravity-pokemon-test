# Gauntletron (No. 2992 of our own, grown from Iron Hands) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gauntletron.py -- <the export's Gauntletron.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2992-Gauntletron.jpg) and its three-view sheet, in the pixels of the
# sheet's side view: the robot sumo has become a gladiator: a barrel of a chest with two lamps in it, great arched
# pauldrons, and at the ends of its arms, the largest thing about it, two gauntlets of thick lapped plates over bronze
# hoops, light showing between them, three lit coils wound round each upper arm; a helmet with a stiff fan of a crest in
# yellow and steel over one bent slit of light for its two eyes; yellow plates on its knees, two toes to a foot.
# The older joints stand low (the arm's at the elbow, the leg's at the knee): pauldron, coils and thigh are the body's.
# Shared through sibling("gauntletron"): `Rod` (a stretch of a limb with places round and along it, and shells on it),
# `arch` (a section swept about the X axis: a pauldron, a mudguard), `settle` (every mesh's bones eased toward the body).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, loop, srgb, unit, spline, smoothstep, outward, boxy, sibling, args

tr = sibling("treadnought")
Bird, Limb, ramp, cutout, tone, cut, metal, Sheet, net, turned, bolts, prism_, eyes5 = tr.Bird, tr.Limb, tr.ramp, tr.cutout, tr.tone, tr.cut, tr.metal, tr.Sheet, tr.net, tr.turned, tr.bolts, tr.prism_, tr.eyes5
ease = sibling("aurelias").ease

PLATE = ("#706C63", "#A19D92", "#46433B")
SLATE = ("#383E3B", "#5D655F", "#222624")
DARK = ("#2A2B29", "#434541", "#191A19")
BRONZE = ("#7C6737", "#B39A5C", "#4D3F20")
YELLOW = ("#D3BB17", "#F2E258", "#8A7710")
LAMP, PALE, INK = "#FFE14A", "#FFFBD0", "#151412"
LIT = (1.0, 0.82, 0.2)
S = Sheet(1.066 / (706 - 12), 722, 706)
Q = S.q
NAPE, BIG = np.array([655.0, 216.0]), 1.38


def H(X, Y, x=0.0):
    """The head's own places: a small head on so broad a body is lost, so it is made over a third larger about the nape."""
    X, Y = NAPE + (np.array([X, Y], float) - NAPE) * BIG; return S(X, Y, x * BIG)


# --- shared ---------------------------------------------------------------------------------------------------------------
class Rod:
    """A stretch of a limb from A to B, r0 to r1 thick: at(u, v, lift), u in degrees round it from the way out, toward side
    at 90, v along it from 0 to 1."""

    def __init__(self, A, B, r0, r1, out, side=None):
        self.A, B = np.array(A, float), np.array(B, float); self.L = np.linalg.norm(B - self.A); self.d = (B - self.A) / self.L
        o = np.array(out, float); self.o = unit(*(o - self.d * (o @ self.d))); self.s = np.cross(self.d, self.o); self.r0, self.r1 = r0, r1
        if side is not None and self.s @ np.array(side, float) < 0:
            self.s = -self.s

    def at(self, u, v, h=0.0):
        a = np.radians(np.ravel(np.asarray(u, float))); v = np.ravel(np.broadcast_to(np.asarray(v, float), a.shape)); r = self.r0 + (self.r1 - self.r0) * v + np.ravel(np.broadcast_to(h, a.shape))
        return self.A + self.d * (v * self.L)[:, None] + (self.o * np.cos(a)[:, None] + self.s * np.sin(a)[:, None]) * r[:, None]

    def shell(self, U, lo, hi, lift, thick, flare=0.0, rows=3):
        """A plate round it: at every u of U it runs from lo to hi along it, lifted, its edges turned down a little."""
        U = np.asarray(U, float); lo, hi = np.broadcast_to(lo, U.shape), np.broadcast_to(hi, U.shape); G = []
        for t in (0.0, 0.06, 0.5, 0.94, 1.0):
            G.append(self.at(U, lo + (hi - lo) * t, lift + flare * t - (thick * 0.4 if t in (0.0, 1.0) else 0)))
        return net(np.array(G), thick, self.A + self.d * self.L * 0.5)


def arch(at, c, section, a0, a1, n=12):
    """A section of (radius, x) pairs swept about the X axis through c from a0 to a1 degrees (0 forward, 90 up)."""
    V = []; m = len(section)
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        V += [at(c[0] - math.cos(a) * r, c[1] - math.sin(a) * r, x) for r, x in section]
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n) for j in range(m)]
    return outward((np.array(V), F + [list(range(m))[::-1], [n * m + j for j in range(m)]]))


def settle(k, shares):
    """The clips turn the limbs about joints far from this body's: every mesh so far, eyes too, follows them in a share."""
    import bpy
    for ob in bpy.data.objects:
        if ob.type == "MESH" and len(ob.vertex_groups):
            ease(ob, shares)


# --- the fused frame ------------------------------------------------------------------------------------------------------
THIGH = Limb(S, [(706, 408, 44, 58, 34), (704, 440, 50, 78, 41), (702, 480, 46, 90, 41), (702, 520, 38, 96, 34)], n=2.7)
SHIN = Limb(S, [(706, 540, 34, 96, 30), (712, 572, 38, 98, 34), (714, 606, 38, 98, 34), (712, 640, 34, 98, 32)], n=2.7)


def add_frame(b):
    b.add("chest", ell(S(692, 262), np.array((132, 82, 76)) * Q, deform=boxy(2.6)), SLATE[0], "body")
    b.add("waist", tube([S(694, 300), S(692, 360), S(696, 410)], np.array([86, 68, 66]) * Q), DARK[0], "body")
    b.add("pelvis", ell(S(700, 420), np.array((82, 62, 44)) * Q, deform=boxy(2.6)), SLATE[2], "body")
    b.add("neck", tube([S(676, 250), S(668, 220), S(660, 190)], np.array([44, 34, 32]) * Q), DARK[2], "head")
    b.add("skull", ell(H(650, 164), np.array((32, 33, 45)) * Q * BIG), "#1E1D1B", "head")
    b.add("mask", ell(H(636, 170), np.array((29, 24, 30)) * Q * BIG, deform=boxy(2.5)), INK, "head")
    b.add("upperarm", tube([S(728, 240, 134), S(730, 290, 158), S(733, 336, 172)], np.array([42, 40, 34]) * Q), DARK[0], "body", mirror=True)
    b.add("thigh", THIGH.shape(22), SLATE[0], "body", mirror=True); b.add("knee", ell(S(702, 536, 96), np.array((34, 36, 30)) * Q), DARK[0], "leg{s}", mirror=True)
    b.add("shin", SHIN.shape(22), SLATE[0], "leg{s}", mirror=True)


def weigh(P, W, bi):
    n, W = len(P), W.copy(); t = W[:, bi["body"]] + W[:, bi["head"]]; h = smoothstep(S(0, 236)[2], S(0, 205)[2], P[:, 2]) * (np.abs(P[:, 0]) < 60 * Q); W[:, bi["head"]], W[:, bi["body"]] = t * h, t * (1 - h); return W


# --- the plates -------------------------------------------------------------------------------------------------------------
def solid(b, nm, P, tn, bone="body", seed=0, mirror=True, at=S, vary=0.04):
    cut(b, nm, hull([at(X, Y, x) for X, Y, x in P]), tn, bone, seed=seed, vary=vary, mirror=mirror, surface="metal")


def add_trunk(b):
    G = []                                                                               # two broad smooth plates over the breast
    for Y in (228, 231, 246, 264, 282, 298, 312, 321, 324):
        w = float(np.interp(Y, [228, 250, 270, 292, 324], [106, 126, 131, 124, 66])); e = 5 if Y in (228, 324) else 0
        G.append([S(598 + 0.0025 * x * x + ((Y - 282) / 50) ** 2 * 9 + e + (5 if j in (0, 9) else 0), Y, x) for j, x in enumerate(8 + (w - 8) * np.array([0, 0.03, 0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 0.97, 1.0]))])
    metal(b, "pec", net(np.array(G), 0.036, S(700, 275, 40)), PLATE, "body", mirror=True)
    solid(b, "breastbone", [(608, 236, -7), (608, 236, 7), (602, 262, -7), (602, 262, 7), (601, 320, -6), (601, 320, 6), (640, 236, -7), (640, 236, 7), (640, 318, -6), (640, 318, 6)], DARK, mirror=False)
    c, w = S(604, 276, 62), (0.30, -1, 0.06)
    turned(b, "lampring", c, w, [(22 * Q, -8 * Q), (22 * Q, 7 * Q), (19 * Q, 10 * Q), (15 * Q, 10 * Q)], BRONZE, "body", mirror=True); turned(b, "lamp", c, w, [(15.2 * Q, 4 * Q), (15.2 * Q, 10.5 * Q), (9 * Q, 14 * Q)], PALE, "body", mirror=True, glow=LIT, surface="skin")
    for nm, P in (("traceA", [(615, 258, 80), (621, 248, 94), (630, 242, 108)]), ("traceB", [(605, 296, 48), (606, 308, 38), (608, 318, 30)])):
        V, F = tube([S(X - 3, Y, x) for X, Y, x in P], np.full(3, 2.6 * Q), seg=8, per=3); b.add(nm, outward((V, F)), None, "body", tint=tone(V, F, BRONZE), fuse=False, mirror=True, surface="metal")
    # the ribs under it: a slate hoop, two hoses at each flank, dark plates with bronze lines down the belly
    solid(b, "rib", [(612, 318, 14), (612, 318, 70), (640, 306, 128), (626, 348, 66), (634, 338, 104), (690, 300, 134), (690, 340, 118), (650, 330, 40)], SLATE)
    for i, Y in enumerate((306, 324)):
        V, F = tube([S(640, Y - 4, 104), S(650, Y + 6, 118 - i * 8), S(684, Y + 18, 124 - i * 12), S(730, Y + 22, 100 - i * 12)], np.full(4, 6.5 * Q), seg=10, per=4); b.add(f"hose{i}", outward((V, F)), None, "body", tint=tone(V, F, BRONZE), fuse=False, mirror=True, surface="metal")
    for i, (Y, w0) in enumerate(((332, 34), (352, 31), (372, 27))):
        solid(b, f"ab{i}", [(620, Y, -w0), (620, Y, w0), (614, Y + 4, -w0 * 0.55), (614, Y + 4, w0 * 0.55), (622, Y + 17, -w0 * 0.8), (622, Y + 17, w0 * 0.8), (650, Y, -w0), (650, Y, w0), (650, Y + 16, -w0), (650, Y + 16, w0)], SLATE, seed=i, mirror=False)
        solid(b, f"abline{i}", [(612.5, Y + 2, -w0 * 0.56), (612.5, Y + 2, w0 * 0.56), (612.5, Y + 6, -w0 * 0.56), (612.5, Y + 6, w0 * 0.56), (622, Y + 1, -w0 * 0.6), (622, Y + 1, w0 * 0.6), (622, Y + 6, 0)], BRONZE, seed=i, mirror=False)
    solid(b, "buckle", [(612, 388, -34), (612, 388, 34), (606, 398, -38), (606, 398, 38), (614, 424, 46), (614, 424, -46), (640, 390, -44), (640, 390, 44), (640, 426, -48), (640, 426, 48)], BRONZE, mirror=False)
    solid(b, "loin", [(604, 406, -20), (604, 406, 20), (610, 462, -22), (610, 462, 22), (628, 488, -16), (628, 488, 16), (650, 410, -34), (650, 410, 34), (660, 484, -24), (660, 484, 24)], SLATE, mirror=False)
    solid(b, "hip", [(630, 384, 46), (640, 374, 60), (660, 372, 96), (740, 372, 98), (752, 384, 70), (742, 416, 92), (660, 416, 92), (634, 414, 60)], SLATE, seed=5)
    # the back: a broad plate at each blade, a bronze spine in blocks, a plate over the rump, tubes at the flank
    solid(b, "blade", [(766, 190, 20), (770, 200, 100), (776, 250, 122), (772, 300, 90), (772, 320, 30), (782, 214, 24), (786, 250, 60), (784, 296, 24), (740, 196, 60), (740, 310, 60)], PLATE, seed=6)
    solid(b, "nape", [(776, 176, -34), (776, 176, 34), (796, 190, -24), (796, 190, 24), (800, 216, -26), (800, 216, 26), (780, 236, -40), (780, 236, 40), (760, 184, 44), (760, 184, -44)], PLATE, mirror=False, seed=7)
    for i, (X, Y, h, w0) in enumerate(((800, 214, 21, 14), (796, 240, 21, 14), (793, 266, 20, 15), (788, 291, 18, 16), (780, 314, 16, 17), (772, 335, 15, 17), (768, 355, 14, 17), (766, 374, 14, 18))):
        solid(b, f"spine{i}", [(X - 26, Y - h / 2, -w0), (X - 26, Y - h / 2, w0), (X - 26, Y + h / 2, -w0), (X - 26, Y + h / 2, w0), (X + 6, Y - h / 2 + 3, -w0 * 0.75), (X + 6, Y - h / 2 + 3, w0 * 0.75), (X + 5, Y + h / 2 - 2, -w0 * 0.75), (X + 5, Y + h / 2 - 2, w0 * 0.75)], BRONZE, seed=i, mirror=False)
    solid(b, "rump", [(762, 384, -32), (762, 384, 32), (770, 400, -46), (770, 400, 46), (772, 440, -40), (772, 440, 40), (756, 474, -22), (756, 474, 22), (730, 390, -50), (730, 390, 50), (730, 470, -30), (730, 470, 30)], PLATE, mirror=False, seed=9)
    # a bronze collar, open at the throat and high behind the head
    A = np.linspace(-118, 118, 23); ring = lambda r, z, k=0.0: [S(672 + math.cos(math.radians(a)) * r, 234 - (z * (0.5 + 0.5 * math.cos(math.radians(a))) + k), math.sin(math.radians(a)) * r * 1.02) for a in A]
    metal(b, "collar", net([ring(66, 6), ring(74, 44, 10), ring(80, 62, 14)], 0.012, S(672, 240)), BRONZE, "body")


def add_arms(b):
    # the pauldron: a slate arch with a yellow ridge inside it, a drum under it with a great bolt
    c = (727, 214)
    cut(b, "ridge", arch(S, c, [(60, 92), (86, 92), (89, 98), (89, 108), (84, 113), (60, 113)], 206, -24, 16), SLATE, "body", seed=1, vary=0.02, mirror=True, surface="metal"); cut(b, "ridgeyellow", arch(S, c, [(80, 97), (92.5, 97), (92.5, 109), (80, 109)], 168, 22, 12), YELLOW, "body", vary=0.02, mirror=True, surface="metal")
    cut(b, "pauldron", arch(S, c, [(62, 110), (82, 110), (80, 150), (73, 168), (66, 174), (58, 172)], 205, -23, 16), SLATE, "body", seed=2, vary=0.03, mirror=True, surface="metal")
    for nm, a in (("tagf", 197), ("tagb", -15)):
        cut(b, nm, arch(S, c, [(74, 124), (84, 124), (82, 146), (74, 146)], a - 8, a + 8, 2), BRONZE, "body", vary=0.02, mirror=True, surface="metal")
    turned(b, "drum", S(727, 216, 120), (1, 0, -0.12), [(50 * Q, 0), (55 * Q, 30 * Q), (54 * Q, 52 * Q), (46 * Q, 64 * Q)], SLATE, "body", mirror=True); d = unit(1, 0, -0.12); m = S(727, 216, 120) + d * 62 * Q
    turned(b, "bolt", m, d, [(27 * Q, -4 * Q), (27 * Q, 5 * Q), (24 * Q, 8 * Q), (19 * Q, 8 * Q), (18 * Q, 5 * Q)], BRONZE, "body", mirror=True)
    f = unit(*np.cross(d, (0, 0.7, 0.7))); e = np.cross(f, d); cut(b, "boltslot", hull([m + e * i * 17 * Q + f * j * 3 * Q + d * k * Q for i in (-1, 1) for j in (-1, 1) for k in (3, 7.5)]), DARK, "body", mirror=True, surface="metal")
    # three coils of light round the upper arm
    ax = unit(0.26, 0.02, -1)
    for i in range(3):
        o = S(729, 266 + i * 22, 155 + i * 5.5); u = unit(*np.cross(ax, (0, 1.0, 0.16))); w = np.cross(ax, u); P = [o + (u * math.cos(t) + w * math.sin(t)) * (57 - i) * Q for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
        V, F = loop(P, 7.4 * Q, seg=9, per=1); n = (V - np.repeat(np.array(P), 9, 0)) / (7.4 * Q); b.add(f"coil{i}", (V, F), None, "body", tint=ramp(n[:, 2], [(-0.8, "#F2B82E"), (0.0, LAMP), (0.7, PALE)]), fuse=False, mirror=True, glow=LIT, surface="skin")
    # the elbow
    turned(b, "elbow", S(734, 338, 146), (1, 0, 0), [(30 * Q, 0), (31 * Q, 10 * Q), (31 * Q, 62 * Q), (28 * Q, 66 * Q), (20 * Q, 66 * Q), (19 * Q, 62 * Q)], BRONZE, "arm{s}", mirror=True)
    solid(b, "guard", [(764, 322, 158), (790, 316, 160), (802, 334, 166), (802, 372, 170), (786, 396, 176), (752, 380, 176), (764, 322, 194), (788, 318, 194), (800, 336, 200), (800, 372, 206), (752, 380, 208)], SLATE, "arm{s}")
    # the forearm in its hoops, then the great plates, light between the second and the third
    R = Rod(S(730, 356, 184), S(670, 566, 224), 57 * Q, 60 * Q, (0.86, -0.5, 0.0), (0, 1, 0)); arm = "arm{s}"; g = R.at
    turned(b, "fore", R.A, R.d, [(50 * Q, 0), (54 * Q, 12 * Q), (57 * Q, R.L * 0.98), (44 * Q, R.L)], DARK, arm, mirror=True)
    for i, v in enumerate((0.05, 0.45)):
        turned(b, f"hoop{i}", R.A + R.d * R.L * v, R.d, [(56 * Q, 0), (66 * Q, 1 * Q), (69 * Q, 5 * Q), (69 * Q, 25 * Q), (66 * Q, 29 * Q), (56 * Q, 30 * Q)], BRONZE, arm, mirror=True, seg=32)
    U = np.array([-104, -96, -76, -56, -36, -18, -8, 2, 20, 40, 60, 80, 96, 104], float); step = lambda a, c_, u0=-13: np.where(U < u0 - 4, a, np.where(U > u0 + 14, c_, a + (c_ - a) * np.clip((U - u0 + 4) / 18, 0, 1)))
    for nm, lo, hi, l0, l1 in (("plateA", 0.00, step(0.235, 0.295), 17, 20), ("plateB", step(0.30, 0.355), step(0.565, 0.635), 18, 22), ("plateC", step(0.665, 0.735), 1.09, 20, 27)):
        metal(b, nm, R.shell(U, lo, hi, l0 * Q, 0.022, (l1 - l0) * Q), PLATE, arm, mirror=True)
    W = np.linspace(-108, 108, 23); lo = np.interp(W, U, step(0.55, 0.62)); V, F = R.shell(W, lo, lo + 0.14, 12.5 * Q, 0.01); b.add("gap", (V, F), None, arm, tint=np.tile(srgb(LAMP), (len(V), 1)), fuse=False, mirror=True, glow=LIT, surface="skin")
    zig = [(-104, 0.62), (-84, 0.645), (-66, 0.61), (-44, 0.65), (-24, 0.62), (-4, 0.675), (18, 0.69), (36, 0.67), (56, 0.70), (78, 0.675), (100, 0.69)]; V, F = tube([g([u], [v], 14.5 * Q)[0] for u, v in zig], np.full(11, 3.0 * Q), seg=7, per=2); b.add("spark", outward((V, F)), "#FFFFF0", arm, fuse=False, mirror=True, glow=LIT, surface="skin")
    bolts(b, "platerv", [g([u], [v], h * Q)[0] for u, v, h in ((-88, 0.05, 18), (88, 0.07, 18), (-88, 0.35, 20), (88, 0.41, 20), (-88, 0.73, 22), (88, 0.80, 23), (-88, 1.02, 27), (88, 1.02, 27))], arm, r=0.0062, colour="#5A574F", mirror=True)
    # the fist: a dark palm, four fingers in a row under the last plate, curled in, and a thumb before them
    C, d, o = R.B if hasattr(R, "B") else R.A + R.d * R.L, R.d, unit(1, -0.42, 0); o = unit(*(o - d * (o @ d))); s = np.cross(d, o); s = s if s[1] > 0 else -s
    box = lambda c_, a, w, h, t: [c_ + o * i * a * Q + s * j * w * Q + d * k * h * Q for i, j, k in [(i * (t if kk > 0 else 1), j * (t if kk > 0 else 1), kk) for i in (-1, 1) for j in (-1, 1) for kk in (-1, 1)]]
    cut(b, "palm", hull(box(C + d * 10 * Q - o * 6 * Q, 44, 52, 30, 0.9)), DARK, arm, mirror=True, surface="metal")
    cut(b, "handback", hull(box(C - o * 34 * Q - s * 8 * Q + d * 2 * Q, 26, 46, 34, 0.85)), PLATE, arm, seed=3, vary=0.04, mirror=True, surface="metal")
    for i in range(4):
        q = (i - 1.5) * 30; r = C + s * q * Q + d * (4 - abs(i - 1.3) * 5) * Q
        cut(b, f"knuckle{i}", hull(box(r + o * 40 * Q + d * 34 * Q, 17, 9.5, 13, 0.9)), BRONZE, arm, seed=i, vary=0.03, mirror=True, surface="metal")
        cut(b, f"finger{i}", hull(box(r + o * 32 * Q + d * 62 * Q, 23, 11.6, 21, 0.84)), PLATE, arm, seed=i, vary=0.04, mirror=True, surface="metal")
        cut(b, f"fingertip{i}", hull(box(r - o * 6 * Q + d * 66 * Q, 24, 12, 15, 0.8)), PLATE, arm, seed=9 + i, vary=0.04, mirror=True, surface="metal")
    t0 = C - s * 58 * Q - o * 20 * Q
    cut(b, "thumbroot", hull(box(t0 - d * 10 * Q, 19, 15, 22, 0.9)), PLATE, arm, seed=20, vary=0.04, mirror=True, surface="metal"); cut(b, "thumb", hull(box(t0 + d * 30 * Q + o * 4 * Q, 17, 14, 22, 0.85)), PLATE, arm, seed=21, vary=0.04, mirror=True, surface="metal")
    cut(b, "thumbtip", hull(box(t0 + d * 62 * Q + o * 14 * Q + s * 8 * Q, 16, 13, 17, 0.75)), PLATE, arm, seed=22, vary=0.04, mirror=True, surface="metal")
    for i, z in enumerate((10, 48)):
        turned(b, f"thumbpin{i}", t0 + d * z * Q + o * 14 * Q - s * 6 * Q, unit(*(o * 0.7 - s * 0.7)), [(8 * Q, 0), (8 * Q, 9 * Q), (5 * Q, 11 * Q)], BRONZE, arm, mirror=True, seg=12)


def swell(b, big=1.12):
    """The gauntlets are the thing about it: all that hangs from the elbow is made larger about it."""
    for p in b.k.parts:
        if p["bone"] in ("armR", "armL"):
            e = S(734, 338, 178 if p["bone"] == "armR" else -178); p["V"] = e + (p["V"] - e) * big


def add_legs(b):
    leg = "leg{s}"
    solid(b, "thighplate", [(646, 436, 58), (644, 432, 104), (638, 486, 68), (640, 486, 122), (652, 520, 76), (652, 520, 122), (700, 412, 102), (752, 440, 104), (756, 490, 118), (738, 524, 130), (690, 524, 140), (694, 470, 148), (700, 424, 124), (740, 524, 74), (690, 420, 58)], SLATE, seed=1)
    solid(b, "thighvent", [(676, 448, 128), (704, 450, 130), (676, 484, 142), (704, 486, 142), (678, 450, 137), (702, 452, 138), (678, 482, 149), (702, 484, 149)], BRONZE, seed=2)
    solid(b, "kneeplate", [(646, 520, 76), (646, 518, 118), (632, 534, 80), (632, 534, 114), (630, 558, 82), (630, 558, 112), (644, 586, 80), (644, 586, 114), (664, 540, 66), (664, 540, 128), (666, 578, 70), (666, 578, 124), (668, 516, 84), (668, 514, 116)], YELLOW, leg)
    solid(b, "kneepad", [(626, 562, 86), (626, 562, 108), (638, 585, 86), (638, 585, 108), (640, 562, 84), (640, 562, 110), (650, 584, 88), (650, 584, 106)], BRONZE, leg)
    turned(b, "kneebolt", S(704, 544, 120), (1, 0, 0), [(25 * Q, 0), (25 * Q, 18 * Q), (22 * Q, 21 * Q), (17 * Q, 21 * Q), (16 * Q, 18 * Q)], BRONZE, leg, mirror=True)
    solid(b, "greave", [(658, 588, 68), (658, 588, 128), (662, 634, 66), (662, 634, 130), (690, 574, 60), (690, 574, 142), (700, 636, 60), (700, 636, 142), (654, 610, 84), (654, 610, 112)], SLATE, leg, 3)
    solid(b, "calf", [(718, 562, 66), (718, 562, 130), (760, 572, 74), (760, 572, 122), (770, 600, 76), (770, 600, 120), (752, 628, 72), (752, 628, 126), (716, 632, 62), (716, 632, 138)], SLATE, leg, 4)
    turned(b, "anklebolt", S(724, 658, 126), (1, 0, 0), [(21 * Q, 0), (21 * Q, 20 * Q), (18 * Q, 23 * Q), (13 * Q, 23 * Q), (12 * Q, 20 * Q)], BRONZE, leg, mirror=True)
    solid(b, "heel", [(716, 640, 64), (716, 640, 134), (752, 640, 72), (752, 640, 126), (776, 672, 72), (776, 672, 126), (782, 706, 66), (782, 706, 132), (712, 706, 62), (712, 706, 136)], SLATE, leg, 5)
    solid(b, "instep", [(700, 630, 62), (700, 630, 136), (664, 638, 64), (664, 638, 134), (642, 662, 58), (642, 662, 140), (640, 700, 56), (640, 700, 142), (716, 706, 60), (716, 706, 138), (716, 640, 60), (716, 640, 138)], SLATE, leg, 6)
    for i, x in enumerate((78, 121)):
        solid(b, f"toe{i}", [(650, 662, x - 13), (650, 662, x + 13), (620, 672, x - 15), (620, 672, x + 15), (602, 692, x - 18), (602, 692, x + 18), (658, 696, x - 20), (658, 696, x + 20), (604, 700, x - 19), (604, 700, x + 19)], PLATE, leg, 7 + i)
        solid(b, f"sole{i}", [(598, 696, x - 19), (598, 696, x + 19), (660, 694, x - 21), (660, 694, x + 21), (600, 706, x - 20), (600, 706, x + 20), (660, 706, x - 21), (660, 706, x + 21)], DARK, leg, 9 + i)


def add_head(b):
    h = lambda nm, P, tn, mirror=True, seed=0: solid(b, nm, P, tn, "head", seed, mirror, H)
    c, r = (650.0, 162.0), (39.0, 38.0, 48.0)
    def dome(f, t, k=1.0):
        f, t = math.radians(f), math.radians(t); return H(c[0] - r[1] * k * math.cos(f) * math.cos(t), c[1] - r[2] * k * math.cos(f) * math.sin(t), r[0] * k * math.sin(f))
    mid = H(650, 168); T = np.linspace(14, 196, 19)
    for nm, f0, f1, k, tn, m in (("ridge0", -13, 13, 1.06, PLATE, False), ("yellowband", 12, 42, 1.0, YELLOW, True), ("sideband", 41, 62, 1.045, PLATE, True), ("sidecap", 60, 89, 1.0, SLATE, True)):
        metal(b, nm, net([[dome(f, t, k) for t in T] for f in np.linspace(f0, f1, 4 if m else 5)], 0.010, mid), tn, "head", mirror=m)
    turned(b, "earbolt", H(655, 158, 34), (1, 0, 0.05), [(15 * Q, 0), (15 * Q, 9 * Q), (12 * Q, 12 * Q), (8 * Q, 12 * Q), (7 * Q, 9 * Q)], SLATE, "head", mirror=True)
    # the crest: a stiff fan in yellow and steel, as thick as a hand
    q = np.array([660.0, 152.0]); arcs = lambda r0, r1, a0, a1: [tuple(q + R * np.array([-math.cos(math.radians(a)), -math.sin(math.radians(a))])) for R, L in ((r1, np.linspace(a0, a1, 4)), (r0, np.linspace(a1, a0, 4))) for a in L]
    for i, (a0, a1, tn) in enumerate(((46, 74, YELLOW), (74.6, 100, ("#96928A", "#C2BEB4", "#625F57")), (100.6, 124, PLATE), (124.6, 142, YELLOW), (142.6, 154, SLATE))):
        cut(b, f"crest{i}", prism_(arcs(48, 90 - max(0, i - 2) * 3, a0, a1), -14, 14, H), tn, "head", seed=i, vary=0.03, surface="metal")
    cut(b, "crestbase", prism_(arcs(42, 52, 34, 160), -10, 10, H), SLATE, "head", surface="metal"); h("crestfoot", [(617, 122, -9), (617, 122, 9), (611, 138, -9), (611, 138, 9), (632, 120, -9), (632, 120, 9), (630, 140, -9), (630, 140, 9)], SLATE, False)
    # a peaked bronze brow over the slit, cheeks of steel under yellow guards, a narrow mouthpiece
    h("brow", [(606, 156, 0), (607, 141, 0), (616, 136, 8), (602, 149, 0), (640, 140, 43), (642, 146, 44), (620, 149, 29), (626, 137, 26), (640, 143, 30), (622, 154, 4)], BRONZE)
    h("cheek", [(610, 190, 8), (611, 210, 7), (617, 215, 10), (615, 184, 20), (623, 176, 32), (646, 172, 38), (646, 198, 32), (636, 214, 18), (640, 178, 12)], PLATE, seed=1)
    h("mouthpiece", [(606, 191, -6), (606, 191, 6), (607, 213, -5), (607, 213, 5), (611, 187, -8), (611, 187, 8), (624, 216, -7), (624, 216, 7), (626, 184, -8), (626, 184, 8)], PLATE, False, 2)
    h("cheekguard", [(615, 186, 25), (613, 192, 21), (611, 219, 16), (617, 224, 18), (628, 220, 28), (640, 196, 38), (650, 164, 42), (636, 160, 40), (624, 172, 36), (628, 188, 24), (626, 218, 18), (646, 180, 32)], YELLOW, seed=3)
    # three lapped plates down the back of the neck
    A = np.linspace(-112, 112, 19); lame = lambda rr, Y, k: [H(652 + math.cos(math.radians(a)) * rr * 1.04, Y + k * (1 - math.cos(math.radians(a))) * 3, math.sin(math.radians(a)) * rr) for a in A]
    for i in range(3):
        metal(b, f"lame{i}", net([lame(40 + i * 4, 160 + i * 16, 1), lame(43 + i * 4, 166 + i * 16, 1), lame(48.5 + i * 4, 181 + i * 16, 1)], 0.010, H(652, 175)), (BRONZE if i % 2 else ("#A08A2C", "#D9C665", "#66581C")), "head")


def add_eyes(b):
    """One bent slit of light: two eyes that meet over the nose."""
    O = [(-1.06, 0.42), (-1.06, -1.0), (-0.62, -0.95), (-0.3, -0.5), (0.4, -0.08), (1.0, 0.5), (0.98, 1.0), (0.2, 0.62)]
    p = H(612, 167.5, 14.8); n = np.array([0.30, -1, 0.0]); m = np.array([-1, 1, 1.0])
    look = lambda u, v: ramp(np.hypot((u + 0.55) * 0.55, (v + 0.15) * 0.75), [(0, "#FFFCD8"), (0.3, "#FFF07A"), (0.62, LAMP), (1.0, "#F2B62C")])
    eyes5(b, b.k.name, [(p, n), (p * m, n * m)], (15.2 * Q * BIG, 12.2 * Q * BIG), O, look, INK, LAMP, rim="#4A3A10", rimwide=1.12, glass=look, glow=LIT, cut=(0.16, 0.66), shut=1.0, lw=0.26)


def gauntletron(src, dst):
    k = Kit(src, coat="metal"); b = Bird(k); V = 0.0125
    add_frame(b); add_trunk(b); add_arms(b); swell(b); add_legs(b); add_head(b)
    k.weigh = weigh; b.build(voxel=V, smooth=3, band=0.012, wband=0.03); add_eyes(b); settle(k, {"head": 0.7}); k.export(dst)


if __name__ == "__main__":
    gauntletron(*args())
