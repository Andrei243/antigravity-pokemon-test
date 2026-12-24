# Hypno sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hypno.py -- <the export's Hypno.glb> <out.glb>
# From its 3D picture, laid out in the picture's own pixels on the plane the game's front camera sees: a sly old conjurer in a
# half squat, knees flung wide, both arms up. An egg of a head sunk forward in a shaggy white ruff, a long nose drooping
# out of it, two narrow eyes that look sideways over it, pricked ears brown inside; one arm crooked over like a puppet
# player's, the other thrust at you with a coin on a black string swinging from the fist. Yellow all over.
# His female (hypnof.py) wears a ruff that hangs to the waist: hypno(src, out, drop).
#
# WRITTEN TO BE GROWN FROM: View, limb, fist, foot and gaze are for upright figures traced this way (hitmonlee.py,
# hitmonchan.py, granbull.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

um = sibling("umbreon"); lx, lock, so, ex, cutout = um.lx, um.lock, um.so, um.ex, um.cutout
ball = sibling("riolu").ball
Z = np.array([0, 0, 1.0])


# ==== for figures traced on the front camera's plane ============================================================================
class View:
    """A picture's pixels as the game's front camera would see them: V(X, Y, d) is the place at the depth d (metres, toward the
    viewer). x0: the pixel over the model's middle; ground: where the ground is at depth nought; flip: the picture read in a
    mirror (one that faces right). The camera looks down by ten degrees, so what is nearer stands lower."""
    E, N = np.array([0.853, 0.522, 0]), np.array([0.522, -0.853, 0])

    def __init__(V, q, x0, ground, flip=False):
        V.q, V.x0, V.g, V.m = q, x0, ground, -1 if flip else 1

    def __call__(V, X, Y, d=0.0):
        return V.m * (X - V.x0) * V.q * V.E + d * V.N + Z * ((V.g - Y) * V.q + 0.17 * d)

    def line(V, L):
        return [V(*p[:3]) for p in L]

    def pic(V, P):
        """The pixels of places on the model."""
        d = P @ V.N; return V.m * (P @ V.E) / V.q + V.x0, V.g - (P[:, 2] - 0.17 * d) / V.q

    def way(V, right, up, near=0.0):
        """A direction: to the picture's right, up it, out of it."""
        return unit(*(V.m * right * V.E + up * Z + near * V.N))


def limb(b, V, name, bone, L, colour, seg=20, **kw):
    """A limb along (X, Y, depth, half its width in pixels)."""
    b.add(name, tube(V.line(L), np.array([p[3] for p in L]) * V.q, seg=seg, per=7), colour, bone, **kw)


def blob(b, V, name, bone, X, Y, d, r, colour, tilt=0.0, **kw):
    """A round mass: r its half sizes across and up in pixels and its depth in metres; tilt degrees it leans to the right."""
    a = math.radians(tilt); b.add(name, ball(V(X, Y, d), (r[0] * V.q, r[2], r[1] * V.q), V.m * V.E * math.cos(a) - Z * math.sin(a), Z * math.cos(a) + V.m * V.E * math.sin(a)), colour, bone, **kw)


def turned(V, rows, axis, deep=0.88, d=0.0):
    """One round mass from its profile, never a chain of rings, which leaves belts: rows of (height, half width) in pixels, both
    ends at nought; axis(Y): the pixel its middle stands over; deep: its depth to its width; d: how near it stands."""
    S = np.array(spline([(y, r, 0) for y, r in rows], per=10)); Y, R = S[:, 0], np.maximum(S[:, 1], 0); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Y), np.diff(R)))]); L /= L[-1]
    U, F = ell((0, 0, 0), (1, 1, 1), sub=5); a = np.arccos(np.clip(U[:, 2], -1, 1)) / math.pi; y, r = np.interp(a, L, Y), np.interp(a, L, R) * V.q; h = np.maximum(np.hypot(U[:, 0], U[:, 1]), 1e-9)
    W = np.outer(V.m * (axis(y) - V.x0) * V.q + U[:, 0] / h * r, V.E) + np.outer(d + U[:, 1] / h * r * deep, V.N) + np.outer((V.g - y) * V.q + 0.17 * d, Z)
    return W, F if np.dot(np.cross(V.E, V.N), Z) > 0 else [f[::-1] for f in F]


def fist(b, name, c, d, back, size, colour, bone, hand=1, curl=1.0):
    """A closed fist: its knuckles look along d, the back of the hand toward back; four fingers folded down over the front, the
    thumb laid across them from the side hand (1 or -1). curl: how far the fingers close."""
    c, d = np.array(c, float), unit(*d); x = unit(*np.cross(back, d)) * hand; z = np.array(back, float); z = unit(*(z - d * (z @ d)))
    at = lambda a, f, e: c + (x * a + d * f + z * e) * size
    b.add(name, ball(at(0, -0.1, 0.02), (size * 1.0, size * 0.86, size * 0.8), x, z), colour, bone)
    T = lambda P, R: outward(tube(P, [size * q for q in R], seg=14, per=5))
    for i, t in enumerate((-0.75, -0.25, 0.25, 0.75)):
        g = 1.0 - 0.13 * t * t
        b.add(f"{name}f{i}", T([at(t * 0.98, 0.05, 0.6 * g), at(t, 0.62 * g, 0.56 * g), at(t, 0.86 * g, 0.06), at(t * 0.98, 0.7 * g * curl, -0.44 * g), at(t * 0.95, 0.2, -0.56 * g)], (0.2, 0.28, 0.29, 0.27, 0.2)), colour, bone, fuse=False)
    b.add(f"{name}t", T([at(-0.9, -0.25, -0.05), at(-1.0, 0.35, -0.25), at(-0.66, 0.9, -0.42), at(-0.1, 0.98, -0.5)], (0.27, 0.29, 0.265, 0.23)), colour, bone, fuse=False)


def foot(b, name, heel, toe, wide, high, colour, bone, toes=3):
    """A bare foot flat on the ground from heel to toe, its toes round and parted."""
    h, t = np.array([*heel[:2], 0.0]), np.array([*toe[:2], 0.0]); f = unit(*(t - h)); s = np.cross(Z, f); L = np.linalg.norm(t - h)
    b.add(name, tube([h + Z * high * 0.8, h + f * L * 0.42 + Z * high * 0.72, h + f * L * 0.72 + Z * high * 0.56], [high * 0.8, high * 0.86, high * 0.6]), colour, bone)
    b.add(name + "sole", ball(h + f * L * 0.62 + Z * high * 0.44, (wide * 0.92, L * 0.33, high * 0.44), s, Z), colour, bone)
    for i in range(toes):
        q = (i - (toes - 1) / 2) / max((toes - 1) / 2, 1); a = f * math.cos(0.22 * q) + s * math.sin(0.22 * q)
        b.add(f"{name}toe{i}", ball(h + f * L * (0.86 - 0.07 * q * q) + s * q * wide * 0.7 + Z * high * 0.4, (wide * 1.02 / toes, L * 0.19, high * 0.4), np.cross(Z, a), Z), colour, bone)


def gaze(b, tree, E, half, outline, layers, ink, brow=(0.1, 0.5), line=0.3, fine=0.016, rim=1.12, shut=None, base=0.006, head="head"):
    """The eyes in their five states, each laid at its own place: E is ((point, normal) of the +X eye, of the -X eye)."""
    a, h = half; F = [so.Face(tree, np.array(p) * (s, 1, 1), np.array(n) * (s, 1, 1), s) for (p, n), s in zip(E, (1, -1))]
    for f in F:
        f.at = (lambda u, v, l, at=f.at: at(u, v, np.asarray(l) + base))
    smooth = lambda O, g=1.0: [(u * a * g, v * h * g) for u, v in spline([(*q, 0) for q in O], per=4, closed=True)[:, :2]]
    def lay(state):
        for i, (f, sd) in enumerate(zip(F, "RL")):
            L = [(smooth(outline, rim), ink, None, 0.0030)]; own = [(u * 0.985, v * 0.985) for u, v in smooth(outline)]
            for j, (O, c, glow) in enumerate(layers):
                q = smooth(O) if O is not None else smooth(outline)
                if O is not None and i and c == "#FFFFFF":
                    q = [(-u, v) for u, v in q]
                if O is not None:
                    q = ex.within(q, own)
                L.append((q, c, glow, 0.0046 + 0.0016 * j))
            so.eye(b, f, "eye" + sd, state, L, half, ink if shut is None or state in ("Open", "Fierce") else shut, brow=brow, bone=head, line=line, fine=fine)
    ex.states(b, lay)


# ==== Hypno =====================================================================================================================
YELLOW, YELLOWDK, YELLOWLT, EAR, RUFF, RUFFDK, INK = "#EFC61C", "#D3A510", "#F7D83E", "#8A4F22", "#D3DAE0", "#AEB8C2", "#2A1B0C"
STRING, SILVER, SILVERLT = "#1C1C20", "#8FA5A2", "#C6D6D2"
V = View(0.00226, 243, 492.5)
H = V(239, 187, 0.075)


def add_body(b):
    limb(b, V, "trunk", "body", [(243, 262, 0.0, 52), (244, 305, 0.0, 57), (244, 345, 0.0, 60), (243, 374, 0.0, 55)], YELLOW, seg=26)
    limb(b, V, "legL", "legL", [(212, 356, 0.01, 40), (176, 383, 0.07, 45), (157, 412, 0.09, 37), (163, 446, 0.055, 33), (170, 470, 0.03, 29)], YELLOW)
    limb(b, V, "legR", "legR", [(276, 356, -0.01, 40), (318, 381, -0.02, 43), (333, 408, -0.045, 35), (312, 436, -0.1, 29), (300, 452, -0.135, 26)], YELLOW)
    foot(b, "footL", V(180, 484, 0.0), V(140, 497, 0.165), 0.078, 0.062, YELLOW, "legL"); foot(b, "footR", V(294, 455, -0.165), V(345, 478, -0.02), 0.07, 0.058, YELLOW, "legR")
    limb(b, V, "armL", "armL", [(190, 252, -0.01, 24), (140, 236, 0.01, 25), (112, 214, 0.03, 25), (113, 165, 0.045, 24), (110, 130, 0.055, 24), (92, 116, 0.07, 22)], YELLOW)
    limb(b, V, "armR", "armR", [(296, 252, -0.02, 25), (350, 252, -0.02, 25), (388, 243, 0.0, 27), (399, 205, 0.06, 25), (404, 168, 0.12, 24)], YELLOW)
    fist(b, "fistL", V(75, 119, 0.085), V.way(-1, -0.2, 0.25), V.way(-0.15, 1, 0), 0.054, YELLOW, "armL", hand=1)
    fist(b, "fistR", V(407, 146, 0.165), V.way(-0.12, -0.12, 1), Z, 0.092, YELLOW, "armR", hand=1)
    b.paint(lambda P: 0.75 * smoothstep(0.33, 0.2, P[:, 2]) * smoothstep(0.06, 0.14, P[:, 2]) * smoothstep(-0.12, 0.12, P[:, 1]), YELLOWDK, on=["trunk", "leg"])
    b.paint(lambda P: 0.6 * smoothstep(0.36, 0.44, P[:, 2]) * (P[:, 2] < 0.6), YELLOWDK, on=["trunk", "leg"])


def add_head(b):
    f = lambda A: A * (1 - 0.13 * smoothstep(-0.1, -0.9, A[:, 2]))[:, None] * (1, 1, 0) + A * (0, 0, 1)
    b.add("skull", ell(H, (0.153, 0.148, 0.17), deform=f), YELLOW, "head")
    b.add("nose", tube([H + (0, -0.105, -0.075), H + (0, -0.18, -0.098), H + (0, -0.24, -0.128), H + (0, -0.28, -0.156)], [0.064, 0.056, 0.041, 0.025], seg=22), YELLOW, "head")
    b.paint(lambda P: 0.55 * np.exp(-(((P - H - (0.03, -0.1, 0.09)) / (0.1, 0.1, 0.07)) ** 2).sum(1)), YELLOWLT, on=["skull"])
    b.paint(lambda P: 0.7 * smoothstep(H[2] - 0.11, H[2] - 0.17, P[:, 2]), YELLOWDK, on=["skull", "nose"])
    for t, A, B, T in (("R", (266, 124), (304, 154), (324, 80)), ("L", (193, 124), (231, 112), (195, 60))):
        A, B, T = V(*A, 0.07), V(*B, 0.06 if t == "R" else 0.07), V(*T, 0.045); M = (A + B) / 2; d = unit(*(T - M)); n = unit(*(V.N * 0.95 - V.E * 0.1)); n = unit(*(n - d * (n @ d))); x = np.cross(d, n); M = M - d * 0.03; L = (T - M) @ d
        w = sorted([(A - M) @ x, (B - M) @ x]); P0, P1 = (w[0], 0.0), (w[1], 0.0); tip = (0.0, L)
        inner = [(w[0] * 0.66, 0.0), (w[1] * 0.66, 0.0), (0.0, L * 0.8)]
        um.vane(b, "ear" + t, M, d, n, [P0, (w[0] * 0.62, L * 0.4), tip], [P1, (w[1] * 0.62, L * 0.4), tip], um.fields(YELLOW, (inner, EAR), edge=0.0028), "ear" + t, high=0.012, low=0.03, back=YELLOW, n=30, m=25, surface="skin")


def add_ruff(b, drop):
    """A thick collar of fur, deepest in front, torn all round its hem. drop: how far below the chin it hangs."""
    D = 1 + drop
    blob(b, V, "ruff", "body", 243, 260, 0.02, (90, 50, 0.182), RUFF); blob(b, V, "ruffup", "body", 252, 232, -0.03, (76, 30, 0.15), RUFF)
    blob(b, V, "bib", "body", 238, 274 + 12 * drop, 0.07, (76, 46 * D ** 0.6, 0.135), RUFF)
    C = V(243, 250, 0.0); n = 30
    for i in range(n):
        a = 2 * math.pi * i / n + 0.05; u = np.array([math.sin(a), -math.cos(a), 0]); front = max(0.0, u @ V.way(-0.15, 0, 1)); r = 0.185 + 0.018 * front
        for j, (z, L, lean) in enumerate(((-0.055 - 0.075 * front * D ** 1.2, 0.085, -1.15), (0.0 - 0.03 * front, 0.07, -0.35))):
            if j and front > 0.3:
                continue
            k = 1 + 0.22 * math.sin(i * 2.4 + j); t = np.cross(Z, u); o = C + u * r * (0.88 if j == 0 else 0.93) + Z * z; w = unit(*(u * (0.45 if j == 0 else 1.0) + Z * lean + t * 0.25 * math.sin(i * 1.7)))
            lock(b, f"tuft{j}{i}", [o - w * 0.03, o + w * L * 0.4 * k * D ** 0.4, o + w * L * k * D ** 0.4], [0.034, 0.024, 0.002], u, RUFF, "body", f=0.7, seg=10)
    b.paint(lambda P: 0.7 * smoothstep(C[2] - 0.02, C[2] - 0.17 * D, P[:, 2]), RUFFDK)
    b.k.weigh = um.neck_share(C[2] - 0.02, C[2] + 0.09, 0.4)
    b.build(voxel=0.0086, smooth=2, name="ruff", surface="fur", wband=0.05)


def add_coin(b):
    p, c = V(383, 176, 0.235), V(396, 274, 0.235)
    b.add("string", outward(tube([p, p * 0.5 + c * 0.5, c + Z * 0.03], [0.0062, 0.0056, 0.0062], seg=8, per=3)), STRING, "armR", fuse=False, surface="shell")
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False); PRO = [(0.43, 0.0), (0.5, 0.0085), (0.94, 0.0085), (1.0, 0.0), (0.94, -0.0085), (0.5, -0.0085)]; R = 26 * V.q
    P = np.array([[c + (V.E * math.cos(t) + Z * math.sin(t)) * R * r + V.N * h for t in a] for r, h in PRO]); m, n = len(PRO), len(a); F = [[i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j] for i in range(m) for j in range(n)]
    A = np.tile(a, m); s = np.clip(np.cos(2 * (A - 0.7)), 0, 1)[:, None] ** 2; b.add("coin", outward((P.reshape(-1, 3), F)), None, "armR", tint=srgb(SILVER) * (1 - s) + srgb(SILVERLT) * s, fuse=False, surface="shell")


def places(a=37.0, z=0.035):
    a = math.radians(a); return [(H + (s * 0.148 * math.sin(a), -0.145 * math.cos(a), -z), unit(s * math.sin(a), -math.cos(a), 0.04)) for s in (1, -1)]


def add_face(b, tree):
    for i, (p, n) in enumerate(places()):
        s = 1 - 2 * i; f = so.Face(tree, p * (s, 1, 1), n * (s, 1, 1), s)
        b.add(f"fold{i}", cutout(f.at, so.stroke([(-0.036, -0.036), (-0.012, -0.041), (0.016, -0.036)], 0.0045), 0.003, 0.008, 0.009), "#8C6A10", "head", fuse=False, surface="skin")


SLY = [(-1.05, -0.8), (-0.6, 0.25), (0.05, 0.95), (0.6, 0.85), (1.1, 0.15), (0.95, -0.25), (0.4, -0.35), (-0.3, -0.6)]


def hypno(src, out, drop=0.0):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_body(b); add_head(b); tree = b.skin(0.0092); add_face(b, tree); add_coin(b)
    b.build(voxel=0.0092, smooth=5, band=0.006, wband=0.05)
    add_ruff(b, drop)
    gaze(b, tree, places(), (0.053, 0.021), SLY, [(None, "#F1F3F2", None), (so.oval(0.15, 0.62, (-0.12, 0.08)), INK, None), (so.oval(0.05, 0.16, (-0.17, 0.42)), "#FFFFFF", None)], INK, brow=(0.12, 0.35), rim=1.13, line=0.3)
    k.export(out)


if __name__ == "__main__":
    hypno(*args())
