# Dudunsparce-Carpathia (the old balaur) sculpted on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/dudunsparcecarpathia.py -- <Dudunsparce-Carpathia.glb> <out.glb>
# Grown from dudunsparce.py (sibling): its frame (HC, HR, SEG0, SR0, SEG1, SR1, STUB, SD, on_ell; the head, neck, open
# mouth and tongue, the two segments and the waist, the tail's root), its build copied here because its blue paints the
# underside, the waist, the chin's spikes and the eyes' rings, which the picture colours apart. The line's look comes
# from dunsparcecarpathia.py (sibling): its colours, its horns, its bat wings and its banded drill.
# From the picture (docs/art/reference/gemini/carpathia/11982-Carpathian-Dudunsparce.jpg) and the brief (CP-dex-5-forms.md,
# 267): moss green with a cream-mint underside; the big open mouth dark red with a pink tongue and two white fangs; the
# eyes the base's always-shut lines in thick dark brown rings filled cream; dark claws under the chin; many small dark
# horns on the crown and a row down the long body; both pairs of wings leathery bat wings, larger than the base's;
# pale and dark green bands across the back; the tail's end a moss ball with a brown collar from which a forked drill
# rises, two ridged cones banded dark green and brown. The picture draws the body as Dunsparce's; the base's two
# segments win (the brief: "same long segmented body as Dudunsparce"), and its navy spirals, which the picture lacks,
# are left off.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, eye_look, args, hull, lathe, sibling

dd = sibling("dudunsparce")
dc = sibling("dunsparcecarpathia")
HC, HR, SEG0, SR0, SEG1, SR1, STUB, SD, on_ell = dd.HC, dd.HR, dd.SEG0, dd.SR0, dd.SEG1, dd.SR1, dd.STUB, dd.SD, dd.on_ell
MOUTH, TONGUE = dd.MOUTH, dd.TONGUE
GREEN, UNDER, BACK, STRIPE, RING, FILL, SLIT, BROWN = dc.GREEN, dc.UNDER, dc.BACK, dc.STRIPE, dc.RING, dc.FILL, dc.SLIT, dc.BROWN
horn, bat_wing, drill_cone, board = dc.horn, dc.bat_wing, dc.drill_cone, dc.board
FANG = "#F0ECD8"


def wings(k):
    """Two pairs of leathery bat wings on the base's roots, larger than the base's blades, their faces turned out to
    the game's two views: a short pair standing up from the head's back, a long one swept back over the body."""
    for side, sn in ((1, "R"), (-1, "L")):
        bat_wing(k, f"wing0{sn}", HC + (0.06 * side, 0.06, 0.088), (0.45 * side, -0.1, 0.88), (0.89 * side, 0.0, -0.45),
                 0.082, 0.085, f"wing{sn}")
        bat_wing(k, f"wing1{sn}", HC + (0.075 * side, 0.12, 0.048), (0.55 * side, 0.45, 0.7), (0.79 * side, 0.0, -0.62),
                 0.16, 0.15, f"wing{sn}")


def forked_tail(k):
    """The tail's end: a short moss stub, a brown collar, and the forked drill, two banded cones in a V across X."""
    k.add("stub", lathe(STUB, SD, [(0.0, -0.01), (0.064, -0.01), (0.06, 0.04), (0.0, 0.04)], seg=44), GREEN, "tail",
          fuse=False, surface="shell")
    k.add("collar", lathe(STUB + SD * 0.036, SD, [(0.0, 0.0), (0.066, 0.0), (0.068, 0.012), (0.062, 0.028),
                                                  (0.0, 0.028)], seg=44), BROWN, "tail", fuse=False, surface="shell")
    base = STUB + SD * 0.06
    across = unit(1, 0, -0.4)
    for side, sn in ((1, "R"), (-1, "L")):
        d = unit(0.3 + 0.3 * side, 0.35, 0.86)
        drill_cone(k, f"drill{sn}", base + across * 0.026 * side, d, 0.12, 0.031, [STRIPE, BROWN, STRIPE, BROWN],
                   "tail", lip=0.005)


def dudunsparce_carpathia(src, out):
    k = Kit(src, coat="scales")

    # --- the base's head, the first and largest mass, with its huge open mouth ----------------------------------------
    k.add("head", ell(HC, HR), GREEN, "head")
    k.add("neck", tube([HC + (0, 0.06, -0.06), SEG0 + (0, -0.02, 0.01)], [0.085, 0.085]), GREEN, "head")
    MC = HC + np.array([0, -0.112, -0.045])
    k.add("mouth", ell(MC, (0.098, 0.07, 0.06), rot=(-12, 0, 0)), MOUTH, "head", carve=True)
    k.add("tongue", ell(MC + (0, 0.045, -0.03), (0.072, 0.06, 0.028), rot=(-10, 0, 0)), TONGUE, "head", fuse=False)
    # two white fangs hanging from the upper rim, seated just inside it
    for side, sn in ((1, "R"), (-1, "L")):
        b = HC + np.array([0.048 * side, -0.112, 0.004])
        pts = [b + 0.011 * np.array([math.cos(t), 0.6 * math.sin(t), 0]) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
        pts.append(b + np.array([0.0, -0.004, -0.032]))
        k.add(f"fang{sn}", hull(pts), FANG, "head", fuse=False)

    # --- the base's body: two segments lying on the ground, the tail's root raised behind -----------------------------
    k.add("seg0", ell(SEG0, SR0), GREEN, "body")
    k.add("waist", tube([SEG0 + (0, 0.07, 0), SEG1 + (0, -0.06, 0)], [0.07, 0.068]), GREEN, "seg1")
    k.add("seg1", ell(SEG1, SR1), GREEN, "seg1")
    k.add("tailroot", ell(STUB + (0, -0.01, -0.012), (0.066, 0.066, 0.06)), GREEN, "tail")
    forked_tail(k)

    # the pale underside all along, and the pale chin under the mouth (the base's blue)
    def under(P):
        y = P[:, 1]
        z0 = np.where(y < -0.1, 0.07 + 0.22 * np.clip(-(y + 0.1), 0, 0.22), 0.058)
        return inside(P[:, 2] - z0, 0.003)
    k.paint(under, UNDER, on=["head", "neck", "seg", "waist", "tailroot"])
    # a pale band across the first segment's back with two dark green stripes in it (the picture's banding)
    def back(P):
        up = np.abs(np.arctan2(P[:, 0], P[:, 2] - 0.06)) < 1.0
        return up * inside(-0.075 - P[:, 1], 0.003) * inside(P[:, 1] - 0.045, 0.003) * (P[:, 2] > 0.1)
    k.paint(back, BACK, on=["seg0", "neck"])
    def stripes(P):
        up = np.abs(np.arctan2(P[:, 0], P[:, 2] - 0.06)) < 1.0
        m = np.zeros(len(P))
        for a, b in ((-0.045, -0.018), (0.008, 0.033)):
            m = np.maximum(m, inside(a - P[:, 1], 0.003) * inside(P[:, 1] - b, 0.003))
        return up * m * (P[:, 2] > 0.1)
    k.paint(stripes, STRIPE, on=["seg0", "neck"])
    # the base's waist ring, now dark green, with its pale saddle
    k.paint(lambda P: inside(np.abs(P[:, 1] - 0.075 - 0.25 * P[:, 0]) - 0.022, 0.003) * (P[:, 2] < 0.2), STRIPE,
            on=["waist", "seg"])
    k.paint(lambda P: inside(np.abs(P[:, 1] - 0.075 - 0.25 * P[:, 0]) - 0.022, 0.003) * inside(0.135 - P[:, 2], 0.003),
            BACK, on=["waist", "seg"])
    # the dark lining of the mouth's hollow
    k.paint(lambda P: inside(np.linalg.norm((P - MC) / np.array([0.1, 0.075, 0.065]), axis=1) - 1.08, 0.004), MOUTH,
            on=["head"])

    # five dark claws under the chin, where the base has its blue spikes
    for i, a in enumerate((-60, -30, 0, 30, 60)):
        th = math.radians(a)
        base = HC + np.array([0.085 * math.sin(th), -0.085 * math.cos(th) - 0.02, -0.118])
        d = (0.35 * math.sin(th), -0.55 * math.cos(th) - 0.1, -0.85)
        horn(k, f"spike{i}", base, d, 0.019, 0.046, "head", back=(0, 1.0, 0))

    wings(k)

    # the horns: a cluster on the crown, clear of the eyes, then a row down the long body to the tail
    horn(k, "horncrown0", (0, -0.275, 0.288), (0, -0.15, 1), 0.014, 0.034, "head")
    horn(k, "horncrown1", (0, -0.205, 0.312), (0, -0.1, 1), 0.016, 0.04, "head")
    for side, sn in ((1, "R"), (-1, "L")):
        horn(k, f"horncrown2{sn}", (0.034 * side, -0.24, 0.302), (0.4 * side, -0.1, 1), 0.013, 0.034, "head")
        horn(k, f"horncrown3{sn}", (0.072 * side, -0.165, 0.29), (0.6 * side, 0.1, 1), 0.013, 0.032, "head")
    for j, (p, bone) in enumerate([((0, -0.08, 0.19), "body"), ((0, -0.005, 0.172), "body"),
                                   ((0.015, 0.075, 0.152), "seg1"), ((0.035, 0.14, 0.166), "seg1"),
                                   ((0.042, 0.195, 0.162), "seg1")]):
        horn(k, f"hornrow{j}", p, (0, 0.15, 1), 0.015 - 0.0012 * j, 0.04 - 0.003 * j, bone)

    board(k, "Dudunsparce-Carpathia")
    k.build(voxel=0.0055, smooth=4, band=0.008)

    # The eyes: the base's always-shut lines, in thick dark brown rings filled cream
    CB, CP, CS = srgb(RING), srgb(FILL), srgb(SLIT)
    def lines(tilt):
        def look(u, v):
            c = np.tile(CP, (len(u), 1))
            for off in (0.2, -0.2):
                c[np.abs(v - off - tilt * u) < 0.13] = CS
            return c
        return look
    def ringed(f):
        def look(u, v):
            c = f(u, v)
            c[u * u + v * v > 0.7 ** 2] = CB
            return c
        return look
    EP, EN = on_ell(HC, HR, (0.72, -0.58, 0.36))
    def eyes(state):
        if state == "Open":
            f = lines(0.0)
        elif state == "Fierce":
            f = lines(0.4)
        else:
            f = eye_look(state, lines(0.0), CP, CS, line=0.15)
        k.decal(EP, EN, (0.055, 0.06), ringed(f), up=(0, 0, 1), eps=0.003, rings=20, segs=56, mirror=True)

    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    dudunsparce_carpathia(*args())
