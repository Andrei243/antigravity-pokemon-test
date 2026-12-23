# Jellicrown (No. 2593 of our own, grown from Jellicent) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/jellicrown.py -- <the export's Jellicrown.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2593-Jellicrown.jpg): Jellicent grown into a king of the deep: a deep
# blue head like a glass heart under a tall crown of five drawn-out points set with lit gems, Jellicent's great puff
# become a ruff of foam that is his beard, a moustache curled at its ends, foam brows over two lit eyes; puffed sleeves of
# purple and teal, a teal hem, a sheaf of long tentacles edged with lace, and from his shoulders a torn cape of membrane
# that trails out behind him to the side the game's front camera sees.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, unit, spline, spread, frames, outward, inside, smoothstep, on_ell, sibling, args

sp = sibling("sporemonarch")
Bird, ramp, steady, lay_eyes, frill, cutout, states = sp.Bird, sp.ramp, sp.steady, sp.lay_eyes, sp.frill, sp.cutout, sp.states
glass = sibling("raitenko").glass
share = sibling("carillone").share

BLUE, BLUELT, VIOLET, DEEP = "#3F4DA6", "#5B80D0", "#6446A6", "#2B3478"
FOAM, FOAMLT, FOAMDK = "#8FBCE6", "#C0E2F6", "#5C88C2"
CROWN, CROWNLT, CROWNDK, GEM = "#86C6DC", "#B8EEEC", "#6C80C4", "#B8FFEE"
PURPLE, PURPLEDK, TEAL, TEALDK, TEALLT = "#6A2F8C", "#43205F", "#3F9E9E", "#27686F", "#7FD6CC"
LACE, ROPE, EYE, INK = "#8C86D2", "#39418F", "#D8FFFA", "#1B1F52"

HC, HR = np.array([0.0, -0.004, 0.775]), np.array([0.152, 0.14, 0.1])
RUFFZ, SLEEVE = 0.69, np.array([0.186, -0.012, 0.622])


# ==== the head and the body: deep blue glass =====================================================================================
def add_body(b):
    for s in (1, -1):
        b.add(f"dome{s}", ell(HC + (0.042 * s, 0, 0.004), (0.112, 0.135, 0.1), sub=5), BLUE, "head")
    b.add("jaw", ell(HC + (0, 0, -0.03), (0.135, 0.128, 0.075)), BLUE, "head")
    for s in (1, -1):
        b.add(f"belly{s}", ell((0.03 * s, 0.0, 0.612), (0.098, 0.108, 0.088)), BLUE, "body")
    b.add("core", ell((0, 0, 0.675), (0.12, 0.115, 0.06)), BLUE, "body")
    b.paint(lambda P: smoothstep(0.785, 0.86, P[:, 2]) * 0.75, BLUELT)
    b.paint(lambda P: smoothstep(0.075, 0.14, np.abs(P[:, 0])) * smoothstep(0.79, 0.74, P[:, 2]) * smoothstep(0.66, 0.7, P[:, 2]) * 0.8, VIOLET)
    b.paint(lambda P: smoothstep(0.62, 0.53, P[:, 2]) * 0.6, DEEP)
    b.paint(lambda P: smoothstep(0.07, 0.02, np.linalg.norm((P - HC - (0, -0.13, -0.002)) * (0.8, 0.5, 1.2), axis=1)) * 0.55, "#4A78C4")
    b.paint(lambda P: smoothstep(0.014, 0.002, np.abs(P[:, 0])) * smoothstep(0.6, 0.55, P[:, 2]) * inside(P[:, 1], 0.02) * 0.8, DEEP)


def at_head(tree, c=HC):
    """u: radians round from straight ahead toward +X, v: the height."""
    def at(u, v, l):
        G = []
        for a, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            d = np.array([-math.sin(a), math.cos(a), 0]); o = np.array([0, c[1], z]) - d * 0.4; q = tree.ray_cast(Vector(o), Vector(d)); G.append((np.array(q[0]) if q[0] is not None else o + d * 0.27) - d * h)
        return np.array(G)
    return at


def add_gloss(b, tree):
    at = at_head(tree); oval = lambda u, v, ru, rv, t=0.0: [(u + ru * math.cos(q) * math.cos(t) - rv * 7 * math.sin(q) * math.sin(t), v + ru / 7 * math.cos(q) * math.sin(t) + rv * math.sin(q) * math.cos(t)) for q in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    for i, (o, c) in enumerate(((oval(-0.86, 0.828, 0.2, 0.017, 0.5), "#9DB0EE"), (oval(-0.42, 0.846, 0.07, 0.008, 0.2), "#9DB0EE"), (oval(1.0, 0.824, 0.17, 0.014, -0.4), "#8CA4E8"), (oval(0.72, 0.848, 0.07, 0.007), "#5FCFC8"))):
        b.add(f"gloss{i}", cutout(lambda u, v, l: at(np.asarray(u), np.asarray(v), l), o, 0.0026, 0.007, 0.03), c, "head", fuse=False, surface="skin")
    for i, (u, z, r) in enumerate(((0.75, 0.588, 0.012), (-0.7, 0.6, 0.014), (0.6, 0.57, 0.007))):
        b.add(f"glint{i}", cutout(lambda u, v, l: at(np.asarray(u), np.asarray(v), l), oval(u, z, r * 9, r), 0.0026, 0.007, 0.03), "#6E86D8", "body", fuse=False, surface="skin")


# ==== the crown ==================================================================================================================
def add_crown(b):
    """Five points drawn out of one jelly: a flaring band round the crown of the head, dipping to a peak over the brow."""
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n; d = np.array([math.sin(a), -math.cos(a), 0]); c = HC + (0, 0.004, 0)
        b.add(f"band{i}", tube([c + d * 0.072 + (0, 0, 0.084), c + d * 0.066 + (0, 0, 0.115), c + d * 0.071 + (0, 0, 0.148)], [0.0185, 0.0125, 0.0105], seg=8, per=3), CROWN, "head")
    for i, (a, top, out_, r) in enumerate(((0, 1.049, 0.076, 0.0225), (74, 0.99, 0.132, 0.0175), (-74, 0.99, 0.132, 0.0175), (142, 0.996, 0.108, 0.0165), (-142, 0.996, 0.108, 0.0165))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); c = HC + (0, 0.004, 0); z0 = HC[2] + 0.125; h = top - z0
        P = [c + d * (0.068 + (out_ - 0.068) * g ** 1.5) + (0, 0, z0 - HC[2] + h * g) for g in (0, 0.25, 0.48, 0.66, 0.8, 0.9, 0.985)]
        b.add(f"point{i}", tube(P, [r * 1.6, r * 1.05, r * 0.72, r * 0.86, r * 0.98, r * 0.74, r * 0.34], seg=12, per=4), CROWN, "head")
    f = lambda x, z: on_ell(HC + (0, 0, 0), HR * (0.98, 0.985, 1.02), (x, -1, z))[0]
    b.add("peak", tube([f(0, 0.95), f(0, 0.62), f(0, 0.4)], [0.026, 0.017, 0.005], seg=10), CROWN, "head")
    for s in (1, -1):
        b.add(f"peak{s}", tube([f(0.4 * s, 0.95), f(0.17 * s, 0.68), f(0.02 * s, 0.5)], [0.02, 0.013, 0.006], seg=10), CROWN, "head")
    b.paint(lambda P: smoothstep(0.935, 0.86, P[:, 2]) * 0.75, CROWNDK)
    b.paint(lambda P: smoothstep(0.95, 1.02, P[:, 2]) * 0.8, CROWNLT)
    b.paint(lambda P: smoothstep(0.02, 0.05, P[:, 1]) * smoothstep(0.9, 0.95, P[:, 2]) * 0.45, "#5C94B4")


def add_gems(b, tree):
    at = at_head(tree, HC + (0, 0.004, 0))
    G = [(0.0, 0.915, 0.0125, 0.0175), (0.0, 0.947, 0.0068, 0.0095), (0.0, 0.97, 0.005, 0.0068), (0.0, 0.888, 0.006, 0.0068), (0.0, 1.017, 0.0046, 0.0085), (0.25, 0.935, 0.0045, 0.0055), (-0.25, 0.935, 0.0045, 0.0055), (0.4, 0.905, 0.0062, 0.0082), (-0.4, 0.905, 0.0062, 0.0082), (0.72, 0.908, 0.0085, 0.0118),
         (-0.72, 0.908, 0.0085, 0.0118), (1.15, 0.906, 0.0095, 0.013), (-1.15, 0.906, 0.0095, 0.013), (1.3, 0.945, 0.0046, 0.0062), (-1.3, 0.945, 0.0046, 0.0062), (1.65, 0.9, 0.0065, 0.008), (-1.65, 0.9, 0.0065, 0.008), (2.3, 0.905, 0.008, 0.011), (-2.3, 0.905, 0.008, 0.011), (3.14, 0.905, 0.009, 0.012)]
    for i, (a, z, rx, rz) in enumerate(G):
        p, q = at([a], [z], [0.001])[0], at([a], [z + 0.008], [0.001])[0]; d = np.array([math.sin(a), -math.cos(a), 0]); up = unit(*(q - p)); up = up if up[2] > 0.5 else np.array([0, 0, 1.0]); n = unit(*(d - up * (d @ up))); x = np.cross(up, n)
        V, F = ell((0, 0, 0), (rx, rz, 0.0055), sub=2); b.add(f"gem{i}", outward((V @ np.stack([x, up, n]) + p, F)), GEM if i % 3 else "#8CF5DC", "head", fuse=False, glow=(0.4, 0.9, 0.8), surface="skin")


# ==== the foam ===================================================================================================================
def foam_places():
    """The ruff right round, thicker at the shoulders, and the beard it falls into before him: (middle, radius)."""
    rs = np.random.RandomState(2593); B = []
    for i in range(22):
        a = 2 * math.pi * i / 22; g = abs(math.sin(a)); r = 0.034 + 0.008 * g + rs.uniform(-0.005, 0.005); R = 0.142 + 0.014 * g
        B.append(((R * math.sin(a), -0.93 * R * math.cos(a), RUFFZ + 0.004 * math.sin(3 * i) + 0.01 * g), r))
    for i in range(13):
        a = 2 * math.pi * (i + 0.5) / 13; g = abs(math.sin(a)); B.append(((0.148 * math.sin(a), -0.137 * math.cos(a), RUFFZ + 0.034 + 0.012 * g), 0.021 + rs.uniform(-0.004, 0.005)))
    for z, w, n, r in ((0.662, 0.098, 6, 0.032), (0.631, 0.078, 5, 0.031), (0.602, 0.052, 4, 0.028), (0.578, 0.026, 2, 0.025), (0.556, 0.0, 1, 0.021)):
        for i in range(n):
            x = (w * (2 * i / (n - 1) - 1) if n > 1 else 0.0) + rs.uniform(-0.005, 0.005)
            B.append(((x, -0.124 - 0.026 * math.cos(x / 0.11 * 1.2) + (0.67 - z) * 0.03, z + rs.uniform(-0.006, 0.006) + 0.07 * abs(x) * (z < 0.65)), r * rs.uniform(0.88, 1.14)))
    return B


def add_foam(b, tree):
    B = foam_places(); C = np.array([c for c, _ in B]); R = np.array([r for _, r in B])
    for i, (c, r) in enumerate(B):
        b.add(f"puff{i}", ell(c, (r, r, r * 0.96), sub=3), FOAM, "body")
    def fold(P):
        d = np.sort(np.linalg.norm(P[:, None] - C[None], axis=2) - R[None], axis=1); return smoothstep(0.0075, 0.001, d[:, 1] - d[:, 0]) * 0.8
    b.paint(lambda P: smoothstep(0.1, 0.9, ((P - C[np.argmin(np.linalg.norm(P[:, None] - C[None], axis=2) - R[None], axis=1)]) @ unit(-0.25, -0.55, 0.8)) / 0.032) * 0.7, FOAMLT)
    b.paint(fold, FOAMDK)


def add_beard(b):
    """The moustache with its curled ends, the brows, and a few bubbles come loose."""
    for s, t in ((1, "R"), (-1, "L")):
        P = [(0.004, -0.166, 0.728), (0.03, -0.173, 0.736), (0.062, -0.17, 0.724), (0.095, -0.16, 0.706), (0.127, -0.144, 0.707), (0.143, -0.133, 0.728), (0.133, -0.139, 0.747), (0.117, -0.147, 0.741), (0.12, -0.146, 0.73)]
        for j, (o, f, col) in enumerate((((0, 0, 0), 1.0, FOAM), ((0, -0.0055, 0.0065), 0.62, FOAMLT))):
            b.add(f"tache{j}{t}", outward(tube([np.array(p) * (s, 1, 1) + o for p in P], np.array([0.013, 0.021, 0.0215, 0.0175, 0.0135, 0.0105, 0.0085, 0.0065, 0.004]) * f, seg=12, per=4)), col, "head", fuse=False, surface="skin")
        for j, (x, z, L) in enumerate(((0.034, 0.7, 0.024), (0.062, 0.69, 0.026), (0.09, 0.682, 0.02))):
            b.add(f"wisp{j}{t}", outward(tube([(x * s, -0.166 + 0.12 * x, z + 0.016), (x * 1.05 * s, -0.166 + 0.12 * x, z), ((x + 0.012) * s, -0.158 + 0.12 * x, z - L * 0.7)], [0.0125, 0.0105, 0.002], seg=8, per=3)), FOAM, "head", fuse=False, surface="skin")
        for j, (x, z, r) in enumerate(((0.0225, 0.028, 0.0095), (0.034, 0.036, 0.0125), (0.0485, 0.038, 0.0128), (0.0625, 0.034, 0.0105), (0.075, 0.0275, 0.0078), (0.0845, 0.0225, 0.0045))):
            d = unit(x / 0.14, -1, z / 0.09); p, m = on_ell(HC, (0.15, 0.137, 0.1), d); b.add(f"brow{j}{t}", ell(np.array([p[0] * s, p[1] - 0.003, p[2]]), (r * 1.15, r * 0.9, r), sub=2), FOAMLT if j in (1, 2) else FOAM, "head", fuse=False, surface="skin")
    for i, (p, r) in enumerate((((0.196, -0.03, 0.775), 0.012), ((0.214, 0.0, 0.752), 0.008), ((-0.196, -0.02, 0.778), 0.012), ((-0.211, 0.01, 0.755), 0.0075), ((-0.142, -0.075, 0.762), 0.0085))):
        b.add(f"bubble{i}", ell(p, (r,) * 3, sub=2), FOAMLT, "body", fuse=False, surface="skin")


# ==== sleeves, hem, tentacles ====================================================================================================
def add_sleeves(b):
    nu, nv = 60, 15
    for s, t in ((1, "R"), (-1, "L")):
        ax = unit(0.42 * s, -0.1, -1.0); x = unit(*np.cross((0, 1.0, 0), ax)); y = np.cross(ax, x); c = SLEEVE * (s, 1, 1); V, C = [], []
        for j in range(nv):
            f = j / (nv - 1); h = -math.cos(math.pi * f); r = math.sin(math.pi * f) ** 0.75
            for i in range(nu):
                a = 2 * math.pi * i / nu; w = 7 * a; g = 0.072 * r * (1 + 0.075 * abs(math.sin(w / 2)) ** 0.7 - 0.03); V.append(c + ax * h * 0.066 + (x * math.cos(a) + y * math.sin(a)) * g)
                m = abs((w / (2 * math.pi) + 0.5) % 1 - 0.5); slit = m < 0.13 * math.sin(math.pi * min(max((f - 0.12) / 0.78, 0), 1)) ** 0.8 + 0.02
                q = srgb(TEAL) if slit else srgb(PURPLEDK) * (1 - 2 * m) ** 1.5 + srgb(PURPLE) * (1 - (1 - 2 * m) ** 1.5); k = float(smoothstep(0.34, 0.12, f)); C.append(q * (1 - k) + srgb("#4C7FA8") * k)
        F = [[j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu)]
        b.add("sleeve" + t, outward((np.array(V), F)), None, "body", tint=np.array(C), fuse=False, surface="cloth")
        n = 8
        def at(a, v, c=c, ax=ax, x=x, y=y):
            r = 0.03 + 0.05 * v + 0.007 * v * np.cos(n * a); w = np.sin(n * a + 0.6 * np.sin(a)); return c + ax * (0.052 + 0.036 * v + 0.013 * v * w)[..., None] + x * (r * np.cos(a))[..., None] + y * (r * np.sin(a))[..., None]
        frill(b, "cuff" + t, at, n, [(0, PURPLEDK), (0.4, PURPLE), (1, "#7C48A4")], TEAL, "body", fold=lambda a: 0.35 * (0.5 - 0.5 * np.sin(n * a + 0.6 * np.sin(a))), nu=80, nv=6, thick=0.009, roll=0.0068)


def add_hem(b):
    n = 9
    def at(a, v):
        r = 0.07 + 0.062 * v + 0.01 * v * np.cos(n * a); w = np.sin(n * a + 0.7 * np.sin(2 * a)); return np.stack([r * np.sin(a), -0.95 * r * np.cos(a), 0.552 - 0.044 * v + 0.017 * v * w], -1)
    frill(b, "hem", at, n, [(0, DEEP), (0.35, "#4A74A8"), (0.8, TEAL), (1, TEALLT)], TEALLT, "body", fold=lambda a: 0.4 * (0.5 - 0.5 * np.sin(n * a + 0.7 * np.sin(2 * a))), nu=100, nv=5, thick=0.009, roll=0.0062)


def tentacle(b, name, bone, pts, r, wide, side, seed, tones):
    """A long rope that thins to a ribbon, and down one side of it a band of torn lace, rippled, that outlasts it."""
    rs = np.random.RandomState(seed); m = 46; L = spline(pts, n=m); t = np.linspace(0, 1, m); T, A, B = frames(L, face=(0.35, -0.9, 0.1)); R = r * np.interp(t, [0, 0.3, 0.75, 0.93, 1], [1.0, 0.92, 0.6, 0.42, 0.1])
    V, F = tube(L, R, seg=9, per=1); q = np.concatenate([[0, 0], np.arange(m), [m - 1, m - 1]]); base = ramp(t, tones[0])
    lit = np.clip(((V[:-2] - np.repeat(L[q], 9, axis=0)) / np.repeat(R[q], 9)[:, None]) @ unit(0.1, -0.6, 0.8), -1, 1); C = np.repeat(base[q], 9, axis=0) * (0.86 + 0.24 * lit)[:, None]
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([C, base[[0]], base[[-1]]]), fuse=False, surface="skin")
    k = 5; u = np.linspace(0.1, 0.985, 58); p1, p2 = rs.uniform(0, 6.3, 2); W = wide * np.interp(u, [0.1, 0.25, 0.6, 0.85, 1], [0.15, 0.8, 1.0, 0.85, 0.15]) * (0.8 + 0.24 * np.sin(31 * u + p1) + 0.16 * np.sin(53 * u + p2))
    P = np.stack([np.interp(u, t, L[:, i]) for i in range(3)], 1); S = np.stack([np.interp(u, t, A[:, i]) for i in range(3)], 1) * side; N = np.stack([np.interp(u, t, B[:, i]) for i in range(3)], 1); v = np.linspace(0, 1, k)
    G = P[:, None] + S[:, None] * (W[:, None] * v[None])[..., None] + N[:, None] * (0.011 * v[None] * np.sin(26 * u + p1)[:, None] * np.interp(u, [0.1, 0.4, 1], [0.2, 1, 0.8])[:, None])[..., None]
    V, F = outward(sheet(lambda x, y: G, 58, k, 0.0075)); C = ramp(np.repeat(u, k), tones[1]); e = np.tile(v, 58); C = np.where(((e > 0.4) & (e < 0.6) & (np.repeat(np.arange(58) % 4, k) < 2))[:, None], C * 0.62, C)
    b.add(name + "lace", (V, F), None, bone, tint=np.vstack([C, C]), fuse=False, surface="skin")


def add_tentacles(b):
    rope = [(0, "#2E3680"), (0.45, ROPE), (0.72, "#3F6BA6"), (0.9, "#62B4BC"), (1, "#9CE0D8")]; rope2 = [(0, "#2A2F72"), (0.5, "#4A3F98"), (0.8, "#6A62C0"), (1, "#8E9CE0")]
    lace = [(0, "#5B58B0"), (0.35, LACE), (0.65, "#6FA0C8"), (0.85, "#5FBDB4"), (1, "#94E2D4")]; lace2 = [(0, "#3C4C98"), (0.4, "#4A86AC"), (1, "#52B8AC")]
    # where each leaves the hem (degrees from the front, how far out), its bone, how far it drifts, where it ends, which side its lace is on
    T = [(-68, 0.07, 1, (-0.15, -0.02, 0.27), (-0.12, -0.03, 0.18), 0, -1, 0), (-38, 0.072, 0, (-0.06, -0.07, 0.17), (-0.02, -0.075, 0.125), 1, 1, 0), (-12, 0.074, 0, (0.0, -0.085, 0.2), (0.08, -0.08, 0.104), 0, 1, 0), (14, 0.074, 4, (0.09, -0.09, 0.22), (0.19, -0.075, 0.12), 1, -1, 0),
         (42, 0.072, 4, (0.16, -0.06, 0.25), (0.28, -0.04, 0.15), 0, 1, 0), (72, 0.07, 3, (0.2, 0.0, 0.3), (0.34, 0.03, 0.22), 1, -1, 0), (110, 0.066, 3, (0.13, 0.06, 0.24), (0.2, 0.09, 0.14), 0, 1, 1), (160, 0.06, 2, (0.05, 0.1, 0.22), (0.1, 0.13, 0.125), 1, -1, 1), (212, 0.06, 2, (-0.03, 0.09, 0.24), (0.0, 0.11, 0.15), 0, 1, 1), (252, 0.064, 1, (-0.09, 0.04, 0.2), (-0.07, 0.05, 0.13), 1, 1, 1),
         (-52, 0.03, 0, (-0.04, -0.03, 0.26), (-0.05, -0.04, 0.18), 0, 1, 1), (30, 0.03, 4, (0.05, -0.03, 0.24), (0.1, -0.02, 0.155), 0, -1, 1)]
    for i, (a, r, bone, mid, end, curl, side, kind) in enumerate(T):
        q = math.radians(a); o = np.array([r * math.sin(q), -r * math.cos(q), 0.565]); mid, end = np.array(mid), np.array(end); w = 0.022 * (-1) ** i; d = end - mid
        P = [o, o * (1.15, 1.15, 1) + (0, 0, -0.07), o * 0.5 + mid * 0.5 + (w * 0.4 - 0.02, 0, 0.02), mid + (-0.012, 0, 0.05), mid + d * 0.5 + (0.012 + w * 0.5, 0, -0.006), end, end + (0.018 if curl else 0.028, 0, 0.012 if curl else -0.004)]
        tentacle(b, f"tent{i}_", f"tentacle{bone}", P, 0.0145 if r > 0.05 else 0.012, 0.042 if kind == 0 else 0.034, side, 40 + i, (rope if i % 3 else rope2, lace if kind == 0 else lace2))


# ==== the cape ===================================================================================================================
def cape_at(u, v):
    """u from his -X shoulder (0) round the back to his +X one (1), v from the ruff to the torn hem: it streams back and to +X."""
    a = math.radians(292) - u * math.radians(224); a0 = a; top = np.stack([0.142 * np.sin(a0), -0.13 * np.cos(a0), np.full_like(u, 0.672)], -1)
    x = -0.3 + 0.85 * u + 0.04 * np.sin(math.pi * u); y = 0.05 + 0.19 * np.sin(math.pi * np.clip(u, 0, 1)) ** 0.8 + 0.09 * u; z = 0.25 + 0.05 * np.sin(math.pi * u) - 0.05 * u
    end = np.stack([x, y, z], -1); mid = top * 0.42 + end * 0.58 + np.stack([0.13 * (u - 0.4), 0.045 + 0.035 * np.sin(math.pi * u), 0.075 + 0 * u], -1) * (0.75 + 0.25 * np.sin(math.pi * u))[..., None]
    P = top * ((1 - v) ** 2)[..., None] + mid * (2 * v * (1 - v))[..., None] + end * (v ** 2)[..., None]
    fold = np.cos(2 * math.pi * 6.5 * u + 1.3 * np.sin(3 * u + 2 * v)); o = top - np.array([0, 0, 0.672]); o = o / np.linalg.norm(o, axis=-1, keepdims=True)
    return P + o * (0.021 * fold * smoothstep(0.02, 0.6, v))[..., None], fold


def add_cape(b):
    nu, nv = 121, 34; k = np.linspace(0, 1, nu); g = np.linspace(0, 1, nv)
    # the hem: long tongues at both edges, ragged points between, valleys that keep most of the cloth
    X = [0, 0.03, 0.075, 0.12, 0.155, 0.2, 0.245, 0.29, 0.33, 0.385, 0.43, 0.48, 0.525, 0.58, 0.63, 0.68, 0.72, 0.775, 0.815, 0.86, 0.905, 0.95, 0.985, 1]; Y = [0.86, 1.06, 1.0, 0.8, 0.9, 0.79, 0.91, 0.78, 0.9, 0.77, 0.93, 0.8, 0.9, 0.78, 0.95, 0.8, 0.92, 0.8, 0.93, 0.84, 0.98, 1.12, 1.06, 0.9]
    reach = np.interp(k, X, Y); U, W = np.meshgrid(k, g, indexing="ij"); V_ = W * reach[:, None]
    HOLES = [(0.075, 0.74, 0.013, 0.05), (0.27, 0.66, 0.016, 0.05), (0.47, 0.66, 0.02, 0.055), (0.66, 0.64, 0.016, 0.055), (0.9, 0.76, 0.014, 0.06), (0.94, 0.95, 0.008, 0.035)]; drop = np.zeros((nu - 1, nv - 1), bool)
    for hu, hv, ru, rv in HOLES:
        du, dv = (U - hu) / ru, (V_ - hv) / rv; r = np.sqrt(du * du + dv * dv) + 1e-9; near = (r > 0.45) & (r < 1.55); U = np.where(near, hu + du / r * ru, U); V_ = np.where(near, hv + dv / r * rv, V_)
        cu, cv = [(q[:-1, :-1] + q[1:, :-1] + q[:-1, 1:] + q[1:, 1:]) / 4 for q in (U, V_)]; drop |= ((cu - hu) / ru) ** 2 + ((cv - hv) / rv) ** 2 < 0.72
    G, fold = cape_at(U, V_); N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); h = 0.0055
    A, B = (G + N * h).reshape(-1, 3), (G - N * h).reshape(-1, 3); o = nu * nv; q = lambda i, j: i * nv + j; keep = ~drop; F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            if not keep[i, j]:
                continue
            c = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]; F += [c, [o + x for x in c[::-1]]]
            for (x, y), (di, dj) in zip(((c[0], c[1]), (c[1], c[2]), (c[2], c[3]), (c[3], c[0])), ((0, -1), (1, 0), (0, 1), (-1, 0))):
                if not (0 <= i + di < nu - 1 and 0 <= j + dj < nv - 1 and keep[i + di, j + dj]):
                    F.append([y, x, o + x, o + y])
    v = V_.ravel(); uu = U.ravel(); C = ramp(v, [(0, "#3F4AA2"), (0.25, "#5058B4"), (0.48, "#7452B2"), (0.66, "#5A7CC0"), (0.82, "#4FA8B6"), (1.0, "#74CEC4"), (1.2, "#9CE2DC")]); C = C * (0.86 + 0.17 * fold.ravel())[:, None]
    vein = np.exp(-(((uu * 13 + 0.4 * np.sin(6 * v)) % 1 - 0.5) / 0.09) ** 2) * smoothstep(0.1, 0.5, v); C = C * (1 - 0.3 * vein[:, None])
    V, F = outward((np.vstack([A, B]), F)); b.add("cape", (V, F), None, "body", tint=np.clip(np.vstack([C, C * 0.92]), 0, 1), fuse=False, surface="skin")
    # lit flecks down its two edges, on both faces
    for i, (u0, v0, r) in enumerate(((0.05, 0.45, 0.008), (0.045, 0.56, 0.0105), (0.075, 0.6, 0.0065), (0.04, 0.66, 0.0125), (0.03, 0.83, 0.0085), (0.17, 0.62, 0.0075), (0.955, 0.42, 0.0085), (0.965, 0.54, 0.012), (0.93, 0.6, 0.0075), (0.97, 0.66, 0.0095), (0.95, 0.86, 0.011), (0.965, 1.04, 0.008), (0.84, 0.62, 0.009), (0.78, 0.7, 0.007), (0.57, 0.6, 0.009), (0.38, 0.6, 0.008), (0.53, 0.48, 0.006))):
        p = cape_at(np.array([[u0]]), np.array([[v0]]))[0][0, 0]; d = 1e-3; n = unit(*np.cross(cape_at(np.array([[u0 + d]]), np.array([[v0]]))[0][0, 0] - p, cape_at(np.array([[u0]]), np.array([[v0 + d]]))[0][0, 0] - p)); w = unit(*(cape_at(np.array([[u0]]), np.array([[v0 + 0.02]]))[0][0, 0] - p)); x = np.cross(w, n)
        Q, H = ell((0, 0, 0), (r * 0.75, r * 1.3, 0.0088), sub=2); b.add(f"fleck{i}", outward((Q @ np.stack([x, w, n]) + p, H)), "#8FF2E4", "body", fuse=False, glow=(0.3, 0.9, 0.8), surface="skin")


def nod(k):
    """The head's joint stands at the crown of this head, so a nod swung the face from its top, down into the foam: head,
    foam, face and crown all take two fifths of its turn together, fading out at the shoulders."""
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        g = ob.vertex_groups; own = {g["body"].index, g["head"].index}
        for v in ob.data.vertices:
            if all(w.group in own for w in v.groups):
                h = 0.4 * float(smoothstep(0.6, 0.73, v.co.z))
                g["head"].add([v.index], h, "REPLACE"); g["body"].add([v.index], 1 - h, "REPLACE")


ROUND = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]


def look(u, v):
    r = np.sqrt(u * u + v * v); C = np.tile(srgb("#A8F2F0"), (len(u), 1)); C[r < 0.78] = srgb(EYE); return C


def jellicrown(src, out):
    k = Kit(src, coat="skin"); b = Bird(k); VOX = 0.0098
    add_body(b); tree = b.skin(VOX, 4)
    add_gloss(b, tree); add_beard(b); add_sleeves(b); add_hem(b); add_tentacles(b); add_cape(b)
    parts = [dict(name=p["name"], V=p["V"]) for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(voxel=VOX, smooth=4, band=0.008, wband=0.05)
    low = lambda V: 0.42 * smoothstep(0.6, 0.25, V[:, 2])
    share(b, ob, parts, ("cape", "fleck"), {"body": lambda V: 1 - low(V), "tentacle2": low})
    E = []
    for s in (1, -1):
        p, n = on_ell(HC, (0.15, 0.137, 0.1), (0.285 * s, -1, 0.02)); n = unit(0.22 * s, -1, 0.02); E.append((steady(k, p, n, reach=0.003), n))
    def lay(state):
        lay_eyes(k, state, E, (0.0208, 0.0252), ROUND, look, "#4668BA", INK, rimwide=1.2, shut=1.05, line=0.24, rings=20, segs=72)
        glass(b, state, E, (0.0208, 0.0252), ROUND, look, scale=0.9)
    states(b, lay)
    add_foam(b, tree); b.build(voxel=0.0086, smooth=3, band=0.004, wband=0.03, name="foam")
    add_crown(b); add_gems(b, b.skin(0.0068, 4)); b.build(voxel=0.0068, smooth=4, band=0.01, wband=0.03, name="crown")
    nod(k)
    k.export(out)


if __name__ == "__main__":
    jellicrown(*args())
