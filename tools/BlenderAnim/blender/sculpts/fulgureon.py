# Fulgureon (No. 2135 of our own, grown from Jolteon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fulgureon.py -- <the export's Fulgureon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2135-Fulgureon.jpg): Jolteon grown into the storm itself: its coat a
# heavier gold, slate grey where the legs and belly show through it; its white collar turned to the navy of a storm front,
# running to a point on the breast with bolts across it; a thunderhead piled up from the brow over the nape; two bolts
# standing at the brow; and from the shoulders three great bolts a side, gold at the root, yellow, white hot at the tip,
# with a bolt for a tail. The eyes are blue lightning under a heavy brow.
# One of the family of the eight: its frame, its head and its eyes' make are naiadeon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, hull, slab, srgb, inside, unit, tri, on_ell, spread, polygon, sibling, args

n8 = sibling("naiadeon")
lick = sibling("kirinine").lick

GOLD, GOLD2, SHADE = "#F0C62E", "#DDA827", "#B98A22"
GREY, GREY2, NAVY, NAVY2 = "#4A586A", "#39465A", "#2A3E59", "#1F2F47"
CLOUD = ("#7C8B9B", "#667585", "#53616F")
BOLT, HOT, CLAW, INK = "#FBE336", "#FFFDEA", "#EEF4F7", "#172030"

F = n8.Frame(leg_x=0.066, fore_y=-0.1, hind_y=0.152, back=0.435, belly=0.215, girth=0.09, head=(0, -0.2, 0.565), size=1.02, stout=1.04, snout=(1.12, 1.0, 1.0))
CAM = unit(0.52, -0.85, 0.12)


def spur(k, name, p, d, L, w, n, colour, bone, mirror=False, t=0.42, hook=0.0):
    """A point of fur stiff with charge: flat-faced, broad at its sunk root, drawn straight out to its tip. n: the way
    its broad face looks; hook: how far its tip is bent toward n, in its length."""
    p, d = np.array(p, float), unit(*d)
    n = np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
    b, m = p - d * L * 0.22, p + d * L * 0.3 + n * w * 0.1
    P = [b + s * w * 0.6, b - s * w * 0.6, b + n * w * t * 0.7, b - n * w * t, m + s * w, m - s * w * 0.9, m + n * w * t, m - n * w * t, p + d * L + n * L * hook]
    k.add(name, hull(P, merge=1), colour, bone, fuse=False, mirror=mirror)


LEFT = [(-0.5, 0.0), (-0.46, 0.3), (-0.43, 0.42), (-0.82, 0.7), (-0.31, 0.6)]
RIGHT = [(0.31, 0.6), (0.34, 0.64), (0.86, 0.36), (0.42, 0.46), (0.46, 0.3), (0.5, 0.0)]
LOW, HIGH = [(0.25, 0.4), (0.08, 0.26), (-0.12, 0.42), (-0.28, 0.27)], [(0.16, 0.74), (0.02, 0.6), (-0.14, 0.76)]


def bolt(k, name, p, d, L, w, face, bone, mirror=False, thick=0.02):
    """A bolt of lightning: gold at its root, yellow, and a tip white with its own light, a barb on each edge."""
    p, d = np.array(p, float), unit(*d)
    f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f)
    def put(pts, th):
        V, F_ = slab([(a * w, b * L) for a, b in pts], p, s, d, th)
        n = np.cross(s, d); q = V - p                                    # it thins toward its tip
        return V - np.outer((q @ n) * 0.8 * np.clip((q @ d) / L - 0.2, 0, 1), n), F_
    k.add(name + "root", put([LEFT[0], LEFT[1]] + LOW[::-1] + [RIGHT[4], RIGHT[5]], thick * 1.1), GOLD2, bone, fuse=False, mirror=mirror, surface="shell")
    k.add(name + "mid", put(LEFT[1:] + HIGH[::-1] + RIGHT[:5] + LOW, thick), BOLT, bone, fuse=False, mirror=mirror, surface="shell")
    k.add(name + "tip", put([LEFT[4], (0.0, 1.0), RIGHT[0]] + HIGH, thick * 0.9), HOT, bone, fuse=False, mirror=mirror, glow=HOT)


ZIG = [(-0.55, 0.0), (0.1, 0.42), (-0.42, 0.44), (0.62, 1.0), (0.16, 0.6), (0.66, 0.6), (0.12, 0.08)]


def flash(k, name, p, d, L, w, face, bone, mirror=False, thick=0.015):
    """A small bolt all of one yellow, zigzag, pointed at both its ends."""
    p, d = np.array(p, float), unit(*d)
    f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f)
    k.add(name, slab([(a * w, b * L) for a, b in ZIG], p, s, d, thick), BOLT, bone, fuse=False, mirror=mirror, surface="shell")


def add_coat(k):
    f = F
    jag = lambda P, w=0.05, h=0.024: h * tri((P[:, 1] + 0.55 * np.abs(P[:, 0])) / w)
    legs = ["shoulder", "leg", "thigh", "hind", "middle", "chest", "rump"]
    # the slate that shows under the gold: the belly, and each leg from the shoulder's edge to below the knee
    def slate(P):
        top = 0.298 + 0.034 * np.clip((P[:, 1] - 0.05) / 0.12, 0, 1) - 0.02 * np.clip((-0.03 - P[:, 1]) / 0.06, 0, 1)
        return inside(P[:, 2] - top - jag(P), 0.004) * inside(0.115 - P[:, 2] + jag(P, 0.046, 0.026), 0.004) * (1 - (P[:, 1] < f.fore_y - 0.03) * (P[:, 2] > 0.245))
    k.paint(slate, GREY, on=legs)
    k.paint(lambda P: slate(P) * inside(np.abs(P[:, 0]) - 0.055, 0.02) * (P[:, 2] < 0.3), GREY2, on=legs)
    k.paint(lambda P: 0.6 * inside(P[:, 2] - 0.05, 0.03), GOLD2, on=["leg", "hind", "paw", "hpaw"])
    # points of gold down over the slate, at the shoulder and the haunch
    for i, (y, z, d, L, w) in enumerate(((-0.125, 0.325, (0.12, 0.1, -1), 0.075, 0.022), (-0.085, 0.33, (0.2, 0.3, -1), 0.135, 0.03), (-0.045, 0.345, (0.25, 0.7, -0.8), 0.09, 0.024))):
        spur(k, f"shoulderpt{i}", (0.103 - 0.004 * i, y, z), d, L, w, (1, 0, 0.1), GOLD, "leg{s}", mirror=True)
    for i, (y, z, d, L, w) in enumerate(((0.1, 0.365, (0.12, 0.3, -1), 0.085, 0.024), (0.145, 0.37, (0.2, 0.5, -1), 0.105, 0.028), (0.185, 0.365, (0.25, 0.8, -0.75), 0.11, 0.028))):
        spur(k, f"haunchpt{i}", (0.1 - 0.006 * i, y, z), d, L, w, (1, 0, 0.1), GOLD if i != 1 else GOLD2, "hind{s}", mirror=True)
    # the coat over the back: rows of points, each over the next, laid toward the tail
    for r, (y, z, L) in enumerate(((0.215, 0.405, 0.115), (0.15, 0.425, 0.12), (0.085, 0.435, 0.12), (0.02, 0.44, 0.12))):
        for i, x in enumerate((-0.078, -0.03, 0.03, 0.078)):
            spur(k, f"back{r}{i}", (x, y, z - 5.5 * x * x), (x * 3.2, 1, 0.22 - 3 * abs(x)), L * (1 + 0.12 * (-1) ** (i + r)), 0.032, (x * 9, -0.1, 1), (GOLD, GOLD2)[(i + r) % 2], "body")
    for i, (d, L) in enumerate((((0.75, 1, 0.25), 0.105), ((0.8, 1, -0.25), 0.1))):
        spur(k, f"rumppt{i}", (0.07, 0.2, 0.375 - 0.035 * i), d, L, 0.028, (0.6, -0.4, 0.5), GOLD, "body", mirror=True)
    # and stiff tufts behind each foreleg and hock
    for tag, bone, y, rows in (("fore", "leg{s}", f.fore_y + 0.04, ((0.205, 0.085), (0.135, 0.095), (0.07, 0.07))), ("hock", "hind{s}", f.hind_y + 0.062, ((0.165, 0.09), (0.11, 0.095), (0.055, 0.07)))):
        for i, (z, L) in enumerate(rows):
            spur(k, f"{tag}tuft{i}", (f.leg_x + 0.012, y - 0.008 * i, z), (0.32, 0.72, 0.85 if i < 2 else 0.5), L, 0.02, (1, -0.5, 0), (GOLD, BOLT, GOLD)[i], bone, mirror=True)


def add_collar(k):
    """The storm front: navy from behind the ears to a point on the breast, the throat gold between."""
    f = F
    k.add("collar", ell((0, -0.1, 0.44), (0.108, 0.098, 0.1), rot=(-28, 0, 0)), NAVY, "body")
    def bare(P):
        return inside(np.abs(P[:, 0]) - 0.36 * (P[:, 2] - 0.375) - 0.012 * tri(P[:, 2] / 0.045), 0.004) * (P[:, 1] < -0.13)
    k.paint(bare, GOLD, on=["collar"])
    for i, (x, y, z, d, L, w) in enumerate(((0.03, -0.19, 0.4, (-0.34, -0.1, -1), 0.135, 0.032), (0.062, -0.178, 0.425, (-0.18, 0.0, -1), 0.145, 0.034), (0.09, -0.148, 0.435, (0.05, 0.12, -1), 0.135, 0.034), (0.104, -0.105, 0.45, (0.14, 0.4, -1), 0.12, 0.034))):
        spur(k, f"collarpt{i}", (x, y, z), d, L, w, (x * 9, -1 + 7 * max(x - 0.06, 0) * 2.5, 0.05), NAVY if i % 2 else NAVY2, "body", mirror=True)
    for i, (z, d, L) in enumerate(((0.53, (0.45, 1, 0.55), 0.13), (0.475, (0.5, 1, 0.2), 0.14))):
        spur(k, f"collarback{i}", (0.088, -0.055, z), d, L, 0.034, (1, -0.45, 0.3), NAVY, "body", mirror=True)
    # gold points under it on the breast
    for i, (x, d, L) in enumerate(((0.0, (0, -0.06, -1), 0.155), (0.034, (0.0, -0.08, -1), 0.095), (0.068, (0.16, 0, -1), 0.125))):
        spur(k, f"breast{i}", (x, -0.186 + 2.2 * x * x + 0.004, 0.315), d, L, 0.032, (x * 6, -1, 0), GOLD if i else GOLD2, "body", mirror=i > 0)
    flash(k, "collarbolt0", (0.05, -0.206, 0.325), (0.42, 0.12, 1), 0.185, 0.029, (0.65, -1, 0.1), "body", mirror=True)
    flash(k, "collarbolt1", (0.113, -0.115, 0.385), (0.1, 0.3, 1), 0.15, 0.024, (1, -0.45, 0.1), "body", mirror=True)


def add_bolts(k):
    for i, (p, d, L, w, face) in enumerate((((0.058, -0.01, 0.41), (0.34, 0.5, 1), 0.44, 0.053, (0.45, -1, 0.3)), ((0.08, 0.02, 0.4), (0.72, 0.85, 0.72), 0.47, 0.058, (0.4, -1, 0.5)), ((0.09, 0.045, 0.365), (0.9, 0.85, 0.06), 0.35, 0.046, (0.35, -0.7, 1)))):
        bolt(k, f"bolt{i}", p, d, L, w, face, "body", mirror=True)
    # the tail, a Z of lightning in a plane that runs back and out to its right
    ex, z, o, g = unit(0.6, 0.8, 0), np.array([0, 0, 1.0]), np.array([0.0, 0.2, 0.345]), 0.98
    put = lambda pts, th: slab([(a * g, b * g) for a, b in pts], o, ex, z, th)
    low = [(0.205, 0.16), (0.212, 0.09), (0.226, 0.118), (0.232, 0.04), (0.246, 0.065), (0.252, 0.03)]
    k.add("tailroot", put([(-0.03, 0.026), (0.084, -0.03), (0.134, -0.124), (-0.03, -0.03)], 0.028), GOLD2, "tail", fuse=False, surface="shell")
    k.add("tailmid", put([(0.084, -0.03), (0.07, 0.073)] + low + [(0.1785, -0.0735), (0.171, 0.018), (0.128, -0.014), (0.134, -0.124)], 0.025), BOLT, "tail", fuse=False, surface="shell")
    k.add("tailtip", put([(0.205, 0.16), (0.2415, 0.23), (0.23, 0.182), (0.312, 0.29), (0.2665, 0.058)] + low[:0:-1], 0.022), HOT, "tail", fuse=False, glow=HOT)


def add_face(k):
    f, s = F, F.size
    # ears: navy, long, a jagged rim of gold on their front edge
    for nm, w, L, c, dy, face in (("ear", 0.043, 0.175, NAVY, 0.0, (0.35, -1, 0.1)), ("earrim", 0.019, 0.135, GOLD, -0.012, (0.35, -1, 0.1))):
        spur(k, nm, f.at(0.066 - 0.022 * (nm == "earrim"), 0.0, 0.062) + (0, dy, 0), (0.5, 0.18, 1), L, w, face, c, "ear{s}", mirror=True, t=0.36)
    spur(k, "earin", f.at(0.074, -0.014, 0.07), (0.5, 0.18, 1), 0.105, 0.022, (0.35, -1, 0.1), NAVY2, "ear{s}", mirror=True, t=0.42)
    # the brows' bolts, and the brows themselves: a gold ridge down to the nose
    flash(k, "browbolt", f.at(0.034, -0.076, 0.066), (0.24, 0.12, 1), 0.165, 0.031, (0.3, -1, 0.1), "head", mirror=True, thick=0.017)
    B = [f.at(*p) for p in ((0.012, -0.112, 0.012), (0.04, -0.1, 0.034), (0.072, -0.072, 0.054), (0.104, -0.026, 0.074))]
    k.add("brow", lick(B, [0.006 * s, 0.0175 * s, 0.018 * s, 0.0015], (0.3, -0.5, 1), 0.62), GOLD, "head", fuse=False, mirror=True)
    for i, (z, d, L) in enumerate(((0.002, (0.62, 0.8, 0.22), 0.09), (-0.034, (0.68, 0.85, -0.12), 0.105), (-0.066, (0.55, 0.7, -0.45), 0.085))):
        spur(k, f"cheekpt{i}", f.at(0.076, -0.018, z), d, L, 0.024, (0.9, -0.6, 0.1), GOLD if i != 1 else GOLD2, "head", mirror=True)
    k.add("nose", ell(f.at(0, -0.17, -0.027), (0.02 * s, 0.0115 * s, 0.0145 * s), sub=3), "#20293A", "head", fuse=False, surface="skin")
    # the slate that runs up between the brows
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.4 * (P[:, 2] - f.H[2] - 0.022), 0.004) * (P[:, 2] > f.H[2] + 0.02) * (P[:, 1] < f.H[1] + 0.05), CLOUD[1], on=["head"])
    n8.add_mouth(k, f, INK, wide=0.04, smile=0.1)


def streak(k, state):
    """The dark that runs back from the corner of the open eye."""
    if state in ("Open", "Fierce"):
        s = F.size
        k.decal(F.at(0.094, -0.048, 0.012), unit(0.88, -0.48, 0.05), (0.03 * s, 0.0125 * s), INK, up=(-0.42, -0.42, 1), eps=0.003, rings=6, segs=36, mirror=True, mirror_outline=True,
                outline=polygon([(-1, -0.5), (0.2, 0.55), (1.0, 0.95), (0.55, 0.1), (0.95, -0.35), (0.1, -0.75)]))


def add_cloud(k):
    """The thunderhead: one heap of round puffs from the brow over the nape, paler where the light takes it."""
    c, r = np.array([0, -0.075, 0.645]), np.array([0.092, 0.115, 0.088])
    k.add("cloudheart", ell(c, r), CLOUD[1], "head", surface="skin")
    rs = np.random.RandomState(2135)
    for i, d in enumerate(spread(24, turn=0.7)):
        if d[2] < -0.75 or (d[1] < -0.55 and d[2] < 0.1):
            continue
        q = 0.045 * rs.uniform(0.85, 1.22)
        k.add(f"puff{i}", ell(c + d * r * 0.98, (q, q, q), sub=3), CLOUD[0 if d[2] > 0.45 else 1 if d[2] > -0.15 else 2], "head", surface="skin")
    for i, (x, y, z, q) in enumerate(((0.0, -0.195, 0.69, 0.033), (0.05, 0.0, 0.565, 0.046), (-0.05, 0.0, 0.565, 0.046), (0.0, 0.03, 0.56, 0.05))):
        k.add(f"low{i}", ell((x, y, z), (q, q, q), sub=3), CLOUD[0 if i == 0 else 2], "head", surface="skin")
    # what breaks out of it: a pale wisp at the top, gold at the back
    for i, (p, d, L, w, c2) in enumerate((((0.012, -0.05, 0.73), (0.18, 0.5, 1), 0.105, 0.028, "#EDF1F4"), ((-0.025, -0.02, 0.725), (-0.15, 0.7, 0.8), 0.085, 0.024, "#C9D2DA"), ((0.05, 0.03, 0.69), (0.35, 0.9, 0.62), 0.11, 0.028, BOLT), ((-0.05, 0.03, 0.69), (-0.35, 0.9, 0.62), 0.11, 0.028, BOLT))):
        spur(k, f"wisp{i}", p, d, L, w, (CAM[0], CAM[1], 0.2), c2, "head", hook=0.05)
    k.build(voxel=0.0085, smooth=3, band=0.02, wband=0.03, name="cloud")


def fulgureon(src, out):
    k = Kit(src, coat="fur")
    n8.add_trunk(k, F, GOLD)
    n8.add_paws(k, F, GOLD, CLAW)
    n8.add_head(k, F, GOLD)
    add_coat(k)
    add_collar(k)
    add_bolts(k)
    add_face(k)
    k.build(voxel=0.007, smooth=4, band=0.005, wband=0.04)
    add_cloud(k)
    n8.family_eyes(k, F, n8.iris("#4FDDF2", "#1C93B8", "#0F3F5C", "#D6FCFF", slit=0.22), GOLD, INK, half=(0.0385, 0.029), also=lambda state: streak(k, state))
    k.export(out)


if __name__ == "__main__":
    fulgureon(*args())
