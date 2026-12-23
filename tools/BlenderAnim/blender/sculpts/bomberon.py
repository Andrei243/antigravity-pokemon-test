# Bomberon (No. 2962 of our own, grown from Bombirdier) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bomberon.py -- <the export's Bomberon.glb> <out.glb>
#
# From its drawing: Bombirdier the stork grown into a hunched vulture: a heavy white body under high shoulders, great folded wings white at
# the shoulder and black below, their long feathers past the tail; the head sunk between them, a band of black feathers over the eyes
# like goggles and a bill as long as the head, hooked at its end; bare grey legs under feathered trousers. Bombirdier's apron is now a
# sling of old cloth from its far shoulder to the near hip, with a boulder in it (the new feature), on the side the front camera sees.
# px gives a place from the side view's pixels, enlarged. The head is written straight and then turned some way to -X, so that the
# camera sees the bill's length and not its point.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, tri, unit, smoothstep, spline, outward, sibling, args
_gl = sibling("glacirune")
Bird, ramp, cast = _gl.Bird, _gl.ramp, _gl.cast
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
so = sibling("somnarna")
caster = sibling("cerberhound").caster
states = sibling("raitenko").states
side = sibling("voltcourser").side

WHITE, SHADE, DEEP = "#B5BAC3", "#A3ACBC", "#8690A2"
BLACK, BLACK2, SLATE, MASK, INK = "#1E2329", "#2C333B", "#3B434C", "#1B1F25", "#101215"
BILL, BILLDK, BILLLT, HORN, LEG, LEGDK, CLAW = "#7C7472", "#575154", "#9A9290", "#5E5F64", "#5C5963", "#403E48", "#24242A"
CLOTH, CLOTHDK, CLOTHLT, ROCK, ROCKDK, ROCKLT = "#6E6349", "#443C2C", "#8C7F60", "#7C7770", "#524F4E", "#9C968C"
K = 0.00151
VOXEL = 0.0102


def px(X, Y, x=0.0):
    return np.array([x, -(X - 670) * K, (705 - Y) * K])


# --- the body -----------------------------------------------------------------------------------------------------
def add_body(b):
    def wide(shape, s):
        return shape[0] * (s, 1, 1), shape[1]
    b.add("trunk", wide(tube([px(752, 235), px(738, 320), px(705, 415), px(662, 482)], [0.118, 0.142, 0.157, 0.118], seg=30), 1.05), WHITE, "body")
    b.add("hump", ell(px(690, 205), (0.135, 0.115, 0.082), rot=(24, 0, 0)), WHITE, "body"); b.add("crop", ell(px(800, 245), (0.078, 0.066, 0.092), rot=(-8, 0, 0)), WHITE, "body")
    b.add("rump", tube([px(650, 470), px(605, 520), px(575, 550)], [0.1, 0.07, 0.036], seg=22), WHITE, "body"); b.add("shoulder", ell(px(700, 225, 0.115), (0.075, 0.105, 0.08), rot=(28, 0, 0)), WHITE, "body", mirror=True)
    b.add("neck", tube([px(765, 250), px(778, 195), px(778, 150)], [0.082, 0.066, 0.062], seg=24), WHITE, "head")
    b.add("thigh", tube([px(668, 470, 0.082), px(655, 525, 0.088), px(645, 556, 0.09)], [0.082, 0.066, 0.047], seg=20), WHITE, "leg{s}", mirror=True)
    b.paint(lambda P: 0.75 * smoothstep(0.36, 0.22, P[:, 2] + 0.25 * P[:, 1]), SHADE); b.paint(lambda P: 0.55 * smoothstep(0.0, 0.08, P[:, 1] + 0.02) * smoothstep(0.62, 0.45, P[:, 2]), SHADE)
    b.paint(lambda P: 0.55 * inside(np.hypot(P[:, 0] / 0.09, (P[:, 2] - 0.745) / 0.03) - 1, 0.4) * smoothstep(-0.13, -0.17, P[:, 1]), SHADE)


def add_plumage(b, tree):
    """Broad tufts at the hump, the neck's foot and the trousers' hems; the coat's own marks, a few strokes of shade."""
    rs = np.random.RandomState(4); n = 0
    def tuft(a, z, y0, L, w, tone, bone="body", lift=0.25, down=(0, 0, -1.0)):
        nonlocal n
        p, m = cast(tree, a, z, y0)
        if p is None:
            return
        d = np.array(down, float); d = unit(*(d - m * (d @ m))); q = p + m * (0.004 if abs(a) > 100 else -0.01)
        V, F = lick([q - d * L * 0.3 - m * 0.026, q + d * L * 0.25 + m * 0.01, q + d * L * 0.7 + m * (0.012 + lift * 0.02), q + d * L + m * (0.008 + lift * 0.05)], [w * 0.55, w, w * 0.72, 0.0012], m, 0.36); b.add(f"tuft{n}", (V, F), None, bone, tint=ramp((V - q) @ d / L, [(-0.1, WHITE if z > 0.6 else "#9BA2AF"), (0.45, "#A8AFBA"), (1, "#C1C6CD")]), fuse=False, surface="fur"); n += 1
    for z, y0, A, L, w, lift in ((0.735, 0.03, np.linspace(112, 248, 6), 0.105, 0.032, 0.5), (0.665, 0.04, np.linspace(120, 240, 6), 0.1, 0.035, 0.5), (0.42, 0.06, np.linspace(140, 222, 5), 0.12, 0.036, 0.4)):
        for i, a in enumerate(A):
            tuft(a + rs.uniform(-4, 4), z + rs.uniform(-0.012, 0.012), y0, L, w, "#BBBFC7" if i % 2 else WHITE, lift=lift)
    for z, y0, A, L, w in ((0.71, -0.13, (-62, -36, -12, 12, 36, 62), 0.1, 0.03), (0.64, -0.12, (-48, -20, 6, 30, 54), 0.105, 0.032)):
        for i, a in enumerate(A):
            tuft(a, z + 0.012 * (i % 2), y0, L, w, "#BBBFC7" if i % 2 else WHITE, lift=0.5)
    for s in (1, -1):
        for i in range(9):
            a = 2 * math.pi * i / 9 + 0.2; o = np.array([math.sin(a), -math.cos(a), 0]); p = px(645, 552, 0.09 * s) + o * 0.036
            b.add(f"hem{i}{s}", lick([p + (0, 0, 0.034), p + o * 0.007 - (0, 0, 0.004), p + o * 0.004 - (0, 0, 0.05 + 0.014 * (i % 2))], [0.018, 0.0195, 0.001], o, 0.55), SHADE if i % 2 else "#A0A7B4", "leg" + ("R" if s > 0 else "L"), fuse=False, surface="fur")
    at = lambda a0, z0, y0: caster(tree, lambda u, v: (np.array([math.sin(math.radians(a0) + u / 0.15), -math.cos(math.radians(a0) + u / 0.15), 0]) * 0.55 + (0, y0, z0 + v), -np.array([math.sin(math.radians(a0) + u / 0.15), -math.cos(math.radians(a0) + u / 0.15), 0])))
    for i, (a, z, y0) in enumerate(((-24, 0.5, -0.06), (-42, 0.43, -0.05), (14, 0.545, -0.08), (-12, 0.4, -0.04), (36, 0.52, -0.06), (-34, 0.325, -0.02), (-55, 0.35, -0.02), (170, 0.4, 0.0), (195, 0.52, 0.0))):
        b.add(f"mark{i}", cutout(at(a, z, y0), so.stroke([(-0.02, 0.01), (-0.008, -0.008), (0.004, -0.012), (0.014, -0.004), (0.02, 0.012)], 0.0085), 0.0028, 0.006, 0.02), SHADE, "body", fuse=False, surface="fur")


# --- the folded wing ------------------------------------------------------------------------------------------------
SH, AX, FORE, LONG = px(714, 188), np.array([0, 0.4654, -0.8851]), np.array([0, -0.8851, -0.4654]), 0.845


def shell(s, q, off=0.0):
    """The folded wing: s from the shoulder to the tip of its longest feather, q from its hind edge (-1) to its fore edge (1)."""
    s, q = np.asarray(s, float), np.asarray(q, float)
    w = np.interp(s, [0, 0.05, 0.15, 0.35, 0.55, 0.75, 1.05], [0.05, 0.1, 0.135, 0.142, 0.112, 0.082, 0.045]); m = np.interp(s, [0, 0.35, 0.75, 1.05], [0.0, 0.0, -0.016, -0.012])
    x = np.interp(s, [-0.035, 0.012, 0.06, 0.16, 0.35, 0.6, 0.8, 1.05], [0.045, 0.125, 0.176, 0.214, 0.232, 0.232, 0.24, 0.25]) - 0.055 * np.abs(q) ** 2.2 + off
    return SH + AX * (s * LONG)[..., None] + FORE * (m + q * w)[..., None] + np.array([1.0, 0, 0]) * x[..., None]


def quill(b, name, q0, q1, dq, s0, s1, off, stops, tip=0.36, thick=0.013, sharp=1.0, rim=0.62):
    """A feather of the folded wing from q0 at its root to q1 at its end, its rim and its shaft darker, so that each parts from the next."""
    t = np.unique(np.concatenate([np.linspace(0, 1 - tip, 6), 1 - tip * np.cos(np.linspace(0, math.pi / 2, 7)) * 0.998]))
    g = np.where(t < 1 - tip, 1.0, np.clip(1 - ((t - 1 + tip) / tip) ** 2, 0, 1) ** (0.5 * sharp) * 0.96 + 0.04); j = np.linspace(-1, 1, 9)
    A = np.repeat((s0 + (s1 - s0) * t)[:, None], 9, 1); Q = (q0 + (q1 - q0) * t)[:, None] + dq * g[:, None] * j[None]
    P = shell(A, Q, off + 0.007 * t[:, None] - 0.006 * j[None] ** 2); V, F = sheet(lambda u, v: P, len(t), 9, thick)
    J = np.tile(j, len(t)); T = np.repeat(t, 9); C = ramp(T, stops) * np.where(np.abs(J) > 0.8, rim, np.where(np.abs(J) < 0.1, 0.84, np.where(J < 0, 1.08, 0.97)))[:, None]
    b.add(name, outward((V, F)), None, "wing{s}", tint=np.vstack([C, C]), fuse=False, mirror=True, surface="fur")


def add_wings(b):
    nu, nv = 26, 21; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); S = 0.56 * u; Q = (-0.96 + 1.92 * v) * (1 - 0.75 * u ** 5); V, F = sheet(lambda a, c: shell(S, Q, -0.006), nu, nv, 0.03); c = np.where((S < 0.24 - 0.12 * Q).ravel()[:, None], srgb(WHITE), srgb(BLACK2)); b.add("wingplate", outward((V, F)), None, "wing{s}", tint=np.vstack([c, c]), fuse=False, mirror=True, surface="fur")
    D = [(0, BLACK2), (0.5, BLACK2), (1, BLACK)]; D2 = [(0, SLATE), (0.6, SLATE), (1, BLACK2)]; W = [(0, WHITE), (0.55, WHITE), (0.85, "#A5ABB6"), (1, "#A7AFBF")]
    for i, (q0, q1, s1, w) in enumerate(((0.62, 0.45, 0.7, 0.23), (0.42, 0.55, 0.79, 0.25), (0.22, 0.6, 0.87, 0.29), (0.0, 0.42, 0.945, 0.33), (-0.22, 0.08, 1.0, 0.37), (-0.45, -0.38, 0.96, 0.36), (-0.68, -0.76, 0.86, 0.3))):      # the long black flight feathers
        quill(b, f"primary{i}", q0, q1, w, 0.3, s1, 0.004 + 0.0065 * (3 - abs(i - 4) * 0.9), D, sharp=1.15)
    for i, q in enumerate((0.74, 0.47, 0.2, -0.07, -0.34, -0.61, -0.84)):                                                                # the row over their roots
        quill(b, f"second{i}", q, q * 0.94 - 0.02, 0.185, 0.16, (0.52, 0.55, 0.585, 0.6, 0.6, 0.585, 0.55)[i], 0.026 + 0.0045 * (i % 2), D2)
    for r, (n, d, off, w) in enumerate(((7, 0.0, 0.037, 0.175), (6, -0.1, 0.046, 0.19), (5, -0.185, 0.053, 0.21), (4, -0.255, 0.058, 0.27))):                      # the white of the shoulder, in three rows
        for i in range(n):
            q = 0.84 - 1.68 * (i + 0.5 * (r % 2)) / (n - 0.5 if r % 2 else n - 1); e = 0.355 - 0.125 * q + d + 0.012 * (i % 2); quill(b, f"covert{r}{i}", q, q, w, max(e - 0.24, -0.035), e, off + 0.0045 * (i % 2), W, thick=0.012, rim=0.86)
    for i, (a, L, tone) in enumerate(((-0.42, 0.29, BLACK2), (0.42, 0.29, BLACK2), (-0.2, 0.325, SLATE), (0.2, 0.325, SLATE), (0.0, 0.335, BLACK2))):   # the tail, let down behind the legs
        d = unit(math.sin(a) * 0.75, 0.52, -0.86); p = np.array([a * 0.09, 0.115, 0.32]); f = unit(math.sin(a) * 0.5, 0.86, 0.5); V, F = lick([p, p + d * L * 0.4, p + d * L * 0.8, p + d * L], [0.03, 0.037, 0.034, 0.0015], f, 0.32); b.add(f"tail{i}", (V, F), None, "tail", tint=ramp((V - p) @ d / L, [(0, tone), (0.6, tone), (1, BLACK)]), fuse=False, surface="fur")
    for i, (x, dx) in enumerate(((-0.036, -0.2), (0.036, 0.2), (0.0, 0.0))):
        p = np.array([x, 0.1, 0.3]); d = unit(dx, 0.62, -0.8); b.add(f"rumptuft{i}", lick([p - d * 0.03, p + d * 0.045, p + d * 0.095, p + d * 0.14], [0.034, 0.039, 0.027, 0.001], unit(0, 0.8, 0.6), 0.45), SHADE if i < 2 else "#A0A7B4", "body", fuse=False, surface="fur")


def add_legs(b):
    kw = dict(fuse=False, mirror=True, surface="scales"); kn, an = px(632, 590, 0.094), px(660, 668, 0.099)
    L = [px(645, 555, 0.09), kn, (kn + an) / 2 + (0, -0.002, 0), an]; V, F = tube(L, [0.03, 0.0265, 0.0235, 0.025], seg=16, per=7); z = V[:, 2]; b.add("shank", outward((V, F)), None, "leg{s}", tint=ramp(np.where((z * 46) % 1.0 < 0.2, 0.0, 1.0), [(0, LEGDK), (1, LEG)]), **kw); b.add("knee", outward(ell(kn, (0.03, 0.031, 0.03), sub=3)), LEG, "leg{s}", **kw); b.add("ankle", outward(ell(an - (0, 0, 0.012), (0.03, 0.034, 0.028), sub=3)), LEG, "leg{s}", **kw)
    for i, (a, Lg) in enumerate(((-24, 0.13), (6, 0.15), (38, 0.13), (172, 0.075))):
        w = math.radians(a + 8); d = np.array([math.sin(w), -math.cos(w), 0]); o = an - (0, 0, 0.012); z0 = 0.0185; P = [o, o * (1, 1, 0) + d * Lg * 0.45 + (0, 0, 0.03), o * (1, 1, 0) + d * Lg * 0.78 + (0, 0, z0 + 0.003), o * (1, 1, 0) + d * Lg + (0, 0, z0)]
        b.add(f"toe{i}", outward(tube(P, [0.0245, 0.021, 0.0175, 0.0165], seg=12, per=4)), LEG, "leg{s}", **kw); b.add(f"claw{i}", lick([P[3] + (0, 0, 0.003), P[3] + d * 0.026 + (0, 0, 0.006), P[3] + d * 0.05 - (0, 0, 0.004), P[3] + d * 0.056 - (0, 0, 0.0165)], [0.0155, 0.0135, 0.008, 0.001], np.cross(d, (0, 0, 1.0)), 0.8), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


# --- the sling and its stone ----------------------------------------------------------------------------------------
def add_sling(b, tree):
    """One cloth right round the body: a strap over the far shoulder that opens before the near hip into a sack, its rim standing off."""
    na, nv = 150, 17; a = np.linspace(-180, 180, na, endpoint=False); T = [-180, -140, -100, -75, -50, -25, 0, 22, 45, 68, 90, 112, 140, 180]
    val = lambda y: np.interp(a, T, y); mid = val([0.545, 0.61, 0.665, 0.67, 0.625, 0.55, 0.455, 0.378, 0.332, 0.326, 0.35, 0.39, 0.455, 0.545]); wid = val([0.055, 0.055, 0.06, 0.07, 0.09, 0.12, 0.165, 0.195, 0.2, 0.18, 0.125, 0.075, 0.058, 0.055]); sack = val([0, 0, 0, 0, 0, 0.12, 0.5, 0.88, 1.0, 0.82, 0.38, 0.08, 0, 0])
    v = np.linspace(0, 1, nv); R = np.zeros((na, nv)); Zz = mid[:, None] + wid[:, None] * (0.5 - v)[None]; Y0 = np.interp(Zz, [0.2, 0.34, 0.46, 0.63, 0.75], [-0.01, -0.02, -0.055, -0.095, -0.06])
    for i in range(na):
        d = np.array([math.sin(math.radians(a[i])), -math.cos(math.radians(a[i])), 0])
        for j in range(nv):
            h = tree.ray_cast(Vector(np.array([0, Y0[i, j], Zz[i, j]]) + d * 0.7), Vector(-d)); R[i, j] = np.linalg.norm(np.array(h[0]) - (0, Y0[i, j], Zz[i, j])) if h[0] is not None else 0.13
    for _ in range(7):                                                               # drawn taut over the hollows
        R = np.maximum(R, (np.roll(R, 1, 0) + np.roll(R, -1, 0)) / 2)
    for _ in range(3):
        R = (np.roll(R, 1, 0) + 2 * R + np.roll(R, -1, 0)) / 4
    bulge = np.interp(v, [0, 0.12, 0.35, 0.62, 0.85, 1.0], [0.118, 0.134, 0.15, 0.135, 0.075, 0.012]); wave = np.sin(v[None] * 15 + np.radians(a)[:, None] * 2.3 + 0.6 * np.sin(np.radians(a) * 5)[:, None]) * 0.65 + 0.35 * np.sin(v[None] * 27 - np.radians(a)[:, None] * 3.1)
    r = R + 0.012 + bulge[None] * sack[:, None] + wave * (0.0035 + 0.0045 * sack[:, None]); droop = -0.012 * sack[:, None] * np.sin(np.pi * v)[None] 
    A = np.radians(a)[:, None]; P = np.stack([np.sin(A) * r, -np.cos(A) * r + Y0, Zz + droop], -1); P = np.concatenate([P, P[:1]], 0); V, F = sheet(lambda q, w: P, na + 1, nv, 0.013); wv = np.concatenate([wave, wave[:1]], 0).ravel(); e = np.tile(np.minimum(v, 1 - v), na + 1)
    C = ramp(wv, [(-0.9, CLOTHDK), (-0.25, "#5C523C"), (0.3, CLOTH), (0.95, CLOTHLT)]) * np.where(e < 0.04, 1.22, 1.0)[:, None]; b.add("sling", outward((V, F)), None, "body", tint=np.clip(np.vstack([C, C * 0.62]), 0, 1), fuse=False, surface="cloth")
    # the boulder: a rough block of flat faces, each with its own light
    rs = np.random.RandomState(12); q = math.radians(42); w = np.array([math.sin(q), -math.cos(q), 0]); c = np.array([0, -0.05, 0.422]) + w * 0.204; D = rs.normal(size=(34, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); V, F = hull(c + D * np.array([0.101, 0.1, 0.1]) * rs.uniform(0.93, 1.05, (34, 1)), merge=9.0); C = np.zeros((len(V), 3))
    for f in F:
        n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); C[f] = ramp(n @ unit(-0.1, -0.35, 0.93), [(-0.4, ROCKDK), (0.35, ROCK), (0.95, ROCKLT)])[0] * rs.uniform(0.94, 1.05)
    b.add("boulder", (V, F), None, "body", tint=C, fuse=False, surface="shell")


# --- the head, written straight ahead and then turned -----------------------------------------------------------------
G, HN, YAW = 1.16, px(778, 165), math.radians(-24)
hx = lambda X, Y, x=0.0: HN + (px(X, Y, x) - HN) * G


def turn(V):
    c, s = math.cos(YAW), math.sin(YAW); Q = np.asarray(V, float) - HN; return np.stack([Q[..., 0] * c - Q[..., 1] * s, Q[..., 0] * s + Q[..., 1] * c, Q[..., 2]], -1) + HN


def way(d):
    return turn(np.array(d, float) + HN) - HN


def add_head(b):
    g = np.array([1, 1, 1]) * G; b.add("skull", ell(hx(782, 135), np.array([0.07, 0.078, 0.064]) * g, rot=(6, 0, 0)), WHITE, "head"); b.add("face", ell(hx(822, 140), np.array([0.059, 0.062, 0.05]) * g, rot=(10, 0, 0)), WHITE, "head"); b.add("nape", ell(hx(760, 150), np.array([0.06, 0.05, 0.062]) * g), WHITE, "head"); b.add("chops", ell(hx(812, 176), np.array([0.05, 0.05, 0.034]) * g), WHITE, "head")
    b.add("brow", tube([hx(858, 128, 0.026), hx(836, 120, 0.05), hx(806, 112, 0.062)], np.array([0.016, 0.019, 0.013]) * G, seg=12), MASK, "head", mirror=True)


def add_face(b, tree):
    """The black band like goggles, the crown's torn feathers over it, the great hooked bill."""
    M = [(742, 118), (752, 108), (766, 113), (772, 103), (786, 108), (796, 97), (806, 104), (820, 98), (830, 106), (844, 103), (852, 113), (868, 118), (873, 134), (868, 152), (852, 163), (838, 172), (830, 163), (818, 172), (810, 160), (796, 164), (790, 152), (774, 154), (770, 143), (754, 142), (756, 131)]
    for s in (1, -1):
        O = [(hx(X, Y)[1], hx(X, Y)[2]) for X, Y in M]; f = side(tree, (-s, 0, 0)); b.add(f"mask{s}", cutout(f, O, 0.0056, 0.01, 0.012), MASK, "head", fuse=False, surface="fur")
    b.add("bridge", outward(tube([hx(862, 116, 0.0), hx(845, 104, 0.0), hx(826, 99, 0.0)], np.array([0.012, 0.0125, 0.004]) * G, seg=12)), MASK, "head", fuse=False, surface="fur"); b.add("bridgeside", outward(tube([hx(866, 122, 0.004), hx(862, 124, 0.024), hx(852, 122, 0.043)], np.array([0.013, 0.0145, 0.009]) * G, seg=12)), MASK, "head", fuse=False, mirror=True, surface="fur")
    for i, (X, Y, U, W, x, w) in enumerate(((800, 96, 770, 84, 0.0, 0.024), (780, 98, 742, 92, 0.018, 0.022), (780, 98, 742, 94, -0.018, 0.022), (762, 108, 728, 112, 0.0, 0.024), (820, 96, 792, 84, 0.022, 0.018), (820, 96, 792, 84, -0.022, 0.018), (752, 128, 726, 142, 0.03, 0.022), (752, 128, 726, 142, -0.03, 0.022))):
        p, q = hx(X, Y, x), hx(U, W, x * 1.25); b.add(f"crownlock{i}", lick([p - (q - p) * 0.5, p, p + (q - p) * 0.6, q], np.array([w * 0.7, w, w * 0.65, 0.001]) * G, (0, 0.2, 1), 0.5), "#BBBFC7" if i % 2 else WHITE, "head", fuse=False, surface="fur")
    kw = dict(fuse=False, surface="shell"); P = [hx(846, 146), hx(880, 156), hx(912, 172), hx(938, 188), hx(954, 208), hx(955, 232), hx(951, 246)]; V, F = tube(P, np.array([0.044, 0.0415, 0.036, 0.0325, 0.0245, 0.0115, 0.0012]) * G, seg=24, per=7); L = spline(P, per=10); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); t = j / (len(L) - 1); T = np.gradient(L, axis=0); N = np.cross(T, (1.0, 0, 0)); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(N[:, 2:3] + 1e-9); up = ((V - L[j]) * N[j]).sum(1) / 0.045
    V = V * (0.84, 1, 1); C = ramp(up, [(-0.9, BILLDK), (-0.2, BILL), (0.45, "#867E7B"), (0.95, BILLLT)]); m = smoothstep(0.6, 0.64, t + 0.05 * up)[:, None]; C = C * (1 - m) + C * m * (srgb(HORN) / srgb(BILL)); b.add("bill", outward((V, F)), None, "head", tint=C, **kw)
    P = [hx(840, 172), hx(870, 180), hx(900, 200), hx(926, 215), hx(942, 218)]; V, F = tube(P, np.array([0.03, 0.028, 0.0245, 0.0195, 0.009]) * G, seg=20, per=6); b.add("lowbill", outward((V * (0.86, 1, 1), F)), None, "head", tint=ramp((V[:, 2] - np.interp(V[:, 1], [q[1] for q in P[::-1]], [q[2] for q in P[::-1]])) / 0.03, [(-1, "#4C474B"), (0.6, "#655E60")]), **kw)
    for s in (1, -1):
        Q = [hx(832, 160, 0.044 * s), hx(858, 167, 0.0385 * s), hx(885, 179, 0.0345 * s), hx(908, 196, 0.0305 * s), hx(930, 210, 0.0255 * s)]; b.add(f"gape{s}", outward(tube(Q, np.array([0.003, 0.0052, 0.005, 0.0045, 0.002]) * G, seg=8, per=5)), "#2E2A2F", "head", fuse=False)
        b.add(f"nostril{s}", ell(hx(878, 146, 0.0265 * s), np.array([0.005, 0.0135, 0.0045]) * G, rot=(28, 0, 0), sub=3), "#2E2A2F", "head", fuse=False)


def bomberon(src, out):
    k = Kit(src, coat="fur"); b = Bird(k); add_head(b); add_face(b, b.skin(VOXEL))
    for p in k.parts:
        p["V"] = turn(p["V"])
    n = len(k.parts); add_body(b); body = k.parts[n:]; held = k.parts; k.parts = [p for p in body if not p["name"].startswith(("thigh", "neck"))]; trunk = b.skin(VOXEL); k.parts = held; add_plumage(b, trunk); add_sling(b, trunk); add_wings(b); add_legs(b)
    parts = [p for p in k.parts if not p["fuse"]]; ob = b.build(voxel=VOXEL, smooth=5, band=0.012, wband=0.07); at = len(k.surfaces[k.name][0])
    for p in parts:                                                                 # the wing joint is low on the breast: its shoulder stays with the body, its tip goes with the bone
        if p["bone"] in ("wingR", "wingL"):
            g, o = ob.vertex_groups[p["bone"]], ob.vertex_groups["body"]
            for i, v in enumerate(p["V"]):
                w = 0.05 + 0.75 * float(smoothstep(-0.05, 0.62, ((v - SH) @ AX) / LONG)); g.add([at + i], w, "REPLACE"); o.add([at + i], 1 - w, "REPLACE")
        at += len(p["V"])
    P, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(P.tolist(), F); E = []
    for s in (1, -1):
        d = unit(*way((0.88 * s, -0.44, 0.1))); q = turn(hx(833, 138, 0.0)); h = T.ray_cast(Vector(q + d * 0.16), Vector(-d)); f = so.Face(T, np.array(h[0]), d, 1); back = way((0, 1.0, 0)); f.x = unit(*(back - d * (back @ d))); f.y = np.cross(f.n, f.x); f.y = f.y if f.y[2] > 0 else -f.y; f.at = caster(T, lambda u, v, f=f: (f.p + f.x * u + f.y * v + f.n * 0.05, -f.n)); E.append(f)
    g = 0.00245; A = [(x * g, y * g) for x, y in ((19, 11.5), (15, -2), (6, -11), (-6, -11.5), (-15, -6), (-18, -1.5))]
    def lay(state):
        for i, f in enumerate(E):
            iris = so.oval(9.5 * g, 9.5 * g, (-2.5 * g, -2.5 * g), n=22); iris = so.clip(iris, 3.6 * g, 0.35) if hasattr(so, "clip") else iris; L = [([(u * 1.2, v * 1.2) for u, v in A], INK, None, 0.0062), (A, "#8D8580", None, 0.0078), (iris, "#D4D6D2", None, 0.0094), (so.oval(4.2 * g, 4.6 * g, (-3.6 * g, -2.8 * g), n=16), INK, None, 0.011), (so.oval(1.5 * g, 1.5 * g, (-1.6 * g, -0.6 * g), n=10), "#FFFFFF", None, 0.0126)]
            if state in ("Open", "Fierce"):
                so.eye(b, f, f"eye{i}", state, L, (12.5 * g, 12 * g), INK, brow=(-0.08, 0.42), line=0.3, fine=0.012)
            else:
                n0 = len(k.parts); so.eye(b, f, f"eye{i}", state, L, (19 * g, 13 * g), "#96989D", line=0.34, fine=0.012, width=1.0)
                for p in k.parts[n0:]:
                    p["V"] = p["V"] + f.n * 0.0045                                        # over the band's own thickness
    states(b, lay); k.export(out)


if __name__ == "__main__":
    bomberon(*args())
