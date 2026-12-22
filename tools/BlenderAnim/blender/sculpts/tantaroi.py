# Tantaroi (Țânțăroi, Carpathia No. 10126), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tantaroi.py -- <the export's Tantaroi.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10126-Tantaroi.jpg) and its brief: Tantarel grown into the lord of
# the swarm. The same long needled mosquito, on a skeleton 2.2 times as large, darker and greener, its feelers thick with
# hairs, its eyes narrowed under heavier brows; and round it its swarm, fifteen small mosquitoes with pale wings: twelve
# in the air in a loose ring round wings, back and belly, three sitting on its back; and a violet light along its edges.
#
# The swarm keeps clear of the face, the bands of the belly and the legs: strewn over them it hid the body and read as
# scribble. The light is drawn where an edge would catch it: thin glowing lines along the rims of the wings, the back of the
# belly, the head and the thorax.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, unit, spline, outward, sibling, args

tt = sibling("tantarel")
m, Fur, mix, build, tint, R_, B_ = tt.m, tt.Fur, tt.mix, tt.build, tt.tint, tt.R_, tt.B_
LOOK = dict(tt.LOOK, grey="#7E8783", greyd="#3B3E42", head="#6A756C", headd="#39413E", brow="#48534C", wing="#C9BEE4", wingd="#8F82B4", violet="#7F55AC", violetd="#4C3170", eye="#CBE85A", eyed="#8DB83A", green="#6FA85E", legd="#26252D", legl="#9A9CA2")
HALO, HALOGLOW = "#B78CF0", "#8A52DC"
S = 2.2


class Swarm:
    """Small mosquitoes gathered in one piece to a bone."""

    def __init__(self, seed):
        self.rs, self.by = np.random.RandomState(seed), {}

    def one(self, c, d, up, L, bone):
        """One at c, looking along d, its back toward up, L long: a dark body with a needle and two pale wings spread in the
        plane of the picture, so that both of the game's views see them. No legs: they would be nothing but ink."""
        d = unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); x = unit(*np.cross(d, up)); V, F, C = self.by.setdefault(bone, ([], [], [])); at = sum(len(v) for v in V)
        def put(shape, colour):
            nonlocal at
            V.append(np.asarray(shape[0], float)); F.extend([[i + at for i in f] for f in shape[1]]); C.append(np.tile(srgb(colour), (len(shape[0]), 1))); at += len(shape[0])
        T = [c + d * L * 0.5, c + d * L * 0.4, c + d * L * 0.24 + up * L * 0.02, c + d * L * 0.08 + up * L * 0.04, c - d * L * 0.1, c - d * L * 0.32 - up * L * 0.06, c - d * L * 0.52 - up * L * 0.15]
        put(outward(tube(T, np.array([0.03, 0.12, 0.11, 0.16, 0.13, 0.15, 0.02]) * L, seg=9, per=2)), "#2B2C33")
        put(outward(tube([c + d * L * 0.44 - up * L * 0.02, c + d * L * 0.84 - up * L * 0.24], [L * 0.034, L * 0.008], seg=6, per=1)), "#2B2C33")
        for s, a in ((1, up * 1.0 + d * 0.12), (-1, up * 0.72 - d * 0.8)):
            a = unit(*(a + x * s * 0.3)); w = unit(*(d - a * (d @ a))); r = c + d * L * 0.05 + up * L * 0.1 + x * s * L * 0.05; n = unit(*np.cross(a, w)); u_, v_ = np.meshgrid(np.linspace(0, math.pi, 9), np.linspace(0, 2 * math.pi, 12, endpoint=False), indexing="ij")
            Q = (r + a * L * 0.41) + (a * L * 0.43 * -np.cos(u_)[..., None] + w * L * 0.165 * (np.sin(u_) * np.cos(v_))[..., None] + n * L * 0.045 * (np.sin(u_) * np.sin(v_))[..., None]); Q = Q.reshape(-1, 3)
            put(outward((Q, [[i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j] for i in range(8) for j in range(12)])), "#D3D8E6")

    def add(self, k, shares):
        for i, (b, (V, F, C)) in enumerate(self.by.items()):
            bone, share = shares.get(b, (b, None)); tint(k, f"swarm{i}", (np.vstack(V), F), np.vstack(C), bone, share=share, surface="shell")


def tantaroi(src, out):
    k = Kit(src, coat="skin"); g = tt.Gnat(k, S, LOOK, voxel=0.0036); at, C = g.at, g.C
    g.head(low=0.1); g.thorax(); fur = Fur(k, g.V, 3, 5); g.needle(); g.feelers(L=0.02, count=10, w=0.0011)
    g.belly((C["greyd"], "#66706B", "#2A2B31", "#5D6862", "#26262D", "#6B766E", "#222128", "#59645D"))
    g.squirms(); g.legs(tt.Gnat.LEGS, r=1.12)
    V_ = tt.Gnat.VEINS; W = (("R", (538, 380), (826, 152), 0.0335, -0.022, -0.062, "wingR", V_, 0.85), ("R2", (560, 384), (852, 296), 0.022, -0.012, -0.03, "wingR", V_[:5], 0.7), ("L", (506, 366), (606, 110), 0.0335, 0.018, 0.055, "wingL", V_, 0.85), ("L2", (530, 374), (742, 180), 0.022, 0.024, 0.07, "wingL", V_[:5], 0.7))
    for tag, a, b, w, d0, d1, bone, v, sh in W:
        g.wing(tag, a, b, w, d0, d1, bone, v, share=sh)
    up = np.array((0, 0, 1.0)); g.ruff(fur, 1.05)

    # the violet light along its edges
    def edge(nm, P, r, bone="body", share=None):
        Q, F = outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.15, 0.85, 1], [0.3, 1, 1, 0.2]) * r * S, seg=6, per=1)); tint(k, nm, (Q, F), np.tile(srgb(HALO), (len(Q), 1)), bone, share=share, glow=HALOGLOW, surface="shell")
    for tag, a, b, w, d0, d1, bone, v, sh in W:              # the wings' rims, just outside their own
        a_, b_ = at(*a, d0), at(*b, d1); D = b_ - a_; L = np.linalg.norm(D); D = D / L; n = -B_ - D * (-B_ @ D); n /= np.linalg.norm(n); x = np.cross(D, n); x = x if x[2] > 0 else -x; U_ = np.concatenate([np.linspace(0.12, 1, 19), np.linspace(0.97, 0.3, 14)]); s = np.array([1] * 19 + [-1] * 14)
        wd = (w + 0.0024) * S * np.interp(U_, [0, 0.12, 0.35, 0.6, 0.8, 0.92, 0.98, 1.0], [0.13, 0.4, 0.78, 1.0, 0.96, 0.7, 0.36, 0.05]); P = a_ + D * (L * U_ * 1.012)[:, None] + x * (wd * s)[:, None]
        edge(f"halo{tag}", P, 0.0025, "body", lambda P_, b=bone, q=sh: {b: np.full(len(P_), q), "body": np.full(len(P_), 1 - q)})
        P0, R0, A0 = g.drop; core = np.stack([P0 @ R_ / S / g.U + 520, 968 - P0[:, 2] / S / g.U, R0 / S], 1)
    for s, (i0, i1) in ((1, (12, 95)), (-1, (24, 92))):
        edge(f"halob{s}", [P0[i] + A0[i] * s * (R0[i] + 0.0012 * S) for i in range(i0, i1, 3)], 0.0036)
    ring = lambda cx, cy, r, a0, a1, d=0.0: [at(cx + r * math.cos(a), cy - r * math.sin(a), d) for a in np.radians(np.linspace(a0, a1, 15))]
    edge("haloh", ring(398, 428, 66, 28, 108, 0.012), 0.0028, "head"); edge("haloj", ring(398, 428, 61, -128, -52, 0.012), 0.0028, "head"); edge("halot", ring(522, 422, 70, 60, 122), 0.0028)
    Q = [at(x, y, -0.026) + (R_ * -0.78 + up * 0.62) * 0.0112 * S * f for x, y, f in ((352, 474, 1), (315, 505, 0.95), (285, 540, 0.82), (255, 576, 0.7), (228, 612, 0.55), (205, 648, 0.4))]; edge("halon", spline(Q, n=21), 0.0024, "head")

    # the swarm
    w = Swarm(9); rs = w.rs; size = 0.042 * S                  # places in the picture, how far behind its plane, the way each looks (degrees)
    for px, py, d, a in ((296, 226, 0.0, 200), (398, 150, 0.03, 165), (488, 92, -0.02, 195), (716, 104, 0.0, 200), (888, 108, -0.03, 15), (948, 214, 0.02, 190), (914, 308, -0.03, 20), (956, 402, 0.035, 165), (872, 490, 0.0, 10), (950, 576, -0.03, 200), (866, 672, 0.02, 15), (932, 738, 0.0, 170)):
        a = math.radians(a + rs.uniform(-12, 12)); w.one(at(px, py, d), R_ * math.cos(a) + up * math.sin(a), up + B_ * rs.uniform(-0.12, 0.12), size * rs.uniform(0.92, 1.08), "body")
    for i, a in ((20, 180), (44, 0)):                          # on the belly's back
        w.one(P0[i] + A0[i] * (R0[i] + 0.005 * S), np.gradient(P0, axis=0)[i] * (1 if a == 0 else -1), A0[i], size * 0.92, "body")
    w.one(at(500, 346, 0.0), -R_, up, size * 0.88, "body")
    w.add(k, {})

    build(k, g.skin(), voxel=g.V, smooth=3, band=0.0066, wband=0.026)
    NARROW = [(-1.05, -0.42), (-0.9, -0.12), (-0.4, 0.08), (0.2, 0.32), (0.72, 0.52), (1.0, 0.3), (1.02, 0.0), (0.85, -0.45), (0.4, -0.78), (-0.2, -0.84), (-0.75, -0.72)]
    g.eyes((0.57, 0.56), tt.slit(C, 0.7), NARROW)
    k.export(out)


if __name__ == "__main__":
    tantaroi(*args())
