# Serpel (Carpathia No. 10170, Water) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/serpel.py -- <the export's Serpel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10170-Serpel.jpg) and its brief (CP-dex-4, "170"): a grass snake of
# the water meadows: one smooth body that rises from loose coils in a great U, goes over a hump and lies round behind it and
# out again before it to a finned tail tip; olive with dark checks along the back, a pale belly that shows all up the inside
# of the neck; a round-headed, round-eyed face in near profile, a pale jaw, a forked tongue, two webbed ears and a low frill
# of clear water-green down the nape and over the hump. The drops of water flying off its tail are left out.
#
# The picture is laid on the plane the game's front camera sees (it faces left, as there), its lying coils set into the depth
# behind and before that plane and the hinder ones lifted a little, since that camera looks along the ground where the
# picture looks down on it. The body is a loose tube with its own colours, hung bone by bone along the export's chain
# (chain): where one coil passes another they stay two. Drawn a unit high and made to the skeleton's size at the end.
# serpoaica.py calls snake(src, out, great=True): the same body, the adder's face and fins.
# Both are drawn in for the game's square cell (drawn_in, grown_in) and swayed about half as far by the chain (stilled).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, polygon, outward, hull, sibling, args

b = sibling("stimara")
SEEN, CAM, UPZ, Cord, veil = b.SEEN, b.CAM, b.UPZ, b.Cord, b.veil
ramp, mix, loft, tint, build, surface_of, steady, lay_eyes, Frame = b.ramp, b.mix, b.loft, b.tint, b.build, b.surface_of, b.steady, b.lay_eyes, b.Frame
at_size = sibling("speleurs").at_size

YOUNG = dict(skin="#8B9150", deep="#6F7540", belly="#E2DFA6", bellylow="#C3BA86", seam="#A79C6C", check="#33372A", jaw="#E6E3B0",
             fin="#8FC4BB", finlit="#C4E6DF", findark="#6E9A94", vein="#5E9089", ink="#1C1D16", tongue="#453B3C", mouth="#4A3A3E")
GROWN = dict(skin="#878D50", deep="#6B7040", belly="#E3DE86", bellylow="#C0B66E", seam="#8D834C", check="#2F3225", jaw="#E6E08A",
             fin="#77BDB4", finlit="#AEE2D9", findark="#4E8983", vein="#66724A", ink="#1A1B14", tongue="#43373A", mouth="#58444A")


OFF = (0.012, -0.03)                                                                          # what brings its box over the skeleton's middle


def at(px, py, e=0.0):
    """A place of the picture (1024 across) as the front camera sees it, e toward it; the ground is at 722 down."""
    return SEEN((px - 512) / 800 + OFF[0], (722 - py) / 800, e + OFF[1])


def low(x, z, e=0.0):
    """The same with its height off the ground (px)."""
    return at(x, 722 - z, e)


# the body from the tip of its tail to its head: across the picture, height off the ground, half as thick (all px), depth
TAIL = [(452, 34, 6, 0.315), (470, 78, 13, 0.3), (522, 78, 18, 0.275), (592, 50, 23, 0.262), (680, 42, 29, 0.27), (760, 42, 35, 0.262)]
TAILGREAT = [(566, 36, 6, 0.3), (500, 50, 12, 0.315), (455, 104, 15, 0.305), (492, 142, 18, 0.28), (560, 116, 22, 0.262), (640, 68, 27, 0.262), (735, 44, 33, 0.262)]
REST = [(806, 45, 39, 0.205), (826, 53, 41, 0.12), (798, 62, 42, 0.04), (735, 70, 43, 0.0), (650, 75, 44, -0.02), (560, 78, 45, -0.035), (470, 80, 45, -0.05), (380, 80, 45, -0.062), (290, 81, 45, -0.062), (228, 88, 44, -0.08),
        (206, 103, 44, -0.135), (232, 122, 45, -0.2), (308, 136, 46, -0.245), (400, 140, 47, -0.258), (490, 132, 48, -0.258), (580, 116, 49, -0.245), (655, 112, 50, -0.2), (706, 150, 50, -0.135), (730, 212, 49, -0.07), (715, 270, 50, -0.025),
        (656, 299, 51, 0.01), (597, 276, 53, 0.03), (554, 216, 55, 0.05), (521, 150, 55, 0.07), (486, 88, 54, 0.087), (434, 56, 54, 0.097), (376, 68, 53, 0.1), (338, 116, 52, 0.1), (338, 180, 49, 0.1), (368, 244, 47, 0.1), (406, 300, 45, 0.107), (433, 356, 45, 0.115),
        (440, 408, 44, 0.125), (424, 452, 43, 0.14), (388, 474, 38, 0.155)]


NARROW, NECK, LEAN, HUMP, YOUNG_OFF, STILL = 0.81, 80.0, 24.0, 25.0, (0.004, -0.03), 0.52


GROWN_IN = (0.91, 48.0, 16.0, 14.0); GROWN_OFF, GROWN_STILL = (0.008, -0.03), 0.48


def drawn_in(x, z, neck, shape=None):
    """The young one's body as the game's square cell bears it, whose idle sways the head a third of the way across: its coils
    drawn in toward its middle, its hump a little higher, its neck taller and set back over them. A place of the picture (px
    across, px off the ground), on the neck or not."""
    narrow, tall, lean, hump = shape or (NARROW, NECK, LEAN, HUMP); q = (z - 56) / 418.0 if neck else 0.0
    return 505 + (x - 505) * narrow + lean * q, z + (tall * q if neck else hump * float(smoothstep(90, 300, z)))


def grown_in(i, x, z):
    """The same for a point of the grown one's line by its number: the curl of its tail, about the middle, stays as it is."""
    return (x, z) if i < 5 else drawn_in(x, z, i >= len(TAILGREAT) + 25, GROWN_IN)


def carried(spec, o):
    """Rays of a fin of the grown one moved with the stretch of the body each stands on, at their own length."""
    P = np.array([p[:2] for p in TAILGREAT + REST], float); Q = np.array([grown_in(i, *p) for i, p in enumerate(P)]); n = np.arange(len(P)); out_ = []
    for q, x, z, d in spec:
        dx, dz = (float(np.interp(q + o, n, Q[:, c] - P[:, c])) for c in (0, 1)); out_.append((q + o, x + dx, z - dz, d))
    return out_


def chain(cord, joints):
    """Where along the line each bone of the export's chain (tail to head) takes hold: in the chain's own order, each as near
    its joint as the order and an even spread let it."""
    K = np.linspace(cord.k[0], cord.k[-1], 121); P = np.array([cord.at(q)[0] for q in K]); n = len(joints); even = np.linspace(4, 116, n)
    cost = np.array([((P - j) ** 2).sum(1) + 0.5 * ((np.arange(121) - e) / 120.0) ** 2 for (_, j), e in zip(joints, even)])
    best, back = cost[0].copy(), []
    for i in range(1, n):
        o = np.full(121, np.inf); w = np.zeros(121, int); m, a = np.inf, 0
        for q in range(4, 121):                                                               # at least a thirtieth of the line apart
            if best[q - 4] < m: m, a = best[q - 4], q - 4
            o[q], w[q] = m + cost[i][q], a
        best = o; back.append(w)
    q = int(best.argmin()); out_ = [q]
    for w in back[::-1]:
        q = int(w[q]); out_.append(q)
    return [(float(K[q]), nm) for q, (nm, _) in zip(out_[::-1], joints)]


def body(great):
    """The line with its back's ways, for the one or the other."""
    tail = TAILGREAT if great else TAIL; o = len(tail) - 6
    P = tail + REST
    P = [(*(grown_in(i, x, z) if great else drawn_in(x, z, i >= len(tail) + 25)), r, e) for i, (x, z, r, e) in enumerate(P)]
    pts = [low(x, z, e) for x, z, _, e in P]
    # (place in REST, which way its back looks: to the picture's right, up, toward the camera)
    up = {0: (-0.6, 1, 0.1), 1.5: (0, 1, 0.1), 19.6: (0, 1, 0.1), 21.0: (0.1, 0.8, -0.8), 22.2: (0.7, 0.1, -0.8), 23.2: (1, 0.05, 0.05), 24.6: (1, 0.2, 0.25), 26.0: (0.1, 1, 0.22), 27.4: (-0.8, 0.7, 0.2), 28.6: (-1, 0.45, 0.15),
          30.0: (-0.5, 1, 0.0), 31.2: (0.1, 1, -0.25), 32.6: (0.8, 0.8, -0.45), 34.0: (1, 0.25, -0.52), 38.0: (1, 0.05, -0.5), 39.6: (0.9, 0.7, -0.35), 41: (0.5, 1, -0.2)}
    if great: up = {0: (0, -1, 0.15), 1.0: (-0.4, -1, 0.15), 2.0: (-1, 0.1, 0.15), 2.9: (-0.5, 1, 0.15), 4.2: (0.1, 1, 0.1), **{q + o: v for q, v in up.items() if q > 2}}
    return Cord(pts, [r / 800 for _, _, r, _ in P], {q: SEEN(*v) for q, v in up.items()}, [], n=361), o


def hide(k, cord, c, belly=64):
    """The body's own skin: olive over, pale below with a clean edge between."""
    B = 180.0 - belly; A = np.array([0, 24, 48, 72, 93, B - 1.6, B + 1.6, 140, 160]); A = np.concatenate([A, [180], -A[:0:-1]]); m = len(A)
    i = np.unique(np.linspace(0, cord.n - 1, 212).astype(int)); n = len(i)
    a = np.radians(A); V = cord.C[i][:, None] + cord.R[i][:, None, None] * (cord.U[i][:, None] * np.cos(a)[None, :, None] + cord.S[i][:, None] * np.sin(a)[None, :, None])
    V = np.vstack([V.reshape(-1, 3), cord.C[0] - cord.T[0] * cord.R[0], cord.C[-1] + cord.T[-1] * cord.R[-1] * 0.3])
    F = [[u * m + v, u * m + (v + 1) % m, (u + 1) * m + (v + 1) % m, (u + 1) * m + v] for u in range(n - 1) for v in range(m)]
    F += [[n * m, (v + 1) % m, v] for v in range(m)] + [[n * m + 1, (n - 1) * m + v, (n - 1) * m + (v + 1) % m] for v in range(m)]
    col = ramp(np.abs(A), [(0, c["skin"]), (60, c["skin"]), (B - 1.6, c["deep"]), (B + 1.6, c["bellylow"]), (142, c["belly"]), (180, c["belly"])])
    C = np.vstack([np.tile(col, (n, 1)), col[:1], col[:1]]); w = cord.share(np.append(np.repeat(cord.k[i], m), [cord.k[0], cord.k[-1]]))
    tint(k, "hide", outward((V, F)), C, "head", share=lambda V: w, surface="scales")


def checks(k, cord, c, a, z, seed, big=0.05):
    """The dark checks: great blocks across the back, a row of lesser ones between them down each flank, a few below."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cord.C, axis=0), axis=1))]); rs = np.random.RandomState(seed)
    place = lambda q: float(np.interp(q, s, cord.k)); s0, s1 = np.interp([a, z], cord.k, s)
    th = np.linspace(0, 2 * math.pi, 16, endpoint=False); ro = (np.abs(np.cos(th)) ** 5 + np.abs(np.sin(th)) ** 5) ** (-1 / 5.0)
    V, F, K = [], [], []
    def tile(q, ang, l, w):
        """One check: q along the line, ang round it, half as long and as wide as it is (w along the skin)."""
        t0 = len(V); sk = 0.18 * (rs.rand() - 0.5)
        for f, h in ((0, 0.0034), (0.6, 0.0034), (0.9, 0.0028), (1.03, -0.0022)):
            for t, r in ((0, 0),) if f == 0 else zip(th, ro):
                x, y = f * r * math.cos(t) * l, f * r * math.sin(t) * w
                kk = place(q + x + y * sk); rad = cord.at(kk)[4]; V.append(cord.on(kk, ang + math.degrees(y / rad), h)[0]); K.append(kk)
        F.extend([[t0, t0 + 1 + j, t0 + 1 + (j + 1) % 16] for j in range(16)])
        F.extend([[t0 + 1 + 16 * g + j, t0 + 17 + 16 * g + j, t0 + 17 + 16 * g + (j + 1) % 16, t0 + 1 + 16 * g + (j + 1) % 16] for g in range(2) for j in range(16)])
    q = s0; n = 0
    while q < s1:
        rad = cord.at(place(q))[4]; g = rad / 0.06; j = lambda e: 1 + e * (rs.rand() - 0.5)
        tile(q, 6 * (rs.rand() - 0.5), 0.0245 * g ** 0.6 * j(0.2), 0.031 * g * j(0.15))
        for sd in (1, -1):
            tile(q + 0.039 * g ** 0.6 * j(0.1), sd * 52 * j(0.08), 0.0165 * g ** 0.6 * j(0.3), 0.0155 * g * j(0.25))
            if n % 2 == 0: tile(q + 0.004, sd * 84 * j(0.06), 0.0125 * g ** 0.6 * j(0.3), 0.0115 * g * j(0.3))
        q += 0.083 * g ** 0.6; n += 1
    V = np.array(V); w = cord.share(np.array(K)); C = np.tile(srgb(c["check"]), (len(V), 1))
    # each check's faces look outward
    N = np.array([np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) for f in F]); m = np.array([V[f].mean(0) for f in F]); o = m - cord.C[cord.near(m)[0]]
    F = [f if (nn @ oo) > 0 else f[::-1] for f, nn, oo in zip(F, N, o)]
    tint(k, "checks", (V, F), C, "head", share=lambda V: w, surface="scales")


def stilled(k, share, bone="body"):
    """Every point given a share of the chain's first bone: the chain's yaws add up toward the head, and this takes as much of
    the sway off all of it alike."""
    import bpy
    for o in bpy.data.objects:
        if o.type != "MESH" or not len(o.data.vertices) or "head" not in o.vertex_groups: continue
        g = o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone); at_ = {}
        for v in o.data.vertices:
            t = sum(q.weight for q in v.groups) or 1.0; own = 0.0
            for q in v.groups:
                if q.group == g.index: own = q.weight / t
                q.weight = q.weight / t * (1 - share)
            at_[v.index] = own * (1 - share) + share
        for i, w in at_.items(): g.add([i], w, "REPLACE")


class Face:
    """The head's frame, and places on it from the enlarged picture (3 to 1): put(x, y, side) is where the picture has that
    place for a point so far to the side, seen by the front camera."""

    def __init__(self, c, ox, oy, yaw, pitch):
        self.h = Frame(c, yaw=yaw, pitch=pitch); self.ox, self.oy = ox, oy
        R = np.array([0.853, 0.522, 0]); self.A = np.array([[R @ self.h.M[:, 1], R @ self.h.M[:, 2]], [self.h.M[2, 1], self.h.M[2, 2]]]); self.R = R

    def own(self, x, y, side=0.0):
        want = np.array([(self.ox + x / 3 - 512) / 800 + OFF[0], (722 - self.oy - y / 3) / 800]); p = self.h((side, 0, 0))
        q = np.linalg.solve(self.A, want - (self.R @ p, p[2])); return np.array((side, q[0], q[1]))

    def put(self, x, y, side=0.0):
        return self.h(self.own(x, y, side))


def skin_at(f, tree, p, lift=0.0, side=1):
    """The skin beside a place of the head's own measure, straight in from its side."""
    o, d = f.h((0.3 * side, p[1], p[2])), f.h.way((-side, 0, 0)); q = tree.ray_cast(Vector(o), Vector(d))[0]
    return (np.array(q) if q is not None else f.h((0.02 * side, p[1], p[2]))) - d * lift


def ears(k, f, c, rays, stalks, cut, side=1):
    """A webbed ear a side: its rays from the enlarged picture as (x, y, side) places, and the skin's own stalks along some."""
    for s in (1, -1):
        R = [[f.put(x, y, q) if s > 0 else f.h(f.own(x, y, q) * (-1, 1, 1)) for x, y, q in r] for r in rays]
        S, C, _ = veil(R, (c["findark"], c["fin"], c["finlit"], c["vein"]), cut=cut, valley=None, thick=0.02, nq=12, fold=0.12)
        tint(k, f"ear{s}", S, C, "head", surface="skin")
        for i, (r, *P) in enumerate(stalks):
            P = [f.put(x, y, q) if s > 0 else f.h(f.own(x, y, q) * (-1, 1, 1)) for x, y, q in P]; n = len(P)
            S, t, _ = b.tress(P, [r, r * 0.8, r * 0.5, 0.0014][:n - 1] + [0.0014], f.h.way((1, 0, 0)), 0.8, seg=9)
            tint(k, f"stalk{s}{i}", S, ramp(t, [(0, c["skin"]), (0.6, c["skin"]), (1, c["deep"])]), "head", surface="scales")


def forked(k, f, c, P, fork, r):
    """The tongue: a flat strap through P and its two points."""
    X = f.h.way((1, 0, 0)); P = [f.put(*p) for p in P]
    tint(k, "tongue", *((lambda S, t, _: (S, ramp(t, [(0, c["mouth"]), (0.4, c["tongue"]), (1, c["tongue"])])))(*b.tress(P, [r, r, r * 0.95, r * 0.85], X, 0.5, seg=9))), "head", surface="skin")
    for i, F in enumerate(fork):
        S, t, _ = b.tress([P[-1] - (P[-1] - P[-2]) * 0.12] + [f.put(*p) for p in F], [r * 0.6, r * 0.6, 0.001], X, 0.6, seg=8)
        tint(k, f"fork{i}", S, np.tile(srgb(c["tongue"]), (len(S[0]), 1)), "head", surface="skin")


def round_eye(u, v):
    """Dark, with a brown ring and a glint: a young snake's."""
    c = np.tile(srgb("#6E675A"), (len(u), 1)); c[v < -0.45] = srgb("#8A8272")
    c[np.hypot(u / 0.58, (v - 0.04) / 0.72) < 1] = srgb("#20211A"); c[np.hypot((u + 0.3) / 0.26, (v - 0.42) / 0.26) < 1] = srgb("#FFFFFF")
    return c


DISC = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]


def young_head(k, c, cord):
    hx, hz = drawn_in(330, 460, True); f = Face(at(hx, 722 - hz, 0.17), 200 + hx - 330, 140 - (hz - 460), -28, -17); h = f.h
    k.add("skull", h.put(loft([((0, y, z), w, lo, hi) for y, w, z, lo, hi in ((-0.166, 0.023, -0.028, 0.02, 0.015), (-0.15, 0.036, -0.027, 0.037, 0.024), (-0.12, 0.043, -0.02, 0.055, 0.035), (-0.082, 0.052, -0.01, 0.07, 0.05), (-0.04, 0.069, 0, 0.084, 0.067), (0.005, 0.079, 0, 0.08, 0.071), (0.05, 0.078, 0, 0.068, 0.067), (0.095, 0.066, 0, 0.055, 0.056), (0.132, 0.05, 0, 0.05, 0.044))], UPZ, sq=2.2, seg=26)), c["skin"], "head")
    for s in (1, -1):
        eye = f.own(357, 408, 0.062) * (s, 1, 1)
        k.add(f"socket{s}", h.put(ell(eye + (-0.004 * s, 0.004, 0.0), (0.026, 0.034, 0.034))), c["skin"], "head")
        k.add(f"brow{s}", h.put(tube([eye + (0.004 * s, -0.036, 0.016), eye + (0.012 * s, -0.006, 0.034), eye + (0.006 * s, 0.034, 0.022)], [0.008, 0.0125, 0.008], seg=10)), c["skin"], "head")
        k.add(f"cheek{s}", h.put(ell(f.own(500, 455, 0.05) * (s, 1, 1), (0.028, 0.046, 0.034))), c["skin"], "head")
        k.add(f"nose{s}", h.put(ell(f.own(135, 520, 0.024) * (s, 1, 1), (0.014, 0.018, 0.015))), c["skin"], "head")
    lip = [(76, 566, 0.0), (112, 586, 0.025), (170, 596, 0.041), (250, 584, 0.046), (330, 562, 0.05), (410, 524, 0.056), (462, 476, 0.06), (550, 434, 0.06)]
    J = np.array([f.own(*p) for p in lip])[:, 1:] + (0, 0.0125)
    def jaw(P):
        q = (P - h.c) @ h.M; o = np.argsort(J[:, 0]); y, z = q[:, 1], q[:, 2]
        return inside(z - np.interp(y, J[o, 0], J[o, 1]) + 0.002, 0.0018) * (y < J[:, 0].max() + 0.02)
    k.paint(jaw, c["jaw"], on=[p for a in (1, -1) for p in (f"cheek{a}", f"nose{a}")] + ["skull"])
    tree = surface_of(k, 0.0062, 4)
    for s in (1, -1):
        L = spline([(0, y, z) for y, z in J], n=26)
        k.add(f"lips{s}", outward(tube([skin_at(f, tree, p, 0.0, s) for p in L], np.interp(np.linspace(0, 1, 26), [0, 0.1, 0.72, 0.8, 0.9, 1], [0.0014, 0.0026, 0.0028, 0.0052, 0.0046, 0.001]), seg=7, per=1)), c["ink"], "head", fuse=False)
        N = [f.own(x, y, 0.03) for x, y in ((130, 545), (138, 530), (158, 522))]
        k.add(f"nostril{s}", outward(tube([skin_at(f, tree, p, 0.0006, s) for p in N], [0.0022, 0.0042, 0.0018], seg=8, per=3)), c["ink"], "head", fuse=False)
    sq = [(0.86, 0.96), (0.96, 0.8), (1.0, 0.0), (0.92, -0.85), (0.8, -0.96), (0, -1), (-0.85, -0.92), (-0.96, -0.8), (-1, 0), (-0.93, 0.83), (-0.8, 0.95), (0, 1)]
    for i, (x, y, X, w, l) in enumerate(((272, 285, 0.034, 0.0165, 0.0155), (398, 246, 0.03, 0.013, 0.0125), (474, 362, 0.07, 0.013, 0.0115), (548, 350, 0.07, 0.01, 0.0115))):      # the first checks, on its crown and behind its eye
        for s in (1, -1):
            p = f.own(x, y, X) * (s, 1, 1); d = unit(*(p - (0, p[1] + 0.01, 0.0))); hit = tree.ray_cast(Vector(h(p + d * 0.1)), Vector(-h.way(d)))[0]
            k.decal(np.array(hit) if hit else h(p), h.way(d), (w, l), c["check"], up=h.way((0, -1, 0)), eps=0.0028, rings=5, segs=24, outline=polygon(sq))
    for i, y in enumerate((0.052, 0.1)):
        hit = tree.ray_cast(Vector(h((0, y, 0.3))), Vector(-h.way((0, 0, 1))))[0]
        k.decal(np.array(hit) if hit else h((0, y, 0.07)), h.way((0, 0.15, 1)), (0.03, 0.017), c["check"], up=h.way((0, -1, 0)), eps=0.0028, rings=6, segs=24, outline=polygon(sq))
    ears(k, f, c, [[(500, 258, 0.055), (560, 180, 0.085), (650, 105, 0.115), (765, 84, 0.138)], [(530, 268, 0.062), (620, 222, 0.094), (700, 205, 0.12), (795, 225, 0.142)], [(560, 290, 0.064), (620, 325, 0.086), (675, 350, 0.106), (738, 378, 0.122)]],
         [(0.0165, (450, 262, 0.045), (555, 185, 0.084), (650, 103, 0.115), (755, 80, 0.136))], (0.16, 0.22))
    forked(k, f, c, [(130, 578, 0.0), (92, 590, 0.0), (74, 616, 0.0), (66, 642, 0.0)], [[(54, 666, -0.004), (45, 696, -0.01)], [(72, 670, 0.006), (82, 708, 0.012)]], 0.0095)
    return f, (357, 408, 0.062), (0.0285, 0.0285), DISC, round_eye, (0.9, -0.34, 0.16)


def snake(src, out, great=False):
    global OFF
    c = GROWN if great else YOUNG; size = 0.9 if great else 0.43
    OFF = GROWN_OFF if great else YOUNG_OFF
    k = Kit(src, coat="scales"); cord, o = body(great)
    chainbones = [n for n in ["body"] + [f"seg{i}" for i in range(1, 14)] + ["head"] if n in k.bones]
    joint = lambda n: np.array(k.arm.matrix_world @ k.arm.data.bones[n].head_local)
    cord.stops = chain(cord, [(n, joint(n) / size) for n in chainbones])
    print("DBG chain", [(n, round(q, 1)) for q, n in cord.stops])
    f, ew, half, outline, look, en = (sibling("serpoaica").grown_head if great else young_head)(k, c, cord)
    hide(k, cord, c); checks(k, cord, c, 2.4 + o, len(TAIL) + len(REST) + o - 1.9, 10171 if great else 10170)
    if great: cord.plates(k, None, "bar", 7.0, len(TAIL) + len(REST) + o - 1.7, 74, [(0, c["belly"]), (0.7, c["belly"]), (1, c["seam"])], half=63.5, lift=0.0052, bow=0.2, surface="scales")
    pal = (c["findark"], c["fin"], c["finlit"], c["vein"])
    fin = lambda nm, spec, **kw: b.add_fin(k, nm, carried(spec, o), pal, cord=cord, place=at, **kw)
    if great:
        sibling("serpoaica").fins(k, c, cord, fin)
    else:
        on_neck = lambda x, z, _: low(*drawn_in(x, 722 - z, True)); on_hump = lambda x, z, _: low(*drawn_in(x, 722 - z, False))
        fin = lambda nm, spec, **kw: b.add_fin(k, nm, [(q, x, z, d) for q, x, z, d in spec], pal, cord=cord, **kw)
        fin("nape", [(39.4, 472, 262, 0), (38.4, 502, 304, 0), (37.5, 517, 358, 0), (36.5, 496, 392, 0), (35.2, 466, 442, 0)], place=on_neck, cut=0.12, valley=None, thick=0.018, nq=8)
        fin("frill", [(29.4, 494, 528, 0), (28.6, 500, 442, 0), (27.6, 556, 392, 0), (26.9, 602, 356, 0), (25.8, 698, 340, 0), (25.1, 738, 384, 0), (24.4, 748, 424, 0)], place=on_hump, cut=0.16, valley=None, thick=0.018, nq=8)
        T = lambda x, z, e=0.0: low(drawn_in(452, 34, False)[0] + x - 452, z, 0.315 + e); tip = [T(456, 52), T(452, 36), T(460, 40)]
        S, C, _ = veil([[tip[0], T(440, 74), T(432, 92), T(438, 108)], [tip[1], T(436, 52), T(424, 48), T(418, 44)], [tip[1], T(446, 24), T(446, 12), T(452, 3)], [tip[1], T(466, 24, 0.01), T(492, 12, 0.015), T(536, 14, 0.02)], [tip[2], T(478, 40, 0.01), T(488, 42, 0.012), T(496, 46, 0.014)]],
                       pal, cut=(0.35, 0.3, 0.4, 0.35), valley=None, thick=0.02, nq=9)
        w = cord.share(np.zeros(len(S[0]))); tint(k, "tailfin", S, C, "body", share=lambda V: w, surface="skin")
    build(k, voxel=0.0062, smooth=4, band=0.004, wband=0.02)
    E = []
    for s in (1, -1):
        n = f.h.way(np.array(en) * (s, 1, 1)); E.append((steady(k, f.h(f.own(*ew) * (s, 1, 1)), n, reach=0.0025), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, half, outline, look, c["skin"], c["ink"], up=f.h.way((0, 0, 1)), rimwide=1.2, shut=1.0, line=0.2, rings=26, segs=72))
    stilled(k, GROWN_STILL if great else STILL)
    at_size(k, size); k.export(out)


if __name__ == "__main__":
    snake(*args())
