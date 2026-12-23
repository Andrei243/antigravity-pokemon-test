# Vidrut (Carpathia No. 10147) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/vidrut.py -- <the export's Vidrut.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10147-Vidrut.jpg) and its brief (CP-dex-3b-river-and-caves-more.md,
# 147): an otter pup adrift on its back, bent like a boat: a head as big as its belly, raised and turned to whoever looks,
# asleep and smiling over cream cheeks and long whiskers; a smooth grey pebble hugged to the belly in both paws; the hind
# feet up, blue pads to the front; ears that are little blue fins; a thick tail that sweeps up into a fish's blue fin.
#
# The body lies on its skeleton's own line from head to tail with its rear swung toward +X, and is rolled toward the front
# camera, so that belly, stone and feet are seen. The otters' parts are here for vidroar.py (sibling("vidrut")): otter (a
# head), ear_fin, fan (a webbed fin from its edge), whiskers.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

nv = sibling("nevastel")
ly, lu, ie, mu, Pic = nv.ly, nv.lu, nv.ie, nv.mu, nv.Pic
Fur, Frame, loft, lick, mix, tint, build, tuft = nv.Fur, nv.Frame, nv.loft, nv.lick, nv.mix, nv.tint, nv.build, nv.tuft

COAT, COATD, GLOSS, CREAM, CREAMD = "#67524A", "#4E3C36", "#A08D86", "#F0E9CB", "#CFC2A2"
FIN, FINL, FIND, PAD, NOSE, INK = "#7FA3CF", "#A9C4E4", "#5877A4", "#8CA8D6", "#5A453C", "#1C1412"
STONE, STONEL, STONED = "#8F8D86", "#BDB9B0", "#5F5D59"


# ==== the otters' parts ==========================================================================================================
def fan(k, name, apex, edge, n, look, bone, thick, bulge=0.0, share=None, m=9, start=0.04, count=None, surface="skin"):
    """A webbed fin: from its apex out to an edge (places in order), swelling toward n by bulge; look(u along the edge, v out
    from the apex) gives its colours; thick at its root, thin at its edge."""
    E = np.array(edge, float); apex = np.array(apex, float); n = unit(*n)
    if count:
        s = np.linspace(0, len(E) - 1, count); E = np.stack([np.interp(s, np.arange(len(E)), E[:, i]) for i in range(3)], 1)
    q = len(E); vv = np.linspace(start, 1, m); rows = [apex + (E - apex) * v + n * bulge * math.sin(math.pi * min(1, v * 0.9)) for v in vv]
    t = [thick * (1 - 0.72 * v) for v in vv]; V = np.vstack([r + n * a / 2 for r, a in zip(rows, t)] + [r - n * a / 2 for r, a in zip(rows, t)]); o = q * m; i = lambda a, b: a * q + b; F = []
    for a in range(m - 1):
        for b in range(q - 1):
            F += [[i(a, b), i(a, b + 1), i(a + 1, b + 1), i(a + 1, b)], [o + i(a, b), o + i(a + 1, b), o + i(a + 1, b + 1), o + i(a, b + 1)]]
        F += [[i(a, 0), i(a + 1, 0), o + i(a + 1, 0), o + i(a, 0)], [i(a, q - 1), o + i(a, q - 1), o + i(a + 1, q - 1), i(a + 1, q - 1)]]
    for b in range(q - 1):
        F += [[i(0, b), o + i(0, b), o + i(0, b + 1), i(0, b + 1)], [i(m - 1, b), i(m - 1, b + 1), o + i(m - 1, b + 1), o + i(m - 1, b)]]
    u, v = np.meshgrid(np.linspace(0, 1, q), vv, indexing="xy"); C = look(u.ravel(), v.ravel())
    tint(k, name, outward((V, F)), np.vstack([C, C]), bone, share=share, surface=surface)


def ear_fin(k, F, s, bone, root, tip, low, apex, colours, n=(0.25, -1, 0.05), horn=0.2, points=3):
    """An otter's ear that is a fin: a dark horn from root to tip along its upper side, and under it a blue web whose edge
    is drawn into points from tip down to low. In the head's own measures, s its side."""
    m = np.array([s, 1, 1.0]); root, tip, low, apex = (np.array(p, float) for p in (root, tip, low, apex)); coat, fin, light, dark = colours
    bend = root + (tip - root) * 0.55 + np.array([0, 0, 0.1])
    k.add(f"horn{'RL'[s < 0]}", tube([F.at(p * m) for p in (root - (tip - root) * 0.15, bend, tip)], [horn * F.g * 1.3, horn * F.g * 0.85, 0.03 * F.g], seg=14), coat, bone)
    U = np.linspace(0, 1, 8 * points + 1); nn = np.array(n, float) * m; out_ = tip + (low - tip) * U[:, None]; bow = np.sin(U * math.pi)[:, None] * (out_ - apex) * 0.2
    cut = 1 - 0.2 * np.abs(np.sin(U * math.pi * points)) ** 0.8; E = apex + (out_ + bow - apex) * cut[:, None]
    def look(u, v):
        C = mix(np.tile(srgb(fin), (len(u), 1)), light, smoothstep(0.55, 1.0, v) * 0.7); return mix(C, dark, smoothstep(0.86, 0.97, np.abs(np.cos(u * math.pi * points))) * smoothstep(0.2, 0.4, v) * 0.8)
    fan(k, f"web{'RL'[s < 0]}", F.at(apex * m), [F.at(p * m) for p in E], F.way(nn), look, bone, 0.12 * F.g, bulge=0.1 * F.g, m=7)


def otter(F, long=1.0, jaw=1.0):
    """An otter's head, the skull about 1 across: broad and flat above, cheeks that spread low, a deep blunt muzzle."""
    F.add("skull", ell((0, 0.1, 0.06), (1.04, 1.05, 0.88)), COAT)
    F.add("cheek", ell((0.46, -0.2, -0.32), (0.56, 0.7, 0.5)), COAT, both=True)
    F.add("muzzle", loft([((0, -0.45, -0.16), 0.74, 0.5, 0.42), ((0, -0.86 * long, -0.2), 0.52, 0.4, 0.32), ((0, -1.06 * long, -0.22), 0.4, 0.3, 0.26)], (0, 0, 1), sq=2.3), CREAM)
    F.add("lip", ell((0.24, -0.98 * long, -0.38), (0.32, 0.29, 0.25)), CREAM, both=True)
    F.add("chin", ell((0, -0.84 * long, -0.62 * jaw), (0.4, 0.38, 0.24)), CREAM)
    d = lambda V: V * np.stack([1 + 0.28 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)
    F.add("nose", outward(ell((0, -1.27 * long, -0.02), (0.22, 0.13, 0.155), sub=3, deform=d)), NOSE, fuse=False, surface="skin")


def cheeks(q, top=((0, 0.2), (0.14, 0.19), (0.3, 0.02), (0.5, -0.08), (0.72, -0.12), (0.9, -0.24), (1.05, -0.5)), back=0.16, soft=0.03):
    """How far each place of a head (in its own measures) lies on the pale lower face, whose edge climbs between the eyes."""
    a = np.abs(q[:, 0]); z = np.interp(a, [p[0] for p in top], [p[1] for p in top]); hd = inside(np.linalg.norm(q * (0.8, 0.72, 0.85), axis=1) - 1.1, 0.04)
    return smoothstep(soft, -soft, q[:, 2] - z) * smoothstep(soft, -soft, q[:, 1] - back - 0.25 * np.maximum(-q[:, 2] - 0.3, 0)) * hd


def whiskers(F, tree, rows, r=0.026, ink=INK):
    """Long hairs from the lips: rows of (x, z on the face, how it runs, length), the +X side's; both sides."""
    for s in (1, -1):
        for i, (x, z, d, L) in enumerate(rows):
            d = unit(*(np.array(d, float) * (s, 1, 1))); p = F.back(ie.cast(tree, F, x * s, z)[None])[0]; b = np.array([0, 0, -0.16 * L])
            F.add(f"whisker{i}{s}", tube([p - d * 0.05, p + d * L * 0.35, p + d * L * 0.7 + b * 0.35, p + d * L + b], [r, r * 0.95, r * 0.75, r * 0.3], seg=6, per=4), ink, fuse=False)


# ==== Vidrut =====================================================================================================================
# Skeleton: body (0, 0, 0.11), head (0, -0.16, 0.15), arms (+-0.09, -0.1, 0.16), hind legs (+-0.08, 0.12, 0.14), tail (0, 0.2, 0.08).
VOXEL, SMOOTH, ROLL = 0.006, 3, 42
class Boat(Pic):
    """The picture with what lies past the haunches drawn in, or the tail would run out of the game's cell, and all of it
    moved a little toward the head, so that it lies about its own middle."""
    over = Pic.R * -0.012

    def flat(self, px, py, away=0.0):
        return super().flat(px if px < 560 else 560 + (px - 560) * 0.58, py - max(0, px - 700) * 0.12, away) + self.over

    def mid_(self, px, py, x=0.0):
        return super().mid_(px if px < 560 else 560 + (px - 560) * 0.58, py - max(0, px - 700) * 0.12, x) + self.over


PX = Boat(0.00084, 462, 797, yaw=-22)
_c, _s = math.cos(math.radians(ROLL)), math.sin(math.radians(ROLL)); UP = np.array([0, 0, 1.0])
BELLYWAY, ACROSS = UP * _c + PX.side * _s, PX.side * _c - UP * _s                        # which way its belly looks; its near side
TRUNK = [(300, 455, 100, 104), (322, 540, 112, 114), (376, 622, 120, 122), (460, 676, 116, 112), (548, 700, 96, 88), (622, 706, 70, 64)]
TAIL = [(560, 702, 82), (632, 704, 66), (704, 676, 56), (758, 616, 46), (786, 540, 34), (796, 478, 21), (792, 436, 9)]
STONEAT, STONER = PX.flat(446, 514, -0.128), (0.071, 0.05, 0.05)


def add_body(k):
    U = PX.u
    k.add("trunk", loft([(PX.mid_(x, y), w * U, d * U, d * U) for x, y, w, d in TRUNK], tuple(BELLYWAY), side=tuple(ACROSS), seg=30, per=6), COAT, "body")
    k.add("tail", tube([PX.mid_(x, y) for x, y, _ in TAIL], [r * U for *_, r in TAIL], seg=22, per=8), COAT, "tail")
    # hind legs: fat thighs folded, the feet up, soles to the front
    for s, side, th, he, to, aw in ((1, "R", (482, 664), (570, 696), (560, 604), -0.158), (-1, "L", (630, 612), (672, 594), (672, 524), 0.0)):
        a, b, c = PX.flat(*th, aw + 0.035), PX.flat(*he, aw), PX.flat(*to, aw - 0.004); d = unit(*(c - b))
        k.add(f"thigh{side}", tube([PX.flat(th[0] - 18, th[1] + 22, aw + 0.075), a + Pic.A * 0.02, (a + b) / 2 + UP * 0.008 + Pic.A * 0.016, b + Pic.A * 0.012], [0.056, 0.058, 0.046, 0.027], seg=20), COAT, f"hind{side}")
        w = np.cross(d, Pic.A); L = np.linalg.norm(c - b); at = lambda u, v, o=0.0, b=b, d=d, L=L, w=w: b + d * L * u + w * v - Pic.A * o
        k.add(f"sole{side}", loft([(at(-0.08, 0), 0.021, 0.02, 0.02), (at(0.4, 0), 0.0265, 0.019, 0.019), (at(0.9, 0), 0.031, 0.018, 0.018)], tuple(Pic.A), side=tuple(w)), COAT, f"hind{side}")
        for i, v in enumerate((-0.0235, 0.0, 0.0235)):
            q = at(1.12 - 0.1 * abs(i - 1), v); k.add(f"hindtoe{side}{i}", ell(q, (1, 1, 1), deform=lambda V: V @ np.stack([w * 0.0135, -Pic.A * 0.016, d * 0.025])), COAT, f"hind{side}")
        k.__dict__.setdefault("pads", []).append((side, at, d))
    # arms round the stone
    c = STONEAT
    for side, P, R in (("R", [PX.flat(258, 572, -0.085), PX.flat(292, 604, -0.13), PX.flat(346, 578, -0.158), PX.flat(382, 540, -0.168)], [0.047, 0.046, 0.039, 0.028]),
                       ("L", [PX.flat(470, 556, 0.005), PX.flat(504, 522, -0.018), PX.flat(520, 484, -0.058), PX.flat(498, 470, -0.1)], [0.036, 0.034, 0.029, 0.0235])):
        k.add(f"arm{side}", tube(P, R, seg=20), COAT, f"arm{side}")
        hold(k, side, P[-1], unit(*(c + ((-0.02, 0, 0.012) if side == "R" else (0.0, 0, 0.03)) - P[-1])), c)


def hold(k, side, p, f, c):
    """A paw laid on the pebble: a round back and four short fingers that follow its curve."""
    out_ = unit(*(p - c)); up = unit(*(out_ - f * (out_ @ f) - Pic.A * 0.5)); up = unit(*(up - f * (up @ f))); w = np.cross(f, up)
    k.add(f"palm{side}", ell(p + f * 0.008, (0.0275, 0.0275, 0.0275), deform=lambda V: V @ np.stack([f, up * 0.8, w * 1.05])), COAT, f"arm{side}")
    for i, x in enumerate((-0.66, -0.22, 0.22, 0.66)):
        P = [p + w * x * 0.028 + f * 0.012 + up * 0.008, p + w * x * 0.032 + f * 0.033 + up * 0.004, p + w * x * 0.031 + f * 0.047 - up * 0.009]
        k.add(f"finger{side}{i}", tube(P, [0.0098, 0.0102, 0.0085], seg=12, per=4), COAT, f"arm{side}")


def head_frame(k):
    return Frame(k, PX.flat(322, 372, -0.03), 0.108, yaw=46, pitch=2, roll=-15)


def skin(F):
    L = np.array([PX.mid_(x, y) for x, y, *_ in TRUNK]); L = spline(L, n=401); W = np.interp(np.linspace(0, 1, 401), np.linspace(0, 1, 6), [t[2] * PX.u for t in TRUNK]); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    def belly(P):
        j = np.array([np.linalg.norm(p - L, axis=1).argmin() for p in P]); e = P - L[j]; t = j / 400; a = np.arctan2(e @ ACROSS, e @ BELLYWAY)
        wide = np.interp(t, [0, 0.1, 0.25, 0.45, 0.56, 0.64, 0.69], [0.7, 0.95, 1.15, 1.12, 0.95, 0.5, 0.0]); near = smoothstep(1.3, 1.1, np.linalg.norm(e, axis=1) / W[j])
        return smoothstep(0.08, -0.08, np.abs(a - 0.08) - wide * np.where(a < 0, 0.72, 1.0)) * near * smoothstep(0.02, 0.05, t)
    return belly, lambda P, C: mix(C, CREAM, cheeks(F.back(P), top=((0, 0.2), (0.14, 0.19), (0.3, 0.03), (0.5, -0.04), (0.75, -0.06), (1.0, -0.16), (1.2, -0.4)), back=0.08) * smoothstep(-0.95, -0.85, F.back(P)[:, 2]))


def gloss(k, tree, spots):
    """Wet fur: a few pale streaks where the light would lie, on the picture's places (pixels, half length, half width, lean)."""
    for i, (x, y, a, b, lean, pic) in enumerate(spots):
        t = math.radians(lean); d = Pic.A * 0.9848 - UP * 0.1736; h = tree.ray_cast(Vector(pic.flat(x, y) - d * 2), Vector(d))
        if h[0] is None:
            continue
        n = np.array(h[1]); n = n if n @ d < 0 else -n; k.decal(np.array(h[0]), n, (a * pic.u, b * pic.u), GLOSS, up=Pic.R * -math.sin(t) + UP * math.cos(t), eps=0.0018 * (pic.u / 0.00084), rings=4, segs=24)


def arcs(k, F):
    """Asleep and glad: each eye a dark arc, thick in its middle; another for each state."""
    E, N, H = (0.47, -0.8, 0.2), (0.44, -0.9, 0.1), (0.28, 0.21)
    S = [(s, ly.steady(k, F.at(np.array(E) * (s, 1, 1)), F.way(np.array(N) * (s, 1, 1)), F.way((0, 0, 1)), 0.003), F.way(np.array(N) * (s, 1, 1))) for s in (1, -1)]
    skin_, ink = srgb(COAT), srgb(INK)
    def lay(state):
        def look(u, v):
            c = np.tile(skin_, (len(u), 1)); w = np.abs(u) < 0.86; t = np.sqrt(np.maximum(1 - (u / 0.9) ** 2, 0))
            if state in ("Open", "Smile"):
                f, th = -0.45 + (0.72 if state == "Open" else 1.0) * (1 - u * u), 0.24
            elif state == "Shut":
                f, th = 0.35 - 0.7 * (1 - u * u), 0.22
            elif state == "Fierce":
                f, th = 0.62 * u + 0.0, 0.26
            else:
                f, th = np.where(v > 0, 0.5, -0.5) * (u + 0.86) / 1.72, 0.2
            c[w & (np.abs(v - f) < th * (0.45 + 0.55 * t))] = ink
            return c
        for s, p, n in S:
            k.decal(p, n, (H[0] * F.g, H[1] * F.g), lambda a, b, s=s: look(a * s, b), up=F.way((0, 0, 1)), eps=0.0032, rings=18, segs=56)
    k.eye_states(lay)


def add_stone(k):
    a, b = unit(0.94 * PX.R[0], 0.94 * PX.R[1], -0.2), BELLYWAY; c_ = np.cross(a, b); c_ = unit(*c_); b = np.cross(c_, a)
    V, F = ell((0, 0, 0), (1, 1, 1), sub=4); V = V * (1 + 0.04 * np.sin(V[:, :1] * 2.3 + 1) * np.cos(V[:, 1:2] * 2.0)); X = STONEAT + (V * STONER) @ np.stack([a, c_, b])
    C = mix(np.tile(srgb(STONE), (len(V), 1)), STONED, smoothstep(0.1, -0.8, V @ np.array([-0.1, 0.0, 1.0]) + 0.1)); g = X - STONEAT; g = g / np.linalg.norm(g, axis=1, keepdims=True)
    C = mix(C, STONEL, smoothstep(0.93, 0.97, g @ unit(*(-Pic.A * 0.75 + UP * 0.6 - Pic.R * 0.3))))
    tint(k, "stone", outward((X, F)), C, "body", surface="shell")


def add_fins(k, F):
    for s, side in ((1, "R"), (-1, "L")):
        ear_fin(k, F, s, "head", (0.7, 0.2, 0.54), (1.14, 0.04, 0.8), (1.04, 0.0, -0.06), (0.78, 0.06, 0.36), (COAT, FIN, FINL, FIND))
    # the tail's fin: two lobes, brown running out into blue
    E = [(778, 530), (742, 492), (722, 440), (732, 400), (756, 398), (778, 424), (806, 420), (836, 396), (876, 382), (916, 386), (934, 404), (926, 424), (900, 430), (912, 448), (938, 446), (936, 466), (910, 484), (868, 496), (834, 516), (816, 548)]
    tip, web = (560 + 234 * 0.58, 478), lambda x, y: Pic.flat(PX, tip[0] + (x - 822) * 0.74, tip[1] - 14 + (y - 478) * 0.88, 0.116 + 0.016 * math.sin((x - 740) / 60)) + PX.over
    edge = spline([web(x, y) for x, y in E], per=4)
    def look(u, v):
        C = np.tile(srgb(FIN), (len(u), 1)); C = mix(C, FINL, smoothstep(0.72, 1.0, v)); return mix(C, COAT, smoothstep(0.62, 0.16, v))
    fan(k, "fin", web(812, 522), edge, -Pic.A, look, "tail", 0.03, bulge=0.012, m=12)


def swing(P, W, bi):
    """Both paws keep to the stone: most of each arm's swing is the body's."""
    W = W.copy()
    for s in "RL":
        a = bi[f"arm{s}"]; W[:, bi["body"]] += W[:, a] * 0.75; W[:, a] *= 0.25
    return W


def vidrut(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k); otter(F)
    add_fins(k, F); add_stone(k)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    ie.mouth(F, tree, INK, r=0.027, split=0.1, line=((0.0, -0.34), (0.12, -0.46), (0.3, -0.45), (0.46, -0.3)))
    whiskers(F, tree, [(0.5, -0.18, (1, -0.35, 0.22), 0.66), (0.54, -0.28, (1, -0.3, -0.05), 0.74), (0.5, -0.38, (0.9, -0.3, -0.42), 0.66)])
    for side, at, d in k.__dict__.pop("pads"):
        for u, v, a, b in ((0.36, 0.0, 0.0165, 0.02), (1.1, 0.0, 0.0075, 0.0125), (1.0, -0.0235, 0.007, 0.0115), (1.0, 0.0235, 0.007, 0.0115)):
            k.decal(at(u, v), -Pic.A, (a, b), PAD, up=d, eps=0.0016, rings=4, segs=20)
    belly, colour = skin(F); k.paint(belly, CREAM, on=("trunk",))
    gloss(k, tree, [(300, 276, 26, 9, 4, PX), (344, 284, 8, 6, 4, PX)])
    k.weigh = swing
    build(k, colour, voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.03)
    arcs(k, F)
    k.export(out)


if __name__ == "__main__":
    vidrut(*args())
