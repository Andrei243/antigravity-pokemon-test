# Ghetel, the grump under the eaves (Carpathia No. 10137), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ghetel.py -- <the export's Ghetel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10137-Ghetel.jpg) and its brief (CP-dex-2-mountains.md, "137. Ghetel"): the
# first drop of ice that will sit down one day as the king of the cave (stalaghet.py). A smooth wet dome of a head with two tufts
# of frost for brows and a mouth open on a complaint; under a girdle that dips before the face, a six-sided splinter of ice that
# narrows slowly, breaks, and runs out in a point; stub arms hung from its sides. It hangs in the air and never touches the ground.
#
# It is written one unit tall from its point and made its own size at the end (hang). Six sides of the splinter are flat faces of
# their own with pale worn edges; the dome is one skin whose lowest ring is the splinter's own six corners.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, bpy
from mathutils import Matrix, Vector
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, outward, eye_look, polygon, sibling, args

s_ = sibling("sarel")
m, mix, noise, relief = s_.m, s_.mix, s_.noise, sibling("stalaghet").w.relief

SIZE, AIR = 0.427, 0.051
DOME, DOMELOW, WET, EDGE, LINE = "#C4E6F4", "#9CCDE2", "#F2FBFE", "#DDF2FA", "#5A9DBC"
SIDES = ("#AAD6EA", "#9ACBE1", "#86BDD6", "#92C5DC", "#86BDD6", "#94C8DF")
FROST, FROSTSH = "#EAF5FA", "#A8D0E4"
IRIS, IRISLT, INK, MOUTH, TONGUE = "#2F5567", "#A5D0DF", "#173343", "#3F7089", "#A5D3E4"
CORNER = np.radians([-9.0, 60.0, 118.0, 172.0, 241.0, 297.0, 351.0])                                          # from before it, round by its left: the widest side to where one sees it from
KINK = np.array([0.255, 0.33, 0.265, 0.31, 0.25, 0.3, 0.255])
CAM = math.radians(30)


# ==== the form =======================================================================================================================
def corner(i, z):
    """How far out the splinter's corner i stands at height z."""
    k = KINK[i]; low = 0.108 + 0.012 * math.sin(3 * i); return np.interp(z, [0, 0.19 * k / 0.27, k, 0.71, 0.8], [0.014, low, 0.156 + 0.2 * (k - 0.27), 0.284, 0.284])


def girdle(a): return 0.7 - 0.085 * np.clip(np.cos(a - 0.12), 0, 1) ** 1.3


def flat(i, u, z):
    """The point u of the way along side i at height z."""
    P = [np.stack([np.sin(CORNER[j]) * corner(j, z), -np.cos(CORNER[j]) * corner(j, z) * 0.93], -1) for j in (i, i + 1)]; q = P[0] + (P[1] - P[0]) * u[..., None]; x = 0.012 * (1 - z) ** 2
    return np.column_stack([q[..., 0].ravel() + np.ravel(x), q[..., 1].ravel(), np.ravel(z)])


def bent(i, u, z, g):
    """The same on the dome, where the six corners go over into a round."""
    P = flat(i, u, z); a = np.arctan2(P[:, 0], -P[:, 1]); r = np.hypot(P[:, 0], P[:, 1] / 0.93); z = P[:, 2]; e = 0.267 * np.sqrt(np.clip(1 - (np.clip(z - 0.72, 0, 1) / 0.28) ** 2, 0, 1)); b = smoothstep(0.0, 0.15, z - g); q = r + (e - r) * b
    return np.column_stack([np.sin(a) * q, -np.cos(a) * q * 0.93, z])


def shell(k):
    V, F, C, at = [], [], [], 0; nz = 118; DV, col = [], 0
    for i in range(6):
        nu = 46 if i == 0 else 30; u = np.linspace(0, 1, nu); a = CORNER[i] + (CORNER[i + 1] - CORNER[i]) * u; z = np.linspace(0, 1, nz)[:, None] * girdle(a)[None]; U = np.tile(u, (nz, 1)); P = flat(i, U, z); V.append(P); C.append(side(i, U.ravel(), P)); F += [[at + r * nu + j, at + r * nu + j + 1, at + (r + 1) * nu + j + 1, at + (r + 1) * nu + j] for r in range(nz - 1) for j in range(nu - 1)]; at += nz * nu
        t = np.sin(np.linspace(0, math.pi / 2, 52)); t[-1] = 0.9996; g = girdle(a[:-1]); zz = g[None] + (1 - g)[None] * t[:, None]; DV.append(bent(i, np.tile(u[:-1], (52, 1)), zz, np.tile(g, 52)).reshape(52, nu - 1, 3))
    D = np.concatenate(DV, 1); D = np.concatenate([D[:1] * (0.95, 0.95, 1) - (0, 0, 0.02), D[:1] * (0.984, 0.984, 1) + (0, 0, 0.004), D], 0); n = D.shape[1]; D = D.reshape(-1, 3)                    # a hem of it inside the splinter, so that no seam opens
    G = [[r * n + j, r * n + (j + 1) % n, (r + 1) * n + (j + 1) % n, (r + 1) * n + j] for r in range(53) if r != 1 for j in range(n)] + [[53 * n + j for j in range(n)]]
    return (np.vstack(V), F), np.vstack(C), (D, G)


# ==== its colours ====================================================================================================================
def stroke(p, q, line, w):
    """How much of a drawn line there is at (p, q)."""
    d = np.full(len(p), 9.0); X = np.column_stack([p, q]); n = len(line) - 1
    for i, (a, b) in enumerate(zip(np.array(line[:-1], float), np.array(line[1:], float))):
        t = np.clip(((X - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); h = w * (1 - 0.6 * (i + t) / n); d = np.minimum(d, np.linalg.norm(X - a - t[:, None] * (b - a), axis=1) - h)
    return smoothstep(0.003, -0.002, d)


CRACKS = {0: [[(-0.13, 0.485), (-0.05, 0.46), (0.0, 0.385), (0.075, 0.345), (0.12, 0.29)], [(-0.05, 0.46), (-0.085, 0.53), (-0.075, 0.585)], [(-0.06, 0.3), (-0.045, 0.22), (-0.05, 0.14)]], 1: [[(-0.12, 0.6), (-0.04, 0.55), (-0.02, 0.47)]], 3: [[(-0.1, 0.52), (-0.02, 0.47), (0.02, 0.38), (0.09, 0.35)]], 4: [[(0.1, 0.56), (0.03, 0.5), (0.02, 0.42)]]}
BUBBLES = {0: [(0.045, 0.55, 0.017), (0.085, 0.585, 0.009), (0.025, 0.505, 0.009), (-0.02, 0.335, 0.012), (0.02, 0.17, 0.013)], 1: [(0.02, 0.4, 0.014), (-0.03, 0.44, 0.009), (0.05, 0.62, 0.01), (0.0, 0.25, 0.01)], 5: [(0.02, 0.36, 0.015), (-0.01, 0.42, 0.01), (0.0, 0.24, 0.01)], 2: [(0.0, 0.46, 0.015), (0.04, 0.5, 0.009)], 3: [(0.05, 0.56, 0.016), (-0.04, 0.42, 0.012)], 4: [(-0.04, 0.44, 0.014), (0.0, 0.3, 0.012)]}


def side(i, u, P):
    z = P[:, 2]; a, b = corner(i, z), corner(i + 1, z); L = np.sqrt(np.maximum(a * a + b * b - 2 * a * b * math.cos(CORNER[i + 1] - CORNER[i]), 1e-9)); p = (u - 0.5) * L; kink = KINK[i] + (KINK[i + 1] - KINK[i]) * u; g = girdle(CORNER[i] + (CORNER[i + 1] - CORNER[i]) * u)
    C = np.tile(srgb(SIDES[i]), (len(P), 1)); low = z < kink; C = mix(C, SIDES[(i * 2 + 2) % 6], low * 0.75); C = mix(C, "#D3EDF7", smoothstep(0.16, 0.0, z) * 0.7)
    w = p + 0.55 * (z - 0.45); C = mix(C, "#C8E8F4", (smoothstep(0.028, 0.02, np.abs(w - 0.03)) + 0.8 * smoothstep(0.009, 0.004, np.abs(w + 0.035))) * (~low) * 0.55)       # light seen through it, aslant
    C = mix(C, "#5E9FBD", smoothstep(0.075, 0.0, z - kink) * (~low) * 0.4)
    for l in CRACKS.get(i, ()): C = mix(C, "#EFFAFE", stroke(p - 0.006, z - 0.004, l, 0.006) * 0.9); C = mix(C, LINE, stroke(p, z, l, 0.0045))
    for x, y, r in BUBBLES.get(i, ()):
        d = np.hypot(p - x, z - y); C = mix(C, LINE, smoothstep(r + 0.003, r - 0.001, d) * 0.85); C = mix(C, "#D5EEF8", smoothstep(r * 0.72, r * 0.5, d)); C = mix(C, "#FFFFFF", smoothstep(r * 0.42, r * 0.25, np.hypot(p - x + r * 0.35, z - y - r * 0.35)))
    e = np.minimum(np.minimum(u, 1 - u) * L, np.minimum(np.abs(z - kink) * 0.75, g - z)); C = mix(C, LINE, smoothstep(0.0215, 0.0185, e) * smoothstep(0.0135, 0.0165, e) * smoothstep(0.03, 0.06, L) * 0.45); return mix(C, EDGE, smoothstep(0.0155, 0.0125, e) * 0.92)


def wet(P):
    """The dome: pale, bluer round its foot, the light in patches on the side one sees."""
    a = np.arctan2(P[:, 0], -P[:, 1]); z = P[:, 2]; g = girdle(a); C = np.tile(srgb(DOME), (len(P), 1)); f = np.cos(a)
    C = mix(C, DOMELOW, smoothstep(0.3, -0.6, np.cos(a - 0.1)) * smoothstep(1.0, 0.85, z) * 0.75); C = mix(C, DOMELOW, smoothstep(0.1, 0.02, z - g) * smoothstep(0.85, 0.3, f) * 0.8)
    for c in CORNER[:6]: C = mix(C, LINE, smoothstep(0.02, 0.008, np.abs((a - c + math.pi) % (2 * math.pi) - math.pi) * 0.26 / 0.26) * smoothstep(0.13, 0.02, z - g) * 0.45)
    for turn in (CAM, math.pi - CAM):
        d = np.array((math.sin(turn), -math.cos(turn))); x = P[:, 0] * -d[1] + P[:, 1] * d[0]; on = smoothstep(0.02, 0.06, P[:, :2] @ d)
        for (cx, cz), (rx, rz), t in (((-0.075, 0.935), (0.034, 0.02), 12), ((0.055, 0.945), (0.02, 0.012), -14), ((0.127, 0.885), (0.052, 0.021), -48), ((0.177, 0.815), (0.014, 0.014), 0), ((-0.125, 0.905), (0.011, 0.011), 0)):
            c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); q = np.hypot(((x - cx) * c + (z - cz) * s) / rx, ((z - cz) * c - (x - cx) * s) / rz); C = mix(C, WET, smoothstep(1.1, 0.9, q) * on * 0.95)
    C = mix(C, LINE, smoothstep(0.02, 0.016, z - g) * smoothstep(0.011, 0.0145, z - g) * 0.4); return mix(C, EDGE, smoothstep(0.0125, 0.01, z - g))


# ==== the face and the arms ==========================================================================================================
def on(a, z, up=0.0):
    """A place on the dome, a from before it, and how far off it."""
    f = lambda a, z: np.stack([np.sin(a) * rad(z), -np.cos(a) * rad(z) * 0.93, z * np.ones_like(a)], -1); P = f(a, z); T = f(a + 0.01, z) - f(a - 0.01, z); Z = f(a, z + 0.004) - f(a, z - 0.004); N = np.cross(T, Z); return P + N / np.linalg.norm(N, axis=-1, keepdims=True) * np.asarray(up)[..., None]


def rad(z): return 0.266 * np.sqrt(np.clip(1 - (np.clip(z - 0.72, 0, 1) / 0.28) ** 2, 0.002, 1))


TUFT = [(-1.0, -0.42), (-0.98, 0.1), (-0.75, 0.5), (-0.35, 0.72), (0.06, 1.2), (0.16, 0.7), (0.6, 0.98), (0.58, 0.45), (1.0, 0.5), (0.88, 0.02), (1.14, -0.72), (0.6, -0.5), (0.1, -0.45), (-0.35, -0.72), (-0.72, -0.98)]


def brow(k, s):
    O = []; pts = np.array(TUFT)
    for a, b in zip(pts, np.roll(pts, -1, 0)): O += [a + (b - a) * t for t in np.linspace(0, 1, 5)[:-1]]
    O = np.array(O); n = len(O); R = np.array([1.0, 1.0, 0.95, 0.86, 0.74, 0.6, 0.44, 0.26, 0.1]); h = np.array([-0.018, 0.006, 0.02, 0.03, 0.036, 0.04, 0.042, 0.043, 0.043]); V, u, v = [], [], []
    for r, y in zip(R, h):
        q = O * r; c, d = math.cos(math.radians(14)), math.sin(math.radians(14)); x = q[:, 0] * 0.1; w = q[:, 1] * 0.048; V.append(on((0.112 + x * c - w * d) / 0.255 * s, 0.832 + w * c + x * d * 0.9, np.full(n, y))); u.append(q[:, 0]); v.append(q[:, 1])
    V, u, v = np.vstack(V), np.concatenate(u), np.concatenate(v); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(R) - 1) for j in range(n)] + [[(len(R) - 1) * n + j for j in range(n)], list(range(n))[::-1]]
    C = mix(np.tile(srgb(FROST), (len(V), 1)), FROSTSH, smoothstep(-0.12, -0.5, v + 0.15 * u) * 0.85)
    for a, b in (((0.16, 0.7), (0.02, 0.2)), ((0.58, 0.45), (0.38, 0.05)), ((0.88, 0.02), (0.6, -0.12))): C = mix(C, FROSTSH, stroke(u * 0.1, v * 0.048, [np.array(a) * (0.1, 0.048), np.array(b) * (0.1, 0.048)], 0.004) * 0.9)
    m.tint(k, f"brow{s}", outward((V, F)), C, "head", surface="shell", share=lambda P: {"head": np.full(len(P), 0.3), "body": np.full(len(P), 0.7)})


def add_arms(k):
    for s, S in ((1, "R"), (-1, "L")):
        y = 0.0 if s > 0 else -0.03; a, e, h = np.array((0.205 * s, y, 0.545)), np.array((0.283 * s, y - 0.012, 0.505)), np.array((0.318 * s, y - 0.03, 0.425))
        V, F = m.melt(k, [ell(a, (0.066, 0.06, 0.064), sub=3), tube([a, e, h], [0.064, 0.073, 0.06], seg=16, per=5), ell(h, (0.06, 0.06, 0.05), sub=3)], 0.008, 2); N = relief(V, F)[1]
        c = np.sin(CAM) * N[:, 0] - np.cos(CAM) * N[:, 1]; C = mix(np.tile(srgb("#9ACBE1"), (len(V), 1)), "#6BA8C6", smoothstep(-0.05, -0.5, N[:, 2])); C = mix(C, EDGE, smoothstep(0.1, 0.03, np.abs(N[:, 2] + 0.12)) * 0.75); C = mix(C, "#B9DFEE", smoothstep(0.25, 0.7, N[:, 2]) * 0.8)
        q = (V - a) @ unit(*(h - a)); C = mix(C, WET, smoothstep(0.97, 0.985, N @ unit(0.45, -0.6, 0.75)) * (np.abs(q - 0.07) < 0.06)); m.tint(k, f"arm{S}", (V, F), C, f"arm{S}", surface="metal")


def cross_eye(u, v):
    """A big eye of clear ice: dark above, the light pooled low in it."""
    r = np.hypot(u, v); C = np.tile(srgb(IRISLT), (len(u), 1)); C = mix(C, IRIS, smoothstep(0.76, 0.7, np.hypot(u + 0.02, (v - 0.32) * 1.0))); C = mix(C, "#1F4155", smoothstep(0.4, 0.34, np.hypot(u + 0.02, v - 0.05))); C = mix(C, "#6FA3B8", smoothstep(0.9, 0.7, r) * smoothstep(-0.05, -0.3, v) * smoothstep(0.35, 0.5, np.abs(u + 0.05)) * 0.6)
    C = mix(C, "#FFFFFF", smoothstep(0.3, 0.23, np.hypot(u - 0.3, v - 0.3))); C = mix(C, "#FFFFFF", smoothstep(0.14, 0.09, np.hypot(u + 0.3, v + 0.42))); return mix(C, INK, smoothstep(0.84, 0.91, r))


def mouth(k, p, n):
    line = polygon([(-1.0, 0.62), (-0.72, 0.95), (-0.35, 0.62), (0.2, 0.6), (0.8, 0.6), (1.0, 0.2), (0.86, -0.35), (0.4, -0.85), (-0.15, -0.95), (-0.6, -0.6), (-0.82, -0.05)])
    def look(u, v):
        C = np.tile(srgb(MOUTH), (len(u), 1)); C = mix(C, TONGUE, smoothstep(0.06, -0.06, v + 0.5 * (u - 0.1) ** 2 - 0.02)); return C
    def lay(state):
        k.decal(p, n, (0.056, 0.042), lambda u, v: np.tile(srgb(INK), (len(u), 1)), eps=0.003, rings=8, segs=48, outline=line); k.decal(p, n, (0.047, 0.034), look, eps=0.0045, rings=12, segs=48, outline=line)
    return lay


def hang(k):
    for o in bpy.data.objects:
        if o.type == "MESH": o.data.transform(Matrix.Translation((0, 0, AIR)) @ Matrix.Scale(SIZE, 4)); o.data.update()


def ghetel(src, out):
    k = Kit(src, coat="metal"); S, C, D = shell(k); nod = lambda P: (lambda g: {"head": g, "body": 1 - g})(0.3 * smoothstep(0.6, 0.78, P[:, 2]))
    m.tint(k, "splinter", outward(S), C, "body", surface="metal", share=nod); D = outward(D); m.tint(k, "dome", D, wet(D[0]), "head", surface="metal", share=nod)
    for s in (1, -1): brow(k, s)
    add_arms(k); m.build(k); W = np.zeros((len(D[0]), len(k.bones))); g = nod(D[0]); W[:, k.bones.index("head")] = g["head"]; W[:, k.bones.index("body")] = g["body"]; k.surfaces["face"] = (*D, W)
    keep = k.name; k.name = "face"; A = 0.4; E = [(s, m.steady(k, on(np.array(A * s), 0.77), unit(0.36 * s, -1, 0.06), reach=0.003), unit(0.36 * s, -1, 0.06)) for s in (1, -1)]; n = unit(-0.04, -1, 0.0); talk = mouth(k, m.steady(k, on(np.array(-0.05), 0.694), n, reach=0.003), n); k.name = keep
    def lay(state):
        talk(state); f = eye_look(state, cross_eye, srgb(DOME), srgb(INK), line=0.17)
        for s, p, w in E: k.decal(p, w, (0.058, 0.057), lambda u, v, s=s: cross_eye(u, v) if state in ("Open", "Fierce") else f(u * s, v), eps=0.004, rings=18, segs=56)
    k.eye_states(lay, surface="face"); hang(k); k.export(out)


if __name__ == "__main__":
    ghetel(*args())
