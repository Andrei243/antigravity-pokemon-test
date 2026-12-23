# Castorel (Carpathia No. 10149) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/castorel.py -- <the export's Castorel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10149-Castorel.jpg) and its brief (CP-dex-3b-river-and-caves-more.md,
# 149): a beaver kit as round as a pear, sitting up and gnawing: a branch held across its mouth in both hands, bitten pale
# where two bright orange teeth stand on it; a great soft head with no neck, wide earnest eyes, a teal nose over a paler
# muzzle; a pale belly between haunches that are great ovals, webbed teal feet, a flush of teal scales on the flank, and a
# scaled paddle of a tail that lifts behind it.
#
# The beavers' parts are here for castoroi.py (sibling("castorel")): beaver (a head) with its teeth and mouth, web_foot,
# paddle, scales.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

nv = sibling("nevastel")
ly, lu, ie, mu, Pic = nv.ly, nv.lu, nv.ie, nv.mu, nv.Pic
Fur, Frame, loft, lick, mix, tint, build, tuft = nv.Fur, nv.Frame, nv.loft, nv.lick, nv.mix, nv.tint, nv.build, nv.tuft

COAT, COATD, BELLY, MUZZLE, LINE = "#AB5542", "#8A4034", "#C0745D", "#C67B64", "#5F2822"
TEAL, TEALL, TEALD, NOSE, INK = "#275661", "#45828B", "#17393F", "#234B56", "#141B20"
TOOTH, TOOTHD, MOUTH, WOOD, WOODL, WOODD, BITE = "#FF8A1C", "#D9640A", "#431E24", "#85603F", "#A67E54", "#573B28", "#EBC793"


# ==== the beavers' parts =========================================================================================================
def paddle(k, name, P, N, wide, thick, colours, bone="tail", rows=7, cols=4, nu=80, nv_=49, share=None, line=0.12):
    """A beaver's tail: a flat blade along P that looks N, wide its half width along it, covered in scales that lap toward
    its end. colours: ground, light, the lines between, the rim."""
    ground, light, dark, rim = (srgb(c) for c in colours); U = 1 - (1 - np.linspace(0, 1, nu)) ** 1.5; S = spline(P, n=401)[np.round(U * 400).astype(int)]; T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = unit(*N)
    B = np.cross(T, N); B /= np.linalg.norm(B, axis=1, keepdims=True); M = np.cross(B, T); Q = spline([(w, i, 0) for i, w in enumerate(wide)], per=12); W = np.interp(U, np.linspace(0, 1, len(Q)), Q[:, 0]) * np.sqrt(np.maximum(1 - (np.maximum(U - 0.7, 0) / 0.3) ** 2, 0.0004))
    vv = np.sin(np.linspace(-1, 1, nv_) * math.pi / 2); u, v = np.meshgrid(U, vv, indexing="ij"); h = thick * np.sqrt(np.maximum(1 - v ** 2, 0)) ** 0.7 * (0.35 + 0.65 * np.minimum(1, (1 - U)[:, None] * 6) ** 0.5)
    mid = S[:, None] + B[:, None] * (W[:, None] * v)[..., None]; V = np.vstack([(mid + M[:, None] * h[..., None] / 2).reshape(-1, 3), (mid - M[:, None] * h[..., None] / 2).reshape(-1, 3)]); o = nu * nv_; i = lambda a, b: a * nv_ + b; F = []
    for a in range(nu - 1):
        for b in range(nv_ - 1):
            F += [[i(a, b), i(a + 1, b), i(a + 1, b + 1), i(a, b + 1)], [o + i(a, b), o + i(a, b + 1), o + i(a + 1, b + 1), o + i(a + 1, b)]]
        F += [[i(a, 0), o + i(a, 0), o + i(a + 1, 0), i(a + 1, 0)], [i(a, nv_ - 1), i(a + 1, nv_ - 1), o + i(a + 1, nv_ - 1), o + i(a, nv_ - 1)]]
    for b in range(nv_ - 1):
        F += [[i(0, b), i(0, b + 1), o + i(0, b + 1), o + i(0, b)], [i(nu - 1, b), o + i(nu - 1, b), o + i(nu - 1, b + 1), i(nu - 1, b + 1)]]
    # scales: discs in staggered rows, each lying over the one after it; the line is its rim
    wv = v * (W / W.max())[:, None] * cols / 2; a = u * rows; best = np.full(u.shape, 9.0); done = np.zeros(u.shape, bool); tone = np.zeros(u.shape)
    for r in range(-1, rows + 2):
        off = 0.5 * (r % 2); c = np.round(wv - off) + off; d = np.hypot((wv - c) / 0.56, (a - r) / 1.12); hit = (d < 1) & (a >= r - 0.02) & ~done; best[hit] = 1 - d[hit]; tone[hit] = np.clip((a - r)[hit], 0, 1); done |= hit
    C = ground[None, None] + (light - ground)[None, None] * (0.75 * smoothstep(0.9, 0.1, tone))[..., None]
    C = C + (dark - C) * smoothstep(line * 1.3, line * 0.5, best)[..., None]; e = np.minimum(1 - np.abs(v), (1 - u) * 1.6)
    C = C + (rim - C) * smoothstep(0.13, 0.05, e)[..., None]; C = C * (0.72 + 0.28 * smoothstep(0.0, 0.3, u))[..., None]; C = C.reshape(-1, 3)
    tint(k, name, outward((V, F)), np.vstack([C, C]), bone, share=share, surface="scales")


def root(k, P, r):
    """The furred stump a paddle grows from: along the paddle's own line, into its first third."""
    k.add("stump", tube([P[0], P[1], P[1] * 0.45 + P[2] * 0.55], [r, r * 0.84, r * 0.4], seg=20), COAT, "tail")


def web_foot(k, tag, c, yaw, w, l, h, colour, line, bone, toes=4, claws=None, spread=44):
    """A webbed foot flat on the ground, its heel under c: toes that fan out ahead, the web drawn in between them."""
    a = math.radians(yaw); fw, sd, up = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0]), np.array([0, 0, 1.0]); c = np.array(c, float)
    A = np.radians(np.linspace(-spread, spread, toes)); q = 8 * (toes - 1) + 1; th = np.linspace(A[0], A[-1], q); near = np.abs(th[:, None] - A[None]).min(1) / (A[1] - A[0]) * 2
    reach = lambda t: l * (1 - 0.1 * np.abs(t) / A[-1]); place = lambda t, r: c + fw * reach(t) * r * math.cos(t) + sd * reach(t) * r * math.sin(t) * w
    V, F = [], []; R = np.linspace(0.06, 1, 9)
    for r in R:
        for t, n in zip(th, near):
            V.append(place(t, r * (1 - 0.17 * n ** 1.5 * r ** 2)) + up * h * (0.86 - 0.5 * r) * (1 - 0.32 * n * r))
    m = len(R); o = len(V); V += [np.array([p[0], p[1], 0.0]) for p in V]; i = lambda x, y: x * q + y
    for x in range(m - 1):
        for y in range(q - 1):
            F += [[i(x, y), i(x + 1, y), i(x + 1, y + 1), i(x, y + 1)], [o + i(x, y), o + i(x, y + 1), o + i(x + 1, y + 1), o + i(x + 1, y)]]
        F += [[i(x, 0), o + i(x, 0), o + i(x + 1, 0), i(x + 1, 0)], [i(x, q - 1), i(x + 1, q - 1), o + i(x + 1, q - 1), o + i(x, q - 1)]]
    for y in range(q - 1):
        F += [[i(0, y), i(0, y + 1), o + i(0, y + 1), o + i(0, y)], [i(m - 1, y), o + i(m - 1, y), o + i(m - 1, y + 1), i(m - 1, y + 1)]]
    k.add(f"web{tag}", outward((np.array(V), F)), colour, bone)
    k.add(f"heel{tag}", ell(c + up * h * 0.5, (l * 0.3, l * 0.3, h * 0.56)), colour, bone)
    for j, t in enumerate(A):
        k.add(f"webtoe{tag}{j}", tube([place(t, 0.2) + up * h * 0.6, place(t, 0.62) + up * h * 0.48, place(t, 0.93) + up * h * 0.3], [h * 0.34, h * 0.31, h * 0.28], seg=12, per=4), colour, bone)
        if claws:
            d = unit(*(place(t, 1) - place(t, 0.8))); b = place(t, 0.97) + up * h * 0.34; L = l * 0.2
            k.add(f"claw{tag}{j}", lick([b - d * L * 0.3, b + d * L * 0.4 + up * h * 0.02, b + d * L * 0.85 - up * h * 0.12, b + d * L * 1.1 - up * h * 0.3], [h * 0.2, h * 0.2, h * 0.13, 0.001], np.cross(d, up), 0.85), claws, bone, fuse=False, surface="shell")
    for j, t in enumerate((A[1:] + A[:-1]) / 2):
        P = [place(t, r) + up * (h * (0.86 - 0.5 * r) * (1 - 0.32 * r) + 0.0015) for r in (0.5, 0.68, 0.8)]; k.add(f"fold{tag}{j}", tube(P, [h * 0.03, h * 0.08, h * 0.04], seg=6, per=3), line, bone, fuse=False)


def beaver(F, coat, pale, muzzle=1.0, jowl=1.0, top=1.0, snout=1.0):
    """A beaver's head, half its width about 1: a high round skull with cheeks that hang broad and low, a short muzzle of two
    round lobes, a chin under the teeth."""
    F.add("skull", ell((0, 0.06, 0.08), (0.95, 0.95, 0.86 * top)), coat)
    F.add("cheek", ell((0.46 * jowl, -0.12, -0.34), (0.56, 0.72, 0.5)), coat, both=True)
    F.add("lobe", ell((0.2 * muzzle, -0.84 * snout, -0.27), (0.29 * muzzle, 0.29, 0.25 * muzzle)), pale, both=True)
    F.add("bridge", tube([(0, -0.6, 0.02), (0, -0.96 * snout, -0.06)], [0.26 * muzzle, 0.2 * muzzle], seg=16), coat)
    F.add("chin", ell((0, -0.74 * snout, -0.66), (0.3 * muzzle, 0.3, 0.17)), pale)


def nose(F, colour, light, c=(0, -1.2, -0.05), r=(0.18, 0.11, 0.13)):
    d = lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1); c = np.array(c)
    F.add("nose", outward(ell(c, r, sub=3, deform=d)), colour, fuse=False, surface="skin")
    F.add("noselight", outward(ell(c + (0.0, -r[1] * 0.62, r[2] * 0.5), (r[0] * 0.55, r[1] * 0.45, r[2] * 0.26), sub=2)), light, fuse=False, surface="skin")


def teeth(F, c, w, h, d, colour, dark):
    """Two chisels side by side from c down, w both across, bent back a little, a dark line between."""
    c = np.array(c, float)
    U = np.linspace(0, 2 * math.pi, 16, endpoint=False); sg = lambda x: np.sign(x) * np.abs(x) ** 0.62
    for s in (1, -1):
        V, Q = [], []; a = w / 4 - 0.006
        for z, g, y, t in ((0.04, 0.9, 0.0, 1.0), (-0.3, 0.97, -0.035, 1.0), (-0.62, 1.0, -0.04, 0.95), (-0.85, 0.98, -0.025, 0.8), (-0.96, 0.9, 0.0, 0.6), (-1.0, 0.72, 0.02, 0.35)):
            V += [c + (s * w / 4 + sg(math.cos(u)) * a * g, d * 0.5 + y + sg(math.sin(u)) * d * 0.5 * t, z * h) for u in U]
        for r in range(5):
            Q += [[r * 16 + i, r * 16 + (i + 1) % 16, (r + 1) * 16 + (i + 1) % 16, (r + 1) * 16 + i] for i in range(16)]
        Q += [list(range(15, -1, -1)), [80 + i for i in range(16)]]; F.add(f"tooth{s}", outward((np.array(V), Q)), colour, fuse=False, surface="shell")
    F.add("toothroot", hull([c + (x, y, z) for x in (-w * 0.47, w * 0.47) for y in (-0.012, d * 0.5) for z in (0.05, -h * 0.1)]), dark, fuse=False, surface="shell")


def scales(k, tree, pic, name, c, rows, r, colour, bone, thick=0.14, sides=(1, -1)):
    """A patch of a few bold scales on the flank, each the lower edge of one, on both sides: c is its middle in the body's own
    frame, rows how many stand in each row from the top down, r half a scale's width."""
    c = np.array(c, float); az = math.atan2(c[0], -c[1]); far = math.hypot(c[0], c[1]); z0 = c[2] + r * 1.15 * (len(rows) - 1) / 2
    for s in sides:
        for i, (n, off) in enumerate(rows):
            for j in range(n):
                x0 = (j - (n - 1) / 2 + off) * r * 2.15; L = []
                for t in np.linspace(-1, 1, 7):
                    a = az + (x0 + t * r) / far; z = z0 - i * r * 1.15 - r * 0.72 * math.sqrt(max(0, 1 - t * t * 0.96)); o = pic.T(math.sin(a) * s, -math.cos(a), 0) ; h = tree.ray_cast(Vector(np.array([0, 0, z]) + o * 1.5), Vector(-o))
                    if h[0] is not None:
                        L.append(np.array(h[0]))
                if len(L) == 7 and max(np.linalg.norm(L[q + 1] - L[q]) for q in range(6)) < r * 1.1:
                    k.add(f"{name}{'RL'[s < 0]}{i}{j}", tube(L, [r * thick * g for g in (0.4, 0.9, 1.2, 1.3, 1.2, 0.9, 0.4)], seg=6, per=2), colour, bone.format(s="RL"[s < 0]), fuse=False)


# ==== Castorel ===================================================================================================================
# Skeleton: body (0, 0, 0.2), head (0, -0.02, 0.32), arms (+-0.11, -0.06, 0.27), legs (+-0.08, -0.01, 0.1), tail (0, 0.12, 0.08).
VOXEL, SMOOTH, ARM = 0.0054, 3, 0.35
PX = Pic(0.00079, 470, 846, yaw=-4)
BOUGH = [(192, 450, -0.196), (244, 441, -0.2), (300, 431, -0.2), (362, 432, -0.2), (425, 440, -0.198), (478, 446, -0.194)]



def add_body(k):
    m = PX.mid_
    k.add("seat", ell(m(514, 722), (0.138, 0.13, 0.096), rot=(0, 0, PX.yaw)), COAT, "body")
    rows = [(m(510, 700), 0.143, 0.137, 0.138), (m(505, 655), 0.151, 0.146, 0.146), (m(500, 590), 0.153, 0.146, 0.144), (m(492, 510), 0.143, 0.132, 0.134), (m(476, 440), 0.132, 0.122, 0.126), (m(462, 390), 0.126, 0.118, 0.12)]
    nv.body(k, "trunk", PX, rows, COAT, seg=52)
    # haunches, webbed feet: the near one under it, the far one ahead
    for s, side, c, q, f in ((1, "R", m(588, 700, 0.112), (0.062, 0.1, 0.08), (0.11, -0.035, 12)), (-1, "L", m(352, 712, -0.1), (0.058, 0.092, 0.082), (-0.1, -0.062, -22))):
        k.add(f"haunch{side}", ell(c, q, rot=(-8, 0, PX.yaw + 6 * s)), COAT, f"leg{side}")
        g = PX.T(f[0], f[1], 0.0); k.add(f"shin{side}", tube([c + (0, 0, -0.03), g + (0, 0, 0.05)], [0.056, 0.046], seg=18), COAT, f"leg{side}")
        web_foot(k, side, g, f[2] + PX.yaw, 0.92, 0.112, 0.042, TEAL, TEALD, f"leg{side}")
    # arms: fat and short, elbows down, both hands up at the branch
    for s, side, P in ((1, "R", [m(575, 478, 0.1), m(568, 508, 0.128), PX.ahead(520, 528, -0.125), PX.ahead(462, 474, -0.178)]), (-1, "L", [m(352, 476, -0.1), PX.ahead(286, 508, -0.055), PX.ahead(276, 504, -0.12), PX.ahead(290, 462, -0.18)])):
        k.add(f"arm{side}", tube(P, [0.046, 0.05, 0.045, 0.027], seg=20, per=8), COAT, f"arm{side}")
    line = spline([PX.ahead(*p) for p in BOUGH], n=61); T = np.gradient(line, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for side, px, fr in (("R", 440, 1), ("L", 287, -1)):
        j = int(np.argmin(np.abs(PX.seen(line)[0] - px))); grip(k, side, line[j], T[j], 0.0165)


def grip(k, side, p, d, r):
    """A small hand round the branch at p, which runs along d: the palm behind and under it, four fingers over the top."""
    n = np.array([0, -1.0, 0]); n = unit(*(n - d * (n @ d))); up = np.cross(d, n); up = up if up[2] > 0 else -up; c = p - up * r * 1.1 + n * -r * 0.7
    k.add(f"palm{side}", ell(c, (0.0265, 0.0265, 0.0265), deform=lambda V: V @ np.stack([d * 1.12, n * 0.9, up * 0.95])), COAT, f"arm{side}")
    for i, x in enumerate((-1.0, -0.34, 0.34, 1.0)):
        o = p + d * x * 0.0262; P = [o - n * r * 1.35 + up * r * 0.1, o - n * r * 0.6 + up * r * 1.25, o + n * r * 0.5 + up * r * 1.3, o + n * r * 1.35 + up * r * 0.35]
        k.add(f"finger{side}{i}", tube(P, [0.0088, 0.0092, 0.0092, 0.008], seg=12, per=4), COAT, f"arm{side}")


def head_frame(k):
    return Frame(k, PX.mid_(448, 336), 0.134, yaw=9, pitch=10, roll=0)



def add_bough(k):
    """The branch: a crooked stick with a fork at one end, sawn faces pale, and a hollow gnawed under the teeth."""
    P = [PX.ahead(*p) for p in BOUGH]; V, F = tube(P, [0.0125, 0.0145, 0.014, 0.014, 0.0145, 0.0135], seg=14, per=9); x, _ = PX.seen(V)
    C = mix(np.tile(srgb(WOOD), (len(V), 1)), WOODD, smoothstep(0.2, 0.9, np.abs(np.sin(V @ np.array([14, 160, 210.0]) + 0.6 * np.sin(V[:, 0] * 60)))) * 0.55); C = mix(C, WOODL, smoothstep(0.003, 0.011, V[:, 2] - np.interp(x, [p[0] for p in BOUGH], [p[2] for p in P])) * 0.6)
    g = smoothstep(37, 27, np.abs(x - 350) + 5 * np.sin(V[:, 2] * 700)); C = mix(C, BITE, g); mid = np.stack([np.interp(x, [p[0] for p in BOUGH], [q[i] for q in P]) for i in range(3)], 1); V = mid + (V - mid) * (1 - 0.2 * g)[:, None]
    for e in (0, -1):
        C = mix(C, BITE, (np.linalg.norm(V - P[e], axis=1) < 0.0142) * (np.abs(V - P[e]) @ unit(*(P[1] - P[0])) > 0.004))
    tint(k, "bough", outward((V, F)), C, "head", surface="wood")
    a, b = PX.ahead(248, 438, -0.2), PX.ahead(212, 398, -0.198); k.add("fork", outward(tube([a, (a + b) / 2 + (0.002, 0, 0.0), b], [0.0095, 0.009, 0.0085], seg=10, per=4)), WOOD, "head", fuse=False, surface="wood")
    line = spline([PX.ahead(*p) for p in BOUGH], n=61); T = np.gradient(line, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = 0.0165
    for side, px in (("R", 440), ("L", 287)):                                               # the gaps between the fingers
        j = int(np.argmin(np.abs(PX.seen(line)[0] - px))); p, t = line[j], T[j]; n = np.array([0, -1.0, 0]); n = unit(*(n - t * (n @ t))); up = np.cross(t, n); up = up if up[2] > 0 else -up
        for i, x in enumerate((-0.67, 0.0, 0.67)):
            o = p + t * x * 0.0262; k.add(f"gap{side}{i}", tube([o - n * r * 0.5 + up * r * 1.72, o + n * r * 0.55 + up * r * 1.72, o + n * r * 1.35 + up * r * 1.05, o + n * r * 1.72 + up * r * 0.35], [0.0008, 0.0021, 0.0021, 0.0008], seg=6, per=4), LINE, "head", fuse=False)
    d = unit(*(b - a)); k.add("forkend", outward(ell(b + d * 0.006, (0.0082, 0.0082, 0.0082), sub=2)), BITE, "head", fuse=False, surface="wood")


def ears(k, F, places, size, coat, lining):
    for s, side in ((1, "R"), (-1, "L")):
        x, y, z = places; c = F.at((x * s, y, z)); n = F.way((0.3 * s, -1, 0.1)); o = F.way((s, 0.1, 0.8)); o = unit(*(o - n * (o @ n))); w = np.cross(n, o); r = size * F.g
        k.add(f"ear{side}", ell(c, (1, 1, 1), deform=lambda V: V * (r, r * 0.45, r * 1.04) @ np.stack([w, n, o])), coat, "head")
        k.__dict__.setdefault("earins", []).append((c + o * r * 0.06, n, r * 0.62, o, lining))


def flush(P, c, r):
    """A soft patch about c (and its twin on the other side), r across."""
    q = np.stack([np.abs(P[:, 0]) - c[0], P[:, 1] - c[1], (P[:, 2] - c[2]) * 0.8], 1); return smoothstep(1.0, 0.5, np.linalg.norm(q, axis=1) / r)


def skin(F):
    def colour(P, C):
        q = PX.own(P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; h = F.back(P); hd = inside(np.linalg.norm(h * (0.85, 0.85, 0.9), axis=1) - 1.05, 0.05)
        return mix(C, "#3E7A80", 0.95 * flush(q, (0.14, 0.03, 0.16), 0.088) * (1 - hd) * (z > 0.045))
    return colour


def wide(u, v):
    """Earnest: a pale round eye, a great dark iris teal below, a wide glint high toward the nose."""
    c = np.tile(srgb("#F2F6F4"), (len(u), 1)); e = np.hypot((u + 0.12) / 0.78, (v + 0.02) / 0.86)
    c[e < 1] = srgb("#0F2A33"); c[(e < 0.86) & (v < -0.2)] = srgb("#2F6270"); c[np.hypot((u + 0.1) / 0.36, (v + 0.06) / 0.42) < 1] = srgb("#0B1A20")
    c[np.hypot((u + 0.3) / 0.25, (v - 0.36) / 0.27) < 1] = (0.98, 0.98, 0.98)
    return c


def gape(u, v):
    c = np.tile(srgb(MOUTH), (len(u), 1)); return c


def castorel(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k); beaver(F, COAT, MUZZLE); ears(k, F, (0.86, 0.06, 0.62), 0.215, COAT, COATD)
    for s in (1, -1):                                                                      # the cheeks' ragged edge
        for i, (x, y, z, L) in enumerate(((0.9, -0.06, -0.12, 0.3), (0.9, -0.05, -0.36, 0.3), (0.76, -0.06, -0.6, 0.26))):
            tuft(k, f"cheekpoint{s}{i}", F.at((x * s, y, z)), F.way((0.55 * s, 0.35, -1)), L * F.g, 0.13 * F.g, COAT, "head", F.way((s, 0, 0.2)), f=0.7)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    nose(F, NOSE, "#5F97A2")
    for c, n, r, o, col in k.__dict__.pop("earins"):
        k.decal(c, n, (r, r * 1.05), col, up=o, eps=0.0016, rings=5, segs=28)
    V, C = ie.strip(tree, F, [(-0.3, -0.36), (0, -0.4), (0.34, -0.33)], [(-0.3, -0.38), (0, -0.62), (0.34, -0.35)], gape, n=33, m=9, lift=0.02); tint(k, "gape", V, C, "head")
    ie.mouth(F, tree, INK, r=0.02, split=0.1, line=((0.0, -0.36), (0.14, -0.43), (0.3, -0.38), (0.4, -0.29)))
    teeth(F, (0, -1.37, -0.39), 0.32, 0.27, 0.16, TOOTH, TOOTHD)
    add_bough(k)
    tail = [PX.flat(x, y, a) for x, y, a in ((570, 750, 0.04), (640, 742, 0.1), (716, 716, 0.115), (790, 676, 0.12), (850, 636, 0.12), (893, 600, 0.12))]
    root(k, tail, 0.046); paddle(k, "tail", tail, -Pic.A * 0.8 + (0, 0, 0.6), [0.03, 0.037, 0.045, 0.054, 0.061, 0.064, 0.064, 0.064], 0.032, (TEAL, TEALL, TEALD, TEALD))
    scales(k, tree, PX, "scale", (0.15, 0.015, 0.17), [(1, 0.3), (2, 0.2), (3, 0.0), (2, 0.3)], 0.0165, "#5FA3A8", "leg{s}")
    k.paint(lambda P: smoothstep(0.006, -0.006, np.hypot(PX.own(P)[:, 0] / 0.112, (PX.own(P)[:, 2] - 0.155) / 0.128) * 0.1 - 0.1) * smoothstep(0.0, -0.02, PX.own(P)[:, 1] + 0.01), BELLY, on=("trunk",))
    for s in (1, -1):
        P = [ie.cast(tree, F, x * s, z) for x, z in ((0.36, 0.44), (0.46, 0.5), (0.57, 0.48))]; k.add(f"brow{s}", tube(P, [0.02 * F.g, 0.045 * F.g, 0.025 * F.g], seg=8, per=4), LINE, "head", fuse=False)
    share_arms(k)
    build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.026)
    lu.eyes(k, F, (0.47, -0.82, 0.16), (0.46, -0.88, 0.08), (0.185, 0.21), ie.ROUND, wide, COAT, INK, rim=INK, rimwide=1.12, line=0.17, lift=0.004)
    k.export(out)


def share_arms(k):
    """The branch is in its mouth: the hands go with the head, the shoulders with the body and a little of their own swing."""
    line = spline([PX.ahead(*p) for p in BOUGH], n=31)
    def weigh(P, W, bi):
        W = W.copy(); near = np.array([np.linalg.norm(p - line, axis=1).min() for p in P]); t = smoothstep(0.125, 0.045, near)
        for s in "RL":
            a = bi[f"arm{s}"]; w = W[:, a].copy(); W[:, bi["head"]] += w * t; W[:, a] = w * (1 - t) * ARM; W[:, bi["body"]] += w * (1 - t) * (1 - ARM)
        return W
    k.weigh = weigh


if __name__ == "__main__":
    castorel(*args())
