# Rollocupine (No. 2777 of our own) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), the second time (2026-12-27):
#   blender --background --factory-startup --python sculpts/rollocupine.py -- <the export's Rollocupine.glb> <out.glb>
# From our drawing and its three views, measured in shares of the height: a ball of steel (0.50 wide, 0.55 high) of grey
# and slate panels in a riveted bowl, on four stub feet; a small bear-like steel face (0.28 wide) with little black eyes,
# in the middle of a ruff of broad blunt paddles banded in yellow, the greatest standing up from its brow; bold blunt
# cones in rows over the whole of its back; two jointed tails; and on its back the lightning rod (0.4 of the height),
# grey sleeves with lit yellow rings between them over a slate collar, a needle at its tip.
# Joints: body (0, 0, 0.169), arm (0.091, -0.091, 0.136), leg (0.058, -0.026, 0.065): the forefeet follow arm and the
# hind ones leg, both in part. No head bone: face, ruff and ears are on body, so nothing slides.
# Importable: spine (a blunt spine of any section along a line, a colour a ring, its bands crisp).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, axes, outward, sibling, args

Bird = sibling("glacirune").Bird; cutout = sibling("totemsight").cutout; so = sibling("somnarna")
states = sibling("raitenko").states; eased = sibling("mephitarch").eased; seen = sibling("dryadeon").seen

GREY, GREYL, GREYD = "#8E979E", "#A5AEB4", "#717B83"
SLATE, SLATEL, SLATED = "#4E5C68", "#5F6E7A", "#394550"
YELLOW, LIT, INK, SEAM, NOSE = "#F4CC16", "#FFDC2E", "#17181C", "#333D46", "#2E2B2B"
VOXEL = 0.0056
C, R = np.array([0, 0.004, 0.204]), np.array([0.161, 0.155, 0.178])                         # the ball
HC, HR = np.array([0, -0.212, 0.208]), np.array([0.092, 0.07, 0.083])                       # the face
GORES = (math.radians(80), math.radians(131))
FEET = (("arm", 0.086, -0.084, 0.037), ("leg", 0.083, 0.082, 0.036))


def spine(p, d, rows, face=None, flat=1.0, square=2.0, seg=16, aside=1.0):
    """
    A blunt solid from p along d: rows are (distance along d, radius, colour), its broad side toward face, flat its
    thickness as a share of its width, square its section's corners (2 round). Two rows at one place with two colours
    make a crisp edge. Gives the shape and a colour a point.
    """
    p, d = np.array(p, float), unit(*d)
    if face is None:
        f = axes(d)[0]
    else:
        f = np.array(face, float); f = unit(*(f - d * (f @ d)))
    s = np.cross(d, f); a = 2 * math.pi * (np.arange(seg) + 0.5) / seg; e = 2 / square
    X, Y = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e * aside, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e * flat
    V = [p + d * g + r * (X[:, None] * s + Y[:, None] * f) for g, r, _ in rows]; T = [np.tile(srgb(c), (seg, 1)) for *_, c in rows]; n = len(rows)
    F = [[i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j] for i in range(n - 1) if rows[i][:2] != rows[i + 1][:2] for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, n * seg - seg + j, n * seg - seg + (j + 1) % seg] for j in range(seg)]
    V = np.vstack(V + [[p + d * rows[0][0]], [p + d * rows[-1][0]]]); T = np.vstack(T + [T[0][:1], T[-1][:1]])
    return outward((V, F)), T


def quill(L, r0, r1, root, band=None, tip=None, sink=0.03, at=(0.56, 0.76)):
    """The rows of a quill: a taper from r0 to r1 with a rounded end; band: a yellow ring there, tip the colour past it."""
    r = lambda g: r0 + (r1 - r0) * g
    T = [(-sink, r0 * 1.02, root)]
    if band:
        T += [(at[0] * L, r(at[0]), root), (at[0] * L, r(at[0]), band), (at[1] * L, r(at[1]), band), (at[1] * L, r(at[1]), tip)]
    c = tip if band else root
    return T + [(L - r1 * q, r1 * w, c) for q, w in ((0.75, 1.0), (0.4, 0.93), (0.14, 0.74), (0.02, 0.44))]


def ball(a, e, lift=0.0):
    """The place of the ball at the angle a round from the front and e above its middle (degrees), and its normal."""
    a, e = math.radians(a), math.radians(e); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    p = C + d / math.sqrt(((d / R) ** 2).sum()); n = unit(*((p - C) / R ** 2)); return p + n * lift, n


def rim(a):
    """How high the bowl stands at the angle a from the front: low at the sides, up before and in a peak behind."""
    c = np.cos(a); return 0.093 + 0.04 * np.clip(c, 0, 1) ** 1.5 + 0.052 * np.clip(-c, 0, 1) ** 2.4


def add_body(k):
    k.add("ball", ell(C, R, sub=5), GREY, "body")
    k.add("head", ell(HC, HR), GREY, "body")
    k.add("neck", tube([HC + (0, 0.02, 0), (0, -0.12, 0.206)], [0.075, 0.1], seg=20), SLATE, "body")
    k.add("snout", ell(HC + (0, -0.058, -0.024), (0.04, 0.034, 0.03)), GREY, "body")
    k.add("jowl", ell(HC + (0, -0.03, -0.044), (0.056, 0.04, 0.033)), GREY, "body")
    for nm, x, y, r in FEET:
        for s, side in ((1, "R"), (-1, "L")):
            k.add(f"{nm}shin{side}", tube([(x * s, y, 0.082), (x * s * 1.05, y - 0.006, 0.034)], [r, r * 0.96], seg=18), GREY, nm + side)
            k.add(f"{nm}foot{side}", ell((x * s * 1.06, y - 0.014, 0.019), (r * 1.08, r * 1.12, 0.0195)), GREY, nm + side)
    lon = lambda P: np.arctan2(np.abs(P[:, 0]), -(P[:, 1] - C[1]))
    k.paint(lambda P: inside(np.abs(lon(P) - sum(GORES) / 2) - (GORES[1] - GORES[0]) / 2, 0.012), SLATE, on=["ball"])
    k.paint(lambda P: 0.55 * smoothstep(0.01, 0.075, P[:, 2] - HC[2]), GREYL, on=["head"])
    k.paint(lambda P: 0.5 * inside(P[:, 2] - 0.03, 0.02), GREYD, on=["arm", "leg"])


def add_shell(b):
    """The bowl the ball sits in, its rivets, and the seams of the ball's panels."""
    n = 96; A = 2 * math.pi * np.arange(n) / n; Z = rim(A)
    def ring(z, g):
        q = np.sqrt(np.clip(1 - ((z - C[2]) / R[2]) ** 2, 0, 1)); return np.stack([np.sin(A) * (R[0] * q + g), C[1] - np.cos(A) * (R[1] * q + g), z + 0 * A], 1)
    rows = [ring(Z + 0.002, -0.01), ring(Z + 0.002, 0.005), ring(Z - 0.001, 0.009), ring(Z - 0.006, 0.0105)] + [ring(Z * (1 - t) + 0.031 * t, 0.0105 * (1 - 0.3 * t)) for t in (0.2, 0.4, 0.6, 0.8, 0.93, 1.0)]
    tones = [SLATEL, SLATEL, SLATEL] + [SLATE] * 3 + [SLATE, SLATED, SLATED, SLATED]; m = len(rows)
    V = np.vstack(rows + [[C - (0, 0, 0.1)], [(0, C[1], 0.03)]]); F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(m - 1) for j in range(n)]
    F += [[m * n, (j + 1) % n, j] for j in range(n)] + [[m * n + 1, m * n - n + j, m * n - n + (j + 1) % n] for j in range(n)]
    b.add("bowl", outward((V, F)), None, "body", tint=np.vstack([np.tile(srgb(t), (n, 1)) for t in tones] + [srgb(SLATE)[None], srgb(SLATED)[None]]), fuse=False)
    for i, a in enumerate((82, 98, 150, 210, 262, 278)):
        a = math.radians(a); z = float(rim(np.array(a))) - 0.023; q = math.sqrt(1 - ((z - C[2]) / R[2]) ** 2)
        b.add(f"rivet{i}", outward(ell((math.sin(a) * (R[0] * q + 0.0095), C[1] - math.cos(a) * (R[1] * q + 0.0095), z), (0.0078,) * 3, sub=2)), GREYL, "body", fuse=False)
    for i, a in enumerate((GORES[0], GORES[1], -GORES[0], -GORES[1])):
        P = [ball(math.degrees(a), e, 0.0006)[0] for e in np.linspace(-34, 78, 24)]
        b.add(f"seam{i}", outward(tube(P, [0.0034] * len(P), seg=6, per=1)), SEAM, "body", fuse=False)
    for nm, x, y, r in FEET:                                                       # the sockets its legs turn in
        for s in (1, -1):
            o = np.array([x * s * 0.94, y * 0.94, 0.078]); w = unit(x * s, y, -0.3)
            V, T = spine(o, w, [(-0.05, 0.05, SLATE), (0.004, 0.0545, SLATE), (0.02, 0.05, SLATEL), (0.0255, 0.0445, SLATEL), (0.027, 0.03, SLATED)], seg=22); b.add(f"{nm}socket{s}", V, None, "body", tint=T, fuse=False)


def add_ruff(b):
    c = np.array([0, -0.146, HC[2] - 0.002])
    # behind: eight lesser paddles, seen between the great ones
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8; d = unit(math.sin(a), 0.16, math.cos(a)); V, T = spine(c + d * 0.07 + (0, 0.02, 0), d, quill(0.15, 0.031, 0.0195, SLATE, YELLOW, SLATEL, at=(0.62, 0.78)), face=(0, -1, 0), flat=0.62, square=2.9, seg=16)
        b.add(f"back{i}", V, None, "body", tint=T, fuse=False)
    # and before them eight great ones, broad and blunt, the greatest upright on its brow
    for i in range(8):
        a = 2 * math.pi * i / 8; d = unit(math.sin(a), 0.06 if i else 0.2, math.cos(a)); L, r0, r1 = (0.182, 0.043, 0.0245) if i == 0 else (0.126, 0.036, 0.0225); o = c + d * (0.082 if i else 0.056) + (0, -0.079 if i == 0 else -0.004, 0)
        V, T = spine(o, d, quill(L, r0, r1, SLATE, YELLOW, GREYL, at=(0.58, 0.77)), face=(0, -1, 0), flat=0.56, square=3.0, seg=20)
        b.add(f"ruff{i}", V, None, "body", tint=T, fuse=False)


ROWS = [(66, (60, 112, 180)), (40, (42, 80, 118, 158)), (14, (60, 91, 121, 151, 180)), (-11, (76, 106, 136, 166))]


def add_spines(b):
    """Rows of blunt cones over the ball, the great ones banded, the plain ones between them, all swept a little back."""
    n = 0
    for j, (e, A) in enumerate(ROWS):
        for i, a in enumerate(A):
            for s in ((1, -1) if a < 180 else (1,)):
                p, nr = ball(a * s, e); w = unit(*(nr + np.array([0, 0.2, 0.34])))
                if (i + j) % 2 == 0:
                    rows = quill(0.088, 0.0305, 0.0145, SLATEL if GORES[0] < math.radians(a) < GORES[1] else SLATE, YELLOW, GREYL, at=(0.5, 0.7))
                else:
                    rows = quill(0.07, 0.027, 0.0125, "#AEB7BD")
                V, T = spine(p, w, rows, seg=16); b.add(f"stud{n}", V, None, "body", tint=T, fuse=False); n += 1


def add_rod(b):
    p = np.array([0.0, 0.045, 0.368]); d = unit(0.13, 0.25, 1)
    V, T = spine(p, d, [(-0.03, 0.064, SLATE), (0.004, 0.0585, SLATE), (0.022, 0.0475, SLATEL), (0.026, 0.043, SLATEL), (0.027, 0.03, SLATED)], seg=10); b.add("collar", V, None, "body", tint=T, fuse=False)
    n, h, s = 5, 0.0345, 0.02
    for i in range(n):
        r = 0.036 - 0.0028 * i; L = h * 0.7
        V, T = spine(p, d, [(s, r * 0.86, GREYD), (s + 0.002, r * 0.97, GREY), (s + 0.005, r, GREY), (s + L - 0.004, r * 0.965, GREYL), (s + L, r * 0.9, GREYL)], seg=20); b.add(f"sleeve{i}", V, None, "body", tint=T, fuse=False, surface="scales")
        if i < n - 1:
            V, T = spine(p, d, [(s + L - 0.004, r * 0.87, LIT), (s + h + 0.004, r * 0.85, LIT)], seg=20); b.add(f"ring{i}", V, LIT, "body", fuse=False, glow=LIT)
        s += h
    s -= h * 0.3; r = 0.0248
    V, T = spine(p, d, [(s - 0.006, r * 0.9, GREYD), (s + 0.012, r * 0.86, GREYD), (s + 0.026, r * 0.5, GREYD), (s + 0.027, r * 0.46, GREY), (s + 0.052, r * 0.38, GREYL), (s + 0.084, r * 0.24, GREYL), (s + 0.088, r * 0.12, GREYL)], seg=16); b.add("needle", V, None, "body", tint=T, fuse=False, surface="scales")


def add_tails(b):
    for s in (1, -1):
        p = np.array([0.058 * s, 0.118, 0.106]); d = unit(0.5 * s, 0.85, -0.22); q = p + d * 0.06; w = unit(0.62 * s, 0.42, 0.95)
        for nm, o, g, rows in (("a", p, d, [(-0.03, 0.036, SLATE), (0.012, 0.0345, SLATE), (0.018, 0.03, SLATEL), (0.018, 0.0255, GREY), (0.06, 0.0225, GREY), (0.066, 0.016, GREY)]),
                               ("b", q, w, [(-0.016, 0.018, SLATE), (-0.01, 0.0235, SLATE), (0.018, 0.0225, SLATEL), (0.021, 0.0175, SLATEL)]),
                               ("c", q, w, [(0.015, 0.0165, GREY), (0.086, 0.0145, GREYL), (0.094, 0.0115, GREYL), (0.097, 0.006, GREYL)])):
            V, T = spine(o, g, rows, seg=14); b.add(f"tail{nm}{s}", V, None, "body", tint=T, fuse=False)


def add_face(b, tree):
    for s in (1, -1):                                                              # round ears, hollow in front
        c = HC + np.array([0.074 * s, 0.006, 0.062]); w = unit(0.3 * s, -0.93, 0.16)
        V, T = spine(c, w, [(-0.013, 0.022, GREY), (-0.007, 0.0315, GREY), (0.004, 0.0335, GREYL), (0.0105, 0.0295, GREYL), (0.0105, 0.0225, SLATED), (0.007, 0.02, SLATED)], seg=26); b.add(f"ear{s}", V, None, "body", tint=T, fuse=False)
    at = seen(tree, HC + (0, -0.06, 0), (0, -1, 0))
    b.add("nose", outward(ell(HC + (0, -0.0895, -0.011), (0.0195, 0.0115, 0.0125), sub=3)), NOSE, "body", fuse=False, surface="plastic")
    for i, (L, w) in enumerate((([(0, -0.022), (0.0, -0.036)], 0.0036), ([(0, -0.035), (0.016, -0.0455), (0.034, -0.042), (0.047, -0.029)], 0.0044), ([(0, -0.035), (-0.016, -0.0455), (-0.034, -0.042), (-0.047, -0.029)], 0.0044))):
        b.add(f"mark{i}", cutout(at, so.stroke(L, w), 0.0018, 0.005, 0.008), INK, "body", fuse=False)
    for s in (1, -1):                                                              # a round plate on each cheek
        f = so.Face(tree, HC + (0.066, -0.034, -0.03), unit(0.78, -0.6, -0.1), s); disc = lambda r: [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
        b.add(f"cheekrim{s}", cutout(f.at, disc(0.0235), 0.0018, 0.006, 0.01), GREYD, "body", fuse=False); b.add(f"cheek{s}", cutout(f.at, disc(0.0198), 0.004, 0.006, 0.01), GREYL, "body", fuse=False)


def add_claws(b):
    for nm, x, y, r in FEET:
        for s, side in ((1, "R"), (-1, "L")):
            for j, dx in enumerate((-0.023, 0, 0.023)):
                p = np.array([x * s * 1.06 + dx, y - 0.038 + 7 * dx * dx, 0.017]); V, T = spine(p, (dx * 7, -1, -0.5), [(-0.012, 0.0125, GREYL), (0.004, 0.0128, GREYL), (0.014, 0.0095, GREYL), (0.021, 0.0045, GREYL)], seg=12)
                b.add(f"{nm}claw{side}{j}", V, None, nm + side, tint=T, fuse=False)


def rollocupine(src, out):
    k = Kit(src); b = Bird(k)
    add_body(k)
    tree = b.skin(VOXEL, 4)
    add_shell(b); add_ruff(b); add_spines(b); add_rod(b); add_tails(b); add_face(b, tree); add_claws(b)
    ob = b.build(voxel=VOXEL, smooth=4, band=0.005, wband=0.024)
    for side in "RL":
        eased(ob, "arm" + side, "body", 0.35); eased(ob, "leg" + side, "body", 0.45)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); half = (0.0135, 0.0185)
    ring = lambda g, h_=None, c=(0, 0): [(c[0] + g * half[0] * math.cos(t), c[1] + (h_ or g) * half[1] * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    def lay(state):
        for s in (1, -1):
            f = so.Face(tree, HC + (0.049, -0.05, 0.012), unit(0.5, -0.86, 0.08), s); g = 1 if s > 0 else -1
            so.eye(b, f, f"eye{s}", state, [(ring(1.0), INK, None, 0.003), (ring(0.34, 0.3, (-0.0035 * g, 0.0066)), "#F4F6F8", None, 0.005)], half, INK, brow=(0.45, 0.4), bone="body", line=0.32, fine=0.007, width=1.1)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    rollocupine(*args())
