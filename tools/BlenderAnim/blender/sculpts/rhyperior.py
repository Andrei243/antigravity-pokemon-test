# Rhyperior (No. 464) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rhyperior.py -- <the export's Rhyperior.glb> <out.glb>
# From its two pictures: Rhydon grown into a fortress. A barrel of brown hide on two short feet, girt with a belt of orange
# blocks as tall as a fifth of it; orange plates on the crown, the brows, the shoulders, the chest and the thighs; a broad
# head low between the shoulders with a grooved drill for a nose, a second horn over it, a row of fangs and a pale jaw;
# forearms as thick as the thigh whose rock runs on past the elbow to a point, three claws a hand, a black bore in the palm
# of the one it holds out; and a tail that ends in a ball of stone.
# rhyperior(src, out, horn=(length, thickness)): the female's upper horn is smaller (rhyperiorf.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, boxy, smoothstep, unit, spline, outward, srgb, args, sibling

D = sibling("rhydon"); C = sibling("clefairy"); g = D.g; ramp = D.ramp
HIDE, HIDELT, HIDEDK, SEAM, INK = "#7C6A67", "#94817D", "#594B4A", "#3C3233", "#1A1617"
ORANGE, ORANGELT, ORANGEDK = "#EC7424", "#F58E3E", "#B04E14"
SILVER, SILVERDK, JAW, BLACK = "#D3D4DC", "#83848F", "#BDBEC9", "#131112"
CLAWS = [(0, "#A9AAB6"), (0.4, "#D9DAE2"), (1, "#F0F1F5")]


def faces(V, F, front, lo, mid, hi, light=(0.25, -0.35, 0.9)):
    """A colour a flat face: by how far it looks along front and toward the light."""
    c = np.zeros((len(V), 3)); l = unit(*light)
    for f in F:
        n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); q = 0.65 * (n @ front) + 0.35 * (n @ l); c[f] = ramp([q], [(-0.1, lo), (0.55, mid), (1.0, hi)])[0]
    return c


def rock(b, name, p, n, up, w, h, thick, bone, cut=0.3, seed=0, sink=0.02):
    """An orange block set in the hide: an uneven eight-sided slab, its edge sloped back all round."""
    p, n = np.array(p, float), unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); j = np.random.RandomState(seed).uniform(-0.09, 0.09, (8, 2)); O = [(-1, -1 + cut), (-1, 1 - cut), (-1 + cut, 1), (1 - cut, 1), (1, 1 - cut), (1, -1 + cut), (1 - cut, -1), (-1 + cut, -1)]
    P = [p + x * (a + e) * w / 2 * s + y * (c + f) * h / 2 * s + n * l for s, l in ((1, -sink), (1.0, thick * 0.55), (0.8, thick)) for (a, c), (e, f) in zip(O, j)]; V, F = hull(P, merge=6); b.add(name, (V, F), None, bone, tint=faces(V, F, n, ORANGEDK, ORANGE, ORANGELT), fuse=False, surface="shell")


def drill(b, name, p, d, L, r, turns=2.6, bend=0.0):
    """A silver cone with one dark thread cut round it."""
    p, d = np.array(p, float), unit(*d); n, seg = 60, 28; t = np.linspace(0, 1, n); P = p + d * ((t * 1.15 - 0.15) * L)[:, None] + np.array([0, 0, 1.0]) * (bend * L * t ** 2)[:, None]; (V, F), a = D.turned(P, r * np.clip(1 - t, 0.012, 1) ** 0.85, None, seg)
    s = np.repeat(t, seg); th = np.tile(a / (2 * math.pi), n); cut = np.zeros(len(s))
    if turns:
        cut = 1 - smoothstep(0.08, 0.2, np.abs(((s * turns + th) % 1.0) - 0.5) * 2); cut[s > 0.85] = 0; ax = np.repeat(P, seg, 0); V[:-2] = ax + (V[:-2] - ax) * (1 - 0.08 * cut)[:, None]
    c = ramp(s, [(0, "#A7A8B4"), (0.35, SILVER), (1, "#EDEEF3")]) * (1 - cut[:, None]) + srgb(SILVERDK)[None] * cut[:, None]; b.add(name, (V, F), None, "head", tint=np.concatenate([c, c[:1], c[-1:]]), fuse=False, surface="shell")


def claw(b, name, bone, p, d, L, r):
    p, d = np.array(p, float), unit(*d); V, F = outward(tube([p - d * L * 0.35, p + d * L * 0.3, p + d * L * 0.72, p + d * L], [r, r, r * 0.72, r * 0.16], seg=12, per=4)); b.add(name, (V, F), None, bone, tint=ramp(np.clip((V - p) @ d / L, 0, 1), CLAWS), fuse=False, surface="shell")


def add_body(b):
    A = lambda n, s, c=HIDE, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("belly", ell((0, 0.0, 0.33), (0.275, 0.235, 0.2))); A("hips", ell((0, 0.03, 0.2), (0.255, 0.215, 0.13))); A("chest", ell((0, 0.01, 0.5), (0.235, 0.205, 0.17))); A("nape", ell((0, 0.0, 0.62), (0.175, 0.16, 0.1)))
    A("thigh", ell((0.17, -0.03, 0.165), (0.115, 0.135, 0.125)), bone="leg{s}", mirror=True); A("shin", tube([(0.182, -0.04, 0.13), (0.192, -0.055, 0.1)], [0.1, 0.092]), bone="leg{s}", mirror=True); A("foot", ell((0.195, -0.095, 0.048), (0.094, 0.125, 0.048), deform=boxy(2.6)), bone="leg{s}", mirror=True)
    for s, t in ((1, "R"), (-1, "L")):
        for i, q in enumerate((-0.042, 0.042)):
            claw(b, f"toe{t}{i}", "leg" + t, ((0.195 + q) * s, -0.2, 0.036), ((0.2 if q > 0 else -0.1) * s, -1, -0.08), 0.068, 0.026)
    A("head", ell((0, -0.125, 0.725), (0.128, 0.125, 0.112), sub=5), bone="head"); A("muzzle", ell((0, -0.215, 0.69), (0.1, 0.075, 0.058)), bone="head"); A("jaw", ell((0, -0.165, 0.635), (0.112, 0.1, 0.05)), JAW, bone="head")
    A("tail", tube([(0, 0.17, 0.2), (0.06, 0.27, 0.165), (0.135, 0.34, 0.175), (0.185, 0.375, 0.21)], [0.135, 0.098, 0.07, 0.056], seg=24), bone="tail")
    q = np.random.RandomState(5); P = [unit(*v) for v in ell((0, 0, 0), (1, 1, 1), sub=2)[0]]; P = np.array([0.222, 0.4, 0.26]) + np.array(P) * (0.1 * (1 + q.uniform(-0.07, 0.07, len(P))))[:, None]; V, F = hull(P, merge=14)
    b.add("club", (V, F), None, "tail", tint=faces(V, F, np.array([0, 0, 1.0]), "#4B4042", "#685A5B", "#847476"), fuse=False, surface="shell")


def add_arms(b):
    """One arm hangs, its guard standing up past the shoulder; the other is held out with the bore in its palm to the front."""
    for t, sh, L, R in (("R", [(0.18, -0.01, 0.565), (0.285, -0.025, 0.55), (0.355, -0.035, 0.51)], [(0.375, -0.125, 0.235), (0.378, -0.095, 0.35), (0.382, -0.04, 0.5), (0.39, 0.0, 0.64), (0.396, 0.02, 0.745), (0.398, 0.03, 0.815)], [0.076, 0.094, 0.086, 0.067, 0.042, 0.012]),
                        ("L", [(-0.18, -0.01, 0.565), (-0.28, -0.035, 0.56), (-0.33, -0.055, 0.54)], [(-0.292, -0.232, 0.468), (-0.308, -0.16, 0.495), (-0.332, -0.045, 0.533), (-0.352, 0.05, 0.575), (-0.36, 0.13, 0.615), (-0.365, 0.185, 0.645)], [0.076, 0.09, 0.084, 0.064, 0.04, 0.012])):
        b.add("upper" + t, tube(sh, [0.085, 0.068, 0.066], seg=22), HIDE, "arm" + t); b.add("fore" + t, tube(L, R, seg=26), HIDE, "arm" + t)
        e = np.array(L[0]); d = unit(*(e - np.array(L[1]))); x = unit(*np.cross((0, 1.0, 0.2) if t == "R" else (0, 0, 1.0), d)); y = np.cross(d, x)
        for i, a in enumerate((-0.95, 0.0, 0.95) if t == "R" else (0.55, 1.75, 3.5)):
            if t == "R":
                p = e + d * 0.05 + x * 0.046 * a; q = unit(*(d + x * 0.16 * a - np.array([0, 0.12, 0])))
            else:
                w = x * math.cos(a) + y * math.sin(a); p = e + d * 0.045 + w * 0.052; q = unit(*(d + w * 0.12))
            claw(b, f"claw{t}{i}", "arm" + t, p, q, 0.085, 0.028)


def rhyperior(src, out, horn=(1.0, 1.0)):
    k = Kit(src, coat="shell"); b = g.Bird(k); add_body(b); add_arms(b)
    b.paint(lambda P: 0.55 * smoothstep(0.22, 0.02, P[:, 2]), HIDEDK); b.paint(lambda P: 0.4 * smoothstep(0.5, 0.75, P[:, 2]), HIDELT, on=["head", "chest", "nape", "fore"])
    tree = b.skin(0.0095, 4)
    def ray(o, d):
        h = tree.ray_cast(Vector(o), Vector(unit(*d))); return np.array(h[0]), np.array(h[1])
    def put(name, o, n, up, w, h, thick, bone, reach=0.35, **kw):                                  # a rock where the ray from o + n meets the hide, square on it
        o, n = np.array(o, float), unit(*n); p, m = ray(o + n * reach, -n); rock(b, name, p, unit(*(n * 0.6 + m * 0.4)), up, w, h, thick, bone, **kw)
    # the belt, all the way round, and the plates
    for i in range(11):
        a = 2 * math.pi * i / 11 + 0.285; p = np.array([math.sin(a), -math.cos(a), 0]) / math.hypot(math.sin(a) / 0.274, math.cos(a) / 0.234); n = unit(p[0] / 0.274 ** 2, p[1] / 0.234 ** 2, 0); p[2] = 0.352; rock(b, f"belt{i}", p, n, (0, 0, 1), 0.15 if abs(n[0]) > 0.5 else 0.158, 0.17, 0.034, "body", cut=0.26, seed=i)
    put("navel", (0, 0, 0.2), (-0.15, -1, -0.15), (0.1, 0, 1), 0.13, 0.09, 0.026, "body", seed=20)
    for s, t in ((1, "R"), (-1, "L")):
        S = lambda *v: (v[0] * s, v[1], v[2])
        put("knee" + t, S(0.17, -0.02, 0.185), S(0.55, -1, 0.1), (0, 0, 1), 0.088, 0.088, 0.024, "leg" + t, seed=21 + s); put("hip" + t, S(0.17, 0.02, 0.19), S(1, 0.45, 0.0), (0, 0, 1), 0.1, 0.1, 0.024, "leg" + t, seed=24 + s, reach=0.13)
        put("shoulder" + t, S(0.17, 0.0, 0.58), S(0.62, -0.42, 0.72), S(0.25, 0.3, 1), 0.15, 0.135, 0.034, "body", seed=27 + s); put("chest" + t, S(0.1, 0, 0.5), S(0.42, -1, 0.12), S(0.25, 0, 1), 0.085, 0.095, 0.026, "body", seed=30 + s)
        put("blade" + t, S(0.09, 0, 0.55), S(0.42, 1, 0.25), (0, 0, 1), 0.13, 0.12, 0.03, "body", seed=33 + s); put("temple" + t, S(0.0, -0.075, 0.755), S(1, 0.12, 0.32), (0, 0.2, 1), 0.09, 0.085, 0.024, "head", seed=36 + s)
        put("brow" + t, S(0.062, -0.13, 0.785), S(0.42, -0.85, 0.42), S(-0.42, 0, 1), 0.098, 0.04, 0.026, "head", seed=39 + s, cut=0.45, sink=0.012)
    put("crown", (0, -0.1, 0.78), (0, 0.1, 1), (0, 1, 0), 0.13, 0.11, 0.024, "head", seed=42); put("occiput", (0, -0.09, 0.75), (0, 1, 0.5), (0, 0, 1), 0.12, 0.09, 0.024, "head", seed=43)
    put("guardR", (0.388, 0.0, 0.6), (0.15, -1, 0.1), (0, 0, 1), 0.075, 0.15, 0.024, "armR", seed=44, cut=0.4); put("guardL", (-0.345, -0.03, 0.545), (-0.55, -0.1, 1), (0, 1, 0), 0.08, 0.14, 0.024, "armL", seed=45, cut=0.4)
    # the drill, the horn over it, the bore, the mouth's line with its fangs
    drill(b, "drill", (0, -0.252, 0.712), (0, -1, 0.0), 0.19, 0.05); drill(b, "horn", (0, -0.195, 0.812), (0, -0.42, 1), 0.135 * horn[0], 0.038 * horn[1], turns=0)
    e, d = np.array([-0.292, -0.232, 0.468]), unit(0.02, -0.09, -0.035); p, _ = ray(e + d * 0.3, -d); C.patch(k, tree, p, d, (0.036, 0.036), None, BLACK, eps=0.004, rings=10, segs=56)
    A = np.linspace(-1.5, 1.5, 45); L = [ray((0.5 * math.sin(a), -0.17 - 0.5 * math.cos(a), 0.662 + 0.014 * abs(math.sin(a))), (-math.sin(a), math.cos(a), 0))[0] for a in A]; b.add("lips", outward(tube(L, [0.0036] * len(L), seg=8, per=1)), SEAM, "head", fuse=False)
    for i, a in enumerate((0.42, 0.72, 1.02)):
        for s in (1, -1):
            p = L[int(np.argmin(np.abs(A - a * s)))]; o = unit(math.sin(a) * s, -math.cos(a), 0); b.add(f"fang{i}{s}", outward(tube([p - o * 0.004 + (0, 0, -0.004), p + o * 0.003 + (0, 0, 0.009), p + o * 0.001 + (0, 0, 0.024)], [0.0095, 0.007, 0.0012], seg=10)), "#F1F1F3", "head", fuse=False, surface="shell")
    b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.035)
    E = [(ray((0.6 * s * 0.68, -0.165 - 0.6 * 0.73, 0.742), (-0.68 * s, 0.73, 0))[0], unit(0.8 * s, -1, 0.08)) for s in (1, -1)]
    D.eyes5(b, k.name, E, (0.032, 0.026), D.EYE, D.look, HIDE, INK, rim=INK, rimwide=1.17, cut=(0.12, 0.5), shut=1.0, lw=0.22)
    k.export(out)


if __name__ == "__main__":
    rhyperior(*args())
