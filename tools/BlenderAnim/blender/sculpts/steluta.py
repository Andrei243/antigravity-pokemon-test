# Steluta sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/steluta.py -- <the export's Steluta.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10226-Steluta.jpg) and brief (CP-dex-4b-towns-more.md,
# "226. Steluta: a paper star"): a carollers' paper star on a short wooden stick. The star is three layers of folded
# paper points, each a pyramid with a ridge down its middle: in front five crimson points as a pentagram (one straight
# up), behind them five silver ones between, and at the back ten small points, crimson and silver by turns. In its
# middle an eight-sided candle-lit window, pale cream in the middle and warm orange at its edge, in a glowing amber
# rim; the face in the glow: two round dark brown eyes with a glint, a tiny cat's "w" of a mouth. Under the star the
# stick is tied with crimson and white ribbon whose tails hang in front; the two lower crimson points have small
# tassels of crimson and white paper; the stick is a crooked branch with a stub on its +X side and a pale cut end.
# Drawn with sparks round it: dropped. Hovering (its stick's foot at the export's lowest, 0.12).
# The first of its line (Steluta, Stelar): the points, the window and the face are functions Stelar takes through
# sibling("steluta").
#
# Skeleton: root, body (0, 0, 0.721), ribbons (0, 0, 0.561). Everything on body but the ribbon's tails, on ribbons.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, unit, eye_look, args, hull, lathe, ring_band, outward, polygon

# --- the line's palette -----------------------------------------------------------------------------------------------
RED, RED_DK, SILVER = "#A8283A", "#7A1C2C", "#C6C6CC"
WOOD, WOOD_DK, WOOD_LT = "#7E5634", "#5A3C24", "#B08458"
CANDLE, CANDLE_MID, CANDLE_EDGE = "#FFF2D2", "#FFDDA6", "#F5B070"
RIM, RIM_GLOW = "#F4B45A", "#F29A30"
BROWN, PAPER = "#3A2018", "#EEE9E2"

# --- the frame --------------------------------------------------------------------------------------------------------
CZ = 0.725                       # the star's middle (body 0.721)
HUB = dict(R=0.112, D=0.036, Y=-0.022)
FRONT = dict(L=0.345, w=0.08, r0=0.07, hf=0.046, hb=0.03, y=-0.008)
MID = dict(L=0.29, w=0.07, r0=0.07, hf=0.04, hb=0.03, y=0.012)
BACK = dict(L=0.23, w=0.046, r0=0.07, hf=0.03, hb=0.026, y=0.03)
EYE = dict(x=0.045, dz=0.012, half=(0.019, 0.022))
MOUTH = dict(dz=-0.024, half=(0.017, 0.010))


def octagon(th):
    """An octagon's radius for a corner radius of 1, its edges square to 0, 45, 90... degrees."""
    return math.cos(math.pi / 8) / np.cos(np.mod(th + math.pi / 8, math.pi / 4) - math.pi / 8)


def puck(p=3.0):
    """A deform making the unit sphere an eight-sided puck, its faces to -Y and +Y nearly flat."""
    def f(V):
        rho = np.sqrt(V[:, 0] ** 2 + V[:, 2] ** 2); y = np.abs(V[:, 1])
        t = (rho ** p + y ** p) ** (-1 / p)
        k8 = octagon(np.arctan2(V[:, 2], V[:, 0]))
        return np.stack([V[:, 0] * t * k8, V[:, 1] * t, V[:, 2] * t * k8], 1)
    return f


def hub_q(P, c, R):
    """How far out a point lies in the window's octagon: 1 at its corners' outline."""
    dx, dz = P[:, 0] - c[0], P[:, 2] - c[2]
    return np.sqrt(dx * dx + dz * dz) / (R * octagon(np.arctan2(dz, dx)))


def point(k, name, c, ang, L, w, r0, hf, hb, y, col, bone="body", grow=0.0):
    """A folded paper point: a pyramid from the window out at ang degrees, a ridge down its front and its back."""
    a = math.radians(ang)
    d = np.array([math.cos(a), 0, math.sin(a)]); p = np.array([-math.sin(a), 0, math.cos(a)])
    c = np.array(c, float) + np.array([0, y, 0])
    base = c + d * r0
    tip = c + d * (L + grow)
    pts = [tip, base + p * (w + grow * 0.5), base - p * (w + grow * 0.5),
           base + d * 0.18 * (L - r0) + np.array([0, -hf, 0]), base + np.array([0, hb, 0])]
    k.add(name, hull(pts), col, bone, fuse=False, surface="cloth")
    return tip


def layers(k, c, front, mid, back, front_col, mid_col, back_cols, prefix=""):
    """The three layers of points: a pentagram in front, five between behind it, ten small at the back."""
    tips = {}
    for i in range(5):
        tips[90 + 72 * i] = point(k, f"{prefix}front{i}", c, 90 + 72 * i, col=front_col, **front)
        point(k, f"{prefix}mid{i}", c, 126 + 72 * i, col=mid_col, **mid)
    for i in range(10):
        point(k, f"{prefix}back{i}", c, 108 + 36 * i, col=back_cols[i % len(back_cols)], **back)
    return tips


def window(k, c, hub, rim_col, rim_glow, centre, mid, edge, back, rim_w=0.016):
    """The eight-sided window: a fused puck for the face, its glow from the middle out, its back in paper, and a
    glowing rim proud of its front."""
    R, D, Y = hub["R"], hub["D"], hub["Y"]
    hc = np.array([c[0], Y, c[2]])
    k.add("hub", ell(hc, (R, D, R), deform=puck(), sub=5), centre, "body", surface="cloth")
    front = lambda P: inside(P[:, 1] - Y, 0.003)
    k.paint(lambda P: front(P) * (1 - inside(hub_q(P, hc, R) - 0.6, 0.06)), mid, on=["hub"])
    k.paint(lambda P: front(P) * (1 - inside(hub_q(P, hc, R) - 0.82, 0.04)), edge, on=["hub"])
    k.paint(lambda P: inside(Y + 0.006 - P[:, 1], 0.004), back, on=["hub"])
    # The rim: an eight-sided ring standing proud of the window's front (y from y0 in front to y1)
    ri, ro = R * 0.86, R * 0.86 + rim_w
    y0, y1 = Y - D * 1.25, Y - D * 0.2
    V, F = lathe((0, y1, 0), (0, -1, 0), [(ri, 0), (ro, 0), (ro, y1 - y0), (ri, y1 - y0), (ri, 0)], seg=8)
    th = math.radians(22.5)
    m = np.array([[math.cos(th), 0, -math.sin(th)], [0, 1, 0], [math.sin(th), 0, math.cos(th)]])
    V = V @ m.T + np.array([c[0], 0, c[2]])
    k.add("rim", outward((V, F)), rim_col, "body", fuse=False, glow=rim_glow, surface="cloth")
    return hc


def strip(pts, r, normal, f=0.32):
    """A paper or cloth ribbon: a tube through points flattened across a normal, broad in its plane."""
    return outward(blade(pts, [r] * len(pts), normal, f))


def tassel(k, name, at, r, cols, bone, knot_col=SILVER, hang=0.085):
    """A tassel at a point's tip: a little knot and three strips hanging from it."""
    at = np.array(at, float)
    k.add(f"{name}knot", ell(at + [0, 0, -r * 0.8], (r, r, r), sub=3), knot_col, bone, fuse=False, surface="cloth")
    n = unit(0.35, -0.94, 0)
    # Three flat paper strips fanning from the knot, each a little longer than the last, ends cut on a slant
    for j, (dx, col) in enumerate(zip((-1, 0, 1), cols)):
        top = at + [dx * r * 0.5, -r * 0.3 - j * 0.002, -r * 1.2]
        end = at + [dx * r * 2.6, -r * 0.3 - j * 0.002, -r * 1.2 - hang * (0.85 + 0.12 * j)]
        k.add(f"{name}{j}", strip([top, (top * 0.55 + end * 0.45), end], r * 1.1, n, f=0.22), col, bone,
              fuse=False, surface="cloth")


def round_eye():
    cb, cw = srgb(BROWN), srgb("#FFFFFF")
    def look(u, v):
        c = np.tile(cb, (len(u), 1))
        c[((u - 0.22) / 0.3) ** 2 + ((v - 0.34) / 0.3) ** 2 < 1] = cw
        return c
    return look


def cat_mouth(ground, ink):
    """A tiny cat's "w": two little arcs meeting in the middle."""
    def look(u, v):
        c = np.tile(ground, (len(u), 1))
        a = np.abs(u)
        curve = 0.25 - 0.75 * (1 - ((a - 0.5) / 0.5) ** 2)
        c[(np.abs(v - curve) < 0.32) & (a < 0.98)] = ink
        return c
    return look


def stick(k, top, bottom, radius, stub_z, stub=True):
    """The wooden stick: a crooked branch, a stub on its +X side, a pale cut foot and two streaks of grain."""
    z0, z1 = bottom, top
    pts = [(0, 0.004, z1), (0.004, 0.006, z0 + (z1 - z0) * 0.62), (-0.005, 0.003, z0 + (z1 - z0) * 0.3),
           (0.002, 0.004, z0 + radius * 0.85)]
    k.add("stick", tube(pts, [radius * 1.1, radius, radius * 0.98, radius * 0.9]), WOOD, "body", surface="cloth")
    if stub:
        s = stub_z
        k.add("stub", tube([(0.4 * radius, 0.004, s), (1.5 * radius, 0.0, s + 0.035), (2.2 * radius, -0.004, s + 0.06)],
                           [radius * 0.75, radius * 0.68, radius * 0.62]), WOOD, "body", surface="cloth")
        tip = np.array([2.2 * radius, -0.004, s + 0.06])
        k.paint(lambda P: inside(np.linalg.norm(P - tip, axis=1) - radius * 0.72, 0.003), WOOD_LT, on=["stub"])
    k.paint(lambda P: inside(P[:, 2] - (z0 + radius * 0.35), 0.003), WOOD_LT, on=["stick"])
    def grain(P):
        a = np.arctan2(P[:, 1] - 0.004, P[:, 0])
        g = np.maximum(inside(np.abs(np.sin((a - 0.9) / 2)) - 0.07, 0.02), inside(np.abs(np.sin((a - 3.6) / 2)) - 0.06, 0.02))
        return g * inside(P[:, 2] - (z1 - 0.12), 0.01) * inside((z0 + 0.04) - P[:, 2], 0.01)
    k.paint(grain, WOOD_DK, on=["stick"])


def tie(k, z, radius, cols, knot_col):
    """Ribbon wound round the stick under the star, a knot on its front."""
    for j, col in enumerate(cols):
        k.add(f"wrap{j}", ring_band((0, 0.004, z - j * radius * 0.9), (0, 0, 1), radius * 1.15, radius * 0.85,
                                    thick=radius * 0.3), col, "body", fuse=False, surface="cloth")
    k.add("tieknot", ell((radius * 0.5, -radius * 1.1, z - radius * 0.4), (radius * 0.75, radius * 0.6, radius * 0.7), sub=3),
          knot_col, "body", fuse=False, surface="cloth")


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f"
          % (0.853 * w + 0.522 * l, np.ptp(proj), 1.3 * max(h, 0.85 * max(w, l))))


def steluta(src, dest):
    k = Kit(src, coat="cloth")
    c = (0, 0, CZ)

    # The window and its rim, the face's mouth (in every state)
    hc = window(k, c, HUB, RIM, RIM_GLOW, CANDLE, CANDLE_MID, CANDLE_EDGE, RED_DK)
    k.paint(lambda P: inside(P[:, 1] - HUB["Y"], 0.003) * inside(hub_q(P, hc, HUB["R"]) - 0.5, 0.02), CANDLE, on=["hub"])
    front_y = HUB["Y"] - HUB["D"]

    # The three layers of paper points
    tips = layers(k, c, FRONT, MID, BACK, RED, SILVER, [RED, SILVER])

    # The stick, the ribbon round its top and the ribbon's tails; tassels at the two lower points
    stick(k, CZ - 0.07, 0.117, 0.021, 0.30)
    tie(k, 0.585, 0.021, [RED, PAPER], RED)
    n = unit(0.35, -0.94, 0)
    for i, (dx, col, L, sway) in enumerate([(-0.02, RED, 0.18, -0.045), (-0.007, PAPER, 0.21, -0.015),
                                            (0.008, RED, 0.16, 0.025), (0.021, PAPER, 0.19, 0.05)]):
        top = np.array([dx, -0.03, 0.565])
        pts = [top, top + [sway * 0.4, -0.006, -L * 0.45], top + [sway, -0.002, -L]]
        k.add(f"tail{i}", strip(pts, 0.017, n), col, "ribbons", fuse=False, surface="cloth")
    for ang in (234, 306):
        tassel(k, f"tassel{ang}", tips[ang], 0.016, [RED, PAPER, RED], "body")

    k.decal((0, front_y, CZ + MOUTH["dz"]), (0, -1, 0.05), MOUTH["half"], cat_mouth(srgb(CANDLE), srgb(BROWN)),
            eps=0.0025, rings=16, segs=56)

    k.build(voxel=0.004, smooth=3, band=0.006, wband=0.03)
    board(k.ob)

    look = round_eye()
    def eyes(state):
        for s in (1, -1):
            f = eye_look(state, look, srgb(CANDLE), srgb(BROWN), line=0.17)
            lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal((s * EYE["x"], front_y, CZ + EYE["dz"]), unit(s * 0.1, -1, 0.04), EYE["half"], lk,
                    eps=0.0025, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(dest)


if __name__ == "__main__":
    steluta(*args())
