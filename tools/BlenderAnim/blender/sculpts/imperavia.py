# Imperavia (No. 2628 of our own, grown from Braviary) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/imperavia.py -- <the export's Imperavia.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2628-Imperavia.jpg) and its three-view sheet: Braviary grown old in
# command: an upright eagle of dark red-brown, its great wings folded, their long feathers blue; a shaggy white breast
# crossed by the scars of its battles; a heavy hooked beak and a yellow eye under a brow of straw feathers; a tail of white,
# red and blue; and the new thing, a plume of five feathers off its crown, each blue, then white, then red.
# It hovers as its export does, its legs let down short. The bird is laid out in Glacirune's measures (S the scale).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, tri, outward, sibling, args

gl = sibling("glacirune"); Bird, ramp, vane = gl.Bird, gl.ramp, gl.vane
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
dr = sibling("dryadeon"); seen, stroke = dr.seen, dr.stroke
ease = sibling("aurelias").ease

RED, REDLT, REDDK, BODY = "#6E352E", "#824238", "#4C2421", "#4A2521"
BLUE, BLUELT, BLUEDK = "#2B4570", "#3A5A8C", "#1E3152"
WHITE, CREAM, SHADE = "#F3EEE4", "#E2D6C6", "#BFAB98"
CRIMSON, CRIMSONDK = "#8E2A38", "#6A1D2A"
STRAW, STRAWDK, SCAR = "#C2A184", "#97775F", "#9A6A60"
GOLD, GOLDLT, GOLDDK, LEG, CLAW, INK = "#D29B35", "#EDC25C", "#A06F22", "#DBA845", "#35302F", "#1A0E0C"

S = 0.65
H, HR = np.array([0, -0.17, 0.965]), np.array([0.087, 0.099, 0.085])


# ==== the body =============================================================================================================
def add_body(b):
    b.add("breast", ell((0, -0.085, 0.655), (0.15, 0.13, 0.175), rot=(-6, 0, 0)), RED, "body")
    b.add("back", ell((0, 0.03, 0.62), (0.15, 0.15, 0.2), rot=(-14, 0, 0)), RED, "body")
    b.add("belly", ell((0, 0.03, 0.465), (0.128, 0.14, 0.12)), BODY, "body")
    b.add("mantle", ell((0, 0.115, 0.605), (0.168, 0.1, 0.2), rot=(-30, 0, 0)), RED, "body")
    b.add("rump", ell((0, 0.13, 0.455), (0.09, 0.12, 0.085), rot=(-25, 0, 0)), BODY, "body")
    b.add("neck", tube([(0, -0.06, 0.74), (0, -0.1, 0.84), (0, -0.135, 0.93)], [0.125, 0.104, 0.086], seg=20), RED, "head")
    b.add("skull", ell(H, HR), RED, "head")
    b.add("cheek", ell(H + (0.036, -0.03, -0.026), (0.046, 0.055, 0.042)), RED, "head", mirror=True)
    b.paint(lambda P: smoothstep(0.6, 0.46, P[:, 2]), BODY, on=["breast", "back", "belly"])
    b.paint(white, WHITE, on=["breast", "neck", "belly", "cheek", "skull"])
    gl.legs(b, (BODY, "#532A25"), LEG, CLAW, hip=(0.088, 0.005, 0.435), knee=(0.1, 0.012, 0.33), foot=(0.107, -0.03, 0.218), r=0.0235, toes=0.092, thigh=0.074, cuff=9)


def edge(z):
    """How far round the white bib goes, in metres at each height: narrow under the beak, broad on the breast, a point below."""
    return np.interp(z, [0.44, 0.5, 0.56, 0.64, 0.74, 0.83, 0.9, 0.93], [0.0, 0.045, 0.085, 0.108, 0.108, 0.085, 0.066, 0.045])


def white(P):
    return inside(np.abs(P[:, 0]) - edge(P[:, 2]) - 0.01 * tri(P[:, 2] * 22), 0.005) * inside(P[:, 1] + 0.02, 0.01) * (P[:, 2] > 0.44) * inside(P[:, 2] - (H[2] - 0.045), 0.004)


def add_coat(b, tree):
    """The breast's long white feathers, row over row, and the red ones of the neck and the crown's nape."""
    lock = gl.lock; n = 0
    def row(z, y0, A, L, w, colour, bone, lean=0.09, flick=0.15):
        nonlocal n
        for i, a in enumerate(A):
            p, nr = gl.cast(tree, a, z + 0.011 * math.sin(i * 2.3 + z * 50), y0)
            if p is None:
                continue
            d = unit(*(np.array([0.12 * math.sin(math.radians(a)), 0, -1.0]) - nr * -nr[2])); l = L * (1 + 0.14 * math.sin(i * 1.9 + z * 31))
            V, F = lock(p - d * l * 0.24 + nr * 0.003, d + nr * lean, l, w, 0.025, up=nr, flick=flick); t = np.clip((V - p) @ d / l, 0, 1)
            b.add(f"coat{n}", (V, F), None, bone, tint=ramp(t, colour[(i + n) % len(colour)]), fuse=False, surface="fur"); n += 1
    wh = ([(0, CREAM), (0.35, WHITE), (1, WHITE)], [(0, "#D3C3B2"), (0.4, "#EDE4D8"), (1, WHITE)]); rd = ([(0, REDDK), (0.5, RED), (1, REDLT)], [(0, REDDK), (0.6, RED), (1, RED)])
    f = lambda m, k: np.linspace(-m, m, k)
    row(0.545, -0.03, f(24, 4), 0.125, 0.062, wh, "body"); row(0.605, -0.03, f(44, 7), 0.12, 0.062, wh, "body"); row(0.665, -0.03, f(54, 8), 0.12, 0.062, wh, "body")
    row(0.725, -0.03, f(56, 8), 0.115, 0.06, wh, "body"); row(0.785, -0.05, f(58, 8), 0.11, 0.056, wh, "body"); row(0.838, -0.07, f(56, 7), 0.105, 0.05, wh, "head"); row(0.885, -0.09, f(52, 6), 0.09, 0.045, wh, "head")
    for z, y0, a0, k, w in ((0.55, 0.06, 128, 6, 0.08), (0.625, 0.04, 122, 7, 0.08), (0.7, 0.0, 112, 8, 0.08), (0.78, -0.05, 72, 12, 0.076), (0.845, -0.08, 74, 11, 0.07), (0.9, -0.11, 76, 9, 0.066)):
        row(z, y0, np.linspace(a0, 360 - a0, k), 0.112, w, rd, "head" if z > 0.82 else "body", lean=0.1, flick=0.22)
    row(0.5, 0.0, np.linspace(60, 300, 9), 0.1, 0.06, ([(0, BODY), (1, "#5A2D27")],), "body", lean=0.05, flick=0.08)


def add_scars(b):
    """Old scars: a cross and two cuts on the breast, a cross on the shoulder of its +X wing, a nick on the thigh."""
    V, F = [], []
    for p in b.k.parts:
        if p["name"].startswith(("coat", "plumage", "cap")) and not p["name"].endswith("L"):
            F += [[i + len(V) for i in f] for f in p["F"]]; V += b.back(p["V"]).tolist()
    tree = BVHTree.FromPolygons(V, F)
    def scar(name, c, d, lines, bone, w=0.0065):
        at = seen(tree, c, d)
        for i, L in enumerate(lines):
            b.add(f"{name}{i}", cutout(at, stroke(L, w), 0.0035, 0.012, 0.016), SCAR, bone, fuse=False, surface="skin")
    scar("scarx", (0.035, -0.2, 0.665), unit(0.42, -0.9, 0.05), [[(-0.036, 0.062), (0.0, 0.0), (0.036, -0.056)], [(0.036, 0.04), (0.004, -0.008), (-0.03, -0.05)]], "body", 0.0085)
    scar("scarb", (-0.04, -0.2, 0.75), unit(-0.2, -0.97, 0.05), [[(-0.03, 0.018), (0.0, 0.0), (0.022, -0.026)]], "body", 0.007)
    scar("scarc", (0.02, -0.18, 0.565), unit(0.3, -0.95, 0.0), [[(-0.026, 0.008), (0.0, -0.002), (0.024, 0.01)]], "body", 0.008)
    scar("scarw", (0.21, -0.02, 0.745), unit(0.9, -0.4, 0.25), [[(-0.036, 0.022), (0.0, 0.0), (0.036, -0.02)], [(-0.004, 0.03), (0.004, -0.004), (0.0, -0.034)]], "wingR", 0.0065)


# ==== the wings, folded ====================================================================================================
SH, AX, LONG = np.array([0, -0.085, 0.815]), unit(0, 0.765, -0.644), 0.79
FORE = unit(0, -0.644, -0.765)


def shell(s, q, off=0.0):
    """The folded wing: s from the shoulder to the point, q from its upper edge (-1) to its lower (1)."""
    s, q = np.asarray(s, float), np.asarray(q, float)
    w = np.interp(s, [0, 0.05, 0.14, 0.3, 0.55, 0.8, 1.05], [0.045, 0.105, 0.155, 0.185, 0.165, 0.115, 0.05])
    x = np.interp(s, [0, 0.06, 0.16, 0.3, 0.55, 0.8, 1.05], [0.135, 0.178, 0.206, 0.216, 0.198, 0.165, 0.128]) - 0.062 * np.abs(q) ** 2.2 + off
    m = np.interp(s, [0, 0.14, 0.4, 0.8, 1.05], [0.05, 0.085, 0.09, 0.03, -0.01])
    return SH + AX * (s * LONG)[..., None] + FORE * (m + q * w)[..., None] + np.array([1.0, 0, 0]) * x[..., None]


def quill(b, name, q0, q1, dq, s0, s1, off, stops, tip=0.36, thick=0.012, sharp=1.0):
    """A feather of the folded wing, from q0 at its root to q1 at its end: its rim darker, so that each parts from the next."""
    t = np.unique(np.concatenate([np.linspace(0, 1 - tip, 6), 1 - tip * np.cos(np.linspace(0, math.pi / 2, 7)) * 0.998]))
    g = np.where(t < 1 - tip, 1.0, np.clip(1 - ((t - 1 + tip) / tip) ** 2, 0, 1) ** (0.5 * sharp) * 0.96 + 0.04); j = np.linspace(-1, 1, 9)
    A = np.repeat((s0 + (s1 - s0) * t)[:, None], 9, 1); Q = (q0 + (q1 - q0) * t)[:, None] + dq * g[:, None] * j[None]
    P = shell(A, Q, off + 0.007 * t[:, None] - 0.006 * j[None] ** 2); V, F = sheet(lambda u, v: P, len(t), 9, thick)
    J = np.tile(j, len(t)); T = np.repeat(t, 9); C = ramp(T, stops) * np.where(np.abs(J) > 0.8, 0.66, np.where(np.abs(J) < 0.1, 0.84, np.where(J < 0, 1.06, 0.97)))[:, None]; C[T > 0.985] *= 0.72
    b.add(name, outward((V, F)), None, "wing{s}", tint=np.vstack([C, C]), fuse=False, mirror=True)


def add_wings(b):
    b.add("wingcore", outward(sheet(lambda u, v: shell(0.02 + 0.84 * u, 1.84 * v - 0.92, -0.016), 16, 9, 0.026)), REDDK, "wing{s}", fuse=False, mirror=True)
    bl = [(0, REDDK), (0.18, BLUEDK), (0.45, BLUE), (1, BLUELT)]
    for i in range(7):                                           # the long blue ones, one past another to the point
        q = -0.72 + 1.3 * i / 6; quill(b, f"long{i}", q, q * 0.72 - 0.1, 0.25, 0.42, 1.1 - 0.05 * i, 0.001 + 0.0022 * (i % 2) + 0.001 * i, bl, tip=0.26, sharp=1.35)
    for i in range(5):                                           # the lower ones, red
        q = 0.94 - 0.2 * i; quill(b, f"second{i}", q * 0.9, q, 0.2, 0.3, 0.72 + 0.035 * i, 0.0105 + 0.0015 * (i % 2), [(0, REDDK), (0.5, RED), (0.8, RED), (1, BLUE if i > 2 else REDLT)], tip=0.28, sharp=1.2)
    for i in range(6):
        q = -0.86 + 0.29 * i; quill(b, f"mid{i}", q, q, 0.21, 0.3, 0.655 - 0.016 * i, 0.0125 + 0.0016 * (i % 2), [(0, REDDK), (0.55, RED), (0.82, "#5C3440"), (1, BLUEDK)], tip=0.32)
    for r, (s0, s1, off, k, dq) in enumerate(((0.2, 0.5, 0.019, 7, 0.19), (0.12, 0.385, 0.0245, 7, 0.19), (0.05, 0.275, 0.03, 6, 0.22))):
        for i in range(k):
            q = -0.86 + 1.72 * (i + 0.5 * (r % 2)) / (k - 0.5); quill(b, f"plumage{r}{i}", q, q, dq, s0, s1 + 0.012 * math.sin(i * 2.1 + r), off + 0.0014 * (i % 2), [(0, RED), (0.6, RED), (1, REDLT)] if (i + r) % 2 else [(0, REDDK), (0.6, "#653029"), (1, RED)], tip=0.4)
    u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 21), indexing="ij"); P = shell(-0.012 + 0.185 * u * (1 + 0.1 * np.cos(v * 31)), 2.0 * v - 1.0, 0.0365 - 0.013 * u ** 3)
    b.add("cap", outward(sheet(lambda a, c: P, 9, 21, 0.018)), RED, "wing{s}", fuse=False, mirror=True)


# ==== the tail and the plume ===============================================================================================
def feather(b, name, L, w, face, colours, bone, thick=0.017, wob=0.0, tilt=0.0, n=76):
    """A flag of a feather: colours is [(from, colour, darker)...] along it, each edge drawn in a point; its vane nicked."""
    P = spline(L, n=n); t = np.linspace(0, 1, n); g = np.interp(t, [0, 0.1, 0.32, 0.55, 0.76, 0.9, 1], [0.16, 0.36, 0.78, 1.0, 0.86, 0.46, 0.02]) * w / 2
    nick = lambda ps: 1 - sum(0.34 * np.clip(1 - np.abs(t - p) / 0.026, 0, 1) for p in ps)
    (V, F), a, u, k = vane(P, g * nick((0.44, 0.72)), g * nick((0.56, 0.84)), face, thick, tilt)
    C = np.zeros((len(V), 3)); x = a - 0.035 * np.abs(u) + wob
    for s, c, d in colours:
        m = x >= s; C[m] = np.where((np.abs(u) < 0.5)[m][:, None], srgb(d), srgb(c))
    C = C * np.where(k < 0, 0.94, 1.0)[:, None]; b.add(name, (V, F), None, bone, tint=C, fuse=False)


def add_plume(b):
    """Five feathers swept back off the crown in one fan, its plane turned toward +X."""
    o = unit(0.5, 0.866, 0); f = unit(0.866, -0.5, 0.12); R = H + np.array([0.008, 0.02, 0.066]); Z = np.array([0, 0, 1.0])
    for i, (e, l, w, bow) in enumerate(((72, 0.3, 0.084, 0.19), (49, 0.47, 0.1, 0.24), (28, 0.5, 0.104, 0.22), (7, 0.39, 0.092, 0.17), (-12, 0.26, 0.074, 0.11))):
        q = math.radians(e); d, s = o * math.cos(q) + Z * math.sin(q), o * math.sin(q) - Z * math.cos(q); r = R + o * (0.004 * i) - Z * 0.012 * i
        L = [r - d * 0.03, r + d * l * 0.33 - s * l * 0.02, r + d * l * 0.68 + s * l * bow * 0.45, r + d * l * 0.96 + s * l * bow]
        feather(b, f"plume{i}", [p + f * (0.012 * (2 - i)) for p in L], w, f, [(-1, BLUE, BLUEDK), (0.4, WHITE, CREAM), (0.61, CRIMSON, CRIMSONDK)], "head", wob=0.02 * math.sin(i * 2))
    for i, (x, y, z, e, L) in enumerate(((0.0, -0.035, 0.08, 30, 0.1), (0.032, -0.02, 0.074, 24, 0.095), (-0.032, -0.02, 0.074, 24, 0.095), (0.055, 0.01, 0.06, 12, 0.1), (-0.055, 0.01, 0.06, 12, 0.1), (0.0, 0.04, 0.066, 14, 0.1))):
        q = math.radians(e); d = unit(x * 4, math.cos(q), math.sin(q)); p = H + np.array([x, y, z]) - d * 0.02
        V, F = lick([p, p + d * L * 0.4, p + d * L * 0.75, p + d * L * 1.05 + (0, 0, 0.006)], [0.02, 0.025, 0.016, 0.0015], (x * 8, -0.3, 1), 0.5); b.add(f"crest{i}", (V, F), None, "head", tint=ramp(np.clip((V - p) @ d / L, 0, 1), [(0, REDDK), (0.5, RED), (1, REDLT)]), fuse=False)


def add_tail(b):
    for i, y in enumerate((-30, 30, -15, 15, 0)):
        q = math.radians(y + 7); d = unit(math.sin(q), math.cos(q), -0.56 + 0.05 * abs(y) / 30); r = np.array([0.03 * math.sin(q), 0.14, 0.455 - 0.006 * i]); l = 0.5 - 0.02 * abs(y) / 15; up = np.array([0, 0, 1.0])
        L = [r, r + d * l * 0.35, r + d * l * 0.7 + up * l * 0.01, r + d * l + up * l * 0.055]
        feather(b, f"tail{i}", L, 0.125, unit(-0.5 * math.sin(q), 0.45, 0.9), [(-1, REDDK, BODY), (0.24, WHITE, CREAM), (0.52, CRIMSON, CRIMSONDK), (0.77, BLUE, BLUEDK)], "tail", thick=0.016 + 0.002 * i, wob=0.012 * math.sin(i * 1.7))


# ==== the head =============================================================================================================
def add_head(b):
    s = 1.3
    P = [H + np.array(p) * s for p in ((0, -0.05, 0.0), (0, -0.098, 0.008), (0, -0.145, -0.002), (0, -0.176, -0.034), (0, -0.181, -0.075))]
    V, F = tube(P, np.array([0.045, 0.041, 0.032, 0.0185, 0.002]) * s, seg=18, per=5); L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); o = V - L[j]; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    li = smoothstep(0.3, 0.95, o @ unit(0.2, -0.45, 0.85))[:, None] * 0.75; lo = smoothstep(0.1, 0.9, -o[:, 2])[:, None] * 0.7; C = srgb(GOLD) * (1 - li) + srgb(GOLDLT) * li; C = C * (1 - lo) + srgb(GOLDDK) * lo
    b.add("beak", outward((V * (0.82, 1, 1), F)), None, "head", tint=C, fuse=False, surface="shell")
    V, F = tube([H + np.array(p) * s for p in ((0, -0.05, -0.036), (0, -0.095, -0.042), (0, -0.13, -0.048))], np.array([0.032, 0.024, 0.008]) * s, seg=12, per=4)
    b.add("lowbeak", outward((V * (0.86, 1, 1), F)), GOLDDK, "head", fuse=False, surface="shell")
    # the gape's yellow lip runs back under the eye
    b.add("gape", lick([H + np.array(p) for p in ((0.026, -0.14, -0.031), (0.05, -0.105, -0.037), (0.071, -0.062, -0.034), (0.08, -0.028, -0.029))], [0.01, 0.0125, 0.0115, 0.004], (0, 0, 1), 0.8), GOLD, "head", fuse=False, mirror=True, surface="shell")
    b.add("nare", outward(ell(H + (0.036, -0.142, 0.018), (0.005, 0.0125, 0.0065), rot=(20, 0, 0), sub=2)), INK, "head", fuse=False, mirror=True)
    # the brow: straw feathers from the beak's root over the eye, and a second tuft that breaks away behind
    def straw(n, P, r):
        P = [H + np.array(p) for p in P]; V, F = lick(P, r, (0.75, -0.3, 0.55), 0.6); t = np.linalg.norm(V - P[0], axis=1); b.add(n, (V, F), None, "head", tint=ramp(t / t.max(), [(0, STRAWDK), (0.3, STRAW), (1, "#D3B79B")]), fuse=False, mirror=True)
    straw("brow", [(0.026, -0.102, 0.035), (0.058, -0.082, 0.056), (0.088, -0.035, 0.067), (0.108, 0.028, 0.078)], [0.012, 0.0185, 0.018, 0.0015])
    straw("brow2", [(0.074, -0.038, 0.072), (0.094, 0.01, 0.086), (0.112, 0.052, 0.108), (0.128, 0.08, 0.144)], [0.012, 0.0165, 0.0125, 0.0015])


def look(u, v):
    C = np.tile(srgb("#E8B23C"), (len(u), 1)); r = np.hypot((u - 0.02) / 0.66, (v + 0.02) / 0.84); C[r > 1] = srgb("#F6E3A8"); C[np.hypot((u - 0.0) / 0.32, (v + 0.02) / 0.42) < 1] = srgb(INK)
    C[np.hypot((u - 0.2) / 0.13, (v - 0.24) / 0.16) < 1] = 1.0
    return C


def imperavia(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, S)
    add_body(b); tree = b.skin(0.0105)
    add_coat(b, tree); add_wings(b); add_scars(b); add_plume(b); add_tail(b); add_head(b)
    ob = b.build(voxel=0.0105, smooth=4, band=0.006, wband=0.035)
    # folded wings beat only a little: a share of their bones' swing
    ease(ob, {"wing": 0.3})
    gl.eyes(b, H, HR, look, RED, INK, de=(0.68, -0.7, 0.13), half=(0.041, 0.034))
    k.export(out)


if __name__ == "__main__":
    imperavia(*args())
