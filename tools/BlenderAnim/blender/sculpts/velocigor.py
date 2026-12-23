# Velocigor (No. 2617 of our own, grown from Accelgor) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/velocigor.py -- <the export's Velocigor.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2617-Velocigor.jpg) and its three-view sheet: Accelgor unwound and
# drawn up into a lean insect of a ninja: a red hood with a pale band across two lit eyes, a thick cowl, bands crossed on
# its breast, a short mantle, and the new thing, the trailing scarves: two from the hood's knot, one from the cowl, two
# down the back and the broad sash off its hip, all streaming back to +X; black jointed limbs with claws, and a ringed
# abdomen between two red tails of cloth. The drawing stands it on one toe; at rest here both feet are down, the one on
# -X on its toe before it, a dancer's stance.
# The bones: armR and armL stand at its elbows and legR and legL near its knees, so the upper arms and thighs are the
# body's; the head's joint lies in its breast, so the head follows it only in part.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, loop, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
grid = sibling("hexmagistra").grid
lit_tube = sibling("brawlhood").lit_tube
streamer = sibling("uxinous").streamer
strap = sibling("throjutsu").strap
share = sibling("carillone").share
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
stroke, rt = sibling("dryadeon").stroke, sibling("raitenko")
ease, clip = sibling("aurelias").ease, sibling("somnarna").clip

HOOD, HOODLT, HOODDK = "#641E2A", "#7F2C36", "#3E121E"
RED, REDLT, REDDK = "#7E2230", "#9E343D", "#501725"
BRIGHT, BRIGHTLT, BRIGHTDK = "#952833", "#B53E44", "#5F1B27"
SHELL, SHELLLT, SHELLDK = "#363335", "#5A5557", "#201E21"
JOINT, BELLY, BELLYLT, BELLYDK = "#6A2E36", "#55282D", "#743C3E", "#341519"
PALE, WHITE, CLAW, CLAWLT = "#CDBCB9", "#F0E9E4", "#4E4248", "#8E7D83"
INK, OLIVE, EYE, EYELT = "#1E1A1C", "#59604A", "#C6EFB4", "#F4FFEC"
CAM = (0.52, -0.85, 0.17)
CLOTH = lambda a, c, d: [(0, d), (0.42, a), (0.75, a), (1, c)]
BLACK = [(0, SHELLDK), (0.45, SHELL), (0.78, SHELL), (1, SHELLLT)]

H = np.array([0.0, -0.004, 0.566])


# ==== the body and the hood ==================================================================================================
def add_body(b):
    k = b.k
    b.add("chest", ell((0, 0.002, 0.425), (0.063, 0.048, 0.052)), RED, "body", surface="cloth")
    b.add("waist", tube([(0, 0.002, 0.42), (0, 0.004, 0.365), (0, 0.004, 0.33)], [0.05, 0.039, 0.042]), RED, "body", surface="cloth")
    b.add("hips", ell((0, 0.004, 0.306), (0.052, 0.043, 0.036)), BELLY, "body", surface="shell")
    b.add("thighR", tube([(0.034, 0.002, 0.298), (0.046, -0.012, 0.235), (0.05, -0.014, 0.178)], [0.035, 0.034, 0.0225]), SHELL, "body", surface="shell")
    b.add("thighL", tube([(-0.034, 0.0, 0.298), (-0.052, -0.044, 0.248), (-0.06, -0.078, 0.193)], [0.035, 0.034, 0.0225]), SHELL, "body", surface="shell")
    k.paint(lambda P: inside(P[:, 2] - 0.352, 0.003) * inside(np.abs(P[:, 0]) - (0.012 + 0.5 * np.clip(P[:, 2] - 0.277, 0, 1)), 0.003) * inside(P[:, 1], 0.003), BELLYLT, on=["waist", "hips"])
    b.add("neck", tube([(0, 0.0, 0.44), (0, 0.0, 0.53)], [0.046, 0.046]), HOODDK, "head", surface="cloth")
    b.add("hood", ell(H, (0.071, 0.076, 0.079)), HOOD, "head", surface="cloth")
    b.add("jaw", ell(H + (0, -0.026, -0.034), (0.054, 0.05, 0.045)), HOOD, "head", surface="cloth")
    b.add("peak", tube([H + (0, 0.0, 0.026), H + (0, 0.05, 0.05), H + (0, 0.09, 0.062)], [0.054, 0.041, 0.013]), HOOD, "head", surface="cloth")
    k.paint(lambda P: 0.6 * smoothstep(0.6, 0.645, P[:, 2]), HOODLT, on=["hood", "peak"])
    k.paint(lambda P: 0.6 * smoothstep(0.03, 0.08, P[:, 1]) * inside(P[:, 2] - 0.59, 0.03), HOODDK, on=["hood", "peak"])


def add_mask(b, tree):
    """The pale band the eyes look out of, its white hem above, and the hood's folds."""
    at = caster(tree, lambda u, z: (np.array([0, 0.004, z]) + np.array([math.sin(u * 15), -math.cos(u * 15), 0]) * 0.2, -np.array([math.sin(u * 15), -math.cos(u * 15), 0])))
    r = math.radians(1) / 15
    put = lambda n, O, c, l, s=0.007: b.add(n, cutout(at, [(a * r, z) for a, z in O], l, s, 0.011), c, "head", fuse=False, surface="cloth")
    top = [(-68, 0.611), (-45, 0.607), (-20, 0.603), (0, 0.602), (20, 0.603), (45, 0.607), (68, 0.611)]; low = [(72, 0.577), (56, 0.561), (34, 0.553), (14, 0.557), (0, 0.562), (-14, 0.557), (-34, 0.553), (-56, 0.561), (-72, 0.577)]
    put("band", top + low, PALE, 0.0026)
    put("bandhem", [(a, z + 0.005) for a, z in top] + [(a, z - 0.003) for a, z in top[::-1]], WHITE, 0.0055)
    put("bridge", [(-4, 0.597), (0, 0.584), (4, 0.597), (2.5, 0.572), (0, 0.565), (-2.5, 0.572)], WHITE, 0.0042)
    # the lower cloth's edge over the nose, and its folds
    E = np.array([(-76, 0.574), (-56, 0.5585), (-34, 0.5505), (-14, 0.555), (0, 0.5605), (14, 0.555), (34, 0.5505), (56, 0.5585), (76, 0.574)])
    P = at(E[:, 0] * r, E[:, 1], np.full(len(E), 0.002)); lit_tube(b, "maskhem", P, [0.003] + [0.0055] * 7 + [0.003], "head", CLOTH(HOOD, HOODLT, HOODDK), seg=8, per=5)
    for i, (Q, w) in enumerate(([[(-52, 0.545), (-20, 0.536), (12, 0.541)], 0.0032], [[(60, 0.547), (34, 0.531), (4, 0.525)], 0.0034], [[(-30, 0.632), (-4, 0.628), (24, 0.634)], 0.003], [[(74, 0.6), (92, 0.612), (120, 0.6)], 0.0034], [[(80, 0.625), (104, 0.632), (134, 0.62)], 0.0034], [[(-74, 0.6), (-94, 0.61), (-122, 0.597)], 0.0034])):
        put(f"fold{i}", [(x * 60, y) for x, y in stroke([(x / 60, y) for x, y in Q], w)], HOODDK, 0.0022, 0.005)
    # the knot behind, and the feelers
    b.add("knot", outward(ell((0.012, 0.078, 0.566), (0.018, 0.016, 0.017), sub=3)), HOODLT, "head", fuse=False, surface="cloth")
    for s, tip in ((1, (0.082, -0.022, 0.712)), (-1, (-0.052, -0.052, 0.715))):
        a = np.array((0.031 * s, -0.052, 0.619)); m = a * 0.55 + np.array(tip) * 0.45 + (-0.006, -0.012, 0.004)
        lit_tube(b, f"feeler{s}", [a - (0, -0.006, 0.01), a * 0.8 + m * 0.2, m, m * 0.35 + np.array(tip) * 0.65 + (-0.002, -0.004, 0), tip], [0.0055, 0.0055, 0.0078, 0.0075, 0.001], "head", [(0, SHELLDK), (0.5, SHELL), (1, "#6A4B52")], seg=9, per=4, surface="shell")
        lit_tube(b, f"barb{s}", [a * 0.85 + m * 0.15, a * 0.5 + m * 0.5 + (-0.012, -0.004, 0.0), a * 0.42 + m * 0.58 + (-0.015, -0.006, 0.012)], [0.005, 0.0045, 0.0008], "head", BLACK, seg=8, per=3, surface="shell")


# ==== the wrappings ==========================================================================================================
def add_wraps(b, tree):
    band = lambda n, P, w, c, l: strap(b, n, tree, P, w, c[1], c[0], "body", lift=l, sunk=0.012 + l, edge=0.13, per=7)
    B, R_ = (BRIGHT, BRIGHTLT, "#8A2635"), (RED, REDLT, REDDK)
    # crossed on the breast, the one from the +X shoulder uppermost; then round the waist
    band("under", [(-0.06, -0.025, 0.462), (-0.02, -0.05, 0.43), (0.024, -0.048, 0.4), (0.05, -0.016, 0.378), (0.054, 0.02, 0.37)], [0.036, 0.04, 0.036, 0.028], R_, 0.0065)
    band("over", [(0.066, -0.02, 0.456), (0.034, -0.05, 0.428), (-0.012, -0.052, 0.396), (-0.045, -0.03, 0.366), (-0.048, 0.01, 0.35)], [0.036, 0.042, 0.038, 0.03], B, 0.0135)
    for i, (z, t, c) in enumerate(((0.372, 0.012, R_), (0.352, -0.012, B), (0.334, 0.008, R_))):
        lit_tube_loop(b, f"belt{i}", [(0.05 * math.sin(q), 0.004 - 0.043 * math.cos(q), z + t * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.0105, CLOTH(*c), flat=0.75)
    # the cowl: thick turns of cloth, each at its own tilt
    for i, (z, rx, ry, r, tx, ty, c) in enumerate(((0.466, 0.077, 0.064, 0.0215, 0.012, 0.014, B), (0.49, 0.071, 0.063, 0.0215, -0.014, 0.012, R_), (0.513, 0.066, 0.064, 0.019, 0.01, 0.016, (BRIGHT, BRIGHTLT, BRIGHTDK)), (0.53, 0.066, 0.068, 0.0135, -0.006, 0.02, (HOOD, HOODLT, HOODDK)))):
        lit_tube_loop(b, f"cowl{i}", [((rx + 0.004 * math.sin(3 * q + i)) * math.sin(q), 0.002 - (ry + 0.004 * math.cos(2 * q + i)) * math.cos(q), z + tx * math.sin(q) - ty * math.cos(q) + 0.003 * math.sin(4 * q + 2 * i)) for q in np.linspace(0, 2 * math.pi, 16, endpoint=False)], r, CLOTH(*c), wave=i)
    # the short mantle over the shoulders
    nu, nv = 97, 12; a = np.linspace(28, 332, nu); q = np.radians(a); G = np.zeros((nu, nv, 3))
    for j, v in enumerate(np.linspace(0, 1, nv)):
        sh = np.abs(np.sin(q)) ** 1.5; rx = np.interp(v, [0, 0.4, 0.75, 1], [0.056, 0.092, 0.112, 0.118]); ry = np.interp(v, [0, 0.4, 0.75, 1], [0.05, 0.064, 0.07, 0.071])
        f = 1 + 0.035 * v * np.cos(9 * q + 1) + 0.02 * v * np.cos(14 * q)
        G[:, j] = np.stack([rx * f * np.sin(q), 0.004 - ry * f * np.cos(q), 0.484 - v * (0.05 + 0.02 * sh + 0.012 * np.cos(3 * q + 0.6)) - 0.01 * v * v], -1)
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); n /= np.linalg.norm(n, axis=2, keepdims=True); n *= np.sign((n[..., 0] * G[..., 0]).sum()); fold = np.cos(9 * q + 1)[:, None] * np.linspace(0, 1, nv)[None]
    grid(b, "mantle", G, ramp(np.clip(0.5 + 0.25 * n[..., 2] + 0.22 * fold, 0, 1).ravel(), CLOTH(RED, REDLT, REDDK)).reshape(nu, nv, 3), REDDK, "body", thick=0.011)
    lit_tube(b, "mantlehem", G[::3, -1], [0.0062] * len(G[::3]), "body", CLOTH(BRIGHT, BRIGHTLT, REDDK), seg=8, per=2)


def lit_tube_loop(b, name, pts, r, cols, flat=1.0, wave=None):
    """A closed turn of cloth, lit from above, with the twist of its folds drawn round it."""
    V, F = loop(pts, r, seg=16, per=5); L = spline(pts, per=5, closed=True); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); n = (V - L[j]) / r
    if flat != 1.0:
        o = L[j] - L.mean(0); o[:, 2] = 0; o /= np.linalg.norm(o, axis=1, keepdims=True); V = V - o * ((V - L[j]) * o).sum(1, keepdims=True) * (1 - flat)
    t = 0.5 + 0.42 * (n @ unit(0.2, -0.4, 0.9))
    if wave is not None:
        an = np.arctan2(n[:, 2], np.hypot(n[:, 0], n[:, 1]) * np.sign((n[:, :2] * (L[j] - L.mean(0))[:, :2]).sum(1))); g = np.cos(3 * an + 2 * math.pi * 3 * j / len(L) + wave); t = t + 0.24 * g; V = V + n * (0.0022 * g)[:, None]
    b.add(name, outward((V, F)), None, "body", tint=ramp(np.clip(t, 0, 1), cols), fuse=False, surface="cloth")


# ==== the scarves ============================================================================================================
def add_scarves(b):
    def sc(n, P, W, c, bone="body", tw=None, th=0.0105):
        streamer(b, n, P, W, [th] * (len(W) - 1) + [0.004], [(0, c[2]), (0.25, c[0]), (0.7, c[0]), (1, c[1])], bone, face=(0.55, -0.62, 0.56), twist=tw, dark=0.6, n=54)
    A, B, C = (HOOD, HOODLT, HOODDK), (RED, REDLT, REDDK), (BRIGHT, BRIGHTLT, BRIGHTDK)
    sc("ribbonA", [(0.012, 0.082, 0.568), (0.058, 0.128, 0.6), (0.118, 0.165, 0.607), (0.172, 0.198, 0.578), (0.222, 0.232, 0.6), (0.246, 0.254, 0.648), (0.283, 0.272, 0.668)], [0.016, 0.036, 0.046, 0.044, 0.046, 0.034, 0.003], A, "head", [0, 10, -10, 15, -5, 10, 0])
    sc("ribbonB", [(0.012, 0.082, 0.564), (0.055, 0.13, 0.552), (0.112, 0.172, 0.56), (0.17, 0.212, 0.532), (0.23, 0.25, 0.515), (0.283, 0.28, 0.54), (0.308, 0.292, 0.572)], [0.016, 0.034, 0.042, 0.046, 0.046, 0.034, 0.003], B, "head", [0, -10, 10, -15, 10, 0, 0])
    sc("scarf", [(0.03, 0.05, 0.497), (0.088, 0.108, 0.462), (0.15, 0.158, 0.456), (0.212, 0.198, 0.49), (0.276, 0.236, 0.482), (0.33, 0.268, 0.446), (0.366, 0.284, 0.462)], [0.026, 0.044, 0.056, 0.058, 0.054, 0.04, 0.003], C, "body", [0, 12, -12, 10, -10, 5, 0])
    sc("tailA", [(0.016, 0.055, 0.482), (0.036, 0.098, 0.425), (0.075, 0.136, 0.39), (0.124, 0.168, 0.396), (0.165, 0.196, 0.372)], [0.024, 0.036, 0.04, 0.034, 0.003], B, "body", [0, -10, 10, -5, 0])
    sc("tailB", [(-0.02, 0.055, 0.482), (-0.022, 0.1, 0.408), (0.008, 0.142, 0.352), (0.05, 0.175, 0.34), (0.088, 0.202, 0.312)], [0.024, 0.036, 0.04, 0.034, 0.003], A, "body", [0, 10, -10, 5, 0])
    sc("sash", [(0.03, -0.034, 0.342), (0.074, 0.0, 0.325), (0.124, 0.066, 0.312), (0.186, 0.13, 0.312), (0.25, 0.186, 0.282), (0.306, 0.232, 0.222), (0.35, 0.262, 0.214)], [0.026, 0.038, 0.052, 0.072, 0.082, 0.052, 0.003], C, "body", [0, 0, 5, -8, 8, 0, 0], 0.0115)


# ==== the abdomen ============================================================================================================
AX = spline([(0.0, 0.02, 0.322), (0.012, 0.082, 0.262), (0.03, 0.142, 0.188), (0.044, 0.182, 0.118)], n=40)


def add_abdomen(b):
    n = 40; T, A, B = frames(AX, face=(0, 0.75, 0.66)); t = np.linspace(0, 1, n); R = np.interp(t, [0, 0.2, 0.5, 0.8, 0.94, 1], [0.03, 0.047, 0.055, 0.041, 0.018, 0.002])
    seg = 24; a = np.linspace(0, 2 * math.pi, seg, endpoint=False); ring = (t * 7.0) % 1; r = R * (0.95 + 0.09 * np.sqrt(ring)); r[-1] = 0.001
    V = (AX[:, None] + A[:, None] * (np.cos(a)[None] * r[:, None])[..., None] + B[:, None] * (np.sin(a)[None] * r[:, None])[..., None]).reshape(-1, 3)
    F = [[i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j] for i in range(n - 1) for j in range(seg)] + [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    up = np.tile(np.sin(a), n); q = np.clip(0.42 + 0.3 * up + 0.25 * np.repeat(ring, seg) - 0.45 * (np.repeat(ring, seg) < 0.16), 0, 1)
    b.add("abdomen", outward((V, F)), None, "body", tint=ramp(q, [(0, BELLYDK), (0.45, BELLY), (0.8, BELLYLT), (1, "#8E4A48")]), fuse=False, surface="shell")
    # the two tails of cloth that sheathe it, open behind and below, their edges turned
    for s in (1, -1):
        nu, nv = 40, 13; G = np.zeros((nu, nv, 3)); u = np.linspace(0, 1, nu); idx = u * (n - 1) * (1.0 if s > 0 else 0.93)
        g = lambda X: np.stack([np.interp(idx, np.arange(n), X[:, i]) for i in range(3)], 1); c, x, y, rr = g(AX), g(A), g(B), np.interp(idx, np.arange(n), R)
        for j, v in enumerate(np.linspace(-1, 1, nv)):
            w = np.sqrt(np.clip(np.sin(np.pi * np.clip(0.2 + 0.8 * u, 0, 1)), 0.0, 1)); an = np.radians(-8 + v * 58 * (0.25 + 0.75 * w)); k = rr + 0.013 + 0.008 * np.abs(v) ** 3 + 0.006 * u
            G[:, j] = c + (x * s * np.cos(an)[:, None] + y * np.sin(an)[:, None]) * k[:, None] + np.outer(np.clip(u - 0.85, 0, 1) / 0.15, (0.004 * s, 0.022, -0.026))
        C = CLOTH(RED, REDLT, REDDK) if s > 0 else CLOTH(HOOD, HOODLT, HOODDK); q = np.clip(0.55 + 0.35 * np.cos(np.linspace(-1, 1, nv) * 5)[None] * np.linspace(0.5, 1, nu)[:, None] - 0.1, 0, 1)
        grid(b, f"coat{s}", G, ramp(np.broadcast_to(q, (nu, nv)).ravel(), C).reshape(nu, nv, 3), REDDK, "body", thick=0.0105, axis=(0.02, 0.1))
        edge = np.vstack([G[2:, 0], G[-1, ::3], G[2:, -1][::-1]]); lit_tube(b, f"coathem{s}", edge[::3], [0.004] + [0.0062] * (len(edge[::3]) - 2) + [0.004], "body", CLOTH(BRIGHT, BRIGHTLT, REDDK), seg=8, per=3)


# ==== the limbs ==============================================================================================================
ELBOWS = {"R": ((0.078, 0.004, 0.452), (0.126, 0.012, 0.368)), "L": ((-0.078, 0.004, 0.452), (-0.13, -0.012, 0.36))}


def claw(b, name, p, d, side, l, r, bone, hook=0.35):
    d, c = unit(*d), unit(*side); p = np.array(p, float); L = [p - d * r, p + d * l * 0.35 + c * l * 0.09, p + d * l * 0.7 + c * l * 0.05, p + d * l - c * l * hook * 0.4]
    V, F = tube(L, [r * 0.9, r, r * 0.65, 0.001], seg=9, per=4); b.add(name, outward((V, F)), None, bone, tint=ramp(np.clip((V - p) @ d / l, 0, 1), [(0, SHELLDK), (0.3, CLAW), (1, CLAWLT)]), fuse=False, surface="shell")


def bone_of(b, name, P, r0, r1, bone, bulge=1.25):
    """A length of black shell: narrow at its joints, swelling below the first, its far end cut like a cuff."""
    P0, P1 = np.array(P[0], float), np.array(P[1], float); m = P0 * 0.62 + P1 * 0.38
    lit_tube(b, name, [P0, m + (np.array(P[2]) if len(P) > 2 else 0), P1], [r0, max(r0, r1) * bulge, r1], bone, BLACK, seg=14, per=7, surface="shell")


def add_limbs(b):
    ball = lambda n, p, r, bone, c=JOINT: b.add(n, outward(ell(p, (r, r, r), sub=3)), c, bone, fuse=False, surface="shell")
    for A, s, E, W, way, back in (("R", 1, (0.126, 0.012, 0.368), (0.155, -0.036, 0.292), (0.25, -0.42, -1.0), (0.85, -0.1, 0.4)), ("L", -1, (-0.13, -0.012, 0.36), (-0.128, -0.112, 0.398), (0.25, -0.62, 0.75), (-0.8, -0.3, -0.3))):
        bone = "arm" + A; E, W = np.array(E), np.array(W); S = np.array((0.078 * s, 0.004, 0.452)); d = unit(*(W - E)); o = unit(*(np.array(back) - d * (np.array(back) @ d)))
        bone_of(b, "upper" + A, (S, E), 0.0225, 0.0165, "body", 1.05); ball("elbow" + A, E, 0.0185, bone)
        bone_of(b, "fore" + A, (E + d * 0.01, W), 0.0175, 0.0145, bone, 1.32); ball("wrist" + A, W, 0.0142, bone)
        # the thorns down the forearm's outer edge
        for i, (t, l) in enumerate(((0.3, 0.04), (0.62, 0.032))):
            p = E + (W - E) * t + o * 0.016; claw(b, f"thorn{A}{i}", p, o * 0.55 - d * 0.85, o, l, 0.0075, bone, -0.2)
        w = unit(*way); x = np.cross(w, o); x = unit(*x); n = unit(*np.cross(x, w)); c = W + w * 0.026
        R = np.stack([x, n, w], 1); V, F = ell((0, 0, 0), (0.0185, 0.0135, 0.0235), sub=3); b.add("palm" + A, outward((V @ R.T + c, F)), SHELL, bone, fuse=False, surface="shell")
        for i, (u, l) in enumerate(((-0.012, 0.056), (0.002, 0.064), (0.015, 0.054))):
            p = c + w * 0.015 + x * u; q = p + w * 0.026 + x * u * 0.6 + n * 0.006
            lit_tube(b, f"finger{A}{i}", [p, q], [0.0088, 0.008], bone, BLACK, seg=9, per=4, surface="shell"); claw(b, f"nail{A}{i}", q, w + x * u * 9 - n * 0.35, n, l, 0.0082, bone)
        p = c - x * 0.017 - w * 0.002; claw(b, "thumb" + A, p, w * 0.75 - x * 0.75, n, 0.05, 0.0085, bone)
    for A, s, K, Q, toe in (("R", 1, (0.05, -0.016, 0.172), (0.052, 0.018, 0.078), (0.062, -0.034, 0.012)), ("L", -1, (-0.061, -0.082, 0.186), (-0.056, -0.044, 0.088), (-0.062, -0.082, 0.012))):
        bone = "leg" + A; K, Q, toe = np.array(K), np.array(Q), np.array(toe)
        ball("knee" + A, K, 0.0225, bone); bone_of(b, "shin" + A, (K - (0, -0.002, 0.01), Q, (0, 0.006, 0)), 0.0195, 0.0145, bone, 1.32); ball("ankle" + A, Q, 0.0155, bone)
        lit_tube(b, "foot" + A, [Q - (0, 0, 0.008), (Q + toe) / 2 + (0, 0.004, -0.002), toe + (0, 0.006, 0.006)], [0.0155, 0.0165, 0.0135], bone, BLACK, seg=12, per=6, surface="shell")
        claw(b, "spur" + A, Q + (0, 0.008, -0.006), (0, 0.72, 0.62), (0, 0.5, -0.8), 0.052, 0.0095, bone, -0.3)
        for i, a in enumerate((-26, 2, 30)):
            q = math.radians(a * s + 8 * s); d = np.array([math.sin(q), -math.cos(q), -0.04]); claw(b, f"toe{A}{i}", toe + d * 0.006 + (0, 0, -0.0015), d, (0, 0, 1.0), 0.046, 0.0096, bone, 0.25)


ALMOND = [(-1.02, -0.72), (-0.55, -0.12), (0.0, 0.32), (0.55, 0.68), (1.02, 0.88), (0.92, 0.2), (0.6, -0.42), (0.05, -0.82), (-0.55, -0.92)]


def look(u, v):
    q = np.hypot((u - 0.06) / 0.98, (v + 0.12 - 0.4 * u) / 0.72); return ramp(q, [(0, EYELT), (0.4, EYELT), (0.56, EYE), (0.72, "#84996E"), (0.95, OLIVE), (1.4, "#3C4236")])


def velocigor(src, out):
    k = Kit(src, coat="cloth"); b = Bird(k)
    add_body(b); tree = b.skin(0.0055, 3); al = k.parts[:]
    k.parts = [p for p in al if p["bone"] == "head"]; head = b.skin(0.0055, 3); k.parts = [p for p in al if p["name"] in ("chest", "waist", "hips")]; trunk = b.skin(0.0055, 3); k.parts = al
    add_mask(b, head); add_wraps(b, trunk); add_scarves(b); add_abdomen(b); add_limbs(b)
    def weigh(P, W, bi):
        """The knees stand before their joints: the thighs' ends go with the shins."""
        for s, n in ((1, "legR"), (-1, "legL")):
            w = smoothstep(0.268, 0.198, P[:, 2]) * (P[:, 0] * s > 0) * (P[:, 2] < 0.27); W[:, bi[n]] += W[:, bi["body"]] * w; W[:, bi["body"]] *= 1 - w
        return W
    k.weigh = weigh
    loose = [p for p in k.parts if not p["fuse"] and not p["carve"]]
    b.build(voxel=0.0055, smooth=3, band=0.004, wband=0.03)
    # the elbows lie outside their joints: each upper arm goes over from the body to the arm's bone along its length
    for A, (S_, E_) in ELBOWS.items():
        bend = lambda P, S_=np.array(S_), E_=np.array(E_): smoothstep(0.15, 0.95, (P - S_) @ (E_ - S_) / ((E_ - S_) @ (E_ - S_)))
        share(b, k.ob, loose, ("upper" + A,), {"body": lambda P, f=bend: 1 - f(P), "arm" + A: bend})
    n = unit(0.52, -0.85, 0.0); p = np.array([0.0335, -0.073, 0.579])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0022), n * (s, 1, 1)) for s in (1, -1)]; half = (0.0262, 0.0178)
    def lay(state):
        O, st = (clip(ALMOND, 0.18, 0.55), "Open") if state == "Fierce" else (ALMOND, state)
        lay_eyes(k, st, E, half, O, look, PALE, INK, rimwide=1.16, shut=1.0, line=0.2, rings=32, segs=112, lift=0.0028, cut=True)
        rt.glass(b, st, E, half, O, look, scale=0.95, lift=0.0115)
    k_ob = k.ob
    ease(k_ob, {"head": 0.6})
    rt.states(b, lay)
    for ob in __import__("bpy").data.objects:
        if ob.name.startswith("eyes."):
            ease(ob, {"head": 0.6})
    k.export(out)


if __name__ == "__main__":
    velocigor(*args())
