# Stalaghet, the king of the ice cave (Carpathia No. 10138), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stalaghet.py -- <the export's Stalaghet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10138-Stalaghet.jpg) and its brief (CP-dex-2-mountains.md, "138.
# Stalaghet"): ice that dripped for ten thousand winters and sat down as a king. A smooth pale dome of a head ringed by a jagged
# crown, a stern small face under brows of frost, a collar of upright points about it; a robe of tall fused pillars, pale at
# their points and deeper blue the lower they go, crossed by milky bands and split by cracks; long arms of jointed ice that end
# in icicles to the floor; all of it stood in a ring of dark broken rock.
#
# Every pillar is a piece of its own with flat faces (crystal), dense enough along its length to take the bands. The rock is
# the root's, so the king sways in it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, outward, polygon, sibling, args

l = sibling("babelith")
w, m, mix, ramp, noise = l.w, l.m, l.mix, l.ramp, l.noise

DEEP, BLUE, MID, PALE, TIP = "#1C4F84", "#3A7FB4", "#7DB9D8", "#AFDBED", "#DDF1F7"
BAND, CRACK = "#A9D8EA", "#D8F1F9"
ROCK, ROCKDK, ROCKTOP = "#36485A", "#202E3C", "#6C8496"
HEAD, HEADSH, EYE, MOUTH, TONGUE = "#A9DAEC", "#6FB2D2", "#2C4759", "#24485E", "#7FB6CC"
C0 = np.array((0.0, 0.0, 0.905))


# ==== ice ============================================================================================================================
def crystal(b, t, r, seed, sides=6, tip=0.24, lean=0.35, waist=0.9, foot=0.0, nz=15, wide=1.0):
    """An upright splinter of ice from b to t: flat sides, a chiselled point that leans off its middle. foot: how far its lower
    end is pinched too (0 none). Points in rows, so that its colours can cross it."""
    b, t = np.array(b, float), np.array(t, float); L = np.linalg.norm(t - b); d = (t - b) / L; rs = np.random.RandomState(seed)
    x = unit(*np.cross(d, (0.13, 1, 0.21))); y = np.cross(d, x); a = 2 * math.pi * (np.arange(sides) + rs.uniform(-0.22, 0.22, sides)) / sides; q = rs.uniform(0.84, 1.1, sides)
    K = np.stack([np.cos(a) * q * wide, np.sin(a) * q], 1); O = np.vstack([np.stack([K[i], (K[i] + K[(i + 1) % sides]) / 2]) for i in range(sides)]); n = len(O)
    U = np.unique(np.r_[np.linspace(0, 1 - tip, nz - 4), np.linspace(1 - tip, 0.985, 5)]); off = rs.uniform(-1, 1, 2) * lean * r; cut = rs.uniform(-0.3, 0.3, 2); V = []
    for u in U:
        g = (1 + (waist - 1) * u / (1 - tip)) if u <= 1 - tip else waist * (1 - (u - (1 - tip)) / tip) + 0.03
        if foot: g *= min(1.0, 0.12 + u / foot)
        e = max(0.0, (u - (1 - tip)) / tip); s = np.full(n, u * L)
        if u > 0: s = s + (O @ cut) * r * (1 - e) * smoothstep(0.4 * (1 - tip), 1 - tip, np.array([u]))[0]
        V.append(b + d * s[:, None] + (x * (O[:, :1] * r * g + off[0] * e) + y * (O[:, 1:] * r * g + off[1] * e)))
    V = np.vstack(V); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(U) - 1) for j in range(n)]
    F += [list(range(n))[::-1], [(len(U) - 1) * n + j for j in range(n)]]
    V, F = outward((V, F)); T, G, at = [], [], 0                                                   # each side takes points of its own, so that its edges stay sharp
    for i in range(sides):
        c = [2 * i, 2 * i + 1, (2 * i + 2) % n]; T += [r * n + j for r in range(len(U)) for j in c]
        for r in range(len(U) - 1):
            for j in (0, 1): G.append([at + r * 3 + j, at + r * 3 + j + 1, at + r * 3 + j + 4, at + r * 3 + j + 3])
        at += 3 * len(U)
    if F[0] != [0, 1, n + 1, n]: G = [f[::-1] for f in G]
    for f in F[-2:]: G.append(list(range(at, at + n))); T += f; at += n
    return (V[T], G), np.repeat(U, n)[T]


BANDS = ((0.315, 0.013), (0.4, 0.011), (0.485, 0.015), (0.6, 0.012), (0.69, 0.009))


def icy(P, u, seed, glow=0.0):
    """The colours of a pillar: deep below, pale at its point; milky bands go round the king and through every pillar."""
    z = P[:, 2] + 0.016 * np.sin(9 * P[:, 0] + 1.0) + 0.01 * np.sin(23 * P[:, 0] + 17 * P[:, 1]) + 0.004 * seed % 0.011
    C = ramp(z + glow, [(0.17, DEEP), (0.34, BLUE), (0.56, MID), (0.76, PALE), (0.95, TIP)]); C = mix(C, TIP, smoothstep(0.72, 1.0, u) * 0.7)
    for c, h in BANDS: C = mix(C, BAND, smoothstep(h + 0.006, h - 0.004, np.abs(z - c)) * 0.75)
    return C


def add_robe(k):
    rs = np.random.RandomState(138); S, C = [], []
    def pillar(a, rad, z0, z1, r, i, out=0.0, wide=1.0):
        a = math.radians(a); o = np.array([math.sin(a), -math.cos(a) * 0.86, 0]); s, u = crystal(o * (rad + 0.02) + (0, 0, z0), o * (rad + out) + (0, 0, z1), r, 1000 + i, sides=5 + i % 2, tip=min(0.36, 0.11 / (z1 - z0) + 0.06), wide=wide, nz=int(14 + 40 * (z1 - z0))); S.append(s); C.append(icy(s[0], u, i))
    V, F = m.loft([((0, 0, z), r, r * 0.88, r) for z, r in ((0.3, 0.21), (0.36, 0.2), (0.5, 0.18), (0.68, 0.165), (0.8, 0.15))], (0, 1, 0), seg=20); S.append((V, F)); C.append(mix(icy(V, np.zeros(len(V)), 0), DEEP, np.full(len(V), 0.45)))
    for i in range(15):                                                                             # the collar: points round the head, low before the face
        a = 24 * i + 6 + rs.uniform(-5, 5); f = 0.5 + 0.5 * math.cos(math.radians(a)); z = 0.905 - 0.155 * f ** 1.5 + rs.uniform(-0.035, 0.035); pillar(a, 0.165, 0.42, z, 0.047 + rs.uniform(-0.006, 0.01), i, out=0.014)
    for i in range(13):                                                                             # the robe: tall fused pillars
        a = 27.7 * i + 12 + rs.uniform(-5, 5); pillar(a, 0.176, 0.17, rs.uniform(0.6, 0.72), 0.052 + rs.uniform(-0.008, 0.008), 20 + i)
    for i, (a, z, r) in enumerate(((17, 0.7, 0.082), (-29, 0.66, 0.073), (52, 0.56, 0.05), (-60, 0.54, 0.055), (-4, 0.47, 0.046), (84, 0.48, 0.056), (-92, 0.5, 0.05), (118, 0.57, 0.062), (150, 0.62, 0.066), (184, 0.55, 0.062), (216, 0.64, 0.066), (246, 0.52, 0.056), (36, 0.4, 0.04), (-44, 0.38, 0.042), (100, 0.37, 0.04), (166, 0.4, 0.042), (-160, 0.4, 0.042), (-75, 0.35, 0.036))):
        pillar(a, 0.246 + 0.012 * (i > 11), 0.15, z, r, 40 + i, out=-0.022)
    m.tint(k, "robe", m.join(S), np.vstack(C), "body", surface="metal", share=lambda P: (lambda g: {"root": 1 - g, "body": g})(smoothstep(0.16, 0.5, P[:, 2])))


def add_arms(k):
    for s, nm in ((1, "R"), (-1, "L")):
        y = -0.01 if s > 0 else -0.05; a, e, h, t = np.array((0.175 * s, 0.0, 0.775)), np.array((0.315 * s, 0.0 + y * 0.4, 0.61)), np.array((0.372 * s, -0.03 + y, 0.445)), np.array((0.395 * s, -0.07 + y, 0.13)); S, C = [], []
        def put(b0, t0, r, sd, tip=0.24, foot=0.0, waist=0.9, pale=0.0, wide=1.0):
            (V, F), u = crystal(b0, t0, r, 2000 + sd + (7 if s < 0 else 0), sides=6, tip=tip, foot=foot, waist=waist, nz=17, wide=wide); q = np.linalg.norm(V - a, axis=1) + 0.012 * np.sin(31 * V[:, 0] + 19 * V[:, 2])
            c = ramp(q, [(0.0, PALE), (0.2, "#98CDE4"), (0.42, "#8CC4DE"), (0.72, TIP)])
            for z, g in ((0.09, 0.016), (0.155, 0.013), (0.235, 0.018), (0.305, 0.014), (0.38, 0.016), (0.45, 0.01)): c = mix(c, "#4C92BE", smoothstep(g + 0.006, g - 0.004, np.abs(q - z)) * 0.8)
            c = mix(c, TIP, smoothstep(0.8, 1.0, u) * (0.6 if tip > 0.2 else 0.0)); S.append((V, F)); C.append(c)
        put(a - (0.05 * s, 0, -0.035), a + (0.075 * s, 0, -0.035), 0.066, 1, tip=0.3, foot=0.35, waist=1.0)
        put(a + (0.0, 0, 0.005), a * 0.3 + e * 0.7, 0.058, 2, tip=0.3, foot=0.3, waist=1.05); put(a * 0.55 + e * 0.45, e + (0.02 * s, 0, -0.05), 0.063, 3, tip=0.3, foot=0.3, waist=1.05)
        put(e + (-0.02 * s, 0, 0.045), e * 0.35 + h * 0.65, 0.066, 4, tip=0.3, foot=0.3, waist=1.0); put(e * 0.45 + h * 0.55 + (0, 0, 0.03), h + (0.004 * s, -0.01, -0.07), 0.06, 5, tip=0.4, foot=0.3, waist=1.0)
        put(h + (0.004 * s, 0, 0.05), t, 0.05, 6, tip=0.72, foot=0.2, waist=1.0); put(h + (-0.028 * s, -0.02, 0.03), h + (-0.045 * s, -0.045, -0.155), 0.027, 7, tip=0.75, foot=0.2)
        put(h + (0.02 * s, 0.03, 0.03), h + (0.035 * s, 0.035, -0.12), 0.022, 13, tip=0.75, foot=0.2)
        put(a + (0.03 * s, 0, 0.0), a + (0.035 * s, 0.01, 0.135), 0.036, 8, tip=0.6); put(a + (0.07 * s, -0.02, -0.02), a + (0.09 * s, -0.025, 0.065), 0.024, 9, tip=0.65)
        put(e + (0.02 * s, 0.0, 0.0), e + (0.075 * s, 0.01, 0.1), 0.032, 10, tip=0.65); put(e + (0.045 * s, 0.0, -0.08), e + (0.095 * s, 0.01, 0.01), 0.025, 11, tip=0.65)
        put(e + (-0.03 * s, -0.01, -0.02), e + (-0.04 * s, -0.015, -0.115), 0.018, 12, tip=0.7)
        m.tint(k, f"arm{nm}", m.join(S), np.vstack(C), f"arm{nm}", surface="metal")


def add_rock(k):
    """Broken basalt round its foot: upright blocks with flat tops, the top a paler face of its own."""
    rs = np.random.RandomState(7); S, C = [], []
    def block(a, rad, r, h, sd, spike=False):
        a = math.radians(a); o = np.array([math.sin(a) * 1.06, -math.cos(a) * 0.88, 0]); q = np.random.RandomState(sd); n = 6; t = 2 * math.pi * (np.arange(n) + q.uniform(-0.25, 0.25, n)) / n; f = q.uniform(0.85, 1.15, n); c = o * rad; tilt = q.uniform(-0.22, 0.22, 2)
        R = np.stack([np.cos(t) * f * r, np.sin(t) * f * r], 1); low = np.column_stack([c[None, :2] + R * 1.22, np.zeros(n)]); mid = np.column_stack([c[None, :2] + R * 1.1, np.full(n, h * 0.45) + q.uniform(-0.02, 0.02, n)])
        g = 0.12 if spike else 0.84; top = np.column_stack([c[None, :2] + R * g + o[None, :2] * -0.01, h + (R @ tilt)]) ; V, F = hull(np.vstack([low, mid, top]), merge=6)
        S.append((V, F)); C.append(mix(mix(np.tile(srgb(ROCK), (len(V), 1)), ROCKDK, smoothstep(h * 0.6, 0.0, V[:, 2]) * 0.8), ROCKTOP, smoothstep(h * 0.8, h, V[:, 2]) * (0.75 if spike else 0.25)))
        if not spike:
            T = c[None, :2] + R * 0.8; z = h + (R @ tilt) * 0.95; V, F = hull(np.vstack([np.column_stack([T, z + 0.004]), np.column_stack([T * 1.0, z - 0.02])]), merge=3); S.append((V, F)); C.append(np.tile(srgb(ROCKTOP), (len(V), 1)))
    V, F = hull([(math.sin(a) * r, -math.cos(a) * r * 0.85, z) for a in np.linspace(0, 6.283, 14, endpoint=False) for r, z in ((0.29, 0.0), (0.27, 0.1), (0.2, 0.15))], merge=4); S.append((V, F)); C.append(np.tile(srgb(ROCKDK), (len(V), 1)))
    for i, (a, rad, r, h) in enumerate(((4, 0.27, 0.075, 0.135), (33, 0.28, 0.07, 0.165), (62, 0.29, 0.075, 0.25), (92, 0.29, 0.08, 0.275), (124, 0.28, 0.085, 0.245), (156, 0.27, 0.075, 0.28), (188, 0.27, 0.085, 0.24), (220, 0.28, 0.08, 0.27), (250, 0.29, 0.085, 0.29), (282, 0.29, 0.075, 0.3), (312, 0.285, 0.07, 0.22), (338, 0.28, 0.07, 0.16))): block(a, rad, r, h, 100 + i)
    for i, (a, rad, r, h) in enumerate(((18, 0.335, 0.065, 0.075), (-14, 0.34, 0.06, 0.09), (48, 0.335, 0.06, 0.13), (-46, 0.34, 0.075, 0.21), (77, 0.35, 0.05, 0.16), (-78, 0.35, 0.06, 0.15), (108, 0.35, 0.055, 0.12), (138, 0.35, 0.06, 0.14), (170, 0.35, 0.06, 0.1), (205, 0.35, 0.06, 0.13), (236, 0.35, 0.055, 0.15), (266, 0.355, 0.05, 0.1))): block(a, rad, r, h, 200 + i, spike=True)
    m.tint(k, "rock", m.join(S), np.vstack(C), "root", surface="shell")


# ==== the head =======================================================================================================================
def add_head(k):
    for i, (z, r, h) in enumerate(((0.915, 0.166, 0.152), (0.865, 0.166, 0.15), (0.81, 0.158, 0.14), (0.755, 0.14, 0.12))): k.add(f"dome{i}", ell((0, 0, z), (r, r * 0.95, h), sub=4), HEAD, "head", surface="metal")
    S, C = [], []
    for i, (a, L, r) in enumerate(((-12, 0.05, 0.024), (17, 0.115, 0.036), (40, 0.052, 0.024), (-42, 0.105, 0.035), (66, 0.09, 0.03), (-72, 0.06, 0.025), (92, 0.055, 0.026), (-100, 0.095, 0.032), (120, 0.1, 0.034), (150, 0.06, 0.028), (180, 0.11, 0.036), (-150, 0.06, 0.028), (-126, 0.085, 0.03))):
        a = math.radians(a); o = np.array([math.sin(a), -math.cos(a) * 0.95, 0]); p = o * 0.098 + (0, 0, 0.985); (V, F), u = crystal(p, p + o * (0.03 + L * 0.42) + (0, 0, L * 0.92 + 0.045), r * 1.1, 3000 + i, sides=5, tip=0.72, waist=1.0, nz=9, lean=0.5); S.append((V, F)); C.append(ramp(u, [(0.0, MID), (0.35, PALE), (1.0, TIP)]))
    m.tint(k, "crown", m.join(S), np.vstack(C), "head", surface="metal")
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    P, F = k._fuse(0.012, 2); T = BVHTree.FromPolygons(P.tolist(), F)
    def on(x, z, up=0.0):
        h = T.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0))); return np.array(h[0]) + np.array(h[1]) * up
    for s in (1, -1):                                                                               # brows of frost: a low slant with splinters off its outer end
        B = [tube([on(0.018 * s, 0.916, 0.002), on(0.05 * s, 0.934, 0.006), on(0.09 * s, 0.953, 0.005)], [0.012, 0.0175, 0.015], seg=8, per=4)]
        for x0, z0, x1, z1, r in ((0.08, 0.95, 0.136, 0.951, 0.014), (0.075, 0.953, 0.13, 0.98, 0.014), (0.06, 0.948, 0.102, 0.994, 0.014), (0.035, 0.933, 0.058, 0.974, 0.012)): B.append(tube([on(x0 * s, z0, 0.004), on((x0 + x1) / 2 * s, (z0 + z1) / 2, 0.009), on(x1 * s, z1, 0.008)], [r, r * 0.8, 0.002], seg=7, per=3))
        V, G = m.melt(k, B, 0.0052, 1); m.tint(k, f"brow{s}", (V, G), mix(np.tile(srgb("#E6F4F8"), (len(V), 1)), "#A9CFDF", smoothstep(0.0, -0.8, w.relief(V, G)[1][:, 2]) * 0.8), "head", surface="metal")


def head_skin(k):
    def skin(P, C):
        N = w.relief(P, k.surfaces["face"][1])[1]; C = mix(C, HEADSH, smoothstep(0.86, 0.72, P[:, 2]) * 0.8); C = mix(C, TIP, smoothstep(0.45, 0.95, N[:, 2]) * 0.3)
        C = mix(C, "#E9F8FC", smoothstep(1.0, 0.6, np.hypot((P[:, 0] - 0.085) / 0.028, (P[:, 2] - 1.0) / 0.017)) * (N[:, 1] < 0) * 0.9)
        for s in (1, -1): C = mix(C, "#D2EEF7", smoothstep(1.1, 0.8, np.hypot((P[:, 0] - 0.098 * s) / 0.026, (P[:, 2] - 0.852) / 0.011)) * (N[:, 1] < 0) * 0.9)
        return C
    return skin


def mouth(k):
    """A small mouth open on a rebuke, askew, its lower half the pale of the tongue."""
    line = polygon([(-0.97, -0.3), (-0.88, 0.1), (-0.6, 0.5), (-0.2, 0.8), (0.25, 0.97), (0.65, 0.92), (0.93, 0.65), (0.98, 0.25), (0.85, -0.3), (0.6, -0.7), (0.2, -0.93), (-0.3, -0.98), (-0.72, -0.75)])
    def look(u, v):
        C = np.tile(srgb(MOUTH), (len(u), 1)); C = mix(C, TONGUE, smoothstep(-0.1, -0.2, v + 0.25 * u * u)); return mix(C, "#16303F", smoothstep(0.8, 0.9, np.hypot(u, v)))
    return lambda state: k.decal((0.0, -0.155, 0.819), (0, -1, -0.12), (0.034, 0.028), look, eps=0.004, rings=14, segs=48, outline=line)


def stalaghet(src, out):
    k = Kit(src, coat="metal")
    add_robe(k); add_arms(k); add_rock(k); m.build(k, voxel=0.012, smooth=1)
    add_head(k); m.build(k, head_skin(k), voxel=0.012, smooth=2, band=0.008, wband=0.03, name="face")
    l.stone_eyes(k, [(s, (0.066 * s, -0.15, 0.895), unit(0.4 * s, -1, 0.02)) for s in (1, -1)], (0.0365, 0.033), [(-0.98, -0.12), (-0.86, -0.5), (-0.6, -0.8), (-0.25, -0.97), (0.15, -0.99), (0.55, -0.83), (0.85, -0.52), (0.99, -0.1), (0.96, 0.35), (0.8, 0.72), (0.35, 0.62), (-0.3, 0.32), (-0.8, 0.06)], EYE, "#172B38", HEAD, "#16303F", surface="face", lift=0.004, fierce=(-0.1, 0.65), pupil=(-0.12, -0.12, 0.2, "#F4FEFF", "#F4FEFF"), also=mouth(k))
    k.export(out)


if __name__ == "__main__":
    stalaghet(*args())
