# Urslet (Carpathia No. 10053) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/urslet.py -- <the export's Urslet.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10053-Urslet.jpg) and its brief (CP-dex-2-mountains.md, 53): a
# round brown bear cub caught with a broken honeycomb hugged to its belly, a great soft head with round ears and a tuft
# blown over its crown, worried brows over dark eyes, a pale muzzle with honey on its nose, a pale crescent across the
# breast, short thick arms round the comb, stubby bent legs and a ball of a tail. The comb is a real one: cells with walls
# round them, some empty and dark, honey running from its lower edge and out of the notch in its top.
#
# The arms are shared with the body, so that the paws stay on the comb in every clip.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, torus, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

zi = sibling("zimbrel")
ly, ie, lu, mu, f_ = zi.ly, zi.ie, zi.lu, zi.mu, zi.f_
Fur, Frame, loft, lick, mix, tint, build, flick, cast = zi.Fur, zi.Frame, zi.loft, zi.lick, zi.mix, zi.tint, zi.build, zi.flick, zi.cast

COAT, LIGHT, SHADE, DEEP = "#986645", "#AF7B56", "#7A4A33", "#5E3626"
CREAM, CREAMD, EARIN, BROW = "#F5E0B2", "#D9B988", "#6E412E", "#4A2A1E"
WALL, WALLD, CELL, CELLD, CELLL = "#F9C568", "#DE952F", "#C46A1E", "#93480F", "#E08E34"
HONEY, HONEYD, HONEYL = "#EE9526", "#C96A14", "#FFE9B4"
INK, LINE = "#1E100B", "#43261A"

# Skeleton: body (0, 0, 0.22), arms (+-0.1, -0.03, 0.27), head (0, -0.02, 0.32), ears (+-0.075, -0.02, 0.47), legs
# (+-0.065, 0, 0.12).
VOXEL, SMOOTH = 0.0052, 4
BACK = {"R": dict(paw=(0.079, -0.172, 0.172), elbow=(0.148, -0.062, 0.196)), "L": dict(paw=(-0.075, -0.17, 0.2), elbow=(-0.145, -0.06, 0.212))}


def add_body(k):
    k.add("trunk", loft([((0, 0.004, 0.082), 0.07, 0.07, 0.07), ((0, 0.004, 0.094), 0.108, 0.1, 0.098), ((0, 0.002, 0.115), 0.13, 0.12, 0.117), ((0, 0.0, 0.145), 0.142, 0.132, 0.128), ((0, 0.0, 0.2), 0.138, 0.128, 0.124), ((0, -0.002, 0.255), 0.118, 0.105, 0.105), ((0, -0.006, 0.3), 0.094, 0.085, 0.085), ((0, -0.01, 0.33), 0.08, 0.07, 0.07)], (0, 1, 0), sq=2.1, seg=32), COAT, "body")
    k.add("tailball", ell((0.028, 0.138, 0.128), (0.029, 0.028, 0.028)), COAT, "body")
    for s, side, y in ((1, "R", 0.004), (-1, "L", -0.028)):
        k.add(f"thigh{side}", loft([((0.056 * s, 0.002, 0.165), 0.07, 0.085, 0.085), ((0.064 * s, y * 0.4, 0.115), 0.071, 0.082, 0.082)], (0, 1, 0), seg=24), COAT, "body")         # the body's, so no arm hangs on a leg
        k.add(f"leg{side}", loft([((0.067 * s, y * 0.5, 0.1), 0.064, 0.073, 0.073), ((0.07 * s, y * 0.7 - 0.002, 0.08), 0.063, 0.068, 0.068), ((0.074 * s, y, 0.045), 0.055, 0.056, 0.056)], (0, 1, 0), seg=24), COAT, f"leg{side}")
        ly.paw(k, f"f{side}", (0.077 * s, y - 0.018, 0.002), 0.107, 0.122, 0.054, COAT, LINE, f"leg{side}", yaw=11 * s, crease=1.25)
    for side, s in (("R", 1), ("L", -1)):
        e, p = np.array(BACK[side]["elbow"]), np.array(BACK[side]["paw"]); a = np.array([0.094 * s, -0.004, 0.283])
        k.add(f"arm{side}", tube([a, (a + e) / 2 + (0.012 * s, 0.004, 0.012), e, (e + p) / 2 + (0.02 * s, -0.018, -0.004), p + (0.012 * s, 0.006, 0)], [0.042, 0.044, 0.043, 0.041, 0.036], seg=20), COAT, f"arm{side}")
        k.add(f"paw{side}", ell(p, (0.034, 0.03, 0.034)), COAT, f"arm{side}")
        for i, dz in enumerate((0.021, 0.0, -0.021)):
            k.add(f"finger{side}{i}", ell(p + (-0.017 * s, -0.008, dz), (0.02, 0.018, 0.0125)), COAT, f"arm{side}")


def head_frame(k):
    return Frame(k, (0, -0.024, 0.42), 0.123, yaw=8, pitch=-1)


def add_head(k, F):
    F.add("skull", ell((0, 0.02, 0.06), (1.08, 1.0, 0.94)), COAT)
    F.add("cheek", ell((0.4, -0.16, -0.32), (0.74, 0.74, 0.6)), COAT, both=True)
    F.add("muzzle", ell((0, -0.86, -0.4), (0.44, 0.4, 0.37)), CREAM)
    for s, side in ((1, "R"), (-1, "L")):
        c, n = np.array((0.84 * s, 0.1, 0.8)), unit(0.28 * s, -1, 0.1)
        F.add(f"ear{side}", ell(c, (0.32, 0.17, 0.32), rot=(0, 0, 14 * s)), COAT, bone=f"ear{side}")
        F.add(f"earrim{side}", torus(c + n * 0.09, n, 0.225, 0.105, seg=32, rseg=10), COAT, bone=f"ear{side}")
        F.add(f"earroot{side}", ell(c * (0.86, 1, 0.84), (0.24, 0.2, 0.24)), COAT, bone=f"ear{side}")
    # the tuft, blown over to one side
    for i, (x, y, d, L, w, b) in enumerate(((0.3, -0.02, (-1, -0.1, 0.42), 0.62, 0.17, 0.0), (0.34, -0.16, (-1, -0.45, 0.12), 0.6, 0.15, 0.0), (0.3, -0.3, (-0.8, -0.75, -0.12), 0.46, 0.13, 0.0))):
        F.add(f"tuft{i}", flick((x, y, 0.95), d, (0.1, -0.2, 1), L, w, 0.32, 0.72, sink=0.3, bend=b, tip=0.12), COAT)


# ---- the comb --------------------------------------------------------------------------------------------------------------------
PITCH = 0.0362
CELLS = [(-1, 0, 1), (0.95, 0, 0), (-1.5, 1, 0), (-0.5, 1, 1), (0.5, 1, 1), (1.5, 1, 0), (-1, 2, 0), (0, 2, 0), (1, 2, 1), (-0.5, 3, 1), (0.5, 3, 0), (-1.5, 3, 0), (0, 4, 1)]          # along, down, whether honey stands in it


def comb(k):
    """A slab of hexagonal cells, each a cup with a thick wall; given back is the place of (along, down) on its face."""
    C = np.array([0.0, -0.178, 0.198]); n = unit(0.2, -1, 0.14); u = unit(*np.cross((0, 0, 1.0), n)); u = u if u[0] > 0 else -u; v = np.cross(n, u); v = v if v[2] > 0 else -v
    at = lambda a, d, h=0.0: C + u * a * PITCH + v * (1.9 - d) * PITCH * 0.866 + n * h
    S, col = [], []
    for i, (a, d, full) in enumerate(CELLS):
        R = PITCH / math.sqrt(3) * 1.012; th = np.radians(np.arange(6) * 60 + 90); jut = 0.0035 * math.sin(i * 2.3)
        ring = lambda r, h: [at(a, d, h) + (u * math.cos(t) + v * math.sin(t)) * r for t in th]
        deep = -0.0035 if full else -0.012; low = CELL if not full else CELLL
        L = [(ring(R * 0.9, -0.036), WALLD), (ring(R, -0.03), WALLD), (ring(R, 0.0 + jut), WALL), (ring(R, 0.0 + jut), WALL), (ring(R * 0.7, 0.0008 + jut), WALL), (ring(R * 0.7, 0.0008 + jut), CELLD if not full else CELL), (ring(R * 0.58, deep + jut), low), ([at(a, d, deep + jut)] * 6, CELL if not full else HONEY)]
        V = np.array([p for r, _ in L for p in r] + [at(a, d, -0.036)]); c = np.array([srgb(x) for _, x in L for _ in range(6)] + [srgb(WALLD)])
        F = [[j * 6 + q, j * 6 + (q + 1) % 6, (j + 1) * 6 + (q + 1) % 6, (j + 1) * 6 + q] for j in (0, 1, 3, 5, 6) for q in range(6)] + [[48, (q + 1) % 6, q] for q in range(6)]
        S.append((V, F)); col.append(c)
    # every cup is wound by its own middle: its outer walls away from it, its hollow toward the opening
    W, Q, off = [], [], 0
    for V, F in S:
        c = V[48] + n * 0.012
        for f in F:
            P = V[f]; m = np.cross(P[2] - P[0], P[-1] - P[1]); f0 = min(f) if 48 not in f else 0
            want = (P.mean(0) - c) if f0 < 12 else (n if f0 < 24 else n * 0.4 + (V[48] + n * 0.03 - P.mean(0)) * 20)
            Q.append([x + off for x in (f if m @ want > 0 else f[::-1])])
        W.append(V); off += len(V)
    tint(k, "comb", (np.vstack(W), Q), np.vstack(col), "body", surface="skin")
    return at, n, u, v


def add_honey(k, at, n):
    """Honey along the comb's broken foot, in three drops of unlike lengths, and one that wells out of the notch above."""
    dn = np.array([0, 0, -1.0]); T = []
    lip = [at(-1.3, 3.42, -0.004), at(-0.85, 3.66, -0.002), at(-0.42, 4.2, -0.002), at(0.1, 4.5, -0.002), at(0.5, 4.05, -0.002), at(0.85, 3.4, -0.004)]
    T.append(tube(lip, [0.008, 0.0115, 0.012, 0.0125, 0.0115, 0.008], seg=12, per=5))
    for p, L, r in ((at(-0.75, 3.85, 0.002), 0.036, 0.0068), (at(0.12, 4.55, 0.002), 0.024, 0.007), (at(0.66, 3.85, 0.002), 0.046, 0.0064)):
        T.append(tube([p + dn * L * t for t in (0, 0.3, 0.62, 0.86, 1.0)], [r * 1.35, r * 0.85, r * 0.8, r * 1.35, r * 1.1], seg=12, per=5))
    p = at(0.05, 0.15, 0.006); T.append(tube([at(-0.42, 0.1, 0.0), p, at(0.42, 0.05, 0.0)], [0.006, 0.0085, 0.006], seg=12, per=4)); T.append(tube([p, p + dn * 0.016 + n * 0.002, p + dn * 0.032 + n * 0.001, p + dn * 0.04], [0.0085, 0.006, 0.0078, 0.0055], seg=12, per=5))
    k.add("honey", mu.join([outward(t) for t in T]), HONEY, "body", fuse=False, surface="skin")
    G = [outward(ell(q + n * 0.0072, (0.0026, 0.0026, 0.005), sub=2)) for q in (at(-0.75, 3.85, 0.002) + dn * 0.031, at(0.66, 3.85, 0.002) + dn * 0.04, p + dn * 0.032, at(-0.4, 4.15, 0.004))]
    k.add("honeylight", mu.join(G), HONEYL, "body", fuse=False, surface="skin")


def add_nose(k, F, tree):
    """The nose under its cap of honey, that has run down in two short drops beside the mouth."""
    F.add("nose", outward(ell((0, -1.235, -0.2), (0.2, 0.12, 0.13), sub=3)), BROW, fuse=False, surface="skin")
    q = lambda x, z, l=0.0: F.back(cast(tree, F, x, z)[None])[0] + (0, -l, 0)
    H = [ell((0, -1.265, -0.165), (0.235, 0.12, 0.135), sub=3), tube([(-0.13, -1.27, -0.2), q(-0.15, -0.33, 0.03), q(-0.15, -0.44, 0.03)], [0.075, 0.05, 0.062], seg=12, per=5), tube([(0.15, -1.27, -0.2), q(0.165, -0.32, 0.03), q(0.17, -0.37, 0.03)], [0.07, 0.048, 0.056], seg=12, per=5)]
    F.add("nosehoney", mu.join([outward(h) for h in H]), HONEY, fuse=False, surface="skin")
    F.add("noselight", outward(ell((-0.05, -1.375, -0.115), (0.1, 0.022, 0.035), rot=(0, 6, 0), sub=2)), HONEYL, fuse=False, surface="skin")
    r = 0.024 * F.g
    k.add("split", tube([cast(tree, F, 0, z) for z in (-0.32, -0.45, -0.555)], [r] * 3, seg=6, per=3), LINE, "head", fuse=False)
    for s in (1, -1):
        k.add(f"mouth{s}", tube([cast(tree, F, s * x, z) for x, z in ((0.0, -0.555), (0.07, -0.575), (0.14, -0.625), (0.18, -0.675))], [r, r, r, r * 0.5], seg=6, per=3), LINE, "head", fuse=False)


def skin(k, F):
    def colour(P, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; q = F.back(P); h = zi.relief(k, P, 30) / 0.75
        hd = smoothstep(0.03, -0.03, np.linalg.norm((q - (0, 0, 0.1)) * (0.8, 0.8, 0.82), axis=1) - 1.13)
        muz = smoothstep(0.03, -0.03, np.hypot(q[:, 0] / 0.44, (q[:, 2] + 0.42) / 0.39) - 1) * smoothstep(-0.6, -0.68, q[:, 1]) * hd
        C = mix(C, LIGHT, hd * smoothstep(0.35, 0.95, q[:, 2]) * 0.6); C = mix(C, SHADE, hd * smoothstep(-0.55, -0.85, q[:, 2]) * 0.8)
        C = mix(C, SHADE, (1 - hd) * smoothstep(0.08, 0.05, z) * smoothstep(0.05, 0.02, np.abs(x)))
        for s in (1, -1):                                                                                        # the ears' hollows
            c, n = np.array((0.84 * s, 0.1, 0.8)), unit(0.28 * s, -1, 0.1); d = q - c - n * 0.09; o = d @ n; r = np.linalg.norm(d - o[:, None] * n, axis=1)
            C = mix(C, EARIN, smoothstep(0.02, -0.02, r - 0.185) * (o > -0.06))
        C = mix(C, DEEP, smoothstep(-0.0008, -0.005, h) * 0.8 * (1 - muz))
        C = mix(C, CREAM, muz); C = mix(C, CREAMD, muz * smoothstep(-0.6, -0.76, q[:, 2]) * 0.7)
        # the crescent: one circle less another a little higher
        a, b = np.hypot(x, (z - 0.329) * 1.0) - 0.09, np.hypot(x, z - 0.36) - 0.087
        return mix(C, CREAM, smoothstep(0.0022, -0.0022, a) * smoothstep(-0.0022, 0.0022, b) * (y < -0.02) * (1 - hd) * smoothstep(0.325, 0.317, z))
    return colour


def cub(u, v):
    """A cub's dark eye, u to the back of the head: near black, brown low in it, a round light high toward the nose."""
    e = np.hypot(u, v); c = np.tile(srgb("#22110C"), (len(u), 1)); c[(e < 0.85) & (v < -0.22 - 0.25 * np.abs(u))] = srgb("#7A4830")
    c[np.hypot((u + 0.22) / 0.33, (v - 0.36) / 0.33) < 1] = (0.97, 0.97, 0.96)
    return c


def urslet(src, out):
    k = Kit(src, coat="fur")
    add_body(k); F = head_frame(k); add_head(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    at, n, u, v = comb(k); add_honey(k, at, n); add_nose(k, F, tree)
    # the creases between the fingers, on the paws' fronts
    for side, s in (("R", 1), ("L", -1)):
        p = np.array(BACK[side]["paw"])
        for i, dz in enumerate((0.0105, -0.0105)):
            P = []
            for dx in (-0.034, -0.026, -0.014, -0.002):
                h = tree.ray_cast(Vector(p + (dx * s, -0.12, dz)), Vector((0, 1, 0))); P.append(np.array(h[0]) if h[0] is not None else p + (dx * s, -0.03, dz))
            k.add(f"crease{side}{i}", tube(P, [0.0012, 0.0023, 0.0023, 0.001], seg=6, per=4), LINE, f"arm{side}", fuse=False)
    for s in (1, -1):                                                                                             # the brows, raised toward each other
        F.k.decal(cast(tree, F, s * 0.44, 0.38), F.way((s * 0.42, -1, 0.3)), (0.15 * F.g, 0.085 * F.g), BROW, up=F.way((s * 0.32, 0, 1)), eps=0.002, rings=5, segs=32)
    def weigh(P, W, bi):
        for side in "RL":
            w = W[:, bi["arm" + side]].copy(); W[:, bi["arm" + side]] = w * 0.18; W[:, bi["body"]] += w * 0.82
        return W
    k.weigh = weigh
    f_.follow(k, lambda: build(k, skin(k, F), voxel=VOXEL, smooth=SMOOTH, band=0.004, wband=0.022), ("crease",))
    lu.eyes(k, F, (0.52, -0.84, 0.06), (0.47, -0.9, 0.04), (0.18, 0.205), [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], cub, COAT, INK, up=(0, 0, 1), line=0.17, lift=0.0036)
    k.export(out)


if __name__ == "__main__":
    urslet(*args())
