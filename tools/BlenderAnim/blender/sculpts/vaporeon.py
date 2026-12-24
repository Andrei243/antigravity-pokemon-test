# Vaporeon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/vaporeon.py -- <the export's Vaporeon.glb> <out.glb>
# From its 3D picture: half fox and half fish, at rest at the water's edge: it sits on its haunches with its tail, as thick
# as its neck, laid round its right side and forward, a dark fin saw-toothed all along its back and the tail, and a fluke of
# two broad leaves lifted off the ground. A round laughing face stands in the middle of a white frill of fourteen points, as
# wide again as the head, with a spike on the brow and for ears two webbed fins, blue along the top and yellow in the web.
# The family's seat, face and eyes are umbreon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, unit, inside, smoothstep, spline, frames, srgb, outward, args, sibling

um = sibling("umbreon"); lx, so, ex, lock, vane, fields = um.lx, um.so, um.ex, um.lock, um.vane, um.fields
cloth = sibling("gardevoir").cloth
COAT, DEEP, FRILL, FRILLDK, WEB, RAY, INK, MAW, TONGUE = "#34AFCC", "#1B5F9C", "#D6DDE3", "#8FA3B0", "#EFE08C", "#A99A50", "#101218", "#74242C", "#DB6E6C"
F = um.Frame(0.17, fore=((0.044, -0.12), (0.044, -0.095)), girth=1.02, stout=1.08, head=(0, -0.105, 0.2), s=1.08)
ALMOND = [(-1.02, -0.45), (-0.95, 0.12), (-0.5, 0.52), (0.1, 0.8), (0.75, 1.0), (1.08, 0.7), (0.92, -0.2), (0.45, -0.88), (-0.3, -0.98)]


def saw(b, name, P, up, h, bone, teeth):
    """A low fin along a line with its edge in points: h its height, up the way it stands at each point."""
    L = spline(P, n=teeth * 6 + 1); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); n = len(L); t = np.linspace(0, 1, n)
    U = np.stack([np.interp(t, np.linspace(0, 1, len(up)), np.array(up, float)[:, i]) for i in range(3)], 1); U -= T * (U * T).sum(1, keepdims=True); U /= np.linalg.norm(U, axis=1, keepdims=True); X = np.cross(T, U)
    k = (t * teeth) % 1; e = h * (0.55 + 0.45 * np.where(k < 0.72, k / 0.72, (1 - k) / 0.28)) * np.clip(np.minimum(t, 1 - t) * 14, 0.12, 1)
    b.add(name, ex.solid(np.stack([L - U * 0.007 + X * 0.007, L + U * e[:, None] + X * 0.0012, L + U * e[:, None] - X * 0.0012, L - U * 0.007 - X * 0.007], 1)), DEEP, bone, fuse=False, surface="skin")


TAIL = [(0.0, 0.12, 0.07), (0.05, 0.195, 0.058), (0.14, 0.195, 0.052), (0.212, 0.12, 0.05), (0.236, 0.025, 0.056), (0.242, -0.052, 0.08), (0.255, -0.09, 0.122)]
TR = [0.06, 0.056, 0.0515, 0.048, 0.041, 0.031, 0.02]


def add_tail(b):
    b.add("tail", tube(TAIL, TR, seg=20, per=7), COAT, "tail")
    L = [np.array(p, float) + (0, 0, r * 0.93) for p, r in zip(TAIL, TR)]
    b.k.weigh = sibling("ponyta").shared(lambda P: np.ones(len(P)), "tail", "body", 0.82); b.k.build(voxel=0.0058, smooth=5, name="tail")
    # its fin and its fluke, on the body's bone, with which the tail mostly goes
    saw(b, "tailfin", L[1:], [(0, 0, 1)] * 5 + [(-0.45, 0.2, 0.85)] * 1, 0.019, "body", 11)
    O = np.array(TAIL[-1]) - (0.006, -0.008, 0.012); n = (0.45, -0.88, 0.1)
    E = [(0, -0.012), (0.022, 0.022), (0.036, 0.062), (0.031, 0.094), (0.015, 0.125), (0, 0.15)]; tone = lambda u, v: srgb(COAT) * (0.9 + 0.22 * smoothstep(0.0, 0.16, v))[:, None]
    for i, d in enumerate(((0.8, 0.42, 0.62), (0.9, 0.42, -0.24))):
        vane(b, f"fluke{i}", O, d, n, [(-u, v) for u, v in E], E, tone, "body", high=0.014, low=0.012, bend=lambda v: 0.012 * np.sin(np.clip(v / 0.164, 0, 1) * math.pi), surface="skin")


def add_fins(b, f):
    d, n = unit(0.9, 0.12, 0.42), (0.22, -0.96, 0.1); O = f.at(0.066, -0.006, 0.03); s = 1.12; E = lambda Q: [(u * s, v * s) for u, v in Q]
    A = E([(-0.012, -0.012), (-0.012, 0.05), (-0.008, 0.11), (0, 0.172)]); web = E([(0.03, -0.012), (0.066, 0.016), (0.083, 0.033), (0.065, 0.047), (0.063, 0.071), (0.046, 0.083), (0.04, 0.112), (0.022, 0.127), (0.013, 0.148), (0, 0.172)])
    ray = lambda q: (so.stroke(E([(0.004, 0.0), (q[0] * 0.5, q[1] * 0.48), q]), 0.0052), RAY); top = E([(-0.03, -0.02), (0.012, -0.02), (0.0085, 0.06), (0.003, 0.12), (0, 0.18), (-0.03, 0.18)])
    vane(b, "fin", O, d, n, A, web, fields(WEB, ray((0.082, 0.033)), ray((0.063, 0.071)), ray((0.04, 0.112)), (top, DEEP)), "head", high=0.0065, low=0.0065, mirror=True, bend=lambda v: 0.018 * np.sin(np.clip(v / 0.19, 0, 1) * math.pi), n=52, m=37, surface="skin")
    lock(b, "spar", [O + d * v + (0, 0, 0.007 * (1 - v / 0.19)) + unit(*n) * 0.018 * math.sin(max(v, 0) / 0.19 * math.pi) for v in (-0.01, 0.05, 0.11, 0.17, 0.192)], [0.0155, 0.013, 0.0085, 0.004, 0.0012], (0, 1, 0), DEEP, "head", f=0.9, fuse=False, mirror=True, seg=10, surface="skin")


def add_frill(b, f):
    c = f.at(0, 0.036, -0.02); N = 14; a0 = math.pi / 2
    def at(u, v):
        a = a0 + 2 * math.pi * u; p = (u * N) % 1; edge = 0.142 + 0.018 * np.abs(2 * p - 1) ** 1.6; r = (0.052 + (edge - 0.052) * v) * f.s
        return c + np.stack([r * np.cos(a), -0.05 * v ** 1.4 - 0.004 * np.cos(2 * math.pi * u * N) * v + 0.02 * np.sin(a) * v, r * np.sin(a) * 0.97], -1)
    def tone(u, v):
        p = np.abs(((u * N + 0.5) % 1) - 0.5) / N * 2 * math.pi * (0.052 + 0.1 * v); m = inside(p - 0.0024, 0.0016)[:, None] * (0.75 * smoothstep(0.25, 0.4, v) * (1 - smoothstep(0.86, 0.96, v)))[:, None]
        return srgb(FRILL) * (1 - m) + srgb(FRILLDK) * m
    cloth(b, "frill", at, N * 12 + 1, 9, 0.008, tone, tone, "head", centre=(0, 10), surface="skin")


def add_mouth(b, tree, f):
    p = so.Face(tree, f.at(0, -0.1, -0.048), (0, -1, -0.05)); s = f.s; lay = lambda n, O, c, l: b.add(n, cut(p.at, [(u * s, v * s) for u, v in O], l), c, "head", fuse=False, surface="skin")
    cut = lambda at, O, l: um.cutout(at, O, l, 0.007, 0.008)
    M = [(-0.0165, 0.008), (0, 0.0105), (0.0165, 0.008), (0.0125, -0.013), (0.005, -0.0215), (-0.005, -0.0215), (-0.0125, -0.013)]
    lay("lip", so.stroke([(-0.028, 0.013), (-0.015, 0.0075), (0, 0.0115), (0.015, 0.0075), (0.028, 0.013)], 0.0045), INK, 0.0035); lay("maw", M, MAW, 0.003); lay("tongue", ex.within(so.oval(0.0125, 0.011, (0, -0.0175)), M), TONGUE, 0.0046)
    q = so.Face(tree, f.at(0, -0.11, -0.022), (0, -1, 0.2)); b.add("nose", cut(q.at, so.oval(0.0056 * s, 0.0036 * s), 0.0035), INK, "head", fuse=False, surface="skin")


def vaporeon(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); f = F
    um.seat(b, f, COAT, neck=1.05, top=0.05)
    # the back fin stands on the skin itself, asked for along the spine
    tree = b.skin(0.0062); spine = [tree.ray_cast(Vector((0, y, z)) + Vector(u) * 0.4, -Vector(u))[0] for y, z, u in ((-0.02, 0.22, (0, 0.5, 0.866)), (0.02, 0.19, (0, 0.6, 0.8)), (0.05, 0.16, (0, 0.72, 0.694)), (0.07, 0.13, (0, 0.88, 0.475)), (0.08, 0.1, (0, 0.98, 0.199)))]
    saw(b, "backfin", [tuple(p) for p in spine], [(0, 0.45, 0.9), (0, 0.6, 0.8), (0, 0.75, 0.66), (0, 0.93, 0.35), (0, 1, 0.1)], 0.026, "body", 7)
    b.look((0, -0.085, 0.3), yaw=8, pitch=-2)
    um.head(b, f, COAT, snout=0.6); add_fins(b, f); add_frill(b, f)
    lock(b, "spike", [f.at(0, -0.055, 0.062), f.at(0, -0.054, 0.1), f.at(0, -0.04, 0.142), f.at(0, -0.02, 0.192)], np.array([0.019, 0.0165, 0.0095, 0.0012]) * f.s, (0, 1, 0), DEEP, "head", f=0.95, fuse=False, surface="shell")
    # the dark cap runs down the brow in a point under the spike and out to the fins
    cap = lx.mirrored([(0.0, 0.028), (0.034, 0.063), (0.06, 0.042), (0.088, 0.034), (0.12, 0.05), (0.12, 0.2)]); R = 0.09
    b.paint(lambda P: (lambda q: lx.poly_mask(np.arctan2(q[:, 0], -q[:, 1]) * R, q[:, 2], cap, edge=0.002) * inside(q[:, 1] - 0.012, 0.004))((P - f.H) / f.s), DEEP, on=["skull", "cheek"])
    tree = b.skin(0.0056); add_mouth(b, tree, f); b.ahead()
    b.build(voxel=0.0056, smooth=6, band=0.004, wband=0.04)
    b.again(); um.gaze(b, tree, f, (0.045, -0.082, -0.002), (0.56, -0.83, 0.04), (0.0265, 0.0235), ALMOND, [(None, INK, None), (so.oval(0.26, 0.42, (-0.2, 0.28)), "#FFFFFF", None)], INK, rim=1.02); b.ahead()
    add_tail(b); b.build(name="tailfins", surface=k.name); k.export(out)


if __name__ == "__main__":
    vaporeon(*args())
