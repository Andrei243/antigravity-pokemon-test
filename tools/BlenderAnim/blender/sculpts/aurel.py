# Aurel, the gold nugget (Carpathia No. 10108), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aurel.py -- <the export's Aurel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10108-Aurel.jpg, mirrored) and its brief (CP-dex-2b-mountains-more.md,
# "108. Aurel: a gold nugget"): a lump of native gold out of a stream, taller than it is wide and leaning, its crown a crest to
# one side. Its front is one worn plate with a broken lip; behind that it falls away in facets and hollows. Two great wet eyes in
# the shade of worried brows; two short arms folded up under them, the hands at its mouth; two stubs of legs; drops of the stream
# still on it. The pebble it hides behind and the glints are left out: they are its place, not its body.
#
# gold (the colours of worked gold by the way a face looks) and glint_drop are aurifer.py's too. It is drawn 1 tall and made the
# export's size at the end; the hewn pieces are sarel.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, srgb, smoothstep, unit, spread, eye_look, polygon, sibling, args

s_ = sibling("sarel")
m, mix, ramp, noise, ball, Hewn = s_.m, s_.mix, s_.ramp, s_.noise, s_.ball, s_.Hewn
relief = sibling("mumapadura").relief

GOLD, LIT, BRIGHT, LOW, DEEP, SOCKET, INK = "#D2A440", "#EBC857", "#FBEB9A", "#A97830", "#7E5420", "#8E6027", "#2A1A0C"
WATER, WATERLT = "#CFD3C4", "#FFFFFF"
SIZE = 0.379

def lit(N):
    """How far a face looks to the light: from above, and as much from the front as from behind, since it is seen from both."""
    return (0.8 * N[:, 2] + 0.34 * np.abs(N[:, 1]) + 0.2 * N[:, 0]) / 0.9


def gold(P, N, E=None, seed=0.0, rim=0.013, k=1.0, high=0.62, low=0.02):
    """Gold by the way each face looks: a face to the light is bright, one turned from it deep, with the borders a painter gives
    polished metal; its edges worn bright."""
    q = lit(N) + 0.16 * noise(P / k, 0.3, seed) + 0.05 * noise(P / k, 1.1, seed + 3); e = 0.025
    C = np.tile(srgb(GOLD), (len(P), 1)); C = mix(C, LOW, smoothstep(low + 0.12 + e, low + 0.12 - e, q)); C = mix(C, DEEP, smoothstep(low - 0.38 + e, low - 0.38 - e, q) * 0.8)
    C = mix(C, LIT, smoothstep(high - e, high + e, q)); C = mix(C, BRIGHT, smoothstep(high + 0.24 - e, high + 0.24 + e, q))
    if E is not None: C = mix(C, BRIGHT, smoothstep(rim, rim * 0.4, E) * smoothstep(-0.35, 0.1, q) * 0.75)
    return C


# ==== the nugget =====================================================================================================================
MID, RAD = np.array((0.0, 0.01, 0.56)), np.array((0.4, 0.36, 0.44))
LEAN, BOW = -0.33, -0.13
EYES = ((1, 0.15, 0.6), (-1, -0.175, 0.595))


def nugget():
    """The whole lump: one skin whose reach is worked out way by way. Behind the lip of its front plate, flat faces. Gives its
    points and faces, how far each point belongs to the front plate, its flat face, how far off the lip it is (in degrees) and
    how far off the edge between two flat faces."""
    from sculptkit import _ico
    V, F = _ico(7); rs = np.random.RandomState(108); N = spread(36, 0.7) + rs.uniform(-0.22, 0.22, (36, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True); d = rs.uniform(0.87, 0.985, 36)
    N = np.vstack([N, unit(-0.35, 0.1, 1), unit(0.75, -0.1, 0.75), unit(0.95, 0.2, -0.1), unit(0.25, 0.75, 0.65), unit(0.5, 0.2, 0.85)]); d = np.r_[d, 1.02, 0.9, 0.93, 0.8, 0.84]
    q = np.maximum(V @ N.T, 1e-3) / d; r = (q ** 70).sum(1) ** (-1 / 70); face = q.argmax(1); top = np.sort(q, axis=1); edge = (top[:, -1] - top[:, -2]) * r
    a = np.degrees(np.arccos(np.clip(V @ unit(-0.06, -1, -0.02), -1, 1))); th = np.arctan2(V[:, 2], V[:, 0]); lip = 62 + 5 * np.sin(3 * th + 0.6) + 4 * np.sin(7 * th + 2) + 2.5 * np.sin(15 * th) + 7 * smoothstep(0.2, 0.9, V[:, 2])
    f = smoothstep(lip + 1.3, lip - 1.3, a); soft = 0.975 + 0.02 * noise(V * 0.5, 0.22, 2.0) - 0.03 * smoothstep(35, 62, a); r = r * (1 - f) * 0.95 + soft * f
    P = V * r[:, None]
    for c, w, h in (((-0.3, -0.45, 0.85), 0.55, -0.12), ((0.8, 0.25, 0.42), 0.24, 0.05), ((-0.75, 0.45, 0.3), 0.25, 0.06), ((0.2, 0.95, -0.2), 0.3, 0.06), ((0.45, 0.6, 0.75), 0.24, 0.05), ((-0.5, 0.8, -0.35), 0.24, 0.05)):                                            # hollows
        t = np.linalg.norm(V - unit(*c), axis=1) / w; P -= V * (h * np.clip(1 - t * t, 0, 1) ** 2)[:, None]
    P = P * RAD; P[:, :2] *= (1 + 0.1 * smoothstep(-0.05, -0.35, P[:, 2]))[:, None]; g = P[:, 2] * (0.55 + 0.45 * smoothstep(-0.2, 0.3, P[:, 2])); P[:, 0] += LEAN * g; P[:, 1] += BOW * g; P += MID; P = P + socket(P); return P, F, f, face, a - lip, edge


def socket(P):
    d = np.zeros((len(P), 3)); f = P[:, 1] < -0.1
    for s, x, z in EYES: d[:, 1] += 0.034 * np.clip(1 - ((P[:, 0] - x) / 0.13) ** 2 - ((P[:, 2] - z) / 0.12) ** 2, 0, 1) * f
    return d


SHINE = (((-0.05, 0.8), (0.15, 0.052), 12), ((0.17, 0.765), (0.05, 0.03), 0), ((-0.2, 0.735), (0.045, 0.03), -20), ((-0.03, 0.475), (0.062, 0.021), 5), ((0.24, 0.475), (0.07, 0.024), 8), ((0.075, 0.225), (0.07, 0.017), 10))       # bright patches on the front plate


def skin(P, F, f, face, off, edge):
    N = relief(P, F, rounds=1)[1]; rs = np.random.RandomState(7); tone = rs.uniform(-0.42, 0.34, 60)[face] * (1 - f)
    C = gold(P, unitrows(N + np.array((0, 0, 1.0)) * tone[:, None]), seed=1.0, high=0.7, low=0.12); C = mix(C, LOW, (1 - f) * 0.22)
    x, z = P[:, 0] + 0.012 * noise(P, 1.3, 1.0), P[:, 2] + 0.012 * noise(P, 1.3, 5.0); g = f * (P[:, 1] < 0)
    for (a, b), (u, v), t in SHINE:
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); q = np.hypot(((x - a) * c + (z - b) * s) / u, ((z - b) * c - (x - a) * s) / v); C = mix(C, LIT, smoothstep(1.32, 1.22, q) * g); C = mix(C, BRIGHT, smoothstep(1.0, 0.92, q) * g)
    C = mix(C, BRIGHT, smoothstep(2.6, 1.4, np.abs(off + 2.6)) * smoothstep(-0.6, -0.2, noise(P, 0.35, 4.0)) * 0.9)                        # the lip worn bright, its foot dark
    C = mix(C, DEEP, smoothstep(2.4, 1.2, np.abs(off - 1.2)) * 0.8); w = (1 - f) * smoothstep(2.0, 5.0, off)
    C = mix(C, BRIGHT, smoothstep(0.0095, 0.004, edge + 0.004 * noise(P, 0.9, 2.0)) * w * np.clip(0.35 + tone + 0.8 * lit(N), 0, 0.95)); return C


def unitrows(V): return V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)


SAD = [(1.35, -0.62), (0.9, -0.2), (0.75, 0.45), (0.2, 0.95), (-0.55, 1.42), (-0.72, 1.05), (-1.02, 0.6), (-1.1, 0.0), (-1.0, -0.6), (-0.95, -1.12), (-0.6, -1.0), (0.0, -1.1), (0.6, -0.98)]


def wet_eye(u, v):
    """A great dark eye full of water: amber low in it, two lights."""
    r = np.hypot(u, v); C = np.tile(srgb("#1E140C"), (len(u), 1)); C = mix(C, "#6E5426", smoothstep(0.1, -0.62, v) * smoothstep(0.98, 0.8, r)); C = mix(C, "#A98A45", smoothstep(0.34, 0.24, np.hypot(u * 0.75, v + 0.62)))
    C = mix(C, "#120B07", smoothstep(0.44, 0.36, np.hypot(u, v - 0.04))); C = mix(C, "#FFFFFF", smoothstep(0.27, 0.21, np.hypot(u + 0.26, v - 0.42))); C = mix(C, "#FFFFFF", smoothstep(0.13, 0.08, np.hypot(u - 0.36, v + 0.4)))
    return mix(C, "#140C06", smoothstep(0.86, 0.92, r))


def drop(k, name, p, n, L, bone="body", down=(0, 0, -1)):
    """A drop of water running on the skin, its light on it."""
    n = unit(*n); d = np.array(down, float); d = unit(*(d - n * (d @ n))); x = np.cross(d, n)
    def shape(V):
        t = (V[:, 2] + 1) / 2; w = np.where(t > 0.62, np.sqrt(np.clip(1 - ((t - 0.62) / 0.38) ** 2, 0, 1)), (t / 0.62) ** 1.35); a = np.arctan2(V[:, 1], V[:, 0]); r = np.hypot(V[:, 0], V[:, 1]); q = np.maximum(np.sqrt(np.clip(1 - V[:, 2] ** 2, 0, 1)), 1e-6)
        return np.column_stack([np.cos(a) * r / q * w, np.sin(a) * r / q * w, V[:, 2]])
    V, F = ell((0, 0, 0), (L * 0.3, L * 0.2, L * 0.5), deform=shape, sub=3); g = V[:, 2] / L; C = mix(np.tile(srgb(WATER), (len(V), 1)), "#8F8B72", smoothstep(0.02, 0.35, np.abs(V[:, 0]) / L) * 0.9)
    C = mix(C, WATERLT, smoothstep(0.13, 0.07, np.hypot(V[:, 0] / L + 0.06, g - 0.16)) * (V[:, 1] > 0)); V = V[:, :1] * x + V[:, 1:2] * n + V[:, 2:] * d + np.array(p, float) + n * L * 0.05
    from sculptkit import volume
    if volume(V, F) < 0: F = [f[::-1] for f in F]
    m.tint(k, name, (V, F), C, bone, surface="metal")


def add_limbs(k, T):
    for s, S in ((1, "R"), (-1, "L")):
        calm = lambda P, S=S: {"body": np.full(len(P), 0.65), f"arm{S}": np.full(len(P), 0.35)}
        for i, (x, z, sink, r, t, n, sd) in enumerate(((0.21, 0.335, 0.016, (0.12, 0.074, 0.07), (0, 24, -22), 18, 21), (0.105, 0.352, 0.03, (0.105, 0.064, 0.058), (0, -30, 6), 16, 24))):
            x = x * s - (0.022 if s < 0 else 0.0); h = T.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]
            B = Hewn(ball((x, h[1] - sink, z), r, n, sd + s, turn=(t[0], t[1] * s, t[2] * s), depth=(0.88, 1.0)), 0.02); m.tint(k, f"arm{S}{i}", B.shape, gold(B.V, B.N, B.E, 2.0 + i + s, high=0.52, low=0.0, rim=0.009), f"arm{S}", share=calm, surface="metal")
        x, y = 0.165 * s - 0.012, -0.05 - 0.03 * (s < 0)
        B = Hewn(ball((x, y, 0.128), (0.088, 0.104, 0.15), 20, 31 + s, turn=(-6, -6 * s, 0), depth=(0.9, 1.0), flat=(((0, 0, -1), 0.92),)), 0.022); B.V[:, 2] = np.maximum(B.V[:, 2], 0.0); m.tint(k, f"leg{S}", B.shape, gold(B.V, B.N, B.E, 5.0 + s, high=0.62, low=0.05, rim=0.01), f"leg{S}", surface="metal")


def aurel(src, out):
    k = Kit(src, coat="metal"); P, F, *how = nugget(); m.tint(k, "nugget", (P, F), skin(P, F, *how), "body"); T = m.tree_of((P, F))
    for i, (c, w, L) in enumerate((((0, 0, 0.72), (0.1, -1, 0.35), 0.075), ((0, 0, 0.5), (0.85, -0.62, -0.05), 0.085), ((0, 0, 0.75), (0.9, -0.1, 0.3), 0.07), ((0, 0, 0.32), (0.75, -0.55, -0.1), 0.065), ((0, 0, 0.3), (-0.62, -0.8, -0.1), 0.06), ((0, 0, 0.72), (0.4, 1, 0.25), 0.085), ((0, 0, 0.45), (-0.35, 1, 0), 0.08), ((0, 0, 0.6), (-1, 0.35, 0.1), 0.07))):
        w = unit(*w); h = T.ray_cast(Vector(np.array(c) + w * 1.2), Vector(-w)); drop(k, f"drop{i}", np.array(h[0]), np.array(h[1]), L)
    add_limbs(k, T); m.build(k); W = np.zeros((len(P), len(k.bones))); W[:, k.bones.index("body")] = 1; k.surfaces["nugget"] = (P, F, W)
    keep = k.name; k.name = "nugget"; half = (0.08, 0.086); E = [(s, m.steady(k, (x, -0.3, z), unit(0.16 * s, -1, 0.0), reach=0.003), unit(0.16 * s, -1, 0.0)) for s, x, z in EYES]; k.name = keep; L, I = srgb("#C6963A"), srgb(INK)
    def lay(state):
        g = eye_look(state, wet_eye, L, I, line=0.13)
        for s, p, n in E:
            o = polygon([(u * s, v) for u, v in (SAD if s > 0 else SAD[::-1])]); k.decal(p, n, (0.1, 0.098), lambda u, v, s=s: mix(np.tile(srgb(SOCKET), (len(u), 1)), "#C99A3C", smoothstep(-0.35, -0.9, v) * smoothstep(0.9, 0.5, u * s) * 0.9), eps=0.004, rings=12, segs=64, outline=o)
            k.decal(p, n, half, lambda u, v, s=s: g(u * s, v) if state not in ("Open",) else wet_eye(u, v), eps=0.0065, rings=20, segs=56)
    k.eye_states(lay, surface="nugget"); s_.at_size(k, SIZE); k.export(out)


if __name__ == "__main__":
    aurel(*args())
