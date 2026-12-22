# Proteu (Carpathia No. 10169, Water/Psychic), the blind salamander of the caves, sculpted from nothing on the skeleton and
# clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/proteu.py -- <the export's Proteu.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10169-Proteu.jpg) and its brief (CP-dex-3b, "169"): one long soft
# body as pale and pink as the inside of a shell, swimming: up the neck to a broad blind head with a quiet smile, down into
# a deep bend, over a wide arch, round and back again on a finned tail; three red gills like ferns a side on pink stalks;
# four legs no bigger than a hand's fingers. It has no eyes: every eye state is the same smooth skin. The rings of its mind
# drawn round the head are an effect and are left out.
#
# The picture is laid on what the game's front camera sees, mirrored since it faces right; its length runs away from that
# camera as the export's chain does (head before, tail behind), which neither camera's picture shows. The body is one fused
# skin hung along the chain (Cord.weigh), the fins and gills loose. Drawn a unit high, made to size at the end.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

y = sibling("serpel")
b = y.b
SEEN, UPZ = b.SEEN, b.UPZ

PINK, LIGHT, SHADE, FIN, FINLIT = "#EFBDBB", "#F9D8D8", "#D59A9F", "#D8959C", "#E6AFB3"
SMILE, RED, REDLIT, REDDARK = "#8C4650", "#E23B49", "#F4707A", "#B82536"
SIZE = 0.5
y.OFF = (0.03, -0.02)


def at(px, z, e):
    """A place of the picture, mirrored: its px across, its height off the ground (units), its depth toward the camera."""
    return y.at(1024 - px, 722 - 800 * (z + 0.017), e)


# from the tip of its tail to its head: px across the picture, height, half as thick (px), depth
P = [(520, 0.048, 6, 0.17), (478, 0.054, 14, 0.135), (420, 0.06, 22, 0.085), (350, 0.066, 29, 0.03), (270, 0.074, 34, -0.045), (190, 0.088, 38, -0.14), (136, 0.128, 42, -0.25), (119, 0.195, 46, -0.335), (150, 0.27, 51, -0.35), (215, 0.318, 55, -0.31),
     (300, 0.333, 57, -0.225), (390, 0.31, 58, -0.12), (480, 0.252, 58, -0.005), (570, 0.187, 58, 0.105), (660, 0.142, 59, 0.22), (725, 0.158, 60, 0.31), (750, 0.228, 59, 0.365), (737, 0.312, 58, 0.385), (716, 0.4, 59, 0.395), (716, 0.48, 57, 0.4), (745, 0.535, 50, 0.41)]
UP = {0: (0, 1, 0.1), 3.6: (0, 1, 0), 5.6: (0.35, 1, -0.2), 6.8: (0.7, 0.8, -0.35), 8.2: (0.45, 1, -0.2), 10: (0, 1, 0), 14: (0.2, 1, -0.2), 16: (0.8, 0.5, -0.5), 19: (0.9, 0.2, -0.4), 20: (0.8, 0.6, -0.4)}
STOPS = [(-17.0, "tail"), (7.2, "body"), (10.3, "seg1"), (12.8, "seg2"), (15.0, "seg3"), (17.6, "seg4"), (19.8, "head")]
CORD = b.Cord([at(x, z, e) for x, z, _, e in P], [r / 748 for _, _, r, _ in P], {q: SEEN(*v) for q, v in UP.items()}, STOPS)


def leg(k, name, bone, K, side, out_, turn):
    """A tiny leg off the flank at K, its foot turned out, four toes."""
    p, d = CORD.on(K, 118 * side); t = CORD.at(K)[1]; o = unit(*(d * 0.55 + UPZ * -0.8 + np.array(out_)))
    a, f = p - d * 0.012, p + o * 0.074; f1 = unit(*(o * 0.45 + t * turn * 0.75 + d * 0.35))
    k.add(name, tube([a, p + o * 0.034 + t * 0.006, f], [0.027, 0.021, 0.0195], seg=12), PINK, bone)
    k.add(name + "foot", ell(f + f1 * 0.008, (0.022, 0.022, 0.017)), PINK, bone)
    s = unit(*np.cross(f1, d if abs(f1 @ d) < 0.9 else UPZ))
    for i, q in enumerate((-63, -21, 21, 63)):
        q = math.radians(q); w = f1 * math.cos(q) + s * math.sin(q)
        k.add(f"{name}toe{i}", tube([f + w * 0.012, f + w * 0.034, f + w * (0.058 if i in (1, 2) else 0.051)], [0.0125, 0.0112, 0.0105], seg=9, per=3), PINK, bone)


def along(rows):
    """The way a row of a ribbon passes to the next: along its hem."""
    H = np.array([c + d * hi for _, c, d, hi, _ in rows]); return [unit(*g) for g in np.gradient(H, axis=0)]


def ribbon(k):
    """The fin that runs down its back from the arch, round the tip of the tail and a little way back beneath."""
    rows = []
    for q in list(np.linspace(11.6, 0.0, 44)):
        c, t, u, _, r = CORD.at(q); h = np.interp(q, [0, 1.5, 5, 9, 11.6], [0.036, 0.04, 0.03, 0.02, -0.004]); rows.append((q, c, u, r + h, r * 0.4))
    c, t, u, _, r = CORD.at(0.0)
    for a in (12, 26, 42, 60, 75, 86, 94, 105, 120, 138, 154, 168): w = math.radians(a); rows.append((0.0, c, unit(*(u * math.cos(w) - t * math.sin(w))), r + np.interp(a, [0, 42, 75, 90, 105, 138, 180], [0.036, 0.042, 0.064, 0.086, 0.064, 0.038, 0.03]), r * 0.4))
    for q in np.linspace(0.0, 6.4, 15):
        c, t, u, _, r = CORD.at(q); rows.append((q, c, -u, r + np.interp(q, [0, 2, 4.5, 6.4], [0.03, 0.028, 0.016, -0.005]), r * 0.4))
    prof = [(0.0, 0.0075), (0.45, 0.0062), (0.78, 0.0042), (0.95, 0.0026), (1.0, 0.0)]; prof = prof + [(q, -z) for q, z in prof[-2::-1]]; m = len(prof)
    V = np.array([[c + d * (lo + (hi - lo) * q) + unit(*np.cross(d, g)) * z for q, z in prof] for (_, c, d, hi, lo), g in zip(rows, along(rows))]).reshape(-1, 3); n = len(rows)
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    C = np.tile(b.ramp(np.array([q for q, _ in prof]), [(0, SHADE), (0.4, FIN), (0.8, FIN), (1, FINLIT)]), (n, 1)); w = CORD.share(np.repeat([r[0] for r in rows], m))
    b.tint(k, "ribbon", outward((V, F)), C, "tail", share=lambda V: w, surface="skin")


def finely(p):
    """A loose piece's shares laid on again as they are: the build rounds them to twentieths, and so long a tail shows it."""
    import bpy
    w = p["share"](p["V"])
    ob = next(o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > len(p["V"])); tree = KDTree(len(ob.data.vertices))
    for v in ob.data.vertices: tree.insert(v.co, v.index)
    tree.balance()
    for i, q in enumerate(p["V"]):
        for _, j, _ in tree.find_range(Vector(q), 1e-5):
            for bone, s in w.items(): ob.vertex_groups[bone].add([j], float(s[i]), "REPLACE")


def gill(k, f, n, pts, r, l, seed):
    """A gill: a pink stalk along pts (places of the enlarged picture, and how far aside) and red fronds all down both its
    sides, over a leaf of the same red; one a side."""
    for s in (1, -1):
        rs = np.random.RandomState(seed); Q = [f.h(f.own(-x, z, q) * (s, 1, 1)) for x, z, q in pts]; C = spline(Q, n=41); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        X = f.h.way((s * 0.55, -0.75, 0.25))                                                    # the way its broad face looks
        S, t, _ = b.tress(list(C[5::6]), [r * 0.8, r * 1.5, r * 1.6, r * 1.45, r * 1.1, 0.0012], X, 0.34, seg=9, per=2)
        b.tint(k, f"leaf{n}{s}", S, b.ramp(t, [(0, REDDARK), (0.4, RED), (1, RED)]), "head", surface="skin")
        S, t, _ = b.tress(list(C[0:33:4] + X * r * 0.32), [r * 1.05, r * 0.82, r * 0.66, r * 0.5, r * 0.32, 0.001], X, 0.8, seg=9, per=2)
        b.tint(k, f"stalk{n}{s}", S, b.ramp(t, [(0, PINK), (0.55, LIGHT), (1, SHADE)]), "head", surface="skin")
        V, F, W = [], [], []
        for i, q in enumerate(np.linspace(0.16, 1.0, 15)):
            j = int(q * 40); side = np.cross(T[j], X); side /= np.linalg.norm(side)
            for g in (1, -1) if i < 14 else (0,):
                L = l * np.interp(q, [0.16, 0.4, 0.75, 1], [0.75, 1.1, 1.0, 0.8]) * (0.78 + 0.44 * rs.rand()); d = unit(*(T[j] * (0.62 + 0.25 * rs.rand()) + side * g * 0.85 + X * 0.24 * (rs.rand() - 0.4)))
                p0 = C[j] + side * g * r * 0.35; bend = T[j] * L * 0.16
                fr = tube([p0, p0 + d * L * 0.55, p0 + d * L + bend], [r * 0.44, r * 0.42, r * 0.2], seg=6, per=2); o = len(V); V.extend(fr[0]); F.extend([[z + o for z in q_] for q_ in fr[1]]); W.extend(np.linalg.norm(np.array(fr[0]) - p0, axis=1) / L)
        b.tint(k, f"frond{n}{s}", outward((np.array(V), F)), b.ramp(np.array(W), [(0, REDDARK), (0.35, RED), (1, REDLIT)]), "head", surface="skin")


def proteu(src, out):
    k = Kit(src, coat="skin")
    for i, (a, z, bone) in enumerate(((0, 5.2, "tail"), (5.0, 8.9, "body"), (8.7, 11.7, "seg1"), (11.5, 14.0, "seg2"), (13.8, 16.4, "seg3"), (16.2, 18.9, "seg4"), (18.7, 20, "head"))):
        k.add(f"run{i}", CORD.tube(a, z, seg=22), PINK, bone)
    runs = [f"run{i}" for i in range(7)]
    k.paint(lambda P_: 0.75 * smoothstep(118, 168, np.abs(CORD.near(P_)[1])), SHADE, on=runs)
    k.paint(lambda P_: (lambda j, a, _: 0.8 * smoothstep(20, 6, np.abs(a + 38)) * smoothstep(2, 4, CORD.k[j]) * smoothstep(19, 17, CORD.k[j]))(*CORD.near(P_)), LIGHT, on=runs)
    f = y.Face(at(790, (722 - 292) / 800 + 0.03, 0.44), 512, 160 - 24, -30, -5); h = f.h
    k.add("skull", h.put(b.loft([((0, q, z), w, lo, hi) for q, w, z, lo, hi in ((-0.15, 0.056, -0.012, 0.04, 0.044), (-0.13, 0.08, -0.009, 0.054, 0.064), (-0.092, 0.098, -0.004, 0.067, 0.083), (-0.04, 0.108, 0, 0.075, 0.094), (0.02, 0.108, 0, 0.079, 0.099), (0.07, 0.096, 0, 0.077, 0.088), (0.112, 0.072, -0.008, 0.062, 0.062))], UPZ, sq=2.1, seg=28)), PINK, "head")
    k.paint(lambda P_: (lambda q: 0.9 * inside(np.hypot((q[:, 0] - 0.02) / 0.062, (q[:, 1] + 0.035) / 0.05) * 0.05 - 0.05, 0.012) * (q[:, 2] > 0.03))((P_ - h.c) @ h.M), LIGHT, on=["skull"])
    J = np.array([(0, 0.004, -0.026), (0, -0.012, -0.038), (0, -0.045, -0.043), (0, -0.08, -0.036), (0, -0.112, -0.028), (0, -0.14, -0.026), (0, -0.162, -0.028)])      # how its mouth runs, seen from the side
    def chin(P_):
        q = (P_ - h.c) @ h.M; o = np.argsort(J[:, 1]); return 0.75 * smoothstep(0.0, 0.03, np.interp(q[:, 1], J[o, 1], J[o, 2]) - q[:, 2] - 0.004)
    k.paint(chin, SHADE, on=["skull"])
    for s, w in ((1, "R"), (-1, "L")):
        leg(k, "fore" + w, "leg" + w, 14.6, s, (0, 0, -0.1), 0.6); leg(k, "hind" + w, "hind" + w, 10.4, s, (0, 0, -0.1), -0.7)
    tree = b.surface_of(k, 0.0085, 4)
    for s in (1, -1):
        L = spline([(0, q, z) for _, q, z in J], n=30); L = L[L[:, 1] > -0.166]
        k.add(f"smile{s}", outward(tube([y.skin_at(f, tree, p, 0.0, s) for p in L], np.interp(np.linspace(0, 1, len(L)), [0, 0.12, 0.8, 1], [0.001, 0.0044, 0.0044, 0.0036]), seg=7, per=1)), SMILE, "head", fuse=False)
    gill(k, f, 1, [(650, 325, 0.06), (520, 290, 0.115), (430, 250, 0.14), (330, 185, 0.155), (255, 100, 0.165)], 0.0165, 0.044, 1691)
    gill(k, f, 2, [(640, 395, 0.066), (500, 400, 0.125), (380, 405, 0.155), (240, 385, 0.175), (110, 352, 0.185)], 0.0175, 0.045, 1692)
    gill(k, f, 3, [(650, 450, 0.06), (520, 520, 0.115), (440, 565, 0.135), (350, 585, 0.15), (290, 592, 0.158)], 0.015, 0.037, 1693)
    ribbon(k)
    # its joints lie off this pose: the chain carries the length, and a leg takes a third of its own bone's swing
    line = CORD.weigh(["tail", "body", "seg1", "seg2", "seg3", "seg4"])
    def weigh(P_, W, bi):
        W = W.copy()
        for n in ("legL", "legR", "hindL", "hindR"): q = W[:, bi[n]] * 0.65; W[:, bi[n]] -= q; W[:, bi["seg2"]] += q
        return line(P_, W, bi)
    k.weigh = weigh
    fin = next(q for q in k.parts if q["name"] == "ribbon"); b.build(k, voxel=0.0085, smooth=4, band=0.008, wband=0.03); finely(fin)
    # no eyes: a patch of its own skin, the same in every state
    n = h.way((0.8, -0.5, 0.3)); p = b.steady(k, h((0.095, -0.05, 0.03)), n, reach=0.0025)
    k.eye_states(lambda state: k.decal(p, n, (0.02, 0.02), PINK, eps=0.0008, rings=8, segs=32))
    y.stilled(k, 0.38)                                                                      # its head within the game's cell all through its idle
    y.at_size(k, SIZE); k.export(out)


if __name__ == "__main__":
    proteu(*args())
