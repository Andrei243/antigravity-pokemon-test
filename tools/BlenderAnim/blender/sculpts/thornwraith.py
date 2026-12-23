# Thornwraith (No. 2947 of our own, grown from Brambleghast) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/thornwraith.py -- <the export's Thornwraith.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2947-Thornwraith.jpg) and its three views: Brambleghast's wreath grown
# into a storm of thorned vines wound round and round into one thick ring, and what the wreath had for a face burnt out of
# it: through the ring looks the ghost itself, a skull of pale green light with burning eyes, its hair a flame, its body a
# coil that turns behind it and runs out below in a tail of mist. Two long arms of twisted green briar hang from the ring's
# sides and end in hooked hands. The dust and the leaves blown about it are drawn effects and are left out.
# The ghost is one fused mesh given back to the kit as a loose piece (lit_mass), since only a loose piece gives its own
# light; all of it is turned a little toward the front camera (Turned).
# Joints: body and head (0, 0, 0.696), arm (0.342, 0, 0.616).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, torus, srgb, unit, spline, frames, smoothstep, outward, sibling, args

gl, ra, so = sibling("glacirune"), sibling("raitenko"), sibling("somnarna")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
normals = sibling("atlascross").normals

VINES = ("#6E5138", "#7D6044", "#5C4530", "#7F7B6C", "#6B6A4A", "#8A6B4A", "#54422F", "#75604A")
CORE, THORN = "#35281D", "#4A3A29"
BRIAR, BRIAR_THORN, HAND = ("#44543C", "#54664A", "#374632"), "#3A4431", "#544F38"
GHOST = [(0.0, "#458F82"), (0.3, "#67B79E"), (0.55, "#93E2B4"), (0.8, "#BDF7CF"), (1.0, "#E6FFEC")]
SOCKET, TEAL, FIRE = "#2C6F68", "#38857A", "#F4FFF6"
GLOW = "#8FE8B0"

RC, R0 = np.array([0.0, 0.0, 0.765]), 0.253                                    # the ring's middle, and its radius
SK = np.array([-0.045, -0.125, 0.79])                                          # the skull
BC = np.array([0.03, 0.035, 0.755])                                            # the coil of its body
TURN = math.radians(13)


class Turned(Bird):
    """Everything turned about the upright, toward the front camera."""
    M = np.array([[math.cos(TURN), -math.sin(TURN), 0], [math.sin(TURN), math.cos(TURN), 0], [0, 0, 1.0]])

    def out(self, V):
        return np.asarray(V, float) @ self.M.T

    def back(self, P):
        return np.asarray(P, float) @ self.M


def ring_at(th, ph, r):
    """A place about the ring: th round it from the top toward +X, ph round its own middle line from the outside to the front."""
    o = np.stack([np.sin(th), np.zeros_like(th), np.cos(th)], -1)
    return RC + o * (R0 + r * np.cos(ph))[..., None] + np.array([0, -1.0, 0]) * (r * np.sin(ph) * 1.12)[..., None]


def wire_mesh(b, name, lines, bone, seg=7):
    """Many tapering vines in one mesh: (points, radii, colour) each, lit along the upper side, dark where they turn under."""
    Vs, Fs, Cs, n = [], [], [], 0
    for P, R, c in lines:
        P = np.asarray(P, float); m = len(P); R = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(R)), R); T, A, B = frames(P)
        a = np.arange(seg) * 2 * math.pi / seg; N = A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]; V = (P[:, None] + N * R[:, None, None]).reshape(-1, 3)
        F = [[i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j] for i in range(m - 1) for j in range(seg)] + [list(range(seg))[::-1], [(m - 1) * seg + j for j in range(seg)]]
        V, F = outward((V, F)); l = N.reshape(-1, 3) @ unit(0.2, -0.5, 0.8); Vs.append(V); Fs += [[q + n for q in f] for f in F]; n += len(V); Cs.append(srgb(c) * (0.66 + 0.34 * l)[:, None])
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="shell")


def thorns(b, name, places, colour, bone, L=0.042, r=0.0125):
    """Thorns in one mesh, four flat sides each: (foot, the way out, how large)."""
    V, F = [], []
    for p, d, q in places:
        W, G = hull(np.array([np.array(p) - unit(*d) * 0.006 + (x * math.cos(t) + y * math.sin(t)) * r * q for x, y in [(unit(*np.cross(d, (0.3, 0.9, 0.2))), None)] for y in [np.cross(unit(*d), x)] for t in (0.4, 1.97, 3.54, 5.11)] + [np.array(p) + unit(*d) * L * q]))
        F += [[i + len(V) for i in f] for f in G]; V += W.tolist()
    V = np.array(V); n = normals(V, F) @ unit(0.2, -0.5, 0.8); b.add(name, (V, F), None, bone, tint=np.clip(srgb(colour) * (1.0 + 0.45 * n)[:, None], 0, 1), fuse=False, surface="shell")


def add_ring(b):
    rs = np.random.RandomState(2947); L, spikes = [], []
    b.add("core", torus(RC, (0, 1, 0), R0, 0.052, seg=60, rseg=14), CORE, "body")
    for i in range(34):
        a0, span = rs.uniform(0, 2 * math.pi), rs.uniform(1.25, 2.0) * math.pi; m = int(span / 0.085); t = np.linspace(0, 1, m); th = a0 + span * t * (1 if i % 5 else -1)
        out_ = i >= 23                                                         # the last lie outermost and wander
        base = rs.uniform(0.074, 0.088) if out_ else rs.uniform(0.045, 0.07); r = base + (0.017 if out_ else 0.007) * np.sin(3.1 * th + rs.uniform(0, 6)) + (0.01 if out_ else 0) * np.sin(7 * th + i)
        ph = 2 * math.pi * i * 0.381966 + rs.choice([-1, 1]) * (th - a0) * rs.uniform(0.45, 1.1) + 0.3 * np.sin(2.3 * th + i)
        P = ring_at(th, ph, r); w = rs.uniform(0.0125, 0.0165) if not out_ else rs.uniform(0.0115, 0.0145)
        e = ring_at(th[-1:] + 0.12, ph[-1:], r[-1:] + 0.024)[0]; P = np.vstack([P, e]); L.append((P, [w * 0.7, w, w, w, w * 0.8, 0.003], VINES[(i * 3) % 8]))
        if out_ or i % 2 == 0:
            for j in range(3 + i % 2, m - 2, 5 if out_ else 7):
                c = ring_at(th[j:j + 1], np.zeros(1), np.zeros(1))[0]; d = unit(*(P[j] - c)); g = P[j + 1] - P[j - 1]; spikes.append((P[j] + d * w * 0.7, unit(*(d + unit(*g) * 0.35 * (-1) ** j)), rs.uniform(0.8, 1.15)))
    # a few ends that have sprung loose of the ring
    for th, d, l in ((-0.62, (-0.75, -0.1, 0.8), 0.13), (-0.2, (-0.5, -0.1, 0.7), 0.1), (0.75, (0.9, 0.05, 0.35), 0.12), (2.2, (0.8, -0.1, -0.7), 0.1), (3.9, (-0.8, -0.1, -0.55), 0.11)):
        p = ring_at(np.array([th]), np.array([0.3]), np.array([0.07]))[0]; d = unit(*d); s = np.cross(d, (0, 1, 0)); P = spline([p - d * 0.05, p + d * l * 0.3, p + d * l * 0.65 + s * 0.02, p + d * l - s * 0.006], n=9)
        L.append((P, [0.013, 0.0125, 0.01, 0.003], VINES[4])); spikes += [(P[4], unit(*(s + d * 0.4)), 0.8), (P[6], unit(*(-s + d * 0.4)), 0.75)]
    wire_mesh(b, "vines", L, "body"); thorns(b, "thorns", spikes, THORN, "body")


ARM = [(0.29, 0.0, 0.76), (0.352, 0.0, 0.752), (0.425, -0.02, 0.7), (0.462, -0.05, 0.61), (0.43, -0.08, 0.51), (0.352, -0.1, 0.43), (0.318, -0.12, 0.35), (0.335, -0.135, 0.29)]


def add_arms(b):
    for s, bone in ((1, "armR"), (-1, "armL")):
        A = [(x * (1 if s > 0 else 1.04), y, z - (0.0 if s > 0 else 0.004) * smoothstep(0.75, 0.4, z)) for x, y, z in ARM]; C = spline(A, n=44); T, X, Y = frames(C); t = np.linspace(0, 1, 44); L, sp = [], []
        for i in range(3):
            q = 2 * math.pi * i / 3 + t * 7.5 + 0.6 * np.sin(6 * t + i); r = 0.021 + 0.02 * np.sin(math.pi * 3 * t + 2 * i) ** 2; P = C + (X * np.cos(q)[:, None] + Y * np.sin(q)[:, None]) * r[:, None]
            L.append((P, [0.0145, 0.0145, 0.0135, 0.0125], BRIAR[i]))
            for j in range(5 + 2 * i, 42, 7):
                d = unit(*(P[j] - C[j])); sp.append((P[j] + d * 0.011, unit(*(d + T[j] * 0.3 * (-1) ** i)), 0.95))
        # the hand: four hooked fingers of old wood out of a knot, and a thumb
        W = C[-1]; H = []
        for i, (dx, dy, l, back) in enumerate(((0.078, -0.012, 0.86, 0.0), (0.05, -0.058, 1.12, 0.0), (0.006, -0.062, 1.24, 0.0), (-0.034, -0.036, 1.0, 0.0), (-0.066, 0.012, 0.6, 0.0))):
            P = [W + (0, 0, 0.03), W + (dx * 0.5, dy * 0.5, -0.004), W + (dx * 1.3, dy * 1.3, -0.022 * l), W + (dx * 1.38, dy * 1.45, -0.08 * l), W + (dx * 0.8, dy * 1.05, -0.132 * l)]
            H.append((spline(P, n=15), [0.017, 0.0195, 0.0165, 0.013, 0.003], HAND if i % 2 else "#615B40")); sp.append((np.array(P[2]) + (dx * 0.12, dy * 0.12, 0.008), unit(dx, dy, 0.05), 0.7))
        m = np.array([s, 1, 1.0]); L = [(P * m, R, c) for P, R, c in L]; H = [(P * m, R, c) for P, R, c in H]; sp = [(np.array(p) * m, np.array(d) * m, q) for p, d, q in sp]
        wire_mesh(b, "briar" + bone, L, bone); wire_mesh(b, "hand" + bone, H, bone); thorns(b, "prick" + bone, sp, BRIAR_THORN, bone, L=0.034, r=0.0105)


def lit_mass(b, name, parts, voxel, smooth, bone, colour, weights=None):
    """Shapes fused into one mesh that is then a loose piece giving its own light; colour(P, N) paints it. Gives back its skin."""
    k = b.k; kept = k.parts; k.parts = []
    for i, s in enumerate(parts):
        k.add(f"m{i}", s, "#FFFFFF", bone)
    P, F = k._fuse(voxel, smooth); k.parts = kept
    b.add(name, outward((P, F)), None, bone, tint=np.clip(colour(P, normals(P, F)), 0, 1), fuse=False, glow=GLOW, surface="skin")
    return BVHTree.FromPolygons(P.tolist(), F)


TAIL = [(0.04, 0.05, 0.67), (0.066, 0.055, 0.55), (0.05, 0.04, 0.45), (-0.02, 0.012, 0.365), (-0.062, -0.008, 0.29), (-0.03, -0.012, 0.215), (0.022, -0.004, 0.165), (0.04, 0.0, 0.126)]


def add_ghost(b):
    s = SK
    skull = [ell(s + (0, 0.006, 0.03), (0.103, 0.112, 0.094)), ell(s + (0, -0.052, -0.028), (0.077, 0.062, 0.05)),                                   # the brain-pan, the face
             ell(s + (0.058, -0.055, -0.03), (0.034, 0.038, 0.026), rot=(0, 12, 0)), ell(s + (-0.058, -0.055, -0.03), (0.034, 0.038, 0.026), rot=(0, -12, 0)),   # cheekbones
             ell(s + (0, -0.076, -0.066), (0.049, 0.038, 0.027)),                                                                                            # the upper jaw
             tube([s + (0.066, -0.012, -0.068), s + (0.052, -0.066, -0.125), s + (0, -0.101, -0.138), s + (-0.052, -0.066, -0.125), s + (-0.066, -0.012, -0.068)], [0.019, 0.022, 0.026, 0.022, 0.019]),   # the lower, dropped
             ell(s + (0, -0.03, -0.1), (0.045, 0.055, 0.045)),
             tube([s + (0.07, -0.088, 0.036), s + (0.04, -0.106, 0.02), s + (0.014, -0.108, 0.0)], [0.013, 0.017, 0.011]), tube([s + (-0.07, -0.088, 0.036), s + (-0.04, -0.106, 0.02), s + (-0.014, -0.108, 0.0)], [0.013, 0.017, 0.011])]
    # the hair: one great tongue that leans back over the ring, lesser ones about it
    hair = [([(0.0, 0.0, 0.07), (0.035, 0.03, 0.15), (0.105, 0.025, 0.19), (0.125, 0.0, 0.25), (0.175, -0.01, 0.315), (0.25, 0.0, 0.345)], [0.088, 0.07, 0.044, 0.032, 0.021, 0.004]),
            ([(-0.03, -0.01, 0.08), (-0.02, 0.0, 0.15), (0.03, -0.02, 0.2), (0.07, -0.03, 0.235)], [0.062, 0.042, 0.022, 0.004]),
            ([(0.05, 0.03, 0.06), (0.12, 0.04, 0.09), (0.165, 0.03, 0.14), (0.175, 0.02, 0.2)], [0.06, 0.036, 0.02, 0.004]),
            ([(0.075, 0.02, -0.01), (0.13, 0.0, -0.01), (0.165, -0.015, 0.035), (0.205, -0.02, 0.055)], [0.035, 0.026, 0.017, 0.004]),
            ([(0.075, 0.0, -0.06), (0.125, -0.02, -0.075), (0.155, -0.035, -0.035), (0.19, -0.035, -0.02)], [0.03, 0.023, 0.015, 0.004]),
            ([(-0.075, 0.03, -0.07), (-0.115, 0.03, -0.08), (-0.125, 0.02, -0.03), (-0.115, 0.01, 0.015)], [0.03, 0.022, 0.015, 0.004])]
    skull += [tube([s + np.array(p) for p in P], R) for P, R in hair]
    def bone_light(P, N):
        q = P - s; l = N @ unit(-0.1, -0.55, 0.8); up = smoothstep(0.06, 0.16, q[:, 2] + 0.35 * np.maximum(q[:, 0], 0)); streak = np.sin(20 * q[:, 0] - 26 * q[:, 2] + 34 * q[:, 1] + 1.6 * np.sin(22 * q[:, 2]))
        t = 0.72 + 0.3 * l; t = t * (1 - up) + (0.55 + 0.2 * l + 0.36 * np.tanh(2.5 * streak)) * up
        t -= 0.42 * smoothstep(-0.55, 0.25, N[:, 1]) * (1 - 0.6 * smoothstep(0.3, 0.9, N[:, 2]))
        t -= 0.3 * smoothstep(0.02, 0.075, q[:, 1]) * (1 - up) + 0.35 * smoothstep(-0.06, -0.1, q[:, 2]) * smoothstep(-0.055, -0.02, q[:, 1])
        return ramp(np.clip(t, 0, 1), GHOST)
    tree = lit_mass(b, "skull", skull, 0.0085, 5, "head", bone_light)
    # the coil of its body, and the tail of mist below the ring
    coil = [ell(BC, (0.142, 0.098, 0.142)), ell(BC + (0.03, 0.03, -0.06), (0.105, 0.075, 0.11)), tube(TAIL, [0.098, 0.083, 0.066, 0.053, 0.039, 0.026, 0.014, 0.003]),
            tube([BC + (0.03, 0.0, 0.1), BC + (0.075, -0.01, 0.13), BC + (0.115, -0.03, 0.105), BC + (0.135, -0.04, 0.06)], [0.05, 0.034, 0.018, 0.004]),
            tube([(-0.05, 0.02, 0.66), (-0.105, 0.005, 0.68), (-0.13, -0.01, 0.735)], [0.045, 0.026, 0.004])]
    def coil_light(P, N):
        q = P - BC; r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 2], q[:, 0]); l = N @ unit(0.1, -0.5, 0.8) * np.where(N[:, 1] > 0.2, 0.6, 1)
        swirl = np.sin(2 * a + r * 42); low = smoothstep(0.66, 0.57, P[:, 2]); C = spline(TAIL, n=240); j = ((P[:, None] - C[None]) ** 2).sum(2).argmin(1); w = np.interp(j / 239, np.linspace(0, 1, 8), [0.098, 0.083, 0.066, 0.053, 0.039, 0.026, 0.014, 0.006])
        flow = np.sin(3.6 * (P[:, 0] - C[j, 0]) / w + 0.0325 * j + 1.0)          # bands that run down the tail with it, never across
        t = 0.42 + 0.1 * l + 0.34 * np.tanh(2.2 * (swirl * (1 - low) + flow * low)); t -= 0.16 * (1 - low) * (N[:, 1] < 0.1); return ramp(np.clip(t, 0, 1), GHOST)
    lit_mass(b, "coil", coil, 0.0095, 5, "body", coil_light)
    tg = sibling("darumandala").tongue; W = [(0, "#7FD0A8"), (0.5, "#A8EFC2"), (1, "#CFFBDC")]
    for i, (P, R) in enumerate((([(0.115, 0.03, 0.52), (0.15, 0.02, 0.45), (0.105, 0.0, 0.36), (0.06, -0.01, 0.325), (0.045, -0.01, 0.26)], [0.004, 0.02, 0.022, 0.015, 0.003]), ([(-0.05, 0.0, 0.42), (-0.115, -0.01, 0.35), (-0.13, -0.015, 0.28), (-0.1, -0.01, 0.205)], [0.004, 0.019, 0.018, 0.003]), ([(0.165, 0.02, 0.5), (0.185, 0.01, 0.42), (0.15, 0.0, 0.355)], [0.003, 0.013, 0.003]))):
        tg(b, f"wisp{i}", P, R, W, "body", glow=GLOW)
    return tree


def add_skull_marks(b, tree):
    f = so.Face(tree, SK + (0, -0.1, -0.05), (0, -1, 0.0)); z0 = -0.05
    lay = lambda n, O, l, c, g=None: b.add(n, cutout(f.at, O, l, 0.006, 0.014), c, "head", fuse=False, surface="skin", **({"glow": g} if g else {}))
    lay("noseR", [(0.004, 0.018), (0.013, 0.004), (0.016, -0.008), (0.009, -0.009), (0.004, -0.002)], 0.0035, SOCKET, "#2F7F74"); lay("noseL", [(-0.004, 0.018), (-0.013, 0.004), (-0.016, -0.008), (-0.009, -0.009), (-0.004, -0.002)], 0.0035, SOCKET, "#2F7F74")
    # the open mouth: dark between the jaws, its edges the teeth
    M = [(-0.06, -0.012), (-0.045, -0.026), (-0.034, -0.041), (-0.026, -0.028), (-0.012, -0.031), (-0.003, -0.026), (0.008, -0.031), (0.022, -0.028), (0.031, -0.043), (0.042, -0.026), (0.06, -0.012),
         (0.064, -0.034), (0.053, -0.058), (0.043, -0.066), (0.037, -0.05), (0.026, -0.07), (0.013, -0.073), (0.005, -0.06), (-0.006, -0.073), (-0.019, -0.071), (-0.03, -0.054), (-0.04, -0.066), (-0.052, -0.058), (-0.064, -0.034)]
    lay("maw", M, 0.0045, SOCKET, "#2F7F74")
    for s in (1, -1):                                                         # the hollow under each cheekbone
        g = so.Face(tree, (0.066 + s * SK[0], SK[1] - 0.06, SK[2] - 0.072), (0.8, -0.75, -0.1), s); b.add(f"hollow{s}", cutout(g.at, [(-0.018, 0.012), (0.012, 0.022), (0.026, 0.006), (0.012, -0.02), (-0.008, -0.024)], 0.004, 0.006, 0.012), TEAL, "head", fuse=False, surface="skin", glow="#3C8F82")


HALF = (0.0385, 0.031)
EYE = [(-1.0, -0.5), (-0.72, 0.0), (-0.2, 0.5), (0.4, 0.92), (0.85, 0.9), (1.02, 0.35), (0.86, -0.35), (0.35, -0.85), (-0.35, -0.95), (-0.85, -0.85)]


def thornwraith(src, out):
    k = Kit(src, coat="shell"); b = Turned(k)
    add_ring(b); add_arms(b); tree = add_ghost(b); add_skull_marks(b, tree)
    ob = b.build(voxel=0.011, smooth=3)
    # the briars take hold of the ring where they leave it
    A, B_ = {n: ob.vertex_groups[n] for n in ("armR", "armL")}, ob.vertex_groups["body"]; back = b.back
    for v in ob.data.vertices:
        for g in v.groups:
            for n, G in A.items():
                if g.group == G.index:
                    x, _, z = back(np.array(v.co)[None])[0]; w = float(smoothstep(0.3, 0.43, abs(x) + 0.8 * max(0, 0.74 - z)))
                    G.add([v.index], 0.75 * w, "REPLACE"); B_.add([v.index], 1 - 0.75 * w, "REPLACE")
    a, h = HALF; E = [(so.Face(tree, (0.043 + s * SK[0], SK[1] - 0.09, SK[2] - 0.001), (0.42, -1, 0.05), s), "RL"[s < 0]) for s in (1, -1)]
    def lay(state):
        for f, s in E:
            big = lambda O, q: [(u * a * q, v * h * q) for u, v in O]
            so.eye(b, f, "eye" + s, state, [(big(EYE, 1.0), SOCKET, "#2F7F74", 0.004), (so.oval(a * 0.6, h * 0.62, (-0.001, -h * 0.06), n=20), "#8FF0BC", GLOW, 0.0062), (so.oval(a * 0.44, h * 0.46, (-0.001, -h * 0.06), n=20), FIRE, "#E0FFE8", 0.0084)], (a, h), SOCKET, brow=(0.2, 0.55), line=0.3, fine=0.011)
    ra.states(b, lay)
    k.export(out)


if __name__ == "__main__":
    thornwraith(*args())
