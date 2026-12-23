# Sirenyss (No. 2368 of our own, Water/Fairy) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sirenyss.py -- <the export's Sirenyss.glb> <out.glb>
#
# From its own drawing: a sea dragon as long and supple as a ribbon, rose above and cream beneath, swimming in a tall S: a slender
# head with a long pipe of a snout and coral fins for ears; a waved frill of blue and lilac down its nape, over the arch of its back
# and along its tail; streamers from its breast; beads of water on its skin; and a great pleated fan of a tail that runs from blue
# through lilac to shell (its own feature).
# All of it is traced in the side view's own pixels on an upright plane turned out to +X (E along it, N out of its near face), so
# that both of the game's cameras see the whole S. Its weights go by the distance along the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, sheet, srgb, inside, unit, spline, smoothstep, outward, sibling, args
_gr = sibling("glacirune"); Bird, ramp, vane = _gr.Bird, _gr.ramp, _gr.vane
cling = sibling("gulpereel").cling
eyes5 = sibling("pharaurum").eyes5
cutout = sibling("totemsight").cutout

ROSE, ROSE2, CREAM, PEARL = "#D48A9F", "#BC7089", "#D3C6AB", "#C3B4D6"
BLUE, LILAC, VIOLET, SHELL, PINK = "#86B6D4", "#A68FD0", "#7C64B4", "#DCC6BE", "#CFA3C8"
BEAD, INK, CORAL = "#B9B2DE", "#23203A", "#DFA39C"
E, N, UP = np.array([0.6, 0.8, 0.0]), np.array([0.8, -0.6, 0.0]), np.array([0.0, 0.0, 1.0])
S, HEAD = 0.00105, 1.3
O = np.array([0.03, 0.1, 0.045])


def px(X, Y, n=0.0):
    return O + E * (X - 720) * S + UP * (668 - Y) * S + N * n


def hx(X, Y, n=0.0):
    return px(600 + (X - 600) * HEAD, 222 + (Y - 222) * HEAD, n * HEAD)


LINE = [(598, 208, 23), (620, 248, 24), (606, 292, 27), (576, 334, 30), (556, 380, 36), (568, 428, 40), (614, 444, 40), (662, 418, 38), (702, 364, 36), (744, 316, 34), (792, 290, 32), (840, 294, 31), (872, 328, 28),
        (870, 374, 25), (840, 418, 20), (796, 456, 16), (757, 492, 14), (738, 532, 13), (750, 568, 12), (788, 584, 10.5), (832, 578, 8), (874, 564, 5)]
C2 = spline([(x, y, r) for x, y, r in LINE], n=400); R2 = C2[:, 2]; C2 = C2[:, :2]
T2 = np.gradient(C2, axis=0); T2 /= np.linalg.norm(T2, axis=1, keepdims=True); BACK = np.stack([T2[:, 1], -T2[:, 0]], 1)     # toward its back, in pixels


def along(P):
    """For places on the model: how far along the body each is (0 the head, 1 the tail's root), and how far toward its back (in radii)."""
    q = np.asarray(P, float) - O; U = np.stack([q @ E / S + 720, 668 - q[:, 2] / S], 1); i = np.empty(len(U), int)
    for a in range(0, len(U), 3000):
        i[a:a + 3000] = ((U[a:a + 3000, None] - C2[None]) ** 2).sum(2).argmin(1)
    return i / 399, ((U - C2[i]) * BACK[i]).sum(1) / R2[i]


def add_body(b):
    P = spline([px(x, y) for x, y, _ in LINE], n=60); r = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 400), R2) * S
    b.add("body", tube(P, r, seg=22, per=2), ROSE, "body")
    b.add("skull", ell(hx(572, 206), np.array([0.031, 0.0245, 0.0275]) * HEAD, rot=(0, 0, 53.13)), ROSE, "head")
    V, F = tube([hx(562, 212), hx(540, 224), hx(514, 243), hx(488, 262), hx(477, 268)], np.array([21, 15.5, 9.5, 6.6, 7.6]) * S * HEAD, seg=18); b.add("snout", (V, F), ROSE, "head")
    def belly(P):
        t, o = along(P); return inside(o + 0.42 + 0.9 * smoothstep(0.66, 0.74, t), 0.09)
    b.paint(belly, CREAM, on=["body"])
    b.paint(lambda P: belly(P) * smoothstep(0.17, 0.05, along(P)[0]) * 0.8, PEARL, on=["body"])
    # The cream runs up under the jaw and along the snout's lower half
    def jaw(P):
        q = P - O; X = (q @ E / S + 720 - 600) / HEAD + 600; Y = (668 - q[:, 2] / S - 222) / HEAD + 222
        return inside(np.interp(X, [470, 500, 540, 560, 580, 596], [269, 256, 229, 219, 212, 214]) - Y, 1.2) * inside(X - 592, 2)
    b.paint(jaw, CREAM, on=["snout", "skull"])


def cloth(b, name, base, edge, stops, bone, pleats, deep, ray=0.16, nv=8, thick=0.0085, lean=0.0, seed=0.0):
    """A pleated fin between two lines of places: its pleats deepen to the edge, stops its colours from root to edge."""
    m = len(base); B, G = np.array(base, float), np.array(edge, float)
    def at(u, v):
        i = np.rint(u * (m - 1)).astype(int); w = np.sin(u * pleats * 2 * math.pi + seed) * deep * v ** 1.2
        return B[i] + (G[i] - B[i]) * v[..., None] + N * (w + lean * v ** 1.5)[..., None]
    V, F = sheet(at, m, nv, thick); u, v = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, nv), indexing="ij"))
    w = np.sin(u * pleats * 2 * math.pi + seed); C = ramp(v, stops); near = C * (1 + ray * w * (0.35 + 0.65 * v))[:, None]; far = C * (1 - ray * w * (0.35 + 0.65 * v))[:, None]
    a = ((V[:m * nv] - V[m * nv:]) @ N).sum() > 0
    b.add(name, outward((V, F)), None, bone, tint=np.clip(np.vstack([near, far] if a else [far, near]), 0, 1), fuse=False, surface="skin")
    b.k.parts[-1]["anchor"] = np.tile(np.repeat(B, nv, 0), (2, 1))


FRILL = [(0, LILAC), (0.35, LILAC), (0.72, BLUE), (1, "#9CC8DE")]


def frill(b, name, t0, t1, wide, waves, side=1, m=46, deep=0.012, stops=FRILL, seed=0.0):
    """A waved frill along the body's back (side 1) or belly (-1): wide its width in pixels at even stations."""
    t = np.linspace(t0, t1, m); i = np.rint(t * 399).astype(int); u = np.linspace(0, 1, m); W = np.interp(u, np.linspace(0, 1, len(wide)), wide)
    W = W * (0.84 + 0.2 * np.abs(np.sin(u * waves * math.pi + seed))); q = C2[i] + BACK[i] * (R2[i] * 0.72)[:, None] * side; e = C2[i] + BACK[i] * (R2[i] + W)[:, None] * side + T2[i] * (W * 0.35)[:, None]
    cloth(b, name, [px(*p) for p in q], [px(*p) for p in e], stops, "body", waves, deep, seed=seed)


def add_fins(b):
    frill(b, "nape", 0.015, 0.17, [26, 46, 52, 44, 30, 8], 4.5, m=40)
    frill(b, "back", 0.27, 0.665, [6, 24, 32, 38, 44, 46, 44, 46, 44, 34, 14], 9.5, m=84, seed=0.6)
    frill(b, "under", 0.485, 0.575, [6, 26, 30, 22, 5], 2.5, side=-1, m=26, seed=1.0)
    frill(b, "tailback", 0.7, 0.9, [5, 20, 27, 30, 28, 10], 5.5, side=-1, m=50, seed=0.3); frill(b, "tailunder", 0.7, 0.87, [4, 16, 22, 22, 14], 4.5, side=1, m=42, seed=1.4)
    # The great fan: two pleated lobes either side of the tail's end
    root = spline([px(x, y) for x, y in ((752, 570), (790, 584), (832, 578), (874, 564), (906, 560))], n=70)
    up = spline([px(x, y) for x, y in ((768, 548), (792, 540), (812, 506), (846, 478), (890, 464), (932, 482), (962, 512), (966, 548), (944, 574))], n=70)
    low = spline([px(x, y) for x, y in ((742, 592), (756, 628), (796, 652), (846, 668), (896, 664), (936, 642), (950, 610), (936, 590), (916, 576))], n=70)
    fan = [(0, BLUE), (0.3, BLUE), (0.58, PINK), (0.86, SHELL), (1, "#E2D2C4")]; u = np.linspace(0, 1, 70)
    for nm, L, sd in (("fanup", up, 0.0), ("fanlow", low, 1.2)):
        L = root + (L - root) * (0.95 + 0.07 * np.abs(np.sin(u * 9 * math.pi)))[:, None]
        cloth(b, nm, root, L, fan, "tail", 9, 0.0105, ray=0.2, nv=10, lean=0.02 if sd else -0.02, seed=sd)
    # Its streamers: from the breast, one off each end of the back's frill
    for i, (P, w, n0, n1) in enumerate((([(526, 402), (506, 440), (510, 480), (542, 506), (558, 534), (586, 538)], 13, -0.022, -0.05), ([(562, 392), (580, 440), (586, 490), (612, 524), (656, 516), (704, 530)], 15, 0.036, 0.06),
                                       ([(590, 428), (624, 462), (664, 480), (700, 466), (738, 446)], 14, 0.034, 0.075), ([(560, 400), (600, 470), (640, 505), (676, 500), (716, 482)], 13, -0.036, -0.075),
                                       ([(858, 252), (886, 236), (914, 240), (932, 268)], 7, 0.0, 0.012), ([(892, 376), (884, 414), (856, 440), (842, 474)], 7.5, 0.0, 0.014))):
        L = spline([px(x, y, n0 + (n1 - n0) * j / (len(P) - 1)) for j, (x, y) in enumerate(P)], n=24); t = np.linspace(0, 1, 24); W = w * S * np.interp(t, [0, 0.2, 0.5, 0.8, 1], [0.5, 1, 0.9, 0.55, 0.06]) * (1 + 0.1 * np.sin(t * 14))
        s, f, g, _ = vane(L, W, W, N * (1 if n1 >= 0 else -1) + UP * 0.25, 0.012, 0.0); C = ramp(f, [(0, LILAC), (0.35, BLUE), (0.6, LILAC), (1, VIOLET)]) * (1 - 0.1 * np.abs(g))[:, None]
        b.add(f"stream{i}", s, None, "body", tint=C, fuse=False, surface="skin"); b.k.parts[-1]["anchor"] = np.tile(L[0], (len(s[0]), 1))


EAR = [(578, 214), (592, 196), (588, 170), (597, 164), (606, 184), (614, 168), (620, 138), (631, 134), (630, 158), (648, 146), (676, 134), (660, 158), (650, 172), (656, 182), (640, 194), (634, 208), (618, 210), (630, 220), (612, 224), (606, 236), (596, 224), (584, 226)]


def add_head(b):
    for s in (1, -1):                               # the coral fins, spread back and out from behind the eyes
        ex, o = unit(*(E + N * 0.5 * s)), hx(582, 212, 0.02 * s); k = S * HEAD
        L = lambda P: [((x - 582) * k, (212 - y) * k) for x, y in P]; R = lambda P: [tuple(q[:2]) for q in spline([(x, y, 0) for x, y in P], per=3, closed=True)]; f = np.cross(ex, UP) * (1 if np.dot(np.cross(ex, UP), N) * s > 0 else -1)
        b.add(f"ear{s}", slab(L(R(EAR)), o, ex, UP, 0.013), ROSE, "head", fuse=False)
        b.add(f"earin{s}", slab(L(R([(598, 206), (612, 186), (628, 162), (650, 149), (664, 144), (646, 170), (640, 188), (626, 202)])), o, ex, UP, 0.017), CORAL, "head", fuse=False)
        for j, P in enumerate(([(588, 208), (606, 182), (625, 140)], [(592, 210), (622, 180), (668, 140)], [(592, 214), (618, 202), (650, 184)])):
            b.add(f"ray{s}{j}", outward(tube([o + ex * x + UP * z + f * 0.006 for x, z in L(P)], [0.0065, 0.0055, 0.002], seg=8, per=4)), ROSE2, "head", fuse=False)
    # The crest between them, blue and lilac, and two lashes over each eye
    for i, (P, w) in enumerate((([(566, 184), (584, 158), (606, 150), (634, 158)], 13), ([(580, 184), (604, 168), (632, 172), (652, 192)], 14))):
        L = spline([hx(*p) for p in P], n=16); W = w * S * HEAD * np.interp(np.linspace(0, 1, 16), [0, 0.35, 0.75, 1], [0.3, 1, 0.8, 0.05]); s_, f, *_ = vane(L, W, W, N, 0.022)
        b.add(f"crest{i}", s_, None, "head", tint=ramp(f, [(0, LILAC), (0.5, BLUE), (1, LILAC)]), fuse=False, surface="skin")


def add_beads(b, tree):
    """Beads of water lying on both flanks, few and large, each run ending in a drop."""
    for s in (1, -1):
        def at(u, v, l):
            Q = []
            for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                p = px(x, y, 0.3 * s); q = tree.ray_cast(Vector(p), Vector(-N * s)); Q.append(np.array(q[0]) + np.array(q[1]) * h if q[0] is not None else px(x, y))
            return np.array(Q)
        for i, (x, y, a, c, w) in enumerate(((752, 296, 13, 8, -30), (728, 316, 12, 6, -45), (776, 284, 7, 5.5, 0), (668, 398, 9, 7, -40), (648, 412, 11, 7, -20), (622, 418, 15, 5, 5), (625, 246, 8, 12, 10), (624, 272, 5.5, 8, 0), (572, 356, 6, 9, -15), (562, 384, 6.5, 15, -20))):
            q = np.linspace(0, 2 * math.pi, 18, endpoint=False); w = math.radians(w); X = np.cos(q) * a; Y = np.sin(q) * c
            b.add(f"bead{s}{i}", cutout(at, list(zip(x + X * math.cos(w) - Y * math.sin(w), y + X * math.sin(w) + Y * math.cos(w))), 0.0032, 0.007, 9.0), BEAD, "body", fuse=False)


ALMOND = [(-1.12, -0.5), (-0.7, 0.16), (-0.1, 0.66), (0.5, 0.86), (1.08, 0.86), (0.94, 0.2), (0.6, -0.5), (0.0, -0.86), (-0.65, -0.84)]


def look(u, v):
    """A calm sea-blue eye with an upright slit and a glint."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = np.tile(srgb("#E6E6EE"), (len(u), 1)); r = np.hypot((u + 0.05) / 0.78, v / 1.02); m = r < 1
    c[m] = ramp((v[m] + 1) / 2, [(0, "#7FB6DC"), (0.5, "#4C7FB8"), (1, "#28406E")]); c[np.hypot((u + 0.05) / 0.2, v / 0.7) < 1] = srgb(INK); c[np.hypot(u + 0.26, v - 0.34) < 0.21] = srgb("#FFFFFF")
    return c


def sirenyss(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); tree = b.skin(0.0052, 5); add_beads(b, tree); add_fins(b); add_head(b)
    def weigh(P, W, bi):
        # By the distance along the body, each bone's turn passed softly to the next
        t = along(P)[0]; q = P - O; t = np.where((q @ E / S + 720 < 596) & (668 - q[:, 2] / S < 285), 0.0, t); W[:] = 0
        for bone, T, G in (("head", (0, 0.05, 0.16), (1, 0.9, 0)), ("seg2", (0.05, 0.16, 0.36), (0, 1, 0)), ("seg1", (0.16, 0.36, 0.56), (0, 1, 0)), ("body", (0.36, 0.56, 0.78, 0.96), (0, 1, 1, 0.35)), ("tail", (0.78, 0.96), (0, 0.65))):
            W[:, bi[bone]] = np.interp(t, T, G)
        return W / W.sum(1, keepdims=True)
    k.weigh = weigh
    cling(b, voxel=0.0052, smooth=5, band=0.005)
    n = unit(*(N * 0.86 - E * 0.42 + UP * 0.14)); m = unit(*(-N * 0.86 - E * 0.42 + UP * 0.14))
    eyes5(b, k.name, [(hx(552, 210, 0.02), n), (hx(552, 210, -0.02), m)], (0.0205, 0.0165), ALMOND, look, ROSE, "#5A4290", rim=VIOLET, rimwide=1.24, lw=0.17, cut=(0.3, 0.42))
    k.export(out)


if __name__ == "__main__":
    sirenyss(*args())
