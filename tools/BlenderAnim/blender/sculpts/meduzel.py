# Meduzel (Carpathia No. 10158, Water / Poison) sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/meduzel.py -- <the export's Meduzel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10158-Meduzel.jpg) and its brief (CP-dex-3b, "158"): a small moon
# jellyfish: a wide clear bell, half as wide again as it is tall, with a rim of soft lobes; four pale rings round its top; its
# own small body seen through the glass, a dome on a stalk with two dark eyes set close; a fine fringe all round, its ends
# lilac; and five long thin arms that trail in slow curves. The game draws nothing see-through: the bell's glass is told by
# what is painted on it, the body's outline, the inner hem with its fringe behind it, the lights.
#
# Glass (a bell of turning drawn as one clean mesh, and what is laid on it) is taken by meduzaur.py, which it grows into.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta")
Swim, soft, disc, UPZ, EYE, K, R, C10 = s.Swim, s.soft, s.disc, s.UPZ, s.EYE, s.K, s.R, s.C10
ramp, mix, tint, tress, build, lay_eyes, steady = s.ramp, s.mix, s.tint, s.tress, s.build, s.lay_eyes, s.steady

C = dict(glass="#C3D3E8", top="#D5E3EE", teal="#A6DAE4", lilac="#B9AEE0", rim="#DCE8F1", line="#8C98C2", hem="#AEBBDC", under="#7F8CBC", ring="#C9B8D0", ringline="#9F96C0", ringin="#DDE7F2", dome="#D9E0F1", domelilac="#BDB2E2", stalk="#A9C2DE", fringe="#C4D6E8", tip="#A890D8", arm="#C4DAE8", armlilac="#BDB0E2", armedge="#93A5CC", ink="#2C2238", light="#FBFEFF")


class Glass:
    """
    A bell round an upright axis, drawn as rows from its top to its rim and back under it to a floor: rows [(t, how wide, its
    height in the picture)...]; bulge(a, t): how far out and how far up it stands more there (units), a degrees round from the
    front camera toward its right. W: the picture's Swim, its cx the axis.
    """

    def __init__(self, W, rows, floor, bulge=None, nt=46, na=252):
        self.W, self.T = W, [q[0] for q in rows]; self.r = [q[1] / W.px for q in rows]; self.z = [W.o[2] + (W.cy - q[2]) / W.px / C10 for q in rows]; self.bulge = bulge or (lambda a, t: (0 * t, 0 * t))
        g = np.linspace(0, 1, 121); L = spline([(a, b, c) for a, b, c in zip(self.T, self.r, self.z)], n=121); self.g, self.gr, self.gz = L[:, 0], L[:, 1], L[:, 2]
        t = np.linspace(0, 1, nt)[1:]; a = np.linspace(0, 360, na, endpoint=False); T, A_ = np.meshgrid(t, a, indexing="ij"); P = self.at(A_, T); m = na
        rim = P[-1]; mid = np.array((W.o[0], W.o[1], 0)); V = [P.reshape(-1, 3)]; und = []
        for f, y in floor: q = mid + (rim - mid) * (f, f, 0); q[:, 2] = np.minimum(rim[:, 2] * (1 if f > 0.93 else 0) + (0 if f > 0.93 else 1) * (W.o[2] + (W.cy - y) / W.px / C10), 9); und.append(q)
        top, low = self.at(np.zeros(1), np.zeros(1))[0], mid + UPZ * und[-1][0, 2]; V = np.vstack(V + und + [[top], [low]]); n = len(t) + len(und)
        F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)] + [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, (n - 1) * m + j, (n - 1) * m + (j + 1) % m] for j in range(m)]
        self.V, self.F = outward((V, F)); self.outer = len(t) * m; self.a, self.t = A_.ravel(), T.ravel(); self.tree = BVHTree.FromPolygons(self.V.tolist(), [list(f) for f in self.F])

    def at(self, a, t):
        a, t = np.asarray(a, float), np.asarray(t, float); out_, up = self.bulge(a, t); r = np.interp(t, self.g, self.gr) + out_; w = np.radians(a)
        return self.W.o * (1, 1, 0) + (K * np.cos(w)[..., None] + R * np.sin(w)[..., None]) * r[..., None] + UPZ * (np.interp(t, self.g, self.gz) + up)[..., None]

    def lay(self, k, look, under):
        """The bell itself, look(a, t, places) its colours."""
        c = np.tile(srgb(under), (len(self.V), 1)); c[:self.outer] = look(self.a, self.t, self.V[:self.outer]); c[-2] = look(np.zeros(1), np.zeros(1), self.V[-2:-1])[0]
        tint(k, "bell", (self.V, self.F), c, "body", surface="crystal")

    def stamp(self, k, name, a, t, size, look, rho=(0, 1), lift=0.003, n=48, m=7, outline=None, close=True):
        """A round mark on the bell about (a, t), size across (units, wide and high); look(rho, theta) its colours."""
        p = self.at(np.array([a]), np.array([t]))[0]; q, w, _, _ = self.tree.find_nearest(Vector(p)); w = np.array(w); x = unit(*np.cross(UPZ, w)); y = np.cross(w, x); V, G, H = [], [], []
        for f, up in [(f, lift) for f in np.linspace(rho[0], rho[1], m)] + [(rho[1], -0.0015)] * close:                      # its edge turned down into the bell, or its underside shows over the far side
            for h in np.linspace(0, 2 * math.pi, n, endpoint=False):
                o = f * (outline(h) if outline else 1.0); h0 = self.tree.ray_cast(Vector(p + (x * size[0] * math.cos(h) + y * size[1] * math.sin(h)) * o + w * 0.2), Vector(-w)); V.append(np.array(h0[0]) + np.array(h0[1]) * up); G.append(f); H.append(h)
        F = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(m - 1 + close) for j in range(n)]
        V = np.array(V); c = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]])
        if c @ w < 0: F = [f[::-1] for f in F]
        tint(k, name, (V, F), look(np.array(G), np.array(H)), "body", surface="crystal")


def trail(k, W, name, path, wide, tones, bone, flat=0.5, share=0.8, seg=12, n=26, edge=0.55, surface="skin"):
    """A long arm through places of the picture (x, y, how far toward the camera), broad side to it, its end round; wide: px."""
    a = np.linspace(0, math.pi / 2, 7)[1:]; D = np.array([W.deep(*p) for p in path]); tip = 1 - 1.15 * wide[-1] / W.px / np.linalg.norm(np.diff(D, axis=0), axis=1).sum(); g = np.concatenate([np.linspace(0, tip, n), tip + (1 - tip) * np.sin(a)]); L = spline([W.deep(*p) for p in path], n=81); q = np.interp(g, np.linspace(0, 1, len(wide)), wide) / W.px * np.concatenate([np.ones(n), np.cos(a)])
    V, t, w = tress(np.stack([np.interp(g * 80, np.arange(81), L[:, i]) for i in range(3)], -1), list(q), EYE, flat, seg=seg, per=1)
    c = ramp(t, [(i / (len(tones) - 2), x) for i, x in enumerate(tones[:-1])]); c = mix(c, tones[-1], edge * smoothstep(0.55, 0.95, np.abs(w)))
    tint(k, name, V, c, bone, share=lambda P, h=share: {bone: h + 0 * P[:, 0], "body": 1 - h + 0 * P[:, 0]}, surface=surface)


def body_within(k, W, tree, O, look, line, grow=5.0, lift=0.003):
    """Its own small body, seen through the glass: a filled outline of the picture with a line round it."""
    c = np.mean(O, 0); Q = [(x + (x - c[0]) / math.hypot(x - c[0], y - c[1]) * grow, y + (y - c[1]) / math.hypot(x - c[0], y - c[1]) * grow) for x, y in O]
    W.patch(k, tree, "withinline", Q, line, "body", rings=9, n=72, lift=lift, sides=(1,), surface="crystal"); W.patch(k, tree, "within", O, look, "body", rings=12, n=72, lift=lift + 0.0022, sides=(1,), surface="crystal")


def dot(u, v):
    """A small dark eye, a violet light low in it, a glint."""
    c = np.tile(srgb("#2C2238"), (len(u), 1)); c[(v < -0.35) & (np.hypot(u, v) < 0.86)] = srgb("#5E4C78"); c[np.hypot((u + 0.26) / 0.34, (v - 0.36) / 0.32) < 1] = srgb("#FFFFFF")
    return c


def eyes(k, W, G, places, half, outline, look, lid, lift=0.0055):
    """A pair of eyes on the glass, over the body drawn there."""
    k.surfaces[k.name] = (G.V, G.F, np.tile([1.0 if b == "body" else 0.0 for b in k.bones], (len(G.V), 1))); E = []
    for x, y in places:
        h = G.tree.ray_cast(Vector(W.at(x, y) + EYE * 3), Vector(-EYE)); w = unit(*(np.array(h[1]) * 0.5 + EYE)); E.append((steady(k, np.array(h[0]), w, reach=0.0016), w))
    k.eye_states(lambda st: lay_eyes(k, st, E[::-1], half, outline, look, lid, C["ink"], rimwide=1.08, shut=1.15, line=0.24, rings=16, segs=56, lift=lift))


W = Swim(506, 400, 1230, 0, off=(0.0, 0.0, 0.438))
LOBES, RING = 14, 0.27
lobe = lambda a, n=LOBES: np.abs(np.cos(np.radians(a * n / 2)))


def small(src, out):
    c = C; k = Kit(src, coat="crystal")
    G = Glass(W, [(0, 0.5, 160), (0.12, 72, 169), (0.26, 137, 198), (0.42, 193, 246), (0.58, 230, 304), (0.74, 250, 362), (0.88, 252, 414), (1.0, 238, 454)], [(0.95, 0), (0.84, 446), (0.5, 420), (0.2, 412)],
              bulge=lambda a, t: (0.006 * lobe(a) ** 0.7 * smoothstep(0.72, 1, t) * smoothstep(12, 24, np.abs((a + 180) % 360 - 180)), -0.02 * lobe(a) ** 0.7 * smoothstep(0.8, 1, t)))
    hem = lambda a: 0.775 + 0.06 * lobe(a + 180 / LOBES) ** 0.9                                                            # the inner hem, seen through: arcs that hang between the lobes
    def look(a, t, P):
        w = np.radians(a); q = ramp(t, [(0, c["top"]), (0.3, c["glass"]), (0.6, c["glass"]), (1, c["glass"])])
        q = mix(q, c["teal"], 0.85 * smoothstep(0.35, 0.95, 0.5 + 0.5 * np.cos(2 * w - 1.9)) * smoothstep(0.2, 0.42, t) * smoothstep(0.78, 0.55, t)); q = mix(q, c["lilac"], 0.95 * smoothstep(0.4, 0.95, 0.5 + 0.5 * np.cos(2 * w + 2.4)) * smoothstep(0.4, 0.62, t) * smoothstep(0.86, 0.72, t))
        d = t - hem(a); q = mix(q, c["rim"], smoothstep(-0.004, 0.004, d)); q = mix(q, c["hem"], smoothstep(-0.2, 0.2, np.cos(np.radians(a * 42)) + 0.05) * smoothstep(0.0, 0.01, d) * smoothstep(0.085, 0.07, d)); q = mix(q, c["line"], np.exp(-(d / 0.012) ** 2))
        return mix(q, c["lilac"], 0.45 * smoothstep(0.96, 1.0, t))
    G.lay(k, look, c["under"])
    # ---- the four rings round its top
    def ring(f, h): q = np.tile(srgb(c["ring"]), (len(f), 1)); return mix(mix(q, c["ringline"], (f > 0.97) * 1.0), c["ringline"], (f < 0.62) * 1.0)
    for i, a in enumerate((-42, 38, 128, 218)):
        G.stamp(k, f"ringin{i}", a, RING, (0.034, 0.034), lambda f, h: np.tile(srgb(c["ringin"]), (len(f), 1)), rho=(0.02, 0.9), lift=0.0024, m=4, n=32); G.stamp(k, f"ring{i}", a, RING, (0.0455, 0.0455), ring, rho=(0.56, 1.0), lift=0.0036, m=9)
    # ---- the lights on the glass
    W.patch(k, G.tree, "glint", [(296, 330), (298, 300), (314, 268), (336, 250), (344, 262), (332, 290), (316, 322), (304, 338)], c["light"], "body", rings=4, n=36, lift=0.003, sides=(1,), surface="crystal"); W.patch(k, G.tree, "glintdot", [(296 + 12 * math.cos(q), 370 + 15 * math.sin(q)) for q in np.linspace(0, 6.28, 9)[:-1]], c["light"], "body", rings=3, n=24, lift=0.003, sides=(1,), surface="crystal")
    G.stamp(k, "glintback", 150, 0.5, (0.02, 0.034), lambda f, h: np.tile(srgb(c["light"]), (len(f), 1)), rho=(0.02, 1), m=4, n=28)
    # ---- itself, within
    O = [(406, 392), (408, 358), (430, 324), (466, 304), (508, 298), (552, 306), (588, 330), (608, 364), (611, 396), (598, 420), (576, 436), (564, 460), (570, 488), (540, 499), (504, 494), (466, 498), (448, 486), (454, 460), (440, 432), (418, 420)]
    def within(V):
        p = W.shown(V); y = p[:, 1]; q = ramp(y, [(300, c["domelilac"]), (345, c["dome"]), (400, c["dome"]), (432, c["domelilac"]), (450, c["stalk"]), (505, c["stalk"])]); q = mix(q, "#8FA9CF", 0.8 * smoothstep(0.35, 0.7, np.cos((p[:, 0] - 508) / 60 * math.pi * 2)) * smoothstep(436, 452, y)); return mix(q, c["light"], inside(np.hypot((p[:, 0] - 455) / 20, (y - 332) / 11) - 1, 0.2))
    body_within(k, W, G.tree, O, within, c["line"], grow=3.6)
    # ---- the fringe
    rs = np.random.RandomState(158); n = 54
    for i in range(n):
        a = 360 * i / n + rs.uniform(-1, 1); w = math.radians(a); d = K * math.cos(w) + R * math.sin(w); p = G.at(np.array([a]), np.array([0.985]))[0] - d * 0.008; l = rs.uniform(0.05, 0.068); o = rs.uniform(-0.1, 0.35); x = np.cross(UPZ, d) * rs.uniform(-0.25, 0.25)
        g = np.array([0, 0.3, 0.6, 0.8, 0.92, 1.0]); L = [p + UPZ * 0.008 + (-UPZ * f + d * o * f * f + x * f * f) * l for f in g]; V, t, _ = tress(L, [0.0062, 0.0062, 0.006, 0.0062, 0.005, 0.0015], None, 1.0, seg=7, per=1); tint(k, f"fringe{i}", V, ramp(t, [(0, c["fringe"]), (0.55, c["fringe"]), (0.78, c["tip"]), (1, c["tip"])]), "body", surface="skin")
    # ---- its arms
    T = (c["arm"], c["arm"], c["armlilac"], c["armedge"])
    for nm, bone, path, wd in (("arm1", "tentacle4", [(424, 430, 0.01), (428, 540, 0.014), (424, 616, 0.02), (444, 682, 0.03), (488, 734, 0.042), (512, 796, 0.05)], (13, 16, 16, 15, 13, 14)), ("arm2", "tentacle3", [(468, 430, -0.05), (468, 540, -0.055), (470, 612, -0.06), (492, 676, -0.065), (538, 716, -0.07), (560, 774, -0.075)], (13, 15, 15, 14, 13, 14)),
                               ("arm3", "tentacle0", [(500, 430, 0.055), (494, 540, 0.062), (506, 606, 0.07), (556, 662, 0.08), (602, 718, 0.088), (600, 778, 0.09), (568, 850, 0.086)], (13, 17, 18, 17, 16, 16, 16)), ("arm4", "tentacle1", [(574, 430, 0.03), (530, 552, 0.035), (572, 624, 0.04), (640, 658, 0.045), (706, 642, 0.05), (762, 638, 0.055), (796, 680, 0.055)], (13, 16, 16, 15, 14, 14, 15)),
                               ("arm5", "tentacle2", [(560, 430, -0.045), (556, 552, -0.05), (612, 604, -0.055), (662, 650, -0.06), (664, 716, -0.065), (672, 786, -0.07)], (13, 15, 15, 14, 13, 14))): trail(k, W, nm, path, wd, T, bone)
    build(k)
    eyes(k, W, G, ((511, 387), (581, 380)), (0.0125, 0.0165), disc(), dot, c["dome"])
    k.export(out)


if __name__ == "__main__":
    small(*args())
