# Babelith, the weathered stone (Carpathia No. 10081), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/babelith.py -- <the export's Babelith.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10081-Babelith.jpg) and its brief (CP-dex-2-mountains.md, "81.
# Babelith: a weathered stone"): a mushroom of sandstone as the wind leaves them on the high plateau. A great uneven cap, as wide
# as the whole is tall and more than half its height, worn in broad planes; a scowling old face weathered out of its front, two
# loaves of brow over hollow eyes, a snout of an upper lip over a long turned-down mouth; a waisted stem that flares at its foot;
# two short arms with blunt broken hands under the cap's edge. Bands of rust and cream wander round all of it, and orange lichen
# has taken hold in lobed patches.
#
# The rock of the line is here: babelossus.py and nameton.py take Strata (layers that stand out and draw in, and their colours),
# stone (a block with chiselled faces), rock (the colours of a weathered skin), lichen, chiselled and stone_eyes (sibling).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spread, outward, eye_look, polygon, sibling, args

w = sibling("mumapadura")                    # relief, whole, noise
m, mix, ramp, noise = w.m, w.mix, w.ramp, w.noise

SAND, SANDLT, SANDDK, CREASE = "#9E937B", "#BFB59C", "#7B6F5F", "#3E352D"
RUST, CREAM = "#A5654A", "#CFBF9E"
LICHEN, LICHENDK = "#EE9E26", "#B0661A"


# ==== rock =========================================================================================================================
def stone(c, r, seed, axes3=None, taper=1.0, n=34, rough=0.07, square=4.5, merge=9.0):
    """A block of rock: a squared ball of chiselled faces. r its half sizes (across, deep, tall); taper: its top's size against
    its foot's; axes3: the three ways it is laid (rows)."""
    V = spread(n, 0.4 + seed); V = V / (np.abs(V) ** square).sum(1, keepdims=True) ** (1 / square); rs = np.random.RandomState(seed)
    V = V * (1 - rs.uniform(0, 2 * rough, (n, 1))); g = 1 + (taper - 1) * (V[:, 2:] + 1) / 2; V = V * np.hstack([g, g, np.ones((n, 1))]) * np.array(r, float)
    if axes3 is not None:
        V = V @ np.array(axes3, float)
    return hull(V + np.array(c, float), merge=merge)


def laid(d, f):
    """The three ways of a block whose length runs along d and whose front looks along f."""
    d, f = unit(*d), np.array(f, float); f = unit(*(f - d * (f @ d))); return np.array([np.cross(f, d), -f, d])


class Strata:
    """Layers of rock through the whole of a figure: where each begins (at), how far it stands out, and the bands of colour that
    follow them. wave(P) is how far the bed has been bent at each place."""

    def __init__(self, low, high, count, seed, bands, wave=0.02, turns=3, scale=1.0):
        rs = np.random.RandomState(seed); e = np.cumsum(rs.uniform(0.6, 1.5, count)); self.at = low + (high - low) * np.r_[0, e] / e[-1]
        self.out, self.tone, self.bands, self.w, self.n, self.k = rs.uniform(-1, 1, count + 2), rs.uniform(-1, 1, count + 2), bands, wave, turns, scale

    def bed(self, P):
        th = np.arctan2(P[:, 0], -P[:, 1]); q = P / self.k
        return P[:, 2] + self.w * (0.6 * np.sin(self.n * th + 0.6) + 0.35 * np.sin((2 * self.n + 1) * th + 5 * q[:, 2]) + 0.4 * np.sin(5.3 * q[:, 0] + 1.3) + 0.25 * np.sin(11 * q[:, 0] + 7 * q[:, 1]))

    def weather(self, P, F, amp=0.008, soft=0.012, keep=None, groove=1.3):
        """The skin worn: hard layers stand proud, the seams between them are eaten in."""
        s = self.bed(P); N = w.relief(P, F, rounds=1)[1]; i = np.searchsorted(self.at, s); o = np.zeros(len(P))
        for j, a in enumerate(self.at):
            o += (self.out[min(j + 1, len(self.out) - 1)] - self.out[j]) * smoothstep(a - soft * 0.6, a + soft * 0.6, s)
        g = np.exp(-((s[:, None] - self.at[None]) / soft) ** 2).max(1); d = N * (1, 1, 0.25); f = smoothstep(0.95, 0.6, np.abs(N[:, 2]))
        a = amp * (0.7 * (o + self.out[0]) - groove * g * (0.55 + 0.45 * noise(P, 0.6 / self.k, 1.0))) * f
        if keep is not None:
            a = a * (1 - keep(P))
        return P + d * a[:, None]

    def colours(self, P, C, keep=None, edge=0.0085, dark=CREASE, rust=RUST, cream=CREAM, seam=0.7):
        s = self.bed(P); i = np.minimum(np.searchsorted(self.at, s), len(self.tone) - 1); t = self.tone[i]; o = 0 if keep is None else keep(P)
        C = mix(C, SANDLT, np.clip(t, 0, 1) * 0.5 * (1 - o)); C = mix(C, SANDDK, np.clip(-t, 0, 1) * 0.45 * (1 - o)); q = s + 0.18 * self.w * noise(P, 2.0 / self.k, 2.0)
        for z, h, kind in self.bands:
            C = mix(C, rust if kind else cream, smoothstep(h + edge, h - edge, np.abs(q - z)) * 0.92 * (1 - o))
        g = np.exp(-((s[:, None] - self.at[None]) / (edge * 0.9)) ** 2).max(1) * smoothstep(-0.25, 0.2, noise(P, 0.55 / self.k, 4.0))
        return mix(C, dark, g * seam * (1 - o))


def rock(P, F, C, size=0.005, strata=None, keep=None, patches=(), light=SANDLT, dark=CREASE, blot=0.4, k=1.0):
    """The colours of a weathered skin: its beds, its hollows dark, its edges worn pale, its blots, and what lichen has taken."""
    h, N = w.relief(P, F); h = h / size
    C = mix(C, SANDDK, smoothstep(0.3, 0.9, noise(P, 0.5 / k, 0.3)) * blot)
    if strata is not None:
        C = strata.colours(P, C, keep)
    C = mix(C, light, smoothstep(0.35, 1.3, h) * 0.65); C = mix(C, light, smoothstep(0.55, 0.95, N[:, 2]) * 0.3)
    C = mix(C, dark, smoothstep(-0.2, -1.0, h) * 0.88)
    return lichen(P, C, patches, k)


def lichen(P, C, patches, k=1.0):
    """Lobed patches of orange lichen: (where, how wide) each, darker at the rim, pitted within."""
    for i, (c, r) in enumerate(patches):
        q = P - np.array(c, float); d = np.linalg.norm(q, axis=1) / r; near = d < 1.9
        if not near.any(): continue
        e = d[near] + 0.5 * noise(P[near], 0.15 / r, 1.7 * i) + 0.12 * noise(P[near], 0.3 / r, i); s = 0.008 * k / r
        A = C[near]; A = mix(A, LICHENDK, smoothstep(1.0 + s, 1.0 - s, e)); A = mix(A, LICHEN, smoothstep(0.86 + s, 0.86 - s, e)); C = C.copy(); C[near] = A
    return C


def on_skin(k, voxel, smooth=2):
    P, F = k._fuse(voxel, smooth); return BVHTree.FromPolygons(P.tolist(), F)


def patches_on(tree, places, far=1.4):
    """Lichen's places met by rays: (from the middle c, the way d, how wide) each."""
    L = []
    for c, d, r in places:
        d = unit(*d); h = tree.ray_cast(Vector(np.array(c, float) + d * far), Vector(-d))
        if h[0] is not None: L.append((np.array(h[0]), r))
    return L


def chiselled(k, wear):
    """The kit's next fused skin worn by wear(P, F) before anything is laid on it; call the function it returns when done."""
    plain = k._fuse
    k._fuse = lambda voxel, smooth: (lambda q: (wear(*q), q[1]))(plain(voxel, smooth))
    def done(): k._fuse = plain
    return done


def stone_eyes(k, places, half, outline, ball, shade, lid, ink, surface=None, line=0.17, lift=0.0045, fierce=(0.05, 0.6), pupil=None, also=None, rim=1.3):
    """Hollow eyes in five states: a ball of paler stone in the dark of its socket, the brow's shadow lying over its top.
    pupil: (u, v, r, its colour, its rim's) for an eye that has one; also(state) lays what else belongs to the face."""
    whole, k.name = k.name, surface or k.name
    E = [(s, m.steady(k, p, n, reach=0.005), n) for s, p, n in places]; k.name = whole; B, D, I, L = srgb(ball), srgb(shade), srgb(ink), srgb(lid)
    def open_(u, v, cut=0.34, tilt=0.42):
        C = np.tile(B, (len(u), 1)); r = np.sqrt(u * u + v * v); C = mix(C, srgb(ball) * 1.18, smoothstep(0.5, 0.0, np.hypot(u - 0.15, v + 0.3)) * 0.8)
        if pupil is not None:
            q = np.hypot(u - pupil[0], (v - pupil[1]) * half[1] / half[0]) / pupil[2]; C = mix(C, pupil[4], smoothstep(1.05, 0.95, q)); C = mix(C, pupil[3], smoothstep(0.68, 0.58, q))
        C = mix(C, D, smoothstep(-0.12, 0.05, v - (cut - 0.42 + tilt * u))); C[v > cut + tilt * u] = I; return mix(C, I, smoothstep(0.8, 0.9, r))
    def lay(state):
        if also is not None: also(state)
        f = eye_look(state, open_, L, I, line=line)
        if state == "Fierce": f = lambda u, v: open_(u, v, *fierce)
        for s, p, n in E:
            o = polygon([(u * s, v) for u, v in (outline if s > 0 else outline[::-1])])
            k.decal(p, n, (half[0] * rim, half[1] * rim * 1.03), ink, eps=lift - 0.002, rings=18, segs=44, outline=o)
            k.decal(p, n, half, lambda u, v, s=s: f(u * s, v), eps=lift, rings=14, segs=48, outline=o)
    k.eye_states(lay, surface=surface)


# ==== Babelith =======================================================================================================================
BEDS = Strata(0.02, 1.08, 13, 81, [(0.115, 0.014, 1), (0.165, 0.016, 0), (0.245, 0.013, 1), (0.3, 0.02, 0), (0.355, 0.012, 1), (0.4, 0.012, 0), (0.665, 0.016, 1), (0.705, 0.017, 0), (0.745, 0.016, 1), (0.785, 0.011, 0)], wave=0.024)
YAW = -6.0


def face_keep(P):
    """Where the face is: the beds run up to it and fade."""
    q = (P - F_.at(0, -0.4, 0.0)) @ F_.M; return smoothstep(1.25, 0.85, np.sqrt((q[:, 0] / 0.255) ** 2 + ((q[:, 2] + 0.0) / 0.175) ** 2)) * (q[:, 1] < 0.2)


F_ = m.Head((0.0, 0.0, 0.735), 0, YAW, 1.0)


def add_body(k):
    n = [0]
    def lay(S, tag, bone="body"):
        for s in S:
            k.add(f"{tag}{n[0]}", s, SAND, bone, surface="shell"); n[0] += 1
    # the cap: one uneven dome, planed, with a heavy rim that turns under
    rs = np.random.RandomState(81); V = spread(150, 0.3); q = []
    for j, (z, r, c) in enumerate(((0.5, 0.42, 14), (0.51, 0.51, 18), (0.555, 0.55, 20), (0.62, 0.555, 20), (0.7, 0.53, 20), (0.79, 0.47, 18), (0.88, 0.395, 16), (0.96, 0.305, 14), (1.03, 0.2, 11), (1.075, 0.1, 7))):
        for i in range(c):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / c + rs.uniform(-0.06, 0.06); lob = 1 + 0.03 * math.sin(3 * a + 0.8) + 0.02 * math.sin(5 * a) - rs.uniform(0, 0.025)
            q.append((math.sin(a) * r * lob + 0.02 * (z - 0.6), -math.cos(a) * r * lob * 0.93, z + rs.uniform(-0.006, 0.006)))
    lay([hull(q, merge=4)], "cap")
    # the stem: waisted, fluted by the wind, flaring to a broken foot
    P = [((0.0, 0.0, z), r, r * 0.92, r * 0.95) for z, r in ((0.0, 0.265), (0.05, 0.255), (0.12, 0.215), (0.2, 0.185), (0.3, 0.17), (0.4, 0.18), (0.48, 0.22), (0.56, 0.3))]
    V, F = m.loft(P, (0, 1, 0), seg=26, sq=2.3); V[:, 2] = np.maximum(V[:, 2], 0.0); lay([(V, F)], "stem")
    for i, a in enumerate(np.radians((-64, -8, 52, 104, 160, 222))):
        o = np.array([math.sin(a), -math.cos(a), 0]); lay([tube([o * 0.225 + (0, 0, 0.05), o * 0.175 + (0, 0, 0.14), o * 0.14 + (0, 0, 0.28), o * 0.155 + (0, 0, 0.42), o * 0.25 + (0, 0, 0.55)], [0.062, 0.056, 0.046, 0.05, 0.06], seg=9, per=4)], "flute")
        V, F = stone(o * 0.225 + (0, 0, 0.05), (0.115, 0.07, 0.055), 300 + i, laid((0, 0, 1), o)); V[:, 2] = np.maximum(V[:, 2], 0.0); lay([(V, F)], "foot")
    # the face
    H = F_
    for s in (1, -1):
        lay([H.put(stone((0.126 * s, -0.365, 0.12), (0.108, 0.1, 0.048), 11 + s, laid((-0.22 * s, 0.12, 1), (0.25 * s, -1, 0.1)), rough=0.05, square=3.4))], "brow")
        lay([H.put(tube([(0.21 * s, -0.375, 0.095), (0.222 * s, -0.395, 0.035), (0.17 * s, -0.445, -0.012), (0.09 * s, -0.475, -0.012)], [0.02, 0.022, 0.022, 0.016], seg=9, per=4))], "bag")
        lay([H.put(tube([(0.06 * s, -0.488, -0.045), (0.15 * s, -0.478, -0.075), (0.235 * s, -0.425, -0.12), (0.252 * s, -0.4, -0.155)], [0.034, 0.034, 0.03, 0.02], seg=9, per=4))], "lip")
    lay([H.put(m.loft([((0, -0.405, 0.085), 0.034, 0.06, 0.03), ((0, -0.465, 0.03), 0.05, 0.06, 0.035), ((0, -0.49, -0.025), 0.078, 0.06, 0.04), ((0, -0.485, -0.07), 0.095, 0.05, 0.034)], (0, 1, 0), seg=18, sq=2.6))], "snout")
    lay([H.put(tube([(0.215, -0.41, -0.185), (0.12, -0.462, -0.155), (0, -0.485, -0.145), (-0.12, -0.462, -0.155), (-0.215, -0.41, -0.185)], [0.03, 0.036, 0.038, 0.036, 0.03], seg=9, per=4))], "low")
    return H


def worn(P, F):
    """The beds stand out and draw in; sockets are sunk under the brows and the mouth cut between the lips."""
    P = BEDS.weather(P, F, amp=0.0085, soft=0.012, keep=lambda q: face_keep(q) * 0.85); L = (P - F_.o) @ F_.M; f = L[:, 1] < -0.25; a = np.abs(L[:, 0]); d = np.zeros(len(P))
    d += 0.05 * smoothstep(1.15, 0.55, np.hypot((a - 0.122) / 0.075, (L[:, 2] - 0.052) / 0.042)) * f
    d += 0.03 * np.exp(-((L[:, 2] - mouth_z(L[:, 0])) / 0.011) ** 2) * smoothstep(0.262, 0.235, a) * f
    P = P + (np.array([0, 1.0, 0]) @ F_.M.T)[None] * d[:, None]; P[:, 2] = np.maximum(P[:, 2], 0.0); return P


def mouth_z(x): return -0.112 - 1.05 * np.abs(x) ** 1.9


def add_arms(k, tree):
    for s, nm in ((1, "R"), (-1, "L")):
        a, e, h = np.array((0.375 * s, -0.045, 0.6)), np.array((0.405 * s, -0.06, 0.42)), np.array((0.395 * s, -0.115, 0.265)); S = []
        S.append(stone((a * 0.55 + e * 0.45), (0.08, 0.08, 0.13), 40 + s, laid(e - a, (0, -1, 0)), n=30)); S.append(stone(e + (0.006 * s, 0, -0.045), (0.098, 0.096, 0.105), 44 + s, laid(h - e, (0, -1, 0)), n=34)); S.append(stone(h + (0, 0, 0.02), (0.078, 0.082, 0.07), 47 + s, laid((0.05 * s, -0.25, -1), (0.2 * s, -1, 0)), n=26))
        for i, (x, y, z, r) in enumerate(((0.056, -0.05, -0.055, 0.041), (0.012, -0.076, -0.07, 0.045), (-0.036, -0.058, -0.055, 0.04))):     # blunt broken fingers and a thumb
            p = h + (x * s, y, z); S.append(stone(p, (r * 0.86, r, 0.052), 50 + i + 4 * s, laid((0, 0.28, 1), (0, -1, 0)), n=20, rough=0.05)); S.append(stone(p + (0, 0.018, -0.05), (r * 0.74, r * 0.8, 0.034), 60 + i + 4 * s, laid((0, -0.35, 1), (0, -1, 0)), n=18, rough=0.05))
        S.append(stone(h + (-0.075 * s, -0.045, 0.0), (0.038, 0.04, 0.06), 70 + s, laid((0.35 * s, 0, 1), (0, -1, 0)), n=18, rough=0.05))
        P, F = w.whole(m.melt(k, S, 0.0092, 1)); P = BEDS.weather(P, F, amp=0.006, soft=0.012)
        T = BVHTree.FromPolygons(P.tolist(), F); L = patches_on(T, [(e, (0.6 * s, -1, 0.3), 0.035), (e + (0, 0, -0.06), (1 * s, -0.4, 0), 0.028), (e, (0.3 * s, 1, 0.2), 0.036), (h, (0.8 * s, 0.7, 0), 0.026)], far=0.3)
        m.tint(k, f"armskin{nm}", (P, F), rock(P, F, np.tile(srgb(SAND), (len(P), 1)), size=0.004, strata=BEDS, patches=L), f"arm{nm}", surface="shell")


SPOTS = [((0, 0, 0.62), d, r) for d, r in (((0.75, -0.62, 0.95), 0.085), ((0.25, -0.55, 1.05), 0.07), ((-0.35, -0.5, 1.2), 0.062), ((0.9, -0.5, 0.35), 0.062), ((1, -0.12, 0.55), 0.08), ((0.95, -0.35, 0.02), 0.075), ((0.55, -0.85, 0.72), 0.045), ((-0.8, -0.6, 0.45), 0.062), ((-0.95, -0.35, 0.05), 0.066), ((-0.6, -0.8, 0.82), 0.036),
         ((0.5, -1, -0.04), 0.06), ((-0.45, -1, -0.02), 0.042), ((0.05, -0.2, 1), 0.05), ((0.55, 0.8, 0.8), 0.088), ((-0.15, 1, 0.55), 0.07), ((-0.65, 0.75, 0.75), 0.082), ((0.85, 0.55, 0.25), 0.07), ((0.2, 0.95, 1.4), 0.06), ((-0.9, 0.45, 0.1), 0.06), ((-0.4, 1, 0.05), 0.075), ((0.35, 1, 0.1), 0.05), ((0.85, -0.55, 0.62), 0.03), ((0.6, -0.62, 1.3), 0.03))] + \
        [((0, 0, z), d, r) for z, d, r in ((0.07, (0.75, -0.65, 0), 0.055), (0.07, (-0.35, -1, 0), 0.05), (0.09, (1, 0.4, 0), 0.055), (0.07, (0.2, 1, 0), 0.055), (0.08, (-0.8, 0.6, 0), 0.055), (0.2, (0.5, 1, 0), 0.03), (0.06, (0.15, -1, 0), 0.028))]


def babelith(src, out):
    k = Kit(src, coat="shell")
    H = add_body(k); tree = on_skin(k, 0.013); L = patches_on(tree, SPOTS); add_arms(k, tree); done = chiselled(k, worn)
    def skin(P, C):
        C = rock(P, k.surfaces[k.name][1], C, size=0.0062, strata=BEDS, keep=face_keep, patches=L); Q = (P - H.o) @ H.M; f = Q[:, 1] < -0.25; a = np.abs(Q[:, 0])
        C = mix(C, CREASE, smoothstep(1.2, 0.75, np.hypot((a - 0.122) / 0.08, (Q[:, 2] - 0.05) / 0.044)) * f * 0.85)
        C = mix(C, "#2B231D", np.exp(-((Q[:, 2] - mouth_z(Q[:, 0])) / 0.0135) ** 2) * smoothstep(0.262, 0.245, a) * f * 0.95)
        C = mix(C, CREASE, smoothstep(0.014, 0.002, np.abs(Q[:, 0] - 0.0)) * ((Q[:, 2] > 0.075) & (Q[:, 2] < 0.15)) * f * 0.8)
        return mix(C, SANDDK, smoothstep(0.56, 0.5, P[:, 2]) * smoothstep(0.2, 0.3, np.hypot(P[:, 0], P[:, 1])) * 0.6)
    m.build(k, skin, voxel=0.0112, smooth=2, band=0.008, wband=0.03); done()
    stone_eyes(k, [(s, H.at(0.122 * s, -0.4, 0.05), H.way(0.28 * s, -1, 0.02)) for s in (1, -1)], (0.071, 0.042), [(-0.95, -0.3), (-0.55, -0.8), (0.1, -0.98), (0.75, -0.65), (1.0, 0.05), (0.75, 0.6), (0.1, 0.62), (-0.55, 0.4)], "#A49A82", "#5E5548", "#8E8470", "#2A221C", rim=1.16)
    k.export(out)


if __name__ == "__main__":
    babelith(*args())
