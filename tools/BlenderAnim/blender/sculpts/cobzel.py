# Cobzel (No. 10219, Carpathia, Sound), sculpted from nothing on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/cobzel.py -- <the export's Cobzel.glb> <out.glb>
# From the picture (docs/art/reference/gemini/carpathia/10219-Cobzel.jpg) and the brief (CP-dex-4b-towns-more.md, 219):
# a little cobza lute that is a creature. One pear of polished honey-brown wood, the round head its narrow top, the
# lute's ribbed back behind (dark staves converging up the back); on its belly the pale soundboard, its top edge a
# shallow arch under the face, with a round rosette (a brown ring round a cream band round the dark sound hole), three
# white strings down from the board's top to a dark moustache of a bridge; from the crown the lute's neck rises as a
# flat band and curls over toward +X, two wooden pegs out of each side; two round button eyes, dark brown with a white
# glint, and a small round open mouth; short stubby arms, the -X hand plucking the strings over the rosette's edge and
# the +X hand raised at chest height (the picture waves it out to the side: brought forward and in); two short legs
# with small round feet.
#
# Written to be grown from (cobzar.py imports it with sibling("cobzel")): the soundboard, the rosette, the strings,
# the bridge, the staves, the pegbox with its pegs and the eye are functions of where they go.
#
# Reference ratios (picture, 825 px tall): the body 0.58 of the height wide at its widest (built 0.56), the head's
# width 0.31 of the height (built 0.34, a tenth more); the pegbox 0.21 of the height over the crown (built 0.2); the
# soundboard 0.36 of the height tall (built 0.36); the rosette 0.11 of the height across (built 0.11); an eye 0.048 of
# the height across (built 0.056); the legs showing 0.09 (built 0.09).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, unit, polygon, eye_look, args

# --- the line's palette (sampled from the picture) -------------------------------------------------------------------
P = dict(wood="#B97B36", stave="#9A6026", board="#E6C795", ring="#7A4824", band="#E2BE86", hole="#3A2214",
         string="#FBF6EA", edge="#6E4426", bridge="#6A3A1C", peg="#DCA45C", eye="#2A1810", glint="#FFFFFF",
         ink="#4A2A14", mouth="#7C3030")


def on_ell(c, r, d):
    d = unit(*d)
    t = 1.0 / math.sqrt(((d / np.array(r)) ** 2).sum())
    return np.array(c, float) + d * t


def soundboard(k, P, cx, cz, hx, hz, top, arch, on):
    """The pale board on the front: an oval of half sizes hx, hz about (cx, cz), cut flat across by a shallow arch."""
    def m(Q):
        x, y, z = Q[:, 0] - cx, Q[:, 1], Q[:, 2]
        oval = (x / hx) ** 2 + ((z - cz) / hz) ** 2 - 1
        return inside(oval, 0.012) * inside(z - (top + arch * x * x), 0.0025) * inside(y + 0.01, 0.01)
    k.paint(m, P["board"], on=on)


def rosette(k, P, c, n, r, eps):
    """The round rosette: a brown ring, a cream band of brown teeth, the dark sound hole."""
    R, B, H = srgb(P["ring"]), srgb(P["band"]), srgb(P["hole"])
    def look(u, v):
        rr = np.hypot(u, v); th = np.arctan2(v, u)
        c = np.tile(R, (len(u), 1))
        band = (rr < 0.76) & (rr > 0.5)
        c[band] = B
        c[band & (np.cos(th * 10) > 0.35) & (rr < 0.66)] = R
        c[rr <= 0.5] = H
        return c
    k.decal(c, n, (r, r), look, eps=eps, rings=24, segs=80, surface="shell")


def strings(k, P, xs, zc, half, y, n, w, eps):
    """Strings down the board: thin white patches with a dark edge, lying on the surface."""
    S, E = srgb(P["string"]), srgb(P["edge"])
    def look(u, v):
        c = np.tile(S, (len(u), 1)); c[np.abs(u) > 0.62] = E
        return c
    rect = polygon([(-1, -1), (1, -1), (1, 1), (-1, 1)])
    for i, x in enumerate(xs):
        k.decal((x, y, zc), n, (w, half), look, eps=eps, outline=rect, rings=6, segs=72, surface="shell")


MOUSTACHE = polygon([(-1, 0.05), (-0.82, 0.55), (-0.45, 0.32), (0.0, 0.72), (0.45, 0.32), (0.82, 0.55), (1, 0.05),
                     (0.82, -0.5), (0.42, -0.28), (0.0, -0.6), (-0.42, -0.28), (-0.82, -0.5)])


def bridge(k, P, c, n, half, eps):
    k.decal(c, n, half, P["bridge"], eps=eps, outline=MOUSTACHE, rings=12, segs=96, surface="shell")


def staves(k, P, cx, z0, z1, step, w, on):
    """The lute's ribbed back: dark lines down the back half, converging toward the neck."""
    def m(Q):
        x, y, z = Q[:, 0] - cx, Q[:, 1], Q[:, 2]
        ph = np.arctan2(x, y)
        d = np.abs(ph - np.round(ph / step) * step) * np.hypot(x, y)
        return inside(d - w, 0.0022) * inside(np.abs(ph) - 1.45, 0.05) * inside(z - z1, 0.01) * inside(z0 - z, 0.01)
    k.paint(m, P["stave"], on=on)


def pegbox(k, P, pts, radii, pegs, bone, peg=1.0):
    """The neck rising as a flat band (faced to the front), and its pegs: (base, outward direction) each."""
    k.add("pegbox", blade(pts, radii, (0, 1, 0), 0.58), P["wood"], bone, surface="shell")
    for i, (b, d) in enumerate(pegs):
        b = np.array(b, float); d = unit(*d)
        k.add(f"pegstem{i}", tube([b, b + d * 0.02 * peg], [0.0062 * peg, 0.0062 * peg], seg=12), P["peg"], bone,
              fuse=False, surface="shell")
        hc = b + d * 0.028 * peg
        a = math.degrees(math.atan2(d[1], d[0]))
        k.add(f"peghead{i}", ell(hc, (0.009 * peg, 0.016 * peg, 0.014 * peg), rot=(0, 0, a), sub=3),
              P["peg"], bone, fuse=False, surface="shell")


def button_eye(P):
    E, G = srgb(P["eye"]), srgb(P["glint"])
    def look(u, v):
        c = np.tile(E, (len(u), 1))
        c[np.hypot(u - 0.32, v - 0.36) < 0.3] = G
        return c
    return look


HC, HR = (0.0, 0.0, 0.375), (0.1, 0.088, 0.1)
EYE_X, EYE_Z, EYE_HALF = 0.039, 0.378, (0.0182, 0.0193)


def eyes(k, P, state):
    for sx in (1, -1):
        cen = on_ell(HC, HR, (sx * EYE_X / HR[0], -1.0, (EYE_Z - HC[2]) / HR[2]))
        n = unit(sx * 0.35, -1, 0.05)
        look = eye_look(state, button_eye(P), srgb(P["wood"]), srgb(P["ink"]), line=0.17)
        lk = look if sx > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
        k.decal(cen, n, EYE_HALF, lk, up=(0, 0, 1), eps=0.0022, rings=20, segs=56, surface="shell")


def body(k):
    flat = lambda V: V * np.where(V[:, 1:2] < 0, np.array([[1, 0.78, 1]]), 1.0)
    k.add("bulb", ell((0, 0.005, 0.19), (0.165, 0.13, 0.15), deform=flat), P["wood"], "body", surface="shell")
    k.add("upper", ell((0, 0.005, 0.29), (0.13, 0.105, 0.11)), P["wood"], "body", surface="shell")
    k.add("head", ell(HC, HR), P["wood"], "head", surface="shell")
    # the neck of the lute from the crown, curling over to +X, two pegs each side
    pegbox(k, P, [(0, 0.02, 0.44), (0.0, 0.028, 0.5), (0.012, 0.036, 0.55), (0.045, 0.045, 0.582), (0.085, 0.05, 0.582),
                  (0.108, 0.046, 0.558), (0.104, 0.04, 0.534)],
           [0.026, 0.024, 0.023, 0.022, 0.021, 0.019, 0.016],
           [((-0.018, 0.03, 0.5), (-1, 0, 0.15)), ((-0.006, 0.036, 0.545), (-1, 0, 0.25)),
            ((0.02, 0.03, 0.488), (1, 0, 0.1)), ((0.024, 0.034, 0.522), (1, 0, -0.05))], "head", peg=1.25)
    # arms: short and stubby, the hands loose so that the board's patches pass behind them
    k.add("armR", tube([(0.12, -0.04, 0.27), (0.158, -0.075, 0.276), (0.176, -0.092, 0.29)], [0.022, 0.021, 0.02]),
          P["wood"], "armR", surface="shell")
    k.add("handR", ell((0.184, -0.098, 0.302), (0.022, 0.019, 0.026), rot=(0, -20, 0), sub=3), P["wood"], "armR",
          fuse=False, surface="shell")
    k.add("thumbR", ell((0.172, -0.108, 0.32), (0.009, 0.009, 0.013), rot=(0, 25, 0), sub=3), P["wood"], "armR",
          fuse=False, surface="shell")
    k.add("armL", tube([(-0.12, -0.04, 0.27), (-0.1, -0.1, 0.258), (-0.06, -0.122, 0.252)], [0.022, 0.021, 0.02]),
          P["wood"], "armL", surface="shell")
    k.add("handL", ell((-0.036, -0.13, 0.252), (0.024, 0.018, 0.02), rot=(0, 0, -15), sub=3), P["wood"], "armL",
          fuse=False, surface="shell")
    for sx in (1, -1):
        bone = "legR" if sx > 0 else "legL"
        k.add(f"leg{sx}", tube([(sx * 0.07, 0, 0.09), (sx * 0.075, -0.008, 0.042)], [0.031, 0.028]), P["wood"], bone,
              surface="shell")
        k.add(f"foot{sx}", ell((sx * 0.077, -0.022, 0.02), (0.032, 0.042, 0.02)), P["wood"], bone, surface="shell")
    # the instrument on the belly, and the staves behind
    on = ["bulb", "upper"]
    soundboard(k, P, 0.0, 0.17, 0.148, 0.16, 0.316, 0.7, on)
    staves(k, P, 0.0, 0.03, 0.4, 0.46, 0.0034, on + ["head"])
    n = unit(0, -1, 0.12)
    rosette(k, P, (0, -0.1, 0.215), n, 0.034, 0.0022)
    strings(k, P, (-0.019, 0.0, 0.019), 0.213, 0.102, -0.1, n, 0.0042, 0.0032)
    bridge(k, P, (0, -0.086, 0.11), unit(0, -1, 0.35), (0.062, 0.017), 0.0042)
    # the small round open mouth
    mc = on_ell(HC, HR, (0, -1, (0.334 - HC[2]) / HR[2]))
    k.decal(mc, unit(0, -1, -0.25), (0.009, 0.0105), P["mouth"], eps=0.0022, rings=10, segs=40, surface="shell")


def cobzel(src, out):
    k = Kit(src, coat="shell")
    body(k)
    k.build(voxel=0.0045, smooth=4, band=0.006, wband=0.035)
    k.eye_states(lambda st: eyes(k, P, st))
    k.export(out)


if __name__ == "__main__":
    cobzel(*args())
