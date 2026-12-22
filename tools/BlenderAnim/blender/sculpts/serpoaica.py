# Serpoaica (Carpathia No. 10171, Water/Poison) sculpted on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/serpoaica.py -- <the export's Serpoaica.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10171-Serpoaica.jpg) and its brief (CP-dex-4, "171"): Serpel grown
# great and venomous: the same coils and the same great U of a neck, its belly now barred with seams; a flat-browed adder's
# face, its mouth wide open on two long fangs, venom running from them, a thick forked tongue; ears like a dragon's wings,
# a tall spined crest down the nape, a surf of fins over the hump and round the tail. The drops flying off the fins are left
# out; three of venom hang where they form. serpel.py's snake(great=True) builds it and asks grown_head and fins of here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import args, sibling, ell, tube, srgb, spline, polygon, outward, hull, unit
from mathutils import Vector

y = sibling("serpel"); y.OFF = y.GROWN_OFF
b = y.b

SLANT = [(-1.0, -0.62), (-0.5, -0.12), (0.1, 0.34), (0.62, 0.72), (1.0, 1.0), (0.98, 0.35), (0.72, -0.35), (0.25, -0.82), (-0.35, -0.95), (-0.75, -0.85)]


def slit_eye(u, v):
    """Smoke-dark, a slit of black, a glint."""
    c = np.tile(srgb("#77747E"), (len(u), 1)); c[v < -0.35] = srgb("#98959D"); c[v > 0.35] = srgb("#5A5861")
    c[np.hypot((u - 0.02) / 0.19, (v + 0.12) / 0.78) < 1] = srgb("#141216"); c[np.hypot((u + 0.32) / 0.15, (v - 0.02) / 0.2) < 1] = srgb("#FFFFFF")
    return c


def drop(p, r, l):
    """A drop drawn out above."""
    p = np.array(p, float); return outward(tube([p + (0, 0, l), p + (0, 0, l * 0.45), p + (0, 0, l * 0.12), p - (0, 0, r * 0.55), p - (0, 0, r)], [r * 0.12, r * 0.42, r * 0.95, r * 0.8, r * 0.15], seg=10, per=4))


def grown_head(k, c, cord):
    hx, hz = y.drawn_in(338, 460, True, y.GROWN_IN); f = y.Face(y.at(hx, 722 - hz, 0.17), 200 + hx - 338, 85 - (hz - 460), -28, -13); h = f.h
    k.add("skull", h.put(b.loft([((0, q, z), w, lo, hi) for q, w, z, lo, hi in ((-0.146, 0.022, 0.0, 0.017, 0.018), (-0.13, 0.036, 0.003, 0.03, 0.028), (-0.1, 0.044, 0.01, 0.035, 0.04), (-0.06, 0.057, 0.02, 0.038, 0.05), (-0.015, 0.074, 0.024, 0.04, 0.066), (0.035, 0.08, 0.022, 0.042, 0.071), (0.085, 0.07, 0.012, 0.05, 0.067), (0.13, 0.052, 0.0, 0.05, 0.052))], (0, 0, 1.0), sq=2.35, seg=26)), c["skin"], "head")
    k.add("jaw", h.put(b.loft([((0, q, z), w, lo, hi) for q, w, z, lo, hi in ((0.065, 0.05, -0.024, 0.03, 0.02), (0.02, 0.056, -0.04, 0.02, 0.018), (-0.025, 0.05, -0.062, 0.017, 0.015), (-0.066, 0.037, -0.086, 0.015, 0.012), (-0.096, 0.025, -0.097, 0.013, 0.01), (-0.11, 0.014, -0.096, 0.01, 0.008))], (0, 0, 1.0), sq=2.4, seg=24)), c["jaw"], "head")
    for s in (1, -1):
        e = f.own(384, 492, 0.06) * (s, 1, 1)
        k.add(f"socket{s}", h.put(ell(e + (-0.003 * s, 0.006, -0.002), (0.0235, 0.044, 0.034))), c["skin"], "head")
        k.add(f"brow{s}", h.put(tube([e + (-0.004 * s, -0.052, 0.002), e + (0.009 * s, -0.026, 0.022), e + (0.012 * s, 0.006, 0.039), e + (0.003 * s, 0.042, 0.052)], [0.007, 0.0115, 0.012, 0.007], seg=12)), c["skin"], "head")
        k.add(f"cheek{s}", h.put(ell((0.05 * s, 0.044, -0.026), (0.026, 0.036, 0.029))), c["jaw"], "head")
        k.add(f"jowl{s}", h.put(ell((0.05 * s, 0.03, 0.006), (0.032, 0.05, 0.026), rot=(8, 0, 0))), c["skin"], "head")
        k.add(f"nose{s}", h.put(ell(f.own(190, 588, 0.026) * (s, 1, 1), (0.014, 0.019, 0.015))), c["skin"], "head")
    # the roof of the mouth and what is seen down it
    k.paint(lambda P: (lambda q: b.inside(np.maximum(q[:, 2] + 0.0195, np.maximum(np.abs(q[:, 0]) - 0.82 * np.interp(q[:, 1], [-0.14, -0.1, -0.05, 0.03], [0.024, 0.042, 0.06, 0.07]), q[:, 1] - 0.03)), 0.002))((P - h.c) @ h.M), c["mouth"], on=["skull"])
    top = [(-0.112, 0.03, -0.02), (-0.06, 0.044, -0.014), (-0.01, 0.0565, -0.011), (0.03, 0.062, -0.012)]; bot = [(0.02, 0.0525, -0.038), (-0.026, 0.0445, -0.052), (-0.066, 0.031, -0.076), (-0.09, 0.02, -0.087)]
    V, F = hull(np.array([h((s * w, q, z)) for q, w, z in top + bot for s in (1, -1)]))
    q = (V - h.c) @ h.M
    b.tint(k, "gape", (V, F), b.ramp(q[:, 1], [(-0.1, "#2E2227"), (-0.02, "#3E2E35"), (0.03, "#7C5A60")]), "head", surface="skin")
    for s in (1, -1):
        for nm, P, r in (("fang", ((0.0275, -0.121, -0.018), (0.0285, -0.126, -0.04), (0.027, -0.1235, -0.058), (0.0255, -0.115, -0.074)), (0.0085, 0.0078, 0.005, 0.0008)),
                         ("tooth", ((0.0165, -0.1, -0.092), (0.0175, -0.1045, -0.078), (0.017, -0.1035, -0.063)), (0.0058, 0.0044, 0.0007)), ("tusk", ((0.043, -0.074, -0.014), (0.044, -0.076, -0.026), (0.043, -0.072, -0.037)), (0.0052, 0.004, 0.0007))):
            k.add(f"{nm}{s}", outward(tube([h((x * s, q, z)) for x, q, z in P], r, seg=9, per=4)), "#F1EBD2", "head", fuse=False, surface="shell")
    for i, (x, yy, z, r, l) in enumerate(((0.0255, -0.114, -0.086, 0.0068, 0.02), (-0.0255, -0.114, -0.09, 0.006, 0.018), (0.012, -0.088, -0.168, 0.0085, 0.066))):
        k.add(f"venom{i}", drop(h((x, yy, z)), r, l), "#A8E04A", "head", fuse=False, glow="#5E8A1E", surface="shell")
    lip = [(150, 655, 0.012), (240, 660, 0.034), (330, 622, 0.045), (450, 580, 0.056), (540, 535, 0.062)]
    tree = b.surface_of(k, 0.0062, 4)
    for s in (1, -1):
        N = [f.own(x, z, 0.03) for x, z in ((186, 612), (192, 598), (208, 588))]
        k.add(f"nostril{s}", outward(tube([y.skin_at(f, tree, p, 0.0006, s) for p in N], [0.0024, 0.0046, 0.002], seg=8, per=3)), c["ink"], "head", fuse=False)
    sq = [(0.86, 0.96), (0.96, 0.8), (1.0, 0.0), (0.92, -0.85), (0.8, -0.96), (0, -1), (-0.85, -0.92), (-0.96, -0.8), (-1, 0), (-0.93, 0.83), (-0.8, 0.95), (0, 1)]
    for x, z, X, w, l in ((298, 404, 0.034, 0.0165, 0.0155), (418, 362, 0.03, 0.0125, 0.012), (494, 446, 0.07, 0.012, 0.012), (550, 432, 0.07, 0.0095, 0.0095)):
        for s in (1, -1):
            p = f.own(x, z, X) * (s, 1, 1); d = unit(*(p - (0, p[1] + 0.01, 0.015))); hit = tree.ray_cast(Vector(h(p + d * 0.1)), Vector(-h.way(d)))[0]
            k.decal(np.array(hit) if hit else h(p), h.way(d), (w, l), c["check"], up=h.way((0, -1, 0)), eps=0.0028, rings=5, segs=24, outline=polygon(sq))
    for q in (0.05, 0.1):
        hit = tree.ray_cast(Vector(h((0, q, 0.3))), Vector(-h.way((0, 0, 1))))[0]
        k.decal(np.array(hit) if hit else h((0, q, 0.09)), h.way((0, 0.15, 1)), (0.03, 0.017), c["check"], up=h.way((0, -1, 0)), eps=0.0028, rings=6, segs=24, outline=polygon(sq))
    y.ears(k, f, c, [[(520, 368, 0.05), (640, 235, 0.088), (760, 112, 0.115), (902, 40, 0.14)], [(565, 385, 0.06), (680, 330, 0.09), (790, 280, 0.115), (900, 247, 0.138)], [(590, 425, 0.064), (650, 440, 0.082), (710, 450, 0.1), (775, 452, 0.112)], [(590, 460, 0.064), (640, 500, 0.078), (690, 530, 0.09), (738, 553, 0.1)]],
           [(0.0158, (450, 378, 0.042), (590, 275, 0.074), (740, 118, 0.112), (900, 36, 0.139)), (0.0125, (540, 400, 0.058), (650, 345, 0.084), (740, 300, 0.106), (850, 262, 0.128)), (0.0115, (560, 440, 0.062), (630, 442, 0.08), (690, 450, 0.096), (756, 453, 0.109))], (0.4, 0.42, 0.45))
    y.forked(k, f, c, [(430, 645, 0.0), (350, 705, 0.0), (250, 754, 0.0), (160, 790, 0.0), (112, 842, 0.0)], [[(82, 890, -0.004), (62, 962, -0.008)], [(108, 905, 0.006), (128, 978, 0.012)]], 0.0135)
    return f, (386, 490, 0.06), (0.0345, 0.0265), SLANT, slit_eye, (0.92, -0.33, 0.1)


def fins(k, c, cord, fin):
    """The nape's spined crest, the surf over the hump, the spray round the tail."""
    fin("nape", [(40.3, 498, 196, 0), (39.5, 550, 212, 0), (38.4, 577, 298, 0), (37.2, 552, 366, 0), (36.0, 506, 424, 0), (35.2, 474, 446, 0)], cut=0.42, valley=None, thick=0.022, nq=11)
    fin("surf", [(29.5, 497, 534, 0), (28.9, 500, 428, 0), (28.2, 532, 410, 0), (27.3, 614, 330, 0), (26.5, 722, 314, 0), (25.8, 782, 370, 0), (25.1, 797, 438, 0), (24.5, 788, 500, 0), (23.9, 771, 556, 0), (23.3, 742, 588, 0)], cut=0.45, valley=0.3, thick=0.026, bulge=1.0, nq=10)
    pal = (c["findark"], c["fin"], c["finlit"], c["vein"]); low = lambda x, z, _: y.low(x, z)
    b.add_fin(k, "spray", [(2.9, 452, 174, 0), (2.4, 414, 160, 0), (1.9, 404, 108, 0), (1.4, 418, 52, 0), (1.0, 462, 14, 0), (0.6, 516, 4, 0), (0.25, 580, 3, 0), (0.0, 690, 16, 0)], pal, cord=cord, place=low, cut=0.45, valley=0.3, thick=0.024, bulge=1.0, nq=10)
    b.add_fin(k, "wash", [(0.0, 700, 26, 0), (0.25, 640, 84, 0), (0.7, 570, 92, 0), (1.15, 520, 92, 0)], pal, cord=cord, place=low, cut=0.5, valley=0.3, thick=0.024, bulge=1.0, nq=10)


if __name__ == "__main__":
    y.snake(*args(), great=True)
