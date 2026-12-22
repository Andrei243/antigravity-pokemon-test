# Abyssolux (No. 2171 of our own, grown from Lanturn) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/abyssolux.py -- <the export's Abyssolux.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2171-Abyssolux.jpg): Lanturn gone down where no light comes: long and
# navy, pale along the belly, a great head that is mostly mouth, its pale lower jaw thrust out under rows of needle
# teeth; black eyes with a cold light in them; three lights on stalks, yellow in a drop of pale blue, two from the crown
# and a small one from the brow; rows of small lights, yellow over blue, along its flanks; tall torn fins with streaks of
# light in them. The rear half swings to its right (+X), where both of the game's cameras see it broad.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, smoothstep, tri, unit, spline, frames, polygon, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
fin = sibling("typhonarch").fin
Along = sibling("ermilong").Along
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

NAVY, NAVY2, BELLY, BELLY2, MAW = "#20406C", "#17305A", "#D7F1F6", "#8FC2D2", "#1A2C40"
FINS = ("#24466F", "#3A6485", "#5A8CA8", "#86BDD0")
TOOTH, YELLOW, CYAN, LIME, INK = "#F2F8F6", "#FFF58A", "#8CF4F2", "#D9FB8E", "#0B1626"

# the body's middle line, from the back of the skull to the root of the tail's fin
LINE = [(0, -0.2, 0.232), (0, -0.09, 0.245), (0.003, 0.03, 0.252), (0.006, 0.15, 0.244), (0.021, 0.25, 0.222), (0.045, 0.325, 0.193), (0.075, 0.37, 0.165), (0.102, 0.392, 0.148)]
SHARE = np.cumsum([0] + [float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(LINE[1:], LINE)]); SHARE = SHARE / SHARE[-1]      # each point's place along it
RAD = [0.124, 0.127, 0.116, 0.097, 0.074, 0.054, 0.039, 0.028]
BONE = ["body", "body", "body", "body", "tail", "tail", "tail"]


def add_body(b):
    for i in range(0, 7):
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
    along = Along(LINE)
    R = lambda t: np.interp(t, SHARE, RAD)
    # the belly: pale, its upper edge a slow wave, ending in a point before the tail; deeper below
    def belly(P):
        t, q = along(P); r = R(t)
        return inside(q[:, 2] / r + 0.34 - 0.1 * np.sin(t * 9.0 + 0.6) - 0.5 * smoothstep(0.62, 1.0, t) * -1.0, 0.045) * (P[:, 1] > -0.28) * (np.abs(P[:, 0]) < 0.3)
    trunks = [f"trunk{i}" for i in range(7)]
    b.paint(belly, BELLY, on=trunks + ["cheek", "throat"])
    b.paint(lambda P: 0.85 * belly(P) * smoothstep(-0.72, -0.95, along(P)[1][:, 2] / R(along(P)[0])), BELLY2, on=trunks)
    b.paint(lambda P: 0.8 * smoothstep(0.128, 0.105, P[:, 2]), BELLY2, on=["throat", "jawrim"])
    # the back darker along its ridge
    b.paint(lambda P: 0.7 * smoothstep(0.55, 0.95, along(P)[1][:, 2] / R(along(P)[0])) * (P[:, 1] > -0.2), NAVY2, on=trunks)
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
    C = spline(LINE, n=201); T, _, _ = frames(C); R = np.interp(np.linspace(0, 1, 201), SHARE, RAD)
    for s, nm in ((1, "R"), (-1, "L")):
        n = 0
        for a, t0, t1, m, r0, r1, tones in ((46, 0.055, 0.93, 17, 0.0112, 0.0062, (YELLOW, LIME)), (68, 0.09, 0.9, 16, 0.0098, 0.0055, (CYAN, CYAN)), (88, 0.12, 0.42, 7, 0.0082, 0.0062, (CYAN, CYAN))):
            for i in range(m):
                t = t0 + (t1 - t0) * i / (m - 1); j = int(round(t * 200))
                x = unit(*np.cross(T[j], (0, 0, 1.0))) * s; u = np.cross(x, T[j]) * s; u = u if u[2] > 0 else -u
                q = math.radians(a - 8 * t)
                p = C[j] + (x * math.sin(q) + u * math.cos(q)) * (R[j] - 0.0005)
                r = r0 + (r1 - r0) * t
                b.add(f"light{nm}{n}", outward(ell(p, (r, r, r), sub=2)), tones[t > 0.55], BONE[min(int(np.searchsorted(SHARE, t)) - 1, 6)], fuse=False, glow=tones[t > 0.55])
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


def add_fins(k):
    # the tall fin of the back, leaned toward the model's right so that both cameras see its face
    lean = np.array([0.42, 0.0, 1.0])
    R = []
    for y, h, back in ((-0.085, 0.2, 0.15), (-0.045, 0.172, 0.135), (-0.002, 0.135, 0.12), (0.042, 0.1, 0.105), (0.086, 0.07, 0.09), (0.13, 0.042, 0.075)):
        j = np.interp(y, [p[1] for p in LINE], range(8)); c = np.array([np.interp(j, range(8), [p[a] for p in LINE]) for a in range(3)]); r = np.interp(j, range(8), RAD)
        o = c + np.array([0.16, 0, 0.985]) * (r - 0.012); d = lean / np.linalg.norm(lean)
        R.append([o, o + d * h * 0.42 + (0, back * 0.2, 0), o + d * h * 0.78 + (0, back * 0.55, 0), o + d * h + (0, back, 0)])
    fin(k, "dorsal", "body", R, cut=0.2, tones=FINS, thick=0.012, rib=0.0088)
    streaks(k, "dorsal", "body", R, ((0, 0.5, 0.5, 0.84, 0.0085, LIME), (0, 0.35, 0.2, 0.42, 0.0078, CYAN), (1, 0.5, 0.52, 0.8, 0.0085, CYAN), (1, 0.6, 0.22, 0.4, 0.0075, LIME), (2, 0.5, 0.4, 0.72, 0.008, LIME), (3, 0.5, 0.4, 0.68, 0.007, CYAN)))
    # the pair behind the jaw: long, swept back and down, their faces to the front
    R = [[np.array(p) for p in L] for L in (((0.098, -0.165, 0.2), (0.165, -0.105, 0.175), (0.225, -0.03, 0.135), (0.27, 0.04, 0.085)), ((0.098, -0.16, 0.18), (0.15, -0.1, 0.143), (0.198, -0.035, 0.1), (0.232, 0.02, 0.068)),
                                           ((0.09, -0.152, 0.162), (0.13, -0.1, 0.12), (0.162, -0.048, 0.085), (0.178, -0.01, 0.062)), ((0.078, -0.142, 0.15), (0.105, -0.1, 0.108), (0.118, -0.06, 0.08)))]
    fin(k, "breastfin", "fin{s}", R, cut=0.2, tones=FINS, thick=0.012, rib=0.009, mirror=True)
    streaks(k, "breastfin", "fin{s}", R, ((0, 0.5, 0.5, 0.84, 0.0085, LIME), (0, 0.5, 0.2, 0.42, 0.0078, CYAN), (1, 0.5, 0.42, 0.72, 0.008, CYAN), (2, 0.5, 0.3, 0.6, 0.0072, CYAN)), mirror=True)
    # a lesser pair under the belly
    R = [[np.array(p) for p in L] for L in (((0.06, 0.055, 0.17), (0.105, 0.105, 0.14), (0.138, 0.165, 0.1)), ((0.056, 0.065, 0.16), (0.088, 0.105, 0.12), (0.108, 0.148, 0.08)), ((0.046, 0.07, 0.155), (0.064, 0.1, 0.115), (0.07, 0.125, 0.085)))]
    fin(k, "bellyfin", "body", R, cut=0.2, tones=FINS, thick=0.011, rib=0.0082, mirror=True)
    streaks(k, "bellyfin", "body", R, ((0, 0.5, 0.45, 0.8, 0.0076, LIME),), mirror=True)
    # torn fins along the tail, over it and under it

    R = [[(0.012, 0.2, 0.305), (0.038, 0.255, 0.342), (0.068, 0.32, 0.348)], [(0.024, 0.25, 0.283), (0.055, 0.305, 0.306), (0.092, 0.365, 0.299)], [(0.042, 0.3, 0.254), (0.074, 0.34, 0.269), (0.112, 0.385, 0.255)], [(0.062, 0.34, 0.228), (0.092, 0.37, 0.238), (0.124, 0.398, 0.224)]]
    fin(k, "tailtop", "tail", R, cut=0.24, tones=FINS, thick=0.011, rib=0.0082)
    streaks(k, "tailtop", "tail", R, ((0, 0.5, 0.4, 0.8, 0.0078, LIME), (1, 0.5, 0.4, 0.75, 0.0072, CYAN)))
    R = [[(0.028, 0.25, 0.162), (0.048, 0.262, 0.113), (0.082, 0.268, 0.072)], [(0.048, 0.3, 0.15), (0.074, 0.308, 0.112), (0.108, 0.31, 0.084)], [(0.068, 0.338, 0.142), (0.092, 0.343, 0.117), (0.12, 0.345, 0.1)]]
    fin(k, "taillow", "tail", R, cut=0.24, tones=FINS, thick=0.011, rib=0.0078)
    streaks(k, "taillow", "tail", R, ((0, 0.5, 0.35, 0.75, 0.007, CYAN),))
    # the tail: a great torn sail of two lobes, the lower one long
    o = np.array([0.094, 0.388, 0.15]); X, U, N = unit(0.9, 0.4, 0), np.array([0, 0, 1.0]), unit(0.4, -0.9, 0)
    P = lambda x, z, n=0.0: o + X * x * 0.72 + U * z * 1.05 + N * n
    R = [[P(0, 0.018), P(0.045, 0.075, 0.006), P(0.1, 0.128, 0.004), P(0.175, 0.16)], [P(0.004, 0.012), P(0.07, 0.05, 0.01), P(0.14, 0.078, 0.008), P(0.2, 0.09)], [P(0.006, 0.0), P(0.08, 0.012, 0.012), P(0.15, 0.012, 0.01), P(0.205, 0.012)],
         [P(0.004, -0.008), P(0.08, -0.026, 0.012), P(0.165, -0.052, 0.008), P(0.25, -0.06)], [P(0, -0.016), P(0.06, -0.05, 0.008), P(0.14, -0.084, 0.004), P(0.225, -0.094)]]
    fin(k, "sail", "tail", R, cut=0.2, tones=FINS, thick=0.013, rib=0.0098)
    streaks(k, "sail", "tail", R, ((0, 0.5, 0.5, 0.86, 0.009, LIME), (1, 0.5, 0.35, 0.62, 0.0085, CYAN), (2, 0.5, 0.45, 0.75, 0.0085, CYAN), (3, 0.5, 0.5, 0.88, 0.009, LIME), (3, 0.4, 0.2, 0.42, 0.0078, CYAN)))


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
