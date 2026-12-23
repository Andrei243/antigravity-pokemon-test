# Atlascross (No. 2214 of our own, grown from Heracross) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/atlascross.py -- <the export's Atlascross.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2214-Atlascross.jpg): Heracross's blue beetle grown into a titan. The
# egg of head and body has parted into a small amber-eyed head and a trunk of plates like a wrestler's, chest, belly and
# thighs, over a dark hide; behind it hangs a great domed shell of four panes edged in black iron. The horn still rises
# from the brow and parts at its top in two broad flukes, and from each shoulder's round plate stands a second horn,
# black and curved like a bull's. Forearms in heavy flared guards, hands and feet with black talons.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, boxy, sheet, hull, loop, srgb, inside, smoothstep, unit, spline, outward, on_ell, polygon, sibling, args

Bird = sibling("glacirune").Bird
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick = sibling("kirinine").lick

BLUE, LIGHT, DEEP = "#24425E", "#467691", "#172942"
HIDE, RIM, HORN, HORN_LIGHT = "#24262E", "#383B44", "#3A3C42", "#6A6E74"
AMBER, GOLD, INK = "#D08A24", "#F2C25A", "#17141A"

H, HR = np.array([0.0, -0.135, 0.85]), np.array([0.094, 0.098, 0.082])
SC, SR = np.array([0.0, 0.075, 0.645]), np.array([0.25, 0.235, 0.4])             # the shell's dome


def normals(V, F):
    N = np.zeros_like(V)
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        for i in f:
            N[i] += n
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def sheen(V, F, dark=0.0):
    """The blue of a plate with the sky's light on what looks up and forward, and its own shade below."""
    n = normals(V, F) @ unit(0.25, -0.55, 0.8)
    a, b = smoothstep(0.5, 0.95, n)[:, None] * (0.7 - dark), (1 - smoothstep(-0.75, 0.1, n))[:, None]
    c = srgb(BLUE) * (1 - a) + srgb(LIGHT) * a
    return c * (1 - b) + srgb(DEEP) * b


def plate(b, name, shape, bone, mirror=True, surface="metal", dark=0.0):
    V, F = outward(shape)
    b.add(name, (V, F), None, bone, tint=sheen(V, F, dark), fuse=False, mirror=mirror, surface=surface)


def horn(b, name, P, R, axis, bone, f=0.85, mirror=True, colours=(HORN, HORN_LIGHT)):
    V, F = lick(P, R, axis, f)
    a = smoothstep(0.35, 0.95, normals(V, F) @ unit(0.3, -0.6, 0.74))[:, None] * 0.75
    b.add(name, (V, F), None, bone, tint=srgb(colours[0]) * (1 - a) + srgb(colours[1]) * a, fuse=False, mirror=mirror, surface="shell")


def add_hide(b):
    """The dark hide under the plates, one piece, with the head on it."""
    b.add("trunk", tube([(0, 0.02, 0.42), (0, 0.02, 0.54), (0, 0.015, 0.68), (0, 0.02, 0.79)], [0.105, 0.112, 0.15, 0.13], seg=20), HIDE, "body")
    b.add("neck", tube([(0, -0.01, 0.76), (0, -0.075, 0.82)], [0.09, 0.075]), HIDE, "head")
    b.add("arm", tube([(0.17, 0.0, 0.745), (0.255, 0.005, 0.7), (0.305, 0.012, 0.6), (0.332, 0.0, 0.48), (0.345, -0.025, 0.35)], [0.07, 0.068, 0.056, 0.052, 0.042]), HIDE, "arm{s}", mirror=True)
    b.add("leg", tube([(0.08, 0.01, 0.42), (0.13, -0.015, 0.34), (0.155, -0.035, 0.245), (0.16, 0.005, 0.14), (0.163, -0.005, 0.06)], [0.075, 0.075, 0.054, 0.05, 0.046]), HIDE, "leg{s}", mirror=True)
    b.add("head", ell(H, HR), BLUE, "head")
    b.add("muzzle", ell(H + (0, -0.062, -0.042), (0.056, 0.05, 0.04)), BLUE, "head")
    b.add("cheek", ell(H + (0.058, -0.02, -0.036), (0.04, 0.055, 0.04)), BLUE, "head", mirror=True)
    b.add("browM", tube([H + (0, -0.055, 0.075), H + (0, -0.095, 0.03), H + (0, -0.112, -0.022)], [0.05, 0.032, 0.021]), BLUE, "head")
    b.add("brow", tube([H + (0.086, -0.03, 0.046), H + (0.062, -0.074, 0.053), H + (0.026, -0.103, 0.026)], [0.016, 0.0195, 0.0145]), BLUE, "head", mirror=True)
    b.k.paint(lambda P: 0.7 * smoothstep(0.86, 0.95, P[:, 2]), LIGHT, on=["head", "browM", "brow"])
    b.k.paint(lambda P: inside(P[:, 2] - 0.782, 0.006), HIDE, on=["muzzle", "cheek", "head"])


def add_trunk(b):
    def pec(V):
        V = boxy(3.2)(V); V[:, 2] *= 1 - 0.28 * np.clip(V[:, 0], -1, 1) * (V[:, 2] < 0); V[:, 2] += 0.12 * V[:, 0]
        return V
    plate(b, "pec", ell((0.089, -0.088, 0.698), (0.086, 0.05, 0.066), rot=(-12, 0, 20), deform=pec, sub=4), "body")
    plate(b, "side", ell((0.148, -0.02, 0.612), (0.055, 0.088, 0.08), rot=(0, 14, 0), deform=boxy(2.6), sub=3), "body")
    for i, (z, w, y) in enumerate(((0.6, 0.049, -0.094), (0.543, 0.047, -0.09), (0.488, 0.043, -0.084))):
        plate(b, f"ab{i}", ell((0.0495, y, z), (w, 0.03, 0.0275), rot=(0, 0, 10), deform=boxy(3.2), sub=3), "body")
    plate(b, "flank", ell((0.105, -0.045, 0.53), (0.042, 0.07, 0.065), sub=3), "body", dark=0.3)
    plate(b, "belt", ell((0, -0.03, 0.44), (0.12, 0.092, 0.036), deform=boxy(2.8), sub=3), "body", mirror=False)
    plate(b, "groin", ell((0, -0.055, 0.395), (0.058, 0.07, 0.06), sub=3), "body", mirror=False)


def add_shell(b):
    V, F = ell((0, 0.055, 0.885), (0.2, 0.165, 0.125), sub=4)                      # the back's own hump, under the hood
    b.add("hump", (V, F), None, "body", tint=sheen(V, F), fuse=False, surface="metal")
    b.add("nape", loop([(0.188 * math.cos(t), 0.045 - 0.158 * math.sin(t), 0.845 + 0.03 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)], 0.0135, seg=8, per=2), RIM, "body", fuse=False, surface="shell")
    b.add("cavity", ell((0, 0.085, 0.63), (0.205, 0.17, 0.3), sub=3), HIDE, "body", fuse=False)
    """The dome behind: two panes over the shoulders, two long wing cases that part at their tips, a lozenge between, all
    with a rolled iron edge."""
    def S(az, th, lift=0.0):
        a, t = np.radians(np.asarray(az, float)), np.radians(np.asarray(th, float))
        d = np.stack([np.sin(a) * np.sin(t), np.cos(a) * np.sin(t), np.cos(t)], -1)         # az 0 is straight behind
        n = d / SR; n = n / np.linalg.norm(n, axis=-1, keepdims=True)
        return SC + d * SR + n * lift
    def pane(name, az0, az1, t0, t1, bone="body"):
        A = lambda u, v: (az0(v) if callable(az0) else az0) * (1 - u) + (az1(v) if callable(az1) else az1) * u
        T = lambda u, v: (t0(u) if callable(t0) else t0) * (1 - v) + (t1(u) if callable(t1) else t1) * v
        V, F = outward(sheet(lambda u, v: S(A(u, v), T(u, v), 0.004), 13, 15, 0.022))
        b.add(name, (V, F), None, bone, tint=sheen(V, F), fuse=False, mirror=True, surface="metal")
        V, F = outward(sheet(lambda u, v: S(A(u, v), T(u, v), -0.016), 9, 11, 0.012))
        b.add(name + "in", (V, F), HIDE, bone, fuse=False, mirror=True)
        e = np.linspace(0, 1, 9)[:-1]
        U = np.concatenate([e, np.ones(8), 1 - e, np.zeros(8)]); W = np.concatenate([np.zeros(8), e, np.ones(8), 1 - e])
        b.add(name + "rim", loop([S(A(u, v), T(u, v), 0.006) for u, v in zip(U, W)], 0.0135, seg=8, per=2), RIM, bone, fuse=False, mirror=True, surface="shell")
        return A, T
    pane("hood", 4.0, lambda v: 118 - 12 * v, lambda u: 9, lambda u: 52 + 4 * u)
    pane("case", lambda v: 3.0 + 7 * np.clip(v - 0.75, 0, 1) * 4 * (v - 0.75), lambda v: 104 - 30 * v ** 2, lambda u: 55 + 4 * u, lambda u: 166 - 30 * u ** 1.6)
    # a ridge pressed along each case, and the lozenge where the four panes meet
    b.add("ridge", tube([S(a, t, 0.013) for a, t in ((38, 64), (42, 90), (40, 115), (30, 138))], [0.0055, 0.0065, 0.0065, 0.004], seg=6), DEEP, "body", fuse=False, mirror=True, surface="metal")
    O = [(0, 43), (13, 54), (0, 68), (-13, 54)]
    plate(b, "lozenge", hull([S(a, t, 0.004) for a, t in O] + [S(a * 0.7, 54 + (t - 54) * 0.7, 0.026) for a, t in O]), "body", mirror=False)
    b.add("lozengerim", loop([S(a, t, 0.013) for a, t in O], 0.011, seg=8, per=5), RIM, "body", fuse=False, surface="shell")


def add_arms(b):
    # the shoulder's round plate with its rolled edge, and the bull's horn that stands on it: on the body, so that the horns
    # keep their place whatever the arms do
    c, r = np.array([0.262, -0.008, 0.772]), np.array([0.118, 0.124, 0.108]); tilt = 24
    def dome(V):
        V = V.copy(); V[:, 2] = np.where(V[:, 2] < -0.12, -0.12 + (V[:, 2] + 0.12) * 0.15, V[:, 2]); return V
    plate(b, "pauldron", ell(c, r, rot=(0, tilt, 0), deform=dome, sub=4), "body")
    t = math.radians(tilt); X, Z = np.array([math.cos(t), 0, -math.sin(t)]), np.array([math.sin(t), 0, math.cos(t)])
    b.add("pauldronrim", loop([c + X * r[0] * 1.0 * math.cos(q) + np.array([0, 1.0, 0]) * r[1] * 1.0 * math.sin(q) - Z * (0.016 + 0.012 * math.cos(2 * q)) for q in np.linspace(0, 2 * math.pi, 20, endpoint=False)], 0.0165, seg=8, per=2), RIM,
          "body", fuse=False, mirror=True, surface="shell")
    horn(b, "bull", [(0.292, -0.01, 0.82), (0.362, -0.014, 0.862), (0.402, -0.02, 0.935), (0.392, -0.03, 1.02), (0.352, -0.04, 1.088)], [0.058, 0.052, 0.041, 0.026, 0.002], (0, 1, 0), "body", 0.95)
    plate(b, "biceps", ell((0.29, -0.012, 0.645), (0.066, 0.068, 0.078), rot=(0, -20, 0), sub=3), "arm{s}")
    # the forearm's guard, wide at its foot, its upper corner drawn up to a point outside
    a0, a1 = np.array([0.322, 0.006, 0.575]), np.array([0.356, -0.03, 0.36]); d = unit(*(a1 - a0)); s = unit(*np.cross(d, (0, 1, 0))); s = s * np.sign(s[0]); q = np.cross(d, s)
    def G(u, v, lift=0.0):
        th = 2 * np.pi * u; out_ = np.cos(th); R = 0.07 + 0.016 * np.sin(np.pi * v * 0.9) + 0.012 * v ** 3
        up = -0.075 * np.clip(out_, 0, 1) ** 2 * (1 - v)
        return a0 + (v * np.linalg.norm(a1 - a0) + up)[..., None] * d + ((R + lift) * out_)[..., None] * s + ((R + lift) * 1.06 * np.sin(th))[..., None] * q
    plate(b, "guard", sheet(lambda u, v: G(u, v), 29, 9, 0.02), "arm{s}")
    for nm, v in (("top", 0.0), ("foot", 1.0)):
        b.add("guard" + nm, loop([G(np.array(u), np.array(v), 0.002) for u in np.linspace(0, 1, 20, endpoint=False)], 0.0125, seg=8, per=2), RIM, "arm{s}", fuse=False, mirror=True, surface="shell")
    seam = [G(np.array(u), np.array(v), 0.012) for u, v in ((-0.16, 0.0), (-0.2, 0.3), (-0.17, 0.6), (-0.21, 1.0))] if q[1] > 0 else [G(np.array(u), np.array(v), 0.012) for u, v in ((0.16, 0.0), (0.2, 0.3), (0.17, 0.6), (0.21, 1.0))]
    b.add("guardseam", tube(seam, [0.0105] * 4, seg=8), RIM, "arm{s}", fuse=False, mirror=True, surface="shell")
    for i, v in enumerate((0.28, 0.62)):
        p = G(np.array(0.03), np.array(v), -0.01)
        horn(b, f"thorn{i}", [p, p + (0.03, 0.012, 0.008), p + (0.042, 0.016, 0.05)], [0.026, 0.02, 0.0015], (0, 1, 0), "arm{s}", 0.7, colours=(DEEP, BLUE))
    # the hand: a broad palm, three fingers and a thumb, each a plate and a black talon
    p0 = np.array([0.364, -0.045, 0.305])
    plate(b, "palm", ell(p0, (0.062, 0.056, 0.06), deform=boxy(2.5), sub=3), "arm{s}")
    for i, (x, y) in enumerate(((0.034, 0.012), (0.012, -0.03), (-0.022, -0.036))):
        r0 = p0 + (x * 1.15, y * 1.1, -0.034)
        plate(b, f"finger{i}", tube([r0, r0 + (x * 0.35, y * 0.3, -0.032), r0 + (x * 0.3, y * 0.2 - 0.004, -0.058)], [0.0255, 0.026, 0.022], seg=10, per=3), "arm{s}")
        r1 = r0 + (x * 0.3, y * 0.2 - 0.004, -0.058)
        horn(b, f"talon{i}", [r1, r1 + (-0.002, -0.014, -0.038), r1 + (-0.028, -0.024, -0.072)], [0.0245, 0.0185, 0.0012], (0, 1, 0), "arm{s}")
    r0 = p0 + (-0.042, -0.006, 0.002)
    plate(b, "thumb", tube([r0, r0 + (-0.026, -0.018, -0.008), r0 + (-0.036, -0.026, -0.028)], [0.0235, 0.0235, 0.02], seg=10, per=3), "arm{s}")
    r1 = r0 + (-0.036, -0.026, -0.028)
    horn(b, "thumbtalon", [r1, r1 + (-0.006, -0.008, -0.03), r1 + (0.008, -0.012, -0.056)], [0.018, 0.0135, 0.0012], (0, 1, 0), "arm{s}")


def add_legs(b):
    plate(b, "thigh", ell((0.133, -0.022, 0.345), (0.08, 0.095, 0.118), rot=(-10, -16, 0), deform=boxy(2.5), sub=3), "leg{s}")
    plate(b, "knee", ell((0.163, -0.088, 0.242), (0.047, 0.036, 0.05), sub=3), "leg{s}")
    def calf(V):
        V = V.copy(); V[:, 1] *= 1 + 0.18 * V[:, 2]; return V
    plate(b, "shin", ell((0.163, -0.006, 0.142), (0.062, 0.068, 0.088), deform=calf, sub=3), "leg{s}")
    b.add("kneerim", loop([(0.163 + 0.06 * math.cos(q), -0.03 + 0.068 * math.sin(q), 0.2 + 0.012 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.0115, seg=8, per=2), RIM, "leg{s}", fuse=False, mirror=True, surface="shell")
    for i, z in enumerate((0.185, 0.14, 0.1)):
        horn(b, f"spur{i}", [(0.168, 0.045, z), (0.172, 0.082, z + 0.004), (0.174, 0.104, z + 0.03)], [0.021, 0.0165, 0.0012], (1, 0, 0), "leg{s}", 0.8)
    plate(b, "foot", ell((0.168, -0.045, 0.05), (0.062, 0.074, 0.046), sub=3), "leg{s}")
    b.add("heel", ell((0.165, 0.034, 0.034), (0.042, 0.034, 0.034), deform=boxy(2.8), sub=3), HORN, "leg{s}", fuse=False, mirror=True, surface="shell")
    for i, x in enumerate((-0.03, 0.03)):
        r0 = np.array([0.168 + x, -0.088, 0.04])
        plate(b, f"toe{i}", ell(r0, (0.029, 0.034, 0.031), sub=3), "leg{s}")
        horn(b, f"claw{i}", [r0 + (0, -0.018, 0.004), r0 + (x * 0.15, -0.052, 0.002), r0 + (x * 0.3, -0.085, -0.036)], [0.0235, 0.018, 0.0012], (1, 0, 0), "leg{s}")


def add_horn(b):
    """The great horn off the brow, and its two flukes."""
    P = [(0, -0.165, 0.9), (0, -0.222, 0.965), (0, -0.256, 1.035), (0, -0.262, 1.1)]
    b.add("stem", tube(P, [0.056, 0.044, 0.036, 0.037], seg=16, per=6), BLUE, "head")
    y = -0.262
    b.add("fluke", blade([(0.0, y, 1.07), (0.03, y, 1.118), (0.068, y + 0.002, 1.158), (0.094, y + 0.005, 1.2), (0.094, y + 0.009, 1.243), (0.068, y + 0.014, 1.285)], [0.036, 0.043, 0.049, 0.043, 0.026, 0.006], (0, 1, 0), 0.58), BLUE, "head", mirror=True)
    b.k.paint(lambda P: 0.62 * smoothstep(0.98, 1.26, P[:, 2]), LIGHT)
    b.build(voxel=0.0085, smooth=5, name="horn", surface=None)


def add_feelers(b):
    plate(b, "feeler", lick([(0.056, -0.112, 0.905), (0.108, -0.118, 0.912), (0.142, -0.124, 0.945), (0.138, -0.128, 1.0)], [0.022, 0.0195, 0.0165, 0.0015], (0, 1, 0), 0.95), "ear{s}", surface="shell")


def add_jaws(b):
    for i, (x, y, L) in enumerate(((0.062, -0.072, 0.056), (0.026, -0.098, 0.044))):
        p = H + (x, y, -0.055)
        horn(b, f"jaw{i}", [p, p + (0.01 if i == 0 else 0.0, -0.022, -0.02), p + (-0.012, -0.03, -L)], [0.0165, 0.0135, 0.0012], (0, 1, 0), "head")


def atlascross(src, out):
    k = Kit(src, coat="shell")
    b = Bird(k)
    add_hide(b)
    add_trunk(b)
    add_shell(b)
    add_arms(b)
    add_legs(b)
    add_feelers(b)
    add_jaws(b)
    at = b.grow(H, 1.15, keep=("neck",))                                            # the head larger than drawn, for the game's size
    for s in (1, -1):                                                              # the seam of the lips
        k.decal(at(H + (0.02 * s, -0.105, -0.05)), unit(0.35 * s, -1, -0.1), (0.026, 0.0045), INK, up=(-0.15 * s, 0, 1), eps=0.003, rings=4, segs=32)
    b.build(voxel=0.0105, smooth=4, band=0.008, wband=0.04)

    add_horn(b)

    CA, CG, CK = srgb(AMBER), srgb(GOLD), srgb(INK)
    def look(u, v):
        t = np.clip(0.5 - 0.6 * v, 0, 1)[:, None]
        c = CA * (1 - t) + CG * t
        c[np.hypot((u + 0.08) / 0.3, (v - 0.02) / 0.5) < 1] = CK
        c[np.hypot(u + 0.26, v - 0.3) < 0.17] = (1, 1, 1)
        return c
    EYE = [(-1.0, -0.12), (-0.6, 0.38), (0.0, 0.68), (0.55, 0.82), (0.95, 0.5), (1.0, -0.1), (0.7, -0.72), (0.1, -0.98), (-0.55, -0.78)]
    n0 = unit(0.66, -0.76, 0.06); E = []
    p = at(on_ell(H + (0, 0, -0.002), HR, n0)[0])
    for s in (1, -1):
        E.append((steady(k, p * (s, 1, 1), n0 * (s, 1, 1), reach=0.003), n0 * (s, 1, 1)))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0425, 0.042), EYE, look, BLUE, INK if state in ("Open", "Fierce") else "#0E1420", rimwide=1.24, shut=1.06, line=0.18, rings=20, segs=72, lift=-0.0018))
    k.export(out)


if __name__ == "__main__":
    atlascross(*args())
