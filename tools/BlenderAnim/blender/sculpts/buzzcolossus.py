# Buzzcolossus (No. 2794 of our own, from Buzzwole) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/buzzcolossus.py -- <the export's Buzzcolossus.glb> <out.glb>
#
# From its drawing: Buzzwole grown into a hunched colossus that leans on its fists like a gorilla. A black undersuit under
# plates: two orange pecs, an orange belly in rows that ends in a point, a red carapace over the back and an orange plate at
# the nape; red shoulders and biceps, black elbows, forearms like barrels with a dark plate and a row of thorns down their
# outer side, dark clawed hands with red knuckles; short black crouched thighs, red knees, dark clawed feet. A small head
# pushed forward, two great golden compound eyes, short segmented antennae, hooked mouthparts, a long banded proboscis; behind,
# an orange and black banded abdomen, and the new feature, two pairs of clear veined wings.
# The skeleton: body (0, 0, 0.506), armR (0.132, 0, 0.616), head (0, -0.033, 0.66), legR (0.066, 0, 0.352).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, slab, srgb, inside, unit, spline, smoothstep, boxy, on_ell, outward, sibling, args
gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
Limb = sibling("anomalorex").Limb
clean_eyes = sibling("signalmus").clean_eyes
ease = sibling("aurelias").ease


RED, REDLT, MAROON, WINE = "#A52831", "#CC4A46", "#641C27", "#41161E"
ORANGE, ORANGE2, SUIT, SUIT2 = "#CF6A28", "#E58A3C", "#2B282D", "#3A373D"
EYE, EYE2, GLASS, VEIN = "#FFD94E", "#E8871E", "#CFC5CB", "#6B4A50"
BANDL, BANDD, TIPC = "#CFA08A", "#6E2F31", "#4A1C22"
HC, HR = np.array([0, -0.232, 0.7]), np.array([0.082, 0.09, 0.08])


def lit(V, F, c, r, dark, mid, hi):
    """Three tones round a swelling plate: its light above and in front, its shade beneath."""
    n = (np.asarray(V) - np.array(c)) / np.array(r) ** 2; n /= np.linalg.norm(n, axis=1, keepdims=True)
    return ramp(n @ unit(0.12, -0.5, 0.86), [(-0.75, dark), (-0.1, mid), (0.55, mid), (0.95, hi)])


def swell(b, name, c, r, tones, bone, rot=(0, 0, 0), sq=2.5, mirror=False, sub=3, surface="shell"):
    """A loose plate of shell, swollen like the muscle under it."""
    V, F = ell((0, 0, 0), r, rot=rot, deform=boxy(sq), sub=sub); C = lit(V, F, (0, 0, 0), np.array(r) + 0.02, *tones)
    b.add(name, (V + np.array(c), F), None, bone, tint=C, fuse=False, mirror=mirror, surface=surface)


def thorn(b, name, p, d, L, r, bone, tones=(MAROON, WINE), mirror=True, bend=0.25):
    """A curved thorn, wide at its root."""
    p, d = np.array(p, float), unit(*d); P = [p - d * r * 0.6, p + d * L * 0.4, p + d * L * 0.75 + np.array([0, 0, bend * L * 0.35]), p + d * L + np.array([0, 0, bend * L])]
    V, F = tube(P, [r, r * 0.8, r * 0.42, 0.001], seg=9, per=4); t = np.clip(((V - p) @ d) / L, 0, 1)
    b.add(name, outward((V, F)), None, bone, tint=ramp(t, [(0, tones[0]), (1, tones[1])]), fuse=False, mirror=mirror, surface="shell")


def wing(b, name, o, d, face, L, W, veins, thick=0.0085):
    """A clear wing: a dark rim, pale glass, a thick dark leading edge, dark veins that show on both faces."""
    o, d = np.array(o, float), unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); e = np.cross(n, d); e = e * np.sign(e[2] + 1e-6)
    t = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, 30)); w = W * np.interp(t, [0, 0.1, 0.3, 0.55, 0.78, 0.92, 0.98, 1], [0.16, 0.34, 0.7, 0.98, 1.0, 0.72, 0.4, 0.05]); up, dn = 0.34 * w, 0.66 * w
    O = lambda g, a=0.0: [(L * (a + x * (1 - 2 * a)), u * g) for x, u in zip(t, up)] + [(L * (a + x * (1 - 2 * a)), -v * g) for x, v in list(zip(t, dn))[::-1][1:-1]]
    b.add(name + "rim", outward(slab(O(1.0), o, d, e, thick)), VEIN, "body", fuse=False, mirror=True, surface="skin")
    V, F = outward(slab(O(0.925, 0.012), o, d, e, thick * 1.35)); k = np.clip((V - o) @ d / L, 0, 1); h = (V - o) @ e / W
    C = ramp(k, [(0, "#9C868E"), (0.25, "#C2B5BD"), (1, GLASS)]) * (1 + 0.05 * np.sin(8 * k + 6 * h)[:, None] * np.array([0.7, -0.4, 0.9])); b.add(name + "glass", (V, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, mirror=True, surface="skin")
    at = lambda s, g: o + d * L * s + e * (np.interp(s, t, up if g > 0 else dn) * g)
    for i, (q, r0, r1) in enumerate([([(0.0, 0.5), (0.3, 0.95), (0.6, 0.98), (0.85, 0.95), (0.96, 0.8)], 0.0115, 0.004)] + [(v, 0.0032, 0.0022) for v in veins]):
        P = spline([at(*x) for x in q], n=9); r = np.linspace(r0, r1, 9)[:, None]; T = np.gradient(P, axis=0); a = np.cross(n, T); a /= np.linalg.norm(a, axis=1, keepdims=True); z = n * thick * (1.05 if i else 1.2)
        V = np.concatenate([np.stack([p + s * g + z, p - s * g + z, p - s * g - z, p + s * g - z]) for p, s, g in zip(P, a, r)])
        F = [[j * 4 + c, j * 4 + (c + 1) % 4, j * 4 + 4 + (c + 1) % 4, j * 4 + 4 + c] for j in range(8) for c in range(4)] + [[3, 2, 1, 0], [32, 33, 34, 35]]
        b.add(f"{name}v{i}", outward((V, F)), VEIN if i else "#4A2A32", "body", fuse=False, mirror=True, surface="skin")


def add_trunk(b):
    b.add("chest", ell((0, 0.0, 0.595), (0.185, 0.135, 0.15), rot=(14, 0, 0)), SUIT, "body")
    b.add("hump", ell((0, 0.055, 0.69), (0.165, 0.125, 0.115)), SUIT, "body")
    b.add("waist", tube([(0, 0.01, 0.52), (0, 0.022, 0.43), (0, 0.035, 0.36)], [0.135, 0.108, 0.098], seg=24), SUIT, "body")
    b.add("hips", ell((0, 0.045, 0.345), (0.115, 0.09, 0.07)), SUIT, "body")
    b.add("neck", tube([(0, -0.03, 0.69), (0, -0.12, 0.71), (0, -0.19, 0.705)], [0.095, 0.078, 0.062], seg=22), SUIT, "head")
    # The breast, the belly in three rows and its point, the ribs at the flanks
    T = ("#8E3E1C", ORANGE, ORANGE2)
    swell(b, "pec", (0.079, -0.108, 0.602), (0.082, 0.05, 0.063), T, "body", rot=(-10, 0, 18), sq=2.8, mirror=True, sub=4)
    swell(b, "belly", (0, -0.05, 0.45), (0.092, 0.05, 0.108), ("#6E2E16", "#94461C", "#A5501F"), "body", rot=(15, 0, 0), sq=2.6)
    for i, (z, x, y, r) in enumerate(((0.508, 0.049, -0.104, (0.05, 0.026, 0.035)), (0.448, 0.043, -0.089, (0.0445, 0.026, 0.034)), (0.391, 0.034, -0.071, (0.036, 0.024, 0.031)))):
        swell(b, f"abs{i}", (x, y, z), r, T, "body", rot=(14, 0, 14), sq=3.2, mirror=True)
    b.add("point", hull([(-0.052, -0.06, 0.372), (0.052, -0.06, 0.372), (0, -0.088, 0.372), (0.0, -0.05, 0.27), (0, -0.075, 0.33), (-0.04, -0.03, 0.36), (0.04, -0.03, 0.36), (0, -0.02, 0.285)]), "#C26326", "body", fuse=False, surface="shell")
    R = (WINE, MAROON, "#8C2C36")
    for i, (z, x, y) in enumerate(((0.535, 0.142, -0.07), (0.492, 0.122, -0.06), (0.45, 0.106, -0.045))):
        swell(b, f"rib{i}", (x, y, z), (0.036, 0.05, 0.017), R, "body", rot=(0, 26, 30), mirror=True)
    # The carapace: three plates down the back, the nape's orange plate, a red collar at each side of the neck
    S = (MAROON, RED, REDLT)
    def back(nm, c, r, turn, point, tones, sq):
        """A plate of the back, its lower edge drawn down to a point in the middle."""
        def shape(P):
            P = boxy(sq)(P); q = np.clip(-P[:, 2], 0, 1); P = P.copy(); P[:, 2] -= point * q * np.clip(1 - np.abs(P[:, 0]) * 1.1, 0, 1); return P
        V, F = ell((0, 0, 0), r, rot=(turn, 0, 0), deform=shape, sub=4); b.add(nm, (V + np.array(c), F), None, "body", tint=lit(V, F, (0, 0, 0), np.array(r) + 0.02, *tones), fuse=False, surface="shell")
    back("shell0", (0, 0.092, 0.738), (0.19, 0.112, 0.092), 34, 0.18, ("#6E1E28", "#9C2932", "#BC4246"), 2.3)
    back("shell1", (0, 0.122, 0.63), (0.158, 0.078, 0.098), 14, 0.35, ("#5C1A24", "#84222C", "#A03038"), 2.3)
    back("shell2", (0, 0.1, 0.505), (0.112, 0.062, 0.085), -4, 0.7, ("#4C161F", "#6E1D27", "#862A33"), 2.1)
    swell(b, "nape", (0, -0.045, 0.785), (0.078, 0.066, 0.038), ("#8E3E1C", ORANGE, ORANGE2), "body", rot=(10, 0, 0), sq=3.0)
    swell(b, "collar", (0.112, -0.022, 0.756), (0.066, 0.092, 0.036), S, "body", rot=(8, 34, 12), sq=2.8, mirror=True, sub=4)
    swell(b, "hipplate", (0.088, 0.03, 0.362), (0.05, 0.072, 0.04), R, "body", rot=(0, -18, 0), mirror=True)


def add_abdomen(b):
    """The banded abdomen hanging behind, swung toward +X so that both cameras see its bands."""
    L = Limb([(0.02, 0.09, 0.4), (0.05, 0.19, 0.392), (0.088, 0.27, 0.325), (0.108, 0.305, 0.225)], [0.05, 0.078, 0.08, 0.058, 0.014], [0.05, 0.078, 0.08, 0.058, 0.014], (0, 0, 1))
    nt, na = 56, 26; V, F = L.solid(0, 1, nt, na); t = np.r_[np.repeat(np.linspace(0, 1, nt), na), 0, 1]; a = np.r_[np.tile(np.linspace(0, 2 * math.pi, na, endpoint=False), nt), 0, 0]
    dark = smoothstep(-0.12, 0.12, np.sin(2 * math.pi * 4.4 * t - 0.6)) * (t < 0.97); dark = np.where(t > 0.9, 1, dark)
    C = (srgb("#D27A2C") * (1 - dark)[:, None] + srgb("#3E1D1E") * dark[:, None]) * (0.86 + 0.16 * np.cos(a))[:, None]
    b.add("abdomen", (V, F), None, "body", tint=C, fuse=False, surface="shell")
    thorn(b, "sting", (0.107, 0.303, 0.23), (0.15, 0.1, -1), 0.05, 0.014, "body", mirror=False, bend=0)


def add_head(b):
    b.add("skull", ell(HC, HR), MAROON, "head")
    b.add("muzzle", ell((0, -0.315, 0.675), (0.044, 0.045, 0.042)), MAROON, "head")
    b.add("socket", ell((0.056, -0.268, 0.708), (0.048, 0.05, 0.05)), MAROON, "head", mirror=True)
    b.paint(lambda P: smoothstep(0.735, 0.762, P[:, 2]), "#9A2D34", on=["skull"])
    swell(b, "crest", (0, -0.235, 0.775), (0.04, 0.062, 0.021), (MAROON, RED, REDLT), "head", rot=(4, 0, 0))
    b.add("brow", outward(tube([(0.018, -0.318, 0.742), (0.05, -0.31, 0.768), (0.088, -0.275, 0.768), (0.106, -0.232, 0.742)], [0.009, 0.0125, 0.0125, 0.008], seg=10, per=4)), "#8A2830", "head", fuse=False, mirror=True, surface="shell")
    # The antennae, short and jointed; the hooked mouthparts
    P = [(0.028, -0.262, 0.785), (0.05, -0.285, 0.835), (0.064, -0.285, 0.878), (0.062, -0.262, 0.916)]
    L = Limb(P, [0.0125, 0.012, 0.0115, 0.008], [0.0125, 0.012, 0.0115, 0.008], (0, -1, 0.1)); V, F = L.solid(0, 1, 40, 12); t = np.r_[np.repeat(np.linspace(0, 1, 40), 12), 0, 1]
    b.add("antenna", (V, F), None, "head", tint=np.where((np.sin(2 * math.pi * 4 * t) > 0)[:, None], srgb("#A03A38"), srgb("#5C2228")), fuse=False, mirror=True, surface="shell")
    b.add("hook", outward(tube([(0.036, -0.318, 0.648), (0.05, -0.338, 0.615), (0.044, -0.352, 0.585), (0.024, -0.362, 0.57)], [0.0175, 0.015, 0.01, 0.002], seg=10, per=4)), "#B0683E", "head", fuse=False, mirror=True, surface="shell")
    # The proboscis: long, banded, forward and down
    A_, B_ = np.array([0, -0.33, 0.685]), np.array([-0.075, -0.665, 0.545]); L = Limb([A_ + (B_ - A_) * q for q in (0, 0.33, 0.66, 1)], [0.029, 0.021, 0.0125, 0.0015], [0.029, 0.021, 0.0125, 0.0015], (0, 0, 1))
    V, F = L.solid(0, 1, 72, 14); t = np.r_[np.repeat(np.linspace(0, 1, 72), 14), 0, 1]; x = np.sin(2 * math.pi * 7.5 * t ** 0.8); d = smoothstep(-0.1, 0.1, x); d = np.maximum(d, smoothstep(0.78, 0.8, t))
    b.add("proboscis", (V, F), None, "head", tint=srgb(BANDL) * (1 - d)[:, None] + srgb(BANDD) * d[:, None], fuse=False, surface="shell")


def add_legs(b):
    b.add("thigh", tube([(0.072, 0.03, 0.335), (0.128, -0.03, 0.265), (0.158, -0.072, 0.2)], [0.074, 0.072, 0.052], seg=20), SUIT2, "leg{s}", mirror=True)
    b.add("shin", tube([(0.158, -0.066, 0.192), (0.152, -0.01, 0.13), (0.146, 0.03, 0.07)], [0.05, 0.044, 0.037], seg=18), MAROON, "leg{s}", mirror=True)
    b.add("foot", ell((0.152, -0.012, 0.036), (0.044, 0.07, 0.034), rot=(0, 0, 14)), MAROON, "leg{s}", mirror=True)
    swell(b, "knee", (0.162, -0.108, 0.2), (0.041, 0.031, 0.041), (MAROON, RED, REDLT), "leg{s}", rot=(-20, 0, 14), sq=2.2, mirror=True)
    for i, (dx, L) in enumerate(((-0.028, 0.062), (0.004, 0.074), (0.036, 0.062))):
        p = np.array([0.16 + dx * 0.9, -0.058, 0.032]); d = unit(0.25 + dx * 7, -1, 0)
        b.add(f"toe{i}", outward(tube([p, p + d * L * 0.5 + (0, 0, 0.006), p + d * L - (0, 0, 0.012)], [0.02, 0.018, 0.013], seg=10, per=3)), MAROON, "leg{s}", fuse=False, mirror=True, surface="shell")
        q = p + d * L; b.add(f"tclaw{i}", outward(tube([q + (0, 0, -0.008), q + d * 0.02 - (0, 0, 0.012), q + d * 0.036 - (0, 0, 0.026)], [0.0115, 0.008, 0.001], seg=8, per=3)), WINE, "leg{s}", fuse=False, mirror=True, surface="shell")


S_, E_, W_ = np.array([0.232, -0.005, 0.662]), np.array([0.318, 0.022, 0.42]), np.array([0.318, -0.098, 0.168])


def add_arms(b):
    """The arms, a mesh of their own: shoulder, biceps, a black elbow, the great forearm and the hand on its knuckles."""
    a = "arm{s}"; m = dict(mirror=True)
    b.add("root", ell((0.168, 0.0, 0.645), (0.085, 0.08, 0.085)), SUIT, a, **m)
    b.add("delt", ell(S_, (0.112, 0.112, 0.112)), RED, a, **m)
    b.add("deltf", ell(S_ + (0.0, -0.045, -0.018), (0.088, 0.085, 0.092), rot=(0, 18, 0)), RED, a, **m)
    b.add("upper", tube([S_, S_ * 0.5 + E_ * 0.5, E_], [0.08, 0.072, 0.066], seg=20), SUIT, a, **m)
    b.add("biceps", ell((0.27, -0.052, 0.52), (0.074, 0.066, 0.086), rot=(14, 18, 0)), RED, a, **m)
    b.add("triceps", ell((0.3, 0.042, 0.535), (0.062, 0.062, 0.088), rot=(-8, 18, 0)), "#A32E36", a, **m)
    b.add("fore", tube([E_ + (0, 0.004, 0), E_ * 0.6 + W_ * 0.4 + (0.006, -0.012, 0), W_ * 0.75 + E_ * 0.25, W_], [0.074, 0.1, 0.09, 0.066], seg=24), RED, a, **m)
    b.add("foreball", ell((0.296, -0.062, 0.36), (0.077, 0.07, 0.092), rot=(22, 0, 0)), RED, a, **m)
    b.add("cuff", tube([W_ + (0, 0.014, 0.022), W_ + (0, -0.016, -0.03)], [0.062, 0.06], seg=20), SUIT, a, **m)
    # A dark plate down the outer side, shaded into the red
    ax = lambda P: np.clip((P[:, 2] - W_[2]) / (E_[2] - W_[2]), 0, 1)
    def outer(P):
        t = ax(P); c = W_[None] + (E_ - W_)[None] * t[:, None]; x = np.abs(P[:, 0]) - c[:, 0]; y = P[:, 1] - c[:, 1]
        return smoothstep(-0.006, 0.006, x * 0.88 + y * 0.42 - 0.03 - 0.02 * np.sin(5 * t)) * smoothstep(0.155, 0.17, P[:, 2]) * smoothstep(0.43, 0.41, P[:, 2])
    b.paint(outer, MAROON, on=["fore", "foreball"])
    # Light on the swell of each muscle
    for c, r, w in (((0.215, -0.13, 0.71), (0.055, 0.05, 0.034), 0.75), ((0.262, -0.115, 0.548), (0.036, 0.04, 0.04), 0.75), ((0.288, -0.148, 0.375), (0.034, 0.05, 0.062), 0.75)):
        b.paint(lambda P, c=np.array(c), r=np.array(r), w=w: w * inside(np.linalg.norm((P * np.array([np.nan_to_num(1), 1, 1]) * np.c_[np.sign(P[:, 0] + 1e-9), np.ones(len(P)), np.ones(len(P))] - c) / r, axis=1) - 1, 0.35), REDLT, on=["delt", "biceps", "fore"])
    # Thorns down the outer edge
    for i, (p, d, L, r) in enumerate((((0.392, 0.012, 0.395), (0.5, 0.45, 0.62), 0.125, 0.027), ((0.412, -0.012, 0.315), (0.75, 0.35, 0.5), 0.088, 0.022), ((0.404, -0.045, 0.245), (0.85, 0.3, 0.35), 0.066, 0.018), ((0.386, -0.075, 0.188), (0.85, 0.2, 0.25), 0.05, 0.015))):
        thorn(b, f"thorn{i}", p, d, L, r, a)
    # The hand: a broad back, four fingers rolled under, a hooked thumb, red knuckles
    H = W_ + (-0.004, -0.044, -0.062)
    b.add("palm", ell(H, (0.076, 0.062, 0.062), rot=(-14, 0, 0), deform=boxy(2.6)), MAROON, a, **m)
    for i, t in enumerate((-1.5, -0.5, 0.5, 1.5)):
        p = H + (t * 0.037, -0.046 + 0.006 * abs(t), -0.004)
        b.add(f"finger{i}", outward(tube([p, p + (0, -0.028, -0.03), p + (0, -0.016, -0.066), p + (0, 0.018, -0.07 + 0.002 * i)], [0.024, 0.0245, 0.0215, 0.015], seg=12, per=4)), "#7A2531", a, fuse=False, surface="shell", **m)
        c = p + (0, -0.03, 0.004); b.add(f"knuckle{i}", hull([c + (0, 0.012, 0.034), c + (-0.017, 0.006, 0.004), c + (0.017, 0.006, 0.004), c + (0, -0.018, 0.0), c + (0, 0.0, -0.03), c + (0, 0.02, 0)]), "#D0483C", a, fuse=False, surface="shell", **m)
    p = H + (-0.066, -0.02, 0.012)
    b.add("thumb", outward(tube([p + (0.02, 0, 0.01), p + (-0.026, -0.018, 0.0), p + (-0.044, -0.036, -0.03), p + (-0.04, -0.044, -0.052)], [0.025, 0.025, 0.021, 0.017], seg=12, per=4)), "#8E2B34", a, fuse=False, surface="shell", **m)
    thorn(b, "tclaw", p + (-0.041, -0.045, -0.05), (0.45, -0.2, -1), 0.045, 0.0155, a, bend=0)


def buzzcolossus(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_trunk(b); add_abdomen(b); add_head(b); add_legs(b)
    wing(b, "upper", (0.045, 0.135, 0.8), (0.74, 0.3, 0.56), (0.32, -0.95, 0.12), 0.47, 0.165,
         [[(0.05, 0.1), (0.4, 0.35), (0.7, 0.42), (0.93, 0.5)], [(0.05, -0.1), (0.35, -0.12), (0.7, -0.12), (0.96, 0.0)], [(0.1, -0.3), (0.4, -0.5), (0.65, -0.55), (0.88, -0.5)], [(0.4, 0.35), (0.45, -0.1), (0.5, -0.5), (0.52, -0.92)], [(0.62, 0.95), (0.64, 0.4), (0.68, -0.1), (0.7, -0.55)], [(0.7, -0.12), (0.74, -0.5), (0.8, -0.9)], [(0.25, -0.15), (0.27, -0.4), (0.3, -0.85)]])
    wing(b, "lower", (0.05, 0.145, 0.735), (0.9, 0.34, 0.1), (0.3, -0.92, 0.25), 0.37, 0.105,
         [[(0.05, 0.0), (0.4, 0.2), (0.7, 0.2), (0.94, 0.2)], [(0.1, -0.3), (0.4, -0.45), (0.65, -0.5), (0.86, -0.5)], [(0.45, 0.9), (0.48, 0.2), (0.52, -0.45)], [(0.65, 0.2), (0.7, -0.4), (0.74, -0.9)]])
    b.build(voxel=0.009, smooth=4, band=0.006, wband=0.05)

    # The eyes: great golden domes of facets, no pupil, darker to their rim
    def look(u, v):
        r = np.sqrt((u * 0.95) ** 2 + v ** 2); c = ramp(r, [(0, "#FFF0A0"), (0.4, EYE), (0.75, "#F5B034"), (1.0, EYE2)])
        g = (np.sin(17 * u) * np.sin(15 * v + 8.5 * u) > 0.45) & (r < 0.86); c[g] = c[g] * 0.86
        c[((u + 0.28) / 0.2) ** 2 + ((v - 0.36) / 0.16) ** 2 < 1] = srgb("#FFFBE6"); return c
    O = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    n = unit(0.6, -0.78, 0.1); p, _ = on_ell((0.056, -0.268, 0.708), (0.048, 0.05, 0.05), n)
    clean_eyes(b, p, n, (0.043, 0.041), O, look, EYE, rim=WINE, rimwide=1.13, cut=(0.42, 0.45), line=0.2)
    add_arms(b)
    ob = b.build(voxel=0.0092, smooth=4, band=0.006, wband=0.05, name="arms"); ease(ob, {"arm": 0.55})
    k.export(out)


if __name__ == "__main__":
    buzzcolossus(*args())
