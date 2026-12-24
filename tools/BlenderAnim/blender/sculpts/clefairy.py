# Clefairy (No. 35) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/clefairy.py -- <the export's Clefairy.glb> <out.glb>
# From its two pictures: one soft pink egg, as wide as two thirds of its height, with everything small on it but its joy: a
# great curl of hair rolled over the brow, two broad ears that stand out sideways with brown tips and black backs, eyes that
# are two small upright ovals with a bracket beside each, rosy cheeks, an open laugh with one tooth; one arm thrown up and
# one held out, two white claws a hand; stub feet, a rolled tail beside it and two little wings. Nothing of it is cross.
# Places are read off the 3D picture: Pic(X0, ground, q) turns its pixels into the model. Clefable (clefable.py) grows from it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, polygon, eye_look, inside, smoothstep, unit, spline, outward, srgb, args, sibling

G = sibling("gabite")
g, ramp, claw, share, over = G.g, G.ramp, G.claw, G.share, G.over
cutout = sibling("totemsight").cutout
clip = sibling("pharaurum").clip

PINK, PINKLT, PINKDK = "#F1B7C1", "#FAD1D8", "#D8909F"
BROWN, BLACK, INK = "#6A4A2A", "#1C1716", "#17120F"
ROSY, TONGUE, MAW = "#F08CB0", "#F08278", "#8C2A32"
WHITE = [(0, "#CFCED4"), (0.3, "#ECECEF"), (1, "#F4F4F5")]


def pic(X0, ground, q):
    return lambda X, Y, y=0.0: np.array([(X - X0) * q, y, (ground - Y) * q])


def pear(rows, deep=0.82, tip=0.0):
    """The body: one turned shape from its profile, rows of (height, half width) from the bottom to the top, both ends at nought;
    a little shallower than it is wide, its top set back by tip."""
    S = np.array(spline([(z, 0.0, r) for z, r in rows], per=16)); Z, R = S[:, 0], np.maximum(S[:, 2], 0); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Z), np.diff(R)))]); L /= L[-1]
    def f(V):
        a = np.arccos(np.clip(-V[:, 2], -1, 1)) / math.pi; z, r = np.interp(a, L, Z), np.interp(a, L, R); h = np.maximum(np.hypot(V[:, 0], V[:, 1]), 1e-9)
        return np.stack([V[:, 0] / h * r, V[:, 1] / h * r * deep + tip * smoothstep(0.3, 0.55, z), z], 1)
    return ell((0, 0, 0), (1, 1, 1), deform=f, sub=5)


def curl(b, c, r, at=(0.0, 0.0), turns=1.35, bone="body", colours=None, tilt=0.0, hand=1):
    """The roll of hair: a ball with a groove wound over its face, deepest where the roll begins. at: the spiral's middle."""
    c = np.array(c, float); th = np.linspace(0.6, 2 * math.pi * turns, 160); rad = 0.86 * (th / th[-1]) ** 0.92 + 0.02; S = np.stack([at[0] + hand * rad * np.cos(th + 2.3), at[1] - rad * np.sin(th + 2.3)], 1)
    def f(V):
        q = np.stack([V[:, 0], V[:, 2]], 1); d = np.sqrt(((q[:, None] - S[None]) ** 2).sum(2).min(1)); k = np.exp(-(d / 0.085) ** 2) * smoothstep(0.05, -0.35, V[:, 1]); return V * (1 - 0.13 * k)[:, None]
    b.add("curl", ell(c, (r, r * 0.92, r), rot=(tilt, 0, 0), deform=f, sub=5), PINK if colours is None else colours[1], bone)
    dk = PINKDK if colours is None else colours[0]
    def m(P):
        q = np.stack([(P[:, 0] - c[0]) / r, (P[:, 2] - c[2]) / r], 1); d = np.sqrt(((q[:, None] - S[None]) ** 2).sum(2).min(1)); return 0.8 * inside(d - 0.045, 0.05) * (P[:, 1] < c[1] - 0.12 * r)
    b.paint(m, dk, on=["curl"])


def ear(b, s, A, B, T, front, back, lean, thick=0.034, fine=0.0085, bone="ear{s}"):
    """An ear as a soft three-cornered cushion: A and B the ends of its root, T its point; front(along, across) its colour a
    point, back one colour; lean turns its face out to the side."""
    A, B, T = [np.array(p, float) for p in (A, B, T)]; M = (A + B) / 2; ex = unit(*(T - M)); L = np.linalg.norm(T - M); n = np.array(lean, float); n = unit(*(n - ex * (n @ ex))); ez = np.cross(n, ex); w = lambda P: ((P - M) @ ex, (P - M) @ ez)
    O = [w(A), w(A * 0.5 + T * 0.5 + (A - B) * 0.03), w(T + (A - B) * 0.035), w(T + ex * L * 0.02), w(T - (A - B) * 0.035), w(B * 0.5 + T * 0.5 - (A - B) * 0.03), w(B)]
    O = [tuple(p) for p in np.concatenate([spline([(*p, 0) for p in O[:3]], per=4)[:, :2], [O[3]], spline([(*p, 0) for p in O[4:]], per=4)[:, :2]])]
    edge = np.array(O); half = lambda u: np.interp(u, [0, L], [np.linalg.norm(A - B) / 2, 0.002])
    def at(u, v, l):
        u, v = np.ravel(u), np.ravel(v); k = np.clip(1 - np.abs(v / np.maximum(half(u), 1e-4)), 0, 1) ** 0.6 * np.clip(1 - u / L, 0, 1) ** 0.35; return M + np.outer(u, ex) + np.outer(v, ez) + np.outer(np.where(np.broadcast_to(l, u.shape) > 0, 1, -0.75) * thick * (0.18 + 0.82 * k), n)
    V, F = cutout(at, O, 1.0, 2.0, fine); u, v = (V - M) @ ex / L, (V - M) @ ez / np.maximum(half((V - M) @ ex), 1e-4); f = (V - M) @ n > 0; v = v * np.sign(w(A)[1]); C = np.where(f[:, None], front(u, v), back(u, v))
    b.add("ear" + ("R" if s > 0 else "L"), outward((V, F)), None, bone.format(s="R" if s > 0 else "L"), tint=C, fuse=False, surface="fur")


def patch(k, tree, p, n, half, outline, colour, eps=0.003, rings=20, segs=96, up=(0, 0, 1.0)):
    """A mark on the face as a patch of its own; its middle nudged until its first face lies square on the skin."""
    n = unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); p = np.array(p, float); r0 = half[0] / rings
    for i in range(1200):
        r = 0.0003 * math.sqrt(i); q = p + (x * math.cos(2.4 * i) + y * math.sin(2.4 * i)) * r; h = [tree.ray_cast(Vector(q + n * 0.35 + x * a + y * c), Vector(-n))[2] for a, c in ((0, 0), (r0, 0), (r0, r0 * 0.1), (0, r0), (r0 * 0.5, 0))]
        if h[0] is not None and len(set(h)) == 1:
            break
    k.decal(q, n, half, colour, up=up, eps=eps, rings=rings, segs=segs, outline=polygon(outline) if outline else None)


def dots(b, surface, places, half, wide, lid, glint=(0.1, 0.42), ink=INK, up=None):
    """Eyes that are small upright ovals with one light: shut and laughing they are an arch wide on a patch, a glare is the
    oval under a slanted lid."""
    from mathutils.bvhtree import BVHTree
    k = b.k; P, F, _ = k.surfaces[surface]; tree = BVHTree.FromPolygons(P.tolist(), F); oval = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    def look(u, v):
        c = np.tile(srgb(ink), (len(u), 1)); m = inside(np.hypot((u - glint[0]) / 0.5, (v - glint[1]) / 0.32) - 1, 0.15)[:, None]; return c * (1 - m) + srgb("#F6F6F6") * m
    def lay(state):
        for s, (p, n) in zip((1, -1), places):
            if state in ("Open", "Fierce"):
                O = oval if state == "Open" else clip(oval, 0.42, 0.55); patch(k, tree, p, n, half, [(s * u, v) for u, v in O][::s], look, eps=0.0045, rings=12, segs=72)
            else:
                f = eye_look(state, look, srgb(lid), srgb(ink), line=0.2); patch(k, tree, p, n, wide, None, f if s > 0 else (lambda u, v, f=f: f(-u, v)), eps=0.0045, rings=26, segs=80)
    k.eye_states(lay, surface=surface)


def laugh(line="#54262A", tooth=0.0):
    """An open mouth as one patch: dark within, the tongue filling its lower part, a fine dark edge; tooth: where one stands."""
    O = [(-1.0, 0.98), (-0.5, 0.86), (0, 0.8), (0.5, 0.84), (1.0, 0.96), (0.93, 0.3), (0.72, -0.4), (0.4, -0.86), (0.0, -1.0), (-0.4, -0.88), (-0.72, -0.42), (-0.93, 0.28)]
    def f(u, v):
        c = np.tile(srgb(MAW), (len(u), 1)); m = inside(np.hypot(u / 0.95, (v + 0.62) / 1.02) - 1, 0.05)[:, None]; c = c * (1 - m) + srgb(TONGUE) * m
        if tooth:
            m = inside(np.abs(u - tooth) / 0.17 + (0.8 - v) / 0.85 - 1, 0.08)[:, None] * (v < 0.95)[:, None]; c = c * (1 - m) + srgb("#F6F6F6") * m
        return c
    return O, f


def hand(b, t, bone, P, radii, claws, colours=(PINKDK, PINK, PINKLT)):
    """A stub of an arm that rounds off in a mitten, with white claws or soft points on its end."""
    b.add("arm" + t, tube(P, radii, seg=22, per=8), colours[1], bone)
    for i, (p, d, L, r, white) in enumerate(claws):
        p, d = np.array(p, float), unit(*d)
        if white:
            sh, c = claw([p - d * r * 0.6, p + d * L * 0.45, p + d * L], r, WHITE, seg=12); b.add(f"claw{t}{i}", sh, None, bone, tint=c, fuse=False, surface="shell")
        else:
            b.add(f"nub{t}{i}", tube([p - d * r, p + d * L * 0.4, p + d * L], [r, r * 0.7, r * 0.22], seg=12), colours[1], bone)


def rolled_tail(b, root, c, R, r0, r1, turns=1.12, colours=(PINKDK, PINK, PINKLT)):
    """The tail: out of the back and rolled up beside it, in the upright plane both cameras see broad."""
    e = np.array([0.853, 0.522, 0]); z = np.array([0, 0, 1.0]); c = np.array(c, float); th = np.linspace(-1.75, -1.75 + 2 * math.pi * turns, 26); k = np.linspace(1, 0.1, 26); S = c + (np.cos(th) * R * k)[:, None] * e + (np.sin(th) * R * k)[:, None] * z
    P = np.concatenate([[np.array(root, float), (np.array(root) + S[0]) / 2 - z * 0.012], S]); V, F = outward(tube(P, np.concatenate([[r0, r0], np.linspace(r0, r1, 26)]), seg=20, per=2)); q = np.argmin(((V[:, None] - P[None]) ** 2).sum(2), 1); h = (V - P[q])[:, 2] / r0
    b.add("tail", (V, F), None, "tail", tint=ramp(np.clip(h * 0.5 + 0.5, 0, 1), [(0, colours[0]), (0.5, colours[1]), (1, colours[2])]), fuse=False, surface="fur")


# ---- Clefairy ------------------------------------------------------------------------------------------------------------------
at = pic(225, 503, 0.0017)
ROWS = [(0.042, 0.0), (0.05, 0.09), (0.085, 0.165), (0.15, 0.21), (0.225, 0.227), (0.3, 0.224), (0.375, 0.208), (0.445, 0.182), (0.51, 0.142), (0.556, 0.085), (0.572, 0.0)]


def shade(b, z0, z1, names=None):
    b.paint(lambda P: 0.55 * smoothstep(z0, 0.0, P[:, 2]), PINKDK, on=names); b.paint(lambda P: 0.45 * smoothstep(0.02, 0.12, P[:, 1]), PINKDK, on=names); b.paint(lambda P: 0.7 * np.exp(-((P[:, 2] - z1) / 0.1) ** 2 - (P[:, 0] / 0.17) ** 2) * (P[:, 1] < -0.02), PINKLT, on=names)


def clefairy(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    b.add("body", pear(ROWS), PINK, "body")
    for s, t in ((1, "R"), (-1, "L")):
        x = 0.13 * s; b.add("leg" + t, tube([(x * 0.92, -0.02, 0.16), (x, -0.03, 0.1), (x * 1.02, -0.036, 0.05)], [0.078, 0.076, 0.052], seg=24), PINK, "leg" + t)
        V, F = ell((x * 1.02, -0.072, 0.022), (0.04, 0.032, 0.022), sub=3); b.add("toe" + t, (V, F), "#EDEDF0", "leg" + t, fuse=False, surface="shell")
    shade(b, 0.2, 0.36)
    # the curl over the brow, and the hair it is rolled from
    curl(b, (0.014, -0.108, 0.538), 0.089, at=(0.13, 0.05))
    tree = b.skin(0.0065, 4)
    # the face
    hit = lambda x, z: np.array(tree.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)))[0])
    O, f = laugh(tooth=0.6); patch(k, tree, hit(0.008, 0.362), (0.02, -1, 0.05), (0.0375, 0.0385), [(u * 1.1, v * 1.1) for u, v in O], "#54262A", eps=0.0025); patch(k, tree, hit(0.008, 0.362), (0.02, -1, 0.05), (0.0375, 0.0385), O, f, eps=0.0042, rings=26)
    for s in (1, -1):
        patch(k, tree, hit(0.098 * s, 0.382), (0.42 * s, -1, 0.05), (0.0275, 0.0115), None, ROSY, eps=0.0028, rings=8, segs=40)
        a = np.linspace(-1.05, 1.05, 11); L = [np.array(tree.ray_cast(Vector((s * (0.076 + 0.012 * math.cos(q)), -0.6, 0.424 + 0.027 * math.sin(q))), Vector((0, 1, 0)))[0]) for q in a]; b.add(f"bracket{s}", outward(tube(L, np.interp(np.linspace(0, 1, 11), [0, 0.5, 1], [0.0006, 0.003, 0.0006]), seg=6, per=1)), INK, "body", fuse=False, surface="skin")
    # the ears: pink before, brown at the point, black behind
    F_ = lambda u, v: np.where((u > 0.56 + 0.04 * v)[:, None], srgb(BROWN)[None], ramp(np.clip(u / 0.56, 0, 1), [(0, PINK), (1, PINKLT)]))
    B_ = lambda u, v: np.where((v < -0.3)[:, None], srgb(BLACK)[None], np.where((u > 0.56 + 0.04 * v)[:, None], srgb(BROWN)[None], srgb(PINK)[None]))
    ear(b, 1, (0.1, 0.0, 0.52), (0.17, 0.0, 0.415), (0.292, 0.012, 0.545), F_, B_, (0.32, -1, 0.1)); ear(b, -1, (-0.062, 0.0, 0.555), (-0.166, 0.0, 0.445), (-0.208, 0.012, 0.632), F_, B_, (-0.32, -1, 0.1))
    rolled_tail(b, (0.06, 0.1, 0.1), (0.15, 0.178, 0.15), 0.078, 0.05, 0.034, turns=1.35)
    for s in (1, -1):                                                                  # two little wings, each of two soft points
        for i, (d, L, w) in enumerate((((0.72, 0.45, 0.55), 0.1, 0.027), ((0.85, 0.5, -0.05), 0.08, 0.024))):
            o, d = over((0.055, 0.145, 0.375 - 0.022 * i), s), over(unit(*d), s); V, F = outward(tube([o - d * 0.02, o + d * L * 0.4, o + d * L * 0.8, o + d * L], [w * 0.7, w, w * 0.62, w * 0.2], seg=14)); b.add(f"wing{i}{s}", (V, F), "#E08FAE", "wing" + ("R" if s > 0 else "L"), fuse=False, surface="skin")
    ob = b.build(voxel=0.0078, smooth=5, band=0.008, wband=0.03)
    for t in "RL":
        share(ob, "ear" + t, "body", 0.5)
    P = [hit(0.053 * s + 0.006, 0.424) for s in (1, -1)]; dots(b, k.name, list(zip(P, [unit(0.22 * s, -1, 0.05) for s in (1, -1)])), (0.0135, 0.0285), (0.027, 0.025), "#F4BFC9")
    hand(b, "L", "armL", [(-0.12, -0.02, 0.3), (-0.185, -0.035, 0.335), (-0.225, -0.05, 0.405), (-0.23, -0.06, 0.462)], [0.062, 0.058, 0.05, 0.043], [((-0.215, -0.07, 0.505), (0.05, -0.15, 1), 0.03, 0.0145, True), ((-0.253, -0.078, 0.495), (-0.5, -0.4, 0.8), 0.026, 0.0135, True), ((-0.193, -0.06, 0.49), (0.8, -0.1, 0.7), 0.026, 0.015, False)])
    hand(b, "R", "armR", [(0.12, -0.02, 0.3), (0.19, -0.045, 0.312), (0.262, -0.085, 0.332), (0.305, -0.115, 0.345)], [0.062, 0.059, 0.049, 0.039], [((0.342, -0.142, 0.352), (1, -0.6, 0.25), 0.03, 0.0145, True), ((0.337, -0.138, 0.323), (1, -0.6, -0.4), 0.026, 0.0135, True), ((0.31, -0.12, 0.383), (0.35, -0.2, 1), 0.026, 0.015, False)])
    b.paint(lambda P: 0.45 * smoothstep(0.03, -0.03, P[:, 2] - np.interp(P[:, 0], [-0.24, -0.12, 0.12, 0.3], [0.33, 0.28, 0.28, 0.33])), PINKDK)
    ob = b.build(voxel=0.0078, smooth=5, band=0.008, wband=0.03, name="arms"); share(ob, "armR", "body", 0.65); share(ob, "armL", "body", 0.65)
    k.export(out)


if __name__ == "__main__":
    clefairy(*args())
