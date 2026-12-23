# Nimbolga (No. 2587 of our own, grown from Emolga) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nimbolga.py -- <the export's Nimbolga.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2587-Nimbolga.jpg): Emolga grown into a kite: a plump white and black
# flying squirrel with tall pointed ears, a black hood peaked between two yellow brows, cheeks swollen into two great
# yellow globes; its yellow skin grown into the two halves of a diamond, panels of yellow and white in a black frame that
# runs from each raised hand to a corner and down to the foot; and behind it, for a tail, small storm clouds strung on
# lightning, that sink, swing out to its right and climb to a larger one. It hovers. Places are in half metres.
# `reweigh` (loose pieces given weights of their own after a build) and `jag` (a string of lightning) are used through
# sibling("nimbolga").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
states = sibling("raitenko").states
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
so = sibling("somnarna")
flap = sibling("muralist").flap
ease = sibling("aurelias").ease

WHITE, SHADE, BLACK, SHEEN = "#F1F1F5", "#C6C8D8", "#2C2C32", "#4A4B55"
YELLOW, GOLD, PALE, PANE = "#FBDB1C", "#D9AE14", "#FBEE7E", "#D9DBE8"
CLOUD, CLOUD2, CLOUD3, SPARK, INK = "#E9EDF5", "#A9B2C6", "#FBFCFE", "#FFF04A", "#17171C"
H, HR = np.array([0, -0.045, 0.742]), np.array([0.128, 0.118, 0.12])


def add_body(b):
    b.add("head", ell(H, HR), WHITE, "head")
    b.add("jowl", ell((0, -0.085, 0.69), (0.092, 0.078, 0.066)), WHITE, "head")
    b.add("chest", ell((0, 0.004, 0.53), (0.128, 0.115, 0.115)), WHITE, "body")
    b.add("trunk", ell((0, 0.004, 0.39), (0.152, 0.138, 0.185)), WHITE, "body")
    b.add("haunch", ell((0.082, 0.008, 0.29), (0.098, 0.112, 0.105)), WHITE, "body", mirror=True)
    b.add("arm", tube([(0.08, 0.0, 0.565), (0.17, -0.004, 0.61), (0.265, -0.008, 0.676), (0.352, -0.012, 0.752)], [0.064, 0.047, 0.036, 0.03]), WHITE, "arm{s}", mirror=True)
    b.add("palm", ell((0.372, -0.014, 0.772), (0.034, 0.026, 0.036), rot=(0, 40, 0)), WHITE, "arm{s}", mirror=True)
    b.add("foot", tube([(0.118, 0.0, 0.215), (0.13, -0.01, 0.165), (0.138, -0.022, 0.13)], [0.044, 0.033, 0.029]), BLACK, "leg{s}", mirror=True)
    # the black of the back and flanks: it leaves a white bib before, and white shoulders
    def coat(P):
        a = np.abs(np.arctan2(P[:, 0], -(P[:, 1] - 0.004))); z = P[:, 2] + 0.008 * np.cos(7 * a)
        w = np.interp(P[:, 2], [0.17, 0.2, 0.225, 0.28, 0.36, 0.44, 0.5, 0.53, 0.56], [0, 0, 0.42, 0.72, 0.84, 0.98, 1.25, 1.7, 3.3])
        return inside(w - a, 0.014) * inside(z - 0.56, 0.008) * inside(np.abs(P[:, 0]) - 0.21, 0.01)
    b.paint(coat, BLACK, on=["trunk", "chest", "haunch", "foot"])
    b.paint(lambda P: 0.75 * smoothstep(0.4, 0.23, P[:, 2]) * (1 - coat(P)), SHADE, on=["trunk", "haunch"])
    b.paint(lambda P: 0.5 * smoothstep(0.06, 0.12, P[:, 1]) * smoothstep(0.35, 0.5, P[:, 2]) * coat(P), SHEEN, on=["trunk", "chest"])
    # the hood, to a peak between the brows
    def hood(P):
        d = P - H; a = np.degrees(np.abs(np.arctan2(d[:, 0], -d[:, 1])))
        zl = np.interp(a, [0, 6, 14, 26, 40, 54, 66, 76, 180], [0.36, 0.5, 0.72, 0.84, 0.8, 0.6, 0.2, -1.6, -1.6]) * HR[2]
        return inside(zl - d[:, 2], 0.0048) * inside(0.632 - P[:, 2] - 0.4 * np.clip(0.03 - P[:, 1], 0, 0.1), 0.006)
    b.paint(hood, BLACK, on=["head", "jowl"])
    b.paint(lambda P: 0.55 * hood(P) * inside(np.hypot((P[:, 0] - 0.02) / 0.06, (P[:, 1] + 0.035) / 0.05) - 1, 0.3) * (P[:, 2] > 0.8), SHEEN, on=["head"])


def add_head(b, tree):
    f = so.Face(tree, (0, -0.16, 0.705), (0, -1, 0.05)); lay = lambda nm, O, c, l, s=0.01: b.add(nm, cutout(f.at, O, l, s, 0.02), c, "head", fuse=False, surface="skin")
    lay("nose", [(-0.0145, 0.028), (0, 0.031), (0.0145, 0.028), (0.009, 0.017), (0, 0.0125), (-0.009, 0.017)], INK, 0.0075, 0.014)
    for i, L in enumerate(([(0, -0.013), (0.012, -0.0235), (0.028, -0.021), (0.044, -0.008), (0.052, 0.004)], [(0, -0.013), (-0.012, -0.0235), (-0.028, -0.021), (-0.044, -0.008), (-0.052, 0.004)])):
        Q = spline([(*p, 0) for p in L], n=14); b.add(f"smile{i}", outward(tube(f.at(Q[:, 0], Q[:, 1], np.full(14, 0.001)), np.interp(np.linspace(0, 1, 14), [0, 0.5, 1], [0.004, 0.005, 0.0036]), seg=6, per=1)), INK, "head", fuse=False, surface="skin")
    for s, sd in ((1, "R"), (-1, "L")):
        g = so.Face(tree, (0.038, -0.14, 0.808), (0.28, -0.88, 0.4), s); b.add("brow" + sd, cutout(g.at, [(x * 0.94 + y * 0.34, y * 0.94 - x * 0.34) for x, y in so.oval(0.0125, 0.0185, n=18)], 0.005, 0.01, 0.02), YELLOW, "head", fuse=False, surface="skin")
        # the cheeks: two charged globes, lit from above
        c = np.array([0.128 * s, -0.082, 0.692]); V, F = ell(c, (0.084, 0.082, 0.084), sub=4); n = (V - c) / 0.084
        t = np.clip(n @ unit(-0.1 * s, -0.45, 0.85) * 0.5 + 0.5, 0, 1); C = ramp(t, [(0, "#C99B12"), (0.3, "#EDC316"), (0.55, YELLOW), (1, "#FFE84A")])
        gleam = smoothstep(0.93, 0.965, n @ unit(-0.12, -0.72, 0.68))[:, None]; C = C * (1 - gleam) + srgb("#FFF9C8") * gleam
        b.add("cheek" + sd, (V, F), None, "head", tint=C, fuse=False, surface="skin")
        # the ears: tall leaves, yellow within
        m = np.array([s, 1, 1.0]); n = np.array([0.5 * s, -0.84, 0.1]); E = [np.array(p) * m for p in ((0.062, -0.03, 0.81), (0.094, -0.022, 0.868), (0.12, -0.012, 0.935), (0.138, -0.004, 1.0))]; across = np.cross(n, E[3] - E[0])
        b.add("ear" + sd, flap(E, [0.042, 0.052, 0.036, 0.0015], 0.018, across), BLACK, "ear" + sd, fuse=False)
        L = [p + unit(*n) * 0.0125 for p in (E[0] * 0.8 + E[1] * 0.2, E[1], E[2], E[2] * 0.25 + E[3] * 0.75)]
        b.add("lining" + sd, flap(L, [0.026, 0.036, 0.0225, 0.0015], 0.0098, across), YELLOW, "ear" + sd, fuse=False, surface="skin")
        for i, (u, l) in enumerate(((-0.022, 0.045), (0.0, 0.056), (0.02, 0.04))):
            p = E[0] + unit(*across) * u * s + unit(*n) * 0.026; d = unit(*(E[2] - E[0])); b.add(f"eartuft{sd}{i}", lick([p - d * 0.012, p + d * l * 0.45, p + d * l], [0.012, 0.0115, 0.0012], n, 0.7), BLACK, "ear" + sd, fuse=False)
    for i, a in enumerate((-20, 14, 48, 82)):                                         # fingers spread, a claw's point to each
        q = math.radians(a); d = np.array([math.sin(q), -0.25, math.cos(q)]); p = np.array([0.374, -0.016, 0.776]); d = unit(*d)
        b.add(f"finger{i}", lick([p, p + d * 0.032, p + d * 0.05, p + d * 0.064], [0.0145, 0.0125, 0.0095, 0.004], (0, 1, 0), 0.95), WHITE, "arm{s}", fuse=False, mirror=True)
        b.add(f"claw{i}", lick([p + d * 0.05, p + d * 0.066, p + d * 0.082 - (0, 0, 0.004)], [0.0088, 0.0072, 0.001], (0, 1, 0), 0.95), BLACK, "arm{s}", fuse=False, mirror=True, surface="shell")
    for i, x in enumerate((-0.016, 0.0, 0.016)):
        b.add(f"toe{i}", ell((0.139 + x, -0.043 + 14 * x * x, 0.118), (0.0105, 0.0155, 0.0125), sub=2), BLACK, "leg{s}", fuse=False, mirror=True)


# --- the kite --------------------------------------------------------------------------------------------------------
KY = 0.022
HAND, CORNER, FOOT, ROOT, HIP, NODE, SIDE = ((0.352, KY - 0.008, 0.748), (0.43, KY + 0.012, 0.452), (0.142, KY, 0.196), (0.1, KY, 0.575), (0.12, KY, 0.3), (0.28, KY + 0.0, 0.468), (0.11, KY, 0.45))


def add_kite(b):
    """Four panes of cloth that meet at a node, sewn with a dark line, in a black frame."""
    A = lambda p: np.array(p, float)
    def pane(name, P, c, c2):
        P = [A(p) for p in P]; m = np.mean(P, 0); n = 5; Vs, Fs = [], []                       # each side split, so that it can bend
        ring = [p + (q - p) * i / n for p, q in zip(P, P[1:] + P[:1]) for i in range(n)]; k = len(ring)
        for h in (0.0065, -0.0065):
            for g in (1.0, 0.6, 0.2):
                Vs += [m + (r - m) * g + (0, h, 0) for r in ring]
        V = np.array(Vs); F = []
        for q in range(2):
            o = q * 3 * k; fl = (lambda f: f) if q else (lambda f: f[::-1])
            F += [fl([o + g * k + j, o + g * k + (j + 1) % k, o + (g + 1) * k + (j + 1) % k, o + (g + 1) * k + j]) for g in range(2) for j in range(k)] + [fl([o + 2 * k + j for j in range(k)])]
        F += [[j, (j + 1) % k, 3 * k + (j + 1) % k, 3 * k + j] for j in range(k)]
        t = np.clip((V[:, 2] - 0.2) / 0.5, 0, 1); b.add(name, outward((V, F)), None, "body", tint=ramp(t, [(0, c2), (1, c)]), fuse=False, mirror=True, surface="cloth")
    pane("kitetop", [ROOT, HAND, NODE], "#FBD91A", "#E3B70F")
    pane("kiteout", [HAND, CORNER, NODE], "#F1F2F8", "#C3C6D6")
    pane("kitelow", [CORNER, FOOT, NODE], "#FFE325", "#F2C616")
    pane("kitein", [NODE, FOOT, HIP], "#FDF29A", "#F6E05A")
    pane("kiteside", [ROOT, NODE, HIP, SIDE], "#E6E8F2", "#CDD0E0")
    for i, (p, q) in enumerate(((HAND, NODE), (CORNER, NODE), (FOOT, NODE), (ROOT, NODE), (HIP, NODE))):
        b.add(f"kiteseam{i}", outward(tube([A(p), (A(p) + A(q)) / 2, A(q)], [0.0084, 0.0088, 0.0084], seg=6, per=3)), "#5A5320" if i != 1 else "#54545C", "body", fuse=False, mirror=True, surface="cloth")
    L = [A(HAND) + (0.002, 0, 0.012), A(HAND) * 0.5 + A(CORNER) * 0.5 + (0.014, 0, 0), A(CORNER) + (0.004, 0, 0.012)]; M = [A(CORNER) + (0.004, 0, -0.012), A(CORNER) * 0.5 + A(FOOT) * 0.5 + (0.004, 0, -0.012), A(FOOT) + (0.004, 0, -0.004)]
    P = L + M; V, F = tube(np.vstack([np.linspace(p, q, 5)[:-1] for p, q in zip(P, P[1:])] + [P[-1]]), np.full(21, 0.0205), seg=10, per=1)
    b.add("kiteframe", outward((V * (1, 1, 1), F)), BLACK, "body", fuse=False, mirror=True, surface="fur")
    pane("kitearm", [(0.06, 0.006, 0.6), (0.06, 0.006, 0.705), (0.15, 0.006, 0.7), (0.352, 0.004, 0.79), (0.35, 0.004, 0.75)], "#34343B", BLACK)          # and black over the arm, from the nape to the hand


def reweigh(b, ob, parts, names, fn):
    """Loose pieces whose names begin so take the weights fn(points) gives in the script's own measures: a table of bones
    ("{s}" for the side a point lies on) and shares. Call it with the parts as they were before the build."""
    at = len(b.k.surfaces[ob.name][0]) if ob.name in b.k.surfaces else 0
    for p in parts:
        if p["fuse"]:
            continue
        n = len(p["V"])
        if p["name"].startswith(names):
            for g in ob.vertex_groups:
                g.remove(list(range(at, at + n)))
            Q = b.back(p["V"])
            for bone, w in fn(Q).items():
                for i in range(n):
                    if w[i] > 0.01:
                        ob.vertex_groups[bone.format(s="R" if Q[i, 0] > 0 else "L")].add([at + i], float(w[i]), "REPLACE")
        at += n


# --- the tail --------------------------------------------------------------------------------------------------------
CLOUDS = [((0.088, 0.2, 0.182), 0.043, 1), ((0.192, 0.255, 0.142), 0.044, 2), ((0.29, 0.285, 0.21), 0.043, 3), ((0.315, 0.29, 0.338), 0.041, 4), ((0.345, 0.295, 0.505), 0.074, 5)]
ACROSS = unit(0.86, 0.51, 0)                                       # the way the tail's clouds lie broad to both cameras


def jag(b, name, p, q, w, bone, colour, seed, thick=0.011, n=5):
    """A length of lightning from p to q: a bent line with hard corners, and a loose spark either side of its middle."""
    rs = np.random.RandomState(seed); p, q = np.array(p, float), np.array(q, float); d = unit(*(q - p)); s = unit(*np.cross(d, unit(-0.51, 0.86, 0))); L = np.linalg.norm(q - p)
    P = [p] + [p + (q - p) * i / n + s * w * (1 if i % 2 else -1) * rs.uniform(0.7, 1.2) for i in range(1, n)] + [q]
    b.add(name, outward(tube(P, np.interp(np.linspace(0, 1, n + 1), [0, 0.5, 1], [thick, thick * 1.15, thick]), seg=6, per=1)), colour, bone, fuse=False, glow=colour)
    for g in (1, -1):
        o = p + (q - p) * (0.45 + 0.12 * g) + s * w * 2.4 * g; R = [o - d * L * 0.18 - s * w * 0.4 * g, o - d * L * 0.03 + s * w * 0.8 * g, o + d * L * 0.02 - s * w * 0.4 * g, o + d * L * 0.18 + s * w * 0.6 * g]
        b.add(f"{name}s{g}", outward(tube(R, [0.0012, thick * 0.55, thick * 0.55, 0.0012], seg=5, per=1)), "#FFF79A", bone, fuse=False, glow="#FFF79A")


def add_tail(b):
    puffs = []; X, Z = ACROSS, np.array([0, 0, 1.0]); Y = unit(-0.51, 0.86, 0)
    for i, (c, r, seed) in enumerate(CLOUDS):
        c = np.array(c); big = i == len(CLOUDS) - 1; tilt = math.radians((-14, 18, -30, 8, 0)[i]); u, v = X * math.cos(tilt) + Z * math.sin(tilt), Z * math.cos(tilt) - X * math.sin(tilt)
        rows = [(0, 0.12, 1.0), (-0.85, -0.12, 0.72), (0.9, -0.1, 0.76), (-0.36, 0.62, 0.66), (0.5, 0.56, 0.62), (-1.45, -0.26, 0.4), (1.5, -0.24, 0.42), (0.1, -0.3, 0.7)] if big else [(0, 0.05, 0.92), (-0.8, -0.1, 0.66), (0.82, 0.05, 0.7), (0.25, 0.62, 0.6), (-0.35, -0.42, 0.52), (1.3, -0.15, 0.36) if i % 2 else (-1.32, 0.02, 0.38)]
        for j, (x, z, g) in enumerate(rows):
            p = c + u * x * r * 0.92 + v * z * r + Y * r * 0.12 * math.sin(j * 2.2 + i); q = r * g; b.add(f"puff{i}_{j}", ell(p, (q, q * 0.92, q * 0.94), sub=3), CLOUD, "tail"); puffs.append((p, q))
        if big:
            b.add("anvil", ell(c - Z * r * 0.32, (r * 1.75, r * 0.62, r * 0.3), rot=(0, 0, 30.7)), CLOUD, "tail")
    P0, R0 = np.array([p for p, _ in puffs]), np.array([q for _, q in puffs]); C0, S0 = np.array([c for c, _, _ in CLOUDS]), np.array([r for _, r, _ in CLOUDS])
    D = lambda P: np.linalg.norm(P[:, None] - P0[None], axis=2) / R0[None]
    def height(P):
        i = (np.linalg.norm(P[:, None] - C0[None], axis=2) / S0[None]).argmin(1); return (P[:, 2] - C0[i, 2]) / S0[i]
    b.paint(lambda P: 0.95 * smoothstep(0.35, -0.75, height(P)), CLOUD2)
    b.paint(lambda P: 0.9 * smoothstep(0.35, 0.95, height(P)), CLOUD3)
    b.paint(lambda P: 0.28 * inside(np.sort(D(P), 1)[:, 1] - np.sort(D(P), 1)[:, 0] - 0.08, 0.14), "#8F9AB2")


def add_string(b):
    P = [np.array((0.012, 0.118, 0.255))] + [np.array(c) for c, _, _ in CLOUDS]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        jag(b, f"bolt{i}", p, q - (0, 0, 0.03 if i == 4 else 0), 0.0145, "tail", SPARK, i + 2, thick=0.013)


def nimbolga(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.5)
    add_body(b); whole = b.skin(0.0098)
    add_head(b, whole); add_kite(b); add_string(b); parts = list(k.parts)
    ob = b.build(voxel=0.0084, smooth=5, band=0.007, wband=0.04)
    # the arms are half the body's, so that the kite keeps its shape; its cloth goes with the hand by how near it lies
    ease(ob, {"arm": 0.45, "tail": 0.7})
    def cloth(P):
        a = 0.45 * np.clip((P[:, 2] - 0.19) / 0.55, 0, 1); return {"arm{s}": a, "body": 1 - a}
    reweigh(b, ob, parts, "kite", cloth)
    add_tail(b); ob = b.build(voxel=0.0125, smooth=4, band=0.01, name="clouds"); ease(ob, {"tail": 0.7})
    a, h = 0.0315, 0.038; E = [so.Face(whole, (0.058, -0.15, 0.752), (0.42, -0.9, 0.12), s) for s in (1, -1)]
    iris = lambda u, v: ramp((v + h) / (2 * h), [(0, "#3A3320"), (0.2, "#2A2622"), (1, INK)])
    moon = [(math.cos(t) * a * 0.66, math.sin(t) * h * 0.74) for t in np.radians(np.linspace(200, 340, 13))] + [(math.cos(t) * a * 0.5, math.sin(t) * h * 0.3 - 0.06 * h) for t in np.radians(np.linspace(340, 200, 11))]
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            g = 1 - 2 * i
            so.eye(b, f, "eye" + sd, state, [(so.oval(a, h), iris, None, 0.004), (moon, "#D8A51C", None, 0.0062), (so.oval(a * 0.4, h * 0.36, (-0.22 * a * g, 0.4 * h), n=16), "#FFFFFF", None, 0.0082), (so.oval(a * 0.14, h * 0.13, (0.36 * a * g, -0.05 * h), n=10), "#FFFFFF", None, 0.0082)],
                   (a, h), INK, brow=(0.3, 0.5), line=0.27, fine=0.022)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    nimbolga(*args())
