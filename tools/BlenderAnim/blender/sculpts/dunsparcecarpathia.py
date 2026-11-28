# Dunsparce-Carpathia (the village balaur) sculpted on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/dunsparcecarpathia.py -- <Dunsparce-Carpathia.glb> <out.glb>
# Grown from dunsparce.py (sibling): its frame (the head, the body tube, the stalk, the drill's base and the set-down,
# HC, HR, BODY, BRAD, DRILL, DD, DROP) taken as it is, its build copied here because its one blue paints four things
# the picture colours apart (the belly, the back's stripes, the chin's spikes, the eyes' rings).
# From the picture (docs/art/reference/gemini/carpathia/11206-Carpathian-Dunsparce.jpg) and the brief (CP-dex-5-forms.md,
# 266): the same plump grub with its round head, thick body and drill on a rising stalk; moss green with a pale mint
# underside under the head; across the back a pale band with two dark green stripes; the eyes the base's shut slits in
# thick dark brown rings filled cream; dark horn-coloured claws under the chin; the two little wings now leathery bat
# wings, dark olive with green finger ribs and a claw at the wrist; a crest of dark curved horns down the back, from the
# head's top to the stalk; the drill banded brown and dark green over a moss green base.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, eye_look, args, hull, slab, lathe, ring_band, sibling

ds = sibling("dunsparce")
HC, HR, BODY, BRAD, DRILL, DD, DROP = ds.HC, ds.HR, ds.BODY, ds.BRAD, ds.DRILL, ds.DD, ds.DROP

GREEN = "#7C9A4C"      # the moss green coat
UNDER = "#D2E2B0"      # the pale mint underside
BACK = "#D6E5B6"       # the pale band across the back
STRIPE = "#2F5A34"     # its dark green stripes, and the drill's green bands
RING = "#4E4128"       # the eyes' dark brown rings
FILL = "#DEDBA8"       # the eyes' cream
SLIT = "#33291E"
HORN = "#47452C"       # horns, chin claws, the wings' claws
MEMBRANE = "#6A6B3C"   # the leathery wing
RIB = "#7E9C50"        # the wing's finger ribs
BROWN = "#5B4A2C"      # the drill's brown bands
GROOVE = "#2C281C"


def horn(k, name, base, d, r, L, bone, back=(0, 1.0, 0), colour=HORN):
    """A curved dark horn: a flat-faced claw, its root a hexagon sunk a little, its tip swept along d then 'back'."""
    base = np.array(base, float)
    d = unit(*d)
    a = np.cross(d, (0, 0, 1.0))
    a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-3 else np.array([1.0, 0, 0])
    b = np.cross(d, a)
    pts = [base - d * 0.25 * r + r * (math.cos(t) * a + math.sin(t) * b) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
    bk = np.array(back, float)
    mid = base + d * 0.5 * L + bk * 0.12 * L
    pts += [mid + 0.55 * r * (math.cos(t) * a + math.sin(t) * b) for t in np.linspace(0, 2 * math.pi, 5)[:-1]]
    pts.append(base + d * L + bk * 0.38 * L)
    k.add(name, hull(pts), colour, bone, fuse=False, surface="shell")


def bat_wing(k, name, root, d, n, L, W, bone, thick=0.016):
    """
    A leathery bat wing on a frame (root, d up its leading arm, n its face): the arm in front, three finger ribs fanning
    back from the root, the membrane scalloped between their tips, a claw at the wrist. W is the membrane's reach back.
    """
    root, d, n = np.array(root, float), unit(*d), unit(*n)
    n = n - d * (n @ d); n /= np.linalg.norm(n)
    ex = np.cross(d, n)
    s = 1.0 if ex[1] >= 0 else -1.0          # +a runs back (+Y), whichever side
    fingers = [(0.0, 1.0), (0.7, 0.85), (1.0, 0.45)]     # (back share of W, up share of L) of the arm's and ribs' tips
    # the leading arm bowed forward, then the trailing edge scalloped between the finger tips
    out = [(0.0, -0.01), (-0.1, 0.5), (0.0, 1.0), (0.36, 0.84), (0.7, 0.85), (0.74, 0.63), (1.0, 0.45), (0.8, 0.25),
           (0.6, 0.02), (0.25, -0.01)]
    out = [(s * a * W, b * L) for a, b in out]
    k.add(name, slab(out, root, ex, d, thick), MEMBRANE, bone, fuse=False, surface="leather")
    # the arm and finger ribs: strips thicker than the membrane, so they show on both faces
    for i, (fa, fb) in enumerate(fingers):
        tip = np.array([s * fa * W, fb * L])
        ln = np.linalg.norm(tip)
        u = tip / ln; w = np.array([-u[1], u[0]])
        hw0, hw1 = (0.006, 0.0035) if i == 0 else (0.0042, 0.0026)
        rib = [tuple(w * hw0), tuple(tip * 0.97 + w * hw1), tuple(tip * 0.97 - w * hw1), tuple(-w * hw0)]
        k.add(f"{name}rib{i}", slab(rib, root, ex, d, thick + 0.007), RIB, bone, fuse=False, surface="leather")
    wrist = root + ex * (s * fingers[0][0] * W) + d * L
    horn(k, name + "claw", wrist - d * 0.004, d + ex * (-0.4 * s), 0.008, 0.026, bone, back=-ex * s)


def drill_cone(k, name, base, d, L, R0, colours, bone, lip=0.006, nu=44):
    """A drill of len(colours) tiers from base along d, each tier its own colour, a little proud of the next, a dark
    groove under each lip."""
    base, d = np.array(base, float), unit(*d)
    n = len(colours)
    r = lambda t: R0 * (1 - t / L)
    cuts = [L * i / n for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        a0 = a + (0.0008 if i else 0.0)
        top = [(r(b), b), (0.0, b)] if i < n - 1 else [(0.0, b)]
        prof = [(0.0, a0), (r(a) + (lip if i else 0.0), a0)] + top
        k.add(f"{name}{i}", lathe(base, d, prof, seg=nu), colours[i], bone, fuse=False, surface="shell")
    for a in cuts[1:-1]:
        k.add(f"{name}groove{int(a * 1000)}", ring_band(base + d * (a - 0.004), d, r(a) + 0.0015, 0.006, thick=0.004,
                                                       nu=49), GROOVE, bone, fuse=False, surface="shell")


def board(k, label):
    """The game's board check on what is built: the four-corner sum against 0.95 of the square, and the reach."""
    V = np.vstack([p["V"] for p in k.parts])
    lo, hi = V.min(0), V.max(0)
    w, l, h = hi[0] - lo[0], hi[1] - lo[1], hi[2]
    sq = 1.3 * max(h, 0.85 * max(w, l))
    reach = 2 * np.max(np.hypot(V[:, 0], V[:, 1]))
    print(f"BOARD: {label} h {h:.3f} w {w:.3f} l {l:.3f}: sum {0.853 * w + 0.522 * l:.3f} / square {sq:.3f} = "
          f"{(0.853 * w + 0.522 * l) / sq:.2f} (hold 0.95); twice the reach {reach:.3f} = {reach / sq:.2f}")


def dunsparce_carpathia(src, out):
    k = Kit(src, coat="scales")

    # The base's great round head and thick body, lying on the ground, the stalk rising behind to the drill
    k.add("head", ell(HC, HR), GREEN, "head")
    k.add("body", tube(BODY, BRAD, seg=24), GREEN, "body")
    k.add("tail", tube([(0, 0.17, 0.135), (0, 0.235, 0.165), (0, 0.262, 0.21), (0, 0.272, 0.235)],
                       [0.06, 0.034, 0.034, 0.042], seg=20), GREEN, "tail")
    k.add("tailbase", ell(DRILL + (0, -0.004, -0.008), (0.05, 0.05, 0.04), rot=(-19, 0, 0)), GREEN, "tail")
    # the drill, as the base's in four tiers: moss green, brown, dark green, a brown point
    drill_cone(k, "drill", DRILL, DD, 0.17, 0.052, [GREEN, BROWN, STRIPE, BROWN], "tail")

    # the pale mint underside under the head and along the belly (the base's blue)
    k.paint(lambda P: inside(P[:, 2] - (0.05 + 0.08 * np.clip(-(P[:, 1] + 0.16), 0, 1)), 0.003) * (P[:, 1] < 0.16),
            UNDER, on=["head", "body"])
    # the pale band across the back, two dark green stripes across it
    def back(P):
        up = np.abs(np.arctan2(P[:, 0], P[:, 2] - 0.108)) < 1.05
        return up * inside(-0.045 - P[:, 1], 0.003) * inside(P[:, 1] - 0.155, 0.003) * (P[:, 2] > 0.078)
    k.paint(back, BACK, on=["body"])
    def stripes(P):
        up = np.abs(np.arctan2(P[:, 0], P[:, 2] - 0.108)) < 1.05
        m = np.zeros(len(P))
        for a, b in ((-0.012, 0.028), (0.07, 0.11)):
            m = np.maximum(m, inside(a - P[:, 1], 0.003) * inside(P[:, 1] - b, 0.003))
        return up * m * (P[:, 2] > 0.078)
    k.paint(stripes, STRIPE, on=["body"])

    # three dark claws under the chin, where the base has its blue spikes, a little curved back
    for i, (base, d) in enumerate([((0, -0.235, 0.075), (0, -0.45, -0.9)),
                                   ((0.072, -0.205, 0.075), (0.45, -0.35, -0.82)),
                                   ((-0.072, -0.205, 0.075), (-0.45, -0.35, -0.82))]):
        horn(k, f"spike{i}", base, d, 0.022, 0.055, "head", back=(0, 1.0, 0))

    # the leathery wings on the base's roots, the base's first lobe's frame (turned for both of the game's views)
    for side, sn in ((1, "R"), (-1, "L")):
        bat_wing(k, f"wing{sn}", (0.055 * side, 0.0, 0.208), (0.3 * side, -0.15, 0.95), (0.95 * side, 0.0, -0.3),
                 0.15, 0.14, f"wing{sn}")

    # the crest of horns down the back: one on the head's crown, pairs along the banded back, three small on the stalk
    horn(k, "hornhead", (0, -0.085, 0.278), (0, -0.25, 1), 0.016, 0.045, "head")
    for j, (y, z) in enumerate([(-0.045, 0.222), (0.065, 0.212)]):
        for side, sn in ((1, "R"), (-1, "L")):
            horn(k, f"hornback{j}{sn}", (0.055 * side, y, z), (0.45 * side, 0.1, 1), 0.015, 0.042, "body")
    horn(k, "hornmid", (0, 0.12, 0.226), (0, 0.2, 1), 0.014, 0.036, "body")
    for j, (y, z, dy) in enumerate([(0.17, 0.196, 0.3), (0.207, 0.19, 0.0), (0.238, 0.196, -0.35)]):
        horn(k, f"hornstalk{j}", (0, y, z), (0, dy, 1), 0.011, 0.03, "tail")

    # The eyes: the base's always-shut slits, in thick dark brown rings filled cream
    CB, CP, CS = srgb(RING), srgb(FILL), srgb(SLIT)
    def slit(tilt):
        def look(u, v):
            c = np.tile(CP, (len(u), 1))
            c[np.abs(v - tilt * u) / math.sqrt(1 + tilt * tilt) < 0.13] = CS
            return c
        return look
    def ringed(f):
        def look(u, v):
            c = f(u, v)
            c[u * u + v * v > 0.72 ** 2] = CB
            return c
        return look
    de = unit(0.68, -0.68, 0.25)
    E = HC + de / np.linalg.norm(de / HR) + (0, 0, DROP)
    for p in k.parts:
        p["V"] = p["V"] + np.array([0, 0, DROP])
    board(k, "Dunsparce-Carpathia")
    def eyes(state):
        if state == "Open":
            f = slit(-0.75)
        elif state == "Fierce":
            f = slit(0.75)
        else:
            f = eye_look(state, slit(-0.75), CP, CS, line=0.15)
        k.decal(E, de, (0.056, 0.056), ringed(f), eps=0.005, rings=20, segs=56, mirror=True)

    k.build(voxel=0.006)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    dunsparce_carpathia(*args())
