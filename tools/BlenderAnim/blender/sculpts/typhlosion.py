# Typhlosion (No. 157) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/typhlosion.py -- <the export's Typhlosion.glb> <out.glb>
# From its two pictures: a great badger of fire reared up to roar. A body like a bell, widest at the haunches and drawn up without
# a break into the neck; tiny feet, short arms held out from it; a long flat head flung back with its jaws wide open; a
# dark blue mantle from the brow down the whole back, ragged at its edge, to a tuft of a tail; and round the neck a great
# collar of fire in long torn tongues.
# Turned at rest toward the front camera (charizard.py's Turn), which so sees it as the pictures do.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, blade, boxy, inside, smoothstep, unit, srgb, outward, args, sibling

cz = sibling("charizard"); nk = cz.nk; ramp = nk.ramp
CREAM, CREAMLT, CREAMDK = "#EFD58C", "#F8E6A8", "#C9A658"
NAVY, NAVYLT, MOUTH, TONGUE, INK = "#27465A", "#375E75", "#7A2430", "#E4857F", "#17161C"
FLAME, FLAMEMID, FLAMECORE = "#E93A22", "#F58B26", "#FBC93C"


class Volcano(cz.Turn):
    hide = CREAM; about = 14.0


HC = np.array([0, -0.085, 0.745]); HY, HZ, OPEN = HC[1] + 0.0, HC[2] - 0.022, 0.86


def add_body(b):
    A = lambda n, s, bone="body", c=CREAM, **kw: b.add(n, s, c, bone, **kw)
    A("bell", tube([(0, 0.0, 0.205), (0, 0.0, 0.265), (0, 0.002, 0.35), (0, 0.004, 0.45), (0, 0.0, 0.56), (0, -0.015, 0.66), (0, -0.045, 0.73)], [0.2, 0.197, 0.18, 0.152, 0.124, 0.104, 0.088], seg=40, per=8))
    A("haunch", ell((0.155, -0.035, 0.155), (0.105, 0.145, 0.135), rot=(0, -10, -10)), bone="leg{s}", mirror=True)
    A("foot", tube([(0.17, -0.09, 0.06), (0.195, -0.155, 0.033), (0.21, -0.205, 0.022)], [0.056, 0.036, 0.026], seg=18), bone="leg{s}", mirror=True)
    A("arm", tube([(0.11, -0.02, 0.515), (0.175, -0.045, 0.475), (0.24, -0.085, 0.43), (0.29, -0.12, 0.395)], [0.068, 0.058, 0.044, 0.031], seg=22), bone="arm{s}", mirror=True)
    for i, q in enumerate((-0.021, 0.0, 0.021)):
        A(f"toe{i}", tube([(0.208 + q * 0.6, -0.2, 0.021), (0.218 + q * 1.3, -0.236 + abs(q) * 0.5, 0.014), (0.222 + q * 1.5, -0.252 + abs(q) * 0.5, 0.008)], [0.0125, 0.0095, 0.003], seg=10), bone="leg{s}", mirror=True)
        A(f"finger{i}", tube([(0.288, -0.12 + q * 0.7, 0.395 - abs(q) * 0.1), (0.32, -0.142 + q * 1.3, 0.371), (0.338, -0.153 + q * 1.5, 0.351)], [0.0135, 0.0105, 0.003], seg=10), bone="arm{s}", mirror=True)
    A("thumb", tube([(0.272, -0.115, 0.385), (0.28, -0.135, 0.355), (0.283, -0.14, 0.338)], [0.0125, 0.009, 0.003], seg=10), bone="arm{s}", mirror=True)


def mantle(P):
    """How far forward the dark back reaches: a strip, ragged with teeth that point down, broad over the crown."""
    z = P[:, 2]; a = np.degrees(np.arctan2(np.abs(P[:, 0]), P[:, 1] + 0.02 + 0.06 * smoothstep(0.62, 0.74, z)))
    saw = 10 * (((z * 9.0) % 1.0) - 0.5); w = np.interp(z, [0.08, 0.2, 0.45, 0.6, 0.7, 0.78], [44, 50, 48, 50, 58, 64]) + saw * smoothstep(0.62, 0.5, z); return inside((a - w) * 0.0028, 0.0045) * (P[:, 1] > -0.05)


def add_head(b):
    A = lambda n, s, c=CREAM, **kw: b.add(n, s, c, "head", **kw)
    b.look((0, -0.03, 0.7), yaw=-26, pitch=-31, size=1.2)
    A("skull", ell(HC + (0, 0.012, 0.004), (0.078, 0.092, 0.066), deform=boxy(2.15))); A("snout", tube([HC + (0, -0.03, 0.002), HC + (0, -0.1, -0.002), HC + (0, -0.158, -0.008)], [0.064, 0.048, 0.028], seg=22))
    A("jaw", tube([HC + (0, 0.015, -0.075), HC + (0, -0.05, -0.122), HC + (0, -0.098, -0.158)], [0.07, 0.05, 0.03], seg=22)); A("cheek", ell(HC + (0.05, 0.01, -0.04), (0.034, 0.062, 0.055)), mirror=True)
    A("lock", blade([HC + (0.05, 0.05, 0.035), HC + (0.07, 0.11, 0.045), HC + (0.082, 0.175, 0.03)], [0.034, 0.025, 0.003], (0.6, -0.2, 0.8), 0.5), mirror=True)
    crown = lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 1] - HC[1], [-0.11, -0.05, 0.0, 0.05], [0.0, 0.03, 0.052, 0.1]), 0.0045) * (P[:, 2] > HC[2] + np.interp(P[:, 1] - HC[1], [0.0, 0.06, 0.1], [0.0, -0.02, -0.12]))
    b.paint(crown, NAVY, on=["skull", "snout", "lock"]); b.paint(lambda P: (P[:, 1] > HC[1] + 0.052) * (np.abs(P[:, 0]) > 0.03) * (P[:, 2] > HC[2] - 0.0), NAVY, on=["lock"])
    w, f = 0.105, 0.24; b.gape("gape", hull([(s * w, HY + 0.003, HZ + z) for s in (1, -1) for z in (0.005, -0.005)] + [(s * w, HY - f, HZ + z) for s in (1, -1) for z in (0.0, -f * OPEN)]), MOUTH)
    b.ahead()


def add_mouth(b, tree):
    b.add("tongue", ell(HC + (0, -0.052, -0.088), (0.034, 0.06, 0.016), rot=(41, 0, 0), sub=3), TONGUE, "head", fuse=False, surface="skin")
    low = lambda y: HZ - (HY - y) * OPEN; high = lambda y: HZ
    nk.teeth(b, tree, "low", low, (-24, 24), (0, HC[1] - 0.04), 1, lambda a: (0.021, 0.0075), inset=0.005); nk.teeth(b, tree, "high", high, (-24, 24), (0, HC[1] - 0.06), -1, lambda a: (0.026, 0.0085), inset=0.004)
    for s in (1, -1):
        p, n = nk.hit(tree, HC + (0.012 * s, -0.5, 0.006), (0, 1, 0)); b.add(f"nostril{s}", ell(p, (0.005, 0.004, 0.004), sub=2), INK, "head", fuse=False)


# the collar's right half as the picture has it, from the neck's foot round to over the nape: its tongues, and the paler fire in it
FAN = [(268, 214), (338, 189), (313, 184), (387, 160), (334, 160), (398, 122), (352, 130), (388, 108), (338, 124), (360, 91), (318, 112), (338, 90), (301, 113), (313, 69), (288, 106), (275, 76), (262, 102), (256, 112), (242, 60), (232, 100), (228, 130), (240, 180)]
MID = [(266, 206), (322, 178), (300, 174), (346, 156), (312, 154), (356, 128), (320, 136), (340, 116), (312, 126), (324, 104), (298, 124), (302, 98), (284, 118), (274, 100), (262, 118), (250, 100), (240, 120), (240, 176)]
CORE = [(262, 196), (300, 176), (284, 168), (316, 154), (292, 150), (314, 132), (290, 138), (290, 118), (274, 134), (262, 120), (250, 136), (244, 172)]


def add_collar(b):
    q = 0.00212
    for i, (y, lean, s_, big) in enumerate(((0.012, 0.18, 0.012, 1.0), (0.045, 0.85, 0.045, 0.8))):
        for s in (1, -1):
            x = np.array([s * math.cos(lean), math.sin(lean), 0]); n = np.array([math.sin(lean) * s, -math.cos(lean), 0]); o = np.array([s_ * s, y, 0.585])
            at = lambda u, v, l, x=x, n=n, o=o, big=big: o + np.outer((np.ravel(u) - 236) * q * big, x) - np.outer((np.ravel(v) - 200) * q * big, (0, 0.12, 1.0)) + np.outer(np.broadcast_to(l, np.shape(u)).ravel(), n)
            (V, F), C = nk.fr.cushion(at, FAN, FLAME, fields=[(MID, FLAMEMID), (CORE, FLAMECORE)], thick=0.014, edge=0.0, round_=14.0, step=6.0); b.add(f"fan{i}{s}", outward((V, F)), None, "flame", tint=C, fuse=False, glow=(0.45, 0.14, 0.03), surface="skin")


def add_tail(b):
    for i, (d, L, r) in enumerate((((0.95, 0.3, 0.02), 0.27, 0.05), ((0.9, 0.42, -0.24), 0.23, 0.045), ((0.8, 0.6, -0.3), 0.18, 0.042), ((0.7, 0.68, 0.25), 0.17, 0.045))):
        o, d = np.array([0.09, 0.15, 0.17]), unit(*d); b.add(f"tuft{i}", blade([o - d * 0.03, o + d * L * 0.45, o + d * L], [r, r * 0.75, 0.002], (0, 0, 1), 0.6), NAVY, "tail")


EYE = [(-1.0, -0.5), (-0.5, 0.05), (0.2, 0.36), (1.0, 0.62), (0.92, -0.05), (0.5, -0.62), (-0.1, -0.86), (-0.65, -0.84)]


def typhlosion(src, out):
    k = Kit(src, coat="fur"); b = Volcano(k); add_body(b); add_head(b); add_tail(b); add_collar(b)
    b.paint(lambda P: 0.5 * smoothstep(0.2, 0.02, P[:, 2]), CREAMDK); b.paint(lambda P: 0.55 * np.exp(-(P[:, 0] / 0.11) ** 2 - ((P[:, 2] - 0.3) / 0.16) ** 2) * (P[:, 1] < 0), CREAMLT, on=["bell"])
    b.paint(mantle, NAVY, on=["bell"]); b.paint(lambda P: 0.45 * mantle(P) * smoothstep(0.3, 0.6, P[:, 2]), NAVYLT, on=["bell"])
    b.again(); add_mouth(b, nk.head_tree(b)); b.ahead(); b.form(voxel=0.0085, smooth=4, band=0.006, wband=0.04)
    b.again(); b.eyes(HC + (0.062, -0.058, 0.02), unit(0.85, -0.6, 0.2), (0.0275, 0.0185), EYE, nk.fierce("#C9242C", r=(0.36, 0.62), at=(-0.2, -0.12), core=0.45), CREAM, cut=(0.1, 0.45), shut=1.0, lw=0.24, rimwide=1.17)
    k.export(out)


if __name__ == "__main__":
    typhlosion(*args())
