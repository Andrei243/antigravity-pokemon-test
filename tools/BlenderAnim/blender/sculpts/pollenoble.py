# Pollenoble (No. 2743 of our own, grown from Ribombee) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pollenoble.py -- <the export's Pollenoble.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2743-Pollenoble.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Ribombee grown into a courtier. The fluffy collar has become a ruff of pollen as
# broad as its shoulders, gold with white blossom in it; a circlet of puffs on a cream head with great dark eyes, two long
# feelers that end in tufts; puffed sleeves and a petalled tunic in leaf green, thin black limbs with pompoms at every
# joint, two of its hands folded under the ruff; a furred abdomen in bands of yellow, green and rose; four clear wings.
# Everything is measured in the model's own height. `petal` (a bellied leaf coloured point by point) and `clear_wing` (a
# wing from an outline in the drawing's own pixels) are worth taking.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, srgb, unit, spline, smoothstep, inside, outward, tri, frames, torus, sibling, args

ins = sibling("inspectoose")
Bird, ramp, cutout, lick, so = ins.Bird, ins.ramp, ins.cutout, ins.lick, ins.so
Sheet, on_skin, eyes_of, tinted = ins.Sheet, ins.on_skin, ins.eyes_of, ins.tinted
solid = sibling("excavabbit").solid
pom = sibling("anodion").pom

CREAM, CREAMSH, CREAMLT = "#E9DFB4", "#CFC08E", "#F0E9CC"
YELLOW, GREEN, ROSE, OLIVE = "#E8D888", "#A09D52", "#CDA57C", "#7F7B45"
GOLD, GOLDDK, GOLDLT, BLOSSOM = "#F0C24C", "#BE862F", "#F7DE82", "#E9E0C0"
LIMB, INK, GLASS, VEIN = "#3E3830", "#2A2028", "#E3DAC6", "#94846A"
Q = 1 / 605
S = Sheet(665, 688, Q, -1)
HC, HR = S(637, 288), np.array([0.114, 0.112, 0.112])


# --- helpers -----------------------------------------------------------------------------------------------------------
def petal(b, name, P, w, thick, face, colour, bone, mirror=False, m=22, n=17, cup=0.0):
    """A leaf along P: w half its width along it, thick through, its broad side toward face; colour(t, u) gives a colour a
    point, t along it and u across (-1 to 1); cup curls its edges back."""
    L = spline(P, n=n); T, A, B = frames(L, face=face); t = np.linspace(0, 1, n); W = np.maximum(np.interp(t, np.linspace(0, 1, len(w)), w), 0.0008); a = np.linspace(0, 2 * math.pi, m, endpoint=False); u = np.cos(a)
    h = thick * np.minimum(1, W / (0.4 * W.max()))
    G = L[:, None] + A[:, None] * (u[None] * W[:, None])[..., None] + B[:, None] * (np.sin(a)[None] * h[:, None] * (1 - 0.5 * u[None] ** 2) - cup * u[None] ** 2 * W[:, None])[..., None]
    V, F = solid(G); C = colour(np.repeat(t, m), np.tile(u, n)); b.add(name, (V, F), None, bone, tint=np.vstack([C, C[:1], C[-1:]]), fuse=False, mirror=mirror)


def puff(b, name, balls, bone, tones, n=22, sub=3, deep=0.3, mirror=False, dim=None):
    """Balls of pollen run together into one piece: dark in the clefts between their grains, light at the tips."""
    Vs, Fs, C, at = [], [], [], 0
    for i, (c, r) in enumerate(balls):
        (V, F), h, N = pom(c, r, n, deep=deep, seed=i * 0.9 + 0.3, sub=sub); k = np.clip(0.2 + 0.95 * h, 0, 1); col = ramp(k, [(0, tones[0]), (0.55, tones[1]), (1, tones[2])])
        if dim is not None:
            col = col * dim(V)[:, None]
        Vs.append(V); Fs += [[q + at for q in f] for f in F]; C.append(col); at += len(V)
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(C), 0, 1), fuse=False, mirror=mirror)


def clear_wing(b, name, o, ex, ez, q, O, veins, specks, bone, thick=0.0105):
    """A clear wing: O its outline, veins its lines and specks its dust, all as (out, up) in the drawing's pixels; q their size."""
    ex, ez = unit(*ex), np.array(ez, float); ez = unit(*(ez - ex * (ez @ ex))); sm = lambda P, c=True: [tuple(p) for p in spline([(*r, 0) for r in P], per=4, closed=c)[:, :2] * q]
    R = np.array(sm(O)); c = R.mean(0); b.add(name, slab(R, o, ex, ez, thick), VEIN, bone, fuse=False, mirror=True, surface="skin")
    d = R - c; N = c + d * (1 - 0.011 / np.maximum(np.linalg.norm(d, axis=1), 0.02))[:, None]
    V, F = slab(N, o, ex, ez, thick * 1.35); k = np.clip((V - o) @ ex / (R[:, 0].max()), 0, 1); b.add(name + "glass", (V, F), None, bone, tint=ramp(k, [(0, "#CFC09A"), (0.3, "#DDD3BC"), (1, GLASS)]), fuse=False, mirror=True, surface="skin")
    for i, (P, w) in enumerate(veins):
        b.add(f"{name}vein{i}", slab(np.array(so.stroke([(u * q, v * q) for u, v in P], w)), o, ex, ez, thick * 1.8), OLIVE if i == 0 else VEIN, bone, fuse=False, mirror=True, surface="skin")
    for i, (u, v, r) in enumerate(specks):
        b.add(f"{name}speck{i}", slab([(u * q + r * math.cos(a), v * q + r * math.sin(a)) for a in np.arange(5) * 2 * math.pi / 5 + i], o, ex, ez, thick * 1.75), "#D3A03C", bone, fuse=False, mirror=True, surface="skin")


# --- the creature --------------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("skull", ell(HC, HR), CREAM, "head")
    b.add("brow", ell(HC + (0, -0.045, 0.03), (0.092, 0.078, 0.066)), CREAM, "head")
    b.add("muzzle", ell(HC + (0, -0.095, -0.045), (0.042, 0.04, 0.032)), CREAMLT, "head")
    b.add("cheek", ell(HC + (0.048, -0.055, -0.05), (0.05, 0.052, 0.046)), CREAM, "head", mirror=True)
    b.add("neck", tube([S(660, 345), S(672, 385), S(690, 440)], [0.07, 0.074, 0.07]), YELLOW, "body")
    b.add("waist", ell(S(694, 440), (0.082, 0.07, 0.07)), YELLOW, "body")
    b.paint(lambda P: 0.8 * inside(P[:, 2] - HC[2] + 0.055 - 0.3 * np.maximum(np.abs(P[:, 0]) - 0.03, 0), 0.02) * (P[:, 1] < HC[1] - 0.02), CREAMLT, on=["skull", "cheek", "muzzle"])


def add_ruff(b):
    """The crown of pollen: a wreath of unlike puffs round the neck, high behind the head and low under the chin."""
    rs = np.random.RandomState(2743); big, small, white = [], [], []; c = S(668, 338)
    def ring(a, r, up=0.0):
        q = math.radians(a); return c + np.array([math.sin(q) * 0.142 * r, -math.cos(q) * 0.13 * r, -0.054 * math.cos(q) + up])
    for i in range(13):
        a = 360 * i / 13 + rs.uniform(-6, 6); low = 0.5 + 0.5 * math.cos(math.radians(a)); big.append((ring(a, rs.uniform(0.97, 1.05) - 0.06 * low, rs.uniform(-0.01, 0.012)), rs.uniform(0.07, 0.086) - 0.008 * low))
    for i in range(20):
        a = 360 * i / 20 + rs.uniform(-8, 8); e = rs.choice([-0.045, 0.0, 0.04]); small.append((ring(a, 1.34 - 0.12 * abs(e) / 0.045, e), rs.uniform(0.034, 0.05)))
    dim = lambda V: np.clip(0.8 + 2.4 * (V[:, 2] - c[2] + 0.35 * (V[:, 1] - c[1]) + 0.02), 0.72, 1.06)
    puff(b, "ruff", big, "body", (GOLDDK, GOLD, GOLDLT), n=30, dim=dim); puff(b, "ruffedge", small, "body", (GOLDDK, "#E4AE40", GOLDLT), n=16, dim=dim)
    for a, e, r, g in ((22, 0.03, 0.03, 1.3), (-30, 0.02, 0.028, 1.3), (52, 0.05, 0.036, 1.26), (78, 0.0, 0.03, 1.5), (-62, 0.045, 0.034, 1.3), (-95, 0.01, 0.03, 1.48), (112, 0.05, 0.034, 1.36), (150, 0.05, 0.034, 1.4), (190, 0.02, 0.036, 1.5), (228, 0.05, 0.034, 1.38), (168, -0.02, 0.03, 1.5), (2, -0.02, 0.024, 1.4), (40, -0.03, 0.026, 1.5), (-45, -0.03, 0.026, 1.48)):
        white.append((ring(a, g, e), r))
    puff(b, "blossom", white, "body", ("#D9B45C", BLOSSOM, "#F6F0DC"), n=9, sub=2, deep=0.4)


def add_abdomen(b):
    P = [S(692, 428), S(714, 468), S(746, 514), S(772, 548), S(794, 580), S(810, 604)]; R = [0.07, 0.102, 0.128, 0.127, 0.1, 0.052]
    def bands(t, a):
        q = t + 0.006 * tri(a * 14); C = np.tile(srgb(YELLOW), (len(t), 1))
        for lo, hi, c in ((0.0, 0.13, GREEN), (0.25, 0.37, GREEN), (0.49, 0.61, GREEN), (0.72, 0.82, GREEN), (0.92, 1.01, ROSE)):
            C[(q >= lo) & (q < hi)] = srgb(c)
        return C * (0.97 + 0.03 * np.cos(a * 2 * math.pi * 14))[:, None]
    L = tinted(b, "abdomen", P, R, bands, "body", seg=56, n=70); e, d = L[-1], unit(*(L[-1] - L[-4])); x, y = np.array([1.0, 0, 0]), np.cross(d, (1.0, 0, 0))
    for i in range(6):                                                                      # the tuft it ends in, a little flower
        a = 2 * math.pi * (i + 0.5) / 6; r = x * math.cos(a) + y * math.sin(a); o = e + d * 0.036
        petal(b, f"tuft{i}", [o, o + d * 0.03 + r * 0.018, o + d * 0.058 + r * 0.036, o + d * 0.07 + r * 0.058], [0.012, 0.018, 0.021, 0.006], 0.009, r, lambda t, u: ramp(t, [(0, GREEN), (0.4, CREAM), (1, CREAMLT)]), "body", m=10, n=8)


def add_dress(b):
    leafy = lambda t, u: np.where(((np.abs(u) < 0.62 - 0.2 * t) & (t > 0.12) & (t < 0.84))[:, None], srgb(GREEN), srgb(YELLOW)) * (1 - 0.1 * (np.abs(u) > 0.9))[:, None]
    # the tunic: petals that part in front and fall over the hips, longer behind
    for i, (a, L, w) in enumerate(((20, 0.155, 0.062), (66, 0.165, 0.07), (112, 0.165, 0.07), (158, 0.15, 0.066))):
        q = math.radians(a); r = np.array([math.sin(q), -math.cos(q), 0]); o = S(694, 432) + r * (0.074, 0.068, 1); back = 0.35 * max(-math.cos(q), 0)
        P = [o + (0, 0, 0.012), o + r * 0.036 - (0, 0, L * 0.35), o + r * (0.056 + back * 0.08) - (0, -back * 0.05, L * 0.75), o + r * (0.06 + back * 0.1) - (0, -back * 0.07, L)]
        petal(b, f"petal{i}", P, [w * 0.62, w * 0.95, w, w * 0.8, w * 0.12], 0.012, r, leafy, "body", mirror=True, cup=0.12)
    b.add("bodice", tube([S(652, 402, 0), S(655, 432, 0)], [0.03, 0.024]), GREEN, "body", fuse=False)
    # puffed sleeves painted with a swirl of leaves
    c, r = np.array([0.128, -0.012, 0.44]), np.array([0.064, 0.07, 0.078]); V, F = ell(c, r, rot=(0, -14, 0)); D = (V - c) / r; a = np.arctan2(D[:, 0], -D[:, 1]); w = np.sin(3.0 * a + 2.6 * D[:, 2] + 0.9 * np.sin(2.4 * D[:, 2])) - 0.15; k = smoothstep(0.1, 0.24, w * np.interp(np.abs(D[:, 2]), [0.6, 0.95], [1, 0]))[:, None]
    b.add("sleeve", (V, F), None, "arm{s}", tint=srgb(YELLOW) * (1 - k) + srgb(GREEN) * k, fuse=False, mirror=True)
    grain = (GOLDDK, GOLD, GOLDLT); st = dict(fuse=False, mirror=True)
    # two hands folded under the ruff, two held out below, the sleeves' cuffs and a pompom at every joint
    U = [(0.122, -0.072, 0.405), (0.085, -0.13, 0.415), (0.04, -0.176, 0.455), (0.014, -0.196, 0.49)]; b.add("fold", outward(tube(U, [0.0165, 0.0155, 0.0145, 0.009], seg=10, per=4)), LIMB, "arm{s}", **st); puff(b, "foldcuff", [(U[0], 0.031)], "arm{s}", grain, n=14, sub=2, mirror=True)
    W = [(0.14, -0.03, 0.38), (0.15, -0.045, 0.325), (0.175, -0.075, 0.27), (0.2, -0.105, 0.235)]; b.add("lowcuff", outward(tube([(0.135, -0.022, 0.395), (0.145, -0.036, 0.345)], [0.034, 0.03], seg=12)), CREAM, "arm{s}", **st); b.add("low", outward(tube(W, [0.016, 0.016, 0.0145, 0.0105], seg=10, per=4)), LIMB, "arm{s}", **st)
    for i, d in enumerate(((0.9, -0.3, -0.35), (0.2, -0.9, -0.5))):
        d = unit(*d); e = np.array(W[-1]); b.add(f"finger{i}", outward(tube([e - d * 0.006, e + d * 0.02, e + d * 0.038], [0.0105, 0.009, 0.003], seg=8, per=2)), LIMB, "arm{s}", **st)
    # the legs hang, a pompom at the knee and one at the ankle
    K = [(0.052, 0.035, 0.305), (0.056, 0.0, 0.2), (0.074, 0.03, 0.135), (0.088, 0.045, 0.07), (0.094, 0.04, 0.006)]
    b.add("leg", outward(tube(K, [0.02, 0.0165, 0.0165, 0.016, 0.0115], seg=10, per=4)), LIMB, "leg{s}", **st); puff(b, "knees", [(K[1], 0.031), (K[3], 0.03)], "leg{s}", grain, n=14, sub=2, mirror=True)


def add_head(b, tree):
    st = dict(fuse=False, mirror=True)
    # the feelers, bowed forward and out, each with a tuft of pollen
    A = [HC + (0.034, -0.07, 0.088), HC + (0.05, -0.105, 0.155), HC + (0.09, -0.085, 0.222), HC + (0.142, -0.04, 0.262)]; b.add("feeler", outward(tube(A, [0.0165, 0.0135, 0.0125, 0.0125], seg=10, per=6)), OLIVE, "head", **st)
    d = unit(*(np.array(A[3]) - A[2])); puff(b, "feelertuft", [(A[3] + d * 0.012, 0.036), (A[3] + d * 0.044, 0.041), (A[3] + d * 0.078, 0.03)], "head", (GOLDDK, GOLD, GOLDLT), n=16, sub=2, deep=0.4, mirror=True)
    # the circlet
    c, n = HC + (0, 0.008, 0.117), unit(0, -0.22, 1); b.add("circlet", torus(c, n, 0.066, 0.0095, seg=30, rseg=7), "#C9AE74", "head", fuse=False); x, y = np.array([1.0, 0, 0]), np.cross(n, (1.0, 0, 0))
    P = [c + (x * math.sin(q) - y * math.cos(q)) * 0.067 + n * 0.012 for q in np.radians(np.arange(8) * 45 + 22)]
    puff(b, "beads", [(p, 0.0245) for p in P[::2]], "head", (GOLDDK, GOLD, GOLDLT), n=9, sub=2, deep=0.4); puff(b, "pearls", [(p, 0.023) for p in P[1::2]], "head", ("#D8C48C", BLOSSOM, "#F6F0DC"), n=9, sub=2, deep=0.4)
    # a small nose and a cat's smile
    b.add("nose", ell(HC + (0, -0.137, -0.033), (0.01, 0.007, 0.0065), sub=2), "#6E5038", "head", fuse=False, surface="skin")
    for s in (1, -1):
        on_skin(b, f"smile{s}", tree, [HC + (0, -0.14, -0.046), HC + (0.008 * s, -0.138, -0.058), HC + (0.019 * s, -0.13, -0.058), HC + (0.027 * s, -0.12, -0.047)], [0.0035, 0.0042, 0.0042, 0.0015], "#5A4030", "head", n=9)


UP = [(645, 430), (662, 385), (760, 318), (860, 265), (925, 246), (965, 250), (976, 275), (966, 320), (935, 360), (895, 388), (868, 425), (820, 462), (750, 492), (690, 506), (640, 500)]
DN = [(620, 510), (680, 508), (760, 535), (825, 570), (856, 600), (850, 625), (815, 645), (760, 652), (710, 640), (660, 600), (625, 548)]


def add_wings(b):
    g = lambda P, X0, Y0: [(X - X0, Y0 - Y) for X, Y in P]; q = 1.0 / 873
    f = lambda P: g(P, 600, 470)
    clear_wing(b, "wing", np.array([0.075, 0.075, 0.545]), (0.86, 0.5, 0.0), (-0.05, 0.2, 1), q, f(UP), [(f([(642, 440), (668, 384), (770, 314), (860, 268), (935, 249)]), 0.013), (f([(645, 455), (740, 400), (850, 340), (965, 290)]), 0.0072), (f([(645, 468), (740, 430), (850, 385), (945, 345)]), 0.0072), (f([(645, 480), (730, 462), (800, 440), (868, 418)]), 0.0072), (f([(645, 490), (710, 484), (760, 486)]), 0.0065), (f([(770, 314), (800, 340), (830, 350)]), 0.006), (f([(770, 386), (800, 410), (800, 440)]), 0.006), (f([(850, 268), (880, 300), (900, 318)]), 0.006), (f([(850, 385), (862, 405), (868, 420)]), 0.006)],
               [(X - 600, 470 - Y, r) for X, Y, r in ((800, 312, 0.0075), (826, 322, 0.0065), (872, 300, 0.0075), (906, 280, 0.0065), (845, 366, 0.0075), (780, 362, 0.0065), (815, 390, 0.007), (900, 342, 0.0065), (930, 305, 0.007), (740, 372, 0.0065))], "wing{s}")
    f = lambda P: g(P, 590, 520)
    clear_wing(b, "hindwing", np.array([0.07, 0.085, 0.49]), (0.8, 0.6, 0.0), (0.0, 0.25, 1), q, f(DN), [(f([(622, 512), (690, 510), (770, 538), (845, 585)]), 0.011), (f([(625, 520), (710, 548), (780, 580), (850, 610)]), 0.0068), (f([(628, 535), (690, 580), (750, 615), (800, 645)]), 0.0068), (f([(710, 548), (718, 580), (712, 600)]), 0.006), (f([(780, 580), (780, 610), (770, 628)]), 0.006)],
               [(X - 590, 520 - Y, r) for X, Y, r in ((745, 548, 0.0065), (770, 562, 0.007), (735, 588, 0.0065), (806, 590, 0.0065), (760, 598, 0.006))], "wing{s}", thick=0.0095)


EYE = [(-0.86, -0.35), (-0.82, 0.3), (-0.45, 0.78), (0.1, 0.98), (0.66, 0.86), (1.0, 0.45), (0.98, -0.12), (0.7, -0.66), (0.2, -0.96), (-0.35, -0.9)]


def gaze(u, v):
    """The great dark eye: aubergine above, warm gold welling up from below."""
    C = ramp(np.clip((v + 1) / 2, 0, 1), [(0, "#D6A24A"), (0.16, "#A87350"), (0.4, "#5E4152"), (0.7, "#3A2738"), (1, "#2C1D2C")]); k = np.exp(-(np.hypot((u - 0.05) / 0.5, (v + 0.05) / 0.55)) ** 4)[:, None] * 0.7
    return C * (1 - k) + srgb("#241824") * k


def pollenoble(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.4, (0, 0, 0.048))
    add_body(b); tree = b.skin(0.0095)
    add_ruff(b); add_abdomen(b); add_dress(b); add_head(b, tree); add_wings(b)
    b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.03)
    eyes_of(b, tree, HC + (0.07, -0.095, 0.004), (0.68, -0.73, 0.06), (0.046, 0.06), EYE, [(None, gaze, None), (so.oval(0.3, 0.27, (-0.24, 0.42), n=16), "#FFFFFF", None), (so.oval(0.13, 0.11, (0.3, -0.42), n=10), "#F6E7C0", None)], INK, brow=(0.3, 0.34), line=0.17, rim=1.12, fine=0.016)
    k.export(out)


if __name__ == "__main__":
    pollenoble(*args())
