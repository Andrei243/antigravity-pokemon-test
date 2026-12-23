# Grotle sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grotle.py -- <the export's Grotle.glb> <out.glb>
# Held to the games' own 3D picture, whose places are written here in its pixels (Photo): one deep yellow shell from a hood
# that comes down over the brow, over a high ridge to a tail that lifts to a point, its lip and its seams drawn dark; a brown
# ridge from the hood back between two great round bushes of broad blunt leaves; a small grey-green head low under the hood
# with a round eye, an open pink mouth and a yellow jaw that flares into a point at each cheek; four cone legs in tall yellow
# cuffs with three white claws. The helpers of this lot are here: Photo, solid_of, held, follow.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, loop, srgb, inside, smoothstep, unit, spline, spread, on_ell, outward, sibling, args

gr = sibling("glacirune"); Bird, ramp = gr.Bird, gr.ramp
cutout = sibling("totemsight").cutout
so = sibling("somnarna")
ex = sibling("excavabbit"); eyes_of, solid = ex.eyes_of, ex.solid


# ==== the lot's helpers ======================================================================================================
class Photo:
    """The 3D picture's own camera: yaw degrees round from the front toward +X, pitch degrees down, q metres a pixel, and the
    pixel (X0, Y0) the model's origin is seen at. Everything drawn on the picture's near side is drawn on both."""

    def __init__(self, yaw, pitch, q, X0, Y0):
        y, p = math.radians(yaw), math.radians(pitch); self.q, self.X0, self.Y0 = q, X0, Y0
        self.d = np.array([math.cos(p) * math.sin(y), -math.cos(p) * math.cos(y), math.sin(p)])
        self.r = np.array([math.cos(y), math.sin(y), 0]); self.u = np.array([-math.sin(p) * math.sin(y), math.sin(p) * math.cos(y), math.cos(p)])

    def plane(self, X, Y):
        return (np.asarray(X, float) - self.X0) * self.q, (self.Y0 - np.asarray(Y, float)) * self.q

    def flat(self, O):
        return [tuple(float(q) for q in self.plane(X, Y)) for X, Y in O]

    def mid(self, X, Y, x=0.0):
        """The place at x aside of the midline that is seen at a pixel."""
        a, c = self.plane(X, Y); y = (a - x * self.r[0]) / self.r[1]; return np.array([x, y, (c - x * self.u[0] - y * self.u[1]) / self.u[2]])

    def cast(self, tree, a, c):
        o = self.r * a + self.u * c; h = tree.ray_cast(Vector(o + self.d * 4), Vector(-self.d))
        if h[0] is None:                                                    # past the outline: the nearest skin
            h = tree.find_nearest(Vector(o + self.d * 0.15))
        return np.array(h[0]), np.array(h[1])

    def hit(self, tree, X, Y):
        return self.cast(tree, *self.plane(X, Y))

    def at(self, tree):
        def f(u, v, l):
            H = [self.cast(tree, a, c) for a, c in zip(np.ravel(u), np.ravel(v))]
            return np.array([h[0] for h in H]) + np.array([h[1] for h in H]) * np.broadcast_to(np.asarray(l, float), np.shape(u)).reshape(-1, 1)
        return f

    def mark(self, b, tree, name, O, colour, bone, lift=0.003, thick=0.006, fine=0.014, mirror=True, **kw):
        """A flat mark whose outline is the picture's, laid on a skin and on its other side."""
        b.add(name, cutout(self.at(tree), self.flat(O), lift, thick, fine), colour, bone, fuse=False, mirror=mirror, **kw)

    def line(self, b, tree, name, O, r, colour, bone, lift=0.0, n=18, mirror=True, taper=True, **kw):
        """A seam: the picture's line laid on a skin as a thin cord half sunk in it."""
        P = spline([(*q, 0) for q in self.flat(O)], n=n)[:, :2]; L = []
        for a, c in P:
            p, m = self.cast(tree, a, c); L.append(p + m * lift)
        w = np.interp(np.linspace(0, 1, n), [0, 0.12, 0.88, 1], [0.35, 1, 1, 0.35]) if taper else np.ones(n)
        b.add(name, outward(tube(L, w * r, seg=8, per=1)), colour, bone, fuse=False, mirror=mirror, **kw)

    def area(self, O, edge=0.004, near=(0, 0, 0)):
        """A paint's mask: the picture's outline seen through both sides of the body, on the half that looks this way."""
        O = np.array(self.flat(O), float); near = np.array(near, float)
        def f(P):
            Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); uv = np.stack([Q @ self.r, Q @ self.u], 1)
            return inside(signed(uv, O), edge) * ((Q - near) @ self.d > 0)
        return f


def signed(uv, O):
    """How far each point lies from an outline, below nought inside it."""
    O = np.array(O, float); d = np.full(len(uv), 9.0); inn = np.zeros(len(uv), bool); x, y = uv[:, 0], uv[:, 1]
    for a, e in zip(O, np.roll(O, -1, axis=0)):
        s = e - a; t = np.clip(((uv - a) @ s) / (s @ s + 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(uv - a - t[:, None] * s, axis=1))
        inn ^= ((a[1] > y) != (e[1] > y)) & (x < (e[0] - a[0]) * (y - a[1]) / (e[1] - a[1] + 1e-15) + a[0])
    return np.where(inn, -d, d)


def rows(T, per=6):
    """A table's rows run into one another smoothly, however many columns it has."""
    T = np.array(T, float); C = [spline(np.stack([T[:, i], np.arange(len(T)), np.zeros(len(T))], 1), per=per)[:, 0] for i in range(T.shape[1])]
    return np.stack(C, 1)


def tree_of(shape):
    V, F = shape; return BVHTree.FromPolygons(np.asarray(V).tolist(), F)


def ease_head(share):
    """The head follows its bone by a share and the body for the rest, eyes and all, so that a low head never nods into the
    ground or under its own hood. The last call before the export."""
    import bpy
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and "head" in o.vertex_groups]:
        h, b = ob.vertex_groups["head"], ob.vertex_groups["body"]
        for v in ob.data.vertices:
            w = {q.group: q.weight for q in v.groups}; a = w.get(h.index, 0)
            if a > 0:
                h.add([v.index], a * share, "REPLACE"); b.add([v.index], w.get(b.index, 0) + a * (1 - share), "REPLACE")


def follow(ob, share, fused=None):
    """What stands in front goes with the head: share(P) of every point's weight is the head's and the rest the body's, but the
    limbs'. One call after build(), so a hood, a brow and a face nod as one. fused: only so many points, the fused skin's,
    where the loose pieces already hang on what should move them."""
    G = {g.index: g.name for g in ob.vertex_groups}; body, head = ob.vertex_groups["body"], ob.vertex_groups["head"]
    P = np.array([v.co[:] for v in ob.data.vertices]); S = share(P)
    for v in list(ob.data.vertices)[:fused]:
        w = {G[g.group]: g.weight for g in v.groups}; mine = w.get("body", 0) + w.get("head", 0)
        if mine > 0:
            body.add([v.index], mine * (1 - S[v.index]), "REPLACE"); head.add([v.index], mine * float(S[v.index]), "REPLACE")


# ==== Grotle =================================================================================================================
M = Photo(45, 14, 0.0026, 226, 455)
YELLOW, YELLOWDK, YELLOWLT, SEAM = "#F2C90E", "#CFA204", "#FBE23A", "#7E5F0C"
GREEN, GREENDK, GREENLT, GSEAM = "#9FB88C", "#7F9672", "#BCD6A4", "#5C6E50"
WOOD, WOODDK = "#C98F56", "#A06B3A"
CLAW, MOUTH, TONGUE = "#ECEEF2", "#8E3038", "#D9757A"

#        y      half   lip    crown
SHELL = [(-0.63, 0.012, 0.345, 0.372), (-0.612, 0.085, 0.352, 0.43), (-0.565, 0.165, 0.395, 0.54), (-0.49, 0.235, 0.465, 0.635), (-0.39, 0.29, 0.52, 0.705), (-0.25, 0.325, 0.525, 0.76), (-0.1, 0.34, 0.49, 0.775), (0.1, 0.33, 0.445, 0.74),
         (0.3, 0.295, 0.392, 0.665), (0.48, 0.235, 0.362, 0.585), (0.64, 0.165, 0.385, 0.545), (0.78, 0.095, 0.445, 0.55), (0.88, 0.045, 0.525, 0.59), (0.925, 0.008, 0.59, 0.612)]
TAB = rows(SHELL, 6)


def swing(y):
    """The tail bends a little to +X, where the front camera sees its point stand clear of the hind leg."""
    return 0.19 * (np.clip(np.asarray(y, float) - 0.3, 0, 1) / 0.62) ** 1.8


def shell_at(i, a, lift=0.0):
    """The shell's skin: station i of the table, a degrees up from the near lip (0) over the ridge (90) to the far one (180)."""
    y, w, z0, z1 = (np.interp(i, np.arange(len(TAB)), TAB[:, c]) for c in range(4)); q = np.radians(a); e = 2 / 2.35
    return np.stack([swing(y) + (w + lift) * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** e, y, z0 + (z1 - z0 + lift) * np.abs(np.sin(q)) ** e], -1)


def add_shell(b):
    n = len(TAB); A = np.linspace(0, 180, 41); R = []
    for i in range(n):
        top = shell_at(np.full(41, i), A); lo = top[[40, 0]]; under = [lo[0] + (lo[1] - lo[0]) * f + (0, 0, min(0.03, 0.45 * (TAB[i, 3] - TAB[i, 2])) * math.sin(math.pi * f)) for f in np.linspace(0, 1, 9)[1:-1]]
        R.append(np.vstack([top, under]))
    shp = solid(np.array(R)); V = shp[0]
    up = np.concatenate([np.tile(np.concatenate([np.sin(np.radians(A)), np.zeros(7)]), n), [0.5, 0.5]])
    b.add("shell", shp, None, "body", tint=ramp(up + 0.25 * np.clip(-V[:, 1], -0.5, 0.5), [(0, YELLOWDK), (0.12, "#E4B806"), (0.45, YELLOW), (1.1, YELLOWLT)]), fuse=False, surface="shell")
    t = tree_of(shp)
    # its lip rolls out below a dark line
    f = np.arange(2, n - 2); L = np.vstack([shell_at(f, np.zeros(len(f))), shell_at(f[::-1], np.full(len(f), 180.0))])

    b.add("lip", loop(L - (0, 0, 0.004), 0.0185, seg=10, per=1), YELLOW, "body", fuse=False, surface="shell")
    f = np.arange(5, n - 5); L = np.vstack([shell_at(f, np.full(len(f), 13.0)), shell_at(f[::-1], np.full(len(f), 167.0))])
    b.add("lipline", loop(L, 0.0058, seg=8, per=1), SEAM, "body", fuse=False, surface="shell")
    # the seams from lip to ridge
    for j, (i0, i1) in enumerate(((14, 22), (45, 41), (55, 50), (63, 58), (69, 66))):
        a = np.linspace(12, 168, 33); P = shell_at(i0 + (i1 - i0) * np.sin(np.radians(a)) ** 1.3, a)
        b.add(f"seam{j}", outward(tube(P, 0.0056 * np.ones(33), seg=8, per=1)), SEAM, "body", fuse=False, surface="shell")
    # the brown ridge down the hood: a point in front, broad where the bushes grow
    O = [(8.5, 0.0), (13, 0.016), (20, 0.046), (28, 0.072), (38, 0.085), (50, 0.07), (58, 0.03), (60, 0)]; O = O + [(i, -x) for i, x in O[-2:0:-1]]
    def ridge(u, v, l):
        i = np.asarray(u) * 100; w = np.interp(i, np.arange(n), TAB[:, 1]); s = np.clip(np.asarray(v) / w, -0.98, 0.98)
        a = np.degrees(np.arccos(np.sign(s) * np.abs(s) ** 1.175)); return shell_at(i, a, np.asarray(l))
    b.add("ridge", cutout(ridge, [(i / 100, x) for i, x in O], 0.016, 0.026, 0.045), WOOD, "body", fuse=False, surface="shell")

    return t


def add_body(b):
    b.add("trunk", ell((0, -0.02, 0.345), (0.27, 0.42, 0.2)), GREEN, "body")
    b.add("loin", ell((0, 0.27, 0.35), (0.215, 0.34, 0.17), rot=(8, 0, 0)), GREEN, "body")
    b.add("tail", tube([(swing(0.45), 0.45, 0.35), (swing(0.66), 0.66, 0.38), (swing(0.8), 0.8, 0.45)], [0.13, 0.085, 0.03]), GREEN, "body")
    b.add("neck", tube([(0, -0.25, 0.37), (0, -0.42, 0.345)], [0.17, 0.135]), GREEN, "head")
    b.add("head", ell((0, -0.485, 0.34), (0.148, 0.14, 0.11)), GREEN, "head")
    b.add("snout", ell((0, -0.565, 0.306), (0.102, 0.09, 0.06)), GREEN, "head")
    for nm, bone, (hx, hy), (fx, fy) in (("leg", "leg{s}", (0.225, -0.215), (0.255, -0.255)), ("hind", "hind{s}", (0.2, 0.275), (0.24, 0.275))):
        b.add(nm, tube([(hx - 0.02, hy + 0.02, 0.37), (hx + 0.01, hy, 0.25), (fx, fy, 0.13), (fx + 0.004, fy - 0.006, 0.082)], [0.088, 0.096, 0.107, 0.116]), GREENLT, bone, mirror=True)
        b.add(nm + "pad", ell((fx + 0.004, fy - 0.008, 0.055), (0.12, 0.122, 0.055)), YELLOW, bone, mirror=True)
        c = np.array([fx + 0.004, fy - 0.008])
        b.paint(lambda P, c=c, y=fy: inside(P[:, 2] - 0.146, 0.003) * (np.hypot(np.abs(P[:, 0]) - c[0], P[:, 1] - c[1]) < 0.18), YELLOW)
        for i, a in enumerate((-40, -4, 32)):
            q = math.radians(a + 14); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([*c, 0]) + d * 0.107
            b.add(f"{nm}claw{i}", outward(tube([o + (0, 0, 0.062) - d * 0.03, o + (0, 0, 0.04) + d * 0.012, o + d * 0.052 + (0, 0, 0.008)], [0.024, 0.027, 0.004], seg=10, per=4)), CLAW, bone, fuse=False, mirror=True, surface="shell")
    b.paint(lambda P: 0.55 * smoothstep(0.3, 0.17, P[:, 2]), GREENDK, on=["trunk", "loin", "tail", "neck"])


def add_face(b, t):
    # the open mouth between the snout and the jaw, dark in front and pink behind
    b.add("gullet", ell((0, -0.505, 0.24), (0.116, 0.116, 0.042)), MOUTH, "head", fuse=False, surface="skin")
    b.add("tongue", ell((0, -0.507, 0.216), (0.122, 0.128, 0.03)), TONGUE, "head", fuse=False, surface="skin")
    J = [(0.0, -0.645, 0.183), (0.055, -0.63, 0.18), (0.107, -0.575, 0.194), (0.142, -0.5, 0.232), (0.166, -0.438, 0.284), (0.244, -0.375, 0.318)]
    b.add("jaw", outward(tube(J, [0.0175, 0.018, 0.022, 0.036, 0.055, 0.004], seg=14, per=6)), YELLOW, "head", fuse=False, mirror=True, surface="shell")
    b.add("chin", ell((0, -0.53, 0.196), (0.105, 0.12, 0.03)), YELLOWDK, "head", fuse=False, surface="shell")
    for i, L in enumerate(([(95, 367), (94, 380), (97, 392)], [(163, 336), (165, 344), (168, 354)])):
        M.line(b, t, f"faceseam{i}", L, 0.0038, GSEAM, "head", n=9)
    p, n = M.hit(t, 88, 399); b.add("nostril", ell(p, (0.0065, 0.0065, 0.008), sub=2), "#4B5A44", "head", fuse=False, mirror=True)


def add_bushes(b, seed=5):
    rs = np.random.RandomState(seed); lo, mid, hi = "#077034", "#0C9A45", "#22BC5C"
    for s, sd in ((1, "R"), (-1, "L")):
        c = np.array([0.215 * s, 0.09, 0.755 if s > 0 else 0.775]); r = np.array([0.18, 0.285, 0.165]); bone = "shrub" + sd
        b.add(f"mass{sd}", ell(c, r, rot=(-6, 0, 0)), mid, bone, surface="leaf")
        for i, d in enumerate(spread(96, turn=s)):
            d = unit(*(d + rs.normal(size=3) * 0.12)); p = c + d * r
            if d[2] < -0.6 or p[0] * s < 0.03:
                continue
            n = unit(*(d / r)); w = unit(*(0.55 * n + 0.6 * d + (0, 0, 0.12))); L = 0.15 * rs.uniform(0.78, 1.2); k = rs.uniform(0.92, 1.12)
            b.add(f"leaf{sd}{i}", tube([p - w * 0.04, p + w * L * 0.35, p + w * L * 0.7, p + w * L], np.array([0.034, 0.038, 0.029, 0.003]) * k, seg=10, per=4), mid, bone, surface="leaf")
    def rho(P):
        Q = P.copy(); Q[:, 2] += np.where(Q[:, 0] < 0, -0.02, 0); Q[:, 0] = np.abs(Q[:, 0]); return np.linalg.norm((Q - (0.215, 0.09, 0.755)) / (0.18, 0.285, 0.165), axis=1)
    b.paint(lambda P: smoothstep(1.34, 1.02, rho(P)) * 0.9, lo)
    b.paint(lambda P: smoothstep(1.22, 1.6, rho(P)) * smoothstep(0.7, 0.9, P[:, 2]), hi)
    b.paint(lambda P: 0.6 * smoothstep(0.74, 0.62, P[:, 2]), lo)


EYE = [(-0.86, -0.3), (-0.9, 0.3), (-0.55, 0.62), (0.0, 0.86), (0.6, 1.02), (0.95, 0.6), (0.98, 0.0), (0.7, -0.66), (0.1, -0.98), (-0.55, -0.8)]


def grotle(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); t = b.skin(0.0085, 4)
    add_shell(b); add_face(b, t)
    for i, L in enumerate(([(317, 326), (312, 350), (303, 374)],)):
        M.line(b, t, f"bodyseam{i}", L, 0.0046, GSEAM, "body", n=16)
    b.build(voxel=0.0128, smooth=3, band=0.006, wband=0.05)
    front = lambda P: smoothstep(-0.26, -0.47, P[:, 1])
    follow(k.ob, front)
    add_bushes(b); b.build(voxel=0.0152, smooth=1, band=0.006, wband=0.03, name="bushes")
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); p, n = M.hit(tree, 122, 373)
    n = unit(*(n * 0.75 + M.d * 0.5))
    eyes_of(b, tree, p, n, (0.057, 0.06), EYE, [(None, "#F2F3F5", None), (so.oval(0.42, 0.62, (-0.14, -0.02), n=20), "#15110F", None), (so.oval(0.15, 0.3, (-0.2, 0.12), n=12), "#FFFFFF", None)],
            "#1C1A16", brow=(0.32, 0.5), line=0.26, fine=0.02, rim=1.12)
    ease_head(0.7)
    k.export(out)


if __name__ == "__main__":
    grotle(*args())
