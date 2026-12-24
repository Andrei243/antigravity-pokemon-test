# Togekiss sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/togekiss.py -- <the export's Togekiss.glb> <out.glb>
#
# From the references: a white glider, its head and body one smooth pear with no neck, and its wings the body's own sides
# drawn out long and round, a feathered lobe curled on each in a grey line; three broad points swept back off its head,
# blue on its left, white in the middle, red on its right; small tall black eyes and a happy open mouth; a few solid red
# and blue triangles on its belly; two pairs of little white toes and three small feathers for a tail.
# Its wings are carried in a V and trimmed a little against the drawing, or the body would be a speck in the game's cell;
# it is yawed and banked, so that both cameras see a wing broad. Body and wings are one fused mass (mantyke.py's Ray).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, srgb, inside, smoothstep, unit, spline, outward, sibling, args

fi, my, re = sibling("finneon"), sibling("mantyke"), sibling("regigigas")
Swim, pad, loft, ramp, cutout, eyes_of, so, build_worn, mark, Ray, View = fi.Swim, fi.pad, fi.loft, fi.ramp, fi.cutout, fi.eyes_of, fi.so, fi.build_worn, my.mark, my.Ray, re.View

WHITE, WHITE2, WHITE3, BLUE, BLUE2, RED, RED2, LINE, INK, MAW, TONGUE = "#BFCBD0", "#D3DEE0", "#97A8B2", "#3E94D2", "#5FB4EC", "#DE4434", "#F0685A", "#7C8C98", "#10141C", "#8A343A", "#E07A78"

C = np.array([0, 0, 0.19])
ROWS = [(-0.236, 0.262, 0.011, 0.011), (-0.227, 0.261, 0.045, 0.049), (-0.196, 0.257, 0.077, 0.084), (-0.14, 0.24, 0.112, 0.121), (-0.04, 0.203, 0.134, 0.15), (0.065, 0.19, 0.131, 0.149), (0.135, 0.185, 0.106, 0.118), (0.182, 0.178, 0.074, 0.082), (0.21, 0.169, 0.036, 0.042), (0.221, 0.166, 0.01, 0.01)]
WINGS = Ray([(0.05, -0.07, 0.12, 0.262, 0.05, 0.0), (0.135, -0.068, 0.132, 0.272, 0.034, 0.03), (0.2, -0.068, 0.148, 0.295, 0.0275, 0.08), (0.27, -0.05, 0.158, 0.324, 0.0235, 0.105), (0.34, -0.016, 0.152, 0.35, 0.02, 0.1), (0.405, 0.028, 0.136, 0.37, 0.0175, 0.075), (0.455, 0.07, 0.126, 0.382, 0.0145, 0.038), (0.474, 0.092, 0.12, 0.386, 0.0075, 0.008)], thin=0.4)
SIDE = View(60, 0.0018, 215, 270, 0.19, (0, 0, 0.19))
TRI = [([(188, 300), (174, 315), (202, 319)], RED), ([(210, 322), (236, 320), (222, 335)], BLUE), ([(252, 333), (274, 328), (253, 345)], BLUE)]
FRONT = View(0, 0.0018, 0, 270, 0.19, (0, 0, 0.19))
CURL = [(0.392, 0.128), (0.365, 0.075), (0.315, 0.043), (0.255, 0.046), (0.212, 0.08), (0.206, 0.112), (0.226, 0.13), (0.265, 0.122), (0.302, 0.098), (0.314, 0.072)]


def add_marks(b, tree):
    # the curl on both faces of each wing, drawn in plan and cast from above and from below
    for s in (1, -1):
        for way in (1, -1):
            def at(u, v, l, way=way):
                R = []
                for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                    q = tree.ray_cast(Vector((x, y, WINGS.mid(x) + 0.2 * way)), Vector((0, 0, -way))); R.append(np.array(q[0]) + np.array(q[1]) * h if q[0] is not None else np.array([x, y, WINGS.mid(x)]))
                return np.array(R)
            b.add(f"curl{s}{way}", cutout(at, so.stroke([(x * s, y) for x, y in CURL], 0.0058), 0.002, 0.0055, 0.013), LINE, "wing" + ("R" if s > 0 else "L"), fuse=False, surface="skin")
    f = so.Face(tree, (0, -0.236, 0.243), (0, -1, 0.02)); M = [tuple(p[:2]) for p in spline([(-0.032, 0.014, 0), (-0.016, 0.0105, 0), (0, 0.0095, 0), (0.016, 0.0105, 0), (0.032, 0.014, 0)], per=4)] + [tuple(p[:2]) for p in spline([(0.0305, 0.0, 0), (0.0215, -0.016, 0), (0.0075, -0.0245, 0), (-0.0075, -0.0245, 0), (-0.0215, -0.016, 0), (-0.0305, 0.0, 0)], per=4)]
    mark(b, "mouth", f, [(u * 1.09, (v + 0.004) * 1.11 - 0.004) for u, v in M], INK, "head", 0.002, 0.012); mark(b, "maw", f, M, MAW, "head", 0.0036, 0.012); mark(b, "tongue", f, [(u * 0.96, v * 0.96 - 0.0004) for u, v in so.clip(M, -0.003, 0.0)], TONGUE, "head", 0.0052, 0.012)


def togekiss(src, out):
    k = Kit(src, coat="fur"); b = Swim(k, C, yaw=13, pitch=-6, roll=5)
    b.add("pear", loft(ROWS, seg=32), WHITE, "body"); b.add("wing", WINGS.wing(), WHITE, "wing{s}", mirror=True)
    b.paint(lambda P: 0.75 * smoothstep(0.17, 0.3, P[:, 2]), WHITE2); b.paint(lambda P: 0.65 * smoothstep(0.15, 0.06, P[:, 2]), WHITE3)
    for t, c in TRI:
        b.paint(SIDE.field(t, (1, -1), soft=1.2), c, on=["pear"])
    b.paint(FRONT.field([(-14, 297), (14, 297), (0, 314)], soft=1.2), BLUE, on=["pear"])
    tree = b.skin(0.0052, 6); add_marks(b, tree)
    # the crown: three broad points swept back
    for name, a, e, w, t, face, tones, h in (("red", (-0.05, -0.17, 0.318), (-0.128, 0.0, 0.4), 0.037, 0.0175, (-0.62, -0.3, 0.72), [(0, WHITE2), (0.26, WHITE), (0.27, RED), (0.6, RED2), (1, RED)], (-0.01, 0.0, 0.02)), ("blue", (0.05, -0.17, 0.318), (0.128, 0.0, 0.4), 0.037, 0.0175, (0.62, -0.3, 0.72), [(0, WHITE2), (0.26, WHITE), (0.27, BLUE), (0.6, BLUE2), (1, BLUE)], (0.01, 0.0, 0.02)),
                                             ("white", (0, -0.19, 0.318), (0.006, 0.012, 0.448), 0.043, 0.02, (0.35, -0.5, 0.79), [(0, WHITE), (0.5, WHITE2), (1, WHITE2)], (0, -0.004, 0.026))):
        s, u = pad(a, e, w, t, face, most=0.5, bend=h, sub=40, seg=22); d = np.array(e) - np.array(a); V = s[0].copy(); m = np.array(a) + np.outer(u, d) + np.outer(np.sin(np.pi * u), h); V = m + (V - m) * (1 - 0.62 * smoothstep(0.6, 1.0, u))[:, None]       # its end drawn to a point
        b.add("crown" + name, (V, s[1]), None, "head", tint=ramp(u, tones), fuse=False, surface="skin")
    # three small feathers for a tail, and the toes
    for i, (e, w) in enumerate((((0.0, 0.322, 0.19), 0.0235), ((0.052, 0.294, 0.146), 0.021), ((-0.052, 0.294, 0.146), 0.021))):
        s, u = pad((e[0] * 0.3, 0.19, 0.165), e, w, 0.0125, (0.45, -0.3, 0.85), most=0.62, sub=20, seg=14); b.add(f"tail{i}", s, None, "tail", tint=ramp(u, [(0, WHITE), (1, WHITE2)]), fuse=False, surface="skin")
    for s, t in ((1, "R"), (-1, "L")):
        for i, x in enumerate((0.028, 0.058)):
            q, u = pad((0.043 * s, 0.028, 0.092), (x * s, 0.006, 0.022), 0.0185, 0.0165, (0, -1, 0.2), most=0.6, sub=18, seg=14); b.add(f"toe{t}{i}", q, None, "leg" + t, tint=ramp(u, [(0, WHITE3), (0.5, WHITE), (1, WHITE2)]), fuse=False, surface="skin")
    def weigh(P, W, bi):
        q = b.back(P); a = np.abs(q[:, 0]); f = 0.75 * smoothstep(0.12, 0.23, a); h = smoothstep(-0.07, -0.14, q[:, 1]) * (1 - f); t = 0.4 * smoothstep(0.12, 0.2, q[:, 1]) * (1 - f); W[:] = 0
        W[:, bi["wingR"]], W[:, bi["wingL"]], W[:, bi["head"]], W[:, bi["tail"]], W[:, bi["body"]] = f * (q[:, 0] > 0), f * (q[:, 0] <= 0), h, t, 1 - f - h - t
        return W
    k.weigh = weigh; build_worn(b, ("curl", "mouth", "maw", "tongue"), voxel=0.0052, smooth=6, band=0.004)
    eyes_of(b, tree, (0.066, -0.205, 0.282), (0.66, -0.74, 0.12), (0.0165, 0.0285), so.oval(1, 1), [(None, INK, None), (so.oval(0.42, 0.33, (-0.12, 0.45)), "#FFFFFF", None)], INK, brow=(0.3, 0.6), line=0.28, fine=0.011, rim=1.0, base=0.001)
    k.export(out)


if __name__ == "__main__":
    togekiss(*args())
