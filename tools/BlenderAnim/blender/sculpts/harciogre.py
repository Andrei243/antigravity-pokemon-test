# Harciogre (Carpathia No. 10014) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/harciogre.py -- <the export's Harciogre.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10014-Harciogre.jpg) and its brief (CP-dex-1-plateau.md, 14): the
# hoarder grown huge and sour, a barrel of rust-red fur as wide as it is tall under two white cheeks stuffed to bursting,
# each wider than half its face; a scowl over small dark eyes, a pink nose, a mouth turned down; a coal-black belly; arms
# like bolsters caked in earth to the elbow, with four digger's claws to each; and on its back, slung in ropes of root
# that cross over its breast, a tall sack of coarse cloth, frayed at the mouth and full of grain.
#
# sack() and coins() are asked again by harciogretale.py, with a dress of its own (pal, hoard): CROWN and MOUTH are the
# places it hangs its cap and its gold on.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

ct = sibling("cartitel")
nv, mi, ly, lu, ie, mu, Pic = ct.nv, ct.mi, ct.ly, ct.lu, ct.ie, ct.mu, ct.Pic
Fur, Frame, loft, lick, mix, tint, build, tuft = nv.Fur, nv.Frame, nv.loft, nv.lick, nv.mix, nv.tint, nv.build, nv.tuft
follow = lu.f_.follow

COAT, SHADE, LIGHT, EARIN = "#D97534", "#A84F26", "#EE9A5C", "#E98A5E"
BLACK, BLACKD, WHITE, WHITED, WHITEL = "#35333A", "#211F25", "#E6E5E0", "#BDB0AC", "#FBFBF8"
MUD, MUDD, MUDO, CLAW, CLAWD, SEAM = "#7D705E", "#5A4B3D", "#94683E", "#A09284", "#6E6257", "#3F342B"
FOOT, NOSE, INK, IRIS, LINE = "#857565", "#D98F86", "#200D0B", "#6A2E22", "#3A201A"
ROOT, ROOTL, ROOTD = "#7A5B45", "#9A7A5E", "#4E392B"
BURLAP = dict(cloth="#A48762", light="#BFA27A", dark="#7A6047", line="#6E553D", inner="#5C4834", grain="#D2B27C", grainl="#EBD3A0", graind="#A98650")

# Skeleton: body (0, 0, 0.33), tail (0, 0.15, 0.15), arms (+-0.195, -0.09, 0.45), head (0, -0.03, 0.54), ears (+-0.12, -0.015,
# 0.81), legs (+-0.135, -0.03, 0.12).
VOXEL, SMOOTH, ARM = 0.0095, 3, 0.5
PX = Pic(0.0012, 550, 872, yaw=0)
m_ = lambda x: 1024 - x                                                                    # the picture faces right: its pixels turned round
at = lambda x, y, o=0.0: PX.mid_(m_(x), y, o)
CROWN = np.array([-0.004, -0.13, 0.86])                                                     # the top of its head, between the ears
SACK = [((0.145, 0.34, 0.225), 0.075), ((0.147, 0.352, 0.243), 0.132), ((0.148, 0.36, 0.285), 0.168), ((0.147, 0.364, 0.36), 0.184), ((0.138, 0.352, 0.455), 0.179), ((0.124, 0.324, 0.55), 0.148), ((0.11, 0.292, 0.632), 0.102), ((0.103, 0.272, 0.68), 0.083),
        ((0.098, 0.26, 0.715), 0.097), ((0.093, 0.25, 0.752), 0.126), ((0.09, 0.243, 0.782), 0.146)]
MOUTH = (np.array([0.092, 0.248, 0.76]), unit(-0.12, -0.26, 1.0), 0.128)                    # its middle, the way it opens, how wide


def add_trunk(k):
    V, F = loft([((0, 0.0, 0.05), 0.19, 0.17, 0.17), ((0, 0.0, 0.085), 0.268, 0.235, 0.235), ((0, 0.0, 0.15), 0.318, 0.272, 0.272), ((0, 0.0, 0.24), 0.332, 0.284, 0.282), ((0, -0.004, 0.34), 0.316, 0.268, 0.268), ((0, -0.014, 0.44), 0.278, 0.236, 0.236),
                 ((0, -0.03, 0.53), 0.23, 0.2, 0.2), ((0, -0.05, 0.6), 0.18, 0.16, 0.17)], (0, 1, 0), sq=2.12, seg=40)
    V[:, 2] = np.maximum(V[:, 2], 0.036); k.add("trunk", (V, F), COAT, "body")


MUDLINE = {}


def held(side):
    return lambda V, side=side: {f"arm{side}": np.full(len(V), ARM), "body": np.full(len(V), 1 - ARM)}


def add_limbs(k):
    for s, side, S, h, w in ((1, "R", [(352, 500, 0.21), (318, 540, 0.262), (296, 598, 0.312), (308, 650, 0.33)], (326, 704, 0.33), 0.1), (-1, "L", [(712, 608, -0.215), (764, 610, -0.275), (802, 626, -0.318), (820, 646, -0.336)], (832, 680, -0.34), 0.092)):
        Q = [at(*p) for p in S]; k.add(f"arm{side}", tube(Q, [0.098, 0.104, 0.1, 0.088] if s > 0 else [0.09, 0.092, 0.092, 0.085], seg=26), COAT, f"arm{side}")
        c = at(*h); f = unit(*(unit(*(c - Q[-2])) + (0, 0, -0.5))); f = unit(f[0] * 0.5 - 0.1 * s, -0.36, -1)
        ct.shovel(k, side, c, f, (0.66 * s, -0.62, 0.3), w, MUD, f"arm{side}", thumb=s, claws=(CLAW, CLAWD), claw=(1.42, 0.34, 0.33), line=SEAM if s > 0 else MUDD, share=held(side), curl=0.7)
        MUDLINE[side] = (Q[-1], unit(*(c - Q[-2])))                                          # where the earth begins, and the way the arm runs there
    for s, side, y in ((1, "R", -0.02), (-1, "L", -0.05)):
        k.add(f"leg{side}", loft([((0.15 * s, y, 0.2), 0.125, 0.17, 0.15), ((0.17 * s, y - 0.01, 0.14), 0.142, 0.19, 0.16), ((0.172 * s, y - 0.01, 0.085), 0.128, 0.17, 0.15), ((0.165 * s, y - 0.01, 0.052), 0.08, 0.11, 0.1)], (0, 1, 0), seg=30), COAT, f"leg{side}"); k.parts[-1]["V"][:, 2] = np.maximum(k.parts[-1]["V"][:, 2], 0.03)
        ct.foot3(k, side, (0.165 * s, y - 0.09), (0.19 * s, y - 0.262), 0.118, 0.05, f"leg{side}", FOOT, SEAM, nails=(CLAW, CLAWD))
    k.add("tail", tube([(0.12, 0.2, 0.13), (0.165, 0.27, 0.115), (0.19, 0.318, 0.13), (0.2, 0.335, 0.158)], [0.05, 0.046, 0.038, 0.024], seg=18), COAT, "tail")


# ==== the head ===================================================================================================================
def head_frame(k):
    return Frame(k, (-0.004, -0.148, 0.692), 0.2, yaw=-3, pitch=-1)


CHEEK = (np.array([0.85, -0.7, -0.49]), np.array([0.79, 0.68, 0.7]))


def add_head(k, F):
    F.add("skull", ell((0, 0.02, 0.02), (1.0, 0.98, 0.82)), COAT)
    F.add("brow", ell((0, -0.5, 0.16), (0.72, 0.5, 0.48)), COAT)
    F.add("bridge", tube([(0, -0.8, 0.16), (0, -1.1, -0.06), (0, -1.26, -0.24)], [0.3, 0.25, 0.19], seg=18), COAT)
    F.add("socket", ell((0.37, -0.76, 0.17), (0.28, 0.22, 0.24)), COAT, both=True)
    F.add("jowl", ell(CHEEK[0] + (-0.04, 0.42, 0.08), (0.76, 0.72, 0.76)), COAT, both=True)
    F.add("cheek", ell(*CHEEK), WHITE, both=True)
    F.add("muzzle", ell((0, -1.12, -0.5), (0.34, 0.32, 0.32)), WHITE)
    F.add("chin", ell((0, -0.98, -0.82), (0.36, 0.34, 0.24)), WHITE)
    for s in (1, -1):                                                                        # the scowl: a ridge from the temple down to the bridge
        F.add(f"frown{s}", tube([(0.13 * s, -1.0, 0.21), (0.3 * s, -0.94, 0.35), (0.53 * s, -0.71, 0.48), (0.7 * s, -0.46, 0.5)], [0.07, 0.09, 0.08, 0.04], seg=14, per=5), COAT)
        side = "R" if s > 0 else "L"; c, n = np.array((0.68 * s, 0.0, 0.79)), unit(0.3 * s, -1, 0.08); o = unit(0.5 * s, 0.05, 1); o = unit(*(o - n * (o @ n))); w = np.cross(n, o); M = np.stack([w, n, o])
        F.add(f"ear{side}", ell(c, (1, 1, 1), deform=lambda V, M=M: V * (0.27, 0.13, 0.285) @ M), COAT, bone=f"ear{side}")
        F.add(f"earroot{side}", ell(c * (0.86, 1, 0.8), (0.24, 0.17, 0.2)), COAT, bone=f"ear{side}")


def add_face(k, F, tree):
    for s, side in ((1, "R"), (-1, "L")):                                                      # the ears' hollows
        n = unit(0.3 * s, -1, 0.08); F.k.decal(F.at((0.7 * s, -0.1, 0.8)), F.way(n), (0.195 * F.g, 0.205 * F.g), EARIN, up=F.way((0.4 * s, 0, 1)), eps=0.003, rings=6, segs=36)
        tuft(k, f"eartuft{side}", F.at((0.52 * s, -0.12, 0.68)), F.way((0.35 * s, -0.1, 1)), 0.2 * F.g, 0.09 * F.g, COAT, f"ear{side}", F.way((0, -1, 0)), f=0.6)
    F.add("nose", outward(ell((0, -1.44, -0.24), (0.135, 0.085, 0.09), sub=3, deform=lambda V: V * np.stack([1 + 0.5 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    ie.mouth(F, tree, LINE, r=0.0165, split=0.08, line=((0.0, -0.49), (0.09, -0.53), (0.17, -0.61), (0.22, -0.71)))
    # gleams on the stretched cheeks, and the two pale spots over the brows
    for s in (1, -1):
        for q, a, b, t in (((0.2, -0.75, 0.62), 0.27, 0.09, 0.22), ((-0.16, -0.8, 0.62), 0.06, 0.05, 0.0)):
            d = unit(q[0] * (1 if s > 0 else -1) - (0.12 if s < 0 else 0), q[1], q[2]); c = CHEEK[0] * (s, 1, 1) + d * 0.7; ly.patches(k, tree, f"gleam{s}", [(F.at(c + d * 1.2), -F.way(d), a * F.g * 0.7, b * F.g * 0.8, F.way((0.2, 0, 1)))], WHITEL, "head")
        ly.patches(k, tree, f"spot{s}", [(F.at((0.27 * s, -1.6, 0.98)), -F.way((0.12 * s, -0.8, 0.52)), 0.05 * F.g, 0.085 * F.g, F.way((-0.4 * s, 0, 1)))], LIGHT, "head")


# ==== the hoard =====================================================================================================================
def sack(k, pal=BURLAP, nu=48, nv_=70):
    """The sack as one skin of cloth: full below, drawn in at the neck by its rope and flared to a frayed mouth, folds running
    from the neck both ways, the weave in a few broad threads; its inside dark."""
    P = spline([p for p, _ in SACK], n=nu); R = np.interp(np.arange(nu), [int(np.linalg.norm(P - np.array(p), axis=1).argmin()) for p, _ in SACK], [r for _, r in SACK])
    for _ in range(3): R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = np.cross((0, 1.0, 0), T); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A); u = np.linspace(0, 1, nu); th = np.linspace(0, 2 * math.pi, nv_, endpoint=False); uu, tt = np.meshgrid(u, th, indexing="ij")
    neck = np.exp(-((uu - 0.7) / 0.16) ** 2); lip = smoothstep(0.8, 1.0, uu)
    fold = np.cos(tt * 9 + 0.8 * np.sin(tt * 2)) * 0.075 * neck + 0.07 * lip * np.cos(tt * 4 + 1.1) + 0.05 * lip * np.cos(tt * 7) + 0.03 * np.cos(tt * 3 + uu * 5) * (1 - neck)
    G = R[:, None] * (1 + fold); V = P[:, None] + A[:, None] * (G * np.cos(tt))[..., None] + B[:, None] * (G * np.sin(tt))[..., None]
    V[-1] += T[-1] * (0.007 * tri(th * 2.6) + 0.004 * tri(th * 6.1 + 0.2) + 0.016 * np.cos(th * 3 + 1))[:, None]               # the frayed hem
    C = np.tile(srgb(pal["cloth"]), (nu, nv_, 1)).reshape(-1, 3); f = (fold / 0.08).ravel(); x, y = uu.ravel(), tt.ravel()
    C = mix(C, pal["light"], smoothstep(0.2, 0.9, f) * 0.7 + 0.25 * smoothstep(0.55, 0.9, x)); C = mix(C, pal["dark"], np.maximum(smoothstep(-0.15, -0.9, f) * 0.9, smoothstep(0.2, 0.02, x) * 0.75))
    w = np.maximum(smoothstep(0.2, 0.06, np.abs((x * 15) % 1 - 0.5)), smoothstep(0.2, 0.06, np.abs((y / (2 * math.pi) * 21 + 0.6 * x) % 1 - 0.5))) * smoothstep(0.05, 0.16, x) * smoothstep(0.64, 0.5, x); C = mix(C, pal["line"], w * pal.get("weave", 0.62))
    I = [];                                                                                                              # the inside, down to the grain
    for j, (q, g) in enumerate(((nu - 1, 0.93), (nu - 3, 0.86), (nu - 6, 0.8))): I.append(P[q] + (V[q] - P[q]) * g)
    W = np.vstack([V.reshape(-1, 3)] + I + [P[-7][None], P[0][None] - T[0] * 0.012]); C = np.vstack([C, np.tile(srgb(pal["light"]), (nv_, 1)), np.tile(srgb(pal["inner"]), (nv_ * 2 + 1, 1)), srgb(pal["dark"])[None]])
    F = [[i * nv_ + j, i * nv_ + (j + 1) % nv_, (i + 1) * nv_ + (j + 1) % nv_, (i + 1) * nv_ + j] for i in range(nu + 2) for j in range(nv_)]; e = (nu + 3) * nv_
    F += [[(nu + 2) * nv_ + j, (nu + 2) * nv_ + (j + 1) % nv_, e] for j in range(nv_)] + [[e + 1, (j + 1) % nv_, j] for j in range(nv_)]
    tint(k, "sack", outward((W, F)), C, "body", surface="cloth")


def grain(k, pal=BURLAP):
    """The grain heaped in the mouth: one mound, and seeds that lie on it."""
    c, n, r = MOUTH; M = mi.stand(n); c = c + n * 0.002; rs = np.random.RandomState(6)
    V, F = ell((0, 0, 0), (r * 0.93, r * 0.93, 0.042), sub=4); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.4, V[:, 2]); V = V @ M + c; tint(k, "grain", outward((V, F)), mix(np.tile(srgb(pal["grain"]), (len(V), 1)), pal["graind"], 0.5 + 0.5 * np.sin(V[:, 0] * 190) * np.sin(V[:, 1] * 170)), "body")
    for i in range(26):
        a, q = i * 2.4, 0.84 * math.sqrt((i + 0.5) / 26); p = np.array([math.cos(a) * r * q, math.sin(a) * r * q, 0.042 * math.sqrt(max(0, 1 - q * q)) + 0.003]); A = mi.stand(unit(*rs.normal(size=3)))
        k.add(f"seed{i}", outward((ell((0, 0, 0), (0.0088, 0.0088, 0.0165), sub=2)[0] @ A @ np.eye(3) + p @ M + c, ell((0, 0, 0), (1, 1, 1), sub=2)[1])), pal["grainl"] if i % 3 else pal["grain"], "body", fuse=False)


def rope(k, name, P, r, bone="body", seed=0.0, twig=0):
    """A root for a rope: a line of two strands grown together, knotted here and there, a light one along the other."""
    P = np.asarray(P); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(int(s[-1] / (r * 1.1)), 6); t = np.linspace(0, s[-1], n); Q = np.stack([np.interp(t, s, P[:, i]) for i in range(3)], 1)
    R = r * (1 + 0.14 * np.sin(t / r * 0.8 + seed) + 0.07 * np.sin(t / r * 2.1 + seed)); e = np.minimum(1, 0.35 + np.minimum(np.arange(n), np.arange(n)[::-1]) * 0.3); V, F = tube(Q, R * e, seg=10, per=2)
    d = np.linalg.norm(V[:, None] - Q[None], axis=2).argmin(1); a = (V[:, 2] - Q[d, 2]) / r; g = np.sin(np.arctan2(V[:, 2] - Q[d, 2], V[:, 0] - Q[d, 0]) + t[d] / r * 0.5 + seed)
    C = mix(mix(np.tile(srgb(ROOT), (len(V), 1)), ROOTL, smoothstep(0.1, 0.9, a)), ROOTD, np.maximum(smoothstep(0.75, 0.95, g) * 0.8, smoothstep(-0.3, -0.95, a) * 0.8)); tint(k, name, outward((V, F)), C, bone, surface="wood")


def add_ropes(k, body, whole):
    """The ropes of root as the picture has them: over the shoulder, round the breast both ways and crossed on the belly, about
    the sack's neck, and over the sack behind."""
    def laid(tree, pts, r, lift=0.35):
        d = Pic.A * 0.9848 - np.array([0, 0, 0.1736]); L = []
        for x, _, y in spline([(m_(x), 0, y) for x, y in pts], per=8):
            h = tree.ray_cast(Vector(PX.flat(x, y) - d * 2), Vector(d))
            if h[0] is not None: L.append(np.array(h[0]) - d * r * lift)
        return L
    c, r = np.array(SACK[7][0]), 0.097; n = unit(*(np.array(SACK[8][0]) - np.array(SACK[6][0]))); M = mi.stand(n)
    ring = lambda a0, a1, h0, h1, g=1.0: [c + np.array([math.cos(a) * r * g, math.sin(a) * r * g, h]) @ M for a, h in zip(np.linspace(a0, a1, 26), np.linspace(h0, h1, 26))]
    rope(k, "ropeneck0", ring(0, 6.6, -0.012, 0.004), 0.0145); rope(k, "ropeneck1", ring(1.8, 8.4, 0.016, 0.03, 1.02), 0.0125, seed=2)
    A = laid(whole, [(256, 372), (290, 428), (338, 484), (388, 538), (414, 590)], 0.0185); start = np.array([0.165, 0.2, 0.655]); mid = np.array([0.215, 0.08, 0.62]); rope(k, "vine0", spline([start, mid] + A[::4] + [A[-1]], per=4), 0.0185)
    rope(k, "vine1", laid(body, [(420, 628), (500, 618), (580, 592), (650, 552), (704, 506)], 0.018), 0.018, seed=1); rope(k, "vine2", laid(body, [(500, 530), (570, 548), (650, 574), (736, 612)], 0.0165, 1.0), 0.0165, seed=3)
    for i, p in enumerate(([(552, 604), (524, 622), (500, 642)], [(664, 580), (682, 598), (692, 614)], [(352, 438), (322, 440), (290, 432)])):
        rope(k, f"vine{3 + i}", laid(body if i < 2 else whole, p, 0.01, 0.6), 0.0095, seed=i)
    # behind: two ropes that cross on the sack and run on round the flanks
    S = np.array([p for p, _ in SACK]); Rr = [r for _, r in SACK]
    for j, s in enumerate((1, -1)):
        L = []
        for t in np.linspace(0, 1, 15):
            h = 0.27 + 0.3 * (t if s > 0 else 1 - t); q = np.array([np.interp(h, S[:, 2], S[:, i]) for i in range(3)]); g = float(np.interp(h, S[:, 2], Rr)) * 1.04 + 0.008; a = math.radians(205 - 230 * t); L.append(q + np.array([math.cos(a) * g, math.sin(a) * g, 0]))
        rope(k, f"ropeback{j}", L, 0.0145, seed=j)


# ==== colour ========================================================================================================================
def skin(F):
    def colour(P, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; q = F.back(P); near = lambda c, d=0.1: np.linalg.norm(C - srgb(c), axis=1) < d; mud, foot, white = near(MUD), near(FOOT, 0.02) & (z < 0.09), near(WHITE, 0.35)
        hd = smoothstep(1.7, 1.5, np.linalg.norm(q * (0.85, 0.85, 1.0), axis=1)) * (z > 0.45); coat = ~mud & ~foot & ~white; a = np.degrees(np.arctan2(np.abs(x), -(y + 0.0)))
        inner = np.hypot(x / 1.17, y) < np.interp(z, [0.0, 0.05, 0.15, 0.24, 0.34, 0.44], [0.18, 0.215, 0.3, 0.3, 0.29, 0.26]); leak = mud & inner & (z < 0.45); C = np.where(leak[:, None], srgb(COAT), C); mud = mud & ~leak; coat = coat | leak
        C = mix(C, SHADE, coat * np.maximum(smoothstep(0.16, 0.07, z), 0.55 * smoothstep(0.1, 0.24, y)) * 0.85)
        trunk = np.hypot(x / 1.17, y) < np.interp(z, [0.04, 0.085, 0.15, 0.24, 0.34, 0.44, 0.53, 0.6], [0.2, 0.25, 0.283, 0.293, 0.279, 0.247, 0.222, 0.19])
        edge = np.interp(z, [0.03, 0.05, 0.09, 0.16, 0.24, 0.34, 0.43, 0.5], [8, 20, 32, 39, 40, 37, 31, 26]); m = trunk * coat * smoothstep(1.6, -1.6, a - edge) * (z < 0.62) * (y < 0)
        C = mix(C, BLACK, m); C = mix(C, BLACKD, m * smoothstep(0.17, 0.08, z)); C = mix(C, BLACKD, m * smoothstep(0.42, 0.5, z))
        # the cheeks in shadow beneath, the white run up to the nose
        w = np.min([np.linalg.norm((q - CHEEK[0] * (s, 1, 1)) / CHEEK[1], axis=1) for s in (1, -1)], axis=0); low = smoothstep(-0.78, -1.02, q[:, 2]) * hd; C = mix(C, WHITED, white * low * 0.95)
        up = hd * smoothstep(0.03, -0.03, q[:, 2] + 0.18 + 0.9 * np.abs(np.abs(q[:, 0]) - 0.1)) * (np.abs(q[:, 0]) < 0.34) * (q[:, 1] < -0.95); C = mix(C, WHITE, up)
        for s in (1, -1): C = mix(C, SHADE, coat * hd * smoothstep(0.09, 0.0, np.abs(q[:, 2] - 0.02 - 0.62 * np.maximum(q[:, 0] * s - 0.16, 0) - 0.1)) * (q[:, 0] * s > 0.1) * (q[:, 0] * s < 0.5) * (q[:, 1] < -0.6) * 0.6)
        for s, (a0, ax) in ((1, MUDLINE["R"]), (-1, MUDLINE["L"])):                              # the crust's edge, in lobes, and spatters above it
            v = P - a0; l = v @ ax; o = v - l[:, None] * ax; r = np.linalg.norm(o, axis=1); u = unit(*np.cross(ax, (0, 0, 1.0))); t = np.arctan2(o @ np.cross(ax, u), o @ u); e = -0.012 + 0.017 * np.sin(t * 4 + 1) + 0.011 * np.sin(t * 7 + 2) + 0.006 * np.sin(t * 13)
            own = coat & ~inner & (r < 0.125) & (x * s > 0.17); m = own * smoothstep(-0.003, 0.003, l - e); C = mix(C, MUD, m); mud = mud | (m > 0.5); C = mix(C, MUDD, own * smoothstep(0.006, 0.002, np.abs(l - e - 0.001)) * 0.8)
            for t1, l1, g in ((0.6, -0.055, 0.012), (1.7, -0.06, 0.008), (2.5, -0.05, 0.011), (-0.4, -0.05, 0.009), (-1.6, -0.058, 0.011), (-2.6, -0.052, 0.009)): C = mix(C, MUD, own * smoothstep(0.002, -0.002, np.hypot((np.angle(np.exp(1j * (t - t1)))) * r, l - l1) - g))
        # dried earth: dark in its cracks, rust where it is thin
        n1 = np.sin(x * 41 + 1.3) * np.sin(y * 37 + z * 21) + 0.6 * np.sin(z * 63 + x * 29); C = mix(C, MUDO, mud * smoothstep(0.62, 0.8, n1) * 0.9); C = mix(C, MUDD, mud * smoothstep(-0.55, -0.85, n1) * 0.7)
        return C
    return colour


EYE = [(-1.0, -0.34), (-0.72, 0.02), (-0.1, 0.4), (0.5, 0.74), (0.95, 0.78), (1.04, 0.1), (0.78, -0.6), (0.15, -0.92), (-0.55, -0.82)]


def scowl(u, v):
    c = np.tile(srgb("#2B1210"), (len(u), 1)); c[np.hypot((u - 0.05) / 0.62, (v + 0.58) / 0.36) < 1] = srgb(IRIS); c[np.hypot((u - 0.02) / 0.4, (v + 0.12) / 0.46) < 1] = srgb("#140605")
    c[np.hypot((u + 0.2) / 0.27, (v - 0.06) / 0.28) < 1] = (0.97, 0.97, 0.97)
    return c


def harciogre(src, out, pal=BURLAP, hoard=grain):
    k = Kit(src, coat="fur")
    add_trunk(k); body = Fur(k, VOXEL, SMOOTH, 1).tree; add_limbs(k); limbs = Fur(k, VOXEL, SMOOTH, 1).tree
    F = head_frame(k); add_head(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    add_face(k, F, tree); sack(k, pal); hoard(k, pal); add_ropes(k, body, limbs)
    k.weigh = ct.hold
    follow(k, lambda: build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.027), ("vine",))
    lu.eyes(k, F, (0.375, -0.94, 0.195), (0.36, -0.92, 0.12), (0.2, 0.175), EYE, scowl, COAT, INK, rim=INK, rimwide=1.14, line=0.2, lift=0.005)
    k.export(out)


if __name__ == "__main__":
    harciogre(*args())
