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
ABS = DARK
BRONZE = ("#8A6F30", "#C2A656", "#5E4A1A")                                              # its hoops, tags and buckle
COPPER = ("#7A5A46", "#9E765E", "#482F24")                                              # its bolts, knuckles and collar: another colour in its shiny
BROW, LAME = ("#96865E", "#BCAC84", "#665E46"), ("#A3985F", "#D6CD9E", "#6B6440")    # silver in its shiny, so paler than the bronze
YELLOW = ("#D9BE34", "#F5E678", "#94811A")                                              # blue in its shiny
KNEE = ("#D2B800", "#F0DE1E", "#8C7A00")                                                # turquoise in its shiny, as the bronze
LAMP, PALE, INK = "#FFE14A", "#FFFBD0", "#151412"
LIT = (1.0, 0.82, 0.2)
S = Sheet(1.066 / (706 - 12), 722, 706)
Q = S.q
NAPE, DEEP, TALL, WIDE = np.array([655.0, 216.0]), 1.30, 1.30, 1.66
BROAD, OUTARM, OUTLEG, STOUT = 1.17, 30.0, 14.0, 1.2                                                # the trunk's breadth, how far arms and legs stand out for it, how much stouter the legs are


def H(X, Y, x=0.0):
    """The head's own places, about the nape: a helmet as broad as it is tall, as the drawing's is, and a little larger."""
    return S(NAPE[0] + (X - NAPE[0]) * DEEP, NAPE[1] + (Y - NAPE[1]) * TALL, x * WIDE)


def B(X, Y, x=0.0):
    """The trunk's places, broadened to the drawing's barrel of a chest."""
    return S(X, Y, x * BROAD)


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
    e, out = np.array((WIDE, DEEP, TALL)) * Q, lambda V, F, d: (V + np.array([d * Q, 0, 0]), F)
    leg = lambda V, F: ((V - (96 * Q, 0, 0)) * (STOUT, 1, 1) + ((96 + OUTLEG) * Q, 0, 0), F)
    b.add("chest", ell(S(702, 262), np.array((150, 74, 76)) * Q, deform=boxy(2.6)), SLATE[0], "body")
    V, F = tube([S(694, 300), S(692, 360), S(696, 410)], np.array([78, 66, 64]) * Q); b.add("waist", (V * (1.36, 1, 1), F), DARK[0], "body")
    b.add("pelvis", ell(S(700, 420), np.array((96, 62, 44)) * Q, deform=boxy(2.6)), SLATE[2], "body")
    b.add("neck", tube([S(676, 250), S(668, 220), S(660, 190)], np.array([58, 48, 42]) * Q), DARK[2], "head")
    b.add("skull", ell(H(650, 164), np.array((34, 34, 45)) * e), "#1E1D1B", "head")
    b.add("mask", ell(H(636, 170), np.array((29, 24, 30)) * e, deform=boxy(2.5)), INK, "head")
    b.add("upperarm", out(*tube([S(728, 240, 134), S(730, 290, 158), S(733, 336, 172)], np.array([42, 40, 34]) * Q), OUTARM), DARK[0], "body", mirror=True)
    b.add("thigh", leg(*THIGH.shape(22)), SLATE[0], "body", mirror=True); b.add("knee", leg(*ell(S(702, 536, 96), np.array((34, 36, 30)) * Q)), DARK[0], "leg{s}", mirror=True)
    b.add("shin", leg(*SHIN.shape(22)), SLATE[0], "leg{s}", mirror=True)


def weigh(P, W, bi):
    n, W = len(P), W.copy(); t = W[:, bi["body"]] + W[:, bi["head"]]; h = smoothstep(S(0, 236)[2], S(0, 205)[2], P[:, 2]) * (np.abs(P[:, 0]) < 84 * Q); W[:, bi["head"]], W[:, bi["body"]] = t * h, t * (1 - h); return W


# --- the plates -------------------------------------------------------------------------------------------------------------
def solid(b, nm, P, tn, bone="body", seed=0, mirror=True, at=S, vary=0.04):
    cut(b, nm, hull([at(X, Y, x) for X, Y, x in P]), tn, bone, seed=seed, vary=vary, mirror=mirror, surface="metal")


def add_trunk(b):
    G = []                                                                               # two broad smooth plates over the breast
    for Y in (228, 231, 246, 264, 282, 298, 312, 321, 324):
        w = float(np.interp(Y, [228, 250, 270, 292, 324], [106, 126, 131, 124, 66])); e = 5 if Y in (228, 324) else 0
        G.append([B(598 + 0.0025 * x * x + ((Y - 282) / 50) ** 2 * 9 + e + (5 if j in (0, 9) else 0), Y, x) for j, x in enumerate(8 + (w - 8) * np.array([0, 0.03, 0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 0.97, 1.0]))])
    metal(b, "pec", net(np.array(G), 0.036, B(700, 275, 40)), PLATE, "body", mirror=True)
    solid(b, "breastbone", [(608, 236, -7), (608, 236, 7), (602, 262, -7), (602, 262, 7), (601, 320, -6), (601, 320, 6), (640, 236, -7), (640, 236, 7), (640, 318, -6), (640, 318, 6)], DARK, mirror=False, at=B)
    c, w = B(604, 276, 62), (0.30, -1, 0.06)
    turned(b, "lampring", c, w, [(22 * Q, -8 * Q), (22 * Q, 7 * Q), (19 * Q, 10 * Q), (15 * Q, 10 * Q)], BRONZE, "body", mirror=True); turned(b, "lamp", c, w, [(15.2 * Q, 4 * Q), (15.2 * Q, 10.5 * Q), (9 * Q, 14 * Q)], PALE, "body", mirror=True, glow=LIT, surface="skin")
    for nm, P in (("traceA", [(615, 258, 80), (621, 248, 94), (630, 242, 108)]), ("traceB", [(605, 296, 48), (606, 308, 38), (608, 318, 30)])):
        V, F = tube([B(X - 3, Y, x) for X, Y, x in P], np.full(3, 2.6 * Q), seg=8, per=3); b.add(nm, outward((V, F)), None, "body", tint=tone(V, F, BRONZE), fuse=False, mirror=True, surface="metal")
    # the ribs under it: a slate hoop, two hoses at each flank, dark plates with bronze lines down the belly
    solid(b, "rib", [(612, 318, 14), (612, 318, 70), (640, 306, 128), (626, 348, 66), (634, 338, 104), (690, 300, 134), (690, 340, 118), (650, 330, 40)], SLATE, at=B)
    for i, Y in enumerate((306, 324)):
        V, F = tube([B(640, Y - 4, 104), B(650, Y + 6, 118 - i * 8), B(684, Y + 18, 124 - i * 12), B(730, Y + 22, 100 - i * 12)], np.full(4, 6.5 * Q), seg=10, per=4); b.add(f"hose{i}", outward((V, F)), None, "body", tint=tone(V, F, BRONZE), fuse=False, mirror=True, surface="metal")
    for i, (Y, w0) in enumerate(((332, 50), (352, 47), (372, 42))):
        solid(b, f"ab{i}", [(620, Y, -w0), (620, Y, w0), (614, Y + 4, -w0 * 0.55), (614, Y + 4, w0 * 0.55), (622, Y + 17, -w0 * 0.8), (622, Y + 17, w0 * 0.8), (650, Y, -w0), (650, Y, w0), (650, Y + 16, -w0), (650, Y + 16, w0)], ABS, seed=i, mirror=False, at=B)
        solid(b, f"abline{i}", [(612.5, Y + 2, -w0 * 0.56), (612.5, Y + 2, w0 * 0.56), (612.5, Y + 6, -w0 * 0.56), (612.5, Y + 6, w0 * 0.56), (622, Y + 1, -w0 * 0.6), (622, Y + 1, w0 * 0.6), (622, Y + 6, 0)], BRONZE, seed=i, mirror=False, at=B)
    solid(b, "buckle", [(612, 388, -34), (612, 388, 34), (606, 398, -38), (606, 398, 38), (614, 424, 46), (614, 424, -46), (640, 390, -44), (640, 390, 44), (640, 426, -48), (640, 426, 48)], BRONZE, mirror=False, at=B)
    solid(b, "loin", [(604, 406, -20), (604, 406, 20), (610, 462, -22), (610, 462, 22), (628, 488, -16), (628, 488, 16), (650, 410, -34), (650, 410, 34), (660, 484, -24), (660, 484, 24)], SLATE, mirror=False, at=B)
    solid(b, "hip", [(630, 384, 46), (640, 374, 60), (660, 372, 96), (740, 372, 98), (752, 384, 70), (742, 416, 92), (660, 416, 92), (634, 414, 60)], SLATE, seed=5, at=B)
    # the back: a broad plate at each blade, a bronze spine in blocks, a plate over the rump, tubes at the flank
    solid(b, "blade", [(766, 190, 20), (770, 200, 100), (776, 250, 122), (772, 300, 90), (772, 320, 30), (782, 214, 24), (786, 250, 60), (784, 296, 24), (740, 196, 60), (740, 310, 60)], PLATE, seed=6, at=B)
    solid(b, "nape", [(776, 176, -34), (776, 176, 34), (796, 190, -24), (796, 190, 24), (800, 216, -26), (800, 216, 26), (780, 236, -40), (780, 236, 40), (760, 184, 44), (760, 184, -44)], PLATE, mirror=False, seed=7, at=B)
    for i, (X, Y, h, w0) in enumerate(((800, 214, 21, 14), (796, 240, 21, 14), (793, 266, 20, 15), (788, 291, 18, 16), (780, 314, 16, 17), (772, 335, 15, 17), (768, 355, 14, 17), (766, 374, 14, 18))):
        solid(b, f"spine{i}", [(X - 26, Y - h / 2, -w0), (X - 26, Y - h / 2, w0), (X - 26, Y + h / 2, -w0), (X - 26, Y + h / 2, w0), (X + 6, Y - h / 2 + 3, -w0 * 0.75), (X + 6, Y - h / 2 + 3, w0 * 0.75), (X + 5, Y + h / 2 - 2, -w0 * 0.75), (X + 5, Y + h / 2 - 2, w0 * 0.75)], BRONZE, seed=i, mirror=False, at=B)
    solid(b, "rump", [(762, 384, -32), (762, 384, 32), (770, 400, -46), (770, 400, 46), (772, 440, -40), (772, 440, 40), (756, 474, -22), (756, 474, 22), (730, 390, -50), (730, 390, 50), (730, 470, -30), (730, 470, 30)], PLATE, mirror=False, seed=9, at=B)
    # a bronze collar, open at the throat and high behind the head
    A = np.linspace(-118, 118, 23); ring = lambda r, z, k=0.0: [B(672 + math.cos(math.radians(a)) * r, 234 - (z * (0.5 + 0.5 * math.cos(math.radians(a))) + k), math.sin(math.radians(a)) * r * 1.02) for a in A]
    metal(b, "collar", net([ring(66, 6), ring(74, 44, 10), ring(80, 62, 14)], 0.012, B(672, 240)), COPPER, "body")


def add_arms(b):
    # the pauldron: a slate arch with a yellow ridge inside it, a drum under it with a great bolt
    c = (727, 214)
    cut(b, "ridge", arch(S, c, [(60, 92), (86, 92), (89, 98), (89, 108), (84, 113), (60, 113)], 206, -24, 16), SLATE, "body", seed=1, vary=0.02, mirror=True, surface="metal"); cut(b, "ridgeyellow", arch(S, c, [(80, 97), (92.5, 97), (92.5, 109), (80, 109)], 168, 22, 12), YELLOW, "body", vary=0.02, mirror=True, surface="metal")
    cut(b, "pauldron", arch(S, c, [(62, 110), (82, 110), (80, 150), (73, 168), (66, 174), (58, 172)], 205, -23, 16), SLATE, "body", seed=2, vary=0.03, mirror=True, surface="metal")
    for nm, a in (("tagf", 197), ("tagb", -15)):
        cut(b, nm, arch(S, c, [(74, 124), (84, 124), (82, 146), (74, 146)], a - 8, a + 8, 2), BRONZE, "body", vary=0.02, mirror=True, surface="metal")
    turned(b, "drum", S(727, 216, 120), (1, 0, -0.12), [(50 * Q, 0), (55 * Q, 30 * Q), (54 * Q, 52 * Q), (46 * Q, 64 * Q)], SLATE, "body", mirror=True); d = unit(1, 0, -0.12); m = S(727, 216, 120) + d * 62 * Q
    turned(b, "bolt", m, d, [(27 * Q, -4 * Q), (27 * Q, 5 * Q), (24 * Q, 8 * Q), (19 * Q, 8 * Q), (18 * Q, 5 * Q)], COPPER, "body", mirror=True)
    f = unit(*np.cross(d, (0, 0.7, 0.7))); e = np.cross(f, d); cut(b, "boltslot", hull([m + e * i * 17 * Q + f * j * 3 * Q + d * k * Q for i in (-1, 1) for j in (-1, 1) for k in (3, 7.5)]), DARK, "body", mirror=True, surface="metal")
    # three coils of light round the upper arm
    ax = unit(0.26, 0.02, -1)
    for i in range(3):
        o = S(729, 266 + i * 22, 155 + i * 5.5); u = unit(*np.cross(ax, (0, 1.0, 0.16))); w = np.cross(ax, u); P = [o + (u * math.cos(t) + w * math.sin(t)) * (57 - i) * Q for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
        V, F = loop(P, 7.4 * Q, seg=9, per=1); n = (V - np.repeat(np.array(P), 9, 0)) / (7.4 * Q); b.add(f"coil{i}", (V, F), None, "body", tint=ramp(n[:, 2], [(-0.8, "#F2B82E"), (0.0, LAMP), (0.7, PALE)]), fuse=False, mirror=True, glow=LIT, surface="skin")
    # the elbow
    turned(b, "elbow", S(734, 338, 146), (1, 0, 0), [(30 * Q, 0), (31 * Q, 10 * Q), (31 * Q, 62 * Q), (28 * Q, 66 * Q), (20 * Q, 66 * Q), (19 * Q, 62 * Q)], COPPER, "arm{s}", mirror=True)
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
    add_fist(b, R, arm)


def digit(b, name, pts, wide, deep, s, tones, bone, seed=0):
    """A finger of steel: a block to each stretch between its joints, narrower at both ends, so that the joints show as gaps."""
    pts = np.array(pts, float)
    for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
        d = unit(*(q - p)); n = np.cross(d, s); g = 2.2 * Q; w, h = wide[i], deep[i]
        A = [p + d * g + s * u * w * 0.86 + n * v * h * 0.86 for u in (-1, 1) for v in (-1, 1)] + [q - d * g + s * u * w * 0.8 + n * v * h * 0.8 for u in (-1, 1) for v in (-1, 1)]
        M = [p + (q - p) * f + s * u * w + n * v * h for f in (0.26, 0.72) for u in (-1, 1) for v in (-1, 1)]
        cut(b, f"{name}{i}", hull(A + M), tones, bone, seed=seed + i, vary=0.03, mirror=True, surface="metal")


def add_fist(b, R, arm):
    """The hand: a steel palm, and below the last plate four fingers that stand apart, each hooked in from a copper knuckle,
    and a thumb that hangs over against them on the inner side, so that daylight shows between them from in front."""
    d, C = R.d, R.A + R.d * R.L; o = unit(1, -0.42, 0); o = unit(*(o - d * (o @ d))); s = np.cross(d, o); s = s if s[1] > 0 else -s
    at = lambda u, v, w: C + (o * u + s * v + d * w) * Q
    box = lambda c, a, w, h, t: [at(c[0] + i * a, c[1] + j * w, c[2] + k * h) for i, j, k in [(i * (t if kk > 0 else 1), j * (t if kk > 0 else 1), kk) for i in (-1, 1) for j in (-1, 1) for kk in (-1, 1)]]
    cut(b, "palm", hull(box((2, 0, 20), 38, 54, 38, 0.86)), DARK, arm, mirror=True, surface="metal")
    cut(b, "heel", hull(box((-34, 2, -14), 25, 52, 34, 0.94)), PLATE, arm, seed=3, vary=0.04, mirror=True, surface="metal")
    cut(b, "handback", hull(box((-20, 4, 30), 26, 50, 18, 0.86)), PLATE, arm, seed=4, vary=0.04, mirror=True, surface="metal")
    for i in range(4):
        v = (i - 1.5) * 32.5; k = (0.97, 1.02, 1.0, 0.93)[i]
        turned(b, f"knuckle{i}", at(40, v - 9, 30), s, [(12 * Q, 0), (14 * Q, 3 * Q), (14 * Q, 15 * Q), (12 * Q, 18 * Q)], COPPER, arm, mirror=True, seg=12)
        digit(b, f"finger{i}", [at(40, v, 32), at(43, v, 32 + 46 * k), at(-4, v, 32 + 56 * k)], [13.6 * Q, 13.2 * Q], [17.5 * Q, 14 * Q], s, PLATE, arm, seed=4 * i)
    t = at
    turned(b, "thumbpin", t(-48, -62, -4), s, [(12 * Q, 0), (15 * Q, 3 * Q), (15 * Q, 20 * Q), (12 * Q, 23 * Q)], COPPER, arm, mirror=True, seg=12)
    digit(b, "thumb", [t(-46, -48, 0), t(-46, -52, 42), t(-26, -52, 74)], [16 * Q, 14.5 * Q], [18 * Q, 14.5 * Q], s, PLATE, arm, seed=20)


def swell(b, big=1.12):
    """The gauntlets are the thing about it: all that hangs from the elbow is made larger about it."""
    for p in b.k.parts:
        if p["bone"] in ("armR", "armL"):
            e = S(734, 338, (178 + OUTARM) * (1 if p["bone"] == "armR" else -1)); p["V"] = e + (p["V"] - e) * big


def stand_out(b, first, far, stout=1.0):
    """Every part added since the first is moved out to its side, and made so much broader about the leg's own middle."""
    for p in b.k.parts[first:]:
        s = 1 if p["V"][:, 0].mean() > 0 else -1; c = np.array([s * 96 * Q, 0, 0]); p["V"] = c + (p["V"] - c) * (stout, 1, 1) + (s * far * Q, 0, 0)


def add_legs(b):
    leg = "leg{s}"
    solid(b, "thighplate", [(646, 436, 58), (644, 432, 104), (638, 486, 68), (640, 486, 122), (652, 520, 76), (652, 520, 122), (700, 412, 102), (752, 440, 104), (756, 490, 118), (738, 524, 130), (690, 524, 140), (694, 470, 148), (700, 424, 124), (740, 524, 74), (690, 420, 58)], SLATE, seed=1)
    solid(b, "thighvent", [(676, 448, 128), (704, 450, 130), (676, 484, 142), (704, 486, 142), (678, 450, 137), (702, 452, 138), (678, 482, 149), (702, 484, 149)], BRONZE, seed=2)
    solid(b, "kneeplate", [(646, 520, 76), (646, 518, 118), (632, 534, 80), (632, 534, 114), (630, 558, 82), (630, 558, 112), (644, 586, 80), (644, 586, 114), (664, 540, 66), (664, 540, 128), (666, 578, 70), (666, 578, 124), (668, 516, 84), (668, 514, 116)], KNEE, leg)
    solid(b, "kneepad", [(626, 562, 86), (626, 562, 108), (638, 585, 86), (638, 585, 108), (640, 562, 84), (640, 562, 110), (650, 584, 88), (650, 584, 106)], BRONZE, leg)
    turned(b, "kneebolt", S(704, 544, 120), (1, 0, 0), [(25 * Q, 0), (25 * Q, 18 * Q), (22 * Q, 21 * Q), (17 * Q, 21 * Q), (16 * Q, 18 * Q)], COPPER, leg, mirror=True)
    solid(b, "greave", [(658, 588, 68), (658, 588, 128), (662, 634, 66), (662, 634, 130), (690, 574, 60), (690, 574, 142), (700, 636, 60), (700, 636, 142), (654, 610, 84), (654, 610, 112)], SLATE, leg, 3)
    solid(b, "calf", [(718, 562, 66), (718, 562, 130), (760, 572, 74), (760, 572, 122), (770, 600, 76), (770, 600, 120), (752, 628, 72), (752, 628, 126), (716, 632, 62), (716, 632, 138)], SLATE, leg, 4)
    turned(b, "anklebolt", S(724, 658, 126), (1, 0, 0), [(21 * Q, 0), (21 * Q, 20 * Q), (18 * Q, 23 * Q), (13 * Q, 23 * Q), (12 * Q, 20 * Q)], COPPER, leg, mirror=True)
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
    turned(b, "earbolt", H(655, 160, 36), (1, 0, 0.05), [(19 * Q, 0), (19 * Q, 9 * Q), (15 * Q, 12 * Q), (10 * Q, 12 * Q), (9 * Q, 9 * Q)], SLATE, "head", mirror=True)
    # the crest: a stiff fan in yellow and steel, low and close on the crown
    q = np.array([658.0, 158.0]); arcs = lambda r0, r1, a0, a1: [tuple(q + R * np.array([-math.cos(math.radians(a)), -math.sin(math.radians(a))])) for R, L in ((r1, np.linspace(a0, a1, 4)), (r0, np.linspace(a1, a0, 4))) for a in L]
    for i, (a0, a1, tn) in enumerate(((36, 68, YELLOW), (68.6, 92, ("#96928A", "#C2BEB4", "#625F57")), (92.6, 116, PLATE), (116.6, 136, YELLOW), (136.6, 150, SLATE))):
        cut(b, f"crest{i}", prism_(arcs(47, 86 - max(0, i - 2) * 3, a0, a1), -9, 9, H), tn, "head", seed=i, vary=0.03, surface="metal")
    cut(b, "crestbase", prism_(arcs(42, 54, 30, 158), -6.5, 6.5, H), SLATE, "head", surface="metal"); h("crestfoot", [(616, 126, -7), (616, 126, 7), (609, 142, -7), (609, 142, 7), (632, 124, -7), (632, 124, 7), (630, 142, -7), (630, 142, 7)], SLATE, False)
    # a peaked brow over the slit with a raised block at its middle, cheeks of steel under yellow guards, a narrow mouthpiece
    h("brow", [(605, 158, 0), (606, 141, 0), (616, 135, 8), (601, 150, 0), (640, 139, 43), (642, 149, 45), (619, 153, 30), (626, 136, 26), (640, 143, 30), (620, 156, 5)], BROW)
    h("browblock", [(599, 157, 0), (600, 141, -5.5), (600, 141, 5.5), (603, 131, -4), (603, 131, 4), (612, 131, -4.5), (612, 131, 4.5), (612, 154, -6), (612, 154, 6), (600, 150, -5), (600, 150, 5)], ("#B7A472", "#E0D2A4", "#7A6E4E"), False)
    h("cheek", [(610, 191, 8), (611, 210, 7), (617, 215, 10), (615, 186, 20), (622, 178, 31), (646, 172, 38), (646, 198, 33), (634, 215, 20), (640, 178, 14)], PLATE, seed=1)
    h("mouthpiece", [(605, 190, -6), (605, 190, 6), (606, 214, -5), (606, 214, 5), (611, 186, -8), (611, 186, 8), (624, 218, -7), (624, 218, 7), (626, 184, -8), (626, 184, 8)], ("#8A867C", "#BDB9AE", "#5A574E"), False, 2)
    h("cheekguard", [(611, 194, 21), (609, 220, 17), (615, 227, 19), (624, 226, 26), (630, 202, 36), (612, 186, 28), (620, 192, 24), (622, 222, 20)], YELLOW, seed=3)
    h("templeguard", [(612, 180, 33), (611, 194, 24), (617, 160, 41), (630, 158, 45), (640, 160, 46), (638, 180, 43), (630, 204, 37), (618, 200, 28), (630, 164, 38), (626, 192, 30)], YELLOW, seed=5)
    # three lapped plates round the back of the neck, flared
    A = np.linspace(-118, 118, 21); lame = lambda rr, Y, k: [H(654 + math.cos(math.radians(a)) * rr * 1.04, Y + k * (1 - math.cos(math.radians(a))) * 3, math.sin(math.radians(a)) * rr) for a in A]
    for i in range(3):
        metal(b, f"lame{i}", net([lame(43 + i * 4, 162 + i * 17, 1), lame(46 + i * 4, 168 + i * 17, 1), lame(52.5 + i * 4, 185 + i * 17, 1)], 0.011, H(652, 175)), LAME, "head")


def add_eyes(b):
    """One bent slit of light under the brow, a tooth of it over the nose: two eyes that meet there."""
    O = [(-1.05, 0.30), (-1.05, -1.0), (-0.70, -0.86), (-0.46, -0.24), (0.45, 0.0), (1.0, 0.24), (0.98, 0.80), (0.2, 0.60)]
    p = H(612, 168.5, 15.0); n = np.array([0.30, -1, 0.0]); m = np.array([-1, 1, 1.0])
    look = lambda u, v: ramp(np.hypot((u + 0.55) * 0.55, (v + 0.15) * 0.75), [(0, "#FFFCD8"), (0.3, "#FFF07A"), (0.62, LAMP), (1.0, "#F2B62C")])
    eyes5(b, b.k.name, [(p, n), (p * m, n * m)], (15.4 * Q * WIDE, 11.6 * Q * TALL), O, look, INK, LAMP, rim="#4A3A10", rimwide=1.12, glass=look, glow=LIT, cut=(0.16, 0.66), shut=1.0, lw=0.26)


def gauntletron(src, dst):
    k = Kit(src, coat="metal"); b = Bird(k); V = 0.0125
    add_frame(b); add_trunk(b); i = len(k.parts); add_arms(b); stand_out(b, i, OUTARM); swell(b); i = len(k.parts); add_legs(b); stand_out(b, i, OUTLEG, STOUT); add_head(b)
    k.weigh = weigh; b.build(voxel=V, smooth=3, band=0.012, wband=0.03); add_eyes(b); settle(k, {"head": 0.7}); k.export(dst)


if __name__ == "__main__":
    gauntletron(*args())
