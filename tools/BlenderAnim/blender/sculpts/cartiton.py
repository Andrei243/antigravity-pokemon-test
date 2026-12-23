# Cartiton (Carpathia No. 10046) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/cartiton.py -- <the export's Cartiton.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10046-Cartiton.jpg) and its brief (CP-dex-1b-plateau-more.md, 46): the
# plough mole, a hill that walks: shoulders higher than its head, all of them and the crown under a bank of earth with
# split grey stones standing out of it; the head pushed out low in front, a small hard eye under its brow, the long pink
# snout with a miner's lamp for a tip; a grey breast and belly; arms as thick as its thighs that end in pink hands, and
# from each hand an iron ploughshare as long as the forearm, the claws lying over it like the ribs of a shell, and one
# claw before them; short legs, broad pink feet, a pink tail.
#
# Hands' claws, feet and earth are Cartitel's (sibling("cartitel")).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

ct = sibling("cartitel")
nv, mi, ly, lu, ie, mu, Pic = ct.nv, ct.mi, ct.ly, ct.lu, ct.ie, ct.mu, ct.Pic
Fur, Frame, loft, lick, mix, tint, build, tuft = nv.Fur, nv.Frame, nv.loft, nv.lick, nv.mix, nv.tint, nv.build, nv.tuft

COAT, SHADE, SHEEN = "#2E3138", "#1C1B21", "#454A55"
GREY, GREYD, GREYL = "#A89E9D", "#80777A", "#BDB4B2"
PINK, PINKD, PINKL, LINE = "#E29C9A", "#B47376", "#F2BCB6", "#5F3338"
IRON, IROND, IRONL, RIB, RIBL = "#463C36", "#292321", "#75695F", "#2B2422", "#6A5D54"
EARTH = dict(moss="#644E3F", mossl="#846951", mossd="#382920")
STONE = dict(stone="#6F6762", stoned="#453E3C", stonel="#958D86")
LAMP, LAMPL, LAMPG, INK = "#FFA63E", "#FFD58A", "#FF9A30", "#121015"

# Skeleton: body (0, 0, 0.42), tail (0, 0.16, 0.22), arms (+-0.19, -0.06, 0.52), head (0, -0.1, 0.6), legs (+-0.11, 0, 0.2).
VOXEL, SMOOTH, ARM = 0.0074, 3, 0.5
PX = Pic(0.00103, 580, 893, yaw=0)
TOWARD = Pic.A * -0.9848 + np.array([0, 0, 0.1736])                                          # to the game's front camera


WRIST = {}


def add_body(k):
    V, F = loft([((0, 0.022, 0.1), 0.17, 0.155, 0.15), ((0, 0.02, 0.15), 0.21, 0.195, 0.182), ((0, 0.012, 0.22), 0.232, 0.212, 0.2), ((0, 0.006, 0.31), 0.236, 0.21, 0.205), ((0, 0.0, 0.4), 0.226, 0.192, 0.206), ((0, 0.0, 0.48), 0.216, 0.182, 0.206),
                 ((0, 0.0, 0.55), 0.194, 0.17, 0.192), ((0, 0.0, 0.61), 0.156, 0.15, 0.156), ((0, 0.0, 0.65), 0.1, 0.1, 0.1)], (0, 1, 0), sq=2.15, seg=36)
    V[:, 2] = np.maximum(V[:, 2], 0.082); k.add("trunk", (V, F), COAT, "body")
    k.add("nape", tube([(0, -0.05, 0.56), (-0.006, -0.16, 0.57), (-0.012, -0.24, 0.575)], [0.135, 0.128, 0.108], seg=26), COAT, "head")
    k.add("throat", ell((-0.004, -0.17, 0.5), (0.13, 0.12, 0.1)), COAT, "body")
    k.add("pec", ell((0.082, -0.152, 0.41), (0.1, 0.05, 0.062), rot=(-8, 0, 14)), COAT, "body", mirror=True)
    for s, side, S, h in ((1, "R", [(690, 432, 0.165), (766, 500, 0.245), (764, 572, 0.272), (704, 606, 0.27)], (652, 634, 0.262)), (-1, "L", [(400, 432, -0.16), (300, 500, -0.244), (262, 556, -0.268), (250, 590, -0.276)], (232, 622, -0.282))):
        Q = [PX.mid_(*p) for p in S]; k.add(f"arm{side}", tube(Q, [0.106, 0.101, 0.086, 0.07], seg=28), COAT, f"arm{side}")
        c = PX.mid_(*h); ax = unit(*(c - Q[-2])); hand(k, side, s, c, ax); WRIST[side] = (Q[-1] - ax * 0.05, ax)
    for s, side, heel, toe in ((1, "R", (0.128, 0.05), (0.158, -0.135)), (-1, "L", (-0.126, 0.0), (-0.166, -0.18))):
        y = heel[1] - 0.045; k.add(f"leg{side}", loft([((0.1 * s, y + 0.03, 0.21), 0.108, 0.14, 0.13), ((0.118 * s, y + 0.01, 0.15), 0.116, 0.136, 0.13), ((0.128 * s, y, 0.1), 0.108, 0.12, 0.116), ((0.132 * s, y, 0.075), 0.078, 0.086, 0.08)], (0, 1, 0), seg=28), COAT, f"leg{side}")
        ct.foot3(k, side, heel, toe, 0.135, 0.07, f"leg{side}", PINK, LINE, nails=(PINKL, PINKD))
    k.add("tail", tube([(0.085, 0.165, 0.185), (0.125, 0.212, 0.176), (0.162, 0.246, 0.2), (0.186, 0.264, 0.25)], [0.038, 0.034, 0.026, 0.012], seg=18), PINK, "tail")
    # points of the coat on the outline: elbows, flanks, hips
    for i, (px, py, a, d, L, w) in enumerate(((844, 540, -0.08, (0.3, -1), 0.06, 0.024), (818, 600, -0.08, (0.0, -1), 0.06, 0.024), (816, 660, 0.06, (0.2, -1), 0.05, 0.022), (812, 730, 0.06, (0.1, -1), 0.05, 0.022), (838, 480, -0.06, (0.4, -1), 0.05, 0.024))):
        p = PX.flat(px, py, a) - Pic.R * 0.012 * np.sign(px - 580); b = "armR" if px > 700 and py < 640 else "armL" if px < 300 else "body"
        tuft(k, f"point{i}", p, Pic.R * d[0] + (0, 0, d[1]), L, w, COAT, b, n=Pic.R * np.sign(px - 580), f=0.8, flick=0.15)


def share_of(side):
    return lambda V, side=side: {f"arm{side}": np.full(len(V), ARM), "body": np.full(len(V), 1 - ARM)}


def hand(k, side, s, c, f):
    """A pink hand with its ploughshare: the plate is a hollow spade with a worn edge, four claws lie over its upper half as ribs
    and a fifth stands before it on the inner side."""
    r, bone, sh = 0.074, f"arm{side}", share_of(side); d = unit(-0.1 * s - 0.16, -0.3, -1); n = np.array([0.42 * s, -0.86, 0.12]); n = unit(*(n - d * (n @ d))); w = np.cross(d, n) * s; w = w if w[0] * s < 0 else -w            # w: toward its own thumb
    k.add(f"palm{side}", ell(c, (1, 1, 1), deform=lambda V: V @ np.stack([w * r * 1.12, n * r * 0.72, unit(*(f + d)) * r * 1.02])), PINK, bone)
    R = c + d * r * 0.62 + n * r * 0.05; L, W = 0.225, 0.118
    prof = lambda u: W * np.interp(u, [0, 0.12, 0.3, 0.5, 0.7, 0.86, 0.95, 1.0], [0.78, 0.95, 1.0, 0.93, 0.7, 0.42, 0.2, 0.03])
    def at(u, v):
        x = 2 * v - 1; q = R + d * (u * L)[..., None] + w * ((x * prof(u)) + 0.02 * u)[..., None]
        return q + n * (-0.052 * (x * prof(u) / W) ** 2 + 0.03 * np.sin(np.pi * np.clip(u, 0, 1) * 0.9) - 0.03 * u)[..., None]
    nu, nvv = 30, 25; V, F = sheet(at, nu, nvv, 0.017); uu, vv = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nvv), indexing="ij"); u, x = np.tile(uu.ravel(), 2), np.tile(2 * vv.ravel() - 1, 2)
    C = np.tile(srgb(IRON), (len(V), 1)); C = mix(C, IROND, smoothstep(0.45, 0.0, u) * 0.8); C = mix(C, IRONL, np.maximum(smoothstep(0.8, 0.95, np.abs(x)) * smoothstep(0.12, 0.3, u), smoothstep(0.86, 0.95, u)) * 0.85)
    for a, b, g in ((0.62, -0.2, 0.5), (0.74, 0.25, -0.4), (0.56, 0.62, 0.3)):
        C = mix(C, IRONL, smoothstep(0.05, 0.02, np.abs(u - a - g * (x - b) * 0.35)) * (np.abs(x - b) < 0.2) * 0.8)
    tint(k, f"share{side}", outward((V, F)), C, bone, surface="metal", share=sh)
    for i, (x, l, g) in enumerate(((0.64, 0.74, 0.92), (0.21, 0.93, 1.08), (-0.22, 0.86, 1.04), (-0.64, 0.66, 0.9))):
        k.add(f"digit{side}{i}", tube([c + w * r * x * 0.95 - d * r * 0.1 + n * r * 0.34, c + w * r * x * 1.15 + d * r * 0.42 + n * r * 0.36, c + w * r * x * 1.25 + d * r * 0.72 + n * r * 0.2], [r * 0.3, r * 0.33, r * 0.29], seg=14), PINK, bone)
        a = c + w * r * x * 1.25 + d * r * 0.68 + n * r * 0.24; b = np.array(at(np.array(l), np.array(0.5 + 0.36 * x))) + n * 0.014; b = b + n * 0.27 * np.linalg.norm(b - a); way = unit(*(b - a))
        shape, U = ct.talon(a, way, -n, np.linalg.norm(b - a), 0.034 * g, 0.03 * g, side=w); t = np.interp(U[:, 1], [-1, 0.6, 1], [0, 0.12, 1])
        C = mix(mix(np.tile(srgb(RIB), (len(U), 1)), RIBL, t * smoothstep(0.1, 0.5, U[:, 0])), INK, smoothstep(0.2, 0.12, U[:, 0]) * 0.7); tint(k, f"rib{side}{i}", shape, C, bone, surface="metal", share=sh)
    # the claw that stands before the rest
    q = c + w * r * 1.0 + n * r * 0.34 + d * r * 0.05; k.add(f"thumb{side}", tube([c + w * r * 0.5 + n * r * 0.2, q], [r * 0.36, r * 0.32], seg=14), PINK, bone)
    shape, U = ct.talon(q + unit(*(w * 0.5 + d)) * r * 0.12, unit(*(w * 0.35 + d * 0.9 + n * 0.35)), unit(*(d - w * 0.7 - n * 0.3)), 0.098, 0.022, 0.024)
    tint(k, f"spur{side}", shape, mix(np.tile(srgb(RIB), (len(U), 1)), RIBL, np.clip(U[:, 1], 0, 1) * smoothstep(0.1, 0.5, U[:, 0])), bone, surface="metal", share=sh)


def head_frame(k):
    return Frame(k, (-0.02, -0.262, 0.565), 0.108, yaw=-25, pitch=-7)


SNOUT = [((0, -0.7, -0.04), 0.52), ((0, -1.0, -0.06), 0.45), ((0, -1.4, -0.1), 0.36), ((0, -1.76, -0.14), 0.29), ((0, -1.96, -0.16), 0.265)]


def add_head(k, F):
    F.add("skull", ell((0, 0.06, 0.06), (1.0, 1.02, 0.84)), COAT)
    F.add("cheek", ell((0.4, -0.3, -0.24), (0.58, 0.62, 0.52)), COAT, both=True)
    F.add("jaw", ell((0, -0.42, -0.42), (0.56, 0.6, 0.42)), COAT)
    F.add("snout", tube([p for p, _ in SNOUT], [r for _, r in SNOUT], seg=24), PINK)
    for i, a in enumerate(np.linspace(0, 360, 11, endpoint=False)):
        r = math.radians(a); e = np.array([math.sin(r), 0, math.cos(r)]); tuft(k, f"ruff{i}", F.at(np.array([0, -0.76, -0.05]) + e * 0.46), F.way(e * 0.1 + (0, -1, 0)), (0.32 + 0.1 * (i % 2)) * F.g, 0.18 * F.g, COAT, "head", F.way(e), f=0.5, flick=0.08)
    for i, (p, d) in enumerate((((0.86, -0.02, -0.42), (0.4, 0.45, -0.9)), ((0.6, -0.2, -0.68), (0.25, 0.3, -1)), ((-0.8, 0.0, -0.4), (-0.4, 0.45, -0.9)))):
        tuft(k, f"jowl{i}", F.at(p), F.way(d), 0.36 * F.g, 0.26 * F.g, COAT, "head", F.way((p[0], -0.1, 0.0)), f=0.5, flick=0.12)
    for s in (1, -1):                                                                        # the brow, down to the snout
        F.add(f"brow{s}", tube([(0.2 * s, -0.94, 0.18), (0.42 * s, -0.9, 0.34), (0.7 * s, -0.68, 0.46), (0.9 * s, -0.36, 0.42)], [0.1, 0.15, 0.16, 0.08], seg=14), COAT)


def add_lamp(k, F):
    """The lamp: the end of the snout itself, alight, its nostrils dark in it."""
    c = np.array((0, -2.05, -0.168)); V, Fc = ell(c, (0.3, 0.215, 0.285), sub=3)
    F.add("lamp", outward((V, Fc)), LAMP, fuse=False, glow=LAMPG, surface="skin")
    F.add("lampheart", outward(ell(c + (0.02, -0.13, 0.1), (0.17, 0.11, 0.09), sub=2)), LAMPL, fuse=False, glow=LAMPL, surface="skin")
    for s in (1, -1):
        F.add(f"nostril{s}", outward(ell(c + (0.13 * s, -0.17, -0.03), (0.055, 0.055, 0.095), rot=(0, 12 * s, 0), sub=2)), "#8A4A20", fuse=False)


# ---- the bank of earth -----------------------------------------------------------------------------------------------------------
def bank_share(V):
    w = smoothstep(-0.13, -0.24, V[:, 1]) * 0.75
    return {"head": w, "body": 1 - w}


def add_earth(k, F, tree):
    """Clods laid close over the crown and the shoulders, the lowest strewn wider apart; split stones stand in them where the
    picture has them, and four more for the camera behind."""
    rs = np.random.RandomState(12); R, core = [], []
    for i, d in enumerate(mi.spread(420, 0.3)):
        o = np.array([0, -0.07, 0.5]); d = unit(d[0], d[1] * 1.25, d[2]); h = tree.ray_cast(Vector(o + d * 0.8), Vector(-d))
        if h[0] is None: continue
        p, n = np.array(h[0]), np.array(h[1]); q = F.back(p[None])[0]
        back = smoothstep(-0.05, 0.12, p[1]); low = 0.575 - 0.045 * back + 0.015 * math.sin(p[0] * 31 + p[1] * 17); front = p[1] < -0.17
        if (front and (q[2] < 0.6 or q[1] < -0.62)) or (not front and p[2] < low): continue
        r = rs.choice((0.024, 0.034, 0.046, 0.06), p=(0.3, 0.34, 0.24, 0.12)) * (0.88 if front else 1.0); R.append((p + n * (0.012 + r * 0.05) + rs.uniform(-1, 1, 3) * 0.009, r)); core.append(ell(p - n * 0.014, (0.034, 0.034, 0.034), sub=2))
    core.append(ell((0, 0.02, 0.64), (0.12, 0.13, 0.055), sub=3)); core.append(ell((0, -0.12, 0.645), (0.12, 0.12, 0.05), sub=3))
    V, Q = ct.earth(k, "bank", R, core, EARTH, "body", 0.0086, seed=4, share=bank_share)
    bank = BVHTree.FromPolygons(V.tolist(), [list(f) for f in Q])
    # (px, py, size, lean, tone, from behind)
    for i, (x, y, r, lean, tone, rear) in enumerate(((604, 212, 0.062, 0.5, STONE, 0), (505, 214, 0.028, 0.1, STONE, 0), (440, 238, 0.032, -0.4, STONE, 0), (396, 244, 0.034, -0.7, STONE, 0), (492, 186, 0.046, 0.0, STONE, 0), (606, 284, 0.04, 0.2, EARTH, 0), (692, 262, 0.036, 0.8, STONE, 0),
                                                       (520, 230, 0.05, 0.3, STONE, 1), (640, 200, 0.045, -0.4, STONE, 1), (420, 262, 0.036, 0.6, STONE, 1), (580, 300, 0.034, 0.0, EARTH, 1))):
        t = -TOWARD if rear else TOWARD; t = np.array([t[0], t[1], 0.1736]); o = Pic.R * (x - 580) * PX.u * (-1 if rear else 1); o[2] = (893 - y) * PX.u; h = bank.ray_cast(Vector(o + t * 2), Vector(-t)) if not rear else bank.ray_cast(Vector(o + unit(*t) * 2), Vector(-unit(*t)))
        if h[0] is None: print("CT: a stone missed", i); continue
        p, n = np.array(h[0]), np.array(h[1]); up = unit(*(n * 0.7 + (0, 0, 0.8) + Pic.R * lean * (-1 if rear else 1)))
        sh = mi.rockbit(p + up * r * 0.18, (r * 1.15, r * 0.9, r * 0.95), mi.stand(up, 35 * i), 40 + i, square=5.0, rough=0.16, taper=0.8, merge=20.0)
        pal = STONE if tone is STONE else dict(stone=EARTH["mossl"], stoned=EARTH["mossd"], stonel="#A9886A"); tint(k, f"stone{i}", sh, mi.stone_tone(sh, pal, up=(0.2, -0.5, 1.0)), "body", surface="shell", share=bank_share)
    return bank


def skin(F):
    S = spline([p for p, _ in SNOUT], n=30)
    def colour(P, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; q = F.back(P); pink = np.linalg.norm(C - srgb(PINK), axis=1) < 0.25; a = np.degrees(np.arctan2(np.abs(x), -(y - 0.01))); black = ~pink * 1.0
        for s, side in ((1, "R"), (-1, "L")):                                                # the forearm bare below its cuff, whose edge is ragged
            o, ax = WRIST[side]; v = P - o; l = v @ ax; g = v - l[:, None] * ax; u = unit(*np.cross(ax, (0, 0, 1.0))); t = np.arctan2(g @ np.cross(ax, u), g @ u) / (2 * math.pi)
            m = black * (np.linalg.norm(g, axis=1) < 0.12) * (x * s > 0.19) * smoothstep(-0.003, 0.003, l - 0.034 - 0.015 * tri(t * 11)); C = mix(C, PINK, m); black = black * (1 - m)
        hd = smoothstep(1.5, 1.25, np.linalg.norm(q, axis=1)); jag = 3.6 * tri(z * 14.5 + (x > 0) * 0.35)
        trunk = np.hypot(x, y) < np.interp(z, [0.08, 0.15, 0.22, 0.31, 0.4, 0.48, 0.55], [0.2, 0.225, 0.248, 0.25, 0.246, 0.24, 0.21])
        edge = np.interp(z, [0.09, 0.13, 0.2, 0.32, 0.4, 0.44, 0.48], [18, 34, 43, 43, 40, 34, 22]) + jag; top = 0.452 + 0.28 * np.minimum(np.abs(x), 0.09) - 0.62 * np.maximum(np.abs(x) - 0.09, 0) + 0.012 * tri(x * 19)
        m = trunk * black * smoothstep(2.4, -2.4, a - edge) * smoothstep(0.005, -0.005, z - top) * (y < 0) * (1 - hd)
        C = mix(C, SHADE, black * np.maximum(smoothstep(0.02, 0.16, y) * 0.75, smoothstep(0.14, 0.09, z))); C = mix(C, SHADE, black * hd * smoothstep(-0.4, -0.75, q[:, 2]))
        g = mix(np.tile(srgb(GREY), (len(P), 1)), GREYD, np.maximum(smoothstep(0.165, 0.12, z), 0.85 * smoothstep(0.014, 0.0, np.abs(z - 0.352 - 0.35 * np.abs(x) ** 1.4)) * (np.abs(x) < 0.13))); C = C * (1 - m[:, None]) + g * m[:, None]
        t = q[:, 2] - np.interp(-q[:, 1], -S[:, 1], S[:, 2]); on = (q[:, 1] < -0.6) * pink * (z > 0.45)
        C = mix(C, PINKD, on * smoothstep(-0.12, -0.36, t) * 0.85); C = mix(C, PINKL, on * smoothstep(0.12, 0.28, t) * smoothstep(0.26, 0.12, np.abs(q[:, 0])) * 0.55); C = mix(C, "#F3A866", on * smoothstep(-1.5, -1.95, q[:, 1]) * 0.85)
        return mix(C, SHEEN, black * hd * smoothstep(0.1, 0.03, np.abs(q[:, 2] - 0.52 + 0.3 * np.abs(q[:, 0]))) * (np.abs(q[:, 0]) > 0.35) * (q[:, 1] < -0.4) * 0.8)
    return colour


EYE = [(-1.05, -0.5), (-0.7, -0.05), (-0.1, 0.34), (0.55, 0.66), (1.0, 0.72), (0.98, 0.1), (0.62, -0.5), (0.0, -0.78), (-0.6, -0.76)]


def glare(u, v):
    c = np.tile(srgb("#DAD7DA"), (len(u), 1)); c[np.hypot((u + 0.08) / 0.36, (v + 0.12) / 0.5) < 1] = srgb("#17131A"); c[np.hypot((u + 0.2) / 0.13, (v - 0.04) / 0.15) < 1] = (0.97, 0.97, 0.97)
    c[v > 0.3 + 0.42 * u] = srgb(INK)
    return c


def cartiton(src, out):
    k = Kit(src, coat="fur")
    add_body(k); F = head_frame(k); add_head(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    add_earth(k, F, tree); add_lamp(k, F)
    for s in (1, -1):
        P = [ie.cast(tree, F, x * s, z, d=(0.5 * s, -0.1, -1), y=y) for x, y, z in ((0.06, -1.8, -0.35), (0.1, -1.5, -0.4), (0.18, -1.2, -0.45), (0.3, -0.98, -0.45))]; k.add(f"lip{s}", tube(P, [0.012 * F.g, 0.026 * F.g, 0.028 * F.g, 0.012 * F.g], seg=6, per=4), LINE, "head", fuse=False)
    ct.crumbs(k, tree, "crumb", [(PX.flat(515, 280, -0.3), 0.012), (PX.flat(470, 272, -0.3), 0.009)], "head", EARTH); ct.crumbs(k, tree, "clod", [(PX.flat(648, 322, -0.1), 0.017), (PX.flat(690, 350, -0.1), 0.013), (PX.flat(582, 326, -0.2), 0.011)], "body", EARTH)
    k.weigh = ct.hold
    build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.0055, wband=0.036)
    lu.eyes(k, F, (0.55, -0.82, 0.12), (0.58, -0.82, 0.08), (0.3, 0.255), EYE, glare, COAT, "#8A8D99", rim=INK, rimwide=1.2, line=0.2, lift=0.004)
    k.export(out)


if __name__ == "__main__":
    cartiton(*args())
