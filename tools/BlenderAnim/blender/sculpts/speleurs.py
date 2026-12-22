# Speleurs (Carpathia No. 10163) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/speleurs.py -- <the export's Speleurs.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10163-Speleurs.jpg) and its brief (CP-dex-3b, 163): a cave-bear
# cub just woken from a very long sleep. A great domed head, two fifths of its height, hung low on thick short legs with
# broad paws; brows drawn up in the middle over half-shut eyes with bags under them, a pale muzzle, a small open pout;
# stone-grey fur that ends in points at the cheeks, the throat, the belly and behind the legs; and over its shoulders
# and back a mantle of flowstone, cream and beige, heaped in blocks along the ridge and run down its flanks in drips.
#
# The three bears' frame is here; pesterurs.py and ursabrun.py take it through sibling("speleurs"): bear_head, bear_ear,
# bear_foot, at_size, crease_line (a mouth or a fold laid on the skin), Mantle (a sheet of stone poured over a back), fleck and
# the coat's falls about a bear's legs (leg_fur). The coat itself is lupling.py's Fur, whose falls lie on the skin.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Matrix, Vector
from sculptkit import Kit, ell, tube, torus, hull, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

lu = sibling("lupling")
mu, f_ = lu.mu, lu.f_
loft, mix, limb, lick, Fur, Frame = lu.loft, lu.mix, lu.limb, lu.lick, lu.Fur, lu.Frame

FUR, SHADE, DEEP, PALE, PALE2 = "#9B9386", "#7E756B", "#6A6159", "#B8B0A2", "#9A8D83"
NOSE, INK, MOUTH, LINE = "#46403A", "#241F1C", "#3C302D", "#544B44"
EARIN, CLAW, WHITE = "#6C635B", "#BDB6A8", "#DDD9CA"
STONE, STONE2, BEIGE, UMBER = "#D3CFC1", "#E0DDD0", "#BCA996", "#8F7E6E"


# ==== the frame of the three bears ================================================================================================
def bear_ear(k, F, at, r, colour, lining, hair=None, turn=0.5, tilt=0.12, thick=0.42):
    """Round ears, cupped, lined dark, each on its own bone, with two locks of hair over the lining's inner edge."""
    for s, side in ((1, "R"), (-1, "L")):
        c = np.array(at) * (s, 1, 1); n = unit(turn * s, -1, tilt); up = unit(0.28 * s, 0.1, 1); x = unit(*np.cross(up, n)) * s
        F.add(f"ear{side}", ell((0, 0, 0), (1, 1, 1), sub=3), colour, bone=f"ear{side}")
        p = k.parts[-1]; V = ell((0, 0, 0), (r, r * thick, r * 1.04), sub=3)[0]
        M = np.stack([x * s, -n, up], 1); p["V"] = (c + V @ M.T) * F.g @ F.M.T + F.c
        F.add(f"earrim{side}", torus(c + n * r * 0.18, n, r * 0.84, r * 0.27, seg=26, rseg=10), colour, bone=f"ear{side}")
        F.add(f"earroot{side}", ell(c - up * r * 0.75, (r * 0.85, r * 0.7, r * 0.6), sub=3), colour, bone="head")
        k.decal(F.at(c + n * r * 0.1 + up * r * 0.04), F.way(n), (r * 0.72 * F.g, r * 0.76 * F.g), lining, up=F.way(up), eps=0.0022, rings=6, segs=36)
        if hair:
            for i, (a, b, L) in enumerate(((-0.66, -0.42, 1.0), (-0.42, -0.74, 0.95))):
                q = c + x * a * r + up * b * r + n * r * 0.24; d = unit(*(x * 0.75 + up * (0.55 - 0.5 * i)))
                F.add(f"earhair{side}{i}", lick([q - d * r * 0.2, q + d * r * L * 0.4, q + d * r * L * 0.8, q + d * r * L * 1.15], [r * 0.2, r * 0.22, r * 0.13, 0.003], n, 0.4), hair, bone=f"ear{side}", fuse=False)


def crease_line(fur, name, pts, radii, colour, bone="head", sink=0.35, way=None):
    """A dark line laid on the skin through places near it: a mouth, a fold under an eye, a wrinkle. way: the skin is asked
    from there (for a line on a muzzle whose nearest skin may be elsewhere)."""
    P = []
    for p in spline(pts, per=5):
        if way is None:
            q, n = fur.near(p)
        else:
            w = unit(*way); h = fur.tree.ray_cast(Vector(p + w * 0.2), Vector(-w)); q, n = (np.array(h[0]), np.array(h[1])) if h[0] is not None else fur.near(p)
        P.append((q, n))
    m = len(P); R = np.interp(np.linspace(0, len(radii) - 1, m), np.arange(len(radii)), radii)
    fur.k.add(name, outward(tube([q + n * r * (1 - 2 * sink) for (q, n), r in zip(P, R)], R, seg=7, per=1)), colour, bone, fuse=False, surface="skin")


def bear_foot(k, tag, c, w, l, h, colour, line, bone, yaw=0.0, toes=4, claws=None, claw=(0.24, 0.095), droop=0.5):
    """A bear's broad paw flat on the ground at c (under the wrist): a deep pad, toes in a low arch parted by creases, and
    claws: their colour; claw: their length against l and their root's half width against w."""
    a = math.radians(yaw); fw, sd = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0]); c = np.array(c, float); up = np.array([0, 0, 1.0])
    k.add(f"paw{tag}", ell(c + fw * l * 0.04 + up * h * 0.5, (w * 0.5, l * 0.48, h * 0.53), rot=(0, 0, yaw)), colour, bone)
    T = (np.arange(toes) - (toes - 1) / 2) / (toes - 1) * 0.76
    for i, t in enumerate(T):
        q = c + sd * t * w + fw * l * (0.4 - 0.55 * t * t) + up * h * 0.47
        k.add(f"pawtoe{tag}{i}", ell(q, (w * 0.62 / toes, l * 0.2, h * (0.45 - 0.16 * abs(t))), rot=(0, 0, yaw - 12 * t)), colour, bone)
        if claws:
            d = unit(*(fw + sd * t * 0.35 - up * 0.08)); b = q + d * l * 0.13 + up * h * 0.06; L = l * claw[0]; r = w * claw[1]
            P = [b - d * L * 0.3, b + d * L * 0.25 + up * L * 0.02, b + d * L * 0.66 - up * L * 0.17 * droop * 2, b + d * L * 0.95 - up * L * droop]
            P = [np.array([*p[:2], max(p[2], g)]) for p, g in zip(P, (r, r * 0.9, r * 0.5, 0.0015))]
            k.add(f"claw{tag}{i}", lick(P, [r, r * 1.0, r * 0.68, 0.0012], sd, 0.82), claws, bone, fuse=False, surface="shell")
    for i in range(toes - 1):
        t = (T[i] + T[i + 1]) / 2
        q0, q1 = (c + sd * t * w + fw * l * (e - 0.6 * t * t) for e in (0.2, 0.56))
        k.add(f"crease{tag}{i}", tube([q0 + up * h * 0.92, (q0 + q1) / 2 + fw * l * 0.07 + up * h * 0.82, q1 + fw * l * 0.015 + up * h * 0.32], [w * 0.006, w * 0.013, w * 0.009], seg=6, per=3), line, bone, fuse=False)


def bear_head(k, F, coat, pale, nose, cheek=1.0, dome=1.0, muzzle=1.0, nose_r=0.27, nose_at=(-1.66, -0.13), open_=False):
    """The head's fused masses in its own measures: skull, a forehead that rises steep, cheeks wide with fur, and a muzzle
    that leaves the face between the eyes and drops to a blunt end; the nose loose on it."""
    F.add("skull", ell((0, 0.0, 0.02), (1.0, 0.95, 0.94)), coat)
    F.add("dome", ell((0, -0.34, 0.4), (0.74, 0.55, 0.5 * dome)), coat)
    F.add("cheek", ell((0.52, -0.1, -0.36), (0.62 * cheek, 0.74, 0.58)), coat, both=True)
    F.add("chin", ell((0, -0.35, -0.62), (0.62, 0.62, 0.36)), coat)
    m = muzzle
    F.add("muzzle", loft([((0, -0.42, -0.02), 0.5, 0.52, 0.34), ((0, -0.82, -0.17), 0.45, 0.46, 0.33), ((0, -0.42 - 0.8 * m, -0.29), 0.4, 0.38, 0.28), ((0, -0.42 - 1.06 * m, -0.36), 0.34, 0.3, 0.25)], (0, 0, 1), sq=2.35), pale)
    F.add("jowl", ell((0.2, -0.42 - 0.72 * m, -0.5), (0.26, 0.36, 0.23), rot=(8, 0, 0)), pale, both=True)
    y, z = nose_at
    F.add("nose", outward(ell((0, y, z), (nose_r, nose_r * 0.62, nose_r * 0.72), sub=3, deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), nose, fuse=False, surface="skin")
    F.add("noselit", outward(ell((0, y - nose_r * 0.3, z + nose_r * 0.5), (nose_r * 0.55, nose_r * 0.25, nose_r * 0.14), sub=2)), mix(srgb(nose)[None], "#D8CCBE", np.array([0.4]))[0], fuse=False, surface="skin")
    for s in (1, -1):
        F.add(f"nostril{s}", outward(ell((0.42 * nose_r * s, y - nose_r * 0.5, z - nose_r * 0.22), (nose_r * 0.2, nose_r * 0.14, nose_r * 0.17), sub=2)), INK, fuse=False, surface="skin")


def leg_fur(fur, s, side, fore, hind, L, w, colour, bones=("leg", "hind")):
    """The points of fur behind a foreleg and a hind leg: fore and hind are each (a place in the limb's middle, from, to:
    degrees round it from straight back toward the outer side)."""
    for tag, lines, bone in (("f", fore, bones[0]), ("h", hind, bones[1])):
        for j, (o, a0, a1) in enumerate(lines):
            fall_round(fur, f"legfur{tag}{side}{j}", s, o, a0, a1, max(4, round((a1 - a0) / 22)) + j % 2, L, w, colour, f"{bone}{side}")


def fall_round(fur, name, s, o, a0, a1, teeth, L, root, colour, bone, down=(0, 0.12, -1), spread=0.3, reach=0.155, bury_=True, per=6, **kw):
    """One fall of fur round a limb whose middle is at o on the side s, from a0 to a1 degrees (0 straight back, + outward):
    its root comes out of the skin along a line that wanders and its ends run out, so that no hem shows. Where the skin
    is further off than reach it is another limb's or the trunk's, and the fall stops short of it."""
    o = np.array(o, float) * (s, 1, 1); line, ways = [], []; sh = np.sin(np.linspace(0.12, math.pi - 0.12, 9)) ** 0.6
    far = lambda a: (fur.tree.ray_cast(Vector(o), Vector((math.sin(math.radians(a)) * s, math.cos(math.radians(a)), 0)))[3] or 9) > reach
    ok = [a for a in np.arange(a0, a1 + 1, 3.0) if not far(a)]; teeth = max(3, round(teeth * len(ok) * 3 / (a1 - a0 + 3)))
    if len(ok) < 9:
        return
    A = np.linspace(ok[0], ok[-1], 9)
    for i, a in enumerate(np.radians(A)):
        d = np.array([math.sin(a) * s, math.cos(a), 0]); q = o + (0, 0, 0.005 * math.sin(i * 2.4 + o[2] * 90)); h = fur.tree.ray_cast(Vector(q), Vector(d))[0]
        line.append(np.array(h) if h is not None else q + d * 0.1); ways.append(d * spread + np.array(down, float))
    kw = dict(dict(flick=0.16, lift=0.002, thick=0.0035, wild=0.35, ridge=0.2, sway=0.22), **kw)
    fur.tier(name, line, ways, teeth, (L * sh).tolist(), (root * sh).tolist(), colour, bone, per=per, **kw)
    if bury_:
        bury(fur, teeth, per=per)


def bury(fur, teeth, sinks=(0.016, 0.009, 0.0035), m=7, per=6):
    """The fall just laid comes out of the skin at a slant: its first rows go down into it, so that no hem shows."""
    V = fur.k.parts[-1]["V"]; n = teeth * per + 1
    if len(V) == 2 * n * m:
        G = V.reshape(2, n, m, 3)
        for a, d in enumerate(sinks):
            N = np.array([fur.near(p)[1] for p in G[:, :, a].mean(0)]); G[:, :, a] -= N[None] * d
        fur.k.parts[-1]["V"] = G.reshape(-1, 3)


def at_size(k, size):
    """Everything built so far made size times as large about the ground under its middle, as the last thing before the
    export: a sculpt keeps the measures it was drawn in, whatever the size of the game's skeleton."""
    import bpy
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.data.transform(Matrix.Scale(size, 4)); o.data.update()
    P = k.points(); print("KIT: at size", size, "height", round(float(P[:, 2].max()), 3), "width", round(float(np.ptp(P[:, 0])), 3), "length", round(float(np.ptp(P[:, 1])), 3), "lowest", round(float(P[:, 2].min()), 3))


class Mantle:
    """
    Stone poured over a back: one sheet that follows the skin from a ragged end behind the head to one over the rump, its
    edges running down the flanks in drips, thick where it is heaped and rounded over at its rim. Places on it are (y, a):
    a the degrees round the trunk from straight up, + toward the right, as seen from its axis at height zc(y). For a trunk
    that is not level zc gives (a place on the axis, the way up from it) and y runs along the axis.
    """

    def __init__(self, tree, y0, y1, zc, edge, drips, thick, heaps, seed, girth=0.24, rim=0.03, n=150, m=60, front=None, back=None, blocks=(46, 0.02, 0.35), high=62):
        """edge: (ys, degrees) down the right and the left; drips: (side, y, how far down in degrees, half width in y);
        heaps: (y, a, radius, height); front, back: how the ends bulge with a (degrees) in y; blocks: how many the heaped
        part, down to high degrees, is split into, how unlike in height, how steeply their tops tilt."""
        rs = np.random.RandomState(seed); self.rs, self.girth, self.zc, self.tree = rs, girth, zc, tree
        Y = np.linspace(y0, y1, n); lim = []
        for sd, (ys, de) in zip((1, -1), edge):
            e = np.interp(Y, ys, de)
            for s, y, d, w in drips:
                if s == sd:
                    e = np.maximum(e, np.interp(Y, ys, de) + d * np.maximum(1 - np.abs(Y - y) / w, 0) ** 1.45 - 0.0)
            e = e + 2.2 * np.sin(Y * 170 + sd) + 1.6 * np.sin(Y * 311 + 2 * sd)
            lim.append(e)
        U = np.linspace(-1, 1, m); A = np.where(U[None] > 0, U[None] * lim[0][:, None], U[None] * lim[1][:, None])
        YY = np.tile(Y[:, None], (1, m))
        # the ends: rows drawn in toward the middle as the sheet's corners round off
        fr = front or (lambda a: 0.0 * a); bk = back or (lambda a: 0.0 * a)
        t = (YY - y0) / (y1 - y0); YY = YY + fr(A) * (1 - t) ** 2 + bk(A) * t ** 2
        W = np.radians(A) * girth
        B = np.vstack([np.stack([YY[:, 0], W[:, 0]], 1), np.stack([YY[:, -1], W[:, -1]], 1), np.stack([YY[0], W[0]], 1), np.stack([YY[-1], W[-1]], 1)])
        Q = np.stack([YY.ravel(), W.ravel()], 1); d = np.array([np.sqrt(((B - q) ** 2).sum(1).min()) for q in Q]).reshape(n, m)
        r = np.minimum(d / rim, 1); prof = np.sqrt(np.maximum(1 - (1 - r) ** 2, 0))
        T = thick * (1 + 0.16 * np.sin(W * 95 + 3 * np.sin(YY * 24)) * np.clip(np.abs(W) / girth - 0.3, 0, 1)); H = np.zeros((n, m))
        for hy, ha, hr, hh in heaps:
            hw = math.radians(ha) * girth; dx, dw = YY - hy, W - hw; th = np.arctan2(dw, dx)
            c, ph = 5 + rs.randint(3), rs.uniform(0, 6)                                           # a block with so many faces to its foot
            facet = np.cos(((th + ph) % (2 * math.pi / c)) - math.pi / c) / math.cos(math.pi / c)
            H = np.maximum(H, hh * np.clip(1.25 * (1 - np.hypot(dx, dw) * facet / hr), 0, 1))
        # the heap split into blocks with tilted tops and creases between them
        cnt, up, steep = blocks; S0 = []
        for _ in range(4000):
            p = np.array([rs.uniform(y0, y1), rs.uniform(-1, 1) * math.radians(high + 18) * girth])
            if all(np.hypot(*(p - q)) > 0.72 * math.sqrt((y1 - y0) * 2 * math.radians(high + 18) * girth / cnt) for q in S0):
                S0.append(p)
        S0 = np.array(S0); lift = rs.uniform(-0.6, 1, len(S0)) * up; tilt = rs.uniform(-1, 1, (len(S0), 2)) * steep
        P2 = np.stack([YY + 0.006 * np.sin(W * 120), W + 0.006 * np.sin(YY * 110)], -1); D = np.linalg.norm(P2[:, :, None] - S0[None, None], axis=-1); near = np.argsort(D, axis=2)
        g1 = near[..., 0]; F1, F2 = np.take_along_axis(D, near[..., :1], 2)[..., 0], np.take_along_axis(D, near[..., 1:2], 2)[..., 0]
        crack = smoothstep(0.0, 0.016, F2 - F1); area = 1 - smoothstep(high - 14, high + 10, np.abs(A))
        B1 = lift[g1] + ((P2 - S0[g1]) * tilt[g1]).sum(-1)
        T = T + area * (B1 * crack + 0.3 * up * crack); self.crack = 1 - (1 - crack) * area
        self.T = (np.maximum(T, 0.006) + H) * prof; self.Y, self.A, self.H, self.d = YY, A, H + area * B1, d
        G = np.zeros((n, m, 3)); N = np.zeros((n, m, 3))
        for i in range(n):
            for j in range(m):
                a = math.radians(A[i, j]); o = zc(YY[i, j]); o, u = o if isinstance(o, tuple) else (np.array([0, YY[i, j], o]), np.array([0, 0, 1.0]))
                q = math.cos(a) * u + np.array([math.sin(a), 0, 0])
                h = tree.ray_cast(Vector(o + q * 0.6), Vector(-q)); G[i, j] = np.array(h[0]) if h[0] is not None else o + q * 0.05; N[i, j] = np.array(h[1]) if h[0] is not None else q
        for _ in range(3):                                                                       # the skin's own creases are poured over
            N[1:-1, 1:-1] = (N[:-2, 1:-1] + N[2:, 1:-1] + N[1:-1, :-2] + N[1:-1, 2:]) / 4
        N /= np.linalg.norm(N, axis=2, keepdims=True); S = G.copy()
        for _ in range(4):
            S[1:-1, 1:-1] = np.maximum(0, 1) * (S[:-2, 1:-1] + S[2:, 1:-1] + S[1:-1, :-2] + S[1:-1, 2:]) / 4
        out_ = np.maximum(((S - G) * N).sum(2), 0)                                                # hollows filled, nothing cut
        self.G = G + N * (self.T + out_ * prof - 0.007 * (1 - prof))[..., None]; self.N = N; self.n, self.m = n, m

    def at(self, y, a, off=0.0):
        """The place on the mantle nearest (y, a), and the way out of it."""
        i, j = np.unravel_index(np.argmin((self.Y - y) ** 2 + ((np.radians(self.A) - math.radians(a)) * self.girth) ** 2), self.Y.shape)
        return self.G[i, j] + self.N[i, j] * off, self.N[i, j]

    def put(self, k, name, bone="body", tones=(STONE, STONE2, BEIGE, UMBER), seed=2, share=0.0):
        n, m = self.n, self.m; V = self.G.reshape(-1, 3); F = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(n - 1) for j in range(m - 1)]
        Q, M = np.array(F), self.N.reshape(-1, 3)
        if (np.cross(V[Q[:, 1]] - V[Q[:, 0]], V[Q[:, 2]] - V[Q[:, 1]]) * M[Q[:, 0]]).sum() < 0:
            F = [f[::-1] for f in F]
        rs = np.random.RandomState(seed); y, w = self.Y.ravel(), np.radians(self.A.ravel()) * self.girth
        # stains that run the way the water ran: long down the flank, short along the back
        q = sum(g * np.sin(y * u + 1.4 * np.sin(w * v + p) + p) for g, u, v, p in ((1.0, 31, 21, 0.4), (0.8, 53, 33, 2.1), (0.55, 87, 40, 4.0)))
        q = q + 0.5 * np.sin(w * 26 + 2.2 * np.sin(y * 17)); H, d = self.H.ravel(), self.d.ravel()
        C = np.tile(srgb(tones[0]), (len(V), 1)); C = mix(C, tones[1], smoothstep(0.25, 0.7, H / max(H.max(), 1e-6)))
        C = mix(C, tones[2], smoothstep(0.75 + share, 0.95 + share, q)); C = mix(C, tones[3], 0.8 * smoothstep(1.75 + share, 1.9 + share, q))
        C = mix(C, tones[2], 0.75 * smoothstep(0.013, 0.004, d))                                   # and a darker lip all round
        C = mix(C, tones[3], 0.7 * smoothstep(0.45, 0.1, self.crack.ravel()))
        mu.tint(k, name, (V, F), C, bone, surface="shell")


def fleck(k, name, tree, c, look, size, colour, seed, bone="body"):
    """A chip of the same stone stuck in the coat below the mantle's edge: met on the way to c from look."""
    rs = np.random.RandomState(seed); look = unit(*look); h = tree.ray_cast(Vector(np.array(c, float) + look * 0.4), Vector(-look))
    if h[0] is None:
        return
    p, n = np.array(h[0]), np.array(h[1]); x = unit(*np.cross((0, 0, 1.0), n)); u = np.cross(n, x); P = []
    for a in np.linspace(0, 2 * math.pi, 7, endpoint=False):
        r = rs.uniform(0.75, 1.1); e = x * math.cos(a) * size * 0.55 * r + u * math.sin(a) * size * r
        P += [p + e - n * size * 0.2, p + e * 0.62 + n * size * 0.34]
    k.add(name, hull(P), colour, bone, fuse=False, surface="shell")


def stone_eye(white=WHITE, iris="#4C403A", lid=0.32, slope=-0.16, drop=0.1, size=(0.42, 0.5)):
    """A half-shut eye, u to the back of the head: a white bowl under a heavy lid whose dark edge runs along lid + slope u,
    and a dark round that hangs from it."""
    W, I, P = srgb(white), srgb(iris), srgb(INK)
    def look(u, v):
        c = np.tile(W, (len(u), 1)); r = np.hypot((u + 0.06) / size[0], (v - drop) / size[1]); c[r < 1] = I; c[r < 0.66] = P
        c[np.hypot(u - 0.1, (v - drop + 0.06)) < 0.13] = (0.96, 0.95, 0.9)
        c[v > lid + slope * u - 0.16] = P
        return c
    return look


# ==== Speleurs ======================================================================================================================
# Skeleton: body (0, 0, 0.3), head (0, -0.24, 0.4), ears (+-0.09, -0.29, 0.55), legs (+-0.13, -0.18, 0.22),
# hinds (+-0.13, 0.17, 0.22), tail (0, 0.3, 0.34). Drawn larger than that and made SIZE times as large at the end: in the
# measures below the joints stand at head (0, -0.276, 0.46), ears (+-0.103, -0.333, 0.632), legs (+-0.149, -0.207, 0.253),
# hinds (+-0.149, 0.195, 0.253), tail (0, 0.345, 0.391).
VOXEL, SMOOTH, SIZE = 0.0101, 3, 0.87


def add_body(k):
    k.add("trunk", loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in (
        (-0.2, 0.37, 0.12, 0.13, 0.16), (-0.15, 0.375, 0.18, 0.185, 0.225), (-0.06, 0.38, 0.205, 0.205, 0.25), (0.05, 0.375, 0.207, 0.2, 0.225),
        (0.13, 0.365, 0.203, 0.19, 0.195), (0.19, 0.355, 0.185, 0.175, 0.17), (0.235, 0.345, 0.15, 0.145, 0.14), (0.262, 0.34, 0.1, 0.1, 0.1), (0.275, 0.34, 0.05, 0.05, 0.05))], (0, 0, 1), sq=2.1, seg=30), FUR, "body")
    k.add("neck", loft([((0, -0.1, 0.43), 0.175, 0.16, 0.16), ((0, -0.2, 0.46), 0.165, 0.15, 0.15), ((-0.005, -0.29, 0.475), 0.14, 0.13, 0.13)], (0, 0, 1)), FUR, "head")
    for s, side, dy in ((1, "R", 0.02), (-1, "L", -0.035)):
        limb(k, f"fore{side}", s, [((0.1, -0.15, 0.4), 0.1, 0.12, 0.12), ((0.155, -0.155, 0.29), 0.108, 0.116, 0.118), ((0.178, -0.135 + dy * 0.4, 0.2), 0.097, 0.1, 0.105),
                                   ((0.182, -0.155 + dy * 0.8, 0.125), 0.09, 0.092, 0.09), ((0.183, -0.175 + dy, 0.06), 0.09, 0.088, 0.084)], FUR, f"leg{side}")
        bear_foot(k, f"f{side}", (0.187 * s, -0.2 + dy, 0), 0.2, 0.205, 0.082, FUR, LINE, f"leg{side}", yaw=8 * s, claws=CLAW)
    for s, side, dy in ((1, "R", 0.03), (-1, "L", -0.025)):
        limb(k, f"hind{side}", s, [((0.095, 0.165, 0.37), 0.1, 0.13, 0.12), ((0.15, 0.16, 0.28), 0.113, 0.13, 0.12), ((0.17, 0.135 + dy * 0.5, 0.2), 0.1, 0.104, 0.104),
                                   ((0.175, 0.16 + dy * 0.8, 0.125), 0.084, 0.084, 0.088), ((0.177, 0.175 + dy, 0.06), 0.083, 0.08, 0.08)], FUR, f"hind{side}")
        bear_foot(k, f"h{side}", (0.18 * s, 0.135 + dy, 0), 0.18, 0.19, 0.074, FUR, LINE, f"hind{side}", yaw=7 * s, claws=CLAW)
    k.add("tail", ell((0, 0.285, 0.4), (0.045, 0.05, 0.045)), FUR, "tail")


def head_frame(k):
    return Frame(k, (-0.012, -0.29, 0.478), 0.19, yaw=-24, pitch=-6, roll=-3)


def add_head(k, F):
    bear_head(k, F, FUR, PALE, NOSE, cheek=1.08, dome=1.05, muzzle=0.8, nose_r=0.27, nose_at=(-1.42, -0.18))
    # brows drawn up in the middle and down over the outer corners
    F.add("brow", tube([(0.2, -0.9, 0.36), (0.42, -0.92, 0.37), (0.68, -0.78, 0.24), (0.84, -0.56, 0.06)], [0.08, 0.135, 0.13, 0.07]), FUR, both=True)
    F.add("bag", tube([(0.3, -0.86, -0.12), (0.52, -0.83, -0.2), (0.74, -0.68, -0.1)], [0.05, 0.075, 0.05]), FUR, both=True)
    F.add("lip", tube([(-0.22, -1.1, -0.7), (0, -1.22, -0.74), (0.22, -1.1, -0.7)], [0.1, 0.12, 0.1]), PALE2)
    bear_ear(k, F, (0.74, 0.02, 0.84), 0.29, FUR, EARIN, hair=FUR)


def skin(F):
    def colour(P, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; q = F.back(P); a = np.abs(q[:, 0])
        hd = inside(np.linalg.norm(q * (0.9, 0.62, 0.95), axis=1) - 1.25, 0.05) * (q[:, 1] < 0.35)
        C = mix(C, SHADE, 0.8 * smoothstep(0.23, 0.18, z) * (z > 0.13) * smoothstep(0.11, 0.07, x) * (1 - hd))
        C = mix(C, SHADE, 0.75 * smoothstep(-0.62, -0.86, q[:, 2]) * hd)
        # the pale muzzle, to a point between the eyes; the hollows under the brows
        w = np.interp(q[:, 2], [-1.0, -0.72, -0.4, -0.05, 0.14], [0.4, 0.5, 0.46, 0.28, 0.02])
        pal = smoothstep(0.05, -0.03, a - w) * smoothstep(-0.5, -0.62, q[:, 1]) * (q[:, 2] > -1.02) * smoothstep(0.16, 0.12, q[:, 2])
        C = mix(C, FUR, hd * (1 - pal) * smoothstep(-0.95, -0.8, q[:, 2])); C = mix(C, PALE, pal * hd)
        C = mix(C, PALE2, pal * hd * smoothstep(-0.58, -0.66, q[:, 2]))
        s = np.hypot((a - 0.5) / 0.34, (q[:, 2] - 0.06 + 0.25 * (a - 0.5)) / 0.21)
        return mix(C, SHADE, 0.85 * smoothstep(1.08, 0.85, s) * (q[:, 1] < -0.4) * (1 - pal) * hd)
    return colour


def add_fur(k, F):
    fur = Fur(k, VOXEL, SMOOTH, 7); g = F.g
    at = lambda L, m: [F.at(np.array(p) * m) for p in L]
    # the cheeks: a dark fall behind, the coat's own over it
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        fur.tier(f"ruffb{side}", at([(0.95, 0.42, 0.45), (1.1, 0.42, 0.0), (1.08, 0.36, -0.42), (0.8, 0.22, -0.82), (0.35, 0.05, -1.0)], m), F.way(np.array((0.3, 1, -0.75)) * m), 11, 0.42 * g, 0.16 * g, SHADE, "head", flick=0.18, thick=0.005, wild=0.35)
        fur.tier(f"ruff{side}", at([(0.98, 0.12, 0.35), (1.1, 0.08, -0.05), (1.06, 0.02, -0.45), (0.76, -0.12, -0.84), (0.3, -0.25, -1.0)], m), F.way(np.array((0.32, 1, -0.8)) * m), 11, 0.42 * g, 0.12 * g, FUR, "head", flick=0.16, lift=0.001, thick=0.004, wild=0.35, ridge=0.1); bury(fur, 11)
        fur.tier(f"jaw{side}", at([(0.88, -0.12, -0.72), (0.66, -0.3, -0.88), (0.36, -0.45, -0.96), (0.02, -0.5, -0.99)], m), F.way(np.array((0.3, 0.6, -0.9)) * m), 7, 0.34 * g, 0.08 * g, SHADE, "head", flick=0.14, lift=0.001, thick=0.004, wild=0.35, ridge=0.1)
        leg_fur(fur, s, side, [((0.18, -0.145, 0.215), -35, 95), ((0.182, -0.155, 0.15), -50, 85)], [((0.155, 0.15, 0.29), -25, 100), ((0.172, 0.145, 0.2), -45, 95)], 0.06, 0.024, FUR)
    # the throat and the breast, the belly's edge, the tail
    front = lambda z, w: [fur.tree.ray_cast(Vector((x, -0.75, z + 1.2 * x * x)), Vector((0, 1, 0)))[0] or (x, -0.24, z) for x in np.linspace(-w, w, 7)]
    fan = [(-0.3, 0.1, -1), (0, 0.0, -1), (0.3, 0.1, -1)]
    for j, (z, w, n, L, c) in enumerate(((0.235, 0.09, 5, 0.06, SHADE), (0.275, 0.12, 7, 0.065, FUR))):
        fur.tier(f"breast{j}", front(z, w), fan, n, L, 0.03, c, "body", flick=0.16, thick=0.005)
    fur.tiers("belly", [(0.15, -0.05, 0.2), (0.155, 0.03, 0.2), (0.14, 0.1, 0.205)], (0, 0.5, -1), 5, 0.045, 0.02, FUR, "body", flick=0.1, thick=0.005)
    fur.row("tuft", [(-0.03, 0.29, 0.43), (0.03, 0.29, 0.43)], 3, (0.05, 0.5, -0.9), 0.085, 0.026, (FUR, SHADE), "tail", flick=0.14, free=0.5, sink=0.8)
    # the scruff, whose points run back over the stone's front edge
    ring = lambda y, z, a0, r: [np.array([math.sin(t) * r, y, z + math.cos(t) * r]) for t in np.radians(np.linspace(-a0, a0, 13))]
    for j, (y, z, a0, n, L, lift, c) in enumerate(((-0.165, 0.44, 96, 15, 0.05, 0.026, SHADE), (-0.185, 0.45, 98, 14, 0.075, 0.03, FUR))):
        fur.tier(f"scruff{j}", ring(y, z, a0, 0.2), [(-0.1, 0.75, -0.75), (0, 1, 0.1), (0.1, 0.75, -0.75)], n, L, 0.03, c, "head", lift=lift, flick=0.1, thick=0.005, wild=0.4, ridge=0.2, sway=0.25)
    return fur


def add_stone(k, fur):
    zc = lambda y: 0.36
    M = Mantle(fur.tree, -0.165, 0.25, zc, (((-0.17, -0.05, 0.08, 0.18, 0.27), (78, 72, 62, 62, 52)), ((-0.17, -0.05, 0.08, 0.18, 0.27), (76, 70, 62, 60, 50))),
               [(1, -0.125, 46, 0.055), (1, -0.035, 62, 0.065), (1, 0.035, 26, 0.03), (1, 0.105, 54, 0.06), (1, 0.18, 26, 0.035), (1, 0.232, 44, 0.032),
                (-1, -0.115, 50, 0.05), (-1, -0.035, 34, 0.035), (-1, 0.045, 58, 0.052), (-1, 0.13, 30, 0.04), (-1, 0.2, 46, 0.04)],
               0.026, [(-0.09, 8, 0.2, 0.085), (-0.03, -24, 0.17, 0.06), (0.04, 20, 0.17, 0.065), (0.13, -4, 0.15, 0.04)], 5, back=lambda a: 0.013 * np.sin(a / 6.5 + 1) + 0.01 * np.sin(a / 3.4), front=lambda a: -0.05 * smoothstep(50, 95, np.abs(a)))
    M.put(k, "mantle")
    for i, (c, look, size) in enumerate((((0.24, -0.085, 0.29), (1, -0.1, 0.2), 0.028), ((0.2, 0.05, 0.36), (1, 0, 0.2), 0.018), ((0.2, 0.15, 0.36), (1, 0, 0.2), 0.022), ((-0.2, 0.0, 0.33), (-1, 0, 0.2), 0.024), ((-0.2, 0.1, 0.37), (-1, 0, 0.2), 0.018))):
        fleck(k, f"fleck{i}", fur.tree, c, look, size, STONE if i % 2 == 0 else BEIGE, 40 + i)


def add_face(k, F, fur):
    # a small open pout, the line from the nose to it, folds under the eyes
    F.patch((0, -1.3, -0.55), (0, -1, -0.12), (0.25, 0.14), MOUTH, outline=[(-1.05, -0.7), (-0.7, 0.35), (0, 0.95), (0.7, 0.35), (1.05, -0.7), (0.5, -0.5), (0, -0.42), (-0.5, -0.5)], eps=0.003, rings=8, segs=60)
    crease_line(fur, "philtrum", [F.at(p) for p in ((0, -1.5, -0.32), (0, -1.5, -0.44))], [0.0035, 0.003], INK, way=F.way((0, -1, 0)))
    for s in (1, -1):
        crease_line(fur, f"under{s}", [F.at(np.array(p) * (s, 1, 1)) for p in ((0.28, -1.1, -0.1), (0.42, -1.05, -0.2), (0.6, -0.95, -0.19), (0.74, -0.8, -0.08))], [0.001, 0.0032, 0.0032, 0.001], DEEP, way=F.way((0.35 * s, -1, 0)))
        crease_line(fur, f"over{s}", [F.at(np.array(p) * (s, 1, 1)) for p in ((0.24, -1.1, 0.3), (0.42, -1.05, 0.24), (0.62, -0.95, 0.14), (0.8, -0.8, 0.0))], [0.0015, 0.0045, 0.0045, 0.001], DEEP, way=F.way((0.35 * s, -1, 0)))


EYE = f_.smooth([(-1.0, 0.18), (-0.86, 0.32), (-0.3, 0.38), (0.3, 0.3), (1.0, 0.02, 1), (0.72, -0.46), (0.2, -0.78), (-0.35, -0.74), (-0.82, -0.3)])


def speleurs(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    add_head(k, F)
    fur = add_fur(k, F)
    add_stone(k, fur)
    add_face(k, F, fur)
    lu.build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.05)
    lu.eyes(k, F, (0.47, -0.92, 0.03), (0.45, -0.88, 0.05), (0.19, 0.206), EYE, stone_eye(), SHADE, INK, rim=INK, up=(-0.1, 0, 1), line=0.16, rimwide=1.14)
    at_size(k, SIZE)
    k.export(out)


if __name__ == "__main__":
    speleurs(*args())
