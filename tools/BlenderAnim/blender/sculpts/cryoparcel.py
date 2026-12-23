# Cryoparcel (No. 2991 of our own, grown from Iron Bundle) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cryoparcel.py -- <the export's Cryoparcel.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2991-Cryoparcel.jpg) and the side and hind views of its three-view
# sheet, in the side view's pixels (it faces the right there): the robot bird has shot up into a courier: a slim steel and
# blue-iron athlete with a raptor's helmet whose whole face is a hooked visor of ice, two lit eyes behind it; on its back a
# second pack of two pods under lapped shields of steel and ice; wings of ice hung from its forearms; a skirt of tail
# feathers over four jets; a bird's legs on three-toed feet. The forebear's red and its egg are gone in the drawing.
# The older joints stand far lower than this body's (the arm's at the wrist, the leg's at the shin, the head's at the
# waist): each limb follows its bone by place (`follow`), nothing at its root and in a share at its end.
# Shared through sibling("cryoparcel"): `pinion` (a ridged feather or blade, a colour a station), `follow`.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, outward, boxy, sibling, args

tr = sibling("treadnought"); ga = sibling("gauntletron")
Bird, Limb, ramp, cutout, tone, cut, metal, Sheet, net, turned, prism_, eyes5 = tr.Bird, tr.Limb, tr.ramp, tr.cutout, tr.tone, tr.cut, tr.metal, tr.Sheet, tr.net, tr.turned, tr.prism_, tr.eyes5
arch, Rod = ga.arch, ga.Rod

STEEL = ("#7493A8", "#BDD4E1", "#45607A")
BLUE = ("#3F6A8B", "#79A6C3", "#22405C")
DEEP = ("#2B4A66", "#4A7090", "#182E44")
ICE = ("#6FB2D2", "#C2E4F0", "#4587AE")
CYAN, PALE, INK = "#1FE3EF", "#B8FCFF", "#10263A"
LIT = (0.1, 0.9, 0.95)


class Right(Sheet):
    """A side view that faces the right of the picture."""

    def __call__(self, X, Y, x=0.0):
        return np.array([x * self.q, (self.x0 - X) * self.q, (self.y0 - Y) * self.q])


S = Right(0.574 / (727 - 35), 712, 727)
Q = S.q
NAPE, BIG = np.array([745.0, 168.0]), 1.25


def H(X, Y, x=0.0):
    X, Y = NAPE + (np.array([X, Y], float) - NAPE) * BIG; return S(X, Y, x * BIG)


H.q = Q * BIG


# --- shared ---------------------------------------------------------------------------------------------------------------
def pinion(a, z, wide, face, thick, cols, bend=0.0, peak=0.62, n=7, blunt=0.0):
    """A blade from a to z, a ridge along both its faces: wide half its width at its broadest (peak along it), face the way
    it looks, bend how far its middle bows sideways, cols the colours from root to tip. Gives (shape, tint)."""
    a, z = np.array(a, float), np.array(z, float); d = z - a; L = np.linalg.norm(d); d = d / L; f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); V, C = [], []
    for i in range(n):
        t = i / (n - 1); w = wide * (0.45 + 0.55 * math.sin(math.pi / 2 * min(t / peak, 1))) if t < peak else wide * max(1 - ((t - peak) / (1 - peak)) ** 1.6, blunt); c = a + d * L * t + s * bend * math.sin(math.pi * t); w = max(w, 1e-4)
        V += [c + s * w, c + f * thick / 2 * (1 - 0.6 * t), c - s * w, c - f * thick / 2 * (1 - 0.6 * t)]; k = ramp(np.array([t]), [(j / (len(cols) - 1), q) for j, q in enumerate(cols)])[0]; C += [k * 0.45 + srgb("#D8EEF6") * 0.55, k, k * 0.45 + srgb("#D8EEF6") * 0.55, k * 0.9]
    F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(n - 1) for j in range(4)] + [[0, 1, 2, 3][::-1], [(n - 1) * 4 + j for j in range(4)]]
    return outward((np.array(V), F)), np.array(C)


def follow(k, rules):
    """The limbs' weights by place: for each bone prefix a function of the points giving the share that follows the bone, the
    rest the body's; every mesh built so far, eyes too."""
    import bpy
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not len(ob.vertex_groups):
            continue
        body = ob.vertex_groups["body"]; P = np.array([v.co[:] for v in ob.data.vertices])
        for pre, fn in rules.items():
            G = {g.index: g for g in ob.vertex_groups if g.name.startswith(pre)}; w = np.clip(fn(P), 0, 1)
            for v in ob.data.vertices:
                q = {g.group: g.weight for g in v.groups}; mine = [i for i in q if i in G and q[i] > 0]
                if mine:
                    body.add([v.index], q.get(body.index, 0.0) + sum(q[i] for i in mine) * (1 - w[v.index]), "REPLACE")
                    for i in mine:
                        G[i].add([v.index], q[i] * w[v.index], "REPLACE")


# --- the fused frame ------------------------------------------------------------------------------------------------------
VISOR = Limb(H, [(784, 106, 26, 0, 36), (806, 107, 28, 0, 36.5), (830, 115, 27, 0, 30), (848, 129, 24, 0, 19), (858, 150, 18, 0, 9.5), (861, 172, 9, 0, 4)], ref=(0, 0, 1), n=2.3)


def add_frame(b):
    b.add("chest", ell(S(738, 262), np.array((68, 62, 66)) * Q, deform=boxy(2.3)), BLUE[0], "body")
    b.add("cowl", ell(S(728, 208), np.array((58, 50, 48)) * Q), BLUE[0], "body")
    b.add("waist", tube([S(742, 300), S(738, 350), S(732, 400)], np.array([52, 42, 46]) * Q), DEEP[0], "body")
    b.add("pelvis", ell(S(730, 418), np.array((60, 44, 40)) * Q), DEEP[0], "body")
    b.add("neck", tube([S(742, 215), S(748, 180), S(756, 142)], np.array([44, 40, 40]) * Q), BLUE[0], "head")
    b.add("skull", ell(H(772, 116), np.array((35, 46, 44)) * H.q), BLUE[2], "head"); b.add("chin", ell(H(806, 146), np.array((24, 40, 20)) * H.q, deform=boxy(2.4)), BLUE[2], "head")
    b.add("visor", VISOR.shape(26), ICE[0], "head")
    # the ice pales to its crown and its hooked tip, and is deep about the eyes
    b.paint(lambda P: smoothstep(H(0, 104)[2], H(0, 86)[2], P[:, 2]) * (P[:, 1] < H(790, 0)[1]), ICE[1], on=["visor"])
    b.paint(lambda P: smoothstep(H(842, 0)[1], H(858, 0)[1], P[:, 1]) * 0.9, "#A9D8E8", on=["visor"])
    e = H(820, 114, 33); b.paint(lambda P: np.exp(-(((np.abs(P[:, 0]) - e[0]) / (26 * H.q)) ** 2 + ((P[:, 1] - e[1]) / (27 * H.q)) ** 2 + ((P[:, 2] - e[2]) / (18 * H.q)) ** 2) ** 1.5), "#12344E", on=["visor"])


def weigh(P, W, bi):
    n, W = len(P), W.copy(); t = W[:, bi["body"]] + W[:, bi["head"]]; h = smoothstep(S(0, 222)[2], S(0, 150)[2], P[:, 2]); W[:, bi["head"]], W[:, bi["body"]] = t * h, t * (1 - h); return W


def solid(b, nm, P, tn, bone="body", seed=0, mirror=True, at=S, vary=0.04):
    cut(b, nm, hull([at(X, Y, x) for X, Y, x in P]), tn, bone, seed=seed, vary=vary, mirror=mirror, surface="metal")


def light(b, nm, shape, bone, mirror=True, colour=CYAN):
    b.add(nm, outward(shape), colour, bone, fuse=False, mirror=mirror, glow=LIT, surface="skin")


# --- the head -------------------------------------------------------------------------------------------------------------
def add_head(b):
    cap = Limb(H, [(694, 68, 3, 0, 11), (710, 71, 9, 0, 27), (742, 75, 15, 0, 37), (772, 76, 15.5, 0, 39), (802, 77, 11, 0, 35), (826, 84, 7, 0, 25), (840, 93, 3, 0, 15)], ref=(0, 0, 1), n=2.4)
    metal(b, "cap", cap.shape(24), STEEL, "head"); at = cap.at(None)
    for nm, O, l, tn in (("inlay", [(-58, 40), (-40, 24), (-22, 28), (-30, 56), (-46, 74), (-60, 72)], 3.0, BLUE),):
        V, F = cutout(at, [(-u, v) for u, v in O], l * Q, 0.005, 8); b.add(nm, (V, F), None, "head", tint=tone(V, F, tn), fuse=False, mirror=True, surface="metal")
    light(b, "crestlight", cutout(at, [(-10, 84), (10, 84), (0, 93)], 2 * Q, 0.005, 6), "head", False)
    solid(b, "nape", [(716, 88, -22), (716, 88, 22), (722, 104, -27), (722, 104, 27), (718, 112, -26), (718, 112, 26), (728, 132, -26), (728, 132, 26), (752, 90, -36), (752, 90, 36), (752, 132, -35), (752, 132, 35)], BLUE, "head", mirror=False, at=H)
    c = H(768, 118, 32); w = (1, -0.05, 0.05); g = H.q
    turned(b, "ear", c, w, [(24 * g, 0), (24 * g, 8 * g), (21 * g, 12 * g), (15 * g, 12 * g), (14 * g, 9 * g)], STEEL, "head", mirror=True); turned(b, "earin", c, w, [(13.6 * g, 6 * g), (13.6 * g, 11 * g), (10 * g, 13 * g)], DEEP, "head", mirror=True, seg=18)
    # the steel frame round the ice: over it, and the jaw under it to the hooked tip
    solid(b, "jaw", [(784, 134, 33), (784, 156, 30), (792, 134, 38), (796, 160, 33), (818, 146, 34), (822, 168, 26), (846, 160, 14), (846, 169, 12), (800, 142, 24), (842, 164, 6)], STEEL, "head", 1, at=H); solid(b, "jawtip", [(836, 160, -12), (836, 160, 12), (850, 162, -7), (850, 162, 7), (846, 171, -7), (846, 171, 7), (826, 172, -14), (826, 172, 14)], STEEL, "head", 2, False, H)
    solid(b, "jawslot", [(793, 144, 36), (804, 146, 36), (808, 156, 33.5), (797, 153, 35), (793, 144, 38), (804, 146, 38.4), (808, 156, 36), (797, 153, 37.5)], DEEP, "head", 3, at=H)
    A = np.array([(0, 12), (12, 9), (24, 8), (36, 8)], float)
    for i, (u, vs) in enumerate(((40, (36, 50, 64, 80)),)):          # frost along the visor's edges
        P = [VISOR.at(None)([u * (1 - 0.35 * j / 3)], [v], 0.6 * g)[0] for j, v in enumerate(vs)]; V, F = tube(P, np.array([0.8, 1.5, 1.4, 0.6]) * g, seg=7, per=4); b.add(f"frost{i}", outward((V, F)), "#C8E6F0", "head", fuse=False, mirror=True, surface="shell")


def add_eyes(b):
    O = [(-1.0, -0.2), (-0.6, 0.5), (0.1, 0.92), (0.75, 0.8), (1.0, 0.25), (0.72, -0.55), (0.1, -0.95), (-0.55, -0.75)]
    g = H.q; p = VISOR.at(None)([56], [34], 0)[0]; n = np.array([0.74, -0.68, 0.10]); m = np.array([-1, 1, 1.0]); p[2] = H(0, 115)[2]
    look = lambda u, v: ramp(np.hypot(u * 0.8, v * 0.85), [(0, "#F0FFFF"), (0.3, PALE), (0.62, CYAN), (1.0, "#18C2D8")])
    eyes5(b, b.k.name, [(p, n), (p * m, n * m)], (18 * g, 11 * g), O, look, "#12344E", CYAN, rim=INK, rimwide=1.18, glass=look, glow=LIT, lift=-0.0042, cut=(0.14, 0.55), shut=1.0, lw=0.24)


# --- the trunk ------------------------------------------------------------------------------------------------------------
def breast(x, Y, d=0.0):
    x = np.asarray(x, float); return S(804 + d - 0.0095 * x * x - ((Y - 272) / 46) ** 2 * 9, Y, x)


def add_trunk(b):
    G = []
    for Y in (226, 229, 244, 260, 276, 292, 308, 320, 323):
        w = float(np.interp(Y, [226, 245, 270, 300, 323], [48, 66, 71, 64, 34])); e = -4 if Y in (226, 323) else 0; G.append([breast(x, Y, e - (4 if j in (0, 8) else 0)) for j, x in enumerate(10 + (w - 10) * np.array([0, 0.04, 0.2, 0.4, 0.6, 0.78, 0.9, 0.97, 1.0]))])
    metal(b, "breast", net(np.array(G), 0.014, S(730, 270, 20)), STEEL, "body", mirror=True)
    metal(b, "heart", net(np.array([[breast(x, Y, 1.5 - (3 if abs(x) > 10 else 0)) for x in (-12, -10, 0, 10, 12)] for Y in (238, 241, 262, 284, 300, 303)]), 0.012, S(730, 270)), ICE, "body")
    solid(b, "clasp", [(806, 226, -15), (806, 226, 15), (811, 234, -15), (811, 234, 15), (812, 252, -9), (812, 252, 9), (796, 222, -18), (796, 222, 18), (790, 254, -12), (790, 254, 12)], BLUE, mirror=False)
    for i, (Y0, Y1, x0, x1) in enumerate(((262, 284, 62, 38), (288, 308, 60, 44))):
        q = [breast(x, Y, 1.0) + np.array([0.0, 0, 0]) for x, Y in ((x0, Y0), (x0 - 8, Y0 - 3 + 1), (x1, Y1), (x1 + 5, Y1 + 3), ((x0 + x1) / 2 - 6, (Y0 + Y1) / 2 - 4), ((x0 + x1) / 2 + 4, (Y0 + Y1) / 2 + 5))]; o = unit(0.55, -0.83, 0.05)
        light(b, f"vent{i}", hull([p + o * k * Q for p in q for k in (-3, 3.2)]), "body")
    for i, (Y, X, w) in enumerate(((322, 787, 27), (345, 782, 25), (368, 777, 24), (391, 773, 24))):
        solid(b, f"ab{i}", [(X, Y, -w), (X, Y, w), (X + 6, Y + 6, -10), (X + 6, Y + 6, 10), (X + 2, Y + 22, -w * 0.62), (X + 2, Y + 22, w * 0.62), (X - 22, Y, -w - 8), (X - 22, Y, w + 8), (X - 22, Y + 22, -w), (X - 22, Y + 22, w)], STEEL, seed=i, mirror=False)
        solid(b, f"abmid{i}", [(X + 7.4, Y + 6, -8), (X + 7.4, Y + 6, 8), (X + 3.4, Y + 21, -7), (X + 3.4, Y + 21, 7), (X - 4, Y + 4, -8), (X - 4, Y + 4, 8), (X - 4, Y + 20, -7), (X - 4, Y + 20, 7)], BLUE, seed=i, mirror=False)
    solid(b, "loin", [(778, 398, -26), (778, 398, 26), (783, 412, -20), (783, 412, 20), (776, 452, -12), (776, 452, 12), (756, 466, -9), (756, 466, 9), (744, 400, -38), (744, 400, 38), (740, 458, -16), (740, 458, 16)], STEEL, seed=6, mirror=False)
    A = np.linspace(24, 180, 14); ring = lambda k, z: [S(732 + math.cos(math.radians(a)) * (46 + k), 384 - z - 16 * math.sin(math.radians(a)), math.sin(math.radians(a)) * (56 + k)) for a in A]
    metal(b, "belt", net([ring(0, 14), ring(8, 6), ring(7, -14), ring(0, -20)], 0.008, S(732, 390)), STEEL, "body", mirror=True)
    # a steel yoke arched over each shoulder
    cut(b, "yoke", arch(S, (722, 244), [(40, 62), (52, 60), (53, 74), (46, 84), (40, 82)], 168, 14, 14), STEEL, "body", vary=0.03, mirror=True, surface="metal")
    for i, x in enumerate((17, 30)):
        V, F = tube([S(766, 158, x), S(784, 190, x + 3), S(796, 226, x - 2 + i * 6)], np.array([6, 6.5, 6]) * Q, seg=10, per=4); b.add(f"sinew{i}", outward((V, F)), None, "body", tint=tone(V, F, STEEL if i else BLUE), fuse=False, mirror=True, surface="metal")


# --- the second pack --------------------------------------------------------------------------------------------------------
def add_pack(b):
    solid(b, "yokeplate", [(694, 200, 10), (694, 330, 10), (676, 210, 14), (676, 330, 14), (676, 210, -14), (676, 330, -14), (694, 200, -10), (694, 330, -10), (700, 210, 40), (700, 300, 40), (700, 210, -40), (700, 300, -40)], DEEP, mirror=False)
    solid(b, "pod", [(626, 168, 22), (626, 168, 84), (690, 190, 12), (690, 190, 80), (672, 300, 12), (672, 300, 80), (584, 356, 24), (584, 356, 82), (574, 326, 18), (574, 326, 88), (594, 226, 14), (594, 226, 94)], DEEP, seed=1)
    solid(b, "podtop", [(640, 150, 18), (640, 150, 84), (692, 180, 10), (692, 180, 80), (682, 226, 8), (682, 226, 86), (636, 206, 8), (636, 206, 94)], STEEL, seed=2); solid(b, "podwindow", [(652, 154.5, 28), (652, 154.5, 74), (680, 170.5, 24), (680, 170.5, 70), (653, 151.5, 30), (653, 151.5, 72), (681, 167.5, 26), (681, 167.5, 68)], BLUE, seed=3)
    U = np.array([-1.0, -0.94, -0.46, 0.0, 0.46, 0.94, 1.0]); side = np.interp(np.abs(U), [0, 0.46, 0.94, 1], [0, 0.22, 0.94, 1.0])
    SHINE = ("#93AFC2", "#D3E5EE", "#648198")
    for i, (a, z, s0, s1, w0, w1, y0, tn) in enumerate((((640, 140), (566, 214), 0.34, 0.92, 0.72, 1.0, -0.30, ICE), ((600, 170), (547, 262), 0.75, 1.0, 0.94, 1.06, 0.05, SHINE), ((564, 222), (536, 312), 0.95, 0.98, 1.03, 1.02, 0.55, SHINE), ((548, 270), (534, 364), 0.95, 0.66, 0.99, 0.62, 0.95, ICE))):
        G = []
        for t in (0, 0.33, 0.66, 0.95, 1.0):
            r = np.array(a, float) * (1 - t) + np.array(z, float) * t + np.array((-9, -5)) * math.sin(math.pi * t); s = s0 + (s1 - s0) * t; w = w0 + (w1 - w0) * t; out = (3 - i) * 3.4 - (3 if t == 1.0 else 0)
            G.append([S(r[0] - out + k * 92 * s, r[1] - k * 54 * (y0 + (s1 - y0) * t), 56 + u * 49 * w) for u, k in zip(U, side)])
        cut(b, f"shield{i}", net(np.array(G), 0.010, S(660, 230, 51)), tn, "body", seed=i, vary=0.05, mirror=True, surface="shell" if tn is ICE else "metal")


# --- the arms and their wings ------------------------------------------------------------------------------------------------
def add_arms(b):
    arm = "arm{s}"
    turned(b, "shoulder", S(724, 244, 70), (1, 0, -0.12), [(30 * Q, 0), (36 * Q, 10 * Q), (38 * Q, 26 * Q), (32 * Q, 42 * Q), (18 * Q, 50 * Q)], BLUE, arm, mirror=True, seg=26); light(b, "shoulderlight", ell(S(748, 246, 104), np.array((5, 6, 6)) * Q, sub=2), arm)
    metal(b, "upperarm", Limb(S, [(720, 268, 23, 98, 21), (714, 296, 24, 108, 22), (708, 322, 19, 118, 18)]).shape(18), BLUE, arm, mirror=True)
    metal(b, "biceps", Limb(S, [(738, 276, 12, 100, 15), (732, 300, 14, 110, 17), (722, 322, 9, 118, 13)]).shape(16), STEEL, arm, mirror=True)
    turned(b, "elbow", S(708, 328, 102), (1, 0, 0), [(16 * Q, 0), (17 * Q, 30 * Q), (12 * Q, 34 * Q)], STEEL, arm, mirror=True, seg=18)
    F_ = Limb(S, [(698, 324, 18, 122, 17), (714, 346, 25, 131, 23), (738, 384, 25, 147, 23), (762, 426, 19, 163, 17)]); metal(b, "forearm", F_.shape(20), STEEL, arm, mirror=True)
    B_ = Limb(S, [(708, 336, 15, 134, 17), (730, 368, 19, 150, 18), (752, 404, 16, 164, 14)]); metal(b, "bracer", B_.shape(18), BLUE, arm, mirror=True)
    (V, F), C = pinion(S(758, 380, 168), S(788, 466, 178), 13 * Q, (0.8, -0.55, 0.1), 20 * Q, ("#5BA6C8", "#8FCDE2", "#C2E4F0"), peak=0.4); b.add("wristblade", (V, F), None, arm, tint=C, fuse=False, mirror=True, surface="shell")
    # the feathers: long ones of ice behind, short ones of steel laid over their roots
    root = lambda t: np.array(S(700 + 66 * t, 338 + 96 * t, 128 + 42 * t)); L = [((650, 432), 176, 0.02, 15), ((640, 512), 206, 0.20, 17), ((640, 586), 236, 0.42, 18.5), ((656, 648), 256, 0.66, 19), ((694, 620), 252, 0.90, 17)]
    M = [((676, 414), 172, 0.10, 12.5), ((688, 456), 192, 0.28, 13), ((704, 500), 208, 0.48, 13.5), ((724, 536), 222, 0.70, 14), ((750, 560), 226, 0.96, 13)]
    f = unit(0.34, -0.92, 0.12)                                                          # turned broad to the front camera
    for i, ((X, Y), x, t, w) in enumerate(L):
        (V, F), C = pinion(root(t) - f * 3 * Q, S(X, Y, x) - f * (3 + 2.5 * (i % 2)) * Q, w * 1.4 * Q, f, 10 * Q, ("#4C8FB4", "#69ACCD", "#8CC6DE", "#BCE0EE"), 4 * Q); b.add(f"ice{i}", (V, F), None, arm, tint=C * (1 - 0.14 * (i % 2)), fuse=False, mirror=True, surface="shell")
    for i, ((X, Y), x, t, w) in enumerate(M):
        (V, F), C = pinion(root(t) + f * 5 * Q, S(X, Y, x) + f * (4 + 2.5 * (i % 2)) * Q, w * 1.35 * Q, f, 10 * Q, ("#6C7E92", "#8A9BAD", "#A9B8C7"), 3 * Q); b.add(f"steel{i}", (V, F), None, arm, tint=C * (1 - 0.16 * (i % 2)), fuse=False, mirror=True, surface="metal")


# --- the legs, the skirt and the jets ------------------------------------------------------------------------------------------
def add_legs(b):
    leg = "leg{s}"; T = Limb(S, [(734, 402, 40, 40, 30), (738, 440, 50, 54, 39), (746, 486, 43, 62, 35), (756, 524, 30, 66, 26)], n=2.4)
    metal(b, "thigh", T.shape(24), STEEL, leg, mirror=True); at = T.at(None)
    V, F = cutout(at, [(76, 4), (62, 40), (72, 84), (150, 92), (168, 40), (150, 2)], 2.2 * Q, 0.006, 14); b.add("ham", (V, F), None, leg, tint=tone(V, F, BLUE), fuse=False, mirror=True, surface="metal")
    c, o = at([108], [34], 1)[0], at([108], [34], 4 * Q)[0] - at([108], [34], 0)[0]; c = at([108], [34], 2.5 * Q)[0]; o = unit(*o); e = unit(*np.cross(o, (0, 0.25, 1))); u = np.cross(e, o)
    for nm, a, h, d, col in (("eyelet", 14, 26, 3, None), ("legslight", 10, 21, 5.5, CYAN)):
        V, F = ell((0, 0, 0), (1, 1, 1), sub=3); W = c + e * V[:, :1] * a * Q + u * V[:, 1:2] * h * Q + o * V[:, 2:] * d * Q; b.add(nm, outward((W, F)), DEEP[0] if col is None else col, leg, fuse=False, mirror=True, glow=None if col is None else LIT, surface="metal" if col is None else "skin")
    solid(b, "kneecap", [(782, 508, 52), (782, 508, 80), (792, 524, 54), (792, 524, 78), (784, 548, 56), (784, 548, 76), (760, 500, 48), (760, 500, 84), (754, 552, 50), (754, 552, 82)], STEEL, leg, 4)
    turned(b, "kneebolt", S(756, 534, 84), (1, 0, 0), [(14 * Q, 0), (14 * Q, 10 * Q), (10 * Q, 12 * Q)], DEEP, leg, mirror=True, seg=16)
    metal(b, "calf", Limb(S, [(758, 532, 24, 66, 23), (732, 562, 26, 70, 24), (708, 590, 23, 74, 21)]).shape(18), BLUE, leg, mirror=True)
    metal(b, "shank", Limb(S, [(700, 574, 22, 74, 21), (706, 610, 25, 77, 23), (712, 654, 20, 79, 19), (717, 694, 18, 80, 18)]).shape(18), STEEL, leg, mirror=True)
    solid(b, "spur", [(690, 552, 66), (690, 552, 84), (676, 560, 70), (676, 560, 80), (680, 590, 62), (680, 590, 90), (692, 636, 70), (692, 636, 86), (704, 580, 60), (704, 580, 92)], BLUE, leg, 5)
    turned(b, "hockbolt", S(708, 588, 90), (1, 0, 0), [(15 * Q, 0), (15 * Q, 10 * Q), (11 * Q, 13 * Q)], STEEL, leg, mirror=True, seg=16); turned(b, "anklebolt", S(716, 692, 92), (1, 0, 0), [(12 * Q, 0), (12 * Q, 12 * Q), (8 * Q, 15 * Q)], DEEP, leg, mirror=True, seg=14)
    for i, (dx, X1, X2) in enumerate(((-24, 752, 782), (3, 760, 796), (30, 750, 778), (4, 690, 662))):
        s = 1 if i < 3 else -1; V, F = tube([S(716, 700, 80), S((716 + X1) / 2 + 6 * s, 696, 80 + dx * 0.5), S(X1, 712, 80 + dx * 0.9), S(X2 - 4 * s, 718, 80 + dx * 1.15), S(X2 + 6 * s, 725, 80 + dx * 1.25)], np.array([15, 13.5, 12, 8.5, 2.0]) * Q, seg=12, per=4)
        V[:, 2] = np.maximum(V[:, 2], 0.0004); t = np.abs(V[:, 1] - S(716, 0)[1]) / Q; C = tone(V, F, BLUE); C = np.where(((t > 46) if i < 3 else (t > 34))[:, None], tone(V, F, STEEL), C); b.add(f"toe{i}", outward((V, F)), None, leg, tint=C, fuse=False, mirror=True, surface="metal")


def add_skirt(b):
    # four jets under the skirt, their mouths lit
    for i, (x, X, Y) in enumerate(((24, 668, 484), (80, 676, 474))):
        a = S(X, Y, x); d = unit(0.12 + 0.12 * i, 0.42, -0.9); g = lambda R: [(r * Q, h * Q) for r, h in R]
        turned(b, f"jet{i}", a, d, g([(14, -26), (18, -14), (19, 10), (17, 14)]), STEEL, "body", mirror=True, seg=18); light(b, f"jetband{i}", tr.lathe(a, d, [(0, 13 * Q), (17.6 * Q, 13 * Q), (17.6 * Q, 21 * Q), (0, 21 * Q)], seg=18), "body")
        turned(b, f"nozzle{i}", a, d, g([(15, 20), (19, 24), (20, 36), (17, 50), (14, 52), (13, 46)]), BLUE, "body", mirror=True, seg=18); light(b, f"flare{i}", tr.lathe(a, d, [(0, 40 * Q), (13 * Q, 40 * Q), (13 * Q, 49 * Q), (7 * Q, 53 * Q), (0, 54 * Q)], seg=16), "body", colour=PALE)
    # the feathers: ice under, blue over, one of steel in the middle
    for nm, R, z, w, cols in (("train", [(16, 30, 552, 566), (48, 84, 566, 560), (74, 134, 596, 540)], -4, 17, ("#3F7FA3", "#6FB2D2", "#BCE0EE")), ("skirt", [(30, 50, 596, 496), (62, 98, 612, 486), (80, 138, 646, 470)], 3, 24, ("#2D5673", "#3F6F8E", "#5B8FA8"))):
        for i, (x0, x1, X, Y) in enumerate(R):
            n = unit(0.3 + 0.35 * i, 0.72, 0.55); (V, F), C = pinion(S(696 + i * 9, 396, x0 * 0.75) + n * z * Q, S(X, Y, x1) + n * z * Q, w * Q, n, 9 * Q, cols, peak=0.55); b.add(f"{nm}{i}", (V, F), None, "tail", tint=C, fuse=False, mirror=True, surface="shell")
    n = unit(0, 0.75, 0.6); (V, F), C = pinion(S(686, 392) + n * 6 * Q, S(584, 516) + n * 8 * Q, 19 * Q, n, 11 * Q, ("#75879A", "#93A4B5", "#B4C2CF"), peak=0.5); b.add("tailmid", (V, F), None, "tail", tint=C, fuse=False, surface="metal")
    solid(b, "tailroot", [(700, 372, -22), (700, 372, 22), (680, 376, -18), (680, 376, 18), (668, 410, -14), (668, 410, 14), (684, 420, -12), (684, 420, 12), (708, 410, -24), (708, 410, 24)], STEEL, seed=7, mirror=False)


def cryoparcel(src, dst):
    k = Kit(src, coat="metal"); b = Bird(k); V = 0.0066
    add_frame(b); add_head(b); add_trunk(b); add_pack(b); add_arms(b); add_legs(b); add_skirt(b)
    k.weigh = weigh; b.build(voxel=V, smooth=3, band=0.004, wband=0.02); add_eyes(b); z = lambda Y: S(0, Y)[2]
    follow(k, {"arm": lambda P: 0.30 * smoothstep(z(250), z(330), P[:, 2]), "leg": lambda P: smoothstep(z(440), z(610), P[:, 2]), "head": lambda P: np.full(len(P), 0.5), "tail": lambda P: 0.3 * smoothstep(S(700, 0)[1], S(620, 0)[1], P[:, 1])}); k.export(dst)


if __name__ == "__main__":
    cryoparcel(*args())
