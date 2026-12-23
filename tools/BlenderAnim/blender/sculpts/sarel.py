# Sarel, the salt crystal (Carpathia No. 10133), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sarel.py -- <the export's Sarel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10133-Sarel.jpg) and its brief (CP-dex-3-river-and-caves.md, "133.
# Sarel: a salt crystal"): a cube of rose salt as it is sawn out of a mine, nine hewn slabs that have settled a little out of
# true, their corners broken, clouds of white and rose in the stone, a crack here and there. One slab, an L that rises to the
# top on its right, is its face: two heavy lids half down over tired eyes, a bag under each, a small sulking mouth. Four stubs
# of cut salt for feet.
#
# The hewn stone of the line is here, for salinax.py, aurel.py, aurifer.py, namolcan.py and ghetel.py too (sibling("sarel")):
# cut (a block as the planes that cut it), Hewn (its faces, each a fine grid of its own, so that its edges stay hard and its
# faces can take clouds, beds, veins and cracks), at_size. It is drawn 1 tall and made the export's size at the end.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector
from sculptkit import Kit, srgb, smoothstep, unit, outward, eye_look, polygon, sibling, args

m = sibling("murgila")
mix, ramp = m.mix, m.ramp
noise = sibling("mumapadura").noise

WHITE, CLOUD, PINK, ROSE, DUSK = "#E4DFE0", "#D0CBD0", "#E3BDB4", "#CF978C", "#BC8D85"
LID = "#E9E3E4"; CRACK, INNER, INK = "#8A6460", "#7C5C5A", "#3B2228"
SIZE = 0.326


# ==== hewn stone =====================================================================================================================
def turned(deg):
    """The three ways of a block turned by degrees about x, y and z (rows)."""
    from mathutils import Euler
    return np.array(Euler([math.radians(a) for a in deg]).to_matrix()).T


def cut(c, half, seed, turn=(0, 0, 0), edge=0.12, corner=0.24, lean=3.0, true=(), plain=(), chips=(), rough=0.5):
    """
    A block as it was cut: planes (way out, a place on it). half: its half sizes; edge, corner: how much of its edges and its
    corners is broken off, as shares of its least half size; lean: how far its faces are out of true, in degrees; true: the
    faces that stay true ("-y"); plain: the edges and faces' corners left whole, by the faces that meet there ("-y+z", or a
    face alone for all of its own); chips: more planes, in the block's own ways, (way out, how far out as a share of half).
    """
    rs = np.random.RandomState(seed); M = turned(turn) if np.ndim(turn) == 1 else np.array(turn, float); h = np.array(half, float); g = h.min(); c = np.array(c, float); L = []
    name = lambda a, s: ("+" if s > 0 else "-") + "xyz"[a]
    def add(n, p): L.append((np.array(n, float) @ M, np.array(p, float) @ M + c))
    for a in range(3):
        for s in (1, -1):
            n = np.zeros(3); n[a] = s; t = rs.uniform(-1, 1, 3) * math.tan(math.radians(lean)); t[a] = 0
            add(unit(*(n if name(a, s) in true else n + t)), n * h)
    left = lambda *fs: any(all(x in fs for x in [p[i:i + 2] for i in range(0, len(p), 2)]) for p in plain)
    for a, b in ((0, 1), (0, 2), (1, 2)):
        for s in (1, -1):
            for t in (1, -1):
                q = rs.uniform(1 - rough, 1 + rough); w = rs.uniform(0.55, 1.45, 2)
                if left(name(a, s), name(b, t)): continue
                n = np.zeros(3); n[a], n[b] = s * w[0], t * w[1]; n = unit(*n); p = np.zeros(3); p[a], p[b] = s * h[a], t * h[b]; n2 = unit(*(n + rs.uniform(-0.06, 0.06, 3) * (0 if name(a, s) in true and name(b, t) in true else 1))); add(n2, p - n * edge * g * q)
    for s in (1, -1):
        for t in (1, -1):
            for u in (1, -1):
                q = rs.uniform(1 - rough, 1 + rough) if rs.rand() < 0.75 else rs.uniform(1.4, 1.9); w = rs.uniform(0.6, 1.4, 3)
                if left(name(0, s), name(1, t), name(2, u)): continue
                add(unit(s * w[0], t * w[1], u * w[2]), np.array((s, t, u)) * h - unit(s, t, u) * corner * g * q)
    for n, d in chips:
        n = unit(*n); add(n, n * np.abs(n * h).sum() * d)
    return L


def ball(c, r, n, seed, turn=(0, 0, 0), depth=(0.86, 1.0), flat=()):
    """A boulder: n faces cut round an ellipsoid. flat: faces of one's own, (way out, how far out as a share of its radius)."""
    from sculptkit import spread
    rs = np.random.RandomState(seed); M = turned(turn) if np.ndim(turn) == 1 else np.array(turn, float); r, c = np.array(r, float), np.array(c, float); L = []
    for v, d in [(v, rs.uniform(*depth)) for v in unitrows(spread(n, 0.37 + seed) + rs.uniform(-0.25, 0.25, (n, 3)))] + [(unit(*v), d) for v, d in flat]:
        L.append((unit(*(v / r)) @ M, (v * r * d) @ M + c))
    return L


def unitrows(V): return V / np.linalg.norm(V, axis=1, keepdims=True)


class Hewn:
    """
    The solid that planes leave of a cube, its faces each a grid of its own points no further than step apart. V its points, F its
    faces, N the way out of each point's face, E how far each point is from its face's rim, K which face it is on. hidden: ways
    nobody looks from, whose faces are left coarse.
    """
    def __init__(self, planes, step=0.02, big=6.0, hidden=()):
        c = np.mean([p for _, p in planes], axis=0); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=big)
        for v in bm.verts: v.co += Vector(c)
        for n, p in planes:
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(p), plane_no=Vector(n), clear_outer=True, dist=1e-6)
            e = [g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
            if len(e) > 2: bmesh.ops.contextual_create(bm, geom=e)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=min(step * 0.12, 0.0025))
        polys = [np.array([v.co[:] for v in f.verts]) for f in bm.faces if f.calc_area() > 1e-6]; self.corners = np.array([v.co[:] for v in bm.verts]); self.middle = self.corners.mean(0); bm.free()
        self.polys = []
        for q in polys:
            n = np.cross(q, np.roll(q, -1, 0)).sum(0); n = n / np.linalg.norm(n)
            if n @ (q.mean(0) - self.middle) < 0: q, n = q[::-1], -n
            self.polys.append((q, n))
        V, F, N, E, K = [], [], [], [], []
        for i, (q, n) in enumerate(self.polys):
            bm = bmesh.new(); f = bm.faces.new([bm.verts.new(v) for v in q]); bmesh.ops.triangulate(bm, faces=[f])
            fine = step * (6 if any(n @ unit(*h) > 0.8 for h in hidden) else 1)
            for _ in range(9):
                e = [x for x in bm.edges if x.calc_length() > fine]
                if not e: break
                bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3], quad_method="SHORT_EDGE")
            if len(bm.edges) > 6: bmesh.ops.beautify_fill(bm, faces=bm.faces[:], edges=[x for x in bm.edges if len(x.link_faces) == 2])
            bm.verts.index_update(); P = np.array([v.co[:] for v in bm.verts]); G = [[v.index for v in x.verts] for x in bm.faces]; bm.free()
            a, b = P[G[0][1]] - P[G[0][0]], P[G[0][2]] - P[G[0][0]]
            G = [g if np.cross(P[g[1]] - P[g[0]], P[g[2]] - P[g[0]]) @ n > 0 else g[::-1] for g in G]
            d = np.full(len(P), 9.0)
            for p0, p1 in zip(q, np.roll(q, -1, 0)):
                t = p1 - p0; w = np.cross(n, t); w = w / max(np.linalg.norm(w), 1e-9); d = np.minimum(d, np.abs((P - p0) @ w))
            at = sum(len(v) for v in V); V.append(P); F += [[j + at for j in g] for g in G]; N.append(np.tile(n, (len(P), 1))); E.append(d); K.append(np.full(len(P), i))
        self.V, self.F, self.N, self.E, self.K = np.vstack(V), F, np.vstack(N), np.hstack(E), np.hstack(K)

    def dent(self, f):
        """The whole of it moved by f(V): one way for one place, so that its faces stay joined at their edges."""
        self.V = self.V + f(self.V); return self

    def without(self, f):
        """Some of its faces left out: those whose middles f(M) gives more than a half (where another block stands on it)."""
        M = np.array([self.V[g].mean(0) for g in self.F]); keep = np.asarray(f(M), float) <= 0.5; self.F = [g for g, k in zip(self.F, keep) if k]; u = np.unique(np.concatenate([np.array(g) for g in self.F])); to = np.full(len(self.V), -1); to[u] = np.arange(len(u))
        self.F = [[int(to[i]) for i in g] for g in self.F]; self.V, self.N, self.E, self.K = self.V[u], self.N[u], self.E[u], self.K[u]; return self

    @property
    def shape(self): return self.V, self.F


def lots(pieces):
    """Hewn blocks and (V, F) shapes as one shape."""
    return m.join([p.shape if isinstance(p, Hewn) else p for p in pieces])


def crack(P, C, colour, place, way, long, width=0.006, zig=0.02, wave=9.0, seed=0.0, face=None, k=0.95):
    """A crack run across a stone where a wavering plane meets it: about place, square to way (the plane's), to long either side;
    it narrows to nothing. face: the way the skin must look."""
    d = P - np.array(place, float); w = unit(*way); s = d @ w; r = np.linalg.norm(d - s[:, None] * w, axis=1)
    t = d @ unit(*np.cross(w, (0.31, 0.2, 0.93) if abs(w[2]) < 0.8 else (0.3, 0.95, 0.1))); s = s - zig * (2 * np.abs(2 * ((t * wave + seed) % 1) - 1) - 1) * 0.5 - zig * 0.35 * np.sin(t * wave * 15 + seed)
    h = width * np.clip(1 - r / long, 0, 1) ** 0.6; return mix(C, colour, smoothstep(h + 0.0045, np.maximum(h - 0.0045, -0.001), np.abs(s)) * (r < long) * k)


def at_size(k, size):
    """Everything built so far made size times as large about the ground under its middle, just before the export."""
    for o in bpy.data.objects:
        if o.type == "MESH": o.data.transform(Matrix.Scale(size, 4)); o.data.update()


# ==== salt ===========================================================================================================================
def salt(B, seed=0.0, rose=0.0, clouds=1.0, rim=0.016):
    """The colours of a block of rose salt: clouds of white, pale grey, pink and rose with soft drawn borders, a white worn rim."""
    P = B.V * clouds * 1.55 + seed * 0.37; a = noise(P, 0.24, seed) + 0.35 * noise(P, 0.62, seed + 2) + rose; b = noise(P, 0.31, seed + 5.0) + 0.3 * noise(P, 0.8, seed)
    C = np.tile(srgb(WHITE), (len(P), 1)); e = 0.05
    C = mix(C, CLOUD, smoothstep(0.05 - e, 0.05 + e, b) * 0.9); C = mix(C, PINK, smoothstep(0.12 - e, 0.12 + e, a)); C = mix(C, ROSE, smoothstep(0.55 - e, 0.55 + e, a) * 0.85)
    C = mix(C, "#FFFFFF", smoothstep(rim, rim * 0.45, B.E) * (0.35 + 0.45 * (noise(P, 0.9, 3.0) > -0.2)))
    return mix(C, DUSK, smoothstep(0.2, -0.75, B.N[:, 2]) * 0.55)


def tired_eye(white="#FBF9F8", iris="#5A3A40", lid=LID, low=0.12):
    """An eye under a heavy lid: u to the outside, v up; the lid's edge a thick dark line at low."""
    def look(u, v):
        C = np.tile(srgb(white), (len(u), 1)); r = np.hypot(u + 0.06, (v - 0.12) * 0.86); C = mix(C, iris, smoothstep(0.5, 0.45, r)); C = mix(C, INK, smoothstep(0.33, 0.28, r))
        C = mix(C, "#CFC4C6", smoothstep(-0.02, 0.1, v - low + 0.2) * (r > 0.46) * 0.8); C[np.hypot(u + 0.2, v + 0.1) < 0.09] = srgb("#FFFFFF")
        C = mix(C, INK, smoothstep(0.86, 0.92, np.hypot(u, v))); C[v > low] = srgb(INK); return C
    return look


MOON = [(-1.0, 0.33), (-0.93, -0.2), (-0.72, -0.62), (-0.36, -0.92), (0.0, -1.0), (0.36, -0.92), (0.72, -0.62), (0.93, -0.2), (1.0, 0.33), (0.5, 0.36), (0, 0.37), (-0.5, 0.36)]


DOME = [(math.cos(a), math.sin(a) if math.sin(a) > 0 else 0.35 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]


def dome(k, p, n, half, up=(0, 0, 1), lid=LID, eps=0.003, crease="#A28E96"):
    """The heavy lid itself, a half round over the eye with the fold above it."""
    k.decal(p, n, half, lambda u, v: mix(np.tile(srgb(lid), (len(u), 1)), crease, smoothstep(0.84, 0.9, np.hypot(u, v)) * (v > 0)), up=up, eps=eps, rings=14, segs=56, outline=polygon(DOME))


def tired_eyes(k, places, half, surface, also=None, lid=LID, lift=0.005, look=None, line=0.2, tilt=0.0):
    """Both eyes in five states; places: (side, place, way out). A shut eye is the lid over the whole of it. tilt: how far they fall
    to the outside, in degrees."""
    way = lambda s: (math.sin(math.radians(tilt)) * s, 0, math.cos(math.radians(tilt)))
    keep = k.name; k.name = surface; E = [(s, m.steady(k, p, n, way(s), reach=0.003), n) for s, p, n in places]; k.name = keep; look = look or tired_eye(lid=lid); I, L = srgb(INK), srgb(lid)
    ROUND = [(math.cos(a), math.sin(a) * (0.72 if math.sin(a) > 0 else 1)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    def lay(state):
        if also is not None: also(state)
        f = eye_look(state, look, L, I, line=line); shape = MOON if state in ("Open", "Fierce") else ROUND
        if state == "Fierce":
            def f(u, v):
                C = look(u, v + 0.0); e = 0.02 + 0.42 * u; C[v > e] = L; C[np.abs(v - e) < 0.13] = I; return C
        for s, p, n in E:
            o = polygon([(u * s, v) for u, v in (shape if s > 0 else shape[::-1])]); k.decal(p, n, half, lambda u, v, s=s, f=f: f(u * s, v), up=way(s), eps=lift, rings=16, segs=56, outline=o)
    k.eye_states(lay, surface=surface)


# ==== Sarel ==========================================================================================================================
EYES = ((1, 0.15), (-1, -0.2)); EYE_Z = 0.515; FRONT = -0.4


def lids(V):
    """The face's own relief on the flat of its slab: a low swelling for each eye, whose lower half is the bag under it."""
    d = np.zeros((len(V), 3)); f = smoothstep(FRONT + 0.03, FRONT + 0.012, V[:, 1])
    for s, x in EYES:
        q = np.hypot((V[:, 0] - x) / 0.1, (V[:, 2] - EYE_Z + 0.012) / 0.082); d[:, 1] -= 0.014 * np.clip(1 - q * q, 0, 1) ** 0.8 * f
    return d


def add_lids(k):
    """A heavy lid over each eye, a piece of its own: half a loaf laid against the slab, cut flat at its lower edge."""
    n = 41; a = np.linspace(0, math.pi, n); R = np.array([1.0, 0.985, 0.95, 0.88, 0.78, 0.64, 0.47, 0.28, 0.1])
    for s, x in EYES:
        V = [np.column_stack([x + 0.114 * r * np.cos(a), np.full(n, FRONT + 0.004 - 0.044 * math.sqrt(1 - r * r) - 0.006 * (r < 1)), EYE_Z + 0.017 + 0.078 * r * np.sin(a)]) for r in R] + [np.array([(x, FRONT - 0.046, EYE_Z + 0.017)])]; V = np.vstack(V); m_ = len(R)
        F = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(m_ - 1) for j in range(n - 1)] + [[(m_ - 1) * n + j, (m_ - 1) * n + j + 1, m_ * n] for j in range(n - 1)]
        q = np.hypot((V[:, 0] - x) / 0.114, (V[:, 2] - EYE_Z - 0.017) / 0.078); C = mix(np.tile(srgb(LID), (len(V), 1)), "#A28E96", smoothstep(0.93, 0.98, q) * 0.9); B = [i * n for i in range(m_)] + [m_ * n] + [i * n + n - 1 for i in range(m_)][::-1]; at = len(V)
        V = np.vstack([V, V[B] + (0, 0, 0.0002)]); C = np.vstack([C, np.tile(srgb(INK), (len(B), 1))]); F.append([at + i for i in range(len(B))]); m.tint(k, f"lid{s}", outward((V, F)), C, "body")


def slabs():
    """The nine slabs: (block, seed of its clouds, how rosy), the face's two parts first."""
    g = 0.004; L = []
    def put(x0, x1, y0, y1, z0, z1, seed, rose, step=0.036, **kw):
        c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); h = [(0, 0, 1 if z1 < 0.9 else 0.01)] + [(0, 0, -1)] * (z0 > 0.2) + ([(0, 1 if y1 < 0.1 else -1, 0)] if y1 < 0.1 or y0 > -0.1 else []) + ([(1 if c[0] < 0 else -1, 0, 0)] if x1 - x0 < 0.6 and y0 > -0.1 else [])
        L.append((Hewn(cut(c, ((x1 - x0) / 2 - g, (y1 - y0) / 2 - g / 2, (z1 - z0) / 2 - g), seed, **kw), step, hidden=h[(z1 > 0.9 or seed == 1):]), seed, rose))
    put(-0.415, 0.415, FRONT, 0.02, 0.335, 0.665, 1, -0.1, step=0.02, true=("-y", "+x", "+z"), plain=("+z",), edge=0.17, corner=0.3, lean=2)
    put(-0.045, 0.415, FRONT, 0.02, 0.657, 0.94, 1, 0.0, step=0.02, true=("-y", "+x", "-z"), plain=("-z",), edge=0.17 * 161 / 137.5, corner=0.4, lean=2)
    put(-0.42, -0.04, -0.395, 0.01, 0.672, 0.92, 3, 0.05, turn=(2, -3, 2), edge=0.15, corner=0.34)
    put(-0.4, 0.03, 0.01, 0.42, 0.675, 1.0, 4, -0.05, turn=(-2, 2, -3), edge=0.16, corner=0.34)
    put(0.025, 0.435, 0.01, 0.42, 0.675, 0.975, 5, 0.15, turn=(1, 3, -2), edge=0.15, corner=0.36)
    put(-0.415, 0.02, 0.01, 0.415, 0.33, 0.685, 6, 0.0, turn=(0, 0, 2), edge=0.13, corner=0.3)
    put(0.01, 0.46, 0.015, 0.42, 0.325, 0.69, 7, 0.12, turn=(0, 0, -2), edge=0.14, corner=0.34, chips=(((1, -0.5, 0.45), 0.76), ((1, 0.5, -0.5), 0.76)))
    put(-0.41, 0.0, -0.415, 0.0, 0.115, 0.345, 8, 0.05, turn=(0, -1, -1), edge=0.17, corner=0.38, step=0.028)
    put(-0.004, 0.42, -0.42, 0.0, 0.1, 0.345, 9, 0.12, turn=(1, 1, 1), edge=0.17, corner=0.38, step=0.028)
    put(-0.41, 0.01, 0.0, 0.41, 0.115, 0.34, 10, 0.1, turn=(0, 1, 1), edge=0.17, corner=0.36)
    put(0.0, 0.42, 0.0, 0.41, 0.125, 0.34, 11, 0.05, turn=(-1, -1, -2), edge=0.17, corner=0.38)
    return L


def sarel(src, out):
    k = Kit(src, coat="shell"); L = slabs()
    core = Hewn(cut((0, 0.0, 0.53), (0.375, 0.37, 0.38), 77, edge=0.1), 0.2); k.add("core", core.shape, INNER, "body", fuse=False)
    L[0][0].without(lambda M: (M[:, 2] > 0.6605) * (M[:, 0] > 0.0)); L[1][0].without(lambda M: M[:, 2] < 0.6615)
    CR = {0: (((0.35, -0.4, 0.4), (0.9, 0, 0.5), 0.13), ((0.41, -0.2, 0.62), (0, 0.8, 0.35), 0.2)), 1: (((0.3, -0.4, 0.86), (0.75, 0, 0.6), 0.14), ((0.41, -0.2, 0.62), (0, 0.8, 0.35), 0.2)), 8: (((0.25, -0.42, 0.24), (0.8, 0, 0.4), 0.12),)}
    for i, (B, seed, rose) in enumerate(L):
        if i < 2: B.E = np.where((np.abs(B.V[:, 2] - 0.661) < 0.03) & (B.V[:, 0] > -0.02), 1, B.E)          # the two parts of the face's slab are one
        C = salt(B, seed, rose)
        for p, w, l in CR.get(i, ()): C = crack(B.V, C, CRACK, p, w, l, width=0.009, zig=0.035, wave=7, seed=seed)
        if i == 0:
            for s, x in EYES:                                                                       # the lid pale, the bag a shade darker, a line of shade under it
                q = np.hypot((B.V[:, 0] - x) / 0.1, (B.V[:, 2] - EYE_Z + 0.012) / 0.082); f = (B.V[:, 1] < FRONT + 0.03) & (q < 1.3); lo = B.V[:, 2] < EYE_Z + 0.025; C = mix(C, "#CDBEC2", f * lo * smoothstep(1.02, 0.9, q) * 0.85)

            B.dent(lids)
        m.tint(k, f"slab{i}", B.shape, C, "body")
    P, F = L[0][0].shape
    for s, b in ((1, "legR"), (-1, "legL")):
        for y, sd in ((-0.2, 20), (0.2, 23)):
            B = Hewn(cut((0.215 * s, y, 0.095), (0.092, 0.088, 0.095), sd + s, edge=0.24, corner=0.34, lean=3, true=("-z",)), 0.034); t = 1 - 0.32 * smoothstep(0.17, 0.0, B.V[:, 2]); B.V[:, 0] = 0.215 * s + (B.V[:, 0] - 0.215 * s) * t; B.V[:, 1] = y + (B.V[:, 1] - y) * t
            m.tint(k, f"foot{b}{sd}", B.shape, mix(salt(B, sd, 0.15), DUSK, np.full(len(B.V), 0.35)), b)
    add_lids(k); m.build(k)
    bi = k.bones.index("body"); W = np.zeros((len(P), len(k.bones))); W[:, bi] = 1; k.surfaces["face"] = (P, F, W)
    mouth = polygon([(-1, -0.55), (-0.75, 0.1), (-0.35, 0.75), (0.05, 0.62), (0.4, 0.95), (0.8, 0.35), (1, -0.35), (0.6, -0.45), (0.1, -0.05), (-0.5, -0.4)])
    def lip(state):

        k.decal((-0.032, FRONT, 0.432), (0, -1, 0), (0.05, 0.024), lambda u, v: mix(np.tile(srgb("#BC7F7C"), (len(u), 1)), INK, smoothstep(0.62, 0.72, np.hypot(u, v))), eps=0.005, rings=10, segs=48, outline=mouth)
        k.decal((-0.032, FRONT, 0.392), (0, -1, 0), (0.026, 0.008), "#C9B4B6", eps=0.004, rings=5, segs=24)
    tired_eyes(k, [(s, (x, FRONT, EYE_Z), (0, -1, 0)) for s, x in EYES], (0.095, 0.066), "face", also=lip)
    at_size(k, SIZE); k.export(out)


if __name__ == "__main__":
    sarel(*args())
