# Darkrai sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/darkrai.py -- <the export's Darkrai.glb> <out.glb>
#
# From the 3D picture: a shadow adrift. Its chest is a great dark ball pinched to nothing at the waist, under which a
# skirt of night spreads and tears into long points, one side of it streaming out behind like a flag in smoke; a scarf
# of crimson lies over the shoulders, its upper edge all teeth, its front falling to a barb on the chest; the head is
# lost in the scarf but for one great blue eye under a plume of white smoke that stands up from the brow, swells,
# narrows, swells again and trails off to the side; ragged streamers of shadow rise kinked from both shoulders; the arms
# are thin above and heavy below, with long hooked claws.
#
# The export's joints: body (0, 0, 0.555), head (0, -0.01, 0.725), arms (+-0.07, 0, 0.665).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
import bmesh
from sculptkit import Kit, ell, tube, blade, sheet, hull, earclip, torus, srgb, inside, smoothstep, unit, tri, spline, polygon, eye_look, outward, sibling, args

put, ball = sibling("riolu").put, sibling("riolu").ball
_d = sibling("dialga")
skin_of, blade3 = _d.skin_of, _d.blade3

DARK, SMOKE, NIGHT, CLAW = "#4B4F54", "#43474C", "#33363A", "#5C6167"
RED, RED2, WHITE = "#EC0B3E", "#A80529", "#DDE2E8"
BLUE, INK, GLINT = "#149CD6", "#0B0C10", "#FFFFFF"

U = 0.0007                                                                                  # the enlarged picture's step in the model's measures


def cloth(outline, at, thick, soft=0.035, split=3):
    """A torn piece of shadow: an outline (it may be concave) made a pillow of thick at its middle that thins to nothing
    at its edge over soft, set in space by at(points, height off its face)."""
    P = np.array(outline, float)
    if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() < 0:
        P = P[::-1]
    bm = bmesh.new(); vs = [bm.verts.new((*p, 0)) for p in P]                              # its triangles as even as the outline lets them be
    for t in earclip(P):
        bm.faces.new([vs[i] for i in t])
    bmesh.ops.beautify_fill(bm, faces=bm.faces[:], edges=bm.edges[:]); bm.verts.index_update()
    T = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); Q = P.tolist()
    if sum((Q[b][0] - Q[a][0]) * (Q[c][1] - Q[a][1]) - (Q[b][1] - Q[a][1]) * (Q[c][0] - Q[a][0]) for a, b, c in T) < 0:
        T = [t[::-1] for t in T]
    for _ in range(split):
        seen = {}; N = []
        def half(i, j):
            key = (min(i, j), max(i, j))
            if key not in seen:
                seen[key] = len(Q); Q.append([(Q[i][0] + Q[j][0]) / 2, (Q[i][1] + Q[j][1]) / 2])
            return seen[key]
        for a, b, c in T:
            x, y, z = half(a, b), half(b, c), half(c, a); N += [[a, x, z], [x, b, y], [z, y, c], [x, y, z]]
        T = N
    Q = np.array(Q); d = np.full(len(Q), 9.0)
    for a, b in zip(P, np.roll(P, -1, axis=0)):
        e = b - a; t = np.clip(((Q - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(Q - a - t[:, None] * e, axis=1))
    h = thick / 2 * np.sqrt(np.clip(d / soft, 0, 1)) * 0.86 + thick * 0.07
    m = len(Q); edges = {(t[i], t[(i + 1) % 3]) for t in T for i in range(3)}; rim = [(i, j) for i, j in edges if (j, i) not in edges]
    return outward((np.concatenate([at(Q, h), at(Q, -h)]), T + [[m + i for i in t[::-1]] for t in T] + [[i, i + m, j + m, j] for i, j in sorted(rim)]))


# the picture's three rags, in its own steps from the middle of the body
FLAG = [(-10, 20), (60, 190), (110, 260), (160, 300), (200, 305), (340, 292), (420, 430), (470, 470), (690, 590), (630, 512), (636, 498), (570, 440), (560, 402), (490, 320), (470, 285), (500, 305), (485, 268), (560, 305), (468, 182), (452, 142), (440, 118), (340, 112), (250, 92), (100, 30)]
RAG = [(-20, 0), (30, 60), (52, 130), (70, 185), (115, 230), (160, 252), (205, 242), (255, 236), (355, 320), (445, 372), (420, 338), (385, 322), (330, 246), (296, 186), (258, 146), (230, 137), (180, 140), (190, 66), (184, 22), (155, 5), (118, 4), (92, -32), (30, -60)]
WISP = [(-20, -40), (0, 40), (45, 50), (72, 30), (102, 12), (130, 100), (145, 134), (195, 125), (215, 105), (243, 98), (250, 200), (222, 250), (232, 242), (206, 318), (226, 300), (198, 362), (264, 268), (312, 170), (334, 108), (342, 46), (330, 36), (244, 46), (230, -52), (214, -132), (196, -156), (158, -152), (94, -132), (30, -140)]


def add_body(k):
    k.add("chest", ell((0, 0.0, 0.54), (0.136, 0.124, 0.132)), DARK, "body")
    k.add("waist", tube([(0, 0.0, 0.43), (0, 0.004, 0.36)], [0.05, 0.05]), DARK, "body")
    k.add("collarbone", ell((0, 0.004, 0.625), (0.105, 0.088, 0.045)), NIGHT, "body")
    # the skirt: spreads from the waist, more behind and to one side, and tears into points
    rs = np.random.RandomState(7); teeth = 13
    L = 0.05 + 0.08 * rs.rand(teeth); L[::3] += 0.05; lean = 0.5 * (rs.rand(teeth) - 0.3)
    n = teeth * 8
    def skirt(u, v):
        a = 2 * math.pi * u + math.pi; q = (u * teeth) % teeth; i = np.minimum(np.floor(q).astype(int), teeth - 1); f = q - i
        notch = np.where(f < 0.625, f / 0.625, (1 - f) / 0.375)                      # each point leans, long on one side
        w = 0.68 * v + 0.32 * v * np.clip(notch, 0, 1) * (L[i] / 0.14) * 1.25
        a = a + lean[i] * np.clip(v - 0.72, 0, 1) * 1.1
        r = 0.045 + 0.2 * w ** 0.9 + 0.02 * w * np.sin(3 * a + 1)
        z = 0.385 - 0.25 * w ** 1.05
        return np.stack([np.sin(a) * r * 1.05 + 0.045 * w, -np.cos(a) * r * 0.95 + 0.04 * w, z], -1)
    V, F = sheet(lambda u, v: skirt(u * (1 - 1e-6), v), n + 1, 12, 0.014)
    k.add("skirt", outward((V, F)), DARK, "body", fuse=False, surface="cloth")
    k.add("dusk", outward(ell((0.03, 0.03, 0.262), (0.145, 0.13, 0.03), sub=3)), NIGHT, "body", fuse=False, surface="cloth")
    k.add("belt", torus((0, 0.003, 0.392), (0.05, 0, 1), 0.05, 0.0155, seg=30, rseg=10), SMOKE, "body", fuse=False, surface="cloth")


def add_rags(k):
    Z = np.array([0, 0, 1.0]); kw = dict(fuse=False, surface="cloth")
    def plane(o, d, scale, bend, turn=0.0):
        d = unit(*d); n = np.cross(d, Z); q = math.radians(turn)
        def at(Q, h):
            x, y = Q[:, 0] * U * scale, Q[:, 1] * U * scale; x, y = x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q)
            return np.array(o) + x[:, None] * d + y[:, None] * Z + (h + bend(x, y))[:, None] * n
        return at
    k.add("flag", cloth(FLAG, plane((0.055, 0.045, 0.235), (0.86, 0.52, 0), 0.9, lambda x, y: 0.035 * np.sin(x * 9) + 0.02 * np.sin(y * 14)), 0.04, 42), SMOKE, "body", **kw)
    k.add("rag", cloth(RAG, plane((0.105, 0.055, 0.6), (0.82, 0.57, 0), 0.92, lambda x, y: 0.03 * np.sin(x * 11 + 0.6)), 0.05, 34), SMOKE, "body", **kw)
    k.add("wisp", cloth(WISP, plane((-0.105, 0.045, 0.6), (-1.0, 0.02, 0), 0.95, lambda x, y: -0.03 * np.sin(x * 10 + 0.4)), 0.05, 34), SMOKE, "body", **kw)


ARMS = {1: dict(S=(0.125, 0.0, 0.59), M=(0.2, -0.002, 0.53), E=(0.238, -0.02, 0.455), W=(0.268, -0.14, 0.405), up=(0.3, 0.1, 1.0)),
        -1: dict(S=(0.125, 0.0, 0.59), M=(0.19, 0.0, 0.52), E=(0.228, -0.005, 0.43), W=(0.262, -0.085, 0.335), up=(0.5, -0.35, 0.7))}


def add_arms(k):
    for s, J in ARMS.items():
        S, M, E, W = (np.array(J[n]) for n in "SMEW")
        put(k, s, "shoulder", ell((0.135, 0.002, 0.575), (0.082, 0.074, 0.07)), DARK, "arm{s}")
        put(k, s, "upper", tube([S, M, E], [0.062, 0.042, 0.032]), DARK, "arm{s}")
        put(k, s, "lower", tube([E, E * 0.6 + W * 0.4, W], [0.032, 0.045, 0.04]), DARK, "arm{s}")
        d = unit(*(W - E)); up = np.array(J["up"], float); up = unit(*(up - d * (up @ d))); r = np.cross(d, up); C = W + d * 0.034
        put(k, s, "palm", ball(C, (0.046, 0.05, 0.032), r, up), DARK, "arm{s}")
        # the claws: three fingers and a thumb, spread and hooked down
        for i, (a, L, t) in enumerate(((-0.85, 0.105, -0.5), (-0.1, 0.122, -0.05), (0.7, 0.112, 0.42), (1.25, 0.085, 1.15))):
            e = unit(*(d + r * t)); b = C + r * a * 0.036 + d * (0.03 if i < 3 else -0.005)
            P = [b - e * 0.015, b + e * L * 0.35 + up * 0.012, b + e * L * 0.7 + up * 0.002, b + e * L - up * L * 0.36]
            put(k, s, f"claw{i}", outward(tube(P, [0.019, 0.0185, 0.0135, 0.0015], seg=9, per=4)), CLAW, "arm{s}", fuse=False, surface="shell")
        # the torn edge behind each forearm
        b = -up
        for i, (t, L) in enumerate(((0.12, 0.05), (0.38, 0.062), (0.66, 0.05))):
            p = E + (W - E) * t + b * 0.026
            put(k, s, f"thorn{i}", blade3(p, unit(*(b * 0.9 - d * 0.75 + r * 0.25)), d, L, 0.034, 0.02, wide=0.1, root=0.95), SMOKE, "arm{s}", fuse=False, surface="cloth")


def add_scarf(k, tree):
    n = 145; teeth = 15
    def on(a, z):
        o = Vector((0.4 * math.sin(a), -0.4 * math.cos(a), z)); q = tree.ray_cast(o, Vector((0, 0.0, z)) - o)
        return math.hypot(q[0][0], q[0][1]) if q[0] is not None else 0.09
    A = np.linspace(-math.pi, math.pi, n); G = np.zeros((n, 9, 3))
    for i, a in enumerate(A):
        x = abs(math.degrees(a)); wob = (tri(np.array([a * teeth / (2 * math.pi)]))[0] + 1) / 2
        low = np.interp(x, [0, 9, 17, 26, 60, 95, 180], [0.468, 0.5, 0.462, 0.5, 0.56, 0.592, 0.6]) if a > -0.0 else np.interp(x, [0, 10, 26, 60, 95, 180], [0.468, 0.505, 0.51, 0.56, 0.592, 0.6])
        rim = np.interp(x, [0, 40, 90, 140, 180], [0.582, 0.602, 0.648, 0.688, 0.7]); top = rim + 0.036 * wob
        r0 = on(a, low) + 0.012; r1 = float(np.interp(x, [0, 60, 120, 180], [0.118, 0.124, 0.122, 0.112]))
        for j, v in enumerate(np.linspace(0, 1, 9)):
            z = low + (top - low) * v; r = r0 + (r1 - r0) * v
            if v < 0.75:
                r = max(r, on(a, z) + 0.012)
            G[i, j] = (math.sin(a) * r, -math.cos(a) * r, z)
    for _ in range(2):
        G[1:-1, 1:8] = (G[:-2, 1:8] + 2 * G[1:-1, 1:8] + G[2:, 1:8]) / 4
    k.add("scarf", outward(sheet(lambda u, v: G, n, 9, 0.016)), RED, "body", fuse=False, surface="cloth")
    k.add("scarfin", outward(ell((0, 0.0, 0.602), (0.1, 0.092, 0.012), sub=3)), RED2, "body", fuse=False, surface="cloth")


HC, HR = np.array([0.0, -0.022, 0.692]), np.array([0.07, 0.068, 0.082])
H = unit(0.86, 0.51, 0)                                                                     # the way the plume trails


def add_head(k):
    k.add("head", ell(HC, HR), NIGHT, "head")
    k.add("face", ell(HC + (0.012, -0.03, -0.01), (0.058, 0.044, 0.058)), NIGHT, "head")


def add_hair(k):
    # the plume: in the plane that both cameras see broad
    P = [np.array([0, y, 0]) + H * a + (0, 0, z) for a, y, z in ((-0.004, -0.02, 0.742), (-0.012, -0.012, 0.81), (0.008, 0, 0.885), (0.055, 0, 0.945), (0.13, 0, 0.962), (0.2, 0, 0.965), (0.265, 0, 1.012), (0.345, 0, 1.034), (0.44, 0, 1.032))]
    R = [0.08, 0.081, 0.068, 0.05, 0.036, 0.054, 0.043, 0.02, 0.002]
    k.add("plume", blade(spline(P, n=33), np.interp(np.linspace(0, 8, 33), np.arange(9), R), np.cross(H, (0, 0, 1.0)), 0.82), WHITE, "head", surface="hair")
    k.add("brow", ell(HC + (-0.006, -0.012, 0.054), (0.08, 0.077, 0.044)), WHITE, "head", surface="hair")
    k.add("back", ell(HC + (-0.004, 0.034, 0.0), (0.077, 0.052, 0.085)), WHITE, "head", surface="hair")
    # the locks that fall before the face: one great one over the far eye to a point, a short one behind the near eye
    k.add("lock", blade([(-0.026, -0.062, 0.75), (-0.045, -0.08, 0.7), (-0.043, -0.09, 0.65), (-0.026, -0.094, 0.602)], [0.058, 0.047, 0.031, 0.004], (0.35, -1, 0), 0.6), WHITE, "head", surface="hair")
    k.add("side", blade([(0.07, -0.02, 0.75), (0.079, -0.036, 0.7), (0.072, -0.054, 0.645)], [0.036, 0.026, 0.004], (1, -0.3, 0), 0.6), WHITE, "head", surface="hair")
    # its torn end
    for i, (a, b, r) in enumerate((((0.3, 1.026), (0.39, 1.0), 0.018), ((0.33, 1.03), (0.425, 1.05), 0.016), ((0.2, 0.95), (0.262, 0.912), 0.026))):
        p, q = (H * t[0] + (0, 0, t[1]) for t in (a, b))
        k.add(f"wispy{i}", blade([p, (p + q) / 2, q], [r, r * 0.7, 0.002], np.cross(H, (0, 0, 1.0)), 0.6), WHITE, "head", surface="hair")


# ---- the eye: a blue half moon under the slant of the hair, a dark rim below it, a white slit ------------------------------------
LID = [(-1.0, -0.28), (-0.4, 0.22), (0.15, 0.66), (0.62, 0.98), (0.86, 0.72), (0.98, 0.25), (0.96, -0.2), (0.75, -0.62), (0.35, -0.9), (-0.1, -0.98), (-0.55, -0.82), (-0.88, -0.55)]


def look(u, v):
    c = np.tile(srgb(BLUE), (len(u), 1))
    c[np.hypot((u - 0.02) / 0.82, (v - 0.12) / 0.84) > 1] = srgb(INK)
    c[np.hypot((u + 0.08) / 0.24, (v + 0.12) / 0.46) < 1] = srgb("#0A5A86")
    c[np.hypot((u + 0.08) / 0.12, (v + 0.12) / 0.34) < 1] = srgb(GLINT)
    return c


def darkrai(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    vs = dict(voxel=0.0068, smooth=4)
    add_scarf(k, skin_of(k, **vs))
    add_arms(k)
    add_head(k)
    add_rags(k)
    k.build(band=0.004, wband=0.025, **vs)
    add_hair(k)
    k.build(name="hair", voxel=0.0062, smooth=5)                                              # apart, so that its edge on the dark head is a clean one
    n = unit(0.42, -0.9, 0.02); p = sibling("tripluma").steady(k, HC + np.array([0.03, -0.064, -0.012]), n, reach=0.0024)
    o = polygon([tuple(q[:2]) for q in spline([(*q, 0) for q in LID], per=3, closed=True)])
    def eyes(state):
        shown = state in ("Open", "Fierce")
        k.decal(p, n, (0.042, 0.036), eye_look(state, look, srgb(NIGHT), srgb(INK if shown else BLUE), line=0.17), eps=0.005, rings=28, segs=96, outline=o)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    darkrai(*args())
