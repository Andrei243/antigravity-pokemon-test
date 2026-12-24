# Aggron (No. 306) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aggron.py -- <the export's Aggron.glb> <out.glb>
# From its two pictures: a beast of iron in white armour. A barrel of dark plate on legs like pillars, a white collar as wide as a
# drum round each knee and a smaller one round each wrist; two chimneys of iron that rise from its shoulders; and a great white
# helm, hollow-eyed, with a horn like a plough from its brow, one more from each temple, a blue eye under its edge and jaws with
# torn edges, lapped down the nape in three plates. The tail comes round to its left.
# For others: lathe (a closed turned piece from a profile), lap (a plate bent over a neck or a back).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, sheet, boxy, inside, smoothstep, unit, srgb, outward, args, sibling

cz = sibling("charizard"); nk = cz.nk; rh = nk.rh; ramp = nk.ramp
IRON, IRONLT, IRONDK, SEAM = "#5B626C", "#737B86", "#3E444D", "#2B2F37"
WHITE, SHADE, INK, MOUTH, MOUTHDK = "#DADDE2", "#AEB4BE", "#121317", "#E27A78", "#8E2C34"
CLAW = [(0, "#B9BEC7"), (0.45, "#D8DCE2"), (1, "#E8EBEF")]


class Iron(cz.Turn):
    hide = IRON; about = 6.0


def lathe(o, d, prof, seg=40):
    """A closed ring or drum: prof is (radius, height along d) once round its section, no point on the axis."""
    o, d = np.array(o, float), unit(*d); x = unit(*np.cross((0.1, 1, 0), d)); y = np.cross(d, x); w = np.linspace(0, 2 * math.pi, seg, endpoint=False); m = len(prof)
    V = np.concatenate([o + d * h + r * (np.cos(w)[:, None] * x + np.sin(w)[:, None] * y) for r, h in prof]); return outward((V, [[i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % m) * seg + (j + 1) % seg, ((i + 1) % m) * seg + j] for i in range(m) for j in range(seg)]))


def collar(b, name, bone, o, d, r, high, thick):
    """A white drum round a limb: flat outside, its edges rolled in."""
    h = high / 2; V, F = lathe(o, d, [(r - thick, -h * 0.9), (r * 0.955, -h), (r, -h * 0.72), (r * 1.035, -h * 0.1), (r * 1.0, h * 0.62), (r * 0.93, h * 0.95), (r - thick, h * 0.9)]); t = ((V - np.array(o)) @ unit(*d)) / h
    b.add(name, (V, F), None, bone, tint=ramp(t, [(-1, SHADE), (-0.3, WHITE), (1, WHITE)]), fuse=False, surface="shell")


def lap(b, name, bone, line, wide, spread, colours, thick=0.016, flare=0.012):
    """A plate bent over the nape: from line[0] to line[1], wide the radii at both ends, spread the degrees it reaches down."""
    a, e = np.array(line[0], float), np.array(line[1], float); d = unit(*(e - a)); u = unit(*np.cross((1, 0, 0), d)); u = u * (1 if u[2] > 0 else -1); x = np.array([1.0, 0, 0])
    def at(p, q):
        w = np.radians((p - 0.5) * 2 * spread); r = wide[0] + (wide[1] - wide[0]) * q + flare * q ** 3; c = a + (e - a) * (q * (1 - 0.18 * np.abs(p - 0.5) * 2))[..., None]; return c + (r * np.sin(w))[..., None] * x + (r * np.cos(w))[..., None] * u
    V, F = outward(sheet(at, 33, 9, thick)); t = np.clip((V - a) @ d / np.linalg.norm(e - a), 0, 1); b.add(name, (V, F), None, bone, tint=ramp(t, colours), fuse=False, surface="shell")


def add_body(b):
    A = lambda n, s, bone="body", **kw: b.add(n, s, IRON, bone, **kw)
    A("hips", ell((0, 0.0, 0.185), (0.175, 0.16, 0.115))); A("belly", ell((0, -0.01, 0.29), (0.158, 0.15, 0.16), deform=boxy(2.3))); A("chest", ell((0, -0.01, 0.46), (0.172, 0.145, 0.13), deform=boxy(2.2))); A("nape", tube([(0, 0.02, 0.53), (0, -0.02, 0.62), (0, -0.07, 0.7)], [0.135, 0.115, 0.095], seg=24))
    A("thigh", ell((0.185, -0.01, 0.235), (0.11, 0.125, 0.11)), bone="leg{s}", mirror=True); A("shin", tube([(0.2, -0.03, 0.2), (0.212, -0.04, 0.11), (0.216, -0.045, 0.085)], [0.108, 0.088, 0.084], seg=24), bone="leg{s}", mirror=True); A("foot", ell((0.22, -0.095, 0.042), (0.084, 0.095, 0.045), rot=(0, 0, 10), deform=boxy(2.5)), bone="leg{s}", mirror=True)
    # the chimneys on the shoulders, broad at the foot, cut off flat, and the arms that hang from them
    A("shoulder", ell((0.185, 0.0, 0.52), (0.088, 0.1, 0.12)), bone="arm{s}", mirror=True); A("chimney", tube([(0.19, 0.005, 0.54), (0.215, 0.015, 0.64), (0.232, 0.025, 0.72), (0.24, 0.032, 0.82)], [0.09, 0.064, 0.046, 0.044], seg=22), bone="arm{s}", mirror=True); b.add("top", ell((0.24, 0.032, 0.835), (0.09, 0.09, 0.055), rot=(4, 8, 0), deform=boxy(9.0)), IRONDK, "arm{s}", mirror=True, carve=True)
    b.each("arm", lambda s: tube([(0.21, -0.01, 0.5), (0.265, -0.035, 0.44), (0.285, -0.09, 0.41)] if s == "R" else [(0.21, -0.02, 0.5), (0.285, -0.075, 0.43), (0.3, -0.14, 0.42)], [0.078, 0.066, 0.062], seg=20), IRON, "arm{s}")
    b.each("fist", lambda s: ell((0.283, -0.17, 0.405) if s == "R" else (0.298, -0.225, 0.43), (0.074, 0.08, 0.074), deform=boxy(2.2)), IRON, "arm{s}")


def add_armour(b):
    for s, t in ((1, "R"), (-1, "L")):
        S = lambda *v: (v[0] * s, v[1], v[2]); collar(b, "knee" + t, "leg" + t, S(0.196, -0.024, 0.228), S(0.12, -0.12, 1), 0.143, 0.13, 0.05)
        e, d = ((0.284, -0.105, 0.41), (0.0, 1, 0.1)) if s > 0 else ((0.299, -0.158, 0.424), (0.03, 1, -0.1)); collar(b, "wrist" + t, "arm" + t, S(*e), S(*d), 0.092, 0.07, 0.035)
        for i, q in enumerate((-0.05, 0.002, 0.054)):
            nk.talon(b, f"toe{t}{i}", "leg" + t, S(0.236 + q, -0.172 + 0.5 * abs(q), 0.034), S(0.18 + q * 7, -1, -0.12), 0.07, 0.027, stops=CLAW)
        c = np.array((0.283, -0.17, 0.405) if s > 0 else (0.298, -0.225, 0.43)); D_ = [((-0.045, -0.062, 0.02), (-0.35, -0.75, -0.5)), ((0.0, -0.075, 0.012), (0.0, -0.8, -0.6)), ((0.045, -0.06, 0.012), (0.3, -0.7, -0.55))] if s > 0 else [((-0.04, -0.045, 0.05), (-0.2, -0.6, 0.75)), ((0.004, -0.058, 0.052), (0.0, -0.65, 0.75)), ((0.045, -0.05, 0.035), (0.3, -0.7, 0.55))]
        for i, (p, d) in enumerate(D_):
            q = c + np.array(p); nk.talon(b, f"claw{t}{i}", "arm" + t, S(*q), S(*d), 0.062, 0.021, stops=CLAW)


HC = np.array([0, -0.12, 0.775]); HY, HZ, OPEN = HC[1] + 0.012, HC[2] - 0.1, 0.62


def add_head(b):
    A = lambda n, s, c=WHITE, **kw: b.add(n, s, c, "head", **kw)
    b.look((0, -0.06, 0.7), yaw=-14, pitch=5, size=1.17)
    A("skull", ell(HC + (0, 0.0, 0.018), (0.104, 0.128, 0.082), deform=boxy(2.15))); A("face", tube([HC + (0, -0.01, -0.04), HC + (0, -0.075, -0.058), HC + (0, -0.125, -0.068)], [0.09, 0.076, 0.05], seg=24)); A("cheek", ell(HC + (0.06, 0.012, -0.06), (0.04, 0.068, 0.07)), mirror=True)
    A("jaw", tube([HC + (0, 0.01, -0.12), HC + (0, -0.05, -0.155), HC + (0, -0.105, -0.185)], [0.08, 0.066, 0.042], seg=22)); A("rim", tube([HC + (0.0, -0.128, -0.0), HC + (0.07, -0.098, -0.006), HC + (0.104, -0.02, -0.018), HC + (0.1, 0.06, -0.024)], [0.03, 0.022, 0.018, 0.014]), mirror=True)
    A("horn", blade([HC + (0, -0.045, 0.045), HC + (0, -0.135, 0.01), HC + (0, -0.225, -0.062), HC + (0, -0.31, -0.15)], [0.074, 0.062, 0.036, 0.002], (0, 0.55, 1), 0.72))
    b.paint(lambda P: inside(np.hypot((P[:, 1] - HC[1] + 0.028) / 0.036, (P[:, 2] - HC[2] - 0.03) / 0.03) - 1, 0.12) * (np.abs(P[:, 0]) > 0.05), INK, on=["skull"]); b.paint(lambda P: inside(np.hypot((P[:, 1] - HC[1] - 0.052) / 0.022, (P[:, 2] - HC[2] - 0.036) / 0.027) - 1, 0.14) * (np.abs(P[:, 0]) > 0.04), INK, on=["skull"])
    b.paint(lambda P: inside(np.hypot((P[:, 1] - HC[1] + 0.068) / 0.034, (P[:, 2] - HC[2] + 0.034) / 0.022) - 1, 0.14) * (np.abs(P[:, 0]) > 0.03), INK, on=["skull", "face", "rim"])
    for s in (1, -1):
        V, F = outward(tube([HC + (0.082 * s, -0.024, 0.026), HC + (0.108 * s, -0.12, 0.034), HC + (0.112 * s, -0.24, 0.036)], [0.026, 0.0205, 0.0015], seg=18, per=6)); t = np.clip((HC[1] - V[:, 1]) / 0.24, 0, 1); b.add(f"side{s}", (V, F), None, "head", tint=ramp(t, [(0, SHADE), (0.35, WHITE), (1, "#E6E8EC")]), fuse=False, surface="shell")
    w, f = 0.125, 0.24; b.gape("gape", hull([(s * w, HY + 0.003, HZ + z) for s in (1, -1) for z in (0.006, -0.006)] + [(s * w, HY - f, HZ + z) for s in (1, -1) for z in (0.0, -f * OPEN)]), MOUTH)
    b.ahead()


def add_mouth(b, tree):
    """The jaws' torn edges: broad points of the armour itself."""
    low = lambda y: HZ - (HY - y) * OPEN; high = lambda y: HZ; c = (0, HC[1] - 0.03)
    nk.teeth(b, tree, "low", low, (-62, -20, 20, 62), c, 1, lambda a: (0.036, 0.0165), inset=0.002, colour=WHITE); nk.teeth(b, tree, "high", high, (-78, -42, 0, 42, 78), c, -1, lambda a: (0.034, 0.0165), inset=0.002, colour=WHITE)
    b.add("gullet", ell(HC + (0, -0.02, -0.112), (0.05, 0.05, 0.02), rot=(20, 0, 0), sub=3), MOUTHDK, "head", fuse=False)
    for s in (1, -1):
        p, n = nk.hit(tree, HC + (0.036 * s, -0.5, -0.064), (0, 1, 0)); b.add(f"nostril{s}", ell(p, (0.015, 0.008, 0.011), rot=(0, 25 * s, 0), sub=3), INK, "head", fuse=False)


EYE = [(-1.0, -0.2), (-0.5, 0.42), (0.2, 0.7), (0.9, 0.8), (1.0, 0.1), (0.6, -0.6), (0.0, -0.85), (-0.7, -0.7)]


def look(u, v):
    c = np.tile(srgb("#41AEDB"), (len(u), 1)); c[v > 0.45] = srgb("#2C86B4"); c[np.hypot((u + 0.2) / 0.16, (v + 0.1) / 0.5) < 1] = srgb(INK); c[np.hypot((u + 0.02) / 0.13, (v - 0.22) / 0.16) < 1] = 1.0
    return c


def aggron(src, out):
    k = Kit(src, coat="skin"); b = Iron(k); add_body(b); add_armour(b); add_head(b)
    b.paint(lambda P: 0.55 * smoothstep(0.2, 0.0, P[:, 2]), IRONDK); b.paint(lambda P: 0.45 * smoothstep(0.35, 0.6, P[:, 2]), IRONLT, on=["chest", "shoulder", "chimney"])
    head = ["skull", "face", "jaw", "cheek", "rim", "horn"]; own = b.coats; b.coats = ((lambda P: np.ones(len(P)), WHITE, b.base),)      # round the mouth all is helm
    for i, (p, q, r0, r1) in enumerate((((0, -0.06, 0.725), (0, 0.055, 0.7), 0.108, 0.122), ((0, 0.02, 0.69), (0, 0.115, 0.625), 0.122, 0.13), ((0, 0.075, 0.63), (0, 0.16, 0.545), 0.12, 0.118))[::-1]):
        lap(b, f"nape{i}", "head" if i == 2 else "body", (p, q), (r0, r1), 62, [(0, SHADE), (0.35, WHITE), (1, WHITE)])
    tree = rh.only(b, ("belly", "hips", "chest"))
    nk.seam(b, tree, "seamv", [(0.0, 0, z) for z in (0.44, 0.36, 0.28, 0.21)], "body", r=0.004, colour=SEAM); nk.seam(b, tree, "belt", [(x, 0, 0.2 + 0.7 * x * x) for x in (-0.15, -0.075, 0, 0.075, 0.15)], "body", r=0.0045, colour=SEAM); nk.seam(b, tree, "breast", [(x, 0, 0.44 - 0.5 * x * x) for x in (-0.15, -0.075, 0, 0.075, 0.15)], "body", r=0.004, colour=SEAM)
    nk.rings(b, "tail", [(0, 0.05, 0.2), (0.07, 0.2, 0.165), (0.17, 0.31, 0.135), (0.27, 0.37, 0.15), (0.345, 0.385, 0.225)], [0.135, 0.125, 0.1, 0.066, 0.01], (0.42, 0.58, 0.74), hide=IRON, light=IRONLT, dark=IRONDK, line=SEAM)
    b.again(); add_mouth(b, nk.head_tree(b)); b.ahead(); b.form(voxel=0.0085, smooth=4, band=0.005, wband=0.03)
    b.again(); b.eyes(HC + (0.078, -0.07, -0.036), unit(0.8, -0.8, 0.05), (0.027, 0.0195), EYE, look, "#3A3D45", cut=(0.1, 0.45), shut=1.0, lw=0.24, rimwide=1.2)
    k.export(out)


if __name__ == "__main__":
    aggron(*args())
