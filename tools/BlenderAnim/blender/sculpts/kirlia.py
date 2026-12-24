# Kirlia (No. 281) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kirlia.py -- <the export's Kirlia.glb> <out.glb>
# From its two pictures: a dancer that is a third head. A ball of green hair, its fringe one sweep from the open temple
# down across the other side of the face to the chin, one great red eye under its edge; a flat red horn at each side of
# the crown; two broad falls of hair that hang from the temples and flare; a white slip of a body with its forearms
# folded and its hands meeting; a skirt of five panels that lift, dip and are cut straight at the hem, parted in front on
# green; and two green legs that run together to one point. It is grown from gardevoir.py, whose cloth it wears.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, srgb, spline, outward, args, sibling

gd = sibling("gardevoir"); g = gd.g; ramp = gd.ramp; cloth = gd.cloth; eyes5 = gd.eyes5; ease = sibling("aurelias").ease
GREEN, GREENLT, GREENDK, LINE = gd.GREEN, gd.GREENLT, gd.GREENDK, gd.LINE
WHITE, WHITEDK, FACE, INK = gd.WHITE, gd.WHITEDK, gd.FACE, gd.INK
HORN, HORNDK = "#E0607F", "#B9415F"

HC, HR = np.array([0, -0.005, 0.578]), 0.127
EDGE = gd.rows([(-180, -52), (-120, -50), (-75, -52), (-45, -56), (-22, -58), (-8, -50), (2, -37), (12, -20), (24, -5), (38, 4), (52, 9), (70, 8), (95, -10), (130, -45), (180, -52)])


def ball(a, e, r=1.0):
    e = np.radians(e); return HC + np.stack([np.sin(a) * np.cos(e) * r, -np.cos(a) * np.cos(e) * r, np.sin(e) * r * 0.96], -1) * HR


def add_head(b):
    A = lambda n, s, c=FACE, **kw: b.add(n, s, c, "head", **kw)
    A("skull", ell(HC + (0, -0.004, -0.01), (0.11, 0.108, 0.102)))
    A("chin", ell(HC + (0, -0.04, -0.066), (0.062, 0.052, 0.036)))
    def cap(u, v):
        a = -math.pi + 2 * math.pi * u; e = 89.0 - (89.0 - EDGE(a)) * v
        return ball(a, e, 1.0 + 0.045 * np.exp(-((np.degrees(a) + 20) / 32) ** 2) * v)
    def shade(u, v):
        e = 89.0 - (89.0 - EDGE(-math.pi + 2 * math.pi * u)) * v; return ramp(np.clip((e + 60) / 150, 0, 1), [(0, GREENDK), (0.3, GREEN), (0.75, GREENLT), (1, GREENLT)])
    cloth(b, "hair", cap, 121, 36, 0.011, shade, lambda u, v: np.tile(srgb(GREENDK), (len(u), 1)), "head", surface="hair")
    # the falls at the temples: they hang clear of the ball and flare, cut straight
    Z = HC[2]
    for s, tag in ((1, "R"), (-1, "L")):
        def fall(u, v, s=s):
            a = np.radians(52 + 84 * u); r = np.interp(v, [0, 0.12, 0.4, 1], [0.108, 0.13, 0.153, 0.212]); z = Z + 0.052 - 0.262 * v + 0.03 * v * np.sin(math.pi * np.clip(u, 0, 1)) - 0.012 * v * (1 - u) + 0.03 * v * u
            return np.stack([s * np.sin(a) * r * 1.02, -np.cos(a) * r * 0.86 - 0.005, z], -1)
        cloth(b, "fall" + tag, fall, 30, 16, 0.019, lambda u, v: ramp(v, [(0, GREEN), (0.4, GREEN), (1, GREENLT)]) * (1 - 0.14 * np.exp(-((u - 0.5) / 0.05) ** 2) * (v > 0.2))[:, None], lambda u, v: np.tile(srgb(GREENDK), (len(u), 1)), "head", surface="hair")
        t = np.linspace(0, 1, 12); L = fall(np.full(12, 0.52), 0.28 + 0.7 * t); o = L - np.array([0, 0, 0]) * 1.0; o = o + np.stack([L[:, 0], L[:, 1], 0 * t], -1) / np.linalg.norm(L[:, :2], axis=1)[:, None] * 0.0098
        A("strand" + tag, outward(tube(o, np.interp(t, [0, 0.2, 1], [0.0006, 0.0022, 0.0024]), seg=6, per=1)), LINE, fuse=False)
        # the horn: a flat red oval that leans out
        d, n = unit(0.62 * s, 0.06, 0.8), unit(0.42 * s, -0.86, -0.1); n = unit(*(n - d * (n @ d))); w = np.cross(n, d)
        V, F = ell((0, 0, 0), (0.0405, 0.0125, 0.088), sub=4); V[:, 0] *= 1 + 0.18 * V[:, 2] / 0.088
        P = np.array([0.112 * s, 0.006, Z + 0.092]) + V[:, :1] * w + V[:, 1:2] * n + V[:, 2:] * d
        A("horn" + tag, outward((P, F)), None, tint=ramp(np.clip(0.5 + V[:, 1] / 0.025 + 0.25 * V[:, 2] / 0.088, 0, 1), [(0, HORNDK), (0.5, HORN), (1, HORN)]), fuse=False, surface="shell")
    for i, (a0, a1, e0, e1) in enumerate(((20, -58, 78, -46),)):
        t = np.linspace(0, 1, 24); a = np.radians(a0 + (a1 - a0) * np.sin(t * math.pi / 2)); P = ball(a, e0 + (e1 - e0) * t, 1.045 + 0.045 * np.exp(-((np.degrees(a) + 20) / 32) ** 2) * t)
        A(f"part{i}", outward(tube(P, np.interp(t, [0, 0.2, 0.9, 1], [0.0006, 0.0022, 0.0024, 0.001]), seg=6, per=1)), LINE, fuse=False)
    t = np.linspace(0, 1, 20); P = ball(np.radians(182 + 6 * t), 70 - 118 * t, 1.043)
    A("partb", outward(tube(P, np.interp(t, [0, 0.2, 0.9, 1], [0.0006, 0.0022, 0.0024, 0.001]), seg=6, per=1)), LINE, fuse=False)


def add_mouth(b):
    tree = b.skin(0.007, 3); L = []
    for x, z in ((-0.02, -0.078), (-0.006, -0.0805), (0.008, -0.08), (0.019, -0.076)):
        h = tree.ray_cast(Vector(HC + (x, -0.4, z)), Vector((0, 1, 0))); L.append(np.array(h[0]) - (0, 0.001, 0))
    b.add("mouth", outward(tube(L, [0.0006, 0.0021, 0.0021, 0.0006], seg=6, per=4)), "#6E5560", "head", fuse=False)


def add_body(b):
    A = lambda n, s, c=WHITE, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("neck", tube([(0, 0.0, 0.46), (0, -0.002, 0.52)], [0.0135, 0.0135]), FACE, "head")
    A("trunk", tube([(0, 0, 0.472), (0, 0, 0.44), (0, 0, 0.4), (0, 0, 0.352)], [0.015, 0.024, 0.029, 0.034], seg=20))
    A("hip", ell((0, 0.002, 0.325), (0.036, 0.03, 0.042)), GREEN)
    for s, tag in ((1, "R"), (-1, "L")):
        A("up" + tag, tube([(0.014 * s, 0.0, 0.463), (0.062 * s, -0.004, 0.438), (0.108 * s, -0.012, 0.408)], [0.0115, 0.0118, 0.0145]), bone="arm" + tag)
        A("fore" + tag, tube([(0.108 * s, -0.012, 0.408), (0.075 * s, -0.045, 0.394), (0.035 * s, -0.066, 0.396), (0.007 * s, -0.073, 0.404)], [0.0145, 0.0195, 0.0185, 0.008]), bone="arm" + tag)
        A("leg" + tag, tube([(0.019 * s, 0.0, 0.315), (0.0255 * s, 0.0, 0.225), (0.0205 * s, -0.004 * s, 0.135), (0.0095 * s, -0.008 * s, 0.06), (0.002 * s, -0.009 * s, 0.004)], [0.0195, 0.0165, 0.0185, 0.0165, 0.0025]), GREEN, "leg" + tag)


def add_skirt(b):
    """Five panels, the two in front the longest, each a little over or under its neighbours."""
    for i, (c, w, k, lift) in enumerate(((56, 78, 1.0, 0.0), (-56, 78, 1.0, 0.0), (118, 62, 1.02, 0.034), (-118, 62, 1.02, 0.034), (180, 74, 0.95, 0.008))):
        def at(u, v, c=c, w=w, k=k, lift=lift):
            q = 2 * u - 1; front = q * (-1 if c > 0 else 1) if abs(c) < 170 else 0 * q
            a = np.radians(c + q * w / 2 * (0.86 + 0.24 * v)); r = np.interp(v, [0, 0.2, 0.5, 0.8, 1], [0.024, 0.07, 0.148, 0.222, 0.266]) * k * (1 - 0.05 * front * v)
            z = np.interp(v, [0, 0.2, 0.5, 0.8, 1], [0.374, 0.338, 0.29, 0.262, 0.254]) + lift * v - 0.036 * v * (front + 0.5) * (abs(c) < 90) - 0.012 * v * q * q + 0.0045 * v * np.cos(2 * math.pi * q)
            return np.stack([np.sin(a) * r, -np.cos(a) * r, z], -1)
        fold = lambda u, v: np.clip(np.cos(2 * math.pi * (2 * u - 1)) * -0.5 + 0.5, 0, 1) ** 2 * v
        cloth(b, f"panel{i}", at, 25, 14, 0.0095, lambda u, v, f=fold: ramp(np.clip(0.55 * f(u, v), 0, 1), [(0, WHITE), (0.3, WHITE), (1, WHITEDK)]), lambda u, v: np.tile(srgb(WHITEDK), (len(u), 1)), "body", surface="cloth")


EYE = [tuple(p[:2]) for p in spline(np.array([(-0.98, -0.3, 0), (-0.8, 0.5, 0), (-0.25, 0.95, 0), (0.4, 0.98, 0), (0.88, 0.55, 0), (1.0, -0.1, 0), (0.75, -0.7, 0), (0.2, -0.98, 0), (-0.45, -0.92, 0), (-0.85, -0.7, 0)], float), per=4, closed=True)]


def look(u, v):
    c = np.tile(srgb("#EDEFF2"), (len(u), 1)); d = np.hypot((u + 0.12) / 0.66, (v + 0.02) / 0.88)
    c[d < 1] = srgb("#7E1F3C"); c[d < 0.9] = srgb("#D94A69"); c[np.hypot((u + 0.18) / 0.2, (v + 0.1) / 0.34) < 1] = srgb("#160E14"); c[np.hypot((u + 0.02) / 0.19, (v - 0.36) / 0.2) < 1] = 1.0
    return c


def kirlia(src, out):
    k = Kit(src, coat="skin"); b = g.Bird(k)
    add_body(b); add_head(b); add_mouth(b); add_skirt(b)
    ob = b.build(voxel=0.0062, smooth=3, band=0.004, wband=0.02); ease(ob, {"arm": 0.5})      # or its raised hands go through the falls
    p, n = HC + (0.043, -0.098, -0.032), unit(0.38, -1, -0.12)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.037, 0.04), EYE, look, FACE, INK, rim=INK, rimwide=1.1, cut=(0.14, 0.4), shut=0.92, lw=0.16)
    k.export(out)


if __name__ == "__main__":
    kirlia(*args())
