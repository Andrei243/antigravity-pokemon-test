# Pikachu in Ash's Original Cap, and the family of the eight caps (sculptkit.py's variant()):
#   blender --background --factory-startup --python sculpts/pikachuoriginalcap.py -- <the form's export> <out.glb>
#
# Pikachu itself is its own script's (pikachu.py, run whole: it has no build function), to the byte: the cap is loose
# pieces on the head bone, laid in own= before the body is built, so the body's remesh, its paints and its eyes are
# the base's. A cap is a crown (a dome over the head, cut level with a rim that runs low at the back and just over
# the brow at the front), a peak toward the face, level from the rim on so that it never hides the eyes from the
# boards' cameras, a button on top, a panel of a second colour over the crown's front where the pictures have one,
# and the cap's mark on the front, made of strokes and dots laid just over the crown. The ears come out through the
# crown's sides, as they come out from under the cap in the pictures.
#
# Every member is a row of CAPS; the others are scripts of a few lines that call cap(src, out, which).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, ell, sheet, ribbon, on_ell, outward, axes, unit

# The crown: a dome round the head (pikachu.py's head is centred at (0, -0.01, 0.386), radii 0.142, 0.124, 0.112)
C = np.array([0.0, 0.004, 0.442])
R = np.array([0.158, 0.146, 0.132])


def rim(y):
    """The height of the crown's rim over the point of depth y: low at the back, just over the brow in front."""
    return 0.428 - 0.17 * np.asarray(y, float)


# Each cap: crown, the panel over its front (None: none), peak, the peak's underside, button, mark, mark's colours
CAPS = {
    "Original": dict(crown="#D31C36", panel="#F2F2EE", peak="#D31C36", under="#D31C36", button="#D31C36",
                     mark="l", ink=("#1DAE4C",)),
    "Hoenn":    dict(crown="#E2443A", panel="#4C585E", peak="#E2443A", under="#E2443A", button="#E2443A",
                     mark="arch", ink=("#52BA46",)),
    "Sinnoh":   dict(crown="#E2443A", panel="#4C585E", peak="#E2443A", under="#E2443A", button="#E2443A",
                     mark="arch", ink=("#5CBAF0",)),
    "Unova":    dict(crown="#D2E8EE", panel=None, peak="#E2443A", under="#E2443A", button="#E2443A",
                     mark="ball", ink=("#1C6FC4",)),
    "Kalos":    dict(crown="#D8432E", panel=None, peak="#F4F4F2", under="#F4F4F2", button="#D8432E",
                     mark="ring", ink=("#F6F6F4",)),
    "Alola":    dict(crown="#E47468", panel=None, peak="#E47468", under="#3A78D0", button="#E47468",
                     mark="bracket", ink=("#FAF2F0",)),
    "Partner":  dict(crown="#D23C2A", panel="#F2F2EE", peak="#D23C2A", under="#D23C2A", button="#D23C2A",
                     mark="bracket", ink=("#2AB040",)),
    "World":    dict(crown="#E2483A", panel="#2C2C30", peak="#F4F4F2", under="#F4F4F2", button="#E2483A",
                     mark="world", ink=("#22B052", "#E2483A")),
}

STROKE = 0.021              # a mark's strokes: over 0.03 of the model's height (0.65), or wire in the game
PANEL_LIFT, PANEL_THICK = 0.0036, 0.006


def direction(az, el):
    """From the crown's centre: az round from the front (+ toward +X), el up from level, both in radians."""
    return np.array([math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)])


def rim_el(az):
    """The elevation at which the crown's surface meets its rim, at az (bisection)."""
    lo, hi = math.radians(-40), math.radians(70)
    for _ in range(40):
        mid = (lo + hi) / 2
        p, _n = on_ell(C, R, direction(az, mid))
        if p[2] < rim(p[1]):
            lo = mid
        else:
            hi = mid
    return hi


def crown():
    V, F = ell(C, R, sub=5)
    low = rim(V[:, 1])
    V[:, 2] = np.maximum(V[:, 2], low)          # cut level with the rim: a flat floor hidden in the head
    return outward((V, F))


def panel():
    """A sheet over the crown's front, from the rim up over the brow to near the top, 50 degrees to each side."""
    span = math.radians(50)
    def at(u, v):
        P = np.empty(u.shape + (3,))
        for i in range(u.shape[0]):
            for j in range(u.shape[1]):
                az = (u[i, j] - 0.5) * 2 * span
                e0 = rim_el(az) + 0.01
                el = e0 + (math.radians(74) - e0) * v[i, j]
                P[i, j] = on_ell(C, R, direction(az, el), PANEL_LIFT)[0]
        return P
    return outward(sheet(at, 26, 22, PANEL_THICK))


def peak(z_off, thick, grow=0.0):
    """The peak: a crescent from inside the crown out over the brow, its outer edge an ellipse, level beyond the rim."""
    span = math.radians(82)
    rx_in, ry_in, rx_out, ry_out = 0.11, 0.10, 0.168 + grow, 0.224 + grow
    def at(u, v):
        az = (u - 0.5) * 2 * span
        s, c = np.sin(az), np.cos(az)
        r_in = 1 / np.sqrt((s / rx_in) ** 2 + (c / ry_in) ** 2)
        r_out = 1 / np.sqrt((s / rx_out) ** 2 + (c / ry_out) ** 2)
        r = r_in + (r_out - r_in) * v
        x, y = s * r, C[1] - c * r
        z = rim(np.maximum(y, -0.142)) + thick / 2 + z_off
        return np.stack([x, y, z], axis=-1)
    return outward(sheet(at, 40, 10, thick))


def disc(p, n, r, t):
    a, b = axes(n)[:2]
    V, F = ell((0, 0, 0), (r, r, t), sub=3)
    return outward((p + V[:, :1] * a + V[:, 1:2] * b + V[:, 2:3] * np.array(n), F))


def mark_frame(el):
    p0, n0 = on_ell(C, R, direction(0.0, math.radians(el)))
    eu = np.array([1.0, 0, 0]); eu -= n0 * eu.dot(n0); eu /= np.linalg.norm(eu)
    ev = np.cross(n0, eu)
    return p0, n0, eu, ev


def mark(k, which, colours, lift):
    """The cap's mark on the crown's front: strokes (ribbons over the surface) and dots, u to the viewer's right."""
    el = {"ring": 28, "ball": 34}.get(which, 36)
    p0, n0, eu, ev = mark_frame(el)
    def on(u, v, more=0.0):
        return on_ell(C, R, p0 + u * eu + v * ev - C, lift + more)[0]
    def stroke(name, uv, width=STROKE, colour=colours[0]):
        k.add(name, ribbon([on(u, v) for u, v in uv], width, thick=0.008, face=n0), colour, "head", fuse=False, surface="cloth")
    def arc(name, cu, cv, r, a0, a1, n=13, width=STROKE, colour=colours[0]):
        t = np.radians(np.linspace(a0, a1, n))
        stroke(name, [(cu + r * math.cos(a), cv + r * math.sin(a)) for a in t], width, colour)
    def dot(name, u, v, r, colour=colours[0]):
        p, n = on_ell(C, R, p0 + u * eu + v * ev - C, lift + 0.003)
        k.add(name, disc(p, n, r, 0.006), colour, "head", fuse=False, surface="cloth")
    if which == "l":                 # Ash's: a slanting stroke down to a foot running right
        stroke("mark.l", [(0.004, 0.040), (-0.012, 0.012), (-0.030, -0.022)], [0.014, 0.019, 0.021])
        stroke("mark.foot", [(-0.040, -0.026), (0.0, -0.026), (0.042, -0.026)])
    elif which == "arch":            # Hoenn's and Sinnoh's: an arch over a dot
        arc("mark.arch", 0.0, -0.012, 0.040, -12, 192)
        dot("mark.dot", 0.0, -0.016, 0.016)
    elif which == "ball":            # Unova's: a ring and the bar through it, as a ball's outline
        arc("mark.ring", 0.0, 0.0, 0.034, 0, 370, n=25)
        stroke("mark.barR", [(0.034, 0.0), (0.062, 0.0)])
        stroke("mark.barL", [(-0.062, 0.0), (-0.034, 0.0)])
    elif which == "ring":            # Kalos's: a broad white ring round the crown's red
        arc("mark.ring", 0.0, 0.0, 0.044, 0, 370, n=27, width=0.026)
    elif which == "bracket":         # Alola's and the Partner's: a bracket pointed at its left, open at its right
        stroke("mark.bracket", [(0.040, 0.024), (-0.018, 0.024), (-0.040, 0.0), (-0.018, -0.024), (0.040, -0.024)])
    elif which == "world":           # the World Cap's: a green dot at the left of its dark panel, a red bar to its right
        dot("mark.dot", -0.024, 0.0, 0.022)
        stroke("mark.bar", [(0.010, 0.0), (0.054, 0.0)], 0.024, colours[1])


def lay(row):
    def own(k):
        k.add("cap.crown", crown(), row["crown"], "head", fuse=False, surface="cloth")
        lift = 0.0045
        if row["panel"]:
            k.add("cap.panel", panel(), row["panel"], "head", fuse=False, surface="cloth")
            lift = PANEL_LIFT + PANEL_THICK / 2 + 0.0045
        if row["under"] == row["peak"]:
            k.add("cap.peak", peak(0.0, 0.022), row["peak"], "head", fuse=False, surface="cloth")
        else:                         # a peak whose underside shows at its edge: two layers
            k.add("cap.peak", peak(0.010, 0.012), row["peak"], "head", fuse=False, surface="cloth")
            k.add("cap.under", peak(0.0, 0.012, grow=0.003), row["under"], "head", fuse=False, surface="cloth")
        top, n = on_ell(C, R, (0, 0.05, 1))
        k.add("cap.button", disc(top + n * 0.004, n, 0.018, 0.009), row["button"], "head", fuse=False, surface="cloth")
        mark(k, row["mark"], row["ink"], lift)
    return own


def cap(src, out, which):
    variant("pikachu", None, src, out, own=lay(CAPS[which]))


if __name__ == "__main__":
    cap(*args(), "Original")
