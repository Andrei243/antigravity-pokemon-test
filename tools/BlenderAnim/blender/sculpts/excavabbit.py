# Excavabbit (No. 2660 of our own, grown from Diggersby) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/excavabbit.py -- <the export's Excavabbit.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2660-Excavabbit.jpg): Diggersby grown into a digging machine of a
# rabbit: a great taupe body in brown fur like a pair of overalls, bib, straps and all, over a belly like a barrel; a
# broad head with pale jowls, wide buck teeth and a scowl under a strap of pale fur with a miner's lamp on it; clawed
# hands; and its two ears grown into arches as thick as its arms that end in scoops, hollow and dark within, with three
# iron nails to each. Everything is measured in the model's own height.
# `solid` (rings of points made into a closed piece), `eyes_of` (a pair of drawn eyes in five states) and `lit` are used
# by the other scripts of its lot through sibling("excavabbit").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, unit, spline, smoothstep, inside, outward, boxy, tri, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
states = sibling("raitenko").states
lick = sibling("kirinine").lick
so = sibling("somnarna")
tips = sibling("remedino").tips

GREY, LIGHT, SHADE, PALE = "#A19786", "#B0A695", "#857B6C", "#CFC5B2"
BROWN, BROWN2, DARK = "#534A40", "#473E35", "#38312B"
LINING, SCOOP = "#7A655C", "#332C27"
IRON, IRON2, IRON3 = "#474A47", "#6E726D", "#2C2E2C"
BAND, BANDSH, LAMP, TOOTH, NOSE, INK = "#E8DEC2", "#C9BC9A", "#FCF4B4", "#EBE1C6", "#6E5D52", "#1C1816"


# --- shared with the lot ---------------------------------------------------------------------------------------------
def solid(R):
    """Rings of points (n x m x 3) made into one closed piece, each end shut by a point at its middle."""
    n, m = R.shape[:2]; V = np.vstack([R.reshape(-1, 3), R[0].mean(0)[None], R[-1].mean(0)[None]])
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)]
    F += [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, n * m - m + j, n * m - m + (j + 1) % m] for j in range(m)]
    return outward((V, F))


def lit(V, F, tones, way=(0.25, -0.5, 0.83)):
    """Three tones by how each point's skin looks at the sky: tones from the shade to the light."""
    N = np.zeros_like(V)
    for f in F:
        a = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        N[f] += a
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return ramp(N @ unit(*way), [(-0.7, tones[0]), (0.0, tones[1]), (0.45, tones[1]), (0.95, tones[2])])


def within(O, frame):
    """The part of an outline that lies within a convex frame, so that an iris never stands over its own lids."""
    c = np.mean(frame, 0); G = sorted([np.array(q, float) for q in frame], key=lambda q: math.atan2(q[1] - c[1], q[0] - c[0])); H_ = []
    for q in G + G[:1]:                                                     # the frame's own convex turn, dents passed over
        while len(H_) > 1 and np.cross(np.append(H_[-1] - H_[-2], 0), np.append(q - H_[-1], 0))[2] <= 0:
            H_.pop()
        H_.append(q)
    P = [np.array(q, float) for q in O]
    for a, e in zip(H_, H_[1:]):
        n = np.array([-(e - a)[1], (e - a)[0]]); Q = []
        for p, q in zip(P, P[1:] + P[:1]):
            u, v = (p - a) @ n, (q - a) @ n
            if u >= 0:
                Q.append(p)
            if u * v < 0:
                Q.append(p + (q - p) * u / (u - v))
        P = Q
    return [tuple(q) for q in P]


def eyes_of(b, tree, place, normal, half, outline, layers, ink, brow=(0.3, 0.5), line=0.3, fine=0.012, head="head", rim=1.22, lashes=None, shut=None, base=0.0):
    """
    A pair of eyes laid on tree in the five states: outline in shares of half (u outward); layers are (outline in the
    same shares or None for the eye's own, colour or a function of u, v in shares, glow), the lowest first, over a rim of ink.
    shut: the closed eye's line where it lies on dark fur; base: how much higher all of it is laid.
    """
    a, h = half; E = [so.Face(tree, place, normal, s) for s in (1, -1)]
    for f in E:
        f.at = (lambda u, v, l, at=f.at: at(u, v, np.asarray(l) + base))
    smooth = lambda O, g=1.0: [(u * a * g, v * h * g) for u, v in spline([(*q, 0) for q in O], per=4, closed=True)[:, :2]]
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            L = [(smooth(outline, rim), ink, None, 0.0030)]; own = [(u * 0.985, v * 0.985) for u, v in smooth(outline)]
            for j, (O, c, glow) in enumerate(layers):
                q = smooth(O) if O is not None else smooth(outline)
                if O is not None and i and isinstance(c, str) and c == "#FFFFFF":
                    q = [(-u, v) for u, v in q]                                  # a glint stands on the same side of both
                if O is not None:
                    q = within(q, own)
                L.append((q, (lambda u, v, c=c: c(u / a, v / h)) if callable(c) else c, glow, 0.0046 + 0.0016 * j))
            so.eye(b, f, "eye" + sd, state, L, half, ink if shut is None or state in ("Open", "Fierce") else shut, brow=brow, bone=head, line=line, fine=fine)
            if state == "Open" and lashes:
                b.add("lid" + sd, so.cutout(f.at, so.stroke([(u * a, v * h) for u, v in lashes[0]], lashes[1]), 0.0046 + 0.0016 * len(layers), 0.006, fine), ink, head, fuse=False, surface="skin")
    states(b, lay)


def headband(b, name, tree, c, z, high, colour, edge, bone, lift=0.009, n=64, slope=0.0):
    """A band of fur or cloth drawn level round a head and lying on its skin all the way: its edges in their own tone."""
    A = np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi; X = [(-1, 0.1, 1), (-0.97, 0.75, 1), (-0.8, 1.05, 0), (0, 1.15, 0), (0.8, 1.05, 0), (0.97, 0.75, 1), (1, 0.1, 1)]; R, C = [], []
    for a in A:
        d = np.array([math.sin(a), -math.cos(a), 0]); row = []
        for u, h, e in X:
            q = np.array([c[0], c[1], z + slope * math.cos(a) + u * high / 2]); t = tree.ray_cast(Vector(q + d * 0.5), Vector(-d)); row.append(np.array(t[0]) + np.array(t[1]) * lift * h)
        R.append(row + [p - d * 0.014 for p in row[::-1]]); C.append([srgb(edge if e else colour) for _, _, e in X] + [srgb(edge)] * len(X))
    R = np.array(R); m = R.shape[1]; F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]
    b.add(name, outward((R.reshape(-1, 3), F)), None, bone, tint=np.array(C).reshape(-1, 3), fuse=False)


# --- the creature ----------------------------------------------------------------------------------------------------
H, HR = np.array([0, -0.045, 0.648]), np.array([0.14, 0.13, 0.118])


def add_body(b):
    b.add("belly", ell((0, -0.018, 0.295), (0.208, 0.2, 0.176)), BROWN, "body")
    b.add("chest", ell((0, 0.0, 0.455), (0.17, 0.132, 0.12)), GREY, "body")
    b.add("breast", ell((0.062, -0.075, 0.47), (0.082, 0.062, 0.058)), GREY, "body", mirror=True)
    b.add("shoulder", ell((0.135, 0.004, 0.5), (0.085, 0.085, 0.072)), GREY, "body", mirror=True)
    b.add("neck", ell((0, -0.01, 0.55), (0.12, 0.11, 0.07)), GREY, "body")
    b.add("rump", ell((0, 0.075, 0.24), (0.165, 0.115, 0.125)), BROWN, "body")
    b.add("thigh", ell((0.128, -0.006, 0.195), (0.106, 0.132, 0.122)), BROWN, "leg{s}", mirror=True)
    b.add("shin", tube([(0.14, 0.004, 0.13), (0.146, 0.002, 0.062)], [0.074, 0.064]), BROWN, "leg{s}", mirror=True)
    b.add("heel", ell((0.148, 0.01, 0.036), (0.064, 0.07, 0.036)), BROWN, "leg{s}", mirror=True)
    b.add("foot", ell((0.152, -0.075, 0.037), (0.072, 0.09, 0.037)), GREY, "leg{s}", mirror=True)
    for i, x in enumerate((-0.046, 0.0, 0.046)):
        b.add(f"toe{i}", ell((0.154 + x, -0.142 + 6 * x * x, 0.034), (0.0275, 0.044, 0.034)), GREY, "leg{s}", mirror=True)
    # the head: broad, all jowl, a pale cleft muzzle
    b.add("head", ell(H, HR), GREY, "head")
    b.add("jowl", ell((0.066, -0.055, 0.598), (0.098, 0.1, 0.078)), GREY, "head", mirror=True)
    b.add("muzzle", ell((0.041, -0.17, 0.606), (0.057, 0.05, 0.045)), PALE, "head", mirror=True)
    b.add("bridge", ell((0, -0.155, 0.648), (0.045, 0.045, 0.034)), GREY, "head")
    b.add("chin", ell((0, -0.14, 0.552), (0.06, 0.05, 0.035)), GREY, "head")
    on = ["belly", "chest", "breast", "shoulder", "neck", "rump", "thigh"]
    def overalls(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; front = smoothstep(0.05, -0.02, y)
        scoop = np.interp(x, [0, 0.05, 0.085, 0.13, 0.2], [0.4, 0.41, 0.45, 0.43, 0.41]) + 0.0055 * tri(P[:, 0] / 0.027)
        back = np.interp(x, [0, 0.06, 0.1, 0.15, 0.2], [0.46, 0.47, 0.5, 0.45, 0.41])
        bib = inside(z - (scoop * front + back * (1 - front)), 0.007)
        c = np.interp(z, [0.42, 0.5, 0.6], [0.108, 0.106, 0.092])
        strap = inside(np.abs(x - c) - 0.0265, 0.008) * inside(0.41 - z, 0.01) * (z < 0.62)
        return np.maximum(bib, strap)
    b.paint(overalls, BROWN, on=on)
    b.paint(lambda P: 0.55 * smoothstep(0.24, 0.1, P[:, 2]) * (P[:, 2] > 0.075), BROWN2, on=["belly", "rump", "thigh", "shin"])
    b.paint(lambda P: 0.5 * inside(np.abs(P[:, 0]) - 0.007, 0.008) * inside(np.abs(P[:, 2] - 0.475) - 0.045, 0.02) * (P[:, 1] < -0.06), SHADE, on=["chest", "breast"])
    b.paint(lambda P: 0.6 * smoothstep(0.575, 0.545, P[:, 2]) * (P[:, 1] > -0.13) * inside(P[:, 1] - 0.05, 0.03), SHADE, on=["neck", "chest"])
    b.paint(lambda P: 0.7 * inside(np.abs(P[:, 0]) - 0.0045, 0.005) * (P[:, 1] < -0.15) * inside(P[:, 2] - 0.625, 0.006), SHADE, on=["muzzle", "chin"])
    b.paint(lambda P: 0.45 * inside(P[:, 2] - 0.584 - 0.5 * np.abs(P[:, 0]), 0.008) * (P[:, 1] < -0.13), SHADE, on=["chin", "muzzle"])


def add_face(b, tree):
    b.add("nose", ell((0, -0.214, 0.65), (0.036, 0.02, 0.021), deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"tooth{s}", ell((0.0175 * s, -0.186, 0.552), (0.0168, 0.0105, 0.04), deform=boxy(4), sub=3), TOOTH, "head", fuse=False, surface="shell")
        Q = spline([np.array(tree.find_nearest(Vector((x * s, y, z)))[0]) for x, y, z in ((0.036, -0.21, 0.571), (0.066, -0.2, 0.578), (0.09, -0.17, 0.592), (0.112, -0.16, 0.612))], n=12)
        b.add(f"smirk{s}", outward(tube(Q, np.interp(np.linspace(0, 1, 12), [0, 0.5, 1], [0.0035, 0.0045, 0.002]), seg=6, per=1)), "#3B312C", "head", fuse=False, surface="skin")
        T = []
        for x, y, z, l in ((0.155, -0.03, 0.62, 0.036), (0.15, -0.035, 0.59, 0.036), (0.142, -0.035, 0.562, 0.034)):
            q = tree.find_nearest(Vector((x * s, y, z))); T.append((np.array(q[0]), np.array(q[1]), (0.55 * s, 0.35, -0.6), l))
        tips(b, f"cheek{s}", T, GREY, "head", w=0.026, off=0.3)
    tips(b, "crown", [(np.array(tree.find_nearest(Vector((x, -0.05, 0.9)))[0]), (0, 0, 1), (x * 6, 0.8, 0.35), 0.042) for x in (-0.028, 0.0, 0.03)], LIGHT, "head", w=0.021, off=0.5)
    headband(b, "strap", tree, (0, -0.045), 0.709, 0.052, BAND, BANDSH, "head")
    p, n = np.array([0, -0.163, 0.708]), unit(0, -1, 0.35)
    b.add("lampcase", lathe(p, n, [(0, -0.01), (0.037, -0.01), (0.037, 0.008), (0.031, 0.013), (0, 0.013)], seg=28), "#8E8468", "head", fuse=False, surface="metal")
    b.add("lamp", lathe(p, n, [(0, 0.0), (0.03, 0.0), (0.0285, 0.0165), (0.016, 0.0205), (0, 0.0215)], seg=28), LAMP, "head", fuse=False, glow=(0.6, 0.56, 0.3))


# the great ear on +X: its middle line from the crown up, out and over to the scoop; half its width and its thickness
EAR = [(0.058, -0.02, 0.72), (0.092, -0.016, 0.835), (0.158, -0.012, 0.945), (0.252, -0.012, 0.985), (0.345, -0.016, 0.93), (0.394, -0.022, 0.81), (0.404, -0.03, 0.675), (0.394, -0.034, 0.585)]
WIDE = [(0, 0.043), (0.12, 0.054), (0.3, 0.068), (0.5, 0.098), (0.68, 0.138), (0.82, 0.15), (0.92, 0.143), (0.97, 0.12), (1, 0.085)]
THICK = [(0, 0.032), (0.15, 0.034), (0.42, 0.05), (0.62, 0.078), (0.8, 0.094), (0.92, 0.086), (0.97, 0.066), (1, 0.034)]


def add_ears(b):
    n, m = 46, 40; L = spline(EAR, n=n); t = np.linspace(0, 1, n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    f = lambda q: np.interp(t, *zip(*q)); w, h = f(WIDE), f(THICK); Y = np.array([0.1, 1, 0]); a = np.linspace(0, 2 * math.pi, m, endpoint=False); G = np.zeros((n, m, 3)); C = np.zeros((n, m, 3))
    for i in range(n):
        y = Y - T[i] * (Y @ T[i]); y = unit(*y); o = np.cross(y, T[i]); o = o if o @ np.array([-T[i][2], 0, T[i][0]]) > 0 else -o
        c, s = np.cos(a), np.sin(a); u = np.sign(c) * np.abs(c) ** 0.86
        toes = smoothstep(0.72, 0.95, t[i]) * 0.2 * np.cos(u * 1.5 * 2 * math.pi / 1.5)       # three knuckles over the nails
        top = h[i] * (np.abs(s) ** 0.8) * (1 + toes)
        cup = smoothstep(0.1, 0.32, t[i]) * smoothstep(0.95, 0.78, t[i])
        low = -h[i] * 0.62 * np.abs(s) ** 0.7 + cup * h[i] * 1.18 * np.clip(1 - (u / 0.86) ** 2, 0, 1) ** 0.6
        r = np.where(s >= 0, top, low); G[i] = L[i] + y * (u * w[i])[:, None] + o * r[:, None]
        fur = smoothstep(-0.008, 0.008, t[i] - 0.655 - 0.042 * tri(u * 1.3 + 0.25) * (s >= -0.05) - 0.012 * (s < 0))[:, None]
        k = np.clip(0.55 + 0.45 * s, 0, 1); outer = srgb(SHADE) * (1 - k)[:, None] + srgb(GREY) * k[:, None]; outer = outer + (srgb(LIGHT) - outer) * (0.6 * np.exp(-((u + 0.25) / 0.3) ** 2) * (s > 0.2) * np.exp(-((t[i] - 0.45) / 0.2) ** 2))[:, None]
        bk = srgb(BROWN) * (0.86 + 0.18 * np.clip(np.cos(u * 2 * math.pi), -1, 1) * smoothstep(0.7, 0.92, t[i]))[:, None]
        q = outer * (1 - fur) + bk * fur
        ins = ((s < -0.02) * smoothstep(0.9, 0.8, np.abs(u)) * smoothstep(0.06, 0.12, t[i]) * smoothstep(0.95, 0.9, t[i]))[:, None]
        dark = smoothstep(0.0, 0.02, t[i] - 0.6 - 0.05 * (1 - u * u))[:, None]; C[i] = q * (1 - ins) + (srgb(LINING) * (1 - dark) + srgb(SCOOP) * dark) * ins
    V, F = solid(G); tint = np.vstack([C.reshape(-1, 3), C[0].mean(0)[None], srgb(BROWN2)[None]])
    b.add("ear", (V, F), None, "ear{s}", tint=np.clip(tint, 0, 1), fuse=False, mirror=True)
    # the nails: three hooks of iron, each as thick at its root as a finger, bending in toward the hollow
    e, d = L[-1], T[-1]
    for i, (y, ln, x) in enumerate(((-0.082, 0.15, 0.012), (0.004, 0.185, 0.02), (0.088, 0.145, 0.012))):
        p = e + np.array([x, y, 0.03 if i == 1 else 0.052]); g = unit(0.02, y * 1.2, -1)
        V, F = lick([p, p + g * ln * 0.3 + (0.014, 0, 0), p + g * ln * 0.68 + (0.006, 0, 0), p + g * ln * 1.05 + (-0.03, 0, 0)], [0.031, 0.034, 0.024, 0.0018], (0, 1, 0), 0.94)
        b.add(f"nail{i}", (V, F), None, "ear{s}", tint=lit(V, F, (IRON3, IRON, IRON2), (0.55, -0.6, 0.5)), fuse=False, mirror=True, surface="metal")


def add_tail(b):
    """A thick round brush of a tail held up behind, brown over pale, short points at its end."""
    V, F = tube([(0, 0.15, 0.235), (0.012, 0.225, 0.24), (0.03, 0.285, 0.28), (0.042, 0.3, 0.33)], [0.045, 0.069, 0.068, 0.045], seg=18, per=6); k = smoothstep(0.02, -0.02, V[:, 2] - 0.215 - 0.7 * np.clip(V[:, 1] - 0.23, 0, 1) + 0.008 * tri(V[:, 0] / 0.03))[:, None]
    b.add("tailcore", outward((V, F)), None, "body", tint=srgb(BROWN) * (1 - k) + srgb(GREY) * k, fuse=False)
    for i, (P, R, c) in enumerate((([(0.03, 0.26, 0.29), (0.045, 0.3, 0.33), (0.055, 0.305, 0.37), (0.06, 0.295, 0.41)], [0.045, 0.05, 0.034, 0.002], BROWN), ([(0.045, 0.25, 0.27), (0.075, 0.29, 0.3), (0.092, 0.3, 0.335), (0.1, 0.295, 0.37)], [0.036, 0.04, 0.027, 0.002], BROWN2),
                                   ([(0.0, 0.25, 0.27), (0.002, 0.3, 0.305), (0.004, 0.315, 0.345), (0.002, 0.312, 0.38)], [0.036, 0.04, 0.027, 0.002], BROWN2), ([(0.03, 0.27, 0.25), (0.05, 0.325, 0.27), (0.062, 0.345, 0.3), (0.07, 0.35, 0.33)], [0.034, 0.036, 0.025, 0.002], GREY), ([(0.0, 0.26, 0.235), (0.006, 0.32, 0.25), (0.01, 0.342, 0.275), (0.012, 0.35, 0.305)], [0.032, 0.034, 0.024, 0.002], GREY))):
        b.add(f"tail{i}", lick(P, R, (1, -0.2, 0), 0.8), c, "body", fuse=False)


def add_arms(b):
    b.add("delt", ell((0.198, 0.0, 0.485), (0.066, 0.076, 0.078)), GREY, "arm{s}", mirror=True)
    b.add("upper", tube([(0.2, 0.0, 0.475), (0.236, 0.002, 0.41), (0.252, -0.012, 0.36)], [0.066, 0.064, 0.056]), GREY, "arm{s}", mirror=True)
    b.add("fore", tube([(0.252, -0.012, 0.36), (0.262, -0.055, 0.305), (0.248, -0.1, 0.262)], [0.056, 0.065, 0.047]), GREY, "arm{s}", mirror=True)
    b.add("hand", ell((0.243, -0.122, 0.238), (0.05, 0.052, 0.046)), GREY, "arm{s}", mirror=True)
    b.paint(lambda P: 0.4 * smoothstep(0.4, 0.36, P[:, 2]) * smoothstep(0.32, 0.36, P[:, 2]), SHADE, on=["upper", "fore"])
    for i, (x, y, z, d) in enumerate(((0.282, -0.142, 0.226, (0.16, -0.62, -0.75)), (0.255, -0.16, 0.214, (0.04, -0.7, -0.75)), (0.226, -0.158, 0.214, (-0.08, -0.65, -0.75)), (0.2, -0.128, 0.246, (-0.5, -0.65, -0.35)))):
        p = np.array([x, y, z]); d = unit(*d); l = 0.074 if i < 3 else 0.06
        b.add(f"knuckle{i}", ell(p, (0.0205, 0.0215, 0.0205), sub=3), GREY, "arm{s}", mirror=True)
        V, F = lick([p, p + d * l * 0.45 + (0, -0.006, 0.004), p + d * l * 0.8, p + d * l * 1.12 + (-0.006, 0.014, -0.006)], [0.0165, 0.0175, 0.0125, 0.0015], (1, 0, 0), 0.9)
        b.add(f"claw{i}", (V, F), None, "arm{s}", tint=lit(V, F, (IRON3, IRON, IRON2)), fuse=False, mirror=True, surface="metal")


SCOWL = [(-1.0, -0.5), (-0.5, -0.14), (0.05, 0.26), (0.6, 0.66), (1.02, 0.78), (1.06, 0.05), (0.75, -0.7), (0.1, -0.98), (-0.6, -0.92)]


def excavabbit(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.69)
    add_body(b); tree = b.skin(0.0095)
    add_face(b, tree); add_ears(b); add_tail(b)

    b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.045)
    eyes_of(b, tree, (0.066, -0.158, 0.66), (0.5, -0.86, 0.06), (0.033, 0.0275), SCOWL,
            [(None, "#F4EFD6", None), (so.oval(0.44, 0.62, (-0.12, -0.12), n=16), "#1B1614", None), (so.oval(0.15, 0.2, (0.02, 0.1), n=10), "#FFFFFF", None)], INK, brow=(0.1, 0.62), line=0.34, rim=1.2)
    add_arms(b)
    b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.03, name="arms")
    k.export(out)


if __name__ == "__main__":
    excavabbit(*args())
