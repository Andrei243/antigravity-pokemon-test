# Abyssolux (No. 2171 of our own, grown from Lanturn) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/abyssolux.py -- <the export's Abyssolux.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2171-Abyssolux.jpg): Lanturn gone down where no light comes: long and
# navy, pale along the belly, a great head that is mostly mouth, its pale lower jaw thrust out under rows of needle
# teeth; black eyes with a cold light in them; three lights on stalks, yellow in a drop of pale blue, two from the crown
# and a small one from the brow; rows of small lights, yellow over blue, along its flanks; tall torn fins with streaks of
# light in them. Its long rear half swings to its right (+X) and curls down and forward under it, and runs out into a great
# ribbon of a fin: the curl lies across the picture, so that both of the game's cameras see it broad.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, smoothstep, tri, unit, spline, sheet, polygon, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
fin = sibling("typhonarch").fin
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

NAVY, NAVY2, BELLY, BELLY2, MAW = "#20406C", "#17305A", "#D7F1F6", "#8FC2D2", "#1A2C40"
FINS = ("#24466F", "#3A6485", "#5A8CA8", "#86BDD0")
TOOTH, YELLOW, CYAN, LIME, INK = "#F2F8F6", "#FFF58A", "#8CF4F2", "#D9FB8E", "#0B1626"

# the plane the tail curls in: across the picture from the front, up, and toward the front camera, about the curl's farthest place
O, ACROSS, NEAR = np.array([0.195, 0.315, 0.085]), np.array([0.8525, 0.5227, 0]), np.array([0.5227, -0.8525, 0])


def curl_at(e, z, n=0.0):
    return O + ACROSS * e + np.array([0, 0, z]) + NEAR * n


# the body's middle line, from the back of the skull over the back, down and round under it to the tip of the tail
LINE = [(0, -0.2, 0.232), (0, -0.09, 0.247), (0.006, 0.02, 0.26), (0.032, 0.125, 0.262), (0.088, 0.22, 0.236), (0.152, 0.288, 0.172), curl_at(0, 0), curl_at(-0.014, -0.092), curl_at(-0.078, -0.168),
        curl_at(-0.168, -0.212), curl_at(-0.262, -0.242)]
SHARE = np.cumsum([0] + [float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(LINE[1:], LINE)]); SHARE = SHARE / SHARE[-1]      # each point's place along it
RAD = [0.124, 0.128, 0.12, 0.107, 0.092, 0.077, 0.063, 0.051, 0.039, 0.026, 0.01]
BONE = ["body", "body", "body", "body", "tail", "tail", "tail", "tail", "tail", "tail"]


class Coil:
    """Places measured along the body's line: how far along it, and how far to its left, up and on from it, in a frame carried
    along the line without a twist, so that up is the back all the way round the curl."""

    def __init__(self, n=641):
        self.C = spline(LINE, n=n); T = np.gradient(self.C, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True)
        x, X = np.array([1.0, 0, 0]), []
        for t in self.T:
            x = x - t * (x @ t); x = x / np.linalg.norm(x); X.append(x)
        self.X = np.array(X); self.U = np.cross(self.X, self.T); self.R = np.interp(np.linspace(0, 1, n), SHARE, RAD); self.memo = None

    def __call__(self, P):
        if self.memo is None or self.memo[0] != len(P):
            j = np.concatenate([((q[:, None] - self.C[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(len(P) // 2000, 1))])
            q = P - self.C[j]; self.memo = (len(P), j / (len(self.C) - 1), np.stack([(q * self.X[j]).sum(1), (q * self.U[j]).sum(1), (q * self.T[j]).sum(1)], 1) / self.R[j][:, None])
        return self.memo[1], self.memo[2]

    def on(self, t, deg, lift=0.0):
        """The place on the skin at t along it, deg round from the back toward +X, and the way out there."""
        j = int(round(t * (len(self.C) - 1))); q = math.radians(deg); d = self.X[j] * math.sin(q) + self.U[j] * math.cos(q)
        return self.C[j] + d * (self.R[j] + lift), d


def add_body(b):
    for i in range(len(BONE)):
        C = spline(LINE, per=6)[6 * i:6 * i + 7]                   # its lengths, each on its bone, along the one smooth line
        b.add(f"trunk{i}", tube(C, np.linspace(RAD[i], RAD[i + 1], 7), seg=24, per=1), NAVY, BONE[i])
    # the head: a long low skull, heavy brows, the lower jaw a pale trough thrust forward
    b.add("skull", ell((0, -0.295, 0.284), (0.122, 0.145, 0.078), rot=(-8, 0, 0)), NAVY, "body")
    b.add("snout", ell((0, -0.4, 0.268), (0.09, 0.088, 0.046), rot=(-12, 0, 0)), NAVY, "body")
    b.add("cheek", ell((0.088, -0.255, 0.225), (0.048, 0.085, 0.085)), NAVY, "body", mirror=True)
    b.add("throat", ell((0, -0.29, 0.148), (0.108, 0.13, 0.046)), BELLY, "body")
    b.add("jawrim", tube([(0.112, -0.26, 0.178), (0.106, -0.36, 0.163), (0.072, -0.44, 0.156), (0, -0.474, 0.156), (-0.072, -0.44, 0.156), (-0.106, -0.36, 0.163), (-0.112, -0.26, 0.178)], [0.026, 0.029, 0.028, 0.0275, 0.028, 0.029, 0.026], seg=16), BELLY, "body")
    b.add("brow", tube([(0.052, -0.405, 0.318), (0.09, -0.365, 0.342), (0.112, -0.305, 0.337), (0.112, -0.255, 0.312)], [0.013, 0.021, 0.021, 0.012], seg=14), NAVY, "body", mirror=True)
    b.add("maw", ell((0, -0.345, 0.2), (0.093, 0.105, 0.042)), MAW, "body", fuse=False, surface="skin")
    b.add("tongue", ell((0, -0.355, 0.181), (0.048, 0.085, 0.014)), "#3C6478", "body", fuse=False, surface="skin")
    along = Coil()
    # the belly: pale, its upper edge a slow wave, on the inner side of the curl, ending in a point before the tail; deeper below
    def belly(P):
        t, q = along(P)
        return inside(q[:, 1] + 0.34 - 0.1 * np.sin(t * 14.0 + 0.6) + 0.75 * smoothstep(0.55, 0.86, t), 0.0075 / np.interp(t, SHARE, RAD)) * (P[:, 1] > -0.28) * (t < 0.88)
    trunks = [f"trunk{i}" for i in range(len(BONE))]
    b.paint(belly, BELLY, on=trunks + ["cheek", "throat"])
    b.paint(lambda P: 0.85 * belly(P) * smoothstep(-0.72, -0.95, along(P)[1][:, 1]), BELLY2, on=trunks)
    b.paint(lambda P: 0.8 * smoothstep(0.128, 0.105, P[:, 2]) * (P[:, 1] < -0.1), BELLY2, on=["throat", "jawrim"])
    # the back darker along its ridge
    b.paint(lambda P: 0.7 * smoothstep(0.55, 0.95, along(P)[1][:, 1]) * (P[:, 1] > -0.2), NAVY2, on=trunks)
    # nostrils
    for s in (1, -1):
        b.k.decal((0.036 * s, -0.452, 0.292), unit(0.4 * s, -1, 0.75), (0.0095, 0.0055), INK, up=(0.5 * s, 0, 1), eps=0.004, rings=4, segs=20)


def add_teeth(b):
    """Needles, few enough to tell apart: two rows that cross in the open mouth, the longest before."""
    def tooth(name, p, d, L, r):
        p, d = np.array(p, float), unit(*d)
        b.add(name, outward(tube([p - d * 0.012, p + d * L * 0.35, p + d * L], [r, r * 0.82, 0.0009], seg=8, per=3)), TOOTH, "body", fuse=False, surface="shell")
    for i, (a, L) in enumerate(((-76, 0.042), (-46, 0.056), (-15, 0.066), (16, 0.056), (46, 0.062), (76, 0.044))):
        q = math.radians(a)
        tooth(f"upper{i}", (0.083 * math.sin(q), -0.365 - 0.1 * math.cos(q), 0.236 + 0.006 * (1 - math.cos(q))), (0.12 * math.sin(q), -0.16 * math.cos(q), -1), L, 0.0128)
    for i, (a, L) in enumerate(((-88, 0.042), (-61, 0.056), (-31, 0.068), (0, 0.058), (31, 0.07), (61, 0.056), (88, 0.042))):
        q = math.radians(a)
        tooth(f"lower{i}", (0.101 * math.sin(q), -0.352 - 0.118 * math.cos(q), 0.176), (0.2 * math.sin(q), -0.12 * math.cos(q), 1), L, 0.0132)


def add_lights(b):
    # three stalks and their drops of light
    for i, (P, r, size) in enumerate((([(0.05, -0.255, 0.335), (0.072, -0.225, 0.42), (0.078, -0.26, 0.492), (0.074, -0.335, 0.522), (0.066, -0.4, 0.498), (0.062, -0.425, 0.468)], 0.0185, 0.034),
                                       ([(-0.052, -0.285, 0.335), (-0.07, -0.275, 0.4), (-0.09, -0.318, 0.452), (-0.108, -0.378, 0.452), (-0.118, -0.42, 0.415), (-0.12, -0.43, 0.385)], 0.0175, 0.034),
                                       ([(0.0, -0.365, 0.315), (0.002, -0.37, 0.355), (0.0, -0.4, 0.382), (-0.004, -0.435, 0.38), (-0.006, -0.452, 0.36)], 0.0135, 0.0265))):
        n = len(P)
        L = spline(P, per=8); s = np.linspace(0, 1, len(L)); V, F = tube(L, np.interp(s, [0, 0.25, 0.8, 1], [r * 1.25, r * 0.85, r * 0.68, r * 0.62]), seg=10, per=1)
        at = np.concatenate([[0, 0], s, [1, 1]]); at = np.concatenate([np.repeat(at, 10), [0, 1]])
        b.add(f"stalk{i}", outward((V, F)), None, "lure", tint=ramp(at, [(0, NAVY), (0.62, NAVY), (0.86, "#5FA9BE"), (1, "#A6E6EE")]), fuse=False)
        d = unit(*(L[-1] - L[-3])); d = unit(*(d + np.array([0, 0, -0.8])))
        g = np.linspace(0, 1, 9); w = 0.36 + (0.9 - 0.36) * (g * g * (3 - 2 * g))                    # a neck that swells into a ball
        prof = [(0, -0.2), (0.34, -0.18)] + [(x, q * 0.95 - 0.1) for x, q in zip(w[:-1], g[:-1])] + [(math.cos(q), 1.286 + math.sin(q)) for q in np.linspace(-0.45, math.pi / 2, 13)[:-1]] + [(0, 2.286)]
        V, F = lathe(L[-1], d, [(x * size, q * size) for x, q in prof], seg=22)
        f = (V - L[-1]) @ d / size
        # the drop is lit from its heart: yellow in its round end, pale blue at its neck
        b.add(f"drop{i}", outward((V, F)), None, "lure", tint=ramp(f, [(0.0, "#A6E6EE"), (0.6, "#B9F3F4"), (1.0, "#F1F8A8"), (1.35, YELLOW), (2.3, "#FFF9B0")]), fuse=False, glow=(0.5, 0.5, 0.2))
    # rows of them along each flank
    coil = Coil()
    for s, nm in ((1, "R"), (-1, "L")):
        n = 0
        for a, t0, t1, m, r0, r1, tones in ((46, 0.035, 0.76, 21, 0.0112, 0.0068, (YELLOW, LIME)), (68, 0.06, 0.7, 19, 0.0098, 0.0062, (CYAN, CYAN)), (88, 0.075, 0.27, 7, 0.0082, 0.0062, (CYAN, CYAN))):
            for i in range(m):
                t = t0 + (t1 - t0) * i / (m - 1); p, _ = coil.on(t, (a - 6 * t) * s, -0.0005)
                r = r0 + (r1 - r0) * t / 0.8
                b.add(f"light{nm}{n}", outward(ell(p, (r, r, r), sub=2)), tones[t > 0.4], BONE[min(int(np.searchsorted(SHARE, t)) - 1, len(BONE) - 1)], fuse=False, glow=tones[t > 0.4])
                n += 1
        for i, (p, r) in enumerate((((0.1165, -0.225, 0.302), 0.0125), ((0.1135, -0.193, 0.317), 0.0085), ((0.1255, -0.192, 0.28), 0.0085))):
            b.add(f"cheeklight{nm}{i}", outward(ell(np.array(p) * (s, 1, 1), (r, r, r), sub=2)), LIME if i == 0 else CYAN, "body", fuse=False, glow=LIME if i == 0 else CYAN)


def streaks(k, name, bone, rays, marks, mirror=False):
    """Streaks of light lying in a fin between two of its rays: (which pair, how far between, from, to, half width, colour)."""
    S = [spline(r, n=33) for r in rays]
    for i, (j, g, t0, t1, w, c) in enumerate(marks):
        L = S[j] + (S[j + 1] - S[j]) * g
        P = [np.array([np.interp(t * 32, np.arange(33), L[:, a]) for a in range(3)]) for t in np.linspace(t0, t1, 5)]
        k.add(f"{name}streak{i}", outward(tube(P, [0.002, w, w * 1.1, w * 0.8, 0.0015], seg=8, per=3)), c, bone, fuse=False, mirror=mirror, glow=c)


def leaf(k, name, bone, rays, marks, thick=0.012, rib=0.0072, n=7):
    """A paired fin: one long leaf hung on its rays, whole to its edge, which is only softly scalloped between them; the
    rays end inside it, so that nothing stands out of it like a finger. marks: its streaks of light."""
    R = [spline(r, n=25) for r in rays]; m = len(R); A = np.stack(R)
    def at(u, v):
        x = np.clip(v, 0, 1) * (m - 1); i = np.minimum(x.astype(int), m - 2); g = x - i; g = g * g * (3 - 2 * g) * 0.5 + g * 0.5
        q = np.clip(u * (1 - 0.07 * np.sin(np.pi * g) ** 1.4), 0, 1) * 24; j = np.minimum(q.astype(int), 23); f = (q - j)[..., None]
        ray = lambda i: A[i, j] * (1 - f) + A[i, j + 1] * f
        return ray(i) * (1 - g[..., None]) + ray(i + 1) * g[..., None]
    U = (0.0, 0.34, 0.62, 0.86, 1.0)
    for c in range(4):
        V, F = outward(sheet(lambda u, v: at(U[c] + (U[c + 1] - U[c]) * u, v), 4, n * (m - 1) + 1, thick * (1 - 0.12 * c)))
        k.add(f"{name}web{c}", (V, F), FINS[c], bone, fuse=False, surface="skin")
    for j, r in enumerate(R):
        P = r[:21:2] if 0 < j < m - 1 else r[::2]
        k.add(f"{name}rib{j}", outward(tube(P, np.linspace(rib, 0.0022, len(P)), seg=6, per=1)), NAVY2, bone, fuse=False, surface="skin")
    streaks(k, name, bone, rays, marks)


def add_fins(k):
    # the tall fin of the back, leaned toward the model's right so that both cameras see its face
    lean = np.array([0.42, 0.0, 1.0])
    R = []
    coil = Coil()
    for t, h, back in ((0.115, 0.215, 0.17), (0.155, 0.19, 0.155), (0.2, 0.155, 0.14), (0.25, 0.12, 0.12), (0.3, 0.085, 0.1), (0.35, 0.05, 0.08)):
        o, _ = coil.on(t, 9, -0.012); d = lean / np.linalg.norm(lean)
        R.append([o, o + d * h * 0.42 + (0, back * 0.2, 0), o + d * h * 0.78 + (0, back * 0.55, 0), o + d * h + (0, back, 0)])
    fin(k, "dorsal", "body", R, cut=0.2, tones=FINS, thick=0.012, rib=0.0088)
    streaks(k, "dorsal", "body", R, ((0, 0.5, 0.5, 0.84, 0.0085, LIME), (0, 0.35, 0.2, 0.42, 0.0078, CYAN), (1, 0.5, 0.52, 0.8, 0.0085, CYAN), (1, 0.6, 0.22, 0.4, 0.0075, LIME), (2, 0.5, 0.4, 0.72, 0.008, LIME), (3, 0.5, 0.4, 0.68, 0.007, CYAN)))
    # the pair behind the jaw: each one long leaf, out and down to a single point, the right one swept back, the left one held
    # out to its side, so that each is seen broad from before and from behind
    marks = ((0, 0.5, 0.5, 0.84, 0.0085, LIME), (0, 0.5, 0.2, 0.42, 0.0078, CYAN), (1, 0.5, 0.4, 0.72, 0.008, CYAN), (2, 0.5, 0.35, 0.62, 0.0072, LIME))
    leaf(k, "breastR", "finR", [[(0.098, -0.168, 0.205), (0.17, -0.125, 0.187), (0.24, -0.066, 0.135), (0.302, 0.0, 0.055)], [(0.098, -0.165, 0.19), (0.155, -0.13, 0.152), (0.2, -0.09, 0.104), (0.236, -0.048, 0.055)],
                                [(0.094, -0.16, 0.175), (0.133, -0.134, 0.13), (0.158, -0.11, 0.097), (0.178, -0.09, 0.068)], [(0.086, -0.155, 0.162), (0.106, -0.142, 0.132), (0.118, -0.13, 0.112), (0.126, -0.122, 0.098)]], marks)
    leaf(k, "breastL", "finL", [[(-0.1, -0.172, 0.2), (-0.17, -0.178, 0.158), (-0.215, -0.17, 0.085), (-0.24, -0.155, -0.012)], [(-0.1, -0.162, 0.186), (-0.148, -0.157, 0.133), (-0.175, -0.147, 0.077), (-0.192, -0.138, 0.024)],
                                [(-0.095, -0.152, 0.172), (-0.126, -0.143, 0.125), (-0.142, -0.135, 0.088), (-0.151, -0.129, 0.06)], [(-0.088, -0.145, 0.16), (-0.106, -0.138, 0.13), (-0.114, -0.133, 0.111), (-0.119, -0.129, 0.097)]], marks)
    # a lesser pair of the same cut under the belly
    marks = ((0, 0.5, 0.4, 0.8, 0.0076, LIME), (1, 0.4, 0.3, 0.62, 0.0066, CYAN))
    leaf(k, "bellyR", "body", [[(0.075, 0.035, 0.17), (0.138, 0.088, 0.135), (0.19, 0.155, 0.055)], [(0.07, 0.042, 0.158), (0.112, 0.08, 0.112), (0.142, 0.115, 0.064)], [(0.06, 0.05, 0.15), (0.08, 0.07, 0.115), (0.092, 0.085, 0.092)]], marks, thick=0.011, rib=0.0064)
    leaf(k, "bellyL", "body", [[(-0.075, 0.035, 0.17), (-0.138, 0.045, 0.125), (-0.165, 0.062, 0.018)], [(-0.07, 0.045, 0.158), (-0.11, 0.055, 0.108), (-0.124, 0.066, 0.05)], [(-0.062, 0.055, 0.15), (-0.082, 0.062, 0.115), (-0.088, 0.068, 0.088)]], marks, thick=0.011, rib=0.0064)
    P = curl_at
    # down the outer side of the curl a long fin like a cape, blown back, and a small one inside it
    R = [[P(-0.075, 0.165), P(-0.01, 0.17, 0.004), P(0.045, 0.145, 0.006), P(0.085, 0.1)], [P(-0.02, 0.115), P(0.045, 0.1, 0.01), P(0.088, 0.045, 0.012), P(0.118, -0.03)], [P(0.03, 0.06), P(0.075, 0.03, 0.01), P(0.108, -0.04, 0.012), P(0.13, -0.135)],
         [P(0.045, 0.0), P(0.078, -0.045, 0.008), P(0.1, -0.115, 0.01), P(0.116, -0.215)], [P(0.04, -0.045), P(0.062, -0.09, 0.006), P(0.074, -0.14, 0.006), P(0.078, -0.185)]]
    fin(k, "cape", "tail", R, cut=0.13, tones=FINS, thick=0.012, rib=0.0078)
    streaks(k, "cape", "tail", R, ((0, 0.5, 0.45, 0.8, 0.0078, CYAN), (1, 0.5, 0.45, 0.84, 0.0085, LIME), (2, 0.5, 0.4, 0.86, 0.0088, LIME), (3, 0.4, 0.4, 0.7, 0.0076, CYAN)))
    R = [[P(-0.045, 0.01), P(-0.085, -0.02, 0.004), P(-0.108, -0.07)], [P(-0.052, -0.03), P(-0.08, -0.06, 0.004), P(-0.09, -0.1)], [P(-0.06, -0.075), P(-0.075, -0.092, 0.002), P(-0.08, -0.115)]]
    fin(k, "inner", "tail", R, cut=0.13, tones=FINS, thick=0.011, rib=0.0068)
    streaks(k, "inner", "tail", R, ((0, 0.5, 0.4, 0.8, 0.007, LIME),))
    # the tail: a great ribbon of a fin along both sides of the last of the body, which runs into it, drawn out to one long point
    R = [[P(-0.035, -0.115), P(-0.075, -0.105, 0.012), P(-0.125, -0.098, 0.018), P(-0.175, -0.108, 0.01)], [P(-0.075, -0.155), P(-0.14, -0.14, 0.014), P(-0.21, -0.125, 0.012), P(-0.29, -0.128, -0.006)],
         [P(-0.12, -0.18), P(-0.2, -0.178, 0.012), P(-0.285, -0.182, 0.004), P(-0.365, -0.212, -0.012)], [P(-0.17, -0.205), P(-0.26, -0.238, 0.012), P(-0.35, -0.29, 0.0), P(-0.44, -0.372, -0.02)],
         [P(-0.13, -0.205), P(-0.2, -0.248, 0.014), P(-0.27, -0.3, 0.012), P(-0.335, -0.345)], [P(-0.085, -0.185), P(-0.135, -0.232, 0.014), P(-0.18, -0.285, 0.014), P(-0.215, -0.33, 0.004)],
         [P(-0.03, -0.14), P(-0.045, -0.195, 0.012), P(-0.062, -0.245, 0.012), P(-0.07, -0.29, 0.004)]]
    fin(k, "sail", "tail", R, cut=0.12, tones=FINS, thick=0.013, rib=0.0085)
    streaks(k, "sail", "tail", R, ((0, 0.5, 0.4, 0.8, 0.0085, CYAN), (1, 0.5, 0.45, 0.85, 0.0092, LIME), (2, 0.35, 0.5, 0.85, 0.0088, CYAN), (3, 0.6, 0.4, 0.78, 0.0092, LIME), (4, 0.5, 0.45, 0.82, 0.0088, CYAN), (5, 0.5, 0.4, 0.78, 0.0085, LIME)))


ROUND = [(math.cos(t), math.sin(t) * (1.0 if math.sin(t) < 0 else 0.82)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]


def look(u, v):
    """Black, a cold light deep in it."""
    c = np.tile(srgb(INK), (len(u), 1))
    r = np.hypot((u + 0.14) / 0.6, (v + 0.02) / 0.66)
    c = c + (srgb("#1F8E98") - c) * np.clip((1.06 - r) / 0.42, 0, 1)[:, None]
    c[r < 0.62] = srgb("#6FEDEB"); c[r < 0.36] = srgb("#F2FFD0")
    return c


def abyssolux(src, out):
    k = Kit(src, coat="scales")
    b = Bird(k)
    add_body(b)
    add_teeth(b)
    add_lights(b)
    add_fins(b)
    p0, n = np.array([0.1, -0.347, 0.293]), unit(0.74, -0.66, 0.06)
    for s in (1, -1):                                                                    # the crescent of light under the eye
        q = [(math.cos(t), math.sin(t)) for t in np.linspace(math.radians(-150), math.radians(8), 18)]
        for i in range(17):
            a, z = np.array(q[i]), np.array(q[i + 1]); w = 0.0048 * math.sin(math.pi * (i + 0.6) / 17.4) + 0.0008
            x = unit(*np.cross((0, 0, 1.0), n * (s, 1, 1))); y = np.cross(n * (s, 1, 1), x)
            at = lambda e: p0 * (s, 1, 1) + (x * e[0] * s + y * e[1]) * 0.0535
            m = (at(a) + at(z)) / 2; d = at(z) - at(a)
            k.decal(m, n * (s, 1, 1), (w, np.linalg.norm(d) * 0.62), "#4FD5DA", up=unit(*d), eps=0.0045, rings=2, segs=12)
    b.build(voxel=0.0068, smooth=4, band=0.007, wband=0.05)
    E = [(steady(k, p0 * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0415, 0.0425), ROUND, look, NAVY, "#0A1322" if state in ("Open", "Fierce") else "#7FEAEA", rimwide=1.1, shut=1.0, line=0.15, rings=30, segs=80))
    k.export(out)


if __name__ == "__main__":
    abyssolux(*args())
