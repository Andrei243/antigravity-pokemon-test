# Fulgureon (No. 2135 of our own, grown from Jolteon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fulgureon.py -- <the export's Fulgureon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2135-Fulgureon.jpg): Jolteon grown into the storm itself: its coat a
# heavier gold, slate grey where the legs and belly show through it; its white collar turned to the navy of a storm front,
# running to a point on the breast with bolts across it; a thunderhead piled up from the brow over the nape; two bolts
# standing at the brow; and from the shoulders three great spikes of lightning a side, gold at the root, yellow, white hot
# at the tip, with a sheaf of them on a dropped shaft for a tail. The eyes are blue lightning under a heavy brow.
# One of the family of the eight: its frame, its head and its eyes' make are naiadeon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, hull, slab, outward, srgb, inside, unit, tri, on_ell, spread, polygon, sibling, args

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


def spike(k, name, p, d, L, w, face, bone, mirror=False, t=0.55, cuts=(0.33, 0.6), zig=0.06):
    """A spike of lightning with a body to it: a long four-sided point, a ridge down each of its two faces, gold at its
    root, then yellow, then a tip white with its own light, each colour biting into the next in teeth. w: half its width a
    quarter of the way up; t: how deep it is against its width; cuts: where the colours change, in its length."""
    p, d = np.array(p, float), unit(*d)
    f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f)
    corner = [s * w, f * w * t, -s * w, -f * w * t]
    side = [q for a, b in zip(corner, corner[1:] + corner[:1]) for q in (a, (a + b) / 2)]                  # eight round: a corner, a facet's middle, ...
    def ring(u, z):
        U = [min(u + (z if i % 2 else -z), 0.995) for i in range(8)]
        return [p + d * L * v + q * np.interp(v, [0, 0.25, 0.6, 1], [0.62, 1, 0.68, 0.004]) for v, q in zip(U, side)]
    rings = [ring(0, 0), ring(0.25, 0), ring(cuts[0], zig), ring(cuts[1], zig), ring(0.995, 0)]
    for nm, a, b, colour, glow in (("root", 0, 2, GOLD2, None), ("mid", 2, 3, BOLT, None), ("tip", 3, 4, HOT, HOT)):
        V, F_ = [], []
        def face_(q):
            F_.append(list(range(len(V), len(V) + len(q)))); V.extend(q)
        for lo, hi in zip(rings[a:b], rings[a + 1:b + 1]):
            for i in range(8):
                face_([lo[i], lo[(i + 1) % 8], hi[(i + 1) % 8], hi[i]])
        for q, turn in ((rings[a], -1), (rings[b], 1)):
            c = np.mean(q, axis=0)
            for i in range(8):
                face_([c, q[i], q[(i + 1) % 8]][::turn])
        k.add(name + nm, outward((np.array(V), F_)), colour, bone, fuse=False, mirror=mirror, glow=glow, surface=None if glow else "shell")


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
    # the coat over the rump: a few great points laid back and out over the haunches, the back itself smooth
    for i, (x, y, z, d, L, w) in enumerate(((0.026, 0.13, 0.437, (0.16, 1, 0.02), 0.17, 0.045), (0.066, 0.15, 0.418, (0.5, 1, 0.12), 0.16, 0.045), (0.084, 0.18, 0.36, (0.78, 1, -0.22), 0.13, 0.04))):
        spur(k, f"rumppt{i}", (x, y, z), d, L, w, (0.6 * (i > 0), 0.1, 0.8), (GOLD2, GOLD, GOLD2)[i], "body", mirror=True, t=0.42)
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
    # three great spikes from each shoulder, a clear way apart as both cameras see them: one up, one aslant, a short one out
    for i, (p, d, L, w, face) in enumerate((((0.056, -0.01, 0.4), (0.28, 0.4, 1), 0.48, 0.046, (0.45, -1, 0.3)), ((0.08, 0.03, 0.39), (0.7, 0.62, 1), 0.46, 0.048, (0.4, -1, 0.5)), ((0.088, 0.06, 0.36), (0.95, 0.5, 0.26), 0.25, 0.038, (0.35, -0.7, 1)))):
        spike(k, f"bolt{i}", p, d, L, w, face, "body", mirror=True)
    # the tail: a shaft that drops back and out to its right, and from its elbow a sheaf of the same spikes: the great one
    # aslant, a lesser before it that stands straighter, one behind it, and a barb thrown out below them
    ex, z, o = unit(0.62, 0.78, 0), np.array([0, 0, 1.0]), np.array([0.0, 0.2, 0.345]); fr = np.cross(ex, z)              # fr: toward the front
    at = lambda a, b, c=0.0: o + ex * a + z * b + fr * c
    k.add("tailshaft", hull([at(a, b, c) for a, b, h, q in ((-0.06, 0.03, 0.05, 0.045), (0.1, -0.055, 0.031, 0.03), (0.185, -0.115, 0.026, 0.026)) for b, c in ((b + h, 0), (b - h, 0), (b, q), (b, -q))] + [at(0.22, -0.165)], merge=1), GOLD2, "tail", fuse=False, surface="shell")
    for i, (a, b, c, d, L, w) in enumerate(((0.165, -0.12, 0.0, (0.6, 1, 0.0), 0.5, 0.06), (0.165, -0.09, 0.02, (0.17, 1, 0.3), 0.3, 0.04), (0.18, -0.1, -0.022, (0.95, 1, -0.4), 0.33, 0.042), (0.185, -0.1, 0.012, (1.0, 0.12, 0.3), 0.21, 0.035))):
        spike(k, f"tailspike{i}", at(a, b, c), ex * d[0] + z * d[1] + fr * d[2], L, w, fr, "tail", t=0.62)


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
