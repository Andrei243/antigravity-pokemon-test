# Ursimora, the cutter (Carpathia No. 10238), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ursimora.py -- <the export's Ursimora.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10238-Ursimora.jpg) and its brief (CP-dex-6, "238. Ursimora: the
# cutter"): the eldest of the three Fates. Bowed and broad in her robes, a deep hood edged with silver over the grey muzzle
# of an old, kind beast: heavy lids, white brows, a small smile; white hair hanging out of the hood, ears worn to wisps that
# stream from it. A cape in two layers over a violet robe open on grey, sleeves wide enough to hide in, silver scrolls on
# every border; silver shears in one hand and the golden thread held out from the other. She has no feet: her hem comes
# undone in smoke, violet going to the blue of evening, and she hangs a hand's breadth over the ground.
#
# The picture looks to the right and the game shows a model looking to the left: it is laid out mirrored (a place's px is
# 1024 less the picture's), in the sisters' frame (ursivia.py: Place, Drape, folds, sleeve, hand, thread).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

u_ = sibling("ursivia")
c_ = sibling("cerbel")                       # its mouth
m, ramp, mix = u_.m, u_.ramp, u_.mix
TOWARD, RIGHT, UP = u_.TOWARD, u_.RIGHT, u_.UP

FUR, FURLT, FURDK, NOSE, INK = "#A99CBE", "#C9C0D6", "#7E6F98", "#54456A", "#2B2140"
VIOLET, VIOLETLT, VIOLETDK, INSIDE = "#65488C", "#8264AC", "#3D2A60", "#2C2143"
GREY, GREYLT, GREYDK = "#5A5866", "#787584", "#37353F"
SCARF, SCARFDK = "#7A62A0", "#4C3A6E"
SILVER, HAIR, HAIRDK = "#AEACC8", "#BFBAD0", "#8E87A8"
MISTV, MISTM, MISTB, MISTL = "#6A4F8A", "#776D96", "#64819C", "#849DB4"
AT = u_.Place(464, 945, 0.00144, 0.151)
NEAR, FAR = (482, 428, 158), (206, 322, 100)                                 # the fist on the shears; where the other hand lets the thread go


def dyed(base, light, dark, wave=0.4, seed=0.0):
    def f(T, Y, s):
        C = mix(np.tile(srgb(base), (len(T), 1)), light, wave * smoothstep(0.1, 1.0, np.sin(np.radians(T * 1.7 + 50) + Y * 0.012 + seed))); return mix(C, dark, s * 0.95)
    return f


def curl(k, C, name, u, q, r, turns=1.5, turn=1, a0=0.0, tail=1.6, w=2.2, bone="body", share=None):
    """A silver scroll on a cloth: a spiral of r pixels about (u, q), its end run out in a tail."""
    e = 0.004; p = C.on(np.array([u, u + e, u]), np.array([q, q, q + e]), 0); eu, eq = (max(np.linalg.norm(p[i] - p[0]) / e / C.U, 1) for i in (1, 2)); L = []
    for i in range(3):
        f = tail * (3 - i) / 3; a = a0 - turn * 0.25 * f; L.append((math.cos(a) * r * (1 + f * 0.6), math.sin(a) * r * (1 + f * 0.6)))
    for x in np.linspace(0, 1, int(8 * turns)):
        a = a0 + turn * x * turns * 2 * math.pi; g = r * (1 - 0.82 * x); L.append((math.cos(a) * g, math.sin(a) * g))
    L = [(np.clip(u + a / eu, 0.005, 0.995), np.clip(q + b / eq, 0.01, 0.985)) for a, b in L]; C.seam(k, name, L, w, SILVER, bone, share=share, n=int(13 * turns) + 5, lift=0.6, seg=4)


def trims(k, C, name, edges, r=5.0, bone="body", share=None, n=60):
    """Silver along a cloth's edges: 'l' and 'r' its two sides, 't' its top, 'b' its hem."""
    v = np.linspace(0, 1, 24)
    for e in edges:
        C.seam(k, f"{name}{e}", [{"l": (0.0, x), "r": (1.0, x), "t": (x, 0.0), "b": (x, 1.0)}[e] for x in v], r, SILVER, bone, share=share, n=n * (2 if e in "tb" else 1), lift=0, seg=5)


# ---- the head ------------------------------------------------------------------------------------------------------------------
H0 = m.Head(AT(498, 172, -14), 9, -11, 0.246)
ROWS = ((0.16, 0.18, 0.2, 0.15), (0.06, 0.3, 0.31, 0.27), (-0.08, 0.35, 0.335, 0.33), (-0.22, 0.34, 0.3, 0.33), (-0.34, 0.275, 0.215, 0.275), (-0.45, 0.2, 0.135, 0.215), (-0.56, 0.17, 0.1, 0.185), (-0.65, 0.15, 0.085, 0.15))
EYE, EYEN, EYEH = (0.2, -0.335, 0.095), (0.62, -0.75, 0.16), (0.0255, 0.0195)
ALMOND = [(-1.15, -0.45), (-0.85, 0.3), (-0.4, 0.75), (0.1, 0.85), (0.65, 0.6), (1.1, -0.05), (0.8, -0.6), (0.3, -0.9), (-0.3, -0.92), (-0.8, -0.75)]


def add_head(k, H):
    k.add("skull", H.put(m.loft([((0, y, 0), w, lo, hi) for y, w, lo, hi in ROWS], (0, 0, 1), sq=2.1, seg=26)), FUR, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"cheek{b}", H.put(ell((s * 0.2, -0.17, -0.18), (0.16, 0.24, 0.2))), FUR, "head"); k.add(f"lip{b}", H.put(ell((s * 0.075, -0.56, -0.07), (0.1, 0.13, 0.1))), FUR, "head"); k.add(f"browbone{b}", H.put(ell((s * 0.16, -0.27, 0.2), (0.12, 0.1, 0.06), rot=(0, s * 14, 0))), FUR, "head")
    k.add("chin", H.put(ell((0, -0.49, -0.18), (0.11, 0.14, 0.065))), FUR, "head"); k.add("nose", outward(H.put(ell((0, -0.675, 0.055), (0.1, 0.068, 0.07), rot=(-14, 0, 0), sub=3))), NOSE, "head", fuse=False, surface="skin")
    k.add("neck", tube(AT.line([(500, 190, -10), (490, 250, 0), (486, 320, 0)]), np.array([60, 58, 62]) * AT.U, seg=16, per=5), FUR, "head", surface="fur")


def add_fur(k, H):
    """The tufts of her jaw and the beard under her chin, run into the head."""
    for s, b in ((1, "R"), (-1, "L")):
        for i, (x, y, z, dx, dz, r) in enumerate(((0.3, -0.06, -0.1, 0.09, -0.24, 0.07), (0.29, -0.16, -0.2, 0.06, -0.26, 0.07), (0.23, -0.26, -0.26, 0.03, -0.26, 0.065))):
            k.add(f"jaw{b}{i}", tube([H.at(x * 0.7 * s, y, z + 0.08), H.at(x * s, y - 0.02, z), H.at((x + dx * 0.8) * s, y - 0.02, z + dz * 0.55), H.at((x + dx * 0.8) * s, y + 0.02, z + dz)], np.array([r * 0.8, r, r * 0.72, 0.012]) * H.s, seg=10, per=4), FUR, "head")
    k.add("bib", H.put(ell((0, -0.33, -0.3), (0.17, 0.12, 0.17))), FUR, "head")
    for i, (x, l) in enumerate(((0.0, 0.25), (0.08, 0.2), (-0.08, 0.2), (0.15, 0.13), (-0.15, 0.13))):
        k.add(f"beard{i}", tube([H.at(x * 0.6, -0.36, -0.24), H.at(x, -0.41, -0.36), H.at(x * 1.15, -0.41, -0.36 - l * 0.55), H.at(x * 0.95, -0.36, -0.36 - l)], np.array([0.06, 0.062, 0.045, 0.012]) * H.s, seg=10, per=4), FUR, "head")


def lock(k, name, pts, r, flat=0.45, bone="head", share=None, tip=HAIRDK, root=HAIR, axis=None, surface="fur"):
    s, f, _ = m.tress(pts, np.array(r) * AT.U, TOWARD if axis is None else axis, flat, seg=8, per=5); m.tint(k, name, s, ramp(f, [(0, root), (0.6, root), (1, tip)]), bone, share=share, surface=surface)


def add_hair(k, H, at):
    # locks that fall out of the hood on her breast, the wisps of her ears, the tufts of jaw and chin, white brows
    hang = lambda P: (lambda w: {"head": 1 - w, "body": w})(smoothstep(225, 300, at.back(P)[1]))
    for i, (L, r) in enumerate((([(540, 122, 26), (554, 160, 52), (556, 210, 74), (546, 260, 88), (536, 310, 100), (520, 362, 98)], (5, 9, 12, 11, 7, 1.5)), ([(530, 124, 30), (542, 168, 56), (536, 220, 80), (524, 270, 94), (522, 316, 100), (508, 342, 100)], (5, 8, 10, 9, 6, 1.5)), ([(550, 128, 18), (566, 176, 44), (566, 230, 66), (560, 280, 84), (552, 322, 98), (546, 350, 98)], (5, 8, 11, 10, 7, 2)),
                                ([(424, 124, 14), (410, 168, 36), (404, 220, 56), (406, 270, 72), (400, 320, 84), (410, 366, 88)], (5, 8, 10, 10, 6, 1.5)), ([(434, 126, 20), (421, 176, 46), (420, 230, 66), (424, 280, 84), (418, 326, 92), (424, 350, 94)], (5, 7, 10, 9, 6, 1.5)))):
        lock(k, f"hang{i}", at.line(L), r, share=hang)
    for i, (L, r) in enumerate((([(560, 112, 14), (596, 122, 14), (632, 142, 8), (664, 156, -2), (690, 150, -8), (706, 158, -10)], (15, 21, 17, 10, 6, 1.5)), ([(562, 128, 18), (598, 146, 18), (632, 168, 12), (660, 184, 4), (690, 192, -2), (708, 214, -4), (700, 222, -4)], (15, 20, 17, 11, 7, 4, 1.5)), ([(564, 146, 20), (592, 166, 20), (616, 188, 14), (634, 206, 8), (656, 214, 6)], (12, 15, 11, 6, 1.5)),
                                ([(414, 124, 6), (392, 142, 8), (372, 170, 6), (356, 204, 2), (340, 236, -2), (334, 262, -2), (346, 268, -2)], (14, 18, 16, 12, 8, 4, 1.5)), ([(412, 142, 10), (394, 166, 12), (380, 196, 10), (372, 224, 8), (360, 246, 6)], (11, 14, 11, 6, 1.5)))):
        lock(k, f"earwisp{i}", at.line(L), r, 0.4, tip=FURDK, root="#B9ADCB")


def add_face(k, H, tree):
    c_.mouth(k, H, tree, INK, line=((-0.66, -0.055), (-0.62, -0.115), (-0.53, -0.15), (-0.42, -0.14), (-0.34, -0.085)), r=0.0115)
    def on(x, y, z, d):
        d = H.way(*d); return u_.cast(tree, H.at(x, y, z) + d * 0.2, -d), d
    for s in (1, -1):
        for i, L in enumerate((((0.06, -0.33, 0.2), (0.13, -0.33, 0.245), (0.21, -0.3, 0.25), (0.3, -0.26, 0.2)), ((0.1, -0.33, 0.2), (0.18, -0.31, 0.215), (0.27, -0.28, 0.18), (0.33, -0.24, 0.12)))):       # her white brows
            P = [on(x * s, y, z, (0.3 * s, -1, 0.35)) for x, y, z in L]; P = [p + d * 0.004 for p, d in P if p is not None]
            if len(P) > 2:
                lock(k, f"brow{s}{i}", P, np.array([0.022, 0.034, 0.03, 0.006]) * H.s / AT.U, 0.6, tip="#EFEDF6", root="#EFEDF6", axis=H.way(0.3 * s, -1, 0.3))
        for i, L in enumerate((((0.1, -0.36, -0.0), (0.2, -0.34, -0.035), (0.31, -0.29, 0.01)), ((0.33, -0.27, 0.1), (0.37, -0.23, 0.08), (0.4, -0.2, 0.03)))):                                                         # a bag under the eye, a crease at its corner
            P = [on(x * s, y, z, (0.62 * s, -0.75, 0.05))[0] for x, y, z in L]; P = [p for p in P if p is not None]
            if len(P) > 2:
                k.add(f"crease{s}{i}", outward(tube(P, [0.0008, 0.0022, 0.0008], seg=6, per=5)), FURDK, "head", fuse=False)


def old_eye(u, v):
    """A tired, kind eye: half under its lid, violet, a small light."""
    C = np.tile(srgb("#EDE9F4"), (len(u), 1)); e = np.hypot((u + 0.05) / 0.56, (v + 0.1) / 0.72); C[e < 1] = srgb("#5C458A"); C[(e < 0.86) & (v < -0.12)] = srgb("#8E78BE"); C[np.hypot((u + 0.05) / 0.26, (v + 0.08) / 0.36) < 1] = srgb("#2A1D45")
    C[np.hypot((u + 0.27) / 0.15, (v - 0.02) / 0.17) < 1] = (1, 1, 1); t = 0.16 - 0.2 * u - 0.12 * u * u; C[v > t - 0.13] = srgb(INK); C[v > t + 0.12] = srgb("#9486AD"); C[v > 0.66] = srgb(FUR); return C


# ---- what she wears --------------------------------------------------------------------------------------------------------------
def add_hood(k, at):
    D = u_.Drape(at, [(62, 494, 516, -20, 6, 6), (74, 462, 546, -16, 40, 36), (100, 432, 574, -10, 72, 62), (145, 412, 596, -6, 90, 80), (195, 400, 614, -4, 92, 90), (245, 394, 630, 0, 88, 96), (290, 392, 640, 2, 82, 96)])
    a = [(62, -22), (82, -22), (87, -6), (102, 16), (145, 34), (195, 37), (245, 30), (290, 8)]; b = [(62, 338), (82, 338), (87, 322), (102, 302), (145, 292), (195, 290), (245, 298), (290, 318)]
    share = lambda P: (lambda w: {"head": 1 - w, "body": w})(smoothstep(225, 290, at.back(P)[1]))
    def soft(T, Y):                                                                                                # it sinks on her nape in soft rolls
        f = np.sin((Y + 34 * np.cos(np.radians(T - 170))) / 11.5); w = smoothstep(150, 225, Y); return f * w * 6, smoothstep(-0.55, -1.0, f) * w
    C = D.cloth((a, b), 63, 288, relief=soft, tone=dyed(VIOLET, VIOLETLT, VIOLETDK), nu=64, nv=36).lay(k, "hood", "head", share=share, thick=8, lining=INSIDE, step=(2, 3)); v = np.linspace(0.095, 0.97, 22)
    for e, n in ((0.0, "near"), (1.0, "far")):
        C.seam(k, f"brim{n}", [(e, x) for x in v], 5.0, SILVER, "head", share=share, n=60, lift=0); C.seam(k, f"brimin{n}", [(abs(e - 0.075), x) for x in v], 2.3, SILVER, "head", share=share, n=50, lift=0.6, seg=5)
    for i, (x, q, r, t) in enumerate(((0.04, 0.3, 8, 1), (0.04, 0.42, 9, -1), (0.04, 0.54, 9, 1), (0.04, 0.66, 9, -1), (0.04, 0.78, 8, 1), (0.96, 0.36, 8, -1), (0.96, 0.5, 9, 1), (0.96, 0.64, 9, -1), (0.96, 0.78, 8, 1))):
        curl(k, C, f"hoodcurl{i}", x, q, r, 1.1, t, 1.5 * t, 1.0, 1.9, "head", share)


def add_robes(k, at):
    share = u_.grounded(at, 620, 900)
    # the smoke she stands in: folds swept to one side that come apart in tongues
    D = u_.Drape(at, [(560, 392, 566, 0, 74, 74), (680, 352, 640, 0, 110, 120), (780, 308, 712, 0, 146, 164), (850, 262, 768, 0, 184, 204), (912, 206, 826, 0, 222, 240)])
    n = 17; f0, f1 = u_.fan(-180, 180, n, 4), u_.fan(-150, 210, n, 4); L = [[(560, p), (760, p * 0.75 + q * 0.25), (912, q)] for p, q in zip(f0, f1)]
    def smoke(T, Y, s):
        g = smoothstep(560, 905, Y + 26 * np.sin(np.radians(T * 3))); C = ramp(g, [(0, GREYDK), (0.3, "#55486E"), (0.6, MISTV), (0.9, "#735F90"), (1, MISTM)]); C = mix(C, MISTL, smoothstep(0.35, 1, np.sin(np.radians(T * 2 + 30) + Y * 0.02)) * smoothstep(780, 900, Y) * 0.3); return mix(C, "#4B3E6B", s * 0.75)
    D.cloth((-180, 180), 562, lambda T: 874 + 6 * np.sin(np.radians(T * 9)), relief=u_.pleats(L, [(560, 4), (760, 11), (912, 17)], ref=17), tone=smoke, nu=116, nv=24, closed=True).lay(k, "smoke", share=share, thick=4, lining="#4B3E6B", step=(1, 2), surface="fur")
    # its hem runs out in tongues: broad where they leave the folds, side by side, swept away to either hand and curled up at the tip
    rs = np.random.RandomState(8); g = np.array([-1, -0.86, -0.45, 0, 0.45, 0.86, 1.0]); a = np.linspace(0, 1, 15); num = 0
    for count, off, y0, long_, first in ((15, 0, 846, 1.0, 4), (10, -16, 856, 0.85, 19)):
        for i in range(count):
            th = first + 360 * i / count + rs.uniform(-3, 3); half = 180 / count * 1.12; sn, cs = math.sin(math.radians(th)), math.cos(math.radians(th)); e = D.put(np.array([th - 1, th + 1]), np.array([900.0, 900.0]), 0); lat = unit(*(e[1] - e[0])); out = np.cross(lat, UP) * -1; o = D.put(np.array([th]), np.array([y0]), off)[0]
            out = out if out @ (o - at(516, y0, 0)) > 0 else -out; far = (56 + 58 * sn * sn + rs.uniform(-10, 18)) * long_; S = (112 * cs * (1 if sn >= 0 else -1) + rs.uniform(-20, 20)) * long_; up = ((8 + 88 * abs(sn) ** 4) * rs.uniform(0.55, 1.25) + rs.uniform(0, 12)) * long_; foot = 76 - (y0 - 846)
            L = [(0, 0, 0), (0.3, 0.03, -0.42 * foot), (0.62, 0.2, -0.84 * foot), (0.88, 0.5, -foot), (1.08, 0.8, -foot + 0.14 * (up + 22)), (1.14, 0.98, -foot + 0.5 * (up + 22)), (1.08, 1.06, -foot + 0.78 * (up + 22)), (1.22, 1.22, -foot + up + 22)]
            C = spline([o + (out * x * far + lat * y * S + UP * z) * at.U for x, y, z in L], n=15); T = np.gradient(C, axis=0); W = np.cross(unit(*(out * 0.55 + UP * 0.8)), T); W /= np.linalg.norm(W, axis=1, keepdims=True); W *= np.sign((W @ lat).mean()); wide = np.linalg.norm(D.put(np.array([th + half]), np.array([y0]), 0)[0] - D.put(np.array([th - half]), np.array([y0]), 0)[0]) / 2
            taper = (1 - a) ** 1.25 * (1 + 0.16 * np.sin(a * 9 + i)) + 0.01; P = C[:, None] + W[:, None] * (g[None] * taper[:, None] * wide)[..., None]; base = np.stack([D.put(th + g * half, np.full(7, y0 + 62 * 0.42 * min(x / 0.17, 2.4)), off) for x in a]); P = base * (1 - smoothstep(0.0, 0.34, a))[:, None, None] + P * smoothstep(0.0, 0.34, a)[:, None, None]
            N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N = N if (N @ unit(*(out + UP * 0.6))).mean() > 0 else -N; P = P + N * ((1 - g[None] ** 2) * taper[:, None] * 13 * at.U + (26 * smoothstep(0, 0.24, a) - 22)[:, None] * at.U)[..., None]
            K = ramp(np.repeat(a, 7), [(0, MISTV if num % 3 else MISTM), (0.3, MISTM), (0.68, MISTB), (1, MISTL)]); q = smoothstep(0.02, 0.25, np.repeat(a, 7))[:, None]; K = mix(K, "#4B3E6B", smoothstep(0.5, 1.0, np.abs(np.tile(g, 15))) * 0.4 * (1 - np.repeat(a, 7)))
            K = (smoke(np.tile(th + g * half, 15), np.full(105, y0 + 10.0), np.zeros(105)) * (1 - q) + K * q).reshape(P.shape)
            if (np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]) * N[:-1, :-1]).sum() > 0:
                P, N, K = P[:, ::-1], N[:, ::-1], K[:, ::-1]
            u_.Cloth(P, N, K, at.U).lay(k, f"tongue{num}", "root", thick=7, lining="#4B3E6B", step=(1, 6), surface="fur"); num += 1
    for i, (px, py, t, r) in enumerate(((196, 800, 40, 11), (842, 838, 40, 12), (828, 742, -10, 10), (420, 928, 236, 9), (640, 924, 200, 9), (240, 742, 50, 8))):                                                                            # shreds come loose
        g = 1 if px > 500 else -1; L = [(px, py, t), (px + 16 * g, py + 6, t), (px + 28 * g, py - 8, t), (px + 24 * g, py - 24, t), (px + 34 * g, py - 38, t)]; s, q, _ = m.tress(at.line(L), np.array([1.5, r * 0.8, r, r * 0.6, 1]) * at.U, TOWARD, 0.5, seg=8, per=4); m.tint(k, f"shred{i}", s, ramp(q, [(0, MISTM), (1, MISTB)]), "root", surface="fur")
    # the grey robe within, crossed on her breast, tied with a sash
    D = u_.Drape(at, [(300, 408, 566, 0, 62, 62), (400, 404, 552, 0, 70, 62), (480, 408, 548, 0, 68, 62), (600, 378, 580, 0, 94, 86), (720, 350, 640, 0, 126, 120), (800, 330, 680, 0, 152, 142)])
    L = [[(500, p), (640, p * 1.0 - 4), (800, p * 1.05 - 8)] for p in np.linspace(-100, 60, 13)]; g = dyed(GREY, GREYLT, GREYDK, 0.5)
    hem = lambda T: 786 + 18 * np.sin(np.radians(T * 6)) - 24 * np.abs(np.sin(np.radians(T * 11)))
    D.cloth((-112, 74), 305, hem, relief=u_.pleats(L, [(300, 0), (480, 1), (620, 9), (800, 13)], ref=13), tone=lambda T, Y, s: mix(g(T, Y, s), MISTV, smoothstep(660, 790, Y) * 0.8), nu=64, nv=28).lay(k, "innerrobe", share=share, thick=4, lining=GREYDK, step=(1, 3))
    for i, L in enumerate(([(20, 330), (0, 372), (-26, 420), (-46, 470)], [(-86, 330), (-64, 372), (-40, 420), (-22, 470)])):
        a = np.array(L, float); P = D.put(a[:, 0], a[:, 1], 5 + 4 * (1 - i)); u_.cord_of(k, f"lapel{i}", spline(P, n=22), 6.5 * at.U, GREYLT if i == 0 else GREYDK, "body", seg=7)
    S = u_.Drape(at, [(462, 406, 550, 0, 76, 66), (482, 404, 552, 0, 79, 68), (504, 402, 556, 0, 78, 70)]); S.cloth((-112, 74), 464, 502, relief=u_.swags([[(-112, 476), (74, 470)], [(-112, 490), (74, 488)]], 4, ref=12), tone=dyed(SCARF, SCARF, SCARFDK, 0), nu=36, nv=16).lay(k, "sash", thick=6, lining=SCARFDK, step=(4, 4))
    # the violet robe over it, open down the front
    D = u_.Drape(at, [(290, 392, 640, 0, 78, 88), (400, 380, 640, 0, 92, 104), (500, 372, 664, 0, 104, 120), (600, 344, 696, 0, 130, 144), (700, 302, 742, 0, 160, 174), (800, 262, 790, 0, 192, 206)])
    a = [(290, 2), (400, -6), (500, -4), (640, -1), (800, 4)]; b = [(290, 300), (400, 312), (500, 314), (640, 310), (800, 304)]; n = 15; L = [[(400, p), (600, p), (800, q)] for p, q in zip(u_.fan(-6, 312, n, 9), u_.fan(4, 304, n, 9))]
    hem = lambda T: 772 + 14 * np.sin(np.radians(T * 4 + 20)) - 30 * smoothstep(30, 0, T) - 24 * smoothstep(276, 304, T)
    C = D.cloth((a, b), 296, hem, relief=u_.pleats(L, [(290, 2), (500, 8), (800, 17)], ref=17), tone=dyed(VIOLET, VIOLETLT, VIOLETDK), nu=112, nv=32).lay(k, "robe", share=share, thick=5, lining=INSIDE, step=(1, 5)); trims(k, C, "robe", "lrb", 3.9, share=share, n=80)
    v = np.linspace(0, 1, 40); C.seam(k, "robeinner", [(x, 0.86) for x in v], 2.3, SILVER, share=share, n=150, lift=1, seg=5)
    for i, x in enumerate(np.linspace(0.05, 0.95, 13)):
        curl(k, C, f"hemcurl{i}", x, 0.925, 17, 1.4, 1 if i % 2 else -1, 0.5 if i % 2 else 2.6, 2.0, 2.4, share=share)
    for j, x in enumerate((0.965, 0.04)):
        for i, q in enumerate((0.42, 0.52, 0.62, 0.72, 0.81)):
            curl(k, C, f"edgecurl{j}{i}", x, q, 12 + 1.4 * i, 1.3, 1 if (i + j) % 2 else -1, 1.6, 1.6, 2.2, share=share)


def add_cape(k, at):
    """Two layers over her shoulders, the grey under the violet, each edged in silver; the scarf within; a tail of cloak behind."""
    D = u_.Drape(at, [(250, 400, 610, 0, 60, 74), (290, 374, 654, 0, 84, 100), (340, 350, 692, 0, 100, 122), (400, 336, 712, 0, 112, 138), (440, 330, 722, 0, 118, 146)])
    f = lambda T: 386 + 12 * np.cos(np.radians(T * 2 - 180)) + 8 * np.sin(np.radians(T * 7)); C = D.cloth(([(250, 14), (440, 26)], [(250, 318), (440, 300)]), 262, f, relief=u_.pleats([[(250, p), (440, p)] for p in np.linspace(10, 310, 11)], [(250, 0), (440, 9)], ref=22), tone=dyed(GREY, GREYLT, GREYDK, 0.4), nu=72, nv=16).lay(k, "undercape", thick=6, lining=GREYDK, step=(3, 6)); trims(k, C, "under", "b", 3.6)
    for i, x in enumerate(np.linspace(0.06, 0.94, 12)):
        curl(k, C, f"undercurl{i}", x, 0.84, 12, 1.2, 1 if i % 2 else -1, 0.5 if i % 2 else 2.6, 1.8, 2.2)
    D = u_.Drape(at, [(226, 416, 604, 0, 62, 70), (256, 392, 632, 0, 86, 92), (290, 372, 662, 0, 102, 114), (330, 358, 684, 0, 114, 130), (400, 350, 696, 0, 120, 138)])
    f = u_.around([(-2, 392), (10, 384), (34, 352), (70, 330), (120, 330), (180, 338), (240, 330), (290, 334), (312, 362), (322, 380)])
    C = D.cloth(([(226, 24), (300, 6), (400, -4)], [(226, 304), (300, 314), (400, 322)]), 232, f, relief=u_.pleats([[(226, p), (400, p)] for p in np.linspace(10, 310, 9)], [(226, 0), (400, 7)], ref=28), tone=dyed(VIOLET, VIOLETLT, VIOLETDK), nu=80, nv=20).lay(k, "cape", thick=8, lining=INSIDE, step=(2, 5)); trims(k, C, "cape", "lrb", 4.4)
    v = np.linspace(0.0, 1, 40); C.seam(k, "capein", [(x, 0.42) for x in v], 2.3, SILVER, n=130, lift=0.8, seg=5)
    for i, x in enumerate(np.linspace(0.05, 0.95, 13)):
        curl(k, C, f"capecurl{i}", x, 0.71, 15, 1.6, 1 if i % 2 else -1, 0.5 if i % 2 else 2.6, 1.9, 2.5)
    # the scarf, wound twice
    D = u_.Drape(at, [(232, 424, 560, 0, 62, 54), (262, 414, 572, 2, 78, 58), (300, 410, 574, 4, 84, 60), (336, 420, 556, 4, 78, 56)])
    L = [[(-100, 248), (-30, 262), (40, 250), (90, 238)], [(-100, 264), (-30, 286), (40, 268), (90, 250)], [(-100, 282), (-30, 312), (40, 290), (90, 268)]]
    D.cloth((-104, 84), [(-104, 236), (-30, 266), (84, 238)], [(-104, 300), (-30, 338), (40, 316), (84, 290)], relief=u_.swags(L, 11, ref=26), tone=dyed(SCARF, "#9079B6", SCARFDK, 0.3), nu=48, nv=30).lay(k, "scarf", thick=6, lining=SCARFDK, step=(4, 4), surface="fur")
    # the cloak's tail, flung out behind: two edges that run together in a point
    A = spline(at.line([(640, 372, -86), (706, 430, -78), (758, 520, -70), (792, 600, -62), (772, 676, -58)]), n=26); B = spline(at.line([(620, 380, -118), (656, 460, -112), (694, 540, -96), (724, 584, -82), (768, 672, -60)]), n=26); g = np.linspace(0, 1, 11); q = np.linspace(0, 1, 26)
    P = A[:, None] * (1 - g)[None, :, None] + B[:, None] * g[None, :, None]; N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N *= np.sign((N @ TOWARD).mean()); W = np.sin(g[None] * 3 * math.pi + q[:, None] * 1.5) * np.sin(np.pi * q ** 0.8)[:, None]; P = P + N * (W * 13 * at.U)[..., None]
    if (np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]) * N[:-1, :-1]).sum() > 0:
        P, N, W = P[:, ::-1], N[:, ::-1], W[:, ::-1]
    K = mix(mix(np.tile(srgb(GREYDK), (26 * 11, 1)), GREY, smoothstep(-0.6, 0.8, W.ravel())), VIOLETDK, smoothstep(0.5, 1, np.repeat(q, 11)) * 0.6).reshape(P.shape); share = u_.grounded(at, 560, 900); u_.Cloth(P, N, K, at.U).lay(k, "cloaktail", share=share, thick=5, lining=VIOLET, step=(2, 3))
    for n, E in (("a", A), ("b", B)):
        u_.cord_of(k, f"tailtrim{n}", (P[:, 0] if np.linalg.norm(P[12, 0] - E[12]) < np.linalg.norm(P[12, -1] - E[12]) else P[:, -1]), 3.8 * at.U, SILVER, "body", share=share, surface="metal", seg=5)


# The arm that holds the shears swings two thirds as far as its bone, or they would come across her face
HOLD = {"R": lambda P: {"armR": np.full(len(P), 0.62), "body": np.full(len(P), 0.38)}, "L": None}


def piece(k, name, shape, colour, bone, share=None, surface="metal"):
    m.tint(k, name, shape, np.tile(srgb(colour), (len(shape[0]), 1)), bone, share=share, surface=surface)


def add_sleeves(k, at):
    for b, st, seed in (("R", [((600, 338, 34), 34, 44, 50, 0), ((632, 392, 62), 40, 104, 54, 0), ((606, 424, 104), 38, 176, 50, 6), ((556, 432, 134), 34, 232, 46, 12), ((524, 430, 146), 32, 272, 42, 18)], 1),
                        ("L", [((404, 330, 6), 34, 46, 44, 0), ((362, 356, 34), 38, 118, 48, 0), ((316, 350, 62), 38, 204, 48, 4), ((280, 340, 80), 34, 262, 44, 10), ((262, 336, 88), 32, 300, 40, 14)], 4)):
        C = u_.sleeve(at, [(at(*p), *r) for p, *r in st], dyed(VIOLET, VIOLETLT, VIOLETDK, 0.35, seed), folds=6, amp=10, seed=seed, nu=52, nv=28).lay(k, f"sleeve{b}", f"arm{b}", share=HOLD[b], thick=6, lining=INSIDE, step=(2, 5)); v = np.linspace(0, 1, 45)
        C.seam(k, f"cuff{b}", [(x, 1.0) for x in v], 4.2, SILVER, f"arm{b}", share=HOLD[b], n=90, lift=0, seg=5); C.seam(k, f"cuffin{b}", [(x, 0.76) for x in v], 2.4, SILVER, f"arm{b}", share=HOLD[b], n=80, lift=1, seg=5)
        for i, x in enumerate((0.13, 0.22, 0.3, 0.37, 0.43, 0.57, 0.63, 0.7, 0.78, 0.87)):
            curl(k, C, f"cuffcurl{b}{i}", x, 0.88, 13 + 5 * (0.25 < x < 0.75), 1.5, 1 if i % 2 else -1, 0.5 if i % 2 else 2.6, 1.6, 2.4, f"arm{b}", HOLD[b])


# ---- hands, shears, thread --------------------------------------------------------------------------------------------------------
def add_hands(k, at):
    U = at.U; tone = lambda P: mix(np.tile(srgb(FUR), (len(P), 1)), FURDK, smoothstep(-0.2, 1, np.sin(P[:, 2] * 260 + P[:, 0] * 120)) * 0.25)
    W = at(532, 424, 146); H, N = u_.hand(W, at(482, 432, 158) - W, UP * 0.7 + TOWARD * 0.6, 92 * U, [(58, 70, 40), (62, 74, 44), (66, 76, 46), (70, 78, 46)], thumb=(0.35, 0.95), splay=0.06, nail=0.009, fat=1.35)
    u_.skin_piece(k, "handR", [tube(at.line([(610, 424, 100), (572, 426, 126), (532, 424, 146)]), np.array([24, 22, 18]) * U, seg=14, per=5)] + H, tone, "armR", 0.006, share=HOLD["R"])
    W = at(262, 332, 88); G, M = u_.hand(W, at(206, 310, 108) - W, UP * 0.35 - TOWARD * 0.9, 104 * U, [(6, 20, 16), (18, 32, 20), (28, 40, 24), (36, 44, 26)], thumb=(0.3, 0.8), splay=0.1, nail=0.011, fat=1.15)
    u_.skin_piece(k, "handL", [tube(at.line([(330, 346, 56), (296, 338, 74), (262, 332, 88)]), np.array([23, 20, 16]) * U, seg=14, per=5)] + G, tone, "armL", 0.006)
    for b, S in (("R", N), ("L", M)):
        for i, s in enumerate(S):
            piece(k, f"claw{b}{i}", s, NOSE, f"arm{b}", HOLD[b], "shell")
    # the shears: two blades crossed on a pin, two bows about her fingers
    n = unit(*(TOWARD + UP * 0.1)); X = RIGHT; Z = np.cross(X, n) * -1; Z = Z if Z @ UP > 0 else -Z; o = at(424, 402, 176); w = lambda x, y, t=0: o + (X * x + Z * y + n * t) * U
    for i, (tip, mid, bow, t) in enumerate((((-74, 52), (-34, 30), (52, -22), 5), ((-58, 16), (-28, 12), (28, -50), -5))):
        s, q, e = m.tress([w(12, -6, t), w(mid[0] * 0.4, mid[1] * 0.4, t), w(*mid, t), w(*tip, t)], np.array([8, 12, 10.5, 1]) * U, n, 0.3, seg=8, per=5); m.tint(k, f"blade{i}", s, mix(np.tile(srgb("#A9ABC4"), (len(q), 1)), "#EDEFFA", smoothstep(-0.3, 0.7, e)), "armR", share=HOLD["R"], surface="metal")
        c = np.array(bow, float); d = c / np.linalg.norm(c); a = np.linspace(0, 2 * math.pi, 15)[:-1]; R = np.array([[d[0], -d[1]], [d[1], d[0]]]) @ np.stack([np.cos(a) * 24, np.sin(a) * 17]); piece(k, f"bow{i}", outward(tube([w(c[0] + x, c[1] + y, t) for x, y in R.T] + [w(c[0] + R[0, 0], c[1] + R[1, 0], t)], [4.6 * U] * 15, seg=7, per=3)), SILVER, "armR", HOLD["R"])
        g = c - d * 24; piece(k, f"shank{i}", outward(tube([w(10, -5, t), w(g[0], g[1], t)], np.array([6, 5]) * U, seg=7, per=3)), SILVER, "armR", HOLD["R"])
    piece(k, "pin", outward(ell(w(2, 0, 4), np.full(3, 8 * U), sub=2)), "#8D8FB0", "armR", HOLD["R"])


def add_thread(k, at):
    u_.thread(k, "thread", at.line([(438, 440, 176), (410, 468, 178), (366, 488, 176), (322, 480, 164), (280, 446, 146), (242, 390, 124), FAR]), 4.8 * at.U, [(0, {"armR": 0.62, "body": 0.38}), (0.12, {"armR": 0.5, "body": 0.5}), (0.5, {"armL": 0.2, "armR": 0.2, "body": 0.6}), (0.88, {"armL": 0.8, "body": 0.2}), (1, {"armL": 1})])
    u_.thread(k, "threadend", at.line([FAR, (200, 344, 104), (206, 386, 106), (216, 424, 106), (212, 462, 106), (198, 494, 106)]), np.array([4.8, 4.8, 4.4, 3.4, 1.2]) * at.U, [(0, {"armL": 1}), (1, {"armL": 1})])


def ursimora(src, out):
    k = Kit(src, coat="fur"); at = AT; H = H0
    add_head(k, H); add_fur(k, H); tree = m.tree_of(k._fuse(0.0068, 3)); add_face(k, H, tree)
    add_hair(k, H, at); add_hood(k, at); add_robes(k, at); add_cape(k, at); add_sleeves(k, at); add_hands(k, at); add_thread(k, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; C = np.tile(srgb(FUR), (len(P), 1)); C = mix(C, FURLT, smoothstep(-0.36, -0.52, q[:, 1]) * 0.75); C = mix(C, FURLT, smoothstep(-0.08, -0.24, q[:, 2]) * 0.6); C = mix(C, FURDK, smoothstep(0.2, 0.34, q[:, 2]) * 0.5)
        for s in (1, -1):
            C = mix(C, FURDK, smoothstep(0.24, 0.1, np.linalg.norm((q - (0.21 * s, -0.33, 0.07)) * (0.9, 0.8, 1.5), axis=1)) * 0.6)
        return C
    u_.build(k, skin, voxel=0.0068, smooth=3, band=0.008, wband=0.03)
    H.eyes(k, EYE, EYEN, np.array(EYEH), old_eye, srgb("#9486AD"), srgb(INK), line=0.17, lift=0.0042, rings=24, segs=72, outline=ALMOND)
    k.export(out)


if __name__ == "__main__":
    ursimora(*args())
