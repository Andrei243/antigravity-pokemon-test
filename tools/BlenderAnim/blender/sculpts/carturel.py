# Carturel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py), grown from
# Filuta's script (filuta.py, imported: its paper, its border's colours, its writing's ink):
#   blender --background --factory-startup --python sculpts/carturel.py -- <the export's Carturel.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10225-Carturel.jpg) and brief (CP-dex-4b-towns-more.md,
# "225. Carturel: a tale book"), Psychic/Ghost: an old leather-bound book of folk tales hovering open, its spine upright
# behind, its two covers spread forward like wings in a V. The covers are worn dark brown leather with gold corner
# fittings and a gold frame tooled round each; inside each a thick block of yellowed pages, their top leaf painted as
# Filuta is (the red rule, the green vine and its flowers, lines of brown writing) with a tale's little picture on it,
# and loose leaves fanning up out of the block like feathers. In the dark gutter between the pages two pale glowing
# eyes, pale brows over them. A long maroon bookmark ribbon edged in gold rises out of the gutter's top, runs over and
# down behind the spine and trails away as a tail, ending in a frayed pale tassel.
# Dropped: the purple wisps round it (a drawn effect). The picture shows the book turned, one cover from outside and
# the pages of the other: built square to the front as a mirror pair (the clips flap both covers alike), so the front
# camera sees the pages, the gutter and the eyes and the back camera the covers' leather, the spine and the ribbon.
# The ribbon trails toward +X behind (the picture's to the viewer's left) so the front camera sees its end.
# Picture ratios: a cover's width / its height 0.67 (built 0.56: the V foreshortens it); the open book's span / its
# height 1.2 (1.15); the eyes / the gutter's width 0.6 (0.6).
#
# Skeleton: root, body (0, 0, 0.602), wings (+-0.06, 0.04, 0.602), tail (0, 0.08, 0.342). The spine, the gutter and the
# ribbon down to the tail's joint on body, each cover with its pages and leaves on its wing, the trailing ribbon and
# the tassel on tail. It hovers: lowest 0.1.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, slab, srgb, inside, unit, eye_look, outward, args, sibling

fl = sibling("filuta")

# --- colours: Filuta's paper and border, the binding's own -------------------------------------------------------------
PAPER, PAPER_DK, AGED = fl.PAPER, fl.PAPER_DK, fl.AGED
RULE, VINE, FLOWER_RED, FLOWER_PURPLE, WRITING = fl.RULE, fl.VINE, fl.FLOWER_RED, fl.FLOWER_PURPLE, fl.WRITING
LEATHER, LEATHER_DK, LEATHER_LT = "#4E3424", "#36241A", "#6A4A32"
GUTTER = "#22160F"
GOLD = "#C8A04E"
RIBBON, RIBBON_DK = "#8A2A3E", "#6A1E2E"
TASSEL = "#D2C6D2"
GLOW, GLOW_RIM, GLOW_CORE = "#BDEDE6", "#5FA8A2", "#F6FFFC"
PIC = ("#8C8C9A", "#B0784E", "#5A7A9A")

# --- the frame --------------------------------------------------------------------------------------------------------
ZC = 0.56                      # the book's middle height
HALF_H = 0.3                   # half the covers' height
COVER_W = 0.33                 # a cover's width from the hinge
OPEN = math.radians(55)        # each cover's turn from straight ahead
HINGE = (0.09, 0.07)         # the hinge's x and y on +X
D = np.array([math.sin(OPEN), -math.cos(OPEN), 0.0])       # along the +X cover, out from the hinge
NIN = np.array([-math.cos(OPEN), -math.sin(OPEN), 0.0])     # the +X cover's inner side, toward the opening
Z = np.array([0, 0, 1.0])


def side_frame(s):
    """The hinge, the direction along the cover and the inner normal for a side (s = 1 on +X)."""
    q = np.array([s, 1, 1.0])
    return np.array([HINGE[0] * s, HINGE[1], ZC]), D * q, NIN * q


def cover(k, s, side):
    h, d, n = side_frame(s)
    bone = f"wing{side}"
    w, hh, th = COVER_W, HALF_H, 0.03
    outline = [(0.0, -hh), (w - 0.02, -hh), (w, -hh + 0.02), (w, hh - 0.02), (w - 0.02, hh), (0.0, hh)]
    k.add(f"cover{side}", slab(outline, h - n * th * 0.5, d, Z, th), LEATHER, bone, fuse=False, surface="leather")
    out = h - n * (th + 0.0015)
    # the gold frame tooled round the cover's outside and the corner fittings
    for a0, a1, b0, b1 in ((0.03, w - 0.03, hh - 0.045, hh - 0.032), (0.03, w - 0.03, -hh + 0.032, -hh + 0.045),
                           (w - 0.045, w - 0.032, -hh + 0.045, hh - 0.045), (0.03, 0.043, -hh + 0.045, hh - 0.045)):
        k.add(f"frame{side}{a0}{b0}", slab([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], out, d, Z, 0.006), GOLD, bone,
              fuse=False, surface="metal")
    for b in (hh, -hh):
        sg = 1 if b > 0 else -1
        tri_ = [(w + 0.004, b + 0.004 * sg), (w - 0.075, b + 0.004 * sg), (w + 0.004, b - 0.075 * sg)]
        k.add(f"corner{side}{sg}", slab(tri_, h - n * th * 0.5, d, Z, th + 0.012), GOLD, bone, fuse=False, surface="metal")


def pages(k, s, side):
    """The block of pages on the cover's inner side, its top leaf fused (for its painted border and picture), and two
    loose leaves fanning up from it."""
    h, d, n = side_frame(s)
    bone = f"wing{side}"
    blk = 0.04
    k.add(f"block{side}", slab([(0.01, -HALF_H + 0.018), (COVER_W - 0.012, -HALF_H + 0.018),
                                (COVER_W - 0.012, HALF_H - 0.018), (0.01, HALF_H - 0.018)],
                               h + n * blk * 0.5, d, Z, blk), PAPER_DK, bone, fuse=False, surface="cloth")
    # the top leaf, a little proud of the block, its outer top corner curled up off it
    base = h + n * (blk + 0.024)
    def at(u, v):
        a = 0.012 + (COVER_W - 0.028) * u
        b = (-HALF_H + 0.02) + (2 * HALF_H - 0.04) * v
        lift = 0.06 * np.clip((u - 0.6) / 0.4, 0, 1) ** 2 * np.clip((v - 0.55) / 0.45, 0, 1) ** 2
        return (base[None, None] + d[None, None] * a[..., None] + Z[None, None] * b[..., None]
                + n[None, None] * lift[..., None])
    k.add(f"leaf{side}", sheet(at, 36, 60, 0.018), PAPER, bone, surface="cloth")
    # loose leaves fanned out of the block between it and the top leaf: only their edges show, past the cover's top
    # and its outer edge, stepped like a fan
    for j, (reach, up, col) in enumerate(((0.012, 0.022, PAPER), (0.024, 0.042, PAPER_DK), (0.036, 0.03, PAPER))):
        o = h + n * (blk + 0.003 + 0.004 * j)
        outline = [(0.03, -HALF_H + 0.04), (COVER_W - 0.02 + reach * 0.6, -HALF_H + 0.03 + 0.02 * j),
                   (COVER_W + reach, 0.0), (COVER_W - 0.02 + reach, HALF_H - 0.02 + up),
                   (COVER_W * 0.55, HALF_H + up), (0.03, HALF_H - 0.03 + up * 0.5)]
        k.add(f"flutter{j}{side}", slab(outline, o, d, Z, 0.008), col, bone, fuse=False, surface="cloth")


def leaf_local(P):
    """A point's place on its side's top leaf: along the cover, up, and out from the leaf's face."""
    Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0])
    h, d, n = side_frame(1)
    R = Q - h
    return R @ d, R[:, 2], R @ n


def paint_leaves(k):
    """Filuta's border round each top leaf, lines of writing, and a tale's little picture in the middle."""
    hh = HALF_H - 0.02
    a0, a1 = 0.012, COVER_W - 0.016
    def edge(P):
        a, b, m = leaf_local(P)
        return np.minimum(np.minimum(a - a0, a1 - a), hh - np.abs(b - 0.0)), m
    def on_face(m):
        return inside(0.065 - m, 0.004)
    k.paint(lambda P: (lambda e, m: inside(e - 0.01, 0.006) * 0.8)(*edge(P)), AGED, on=["leaf"])
    k.paint(lambda P: (lambda e, m: inside(np.abs(e - 0.02) - 0.0032, 0.0016) * on_face(m))(*edge(P)), RULE, on=["leaf"])
    def vine(P):
        e, m = edge(P)
        a, b, _ = leaf_local(P)
        along = a + b
        return inside(np.abs(e - 0.033 - 0.003 * np.sin(along * 2 * math.pi / 0.05)) - 0.0028, 0.0014) * on_face(m)
    k.paint(vine, VINE, on=["leaf"])
    for ci, col in enumerate((FLOWER_RED, FLOWER_PURPLE)):
        def fl_mask(P, ci=ci):
            e, m = edge(P)
            a, b, _ = leaf_local(P)
            along = (np.where(np.abs(e - (a - a0)) < 1e-6, b, a) + 1) / 0.07
            n_ = np.floor(along)
            pick = (n_.astype(int) % 2) == ci
            return inside(np.hypot((along - n_ - 0.5) * 0.07, e - 0.033) - 0.008, 0.002) * pick * on_face(m)
        k.paint(fl_mask, col, on=["leaf"])
    # writing above and below the picture
    def writing(P):
        a, b, m = leaf_local(P)
        out = np.zeros(len(P))
        for i, bl in enumerate((0.2, 0.165, -0.16, -0.195, -0.23)):
            word = np.sin(a * 60 + i * 1.7) + 0.35 * np.sin(a * 27 + i) > -0.5
            out = np.maximum(out, inside(np.abs(b - bl) - 0.0028, 0.0014) * word * inside(np.abs(a - 0.16) - 0.09, 0.004))
        return out * on_face(m)
    k.paint(writing, WRITING, on=["leaf"])
    # the picture: a rider's grey horse and a brown lion under a blue sky, as blots of colour
    def blot(c, r):
        return lambda P: (lambda a, b, m: inside(np.hypot((a - c[0]) / r[0], (b - c[1]) / r[1]) - 1, 0.05) * on_face(m))(
            *leaf_local(P))
    k.paint(blot((0.165, 0.06), (0.075, 0.05)), PIC[2], on=["leaf"])
    k.paint(blot((0.14, 0.0), (0.045, 0.04)), PIC[0], on=["leaf"])
    k.paint(blot((0.205, -0.03), (0.04, 0.04)), PIC[1], on=["leaf"])


def ribbon(pts, width, thick, across):
    """A flat ribbon down a path of points, its face across 'across'."""
    pts = np.array(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    sp = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    acr = np.array(across, float)
    def at(u, v):
        P = np.stack([np.interp(u, sp, pts[:, i]) for i in range(3)], -1)
        T = np.stack([np.interp(np.clip(u + 0.02, 0, 1), sp, pts[:, i]) - np.interp(np.clip(u - 0.02, 0, 1), sp, pts[:, i])
                      for i in range(3)], -1)
        T /= np.linalg.norm(T, axis=-1, keepdims=True)
        A = acr - T * (T @ acr)[..., None]
        A /= np.linalg.norm(A, axis=-1, keepdims=True)
        return P + A * ((v - 0.5) * width)[..., None]
    return outward(sheet(at, 40, 3, thick))


def bookmark(k):
    """The ribbon: out of the gutter's top, over and down behind the spine (body), then trailing away (tail)."""
    up = [(0.0, 0.01, 0.82), (0.0, 0.025, 0.875), (0.02, 0.1, 0.885), (0.03, 0.17, 0.82), (0.02, 0.17, 0.62),
          (0.0, 0.14, 0.42), (0.0, 0.12, 0.33)]
    trail = [(0.0, 0.12, 0.35), (0.04, 0.17, 0.27), (0.12, 0.24, 0.2), (0.2, 0.3, 0.17), (0.27, 0.33, 0.12)]
    for name, pts, bone, acr in (("ribbonup", up, "body", (1, 0, 0)), ("ribbontail", trail, "tail", (0.3, -0.3, 0.9))):
        k.add(name, ribbon(pts, 0.05, 0.016, acr), RIBBON, bone, fuse=False, surface="cloth")
        k.add(name + "gold", ribbon(pts, 0.062, 0.007, acr), GOLD, bone, fuse=False, surface="cloth")
    end = np.array(trail[-1])
    for i, off in enumerate(((0.06, 0.02, -0.02), (0.065, 0.03, 0.005), (0.055, 0.0, -0.035), (0.05, 0.04, -0.03),
                             (0.07, 0.015, -0.005))):
        k.add(f"tassel{i}", outward(tube([end - (0.01, 0.0, 0.0), end + np.array(off) * 0.5, end + off],
                                         [0.011, 0.009, 0.006])), TASSEL, "tail", fuse=False, surface="cloth")


def binding(k):
    """The spine behind and the dark gutter in front of it, where the eyes are (fused, for their patches)."""
    k.add("spine", ell((0, 0.08, ZC), (0.115, 0.05, HALF_H + 0.008)), LEATHER, "body", surface="leather")
    k.add("gutter", ell((0, 0.04, ZC + 0.01), (0.088, 0.045, HALF_H - 0.03)), GUTTER, "body", surface="leather")
    # the spine's gold bands, behind
    for z in (ZC + 0.24, ZC + 0.1, ZC - 0.1, ZC - 0.24):
        k.paint(lambda P, z=z: inside(np.abs(P[:, 2] - z) - 0.009, 0.002) * inside(0.07 - P[:, 1], 0.004), GOLD,
                on=["spine"])


def glow_eye():
    cg, cr, cc = srgb(GLOW), srgb(GLOW_RIM), srgb(GLOW_CORE)
    def look(u, v):
        c = np.tile(cg, (len(u), 1))
        c[(u * u + v * v) > 0.7] = cr
        c[((u + 0.05) / 0.42) ** 2 + ((v + 0.02) / 0.48) ** 2 < 1] = cc
        return c
    return look


# an almond: the inner corner low, the outer lifted, its top a gentle line
ALMOND = [(math.cos(t), 0.75 * math.sin(t) * (1 + 0.25 * math.cos(t)) + 0.1 * math.cos(t))
          for t in np.linspace(0, 2 * math.pi, 41)[:-1]]


def brows(k):
    for s in (1, -1):
        pts = [(-1, -0.4), (0.0, 0.3), (1, 0.6), (1, 0.05), (0.0, -0.25), (-1, -0.9)]
        if s < 0:
            pts = [(-x, y) for x, y in pts][::-1]
        from sculptkit import polygon
        k.decal((0.036 * s, -0.004, ZC + 0.072), unit(0.2 * s, -1, 0.15), (0.028, 0.01), GLOW_RIM, eps=0.0025,
                outline=polygon(pts), rings=8, segs=40)


def lay_eyes(k, state):
    from sculptkit import polygon
    look = eye_look(state, glow_eye(), srgb(GUTTER), srgb(GLOW), line=0.2)
    for s in (1, -1):
        f = look if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(look)
        pts = ALMOND if s > 0 else [(-x, y) for x, y in ALMOND][::-1]
        k.decal((0.036 * s, -0.004, ZC + 0.033), unit(0.2 * s, -1, 0.05), (0.028, 0.025), f, eps=0.0025,
                outline=polygon(pts), rings=20, segs=56)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f (%.2f, %.2f)"
          % (0.853 * w + 0.522 * l, np.ptp(proj), sq, (0.853 * w + 0.522 * l) / sq, np.ptp(proj) / sq))


def carturel(src, dest):
    k = Kit(src, coat="leather")
    binding(k)
    for s, side in ((1, "R"), (-1, "L")):
        cover(k, s, side)
        pages(k, s, side)
    paint_leaves(k)
    bookmark(k)
    brows(k)
    k.build(voxel=0.0048, smooth=3, band=0.004, wband=0.03)
    board(k.ob)
    k.eye_states(lambda s: lay_eyes(k, s))
    k.export(dest)


if __name__ == "__main__":
    carturel(*args())
