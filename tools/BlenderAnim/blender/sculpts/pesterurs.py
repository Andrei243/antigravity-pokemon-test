# Pesterurs (Carpathia No. 10164) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/pesterurs.py -- <the export's Pesterurs.glb> <out.glb>
# Speleurs grown (speleurs.py, whose head, ears, paws, mantle of stone and coat it is made of). From its picture
# (docs/art/reference/gemini/carpathia/10164-Pesterurs.jpg) and its brief (CP-dex-3b, 164): the huge cave bear, sat down
# for good. It rests on great haunches, its hind feet out before it with the pads of their soles to the front, and leans
# on two forelegs like posts with enormous paws; a steep furrowed forehead over small kind half-shut eyes, a long calm
# mouth. Down its bowed back runs a mantle of flowstone in long drips, and out of it stand stalagmites, the tallest
# behind the shoulders. Coarse grey-brown fur ends in points at the cheeks, the breast, the arms and the haunches.
# Seated, as the brief has it: the hind legs run forward from their joints at the hips, so the clips that swing them kick
# the feet a little.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

sp = sibling("speleurs")
lu, mu, f_ = sp.lu, sp.mu, sp.f_
loft, mix, limb, lick, Fur, Frame = sp.loft, sp.mix, sp.limb, sp.lick, sp.Fur, sp.Frame

FUR, SHADE, DEEP, PALE, PALE2 = "#7B7267", "#655D53", "#544C43", "#A1988C", "#8A8075"
NOSE, INK, LINE, EARIN = "#4B433B", "#211C19", "#463E37", "#5A5149"
CLAW, PAD, TOE = "#B3AC9B", "#968B7F", "#B4AA9C"

# Skeleton: body (0, 0, 0.48), head (0, -0.384, 0.64), ears (+-0.144, -0.48, 0.896), legs (+-0.208, -0.288, 0.352),
# hinds (+-0.208, 0.272, 0.352), tail (0, 0.48, 0.544). Drawn at Speleurs' size and made SIZE times as large at the end: in
# the measures below the joints stand at head (0, -0.265, 0.441), ears (+-0.099, -0.331, 0.618), legs (+-0.143, -0.199,
# 0.243), hinds (+-0.143, 0.188, 0.243), tail (0, 0.331, 0.375).
VOXEL, SMOOTH, SIZE = 0.0115, 3, 1.45
SPINE = [(-0.25, 0.5), (-0.14, 0.475), (-0.02, 0.4), (0.09, 0.31), (0.17, 0.22), (0.215, 0.14)]           # the trunk's middle (y, z)


def add_body(k):
    k.add("trunk", loft([((0, y, z), w, lo, hi) for (y, z), w, lo, hi in zip(SPINE + [(0.232, 0.1)], (0.15, 0.215, 0.24, 0.25, 0.235, 0.17, 0.08), (0.15, 0.225, 0.26, 0.25, 0.17, 0.09, 0.04), (0.16, 0.235, 0.255, 0.25, 0.235, 0.19, 0.09))],
                        (0, 0.5, 1), sq=2.12, seg=30), FUR, "body")
    k.add("belly", ell((0, 0.05, 0.2), (0.2, 0.2, 0.19)), FUR, "body")
    k.add("neck", loft([((0, -0.13, 0.53), 0.18, 0.17, 0.17), ((0, -0.22, 0.55), 0.165, 0.155, 0.155), ((-0.005, -0.29, 0.56), 0.14, 0.13, 0.13)], (0, 0, 1)), FUR, "head")
    for s, side, dy in ((1, "R", 0.02), (-1, "L", -0.025)):
        limb(k, f"fore{side}", s, [((0.1, -0.15, 0.5), 0.1, 0.125, 0.12), ((0.158, -0.175, 0.38), 0.118, 0.125, 0.125), ((0.178, -0.185 + dy * 0.4, 0.27), 0.104, 0.106, 0.11),
                                   ((0.184, -0.21 + dy * 0.8, 0.165), 0.098, 0.1, 0.096), ((0.182, -0.24 + dy, 0.07), 0.092, 0.092, 0.086)], FUR, f"leg{side}")
        sp.bear_foot(k, f"f{side}", (0.184 * s, -0.275 + dy, 0), 0.202, 0.225, 0.09, FUR, LINE, f"leg{side}", yaw=7 * s, claws=CLAW, claw=(0.27, 0.088))
    for s, side in ((1, "R"), (-1, "L")):
        k.add(f"haunch{side}", ell((0.185 * s, 0.13, 0.2), (0.13, 0.185, 0.185), rot=(0, 0, -14 * s)), FUR, f"hind{side}")
        k.add(f"thigh{side}", tube([(0.2 * s, 0.1, 0.19), (0.268 * s, 0.0, 0.165), (0.322 * s, -0.07, 0.12), (0.346 * s, -0.112, 0.092)], [0.125, 0.116, 0.088, 0.072]), FUR, f"hind{side}")
        add_sole(k, s, side)
    k.add("tail", ell((0, 0.345, 0.2), (0.045, 0.05, 0.05)), FUR, "tail")


def add_sole(k, s, side):
    """A hind foot stood on its heel, its sole to the front and a little out: a long pad, five toes with pads and claws."""
    F = Frame(k, (0.368 * s, -0.172 + 0.012 * s, 0.121), 0.089, yaw=20 * s, pitch=14, roll=12 * s, bone=f"hind{side}")
    F.add(f"foot{side}", ell((0, 0.12, -0.1), (0.98, 0.6, 1.24)), FUR)
    F.add(f"solepad{side}", outward(ell((0.02 * s, -0.42, -0.42), (0.74, 0.2, 0.66), sub=2, deform=lambda V: V * np.stack([1 + 0.18 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), PAD, fuse=False, surface="skin")
    for i, x in enumerate((-0.74, -0.38, 0.0, 0.38, 0.74)):
        z = 0.96 - 0.62 * x * x + 0.1 * x * s
        F.add(f"toe{side}{i}", ell((x, -0.06, z), (0.23, 0.36, 0.3), sub=3), FUR)
        F.add(f"toepad{side}{i}", outward(ell((x, -0.36, z - 0.04), (0.17, 0.12, 0.2), sub=2)), TOE, fuse=False, surface="skin")
        d = unit(x * 0.35, -0.25, 1); b = np.array((x, -0.14, z + 0.2))
        F.add(f"clawh{side}{i}", lick([b - d * 0.1, b + d * 0.14, b + d * 0.3 + (0, -0.08, 0), b + d * 0.42 + (0, -0.22, 0)], [0.12, 0.125, 0.085, 0.006], (1, 0, 0), 0.8), CLAW, fuse=False, surface="shell")


def head_frame(k):
    return Frame(k, (-0.014, -0.315, 0.565), 0.165, yaw=-24, pitch=-7, roll=-3)


def add_head(k, F):
    sp.bear_head(k, F, FUR, PALE, NOSE, cheek=1.06, dome=1.12, muzzle=0.92, nose_r=0.27, nose_at=(-1.55, -0.15))
    # the forehead furrowed, brows level and heavy, bags under the eyes
    F.add("brow", tube([(0.16, -0.92, 0.33), (0.4, -0.94, 0.37), (0.66, -0.8, 0.25), (0.85, -0.56, 0.04)], [0.09, 0.13, 0.12, 0.07]), FUR, both=True)
    F.add("bag", tube([(0.3, -0.88, -0.14), (0.52, -0.84, -0.21), (0.74, -0.68, -0.1)], [0.05, 0.075, 0.05]), FUR, both=True)
    F.add("lip", tube([(-0.26, -1.18, -0.66), (0, -1.32, -0.7), (0.26, -1.18, -0.66)], [0.11, 0.13, 0.11]), PALE2)
    sp.bear_ear(k, F, (0.76, 0.06, 0.82), 0.27, FUR, EARIN, hair=FUR)


def skin(F):
    def colour(P, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; q = F.back(P); a = np.abs(q[:, 0])
        hd = inside(np.linalg.norm(q * (0.88, 0.6, 0.95), axis=1) - 1.25, 0.05) * (q[:, 1] < 0.35)
        C = mix(C, SHADE, 0.75 * smoothstep(0.34, 0.24, z) * smoothstep(0.13, 0.09, x) * (y < 0.05) * (1 - hd))
        C = mix(C, SHADE, 0.75 * smoothstep(-0.62, -0.86, q[:, 2]) * hd)
        w = np.interp(q[:, 2], [-1.0, -0.72, -0.4, -0.05, 0.16], [0.4, 0.5, 0.47, 0.3, 0.05])
        pal = smoothstep(0.05, -0.03, a - w) * smoothstep(-0.5, -0.62, q[:, 1]) * (q[:, 2] > -1.02) * smoothstep(0.18, 0.13, q[:, 2])
        C = mix(C, FUR, hd * (1 - pal) * smoothstep(-0.95, -0.8, q[:, 2])); C = mix(C, PALE, pal * hd)
        C = mix(C, PALE2, pal * hd * smoothstep(-0.55, -0.64, q[:, 2]))
        s = np.hypot((a - 0.5) / 0.34, (q[:, 2] - 0.04 + 0.1 * (a - 0.5)) / 0.2)
        return mix(C, SHADE, 0.85 * smoothstep(1.08, 0.85, s) * (q[:, 1] < -0.4) * (1 - pal) * hd)
    return colour


def add_fur(k, F):
    fur = Fur(k, VOXEL, SMOOTH, 9); g = F.g
    at = lambda L, m: [F.at(np.array(p) * m) for p in L]
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        fur.tier(f"ruffb{side}", at([(0.95, 0.42, 0.45), (1.12, 0.42, 0.0), (1.1, 0.36, -0.42), (0.82, 0.22, -0.82), (0.35, 0.05, -1.0)], m), F.way(np.array((0.3, 1, -0.75)) * m), 11, 0.5 * g, 0.16 * g, SHADE, "head", flick=0.18, thick=0.005, wild=0.35)
        fur.tier(f"ruff{side}", at([(0.98, 0.12, 0.35), (1.12, 0.08, -0.05), (1.08, 0.02, -0.45), (0.78, -0.12, -0.84), (0.3, -0.25, -1.0)], m), F.way(np.array((0.32, 1, -0.8)) * m), 11, 0.46 * g, 0.12 * g, FUR, "head", flick=0.16, lift=0.001, thick=0.004, wild=0.35, ridge=0.1); sp.bury(fur, 11)
        fur.tier(f"jaw{side}", at([(0.88, -0.12, -0.72), (0.66, -0.3, -0.88), (0.36, -0.45, -0.96), (0.02, -0.5, -0.99)], m), F.way(np.array((0.3, 0.6, -0.9)) * m), 7, 0.4 * g, 0.08 * g, SHADE, "head", flick=0.14, lift=0.001, thick=0.004, wild=0.35, ridge=0.1)
        sp.leg_fur(fur, s, side, [((0.16, -0.17, 0.4), -10, 120), ((0.18, -0.18, 0.28), -30, 100), ((0.185, -0.2, 0.18), -45, 95)], [], 0.075, 0.03, FUR)
        # points of fur on the back of the haunches
        fur.row(f"haunch{side}", [(0.33 * s, 0.03, 0.25), (0.31 * s, 0.13, 0.27), (0.25 * s, 0.24, 0.23), (0.17 * s, 0.31, 0.19)], 6, (0.3 * s, 0.7, -0.9), 0.08, 0.026, (FUR,), f"hind{side}", flick=0.18, lift=0.03, free=0.5, sink=0.75, f=0.34)
    front = lambda z, w: [fur.tree.ray_cast(Vector((x, -0.75, z + 1.0 * x * x)), Vector((0, 1, 0)))[0] or (x, -0.3, z) for x in np.linspace(-w, w, 7)]
    fan = [(-0.3, 0.1, -1), (0, 0.0, -1), (0.3, 0.1, -1)]
    for j, (z, w, n, L, c) in enumerate(((0.27, 0.08, 5, 0.085, SHADE), (0.33, 0.11, 7, 0.09, FUR), (0.385, 0.13, 8, 0.085, SHADE), (0.43, 0.13, 8, 0.08, FUR))):
        fur.tier(f"breast{j}", front(z, w), fan, n, L, 0.035, c, "body", flick=0.14, thick=0.005, wild=0.3)
    ring = lambda y, z, a0, r: [np.array([math.sin(t) * r, y, z + math.cos(t) * r]) for t in np.radians(np.linspace(-a0, a0, 13))]
    for j, (y, z, a0, n, L, lift, c) in enumerate(((-0.165, 0.55, 104, 15, 0.055, 0.028, SHADE), (-0.19, 0.555, 108, 15, 0.085, 0.032, FUR))):
        fur.tier(f"scruff{j}", ring(y, z, a0, 0.2), [(-0.1, 0.75, -0.75), (0, 1, -0.1), (0.1, 0.75, -0.75)], n, L, 0.035, c, "head", lift=lift, flick=0.1, thick=0.005, wild=0.4, ridge=0.2, sway=0.25)
    fur.row("tuft", [(-0.03, 0.36, 0.22), (0.03, 0.36, 0.22)], 3, (0.08, 0.6, -0.8), 0.09, 0.028, (FUR,), "tail", flick=0.14, free=0.5, sink=0.8)
    return fur


def spire(k, name, at, way, L, r, seed, n=11, rows=8):
    """A stalagmite: a cone that spreads where it stands, a little crooked, blunt at its point, with ribs where the water
    ran down it; cream above, beige toward its foot and dark between the ribs."""
    rs = np.random.RandomState(seed); d = unit(*way); a = unit(*np.cross(d, (0.2, 1.0, 0))); b = np.cross(d, a); bend = (a * rs.uniform(-1, 1) + b * rs.uniform(-1, 1)) * 0.07 * L
    rib = rs.uniform(-1, 1, n); ph = rs.uniform(0, 6); V, C = [], []
    for i in range(rows):
        t = i / (rows - 1); g = (1 - t) ** 0.8 * 0.86 + 0.14 + 0.55 * max(0, 1 - t * 4.5) ** 2 + 0.05 * math.sin(t * 17 + ph)
        for j in range(n):
            th = 2 * math.pi * j / n + 0.25 * t; q = 1 + 0.26 * rib[j] * (1 - 0.5 * t) + 0.07 * math.sin(t * 23 + 2 * ph + j)
            V.append(np.array(at, float) - d * 0.018 + d * (L + 0.018) * t + bend * math.sin(t * 2.6) + (a * math.cos(th) + b * math.sin(th)) * r * g * q)
            c = mix(srgb(sp.STONE)[None], sp.BEIGE, np.array([0.9 * smoothstep(0.75, 0.3, t + 0.3 * rib[(j + 3) % n])]))
            C.append(mix(c, sp.UMBER, np.array([0.55 * smoothstep(-0.35, -0.8, rib[j])]))[0])
    V.append(V[-1] * 0 + np.mean(V[-n:], axis=0) + d * r * 0.1); C.append(srgb(sp.STONE2)); m = len(V) - 1
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(rows - 1) for j in range(n)] + [[(rows - 1) * n + j, (rows - 1) * n + (j + 1) % n, m] for j in range(n)] + [list(range(n))[::-1]]
    mu.tint(k, name, outward((np.array(V), F)), np.array(C), "body", surface="shell")


def add_stone(k, fur):
    P = spline([(0, y, z) for y, z in SPINE], n=101); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    def axis(t):
        o = np.array([np.interp(t, s, P[:, i]) for i in range(3)]); d = unit(*[np.interp(t, s, T[:, i]) for i in range(3)]) if t > 0 else unit(*T[0])
        return o + d * min(t, 0), unit(0, -d[2], d[1])
    ys = (0.05, 0.15, 0.28, 0.4, 0.5)
    M = sp.Mantle(fur.tree, 0.075, 0.465, axis, ((ys, (80, 76, 66, 58, 46)), (ys, (78, 74, 66, 58, 46))),
                  [(1, 0.1, 40, 0.055), (1, 0.195, 58, 0.065), (1, 0.27, 28, 0.03), (1, 0.335, 50, 0.055), (1, 0.43, 48, 0.05),
                   (-1, 0.11, 46, 0.055), (-1, 0.21, 56, 0.065), (-1, 0.3, 30, 0.035), (-1, 0.36, 52, 0.055), (-1, 0.44, 40, 0.045)],
                  0.028, [(0.16, 6, 0.2, 0.05), (0.22, 24, 0.17, 0.045), (0.24, -26, 0.17, 0.04), (0.35, 6, 0.16, 0.035)], 11, girth=0.26, rim=0.034, n=138, m=54, back=lambda a: 0.028 * np.sin(a / 6.5 + 1) + 0.016 * np.sin(a / 3.4), blocks=(52, 0.022, 0.35), high=60,
                  front=lambda a: -0.05 * smoothstep(50, 95, np.abs(a)))
    M.put(k, "mantle", seed=6)
    for i, (y, a, L, r, lean) in enumerate(((0.235, 14, 0.19, 0.056, (0.0, 0.06, 1)), (0.12, 16, 0.105, 0.044, (0.05, -0.05, 1)), (0.12, -34, 0.085, 0.036, (-0.25, -0.05, 1)), (0.21, -26, 0.12, 0.042, (-0.15, 0.1, 1)),
                                            (0.35, 26, 0.15, 0.046, (0.12, 0.2, 1)), (0.33, -14, 0.115, 0.042, (-0.1, 0.25, 1)), (0.265, 46, 0.075, 0.032, (0.3, 0.1, 1)), (0.43, 4, 0.105, 0.038, (0.0, 0.4, 1)), (0.42, 34, 0.08, 0.031, (0.25, 0.4, 1)), (0.4, -34, 0.085, 0.034, (-0.3, 0.4, 1)))):
        p, n = M.at(y, a); spire(k, f"spire{i}", p - n * 0.014, lean, L, r, 60 + i)
    for i, (c, look, size) in enumerate((((0.24, -0.13, 0.37), (1, -0.1, 0.2), 0.03), ((0.24, 0.06, 0.4), (1, 0, 0.2), 0.026), ((0.24, 0.17, 0.32), (1, 0, 0.2), 0.024), ((-0.24, 0.0, 0.4), (-1, 0, 0.2), 0.026), ((-0.24, 0.13, 0.33), (-1, 0, 0.2), 0.024))):
        sp.fleck(k, f"fleck{i}", fur.tree, c, look, size, sp.STONE if i % 2 == 0 else sp.BEIGE, 80 + i)


def add_face(k, F, fur):
    crease = lambda name, pts, r, c, m=(1, 1, 1): sp.crease_line(fur, name, [F.at(np.array(p) * m) for p in pts], r, c, way=F.way((0.35 * m[0] if name[-1] in "RL" else 0, -1, 0)))
    crease("philtrum", ((0, -1.6, -0.3), (0, -1.6, -0.56)), [0.0035, 0.0035], INK)
    for s, side in ((1, "R"), (-1, "L")):
        m = (s, 1, 1)
        sp.crease_line(fur, f"mouth{side}", [F.at(np.array(p) * m) for p in ((0.0, -1.5, -0.57), (0.13, -1.48, -0.6), (0.25, -1.28, -0.67), (0.32, -1.14, -0.76))], [0.005, 0.0055, 0.0045, 0.002], INK)
        crease(f"under{side}", ((0.28, -1.1, -0.12), (0.42, -1.05, -0.21), (0.6, -0.95, -0.2), (0.76, -0.8, -0.07)), [0.001, 0.0034, 0.0034, 0.001], DEEP, m)
        crease(f"over{side}", ((0.2, -1.1, 0.17), (0.38, -1.05, 0.27), (0.62, -0.95, 0.2), (0.84, -0.8, -0.02)), [0.001, 0.0035, 0.0035, 0.001], DEEP, m)
        crease(f"furrow{side}", ((0.07, -1.1, 0.2), (0.08, -1.1, 0.36), (0.15, -1.05, 0.52)), [0.001, 0.0035, 0.001], DEEP, m)


EYE = f_.smooth([(-1.0, 0.0), (-0.8, 0.3), (-0.25, 0.46), (0.35, 0.38), (1.0, -0.08, 1), (0.72, -0.46), (0.2, -0.78), (-0.35, -0.74), (-0.82, -0.3)])


def pesterurs(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    add_head(k, F)
    fur = add_fur(k, F)
    add_stone(k, fur)
    add_face(k, F, fur)
    lu.build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.045)
    lu.eyes(k, F, (0.47, -0.92, 0.0), (0.45, -0.88, 0.05), (0.185, 0.181), EYE, sp.stone_eye(lid=0.42, slope=-0.12), SHADE, INK, rim=INK, up=(-0.05, 0, 1), line=0.16, rimwide=1.14)
    sp.at_size(k, SIZE)
    k.export(out)


if __name__ == "__main__":
    pesterurs(*args())
