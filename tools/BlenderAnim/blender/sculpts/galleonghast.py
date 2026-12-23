# Galleonghast (No. 2781 of our own, grown from Dhelmise) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/galleonghast.py -- <the export's Galleonghast.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2781-Galleonghast.jpg): Dhelmise grown to a wreck: one great rusted
# anchor lying askew, its shank run through a ship's wheel whose hub is a face, two lights for eyes with cold fire over
# them and a dark hole between; and from two broken yards on its +X side a sail of kelp, torn, holed, hung with olive
# weed; chains, barnacles, weed wound round the arms. Its places are the drawing's own pixels (at()), y the depth the
# sheet's side view shows: the crown nearest, the wheel, then the shank's head and the sail behind.
# The skeleton has one bone that matters, body (0, 0, 0.482): everything hangs on it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, loop, srgb, inside, smoothstep, unit, spline, frames, outward, axes, sibling, args

gl, so, gu = sibling("glacirune"), sibling("somnarna"), sibling("gulpereel")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
kelp, bough, eyes_of = sibling("kelpdrake").kelp, sibling("simisylvan").bough, sibling("excavabbit").eyes_of

STEEL, STEEL_DK, STEEL_LT, RUST, RUST_LT, RUST_DK = "#5A5650", "#363434", "#78736C", "#8A4524", "#A8602F", "#4E2A1C"
WOOD, WOOD_DK, WOOD_LT, HOLE = "#6E5E44", "#42372A", "#94835F", "#0E1512"
SEA, SEA_DK, SEA_LT, OLIVE, OLIVE_DK, OLIVE_LT, SHELL, SHELL_DK = "#2F4C36", "#1C3024", "#4A6943", "#63642A", "#3F421B", "#878542", "#A9A48C", "#76715E"
GHOST, GHOST_LT, GHOST_DK = "#5FE8B4", "#D2FFEC", "#1E9C7C"
Q = 0.00126
FRONT = (0.35, -0.92, 0.12)


def at(X, Y, y=0.0):
    return np.array([(X - 330) * Q, y, 0.107 + (740 - Y) * Q])


def line(rows):
    """A line of the drawing: (X, Y, depth) each."""
    return np.array([at(*r) for r in rows])


def noise(P, s=1.0, k=0.0):
    x, y, z = np.asarray(P, float).T * s
    u, v = x * 0.8 + z * 0.6, z * 0.8 - x * 0.6; a = np.sin(u * 47 + 2.6 * np.sin(v * 31 + y * 23 + k) + k); c = np.sin(v * 58 + 2.4 * np.sin(u * 41 + y * 37 + k * 2)); d = np.sin(u * 131 + 1.9 * np.sin(v * 113) + y * 90); e = np.sin(v * 173 + 2 * np.sin(u * 149 + y * 60))
    return (a + c + 0.6 * d + 0.45 * e) / 3.05


def iron(P, up, more=0.0):
    """Old steel and the rust that eats it, in patches; paler where it faces the light."""
    n = noise(P); C = srgb(STEEL) * (0.72 + 0.5 * np.clip(up, 0, 1))[:, None]; n = n + more; r = smoothstep(0.1, 0.2, n)[:, None]; deep = smoothstep(0.38, 0.55, n)[:, None]; R = srgb(RUST) * (0.8 + 0.45 * np.clip(up, 0, 1))[:, None]
    R = R * (1 - deep) + srgb(RUST_LT) * deep; C = C * (1 - r) + R * r; edge = np.exp(-((n - 0.1) / 0.04) ** 2)[:, None]; return np.clip(C * (1 - 0.45 * edge) + srgb(RUST_DK) * 0.45 * edge, 0, 1)


def beam(b, name, L, W, D, seg=16, n=56, sharp=5.0):
    """A forged bar along L: half widths W across it in the drawing's plane, D through it, its corners taken off."""
    P = spline(L, n=n); T, A, B = frames(P, face=(0, -1, 0)); t = np.linspace(0, 1, n); w, d = np.interp(t, np.linspace(0, 1, len(W)), W), np.interp(t, np.linspace(0, 1, len(D)), D)
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False) + math.pi / seg; c, s = np.cos(a), np.sin(a); e = (np.abs(c) ** sharp + np.abs(s) ** sharp) ** (1 / sharp); wear = 1 + 0.05 * np.sin(t * 40 + 1)[:, None]
    V = P[:, None] + A[:, None] * (c / e)[None, :, None] * (w[:, None] * wear)[..., None] + B[:, None] * (s / e)[None, :, None] * (d[:, None] * wear)[..., None]; V = V.reshape(-1, 3)
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    O = V - np.repeat(P, seg, 0); O /= np.linalg.norm(O, axis=1, keepdims=True); b.add(name, outward((V, F)), None, "body", tint=iron(V, 0.45 + 0.4 * O[:, 2] - 0.35 * O[:, 1]), fuse=False, surface="metal")


def slabbed(b, name, pts, tone=iron, grid=5):
    """A flat-faced block of iron, its faces divided so that the rust runs over them."""
    V, F = hull(pts, merge=6); Vs, Fs = [], []; mid = V.mean(0)
    for f in F:
        c = V[f].mean(0)
        for i in range(len(f)):
            p, q = V[f[i]], V[f[(i + 1) % len(f)]]
            for u in range(grid):
                for v in range(grid - u):
                    T = lambda i_, j_: c + (p - c) * i_ / grid + (q - c) * j_ / grid
                    for tri in ([(u, v), (u + 1, v), (u, v + 1)], [(u + 1, v), (u + 1, v + 1), (u, v + 1)])[:2 if u + v < grid - 1 else 1]:
                        Fs.append([len(Vs), len(Vs) + 1, len(Vs) + 2]); Vs += [T(*g) for g in tri]
    Vs = np.array(Vs); N = np.cross(Vs[1::3] - Vs[::3], Vs[2::3] - Vs[::3]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; N *= np.sign((N * (Vs[::3] - mid)).sum(1))[:, None]
    b.add(name, outward((Vs, Fs)), None, "body", tint=tone(Vs, np.repeat(0.4 + 0.45 * N[:, 2] - 0.4 * N[:, 1], 3)), fuse=False, surface="metal")


# ---- the anchor -----------------------------------------------------------------------------------------------------------
SHANK = [(172, 496, -0.075), (232, 420, -0.062), (300, 330, -0.045), (362, 258, 0.0), (430, 175, 0.052), (512, 88, 0.09)]


def add_anchor(b):
    beam(b, "shank", line(SHANK), [0.047, 0.036, 0.0315, 0.028, 0.024, 0.022], [0.04, 0.034, 0.03, 0.027, 0.023, 0.022])
    beam(b, "armleft", line([(200, 512, -0.075), (150, 482, -0.076), (120, 425, -0.074), (112, 365, -0.07), (122, 318, -0.066)]), [0.043, 0.041, 0.033, 0.027, 0.023], [0.04, 0.038, 0.032, 0.027, 0.023])
    beam(b, "armright", line([(158, 498, -0.075), (212, 528, -0.078), (272, 540, -0.082), (328, 530, -0.086), (372, 510, -0.09)]), [0.043, 0.042, 0.034, 0.028, 0.024], [0.04, 0.038, 0.032, 0.027, 0.023])
    slabbed(b, "crown", [at(X, Y, y) for X, Y in ((140, 470), (172, 548), (218, 558), (232, 480), (184, 444)) for y in (-0.118, -0.032)] + [at(184, 502, -0.13), at(184, 502, -0.02)])
    for nm, tip, base, ry in (("L", (143, 258), (118, 330), -0.066), ("R", (456, 452), (372, 506), -0.09)):
        p, o = at(*tip, ry), at(*base, ry); d = unit(*(p - o)); s = unit(*np.cross(d, (0, 1.0, 0))); f = np.array([0, 1.0, 0]); L = np.linalg.norm(p - o)
        slabbed(b, "fluke" + nm, [p] + [o + d * L * h + s * w + f * z for h, w, z in ((0.14, 0.05, 0.012), (0.14, 0.05, -0.012), (0.14, -0.05, 0.012), (0.14, -0.05, -0.012), (0.2, 0, 0.034), (0.2, 0, -0.034), (0.55, 0.028, 0), (0.55, -0.028, 0))] + [o - d * 0.004 + f * z for z in (0.022, -0.022)])
    # its head: the stock's two stubs and the ring
    d = unit(*(at(512, 88, 0.09) - at(430, 175, 0.052))); s = unit(*np.cross(d, (0, 1.0, 0))); c = at(478, 124, 0.078)
    for g in (1, -1):
        beam(b, f"stock{g}", np.array([c, c + s * g * 0.03, c + s * g * 0.074 + (0, 0.012 * g, 0)]), [0.0165, 0.0155, 0.012], [0.0165, 0.0155, 0.012], seg=12, n=12)
    r = at(527, 62, 0.093); n = unit(0.45, -0.88, 0.1); a, e = axes(n); V, F = loop([r + (a * math.cos(q) + e * math.sin(q)) * 0.036 for q in np.linspace(0, 2 * math.pi, 26, endpoint=False)], 0.0125, seg=10, per=1); O = (V - r) @ np.array([0, 0, 1.0]); b.add("ring", (V, F), None, "body", tint=iron(V, 0.5 + O * 8), fuse=False, surface="metal")


# ---- the wheel ------------------------------------------------------------------------------------------------------------
WC, WN = at(362, 258, -0.004), unit(0.1, -1, 0.02)
WS, WU = unit(*np.cross((0, 0, 1.0), WN)), None
WU = np.cross(WN, WS)
R_RIM = 0.156


def on_wheel(a, r, h=0.0):
    q = math.radians(a); return WC + (WS * math.cos(q) + WU * math.sin(q)) * r + WN * h


def add_wheel(b):
    n, seg = 96, 12; sec = [(math.copysign(abs(math.cos(x)) ** 0.5, math.cos(x)), math.copysign(abs(math.sin(x)) ** 0.5, math.sin(x))) for x in np.linspace(0, 2 * math.pi, seg, endpoint=False) + 0.26]; V, C = [], []
    for i in range(n):
        a = 360 * i / n
        for j, (u, v) in enumerate(sec):
            V.append(on_wheel(a, R_RIM + u * 0.0185 + 0.0012 * math.sin(math.radians(a) * 7), v * 0.0185)); g = 0.5 + 0.5 * math.sin(j * 5.1 + 1.1 * math.sin(a * 0.11 + j)); joint = abs(((a + 11) % 45) - 22.5) < 1.9; C.append(0.0 if joint else 0.3 + 0.55 * g * (0.6 + 0.4 * v) + 0.12 * (u > 0.5))
    F = [[i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % n) * seg + (j + 1) % seg, ((i + 1) % n) * seg + j] for i in range(n) for j in range(seg)]; T = ramp(C, [(0, WOOD_DK), (0.45, WOOD), (1, WOOD_LT)]); b.add("rim", outward((np.array(V), F)), None, "body", tint=T, fuse=False, surface="shell")
    for i in range(8):
        a = 8 + 45 * i; P = [on_wheel(a, r) for r in (0.03, 0.08, 0.145)]; bough(b, f"spoke{i}", P, [0.0115, 0.0135, 0.0115], "body", ribs=4, twist=0.2, deep=0.05, n=9, seg=10, tones=(WOOD_DK, WOOD, WOOD_LT), phase=i)
        P = [on_wheel(a, r) for r in (0.168, 0.182, 0.2, 0.22, 0.234)]; bough(b, f"handle{i}", P, [0.0095, 0.0115, 0.0155, 0.0165, 0.0135], "body", ribs=4, twist=0.2, deep=0.05, n=12, seg=10, tones=(WOOD_DK, WOOD, WOOD_LT), phase=i * 1.7)


HUB, HR = WC + WN * 0.044, np.array([0.068, 0.046, 0.06])


def add_face(b):
    """The hub: a boss of old wood grown over with shell, hollow at its middle; all of the body that is fused."""
    b.add("hub", ell(HUB, HR), WOOD, "body"); b.add("hubback", ell(WC - WN * 0.02, (0.045, 0.045, 0.045)), WOOD, "body")
    for s in (1, -1):
        b.add(f"browknot{s}", ell(HUB + WS * 0.031 * s + WU * 0.036 + WN * 0.026, (0.026, 0.013, 0.0125), rot=(0, 24 * -s, 0)), WOOD_LT, "body"); b.add(f"cheekknot{s}", ell(HUB + WS * 0.042 * s - WU * 0.032 + WN * 0.02, (0.018, 0.014, 0.016)), WOOD, "body")
    b.add("jaw", ell(HUB - WU * 0.046 + WN * 0.016, (0.033, 0.026, 0.021)), WOOD, "body"); b.k.add("hole", ell(HUB + WN * 0.046 - WU * 0.0085, (0.0125, 0.03, 0.021)), HOLE, "body", carve=True)
    g = lambda P: 0.75 * smoothstep(0.1, 0.75, np.sin(P[:, 0] * 210 + 2.2 * np.sin(P[:, 2] * 60) + 1)); b.paint(g, WOOD_DK, on=["hub", "jaw", "cheekknot"])


def eye_fire(b):
    """The cold fire that stands over its eyes, swept back and up: three tongues to an eye, joined to the brow."""
    for s in (1, -1):
        for i, (x, z, dx, L, w) in enumerate(((0.046, 0.026, 0.55, 0.1, 0.017), (0.028, 0.036, 0.12, 0.075, 0.013), (0.06, 0.008, 1.1, 0.066, 0.0115))):
            o = HUB + WS * x * s + WU * z + WN * 0.014; d = unit(*(WS * dx * s + WU * 1.0 + WN * 0.12)); e = np.cross(d, WN) * s; P = [o - d * 0.012, o + d * L * 0.3 + e * 0.012, o + d * L * 0.65 - e * 0.01, o + d * L + e * 0.012]
            V, F = tube(P, [w * 0.6, w, w * 0.66, 0.001], seg=10, per=5); Lp = spline(P, n=40); j = ((V[:, None] - Lp[None]) ** 2).sum(2).argmin(1); V = V - np.outer(((V - Lp[j]) @ WN) * 0.55, WN)
            b.add(f"fire{s}{i}", outward((V, F)), None, "body", tint=ramp(j / 39.0, [(0, GHOST_LT), (0.3, GHOST), (1, GHOST_DK)]), fuse=False, glow=(0.12, 0.8, 0.5), surface="skin")


# ---- the sail -------------------------------------------------------------------------------------------------------------
LEFT = [(478, 190), (462, 270), (440, 350), (398, 420), (335, 470), (282, 486)]
RIGHT = [(694, 118), (668, 200), (644, 290), (636, 370), (652, 440), (694, 500)]
HOLES = [(0.1, 0.2, 0.02, 0.07, 0.2), (0.24, 0.4, 0.03, 0.08, 0.4), (0.5, 0.2, 0.026, 0.085, 0.1), (0.47, 0.56, 0.032, 0.09, 0.1), (0.8, 0.27, 0.026, 0.1, -0.15), (0.74, 0.62, 0.026, 0.09, 0.0), (0.18, 0.66, 0.028, 0.06, 0.9), (0.34, 0.74, 0.03, 0.065, 0.7), (0.64, 0.95, 0.026, 0.07, 0.3), (0.42, 0.38, 0.016, 0.055, 0.2), (0.93, 0.5, 0.016, 0.07, 0.0), (0.27, 0.12, 0.016, 0.05, 0.0), (0.88, 0.8, 0.02, 0.055, 0.1), (0.1, 0.86, 0.026, 0.045, 1.2)]


def sail_at(u, v):
    """The cloth of weed between its two yards: u from the wheel's side out, v from the upper yard down; it bellies forward
    and falls in folds."""
    A, B = spline([(*p, 0) for p in LEFT], n=60)[:, :2], spline([(*p, 0) for p in RIGHT], n=60)[:, :2]; q = np.clip(v, 0, 1) * 59; g = lambda M, i: np.interp(q, np.arange(60), M[:, i]); X = g(A, 0) * (1 - u) + g(B, 0) * u; Y = g(A, 1) * (1 - u) + g(B, 1) * u
    Y = Y + 26 * np.sin(np.pi * u) * v ** 2 + np.clip(v - 1, 0, 1) * 420 + 9 * np.sin(np.pi * u * 4) * (1 - v) ** 3; X = X + 8 * np.sin(v * 7 + u * 5) * v
    y = 0.092 - 0.05 * np.sin(np.pi * np.clip(u, 0, 1)) * np.sin(np.pi * np.clip(v, 0, 1) ** 0.8) + 0.0105 * np.sin(u * 30 + 1.5 * np.sin(v * 5)) * (0.4 + 0.6 * v) - 0.035 * v * (1 - u)
    return np.stack([(X - 330) * Q, y, 0.107 + (740 - Y) * Q], -1)


def add_sail(b):
    nu, nv, th = 86, 72, 0.0095; U, W = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1.12, nv), indexing="ij"); jag = lambda x, k: np.abs(((x * k) % 1.0) * 2 - 1)
    low = 1.1 - 0.17 * jag(U + 0.013, 9.0) * (0.55 + 0.45 * np.sin(np.floor((U + 0.013) * 9) * 2.3)) - 0.03 * jag(U, 23); far = 1.0 - 0.09 * jag(W + 0.05, 6.5) * np.sin(np.pi * np.clip(W, 0, 1)) ** 0.5 - 0.02 * jag(W, 19); near = 0.06 * jag(W + 0.03, 7.5) * np.sin(np.pi * np.clip(W, 0, 1)) ** 0.5
    G = sail_at(np.clip(U, near, far), np.minimum(W, low)); keep = np.ones((nu - 1, nv - 1), bool); mu, mv = (U[1:, 1:] + U[:-1, :-1]) / 2, (W[1:, 1:] + W[:-1, :-1]) / 2
    for hu, hv, ru, rv, sl in HOLES:
        x = mu - hu - sl * (mv - hv) * 0.6; keep &= ((x / ru) ** 2 + np.abs((mv - hv) / rv) ** 1.4) > 1
    p, q, r, s = G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]; area = np.linalg.norm(np.cross(r - p, s - q), axis=2); keep &= area > 2e-6
    N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; m = nu * nv; V = np.vstack([(G + N * th / 2).reshape(-1, 3), (G - N * th / 2).reshape(-1, 3)]); ix = lambda i, j: i * nv + j; F = []
    I = np.argwhere(keep)
    for i, j in I.tolist():
        a, c, d, e = ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1); F += [[a, c, d, e], [m + a, m + e, m + d, m + c]]
        for (x, y), di, dj in (((a, c), 0, -1), ((c, d), 1, 0), ((d, e), 0, 1), ((e, a), -1, 0)):
            k, l = i + di, j + dj
            if not (0 <= k < nu - 1 and 0 <= l < nv - 1 and keep[k, l]):
                F.append([y, x, m + x, m + y])
    used = np.unique(np.concatenate([np.array(f) for f in F])); new = np.full(2 * m, -1); new[used] = np.arange(len(used)); F = [[int(new[i]) for i in f] for f in F]
    st = 0.5 + 0.5 * np.sin(U * 30 + 1.5 * np.sin(W * 5) + 0.6); st = 0.62 * st + 0.38 * (0.5 + 0.5 * np.sin(U * 83 + 3 * np.sin(W * 3))); C = ramp(st.ravel(), [(0, SEA_DK), (0.5, SEA), (1, SEA_LT)]) * (1.06 - 0.22 * W.ravel())[:, None]; C = np.vstack([C, C * 0.92])[used]
    b.add("sail", outward((V[used], F)), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="leaf")
    for i, P in enumerate((line([(452, 197, 0.082), (560, 160, 0.094), (640, 132, 0.094), (724, 101, 0.092)]), line([(492, 530, 0.078), (560, 520, 0.09), (640, 508, 0.094), (704, 498, 0.094)]))):
        bough(b, f"yard{i}", P, [0.0125, 0.0115, 0.0105, 0.0062], "body", ribs=4, twist=0.4, deep=0.09, n=34, seg=11, tones=(WOOD_DK, WOOD, WOOD_LT), phase=i * 2.0)
    tones, dark = (OLIVE_DK, OLIVE, OLIVE_LT), (SEA_DK, SEA, SEA_LT)
    # olive weed down both its faces, turns of it round the yards, and long strands from them and from its hem
    for i, (u0, u1, v0, v1, w) in enumerate(((0.21, 0.04, -0.02, 0.72, 0.018), (0.38, 0.24, 0.0, 0.6, 0.0135), (0.68, 0.56, -0.02, 0.86, 0.0215), (0.72, 0.9, 0.02, 1.0, 0.0125))):
        for face in (1, -1):
            t = np.linspace(0, 1, 7); P = sail_at(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t) - np.array([0, 0.0135 * face, 0]); kelp(b, f"olive{i}{face}", P, w, tones, "body", 40 + i, face=(0.2, -1.0 * face, 0), wave=0.006, turns=1.6)
    for i, (X, Y, L, w, col, y) in enumerate(((706, 108, 150, 0.0125, tones, 0.09), (690, 114, 100, 0.0115, dark, 0.084), (668, 122, 215, 0.0145, dark, 0.09), (612, 512, 95, 0.011, tones, 0.092), (650, 506, 110, 0.012, dark, 0.092), (676, 502, 70, 0.0105, tones, 0.092), (560, 520, 70, 0.011, dark, 0.088),
                                           (470, 505, 232, 0.0165, tones, 0.052), (505, 510, 156, 0.013, dark, 0.06), (430, 500, 156, 0.013, dark, 0.042), (388, 490, 160, 0.0135, dark, 0.03), (345, 486, 128, 0.012, dark, 0.02))):
        P = [at(X, Y, y), at(X + 6, Y + L * 0.35, y - 0.008), at(X - 5, Y + L * 0.7, y - 0.004), at(X + 3, Y + L, y)]; kelp(b, f"strand{i}", P, w, col, "body", 70 + i, face=FRONT, wave=0.007, turns=1.5)
    for i, (P0, P1, n, col) in enumerate((((480, 188, 0.084), (700, 110, 0.093), 11, dark), ((505, 528, 0.08), (690, 500, 0.094), 8, tones))):
        for j in range(n):
            t = (j + 0.4 + 0.25 * math.sin(j * 2.3)) / n; c = at(*[a + (e - a) * t for a, e in zip(P0, P1)]); d = unit(*(at(*P1) - at(*P0))); a, e = axes(d); wrap(b, f"turn{i}{j}", c, d, a, e, 0.0145, 0.0175 if j % 3 else 0.011, (dark if (i + j) % 2 else tones)[1])


def wrap(b, name, c, d, a, e, r, w, colour, slant=0.3):
    """One turn of weed round a bar."""
    n = 14; V = []
    for i in range(n):
        q = 2 * math.pi * i / n; o = a * math.cos(q) + e * math.sin(q); m = c + d * slant * r * math.cos(q); V += [m + o * r - d * w / 2, m + o * (r + 0.006) - d * w * 0.25, m + o * (r + 0.006) + d * w * 0.25, m + o * r + d * w / 2]
    F = [[i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + j] for i in range(n) for j in range(4)]; b.add(name, outward((np.array(V), F)), colour, "body", fuse=False, surface="leaf")


# ---- what hangs on it -------------------------------------------------------------------------------------------------------
def chain(b, name, rows, link=0.044, r=0.0064, closed=False):
    """A chain along a line of the drawing, its links turned a quarter one from the next, all in one mesh."""
    P = spline(line(rows), per=14, closed=closed); P = np.vstack([P, P[:1]]) if closed else P; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(int(round(s[-1] / (link * 0.68))), 2); K = np.stack([np.interp(np.linspace(0, s[-1], n + 1), s, P[:, j]) for j in range(3)], 1); K = K[:-1] if closed else K; T = np.gradient(K, axis=0); Vs, Fs, k = [], [], 0
    for i in range(len(K)):
        t = unit(*T[i]); v = unit(*np.cross(t, (0.45, -0.88, 0.12))); w = np.cross(t, v); g = 0.3 if i % 2 else 1.85; x = v * math.cos(g) + w * math.sin(g)
        V, F = loop([K[i] + t * link * (0.17 * np.sign(round(math.cos(q), 3)) + 0.3 * math.cos(q)) + x * link * 0.27 * math.sin(q) for q in np.linspace(0, 2 * math.pi, 10, endpoint=False)], r, seg=6, per=1); Vs.append(V); Fs += [[q + k for q in f] for f in F]; k += len(V)
    V = np.vstack(Vs); up = np.concatenate([0.5 + (v - v.mean(0)) @ unit(0.2, -0.6, 0.8) / (link * 0.8) for v in Vs]); b.add(name, (V, Fs), None, "body", tint=iron(V + 0.31, up, -0.22), fuse=False, surface="metal")


def add_dressing(b):
    chain(b, "chainring", [(531, 84, 0.075), (540, 112, 0.074), (536, 142, 0.076), (541, 168, 0.082)]); chain(b, "chainshank", [(246, 366, -0.09), (262, 384, -0.103), (282, 404, -0.09), (290, 440, -0.082), (286, 486, -0.082)])
    chain(b, "chainarm", [(232, 508, -0.122), (222, 560, -0.13), (236, 612, -0.128), (258, 628, -0.122), (284, 600, -0.118), (292, 552, -0.124), (280, 508, -0.122)], link=0.047, r=0.007)
    chain(b, "chainlong", [(308, 560, -0.105), (306, 610, -0.1), (309, 670, -0.1), (306, 728, -0.1)]); chain(b, "chainlow", [(330, 560, -0.05), (352, 618, -0.03), (396, 652, 0.0), (440, 632, 0.03), (466, 580, 0.056), (478, 528, 0.074)]); chain(b, "chainyard", [(588, 516, 0.076), (586, 560, 0.074), (589, 604, 0.074), (586, 636, 0.075)])
    chain(b, "chainlow2", [(478, 528, 0.074), (474, 590, 0.066), (500, 616, 0.064), (530, 580, 0.072), (548, 520, 0.08)])
    dark, tones = (SEA_DK, SEA, SEA_LT), (OLIVE_DK, OLIVE, OLIVE_LT)
    # weed wound round the arms and the shank, its ends hanging
    for i, (X, Y, y, dx, dy, r, w, col) in enumerate(((113, 372, -0.07, 0.05, 1, 0.034, 0.02, dark), (113, 392, -0.071, 0.1, 1, 0.036, 0.021, tones), (117, 412, -0.073, 0.2, 1, 0.038, 0.021, dark), (124, 432, -0.074, 0.35, 1, 0.041, 0.02, dark), (300, 536, -0.084, 1, 0.12, 0.037, 0.024, tones), (322, 531, -0.085, 1, 0.2, 0.035, 0.022, dark), (280, 540, -0.083, 1, 0.05, 0.039, 0.02, dark), (330, 294, -0.028, 1, -1.2, 0.036, 0.022, dark), (316, 311, -0.034, 1, -1.2, 0.037, 0.018, dark))):
        d = unit(dx, 0, -dy); a, e = axes(d); wrap(b, f"wound{i}", at(X, Y, y), d, a, e, r, w, col[1], slant=0.25)
    for i, (X, Y, y, L, w, col) in enumerate(((96, 400, -0.1, 90, 0.012, dark), (112, 430, -0.112, 165, 0.0145, tones), (132, 440, -0.112, 125, 0.013, dark), (88, 380, -0.08, 60, 0.0105, dark), (284, 545, -0.12, 130, 0.0155, dark), (300, 545, -0.125, 95, 0.013, tones), (322, 540, -0.125, 120, 0.0145, tones), (344, 535, -0.12, 170, 0.0155, dark), (362, 528, -0.112, 105, 0.0125, dark), (270, 548, -0.112, 70, 0.011, tones), (338, 306, -0.066, 80, 0.012, dark), (318, 326, -0.07, 60, 0.011, dark))):
        P = [at(X, Y, y), at(X - 5, Y + L * 0.35, y - 0.006), at(X + 5, Y + L * 0.7, y - 0.002), at(X - 2, Y + L, y + 0.004)]; kelp(b, f"hang{i}", P, w, col, "body", 120 + i, face=FRONT, wave=0.0075, turns=1.5)
    for i, (a, L, col) in enumerate(((62, 40, dark), (28, 46, dark), (200, 34, dark), (232, 40, tones), (318, 44, dark), (150, 30, dark))):
        p = on_wheel(a, R_RIM, 0.017); kelp(b, f"rimweed{i}", [p + (0, 0, 0.012), p + (0.004, -0.006, -L * Q * 0.3), p + (-0.004, -0.004, -L * Q * 0.75), p + (0.002, 0, -L * Q * 1.2)], 0.012, col, "body", 160 + i, face=FRONT, wave=0.004)
    for a, w in ((74, 0.017), (67, 0.015), (60, 0.018), (52, 0.014), (45, 0.016), (24, 0.015), (18, 0.013), (232, 0.016), (225, 0.013)):
        d = np.cross(WN, unit(*(on_wheel(a, 1) - WC))); wrap(b, f"rimwrap{a}", on_wheel(a, R_RIM), d, *axes(d), 0.0262, w, SEA, slant=0.2)
    # barnacles: pale cones in clusters, where the drawing has them
    for i, (X, Y, y, r, n) in enumerate(((196, 452, -0.118, 0.0165, (-0.1, -1, 0.35)), (214, 446, -0.112, 0.012, (0.2, -1, 0.3)), (184, 470, -0.12, 0.011, (-0.3, -1, 0.1)), (206, 470, -0.119, 0.0095, (0, -1, 0)), (152, 520, -0.112, 0.0125, (-0.6, -0.8, -0.1)), (194, 546, -0.116, 0.013, (0, -1, -0.3)), (178, 536, -0.118, 0.0095, (-0.1, -1, 0)), (232, 540, -0.115, 0.0095, (0.1, -1, 0.1)), (124, 306, -0.092, 0.0095, (-0.2, -1, 0)), (392, 494, -0.118, 0.0105, (0, -1, 0.3)), (378, 484, -0.112, 0.008, (0, -1, 0.5)), (544, 44, 0.082, 0.0095, (0.5, -0.8, 0.5)), (552, 58, 0.084, 0.0075, (0.7, -0.7, 0.2)))):
        barnacle(b, f"barnacle{i}", at(X, Y, y), n, r)
    for i, (a, dr, r) in enumerate(((84, 0.004, 0.0095), (96, -0.004, 0.0085), (104, 0.006, 0.007), (330, 0.004, 0.0105), (342, -0.005, 0.0085), (350, 0.005, 0.0075), (172, 0.0, 0.008))):
        barnacle(b, f"rimshell{i}", on_wheel(a, R_RIM + dr, 0.0165), WN + (0, 0, 0.2), r)
    for i, (u, v, r) in enumerate(((0.36, 0.28, 0.0125), (0.4, 0.25, 0.0095), (0.38, 0.33, 0.008), (0.14, 0.63, 0.0115), (0.11, 0.67, 0.0095), (0.17, 0.68, 0.008), (0.74, 0.88, 0.0095))):
        p = sail_at(np.array(u), np.array(v)); barnacle(b, f"sailshell{i}", p - (0, 0.012, 0), (0.1, -1, 0.1), r)
    for i, (x, z, r) in enumerate(((0.05, 0.034, 0.0075), (-0.054, 0.03, 0.0065), (0.034, -0.05, 0.007), (-0.028, -0.052, 0.006))):
        barnacle(b, f"hubshell{i}", HUB + WS * x + WU * z + WN * 0.016, WN + WS * x * 6, r)


def barnacle(b, name, p, n, r):
    V, F = lathe(p, unit(*n), [(0, -r * 0.4), (r, -r * 0.4), (r * 0.92, 0.1 * r), (r * 0.55, r * 0.72), (r * 0.4, r * 0.72), (r * 0.3, r * 0.5), (0, r * 0.5)], seg=9); b.add(name, (V, F), None, "body", tint=np.repeat(np.array([srgb(c) for c in (SHELL_DK, SHELL_DK, SHELL, "#C0BBA4", "#C0BBA4", "#8E8974", "#8E8974")]), [1, 9, 9, 9, 9, 9, 1], axis=0), fuse=False, surface="shell")


ALMOND = [(-0.84, -0.4), (-0.45, 0.1), (0.2, 0.52), (1.0, 0.95), (0.98, 0.1), (0.55, -0.58), (-0.1, -0.86), (-0.7, -0.8)]


def galleonghast(src, out):
    k = Kit(src, coat="shell"); b = Bird(k); add_face(b); add_anchor(b); add_wheel(b); eye_fire(b); add_sail(b); add_dressing(b)
    b.build(voxel=0.005, smooth=3, band=0.004)
    P, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(P.tolist(), F); q = HUB + WS * 0.0365 + WU * 0.006; n = unit(0.42, -0.9, 0.05); c = np.array(T.ray_cast(Vector(q + WN * 0.3), Vector(-WN))[0])
    # the face looks along WN, which is turned a little: its two eyes are mirrored about the wheel's own middle

    class Side(so.Face):
        def __init__(self, tree, p, nn, s=1, up=(0, 0, 1.0)):
            w = WS * 0.0365 * s + WU * 0.006; h = np.array(T.ray_cast(Vector(HUB + w + WN * 0.3), Vector(-WN))[0]); m = unit(*(WN + WS * 0.42 * s)); so.Face.__init__(self, tree, h, m, 1); self.x = self.x * s; self.at = caster(tree, lambda u, v: (self.p + self.x * u + self.y * v + self.n * 0.25, -self.n))
    keep = eyes_of.__globals__["so"].Face; eyes_of.__globals__["so"].Face = Side
    eyes_of(b, T, c, n, (0.0245, 0.02), ALMOND, [(None, GHOST, GHOST), ([(u * 0.6 + 0.02, v * 0.55 - 0.02) for u, v in ALMOND], GHOST_LT, GHOST_LT)], HOLE, brow=(0.0, 0.5), line=0.42, fine=0.007, head="body", rim=1.13, shut=GHOST)
    eyes_of.__globals__["so"].Face = keep
    k.export(out)


if __name__ == "__main__":
    galleonghast(*args())
