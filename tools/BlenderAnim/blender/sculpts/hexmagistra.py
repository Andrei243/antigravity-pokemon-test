# Hexmagistra (No. 2429 of our own, grown from Mismagius) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hexmagistra.py -- <the export's Hexmagistra.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2429-Hexmagistra.jpg), turned over left to right so that the staff
# stands on the side the game's front camera sees: Mismagius grown into a lady of hexes: a tall witch's hat wrung and
# curled over at its tip, a band of red gems round it; a narrow lilac face with lit eyes and a small smile between the
# wings of a high collar; a necklace of red gems over a ruffled capelet; a wasp waist and a gown in two flounces, plum
# over violet, that pales below into mist and trails off in tongues of it; arms of mist, one held out, the other
# gripping a staff of twisted shadow taller than her shoulder, red crystals burning in its claw.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, sheet, srgb, unit, spline, frames, outward, on_ell, inside, smoothstep, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
share = sibling("carillone").share

HAT, HATLT, HATDK, UNDER, TRIM = "#533567", "#6E4580", "#37214E", "#24133B", "#7E3F78"
PLUM, PLUMLT, PLUMDK = "#653473", "#83499A", "#3F2253"
VIOLET, VIOLETLT, VIOLETDK = "#46286C", "#5B3785", "#2A1744"
MIST0, MIST1, MIST2, MIST3 = "#4E326F", "#6B4C90", "#9672B8", "#B796D2"
FACE, FACEDK, INK, EYEW = "#8E80B8", "#675892", "#1E1030", "#F6EAFF"
GEM, GEMDK, GEMLT, SETTING = "#E0133F", "#8E0E30", "#FF8C98", "#5E2350"
SHADOW, SHADOWLT = "#251938", "#43305F"

H, HR = np.array([0, -0.028, 0.972]), np.array([0.101, 0.096, 0.1])
FRONT = np.array([0.52, -0.85, 0.17])


def grid(b, name, G, outer, inner, bone, thick=0.012, axis=(0, 0), **kw):
    """A thick cloth over a grid of places, its outside coloured by outer (a colour a place), its lining by inner."""
    nu, nv = G.shape[:2]; V, F = sheet(lambda u, v: G, nu, nv, thick); m = nu * nv
    d = lambda P: np.linalg.norm(P[:, :2] - np.array(axis), axis=1).mean()
    A = outer.reshape(-1, 3); B = np.tile(srgb(inner), (m, 1)) if isinstance(inner, str) else inner.reshape(-1, 3)
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([A, B] if d(V[:m]) >= d(V[m:]) else [B, A]), fuse=False, surface="cloth", **kw)


def mix(a, c, t):
    t = np.asarray(t, float)[..., None]
    return srgb(a) * (1 - t) + srgb(c) * t


def smoke(b, name, pts, radii, stops, bone, f=0.75, n=22, seg=9, face=FRONT):
    """A tongue of mist: a wavy tapering strand whose colour pales along it."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); V, F = tube(L, np.interp(t, np.linspace(0, 1, len(radii)), radii), seg=seg, per=1)
    j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); c = unit(*face)
    V = V - np.outer(((V - L[j]) @ c) * (1 - f), c)
    b.add(name, outward((V, F)), None, bone, tint=ramp(t[j], stops), fuse=False, surface="skin")


def add_body(b):
    b.add("head", ell(H, HR), FACE, "head")
    b.add("chin", ell(H + (0, -0.028, -0.045), (0.06, 0.055, 0.058)), FACE, "head")
    b.add("neck", tube([(0, 0.0, 0.83), (0, -0.004, 0.9)], [0.04, 0.036]), FACEDK, "head")
    b.add("bodice", tube([(0, 0.0, 0.73), (0, 0.0, 0.775), (0, -0.002, 0.83), (0, 0.0, 0.86)], [0.056, 0.05, 0.072, 0.056]), VIOLET, "body")
    # the brim's shade over the brow
    b.paint(lambda P: 0.85 * smoothstep(H[2] + 0.026, H[2] + 0.062, P[:, 2]), FACEDK, on=["head"])


# ---- the hat ------------------------------------------------------------------------------------------------------------
O = np.array([0, 0.004, 1.04])


def worn(V):
    """Set on the head with its front lifted and its +X side a little up, so that the face looks out from under it."""
    V = np.asarray(V, float); a, c = math.radians(-5), math.radians(-7); x, y, z = V[..., 0], V[..., 1], V[..., 2]
    y, z = y * math.cos(c) - z * math.sin(c), y * math.sin(c) + z * math.cos(c)
    x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    return np.stack([x, y, z], -1) + O


CONE = [(0.0, 0.0, -0.02), (0.0, 0.0, 0.05), (-0.008, 0.008, 0.125), (-0.034, 0.018, 0.205), (-0.076, 0.028, 0.275), (-0.132, 0.034, 0.312), (-0.184, 0.034, 0.288), (-0.198, 0.032, 0.235), (-0.172, 0.03, 0.21), (-0.153, 0.03, 0.232)]
CONER = [0.106, 0.1, 0.079, 0.06, 0.047, 0.039, 0.0325, 0.0255, 0.019, 0.011]


def cone_at(a, h, lift):
    """A place on the cone's lower part: a degrees from the front toward +X, h up it."""
    a, h = np.radians(np.asarray(a, float)), np.asarray(h, float); Z = [p[2] for p in CONE[:4]]
    r = np.interp(h, Z, CONER[:4]) + lift
    return worn(np.stack([np.interp(h, Z, [p[0] for p in CONE[:4]]) + r * np.sin(a), np.interp(h, Z, [p[1] for p in CONE[:4]]) - r * np.cos(a), h], -1))


def brim_at(u, v, lift=0.0):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); t = 2 * np.pi * u + np.pi / 2
    r = 0.08 + (0.148 + 0.007 * np.sin(5 * t + 1) + 0.005 * np.sin(11 * t)) * v
    x, y = 1.04 * r * np.cos(t), r * np.sin(t)
    z = -0.026 * v ** 1.6 + 0.014 * np.sin(2 * t + 2.2) * v ** 2 + 0.007 * np.sin(5 * t) * v ** 2 + lift
    return np.stack([x, y, z], -1)


def gem(b, name, p, n, up, w, h, bone, rim=1.32):
    """An oval red stone in a dark setting, burning, with a light on it."""
    n = unit(*n); up = np.array(up, float); up = unit(*(up - n * (up @ n))); s = np.cross(up, n); M = np.stack([s, n, up], 1)
    P = lambda shp, c: (shp[0] @ M.T + c, shp[1]); p = np.array(p, float)
    b.add(name + "set", outward(P(ell((0, 0, 0), (w * rim, 0.0085, h * rim), sub=2), p)), SETTING, bone, fuse=False, surface="metal")
    V, F = ell((0, 0, 0), (w, 0.0135, h), sub=3); C = ramp((V[:, 2] / h + 0.35 * V[:, 0] / w + 1.35) / 2.7, [(0, GEMDK), (0.3, GEM), (0.75, GEM), (1, "#FF4A62")])
    b.add(name, outward(P((V, F), p + n * 0.0035)), None, bone, tint=C, fuse=False, glow=(0.6, 0.02, 0.06), surface="shell")
    b.add(name + "lit", outward(P(ell((-w * 0.32, 0.0125, h * 0.4), (w * 0.24, 0.004, h * 0.2), sub=1), p + n * 0.0035)), GEMLT, bone, fuse=False, glow=GEMLT, surface="shell")


def add_hat(b):
    # the wrung cone: folds that wind up it
    n = 74; L = spline(CONE, n=n); t = np.linspace(0, 1, n); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); K = np.linspace(0, 1, len(CONE))
    P0 = spline(CONE, per=12); q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]); R = np.interp(s / s[-1], q / q[-1], np.interp(np.linspace(0, 1, len(P0)), K, CONER))
    T, A, B = frames(L); seg = 30; an = np.linspace(0, 2 * math.pi, seg, endpoint=False); V, C = [], []
    for i in range(n):
        w = np.clip((s[i] - 0.07) / 0.08, 0, 1); f = np.sin(3 * an + s[i] * 34); f2 = np.sin(2 * an - s[i] * 21 + 1)
        r = R[i] * (1 + w * (0.075 * np.sign(f) * np.abs(f) ** 0.6 + 0.03 * f2))
        V += [L[i] + rr * (math.cos(a) * A[i] + math.sin(a) * B[i]) for rr, a in zip(r, an)]; C.append(mix(HAT, HATLT, np.clip(f * w, 0, 1) * 0.8) * (1 - 0.42 * np.clip(-f * w, 0, 1))[:, None])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    skin = BVHTree.FromPolygons(worn(np.array(V)).tolist(), F)
    def onto(a, h, lift):                                 # a place on the cone as it is wrung
        out_ = []
        for x, y in zip(np.ravel(a), np.ravel(h)):
            q = cone_at(x, y, 0.06); d = unit(*(cone_at(x, y, -0.02) - q)); g = skin.ray_cast(Vector(q), Vector(d))[0]
            out_.append((np.array(g) if g is not None else cone_at(x, y, 0.0)) - d * lift)
        return np.array(out_)
    b.add("cone", outward((worn(np.array(V)), F)), None, "head", tint=np.vstack(C), fuse=False, surface="cloth")
    u, v = np.meshgrid(np.linspace(0, 1, 81), np.linspace(0, 1, 10), indexing="ij"); G = worn(brim_at(u, v)); nu, nv = u.shape
    W, F = sheet(lambda a, c: G, nu, nv, 0.017); m = nu * nv; top = mix(HATDK, "#5A2E60", v); low = np.tile(srgb(UNDER), (m, 1)); upper = W[:m, 2].mean() > W[m:, 2].mean()
    b.add("brim", outward((W, F)), None, "head", tint=np.vstack([top.reshape(-1, 3), low] if upper else [low, top.reshape(-1, 3)]), fuse=False, surface="cloth")
    b.add("brimedge", outward(tube(worn(brim_at(np.linspace(0, 1, 81), 1.0)), [0.0105] * 81, seg=7, per=1)), TRIM, "head", fuse=False, surface="cloth")
    b.add("hatband", outward(sheet(lambda a, c: cone_at(360 * a + 180, 0.004 + 0.062 * c, 0.004), 49, 3, 0.009)), "#4A1F47", "head", fuse=False, surface="cloth")
    for i, a in enumerate((0, 36, -36, 70, -70, 106, -106, 143, -143, 180)):
        w, h = (0.021, 0.031) if i == 0 else (0.015, 0.0215); p = cone_at(a, 0.037, 0.0095)
        gem(b, f"hatgem{i}", p, worn(np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.12])) - O, (0, 0, 1), w, h, "head")
    # embroidery: curling stems up the cone and over the brim's front
    def stem(name, Q, w):
        b.add(name, outward(tube(Q, np.interp(np.linspace(0, 1, len(Q)), [0, 0.25, 0.8, 1], [0.7 * w, w, 0.8 * w, 0.35 * w]), seg=6, per=1)), "#8A4A8E", "head", fuse=False, surface="cloth")
    for i, (a, sg) in enumerate(((18, 1), (54, 1), (-18, -1), (-54, -1), (125, 1), (-125, -1))):
        S = spline([(a, 0.066, 0), (a + 5 * sg, 0.09, 0), (a + 20 * sg, 0.108, 0), (a + 27 * sg, 0.128, 0), (a + 17 * sg, 0.137, 0), (a + 13 * sg, 0.125, 0)], n=16)
        stem(f"stem{i}", onto(S[:, 0], S[:, 1], 0.001), 0.0048)
    for i, (c, sg) in enumerate(((0.5, 1), (0.585, 1), (0.415, -1), (0.68, 1), (0.32, -1))):
        S = spline([(c, 0.34, 0), (c + 0.02 * sg, 0.55, 0), (c + 0.05 * sg, 0.72, 0), (c + 0.035 * sg, 0.86, 0), (c + 0.012 * sg, 0.8, 0), (c + 0.02 * sg, 0.7, 0)], n=18)
        stem(f"scrollwork{i}", worn(brim_at(S[:, 0], S[:, 1], 0.011)), 0.0048)


# ---- the collar, the capelet and the necklace -------------------------------------------------------------------------------
def add_collar(b):
    u, v = np.meshgrid(np.linspace(0, 1, 49), np.linspace(0, 1, 8), indexing="ij"); a = np.radians(20 + 320 * u); e = np.abs(2 * u - 1)
    k = np.interp(e, [0, 0.55, 0.78, 0.9, 1], [0.86, 1.0, 1.0, 0.72, 0.3])                    # low at the throat, high at the cheeks
    r = 0.05 + (0.088 + 0.022 * np.sin(np.pi * e)) * (v * k) ** 1.1 + 0.005 * np.sin(8 * a) * v
    G = np.stack([r * np.sin(a), 0.004 - r * np.cos(a) * 0.95, 0.848 + 0.142 * v * k + 0.006 * np.sin(13 * a) * v ** 3], -1)
    C = mix(VIOLET, PLUM, v); C[v > 0.87] = srgb("#8E4A93")
    grid(b, "collar", G, C, "#1C0E2E", "head", 0.012)
    u, v = np.meshgrid(np.linspace(0, 1, 109), np.linspace(0, 1, 7), indexing="ij"); a = 2 * np.pi * u + np.pi; f = np.cos(12 * a + 0.4)
    r = 0.056 + (0.106 + 0.016 * f) * v ** 0.8
    G = np.stack([1.1 * r * np.sin(a), -0.92 * r * np.cos(a), 0.876 - 0.054 * v ** 1.5 + 0.014 * f * v ** 1.5 - 0.012 * np.clip(np.cos(a), 0, 1) * v], -1)
    grid(b, "capelet", G, mix(PLUMDK, PLUMLT, np.clip(0.4 + 0.5 * f * v, 0, 1)), VIOLETDK, "body", 0.012)
    neck = lambda a: (1.1 * np.interp(abs(a), [0, 60, 180], [0.114, 0.12, 0.118]) * math.sin(math.radians(a)), -0.92 * np.interp(abs(a), [0, 60, 180], [0.114, 0.12, 0.118]) * math.cos(math.radians(a)), 0.876 - 0.012 * math.exp(-(a / 45) ** 2))
    for i, a in enumerate((0, 33, -33, 62, -62, 93, -93, 128, -128, 165, -165)):
        o = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.75]); w, h = (0.0225, 0.031) if i == 0 else (0.0155, 0.0195)
        gem(b, f"neckgem{i}", neck(a), o, (0, 0, 1), w, h, "body")
    for i, (x, z, w) in enumerate(((0.0, 0.79, 0.0125), (0.026, 0.808, 0.0085), (-0.026, 0.808, 0.0085))):
        gem(b, f"dropgem{i}", (x, -0.1 + 1.5 * x * x + (0.79 - z) * 0.6, z), (x * 4, -1, 0.1), (0, 0, 1), w, w * 1.45, "body")


# ---- the gown ---------------------------------------------------------------------------------------------------------------
def add_gown(b):
    def flounce(name, prof, n, deep, hem, tones, lining, ph=0.0, nu=161, nv=13, cx=0.0, cy=0.0, side=0.0, thick=0.013, part=0.0, fade=None, bend=1.0):
        """A tier of the gown: prof its (radius, height) from its waist to its hem, n folds, each deep of the radius at the
        hem and hung down by hem; part lifts it open at the front."""
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); a = 2 * np.pi * u + np.pi
        a2 = a + 0.16 * np.sin(2 * a + 1); f = np.cos(n * a2 + ph + 0.5 * v); fold = np.sign(f) * np.abs(f) ** 0.75
        q = spline([(r, z, 0) for r, z in prof], n=40); r = np.interp(v, np.linspace(0, 1, 40), q[:, 0]); z = np.interp(v, np.linspace(0, 1, 40), q[:, 1])
        r = r * (1 + deep * fold * v ** 1.2); open_ = part * np.exp(-(((a + np.pi) % (2 * np.pi) - np.pi) / 0.42) ** 2)
        z = z - hem * fold * v ** 2 + (prof[0][1] - z) * open_ * v ** 0.7 + 0.35 * hem * np.sin(3 * a + ph) * v ** 2
        G = np.stack([r * np.sin(a) * (1 + side * np.clip(-np.sin(a), 0, 1) * v) + cx * v ** bend, -r * np.cos(a) + cy * v, z], -1)
        C = mix(tones[0], tones[1], np.clip(fold, 0, 1) * (0.35 + 0.65 * v)) * (1 - 0.5 * np.clip(-fold, 0, 1) * v ** 0.5)[..., None]; C[v > 0.955] = srgb(tones[2])
        if fade:                                          # paling into mist as it falls
            C = ramp(v.ravel(), fade).reshape(nu, nv, 3) * (1 + 0.16 * np.clip(fold, 0, 1) - 0.34 * np.clip(-fold, 0, 1))[..., None]
        grid(b, name, G, C, lining, "body", thick)
    flounce("under", [(0.05, 0.7), (0.16, 0.6), (0.215, 0.49), (0.2, 0.385), (0.145, 0.29), (0.085, 0.215)], 11, 0.17, 0.016, (MIST0, MIST1, MIST2), MIST0, 0.3, cx=-0.075, cy=0.03, nv=18, bend=1.8, fade=[(0, MIST0), (0.42, MIST0), (0.68, MIST1), (0.88, MIST2), (1, MIST3)])
    flounce("violet", [(0.05, 0.715), (0.15, 0.675), (0.235, 0.575), (0.28, 0.455)], 10, 0.13, 0.026, (VIOLET, VIOLETLT, "#6F479C"), VIOLETDK, 1.2, cx=-0.022, cy=0.02, side=0.22, part=0.32)
    flounce("plum", [(0.044, 0.76), (0.1, 0.748), (0.176, 0.68), (0.216, 0.59)], 8, 0.15, 0.024, (PLUM, PLUMLT, "#9A5CAE"), PLUMDK, 0.0, cx=-0.01, cy=0.01, side=0.12, part=0.42)
    # the tail she trails off in, and the tongues of mist round it
    M = [(0, MIST1), (0.45, MIST2), (1, MIST3)]
    smoke(b, "trail", [(-0.05, 0.028, 0.31), (-0.075, 0.03, 0.235), (-0.105, 0.028, 0.188), (-0.165, 0.018, 0.163), (-0.225, 0.0, 0.176), (-0.26, -0.012, 0.21)], [0.09, 0.075, 0.05, 0.031, 0.018, 0.002], M, "body", 0.9, seg=14)
    S = [(0, "#5A3D80"), (0.45, MIST2), (1, MIST3)]
    # those on her trailing side stream out and lift; the others hang and waver
    for i, (a, z, L, drop, w, up) in enumerate(((-72, 0.47, 0.22, 0.05, 0.042, 0.13), (-104, 0.44, 0.2, 0.06, 0.038, 0.11), (-50, 0.4, 0.19, 0.08, 0.034, 0.08), (-130, 0.4, 0.17, 0.09, 0.032, 0.08), (-84, 0.33, 0.2, 0.05, 0.032, 0.08))):
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([math.cos(q), math.sin(q), 0]) * (1 if i % 2 else -1)
        r0 = np.interp(z, [0.225, 0.29, 0.39, 0.5], [0.07, 0.14, 0.2, 0.22]) - 0.03; c = np.array([-0.025, 0.02, z])
        P = [c + o * (r0 - 0.02) + (0, 0, 0.02), c + o * (r0 + L * 0.28) - (0, 0, drop * 0.55) + s * 0.012, c + o * (r0 + L * 0.62) - (0, 0, drop) - s * 0.014, c + o * (r0 + L * 0.95) - (0, 0, drop * 0.72) + s * 0.004, c + o * (r0 + L * 0.98) + (0, 0, up - drop * 0.72) + s * 0.016]
        smoke(b, f"tongue{i}", P, [w * 1.1, w, w * 0.72, w * 0.42, 0.002], S, "body", 0.7)
    for i, (a, z, L, w, k) in enumerate(((-26, 0.4, 0.19, 0.03, 1), (-6, 0.35, 0.15, 0.026, -1), (14, 0.4, 0.2, 0.031, 1), (34, 0.36, 0.17, 0.027, 1), (54, 0.41, 0.19, 0.031, -1), (76, 0.38, 0.17, 0.028, 1), (100, 0.41, 0.19, 0.03, -1), (124, 0.37, 0.17, 0.028, 1), (148, 0.4, 0.2, 0.031, -1), (172, 0.36, 0.16, 0.027, 1), (-162, 0.4, 0.19, 0.03, -1))):
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([math.cos(q), math.sin(q), 0]) * k; X = np.array([-1.0, 0, 0])
        r = lambda h: np.interp(h, [0.215, 0.29, 0.385, 0.49], [0.085, 0.145, 0.2, 0.215]); c = lambda h: np.array([-0.075 * ((0.7 - h) / 0.485) ** 1.8, 0.03 * (0.7 - h) / 0.485, h])
        P = [c(z) + o * (r(z) - 0.012), c(z - L * 0.35) + o * (r(z - L * 0.35) + 0.018) + s * 0.012, c(z - L * 0.7) + o * (r(z - L * 0.7) + 0.03) - s * 0.012, c(z - L) + o * (r(z - L * 0.85) + 0.045) + s * 0.012 + X * 0.012, c(z - L * 0.93) + o * (r(z - L * 0.85) + 0.075) + s * 0.034 + X * 0.012]
        smoke(b, f"hang{i}", P, [w, w, w * 0.74, w * 0.45, 0.002], S, "body", 0.7)


# ---- the arms of mist and the staff --------------------------------------------------------------------------------------------
def staff_at(t):
    return np.array([np.interp(t, [0, 0.35, 0.6, 0.8, 1], [0.345, 0.372, 0.39, 0.4, 0.4]), np.interp(t, [0, 1], [-0.125, -0.085]), 0.27 + 0.86 * t])


def add_arms(b):
    A = [(0, VIOLET), (0.25, MIST1), (0.6, MIST2), (1, MIST3)]
    G = staff_at(0.605)                                                  # where the hand closes on it
    smoke(b, "armR", [(0.066, 0.0, 0.848), (0.15, -0.004, 0.806), (0.235, -0.04, 0.775), (0.31, -0.07, 0.782), G + (-0.03, 0.006, 0.0)], [0.036, 0.036, 0.034, 0.026, 0.021], A, "armR", 0.95, n=26, seg=12)
    smoke(b, "armL", [(-0.066, 0.0, 0.848), (-0.14, -0.02, 0.8), (-0.215, -0.06, 0.776), (-0.285, -0.09, 0.8), (-0.33, -0.105, 0.815)], [0.036, 0.036, 0.034, 0.024, 0.019], A, "body", 0.95, n=26, seg=12)
    # wisps that part from the forearms
    for i, (P, w, bone) in enumerate((([(0.17, 0.0, 0.79), (0.24, 0.01, 0.735), (0.31, 0.02, 0.742), (0.35, 0.03, 0.775)], 0.018, "armR"), ([(0.13, 0.0, 0.8), (0.18, 0.02, 0.74), (0.235, 0.03, 0.715), (0.27, 0.035, 0.735)], 0.015, "armR"),
                                      ([(-0.17, -0.03, 0.79), (-0.23, -0.03, 0.735), (-0.3, -0.04, 0.735), (-0.34, -0.045, 0.765)], 0.018, "body"), ([(-0.2, -0.05, 0.8), (-0.25, -0.06, 0.86), (-0.31, -0.07, 0.878), (-0.35, -0.075, 0.91)], 0.015, "body"))):
        smoke(b, f"armwisp{i}", P, [w * 0.9, w, w * 0.62, 0.002], [(0, MIST2), (1, MIST3)], bone, 0.8, n=14, seg=8)
    H3 = [(0, MIST2), (1, "#CDB4E2")]
    # the open hand, its fingers spread
    p = np.array([-0.342, -0.108, 0.818]); b.add("palmL", outward(ell(p, (0.027, 0.017, 0.024), sub=3)), MIST3, "body", fuse=False, surface="skin")
    for i, (d, L) in enumerate((((-0.75, -0.15, 0.62), 0.055), ((-1, -0.2, 0.22), 0.078), ((-0.98, -0.2, -0.2), 0.078), ((-0.75, -0.2, -0.62), 0.066), ((0.0, -0.3, 0.95), 0.05))):
        d = unit(*d); smoke(b, f"fingerL{i}", [p + d * 0.012, p + d * L * 0.55 + (0, 0, 0.007), p + d * L + (0, 0, -0.008), p + d * L * 1.25 + (0, 0, -0.024)], [0.012, 0.0105, 0.0075, 0.002], H3, "body", 1.0, n=10, seg=7)
    # the gripping hand: fingers wound round the staff
    b.add("palmR", outward(ell(G + (-0.024, 0.008, 0.0), (0.021, 0.024, 0.032), sub=3)), MIST3, "armR", fuse=False, surface="skin")
    for i in range(4):
        c = staff_at(0.605 + 0.0195 * (i - 1.4)); P = [c + 0.032 * np.array([math.cos(q), math.sin(q), 0]) for q in np.radians([165, 215, 265, 315, 360])]
        smoke(b, f"fingerR{i}", P + [P[-1] + (0.03, 0.022, 0.012 if i < 2 else -0.012)], [0.0095, 0.0105, 0.0105, 0.0095, 0.008, 0.002], H3, "armR", 1.0, n=14, seg=7)


def add_staff(b):
    """Shadow twisted out of three strands, frayed into thorns, that opens at its head into claws round the crystals."""
    st = dict(fuse=False, surface="skin")
    for j in range(3):
        t = np.linspace(0, 1, 60); th = 2 * math.pi * (3.1 * t + j / 3); w = np.interp(t, [0, 0.3, 0.7, 0.9, 1], [0.002, 0.0085, 0.0115, 0.02, 0.026]); r = np.interp(t, [0, 0.1, 0.5, 0.85, 1], [0.004, 0.012, 0.0145, 0.018, 0.021])
        P = np.array([staff_at(q) for q in t]) + np.stack([w * np.cos(th), w * np.sin(th), 0 * t], -1)
        b.add(f"strand{j}", outward(tube(P, r, seg=8, per=1)), (SHADOW, SHADOWLT, "#1A1028")[j], "armR", **st)
    for i, (t, sg, L) in enumerate(((0.2, 1, 0.05), (0.33, -1, 0.05), (0.46, 1, 0.055), (0.75, -1, 0.06), (0.84, 1, 0.07))):
        c = staff_at(t); d = CAMR * sg
        b.add(f"thorn{i}", outward(tube([c, c + d * 0.024 + (0, 0, 0.012), c + d * 0.036 + (0, 0, 0.04), c + d * 0.024 + (0, 0, 0.012 + L)], [0.011, 0.0095, 0.006, 0.001], seg=7, per=4)), SHADOW, "armR", **st)
    c = staff_at(1.0)
    for i, a in enumerate((-10, 118, 215)):                          # the claws, curling in over the stones
        q = math.radians(a); o = np.array([math.cos(q), math.sin(q), 0]); s = np.array([-o[1], o[0], 0]); k = 0.86 + 0.2 * (i % 2)
        P = [c + o * 0.012 - (0, 0, 0.05), c + o * 0.045 + s * 0.012 + (0, 0, 0.0), c + o * 0.062 + s * 0.012 + (0, 0, 0.05 * k), c + o * 0.054 - s * 0.004 + (0, 0, 0.096 * k), c + o * 0.028 - s * 0.012 + (0, 0, 0.115 * k), c + o * 0.02 + (0, 0, 0.098 * k)]
        b.add(f"claw{i}", outward(tube(P, [0.02, 0.018, 0.014, 0.0105, 0.007, 0.002], seg=8, per=4)), (SHADOW, SHADOWLT)[i % 2], "armR", **st)
    for i, (dx, dy, tilt, L, w) in enumerate(((0.0, 0.0, (0.02, 0, 1), 0.2, 0.037), (0.028, -0.016, (0.5, -0.25, 1), 0.13, 0.026), (-0.03, -0.012, (-0.5, -0.2, 1), 0.135, 0.0265), (0.0, 0.026, (0.05, 0.5, 1), 0.115, 0.024))):
        d = unit(*tilt); e1 = unit(*np.cross(d, (0.3, 1, 0))); e2 = np.cross(d, e1); p = c + (dx, dy, -0.012); R = lambda z, f: [p + d * z + w * f * (math.cos(q) * e1 + math.sin(q) * e2) for q in np.linspace(0.3, 0.3 + 2 * math.pi, 6, endpoint=False)]
        V, F = hull([p] + R(L * 0.12, 0.8) + R(L * 0.66, 1.0) + [p + d * L]); C = np.zeros((len(V), 3))
        for q in F:                                                       # each face its own tone
            nr = unit(*np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])); C[q] = srgb(("#FF5A70", "#EE2A4C", "#C4173C", "#8E0E30")[int(np.clip((0.9 - (nr @ unit(-0.1, -0.7, 0.7))) * 2.1, 0, 3))])
        b.add(f"crystal{i}", (V, F), None, "armR", tint=C, fuse=False, glow=(0.6, 0.02, 0.06), surface="shell")


CAMR = np.array([0.853, 0.522, 0])


def add_face(b, tree):
    at = caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    L = spline([(-0.034, H[2] - 0.05, 0), (-0.02, H[2] - 0.0595, 0), (0.0, H[2] - 0.0615, 0), (0.02, H[2] - 0.058, 0), (0.036, H[2] - 0.046, 0), (0.043, H[2] - 0.036, 0)], n=20)
    b.add("smile", outward(tube(at(L[:, 0], L[:, 1], np.full(20, 0.001)), np.interp(np.linspace(0, 1, 20), [0, 0.5, 1], [0.0022, 0.0042, 0.0022]), seg=6, per=1)), INK, "head", fuse=False)
    b.add("lip", cutout(at, [(-0.016, H[2] - 0.0635), (0.017, H[2] - 0.0625), (0.009, H[2] - 0.0705), (-0.007, H[2] - 0.071)], 0.002, 0.006, 0.01), "#54427C", "head", fuse=False)


def look(u, v):
    c = np.tile(srgb(EYEW), (len(u), 1)); q = np.hypot((u + 0.1) / 0.3, (v + 0.05) / 0.62); c[q < 1] = srgb("#D0A6F0"); c[np.hypot((u + 0.1) / 0.1, (v + 0.05) / 0.48) < 1] = srgb(INK)
    return c


def hexmagistra(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0068)
    add_face(b, tree); add_hat(b); add_collar(b); add_gown(b); add_arms(b); add_staff(b)
    parts = [dict(q) for q in k.parts if not q["fuse"]]
    ob = b.build(voxel=0.0068, smooth=4, band=0.005, wband=0.03)
    # the clips swing the arm wide: the long staff follows it in part, or it would lie across the hat
    part = lambda P: np.full(len(P), 0.62)
    share(b, ob, parts, tuple({q["name"] for q in parts if q["bone"] == "armR" and q["name"] != "armR"}), {"armR": part, "body": lambda P: 1 - part(P)})
    root = lambda P: 0.62 * smoothstep(0.08, 0.2, P[:, 0])
    share(b, ob, parts, ("armR",), {"armR": root, "body": lambda P: 1 - root(P)})
    E = []
    for s in (1, -1):
        n = unit(0.52 * s, -0.85, 0.02); h = tree.ray_cast(Vector(H + np.array([0.048 * s, -0.07, 0.004]) + n * 0.12), Vector(-n))[0]
        E.append((steady(k, np.array(h), n, reach=0.0024), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.037, 0.0265), gl.ALMOND, look, "#8B7DB5", INK, rimwide=1.3, line=0.24))
    k.export(out)


if __name__ == "__main__":
    hexmagistra(*args())
