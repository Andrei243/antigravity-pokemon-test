# Glaceon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glaceon.py -- <the export's Glaceon.glb> <out.glb>
# From its 3D picture: a fox of pale ice in blue. A hood of three facets lies on its brow and comes down in points between
# the eyes; from under it, at each temple, a long ribbon falls and flares into a dark lozenge; its ears are lozenges with
# lozenges in them, held out to the side; dark lozenges down its spine, dark socks with a peak in front, and a tail like a
# streamer that ends in one great dark lozenge. The family's frame, face and eyes are umbreon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, unit, inside, smoothstep, spline, args, sibling

um = sibling("umbreon"); lx, so, ex, lock, vane, fields = um.lx, um.so, um.ex, um.lock, um.vane, um.fields
COAT, SKY, SKYDK, DEEP, DEEPDK, INK = "#B9D6E6", "#35B4EA", "#1D86BE", "#0B6E96", "#0A5676", "#0A3A54"
F = um.Frame(0.22, fore=((0.052, -0.135), (0.052, -0.075)), hind=((0.055, 0.17), (0.055, 0.085)), head=(0, -0.13, 0.195), s=1.04)
ALMOND = [(-1.12, -0.55), (-0.7, 0.2), (-0.05, 0.66), (0.6, 0.92), (1.15, 0.98), (1.08, 0.1), (0.65, -0.7), (0.05, -0.95), (-0.6, -0.9)]


def add_ears(b, f):
    d, n = unit(0.8, 0.24, 0.6), (0.3, -0.92, 0.1); O = f.at(0.048, 0.012, 0.042); w = 1.05
    out = [(0.0, -0.008), (0.03, 0.05), (0.046, 0.095), (0.0445, 0.112), (0.026, 0.165), (0, 0.226)]; A = [(-u * w, v * w) for u, v in out]; B = [(u * w, v * w) for u, v in out]
    heart = [(0, 0.03), (0.0195, 0.088), (0.019, 0.1), (0, 0.165), (-0.019, 0.1), (-0.0195, 0.088)]
    vane(b, "ear", O, d, n, A, B, fields(COAT, ([(u * w, v * w) for u, v in heart], SKY)), "head", high=0.01, low=0.014, mirror=True, back=COAT)


def add_hood(b, f):
    """The hood: one smooth cap of three lobes, each to a point over the brow, a dark seam between them."""
    H = f.H; s = f.s
    def facet(V):
        """The brow of a slightly larger skull, cut into three flat faces; what lies under its hem or behind it is drawn in."""
        a = np.degrees(np.arctan2(V[:, 0], -V[:, 1])); q = np.clip(np.abs(a), 0, 92); m = np.where(q < 31, q, np.abs(q - 62)); r = np.hypot(V[:, 0], V[:, 1])
        W = V.copy(); k = 1 + (1.09 * math.cos(math.radians(31)) / np.cos(np.radians(m)) - 1) * smoothstep(0.1, 0.45, r); W[:, :2] *= k[:, None]
        hem = np.interp(q, [0, 31, 62, 92], [-0.1, 0.33, -0.04, 0.42]); shown = smoothstep(-0.03, 0.03, V[:, 2] - hem) * smoothstep(-0.05, 0.05, 0.22 - V[:, 1] + 0.12 * np.cos(np.radians(a) * 5.8))
        return W * (0.84 + 0.16 * shown)[:, None]
    b.add("cap", ell(f.at(0, -0.012, 0.006), np.array([0.101, 0.101, 0.098]) * s, deform=facet, sub=6), SKY, "head")
    for x, y, L in ((0.0, 0.0, 0.036), (0.045, 0.004, 0.032), (-0.045, 0.004, 0.032)):
        lock(b, f"peak{x}", [f.at(x * 0.8, y - 0.03, 0.078), f.at(x, y - 0.012, 0.094), f.at(x * 1.15, y + 0.008, 0.094 + L)], np.array([0.03, 0.022, 0.003]) * s, (0, 1, 0), SKY, "head", f=0.55)
    q = lambda P: np.degrees(np.arctan2(P[:, 0], -(P[:, 1] - H[1] + 0.012 * s)))
    b.paint(lambda P: inside((np.abs(np.abs(q(P)) - 31) / 57.3) * 0.1 - 0.0028, 0.0016) * inside(P[:, 1] - H[1] + 0.02, 0.006) * (P[:, 2] < H[2] + 0.093 * s), SKYDK)
    b.k.build(voxel=0.0048, smooth=2, name="hood")


def add_ribbons(b, f):
    """A streamer from each temple: narrow at its root, broad at its end, the last of it a dark lozenge."""
    for m in (1, -1):
        d = unit(0.4 * m, -0.18, -0.9); n = unit(0.42 if m > 0 else 0.3, -0.9, 0.05); O = f.at(0.09 * m, -0.024, 0.032); g = 1 if m > 0 else -1
        A = [(-0.014, 0), (-0.019, 0.06), (-0.026, 0.12), (-0.036, 0.178), (-0.03, 0.2), (0.0, 0.236)]; B = [(0.012, 0), (0.015, 0.06), (0.022, 0.12), (0.034, 0.165), (0.036, 0.185), (0.0, 0.236)]
        dark = [(-0.05, 0.166), (0.0, 0.128), (0.05, 0.15), (0.05, 0.25), (-0.05, 0.25)]
        vane(b, "ribbon" + ("R" if m > 0 else "L"), O, d, n, A, B, fields(SKY, (dark, DEEP)), "head", high=0.007, low=0.007, bend=lambda v: 0.03 * np.sin(np.clip(v / 0.236, 0, 1) * math.pi) - 0.01 * v / 0.236, back=fields(SKYDK, (dark, DEEPDK)), n=66, m=35)


def add_tail(b):
    q = 0.00166; M = lambda *P: [((172 - x) * q, (352 - y) * q) for x, y in P]
    U = M((176, 347), (140, 338), (116, 305), (99, 268), (86, 238), (66, 214), (38, 194)); L = M((176, 357), (140, 358), (108, 344), (76, 316), (46, 284), (38, 240), (38, 194))
    dark = M((94, 308), (62, 296), (42, 284), (30, 240), (30, 185), (90, 225))
    vane(b, "tail", (0.0, 0.16, 0.268), (0, 0, 1), (0.8, -0.6, 0), U, L, fields(COAT, (dark, DEEP)), "tail", high=0.011, low=0.011, back=fields(COAT, (dark, DEEPDK)), bend=lambda v: 0.012 * np.sin(v / 0.26 * math.pi), n=60, m=35)


def glaceon(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); f = F
    um.trunk(b, f, COAT); add_tail(b)
    for T in (f.fore, f.hind):
        for s in "RL":
            y0 = T[s][1]; b.paint(lambda P, y0=y0: inside(P[:, 2] - 0.066 - 0.55 * np.clip(y0 + 0.03 - P[:, 1], 0, 0.045), 0.002), DEEP, on=[t + s for t in (("fore", "forepaw") if T is f.fore else ("hind", "hindpaw"))] + [f"{'forepaw' if T is f.fore else 'hindpaw'}toe{i}{s}" for i in range(3)])
    # lozenges down the spine, seen from above
    top = lambda O: (lambda P: lx.poly_mask(P[:, 0], P[:, 1], O, edge=0.002) * (P[:, 2] > f.j + 0.045))
    b.paint(top([(0, -0.075), (0.052, 0.012), (0, 0.105), (-0.052, 0.012)]), DEEP, on=["middle", "chest", "rump", "neck"])
    b.look((0, -0.105, 0.35), yaw=-22)
    um.head(b, f, COAT, snout=0.95); add_ears(b, f); add_ribbons(b, f)
    tree = b.skin(0.0056); um.face(b, tree, f, INK, nose=INK, y=-0.106, z=-0.03, wide=0.022, smile=0.3); b.ahead()
    b.build(voxel=0.0056, smooth=5, band=0.004, wband=0.04)
    b.again(); add_hood(b, f)
    um.gaze(b, tree, f, (0.056, -0.074, -0.015), (0.72, -0.69, 0.0), (0.031, 0.0235), ALMOND, [(None, DEEP, None), (so.oval(0.5, 0.62, (-0.1, -0.1)), "#084A66", None), (so.oval(0.24, 0.42, (-0.24, 0.02)), "#FFFFFF", None)], INK, rim=1.12, brow=(0.0, 0.5)); b.ahead()
    k.export(out)


if __name__ == "__main__":
    glaceon(*args())
