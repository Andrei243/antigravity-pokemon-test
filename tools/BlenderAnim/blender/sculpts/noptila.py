# Noptila (Carpathia No. 10049), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/noptila.py -- <the export's Noptila.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10049-Noptila.jpg) and its brief: a fat grey-brown caterpillar
# hunched in a high arch of nine plump rolls. Its hind end stands on the ground on stub feet, its front end hangs down
# before it, and there, low on the last roll, is its small dark face with two bright pinpoint eyes. High on the third roll,
# one on each side, sit two owl's eyes: cream rings round a dark middle, which are only skin and never blink. Bristles in
# small tufts along the outline of its back alone (on the faces of the rolls the game's ink makes scribble of each one), three
# pairs of hooked legs behind the chin.
#
# ROLLS holds the arch as the picture has it (a place and a radius in its pixels, and the bone each goes with); on() turns a
# place of the picture into one in the model's own middle plane. fluturnopt.py borrows the four colours at the top.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, outward, sibling, args

GREY, DARK, SPOT, CLAW = "#8C8580", "#3E3A3A", "#E8E1CD", "#3A3636"          # read by fluturnopt.py: names and values stay
SKIN, LIGHT, SHADE, CREASE, INNER = "#7F776B", "#968D80", "#625A52", "#38312D", "#645B53"
RING, PUPIL, FACE, FACEL, BRISTLE, FOOT = "#D3C9B2", "#3E3731", "#413B36", "#6B6259", "#777062", "#8A8074"
VOXEL, U = 0.0034, 0.0004

lu = sibling("lupling")
mix, build, tint, Frame, Fur = lu.mu.mix, lu.mu.build, lu.mu.tint, lu.Frame, lu.Fur

ROLLS = [((262, 668), 117, "head"), ((278, 570), 149, "seg5"), ((334, 438), 183, "seg4"), ((446, 362), 190, "seg3"), ((588, 338), 191, "seg2"), ((710, 392), 182, "seg1"), ((772, 512), 162, "body"), ((760, 636), 146, "tail"), ((700, 728), 115, "tail")]


def on(px, py, x=0.0):
    return np.array((x, (px - 562) * U * 0.87 / 0.522, (842 - py) * U))


def lie():
    """Each roll: its middle, its three half-widths (across, along the arch, out from it), the way along, the way out."""
    C = np.array([on(*p) for p, r, b in ROLLS]); heart = np.array((0, -0.01, 0.06)); R = []
    for i, (p, r, b) in enumerate(ROLLS):
        t = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]; t /= np.linalg.norm(t); n = np.array((0, -t[2], t[1])); n = n if n @ (C[i] - heart) > 0 else -n
        R.append((C[i], np.array((1.07, 0.92 if i in (0, 8) else 0.86, 0.98)) * r * U, t, n, b))
    return R


def owl(k, name, tree, c, d, half, bone, up=(0, 0, 1)):
    """An owl's eye drawn on the skin round the place that d from c meets it: a low lens, rings of colour on it."""
    d = unit(*d); u = np.array(up, float); u = unit(*(u - d * (u @ d))); s = np.cross(d, u); nr, ns = 18, 44; V, C, F = [], [], []
    def put(a, b, lift):
        h = tree.ray_cast(c + (s * a + u * b) * half + d * 0.2, -d); p = np.array(h[0]) if h[0] is not None else c + (s * a + u * b) * half
        return p + d * lift
    cast = tree.ray_cast; tree = type("T", (), {"ray_cast": staticmethod(lambda o, w: cast(Vector(o), Vector(w)))})
    for i in range(nr + 1):
        r = i / nr
        for j in range(ns):
            a = 2 * math.pi * j / ns; V.append(put(r * math.cos(a), r * math.sin(a), 0.0022 * (1 - r ** 6) + 0.0004)); C.append(r)
    for i in range(nr):
        for j in range(ns):
            a, b = i * ns + j, i * ns + (j + 1) % ns; F.append([a, a + ns, b + ns, b])
    F.append([nr * ns + j for j in range(ns)][::-1]); r = np.array(C); q = np.tile(srgb(RING), (len(r), 1)); q = mix(q, "#C3B9A5", 0.6 * smoothstep(0.7, 0.9, r)); q[r < 0.46] = srgb(PUPIL); q[r > 0.93] = srgb(CREASE)
    tint(k, name, outward((np.array(V), F)), q, bone, surface="skin")


def noptila(src, out):
    k = Kit(src, coat="skin"); rolls = lie(); rs = np.random.RandomState(6)
    for i, (c, r, t, n, b) in enumerate(rolls):
        k.add(f"roll{i}", ell(c, r, rot=(math.degrees(math.atan2(t[2], t[1])), 0, 0)), SKIN, b)
    side = lambda s: np.array((s, 0, 0.0))

    # stub feet: two small pairs under the middle, two longer up the hind part, and the clawed pair it stands on
    for i, a, L, w, up in ((4, 0.62, 0.018, 0.0125, 0.0), (5, 0.62, 0.02, 0.0125, 0.0), (6, 1.0, 0.026, 0.0115, -0.3), (7, 0.98, 0.028, 0.012, -0.3)):
        c, r, t, n, b = rolls[i]
        for s in (1, -1):
            d = unit(*(-n * math.cos(a) + side(s) * math.sin(a))); p = c + d * np.linalg.norm(r * (abs(d[0]), 0, math.sqrt(1 - d[0] ** 2))); e = unit(*(d + np.array((0, 0, up)))); k.add(f"stub{i}{s}", tube([p - d * 0.014, p + e * L * 0.4, p + e * L], [w, w * 0.98, w * 0.8]), INNER, b); k.add(f"sole{i}{s}", ell(p + e * L, (w * 0.84,) * 3), "#746B60", b)
    for s in (1, -1):
        a = on(690, 775, s * 0.03); f = on(664, 816, s * 0.04); k.add(f"foot{s}", tube([a, (a + f) / 2 + (0, 0, 0.003), f], [0.017, 0.0165, 0.0145]), SHADE, "tail"); k.add(f"pad{s}", ell(f + (0, -0.004, -0.002), (0.0145, 0.016, 0.0095)), FOOT, "tail")
        for j in (-1, 0, 1):
            q = f + np.array((j * 0.0088, -0.014, -0.003)); k.add(f"claw{s}{j}", outward(tube([q, q + (j * 0.002, -0.009, -0.001), q + (j * 0.003, -0.015, -0.0062)], [0.0043, 0.0034, 0.0006], seg=9, per=4)), CLAW, "tail", fuse=False, surface="horn")

    # its face, low on the first roll
    c, r, t, n, b = rolls[0]; F = Frame(k, on(254, 714) + (0, -0.02, 0), 0.0262, pitch=-14); F.add("cheek", ell((0, 0.32, 0.12), (1.5, 0.8, 1.02)), SKIN); F.add("mask", ell((0, -0.1, 0), (1.18, 0.72, 0.8)), FACE); F.add("chin", ell((0, -0.32, -0.52), (0.62, 0.46, 0.34)), FACE)
    for s in (1, -1):
        for nm, P, w in (("jaw", ((0.2, -0.62, -0.62), (0.34, -0.74, -0.9), (0.12, -0.76, -1.12)), 0.1), ("palp", ((0.62, -0.42, -0.5), (0.74, -0.52, -0.74), (0.62, -0.56, -0.9)), 0.075)):
            k.add(f"{nm}{s}", outward(tube([F.at((x * s, y, z)) for x, y, z in P], np.array((1.0, 0.85, 0.12)) * w * F.g, seg=10, per=5)), FACEL, "head", fuse=False, surface="horn")
    fur = Fur(k, VOXEL, 2, 5); tree = fur.tree

    # hooked legs behind the chin
    for i, (px, py), x, L in ((0, (318, 800), 0.028, 0.03), (1, (362, 800), 0.034, 0.034), (2, (410, 800), 0.038, 0.036)):
        for s in (1, -1):
            a = np.array(tree.ray_cast(Vector(on(px, py, x * s) - (0, 0, 0.1)), Vector((0, 0, 1.0)))[0]);q = L * np.array((s * 0.25, 0.05, -1.0)); P = [a + (0, 0, 0.012), a + q * 0.45 + (s * 0.004, 0.004, 0), a + q * 0.8 + (s * 0.003, 0.001, 0), a + q + (-s * 0.002, -0.009, 0.001)]; V, G = outward(tube(P, [0.0092, 0.0084, 0.0056, 0.0008], seg=12, per=6)); u = np.clip((a[2] - V[:, 2]) / L, 0, 1); C = mix(np.tile(srgb(SHADE), (len(V), 1)), CLAW, 0.8 * smoothstep(0.6, 0.95, u)); C = mix(C, CREASE, 0.6 * inside(np.abs(u - 0.42) - 0.02, 0.05)); tint(k, f"hook{i}{s}", (V, G), C, rolls[i][4], surface="horn")

    # the owl's eyes on the third roll
    c, r, t, n, b = rolls[2]; HALF = 0.0262; spots = []
    for s in (1, -1):
        d = np.array((s * math.sin(0.76) * 0.97, -math.cos(0.76) * 0.97, 0.24)); p = np.array(tree.ray_cast(Vector(c + d * 0.3), Vector(-d))[0]); m = np.array(fur.near(p)[1]); w = unit(*(m + d)); owl(k, f"owl{s}", tree, p, w, HALF, b); spots.append(p)

    # bristles: small tufts on the outline of the back as the game's two views see it (they look at it from opposite sides,
    # so one outline serves both), none where the skin faces the player
    near = lambda a: rolls[int(np.argmin([np.linalg.norm(a - c) / r[2] for c, r, *_ in rolls]))][4]; see = np.array((0.52, -0.85, 0.0)); see /= np.linalg.norm(see); wide = np.cross((0, 0, 1.0), see); last = []
    looks = [unit(0.52, -0.85, 0.17), unit(-0.52, 0.85, 0.17)]; clear = lambda p: all(tree.ray_cast(Vector(p + d * 0.6), Vector(-d))[0] is None for d in looks)
    for i, (c, r, t, n, b) in enumerate(rolls[1:7], 1):
        W = np.stack([(1, 0, 0), t, n]).astype(float)
        for a in np.radians(np.arange(-20, 201, 4)):
            e = wide * math.cos(a) + np.array((0, 0, 1.0)) * math.sin(a); q = (W.T * r ** 2) @ (W @ e); p = c + q / math.sqrt(e @ q)      # where the roll's outline looks along e
            if p[2] < 0.1 or not clear(p + e * 0.011) or any(np.linalg.norm(p - o) < 0.021 for o in last) or min(np.linalg.norm(p - o) for o in spots) < HALF * 1.9:
                continue
            last.append(p); g = np.array(fur.near(p)[0]); s = np.cross(see, e); lean = s * (0.35 if s @ t > 0 else -0.35)
            for j, (f, l) in enumerate(((-0.13, 0.78), (0.13, 1.12)) if len(last) % 3 else ((-0.26, 0.7), (0.0, 1.15), (0.26, 0.82))):
                w = unit(*(e + s * f + lean)); L = 0.021 * l * rs.uniform(0.9, 1.1); o = g + s * f * 0.008 - e * 0.002
                k.add(f"br{len(last)}.{j}", outward(tube([o, o + w * L * 0.55, o + unit(*(w + lean * 0.5)) * L], [0.00075, 0.00045, 0.00004], seg=5, per=3)), BRISTLE, near(g), fuse=False, surface="hair")

    M = [(c, r, np.stack([(1, 0, 0), t, n]).astype(float), t, n) for c, r, t, n, b in rolls]

    def skin(P, C0):
        C = np.array(C0); Q = np.stack([np.linalg.norm((P - c) @ W.T / r, axis=1) for c, r, W, t, n in M]); o = np.sort(Q, 0); i = np.argmin(Q, 0); body = inside(np.linalg.norm(C - srgb(SKIN), axis=1) - 0.03, 0.02)
        O = np.stack([(P - c) @ n / r[2] for c, r, W, t, n in M])[i, np.arange(len(P))]; T = np.stack([(P - c) @ t / r[1] for c, r, W, t, n in M])[i, np.arange(len(P))]; B = mix(np.tile(srgb(SKIN), (len(P), 1)), LIGHT, 0.75 * smoothstep(0.35, 0.95, O)); B = mix(B, INNER, 0.85 * smoothstep(-0.25, -0.75, O)); B = mix(B, SHADE, 0.55 * smoothstep(0.2, 0.75, np.abs(T)))
        gl = inside(np.abs(T + 0.1) - 0.05, 0.05) * inside(np.abs(O - 0.9) - 0.05, 0.05) * (np.abs(P[:, 0]) < 0.04); B = mix(B, "#C9C1B5", 0.5 * gl)
        B = mix(B, CREASE, 0.95 * inside(o[1] - o[0] - 0.022, 0.04)); sp = np.min([np.linalg.norm(P - q, axis=1) for q in spots], 0); B = mix(B, SHADE, 0.9 * inside(sp - HALF * 1.12, 0.004)); C = C * (1 - body[:, None]) + B * body[:, None]
        q = F.back(P); f = inside(np.linalg.norm(C0 - srgb(FACE), axis=1) - 0.03, 0.02); C = mix(C, "#2C2825", f * 0.6 * smoothstep(-0.1, -0.6, q[:, 2])); return mix(C, FACEL, f * 0.5 * smoothstep(0.2, 0.7, q[:, 2]))

    build(k, skin, voxel=VOXEL, smooth=2, band=0.0016, wband=0.05)

    def look(u, v):
        c = np.tile(srgb("#0F0D0D"), (len(u), 1)); c[np.hypot((u + 0.25) / 0.36, (v - 0.32) / 0.36) < 1] = srgb("#FFFFFF"); c[np.hypot((u - 0.3) / 0.2, (v + 0.4) / 0.2) < 1] = srgb("#8E877C"); return c
    a = np.linspace(0, 2 * math.pi, 14, endpoint=False)
    lu.eyes(k, F, (0.64, -0.55, 0.08), (0.5, -0.85, 0.12), (0.25, 0.28), [(math.cos(x), math.sin(x)) for x in a], look, FACE, "#B9AF9F", rim="#1B1817", rimwide=1.14, line=0.3, lift=0.0014, shut=1.1)
    k.export(out)


if __name__ == "__main__":
    noptila(*args())
