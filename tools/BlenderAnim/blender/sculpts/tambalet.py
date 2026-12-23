# Tambalet, the cimbalom tortoise (Carpathia No. 10085), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tambalet.py -- <the export's Tambalet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10085-Tambalet.jpg) and its brief (CP-dex-1-plateau.md, 85): a
# clay-coloured tortoise on four bent, sprawled legs that carries a small cimbalom for a shell: a red trapezoid box, vaulted as
# a back is, with pale strings over two bridges and tuning pins down both its sides. Out of its brow grow two long feelers
# that rise in tall loops and end in felt hammers, the one swung forward past its cheek, the other come down over the strings.
# A teal sound wave runs round one foreleg and up its neck, a yellow one round the other; spirals on its hind legs and cheek.
#
# tambalon.py is this animal grown old (tortoise(..., old=...)): the same frame at 1.5 times the size, with the measures,
# colours and pieces of its own that it hands over. Everything here is in Tambalet's measures. pic() takes a place off the
# picture; the lofts, drawn lines and tinted pieces are minisaur.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from types import SimpleNamespace
from sculptkit import Kit, ell, tube, lathe, srgb, smoothstep, unit, spline, outward, sibling, eye_look, args

y = sibling("minisaur")
m, mix, ramp, loft, tint, tress, met, inked, FRONT, E = y.m, y.mix, y.ramp, y.loft, y.tint, y.tress, y.met, y.inked, y.FRONT, y.E
CAM = unit(0.52, -0.85, 0)

PAL = dict(skin="#C0803F", skinl="#D69A56", skind="#8F5729", belly="#DDA65E", bellyd="#B47C3E", ink="#33201A", mark="#7A421F", teal="#4FA096", yellow="#F0CF62", nail="#E7CE9E",
           top="#A8502C", topl="#C06A3C", topd="#7A331D", side="#7E2F20", sidel="#9C4430", sided="#5A2017", bridge="#6B3A20", bridgel="#9A6236", rail="#D0A04E", raild="#94692C",
           string="#E2DFD6", stringd="#A9A49A", pin="#A7A6A6", pind="#6C6A6C", felt="#CDBDA2", feltd="#9A8870", collar="#6A3A20", white="#F6EFDC", pupil="#2B1D18")

YOUNG = dict(crest=False, claw=1.0, U=0.000907, px=555, py=905, drop=0.045, front=0.284, rear=0.238, long=0.226, edge=0.35, rise=0.052, thick=0.064, strings=7, pins=7,
             body=(0.178, 0.222, 0.098, 0.212), legs=(((0.122, -0.115, 0.2), (0.175, -0.185, 0.145), (0.172, -0.235, 0.06), (0.17, -0.252, 0.0)), ((0.125, 0.115, 0.19), (0.19, 0.16, 0.13), (0.182, 0.16, 0.055), (0.182, 0.148, 0.0))),
             thick_leg=(0.066, 0.063, 0.057, 0.061), head=(-0.022, -0.365, 0.392), size=1.08,
             left=((237, 402), (232, 330), (242, 250), (285, 172), (350, 127), (412, 130), (458, 172), (470, 235), (440, 292), (385, 322), (300, 343), (222, 376), (172, 408)), lham=(128, 434),
             right=((318, 412), (345, 350), (398, 278), (470, 215), (560, 182), (650, 186), (722, 222), (757, 285), (748, 338), (712, 378)), rham=(0.118, -0.07))


def animal(c):
    """The measures as places: pic, the board's top, the head's frame."""
    a = SimpleNamespace(**c)
    a.pic = lambda px, py, d=0.0: E * (px - a.px) * a.U + CAM * d + np.array([0, 0, (a.py - py) * a.U + 0.17 * d - a.drop])
    a.wide = lambda v: a.front + (a.rear - a.front) * (v + 1) / 2                                  # half its width, v from the front (-1) to the back (1)
    a.top = lambda u, v, off=0.0: np.array([u * a.wide(v), v * a.long, a.edge + a.rise * (1 - 0.62 * u * u - 0.38 * v * v) + off])
    a.at = lambda x, yy, z: np.array(a.head) + np.array([x, yy, z], float) * a.size
    return a


# ==== the cimbalom =================================================================================================================
def box(k, name, a, pal, grow=0.0, lift=0.0, thick=None, cols=("top", "topl", "topd", "side", "sidel", "sided")):
    """The vaulted trapezoid box: its top, a rounded rim, its sides."""
    thick = thick or a.thick; O = []; q = 0.86; n = 11
    for (u0, v0), (u1, v1), (cu, cv), s in (((1, -q), (1, q), (q, q), 0), ((q, 1), (-q, 1), (-q, q), 90), ((-1, q), (-1, -q), (-q, -q), 180), ((-q, -1), (q, -1), (q, -q), 270)):
        O += [(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n) for i in range(n + 1)]
        O += [(cu + (1 - q) * math.cos(math.radians(s + t)), cv + (1 - q) * math.sin(math.radians(s + t))) for t in (22.5, 45, 67.5)]
    O = np.array(O) * (1 + grow); N = len(O); V, C, F = [], [], []; T, TL, TD, S, SL, SD = (srgb(pal[c]) for c in cols)
    for r in (0.12, 0.3, 0.48, 0.66, 0.82, 0.915, 0.93, 0.985):
        for u, v in O * r:
            V.append(a.top(u, v, lift)); g = 0.5 + 0.5 * math.sin(v * 31 + 2.2 * math.sin(u * 3.1)); c = T * (1 - 0.45 * g) + TD * 0.1 + TL * 0.35 * g if r < 0.92 else S * 0.4 + TL * 0.6; C.append(c)
    for off, sh, grown in ((-0.004, SL, 1.0), (-0.012, SL * 0.7 + S * 0.3, 1.004), (-thick * 0.5, S, 1.004), (-thick + 0.008, S * 0.4 + SD * 0.6, 1.0), (-thick, SD, 0.985)):
        for u, v in O * grown: V.append(a.top(u, v, lift + off)); C.append(sh * (1.0 if abs(u) < abs(v) else 1.12))
    for u, v in O * 0.5: V.append(a.top(u, v, lift - thick)); C.append(SD)
    R = len(V) // N; V += [a.top(0, 0, lift), a.top(0, 0, lift - thick)]; C += [T, SD]
    F = [[i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j] for i in range(R - 1) for j in range(N)] + [[R * N, (j + 1) % N, j] for j in range(N)] + [[R * N + 1, (R - 1) * N + j, (R - 1) * N + (j + 1) % N] for j in range(N)]
    tint(k, name, outward((np.array(V), F)), np.array(C), "body")


def bar(pts, w, h, up=(0, 0, 1.0)):
    """A long wooden bar with a flat foot and a narrower top along pts, and for each of its points whether it is on top."""
    P = np.array(pts, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); s = np.cross(T, up); s /= np.linalg.norm(s, axis=1, keepdims=True); u = np.array(up, float); n = len(P)
    V = np.vstack([P - s * w - u * 0.006, P + s * w - u * 0.006, P + s * w * 0.72 + u * h, P - s * w * 0.72 + u * h]); F = [[j * n + i, ((j + 1) % 4) * n + i, ((j + 1) % 4) * n + i + 1, j * n + i + 1] for i in range(n - 1) for j in range(4)] + [[3 * n, 2 * n, n, 0], [n - 1, 2 * n - 1, 3 * n - 1, 4 * n - 1]]
    return outward((V, F)), np.array([0] * 2 * n + [1] * 2 * n)


def courses(a):
    """The rows the sounding board is laid in, from the front to the back, and which of them are string: the strings are
    laid into the board and not strung over it, for the game's outline would ink a hole under each."""
    c, pitch = np.linspace(-0.7, 0.7, a.strings), 1.4 / (a.strings - 1); w = 0.145 * pitch; R = [(-0.82, 0)]
    for v in c: R += [(v - w - 0.012, 0), (v - w, 1), (v, 1), (v + w, 1), (v + w + 0.012, 0)]
    return R + [(0.82, 0)]


def play(k, a, pal):
    """The sounding board with its strings, bridges, rails and pins."""
    R = courses(a); us = np.linspace(-0.9, 0.9, 19); n = len(us); V, C = [], []
    for v, on in R:
        for u in us:
            V.append(a.top(u, v, 0.0022 + (0.0016 if on else 0))); g = 0.5 + 0.5 * math.sin(v * 23 + 1.4 * math.sin(u * 4)); wood = srgb(pal["top"]) * (1 - 0.4 * g) + srgb(pal["topl"]) * 0.4 * g
            C.append(srgb(pal["string"]) * (1.0 if abs(u) < 0.62 else 0.9) if on and abs(u) < 0.89 else wood)
    N = len(V); r = len(R); V += [p - (0, 0, 0.008) for p in V]; C += C; F = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(r - 1) for j in range(n - 1)]; F += [[N + q for q in f[::-1]] for f in F]
    rim = [j for j in range(n)] + [i * n + n - 1 for i in range(1, r)] + [(r - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(r - 2, 0, -1)]; F += [[p, q, q + N, p + N][::-1] for p, q in zip(rim, rim[1:] + rim[:1])]
    tint(k, "strings", outward((np.array(V), F)), np.array(C), "body"); S, C = [], []
    for u, w, h, c0, c1 in ((-0.38, 0.0105, 0.0105, "bridge", "bridgel"), (0.36, 0.0105, 0.0105, "bridge", "bridgel"), (-0.8, 0.009, 0.007, "raild", "rail"), (0.8, 0.009, 0.007, "raild", "rail")):
        q = [(v, on) for v, on in R]; s, t = bar([a.top(u, v) for v, _ in q], w, h); S.append(s); o = np.tile([on for _, on in q], 4); C.append(np.where((o > 0)[:, None], srgb(pal["stringd"]), np.where(t[:, None] > 0, srgb(pal[c1]), srgb(pal[c0]))))
    tint(k, "bridges", m.join(S), np.vstack(C), "body"); S, C = [], []
    for s in (1, -1):
        for v in np.linspace(-0.8, 0.8, a.pins):
            p = a.top(0.91 * s, v); d = unit(0.12 * s, 0, 1.0); h = 0.033; V, F = lathe(p - d * 0.004, d, [(0, 0), (0.0088, 0), (0.0088, 0.008), (0.0064, 0.0095), (0.0064, h - 0.003), (0.004, h), (0, h)], seg=8); S.append((V, F)); C.append(mix(np.tile(srgb(pal["pin"]), (len(V), 1)), pal["pind"], smoothstep(0.016, 0.004, (V - p) @ d)))
    tint(k, "pins", m.join(S), np.vstack(C), "body")


# ==== the animal ===================================================================================================================
def add_body(k, a, pal):
    rx, ry, rz, z = a.body
    k.add("trunk", loft([((0, -ry * 0.95, z), rx * 0.62, rz * 0.62, rz * 0.6), ((0, -ry * 0.6, z), rx * 0.93, rz * 0.95, rz * 0.9), ((0, 0, z), rx, rz, rz), ((0, ry * 0.6, z), rx * 0.93, rz * 0.95, rz * 0.92), ((0, ry * 0.95, z), rx * 0.6, rz * 0.62, rz * 0.6)], (0, 0, 1.0), per=4, seg=30), pal["skin"], "body")
    r = a.thick_leg
    for s, B in ((1, "R"), (-1, "L")):
        for leg, bone in zip(a.legs, ("leg", "hind")):
            P = [np.array([s * x, yy, zz]) for x, yy, zz in leg]; P = [P[0], P[1], P[2], P[3] + (0, 0, 0.016)]
            V, F = loft([(p, w, w * 1.02, w * 1.02) for p, w in zip(P, r)], (0, -1.0, 0.2), per=5, seg=20); V[:, 2] = np.maximum(V[:, 2], 0.0); k.add(f"{bone}{B}", (V, F), pal["skin"], f"{bone}{B}")
            V, F = ell(P[3] + (0, -0.012, 0.004), (r[3] * 1.06, r[3] * 1.12, 0.03)); V[:, 2] = np.maximum(V[:, 2], 0.0); k.add(f"foot{bone}{s}", (V, F), pal["skin"], f"{bone}{B}")
            N = []
            for t in (-38, 0, 38):
                q = math.radians(t + (12 * s if bone == "leg" else 20 * s)); d = np.array([math.sin(q), -math.cos(q), 0]); c = P[3] + (0, -0.012, 0) + d * r[3] * 1.08; V, F = ell((0, 0, 0), (0.0155 * a.claw, 0.026 * a.claw, 0.019 * a.claw), sub=2); V[:, [0, 2]] *= 1 - 0.55 * smoothstep(0.0, -0.026 * a.claw, V[:, 1:2]); V = V @ np.array([[math.cos(q), math.sin(q), 0], [-math.sin(q), math.cos(q), 0], [0, 0, 1.0]]) + c; V[:, 2] = np.maximum(V[:, 2] - c[2] + 0.015 * a.claw, 0.0); N.append((V, F))
            k.add(f"nails{bone}{s}", m.join(N), pal["nail"], f"{bone}{B}", fuse=False)
    k.add("tail", tube([(0.0, ry * 0.8, z - 0.015), (0.015, ry * 1.12, z - 0.03), (0.04, ry * 1.4, z - 0.02), (0.075, ry * 1.55, z + 0.02)], [0.056, 0.045, 0.028, 0.005], seg=14, per=5), pal["skin"], "tail")
    # neck and head
    h = np.array(a.head); g = a.size
    k.add("neck", loft([((0, -ry * 0.62, z + 0.015), 0.083, 0.083, 0.083), ((h[0] * 0.3, -ry * 1.12, z + 0.045), 0.074 * g, 0.074 * g, 0.074 * g), ((h[0] * 0.8, h[1] * 0.92, h[2] - 0.075), 0.061 * g, 0.063 * g, 0.063 * g), (h + (0, 0.018, 0.0), 0.062 * g, 0.066 * g, 0.066 * g)], (0, -1.0, 0.4), per=5, seg=24), pal["skin"], "head")
    e = lambda n, x, yy, zz, rr, rot=None: k.add(n, ell(a.at(x, yy, zz), tuple(np.array(rr) * g), **({"rot": rot} if rot else {})), pal["skin"], "head")
    e("skull", 0, 0.006, 0.018, (0.079, 0.079, 0.07)); e("muzzle", 0, -0.062, -0.008, (0.058, 0.058, 0.041)); e("beak", 0, -0.1, -0.008, (0.03, 0.026, 0.03)); e("jaw", 0, -0.045, -0.042, (0.058, 0.06, 0.028))
    for s in (1, -1): e(f"cheek{s}", 0.045 * s, -0.024, -0.024, (0.04, 0.045, 0.036)); e(f"brow{s}", 0.044 * s, -0.026, 0.044, (0.028, 0.034, 0.018)); e(f"root{s}", 0.034 * s, 0.004, 0.075, (0.022, 0.022, 0.026))


def feeler(k, a, pal, name, pts, hammer, along, bone, s):
    """One long feeler and its felt hammer, the root on the head's bone and the rest more and more on its own."""
    P = np.array(pts); n = len(P); q = np.linspace(0, 1, n); R = np.interp(q, (0, 0.08, 0.2, 1), (0.019, 0.0135, 0.0112, 0.0098)); V, F = tube(list(P), list(R), seg=11, per=5)
    Q = np.array(spline(P, n=120)); near = lambda X: np.concatenate([np.linalg.norm(X[i:i + 2000, None] - Q[None], axis=2).argmin(1) for i in range(0, len(X), 2000)]) / 119.0
    def share(X, near=near, bone=bone):                       # the +X one's far end keeps to the box, or its hammer sinks into the strings when the head goes back
        q = near(X); w = smoothstep(0.0, 0.3, q) * 0.72; b = smoothstep(0.15, 0.9, q) * 0.78 if s > 0 else 0 * q; return {bone: w * (1 - b), "head": (1 - w) * (1 - b), "body": b}
    t = near(V); C = mix(np.tile(srgb(pal["skin"]), (len(V), 1)), pal["skinl"], smoothstep(0.0, 1.0, (V - Q[(t * 119).astype(int)]) @ unit(-0.2, -0.4, 1.0) / 0.012) * 0.8); tint(k, name, outward((V, F)), C, bone, share=share)
    d = unit(*along); h = np.array(hammer, float); L = 0.066 * a.size ** 0.5; b = h - d * L * 0.5
    V, F = lathe(b - d * 0.02, d, [(0, 0), (0.0145, 0), (0.0155, 0.004), (0.0145, 0.022), (0, 0.022)], seg=12); S = [(V, F)]; C = [np.tile(srgb(pal["collar"]), (len(V), 1))]
    V, F = lathe(b, d, [(0, 0), (0.021, 0.0), (0.0275, 0.008), (0.027, 0.022), (0.031, 0.042), (0.0305, 0.056), (0.022, L - 0.001), (0, L)], seg=16); x = (V - b) @ d / L; S.append((V, F)); C.append(mix(np.tile(srgb(pal["felt"]), (len(V), 1)), pal["feltd"], np.maximum(smoothstep(0.2, 0.0, x), smoothstep(0.2, -0.9, (V - h)[:, 2] / 0.03) * 0.7)))
    tint(k, name + "hammer", m.join(S), np.vstack(C), bone, share=lambda X, bone=bone, b=0.78 if s > 0 else 0.0: {bone: np.full(len(X), 0.72 * (1 - b)), "head": np.full(len(X), 0.28 * (1 - b)), "body": np.full(len(X), b)})


def add_feelers(k, a, pal):
    h = np.array(a.head); d0 = float(h @ CAM); n = len(a.left); L = [a.pic(px, py, d0 + 0.03 - 0.075 * min(1, i / 4)) for i, (px, py) in enumerate(a.left)]
    L[0] = a.at(-0.036, 0.0, 0.078); L[1] = (L[0] + L[2]) / 2 * 0.6 + L[1] * 0.4; ham = a.pic(*a.lham, d0 - 0.02); feeler(k, a, pal, "feelerL", L + [ham - unit(*(ham - L[-1])) * 0.04], ham, ham - L[-1], "earL", -1)
    ham = np.array([a.rham[0], a.rham[1], a.top(a.rham[0] / a.wide(0), a.rham[1] / a.long)[2] + 0.058]); d1 = float(ham @ CAM); n = len(a.right); R = [a.pic(px, py, d0 + 0.03 + (d1 - d0 - 0.03) * (i / n) ** 1.3) for i, (px, py) in enumerate(a.right)]
    R[0] = a.at(0.036, 0.0, 0.078); R[1] = R[0] * 0.4 + R[1] * 0.6; feeler(k, a, pal, "feelerR", R + [ham - unit(*(ham - R[-1])) * 0.045], ham, ham - R[-1] - (0, 0, 0.004), "earR", 1)


def curl(c, e1, e2, r, turns=1.6, start=0.0, hand=1, tail=0.0, n=22):
    """A spiral's places: from its outer end in to its heart, tail: how far its outer end runs on straight."""
    P = []
    for t in np.linspace(0, 1, n): q = start + hand * turns * 2 * math.pi * t; P.append(np.array(c) + (np.array(e1) * math.cos(q) + np.array(e2) * math.sin(q)) * r * (1 - 0.86 * t))
    if tail: g = P[0] - P[1]; P = [P[0] + g / np.linalg.norm(g) * tail] + P
    return P


def drawn(k, tree, name, pts, look, r, colour, bone, taper=0.8, f=0.6):
    """A drawn line on a skin, as minisaur's inked, that leaves out what falls beside the limb it is meant for."""
    P = np.array(spline(pts, per=6)); d = unit(*look); H = [met(tree, p + d * 0.4, -d) for p in P]; Q = [q for p, (q, n) in zip(P, H) if q is not None and abs((q - p) @ d) < 0.11]
    if len(Q) < 4: print("MS: a line missed", name); return
    q = np.linspace(0, 1, len(Q)); k.add(name, tress(Q, r * np.minimum(1, taper + 2.2 * np.minimum(q, 1 - q)), look, f, seg=6, per=2)[0], colour, bone, fuse=False)


def add_marks(k, a, tree, pal):
    up = np.array([0, 0, 1.0]); g = a.size; W = ((-0.064, 0.0), (-0.042, 0.003), (-0.031, 0.026), (-0.014, -0.034), (0.003, 0.04), (0.019, -0.026), (0.031, 0.014), (0.043, 0.0), (0.064, 0.004))
    for s, col, bone in ((-1, "teal", "legL"), (1, "yellow", "legR")):
        c = np.array([s * a.legs[0][1][0], a.legs[0][1][1], 0.108]) - (0, 0.01, 0); w = a.thick_leg[1] / 0.057
        drawn(k, tree, f"wave{s}", [c + E * x * w * (1 if s > 0 else -1) + up * zz * w for x, zz in W], FRONT, 0.0062, pal[col], bone, taper=0.8)
        b = np.array([s * a.legs[1][1][0], a.legs[1][1][1], 0.105]); o = unit(0.8 * s, -0.55 if s > 0 else 0.55, 0.1); e1 = np.cross(up, o)
        drawn(k, tree, f"curl{s}", curl(b, e1, up, 0.026 * w, 1.5, 0.5, 1), o, 0.0056, pal["yellow" if s > 0 else "teal"], f"hind{'R' if s > 0 else 'L'}", taper=0.8)
        n = np.array([a.head[0], (a.head[1] - a.body[1]) / 2 - 0.02, (a.head[2] + a.body[3]) / 2 - 0.012]); o = unit(0.9 * s, -0.3, 0.25); e1 = unit(*np.cross(up, o)) * s
        drawn(k, tree, f"neckwave{s}", [n + e1 * x * g + up * zz * g for x, zz in ((-0.012, 0.052), (0.008, 0.034), (-0.004, 0.018), (0.02, 0.004), (0.008, -0.012), (0.034, -0.026), (0.056, -0.022))], o, 0.0062, pal["teal"], "head", taper=0.7)
        o = unit(0.92 * s, -0.12, 0.05); drawn(k, tree, f"cheekcurl{s}", curl(a.at(0.07 * s, 0.018, 0.0), np.cross(up, o) * s, up, 0.021 * g, 1.5, 2.6, 1), o, 0.0044, pal["mark"], "head", taper=0.8)

    if a.crest: return
    o = unit(0.15, -0.62, 0.78); e1 = unit(*np.cross(up, o)); drawn(k, tree, "browcurl", [a.at(-0.03, -0.05, 0.07), a.at(-0.018, -0.066, 0.066), a.at(0.0, -0.066, 0.064)] + curl(a.at(0.014, -0.054, 0.07), e1, np.cross(o, e1), 0.013 * g, 1.1, -1.2, 1, n=14), o, 0.0044, pal["mark"], "head", taper=0.8)


def add_face(k, a, tree, pal, look, half=(0.0235, 0.0265)):
    g = a.size; L = [(-0.076, -0.012, 0.004), (-0.067, -0.05, -0.016), (-0.05, -0.095, -0.02), (-0.024, -0.13, -0.014), (0, -0.14, -0.022), (0.024, -0.13, -0.014), (0.05, -0.095, -0.02), (0.067, -0.05, -0.016), (0.076, -0.012, 0.004)]; P = []
    for p in spline([a.at(*q) for q in L], per=5):
        c = a.at(0, -0.02, 0); d = unit(p[0] - c[0], p[1] - c[1], 0); q, n = met(tree, np.array([c[0], c[1], p[2]]) + d * 0.3, -d)
        if q is not None: P.append(q)
    q = np.linspace(0, 1, len(P)); k.add("mouth", tress(P, 0.0052 * np.minimum(1, 0.4 + 3 * np.minimum(q, 1 - q)), (0, 0, 1.0), 1.0, seg=6, per=1)[0], pal["ink"], "head", fuse=False)
    for s in (1, -1): inked(k, tree, f"nostril{s}", [a.at(0.013 * s, -0.12, 0.012), a.at(0.019 * s, -0.115, 0.007)] + [a.at(0.021 * s, -0.112, 0.001)], unit(0.3 * s, -1, 0.35), 0.0046, pal["ink"], "head", taper=0.8)
    lid, ink = srgb(pal["skin"]) * 1.04, srgb(pal["ink"]); at = []
    for s in (1, -1): n = unit(0.78 * s, -0.66, 0.04); at.append((s, n, a.at(0.06 * s, -0.05, 0.018)))
    k.lay_eyes = (at, look, lid, ink, (half[0] * g, half[1] * g))


def bright(pal):
    W, K = srgb(pal["white"]), srgb(pal["pupil"])
    def look(u, v):
        c = np.tile(W, (len(u), 1)); c[np.hypot((u + 0.1) / 0.6, (v - 0.02) / 0.7) < 1] = K; c[np.hypot((u + 0.3) / 0.2, (v - 0.36) / 0.22) < 1] = srgb("#FFFFFF"); c[np.hypot(u, v) > 0.87] = srgb(pal["ink"]); c[v > 0.8 - 0.2 * u * u] = srgb(pal["ink"]); return c
    return look


def hide(a, pal):
    rx, ry, rz, z = a.body
    def f(P, C):
        h = P[:, 2]; g = np.sin(P[:, 0] * 47 + 3 * np.sin(P[:, 1] * 31)) * np.sin(P[:, 1] * 43 + 2 * np.sin(h * 39)); C = mix(C, pal["skinl"], smoothstep(0.35, 0.95, g) * 0.35); C = mix(C, pal["skind"], smoothstep(0.35, 0.95, -g) * 0.25)
        inside = (np.hypot(P[:, 0] / (rx * 1.02), P[:, 1] / (ry * 1.02)) < 1); C = mix(C, pal["belly"], smoothstep(z - rz * 0.42, z - rz * 0.52, h) * inside * (h > z - rz * 1.15)); C = mix(C, pal["skind"], smoothstep(z + 0.02, z + 0.07, h) * inside * (P[:, 1] > -ry * 0.8) * 0.8)
        d = np.linalg.norm((P - a.at(0, -0.06, -0.05)) / (0.07 * a.size), axis=1); return mix(C, pal["skinl"], smoothstep(1.1, 0.5, d) * 0.5)
    return f


def add_plastron(k, a, tree, pal):
    """The lip of the under shell, a pale rim that shows before the chest and along the flanks."""
    rx, ry, rz, z = a.body; P = []
    for t in np.linspace(-150, 150, 41): q = math.radians(t); P.append((rx * 0.98 * math.sin(q), -ry * 1.0 * math.cos(q), z - rz * 0.52 + 0.014 * abs(math.sin(q)) - 0.012 * math.cos(q) * (abs(t) < 90)))
    k.add("plastron", tress(P, [0.006] + [0.014] * 6 + [0.006], (0, 0, 1.0), 1.0, seg=8, per=1)[0], pal["belly"], "body", fuse=False)


def tortoise(src, out, old=None):
    """old: {measures, pal, look, half, more(k, a, tree, pal)} of the grown one, which is built 1.5 times as large."""
    old = old or {}; pal = dict(PAL, **old.get("pal", {})); a = animal(dict(YOUNG, **old.get("measures", {}))); K = 1.5 if old else 1.0; k = Kit(src, coat="body")
    add_body(k, a, pal); T = y.skin_of(k, 0.0085, 3); box(k, "board", a, pal); play(k, a, pal); add_plastron(k, a, T, pal); add_feelers(k, a, pal); add_marks(k, a, T, pal)
    add_face(k, a, T, pal, old["look"](pal) if old else bright(pal), old.get("half", (0.026, 0.03)))
    if old: old["more"](k, a, T, pal)
    for p in k.parts:
        p["V"] = np.asarray(p["V"], float) * K
        if callable(p.get("share")): p["share"] = (lambda X, f=p["share"]: f(np.asarray(X) / K))
    at, look, lid, ink, half = k.lay_eyes; skin = hide(a, pal)
    m.build(k, skin=lambda P, C: skin(P / K, C), voxel=0.0078 * K, smooth=3, band=0.008 * K, wband=0.05 * K)
    at = [(s, n, y.steady(k, p * K, n, (0, 0, 1), reach=0.0026 * K)) for s, n, p in at]

    def lay(state):
        f = old["states"](state, look, lid, ink) if old else eye_look(state, look, lid, ink, line=0.17)
        for s, n, p in at: k.decal(p, n, (half[0] * K, half[1] * K), lambda u, v, s=s: f(u * s, v), eps=0.0036 * K, rings=28, segs=92)
    k.eye_states(lay); k.export(out)


if __name__ == "__main__":
    tortoise(*args())
