# Murgila, the brother of dusk (Carpathia No. 10246), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/murgila.py -- <the export's Murgila.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10246-Murgila.jpg) and its brief: a tall dark horse of dusk at a
# walk, its head carried low as if it pulled the evening behind it. Bay red over barrel and rump, violet on the
# shoulder and the breast, night indigo down slender legs to dark hooves; a long plum face with a heavy-lidded amber
# eye, a donkey's long ears. Its mane is a bank of dusk cloud as deep as its neck, indigo below and violet where the
# last light is on it, that streams away over the back in plumes drawn out to curling wisps, and its tail is the same
# cloud falling in an S and going to grey smoke; the first yellow stars are in both. The day's last light glows in
# jagged ember cracks down from the ridge of its back. The sparks in the air are a drawn effect and are left out.
#
# The four steeds' frame is here; miezila.py, zorila.py and nazdravan.py take it through sibling("murgila"): loft (a
# body, a leg, a neck or a head as one swelling, narrowing form), foreleg and hindleg (bent where a horse's bend, each
# foot set down where it is asked), Head (a head authored level and facing front, then carried), melt (many shapes run
# into one skin), tint and build (a colour for every point), cloud, tress (a waving lock), bolt (a crack laid on a flank).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, lathe, sheet, slab, srgb, inside, smoothstep, unit, spline, frames, eye_look, outward, sibling, args

steady = sibling("tripluma").steady

FRONT, BACK = unit(0.52, -0.85, 0.17), unit(-0.52, 0.85, 0.17)            # where the game's two cameras stand


# ==== the frame of the four steeds =============================================================================================
def ramp(t, stops):
    """Colours along t: stops is [(t, colour)...]; gives N x 3 linear colours."""
    t = np.atleast_1d(np.asarray(t, float)); T = [s[0] for s in stops]; C = np.array([srgb(s[1]) for s in stops])
    return np.stack([np.interp(t, T, C[:, i]) for i in range(3)], -1)


def mix(C, colour, m):
    """C with a colour (one, or one a point) laid over it by m, 0 to 1 at each point."""
    c = srgb(colour) if isinstance(colour, str) else np.asarray(colour, float)
    m = np.clip(m, 0, 1)[:, None]
    return C * (1 - m) + c * m


def loft(rows, ref, per=5, seg=22, sq=2.0, side=(1.0, 0, 0)):
    """
    A closed form through rows of (place, half its width across side, how far it reaches against ref, how far along ref),
    smooth from row to row and rounded at both ends: a trunk (ref up), a leg (ref back), a neck, a head. sq: 2 is round,
    more is squarer.
    """
    P = spline([r[0] for r in rows], per=per)
    R = np.maximum(spline([r[1:4] for r in rows], per=per), 0.004)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = np.array(side, float)[None] - T * (T @ np.array(side, float))[:, None]; A /= np.linalg.norm(A, axis=1, keepdims=True)
    B = np.cross(T, A); B *= np.where(B @ np.array(ref, float) < 0, -1.0, 1.0)[:, None]
    th = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    c, s = np.sign(c) * np.abs(c) ** (2 / sq), np.sign(s) * np.abs(s) ** (2 / sq)
    rings = []
    def ring(i, off, g):
        rings.append(P[i] + T[i] * off + A[i] * (R[i, 0] * g * c)[:, None] + B[i] * (np.where(s > 0, R[i, 2], R[i, 1]) * g * s)[:, None])
    e0, e1 = R[0].min() * 0.8, R[-1].min() * 0.8
    ring(0, -e0 * 0.87, 0.5); ring(0, -e0 * 0.5, 0.87)
    for i in range(len(P)):
        ring(i, 0, 1)
    ring(-1, e1 * 0.5, 0.87); ring(-1, e1 * 0.87, 0.5)
    V = np.vstack(rings + [[P[0] - T[0] * e0], [P[-1] + T[-1] * e1]]); m = len(rings)
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
    F += [[m * seg, (j + 1) % seg, j] for j in range(seg)] + [[m * seg + 1, (m - 1) * seg + j, (m - 1) * seg + (j + 1) % seg] for j in range(seg)]
    return outward((V, F))


def trunk(k, rows, colour="#808080", name="trunk", sq=2.15):
    """The body as one form from the breast to the buttocks: rows of (y, z, half width, down to the belly, up to the back)."""
    k.add(name, loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in rows], (0, 0, 1), sq=sq, seg=28), colour, "body")


def knee(a, b, l1, l2, way):
    """Where a leg bends between a and b (y, z) with bones l1 and l2, toward way (-1 ahead, 1 behind)."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = min(np.linalg.norm(d), (l1 + l2) * 0.9995); d = d / np.linalg.norm(d)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - x * x, 0))
    n = np.array([-d[1], d[0]]); n = n if n[0] * way > 0 else -n
    return a + d * x + n * h


def shank(k, name, s, top, foot, l1, l2, way, x0, x1, prof, bone, colour, pastern=0.03, back=1.0):
    """A leg below the trunk as one form: down the upper bone, over the joint, down the cannon, over the fetlock to the hoof."""
    top, foot = np.array(top, float), np.array(foot, float)
    fet = foot + (pastern * back, 0.082)                                     # the fetlock stands behind the hoof and over it
    j = knee(top, fet, l1, l2, way)
    rows = []
    for seg_, f, w, a, b in prof:
        y, z = {0: lambda: top + (j - top) * f, 1: lambda: j + (fet - j) * f, 2: lambda: fet + (foot + (0.004, 0.04) - fet) * f}[seg_]()
        t = (top[1] - z) / (top[1] - 0.03)
        rows.append(((s * (x0 + (x1 - x0) * t), y, z), w, a, b))
    k.add(name, loft(rows, (0, 1, 0)), colour, bone)
    return j, fet


# (which stretch, how far along it, half width, ahead, behind)
FORE = ((0, 0.0, 0.056, 0.066, 0.076), (0, 0.3, 0.05, 0.058, 0.06), (0, 0.62, 0.037, 0.04, 0.042), (0, 0.88, 0.034, 0.036, 0.033), (1, 0.02, 0.0385, 0.044, 0.036), (1, 0.2, 0.029, 0.03, 0.031),
        (1, 0.42, 0.0245, 0.025, 0.028), (1, 0.78, 0.025, 0.025, 0.029), (2, 0.0, 0.0315, 0.029, 0.037), (2, 0.55, 0.026, 0.026, 0.027), (2, 1.0, 0.03, 0.031, 0.03))
HIND = ((0, 0.0, 0.062, 0.082, 0.088), (0, 0.3, 0.052, 0.062, 0.066), (0, 0.62, 0.037, 0.043, 0.044), (0, 0.9, 0.0335, 0.036, 0.038), (1, 0.0, 0.0365, 0.034, 0.05), (1, 0.2, 0.0285, 0.028, 0.034),
        (1, 0.45, 0.025, 0.026, 0.029), (1, 0.8, 0.0255, 0.026, 0.03), (2, 0.0, 0.032, 0.03, 0.038), (2, 0.55, 0.027, 0.027, 0.028), (2, 1.0, 0.031, 0.032, 0.031))


def grown(prof, wide=1.0, low=1.0):
    """A leg's profile made heavier or finer: wide at its top, low from the knee down."""
    G = {0: lambda f: wide + (low - wide) * f, 1: lambda f: low, 2: lambda f: low}
    return [(q, f, *(v * G[q](f) for v in r)) for q, f, *r in prof]


def hoof(k, name, at, r, h, colour, bone, lean=0.22, seg=30):
    """A hoof: a drum that slopes forward and flares to the ground, loose so that its rim stays crisp."""
    V, F = lathe((0, 0, 0), (0, 0, 1), [(0, 0.0), (r * 1.0, 0.0), (r * 1.04, 0.007), (r * 0.86, h * 0.86), (r * 0.76, h), (0, h)], seg=seg)
    V = V * (1, 1.12, 1); V[:, 1] -= (h - V[:, 2]) * lean
    k.add(name, (V + np.array(at, float), F), colour, bone, fuse=False, surface="shell")


def cloven(k, name, x, y, r, h, colour, bone):
    """Two toes with the split between them."""
    for g in (1, -1):
        rows = [((x + g * r * a, y - r * lean, z * h), r * w, r * fr, r * bk) for a, lean, z, w, fr, bk in ((0.56, 0.2, 0.0, 0.53, 1.12, 0.9), (0.54, 0.13, 0.4, 0.5, 1.0, 0.86), (0.48, 0.02, 0.8, 0.43, 0.82, 0.8), (0.46, -0.02, 0.9, 0.4, 0.76, 0.76))]
        V, F = loft(rows, (0, 1, 0), per=3, seg=20, sq=2.5)
        V[:, 2] = np.minimum(np.maximum(V[:, 2], 0), h)
        k.add(f"{name}{g}", (V, F), colour, bone, fuse=False, surface="shell")


class Head:
    """A head authored level and looking to the front (-Y) with its poll at nought, then sized, nodded down by pitch,
    turned toward -X by yaw (which puts its profile before both cameras) and carried to o."""

    def __init__(self, o, pitch, yaw, size=1.0):
        p, y = math.radians(pitch), math.radians(-yaw)
        X = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
        Z = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
        self.o, self.M, self.s = np.array(o, float), Z @ X, size

    def at(self, *p):
        return self.M @ (np.array(p, float) * self.s) + self.o

    def way(self, *d):
        return unit(*(self.M @ np.array(d, float)))

    def put(self, shape):
        V, F = shape
        return (np.asarray(V, float) * self.s) @ self.M.T + self.o, F

    def eyes(self, k, place, normal, half, look, lid, ink, line=0.16, rim=None, lift=0.0045, up=(0, 0, 1), rings=20, segs=60, outline=None):
        """Both eyes in five states: place and normal are the +X one's on the level head; look(u, v) has u running to the
        back of the head on both sides. rim: a dark patch a little larger under it. outline: u, v points, the same way."""
        from sculptkit import polygon
        sides = []
        for s in (1, -1):
            n = self.way(normal[0] * s, normal[1], normal[2])
            sides.append((s, n, steady(k, self.at(place[0] * s, place[1], place[2]), n, up, reach=0.0026)))
        def lay(state):
            f = eye_look(state, look, lid, ink, line=line)
            for s, n, p in sides:
                o = polygon([(u * s, v) for u, v in (outline if s > 0 else outline[::-1])]) if outline else None
                if rim is not None:
                    k.decal(p, n, (half[0] * 1.2, half[1] * 1.24), rim, up=up, eps=lift - 0.0018, rings=8, segs=segs, outline=o)
                k.decal(p, n, half, lambda u, v, s=s: f(u * s, v), up=up, eps=lift, rings=rings, segs=segs, outline=o)
        k.eye_states(lay)


def melt(k, shapes, voxel, smooth=3):
    """Many closed shapes run into one skin, apart from the body: a cloud, a fire, the mass under a mane. A loose piece."""
    keep = k.parts
    k.parts = [dict(V=np.asarray(V, float), F=F, fuse=True, carve=False) for V, F in shapes]
    P, F = k._fuse(voxel, smooth)
    k.parts = keep
    return outward((P, F))


def join(shapes):
    """Several shapes as one."""
    V, F, at = [], [], 0
    for v, f in shapes:
        V.append(np.asarray(v, float)); F += [[i + at for i in q] for q in f]; at += len(v)
    return np.vstack(V), F


def tint(k, name, shape, colours, bone, share=None, **kw):
    """A loose piece with a colour for each of its points; share(P) gives {bone: weight at each point} for one that hangs
    on more than one bone. Its colours are laid on by build below."""
    k.add(name, shape, colours.mean(0), bone, fuse=False, **kw)
    for p in k.parts:
        if p["name"] in (name, name + "R", name + "L") and not p["fuse"]:
            p["tint"], p["share"] = colours, share


def build(k, skin=None, **kw):
    """The kit's build, then a colour for every point: skin(P, C) gives the fused body's from its places and the colours it
    has, and each tinted piece takes its own."""
    parts = k.parts
    ob = k.build(**kw)
    name = kw.get("name") or k.name
    fused = any(p["fuse"] and not p["carve"] for p in parts)
    n = len(k.surfaces[name][0]) if fused else 0
    me = ob.data; data = me.color_attributes["Color"].data
    loops = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", loops)
    C = np.empty(len(loops) * 4, np.float32); data.foreach_get("color", C); C = C.reshape(-1, 4)
    A = np.zeros((len(me.vertices), 3)); A[loops] = C[:, :3]
    if skin is not None:
        A[:n] = np.clip(skin(k.surfaces[name][0], A[:n]), 0, 1)
    at = n
    for p in parts:
        if p["fuse"] or p["carve"]:
            continue
        m = len(p["V"])
        if p.get("tint") is not None:
            A[at:at + m] = np.clip(p["tint"], 0, 1)
        if p.get("share"):
            w = p["share"](p["V"]); every = list(range(at, at + m))
            for g in ob.vertex_groups:
                g.remove(every)
            for b, q in w.items():
                q = np.round(np.clip(q, 0, 1) * 20) / 20
                for v in np.unique(q[q > 0]):
                    ob.vertex_groups[b].add((at + np.nonzero(q == v)[0]).tolist(), float(v), "REPLACE")
        at += m
    C[:, :3] = A[loops]
    data.foreach_set("color", C.ravel())
    return ob


def tree_of(shape):
    V, F = shape
    return BVHTree.FromPolygons(np.asarray(V, float).tolist(), [list(f) for f in F])


def tress(pts, radii, axis, f=0.55, seg=10, per=5):
    """A waving lock drawn out to a point, flattened across axis by f. Returns the shape and, for each point, how far along
    the lock it is and where round it (-1 to 1 across its broad face). axis None: a round one, whichever way it turns."""
    P = spline(pts, per=per); m = len(P)
    R = np.maximum(np.interp(np.linspace(0, len(radii) - 1, m), np.arange(len(radii)), radii), 0.0012)
    if axis is None:
        T, A, B = frames(P)
    else:
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        ax = np.array(axis, float); B = ax[None] - T * (T @ ax)[:, None]
        B /= np.maximum(np.linalg.norm(B, axis=1, keepdims=True), 1e-6); A = np.cross(T, B)
    th = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = (P[:, None] + (R[:, None] * np.cos(th))[..., None] * A[:, None] + (R[:, None] * f * np.sin(th))[..., None] * B[:, None]).reshape(-1, 3)
    V = np.vstack([V, P[0] - T[0] * R[0] * 0.5, P[-1] + T[-1] * R[-1]])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
    F += [[m * seg, (j + 1) % seg, j] for j in range(seg)] + [[m * seg + 1, (m - 1) * seg + j, (m - 1) * seg + (j + 1) % seg] for j in range(seg)]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s /= s[-1]
    return outward((V, F)), np.concatenate([np.repeat(s, seg), [0, 1]]), np.concatenate([np.tile(np.cos(th), m), [0, 0]])


# ---- cloud --------------------------------------------------------------------------------------------------------------------
class Cloud:
    """A bank of cloud: billows heaped along paths, run into one skin, their crowns catching a light and their undersides in
    shade, with wisps drawn out of it. Each billow keeps how far along its path it stands, for the colour."""

    def __init__(self, seed):
        self.rs, self.balls, self.wisps = np.random.RandomState(seed), [], []

    def bank(self, pts, radii, t0=0.0, t1=1.0, heap=4, step=0.85, up=(0, 0, 1), big=(0.52, 0.92), out=0.6):
        P = spline(pts, per=10); R = np.interp(np.linspace(0, len(radii) - 1, len(P)), np.arange(len(radii)), radii)
        T = np.gradient(P, axis=0); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        at, n, turn = 0.0, 0, self.rs.uniform(0, 6.28)
        while at <= s[-1] + 1e-9:
            i = int(np.searchsorted(s, at)); i = min(i, len(P) - 1); r = R[i]; t = t0 + (t1 - t0) * at / s[-1]
            d = unit(*T[i]); a = unit(*np.cross(d, np.array(up, float) + 1e-4)); b = np.cross(a, d)
            self.balls.append((P[i], r * 0.8, t))
            for q in range(heap):
                th = turn + 2 * math.pi * (q + self.rs.uniform(-0.25, 0.25)) / heap; g = self.rs.uniform(*big)
                o = a * math.cos(th) + b * math.sin(th)
                self.balls.append((P[i] + o * r * (out + 0.72 - g) + d * r * self.rs.uniform(-0.35, 0.35), r * g, t))
            turn += 0.9; at += max(r * step, 0.012); n += 1
        return self

    def lock(self, pts, radii, t0=0.0, t1=1.0, ripple=0.0, waves=5):
        """A long soft curl: one unbroken swelling form along pts."""
        P = spline(pts, per=16); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); at = 0.0
        while at <= s[-1]:
            q = at / s[-1]; r = float(np.interp(q * (len(radii) - 1), np.arange(len(radii)), radii)) * (1 + ripple * math.sin(q * waves * 2 * math.pi))
            self.balls.append((np.array([np.interp(at, s, P[:, i]) for i in range(3)]), r, t0 + (t1 - t0) * q)); at += r * 0.42
        return self

    def wisp(self, pts, r0, r1=0.002, t=None):
        """A wisp from pts[0], which lies in the bank, out to its last point."""
        self.wisps.append((pts, r0, r1, t))
        return self

    def shape(self, k, voxel=0.0105, smooth=4):
        """The bank in one skin; its wisps, whose points a remesh would eat, laid into it whole."""
        S = [melt(k, [ell(c, (r, r, r * 0.95), sub=3) for c, r, _ in self.balls], voxel, smooth)]
        for pts, r0, r1, _ in self.wisps:
            q = np.linspace(0, 1, 23); r = r0 * (1 - q) ** 0.9 * (1 + 0.24 * (1 - q) * np.sin(q * 6 * math.pi)) + r1 * q         # billows dwindling to nothing
            S.append(tress(spline(pts, n=23), r, None, 1.0, seg=12, per=2)[0])
        self.whole = len(S[0][0])
        return join(S)

    def colours(self, V, tone, crown, shade, light=(0.25, -0.2, 1.0), edge=0.1, high=0.45, low=-0.4):
        """tone, crown and shade: a ramp's stops along the path each; a billow's crown and foot take the last two."""
        c = np.array([b[0] for b in self.balls]); r = np.array([b[1] for b in self.balls]); t = np.array([b[2] for b in self.balls])
        d = np.linalg.norm(V[:, None] - c[None], axis=2) - r[None]
        w = np.exp(-(d - d.min(1, keepdims=True)) / 0.012); w /= w.sum(1, keepdims=True); T = (w * t[None]).sum(1)
        g = np.exp(-(d - d.min(1, keepdims=True)) / 0.004); g /= g.sum(1, keepdims=True)                 # which billow a point is on, eased
        q = np.clip(((V[:, None] - c[None]) / r[None, :, None]) @ unit(*light), -1.2, 1.2); q = (g * q).sum(1)
        C = ramp(T, tone)
        lit, dark = smoothstep(high - edge, high + edge, q), 1 - smoothstep(low - edge, low + edge, q)
        lit[self.whole:] = 0.35; dark[self.whole:] = 0                                                                  # a wisp is of one tone
        return mix(mix(C, ramp(T, crown), lit), ramp(T, shade), dark)


STAR = [(math.sin(a) * (1 if i % 2 == 0 else 0.3), math.cos(a) * (1 if i % 2 == 0 else 0.3)) for i, a in enumerate(np.linspace(0, 2 * math.pi, 8, endpoint=False))]


def star(k, name, tree, c, look, size, colour, bone, lift=0.013, thick=0.007, dot=False):
    """A four-pointed star standing on whatever surface is met on the way to c from the camera look (a dot: a small round one)."""
    look = unit(*look); h = tree.ray_cast(Vector(np.array(c, float) + look * 0.6), Vector(-look))
    if h[0] is None:
        print("MU: a star missed", name); return
    p = np.array(h[0]) + look * lift
    ex = unit(*np.cross((0, 0, 1.0), look)); ez = np.cross(look, ex)
    shp = [(math.cos(a) * size * 0.4, math.sin(a) * size * 0.4) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)] if dot else [(x * size, y * size * 1.15) for x, y in STAR]
    k.add(name, slab(shp, p, ex, ez, thick), colour, bone, fuse=False, glow=colour)


# ---- cracks and lines laid on a body --------------------------------------------------------------------------------------------
def bolt(k, tree, name, line, half, colour, bone, axis=0.56, thick=0.006, glow=None, girth=0.16, cut=3, front=False):
    """
    A jagged line laid on a trunk: line is places (y, degrees round from the ridge of the back, + toward +X), half its half
    width at each; its corners stay corners. front: line is places (x, z) on the breast, seen from before it.
    """
    Q = np.array([(y, a if front else math.radians(a) * girth) for y, a in line], float); W = np.array(half, float); m = len(Q)
    D = np.diff(Q, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True)
    N = np.stack([-D[:, 1], D[:, 0]], 1); M = np.vstack([N[:1], N[:-1] + N[1:], N[-1:]])
    M[1:-1] /= np.maximum((M[1:-1] * N[1:]).sum(1, keepdims=True), 0.75)
    q = np.concatenate([np.linspace(i, i + 1, cut, endpoint=False) for i in range(m - 1)] + [[m - 1]])
    at = lambda A: np.stack([np.interp(q, np.arange(m), A[:, j]) for j in range(A.shape[1])], 1)
    L, S = at(Q), at(M * W[:, None])
    G = np.zeros((len(q), 3, 3))
    for i in range(len(q)):
        for j, g in enumerate((-1, 0, 1)):
            y, a = L[i, 0] + S[i, 0] * g, (L[i, 1] + S[i, 1] * g) / girth
            d, o = (np.array([0, -1.0, 0]), np.array([y, -0.3, a * girth])) if front else (np.array([math.sin(a), 0, math.cos(a)]), np.array([0, y, axis]))
            h = tree.ray_cast(Vector(o + d * 0.5), Vector(-d)); G[i, j] = h[0] if h[0] is not None else o + d * 0.1
    k.add(name, outward(sheet(lambda u, v: G, len(q), 3, thick)), colour, bone, fuse=False, glow=glow)


# ==== Murgila ====================================================================================================================
BAY, BAYD, VIOLET, INDIGO, NIGHT, HOOF = "#8E3038", "#6A2A38", "#4C3560", "#33284E", "#241F38", "#2A2836"
NECK, FACE, FACED, MUZZLE, EAR, EARIN = "#66304A", "#6E4252", "#4E3448", "#38303E", "#3E3246", "#7A4A5C"
TONE = [(0, "#27274A"), (0.45, "#322D59"), (0.8, "#4C3E6C"), (1, "#57506E")]
CROWN = [(0, "#403E6C"), (0.45, "#574A82"), (0.8, "#745C92"), (1, "#8A8498")]
SHADE = [(0, "#1B1B34"), (0.45, "#211F3F"), (0.8, "#302749"), (1, "#38344C")]
TTONE = [(0, "#29284C"), (0.4, "#443867"), (0.62, "#403A60"), (1, "#54556A")]
TCROWN = [(0, "#48427A"), (0.4, "#735C93"), (0.62, "#6E668A"), (1, "#888A98")]
TSHADE = [(0, "#1C1B35"), (0.4, "#282444"), (0.62, "#2A2844"), (1, "#38394E")]
STARC, EMBER, CORE, CHAR = "#FFF2A8", "#F4532A", "#FFA04E", "#2C1626"

ROWS = ((-0.35, 0.6, 0.062, 0.095, 0.1), (-0.31, 0.6, 0.096, 0.14, 0.135), (-0.225, 0.59, 0.116, 0.17, 0.16), (-0.11, 0.585, 0.126, 0.172, 0.175), (0.03, 0.575, 0.133, 0.156, 0.16),
        (0.15, 0.585, 0.13, 0.136, 0.165), (0.25, 0.6, 0.125, 0.13, 0.162), (0.32, 0.61, 0.106, 0.128, 0.14), (0.358, 0.615, 0.08, 0.1, 0.105))
SX = 0.082


def add_body(k):
    trunk(k, ROWS)
    # the withers, the shoulder's blade and point, the breast's two muscles, the haunch
    k.add("withers", ell((0, -0.13, 0.71), (0.055, 0.13, 0.05)), BAY, "body")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"blade{b}", ell((s * 0.078, -0.2, 0.6), (0.052, 0.085, 0.165), rot=(-18, s * 5, 0)), BAY, f"leg{b}")
        k.add(f"breast{b}", ell((s * 0.046, -0.312, 0.545), (0.055, 0.058, 0.085)), BAY, "body")
        k.add(f"haunch{b}", ell((s * 0.075, 0.235, 0.585), (0.064, 0.125, 0.145), rot=(16, s * 4, 0)), BAY, f"hind{b}")
    # at a walk: the near fore under it, the far one stepping out, the hind ones the other way about
    for s, b, fy, hy in ((1, "R", -0.205, 0.2), (-1, "L", -0.32, 0.325)):
        shank(k, f"fore{b}", s, (-0.205, 0.5), (fy, 0.0), 0.238, 0.178, -1, SX * 0.96, SX * 1.06, FORE, f"leg{b}", BAY)
        shank(k, f"hind{b}", s, (0.205, 0.5), (hy, 0.0), 0.232, 0.212, 1, SX * 0.96, SX * 1.1, HIND, f"hind{b}", BAY)
        hoof(k, f"hoof{b}", (s * SX * 1.06, fy, 0), 0.043, 0.056, HOOF, f"leg{b}")
        hoof(k, f"hhoof{b}", (s * SX * 1.1, hy, 0), 0.043, 0.056, HOOF, f"hind{b}")


HEAD = Head((-0.022, -0.425, 0.87), 52, 24, 1.06)
FACE_ROWS = ((0.03, 0.044, 0.05, 0.035), (-0.02, 0.064, 0.082, 0.046), (-0.07, 0.071, 0.096, 0.05), (-0.125, 0.06, 0.082, 0.047), (-0.18, 0.0465, 0.056, 0.042), (-0.235, 0.0435, 0.048, 0.041),
             (-0.28, 0.046, 0.048, 0.042), (-0.312, 0.036, 0.036, 0.032))


EYE, NRM, HALF = (0.07, -0.082, 0.016), (0.9, -0.38, 0.2), (0.042, 0.034)


def horse_head(k, H, colour, rows=FACE_ROWS, bone="head"):
    """A horse's head: long, deep at the jowl, narrow before the eyes, a soft muzzle; every part fused."""
    k.add("skull", H.put(loft([((0, y, 0), w, lo, hi) for y, w, lo, hi in rows], (0, 0, 1), sq=2.2)), colour, bone)
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"jowl{b}", H.put(ell((s * 0.044, -0.045, -0.04), (0.031, 0.062, 0.056))), colour, bone)
        k.add(f"socket{b}", H.put(ell((s * 0.052, -0.072, 0.024), (0.026, 0.042, 0.023), rot=(8, 0, 0))), colour, bone)
        k.add(f"nostril{b}", H.put(ell((s * 0.03, -0.293, 0.012), (0.019, 0.024, 0.021))), colour, bone)
    k.add("chin", H.put(ell((0, -0.268, -0.045), (0.031, 0.036, 0.024))), colour, bone)


def horse_ear(k, H, root, to, r, colour, lining, bone="head", out=0.45):
    """An ear: a cupped leaf that stands open to the front and the side, its lining a second leaf within it. root is on the
    level head, to is how far off the tip is in the world (however the head is carried, the ears stand up)."""
    for s, b in ((1, "R"), (-1, "L")):
        a = H.at(root[0] * s, root[1], root[2]); z = a + np.array(to, float) * (s, 1, 1)
        d = z - a; n = unit(*(H.way(s, 0, 0) * out + H.way(0, -1, 0) * (1, 1, 0))); n = unit(*(n - unit(*d) * (n @ unit(*d))))
        P = [a, a + d * 0.3 + n * 0.004, a + d * 0.62 + n * 0.002, a + d * 0.86 - n * 0.003, z]
        k.add(f"ear{b}", tress(P, [r * 0.75, r, r * 0.86, r * 0.5, 0.004], n, 0.42, seg=14)[0], colour, bone, fuse=False)
        k.add(f"earin{b}", tress([p + n * r * 0.26 for p in (P[0] + d * 0.08, P[1], P[2], P[3])], [r * 0.45, r * 0.66, r * 0.54, 0.003], n, 0.32, seg=12)[0], lining, bone, fuse=False)


def mane(k):
    c = Cloud(1)
    c.bank([(-0.03, -0.475, 0.935), (-0.02, -0.4, 0.985), (0.0, -0.31, 1.0), (0.025, -0.2, 0.985), (0.065, -0.1, 0.955), (0.115, 0.0, 0.945), (0.16, 0.085, 0.93)], [0.04, 0.07, 0.088, 0.086, 0.074, 0.062, 0.042])
    c.bank([(0.05, -0.4, 0.9), (0.075, -0.31, 0.87), (0.095, -0.21, 0.845), (0.13, -0.11, 0.83), (0.17, -0.03, 0.825)], [0.042, 0.056, 0.06, 0.05, 0.032], 0.1, 0.75)
    c.bank([(-0.065, -0.38, 0.9), (-0.075, -0.29, 0.87), (-0.09, -0.19, 0.84), (-0.115, -0.09, 0.82), (-0.13, -0.02, 0.81)], [0.042, 0.056, 0.06, 0.05, 0.032], 0.1, 0.75)
    c.bank([(0.0, -0.33, 0.9), (0.01, -0.2, 0.87), (0.02, -0.08, 0.86)], [0.07, 0.075, 0.055], 0.2, 0.5, heap=4)
    c.bank([(0.105, -0.27, 0.76), (0.125, -0.18, 0.755), (0.155, -0.09, 0.765)], [0.03, 0.038, 0.03], 0.95, 1.0)                # the grey smoke at its foot
    c.bank([(-0.1, -0.25, 0.76), (-0.12, -0.16, 0.755), (-0.14, -0.08, 0.76)], [0.03, 0.038, 0.03], 0.95, 1.0)
    c.wisp([(0.15, 0.06, 0.93), (0.195, 0.13, 0.905), (0.235, 0.18, 0.905), (0.26, 0.22, 0.94), (0.3, 0.25, 0.945), (0.325, 0.28, 0.925)], 0.034)
    c.wisp([(0.03, -0.24, 1.05), (0.065, -0.16, 1.055), (0.1, -0.11, 1.035), (0.13, -0.075, 1.05), (0.155, -0.06, 1.075)], 0.036)
    c.wisp([(0.15, -0.07, 0.825), (0.2, 0.0, 0.805), (0.235, 0.05, 0.82), (0.26, 0.085, 0.85)], 0.03)
    c.wisp([(0.145, -0.11, 0.765), (0.185, -0.04, 0.755), (0.215, 0.01, 0.74), (0.245, 0.035, 0.755)], 0.026)
    c.wisp([(0.11, -0.25, 0.755), (0.13, -0.285, 0.705), (0.14, -0.31, 0.68), (0.15, -0.345, 0.675)], 0.024)
    c.wisp([(-0.11, -0.06, 0.82), (-0.145, 0.02, 0.8), (-0.165, 0.08, 0.815), (-0.18, 0.12, 0.85)], 0.03)
    c.wisp([(-0.13, -0.1, 0.76), (-0.15, -0.02, 0.74), (-0.165, 0.035, 0.725), (-0.18, 0.07, 0.74)], 0.024)
    V, F = c.shape(k)
    def share(P):
        w = smoothstep(-0.2, 0.02, P[:, 1]) * 0.55
        return {"head": 1 - w, "body": w}
    tint(k, "mane", (V, F), c.colours(V, TONE, CROWN, SHADE), "head", share=share)
    t = tree_of((V, F))
    for i, (p, look, s) in enumerate((((-0.0, -0.33, 1.02), FRONT, 0.03), ((0.07, -0.3, 0.9), FRONT, 0.025), ((0.1, -0.13, 0.95), FRONT, 0.028), ((0.13, -0.17, 0.83), FRONT, 0.022), ((0.14, 0.04, 0.945), FRONT, 0.02),
                                      ((-0.02, -0.28, 1.0), BACK, 0.03), ((-0.09, -0.2, 0.86), BACK, 0.026), ((0.02, -0.12, 0.95), BACK, 0.024), ((-0.07, -0.33, 0.9), BACK, 0.02))):
        star(k, f"mstar{i}", t, p, look, s, STARC, "head")
    for i, (p, look) in enumerate((((-0.005, -0.3, 1.05), FRONT), ((0.03, -0.22, 1.02), FRONT), ((0.09, -0.33, 0.96), FRONT), ((0.09, -0.24, 0.87), FRONT), ((0.09, -0.05, 0.97), FRONT), ((-0.05, -0.36, 0.96), BACK),
                                   ((-0.05, -0.18, 0.93), BACK), ((0.06, -0.02, 0.94), BACK), ((-0.1, -0.12, 0.82), BACK))):
        star(k, f"mdot{i}", t, p, look, 0.014, STARC, "head", dot=True)


def tail(k):
    c = Cloud(4)
    c.bank([(0, 0.35, 0.72), (0.03, 0.42, 0.735), (0.085, 0.485, 0.715), (0.15, 0.535, 0.645), (0.165, 0.54, 0.55), (0.115, 0.5, 0.46), (0.06, 0.46, 0.38), (0.07, 0.465, 0.29), (0.115, 0.5, 0.21), (0.11, 0.5, 0.15)],
           [0.024, 0.036, 0.058, 0.076, 0.074, 0.06, 0.056, 0.074, 0.086, 0.066])
    c.bank([(0.16, 0.53, 0.3), (0.2, 0.555, 0.27)], [0.05, 0.05], 0.85, 1.0)
    c.wisp([(0.14, 0.52, 0.44), (0.2, 0.56, 0.4), (0.245, 0.585, 0.4), (0.28, 0.605, 0.42), (0.315, 0.625, 0.405), (0.335, 0.64, 0.38)], 0.036)
    c.wisp([(0.15, 0.525, 0.17), (0.215, 0.565, 0.13), (0.265, 0.585, 0.135), (0.3, 0.605, 0.16), (0.335, 0.62, 0.15)], 0.036)
    c.wisp([(0.18, 0.55, 0.67), (0.215, 0.57, 0.7), (0.23, 0.58, 0.74), (0.215, 0.57, 0.77)], 0.03)
    V, F = c.shape(k)
    tint(k, "tail", (V, F), c.colours(V, TTONE, TCROWN, TSHADE), "tail")
    t = tree_of((V, F))
    for i, (p, look, s) in enumerate((((0.1, 0.5, 0.7), FRONT, 0.026), ((0.14, 0.51, 0.57), FRONT, 0.028), ((0.1, 0.49, 0.41), FRONT, 0.024), ((0.08, 0.49, 0.72), BACK, 0.026), ((0.13, 0.52, 0.6), BACK, 0.03),
                                      ((0.1, 0.5, 0.45), BACK, 0.026), ((0.15, 0.53, 0.27), BACK, 0.024))):
        star(k, f"tstar{i}", t, p, look, s, STARC, "tail")
    for i, (p, look) in enumerate((((0.16, 0.52, 0.64), FRONT), ((0.11, 0.5, 0.5), FRONT), ((0.13, 0.51, 0.3), FRONT), ((0.1, 0.5, 0.65), BACK), ((0.15, 0.52, 0.52), BACK), ((0.09, 0.5, 0.36), BACK), ((0.11, 0.5, 0.21), BACK))):
        star(k, f"tdot{i}", t, p, look, 0.014, STARC, "tail", dot=True)


def skin(P, C):
    """The dusk over the coat: bay red on barrel and rump, violet at shoulder and breast, indigo down the legs."""
    x, y, z = P.T
    C = np.tile(srgb(BAY), (len(P), 1))
    C = mix(C, BAYD, smoothstep(0.5, 0.42, z))
    C = mix(C, VIOLET, smoothstep(-0.06, -0.2, y + 0.12 * (z - 0.6)) * smoothstep(0.78, 0.66, z) * 0.95)
    C = mix(C, VIOLET, smoothstep(0.735, 0.775, z) * smoothstep(-0.16, -0.02, y) * 0.75)                               # the ridge of the back
    C = mix(C, NECK, smoothstep(0.66, 0.76, z) * smoothstep(-0.18, -0.28, y))
    leg = smoothstep(0.5, 0.34, z + 0.14 * np.clip(y, 0, 0.3))
    C = mix(C, INDIGO, leg); C = mix(C, NIGHT, smoothstep(0.3, 0.14, z))
    # the face: plum, darker along the bridge, slate at the muzzle
    q = (P - HEAD.o) @ HEAD.M / HEAD.s
    f = smoothstep(0.02, -0.03, q[:, 1]) * (q[:, 2] > -0.12) * (np.abs(q[:, 0]) < 0.12)
    C = mix(C, FACE, f); C = mix(C, FACED, f * smoothstep(0.02, 0.045, q[:, 2]) * 0.9)
    return mix(C, MUZZLE, f * smoothstep(-0.19, -0.26, q[:, 1]))


def brow(k, H, tree, place, normal, line, half, radii, colour, f=0.7, lift=0.002, name="brow"):
    """A stroke over each eye: line is places (u, v) in the eye's own measures, u to the back of the head, cast on the face.
    Shut eyes are drawn with it too, in the pieces of their states."""
    for s, b in ((1, "R"), (-1, "L")):
        n = H.way(normal[0] * s, normal[1], normal[2]); p = H.at(place[0] * s, place[1], place[2])
        x = unit(*np.cross((0, 0, 1.0), n)) * s; y = unit(*(np.array([0, 0, 1.0]) - n * n[2])); P = []
        for u, v in line:
            h = tree.ray_cast(Vector(p + x * u * half[0] + y * v * half[1] + n * 0.12), Vector(-n))
            if h[0] is not None:
                P.append(np.array(h[0]) + n * lift)
        k.add(name + b, tress(P, radii, n, f)[0], colour, "head", fuse=False)


def heavy_eye(white="#F6DDB8", iris="#F0A030", irisd="#B4561C", pupil="#2A1010", lid="#33202E", shadow="#8C5A60"):
    """Patience: an amber eye under a drooping lid, lower toward the back, with a tired line beneath."""
    W, I, D, U, L, S = (srgb(c) for c in (white, iris, irisd, pupil, lid, shadow))
    top = lambda u: 0.2 - 0.22 * u - 0.16 * u * u
    low = lambda u: -0.62 + 0.4 * u * u
    def look(u, v):
        c = np.tile(L, (len(u), 1))
        c[(v < top(u)) & (v > low(u)) & (np.abs(u) < 0.93)] = W
        e = np.hypot((u + 0.04) / 0.56, (v + 0.16) / 0.62); i = (v < top(u)) & (v > low(u)) & (np.abs(u) < 0.93)
        c[i & (e < 1)] = D; c[i & (e < 0.74)] = I
        c[i & (np.hypot((u + 0.04) / 0.2, (v + 0.14) / 0.34) < 1)] = U
        c[i & (np.hypot((u + 0.3) / 0.13, (v + 0.02) / 0.16) < 1)] = (1, 1, 1)
        c[v > top(u) + 0.24] = S
        c[(v < low(u) - 0.16)] = S
        return c
    return look


LID = [(-1.0, -0.12), (-0.8, 0.42), (-0.3, 0.78), (0.3, 0.72), (0.8, 0.3), (1.0, -0.2), (0.7, -0.6), (0.2, -0.86), (-0.4, -0.82), (-0.85, -0.5)]


def nose_and_mouth(k, H, ink):
    """Nostrils like commas and the line of the mouth, laid on before the body is built."""
    from sculptkit import polygon
    N = [(-1, -0.1), (-0.5, 0.75), (0.3, 0.9), (1, 0.35), (0.7, -0.2), (0.1, -0.1), (-0.3, -0.9), (-0.8, -0.75)]
    for s in (1, -1):
        k.decal(H.at(s * 0.046, -0.302, 0.012), H.way(0.8 * s, -0.6, 0.15), (0.0135, 0.016), ink, up=H.way(0, 0.25, 1), eps=0.003, rings=6, segs=40, outline=polygon([(u * s, v) for u, v in (N if s > 0 else N[::-1])]))
        k.decal(H.at(s * 0.043, -0.262, -0.03), H.way(1.0 * s, -0.25, -0.12), (0.047, 0.0048), ink, up=H.way(0, 0.2, 1), eps=0.003, rings=5, segs=40)


def murgila(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    k.add("neck", loft([((0, -0.17, 0.625), 0.1, 0.175, 0.115), ((-0.002, -0.275, 0.73), 0.077, 0.122, 0.085), ((-0.01, -0.36, 0.815), 0.064, 0.088, 0.066), ((-0.022, -0.42, 0.865), 0.056, 0.07, 0.05)], (0, 1, 0.6)), NECK, "head")
    horse_head(k, HEAD, FACE)
    nose_and_mouth(k, HEAD, "#1C141E")
    tree = tree_of(k._fuse(0.0085, 4))
    # the cracks: from the ridge of the back down either flank, wide where the light breaks out
    near = [[(-0.2, 40), (-0.185, 58), (-0.225, 70), (-0.205, 88), (-0.245, 104)], [(-0.075, 14), (-0.055, 34), (-0.085, 46), (-0.06, 62), (-0.085, 78), (-0.07, 96)], [(0.02, 10), (0.045, 26), (0.02, 36), (0.05, 52), (0.035, 64)],
            [(0.105, 10), (0.075, 30), (0.1, 40), (0.06, 60), (0.075, 72), (0.05, 92)], [(0.2, 12), (0.225, 30), (0.2, 42), (0.225, 60)]]
    far = [[(-0.19, -42), (-0.17, -60), (-0.21, -72), (-0.19, -92)], [(-0.06, -12), (-0.04, -32), (-0.075, -46), (-0.05, -64), (-0.075, -84)], [(0.055, -10), (0.03, -28), (0.06, -40), (0.03, -60), (0.045, -80)], [(0.165, -10), (0.19, -28), (0.165, -40), (0.19, -62)]]
    for i, L in enumerate(near + far):
        m = len(L); w = np.interp(np.linspace(0, 1, m), [0, 0.3, 0.75, 1], [0.013, 0.0125, 0.0075, 0.0004])
        bolt(k, tree, f"char{i}", L, w + np.linspace(0.0075, 0.004, m), CHAR, "body", thick=0.006)
        bolt(k, tree, f"ember{i}", L, w, EMBER, "body", thick=0.011, glow=EMBER)
        bolt(k, tree, f"core{i}", L[:-1], w[:-1] * 0.3, CORE, "body", thick=0.015, glow=CORE)
    horse_ear(k, HEAD, (0.038, -0.002, 0.042), (0.045, 0.0, 0.205), 0.031, EAR, EARIN)
    brow(k, HEAD, tree, EYE, NRM, ((-0.75, 1.12), (-0.25, 1.3), (0.4, 1.2), (1.0, 0.66)), HALF, (0.005, 0.0095, 0.009, 0.002), "#2A2036")      # high toward the nose: sorrow
    mane(k)
    tail(k)
    build(k, skin=skin, voxel=0.0085, smooth=4, band=0.01, wband=0.055)
    HEAD.eyes(k, EYE, NRM, HALF, heavy_eye(), srgb("#5E3A4A"), srgb("#22121C"), outline=LID)
    k.export(out)


if __name__ == "__main__":
    murgila(*args())
