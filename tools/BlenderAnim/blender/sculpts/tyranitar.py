# Tyranitar (No. 248) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tyranitar.py -- <the export's Tyranitar.glb> <out.glb>
# From its two pictures: a mountain that walks. One tall mass from the hips to the jaws, its breast thrown out and its neck as
# wide as its head; a coat of plate whose toothed hem hangs over the belly, a blue diamond of scales in its front, black
# hollows cut in breast and thigh; short arms, huge legs; a small flat-crowned head thrown back in a roar, a crest of
# blades from the nape down the back, and a tail as heavy as a leg that lies along the ground and ends in spikes.
# Built with nidoking.py's helpers.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, blade, boxy, inside, smoothstep, unit, srgb, args, sibling

nk = sibling("nidoking"); rh = nk.rh; poly_mask = nk.poly_mask
HIDE, HIDELT, HIDEDK, SEAM, BLACK = "#93B26A", "#B0CC85", "#6B8748", "#50663A", "#151813"
BLUE, BLUEDK, BLUELINE, MOUTH, TONGUE = "#5E7CC2", "#475FA0", "#34457A", "#A3262E", "#D5606A"

HC = np.array([0, -0.1, 0.795]); HY, HZ, OPEN = HC[1] + 0.012, HC[2] - 0.03, 0.72


class Tyrant(nk.Titan):
    hide = HIDE


def add_body(b):
    A = lambda n, s, bone="body", **kw: b.add(n, s, HIDE, bone, **kw)
    A("belly", ell((0, -0.03, 0.31), (0.182, 0.17, 0.2))); A("hips", ell((0, 0.03, 0.225), (0.18, 0.16, 0.14))); A("chest", ell((0, -0.035, 0.5), (0.17, 0.155, 0.155), rot=(-8, 0, 0))); A("back", ell((0, 0.055, 0.46), (0.155, 0.13, 0.2), rot=(8, 0, 0)))
    A("neck", tube([(0, 0.0, 0.56), (0, -0.015, 0.66), (0, -0.045, 0.75)], [0.15, 0.122, 0.1], seg=26))
    A("thigh", ell((0.165, -0.005, 0.225), (0.108, 0.145, 0.15), rot=(6, 0, -12)), bone="leg{s}", mirror=True); A("shin", tube([(0.185, -0.02, 0.16), (0.195, -0.035, 0.11), (0.198, -0.04, 0.095)], [0.098, 0.09, 0.088]), bone="leg{s}", mirror=True)
    A("foot", ell((0.205, -0.095, 0.045), (0.086, 0.115, 0.047), rot=(0, 0, 10), deform=boxy(2.4)), bone="leg{s}", mirror=True); A("shoulder", ell((0.165, -0.015, 0.535), (0.072, 0.074, 0.08)), bone="arm{s}", mirror=True)
    b.each("arm", lambda s: tube([(0.19, -0.03, 0.53), (0.25, -0.05, 0.5), (0.278, -0.1, 0.475), (0.272, -0.165, 0.475)] if s == "R" else [(0.19, -0.035, 0.53), (0.255, -0.075, 0.51), (0.3, -0.13, 0.49), (0.325, -0.195, 0.49)], [0.062, 0.058, 0.06, 0.047], seg=22), HIDE, "arm{s}")


def add_claws(b):
    for s, t in ((1, "R"), (-1, "L")):
        for i, q in enumerate((-0.05, 0.004, 0.056)):
            nk.talon(b, f"toe{t}{i}", "leg" + t, ((0.222 + q) * s, -0.196 + 0.5 * abs(q - 0.004), 0.034), ((0.2 + q * 6) * s, -1, -0.08), 0.06, 0.0235)
        e, f = (np.array([0.271, -0.198, 0.475]), unit(-0.1, -1, -0.05)) if s > 0 else (np.array([-0.332, -0.226, 0.49]), unit(-0.25, -1, 0.0))
        up = unit(*(np.array([0, 0, 1.0]) - f * f[2])); side = np.cross(f, up)
        for i, (u, v) in enumerate(((0.028, 0.014), (-0.028, 0.014), (0.0, -0.026))):
            nk.talon(b, f"claw{t}{i}", "arm" + t, e + up * v + side * u, f + (up * v + side * u) * 8, 0.052, 0.0175, droop=(0, 0, -1) if v > 0 else (0, 0, 1))


def thorn(b, name, o, d, L, r, bone, flat=0.52, axis=(1, 0, 0), bend=(0, 0, 0)):
    """A flat stone blade standing out of the hide."""
    o, d, w = np.array(o, float), unit(*d), np.array(bend, float); b.add(name, blade([o - d * r * 0.6, o + d * L * 0.4 + w * L * 0.05, o + d * L + w * L * 0.2], [r, r * 0.68, 0.003], axis, flat), HIDE, bone)


def add_crest(b):
    for i, (y, z, d, L, r) in enumerate(((0.075, 0.73, (0, 0.8, 0.5), 0.19, 0.06), (0.115, 0.645, (0, 0.95, 0.4), 0.235, 0.072), (0.15, 0.54, (0, 1, 0.2), 0.22, 0.072), (0.16, 0.435, (0, 1, 0.05), 0.17, 0.062), (0.15, 0.345, (0, 1, 0.1), 0.11, 0.05))):
        thorn(b, f"back{i}", (0, y, z), d, L, r, "body")
    for i, (x, y, z, d, L, r) in enumerate(((0.075, 0.075, 0.685, (0.5, 0.85, 0.35), 0.17, 0.05), (0.105, 0.085, 0.6, (0.72, 0.75, 0.3), 0.21, 0.058), (0.11, 0.115, 0.49, (0.65, 0.8, 0.05), 0.17, 0.052))):
        b.add(f"side{i}", blade([np.array([x, y, z]) - unit(*d) * r * 0.6, np.array([x, y, z]) + unit(*d) * L * 0.4, np.array([x, y, z]) + unit(*d) * L], [r, r * 0.66, 0.003], (0, 0, 1), 0.6), HIDE, "body", mirror=True)


def add_head(b):
    A = lambda n, s, c=HIDE, **kw: b.add(n, s, c, "head", **kw)
    b.look((0, -0.05, 0.73), yaw=-9, pitch=-17, size=1.1)
    A("skull", ell(HC, (0.094, 0.105, 0.078), deform=boxy(2.3))); A("snout", tube([HC + (0, -0.04, 0.0), HC + (0, -0.11, -0.004), HC + (0, -0.172, -0.014)], [0.08, 0.066, 0.04], seg=22))
    A("jaw", tube([HC + (0, 0.02, -0.085), HC + (0, -0.055, -0.122), HC + (0, -0.118, -0.162)], [0.09, 0.07, 0.045], seg=22)); A("cheek", ell(HC + (0.066, 0.02, -0.045), (0.042, 0.075, 0.066)), mirror=True)
    # the flat crown runs back into a blade, and a ridge over each eye does the same
    A("crown", blade([HC + (0, -0.12, 0.034), HC + (0, -0.02, 0.066), HC + (0, 0.09, 0.09), HC + (0, 0.21, 0.108)], [0.04, 0.07, 0.05, 0.003], (0, -0.25, 1), 0.42))
    A("ridge", blade([HC + (0.034, -0.13, 0.03), HC + (0.076, -0.07, 0.052), HC + (0.108, 0.03, 0.07), HC + (0.135, 0.13, 0.092)], [0.014, 0.024, 0.026, 0.003], (0.2, -0.25, 1), 0.7), mirror=True)
    A("barb", blade([HC + (0.075, 0.03, -0.04), HC + (0.11, 0.08, -0.035), HC + (0.142, 0.14, -0.022)], [0.036, 0.024, 0.003], (0.8, -0.6, 0), 0.55), mirror=True)
    w, f = 0.124, 0.27; W = [(s * w, HY + 0.004, HZ + z) for s in (1, -1) for z in (0.006, -0.006)] + [(s * w, HY - f, HZ + z) for s in (1, -1) for z in (0.0, -f * OPEN)]
    b.gape("gape", hull(W), MOUTH); b.ahead()


def add_mouth(b, tree):
    b.add("tongue", ell(HC + (0, -0.06, -0.1), (0.044, 0.075, 0.018), rot=(37, 0, 0), sub=3), TONGUE, "head", fuse=False, surface="skin")
    low = lambda y: HZ - (HY - y) * OPEN; high = lambda y: HZ
    nk.teeth(b, tree, "low", low, (-42, -16, 16, 42), (0, HC[1] - 0.05), 1, lambda a: (0.027, 0.0095)); nk.teeth(b, tree, "high", high, (-58, -20, 20, 58), (0, HC[1] - 0.05), -1, lambda a: (0.03, 0.0105))
    for s in (1, -1):
        p, n = nk.hit(tree, HC + (0.016 * s, -0.5, 0.004), (0, 1, 0)); b.add(f"nostril{s}", ell(p, (0.0065, 0.005, 0.0045), sub=2), nk.INK, "head", fuse=False)


EYE = [(-1.0, -0.62), (-0.5, -0.1), (0.2, 0.36), (1.0, 0.86), (0.95, 0.0), (0.55, -0.66), (-0.1, -0.88), (-0.65, -0.86)]
DIAMOND = [(0, 0.565), (0.075, 0.5), (0.106, 0.42), (0.098, 0.33), (0.055, 0.235), (0, 0.165)]
HOLES = [[(-0.155, 0.625), (-0.055, 0.7), (-0.03, 0.655)], [(-0.142, 0.605), (-0.03, 0.638), (-0.032, 0.6)]]                    # y, z on the breast's side
THIGH = [[(-0.11, 0.245), (-0.075, 0.285), (0.0, 0.288), (0.025, 0.252)], [(-0.1, 0.2), (0.035, 0.222), (0.03, 0.135)]]


def tyranitar(src, out):
    k = Kit(src, coat="skin"); b = Tyrant(k); add_body(b); add_claws(b); add_crest(b); add_head(b)
    b.paint(lambda P: 0.5 * smoothstep(0.22, 0.02, P[:, 2]), HIDEDK); b.paint(lambda P: 0.55 * smoothstep(0.45, 0.85, P[:, 2]), HIDELT)
    trunk = ["belly", "hips", "chest", "back", "neck"]; full = [(-x, z) for x, z in DIAMOND[1:-1]][::-1]; full = DIAMOND + full
    gem = lambda P: poly_mask(P[:, 0], P[:, 2], full, 0.0055) * (P[:, 1] < 0); b.paint(gem, BLUE, on=trunk); b.paint(lambda P: 0.6 * gem(P) * smoothstep(0.4, 0.18, P[:, 2]), BLUEDK, on=trunk)
    for H in HOLES:
        b.paint(lambda P, H=H: poly_mask(P[:, 1], P[:, 2], H, 0.0055) * (np.abs(P[:, 0]) > 0.03), BLACK, on=["chest", "neck", "back"])
    for H in THIGH:
        b.paint(lambda P, H=H: poly_mask(P[:, 1], P[:, 2], H, 0.0045) * (np.abs(P[:, 0]) > 0.17), BLACK, on=["thigh", "shin"])
    tree = rh.only(b, ("belly", "hips", "chest", "back"))
    for i, z in enumerate((0.47, 0.4, 0.33, 0.265)):
        w = float(np.interp(z, [q[1] for q in DIAMOND[::-1]], [q[0] for q in DIAMOND[::-1]])) * 0.97; nk.seam(b, tree, f"scale{i}", [(x * w, 0, z - 0.012 * (1 - x * x)) for x in (-1, -0.5, 0, 0.5, 1)], "body", r=0.0036, colour=BLUELINE)
    # the hem of the plate coat: from the diamond's side down and up in three teeth to the flank
    for s, t in ((1, "R"), (-1, "L")):
        H = [(0.104, 0.42), (0.128, 0.345), (0.147, 0.415), (0.165, 0.355)]
        for i, (p, q) in enumerate(zip(H, H[1:])):
            nk.seam(b, tree, f"hem{t}{i}", [(s * (p[0] + (q[0] - p[0]) * w), 0, p[1] + (q[1] - p[1]) * w) for w in (0, 0.5, 1)], "body", r=0.0036, colour=SEAM)
    L = [(0, 0.05, 0.225), (0.045, 0.2, 0.175), (0.13, 0.31, 0.13), (0.225, 0.375, 0.125), (0.29, 0.4, 0.17)]
    b.add("tail", tube(L, [0.15, 0.135, 0.105, 0.072, 0.045], seg=24), HIDE, "tail")
    for i, (o, d, L_, r) in enumerate((((0.3, 0.4, 0.175), (0.75, 0.1, 0.65), 0.12, 0.044), ((0.27, 0.395, 0.18), (-0.1, 0.15, 1), 0.12, 0.04), ((0.29, 0.385, 0.14), (0.85, -0.3, -0.3), 0.085, 0.034), ((0.28, 0.42, 0.155), (0.35, 0.9, 0.2), 0.09, 0.036), ((0.19, 0.345, 0.2), (-0.1, 0.35, 1), 0.075, 0.036), ((0.095, 0.27, 0.25), (-0.1, 0.45, 1), 0.075, 0.04))):
        o, d = np.array(o), unit(*d); b.add(f"spike{i}", tube([o - d * 0.02, o + d * L_ * 0.45, o + d * L_], [r, r * 0.6, 0.003]), HIDE, "tail")
    b.again(); add_mouth(b, nk.head_tree(b)); b.ahead()
    b.form(voxel=0.0085, smooth=4, band=0.006, wband=0.035)
    b.again(); b.eyes(HC + (0.068, -0.092, 0.018), unit(0.8, -0.8, 0.05), (0.027, 0.0165), EYE, nk.fierce("#C3242C", r=(0.34, 0.6), at=(-0.12, -0.15)), "#A2C078", cut=(0.1, 0.5), shut=1.0, lw=0.24, rimwide=1.2)
    k.export(out)


if __name__ == "__main__":
    tyranitar(*args())
