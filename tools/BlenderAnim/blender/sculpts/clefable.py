# Clefable (No. 36) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/clefable.py -- <the export's Clefable.glb> <out.glb>
# From its two pictures: Clefairy grown (clefairy.py's shapes): a taller, paler pear of a body, long ears whose dark tips run
# down their upper edge, the curl smaller on the brow, a mild face of two small eyes and a slight open smile, both arms lifted
# with three soft points a hand, a pair of three long mauve wings behind the shoulders, two white toes a foot and a great
# rolled tail at its side.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, outward, srgb, args, sibling

C = sibling("clefairy")
PINK, PINKLT, PINKDK = "#F4BFB6", "#FBD5CD", "#D9998F"
DARK, INK, MAW, TONGUE = "#2E231D", "#17120F", "#7E2A2C", "#EE7F77"
WING = [(0, "#C48AAA"), (0.55, "#DBA9C3"), (1, "#E7BFD3")]
ROWS = [(0.075, 0.0), (0.083, 0.085), (0.115, 0.155), (0.18, 0.2), (0.26, 0.217), (0.345, 0.213), (0.43, 0.196), (0.505, 0.171), (0.575, 0.133), (0.628, 0.08), (0.645, 0.0)]


def clefable(src, out):
    k = Kit(src, coat="fur"); b = C.g.Bird(k); col = (PINKDK, PINK, PINKLT)
    b.add("body", C.pear(ROWS, deep=0.84), PINK, "body")
    for s, t in ((1, "R"), (-1, "L")):
        x = 0.112 * s; b.add("leg" + t, tube([(x * 0.94, -0.015, 0.19), (x, -0.026, 0.11), (x * 1.03, -0.036, 0.05)], [0.084, 0.076, 0.052], seg=24), PINK, "leg" + t)
        for i in (1, -1):
            b.add(f"toe{t}{i}", ell((x * 1.03 + 0.021 * i, -0.079, 0.02), (0.022, 0.024, 0.0195), sub=3), "#EEEDEF", "leg" + t, fuse=False, surface="shell")
    b.paint(lambda P: 0.5 * smoothstep(0.24, 0.02, P[:, 2]), PINKDK); b.paint(lambda P: 0.4 * smoothstep(0.02, 0.13, P[:, 1]), PINKDK)
    b.paint(lambda P: 0.65 * np.exp(-((P[:, 2] - 0.36) / 0.13) ** 2 - (P[:, 0] / 0.16) ** 2) * (P[:, 1] < -0.02), PINKLT)
    C.curl(b, (0.004, -0.122, 0.59), 0.07, at=(0.13, 0.05), colours=col)
    tree = b.skin(0.0078, 4); hit = lambda x, z: np.array(tree.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)))[0])
    # the face: a slight open smile, a bracket beside each eye
    O = [(-1.0, 0.9), (-0.5, 0.42), (0, 0.26), (0.5, 0.42), (1.0, 0.95), (0.72, -0.2), (0.38, -0.82), (0, -1.0), (-0.38, -0.84), (-0.72, -0.24)]
    def maw(u, v):
        m = inside(np.hypot(u / 0.75, (v + 0.95) / 0.75) - 1, 0.06)[:, None]; return srgb(MAW)[None] * (1 - m) + srgb(TONGUE)[None] * m
    p = hit(0.004, 0.422); C.patch(k, tree, p, (0.01, -1, 0.02), (0.047, 0.019), [(u * 1.07, v * 1.14) for u, v in O], "#4A2022", eps=0.0025); C.patch(k, tree, p, (0.01, -1, 0.02), (0.047, 0.019), O, maw, eps=0.0042, rings=24)
    for s in (1, -1):
        a = np.linspace(-1.05, 1.05, 11); L = [np.array(tree.ray_cast(Vector((s * (0.066 + 0.011 * math.cos(q)), -0.6, 0.476 + 0.023 * math.sin(q))), Vector((0, 1, 0)))[0]) for q in a]
        b.add(f"bracket{s}", outward(tube(L, np.interp(np.linspace(0, 1, 11), [0, 0.5, 1], [0.0006, 0.003, 0.0006]), seg=6, per=1)), INK, "body", fuse=False, surface="skin")
    # long ears, the dark of the tip running down the upper edge
    dark = lambda u, v: u > 0.8 - 0.3 * np.clip(v, 0, 1)
    front = lambda u, v: np.where(dark(u, v)[:, None], srgb(DARK)[None], C.ramp(np.clip(u / 0.7, 0, 1), [(0, PINK), (1, PINKLT)])); back = lambda u, v: np.where(dark(u, v)[:, None], srgb(DARK)[None], srgb(PINK)[None])
    C.ear(b, 1, (0.095, 0.0, 0.588), (0.175, 0.0, 0.468), (0.365, 0.012, 0.632), front, back, (0.32, -1, 0.1), thick=0.038); C.ear(b, -1, (-0.055, 0.0, 0.622), (-0.166, 0.0, 0.508), (-0.27, 0.012, 0.762), front, back, (-0.32, -1, 0.1), thick=0.038)
    C.rolled_tail(b, (0.06, 0.1, 0.12), (0.158, 0.19, 0.18), 0.098, 0.058, 0.042, turns=1.35, colours=col)
    for s in (1, -1):                                                                  # three long lobes a wing, flat, their faces to the front and back
        up = 0.06 if s < 0 else 0.0
        for i, (tx, tz, w) in enumerate(((0.33, 0.55, 0.036), (0.345, 0.445, 0.034), (0.3, 0.35, 0.029))):
            o = np.array([0.075, 0.15, 0.415 - 0.02 * i]); e = np.array([tx, 0.215, tz + up]); V, F = tube([o + (e - o) * h for h in (0, 0.3, 0.62, 0.86, 1)], [w * 0.6, w, w * 0.88, w * 0.55, w * 0.2], seg=18)
            y = o[1] + (V[:, 0] - o[0]) / (e[0] - o[0]) * (e[1] - o[1]); V[:, 1] = y + (V[:, 1] - y) * 0.5; h = np.clip((V[:, 0] - o[0]) / (e[0] - o[0]), 0, 1); V[:, 0] *= s
            b.add(f"wing{i}{s}", outward((V, F)), None, "wing" + ("R" if s > 0 else "L"), tint=C.ramp(h, WING), fuse=False, surface="skin")
    ob = b.build(voxel=0.0078, smooth=5, band=0.008, wband=0.03)
    for t in "RL":
        C.share(ob, "ear" + t, "body", 0.5)
    P = [hit(0.044 * s + 0.003, 0.476) for s in (1, -1)]; C.dots(b, k.name, list(zip(P, [unit(0.2 * s, -1, 0.04) for s in (1, -1)])), (0.0095, 0.0215), (0.022, 0.021), "#F6C5BC")
    C.hand(b, "L", "armL", [(-0.13, -0.02, 0.345), (-0.185, -0.045, 0.375), (-0.228, -0.07, 0.43), (-0.248, -0.082, 0.468)], [0.066, 0.06, 0.05, 0.041], [((-0.243, -0.09, 0.512), (0.05, -0.1, 1), 0.03, 0.019, False), ((-0.285, -0.1, 0.488), (-0.9, -0.3, 0.5), 0.026, 0.018, False), ((-0.21, -0.09, 0.497), (0.8, -0.15, 0.6), 0.026, 0.017, False)], colours=col)
    C.hand(b, "R", "armR", [(0.13, -0.02, 0.34), (0.19, -0.05, 0.362), (0.24, -0.085, 0.4), (0.266, -0.1, 0.43)], [0.066, 0.06, 0.05, 0.041], [((0.275, -0.112, 0.472), (0.15, -0.1, 1), 0.03, 0.019, False), ((0.308, -0.125, 0.437), (1, -0.35, 0.15), 0.026, 0.018, False), ((0.234, -0.115, 0.466), (-0.6, -0.15, 0.8), 0.026, 0.017, False)], colours=col)
    b.paint(lambda P: 0.4 * smoothstep(0.03, -0.03, P[:, 2] - np.interp(P[:, 0], [-0.26, -0.13, 0.13, 0.28], [0.37, 0.32, 0.32, 0.36])), PINKDK)
    ob = b.build(voxel=0.0078, smooth=5, band=0.008, wband=0.03, name="arms"); C.share(ob, "armR", "body", 0.65); C.share(ob, "armL", "body", 0.65)
    k.export(out)


if __name__ == "__main__":
    clefable(*args())
