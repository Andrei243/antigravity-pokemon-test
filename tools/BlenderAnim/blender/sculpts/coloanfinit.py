# Coloanfinit, the endless column come alive (Carpathia No. 10198), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/coloanfinit.py -- <the export's Coloanfinit.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10198-Coloanfinit.jpg) and its brief: Coloanel grown into the whole
# column. Nine rhombs of cast bronze stand over one another in a leaning S, none touching the next: the light that holds
# them shows in every gap. Each is cut in a few great faces that meet along sharp worn edges, wide at the belt and small at
# its two plates. The largest, two thirds of the way up, is its head: two round lit eyes, each on a face of its own, under
# heavy brows of bronze drawn down. Over it lie a thin slab and another rhomb, and the topmost is turning to light: one
# side of it is gone already, and chips of it hang in the air. It stands on stub feet.
#
# Laid out on the plane of the game's front camera from the picture (ursivia's Place). The stones are hewn by planes and
# left loose, so that every edge stays an edge.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, hull, srgb, smoothstep, unit, outward, eye_look, sibling, args

c_ = sibling("clopotel")
u_, m, mix, flat, stamp, ramp = c_.u_, c_.m, c_.mix, c_.flat, c_.stamp, c_.m.ramp
rimmed = sibling("aurifer").rimmed
TOWARD, RIGHT, UP = c_.TOWARD, c_.RIGHT, c_.UP

BRONZE, BRONZELT, BRONZEHI, BRONZEDK, UMBER = "#A87D44", "#C89C5A", "#E0BC7C", "#7E5733", "#573A25"
RIM, PALE, PALEDK, GONE = "#EBCB8C", "#D8C9A6", "#B09C74", "#E9FBF6"
CYAN, LIGHT, WHITE = "#45D3E4", "#A6F2F6", "#F6FFFB"
SOCKET = "#4A3323"
AT = u_.Place(190, 965, 0.00180, 0.0); U = AT.U
SUN = unit(*(UP * 0.72 - RIGHT * 0.52 + TOWARD * 0.46))


def tones(seed, dark, mid, light, high):
    """The faces of a stone, each in a tone of its own by how it stands to the light."""
    def look(P, N, K):
        r = np.random.RandomState(seed).uniform(-1, 1, len(K)); return ramp(N @ SUN + 0.13 * r, [(-1.0, dark), (-0.72, dark), (-0.4, mid), (0.32, light), (0.6, light), (0.88, high)])
    return look


METAL = (UMBER, BRONZEDK, BRONZE, BRONZELT)


class Stone:
    """A rhomb: c its middle on the picture (px, py, depth); R half its breadth at the belt, hu and hd its heights over and
    under it, top and foot its plates as shares of R; up and low the ways its faces look, in degrees from its front; roll how
    far its right side stands up."""

    def __init__(self, c, R, hu, hd, up, low, roll=0.0, pitch=0.0, yaw=0.0, top=0.5, foot=0.5, seed=1, cutup=0.75):
        self.o = np.array(AT(*c)); a, b, y = (math.radians(v) for v in (roll, pitch, yaw)); z = unit(*(UP + RIGHT * -math.tan(a) + TOWARD * math.tan(b)))
        f = np.array((math.sin(y), -math.cos(y), 0.0)); f = unit(*(f - z * (f @ z))); self.B = np.stack([np.cross(z, f) * -1, f, z], 1); self.R, self.hu, self.hd, self.top, self.foot = R * U, hu * U, hd * U, top, foot
        rs = np.random.RandomState(seed); L = [((0, 0, 1), (0, 0, self.hu)), ((0, 0, -1), (0, 0, -self.hd))]
        self.great = []                                                                                            # the great faces over the belt, in order
        for way, h, plate, s in ((up, self.hu, top, 1), (low, self.hd, foot, -1)):
            for g, g2 in zip(way, (*way[1:], way[0] + 360)):                                                       # between two great faces, at most corners, a lesser one
                if not (way == FACE and g == -30) and rs.uniform() < cutup:
                    q = math.radians((g + g2) / 2); d = self.R * 0.955; e = np.array((math.sin(q), math.cos(q), 0)); L.append((unit(*(e * h + np.array((0, 0, s)) * (d - self.R * plate * 0.84))), e * d))
            for g in way:
                q = math.radians(g + (rs.uniform(-5, 5) if yaw == 0 else 0)); d = self.R * 0.87 * (1 + (rs.uniform(-0.05, 0.05) if yaw == 0 else 0)); e = np.array((math.sin(q), math.cos(q), 0)); n = unit(*(e * h + np.array((0, 0, s)) * (d - self.R * plate * 0.87))); L.append((n, e * d)); self.great += [(n, e * d)] if s > 0 else []
        self.faces = [(self.B @ np.array(n, float), self.o + self.B @ np.array(p, float)) for n, p in self.great]; self.planes = [(self.B @ np.array(n, float), self.o + self.B @ np.array(p, float)) for n, p in L]

    def put(self, V):
        return self.o + np.asarray(V, float) @ self.B.T


FIVE, FIVE_ = (0, 72, 144, 216, 288), (36, 108, 180, 252, 324)
FACE = (-30, 30, 97, 180, 263)
STONES = [("base", Stone((185, 868, 0), 134, 64, 64, FIVE_, FIVE, 0, seed=3, top=0.56, foot=0.62), {"body": 1.0}),
          ("one", Stone((224, 785, 4), 118, 30, 31, FIVE, FIVE_, 2, seed=5, top=0.68, foot=0.66), {"bead1": 1.0}),
          ("two", Stone((236, 710, 6), 126, 41, 40, FIVE_, FIVE, 9, seed=8, top=0.6, foot=0.6), {"bead2": 1.0}),
          ("three", Stone((203, 618, 4), 126, 43, 41, FIVE, FIVE_, 9, seed=11, top=0.6, foot=0.6), {"bead3": 0.8, "bead2": 0.2}),
          ("four", Stone((160, 530, 0), 128, 40, 44, FIVE_, FIVE, 5, seed=14, top=0.6, foot=0.58), {"bead3": 0.5, "head": 0.5}),
          ("head", Stone((137, 398, 0), 150, 89, 78, FACE, FIVE, -1, 0, 6, seed=4, top=0.46, foot=0.46), {"head": 1.0}),
          ("slab", Stone((143, 281, 2), 116, 15, 17, FIVE, FIVE_, -9, seed=21, top=0.72, foot=0.66), {"bead5": 1.0}),
          ("six", Stone((172, 219, 4), 125, 50, 36, FIVE_, FIVE, -13, seed=25, top=0.56, foot=0.62), {"bead6": 1.0}),
          ("crown", Stone((229, 124, 6), 121, 54, 45, FIVE, FIVE_, -17, seed=29, top=0.56, foot=0.6), {"crown": 0.5, "bead6": 0.5})]


def share(w):
    return lambda P, w=w: {b: np.full(len(P), q) for b, q in w.items()}


def block(k, name, planes, look, rim, w, sh, **kw):
    V, C = rimmed(planes, look, srgb(rim), w * U, 0.0, 0.9); m.tint(k, name, V, C, "body", share=sh, **kw)


def light(k, i, a, b, wa, wb):
    """What holds one stone over the next: a flat bright lens between the two plates, a little wider than they are."""
    p, q = a.put((0, 0, a.hu)), b.put((0, 0, -b.hd)); z = unit(*(a.B[:, 2] + b.B[:, 2])); r = max(a.R * a.top, b.R * b.foot) * 1.02; h = np.linalg.norm(q - p) * 0.5 + 0.008
    x = unit(*np.cross(z, TOWARD)); y = np.cross(z, x); V, F = ell((0, 0, 0), (1, 1, 1), sub=3); e = np.abs(V[:, 2]); s = np.sign(V[:, 2]) * e ** 1.0
    W = (p + q) / 2 + (np.outer(V[:, 0], x) + np.outer(V[:, 1], y)) * r + np.outer(s, z) * h; w = {}
    for d in (wa, wb):
        for n, v in d.items(): w[n] = w.get(n, 0) + v / 2
    m.tint(k, f"light{i}", outward((W, F)), ramp(e, [(0, WHITE), (0.35, LIGHT), (0.8, CYAN), (1, CYAN)]), "body", share=share(w), glow=CYAN)


def eye(u, v):
    r = np.hypot(u, v); return ramp(r, [(0, WHITE), (0.42, WHITE), (0.52, LIGHT), (0.78, CYAN), (1.0, CYAN)])


def face(k, H, V, sh):
    """An eye on each of the two front faces, in a dark ring, and a brow of bronze over it, drawn down to the middle."""
    tree = m.tree_of(V); E = []
    for i, s in enumerate((-1, 1)):
        q = math.radians(30 * s); n, p = H.faces[i]; e = np.array((math.sin(q), math.cos(q), 0)); a = H.B @ np.array((math.cos(q), -math.sin(q), 0)) * s; b = unit(*np.cross(n, a)); b = b * np.sign(b @ UP)       # a: outward across the face, b: up it
        o = np.array(p) + b * 36 * U + a * 5 * U; E.append((o, a, b, n))
        r = lambda x, y, z=0.0, o=o, a=a, b=b, n=n: o + (a * x + b * y + n * z) * U
        P = [r(-40, 18, 0), r(-39, 19, 24), r(-34, 44, 0), r(-31, 40, 26), r(6, 32, 0), r(3, 30, 36), r(8, 64, 0), r(6, 58, 28), r(48, 46, 0), r(44, 47, 18), r(42, 67, 0), r(38, 63, 14)]
        S = hull(P); W, F = S[0], S[1]; Q, C, G, at = [], [], [], 0                                                                        # its faces flat, each its own tone
        for f in F:
            t = W[list(f)]; g = unit(*np.cross(t[1] - t[0], t[2] - t[0])); g = g * (1 if g @ (t.mean(0) - W.mean(0)) > 0 else -1); Q.append(t); C.append(np.tile(ramp(np.array([g @ SUN]), [(-0.4, UMBER), (0.1, BRONZEDK), (0.5, BRONZELT), (0.9, BRONZEHI)]), (len(t), 1))); G.append(list(range(at, at + len(t)))); at += len(t)
        m.tint(k, f"brow{s}", outward((np.vstack(Q), G)), np.vstack(C), "head", share=sh, surface="metal")

    def lay(state):
        look = eye if state in ("Open", "Fierce") else eye_look(state, eye, srgb(BRONZE), srgb(SOCKET), line=0.2); shut = state in ("Shut", "Squeeze", "Smile")
        for i, (o, a, b, n) in enumerate(E):
            R = 32 * U; M = np.stack([[a @ RIGHT, -(a @ UP)], [b @ RIGHT, -(b @ UP)]], 1) * R / U; c = np.array(AT.back(o)[:2]); inv = np.linalg.inv(M)
            t = np.arange(48) * 2 * math.pi / 48; O = np.stack([np.cos(t), np.sin(t)], 1)
            if state == "Fierce":                                                                               # the brow comes down over it: cut off aslant, not lidded
                g = O[:, 1] - 0.62 * O[:, 0] - 0.12; j = np.flatnonzero((g < 0) & (np.roll(g, 1) >= 0))[0]; O, g = np.roll(O, -j, 0), np.roll(g, -j); n_ = int((g < 0).sum())
                O = np.vstack([O[:n_], O[n_ - 1] + (O[0] - O[n_ - 1]) * np.linspace(0, 1, 14)[1:-1, None]])
            ring = c + (O * 1.24 + (0, -0.04)) @ M.T; O = c + O @ M.T
            if not shut:
                stamp(k, tree, AT, f"socket{i}", [tuple(p) for p in ring], SOCKET, "head", lift=0.0012, centre=tuple(ring.mean(0)), rings=6, n=48, share=sh)
            stamp(k, tree, AT, f"eye{i}", [tuple(p) for p in O], lambda Q, c=c, inv=inv: look(*((Q[:, :2] - c) @ inv.T).T), "head", lift=0.0032, centre=tuple(O.mean(0)), rings=16, n=64, share=sh, **({} if shut else {"glow": CYAN}))
    return lay


def coloanfinit(src, out):
    k = Kit(src, coat="metal"); lay = None
    for i, (name, S, w) in enumerate(STONES):
        sh = share(w)
        if name == "crown":                                                                                       # one side of it is light already
            g = unit(*(RIGHT * 0.86 + UP * 0.42 + TOWARD * 0.28)); p = S.o + g * 26 * U
            block(k, name, S.planes + [(g, p), (unit(*(g + UP * 0.8)), p + UP * 21 * U), (unit(*(g - UP * 0.7 + TOWARD * 0.4)), p - UP * 25 * U)], tones(29, PALEDK, PALEDK, PALE, "#EADFC2"), WHITE, 5.5, sh, surface="metal")
            T = [(n, S.o + (np.array(q) - S.o) * 0.94) for n, q in S.planes]; V, C = rimmed(T + [(-g, p - g * 16 * U)], lambda P, N, K: ramp(N @ SUN, [(-0.5, LIGHT), (0.4, GONE), (0.8, WHITE)]), srgb(WHITE), 5 * U, 0.0, 0.9); m.tint(k, "gone", V, C, "body", share=sh, glow=LIGHT)
            for j, (x, y, t, r) in enumerate(((262, 38, 10, 9), (296, 40, 20, 13), (318, 72, 14, 14), (350, 124, 16, 13), (344, 60, -6, 8), (352, 90, 0, 7))):
                q = Stone((x, y, t), r, r * 0.6, r * 0.7, (0, 90, 180, 270), (45, 135, 225, 315), 25 * (-1) ** j, 10, seed=60 + j); V, C = rimmed(q.planes, tones(j, PALEDK, PALE, GONE, WHITE), srgb(WHITE), 1.5 * U, 0.0, 0.6); m.tint(k, f"chip{j}", V, C, "body", share=sh, **({"glow": LIGHT} if j % 2 else {"surface": "metal"}))
        else:
            block(k, name, S.planes, tones(i * 7 + 2, *METAL), RIM, 5.0, sh, surface="metal")
        if name == "head":
            lay = face(k, S, rimmed(S.planes, tones(1, *METAL), srgb(RIM), 5 * U)[0], sh)
        if i:
            light(k, i, STONES[i - 1][1], S, STONES[i - 1][2], w)
    for i, (x, y, t) in enumerate(((128, 940, 26), (208, 944, 74), (258, 938, -10), (176, 936, -72))):
        block(k, f"foot{i}", Stone((x, y, t), 24, 34, 21, (0, 90, 180, 270), (0, 90, 180, 270), 0, seed=40 + i, top=0.7, foot=0.82).planes, tones(i, *METAL), RIM, 3.0, share({"body": 1.0}), surface="metal")
    u_.build(k, None, voxel=0.02, smooth=1)
    c_.eye_states(k, lay); k.export(out)


if __name__ == "__main__":
    coloanfinit(*args())
