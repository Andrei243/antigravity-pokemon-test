# Alomatron (No. 2594 of our own, grown from Alomomola) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/alomatron.py -- <the export's Alomatron.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2594-Alomatron.jpg): Alomomola grown into a nurse of the open sea: a
# plump rose fish, its head a heart of two lobes, with great dark eyes under frilled lids; its two front fins become
# hands of long soft fingers held open; a sail on its back, two trailing fins under it, a ring of light round its tail's
# root; and behind it the veil, a train of membrane taller than the whole fish, rose at its root and sea green at its hem.
# The skeleton stands nose up; the drawing swims level. The fish hangs on the body's bone, the hands on the fins', and the
# veil takes the tail bone's turn little by little toward its hem.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, torus, srgb, unit, spline, outward, inside, smoothstep, on_ell, sibling, args

gl = sibling("glacirune")
Bird, ramp, vane, steady, lay_eyes = gl.Bird, gl.ramp, gl.vane, gl.steady, gl.lay_eyes
mark = sibling("gastromire").mark
line_on = sibling("reefcrown").line_on
states = sibling("raitenko").states
share = sibling("carillone").share

ROSE, ROSEDK, ROSELT, HOOD = "#EC94B0", "#C96890", "#F6B4C4", "#D97DA6"
LILAC, SEA, SEALT, MINT = "#C9A4DA", "#7CCFD6", "#A8E6E6", "#8FF0DC"
LIGHT, IRIS, INK, LINE = "#FF8ED8", "#4A2E58", "#22142E", "#8E3E66"
CAM = unit(0.52, -0.85, 0.17)

Z0 = 0.545
HC, HR = np.array([0.0, -0.115, Z0]), np.array([0.112, 0.1, 0.098])
ROOT = np.array([0.012, 0.125, Z0 + 0.022])
OUT = unit(0.8, 0.6, 0)                              # the way the veil spreads: broad to both of the game's cameras
FACE = unit(0.6, -0.8, 0)


# ==== the fish ===================================================================================================================
def add_body(b):
    b.add("trunk", ell((0, 0.0, Z0 + 0.002), (0.092, 0.125, 0.092), sub=5), ROSE, "body")
    b.add("stalk", tube([(0, 0.04, Z0 + 0.012), (0.002, 0.1, Z0 + 0.02), (0.012, 0.134, Z0 + 0.023)], [0.074, 0.044, 0.021], seg=20), ROSE, "body")
    b.add("face", ell(HC, HR, sub=5), ROSE, "body")
    for s in (1, -1):
        b.add(f"lobe{s}", ell(HC + (0.05 * s, 0.032, 0.046), (0.071, 0.066, 0.062)), HOOD, "body")
        b.add(f"gill{s}", ell(HC + (0.072 * s, 0.042, -0.018), (0.052, 0.05, 0.072)), HOOD, "body")
        b.add(f"cheek{s}", ell(HC + (0.05 * s, -0.045, -0.036), (0.056, 0.05, 0.044)), ROSE, "body")
    b.add("snout", ell(HC + (0, -0.078, -0.03), (0.052, 0.036, 0.03)), ROSE, "body")
    b.add("chin", ell(HC + (0, -0.052, -0.058), (0.058, 0.046, 0.03)), ROSE, "body")
    face = lambda P: np.linalg.norm((P - HC - (0, -0.03, -0.012)) / (0.108, 0.1, 0.092), axis=1) - 1
    b.paint(lambda P: inside(face(P), 0.05) * smoothstep(-0.055, -0.085, P[:, 1]), ROSELT)
    b.paint(lambda P: smoothstep(0.045, 0.01, P[:, 2] - HC[2] + 0.075) * smoothstep(-0.2, -0.15, P[:, 1]) * 0.7, LILAC)
    b.paint(lambda P: smoothstep(Z0 - 0.03, Z0 - 0.075, P[:, 2]) * smoothstep(-0.09, -0.02, P[:, 1]) * 0.85, SEALT)
    b.paint(lambda P: smoothstep(Z0 + 0.05, Z0 + 0.09, P[:, 2]) * smoothstep(-0.03, 0.0, P[:, 1]) * 0.55, ROSELT)
    b.paint(lambda P: smoothstep(0.012, 0.002, np.abs(P[:, 0])) * smoothstep(HC[2] + 0.06, HC[2] + 0.09, P[:, 2]) * smoothstep(-0.03, -0.05, P[:, 1]) * 0.6, ROSEDK)


def add_marks(b, tree):
    m = lambda name, x, z, r, sq=1.0, c=SEALT, mir=False, up=(0, 0, 1.0): (lambda p, n: mark(b, tree, name, p, n, r, "body", c, squash=sq, mirror=mir, up=up, lift=0.0026))(*on_ell(HC, HR, (x, -1, z)))
    m("drop", 0.0, 0.52, 0.0098, 1.75); m("dropfoot", 0.0, 0.3, 0.0058, 1.3)
    m("dropa", 0.25, 0.6, 0.0062, 1.5, "#FBD6E2", True, (0.55, 0, 1)); m("dropb", 0.29, 0.42, 0.0048, 1.3, "#FBD6E2", True, (0.5, 0, 1)); m("dropc", 0.14, 0.8, 0.0052, 1.5, "#FBD6E2", True, (0.25, 0, 1))
    for i, (x, z, r) in enumerate(((0.9, -0.36, 0.0082), (1.12, -0.24, 0.0072), (1.02, -0.52, 0.0055), (1.3, -0.38, 0.0055), (0.82, -0.52, 0.0045))):
        m(f"freckle{i}", x, z, r, 1.25, "#FBDDE6", True, (0.4, 0, 1))
    m("nostril", 0.17, -0.2, 0.0045, 0.7, LINE, True)
    for i, (x, y, r, sq) in enumerate(((0.05, 0.005, 0.0165, 0.75), (0.052, 0.045, 0.0075, 1.0), (0.034, 0.055, 0.006, 1.0), (0.078, 0.052, 0.0135, 0.8), (0.074, 0.088, 0.007, 0.9), (0.028, 0.025, 0.007, 1.0))):
        n = unit(x, 0, 0.09); mark(b, tree, f"spot{i}", np.array([0, y, Z0]) + n * 0.1, n, r, "body", MINT, squash=sq, mirror=True, up=(0, 1, 0), lift=0.0026)
    g = np.array([0, -0.3, HC[2] - 0.052]); f = (0, 1, 0)
    line_on(b.k, tree, "mouth", [g + (-0.053, 0, 0.0085), g + (-0.041, 0, 0.0), g + (-0.02, 0, -0.0015), g + (0, 0, 0.0025), g + (0.02, 0, -0.0015), g + (0.041, 0, 0.0), g + (0.053, 0, 0.0085)], f, 0.0027, LINE, "body", lift=0.002)
    # the seam of the hood over the brow: a heart's two lobes
    for s, t in ((1, "R"), (-1, "L")):
        P = [on_ell(HC, HR, d)[0] for d in ((0.02 * s, -0.72, 0.86), (0.2 * s, -0.66, 1.0), (0.55 * s, -0.62, 0.95), (0.92 * s, -0.6, 0.62), (1.05 * s, -0.58, 0.15))]
        L = spline(P, n=26); S = []
        for q in L:
            d = unit(*(q - HC - (0, 0.03, 0))); h = tree.ray_cast(Vector(q + d * 0.2), Vector(-d)); S.append(np.array(h[0]) if h[0] is not None else q)
        b.add("seam" + t, outward(tube(np.array(S), 0.0072 * np.sin(np.linspace(0.25, math.pi - 0.1, 26)) ** 0.6, seg=8, per=1)), "#C878A8", "body", fuse=False, surface="skin")


def eye_place(s):
    p, n = on_ell(HC, HR, (0.74 * s, -0.86, 0.1)); return p, unit(0.6 * s, -0.8, 0.06)


def add_lids(b, tree):
    """The frilled lids: a soft fold over each eye that runs out into curled fronds, a finer one beneath."""
    for s, t in ((1, "R"), (-1, "L")):
        p, n = eye_place(s); x = unit(*np.cross((0, 0, 1.0), n)) * s; y = np.array([0, 0, 1.0]); y = unit(*(y - n * (y @ n)))
        def on(u, v, l=0.0):
            q = p + x * u + y * v; h = tree.ray_cast(Vector(q + n * 0.2), Vector(-n)); return (np.array(h[0]) if h[0] is not None else q) + n * l
        F = [("lid", [(-0.043, -0.012), (-0.034, 0.012), (-0.008, 0.0285), (0.02, 0.0265), (0.04, 0.012)], [0.0035, 0.0062, 0.0082, 0.0075, 0.005], 0.002, ROSELT),
             ("low", [(-0.045, -0.014), (-0.024, -0.0265), (0.008, -0.028), (0.032, -0.015), (0.042, 0.004)], [0.0025, 0.0042, 0.0045, 0.004, 0.003], 0.001, ROSELT),
             ("frond0", [(0.02, 0.028), (0.042, 0.022), (0.058, 0.028), (0.063, 0.044), (0.056, 0.05)], [0.0065, 0.0062, 0.0055, 0.0045, 0.0022], 0.007, HOOD),
             ("frond1", [(-0.004, 0.034), (0.016, 0.036), (0.032, 0.041), (0.036, 0.053), (0.029, 0.056)], [0.004, 0.0055, 0.005, 0.004, 0.0018], 0.007, HOOD),
             ("frond2", [(0.032, 0.012), (0.05, 0.007), (0.064, 0.013), (0.067, 0.024)], [0.004, 0.005, 0.0042, 0.0018], 0.006, HOOD)]
        for nm, P, R, l, c in F:
            b.add(nm + t, outward(tube([on(u, v, l) for u, v in P], R, seg=8, per=5)), c, "body", fuse=False, surface="skin")


# ==== the fins ===================================================================================================================
def finger(b, name, bone, p, d, n, L, w, stops, bend, tip=0.0, thick=0.013):
    """A soft long finger of a fin: broad to its end and rounded there, a ridge down it."""
    p, d = np.array(p, float), unit(*d); n = np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d); m = 13
    P = spline([p, p + d * L * 0.35 + s * bend * L * 0.35, p + d * L * 0.72 + s * bend * L * 0.8 + n * tip * L * 0.4, p + d * L + s * bend * L + n * tip * L], n=m); q = np.linspace(0, 1, m)
    W = w / 2 * np.interp(q, [0, 0.2, 0.6, 0.85, 0.95, 1.0], [0.5, 0.72, 1.0, 0.98, 0.7, 0.12]); (V, F), t, u, f = vane(P, W, W, n, thick)
    b.add(name, (V, F), None, bone, tint=ramp(t, stops) * (1 - 0.24 * np.abs(u) ** 2)[:, None], fuse=False, surface="skin")


def add_hands(b):
    pink = [(0, HOOD), (0.35, ROSE), (0.75, ROSELT), (1, "#F9CBD4")]; sea = [(0, HOOD), (0.3, LILAC), (0.65, SEA), (1, MINT)]
    for s, t in ((1, "R"), (-1, "L")):
        w = np.array([0.128 * s, -0.082, Z0 - 0.085]); b.add("wrist" + t, tube([(0.082 * s, -0.052, Z0 - 0.04), (0.108 * s, -0.07, Z0 - 0.064), w + (0.012 * s, -0.004, -0.012)], [0.032, 0.026, 0.024], seg=14), HOOD, "fin" + t)
        ex = unit(0.9 * s, 0.3 if s > 0 else 0.1, 0); n = unit(0.25 * s, -0.95, 0.25)
        A = [(-4, 0.178), (-14, 0.2), (-25, 0.208), (-36, 0.202), (-47, 0.19), (-59, 0.172), (-71, 0.15), (-84, 0.122)]
        for i, (a, L) in enumerate(A):
            q = math.radians(a); d = ex * math.cos(q) + np.array([0, 0, math.sin(q)]); g = (0.94 if s > 0 else 0.86) * L
            finger(b, f"finger{i}{t}", "fin" + t, w + d * 0.004 + n * (0.0045 * (i % 2) - 0.002 * i), d, n, g, 0.034, pink, 0.13 * s, tip=0.08)
        for i, (a, L) in enumerate(((-20, 0.074), (-36, 0.086), (-53, 0.088), (-70, 0.078))):
            q = math.radians(a); d = ex * math.cos(q) + np.array([0, 0, math.sin(q)])
            finger(b, f"cuff{i}{t}", "fin" + t, w + n * (0.021 + 0.002 * (i % 2)) - d * 0.006, d, n, L, 0.031, sea, 0.06 * s, tip=0.0, thick=0.012)


def add_trailers(b):
    """The two fins that trail under it, twisted leaves of membrane."""
    for s, t in ((1, "R"), (-1, "L")):
        L = 0.245 if s > 0 else 0.2; o = np.array([0.036 * s, -0.045, Z0 - 0.07]); P = spline([o, o + (0.012 * s, 0.006, -0.3 * L), o + (0.03 * s, 0.025, -0.65 * L), o + (0.026 * s, 0.05, -L)], n=19); q = np.linspace(0, 1, 19)
        W = 0.031 * np.interp(q, [0, 0.15, 0.5, 0.72, 0.9, 1], [0.35, 0.55, 1.0, 0.92, 0.45, 0.03]); W2 = W * (1 + 0.16 * np.sin(17 * q)); (V, F), k, u, f = vane(P, W, W2, unit(0.45 * s, -0.9, 0), 0.013, tilt=14 * s)
        b.add("trail" + t, (V, F), None, "body", tint=ramp(k, [(0, HOOD), (0.35, ROSE), (0.62, LILAC), (0.85, SEA), (1, SEALT)]) * (1 - 0.22 * (np.sin(u * 7) > 0.55))[:, None], fuse=False, surface="skin")


def fan(b, name, ends, start, face, depth, folds, stops, bone, nu=22, nv=150, thick=0.011, swirl=26.0, rib=0.55, off=0.0, hem=None, phase=0.0):
    """
    A train of membrane: rays run from a root out to a hem through ends (places in model space, in order round it), each
    leaving nearer to the level than it ends (swirl degrees), the whole gathered in folds that deepen to the hem.
    start: the root's middle and radius; face: the way its broad side looks.
    """
    c, r0 = np.array(start[0], float), start[1]; E = spline(ends, n=nv); f = unit(*face); up = np.array([0, 0, 1.0]); e = unit(*np.cross(up, f)); k = np.linspace(0, 1, nv)
    D = E - c; x, y = D @ e, D @ up; ang = np.unwrap(np.arctan2(y, x)); R = np.hypot(x, y); u = np.linspace(0, 1, nu); G = np.zeros((nu, nv, 3)); turn = math.radians(swirl) * np.clip((math.radians(95) - ang) / math.radians(170), 0, 1)
    fold = np.cos(2 * math.pi * folds * k + phase + 0.7 * np.sin(4 * math.pi * k)); w = 0.75 * np.sin(2 * math.pi * folds * k + phase + 0.7 * np.sin(4 * math.pi * k))
    for i, g in enumerate(u):
        q = ang + turn * (1 - g) ** 1.2; r = r0 + (R - r0) * g; a = q + w * 0.035 * g; G[i] = c + e[None] * (r * np.cos(a))[:, None] + up[None] * (r * np.sin(a))[:, None] + f[None] * (off + depth * fold * (0.12 + 0.88 * g ** 1.3) * smoothstep(-0.05, 0.35, g) + 0.018 * math.sin(3.0 * g))[:, None]
    V, F = outward(sheet(lambda a, c_: G, nu, nv, thick)); U = np.repeat(u, nv); K = np.tile(fold, nu); C = ramp(U, stops); C = C * (0.93 + 0.1 * K)[:, None]
    seam = smoothstep(-0.55, -0.92, K) * smoothstep(0.02, 0.2, U) * smoothstep(1.0, 0.8, U); C = C * (1 - rib * 0.5 * seam)[:, None]; C = C + (srgb(SEALT) - C) * (0.4 * smoothstep(0.75, 1.0, K) * smoothstep(0.45, 0.8, U))[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(np.vstack([C, C]), 0, 1), fuse=False, surface="skin")
    b.add(name + "hem", outward(tube(G[-1], np.full(nv, thick * 0.62), seg=6, per=1)), hem or SEALT, bone, fuse=False, surface="skin")
    return G


def add_veil(b):
    # the hem in the drawing's pixels, from the inner top round to the inner foot; the tail's root stands at 560, 370
    px = lambda Q, c=ROOT, g=0.00083: [c + OUT * ((x - 560) * g) + np.array([0, 0, (370 - y) * g]) for x, y in Q]
    H = [(548, 262), (585, 172), (650, 124), (722, 130), (765, 186), (838, 200), (892, 236), (902, 300), (958, 380), (972, 450), (925, 528), (914, 600), (908, 652), (850, 690), (838, 752), (880, 806), (938, 852), (944, 905), (868, 890), (812, 852), (770, 905), (712, 912), (652, 862), (590, 872), (538, 826), (500, 760), (494, 690)]
    stops = [(0, ROSEDK), (0.2, "#DB7698"), (0.45, "#EC94B2"), (0.62, "#DBA0CC"), (0.8, SEA), (1.0, "#92DEE2")]
    fan(b, "veil", px(H), (ROOT, 0.026), FACE, 0.03, 8.5, stops, "body", hem="#C4E8EE")
    # a second, shorter sheet that lies over it on the side the front camera sees
    I = [(600, 268), (668, 246), (742, 268), (786, 322), (800, 392), (806, 470), (770, 540), (764, 610), (712, 660), (690, 722), (636, 716), (586, 742), (540, 700), (524, 640)]
    fan(b, "inner", px(I), (ROOT + FACE * 0.012, 0.02), FACE, 0.02, 5.5, [(0, ROSEDK), (0.3, "#D46C92"), (0.6, "#E387A8"), (0.85, "#E4A6CC"), (1, LILAC)], "body", nu=16, nv=90, off=0.042, hem="#E9C2E2", phase=1.2)


def add_sail(b):
    a = math.radians(38); f = unit(math.cos(a), -math.sin(a), 0.0); e = unit(*np.cross((0, 0, 1.0), f)); o = np.array([0.0, -0.012, Z0 + 0.075])
    e = e * np.sign(e[1]); E = [o + e * x + np.array([0, 0, z]) for x, z in ((-0.028, 0.03), (-0.002, 0.098), (0.034, 0.152), (0.06, 0.158), (0.07, 0.13), (0.104, 0.122), (0.112, 0.092), (0.136, 0.07), (0.13, 0.04), (0.108, 0.018))]
    G = fan(b, "sail", E, (o + e * 0.012, 0.012), f, 0.0075, 5.5, [(0, ROSEDK), (0.3, ROSE), (0.6, "#E2A2CC"), (0.8, SEA), (1, "#A0E4E6")], "body", nu=13, nv=70, thick=0.0105, swirl=0.0, hem="#D8C4EC")


def add_ring(b):
    """The ring of light, hung round the root of the tail."""
    c, d = np.array([0.0, 0.072, Z0 + 0.052]), unit(0.16, -1, 0.05)
    b.add("ring", torus(c, d, 0.166, 0.0082, seg=64, rseg=10), LIGHT, "body", fuse=False, glow=(1.0, 0.35, 0.75), surface="skin")
    b.add("heart", torus(c + d * 0.0052, d, 0.166, 0.0046, seg=64, rseg=8), "#FFD2F2", "body", fuse=False, glow=(1.0, 0.7, 0.9), surface="skin")


ALMOND = [(-1.0, -0.42), (-0.72, 0.22), (-0.25, 0.78), (0.3, 0.9), (0.8, 0.5), (1.0, 0.0), (0.7, -0.62), (0.1, -0.9), (-0.55, -0.8)]


def look(u, v):
    C = ramp(v, [(-1, "#7E5488"), (-0.35, IRIS), (0.4, "#38224A"), (1, INK)]); r = np.sqrt((u * 1.25) ** 2 + (v * 0.95) ** 2); C[r < 0.42] = srgb(INK)
    C[((u + 0.24) / 0.23) ** 2 + ((v - 0.34) / 0.27) ** 2 < 1] = srgb("#FFFFFF"); C[((u - 0.3) / 0.13) ** 2 + ((v + 0.38) / 0.15) ** 2 < 1] = srgb("#D8B8E4"); return C


def alomatron(src, out):
    k = Kit(src, coat="scales"); b = Bird(k); VOX = 0.0064
    add_body(b)
    tree = b.skin(VOX, 4)
    add_marks(b, tree); add_lids(b, tree); add_hands(b); add_trailers(b); add_veil(b); add_sail(b); add_ring(b)
    parts = [dict(name=p["name"], V=p["V"]) for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(voxel=VOX, smooth=4, band=0.007, wband=0.025)
    turn = lambda V: 0.34 * smoothstep(0.04, 0.42, np.linalg.norm(V - ROOT, axis=1))
    share(b, ob, parts, ("veil", "inner"), {"body": lambda V: 1 - turn(V), "tail": turn})
    E = []
    for s in (1, -1):
        p, n = eye_place(s); E.append((steady(k, p, n, reach=0.0025), n))
    states(b, lambda st: lay_eyes(k, st, E, (0.0365, 0.028), ALMOND, look, ROSELT, INK, rimwide=1.13, shut=1.0, line=0.2 if st == "Squeeze" else 0.26))
    k.export(out)


if __name__ == "__main__":
    alomatron(*args())
