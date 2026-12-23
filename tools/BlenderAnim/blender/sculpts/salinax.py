# Salinax, the salt mine guardian (Carpathia No. 10134), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py), grown from sarel.py (its hewn stone, its tired eyes):
#   blender --background --factory-startup --python sculpts/salinax.py -- <the export's Salinax.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10134-Salinax.jpg) and its brief (CP-dex-3-river-and-caves.md, "134.
# Salinax: the salt mine guardian"): a giant of rock salt on four pillars of stacked blocks, the forelegs the greater; over its
# trunk the broken wall of a crater with a lake of brine in it; a boulder at each shoulder with a cluster of clear salt cubes
# growing out of it; a heavy smooth dome of a head carried low before the chest, a mouth as wide as the face over a deep chin,
# two small teeth, two tired eyes. The beds of the mine run through all of it, pale, rose, grey and ochre, uneven, bent, and a
# little shifted from one block to the next.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, hull, srgb, smoothstep, unit, boxy, sibling, args

s_ = sibling("sarel")
m, mix, noise, cut, ball, Hewn = s_.m, s_.mix, s_.noise, s_.cut, s_.ball, s_.Hewn

PALE, LIGHT, GREY, ROSE, BLUSH, OCHRE, AMBER = "#D3C7C4", "#E0D7D5", "#ACABA6", "#C48886", "#D6A9A0", "#C27A34", "#D59A55"
SEAM, INNER, TOE, INK = "#7A5F5E", "#6E5957", "#D6C9C6", "#3B2228"
ICE, ICELT, ICEDK, BRINE, BRINELT = "#D3DBE0", "#F2F6F8", "#A9AAB8", "#A9C9DA", "#E3F1F7"
STEP = 0.075

# The beds from the ground up: (how thick, its colour)
BEDS = [(0.045, PALE), (0.016, BLUSH), (0.036, LIGHT), (0.02, GREY), (0.03, PALE), (0.024, ROSE), (0.014, LIGHT), (0.018, ROSE), (0.04, LIGHT), (0.02, GREY), (0.026, PALE), (0.03, OCHRE), (0.03, LIGHT), (0.02, ROSE),
        (0.03, PALE), (0.018, GREY), (0.024, LIGHT), (0.034, OCHRE), (0.016, AMBER), (0.034, PALE), (0.02, GREY), (0.03, LIGHT), (0.028, ROSE), (0.016, BLUSH), (0.04, PALE), (0.019, GREY), (0.04, LIGHT), (0.022, ROSE), (0.2, PALE)]
AT = np.cumsum([-0.02] + [b[0] for b in BEDS]); TONES = np.array([srgb(b[1]) for b in BEDS])


def bed(P, shift=0.0, tilt=(0, 0), wave=1.0):
    """How high in the mine each place lies: its height bent in long waves, moved by shift and tilt for a block that has slipped."""
    x, y, z = P.T; return z + shift + tilt[0] * x + tilt[1] * y + wave * (0.016 * np.sin(9 * x + 5 * y + 0.7) + 0.013 * np.sin(17 * y - 9 * x + 2.0) + 0.004 * np.sin(37 * x + 29 * y + 9 * z))


def sliced(V, F, h, more=()):
    """A skin cut along the beds: each of its faces parted where h passes from one bed to the next, each bed's share with points of
    its own, so that the beds' edges are lines and not steps. Gives (V, F), each point's bed, and more's values there."""
    P, B, G, at = [], [], [], {}; X = [[] for _ in more]
    def point(b, i, j=None, t=0.0):
        key = (b, i) if j is None else (b, min(i, j), max(i, j), round((t if i < j else 1 - t) * 1e5))
        if key not in at:
            at[key] = len(P); P.append(V[i] if j is None else V[i] + (V[j] - V[i]) * t); B.append(b)
            for x, q in zip(X, more): x.append(q[i] if j is None else q[i] + (q[j] - q[i]) * t)
        return at[key]
    for f in F:
        for g in ([f] if len(f) == 3 else [[f[0], f[a], f[a + 1]] for a in range(1, len(f) - 1)]):
            a = [h[i] for i in g]; lo = max(np.searchsorted(AT, min(a), side="right") - 1, 0); hi = max(np.searchsorted(AT, max(a), side="left") - 1, lo)
            for b in range(lo, min(hi, len(BEDS) - 1) + 1):
                z0, z1 = AT[b] if b > lo else -9, AT[b + 1] if b < hi else 9; q = []
                for u in range(3):
                    i, j = g[u], g[(u + 1) % 3]; x, y = h[i], h[j]
                    if z0 <= x <= z1: q.append(point(b, i))
                    c = [(z - x) / (y - x) for z in (z0, z1) if (x - z) * (y - z) < 0]
                    q += [point(b, i, j, t) for t in sorted(c)]
                q = [v for u, v in enumerate(q) if v != q[u - 1]]; G += [[q[0], q[u], q[u + 1]] for u in range(1, len(q) - 1)]
    return (np.array(P), G), np.array(B), [np.array(x) for x in X]


def salt(k, name, B, bone, shift=0.0, tilt=(0, 0), wave=1.0, toe=0.0):
    """A block of the mine laid on the model, its beds its colours."""
    (V, F), b, (N, K) = sliced(B.V, B.F, bed(B.V, shift, tilt, wave), (B.N, B.K.astype(float))); C = TONES[b]; g = np.random.RandomState(len(name) + sum(map(ord, name))).uniform(-0.13, 0.05, int(B.K.max()) + 1); C = C * (1 + g[np.round(K).astype(int)])[:, None]; C = mix(C, LIGHT, smoothstep(0.35, 0.8, noise(V, 0.6, 1.0)) * 0.25); C = mix(C, TOE, np.full(len(V), toe))
    C = mix(C, SEAM, smoothstep(-0.1, -0.6, N[:, 2]) * 0.42); C = mix(C, "#F0E9E7", smoothstep(0.35, 0.8, N[:, 2]) * 0.35)
    m.tint(k, name, (V, F), C, bone)


def taper(B, z0, z1, top, c):
    """A block drawn in toward c as it rises from z0 to z1, to top of its size."""
    g = 1 + (top - 1) * np.clip((B.V[:, 2] - z0) / (z1 - z0), 0, 1); B.V[:, 0] = c[0] + (B.V[:, 0] - c[0]) * g; B.V[:, 1] = c[1] + (B.V[:, 1] - c[1]) * g; return B


# ==== the trunk and its crater =======================================================================================================
CRATER = np.array((0.0, 0.055))


def add_trunk(k):
    B = Hewn(ball((0, 0.045, 0.385), (0.262, 0.31, 0.215), 30, 5, depth=(0.9, 1.0), flat=(((0, 0, -1), 0.9), ((0, -1, -0.35), 0.93))), STEP, hidden=((0, 0, 1),)); salt(k, "trunk", B, "body", 0.0, (0.0, 0.1))
    for i, (s, y, z, r, sd) in enumerate(((1, 0.2, 0.37, (0.132, 0.145, 0.165), 11), (-1, 0.2, 0.37, (0.132, 0.145, 0.165), 14))):                              # haunches
        B = Hewn(ball((0.165 * s, y, z), r, 18, sd, depth=(0.88, 1.0)), STEP, hidden=((-s, 0, 0),)); salt(k, f"haunch{i}", B, "body", 0.03 * s, (0.05 * s, -0.16))
    # the crater's wall: slabs side by side, their tops broken, leaning in
    a0 = np.radians((-18, 30, 74, 120, 166, 214, 258, 304)); a1 = np.r_[a0[1:], a0[0] + 2 * math.pi]
    for i, (a, b) in enumerate(zip(a0, a1)):
        rs = np.random.RandomState(40 + i); c = (a + b) / 2; o = np.array((math.sin(c), -math.cos(c))); R = 0.222 * (1 + 0.06 * abs(o[1])); wide = R * math.tan((b - a) / 2) * 1.08; top = 0.722 + 0.012 * o[1] + rs.uniform(-0.011, 0.012)
        n = np.array((o[0], o[1], 0)); M = np.stack([np.cross(n, (0, 0, 1)) * -1, n, (0, 0, 1)]); M[0] = np.cross(M[1], M[2]); lo = 0.41
        B = Hewn(cut((*(CRATER + o * (R - 0.028)), (lo + top) / 2), (wide, 0.044, (top - lo) / 2), 60 + i, turn=M, edge=0.3, corner=0.62, lean=4, rough=0.4), STEP, hidden=((0, 0, -1),))
        d = B.V[:, :2] - CRATER; g = 1 + 0.2 * smoothstep(0.72, 0.42, B.V[:, 2]) - 0.03 * smoothstep(0.6, 0.74, B.V[:, 2]); q = (d @ o)[:, None] * o; B.V[:, :2] = CRATER + d + q * (g - 1)[:, None] + (d - q) * (0.75 * (g - 1))[:, None]
        salt(k, f"wall{i}", B, "body", (-1) ** i * rs.uniform(0.006, 0.024), tuple(rs.uniform(-0.12, 0.12, 2)))
    # the inner wall and the lake
    th = np.linspace(0, 2 * math.pi, 48, endpoint=False); V, F = lathe((*CRATER, 0.6), (0, 0, 1), [(0, -0.05), (0.21, -0.05), (0.21, 0.06), (0.205, 0.09), (0.19, 0.092), (0.17, 0.06), (0, 0.06)], seg=48); k.add("bowl", (V, F), "#8F7876", "body", fuse=False)
    rr = np.linspace(0, 0.2, 9); V = np.vstack([[(CRATER[0], CRATER[1], 0.7)]] + [np.column_stack([CRATER[0] + r * np.sin(th), CRATER[1] + r * 1.05 * np.cos(th), np.full(48, 0.7)]) for r in rr[1:]])
    F = [[0, 1 + (j + 1) % 48, 1 + j] for j in range(48)] + [[1 + (i - 1) * 48 + j, 1 + (i - 1) * 48 + (j + 1) % 48, 1 + i * 48 + (j + 1) % 48, 1 + i * 48 + j] for i in range(1, 8) for j in range(48)]; n = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]])
    if n[2] < 0: F = [f[::-1] for f in F]
    d = np.cross(V[F[60][1]] - V[F[60][0]], V[F[60][2]] - V[F[60][0]])
    if d[2] < 0: F = F[:48] + [f[::-1] for f in F[48:]]
    q = np.sin(26 * V[:, 0] + 3 * np.sin(17 * V[:, 1])) + np.sin(38 * V[:, 1] + 1.0); C = mix(np.tile(srgb(BRINE), (len(V), 1)), BRINELT, smoothstep(0.3, 0.9, q)); C = mix(C, "#7FA5BC", smoothstep(-0.7, -1.3, q) * 0.7); m.tint(k, "lake", (V, F), C, "body", surface="metal")


# ==== legs of stacked blocks =========================================================================================================
def add_legs(k):
    for s, S in ((1, "R"), (-1, "L")):
        f = 0.02 if s < 0 else 0.0; x, y = 0.24 * s, -0.18 - f                                                    # the left foreleg a step ahead
        B = Hewn(ball((0.232 * s, -0.165, 0.415), (0.122, 0.128, 0.115), 17, 71 + s, depth=(0.88, 1.0)), STEP, hidden=((-s, 0.2, 0),)); salt(k, f"shoulder{S}", B, "body", 0.035 * s - 0.02, (0.16 * s, 0.1))
        L = [(((x - 0.004 * s, y + 0.012, 0.3), (0.083, 0.085, 0.062)), 81, 0.05, (0, 3 * s, 4 * s), {}), (((x + 0.004 * s, y - 0.002, 0.182), (0.106, 0.1, 0.082)), 84, -0.02, (0, -2 * s, -5 * s), {}), (((x + 0.003 * s, y - 0.01, 0.075), (0.102, 0.1, 0.042)), 87, 0.004, (0, 1.5 * s, 3 * s), {})]
        for j, ((c, h), sd, shift, turn, kw) in enumerate(L):
            B = Hewn(cut(c, h, sd + s, turn=turn, edge=0.2, corner=0.42, lean=4, **kw), STEP, hidden=((0, 0, 1),)); B = taper(B, c[2] - h[2], c[2] + h[2], (0.94, 0.9, 1.0)[j], c); salt(k, f"fore{S}{j}", B, f"leg{S}", shift + 0.012 * s, ((-0.1, 0.12, -0.05)[j] * s, 0.1 * (j - 1)))
        for j, dx in enumerate((-0.069, -0.0, 0.069)):
            c = (x + dx + 0.003 * s, y - 0.075 + (0.012 if j != 1 else 0), 0.036); B = Hewn(cut(c, (0.038, 0.05, 0.037), 91 + j + 3 * s, turn=(0, 0, -7 * (j - 1)), edge=0.26, corner=0.34, lean=3, true=("-z",)), STEP * 1.2, hidden=((0, 1, 0), (0, 0, -1))); salt(k, f"toe{S}{j}", B, f"leg{S}", wave=0.4, toe=0.7)
        x, y = 0.174 * s, 0.2 + (0.012 if s < 0 else 0.0)
        for j, (c, h, sd, turn) in enumerate((((x + 0.012 * s, y + 0.012, 0.245), (0.088, 0.1, 0.085), 101, (4, 0, 3 * s)), ((x + 0.016 * s, y + 0.02, 0.13), (0.086, 0.085, 0.048), 104, (0, 2 * s, -4 * s)), ((x + 0.012 * s, y + 0.0, 0.062), (0.086, 0.085, 0.038), 107, (0, 0, 3 * s)))):
            B = Hewn(cut(c, h, sd + s, turn=turn, edge=0.22, corner=0.45, lean=4), STEP, hidden=((0, 0, 1),)); salt(k, f"hind{S}{j}", B, f"hind{S}", 0.03 * (j - 1) - 0.01 * s, (0.08 * s, 0.1 * (1 - j)))
        for j, dx in enumerate((-0.057, 0.0, 0.057)):
            c = (x + dx + 0.012 * s, y - 0.065 + (0.01 if j != 1 else 0), 0.032); B = Hewn(cut(c, (0.032, 0.042, 0.033), 111 + j + 3 * s, turn=(0, 0, -7 * (j - 1)), edge=0.26, corner=0.34, lean=3, true=("-z",)), STEP * 1.3, hidden=((0, 1, 0), (0, 0, -1))); salt(k, f"hoof{S}{j}", B, f"hind{S}", wave=0.4, toe=0.7)
    V, F = Hewn(cut((0, 0.04, 0.3), (0.2, 0.2, 0.09), 3), 0.2).shape; k.add("inner", (V, F), INNER, "body", fuse=False)


# ==== the clear cubes ================================================================================================================
def add_cubes(k):
    S, C = [], []
    def cube(c, r, turn, sd):
        B = Hewn(cut(c, (r, r, r), sd, turn=turn, edge=0.07, corner=0.16, lean=1.5), max(r / 3.2, 0.012)); q = B.V - np.array(c); t = (q @ unit(0.3, -0.2, 1)) / r; a = B.N[:, 2] * 0.55 + B.N[:, 0] * 0.35
        col = mix(mix(np.tile(srgb(ICE), (len(q), 1)), ICELT, smoothstep(0.15, 0.6, a + 0.18 * t)), ICEDK, smoothstep(0.0, -0.5, a + 0.18 * t) * 0.75); col = mix(col, "#E3C9CB", smoothstep(0.3, 0.8, noise(B.V, 0.9, sd)) * 0.45)
        col = mix(col, "#FFFFFF", smoothstep(0.009, 0.003, B.E) * 0.9); S.append(B.shape); C.append(col)
    for s in (1, -1):
        L = ((( 0.25, -0.17, 0.565), 0.07, (24, 28, 32)), ((0.3, -0.235, 0.5), 0.038, (30, -20, 15)), ((0.225, -0.262, 0.515), 0.03, (12, 20, 40)), ((0.31, -0.12, 0.515), 0.036, (-20, 30, 10)), ((0.27, -0.262, 0.475), 0.022, (10, 40, 20)))
        for i, (c, r, t) in enumerate(L): cube((c[0] * s, c[1], c[2]), r, (t[0], t[1] * s, t[2] * s), 130 + i + 7 * s)
    m.tint(k, "cubes", m.join(S), np.vstack(C), "body", surface="metal")


# ==== the head =======================================================================================================================
H = m.Head((0.0, -0.26, 0.45), 5, -7, 1.02)
HX, HY, HZ = 0.153, 0.146, 0.142
EYE = (0.07, -0.13, 0.016)

NOD = lambda P: {"head": np.full(len(P), 0.65), "body": np.full(len(P), 0.35)}                          # half its nods the trunk's, or the crown hides the face


def mouth_z(x): return -0.056 + 0.7 * x * x + 480 * np.abs(x) ** 5


def add_head(k):
    """One smooth egg of salt, its beds cut into it round the plain of the face; the lids and the bags swell out of it."""
    S = [ell((0, 0, 0.0), (HX, HY, HZ), deform=lambda V: boxy(2.3)(V) * (1 - 0.1 * smoothstep(-0.3, -1.0, V[:, 2:3]) * (1, 1, 0) + 0.0), sub=5), ell((0, 0.09, -0.01), (0.12, 0.12, 0.11), sub=3)]
    S += [ell((EYE[0] * s, EYE[1] + 0.008, EYE[2] + 0.012), (0.044, 0.026, 0.028), rot=(0, 0, 24 * s), sub=3) for s in (1, -1)] + [ell((EYE[0] * s, EYE[1] + 0.012, EYE[2] - 0.016), (0.038, 0.02, 0.018), rot=(0, 0, 24 * s), sub=3) for s in (1, -1)]
    P, F = m.melt(k, [H.put(q) for q in S], 0.0098, 2); L = (P - H.o) @ H.M; d = L[:, 2] - mouth_z(L[:, 0]); f = smoothstep(0.03, 0.0, L[:, 1])
    g = (0.009 * np.exp(-(d / 0.008) ** 2) - 0.007 * np.exp(-((d + 0.024) / 0.014) ** 2)) * smoothstep(0.15, 0.13, np.abs(L[:, 0])) * f; P = P + np.array([0, 1.0, 0]) @ H.M.T * g[:, None]; L = (P - H.o) @ H.M
    face = lambda Q: smoothstep(1.1, 1.0, np.sqrt((Q[:, 0] / 0.13) ** 2 + (np.where(Q[:, 2] > 0, Q[:, 2] / 0.052, (Q[:, 2] - 0.0) / 0.056)) ** 2)) * smoothstep(0.02, -0.02, Q[:, 1])
    h = bed(P, 0.021, (0.03, -0.14)); (V, G), b, (Q,) = sliced(P, F, h, (L,)); C = TONES[b]; x, y, z = Q.T
    C = mix(C, LIGHT, face(Q) * (z > mouth_z(x))); C = mix(C, "#F4EFEE", smoothstep(0.1, 0.135, z) * 0.5)
    for s in (1, -1): C = mix(C, "#B7A6AA", smoothstep(1.1, 0.85, np.hypot((x - EYE[0] * s) / 0.042, (z - EYE[2] + 0.014) / 0.031)) * (y < -0.05) * 0.6)
    m.tint(k, "head", (V, G), C, "head", share=NOD); T = m.tree_of((P, F))
    def on(px, pz, up):
        o = H.at(px, -0.5, pz); w = H.way(0, 1, 0); q = T.ray_cast(Vector(o), Vector(w)); return np.array(q[0]) + np.array(q[1]) * up
    X = np.linspace(-0.136, 0.136, 31); m.tint(k, "mouth", tube([on(a, mouth_z(a), 0.0005) for a in X], np.interp(np.abs(X), [0, 0.11, 0.136], [0.0058, 0.0058, 0.0025]), seg=7, per=2), np.tile(srgb(INK), (len(tube([(0, 0, a) for a in X], np.full(len(X), 0.005), seg=7, per=2)[0]), 1)), "head", share=NOD)
    for s in (1, -1):
        a = 0.06 * s; q = on(a, mouth_z(a), 0.002); w = H.way(1, 0, 0); u = H.way(0, -0.1, 1); n = H.way(0, -1, 0); q2 = hull([q - w * 0.011 - u * 0.003, q + w * 0.011 - u * 0.003, q - w * 0.006 + u * 0.02, q + w * 0.006 + u * 0.02, q + n * 0.009, q + n * 0.004 + u * 0.018, q - n * 0.008]); m.tint(k, f"tooth{s}", q2, np.tile(srgb("#F6F1EC"), (len(q2[0]), 1)), "head", share=NOD)
    return P, F


def salinax(src, out):
    k = Kit(src, coat="shell"); add_trunk(k); add_legs(k); add_cubes(k); P, F = add_head(k); m.build(k)
    W = np.zeros((len(P), len(k.bones))); W[:, k.bones.index("head")] = 0.65; W[:, k.bones.index("body")] = 0.35; k.surfaces["face"] = (P, F, W)
    def lids(state):
        for s in (1, -1): s_.dome(k, H.at(EYE[0] * s, -0.15, EYE[2] + 0.012), H.way(0.42 * s, -1, 0.05), (0.042, 0.032), up=(0.14 * s, 0, 1), eps=0.0025)
    s_.tired_eyes(k, [(s, H.at(EYE[0] * s, -0.15, EYE[2]), H.way(0.42 * s, -1, 0.05)) for s in (1, -1)], (0.0355, 0.0315), "face", also=lids, lift=0.0045, tilt=8, look=s_.tired_eye(low=0.16))
    k.export(out)


if __name__ == "__main__":
    salinax(*args())
