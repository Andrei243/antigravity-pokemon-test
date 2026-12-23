# Anodion (No. 2311 of our own, grown from Plusle) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/anodion.py -- <the export's Anodion.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2311-Anodion.jpg): Plusle's cream mouse drawn up into a standing
# hare: a small round head on a narrow neck and a pear of a body with great haunches; the round ear-roots gone, the ears
# long and broadening to ragged red tips, pink within; the red cheeks have become two glowing pompoms standing out at its
# jaw, and the plus on the tail four more grown into one, carried at the end of a brush of cream fur. A white blaze and
# a white front, brown eyes under two small brown brow marks, a small closed smile.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, smoothstep, unit, spline, spread, on_ell, outward, sibling, args

Bird = sibling("glacirune").Bird
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick = sibling("kirinine").lick

CREAM, SHADE, WHITE = "#F4E0AA", "#E6CC90", "#FDF5E8"
RED, LINING, LINE = "#F0393A", "#DE9C88", "#6E4138"
POM = ("#FFB9AE", "#FA6A64", "#E8383C")                       # a pompom's heart, its body, its tips
BROWN, DARK = "#8A4F3C", "#2A1614"
CAM = unit(0.52, -0.85, 0.17)

H, HR = np.array([0.0, -0.016, 0.42]), np.array([0.099, 0.089, 0.088])
OVAL = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]


def pom(c, r, n=46, deep=0.24, seed=0.0, sub=4):
    """A ball of short fur: n tufts over a ball, each a cone with its valley round it. The shape and each point's height
    from valley (0) to tip (1)."""
    V, F = ell((0, 0, 0), (1, 1, 1), sub=sub)
    D = spread(n, turn=seed); near = np.sort(np.arccos(np.clip(V @ D.T, -1, 1)), axis=1)[:, 0]
    h = np.clip(1 - near / (2.05 / math.sqrt(n)), 0, 1)
    return (np.array(c, float) + V * (r * (1 - deep * 0.45 + deep * h ** 1.15))[:, None], F), h, V


def add_pom(b, name, balls, bone, tones=POM, heart=None, mirror=False, n=46, sub=4):
    """Pompoms of one light joined into one piece: pale at the heart of what either camera sees, deep at the tufts' tips.
    balls: (middle, radius) each; heart: where the pale lies when they are parts of one figure."""
    Vs, Fs, T, at = [], [], [], 0
    a, m, z = (srgb(t) for t in tones)
    for i, (c, r) in enumerate(balls):
        (V, F), h, N = pom(c, r, n, seed=i * 0.7, sub=sub)
        if heart is None:
            w = smoothstep(0.55, 0.98, np.abs(N @ CAM))
        else:
            w = 1 - smoothstep(0.35, 1.5, np.linalg.norm(V - np.array(heart), axis=1) / r)
        C = m * (1 - w[:, None]) + a * w[:, None]
        q = (0.5 * smoothstep(0.5, 1.0, 1 - h) * (1 - 0.35 * w))[:, None]                 # the valleys between the tufts drawn dark
        T.append(C * (1 - q) + z * q); Vs.append(V); Fs += [[j + at for j in f] for f in F]; at += len(V)
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.vstack(T), fuse=False, mirror=mirror, glow=tones[1])


# ==== the ears: along a line that leans out, broadening to a round tip =======================================================
EAR = np.array([(0.04, 0.0, 0.478), (0.054, 0.004, 0.535), (0.073, 0.008, 0.6), (0.104, 0.012, 0.668), (0.137, 0.016, 0.716)])
EARW = [0.026, 0.0315, 0.041, 0.048, 0.0405]


def add_ears(b):
    b.add("ear", blade(EAR, EARW, (0.12, 1, 0), 0.46), CREAM, "ear{s}", mirror=True)
    L = spline(EAR, per=16); s = np.linspace(0, 1, len(L))
    def tip(P):
        Q = P * (1, 1, 1.0); Q = np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]])
        d = ((Q[:, None] - L[None]) ** 2).sum(2); i = d.argmin(1)
        T = np.gradient(L, axis=0)[i]; T /= np.linalg.norm(T, axis=1, keepdims=True)
        side = (Q - L[i]) @ np.array([0, 1, 0]) * 0 + np.cross(T, (0, -1.0, 0))[:, 0] * (Q - L[i])[:, 0] + np.cross(T, (0, -1.0, 0))[:, 2] * (Q - L[i])[:, 2]
        zig = 0.03 * np.abs(((side / 0.021) % 1.0) * 2 - 1)
        return inside(0.665 + zig - s[i], 0.014)
    b.paint(tip, RED, on=["ear"])
    # the ragged edge of the red tips
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = np.interp(s, np.linspace(0, 1, 5), EARW)
    for i, (t, g, ln) in enumerate(((0.78, 1, 0.02), (0.87, 1, 0.022), (0.96, 1, 0.022), (0.83, -1, 0.02), (0.93, -1, 0.022), (0.97, -1, 0.016))):
        j = int(t * (len(L) - 1)); n = np.cross(T[j], (0, -1, 0)) * g; d = unit(*(T[j] * 1.0 + n * 0.55))
        o = L[j] + n * W[j] * 0.72 + (T[j] * W[j] * 0.75 if g == 0 or t > 0.97 else 0)
        b.add(f"eartuft{i}", lick([o - d * 0.012, o + d * ln * 0.35, o + d * ln * 0.7, o + d * ln], [0.0125, 0.0135, 0.008, 0.0012], (0, 1, 0), 0.7), RED, "ear{s}", fuse=False, mirror=True)


def add_lining(b, tree):
    front = caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    L = spline(EAR, per=8); s = np.linspace(0, 1, len(L)); keep = [i for i in range(len(L)) if 0.16 <= s[i] <= 0.84][::2]
    T = np.gradient(L, axis=0); up, dn = [], []
    for i in keep:
        t = (s[i] - 0.16) / 0.68; w = 0.027 * math.sin(math.pi * min(t, 1) ** 1.25) ** 0.7 + 0.002; n = unit(T[i][2], 0, -T[i][0])
        up.append((L[i][0] + n[0] * w, L[i][2] + n[2] * w)); dn.append((L[i][0] - n[0] * w, L[i][2] - n[2] * w))
    b.add("lining", cutout(front, up + dn[::-1], 0.0022, 0.008, 0.014), LINING, "ear{s}", fuse=False, mirror=True, surface="skin")


# ==== the body =====================================================================================================================
def add_body(b):
    b.add("neck", tube([(0, 0.004, 0.27), (0, 0.0, 0.32), (0, -0.006, 0.37)], [0.05, 0.043, 0.046]), CREAM, "body")
    b.add("chest", ell((0, 0.003, 0.262), (0.059, 0.052, 0.07)), CREAM, "body")
    b.add("trunk", ell((0, 0.01, 0.182), (0.086, 0.08, 0.094)), CREAM, "body")
    b.add("thigh", ell((0.063, 0.004, 0.147), (0.048, 0.061, 0.068), rot=(0, 10, 0)), CREAM, "leg{s}", mirror=True)
    b.add("shin", tube([(0.064, 0.012, 0.115), (0.069, 0.02, 0.068), (0.07, 0.002, 0.034)], [0.04, 0.0285, 0.027]), CREAM, "leg{s}", mirror=True)
    b.add("foot", ell((0.073, -0.032, 0.022), (0.0315, 0.054, 0.0225)), CREAM, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.0175, 0, 0.0175)):
        b.add(f"toe{i}", ell((0.073 + dx, -0.072 + 18 * dx * dx, 0.0185), (0.0118, 0.0165, 0.0165)), CREAM, "leg{s}", mirror=True)
    # the white front, from the throat to between the haunches
    def front(P):
        w = np.interp(P[:, 2], [0.105, 0.125, 0.17, 0.24, 0.29, 0.315], [0.0, 0.03, 0.05, 0.041, 0.031, 0.0])
        return inside(np.abs(P[:, 0]) - w, 0.0028) * (P[:, 1] < -0.02) * (P[:, 2] > 0.105) * (P[:, 2] < 0.316)
    b.paint(front, WHITE, on=["neck", "chest", "trunk", "thigh"])


def add_arms(b):
    b.add("arm", tube([(0.04, -0.004, 0.282), (0.068, -0.02, 0.238), (0.078, -0.054, 0.204), (0.072, -0.078, 0.186)], [0.022, 0.0245, 0.0215, 0.0215]), CREAM, "arm{s}", mirror=True)


def add_head(b):
    def shape(V):                                                                # fuller at the cheeks, a little narrower at the brow
        V = V.copy(); V[:, 0] *= 1 - 0.1 * V[:, 2]; return V
    b.add("head", ell(H, HR, deform=shape), CREAM, "head")
    b.add("muzzle", ell(H + (0, -0.066, -0.028), (0.036, 0.027, 0.024)), CREAM, "head")


def add_face(b, tree):
    tilt = unit(0, 0.88, -0.48); up = unit(0, 0.48, 0.88)
    brow = caster(tree, lambda u, v: (H + np.array([u, 0, 0]) + up * v - tilt * 0.35, tilt))
    # the blaze: from the crown down between the eyes, narrowing to the nose
    half = [(0.0, 0.073), (0.02, 0.072)] + [(x, z) for x, z, _ in spline([(0.034, 0.068, 0), (0.037, 0.055, 0), (0.029, 0.034, 0), (0.0175, 0.008, 0), (0.0125, -0.012, 0)], per=5)] + [(0.0, -0.024)]
    b.add("blaze", cutout(brow, half + [(-u, v) for u, v in half[-2:0:-1]], 0.0016, 0.007, 0.014), WHITE, "head", fuse=False)
    for s in (1, -1):
        a = np.radians(np.arange(0, 360, 30)); c, d = np.cos(a) * 0.0125, np.sin(a) * 0.0075; t = 0.42 * s
        b.add(f"browmark{s}", cutout(brow, [(0.043 * s + x * math.cos(t) - y * math.sin(t), 0.0175 + x * math.sin(t) + y * math.cos(t)) for x, y in zip(c, d)], 0.0034, 0.007, 0.01), "#B07A5E", "head", fuse=False)
    face = caster(tree, lambda u, v: (np.array([u, -0.45, v]), np.array([0, 1.0, 0])))
    p = face([0.0], [H[2] - 0.0155], [0.0])[0]
    b.add("nose", ell(p, (0.0105, 0.0075, 0.0075), deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), "#C4705F", "head", fuse=False, surface="skin")
    P = [(0.0, -0.034), (0.0095, -0.0405), (0.02, -0.0385), (0.0285, -0.0305)]
    L = face([x for x, z in P], [H[2] + z for x, z in P], [0.0012] * 4)
    b.add("smile", outward(tube(L, [0.0028, 0.0031, 0.0029, 0.0016], seg=8, per=5)), LINE, "head", fuse=False, mirror=True, surface="skin")
    # a tuft at the crown, another at the breast
    for i, (x, d, ln) in enumerate(((0.0, (0.1, -0.75, 0.85), 0.048), (0.014, (0.75, -0.55, 0.8), 0.042), (-0.014, (-0.7, -0.6, 0.8), 0.038))):
        o = H + (x, -0.012, HR[2] - 0.006); d = unit(*d)
        b.add(f"crown{i}", lick([o - d * 0.01, o + d * ln * 0.45, o + d * ln * 0.75 + (0, 0, 0.003), o + d * ln], [0.0115, 0.0105, 0.0058, 0.0012], (0, 1, 0), 0.7), CREAM, "head", fuse=False)


# ==== the tail: a brush of fur back and out to +X, the four pompoms at its end ================================================
TAIL = np.array([(0.0, 0.062, 0.13), (0.028, 0.105, 0.112), (0.068, 0.142, 0.118), (0.104, 0.164, 0.156), (0.124, 0.172, 0.205)])
TAILR = [0.02, 0.037, 0.048, 0.034, 0.015]
SIGN = np.array([0.134, 0.17, 0.268])


def add_tail(b):
    b.add("tail", tube(TAIL, TAILR), CREAM, "tail")
    L = spline(TAIL, per=8); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, 5), TAILR)
    i = 0
    for row, j in enumerate((5, 10, 15, 20, 25)):
        for a in np.arange(0, 360, 60) + 30 * (row % 2):
            x, y = unit(*np.cross(T[j], (0, 0, 1))), None; y = np.cross(x, T[j]); n = x * math.cos(math.radians(a)) + y * math.sin(math.radians(a))
            ln = 0.056 if row < 4 else 0.044; m = min(j + 7, len(L) - 1); r = R[j]
            o = L[j] + n * r * 0.86; e = L[m] + n * (R[m] + 0.011) + T[m] * (0.012 if m == len(L) - 1 else 0.0)
            d = unit(*(e - o)); w = 0.0175 if row < 4 else 0.0135
            b.add(f"brush{i}", lick([o - d * 0.012 - n * 0.004, o + d * ln * 0.3 + n * 0.003, o + d * ln * 0.68 + n * 0.004, o + d * ln + n * 0.006], [w * 0.8, w, w * 0.68, 0.0014], n, 0.6),
                  (CREAM, "#F8E8BE", "#ECD59E")[i % 3], "tail", fuse=False)
            i += 1
    # the plus: its flat turned to the front camera
    f = unit(0.55, -0.83, 0.05); x = unit(*np.cross((0, 0, 1.0), f)); u = np.cross(f, x)
    q = 0.0415
    add_pom(b, "plus", [(SIGN + o, 0.0375) for o in (x * q, -x * q, u * q, -u * q)] + [(SIGN, 0.029)], "tail", heart=SIGN, n=34)


def look(u, v):
    C = np.tile(srgb(BROWN), (len(u), 1))
    C[v > 0.28 + 0.1 * u] = srgb("#5C3026")
    C[np.hypot((u + 0.06) / 0.52, (v - 0.02) / 0.56) < 1] = srgb(DARK)
    C[np.hypot((u + 0.3) / 0.3, (v - 0.42) / 0.28) < 1] = (1, 1, 1)
    C[np.hypot((u - 0.34) / 0.17, (v + 0.46) / 0.15) < 1] = srgb("#E9C4AE")
    C[np.hypot(u, v) > 0.86] = srgb(DARK)
    return C


def anodion(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_head(b); add_ears(b)
    tree = b.skin(0.005)
    add_lining(b, tree); add_face(b, tree)
    add_body(b); add_arms(b); add_tail(b)
    add_pom(b, "cheek", [((0.116, -0.032, 0.38), 0.051)], "head", mirror=True)
    b.build(voxel=0.005, smooth=4, band=0.005, wband=0.03)
    E = []
    for s in (1, -1):
        d = unit(0.47 * s, -0.86, 0.02); p, n = on_ell(H, HR, d)
        n = unit(0.42 * s, -0.9, 0.02); E.append((steady(k, p, n, reach=0.0024), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0205, 0.0265), OVAL, look, CREAM, DARK, rimwide=0.96, shut=1.0, line=0.2, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    anodion(*args())
