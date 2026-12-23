# Enamorata (No. 2905 of our own, grown from Enamorus) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/enamorata.py -- <the export's Enamorata.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2905-Enamorata.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Enamorus grown out of the genie into a pink dragon of a queen, long of neck, with
# sly eyes, feathered ears and forearms, two wings and tall horns wound like silk, a collar of cloud about her shoulders
# and a long plum-spotted tail that arches out of the seat behind her inside a ring of drifting hearts; and her new
# feature, the cloud she rode grown into a chariot: a curled hull with a rolled rim and a great scrolled heart for a prow.
# The tail and its ring stand in a plane turned out to +X, broad to both cameras.
# For others: Along (places round a tube along a curve), valentine (the prow's scrolled heart), heart (a bevelled one).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, srgb, unit, spline, smoothstep, inside, outward, sibling, args

cb = sibling("cobaltarch")
Bird, ramp, cutout, lick, so, Sheet = cb.Bird, cb.ramp, cb.cutout, cb.lick, cb.so, cb.Sheet
ex = sibling("excavabbit"); eyes_of, lit = ex.eyes_of, ex.lit
vane = sibling("glacirune").vane
ease = sibling("aurelias").ease
en = sibling("enamorus")
el = sibling("elderdrake"); Cloud, curls = el.Cloud, el.curls

PINK, PALE, DEEP = "#EC8FB3", "#EBBFD1", "#CF6A97"
el.CLOUD, el.CLOUD_LT, el.CLOUD_DK, el.FOLD = "#DDBFD0", "#E8D2DF", "#BF8CA9", "#B57A9B"
RIM, PANEL, CURL = ("#B9789A", "#DDA4C0", "#F0C6D8"), ("#A85B84", "#C97BA1", "#DA98B7"), "#CB9AB6"
PLUM, ROSE, BLUSH, INK = "#6E1346", "#C43F7A", "#EC88B2", "#3A1230"
HORN, HORNL = "#8A1B57", "#C6447F"
Q = 0.00172
S = Sheet(645, 707, Q, -1)
HC, BIG = np.array([652.0, 214.0]), 1.5
hd = lambda X, Y, x=0.0: S(HC[0] - 4 + (X - HC[0]) * BIG, HC[1] + 2 + (Y - HC[1]) * BIG, x * BIG)
TURN = math.radians(38)
SIDE = np.array([math.cos(TURN), -math.sin(TURN), 0])                         # square to the plane of tail and ring


def swung(X, Y, x=0.0, X0=700.0):
    d = X - X0; return S(X0 + d * math.cos(TURN) - x * math.sin(TURN), Y, d * math.sin(TURN) + x * math.cos(TURN))


class Along:
    """A round tube along a curve in one plane; at(a, t, out) is a place on it, a in degrees round from its outer side (to the
    plane's own side at 90), t from 0 to 1 along it."""

    def __init__(self, P, r, n):
        self.L = spline(P, n=160); self.r = np.interp(np.linspace(0, 1, 160), np.linspace(0, 1, len(r)), r); T = np.gradient(self.L, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True); self.n = unit(*n); self.O = np.cross(self.n, self.T); self.g = np.linspace(0, 1, 160)

    def at(self, u, v, l):
        P = []
        for a, t, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u)))):
            f = lambda M: np.array([np.interp(t, self.g, M[:, i]) for i in range(3)]); a = math.radians(a); d = unit(*(f(self.O) * math.cos(a) + self.n * math.sin(a))); P.append(f(self.L) + d * (np.interp(t, self.g, self.r) + h))
        return np.array(P)


SPINE = [(692, 478), (668, 446), (646, 404), (634, 362), (632, 326), (641, 296), (655, 266), (660, 238), (650, 212)]
SPINER = [34, 34, 33, 34, 32, 24, 19, 18, 20]
TAILP = [(690, 470), (722, 446), (752, 402), (782, 360), (822, 337), (866, 335), (902, 360), (916, 404), (900, 446), (862, 480), (822, 514), (796, 552), (786, 592), (800, 624), (824, 624), (836, 606)]
TAILR = [24, 23.5, 22.5, 21.5, 21, 21, 20, 19, 18, 16.5, 14.5, 12, 10, 9, 8.5, 7.5]
TAIL = Along([swung(*p) for p in TAILP], np.array(TAILR) * Q, SIDE)


# --- the queen ----------------------------------------------------------------------------------------------------------
def add_body(b):
    P = np.array([S(*p) for p in SPINE]); b.add("spine", tube(P, np.array(SPINER) * Q, seg=24), PINK, "body")
    b.add("tail", tube(TAIL.L[np.linspace(0, 159, 28).astype(int)], TAIL.r[np.linspace(0, 159, 28).astype(int)], seg=20, per=3), PINK, "tail")
    z, y, r = P[::-1, 2], P[::-1, 1], np.array(SPINER[::-1]) * Q; i = np.argsort(z); z, y, r = z[i], y[i], r[i]
    b.paint(lambda V: inside((V[:, 1] - np.interp(V[:, 2], z, y)) / np.interp(V[:, 2], z, r) + 0.42, 0.10), PALE, on=["spine"])
    # one hand on the rim before her, the other held out, palm up
    A = lambda *p: [S(*q) for q in p]
    b.add("upperR", tube(A((646, 338, 28), (656, 364, 52), (652, 388, 64)), np.array([15, 14, 12.5]) * Q), PINK, "armR"); b.add("foreR", tube(A((652, 388, 64), (632, 404, 66), (610, 416, 58)), np.array([12.5, 12, 9.5]) * Q), PINK, "armR")
    b.add("upperL", tube(A((646, 338, -28), (640, 366, -58), (628, 386, -80)), np.array([15, 14, 12.5]) * Q), PINK, "armL"); b.add("foreL", tube(A((628, 386, -80), (606, 362, -96), (592, 334, -104)), np.array([12.5, 12, 9.0]) * Q), PINK, "armL")
    b.add("palmR", ell(S(604, 419, 56), np.array((11, 14, 9)) * Q), PINK, "armR"); b.add("palmL", ell(S(586, 325, -106), np.array((13, 14, 7.5)) * Q), PINK, "armL")
    for i, (dx, a) in enumerate(((-8, 0), (0, 1), (8, 0))):
        b.add(f"fingerR{i}", tube(A((598, 420, 56 + dx), (588, 426, 55 + dx * 1.1), (588, 438, 54 + dx)), np.array([5.6, 5.6, 4.6]) * Q, seg=10, per=4), PINK, "armR")
    for i, (X, Y, x) in enumerate(((560, 318, -96), (556, 324, -110), (566, 326, -126), (580, 306, -84))):
        m = S(586, 324, -106) * 0.45 + S(X, Y, x) * 0.55 + (0, 0, 0.003); b.add(f"fingerL{i}", tube([S(586, 324, -106), m, S(X, Y, x)], np.array([6.2, 6.0, 4.4]) * Q, seg=10, per=4), PINK, "armL")


def add_head(b):
    h = lambda n, X, Y, x, r, c=PINK, rot=(0, 0, 0), m=False: b.add(n, ell(hd(X, Y, x), np.array(r) * Q * BIG, rot=rot), c, "head", mirror=m)
    h("skull", 632, 210, 0, (21, 22.5, 18)); h("cheek", 624, 216, 9, (10.5, 14, 10), m=True)
    b.add("muzzle", tube([hd(622, 216), hd(610, 223.5), hd(603, 230.5), hd(600.5, 237)], np.array([14, 10, 7.4, 4.2]) * Q * BIG, seg=16), PINK, "head")
    b.add("jaw", tube([hd(626, 224), hd(613, 230), hd(607, 232.5)], np.array([8.5, 6, 4.2]) * Q * BIG, seg=12), PALE, "head")


def add_details(b, H):
    side = lambda X, Y: np.array(H.ray_cast(tuple(hd(X, Y, 40)), (-1, 0, 0))[0])
    for s in (1, -1):
        b.add(f"smile{s}", outward(tube([side(X, Y) * (s, 1, 1) for X, Y in ((606, 231), (611, 231.5), (616, 230.5), (620, 227.5))], np.array([1.0, 1.9, 1.9, 0.8]) * Q, seg=6, per=3)), "#8A3560", "head", fuse=False, surface="skin")
        for i, (P, r, c) in enumerate((([(643, 208, 14), (654, 200, 25), (668, 190, 32), (680, 176, 35)], [7.5, 8.5, 6, 0.6], PINK), ([(647, 210, 17), (658, 206, 27), (672, 198, 33)], [6, 6.5, 0.6], "#E07CA6"), ([(646, 213, 16), (656, 212, 26), (666, 207, 31)], [5, 5.5, 0.6], "#D9709C"))):
            V, F = lick([hd(X, Y, x * s) for X, Y, x in P], np.array(r) * Q * BIG, (0.5 * s, -0.8, 0.3), 0.42); b.add(f"ear{s}{i}", (V, F), c, "head", fuse=False, surface="fur")
    # the horns, wound with a paler band: up off the crown, back in a wave, and curled forward at the tip
    P = [(642, 194, 11), (640, 172, 15), (650, 148, 22), (676, 131, 32), (708, 135, 44), (738, 150, 58), (768, 146, 70), (787, 124, 74), (782, 102, 68), (766, 94, 62)]
    for s in (1, -1):
        L = [S(X - 16 if i < 1 else X - 14 + i * 1.2, Y - 4, x * s) for i, (X, Y, x) in enumerate(P)]; V, F = tube(L, np.array([14.5, 14, 13.2, 12.6, 12, 11, 9.4, 7.2, 4.6, 0.8]) * Q, seg=16, per=7); C = spline(L, n=200)
        j = ((V[:, None] - C[None]) ** 2).sum(2).argmin(1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); d = V - C[j]; u = np.cross(T[j], (s * 1.0, 0, 0)); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(T[j], u); a = np.arctan2((d * w).sum(1), (d * u).sum(1)) * s
        k = np.cos(a - j / 200 * 13.0); g = smoothstep(0.05, 0.6, k)[:, None]; t = (j / 199.0)[:, None]; base = srgb(HORN) * (1 - t * 0.55) + srgb(HORNL) * t * 0.55; b.add(f"horn{s}", outward((V, F)), None, "head", tint=base * (1 - g) + (srgb(HORNL) * (1 - t * 0.3) + srgb("#E070A0") * t * 0.3) * g, fuse=False, surface="shell")


def add_feathers(b):
    # the wings: an arm and two rows of feathers in an upright plane half out and half back
    dh = unit(math.sin(math.radians(60)), math.cos(math.radians(60)), 0); n = np.cross(dh, (0, 0, 1.0))
    W = lambda X, Y, e=0.0: S(668, 356 - (352 - Y) * 0.74, 16) + dh * (X - 668) * 1.06 * Q + n * e
    ST = [(0, "#D9789F"), (0.45, "#EC95B7"), (1, "#F3B9CF")]
    def quill(name, r, t, w, e, stops, bow=0.06):
        r, t = np.array(r, float), np.array(t, float); d = t - r; m = np.array([-d[1], d[0]]) * bow; L = [W(*(r + d * f + m * math.sin(math.pi * f)), e) for f in np.linspace(0, 1, 9)]; g = np.interp(np.linspace(0, 1, 9), [0, 0.15, 0.6, 0.85, 1], [0.5, 0.85, 1.0, 0.72, 0.08]) * w / 2 * Q
        (V, F), a, u, k = vane(L, g, g, n, 0.013); b.add(name, (V, F), None, "body", tint=ramp(a, stops) * np.where(np.abs(u) > 0.5, 0.80, 1.04)[:, None], fuse=False, mirror=True, surface="fur")
    far = [((722, 282), (812, 246), 27), ((718, 294), (796, 278), 27), ((712, 304), (784, 308), 27), ((706, 314), (768, 334), 27), ((698, 324), (748, 356), 27), ((690, 332), (726, 372), 26), ((681, 340), (703, 378), 25)]
    for i, (r, t, w) in enumerate(far):
        quill(f"far{i}", r, t, w, (0.0, 0.0045, -0.0045)[i % 3], ST)
    near = [((712, 278), (770, 262), 22), ((706, 290), (756, 290), 22), ((699, 302), (744, 314), 22), ((690, 314), (728, 334), 22), ((681, 326), (712, 350), 22)]
    for sg in (1, -1):
        for i, (r, t, w) in enumerate(near):
            quill(f"near{i}{sg}", r, t, w, (0.0120 + 0.003 * (i % 2)) * sg, [(0, "#D26F99"), (0.5, "#E688AD"), (1, "#EFA5C2")])
    b.add("wingarm", outward(tube([W(662, 352), W(682, 324), W(698, 292), W(722, 268), W(756, 256), W(782, 251)], np.array([13, 13, 12, 10.5, 8, 2.5]) * Q, seg=12, per=5)), PINK, "body", fuse=False, mirror=True, surface="fur")
    # the frill of pale feathers along the underside of each forearm
    for sd, P in (("R", ((652, 390, 66), (610, 418, 58))), ("L", ((630, 386, -82), (594, 340, -104)))):
        A, B = S(*P[0]), S(*P[1]); s = 1 if sd == "R" else -1; back = unit(0.35 * s, 0.75, -0.75) if sd == "R" else unit(-0.25, 0.75, -0.8)
        for i in range(5):
            f = i / 4; p = A + (B - A) * (0.02 + 0.8 * f); l = (30, 34, 32, 26, 19)[i] * Q; c = (PALE, "#F3D8E3")[i % 2]
            b.add(f"frill{sd}{i}", lick([p, p + back * l * 0.45, p + back * l * 0.85 - (0, 0, l * 0.08), p + back * l * 1.12 - (0, 0, l * 0.22)], np.array([8.5, 10.5, 8.5, 1.2]) * Q, (s, 0.1, 0.1), 0.5), c, "arm" + sd, fuse=False, surface="fur")


def add_spots(b):
    for i, (t, a, w, h) in enumerate(((0.140, 20, 34, 0.030), (0.165, 78, 20, 0.018), (0.205, 24, 30, 0.026), (0.235, 84, 20, 0.016), (0.285, 14, 36, 0.034), (0.300, 80, 17, 0.013), (0.345, 72, 14, 0.010), (0.375, 22, 34, 0.030), (0.395, 84, 18, 0.014), (0.450, 26, 34, 0.027), (0.460, 86, 15, 0.011), (0.510, 24, 32, 0.022),
                                 (0.550, 76, 20, 0.013), (0.575, 22, 34, 0.018), (0.612, 74, 22, 0.012), (0.640, 20, 34, 0.015), (0.680, 60, 26, 0.012), (0.720, 26, 30, 0.013), (0.775, 48, 30, 0.012))):
        for s in ((1, -1) if a > 40 or w > 28 else (1,)):
            b.add(f"spot{i}{s}", cutout(lambda u, v, l, a=a, w=w, h=h, t=t, s=s: TAIL.at(s * (a + np.asarray(u) * w), t + np.asarray(v) * h, l), so.oval(1.0, 1.0, n=16), 0.0032, 0.007, 0.55), PLUM, "tail", fuse=False, surface="skin")
    e = TAIL.L[-1]; d = unit(*(TAIL.T[-1])); w = np.cross(d, SIDE); K = 1.0
    b.add("barb", hull([e - d * 6 * Q, e + d * 34 * Q, e + d * 8 * Q + w * 15 * Q, e + d * 8 * Q - w * 15 * Q, e + d * 10 * Q + SIDE * 7 * Q, e + d * 10 * Q - SIDE * 7 * Q]), DEEP, "tail", fuse=False, surface="skin")


def heart(b, name, c, size, turn, colour, bone, n=SIDE, thick=0.32):
    """A plump heart: a flat face each side and a bevel round it, size its half width."""
    O = np.array(en.heart_outline(size, 22)); O[:, 1] -= O[:, 1].mean(); a = math.radians(turn); O = O @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]); x = unit(*np.cross((0, 0, 1.0), n)); z = np.cross(n, x)
    R = np.array([[c + x * (u * f) + z * (v * f) + n * e * size * thick for u, v in O] for f, e in ((0.62, 1), (1, 0.35), (1, -0.35), (0.62, -1))]); V, F = ex.solid(R); m = len(O); C = np.tile(srgb(colour), (len(V), 1)); C[m:3 * m] *= 0.78
    b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="skin")


def add_ring(b):
    R = [(806, 326, 12, -30, 2), (830, 300, 16, -35, 0), (858, 280, 12, -20, 1), (886, 268, 14, 10, 2), (918, 270, 17, 40, 0), (946, 292, 13, 40, 1), (962, 324, 17, 15, 0), (970, 362, 14, 5, 2), (968, 400, 17, -10, 0), (956, 438, 14, -12, 1), (930, 474, 18, -25, 0), (888, 510, 24, -40, 1), (842, 545, 16, -50, 0)]
    for i, (X, Y, r, t, c) in enumerate(R):
        heart(b, f"heart{i}", swung(X, Y, (4, -4)[i % 2]), r * 1.22 * Q, t, (PLUM, ROSE, BLUSH)[c], "tail")
    for i, (X, Y, r, c) in enumerate(((901, 244, 7.5, 2), (990, 382, 7.5, 1), (904, 552, 7.5, 0))):
        b.add(f"mote{i}", outward(ell(swung(X, Y), np.array((r, r * 1.4, r * 1.1)) * Q, rot=(0, 0, 38), sub=2)), (PLUM, ROSE, BLUSH)[c], "tail", fuse=False, surface="skin")


# --- the chariot ----------------------------------------------------------------------------------------------------------
def add_cloud(b):
    C = Cloud(b, "cloud", "body")
    for X, Y, x, r in ((600, 556, 0, 60), (560, 540, 0, 56), (655, 545, 0, 58), (700, 520, 0, 48), (522, 520, 0, 40), (516, 580, 6, 36), (745, 500, 0, 42), (596, 598, -8, 38), (656, 592, 10, 36), (740, 545, 6, 32)):
        C.puff(S(X, Y, x), r * Q)
    for s in (1, -1):
        for X, Y, x, r in ((612, 516, 66, 60), (540, 518, 52, 50), (690, 502, 60, 54), (566, 586, 52, 40), (642, 588, 48, 40), (736, 466, 50, 42), (704, 562, 38, 36), (772, 444, 36, 34), (512, 560, 40, 32)):
            C.puff(S(X + (3 if s < 0 else 0), Y + (4 if s < 0 else 0), x * s), r * Q * (0.96 if s < 0 else 1))
        # driven back along the hull in low ridges, one of which leaves it in a curl (add_trim)
        for P, r in (([(664, 506, 116), (706, 496, 108), (752, 480, 84), (800, 460, 57)], 19), ([(676, 546, 96), (716, 540, 86), (756, 528, 64), (790, 508, 40)], 18)):
            Z = np.array([S(X, Y, x * s) for X, Y, x in P]); b.add(f"cloudridge{r}{s}", tube(Z, np.array([r * 0.55, r, r, r * 0.8]) * Q, seg=12, per=5), el.CLOUD, "body")
    C.shade(fold=0.62)


def plume(b, name, P, r):
    """A tongue of cloud drawn out to a curl, a piece of its own so that it stays whole however thin."""
    V, F = outward(tube([S(*p) for p in P], np.array(r) * Q, seg=12, per=5)); b.add(name, (V, F), None, "body", tint=lit(V, F, (el.CLOUD_DK, el.CLOUD, el.CLOUD_LT)), fuse=False, surface="skin")


def add_collar(b):
    C = Cloud(b, "fluff", "body")
    for X, Y, x, r in ((604, 350, 0, 21), (690, 318, 0, 25), (612, 336, 26, 17), (614, 340, -25, 21), (636, 330, 42, 26), (638, 326, -42, 22), (666, 318, 34, 20), (664, 324, -33, 26), (612, 366, 13, 15), (610, 364, -13, 17), (652, 340, 48, 16), (680, 334, 24, 18)):
        C.puff(S(X, Y, x), r * Q)
    C.flick([S(606, 356), S(603, 376), S(610, 394), S(620, 410)], 19 * Q); C.shade(fold=0.5); plume(b, "tuft", [(692, 312, 8), (706, 300, 12), (710, 284, 14), (700, 274, 13), (692, 281, 12), (698, 288, 12)], [13, 10, 7.5, 6, 5, 3.5])


def valentine(b, name, at, bone, r=1.0):
    """The scrolled heart: a rolled moulding that starts in a curl within each lobe, runs round it and meets at the point."""
    P = [(31, 456), (39, 465), (31, 477), (15, 473), (8, 452), (19, 430), (43, 418), (69, 424), (86, 448), (83, 480), (62, 512), (33, 545), (3, 584)]; W = [7, 8.5, 9, 9, 10, 11.5, 12.5, 12.5, 12.5, 12, 11.5, 10.5, 8]
    O = [(0, 446)] + P[5:] + [(-x, y) for x, y in P[5:-1][::-1]]; V, F = cutout(lambda u, v, l: np.array([at(x, y, h) for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))]), O, 0.002, 0.030, 24.0); z = np.clip((V[:, 2] - at(0, 584, 0)[2]) / (at(0, 418, 0)[2] - at(0, 584, 0)[2]), 0, 1)
    b.add(name + "panel", (V, F), None, bone, tint=ramp(z, [(0, PANEL[0]), (0.6, PANEL[1]), (1, PANEL[2])]), fuse=False, surface="skin")
    for s in (1, -1):
        V, F = tube([at(x * s, y, 0.008 + (0.004 if i < 4 else 0)) for i, (x, y) in enumerate(P)], np.array(W) * Q * r, seg=12, per=5); V, F = outward((V, F)); b.add(f"{name}{s}", (V, F), None, bone, tint=lit(V, F, RIM), fuse=False, surface="skin")


def add_trim(b, tree):
    f = unit(0.10, -1, 0.10); x = unit(*np.cross((0, 0, 1.0), f)); z = np.cross(f, x); c = S(474, 500, 2); valentine(b, "prow", lambda u, y, e: c + x * u * Q + z * (500 - y) * Q + f * e, "body")
    for s in (1, -1):                                                                      # the rolled rim, from the prow to a curl over the stern
        L = [S(498, 462, 52 * s), S(526, 440, 76 * s), S(560, 432, 92 * s), S(598, 446, 102 * s), S(634, 466, 104 * s), S(670, 462, 98 * s), S(704, 440, 88 * s), S(738, 416, 76 * s), S(770, 404, 60 * s), S(798, 404, 50 * s), S(814, 390, 45 * s), S(806, 376, 42 * s)]
        V, F = outward(tube(L, np.array([9, 11.5, 12.5, 12.5, 12.5, 12.5, 12.5, 12, 10.5, 8, 5, 2]) * Q, seg=12, per=5)); b.add(f"rim{s}", (V, F), None, "body", tint=lit(V, F, RIM), fuse=False, surface="skin")
        for X, Y, x, n, r, a, h in ((606, 512, 126, (0.97, -0.2, 0.1), 37, 20, 1), (690, 500, 114, (0.93, 0.3, 0.1), 31, 200, -1), (556, 584, 88, (0.8, -0.55, -0.15), 24, 90, 1), (646, 592, 84, (0.95, 0.05, -0.2), 23, 150, -1), (742, 464, 90, (0.85, 0.5, 0.1), 23, 40, 1), (714, 564, 66, (0.8, 0.55, -0.1), 20, 0, 1)):
            q = so.Face(tree, S(X, Y, x), n, s); curls(b, q.at, [(0.0, 0.0, r * Q, a, h)], "body", CURL, 0.012)
        plume(b, f"plume{s}", [(X, Y, x * s) for X, Y, x in ((788, 470, 60), (812, 450, 54), (828, 428, 49), (828, 410, 47), (816, 406, 46), (811, 415, 46))], [16, 14.5, 11, 8, 6, 3.5])
    for X, Y, x, n, r, a, h in ((516, 588, 40, (0.35, -0.93, -0.1), 17, 60, 1), (516, 588, -40, (-0.35, -0.93, -0.1), 17, 60, 1), (790, 470, 10, (0.2, 0.95, 0.1), 20, 30, 1), (770, 530, -20, (-0.3, 0.9, -0.2), 20, 120, -1)):
        q = so.Face(tree, S(X, Y, x), n); curls(b, q.at, [(0.0, 0.0, r * Q, a, h)], "body", CURL)


def enamorata(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); n = len(k.parts); add_head(b); parts = k.parts; k.parts = parts[n:]; H = b.skin(0.0072); k.parts = parts
    add_details(b, H); add_feathers(b); add_spots(b); add_ring(b)
    ob = b.build(voxel=0.0082, smooth=4, band=0.006, wband=0.035); ease(ob, {"tail": 0.55, "arm": 0.7})
    add_cloud(b); tree = b.skin(0.0125); add_trim(b, tree); b.build(voxel=0.0125, smooth=5, band=0.012, name="chariot")
    add_collar(b); b.build(voxel=0.0100, smooth=4, band=0.010, name="collar")
    O = [(-1.05, -0.50), (-0.5, 0.12), (0.1, 0.52), (0.65, 0.72), (1.1, 0.80), (0.92, 0.05), (0.5, -0.55), (-0.05, -0.80), (-0.6, -0.78)]
    n = unit(0.74, -0.66, 0.10); p = np.array(H.ray_cast(tuple(hd(619.5, 213, 14) + n * 0.15), tuple(-n))[0]); iris = lambda u, v: ramp(np.clip(v * 0.6 + 0.6, 0, 1), [(0, "#D868A0"), (1, "#7E1F58")])
    eyes_of(b, H, p, n, (0.0275, 0.0185), O, [(None, "#F7F0F4", None), (so.oval(0.36, 0.74, (0.0, -0.04), n=16), iris, None), (so.oval(0.14, 0.42, (0.0, -0.02), n=10), INK, None), (so.oval(0.11, 0.17, (0.16, 0.22), n=8), "#FFFFFF", None)], INK, brow=(0.12, 0.45), line=0.32, fine=0.010, rim=1.14, lashes=([(-1.12, -0.52), (-0.5, 0.22), (0.15, 0.66), (0.70, 0.86), (1.06, 0.92)], 0.0064))
    k.export(out)


if __name__ == "__main__":
    enamorata(*args())
