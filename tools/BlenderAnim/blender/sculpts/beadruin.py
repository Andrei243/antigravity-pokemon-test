# Beadruin (No. 3004 of our own, Dark/Fire) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/beadruin.py -- <the export's Beadruin.glb> <out.glb>
#
# From its own drawing: a coal-black serpent risen in an S, plated in front and scaled behind, embers showing between its scales;
# a mane of fire down its nape, more along its back, and a tail that burns in one great curling flame; red eyes with a slit, a lit
# seal on its brow, two pairs of fiery barbels; and round its neck a ring of red beads strung on smoke (its own feature).
# It is traced in the side view's own pixels on an upright plane turned out to +X (E along it, N out of its near face), so that both
# of the game's cameras see the whole S. The embers are paint: only fire, beads, eyes and seal are lit.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, smoothstep, outward, sibling, args
_gr = sibling("glacirune"); Bird, ramp = _gr.Bird, _gr.ramp
cling = sibling("gulpereel").cling
eyes5 = sibling("pharaurum").eyes5
cutout = sibling("totemsight").cutout

COAL, PLATE, SEAM, EMBER, INK = "#1D1E25", "#2B303A", "#121319", "#E2591B", "#0E0D12"
FIRE = [(0, "#FFD35A"), (0.16, "#FFA938"), (0.42, "#F0692A"), (0.75, "#C23A22"), (1, "#8E2420")]
LIT, BEAD, SMOKE = (0.9, 0.25, 0.05), "#D8261C", "#2A2022"
E, N, UP = np.array([0.6, 0.8, 0.0]), np.array([0.8, -0.6, 0.0]), np.array([0.0, 0.0, 1.0])
S, HEAD = 0.00095, 1.2
O = np.array([0.02, 0.09, 0.04])


def px(X, Y, n=0.0):
    return O + E * (X - 715) * S + UP * (625 - Y) * S + N * n


def hx(X, Y, n=0.0):
    return px(605 + (X - 605) * HEAD, 192 + (Y - 192) * HEAD, n * HEAD)


LINE = [(596, 190, 38), (650, 188, 41), (698, 214, 40), (712, 264, 40), (680, 314, 43), (630, 356, 47), (588, 404, 48), (566, 460, 47), (582, 518, 46), (640, 546, 42), (698, 532, 37), (742, 490, 31), (782, 444, 27), (826, 416, 22), (862, 428, 18), (874, 464, 14), (858, 502, 9), (852, 528, 5)]
C2 = spline([(x, y, r) for x, y, r in LINE], n=400); R2 = C2[:, 2]; C2 = C2[:, :2]
T2 = np.gradient(C2, axis=0); T2 /= np.linalg.norm(T2, axis=1, keepdims=True); BACK = np.stack([T2[:, 1], -T2[:, 0]], 1)
LEN = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C2, axis=0), axis=1))]) * S


def along(P):
    """How far along the body each place is (0 the head, 1 the tail's tip), and how far toward its back (in radii)."""
    q = np.asarray(P, float) - O; U = np.stack([q @ E / S + 715, 625 - q[:, 2] / S], 1); i = np.empty(len(U), int)
    for a in range(0, len(U), 3000):
        i[a:a + 3000] = ((U[a:a + 3000, None] - C2[None]) ** 2).sum(2).argmin(1)
    return i, ((U - C2[i]) * BACK[i]).sum(1) / R2[i]


def add_body(b):
    P = spline([px(x, y) for x, y, _ in LINE], n=60); r = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 400), R2) * S; b.add("body", tube(P, r, seg=24, per=2), COAL, "body")
    b.add("skull", ell(hx(568, 194), np.array([0.044, 0.036, 0.0345]) * HEAD, rot=(0, 0, 53.13)), COAL, "body")
    b.add("snout", tube([hx(556, 208), hx(530, 217), hx(514, 222)], np.array([31, 24, 18]) * S * HEAD, seg=20), COAL, "body")
    b.add("jaw", tube([hx(580, 222), hx(545, 233), hx(520, 236)], np.array([20, 16, 12]) * S * HEAD, seg=16), COAL, "body")
    for s in (1, -1):
        b.add(f"brow{s}", tube([hx(530, 192, 0.017 * s), hx(548, 178, 0.029 * s), hx(574, 176, 0.034 * s)], np.array([5, 7.5, 5]) * S * HEAD, seg=12), COAL, "body")
    # Plates down its front, each with a dark seam that sags at the middle
    def front(P):
        i, o = along(P); return inside(o + 0.5, 0.05) * smoothstep(40, 55, i) * smoothstep(300, 270, i), LEN[i], np.abs((P - O) @ N) / (R2[i] * S)
    b.paint(lambda P: front(P)[0], PLATE, on=["body"])
    def seams(P):
        m, l, n = front(P); q = (l - 0.012 * n ** 1.5) / 0.036; return m * inside(np.abs(q - np.round(q)) * 0.036 - 0.0023, 0.0018)
    b.paint(seams, SEAM, on=["body"])
    # Embers in the clefts between the scales: the borders of cells strewn over the skin, lit in patches
    r = np.random.RandomState(3); I = r.randint(30, 330, 900); A = r.uniform(0, 2 * math.pi, 900); Q = np.array([px(*C2[i]) + (E * BACK[i][0] - UP * BACK[i][1]) * math.cos(a) * R2[i] * S + N * math.sin(a) * R2[i] * S for i, a in zip(I, A)])
    keep = []
    for q in Q:
        if all(np.linalg.norm(q - k) > 0.0165 for k in keep):
            keep.append(q)
    keep = np.array(keep); kd = KDTree(len(keep))
    for i, q in enumerate(keep.tolist()):
        kd.insert(q, i)
    kd.balance(); hot = r.uniform(0, 1, len(keep))
    def embers(P, least=0.6):
        """Small bursts where three scales meet, their arms running out thin along the clefts."""
        i, o = along(P); m = np.zeros(len(P)); ok = np.nonzero((o > -0.4) & (i > 26) & (i < 345))[0]
        for j in ok.tolist():
            (q1, a, d1), (q2, c, d2), (q3, e, d3) = kd.find_n(P[j].tolist(), 3); h = (hot[a] + hot[c] + hot[e]) / 3
            if h > least:
                x = (d2 * d2 - d1 * d1) / (2 * (Vector(q1) - Vector(q2)).length); y = (d3 * d3 - d1 * d1) / (2 * (Vector(q1) - Vector(q3)).length)
                w = 0.0034 * np.clip(1 - y / 0.0095, 0, 1) ** 0.8; m[j] = inside(np.array([x - w]), 0.0013)[0] * (w > 0.0006)
        return m * smoothstep(-0.4, -0.25, o)
    b.paint(embers, EMBER, on=["body"])


def fire(b, name, outline, n=0.0, lean=0.0, wave=0.006, thick=0.012, far=1.0, heart=True, root=None, dim=0.0):
    """A sheet of flame traced in the view's pixels, both its faces lit: yellow where it leaves the body, red at its tips."""
    def at(u, v, l):
        u, v, l = (np.ravel(np.asarray(q, float)) for q in (u, v, l)); d, _ = away(u, v); return O + E * ((u - 715) * S)[:, None] + UP * ((625 - v) * S)[:, None] + N * (n + lean * d * S + wave * np.sin(u * 0.05 + v * 0.032) * np.clip(d / 40, 0, 1) + l)[:, None]
    def away(u, v):
        if root is not None:
            d = np.hypot(np.asarray(u) - root[0], np.asarray(v) - root[1]); return d, np.zeros(len(d), int)
        q = np.stack([u, v], 1); D = np.sqrt(((q[:, None] - C2[None]) ** 2).sum(2)); i = D.argmin(1); return np.maximum(D.min(1) - R2[i] * 0.85, 0), i
    V, F = cutout(at, outline, thick / 2, thick, 15.0); q = V - O; u, v = q @ E / S + 715, 625 - q[:, 2] / S; d = away(u, v)[0] / (62.0 * far)
    streak = 0.09 * np.sin(u * 0.17 - v * 0.11) + 0.06 * np.sin(u * 0.07 + v * 0.23); b.add(name, (V, F), None, "body", tint=ramp(np.clip(d + streak * np.clip(d * 3, 0, 1) + dim, 0, 1), FIRE), fuse=False, glow=LIT, surface="skin")


MANE = [(568, 160), (588, 138), (610, 108), (606, 132), (598, 142), (622, 130), (646, 108), (680, 94), (660, 114), (664, 122), (692, 111), (722, 111), (750, 122), (784, 112), (764, 130), (738, 133), (728, 146), (738, 155), (760, 162), (738, 167), (750, 184), (776, 200), (797, 224), (776, 216), (764, 208), (768, 228), (784, 252), (782, 278), (768, 262), (758, 286), (748, 312), (722, 332), (704, 346), (692, 380), (688, 346), (676, 330), (700, 270), (690, 215), (640, 180), (590, 176)]
BACKS = ([(646, 388), (642, 412), (638, 444), (626, 424), (616, 436), (620, 456), (652, 470), (630, 474), (642, 482), (666, 474), (700, 483), (672, 490), (682, 500), (694, 496), (684, 520), (640, 520), (596, 490), (584, 440), (606, 400)],
         [(716, 512), (734, 438), (740, 456), (756, 382), (764, 404), (792, 364), (834, 334), (816, 364), (828, 372), (842, 364), (874, 368), (852, 376), (874, 396), (836, 414), (790, 440), (750, 490)],
         [(706, 552), (740, 534), (788, 510), (776, 540), (752, 558), (766, 564), (724, 572), (690, 560)])
TAIL = [(872, 446), (846, 476), (822, 496), (806, 528), (818, 522), (819, 548), (842, 570), (858, 592), (854, 570), (872, 582), (902, 581), (888, 572), (932, 562), (948, 540), (938, 534), (962, 510), (942, 512), (964, 480), (976, 440), (957, 464), (957, 438), (946, 408), (924, 366), (927, 394), (914, 374), (906, 345), (918, 306), (898, 340), (897, 372), (912, 402), (914, 432), (910, 452), (902, 432), (898, 462), (884, 490), (876, 506), (868, 500), (882, 466)]


def add_fire(b):
    fire(b, "mane", MANE, wave=0.01); fire(b, "mane2", [(574, 164), (600, 150), (640, 136), (690, 132), (712, 150), (730, 184), (750, 214), (752, 256), (738, 292), (708, 320), (690, 280), (690, 220), (640, 180), (600, 176)], wave=0.01, thick=0.018, far=1.5)
    for i, P in enumerate(BACKS):
        fire(b, f"back{i}", P, far=0.9)
    fire(b, "tail", TAIL, root=(868, 536), far=2.6, wave=0.008); fire(b, "tail2", [(846, 510), (838, 540), (858, 558), (900, 556), (934, 530), (944, 490), (926, 510), (912, 505), (900, 524), (872, 532), (858, 520)], root=(872, 542), far=2.4, wave=0.008, thick=0.018)
    for s in (1, -1):                                        # two trailing fins of dying fire where the coil turns
        fire(b, f"fin{s}", [(584, 500), (610, 514), (642, 552), (664, 584), (680, 604), (704, 634), (672, 626), (650, 606), (630, 604), (616, 598), (602, 582), (588, 566), (600, 548), (580, 530)], n=0.036 * s, lean=0.45 * s, root=(588, 508), far=2.0, dim=0.3, thick=0.009)


def add_beads(b):
    """Seven beads on a slack ring round its neck, low in front, a rope of smoke with fire in it from each to the next."""
    c = px(634, 352); u = unit(*(-E + UP * -0.30)); R = 0.123; K = 7; at = lambda a, k=1.0: c + (u * math.cos(a) + N * math.sin(a)) * R * k + UP * 0.006 * math.sin(3 * a)
    for i in range(K):
        a = 2 * math.pi * (i + 0.5) / K; p = at(a); V, F = ell((0, 0, 0), (1, 1, 1), sub=3); l = V @ unit(0.3, -0.62, 0.72); C = ramp(l, [(-1, "#8E1512"), (0, BEAD), (0.7, "#F0442A"), (0.93, "#FF6A48"), (0.96, "#FFC9B4"), (1, "#FFE4D8")]); b.add(f"bead{i}", (V * 0.0235 + p, F), None, "body", tint=C, fuse=False, glow=LIT, surface="shell")
        q = np.linspace(a + 0.12, a + 2 * math.pi / K - 0.12, 9); P = [at(x, 1 + 0.045 * math.sin(4 * (x - a) * K / 3)) + UP * 0.006 * math.cos(5 * (x - a)) for x in q]
        b.add(f"smoke{i}", outward(tube(P, [0.004, 0.0075, 0.0095, 0.007, 0.0055, 0.007, 0.0095, 0.0075, 0.004], seg=8, per=3)), SMOKE, "body", fuse=False, surface="skin")
        P2 = [x + UP * 0.006 + (x - c) * 0.03 for x in P[1:-1]]; b.add(f"spark{i}", outward(tube(P2, [0.001, 0.004, 0.005, 0.0035, 0.005, 0.004, 0.001], seg=6, per=3)), "#E8622A", "body", fuse=False, glow=LIT, surface="skin")


def add_face(b, tree):
    for s in (1, -1):                                        # barbels of fire from the lip's corners, and the mouth's line
        for j, (P, w) in enumerate((([(540, 236, 0.028), (556, 250, 0.036), (584, 246, 0.043), (604, 226, 0.047), (624, 200, 0.05)], 3.6), ([(536, 238, 0.027), (552, 256, 0.037), (576, 262, 0.045), (596, 252, 0.05)], 3.0))):
            L = [hx(x, y, n * s * 0.86) for x, y, n in P]; b.add(f"barb{s}{j}", outward(tube(L, np.array([1, 0.9, 0.8, 0.55, 0.12][:len(L)]) * w * S * HEAD, seg=8, per=4)), "#E8702E", "body", fuse=False, glow=LIT, surface="skin")
        L = []
        for x, y in ((506, 230), (522, 233), (545, 229), (566, 222), (586, 210)):
            q = tree.ray_cast(Vector(hx(x, y, 0.2 * s)), Vector(-N * s)); L.append(np.array(q[0]) - N * s * 0.0004) if q[0] is not None else None
        b.add(f"lip{s}", outward(tube(L, [0.0009] + [0.0018] * (len(L) - 2) + [0.0006], seg=6, per=4)), INK, "body", fuse=False)
    # The seal: a ring with an eye in it and four strokes, lit, on the brow as the front camera sees it
    d = unit(*(N * 0.42 - E * 0.62 + UP * 0.66)); o = hx(552, 176, 0.004); x = unit(*np.cross(UP, d)); y = np.cross(d, x)
    def at(u, v, l):
        P = []
        for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            q = tree.ray_cast(Vector(o + x * a + y * c + d * 0.1), Vector(-d)); P.append(np.array(q[0]) + d * h if q[0] is not None else o + x * a + y * c)
        return np.array(P)
    r0 = 0.0125; arc = lambda a0, a1, r, w: [(math.cos(a) * (r + w), math.sin(a) * (r + w)) for a in np.linspace(a0, a1, 12)] + [(math.cos(a) * (r - w), math.sin(a) * (r - w)) for a in np.linspace(a1, a0, 12)]
    for i, P in enumerate([arc(-1.2, 1.2, r0, 0.0019), arc(math.pi - 1.2, math.pi + 1.2, r0, 0.0019), [(math.cos(a) * 0.0046, math.sin(a) * 0.0046) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]] + [[(sx * 0.0065, sy * 0.0115), (sx * 0.0105, sy * 0.0155), (sx * 0.0125, sy * 0.0235), (sx * 0.0085, sy * 0.0195)] for sx in (1, -1) for sy in (1, -1)]):
        b.add(f"seal{i}", cutout(at, P, 0.003, 0.007, 0.006), "#FF9A3C", "body", fuse=False, glow=LIT, surface="skin")


ROUND = [(math.cos(a) * 1.0, math.sin(a) * 0.96) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]


def look(u, v):
    """An eye of live coal: yellow round the slit, orange, red at its rim."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = ramp(np.clip(np.hypot(u, v), 0, 1.1), [(0, "#FFC24A"), (0.4, "#FF8A2A"), (0.8, "#F0491E"), (1.1, "#A82216")])
    c[(u / 0.17) ** 2 + (v / 0.76) ** 2 < 1] = srgb(INK); c[np.hypot(u + 0.32, v - 0.4) < 0.16] = srgb("#FFF0DC")
    return c


def beadruin(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); tree = b.skin(0.005, 5); add_fire(b); add_beads(b); add_face(b, tree)
    k.weigh = lambda P, W, bi: tail_share(P, W, bi)
    b.build(voxel=0.0046, smooth=5, band=0.005)
    n = unit(*(N * 0.86 - E * 0.46 + UP * 0.12)); m = unit(*(-N * 0.86 - E * 0.46 + UP * 0.12))
    eyes5(b, k.name, [(hx(548, 198, 0.026), n), (hx(548, 198, -0.026), m)], (0.0195, 0.0195), ROUND, look, COAL, "#E8622A", rim=INK, rimwide=1.2, cut=(0.32, 0.5), lw=0.17, gfine=0.16, glass=look, glow="#FF8A2A", bone="body")
    k.export(out)


def tail_share(P, W, bi):
    """The last of the coil sways a little with the tail's bone, whose joint lies near its middle."""
    i, _ = along(P); w = 0.0 * i; W[:] = 0; W[:, bi["tail"]] = w; W[:, bi["body"]] = 1 - w
    return W


if __name__ == "__main__":
    beadruin(*args())
