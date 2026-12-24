# Mantine sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mantine.py -- <the export's Mantine.glb> <out.glb>
#
# Grown from mantyke.py (Ray: its body and its wings as one mass; its feelers, its marks). From the references: a great
# ray, midnight blue above and pale lilac beneath, its body round as a pillow and its wings long, arched and swept, the
# blue coming over their front edge in a row of points; two blunt feelers leaning forward from its brow; small round eyes
# with a white middle, a small smile with two fangs drawn under it, two slits on each side; a pale blue ribbon of a tail;
# and a small green Remoraid held under its +X wing.
# It is banked and its nose is up: the front camera looks at its belly and the points along its wings, the back camera
# down on the whole of its cape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, inside, smoothstep, unit, spline, sibling, args

my, fi = sibling("mantyke"), sibling("finneon")
Swim, Ray, pad, loft, ramp, eyes_of, so, mark, feelers, fin_weights = fi.Swim, my.Ray, fi.pad, fi.loft, fi.ramp, fi.eyes_of, fi.so, my.mark, my.feelers, my.fin_weights
vane = sibling("glacirune").vane

NAVY, NAVY2, NAVY3, LILAC, LILAC2, LILAC3, INK = "#14365E", "#1D4C7C", "#0D2850", "#D6C5E4", "#E8DAF1", "#BFABD4", "#14141E"
TAIL, TAIL2, GREEN, GREEN2, GREEN3 = "#A9CFEA", "#D2EAFA", "#9FC0B0", "#C6D8CA", "#7FA595"

C = np.array([0, 0, 0.135])
RAY = Ray([(0.04, -0.12, 0.13, 0.163, 0.046, 0.0), (0.125, -0.115, 0.135, 0.172, 0.036, 0.03), (0.2, -0.1, 0.115, 0.192, 0.0245, 0.075), (0.275, -0.07, 0.094, 0.207, 0.0195, 0.09), (0.35, -0.028, 0.088, 0.212, 0.017, 0.086), (0.415, 0.02, 0.094, 0.205, 0.0155, 0.066), (0.462, 0.058, 0.103, 0.193, 0.0135, 0.04), (0.48, 0.078, 0.1, 0.187, 0.008, 0.015)], thin=0.32)
BODY, R = np.array([0, -0.005, 0.13]), np.array([0.163, 0.175, 0.111])
BROW = ([0, 0.03, 0.066, 0.1, 0.135, 0.17, 0.2, 0.5], [0.188, 0.194, 0.21, 0.206, 0.186, 0.17, 0.165, 0.165])
# the hem of the blue under each wing: how far behind the front edge it comes, in points
TEETH = ([0.11, 0.185, 0.193, 0.238, 0.246, 0.292, 0.3, 0.345, 0.353, 0.395, 0.402, 0.5], [0.05, 0.12, 0.07, 0.108, 0.058, 0.092, 0.044, 0.07, 0.024, 0.046, 0.008, 0.005])


def remoraid(k, at):
    """The small fish that rides under the wing: a loose body with its fins, its eye a ring."""
    b = Swim(k, at, yaw=48, pitch=-14, roll=0); kw = dict(fuse=False, surface="skin")
    V, F = loft([(-0.05, 0.002, 0.004, 0.004), (-0.046, 0.002, 0.012, 0.011), (-0.03, 0.001, 0.0215, 0.018), (-0.005, 0, 0.0255, 0.0205), (0.02, 0, 0.019, 0.015), (0.042, 0.001, 0.0095, 0.008), (0.056, 0.001, 0.006, 0.005)], seg=20, n=20)
    b.add("rem", (V + at, F), None, "body", tint=ramp((V[:, 2] / 0.025 + 1) / 2, [(0, GREEN2), (0.4, GREEN), (0.75, GREEN), (1, GREEN3)]), **kw)
    for i, (r, e, w, t, n, m) in enumerate((((0, 0.05, 0.002), (0.006, 0.093, 0.03), 0.017, 0.004, (0.9, -0.3, 0), 0.7), ((0, 0.05, 0.0), (0.006, 0.088, -0.034), 0.017, 0.004, (0.9, -0.3, 0), 0.7), ((0, -0.012, 0.02), (0, 0.016, 0.043), 0.012, 0.004, (1, -0.2, 0), 0.6), ((0, 0.0, -0.02), (0.004, 0.026, -0.04), 0.011, 0.004, (1, -0.2, 0), 0.6))):
        s, u = pad(at + r, at + e, w, t, n, most=m, sub=12, seg=10); b.add(f"remfin{i}", s, None, "body", tint=ramp(u, [(0, GREEN), (1, "#D2DCD2")]), **kw)
    s, u = pad(at + (0.015, -0.015, -0.006), at + (0.045, 0.012, -0.012), 0.01, 0.004, (0.4, -0.8, 0.5), most=0.65, sub=12, seg=10)
    b.add("remarm", s, None, "body", tint=ramp(u, [(0, GREEN), (1, "#D2DCD2")]), **kw)
    for s in (1, -1):
        for j, (r, c) in enumerate(((0.0088, INK), (0.0066, "#EEF2EE"), (0.0034, INK))):
            b.add(f"remeye{s}{j}", ell(at + np.array([(0.0148 + 0.0011 * j) * s, -0.03, 0.0065]), (0.0035, r, r), sub=2), c, "body", **kw)


def mantine(src, out):
    k = Kit(src, coat="skin"); b = Swim(k, C, yaw=13, pitch=-19, roll=10); level = Swim(k, C, yaw=13)
    def belly(V):
        V = V.copy(); f = np.clip(V[:, 1], 0, 1); V[:, 0] *= 1 - 0.16 * f ** 2; V[:, 2] *= 1 - 0.14 * f ** 2
        return V
    b.add("body", ell(BODY, R, deform=belly), LILAC, "body"); b.add("wing", RAY.wing(), LILAC, "fin{s}", mirror=True)
    # over a place: the brow's line on the body, the wing's own middle beyond it; the blue comes under in points
    def blue(P):
        x = np.abs(P[:, 0]); w = smoothstep(0.155, 0.17, x); z = P[:, 2]
        body = inside(np.interp(x, *BROW) - 0.05 * smoothstep(0.0, 0.14, P[:, 1]) - z, 0.004)
        top = inside(RAY.mid(x, P[:, 1]) - z, 0.0035); under = inside(P[:, 1] - RAY.lead(x) - np.interp(x, *TEETH), 0.0035) * inside(RAY.mid(x, P[:, 1]) - z - 0.042, 0.004)
        return body * (1 - w) + np.maximum(top, under) * w
    b.paint(lambda P: 0.8 * smoothstep(0.1, 0.18, P[:, 2]) * smoothstep(0.02, -0.08, P[:, 1]), LILAC2); b.paint(lambda P: 0.7 * smoothstep(0.09, 0.035, P[:, 2]), LILAC3)
    b.paint(blue, NAVY); b.paint(lambda P: 0.8 * blue(P) * smoothstep(0.05, -0.08, P[:, 1] - RAY.lead(P[:, 0]) - 0.02) * smoothstep(0.02, 0.05, P[:, 2] - RAY.mid(P[:, 0], P[:, 1]) + 0.03), NAVY2)
    b.paint(lambda P: 0.6 * blue(P) * smoothstep(0.03, 0.12, P[:, 1]), NAVY3)
    tree = b.skin(0.0056, 5)
    root = level.back(b.out(np.array([0.064, -0.085, 0.205])))
    feelers(level, root, [(0.066, root[1] - 0.008, root[2] + 0.055), (0.066, root[1] - 0.034, root[2] + 0.108), (0.064, root[1] - 0.07, root[2] + 0.148), (0.063, root[1] - 0.085, root[2] + 0.16)], [0.0175, 0.02, 0.0235, 0.0265, 0.0255], (NAVY3, NAVY, NAVY2))
    # its small smile with the two fangs' lines, and the slits on each side
    f = so.Face(tree, (0, -0.175, 0.153), (0, -1, 0.1))
    mark(b, "smile", f, so.stroke([(-0.038, 0.004), (-0.02, -0.0045), (0, -0.0065), (0.02, -0.0045), (0.038, 0.004)], 0.0062), INK, "head")
    for i, (u, v) in enumerate(((-0.019, -0.004), (0.019, -0.004))):
        mark(b, f"fang{i}", f, so.stroke([(u, v), (u * 1.04, v - 0.0125)], 0.0052), INK, "head", 0.003)
    for s in (1, -1):
        f = so.Face(tree, (0.128, -0.1, 0.095), (0.82, -0.72, -0.3), s)
        for i, u in enumerate((-0.0125, 0.0125)):
            mark(b, f"slit{s}{i}", f, so.stroke([(u - 0.0125, -0.0165), (u + 0.002, -0.002), (u + 0.0115, 0.0165)], 0.0072), INK)
    # the tail: a ribbon of pale blue that runs back and to +X
    q = math.radians(48); a = level.back(b.out(np.array([0, 0.15, 0.1]))); d = np.array([math.sin(q), math.cos(q), 0]); L = spline([a + d * t + (0, 0, z) for t, z in ((-0.02, 0.01), (0.05, -0.018), (0.12, -0.024), (0.19, -0.008), (0.26, -0.03))], n=26)
    w = np.interp(np.linspace(0, 1, 26), [0, 0.2, 0.42, 0.7, 0.9, 1], [0.008, 0.018, 0.024, 0.02, 0.009, 0.001]); s, t, u, _ = vane(L, w, w, (math.cos(q), -math.sin(q), 0.25), 0.016)
    level.add("tail", s, None, "tail", tint=ramp((u + 1) / 2, [(0, TAIL), (0.5, TAIL2), (1, TAIL2)]), fuse=False, surface="skin")
    remoraid(k, np.array([0.225, -0.005, 0.142]))
    place, n = (0.09, -0.134, 0.178), (0.5, -0.85, 0.22)
    k.weigh = fin_weights(b, 0.115, 0.21, head=(-0.03, -0.09), tail=(0.12, 0.17)); fi.build_worn(b, ("smile", "fang", "slit"), voxel=0.0056, smooth=5, band=0.004)
    eyes_of(b, tree, place, n, (0.0205, 0.0205), so.oval(1, 1), [(None, INK, None), (so.oval(0.44, 0.44), "#FFFFFF", None)], INK, brow=(0.32, 0.45), line=0.26, fine=0.012, rim=1.0)
    k.export(out)


if __name__ == "__main__":
    mantine(*args())
