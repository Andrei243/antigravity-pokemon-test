# Absol sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/absol.py -- <the export's Absol.glb> <out.glb>
# From its 3D picture: a white beast coming on in a prowl, one forepaw before the other, its head low and turned to who
# looks at it. The head is a smooth white helmet of hair with an oval jewel on the brow, coming down in one long lock over
# one cheek; under it a small blue face with two red eyes; and out of the bare temple grows a great blue sickle that
# rises and curves over the head, as wide as the head is long. A breast of white fur down to a point between the
# forelegs, torn tufts at its sides; a lean waist, big haunches; three hooked blue claws to a paw and one behind each
# ankle; and a tail that is a blade with a barb. The kit with a turned head and the paws are luxio.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, spline, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout, lick, ramp = lx.lock, lx.so, lx.ex, lx.cutout, lx.lick, lx.ramp
WHITE, WHITEDK, BLUE, BLUEDK, BLUELT = "#C9D3DC", "#AAB7C6", "#2E6CB0", "#235389", "#4286CC"
INK = "#121A28"

FORE = {"R": (0.088, -0.135, 0.0), "L": (0.088, -0.295, 0.0)}
HIND = {"R": (0.095, 0.29, 0.0), "L": (0.095, 0.15, 0.0)}
H = np.array([0, -0.255, 0.655])


def scythe(line, inner, outer, thick, U, Z=(0, 0, 1.0), n=26):
    """A blade that curves in one plane: line its (u, z) places, inner and outer how far its two edges stand from it, thick at
    the ridge between them; hard-edged, the bevel toward the outer edge the lighter. Gives the shape and its colours."""
    L = spline([(u, 0, z) for u, z in line], n=n); t = np.linspace(0, 1, n); f = lambda q: np.interp(t, np.linspace(0, 1, len(q)), q)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 2], T[:, 1], T[:, 0]], 1); U, Z = np.array(U, float), np.array(Z, float); W = np.cross(U, Z)
    put = lambda P, h: P[:, :1] * U + P[:, 2:] * Z + np.asarray(h)[:, None] * W
    w = f(inner) + f(outer); h = f(thick) / 2 * np.minimum(w / (max(w) * 0.6), 1); r = f(outer) * 0.35 - f(inner) * 0.2
    O, I, A, B = put(L + N * f(outer)[:, None], h * 0), put(L - N * f(inner)[:, None], h * 0), put(L + N * r[:, None], h), put(L + N * r[:, None], -h)
    V, F, C = [], [], []
    for (a, b_), c in (((O, A), BLUELT), ((A, I), BLUE), ((I, B), BLUE), ((B, O), BLUELT)):
        k = len(V); V += list(a) + list(b_); F += [[k + i, k + n + i, k + n + i + 1, k + i + 1] for i in range(n - 1)]; C.append(ramp(np.tile(t, 2), [(0, BLUEDK if c == BLUE else BLUE), (0.2, c), (1, c)]))
    for i in (0, n - 1):
        k = len(V); V += [O[i], A[i], I[i], B[i]]; F.append([k, k + 1, k + 2, k + 3] if i else [k + 3, k + 2, k + 1, k]); C.append(ramp([0.0] * 4, [(0, BLUE), (1, BLUE)]))
    return outward((np.array(V), F)), np.vstack(C)


def add_body(b):
    b.add("chest", ell((0, -0.12, 0.425), (0.13, 0.135, 0.145)), WHITE, "body")
    b.add("middle", ell((0, 0.05, 0.415), (0.104, 0.19, 0.103)), WHITE, "body")
    b.add("rump", ell((0, 0.17, 0.415), (0.116, 0.125, 0.12)), WHITE, "body")
    b.add("neck", tube([(0, -0.13, 0.48), (0, -0.19, 0.56), (0, -0.225, 0.62)], [0.125, 0.115, 0.1]), WHITE, "head")
    A = lambda t, s: np.array(t[s])
    b.each("foremass", lambda s: ell((0.082, -0.125 + 0.2 * (FORE[s][1] + 0.12), 0.35), (0.066, 0.085, 0.125)), WHITE, "leg{s}")
    b.each("fore", lambda s: tube([(0.086, -0.12, 0.33), (0.093, -0.105 + 0.42 * (FORE[s][1] + 0.12), 0.215), A(FORE, s) + (0, 0.035, 0.11), A(FORE, s) + (0, 0.02, 0.06)], [0.068, 0.054, 0.045, 0.05]), WHITE, "leg{s}")
    b.each("thigh", lambda s: ell((0.085, 0.17 + 0.3 * (HIND[s][1] - 0.2), 0.345), (0.077, 0.12, 0.145), rot=(-16, 0, 0)), WHITE, "hind{s}")
    b.each("hind", lambda s: tube([(0.092, 0.15 + 0.35 * (HIND[s][1] - 0.2), 0.28), (0.097, HIND[s][1] + 0.05, 0.185), A(HIND, s) + (0, 0.045, 0.105), A(HIND, s) + (0, 0.02, 0.055)], [0.078, 0.055, 0.042, 0.046]), WHITE, "hind{s}")
    lx.paw(b, "forepaw", FORE, (0.07, 0.085, 0.045), WHITE, "leg{s}")
    lx.paw(b, "hindpaw", HIND, (0.066, 0.08, 0.042), WHITE, "hind{s}")
    # hooked claws, three to a paw, and one behind each ankle
    for nm, T, bone, (rx, ry, rz), up in (("fc", FORE, "leg{s}", (0.07, 0.085, 0.045), 0.125), ("hc", HIND, "hind{s}", (0.066, 0.08, 0.042), 0.14)):
        for i in range(3):
            q = (i - 1) / 1.5; d = unit(q * 0.75, -1, 0)
            def claw(s, q=q, d=d):
                p = np.array(T[s]) + (q * rx * 1.02, -ry * (0.86 - 0.3 * q * q), rz * 0.95)
                return lick([p - d * 0.012, p + d * 0.022 + (0, 0, 0.006), p + d * 0.047 - (0, 0, 0.004), p + d * 0.066 - (0, 0, 0.032)], [0.017, 0.0205, 0.0145, 0.002], (0, 0.2, 1), 0.85)
            b.each(f"{nm}{i}", claw, BLUE, bone, fuse=False, surface="shell")
        def spur(s):
            p = np.array(T[s]) + (0.012, 0.06, up); return lick([p - (0, 0.02, 0.0), p + (0.006, 0.025, 0.008), p + (0.012, 0.065, 0.034)], [0.02, 0.018, 0.002], (1, 0, 0), 0.8)
        b.each(nm + "spur", spur, BLUE, bone, fuse=False, surface="shell")


def add_fur(b):
    """The breast: one drop of fur to a point between the forelegs, its sides torn into tufts."""
    def drop(V):
        V = V.copy(); t = np.clip(-V[:, 2], 0, 1); V[:, 0] *= 1 - 0.5 * t ** 2; V[:, 1] *= 1 - 0.35 * t ** 2; return V
    b.add("breast", ell((0, -0.195, 0.465), (0.145, 0.108, 0.18), deform=drop), WHITE, "body")
    b.add("throat", ell((0, -0.2, 0.555), (0.13, 0.1, 0.1)), WHITE, "body")
    lock(b, "point", [(0, -0.245, 0.38), (0, -0.27, 0.29), (0, -0.25, 0.195)], [0.085, 0.056, 0.003], (0, 1, 0), WHITE, "body", f=0.6)
    lock(b, "pointb", [(0.05, -0.24, 0.4), (0.062, -0.255, 0.31), (0.052, -0.235, 0.24)], [0.06, 0.04, 0.003], (0, 1, 0), WHITE, "body", f=0.6, mirror=True)
    for i, (P, r) in enumerate((([(0.09, -0.19, 0.57), (0.155, -0.17, 0.58), (0.215, -0.14, 0.605)], 0.046), ([(0.1, -0.2, 0.53), (0.165, -0.185, 0.51), (0.232, -0.16, 0.505)], 0.05), ([(0.105, -0.2, 0.48), (0.16, -0.19, 0.445), (0.21, -0.17, 0.41)], 0.05),
                                ([(0.1, -0.205, 0.43), (0.145, -0.2, 0.385), (0.175, -0.18, 0.335)], 0.045), ([(0.09, -0.11, 0.56), (0.145, -0.05, 0.55), (0.19, 0.015, 0.555)], 0.052), ([(0.1, -0.12, 0.5), (0.148, -0.05, 0.475), (0.175, 0.02, 0.455)], 0.052))):
        lock(b, f"tuft{i}", P, [r, r * 0.8, 0.003], (0, 1, 0.1) if i < 4 else (1, -0.4, 0.3), WHITE, "body", f=0.55, fuse=False, mirror=True, seg=12)
    lock(b, "scruff", [(0, -0.1, 0.56), (0, 0.0, 0.53), (0, 0.11, 0.53)], [0.1, 0.075, 0.004], (0, 0.2, 1), WHITE, "body", f=0.6)


def add_head(b):
    b.look((0, -0.18, 0.58), yaw=19, size=1.06)
    b.add("face", ell(H, (0.106, 0.108, 0.1)), BLUE, "head")
    b.add("cheek", ell(H + (0, -0.035, -0.04), (0.086, 0.082, 0.062)), BLUE, "head")
    b.add("snout", ell(H + (0, -0.105, -0.045), (0.036, 0.034, 0.03)), BLUE, "head")
    U = unit(0.97, 0.22, 0); o = H + (0, 0.0, 0.03)
    shape, C = scythe([(-0.1, 0.0), (-0.17, 0.045), (-0.215, 0.12), (-0.185, 0.205), (-0.105, 0.272), (0.005, 0.305), (0.14, 0.292)], [0.022, 0.036, 0.042, 0.038, 0.03, 0.02, 0.0005], [0.022, 0.034, 0.042, 0.042, 0.034, 0.022, 0.0005], [0.05, 0.05, 0.046, 0.04, 0.034, 0.026, 0.006], U)
    b.add("sickle", (shape[0] + o, shape[1]), None, "head", tint=C, fuse=False, surface="shell")
    b.ahead()


def add_hair(b):
    """The helmet of hair, a mesh of its own over the finished face: its rim is the brow."""
    b.again()
    def dome(V):
        V = V.copy(); low = V[:, 2] < 0; V[low, 2] *= 0.42 + 0.7 * smoothstep(-0.1, 0.6, V[low, 1]) + 0.35 * smoothstep(0.35, 0.8, V[low, 0]); return V
    c = H + (0.006, 0.008, 0.052)
    b.add("hair", ell(c, (0.143, 0.15, 0.125), deform=dome), WHITE, "head")
    b.add("hairback", ell(H + (0.01, 0.085, -0.02), (0.118, 0.075, 0.13)), WHITE, "head")
    lock(b, "lock", [H + (0.1, -0.055, 0.06), H + (0.137, -0.062, -0.02), H + (0.132, -0.075, -0.09), H + (0.1, -0.088, -0.165)], [0.06, 0.062, 0.044, 0.003], (1, -0.35, 0.0), WHITE, "head", f=0.42)
    lock(b, "left", [H + (-0.1, 0.03, 0.03), H + (-0.128, 0.045, -0.035), H + (-0.125, 0.045, -0.1)], [0.05, 0.045, 0.003], (1, 0.3, 0.0), WHITE, "head", f=0.45)
    lock(b, "fall", [H + (0.0, 0.11, 0.0), H + (0.0, 0.15, -0.09), H + (0.0, 0.2, -0.15)], [0.085, 0.066, 0.003], (0, 1, 0.5), WHITE, "head", f=0.55)
    tree = b.skin(0.008); f = so.Face(tree, H + (0.0, -0.14, 0.085), (0.0, -0.9, 0.42))
    b.add("jewel", cutout(f.at, so.oval(0.019, 0.044), 0.009, 0.014, 0.014), BLUE, "head", fuse=False, surface="shell")
    b.build(voxel=0.008, name="hair"); b.ahead()


def add_tail(b):
    o = np.array([0, 0.25, 0.465]); U = unit(0.66, 0.75, 0)
    shape, C = scythe([(-0.02, -0.03), (0.02, 0.07), (0.07, 0.19), (0.15, 0.31), (0.26, 0.42)], [0.016, 0.024, 0.033, 0.042, 0.112, 0.066, 0.05, 0.043, 0.037, 0.032, 0.026, 0.018, 0.009, 0.0005], [0.016, 0.03, 0.043, 0.05, 0.052, 0.051, 0.048, 0.044, 0.039, 0.032, 0.025, 0.018, 0.01, 0.0005], [0.04, 0.05, 0.046, 0.034, 0.006], U, n=40)
    b.add("tail", (shape[0] + o, shape[1]), None, "tail", tint=C, fuse=False, surface="shell")
    b.add("tailroot", ell((0, 0.265, 0.47), (0.045, 0.05, 0.045)), WHITE, "body")


def add_face(b, tree):
    f = so.Face(tree, H + (0, -0.14, -0.034), (0, -1, 0.2))
    b.add("nose", cutout(f.at, so.oval(0.0095, 0.0055), 0.003, 0.008, 0.008), INK, "head", fuse=False, surface="skin")
    f = so.Face(tree, H + (0, -0.135, -0.064), (0, -1, -0.15))
    b.add("mouth", cutout(f.at, so.stroke([(-0.027, -0.001), (-0.012, -0.002), (0.0, 0.003), (0.012, -0.002), (0.027, -0.001)], 0.0062), 0.003, 0.008, 0.01), INK, "head", fuse=False, surface="skin")


def add_eyes(b, tree):
    top = lambda O: so.clip(O, 0.32, 0.55)
    layers = [(None, "#E8ECF2", None), (top(so.oval(0.68, 0.8, (-0.12, -0.02))), "#E01C2C", None), (top(so.oval(0.2, 0.42, (-0.12, -0.02))), "#6A0814", None), (so.oval(0.14, 0.17, (-0.36, 0.1)), "#FFFFFF", None)]
    ex.eyes_of(b, tree, H + (0.056, -0.092, -0.006), unit(0.5, -0.86, 0.05), (0.036, 0.034), top([(-1.1, -0.2), (-0.7, 0.6), (0, 1), (0.6, 1.05), (1.12, 0.85), (0.92, -0.1), (0.5, -0.72), (-0.1, -0.86), (-0.7, -0.68)]), layers, INK, brow=(0.02, 0.65), rim=1.08, line=0.3, fine=0.014, shut="#0E1626")


def absol(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_fur(b); add_head(b); add_tail(b)
    b.again(); tree = b.skin(0.0078); add_face(b, tree); b.ahead()
    b.build(voxel=0.0078, smooth=5, band=0.004)
    b.again(); add_eyes(b, tree); b.ahead()
    add_hair(b)
    k.export(out)


if __name__ == "__main__":
    absol(*args())
