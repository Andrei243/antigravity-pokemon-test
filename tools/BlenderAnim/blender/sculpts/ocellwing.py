# Ocellwing (No. 2284 of our own, grown from Masquerain) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ocellwing.py -- <the export's Ocellwing.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2284-Ocellwing.jpg) and its three views: Masquerain grown into a royal
# blue moth. The false eyes that were its antennae's have spread over the whole of it: six broad wings, a third pair where
# Masquerain had two, each with a great eyespot of navy, ice, cyan and black that shows on both its faces; two antennae
# like a peacock's feathers, each ending in an eye of its own; a round blue head with dark shining eyes in a deep pale
# ruff, a ringed abdomen that hangs and curls forward with pale fur down its sides, six small dark furred legs folded on
# the breast. It hovers, as its export does.
# Joints: body (0, 0, 0.247), head (0, -0.05, 0.267), ear (0.03, -0.06, 0.317), wing (0.04, -0.01, 0.217), wing.001 (0.04, 0.03,
# 0.217), wing.002 (0.04, 0.02, 0.227): the upper, the middle and the lower wings.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, srgb, smoothstep, unit, spline, on_ell, eye_look, torus, outward, sibling, args

Bird = sibling("glacirune").Bird                    # a loose piece with a colour a point
cutout = sibling("totemsight").cutout
steady = sibling("tripluma").steady
lock = sibling("lancerow").lock

BLUE, DEEP, EDGE, VEIN = "#2C52B2", "#213B8C", "#6F97D2", "#1C3078"
NAVY, ICE, CYAN, BLACK = "#0A1250", "#C4F6FC", "#17BFE6", "#07080F"
FUR, FUR2, LEG, LEG2, GROOVE = "#B9D2E8", "#8FAFD0", "#27325C", "#1D2547", "#1B2F78"
BARB, SHAFT, EYE = "#5C78A8", "#2C3E70", "#1E1F38"

HC, HR = np.array([0, -0.062, 0.334]), np.array([0.048, 0.045, 0.046])
RC, RR = np.array([0, -0.014, 0.31]), np.array([0.07, 0.056, 0.058])

# ---- the wings, in the drawing's own pixels: out from the shoulder, and up from the head's middle --------------------------
SX, SZ, Z0 = 0.000545, 0.00059, 0.314
EX, UP = unit(0.985, 0.17, 0), np.array([0, 0, 1.0])
FRONT = np.cross(EX, UP)
ROOT = np.array([0.022, 0.018, 0.0])
OUT = lambda pts, ox: [(ox - x, 470 - y) for x, y in pts]
UPPER = OUT([(604, 476), (552, 440), (500, 372), (430, 285), (340, 197), (250, 137), (175, 110), (128, 108), (109, 132), (115, 185), (140, 240), (162, 285), (178, 330), (192, 368), (212, 388), (300, 397), (420, 422), (535, 482), (590, 510)], 552)
MIDDLE = OUT([(597, 520), (545, 490), (470, 445), (380, 412), (280, 396), (180, 393), (100, 404), (66, 422), (61, 447), (82, 490), (120, 535), (155, 575), (192, 604), (235, 612), (275, 598), (345, 560), (440, 530), (540, 532), (590, 545)], 545)
LOWER = OUT([(572, 530), (520, 521), (440, 532), (350, 552), (290, 582), (240, 627), (206, 680), (190, 730), (200, 772), (232, 807), (280, 831), (330, 834), (374, 814), (408, 768), (430, 700), (452, 640), (482, 595), (520, 568), (566, 562)], 520)
WINGS = (("upper", "wing{s}", UPPER, 6, OUT([(258, 238)], 552)[0], 76, -0.013, (((520, 440), (330, 370), (195, 355)), ((520, 440), (380, 330), (175, 305))), 552),
         ("middle", "wing{s}.001", MIDDLE, 6, OUT([(200, 472)], 545)[0], 68, 0.0, (((520, 510), (350, 520), (185, 572)), ((520, 505), (420, 505), (260, 560))), 545),
         ("lower", "wing{s}.002", LOWER, 6, OUT([(298, 717)], 520)[0], 64, 0.013, (((500, 545), (370, 610), (232, 700)), ((500, 550), (410, 640), (372, 790)), ((500, 550), (380, 640), (300, 815))), 520))


def add_wings(b):
    k = b.k
    for name, bone, outline, lead, spot, r, off, veins, ox in WINGS:
        at = lambda u, v, lift=0.0, off=off: ROOT + np.outer(np.atleast_1d(u) * SX, EX) + np.outer(np.atleast_1d(v) * SZ + Z0, UP) + np.outer(np.atleast_1d(off + lift), FRONT)
        q = spline([(x, y, 0.0) for x, y in outline], per=4, closed=True)[:, :2]
        # the plate, deeper blue toward its root and its trailing edge
        V, F = cutout(lambda u, v, lift: at(u, v, lift), q, 0.0045, sunk=0.009, fine=30.0)
        a, z = (V - ROOT) @ EX / SX, ((V - ROOT) @ UP - Z0) / SZ
        line = q[:4 * lead + 9]                                                       # its leading edge
        away = np.sqrt(((np.stack([a, z], 1)[:, None] - line[None]) ** 2).sum(2)).min(1)
        t = np.clip(0.95 * smoothstep(150, 20, a) + 0.8 * smoothstep(120, 260, away), 0, 1)[:, None]
        b.add(name, (V, F), None, bone, tint=srgb(BLUE) * (1 - t) + srgb(DEEP) * t, fuse=False, mirror=True, surface="leaf")
        # the pale edge along the front of it, narrowing to the tip
        T = np.gradient(line, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([T[:, 1], -T[:, 0]], 1)
        if ((line + N * 8).mean(0) - q.mean(0)) @ (line.mean(0) - q.mean(0)) > (line.mean(0) - q.mean(0)) @ (line.mean(0) - q.mean(0)):
            N = -N                                                                     # into the wing
        w = 20 * np.interp(np.linspace(0, 1, len(line)), [0, 0.12, 0.6, 1], [0.7, 1.0, 0.75, 0.06])[:, None]
        k.add(name + "edge", outward(cutout(lambda u, v, lift: at(u, v, lift), np.vstack([line - N * 2.5, (line + N * w)[::-1]]), 0.0068, sunk=0.0136, fine=60.0)), EDGE, bone, fuse=False, mirror=True, surface="leaf")
        for i, V3 in enumerate(veins):
            L = spline([(ox - x, 470 - y, 0.0) for x, y in V3], n=9)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
            h = np.linspace(4.2, 1.4, 9)[:, None]
            k.add(f"{name}vein{i}", slab(np.vstack([L + N * h, (L - N * h)[::-1]]) * (SX, SZ) + (0, Z0), ROOT + FRONT * off, EX, UP, 0.0108), VEIN, bone, fuse=False, mirror=True, surface="leaf")
        # the eye: each round standing a little prouder than the one it lies in, on both faces
        c = np.array(spot, float)
        for i, (g, dx, colour) in enumerate(((1.0, 0, NAVY), (0.745, -0.02, ICE), (0.63, 0.0, CYAN), (0.42, 0.05, BLACK))):
            ring = [(c[0] + r * dx + r * g * 1.04 * math.cos(h), c[1] + r * g * math.sin(h)) for h in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
            k.add(f"{name}spot{i}", slab(np.array(ring) * (SX, SZ) + (0, Z0), ROOT + FRONT * off, EX, UP, 0.0128 + 0.0026 * i), colour, bone, fuse=False, mirror=True, surface="leaf")


def add_antennae(b):
    """Two peacock's feathers: a bowed shaft, a comb of barbs down each side, an eye at the end; they lean out and forward."""
    k = b.k
    ex, ez = unit(0.97, -0.05, 0.0), unit(0.02, -0.1, 1)
    n = np.cross(ex, ez); o = HC + np.array([0.014, -0.012, 0.038])
    L = spline([(0, 0, 0), (0.007, 0.032, 0), (0.021, 0.07, 0), (0.041, 0.107, 0)], n=41)[:, :2]
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([T[:, 1], -T[:, 0]], 1)
    for s, side in ((1, "out"), (-1, "in")):
        m = 10
        for i in range(m):                                                          # each barb a plate of its own, running into the next at its root
            j = int(40 * (0.1 + 0.8 * i / m)); w = 0.032 * np.interp(i / (m - 1), [0, 0.35, 0.8, 1], [0.4, 0.82, 1.0, 0.9])
            p, d, e = L[j], T[j], N[j] * s
            k.add(f"barb{side}{i}", slab(np.array([p - d * 0.006, p + e * w * 0.6 - d * 0.0005, p + e * w + d * 0.0135, p + e * w * 0.55 + d * 0.0095, p + d * 0.0065]), o, ex, ez, 0.0075), BARB, "ear{s}", fuse=False, mirror=True, surface="hair")
    k.add("shaft", outward(tube([o + ex * p[0] + ez * p[1] for p in L[::8]], [0.006, 0.0055, 0.005, 0.0045, 0.0045, 0.0045], seg=8, per=3)), SHAFT, "ear{s}", fuse=False, mirror=True, surface="hair")
    c, R = L[-1] + T[-1] * 0.021, 0.0365
    a0 = math.atan2(-T[-1][1], -T[-1][0])                                              # the drop's point runs down on to the shaft
    for i, (g, colour) in enumerate(((1.0, EDGE), (0.83, BLUE), (0.72, NAVY), (0.53, CYAN), (0.29, NAVY))):
        ring = []
        for h in np.linspace(0, 2 * math.pi, 44, endpoint=False):
            u = abs((h - a0 + math.pi) % (2 * math.pi) - math.pi); r = R * g * (1 + (0.55 * max(0.0, 1 - u / 0.6) ** 1.5 if i < 2 else 0.0))
            ring.append((c[0] + r * math.cos(h), c[1] + r * math.sin(h) * 1.08))
        k.add(f"disc{i}", slab(ring, o, ex, ez, 0.0085 + 0.0026 * i), colour, "ear{s}", fuse=False, mirror=True, surface="leaf")


# ---- the body ---------------------------------------------------------------------------------------------------------------------
SPINE = [(0, 0.012, 0.242), (0, 0.033, 0.2), (0, 0.036, 0.154), (0, 0.016, 0.112), (0, -0.01, 0.087)]
GIRTH = [0.044, 0.049, 0.0465, 0.037, 0.022]


def add_body(b):
    k = b.k
    k.add("thorax", ell((0, 0.0, 0.262), (0.053, 0.049, 0.055)), BLUE, "body")
    k.add("abdomen", tube(SPINE, GIRTH, seg=22), BLUE, "body")
    k.add("ruff", ell(RC, RR), FUR, "head")
    k.add("bib", ell((0, -0.044, 0.28), (0.046, 0.034, 0.042)), FUR, "head")
    k.add("head", ell(HC, HR), BLUE, "head")
    # the rings of the abdomen, cut dark across it
    S = spline(SPINE, n=61); T = np.gradient(S, axis=0); R = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 5), GIRTH)
    for i, f in enumerate((0.24, 0.42, 0.6, 0.77)):
        j = int(f * 60); k.add(f"groove{i}", torus(S[j], T[j], R[j] - (0.0012 if i < 2 else 0.0), 0.0029, seg=36, rseg=6), GROOVE, "body", fuse=False)
    k.paint(lambda P: 0.75 * smoothstep(0.012, 0.03, P[:, 1]) * (P[:, 2] > 0.25), "#263B7E", on=["thorax"])
    # the ruff: locks lying down and out all round, longest at the breast where they run to a point
    n = 0
    for r, (up, count, L, w, lean) in enumerate(((2.4, 7, 0.055, 0.046, 1.3), (0.95, 9, 0.05, 0.04, 0.9), (0.35, 13, 0.052, 0.038, 0.62), (-0.2, 13, 0.05, 0.037, 0.4), (-0.7, 11, 0.044, 0.035, 0.22))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (r % 2) + 0.16 * math.sin(3.7 * i + r)) / count
            if r < 3 and math.cos(a) > (0.1 if r == 0 else 0.45):                                                 # the face stands here
                continue
            p, nr = on_ell(RC, RR, (math.sin(a), -math.cos(a), up)); flat = unit(nr[0], nr[1], 0)
            k.add(f"ruff{n}", lock(p - nr * 0.01, flat * lean + (0, 0, -1), L * (1 + 0.18 * math.sin(2.3 * i + r)), w, 0.02, up=nr, flick=0.16), (FUR, FUR, FUR2)[(i + r) % 3], "head", fuse=False); n += 1
    for i, (x, z, L) in enumerate(((0.0, 0.294, 0.052), (0.024, 0.302, 0.046), (-0.024, 0.302, 0.046), (0.045, 0.312, 0.042), (-0.045, 0.312, 0.042), (0.013, 0.314, 0.04), (-0.013, 0.314, 0.04))):
        k.add(f"bib{i}", lock((x, -0.07 + 6 * x * x, z - 0.023), (x * 2.5, 0.12, -1), L, 0.032, 0.018, up=(x * 6, -1, 0), flick=0.12), (FUR, "#C9DEF0", FUR2)[(i + 1) // 2 % 3], "head", fuse=False)
    # pale fur down both sides of the abdomen, from under the wings round to its tip
    S2 = spline(SPINE, n=11); G = np.interp(np.linspace(0, 1, 11), np.linspace(0, 1, 5), GIRTH); T2 = np.gradient(S2, axis=0); T2 /= np.linalg.norm(T2, axis=1, keepdims=True)
    for i in range(1, 11):
        for j, (q, c) in enumerate(((0.0, FUR), (0.5, FUR2 if i % 2 else FUR))):               # at the side, and a little behind it
            o = unit(math.cos(q), math.sin(q) * abs(T2[i][2]), math.sin(q) * T2[i][1] * -1.0 * np.sign(-T2[i][2]) * -1)
            k.add(f"flank{i}{j}", lock(S2[i] + o * (G[i] * 0.86) - T2[i] * 0.012, T2[i] + o * 0.42, 0.046 * (1 - 0.02 * i), 0.034, 0.022, up=o, flick=0.12), c, "body", fuse=False, mirror=True)
    for i, x in enumerate((-0.014, 0.0, 0.014)):
        k.add(f"tip{i}", lock((x, 0.0, 0.082), (x * 20, -0.75, -0.55), 0.034, 0.024, 0.016, up=(0, 0.6, -1), flick=0.05), (FUR2, FUR, FUR2)[i], "body", fuse=False)
    # three pairs of legs folded on the breast, the lowest reaching down over the abdomen
    for i, P in enumerate((((0.036, -0.03, 0.29), (0.056, -0.064, 0.272), (0.037, -0.09, 0.257), (0.022, -0.092, 0.246)), ((0.04, -0.022, 0.265), (0.061, -0.056, 0.238), (0.043, -0.08, 0.213), (0.029, -0.08, 0.202)),
                           ((0.038, -0.008, 0.243), (0.06, -0.038, 0.207), (0.05, -0.056, 0.175), (0.044, -0.052, 0.157)))):
        P = [np.array(p) - (0, 0, 0.018) for p in P]
        k.add(f"leg{i}", outward(tube(P, [0.0115, 0.0115, 0.0098, 0.0035], seg=9, per=4)), LEG, "body", fuse=False, mirror=True, surface="fur")
        for j, f in enumerate((0.36, 0.6)):                                               # tufted at the knee and the shin
            c = np.array(P[1]) * (1 - (f - 0.33) * 3) + np.array(P[2]) * (f - 0.33) * 3
            k.add(f"legfur{i}{j}", lock(c + (0.002, 0.002, 0.004), (0.35, 0.25 - 0.3 * j, -1), 0.026, 0.02, 0.013, up=(1, 0.3, 0.2), flick=0.12), LEG2, "body", fuse=False, mirror=True)


def look(u, v):
    r = np.hypot(u, v)
    C = srgb("#3A3A64") * np.clip(0.9 - r - 0.5 * v, 0, 1)[:, None] + srgb(EYE) * (1 - np.clip(0.9 - r - 0.5 * v, 0, 1))[:, None]
    C[np.hypot((u + 0.2) / 0.27, (v - 0.42) / 0.23) < 1] = srgb("#D9DEF2")
    C[np.hypot((u - 0.34) / 0.13, (v + 0.44) / 0.13) < 1] = srgb("#8C90B8")
    return C


def ease_wings(kit, share=0.58):
    """The clips beat a hoverer's wings so far that these broad ones left the game's cell: each follows its bone in this
    share and the body for the rest, a whole wing alike, so no wing bends."""
    ob = kit.ob; body = ob.vertex_groups["body"]; wings = {g.index: g for g in ob.vertex_groups if g.name.startswith("wing")}
    for v in ob.data.vertices:
        w = {q.group: q.weight for q in v.groups}; mine = [i for i in w if i in wings and w[i] > 0]
        if mine:
            body.add([v.index], w.get(body.index, 0.0) + sum(w[i] for i in mine) * (1 - share), "REPLACE")
            for i in mine:
                wings[i].add([v.index], w[i] * share, "REPLACE")


def ocellwing(src, out):
    k = Kit(src, coat="fur")
    b = Bird(k)
    add_body(b)
    add_wings(b)
    add_antennae(b)
    b.build(voxel=0.0042, smooth=4, band=0.004, wband=0.03)
    ease_wings(k)
    n = unit(0.68, -0.73, 0.06)
    p = on_ell(HC, HR, unit(0.66, -0.75, 0.1))[0]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0018), n * (s, 1, 1)) for s in (1, -1)]
    def eyes(state):
        f = eye_look(state, look, srgb(BLUE), srgb("#0E1230"), line=0.18)
        for s, (q, m) in zip((1, -1), E):
            k.decal(q, m, (0.0195, 0.0235), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.003, rings=40, segs=128, surface="shell" if state in ("Open", "Fierce") else None)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    ocellwing(*args())
