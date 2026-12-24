# Alakazam sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/alakazam.py -- <the export's Alakazam.glb> <out.glb>
#
# From the 3D picture: Kadabra grown past its belly and its tail into a gaunt sage. The head is a third of it: a broad skull
# with two long horns of ears flung wide, a spike out of each cheek, and a face that runs down in one wedge to the tip of a
# long nose; from there a moustache as wide as the whole figure is tall, a thread at the nose and a torn brush at each end.
# Brown plates over a narrow chest and waist, hoods on the shoulders, cuffs on the forearms, caps on the knees; golden hips,
# thin thighs, and shins that widen into great three-clawed feet. Each hand hangs over a silver spoon, the bowls turned in.
#
# The head's frame, the hands' grip, the spoons and the feet are Kadabra's (kadabra.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, lathe, srgb, inside, smoothstep, unit, tri, spline, frames, outward, sibling, args

K = sibling("kadabra")
put, ball, lay_look, steady, surface_of, Turned = K.put, K.ball, K.lay_look, K.steady, K.surface_of, K.Turned
GOLD, GOLDDK, GOLDLT, BROWN, BROWNDK, BROWNLT, INK = K.GOLD, K.GOLDDK, K.GOLDLT, K.BROWN, K.BROWNDK, K.BROWNLT, K.INK
VOXEL, SMOOTH = 0.0084, 4

H, HR = np.array([0, -0.03, 0.965]), np.array([0.146, 0.132, 0.125])
YAW, NOD, NECK = 8.0, 0.0, np.array([0, 0.0, 0.86])
# each side's joints, written on +X: S E W the arm's, C where its hand holds the spoon, B the way the spoon's bowl lies
JOINTS = {1: dict(S=(0.148, 0.0, 0.79), E=(0.292, 0.07, 0.715), W=(0.392, -0.05, 0.655), C=(0.418, -0.135, 0.592), B=(-0.95, -0.22, -0.06), hip=(0.07, 0.0, 0.47), knee=(0.252, -0.12, 0.43), ankle=(0.27, 0.03, 0.115), yaw=30),
          -1: dict(S=(0.148, -0.01, 0.79), E=(0.3, 0.03, 0.71), W=(0.392, -0.105, 0.672), C=(0.41, -0.195, 0.618), B=(-0.96, -0.12, -0.1), hip=(0.07, -0.01, 0.47), knee=(0.244, -0.168, 0.435), ankle=(0.262, -0.034, 0.115), yaw=22)}
# his moustache in the head's own frame, on +X: its line, its half widths
MOUSTACHE = [(0.008, -0.272, 0.706), (0.075, -0.268, 0.684), (0.16, -0.255, 0.708), (0.245, -0.238, 0.776), (0.325, -0.222, 0.852), (0.4, -0.21, 0.9)]
MWIDE, MFACE = [0.011, 0.016, 0.028, 0.051, 0.077, 0.094], (0.12, -0.96, 0.25)


def brushed(P, half, thick, face, teeth=5, torn=0.19, m=46, comb=0.24):
    """A lock that widens into a torn brush: along P, half its half width at each point, thick its thickness; its end runs out
    into teeth, the middle ones longest, each torn that share of the lock's length."""
    P = spline(P, n=61); w = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(half)), half); T, A, B = frames(P, face=face)
    u = np.linspace(-1, 1, m); n = 34; L = 60.0; V = []
    reach = 1.0 + torn * (0.5 + 0.5 * tri(u * teeth / 2 + (0.5 if teeth % 2 else 0.0))) * (1.0 - 0.3 * u ** 2) - torn * 0.42
    def at(s, j, h):
        q = s * reach[j]; i = min(q, 1.0) * L; a = int(min(i, 59)); f = i - a; go = lambda X: X[a] * (1 - f) + X[a + 1] * f
        over = max(q - 1.0, 0.0) * np.linalg.norm(P[-1] - P[-12]) * L / 11.0
        W = go(w) if w.ndim == 1 else 0; c = go(P) + T[-1] * over + A[a] * u[j] * (W + over * 0.35)
        fat = np.interp(min(q, 1.0), np.linspace(0, 1, len(thick)), thick) * math.sqrt(max(1 - u[j] ** 2, 0)) * (1 - comb * (0.5 + 0.5 * math.cos(u[j] * teeth * math.pi)) * min(q * 1.3, 1)) * (1 - max((s - 0.72) / 0.28, 0) ** 2 * 0.94)
        return c + B[a] * fat * h
    s = np.linspace(0, 1, n)
    top = [[at(x, j, 1) for j in range(m)] for x in s]; low = [[at(x, j, -1) for j in range(1, m - 1)] for x in s]
    V = [p for a, b in zip(top, low) for p in a + b[::-1]]; c = 2 * m - 2
    F = [[i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j] for i in range(n - 1) for j in range(c)]
    F += [[c - 1, 1, 0]] + [[c - j, c - 1 - j, j + 1, j] for j in range(1, m - 2)] + [[m, m - 1, m - 2]]
    e = (n - 1) * c; F += [[e, e + 1, e + c - 1]] + [[e + j, e + j + 1, e + c - 1 - j, e + c - j] for j in range(1, m - 2)] + [[e + m - 2, e + m - 1, e + m]]
    return outward((np.array(V), F))


def add_body(k):
    k.add("hips", ell((0, 0.002, 0.478), (0.112, 0.094, 0.068)), GOLD, "body")
    k.add("crotch", ell((0, -0.004, 0.425), (0.07, 0.072, 0.058)), GOLD, "body")
    k.add("neck", tube([(0, 0.004, 0.76), (0, -0.006, 0.9)], [0.07, 0.078]), GOLD, "body")
    def plate(name, profile, colour, deep, bulge=0.0):
        V, F = lathe((0, 0, 0), (0, 0, 1), profile, seg=56); V[:, 1] = V[:, 1] * deep - 0.004 - bulge * np.exp(-((V[:, 2] - 0.7) / 0.055) ** 2) * (V[:, 1] < 0)
        k.add(name, outward((V, F)), colour, "body", fuse=False, surface="shell")
    plate("waist", [(0, 0.5), (0.092, 0.5), (0.105, 0.51), (0.109, 0.535), (0.104, 0.565), (0.094, 0.582), (0, 0.582)], BROWN, 0.84)
    plate("chest", [(0, 0.565), (0.096, 0.565), (0.114, 0.574), (0.132, 0.606), (0.152, 0.67), (0.157, 0.72), (0.148, 0.77), (0.122, 0.812), (0.088, 0.836), (0, 0.842)], BROWN, 0.84, 0.022)


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle"))
        put(k, s, "thigh", tube([hip, (hip + kn) / 2 + (0, 0, 0.004), kn], [0.068, 0.05, 0.045]), GOLD, "leg{s}")
        put(k, s, "shin", tube([kn, kn * 0.65 + an * 0.35 + (0, 0.014, 0), kn * 0.3 + an * 0.7 + (0, 0.008, 0), an, an + (0, -0.004, -0.045)], [0.05, 0.053, 0.057, 0.068, 0.072]), GOLD, "leg{s}")
        d = unit(*(an - kn)); q = kn - d * 0.075; L = 0.168                                    # the cap: a thimble over the knee, its rim round the shin
        put(k, s, "cap", lathe(q, d, [(0, -0.012), (0.036, -0.004), (0.062, 0.022), (0.076, 0.062), (0.079, 0.1), (0.074, 0.13), (0.079, 0.146), (0.076, L - 0.006), (0.066, L), (0.055, L - 0.02), (0, L - 0.02)], seg=32), BROWN, "leg{s}", fuse=False, surface="shell")
        K.foot(k, s, an, J["yaw"], 0.17, 0.043, GOLD, "leg{s}", claws=0.066, spread=(-42, 0, 42), heel=0.55, broad=2.3)
        w = math.radians(J["yaw"]); b = -np.array([math.sin(w), -math.cos(w), 0]); K.claw(k, s, "heelclaw", np.array([an[0], an[1], 0.036]) + b * 0.118, b, (0, 0, -1), 0.05, 0.026, "leg{s}")


def add_arms(k):
    for s, J in JOINTS.items():
        S, E, W, C = (np.array(J[n]) for n in "SEWC")
        put(k, s, "upper", tube([S, (S + E) / 2, E], [0.045, 0.04, 0.037]), GOLD, "arm{s}")
        put(k, s, "fore", tube([E, (E + W) / 2, W, W * 0.5 + C * 0.5 + (0, 0, 0.02)], [0.036, 0.036, 0.036, 0.034]), GOLD, "arm{s}")
        d = unit(*(E - S)); L = 0.15
        put(k, s, "hood", lathe(S - d * 0.05, d, [(0, -0.05), (0.05, -0.038), (0.084, -0.004), (0.104, 0.045), (0.108, 0.1), (0.1, L - 0.012), (0.096, L), (0.082, L), (0.074, L - 0.03), (0, L - 0.034)], seg=36), BROWN, "arm{s}", fuse=False, surface="shell")
        d = unit(*(W - E)); L = np.linalg.norm(W - E) + 0.03
        put(k, s, "cuff", lathe(E - d * 0.01, d, [(0, -0.012), (0.042, -0.01), (0.054, 0.012), (0.056, 0.04), (0.05, 0.06), (0.056, 0.074), (0.07, 0.1), (0.074, L * 0.8), (0.067, L - 0.006), (0.058, L), (0, L)], seg=32), BROWN, "arm{s}", fuse=False, surface="shell")
        # the hand hangs over the spoon from above: three thick fingers before it, the thumb down behind toward the bowl
        h = unit(*J["B"]); K.grip(k, s, "hand", C, h, (0.1, 0.25, 1.0), 0.062, GOLD, "arm{s}", wide=1.0)
        b = C + h * 0.058 + (0, 0.02, 0.03); put(k, s, "thumb", outward(tube([b, b + h * 0.045 + (0, 0.0, -0.025), b + h * 0.07 + (0, -0.012, -0.085)], [0.02, 0.0195, 0.015], seg=12, per=5)), GOLD, "arm{s}", fuse=False)
        K.spoon(k, s, "spoon", C, h, 0.262, 0.13, "arm{s}", face=(0.3, -0.9, 0.3) if s > 0 else (-0.6, -0.8, 0.3), bowl=(0.066, 0.036, 0.098))


def add_head(k):
    t = Turned(k, NECK, YAW, NOD)
    t.add("head", ell(H, HR), GOLD)
    t.add("face", ell((0, -0.085, 0.895), (0.098, 0.09, 0.085)), GOLD)
    t.add("nose", tube([(0, -0.1, 0.93), (0, -0.165, 0.868), (0, -0.215, 0.79), (0, -0.25, 0.725), (0, -0.262, 0.698)], [0.092, 0.062, 0.036, 0.022, 0.015]), GOLD)
    t.add("brow", tube([(0.018, -0.158, 0.93), (0.06, -0.142, 0.954), (0.112, -0.09, 0.978)], [0.015, 0.018, 0.012]), GOLD, mirror=True)
    # a spike out of each cheek, level with the eyes
    t.add("cheek", blade([(0.075, -0.05, 0.93), (0.135, -0.055, 0.915), (0.185, -0.056, 0.905), (0.236, -0.05, 0.9)], [0.075, 0.056, 0.03, 0.004], (0, 1, 0), 0.72), GOLD, mirror=True)
    # the ears: long horns from the corners of the crown, flung wide
    t.add("ear", blade([(0.082, -0.01, 1.03), (0.13, 0.006, 1.105), (0.19, 0.022, 1.182), (0.25, 0.036, 1.25), (0.276, 0.042, 1.28)], [0.075, 0.053, 0.034, 0.016, 0.006], (0, 1, 0), 0.8), GOLD, mirror=True, bone="ear{s}")
    return t


def moustache(t, line=MOUSTACHE, wide=MWIDE, **kw):
    """His brushes; the female's script lays a shorter pair in their place."""
    t.add("moustache", brushed(line, wide, [0.009, 0.0125, 0.015, 0.016, 0.0145, 0.011], unit(*MFACE), **kw), GOLDLT, mirror=True, fuse=False)


def add_marks(k, t, tree):
    for s in (1, -1):
        L = t.at([(s * a, b, c) for a, b, c in ((0.036, -0.21, 0.9), (0.03, -0.226, 0.845), (0.021, -0.246, 0.785), (0.013, -0.262, 0.735))])
        K.drawn(k, tree, f"noseline{s}", L, [0.0035, 0.0034, 0.0028, 0.001], GOLDDK, "head", lift=-0.0005, o=t.to((-0.25 * s, 1, -0.1)))
        k.add(f"nostril{s}", outward((t.at(ell((s * 0.0085, -0.277, 0.702), (0.0042, 0.004, 0.0058), sub=2)[0]), ell((0, 0, 0), (1, 1, 1), sub=2)[1])), INK, "head", fuse=False)


EYE = [(-1.0, -0.5), (-0.3, -0.02), (0.4, 0.48)] + [tuple(p[:2]) for p in spline([(1.0, 0.92, 0), (0.94, 0.2, 0), (0.66, -0.42, 0), (0.18, -0.8, 0), (-0.42, -0.9, 0), (-1.0, -0.5, 0)], per=4)[:-1]]


def eye(u, v):
    c = np.tile(srgb("#F6F6F2"), (len(u), 1))
    for d, col, e in ((np.hypot((u + 0.18) / 0.19, (v + 0.12) / 0.62) - 1, INK, 0.12), (-(v - 0.19 - 0.7 * u + 0.16) , INK, 0.05)):
        m = inside(d, e)[:, None]; c = c * (1 - m) + srgb(col) * m
    return c


def shades(k):
    k.paint(lambda P: 0.45 * smoothstep(0.02, 0.11, P[:, 1]) * (P[:, 2] > 0.85), GOLDDK, on=["head", "ear"])
    k.paint(lambda P: 0.5 * np.exp(-((P[:, 2] - 1.03) / 0.05) ** 2) * (P[:, 1] < -0.03), GOLDLT, on=["head"])
    k.paint(lambda P: 0.55 * smoothstep(0.13, 0.03, P[:, 2]), GOLDDK, on=["shin", "instep"])


def alakazam(src, out, tache=moustache):
    k = Kit(src, coat="skin")
    add_body(k)
    t = add_head(k)
    tree = surface_of(k, VOXEL, SMOOTH)
    add_marks(k, t, tree)
    tache(t)
    add_legs(k)
    shades(k)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.03)
    E = []
    for s in (1, -1):
        p = np.array([s * 0.068, -0.17, 0.918]); n = unit(0.5 * s, -0.85, 0.1)
        E.append((steady(k, t.at(p), t.to(n), up=t.to((0, 0, 1)), reach=0.0024), t.to(n)))
    k.eye_states(lambda state: lay_look(k, state, E, (0.045, 0.031), EYE, eye, GOLD, rim=0.005, line=0.17, cut=(0.15, 0.42), up=t.to((0, 0, 1))))
    # the arms and the spoons are a mesh of their own, made after the eyes
    add_arms(k)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.03, name="arms")
    sibling("scrapodor").ease_arms(k.ob, 0.6)                                           # or a blow lays the spoons across his eyes
    k.export(out)


if __name__ == "__main__":
    alakazam(*args())
