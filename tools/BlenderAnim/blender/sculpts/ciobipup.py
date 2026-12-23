# Ciobipup (Carpathia No. 10021) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/ciobipup.py -- <the export's Ciobipup.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10021-Ciobipup.jpg) and its brief (CP-dex-1-plateau.md, 21): a
# shepherd's puppy in a play bow, its elbows and great soft paws flat on the ground and its rump in the air; a round white
# head held up, dark uneven patches about bright black eyes, a black nose and an open laughing mouth; ears that hang,
# cream going to buff; shaggy thighs over cream legs; a cord of red and white wool with its tassel; and over its back a
# plume of a tail as big as its head, curled round on itself like a wave.
#
# The coat is smooth on purpose: on a white body the game's outline draws every lock laid on it, so the fur is points on
# the outline that are one with the skin (lynkit.py's tuft). The cord is motanor.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

ly, mo, sp = sibling("lynkit"), sibling("motanor"), sibling("speleurs")
lu, f_, mu, ie = ly.lu, ly.f_, ly.mu, ly.ie
Fur, Frame, loft, lick, mix, tint = ly.Fur, ly.Frame, ly.loft, ly.lick, ly.mix, ly.tint

COAT, SHADE, DEEP, CREAM = "#EDE8DC", "#CDC1B4", "#AD9C90", "#EAD8BA"
EAR, EARD, PATCH, NOSE, INK = "#E6D2AE", "#C6AE8E", "#4B4843", "#23211F", "#1C1818"
MOUTH, TONGUE, RED, WOOL, LINE = "#6A2E2C", "#DE8C80", "#C8423C", "#F0EADD", "#A08C78"

# Skeleton: body (0, 0.03, 0.25), tail (0, 0.19, 0.33), head (0, -0.14, 0.24), ears (+-0.09, -0.18, 0.36), forelegs
# (+-0.07, -0.1, 0.17), hind legs (+-0.08, 0.14, 0.26).
VOXEL, SMOOTH, YAW = 0.0056, 4, -10
U, SIDE = 0.0008, unit(0.68, 0.73, 0)
# the tail on the picture, the way it is wound: px, py, half its width
TAIL = [(706, 440, 48), (784, 406, 62), (806, 316, 74), (764, 232, 84), (672, 204, 88), (594, 248, 86), (584, 326, 74), (636, 368, 56), (696, 348, 40), (716, 306, 25), (690, 286, 8)]


def add_body(k, T):
    T.add("trunk", loft([(p, w, a, b) for p, w, a, b in (((0, -0.185, 0.142), 0.075, 0.066, 0.07), ((0, -0.13, 0.152), 0.098, 0.088, 0.1), ((0, -0.05, 0.182), 0.106, 0.1, 0.112), ((0, 0.04, 0.214), 0.102, 0.098, 0.11),
                                                          ((0, 0.12, 0.236), 0.102, 0.1, 0.104), ((0, 0.17, 0.246), 0.098, 0.096, 0.094), ((0, 0.205, 0.246), 0.082, 0.078, 0.078))], (0, 0, 1), seg=28), COAT, "body")
    T.add("neck", tube([(0, -0.13, 0.2), (0, -0.185, 0.235)], [0.088, 0.08]), COAT, "head")
    for s, side, dy in ((1, "R", -0.012), (-1, "L", 0.014)):
        # the forelegs lie along the ground from the elbow
        T.add(f"shoulder{side}", ell((0.082 * s, -0.095, 0.125), (0.052, 0.085, 0.082), rot=(24, 0, 0)), COAT, f"leg{side}")
        T.add(f"fore{side}", loft([((0.102 * s, -0.07, 0.066), 0.045, 0.05, 0.05), ((0.108 * s, -0.13, 0.052), 0.045, 0.046, 0.044), ((0.11 * s, -0.2 + dy * 0.6, 0.044), 0.041, 0.04, 0.036), ((0.11 * s, -0.245 + dy, 0.042), 0.042, 0.039, 0.034)], (0, 0, 1)), COAT, f"leg{side}")
        T.paw(f"f{side}", (0.111 * s, -0.272 + dy, 0), 0.104, 0.112, 0.07, CREAM, LINE, f"leg{side}", yaw=7 * s)
    for s, side, dy in ((1, "R", 0.0), (-1, "L", -0.035)):
        T.limb(f"hind{side}", s, [((0.055, 0.13, 0.26), 0.058, 0.08, 0.075), ((0.076, 0.13 + dy * 0.3, 0.205), 0.06, 0.08, 0.076), ((0.084, 0.13 + dy * 0.6, 0.152), 0.055, 0.064, 0.066), ((0.086, 0.146 + dy * 0.9, 0.108), 0.044, 0.046, 0.05),
                                  ((0.086, 0.162 + dy, 0.075), 0.041, 0.041, 0.043), ((0.086, 0.162 + dy, 0.042), 0.042, 0.041, 0.04)], COAT, f"hind{side}")
        T.paw(f"h{side}", (0.088 * s, 0.142 + dy, 0), 0.1, 0.106, 0.066, CREAM, LINE, f"hind{side}", yaw=5 * s)
        # the shaggy hem of the thigh, before and behind, and the elbow's
        for i, (x, y, z, d, L, w) in enumerate(((0.098, 0.082, 0.146, (0.05, -0.1, -1), 0.036, 0.03), (0.112, 0.128, 0.138, (0.1, 0.1, -1), 0.034, 0.03), (0.09, 0.19, 0.17, (0.05, 0.45, -1), 0.046, 0.032), (0.075, 0.21, 0.212, (0.05, 0.6, -1), 0.044, 0.032), (0.085, 0.208, 0.262, (0.1, 0.8, -0.8), 0.042, 0.032))):
            T.tuft(f"thigh{side}{i}", (x * s, y + dy * 0.6, z), (d[0] * s, d[1], d[2]), L, w, COAT, f"hind{side}", n=(0.6 * s, 0.6, 0.1), f=0.55)
        T.tuft(f"elbow{side}", (0.112 * s, -0.045, 0.085), (0.25 * s, 0.75, -0.6), 0.045, 0.034, COAT, f"leg{side}", n=(s, 0.3, 0.3), f=0.6)
    # points on the outline of the back, the belly and the breast
    for i, (p, d, L, w) in enumerate((((0, -0.045, 0.292), (0, 0.9, 0.35), 0.05, 0.036), ((0.0, -0.225, 0.13), (0, -0.2, -1), 0.05, 0.03), ((0.04, -0.215, 0.135), (0.25, -0.1, -1), 0.045, 0.03), ((-0.04, -0.215, 0.135), (-0.25, -0.1, -1), 0.045, 0.03))):
        T.tuft(f"point{i}", p, d, L, w, COAT, "body", n=(0, -0.3 if i > 0 else 0.4, 0.4), f=0.55)


def curl(px, py):
    """The place in the tail's plane, which stands along SIDE over the rump, that the picture shows at px, py."""
    o = np.array([0.03, 0.165, 0.0]); t = (px - 706) * U / (SIDE[0] * 0.853 + SIDE[1] * 0.522); q = o + SIDE * t
    return np.array([q[0], q[1], (432 - py) * U / 0.986 + 0.0877 * SIDE[0] * t - 0.1433 * SIDE[1] * t + 0.302])


def add_tail(k):
    """The plume: one long swelling lock wound once round, its inner side in shade, its outer broken by a few broad points."""
    P, R = [curl(x, y) for x, y, _ in TAIL], [r * U for _, _, r in TAIL]; ax = unit(*np.cross(SIDE, (0, 0, 1.0)))
    P = [p + ax * d for p, d in zip(P, np.interp(np.arange(len(P)), [0, 5, 8, 10], [0, 0, 0.004, 0.01]))]
    V, t, _ = mu.tress(P, R, ax, 0.86, seg=44, per=12); X = np.asarray(V[0]); S = spline(P, n=121); TT = np.gradient(S, axis=0); TT /= np.linalg.norm(TT, axis=1, keepdims=True)
    OUT = np.cross(TT, ax); OUT *= -1 if OUT[50] @ (0, 0, 1.0) < 0 else 1
    j = np.argmin(np.linalg.norm(X[:, None] - S[None], axis=2) + 0.5 * np.abs(t[:, None] - np.linspace(0, 1, 121)[None]), axis=1); d = X - S[j]; b = np.abs(np.arctan2(d @ ax, (d * OUT[j]).sum(1))) / math.pi
    C = mix(np.tile(srgb(COAT), (len(X), 1)), SHADE, 0.85 * smoothstep(-0.03, 0.03, b - 0.66 + 0.07 * np.sin(t * 30) + 0.3 * smoothstep(0.7, 0.95, t)))
    tint(k, "tail", V, C, "tail")
    for i, (q, L, w) in enumerate(((0.1, 0.08, 0.038), (0.19, 0.092, 0.042), (0.28, 0.1, 0.046), (0.37, 0.1, 0.048), (0.46, 0.1, 0.048), (0.55, 0.095, 0.046), (0.64, 0.08, 0.04))):
        m = int(q * 120); e = min(m + int(L / 0.0085), 120); r0, r1 = (np.interp(g / 120 * (len(R) - 1), range(len(R)), R) for g in (m, e)); s0 = S[m] + OUT[m] * r0 * 0.5; e_ = S[e] + OUT[e] * (r1 + 0.014); mid = (s0 + e_) / 2 + OUT[(m + e) // 2] * L * 0.14
        k.add(f"tailpoint{i}", lick([s0 - OUT[m] * w * 0.4, s0, mid, e_ - (e_ - mid) * 0.32 + OUT[e] * 0.004, e_], [w * 0.7, w, w * 0.95, w * 0.5, 0.001], OUT[m], 0.75), COAT, "tail", fuse=False)


def add_hollow(k):
    """The shaded hair within the curl, thinner than the lock that winds about it, so the winding reads and nothing shows through."""
    M = np.stack([SIDE, unit(*np.cross(SIDE, (0, 0, 1.0))), (0, 0, 1.0)], 1); V, Q = ell((0, 0, 0), (0.056, 0.016, 0.05), sub=3)
    k.add("tailhollow", outward((V @ M.T + curl(712, 296), Q)), DEEP, "tail", fuse=False)


def head_frame(k, T):
    return Frame(k, T(0, -0.208, 0.268), 0.11, yaw=10, pitch=4)


def add_head(k, F):
    F.add("skull", ell((0, 0.04, 0.08), (0.98, 0.94, 0.92)), COAT)
    F.add("cheek", ell((0.42, -0.22, -0.4), (0.56, 0.6, 0.5)), COAT, both=True)
    F.add("muzzle", loft([((0, -0.5, -0.2), 0.52, 0.32, 0.38), ((0, -0.85, -0.28), 0.44, 0.26, 0.3), ((0, -1.12, -0.33), 0.36, 0.2, 0.23)], (0, 0, 1), sq=2.2), COAT)
    F.add("lip", ell((0.17, -1.0, -0.44), (0.23, 0.26, 0.17)), COAT, both=True)
    F.add("jaw", loft([((0, -0.4, -0.78), 0.46, 0.22, 0.26), ((0, -0.72, -0.84), 0.33, 0.16, 0.14), ((0, -0.93, -0.84), 0.23, 0.12, 0.1)], (0, 0, 1)), COAT)
    F.add("gape", ell((0, -0.72, -0.64), (0.34, 0.3, 0.2)), MOUTH)
    F.add("tongue", ell((0, -0.88, -0.72), (0.19, 0.24, 0.07), rot=(10, 0, 0), sub=3), TONGUE, fuse=False, surface="skin")
    F.add("nose", outward(ell((0, -1.33, -0.2), (0.18, 0.12, 0.13), sub=3, deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    F.add("noselit", outward(ell((0.02, -1.42, -0.1), (0.09, 0.05, 0.03), sub=2)), "#8B8782", fuse=False, surface="skin")
    # curls on the crown, points at the cheeks and the chin
    for i, ((x, y, z), d, L, w) in enumerate((((0.0, -0.1, 0.92), (0.1, -0.5, 1), 0.3, 0.2), ((-0.26, 0.0, 0.88), (-0.5, -0.2, 1), 0.28, 0.19), ((0.28, 0.0, 0.88), (0.6, -0.2, 0.9), 0.28, 0.19), ((-0.12, 0.3, 0.86), (-0.3, 0.6, 0.9), 0.3, 0.2), ((0.16, 0.32, 0.86), (0.4, 0.7, 0.8), 0.3, 0.2))):
        ly.tuft(k, f"crown{i}", F.at((x, y, z)), F.way(d), L * F.g, w * F.g, COAT, "head", F.way((0, 1, 0.3)), f=0.75, flick=0.3)
    for s in (1, -1):
        for i, ((x, y, z), d, L, w) in enumerate((((0.86, -0.3, -0.42), (0.8, 0.2, -0.75), 0.3, 0.22), ((0.68, -0.3, -0.72), (0.5, 0.2, -1), 0.3, 0.22), ((0.36, -0.3, -0.88), (0.2, 0.2, -1), 0.24, 0.2))):
            ly.tuft(k, f"cheek{s}{i}", F.at((x * s, y, z)), F.way((d[0] * s, d[1], d[2])), L * F.g, w * F.g, COAT, "head", F.way((0.4 * s, -0.8, 0.2)), f=0.7)
    add_ears(k, F)


def add_ears(k, F):
    """Ears that fold over at the crown and hang beside the cheeks, one broad soft lock each with two points at its end."""
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); n = F.way(np.array((1, -0.5, 0.1)) * m)
        for i, (dy, L, w, off) in enumerate(((0.0, 1.0, 0.42, 0.06), (0.2, 0.92, 0.3, 0.02), (-0.18, 0.86, 0.26, 0.03))):
            P = [F.at(np.array(p) * m) for p in ((0.6, 0.1 + dy * 0.4, 0.72), (0.96 + off, 0.04 + dy * 0.8, 0.66), (1.16 + off, 0.0 + dy, 0.66 - 0.5 * L), (1.18 + off, -0.04 + dy, 0.66 - 1.0 * L), (1.06 + off, -0.08 + dy * 0.9, 0.66 - 1.42 * L))]
            V, Q = lick(P, [w * g * F.g for g in (0.55, 0.9, 1.08, 1.0)] + [0.012], n, 0.34); V = np.asarray(V, float); q = F.back(V)[:, 2]
            C = mix(np.tile(srgb(EAR), (len(V), 1)), COAT, smoothstep(0.42, 0.66, q) * 0.7); C = mix(C, EARD, smoothstep(-0.2, -0.75, q))
            tint(k, f"ear{side}{i}", outward((V, Q)), C, f"ear{side}")


def skin(F, T):
    def colour(P, C):
        p = T.back(P); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; q = F.back(P); a = np.abs(q[:, 0])
        hd = inside(np.linalg.norm(q * (0.95, 0.8, 0.95), axis=1) - 1.16, 0.05); body = 1 - hd
        # shade under the belly and the breast; the legs cream below the shaggy hem
        C = mix(C, SHADE, 0.75 * smoothstep(0.02, -0.02, z - (0.115 + 0.2 * np.clip(y + 0.05, 0, 0.2))) * smoothstep(0.075, 0.055, x) * (z > 0.02) * body)
        C = mix(C, CREAM, smoothstep(0.012, -0.012, z - 0.108 - 0.01 * tri(np.arctan2(x - 0.086, y - 0.13) * 1.6)) * (y > 0.06) * (x > 0.036) * body)
        C = mix(C, CREAM, smoothstep(0.02, -0.02, y + 0.215 + 0.012 * tri(z * 30)) * (x > 0.05) * (z < 0.1) * body)
        # the dark patches: uneven, running out and down
        u, v = a - 0.58, q[:, 2] - 0.06; an = np.arctan2(v, u); r = np.hypot((u + 0.18 * v) / 0.3, (v + 0.06) / 0.46) / (1 + 0.07 * np.sin(an * 7 + 0.8) + 0.04 * np.sin(an * 11))
        C = mix(C, PATCH, smoothstep(1.05, 0.95, r) * (q[:, 1] < -0.2) * hd)
        inn = smoothstep(0.02, -0.02, np.linalg.norm((q - (0, -0.74, -0.65)) / (0.36, 0.36, 0.17), axis=1) - 1) * (q[:, 1] < -0.4)
        return mix(C, MOUTH, inn * hd)
    return colour


ROUND = [(math.cos(t) * 1.0, math.sin(t) * 1.0) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]


def bright(u, v):
    """A puppy's eye: near black, a rim of brown low in it, a wide glint high toward the nose and a small one low."""
    c = np.tile(srgb("#17120F"), (len(u), 1)); e = np.hypot(u, v); g = smoothstep(0.0, -0.5, v) * smoothstep(0.95, 0.8, e) * smoothstep(0.45, 0.6, e)
    c = mix(c, "#7A5A44", g); c[e > 0.9] = srgb("#D8D2C6")
    c[np.hypot((u + 0.24) / 0.3, (v - 0.34) / 0.32) < 1] = (0.96, 0.96, 0.95)
    c[np.hypot((u - 0.32) / 0.13, (v + 0.36) / 0.13) < 1] = (0.75, 0.74, 0.72)
    return c


def add_collar(k, T, tree):
    L = mo.rope(k, T, tree, (0, -0.172, 0.196), (0, -0.86, 0.5), 0.0098, (RED, WOOL), turns=12, off=0.002, far=0.09, reach=0.3)
    m = int(np.argmin([p[2] for p in L])); c = L[m] + (0.0, -0.012, 0.0); g = 0.066
    dn = unit(0, 0.12, -1)
    k.add("tasselknot", outward(T.put(ell(c, (g * 0.24, g * 0.22, g * 0.22), sub=3))), RED, "body", fuse=False, surface="cloth")
    k.add("tassel", T.put(lathe(c + dn * g * 0.12, dn, [(0, 0), (g * 0.17, 0.0), (g * 0.22, g * 0.2), (g * 0.34, g * 0.78), (g * 0.26, g * 0.84), (0, g * 0.82)], seg=18)), RED, "body", fuse=False, surface="cloth")
    k.add("tasselband", T.put(lathe(c + dn * g * 0.12, dn, [(0, g * 0.1), (g * 0.24, g * 0.1), (g * 0.26, g * 0.24), (0, g * 0.24)], seg=18)), WOOL, "body", fuse=False, surface="cloth")
    for i in range(8):
        th = 2 * math.pi * i / 8; o = np.array([math.cos(th), math.sin(th), 0]); p = c + dn * g * 0.8 + o * g * 0.24
        k.add(f"thread{i}", T.put(lick([p - dn * g * 0.3, p, p + dn * g * (0.24 + 0.06 * (i % 3)) + o * g * 0.06], [g * 0.09, g * 0.12, 0.0015], tuple(o), 0.6)), (RED, WOOL)[i % 2], "body", fuse=False, surface="cloth")


def ciobipup(src, out):
    k = Kit(src, coat="fur"); T = ly.Side(k, YAW)
    add_body(k, T)
    F = head_frame(k, T)
    add_head(k, F)
    fur = Fur(k, VOXEL, SMOOTH, 3)
    every = k.parts; k.parts = [p for p in every if p["bone"] in ("body",) or p["name"].startswith(("neck", "shoulder"))]; bare = Fur(k, VOXEL, SMOOTH, 3); k.parts = every
    add_tail(k); add_hollow(k)
    add_collar(k, T, bare.tree)
    line = lambda name, pts, r: sp.crease_line(fur, name, [F.at(p) for p in pts], r, INK, way=F.way((0, -1, -0.1)))
    line("philtrum", ((0, -1.3, -0.3), (0, -1.3, -0.46)), [0.0022, 0.0022])
    for s in (1, -1):                                                                                # the laugh: up into the cheeks
        line(f"mouth{s}", [(x * s, -1.2, z) for x, z in ((0.0, -0.5), (0.16, -0.58), (0.32, -0.54), (0.46, -0.42), (0.52, -0.33))], [0.002, 0.0027, 0.0028, 0.0026, 0.001])
    def held(P, W, bi):                                                                              # the forelegs keep to the ground when the body leans, or its paws hide its face
        for b in ("legR", "legL"):
            w = W[:, bi[b]] * 0.62; W[:, bi[b]] -= w; W[:, bi["body"]] += w
        return W
    k.weigh = held
    f_.follow(k, lambda: ly.build(k, skin(F, T), voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.034), ("creasef",))
    lu.eyes(k, F, (0.5, -0.84, 0.08), (0.48, -0.88, 0.1), (0.2, 0.23), ROUND, bright, PATCH, "#D9D2C4", up=(0, 0, 1), line=0.15, lift=0.0042)
    k.export(out)


if __name__ == "__main__":
    ciobipup(*args())
