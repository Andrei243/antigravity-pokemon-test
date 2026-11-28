# Igglybuff-Carpathia (plan 46's Carpathian form, the cradle song), grown from Igglybuff's script (igglybuff.py,
# imported: its ball, arms, feet, eyes and the way its face is laid, all on Jigglypuff's frame):
#   blender --background --factory-startup --python sculpts/igglybuffcarpathia.py -- <Igglybuff-Carpathia.glb> <out.glb>
# From its picture: the pink turned soft cream wool; a red swaddling sash round its middle under the arms, edged in
# near-black with a row of dark diamonds (the embroidery, simplified to what reads at the game's size); the tuft on
# the crown now a small crescent wisp of wool with a second little lock; a round puff of fleece on the brow where the
# spiral was drawn; the same red eyes and small open mouth. The notes it sings are an effect and are left out.
# The shared pieces of the Carpathian line (a twisted cord, a tassel, a sheet laid round a body by rays, the board
# check) are here, for jigglypuffcarpathia.py and wigglytuffcarpathia.py to grow from.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import (Kit, ell, tube, hull, sheet, outward, lumpy, srgb, smoothstep, unit, sibling, args)

ig = sibling("igglybuff")
j = ig.j                       # Igglybuff's copy of Jigglypuff's frame, its ball's C and R already Igglybuff's
C, R = ig.C, ig.R

# --- colours (sampled from the picture) --------------------------------------------------------------------------------
CREAM = "#F3E6C8"
SASH = "#C3313A"
EMBROIDERY = "#2A1718"
MOUTH, TONGUE = "#A8344A", "#EE8A9C"

MOUTH_Z = -0.03                # up a little from Igglybuff's -0.038, so the sash passes under it
SASH_TOP, SASH_BOTTOM = 0.136, 0.066


# --- shared helpers of the Carpathian line ---------------------------------------------------------------------------
def caster(shape):
    """A tree to cast rays at a part's own shape (before the remesh), to lay loose pieces on it."""
    V, F = shape
    return BVHTree.FromPolygons(np.asarray(V, float).tolist(), [list(f) for f in F])


def cast(tree, origin, d):
    hit = tree.ray_cast(Vector(origin), Vector(d))
    return None if hit[0] is None else np.array(hit[0])


def wrapped(tree, where, lift):
    """at(u, v) for a sheet: where(u, v) gives a ray's origin and direction (from inside the body outward); the
    sheet's point is where it meets the body, lifted along the ray."""
    def at(u, v):
        P = np.zeros(u.shape + (3,))
        for a in range(u.shape[0]):
            for b in range(u.shape[1]):
                o, d = where(u[a, b], v[a, b])
                d = np.array(d, float); d /= np.linalg.norm(d)
                p = cast(tree, o, d)
                P[a, b] = (np.array(o, float) if p is None else p) + d * lift
        return P
    return at


def band(tree, z0, z1, lift, thick, th0=math.pi, sweep=2 * math.pi, nu=97, nv=4, axis=(0.0, 0.0)):
    """A loose band round an upright body between heights z0 and z1 (th from the front, -Y; its seam behind)."""
    def where(u, v):
        th = th0 + sweep * u
        return (axis[0], axis[1], z0 + (z1 - z0) * v), (math.sin(th), -math.cos(th), 0.0)
    return outward(sheet(wrapped(tree, where, lift), nu, nv, thick))


def frames(P):
    """Tangents and a frame carried along a polyline without twisting."""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    n = np.cross(T[0], (0, 0, 1.0))
    if np.linalg.norm(n) < 1e-3:
        n = np.cross(T[0], (1.0, 0, 0))
    n /= np.linalg.norm(n)
    N, B = [], []
    for t in T:
        n = n - t * np.dot(n, t); n /= np.linalg.norm(n)
        N.append(n.copy()); B.append(np.cross(t, n))
    return T, np.array(N), np.array(B)


def dense(pts, step):
    """A polyline through points, its points no more than step apart."""
    pts = np.array(pts, float)
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
        out.extend(a + (b - a) * (i / n) for i in range(1, n + 1))
    return np.array(out)


def cord(k, name, pts, rc, bone, colours, pitch=5.0, taper=(1.0, 1.0), mirror=False):
    """A twisted cord of two strands (red and white) along a path: each strand a loose tube winding round the path,
    rc the cord's radius, a turn every pitch x rc of length."""
    P = dense(pts, rc * 0.45)
    T, N, B = frames(P)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L = s[-1]
    scale = taper[0] + (taper[1] - taper[0]) * s / L
    for i, col in enumerate(colours):
        ph = 2 * math.pi * s / (pitch * rc) + i * 2 * math.pi / len(colours)
        off = 0.42 * rc * scale
        Q = P + off[:, None] * (np.cos(ph)[:, None] * N + np.sin(ph)[:, None] * B)
        k.add(f"{name}{i}", outward(tube(Q, 0.64 * rc * scale, seg=12, per=1)), col, bone, fuse=False,
              surface="cloth", mirror=mirror)


def tassel(k, name, at, d, length, r, bone, colours, n=5, spread=0.5, mirror=False):
    """A knot and a short spray of thick tapered strands of alternate colours from at along d."""
    d = unit(*d)
    a = np.cross(d, (0, 0, 1.0))
    if np.linalg.norm(a) < 1e-3:
        a = np.array([1.0, 0, 0])
    a /= np.linalg.norm(a); b = np.cross(d, a)
    at = np.array(at, float)
    k.add(f"{name}knot", outward(ell(at, (r * 1.5, r * 1.5, r * 1.5), sub=3)), colours[0], bone, fuse=False,
          surface="cloth", mirror=mirror)
    for i in range(n):
        ang = 2 * math.pi * i / n + 0.3
        side = math.cos(ang) * a + math.sin(ang) * b
        root = at + d * r * 0.8 + side * r * 0.55
        tip = at + d * length + side * length * spread * 0.45
        mid = root + (tip - root) * 0.5 + side * r * 0.3
        k.add(f"{name}s{i}", outward(tube([root, mid, tip], [r * 0.95, r * 0.8, r * 0.5], seg=12, per=4)),
              colours[i % len(colours)], bone, fuse=False, surface="cloth", mirror=mirror)


def board(ob, label):
    """The game's board check: the four-corner sum and the true span at the camera's 31.5 degrees, each against the
    square it frames, and twice the farthest reach from the origin (the cell is centred on it)."""
    V = np.array([v.co[:] for v in ob.data.vertices])
    w = V[:, 0].max() - V[:, 0].min(); l = V[:, 1].max() - V[:, 1].min(); h = V[:, 2].max()
    sq = 1.3 * max(h, 0.85 * max(w, l))
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    print(f"BOARD: {label} h {h:.3f} w {w:.3f} l {l:.3f} square {sq:.3f}; corner sum {(0.853 * w + 0.522 * l) / sq:.3f}"
          f" of it, true span {(proj.max() - proj.min()) / sq:.3f}, reach {2 * np.abs(proj).max() / sq:.3f}")


# --- Igglybuff-Carpathia's own pieces --------------------------------------------------------------------------------
TOP = C[2] + R[2]


def add_wisp(k, color=CREAM):
    """The tuft on the crown as a small crescent wisp of wool curling over to -X, and a little lock beside it."""
    k.add("wisp", tube([(0.004, 0.012, TOP - 0.012), (0.014, 0.004, TOP + 0.022), (0.006, -0.002, TOP + 0.048),
                        (-0.016, 0.0, TOP + 0.058), (-0.034, 0.004, TOP + 0.048)],
                       [0.026, 0.021, 0.016, 0.012, 0.009]), color, "body")
    k.add("wisplock", tube([(0.018, 0.012, TOP - 0.006), (0.04, 0.006, TOP + 0.016), (0.056, 0.0, TOP + 0.01)],
                           [0.017, 0.013, 0.009]), color, "body")


def add_puff(k, color=CREAM):
    """A round puff of fleece on the brow, where Igglybuff's spiral is drawn."""
    at = j.front(0.012, C[2] + 0.6 * R[2])
    n = j.normal_at(at)
    k.add("puff", ell(at - n * 0.008, (0.033, 0.03, 0.032), deform=lumpy(5, 4, 0.16)), color, "body")


SASH_WIDE = 0.072              # the sash's height
SASH_FRONT, SASH_BACK = 0.138, 0.226     # its top edge under the mouth, and round the back, where it rides the equator


def sash_top(th):
    """The sash's top edge: just under the mouth at the front, rising round the sides to ride the ball's widest part
    behind (th from the front)."""
    return SASH_FRONT + (SASH_BACK - SASH_FRONT) * (1 - math.cos(th)) / 2


def on_ball_normal(tree, th, z, lift):
    """The body's point at angle th round it and height z, and the ball's normal there; lifted along that normal."""
    d = np.array([math.sin(th), -math.cos(th), 0.0])
    p = cast(tree, (0, 0, z), d)
    n = (p - C) / R ** 2
    n /= np.linalg.norm(n)
    return p + n * lift, n


def flush_band(tree, top, below, lift, thick, nu=97, nv=4):
    """A loose band hugging the body: lifted along the ball's own normal, so it lies flush above and below its
    middle with no flare; top(th) its upper edge, below(th) its lower (th from the front, its seam behind)."""
    def at(u, v):
        P = np.zeros(u.shape + (3,))
        for a in range(u.shape[0]):
            for b in range(u.shape[1]):
                th = math.pi + 2 * math.pi * u[a, b]
                z0, z1 = below(th), top(th)
                P[a, b] = on_ball_normal(tree, th, z0 + (z1 - z0) * v[a, b], lift)[0]
        return P
    return outward(sheet(at, nu, nv, thick))


def add_sash(k, tree):
    """The swaddling sash: a red belt round the ball's widest part under the arms, dipping under the mouth at the
    front, a near-black edge above and below, and a row of dark diamonds along it; flush with the ball."""
    edge, lift = 0.009, 0.0035
    hi = sash_top
    lo = lambda th: sash_top(th) - SASH_WIDE
    k.add("sash", flush_band(tree, lambda th: hi(th) - edge, lambda th: lo(th) + edge, lift, 0.005), SASH, "body",
          fuse=False, surface="cloth")
    k.add("sashtop", flush_band(tree, hi, lambda th: hi(th) - edge, lift, 0.0052, nv=3), EMBROIDERY, "body",
          fuse=False, surface="cloth")
    k.add("sashfoot", flush_band(tree, lambda th: lo(th) + edge, lo, lift, 0.0052, nv=3), EMBROIDERY, "body",
          fuse=False, surface="cloth")
    for i in range(18):
        th = 2 * math.pi * i / 18
        zm = sash_top(th) - SASH_WIDE / 2
        pts = []
        # Each corner on the body on its own, so the diamond lies along the sash, not across it
        for dth, dz in ((0.09, 0.0), (-0.09, 0.0), (0.0, 0.017), (0.0, -0.017)):
            for off in (0.0048, 0.0088):
                pts.append(on_ball_normal(tree, th + dth, zm + dz, off)[0])
        k.add(f"diamond{i}", hull(pts), EMBROIDERY, "body", fuse=False, surface="cloth")


CC = srgb(CREAM)


def open_mouth(u, v):
    """Igglybuff's small open mouth on the cream."""
    c = np.tile(CC, (len(u), 1))
    top = 0.55 - 0.25 * np.abs(np.sin(u * math.pi))
    m = (np.hypot(u / 0.95, (v - 0.2) / 1.2) < 1) & (v < top)
    c[m] = srgb(MOUTH)
    c[m & (np.hypot(u / 0.55, (v + 0.65) / 0.42) < 1)] = srgb(TONGUE)
    return c


if __name__ == "__main__":
    src, out = args()
    k = Kit(src, coat="fur")
    body = ell(C, R, deform=ig.ball)
    tree = caster(body)
    k.add("body", body, CREAM, "body")
    add_wisp(k)
    add_puff(k)
    j.add_arms(k, root=(0.13, -0.04, 0.168), tip=(0.19, -0.08, 0.152), radii=(0.044, 0.037, 0.031), color=CREAM)
    j.add_feet(k, at=(0.064, -0.04, 0.024), r=(0.036, 0.05, 0.025), turn=15, color=CREAM,
               leg=((0.06, -0.02, 0.07), (0.062, -0.032, 0.04)), leg_r=(0.036, 0.032))
    add_sash(k, tree)
    j.add_mouth(k, z=MOUTH_Z, half=(0.026, 0.022), look=open_mouth)
    ob = k.build(voxel=0.005, band=0.008)
    board(ob, "Igglybuff-Carpathia")
    k.eye_states(lambda s: j.lay_eyes(k, s, look=ig.eye, half=ig.EYE_HALF, x=ig.EYE_X, z=ig.EYE_Z, lid=CREAM))
    k.export(out)
