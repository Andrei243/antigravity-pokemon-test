# Floarsol, the sunflower sun (Carpathia No. 10040), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/floarsol.py -- <the export's Floarsol.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10040-Floarsol.jpg) and its brief (CP-dex-1b, "40. Floarsol: the
# sunflower sun"): a tall sunflower that has taken in so much sun it is one. A golden face, round and calm, dark seeds on its
# brow and cheeks for freckles; two rows of pointed petals round it, gold at their edges and orange in their hearts, a ruff of
# broad green sepals behind; a stem of thick cords twisted round one another that spreads into bent roots, its feet; and two
# great toothed leaves for arms, their edges scorched gold and orange. The licks of heat round its head are a drawn effect
# and are left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

c_ = sibling("clopotel"); w_ = sibling("mumapadura")
v_, u_, m, mix, flat, noise = c_.v_, c_.u_, c_.m, c_.mix, c_.flat, c_.noise
TOWARD, RIGHT, UP, Place, around = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place, c_.around

GOLD, GOLDLT, GOLDDK = "#F6C63F", "#FFE27C", "#DE9429"
PETAL, PETALLT, PETALDK, BACK, BACKDK = "#F48A24", "#FFC93C", "#D4661C", "#EB7722", "#B94E17"
STEM, STEMLT, STEMDK, GROOVE = "#74A548", "#93C062", "#547F37", "#365E29"
LEAF, LEAFDK, RIM, SCORCH = "#6BA341", "#44752E", "#FFC23A", "#DB6420"
SEED, BROW, INK = "#4A3020", "#B65F1E", "#4A2A16"
AT = Place(510, 946, 0.00134)
FACE = unit(*(TOWARD - RIGHT * 0.16 + UP * 0.06))
X = unit(*np.cross(UP, FACE)); Y = np.cross(FACE, X)
O = np.array(AT(513, 320, 34)); R = 103                                   # the face's middle and its radius, in pixels


def head(P):
    n = len(P); return {"head": np.full(n, 0.88), "body": np.full(n, 0.12)}


def on(a, r, out):
    """A place round the face: a its turn from the top toward the picture's right, r how far out and out how far before it, in pixels."""
    a = math.radians(a); return O + ((X * math.sin(a) + Y * math.cos(a)) * r + FACE * out) * AT.U


def add_petals(k):
    rs = np.random.RandomState(6)
    prof = ((0, 0.5), (0.2, 0.84), (0.42, 1.0), (0.6, 0.84), (0.78, 0.5), (0.92, 0.18), (1, 0.02))
    reach = lambda a: 196 + 22 * math.exp(-((a + 180) % 360 - 180) ** 2 / 2600) + 10 * math.sin(math.radians(a)) - 22 * math.exp(-(a % 360 - 180) ** 2 / 3000)
    for row, (n, r0, z0, z1, w, dr, col) in enumerate(((14, 80, 10, 50, 38, 0, (PETAL, PETALLT, PETALDK)), (14, 84, -12, 0, 40, 14, (BACK, PETALLT, BACKDK)))):
        for i in range(n):
            a = 360 * (i + 0.5 * row) / n + rs.uniform(-3, 3); L = reach(a) + dr + rs.uniform(-9, 9); sw = rs.choice([-1, 1]) * rs.uniform(2, 6)
            P = [on(a + s, r0 + (L - r0) * t, z0 + (z1 - z0) * t + 16 * math.sin(math.pi * t)) for t, s in ((0, 0), (0.25, 0), (0.5, 0), (0.75, sw * 0.3), (1, sw))]
            base, lt, dk = col
            def tone(x, b, base=base, lt=lt, dk=dk):
                C = mix(flat(base, len(x)), lt, np.maximum(smoothstep(0.68, 0.88, np.abs(b)), smoothstep(0.78, 1.0, x)) * 0.95); C = mix(C, dk, smoothstep(0.17, 0.06, np.abs(b)) * smoothstep(0.78, 0.5, x) * 0.85); return mix(C, dk, smoothstep(0.24, 0.05, x) * 0.6)
            v_.petal(k, AT, f"petal{row}_{i}", None, FACE, w, tone, "head", share=head, points=P, prof=prof, cup=0.42, na=17, nb=9, thick=6, lining=BACKDK if row else PETALDK, step=(2, 4), under=0.35, surface="leaf")


def add_sepals(k):
    green = lambda a, b: mix(mix(flat(STEM, len(a)), STEMLT, smoothstep(-0.05, 0.12, b) * 0.65), GROOVE, np.maximum(smoothstep(0.12, 0.05, np.abs(b)) * 0.75, smoothstep(0.3, 0.05, a) * 0.6))
    V, F = ell((0, 0, 0), (1, 1, 1), sub=3); W = O + (V[:, :1] * X * 108 + V[:, 1:2] * Y * 108 + (V[:, 2:] * 56 - 34) * FACE) * AT.U; m.tint(k, "back", outward((W, F)), flat(STEMDK, len(V)), "head", share=head, surface="leaf")
    for i, (a, L, w, z) in enumerate(((100, 246, 50, -30), (128, 262, 56, -26), (153, 236, 54, -20), (181, 224, 50, -14), (205, 236, 54, -20), (232, 240, 54, -26), (258, 214, 48, -30), (40, 200, 50, -40), (0, 196, 50, -42), (320, 200, 50, -40), (285, 196, 46, -40), (70, 210, 50, -40))):
        P = [on(a, 30, -70), on(a, 90, -64), on(a, 90 + (L - 90) * 0.55, z - 22), on(a, L, z - 34)]
        v_.petal(k, AT, f"sepal{i}", None, FACE, w, green, "head", share=head, points=P, prof=((0, 0.5), (0.35, 0.95), (0.6, 1.0), (0.82, 0.62), (0.95, 0.22), (1, 0.03)), cup=0.3, na=16, nb=9, thick=7, lining=STEMDK, step=(3, 4), under=0.5, surface="leaf")


    pale = lambda a, b: mix(mix(flat(STEM, len(a)), STEMLT, smoothstep(0.45, 0.85, np.abs(b)) * 0.9), GROOVE, np.maximum(smoothstep(0.12, 0.05, np.abs(b)) * 0.8, smoothstep(0.35, 0.05, a) * 0.5))
    for i, a in enumerate((8, 58, 106, 150, 210, 254, 306)):                                                                # a second, smaller ruff over the first, seen from behind
        v_.petal(k, AT, f"calyx{i}", None, -FACE, 44, pale, "head", share=head, points=[on(a, 24, -92), on(a, 70, -88), on(a, 112, -76), on(a, 150, -80)], prof=((0, 0.5), (0.35, 0.95), (0.6, 1.0), (0.82, 0.62), (0.95, 0.22), (1, 0.03)), cup=0.25, na=14, nb=9, thick=6, lining=STEMDK, step=(3, 4), under=0.4, surface="leaf")


def add_face(k):
    U = AT.U; V, F = ell((0, 0, 0), (1, 1, 1), sub=5); W = O + (V[:, :1] * X * R + V[:, 1:2] * Y * R + V[:, 2:] * FACE * 74) * U; d = np.hypot(V[:, 0] + 0.3, V[:, 1] - 0.42); C = mix(flat(GOLD, len(V)), GOLDLT, smoothstep(0.75, 0.1, d) * 0.7); C = mix(C, GOLDDK, smoothstep(0.62, 1.05, np.hypot(V[:, 0], V[:, 1])) * smoothstep(0.35, -0.6, V[:, 1] - V[:, 0] * 0.6) * 0.75); S = outward((W, F)); m.tint(k, "face", S, C, "head", share=head, surface="skin"); tree = m.tree_of(S); at = AT
    P = [on(a, R + 1, 6) for a in np.linspace(0, 360, 61)]; u_.cord_of(k, "ring", np.array(P), 9 * U, "#B4631D", "head", share=head, surface="leaf", ends=1)
    for i, (x, y, w, h, t) in enumerate(((521, 247, 9, 13, 24), (481, 262, 7, 10, -14), (433, 338, 11, 7.5, 6), (446, 358, 9, 6.5, -20), (582, 334, 11, 7.5, -14), (567, 356, 9, 6.5, 24), (556, 266, 6, 8, 30))):
        c_.stamp(k, tree, at, f"seed{i}", c_.oval((x, y), (w, h), 18, t), SEED, "head", centre=(x, y), rings=2, share=head)
    c_.brush(k, tree, at, "smile", [(458, 356), (473, 367), (497, 371), (521, 366), (537, 352)], (2.2, 4.2, 4.6, 4.2, 2.2), INK, "head", share=head); c_.brush(k, tree, at, "nose", [(486, 338), (493, 342), (500, 338)], (1.6, 3, 1.6), GOLDDK, "head", share=head)
    for i, L in enumerate(([(434, 292), (446, 280), (462, 277), (473, 281)], [(526, 279), (540, 273), (556, 275), (567, 286)])):
        c_.brush(k, tree, at, f"brow{i}", L, (2, 5.5, 5.5, 2.5), BROW, "head", share=head)
    return tree


def add_stem(k):
    U = AT.U; A = [(528, 470, -22), (524, 530, -8), (512, 600, 0), (498, 680, 4), (498, 760, 2), (504, 826, 0)]; r = [42, 50, 60, 72, 82, 100]; P = spline(AT.line(A), n=41); q = np.linspace(0, 1, 41); W = np.interp(q, np.linspace(0, 1, 6), r)
    lean = lambda V: (lambda py: (lambda g, h: {"root": (1 - g), "body": g * (1 - h), "head": g * h})(smoothstep(905, 700, py), smoothstep(610, 450, py) * 0.88))(AT.back(V)[1])
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.9 + q * 2 * math.pi * 0.92; c = P + (np.cos(a)[:, None] * RIGHT + np.sin(a)[:, None] * TOWARD) * (W * 0.5 * U)[:, None]; k.add(f"cord{i}", tube(c[::2], (W * 0.56 * U)[::2], seg=16, per=3), STEM, "body", surface="leaf")
    k.add("neck", tube(AT.line([(526, 500, -14), (520, 430, -36), (514, 370, -44)]), np.array([38, 38, 44]) * U, seg=14, per=5), STEM, "body", surface="leaf")
    for i, (L, r) in enumerate((([(474, 760, 14), (420, 822, 26), (374, 858, 36), (338, 862, 40), (304, 872, 42)], (50, 38, 27, 21, 12)), ([(480, 756, 34), (436, 840, 82), (398, 880, 104), (362, 886, 114), (334, 911, 122)], (52, 42, 30, 24, 14)), ([(522, 756, 36), (556, 836, 84), (596, 872, 104), (616, 890, 116), (632, 918, 126)], (54, 46, 34, 27, 16)),
                                 ([(532, 760, 6), (600, 818, 10), (652, 842, 14), (700, 852, 16), (742, 872, 18)], (52, 40, 29, 22, 13)), ([(530, 780, -44), (590, 822, -84), (634, 854, -104), (668, 884, -114)], (44, 32, 23, 11)), ([(478, 780, -44), (430, 824, -88), (404, 860, -108), (380, 884, -126)], (44, 32, 23, 11)))):
        b = "legL" if L[-1][0] < 510 else "legR"; k.add(f"root{i}", tube(AT.line(L), np.array(r) * U, seg=16, per=7), STEM, b, surface="leaf")
    def weigh(P, W, bi):
        w = lean(P); legs = W[:, bi["legL"]] + W[:, bi["legR"]]; legs = legs / np.maximum(W.sum(1), 1e-9) * 0.75; N = np.zeros_like(W); t = np.maximum(W[:, bi["legL"]] + W[:, bi["legR"]], 1e-9)
        for b in ("legL", "legR"): N[:, bi[b]] = legs * W[:, bi[b]] / t
        for b in w: N[:, bi[b]] += (1 - legs) * w[b]
        return N
    k.weigh = weigh


def add_leaves(k):
    """The two great leaves that are its arms, toothed and scorched at the edge."""
    teeth = lambda A, B: 1 - 0.19 * (((A * 5.6 + 0.18 * (B > 0)) % 1.0)) ** 1.3 * smoothstep(0.55, 0.95, np.abs(B)) * smoothstep(0.08, 0.2, A) * smoothstep(1.0, 0.93, A)
    def tone(a, b):
        C = mix(flat(LEAF, len(a)), STEMLT, smoothstep(-0.05, 0.1, b) * 0.5); r = np.abs((((a - np.abs(b) * 0.2) * 5.2) % 1) - 0.5); C = mix(C, LEAFDK, smoothstep(0.14, 0.06, r) * (np.abs(b) < 0.66) * smoothstep(0.1, 0.2, a) * 0.8); C = mix(C, LEAFDK, smoothstep(0.1, 0.045, np.abs(b)) * smoothstep(1.0, 0.8, a) * 0.95)
        e = np.maximum(np.abs(b), smoothstep(0.7, 1.05, a) * 0.98) * smoothstep(0.05, 0.22, a) + 0.05 * np.sin(a * 23); C = mix(C, RIM, smoothstep(0.7, 0.8, e)); return mix(C, SCORCH, smoothstep(0.9, 0.96, e))
    prof = ((0, 0.12), (0.12, 0.42), (0.3, 0.92), (0.48, 1.0), (0.68, 0.8), (0.86, 0.44), (0.96, 0.15), (1, 0.03))
    for b, stalk, L, w in (("armL", [(480, 566, 20), (450, 574, 44), (420, 572, 60), (396, 562, 66)], [(414, 566, 62), (352, 540, 78), (290, 518, 88), (222, 520, 92), (162, 556, 92)], 80), ("armR", [(526, 584, 26), (552, 566, 48), (580, 560, 62), (604, 570, 68)], [(590, 562, 66), (642, 592, 80), (714, 648, 92), (788, 706, 98), (858, 738, 100)], 94)):
        x0, x1 = (470, 380) if b == "armL" else (540, 630); share = lambda P, b=b, x0=x0, x1=x1: (lambda q: {b: q, "body": 1 - q})(0.9 * smoothstep(x0, x1, AT.back(P)[0]) + 0.05)
        V, F = outward(tube(AT.line(stalk), np.array([24, 17, 14, 11]) * AT.U, seg=12, per=6)); m.tint(k, "stalk" + b, (V, F), flat(STEM, len(V)), b, share=share, surface="leaf")
        v_.petal(k, AT, "leaf" + b, L, TOWARD + UP * 0.32, w, tone, b, share=share, prof=prof, cup=0.22, edge=teeth, na=62, nb=19, thick=8, lining=LEAFDK, step=(3, 3), under=0.75, wave=0.05, surface="leaf")


def look(u, v):
    C = flat("#FFFBEA", len(u)); q = np.hypot((u - 0.02) / 0.72, (v + 0.02) / 0.84) < 1; C[q] = mix(flat("#7A4520", int(q.sum())), "#C27A34", smoothstep(0.1, -0.8, v[q])); C[np.hypot((u - 0.02) / 0.38, v / 0.46) < 1] = srgb("#33190C"); C[np.hypot((u + 0.2) / 0.25, (v - 0.36) / 0.25) < 1] = (1, 1, 1); C[(np.hypot(u, v) > 0.8) & (v > 0.05)] = srgb(INK); C[(np.hypot(u, v) > 0.92)] = srgb("#8A5526"); return C


def floarsol(src, out):
    k = Kit(src, coat="leaf"); add_stem(k); add_sepals(k); add_petals(k); tree = add_face(k); add_leaves(k)
    def skin(P, C):
        h, N = w_.relief(P, k.surfaces[k.name][1]); C = mix(flat(STEM, len(P)), STEMLT, smoothstep(0.001, 0.006, h) * 0.75); C = mix(C, STEMDK, smoothstep(0.3, 0.9, N @ RIGHT) * 0.45); return mix(C, GROOVE, smoothstep(-0.001, -0.005, h) * 0.95)
    u_.build(k, skin, voxel=0.0085, smooth=2, band=0.01, wband=0.05)
    c_.round_eyes(k, tree, AT, ((455, 315), (543, 312)), (20, 25), look, "#F3C04A", INK, "head", line=0.16, share=head)
    k.export(out)


if __name__ == "__main__":
    floarsol(*args())
