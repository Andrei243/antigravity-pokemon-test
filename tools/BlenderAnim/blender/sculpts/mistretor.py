# Mistretor (Carpathia No. 10088) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/mistretor.py -- <the export's Mistretor.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10088-Mistretor.jpg) and its brief (CP-dex-2b-mountains-more.md,
# 88): a huge bristling boar about to charge: a wedge that stands highest at the shoulders and falls away to narrow
# hips, a black crest of bristles from the brow over the shoulders to the middle of the back; a long heavy head held low,
# small fierce eyes under a scowling brow, a dark flat snout, two thick tusks that swing out of the jaw and up; torn
# upright ears, a grizzled ruff at the cheeks and the breast; what is left of the piglet's stripes along the back; thin
# hocked legs caked in dried mud, and a tail that ends in a black hook of hair.
#
# Built on mistretel.py's frame.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, sibling, args

mi = sibling("mistretel"); zi = mi.zi
ie, lu, mu = mi.ie, mi.lu, mi.mu
Side, Fur, Frame, loft, lick, mix, tint, build, flick, cast = mi.Side, mi.Fur, mi.Frame, mi.loft, mi.lick, mi.mix, mi.tint, mi.build, mi.flick, mi.cast

COAT, LIGHT, SHADE, DEEP = "#6C6054", "#8D806F", "#4C443D", "#39322D"
CREST, CREST2, CRESTL = "#2F2B2A", "#201D1D", "#4B4742"
STRIPE, SNOUT, SNOUTL, NOST = "#CDBC98", "#4A3E38", "#66564C", "#161110"
TUSK, TUSKD, MUD, MUDL, HOOF = "#F0E5CB", "#C9B48C", "#85755A", "#9C8B6C", "#8C7B5E"
EARIN, INK, LINE = "#52403A", "#120D0B", "#1F1917"

# Skeleton: body (0, 0, 0.385), head (0, -0.315, 0.455), ears (+-0.105, -0.367, 0.507), tail (0, 0.385, 0.49), forelegs
# (+-0.157, -0.227, 0.28), hind legs (+-0.157, 0.245, 0.28).
VOXEL, SMOOTH, YAW = 0.0081, 3, -20
AXIS = 0.45
ROWS = [(-0.35, 0.45, 0.085, 0.12, 0.13), (-0.3, 0.46, 0.135, 0.185, 0.21), (-0.21, 0.465, 0.17, 0.215, 0.27), (-0.1, 0.46, 0.176, 0.21, 0.275), (0.02, 0.445, 0.163, 0.185, 0.23), (0.13, 0.435, 0.146, 0.158, 0.182),
        (0.22, 0.42, 0.137, 0.148, 0.16), (0.262, 0.41, 0.13, 0.144, 0.156)]
STRIPES = [([(-0.09, 24), (0.03, 21), (0.15, 20), (0.29, 24)], (0.0, 0.016, 0.019, 0.017, 0.012, 0.0)), ([(-0.13, 49), (-0.02, 41), (0.12, 40), (0.31, 48)], (0.0, 0.018, 0.022, 0.021, 0.015, 0.0)),
           ([(-0.12, 68), (0.0, 60), (0.1, 60), (0.2, 63)], (0.0, 0.016, 0.018, 0.015, 0.0)), ([(-0.11, 86), (-0.05, 81), (0.0, 80)], (0.0, 0.012, 0.012, 0.0)), ([(0.05, 82), (0.11, 79), (0.17, 78)], (0.0, 0.011, 0.012, 0.0)), ([(0.22, 66), (0.27, 70), (0.325, 82)], (0.0, 0.014, 0.012, 0.0))]


def add_body(k, T):
    T.trunk(ROWS, COAT, sq=2.15)
    T.add("neck", loft([((0, -0.22, 0.47), 0.15, 0.17, 0.2), ((0, -0.32, 0.45), 0.145, 0.165, 0.17), ((0.0, -0.4, 0.42), 0.135, 0.15, 0.14)], (0, 0, 1)), COAT, "head")
    for s, side, dy in ((1, "R", 0.012), (-1, "L", -0.075)):
        T.limb(f"fore{side}", s, [((0.095, -0.17, 0.42), 0.078, 0.1, 0.1), ((0.115, -0.19, 0.33), 0.076, 0.09, 0.092), ((0.123, -0.195 + dy * 0.4, 0.25), 0.055, 0.06, 0.066), ((0.125, -0.212 + dy * 0.75, 0.18), 0.045, 0.051, 0.043),
                                  ((0.125, -0.2 + dy * 0.95, 0.115), 0.035, 0.036, 0.039), ((0.125, -0.206 + dy, 0.065), 0.041, 0.042, 0.043)], COAT, f"leg{side}")
        mi.trotter(k, T, f"f{side}", 0.125 * s, -0.222 + dy, 0.045, 0.055, HOOF, f"leg{side}")
    for s, side, dy in ((1, "R", 0.0), (-1, "L", -0.07)):
        T.limb(f"hind{side}", s, [((0.075, 0.2, 0.42), 0.075, 0.115, 0.1), ((0.095, 0.19, 0.33), 0.074, 0.108, 0.1), ((0.106, 0.2 + dy * 0.3, 0.255), 0.054, 0.066, 0.072), ((0.11, 0.255 + dy * 0.7, 0.19), 0.041, 0.041, 0.05),
                                  ((0.112, 0.262 + dy * 0.9, 0.125), 0.034, 0.034, 0.039), ((0.112, 0.248 + dy, 0.066), 0.041, 0.041, 0.042)], COAT, f"hind{side}")
        mi.trotter(k, T, f"h{side}", 0.112 * s, 0.234 + dy, 0.043, 0.055, HOOF, f"hind{side}")
    # the tail, broad to both cameras: out, down a little and round upward in a hook
    e, up = np.array([0.853, 0.522, 0]), np.array([0, 0, 1.0]); a = T(0, 0.325, 0.5)
    k.add("tail", tube([a - e * 0.03, a + e * 0.02, a + e * 0.055 + up * 0.0, a + e * 0.088 + up * 0.035], [0.024, 0.022, 0.02, 0.021], seg=14), COAT, "tail")
    c = a + e * 0.055 + up * 0.075
    for i, (r, t1, w, off) in enumerate(((0.055, 205, 0.031, 0), (0.076, 175, 0.024, 0.5), (0.04, 160, 0.022, -0.5), (0.088, 130, 0.018, 0.2))):
        P = [c + (e * math.sin(t) - up * math.cos(t)) * r * (1 + 0.2 * (t - 1)) + np.array([0.522, -0.853, 0]) * 0.012 * off for t in np.radians(np.linspace(38, t1, 6))]
        k.add(f"tailhair{i}", lick(P, [w * 0.7, w, w, w * 0.8, w * 0.5, 0.002], (0.522, -0.853, 0), 0.75), CREST if i % 2 else CREST2, "tail", fuse=False)


def add_fur(k, T):
    """Points of coarse hair one with the skin: ruff, breast, elbows, belly, breeches and along the rump's edge."""
    fur = Fur(k, VOXEL, SMOOTH, 3)
    def put(name, p, d, L, w, bone, hook=0.2, f=0.66, bend=0.0):
        q, n = fur.near(T(*p)); k.add(name, flick(q - n * w * 0.25, T.way(*d), n, L, w, hook, f, bend=bend), COAT, bone)
    for s in (1, -1):
        b = "R" if s > 0 else "L"
        for i, (x, y, z, d, L) in enumerate(((0.16, -0.3, 0.5, (0.35, 0.9, -0.35), 0.1), (0.17, -0.3, 0.43, (0.3, 0.85, -0.7), 0.105), (0.15, -0.32, 0.36, (0.2, 0.6, -1), 0.1), (0.1, -0.35, 0.3, (0.1, 0.35, -1), 0.09))):
            put(f"ruff{s}{i}", (s * x, y, z), (d[0] * s, d[1], d[2]), L * 1.25, 0.034, "body", 0.32, 0.8, 0.2 * s)
        for i, (x, y, z, d, L) in enumerate(((0.17, -0.1, 0.32, (0, 0.6, -1), 0.085), (0.19, -0.16, 0.3, (0.05, 0.25, -1), 0.08), (0.06, -0.29, 0.28, (0.05, 0.1, -1), 0.09))):
            put(f"elbow{b}{i}", (s * x, y, z), (d[0] * s, d[1], d[2]), L, 0.036, f"leg{b}" if i < 2 else "body", 0.12)
        for i, (x, y, z, d) in enumerate(((0.1, 0.32, 0.3, (0, 0.5, -1)), (0.11, 0.3, 0.25, (0, 0.4, -1)))):
            put(f"breech{b}{i}", (s * x, y, z), (d[0] * s, d[1], d[2]), 0.075, 0.026, f"hind{b}", 0.2)
        for i, (y, a) in enumerate(((0.15, 14), (0.24, 16), (0.3, 12))):
            put(f"back{s}{i}", (math.sin(math.radians(a * s)) * 0.3, y, 0.45 + 0.3), (0.1 * s, 1, -0.25 - 0.2 * i), 0.075, 0.028, "body", 0.3)
    for i, (y, x) in enumerate(((-0.04, 0.05), (0.01, -0.045), (0.06, 0.05), (0.11, -0.04))):
        put(f"belly{i}", (x, y, 0.2), (0, 0.6, -1), 0.075, 0.028, "body", 0.05)


def head_frame(k, T):
    return Frame(k, T(0, -0.405, 0.42), 0.16, yaw=-9, pitch=-38)


def add_head(k, F):
    F.add("skull", loft([((0, 0.5, 0.05), 0.8, 0.8, 0.78), ((0, 0.1, 0.05), 0.92, 0.86, 0.84), ((0, -0.35, 0.02), 0.86, 0.78, 0.7), ((0, -0.8, -0.05), 0.62, 0.6, 0.5), ((0, -1.15, -0.1), 0.47, 0.46, 0.4), ((0, -1.45, -0.12), 0.41, 0.36, 0.34)], (0, 0, 1), sq=2.2, seg=28), COAT)
    F.add("jowl", ell((0.44, -0.28, -0.38), (0.42, 0.6, 0.44)), COAT, both=True)
    F.add("brow", loft([((0.17, -0.86, 0.3), 0.1, 0.11, 0.1), ((0.43, -0.72, 0.43), 0.16, 0.17, 0.15), ((0.74, -0.42, 0.52), 0.14, 0.15, 0.12)], (0, 0, 1), side=(0.6, -0.7, 0)), COAT, both=True)
    F.add("lip", ell((0.36, -1.1, -0.28), (0.2, 0.3, 0.2)), COAT, both=True)
    F.add("chin", ell((0, -1.05, -0.52), (0.28, 0.38, 0.17)), COAT)
    # coarse hair along the jaw
    for i, (x, y, z, L) in enumerate(((0.3, -0.6, -0.68, 0.5), (0.5, -0.4, -0.7, 0.62), (0.66, -0.2, -0.62, 0.7), (0.78, -0.04, -0.46, 0.74), (0.84, 0.08, -0.26, 0.74), (0.86, 0.14, -0.04, 0.7), (0.84, 0.18, 0.18, 0.6))):
        for s in (1, -1):
            F.add(f"jaw{i}{s}", flick((s * x, y, z), (s * x * 0.5, 0.8, -0.95 + 0.12 * i), (0.9 * s * x, -0.3, -0.3), L, 0.235, 0.34 if s > 0 else 0.42, 0.5, bend=0.1 * s, tip=0.03), COAT)
    mi.snout(F, -1.62, -0.12, 0.44, 0.34, (SNOUT, SNOUTL, NOST), tilt=10, deep=0.13)


def add_crest(k, T, F, tree):
    """The crest: a dark ridge along the spine and stiff blades out of it in two rows, tallest over the shoulders, lying back."""
    top = lambda y: float(np.array(tree.ray_cast(Vector(T(0, y, 1.5)), Vector((0, 0, -1)))[0])[2])
    Y = np.linspace(-0.3, 0.14, 9); k.add("ridge", tube([T(0, y, top(y) - 0.012) for y in Y], [0.03, 0.04, 0.046, 0.048, 0.046, 0.042, 0.036, 0.028, 0.014], seg=14), CREST, "body")
    F.add("ridgehead", tube([(0, -0.52, 0.66), (0, -0.2, 0.84), (0, 0.2, 0.92), (0, 0.6, 0.9)], [0.07, 0.17, 0.24, 0.28]), CREST)
    rs = np.random.RandomState(8)
    def blade(name, p, d, L, w, bone, i):
        d = unit(*d); n = np.cross(T.way(1, 0, 0), d); b = -n if n[2] > 0 else n                      # it bends back along the spine
        P = [p - d * L * 0.25, p + d * L * 0.25, p + d * L * 0.62 + T.way(0, 1, 0) * L * 0.05, p + d * L + T.way(0, 1, 0) * L * 0.2]
        k.add(name, lick(P, [w * 0.8, w, w * 0.66, 0.0015], T.way(1, 0, 0), 0.5), (CREST2, CREST, CREST2, CRESTL)[i % 4], bone, fuse=False)
    n = 17
    for i in range(n):
        y = -0.355 + 0.49 * i / (n - 1); t = i / (n - 1); L = np.interp(t, [0, 0.15, 0.4, 0.7, 1], [0.14, 0.18, 0.19, 0.15, 0.085]) * rs.uniform(0.9, 1.1); x = (0.018, -0.02, 0.0)[i % 3]
        lean = np.interp(t, [0, 0.4, 1], [0.35, 0.8, 1.9])
        blade(f"crest{i}", np.array(tree.find_nearest(Vector(T(x, y, top(y) + 0.004 if y > -0.32 else 0.6)))[0]) + (0, 0, 0.01), T.way(x * 7 + rs.uniform(-0.05, 0.05), lean, 1), L, np.interp(t, [0, 0.4, 1], [0.034, 0.038, 0.026]), "body", i)
    for i, (y, z, L) in enumerate(((-0.5, 0.68, 0.36), (-0.28, 0.82, 0.55), (-0.04, 0.92, 0.75), (0.18, 0.96, 0.92), (0.38, 0.98, 1.05), (0.58, 0.95, 1.15), (0.76, 0.85, 1.2))):
        x = (0.0, 0.09, -0.09)[i % 3]; blade(f"mane{i}", F.at((x, y, z)), F.way((x * 1.2, 0.25 + 0.1 * i, 1)), L * F.g, (0.12 + 0.025 * i) * F.g, "head", i + 1)


def add_tusks(k, F):
    """Thick at the jaw, out to the side and up in one sweep, the points turned back in: clear of the eyes."""
    for s, side in ((1, "R"), (-1, "L")):
        P = [(0.3, -1.12, -0.36), (0.56, -1.28, -0.42), (0.86, -1.39, -0.3), (1.05, -1.38, 0.06), (1.0, -1.27, 0.5)]
        Q = np.array([F.at(np.array(p) * (s, 1, 1)) for p in P]); V, f = tube(Q, [r * F.g for r in (0.15, 0.175, 0.165, 0.115, 0.012)], seg=16, per=7); L = spline(Q, n=70); t = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / 69
        tint(k, f"tusk{side}", mi.outward((V, f)), mu.ramp(t, [(0, TUSKD), (0.35, TUSK), (1, "#FBF6E8")]), "head", surface="shell")
        F.add(f"gum{side}", ell(np.array((0.34, -1.13, -0.34)) * (s, 1, 1), (0.2, 0.2, 0.17), rot=(0, 0, 0)), COAT)


def skin(k, F, T):
    def colour(P, C):
        p = T.back(P); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; q = F.back(P); a = np.abs(q[:, 0]); h = zi.relief(k, P) / 1.2
        crest = np.linalg.norm(C - srgb(CREST), axis=1) < 0.02; hd = smoothstep(0.02, -0.02, np.linalg.norm((q - (0, -0.55, -0.05)) * (0.9, 0.62, 0.85), axis=1) - 1.05); coat = ~crest * 1.0
        C = mix(C, LIGHT, coat * smoothstep(0.0, 0.2, z - 0.5) * (1 - hd) * 0.35)
        C = mix(C, SHADE, coat * smoothstep(0.02, -0.02, z - np.interp(y, [-0.35, -0.25, 0.0, 0.2, 0.3], [0.34, 0.31, 0.3, 0.32, 0.34]) - 0.014 * tri(y * 14)) * smoothstep(0.13, 0.1, x) * (1 - hd))
        # the face: dark down the bridge to the snout, dark about the eyes, grizzled cheeks
        C = mix(C, SHADE, coat * hd * smoothstep(0.05, -0.05, a - 0.26 - 0.1 * tri(q[:, 1] * 4)) * smoothstep(-0.95, -1.1, q[:, 1]) * smoothstep(-0.1, 0.05, q[:, 2]))
        C = mix(C, DEEP, coat * hd * smoothstep(0.05, -0.05, np.hypot((q[:, 1] + 0.64) / 0.27, (q[:, 2] - 0.2) / 0.24) - 1) * smoothstep(0.2, 0.3, a) * 0.85)
        for y0, z0, l in ((-0.42, -0.02, 0.2), (-0.3, -0.24, 0.24), (-0.5, -0.36, 0.2), (-0.12, 0.08, 0.2)):              # a few pale strokes on the cheek
            u, v = q[:, 1] - y0, q[:, 2] - z0; r, w = u * 0.86 - v * 0.5, u * 0.5 + v * 0.86
            C = mix(C, "#A39682", coat * hd * smoothstep(0.02, -0.02, np.abs(w) - 0.05 * np.sqrt(np.maximum(1 - (r / l) ** 2, 0))) * (np.abs(r) < l) * (a > 0.4))
        C = mix(C, DEEP, coat * smoothstep(-0.0006, -0.0045, h) * 0.9); C = mix(C, LIGHT, coat * smoothstep(0.0032, 0.0075, h) * 0.75)
        C = mix(C, CRESTL, crest * smoothstep(0.003, 0.008, h) * 0.5)
        # the mud, dried pale, its upper edge run down in drips, cracked darker below
        ph = np.arctan2(p[:, 1] - np.where(y < 0, np.where(p[:, 0] > 0, -0.2, -0.26), np.where(p[:, 0] > 0, 0.25, 0.19)), np.abs(x) - 0.118)
        mud = smoothstep(0.006, -0.006, z - np.where(y < 0.05, 0.2, 0.185) - 0.026 * tri(ph * 0.8 + 0.2) - 0.012 * tri(ph * 1.9))
        C = mix(C, MUD, mud); C = mix(C, MUDL, mud * smoothstep(0.0008, 0.005, h)); return mix(C, "#66583F", mud * smoothstep(-0.0003, -0.0035, h))
    return colour


EYE = [(p[0], p[1]) for p in spline([(-1.2, -0.75, 0), (-0.85, -0.28, 0), (-0.3, 0.12, 0), (0.35, 0.5, 0), (0.95, 0.75, 0), (1.12, 0.25, 0), (0.8, -0.5, 0), (0.15, -0.9, 0), (-0.6, -0.98, 0)], per=4, closed=True)]


def ember(u, v):
    """A small fierce eye, u to the back of the head: a dull ember under the brow, a black heart, one hard light."""
    c = mix(np.tile(srgb("#B06A2C"), (len(u), 1)), "#47220F", smoothstep(-0.5, 0.3, v - 0.35 * u))
    c[np.hypot((u + 0.08) / 0.4, (v + 0.16) / 0.56) < 1] = srgb("#120A07")
    c[np.hypot((u + 0.32) / 0.22, (v + 0.02) / 0.22) < 1] = (0.97, 0.96, 0.9)
    return c


def mistretor(src, out):
    k = Kit(src, coat="fur"); T = Side(k, YAW)
    add_body(k, T); add_fur(k, T)
    F = head_frame(k, T); add_head(k, F); add_tusks(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    add_crest(k, T, F, tree)
    mi.ears(k, F, 0.98, 0.72, (0.62, 0.32, 0.62), (0.52, 0.85, 0.85), (0.5, -0.7, 0.7), (COAT, EARIN, DEEP, DEEP), prof=((0, 0.5), (0.12, 0.78), (0.3, 1.0), (0.5, 0.9), (0.72, 0.6), (0.9, 0.26), (1.0, 0.04)))
    mi.add_face(k, F, tree, r=0.022, line=((-1.36, -0.34), (-1.2, -0.38), (-1.0, -0.44), (-0.8, -0.46), (-0.66, -0.52)))
    for i, (L, w) in enumerate(STRIPES):
        for s in (1, -1):
            mi.band(k, T, tree, f"stripe{i}{s}", [(y, a * s) for y, a in L], w, STRIPE, "body", AXIS, 0.0035, seed=i, rough=0.22)
    build(k, skin(k, F, T), voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.045)
    lu.eyes(k, F, (0.64, -0.62, 0.17), (0.72, -0.68, 0.12), (0.2, 0.165), EYE, ember, SHADE, INK, rim=INK, up=(0, 0, 1), line=0.2, rimwide=1.28, lift=0.0055)
    k.export(out)


if __name__ == "__main__":
    mistretor(*args())
