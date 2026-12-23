# Felinarel, the street lamp (Carpathia No. 10217), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/felinarel.py -- <the export's Felinarel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10217-Felinarel.jpg) and its brief (CP-dex-4b-towns-more, "217. Felinarel: a
# street lamp"): a little old gas lamp that is a kitten. A four-sided lantern of clear glass, narrower at its foot, with a
# live flame standing on its burner: that flame is its one eye and all its face. A black domed cap with a finial between two
# cat's ears of open ironwork, each with its two curls; scrolls like whiskers on its corner posts; a long iron tail wound
# into a spiral; and one thin leg set down aslant on a lion's paw, with a ruff of curls at the ankle.
#
# Felinaroi is what it becomes, and its lantern frame, flame and curls come from there (sibling("felinaroi")). The glass is
# clear: what shows through it is a warm sheet that stands across the lantern from corner to corner behind the flame,
# whichever side it is seen from, so that posts, flame and far side stand one behind another. The five eye states are the
# flame's: it burns tall, sinks to an ember, is pinched, flares up red, or sits round and content.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, srgb, smoothstep, unit, spline, outward, sibling, args

c_ = sibling("clopotel"); fe = sibling("felinaroi")
fr, u_, m, mix, flat, noise = c_.fr, c_.u_, c_.m, c_.mix, c_.flat, c_.noise
TOWARD, RIGHT, UP, Place = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place

IRON, IRONLT, IRONDK, BRONZE, CAP, CAPLT = "#4B4744", "#7D766E", "#2C2927", "#80593C", "#232222", "#4A4846"
GLASS, AMBER, PALEGLASS, SHINE = "#D8C6B0", "#F2BD7C", "#E9DFD2", "#FBF6EC"
AT = Place(514, 915, 0.0008); U = AT.U
YAW = math.radians(21); F0 = TOWARD * math.cos(YAW) - RIGHT * math.sin(YAW); R0 = RIGHT * math.cos(YAW) + TOWARD * math.sin(YAW)
fe.U = U; fe.SIDES = [(F0, R0), (R0, -F0), (-F0, -R0), (-R0, F0)]                                    # the lantern's frame in this picture's measures
W1, W2 = noise(2, 0.04, 0.015), noise(5, 0.05, 0.02)


def worn(P):
    """Old iron, rubbed pale where hands have been, brown where it rusts."""
    a, b = W1(P[:, 0] * 1.3 + P[:, 2], P[:, 1] + P[:, 2] * 0.7), W2(P[:, 2], P[:, 0] - P[:, 1]); C = mix(flat(IRON, len(P)), IRONLT, smoothstep(0.05, 0.7, a) * 0.7); C = mix(C, IRONDK, smoothstep(0.15, 0.8, -a) * 0.6); return mix(C, BRONZE, smoothstep(0.2, 0.7, b) * 0.6)


fe.worn = worn


def iron(k, name, P, R, bone, seg=10, tone=worn):
    fe.iron(k, name, P, np.asarray(R, float) * U, bone, seg=seg, tone=tone)


def curl(k, at, name, c, r, bone, t=0.0, turn=420.0, power=2.0, knob=1.3):
    """A curl of iron on the picture: c is (x, y, heading, length, hand)."""
    x, y, h, L, hand = c; Q = fe.crozier(x, y, h, L * 1.72, hand, turn, power); P = at(Q[:, 0], Q[:, 1], np.full(len(Q), t)); q = np.linspace(0, 1, len(Q)); iron(k, name, P, r * (1.1 - 0.3 * q), bone, seg=9); V, F = ell(P[-1], np.full(3, r * U * knob), sub=2); m.tint(k, name + "k", (V, F), worn(V), bone, surface="metal")


def loc(r, f, h):
    r, f, h = (np.asarray(v, float)[..., None] for v in (r, f, h)); return (R0 * r + F0 * f + UP * h) * U


def box(k, name, rows, tone=worn):
    """A square moulding round the lantern: rows of (half its breadth, height over the ground)."""
    for j, ((w0, z0), (w1, z1)) in enumerate(zip(rows, rows[1:])):
        V, F = hull([loc(x * w, y * w, z) for w, z in ((w0, z0), (w1, z1)) for x in (-1, 1) for y in (-1, 1)], merge=0); m.tint(k, f"{name}{j}", (V, F), tone(V), "body", surface="metal")


FOOT, HIGH, TOP, LOW = 318, 258, 124, 88                                                              # the panes: their foot over the ground, their height, half their breadth above and below


def add_glass(k, at, L):
    """What is seen through the glass: a sheet from the near left corner along the left pane, across behind the flame and along
    the right pane to the far corner, with the light of the flame on it; streaks of light on the panes themselves."""
    q = math.tan(YAW); S = [(-1, 1.0), (-1, 0.7), (-1, q), (-0.72, q * 0.72), (-0.45, q * 0.45), (-0.2, q * 0.2), (0, 0), (0.2, -q * 0.2), (0.45, -q * 0.45), (0.72, -q * 0.72), (1, -q), (1, -0.7), (1, -1.0)]; v = np.linspace(-0.02, 1.02, 15); a = np.array(S); e = np.gradient(a, axis=0); e = np.stack([-e[:, 1], e[:, 0]], 1); e /= np.linalg.norm(e, axis=1, keepdims=True); e *= np.sign(e[6, 1])
    for g in (1, -1):
        w = (LOW + (TOP - LOW) * v) - 5; P = loc(a[:, :1] * w[None] + g * 2.0 * e[:, :1], a[:, 1:] * w[None] + g * 2.0 * e[:, 1:], np.tile(FOOT + HIGH * v, (len(S), 1))); px, py, _ = at.back(P); d = np.hypot((px - 510) * 1.0, (py - 480) * 0.72); C = mix(flat(GLASS, d.size), AMBER, smoothstep(135, 45, d).ravel()); C = mix(C, PALEGLASS, (smoothstep(0.5, 1.0, np.tile(v, (len(S), 1))) * 0.7 * smoothstep(70, 130, d)).ravel())
        C = mix(C, "#A48B74", (smoothstep(9, 5, np.abs(px - 462 + (py - 350) * -0.07)) * smoothstep(585, 560, py) * 0.5).ravel())                                             # the far post, through the glass
        n, h = px.shape; ix = np.arange(n * h).reshape(n, h); F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); V = P.reshape(-1, 3)
        if np.cross(V[F[60, 1]] - V[F[60, 0]], V[F[60, 2]] - V[F[60, 0]]) @ TOWARD * g < 0:
            F = F[:, ::-1]
        m.tint(k, f"glass{g}", (V, F.tolist()), C, "body", glow="#FFC27A")
    for i in (0, 2):                                                                                      # one-sided, so that no ink runs round them
        for j, (x, y, w) in enumerate(((-0.92, 0.52, 0.17), (-0.92, 0.27, 0.1))):
            c = [(x, y), (x + (1 - y) * 1.5, 0.985), (x + (1 - y - w) * 1.5, 0.985), (x, y + w)]; t = np.linspace(0, 1, 9)[:, None]; E0, E1 = np.array(c[0]) * (1 - t) + np.array(c[1]) * t, np.array(c[3]) * (1 - t) + np.array(c[2]) * t; Q = np.stack([E0, E1], 1); P = L.at(i, Q[..., 0], Q[..., 1], -3); V = P.reshape(-1, 3); F = [[2 * h, 2 * h + 2, 2 * h + 3, 2 * h + 1] for h in range(8)]
            if np.cross(V[2] - V[0], V[3] - V[0]) @ fe.SIDES[i][0] < 0:
                F = [f[::-1] for f in F]
            m.tint(k, f"shine{i}{j}", (V, F), flat(SHINE, len(V)), "body", glow="#FFF0DC")


def add_lantern(k, at):
    L = fe.Lantern(k, "pane", loc(0, 0, FOOT), HIGH, TOP, LOW, "body"); L.frame(16, 15); add_glass(k, at, L)
    box(k, "cornice", [(120, 568), (128, 582), (148, 594), (152, 612), (140, 620)]); box(k, "sill", [(94, 316), (97, 302), (88, 294), (62, 280), (40, 276)]); box(k, "floor", [(80, 322), (81, 326)], lambda P: flat("#5E4A3A", len(P))); box(k, "ceiling", [(118, 562), (118, 570)], lambda P: flat("#2A2420", len(P)))
    V, F = lathe(loc(0, 0, FOOT + 6), UP, [(0, 0), (34 * U, 0), (34 * U, 8 * U), (27 * U, 12 * U), (27 * U, 30 * U), (31 * U, 33 * U), (31 * U, 38 * U), (0, 38 * U)], seg=24); m.tint(k, "burner", (V, F), mix(flat("#4A3C32", len(V)), "#B98A58", smoothstep(30, 40, (V[:, 2] / U - FOOT)) * 0.7), "body", surface="metal")
    z = np.linspace(0, 108, 26); w = c_.around([(0, 141), (8, 126), (24, 113), (46, 103), (70, 86), (90, 60), (103, 28), (108, 2)])(z); X, Y = c_.ring_of(lambda a: tuple(np.sign(g) * np.abs(g) ** (2 / 3.6) for g in (np.cos(a), np.sin(a))), 72); P = loc(X[:, None] * w[None], Y[:, None] * w[None], np.tile(614 + z, (72, 1)))       # the cap
    e = np.minimum(np.abs(X), np.abs(Y))[:, None] * np.ones_like(z)[None]; C = mix(flat(CAP, e.size), CAPLT, (smoothstep(0.74, 0.84, e) * 0.7 + smoothstep(12, 0, z)[None] * 0.8).ravel()); fr.grid(k, "cap", P, C, "body", surface="metal", out=loc(0, 0, 600), closed=True)
    V, F = lathe(loc(0, 0, 716), UP, [(a * U, b * U) for a, b in ((0, -4), (26, -4), (27, 5), (16, 12), (14, 24), (23, 30), (24, 38), (16, 43), (19, 56), (16, 70), (7, 84), (0, 90))], seg=20); m.tint(k, "finial", (V, F), worn(V), "body", surface="metal")
    V, F = lathe(loc(0, 0, 282), -UP, [(a * U, b * U) for a, b in ((0, 0), (46, 0), (42, 10), (33, 28), (27, 46), (25, 60), (15, 64), (0, 64))], seg=22); m.tint(k, "neck", (V, F), worn(V), "body", surface="metal")
    for tag, P in (("a", ((384, 494, 168, 68, -1), (386, 506, 196, 74, 1))), ("b", ((580, 494, 12, 62, 1), (578, 506, -16, 68, -1)))):                             # scrolls on two posts, for a cat's whiskers
        for j, c in enumerate(P):
            curl(k, at, f"scroll{tag}{j}", c, 7.5, "body", t=-10 if tag == "a" else 124, turn=330)
    for j, c in enumerate(((448, 494, 168, 62, -1), (450, 506, 196, 68, 1))):                                                                                  # and one for those behind
        curl(k, at, f"scrollc{j}", c, 7.5, "body", t=-124, turn=330)
    curl(k, at, "neckcurl", (528, 636, -62, 50, 1), 7, "body", t=22, turn=400)


def add_ears(k, at):
    """Two ears of open ironwork: a bar up to a point and down again, two curls within, a curled foot outside."""
    for bone, s, x0, t in (("earL", -1, 420, -8), ("earR", 1, 610, 10)):
        e = lambda L: [(x0 + s * a, b, t) for a, b in L]; outer = spline(at.line(e([(34, 292), (54, 246), (54, 188), (34, 118)])), per=6); inner = spline(at.line(e([(34, 118), (-6, 142), (-34, 172), (-52, 212)])), per=6)
        iron(k, "out" + bone, outer, [10, 12.5, 12, 10], bone, seg=12); iron(k, "in" + bone, inner, [10, 12, 12.5, 11], bone, seg=12); V, F = ell(outer[-1], np.full(3, 11.5 * U), sub=2); m.tint(k, "tip" + bone, (V, F), worn(V), bone, surface="metal")
        a, r = np.linspace(-0.5, 7.6, 26), np.linspace(1, 0, 26) ** 0.8 * 29 + 5; Q = [(x0 + s * 46, 262, t + 4)] + [(x0 + s * (21 + b * math.cos(g)), 190 - b * math.sin(g) * 1.1, t + 4) for g, b in zip(a, r)]; P = spline(at.line(Q), per=3); iron(k, "curla" + bone, P, [9, 8.5, 8, 7], bone, seg=9); V, F = ell(P[-1], np.full(3, 10 * U), sub=2); m.tint(k, "curlk" + bone, (V, F), worn(V), bone, surface="metal")
        curl(k, at, "foot" + bone, (x0 + s * 38, 272, -70 if s > 0 else 250, 40, s), 7.5, bone, t=t, turn=400)


TAIL = [(548, 622, -20), (560, 655, -34), (592, 690, -44), (645, 710, -48), (705, 704, -48), (754, 672, -48), (780, 622, -48), (770, 572, -48), (728, 546, -48), (684, 560, -48), (664, 600, -48), (680, 640, -48), (715, 648, -48), (738, 624, -48), (728, 598, -48), (710, 602, -48)]


def add_tail(k, at):
    P = spline(at.line(TAIL), per=6); iron(k, "tail", P, [17, 17, 17, 16.5, 16, 15.5, 15, 14.5, 14, 13.5, 13, 12, 11, 10, 9.5, 9], "tail", seg=12); V, F = ell(P[-1], np.full(3, 12.5 * U), sub=2); m.tint(k, "tailk", (V, F), worn(V), "tail", surface="metal"); curl(k, at, "tailleaf", (596, 692, 22, 52, 1), 7, "tail", t=-46, turn=400)


def add_leg(k, at):
    """One thin leg set down aslant: a collar, a shaft, and a lion's paw with curls at its ankle."""
    b = "legR"; iron(k, "shaft", spline(at.line([(514, 672, 0), (522, 730, 2), (533, 795, 4), (543, 860, 6)]), per=5), [15, 14.5, 14.5, 17], b, seg=14)
    f = unit(*(TOWARD * 0.94 - RIGHT * 0.34)); s = np.cross(f, UP); o = at(545, 915, 4); p = lambda a, c, h: o + (f * a + s * c + UP * h) * U
    S = [tube([p(0, 0, 62), p(4, 0, 44), p(14, 0, 26)], np.array([17, 21, 23]) * U, seg=14, per=4)] + [tube([p(8, c * 0.6, 24), p(34, c, 15)], np.array([17, 14.5]) * U, seg=12, per=3) for c in (-24, 0, 24)]; P, F = m.melt(k, S, 0.0028, 2); m.tint(k, "paw", (P, F), worn(P), b, surface="metal")
    for i, c in enumerate((-24, 0, 24)):
        V, F = ell(p(47 - abs(c) * 0.2, c * 1.08, 12.5), np.array([13, 13, 12.5]) * U, sub=2); m.tint(k, f"toe{i}", (V, F), mix(worn(V), IRONLT, np.full(len(V), 0.35)), b, surface="metal")
    for i, a in enumerate((0.35, 1.35, -0.75)):
        w = f * math.cos(math.pi * a) * 0.6 + RIGHT * (1 if i == 0 else -1) * (i < 2) - TOWARD * (i == 2); w = unit(*(w * (1, 1, 0))); q = fe.crozier(0, 0, 72, 92, -1, 410, 1.8, n=22); V = at(544, 862, 4) + w * ((q[:, :1] + 10) * U) + UP * ((-q[:, 1:] - 14) * U); iron(k, f"ruff{i}", V, [9, 8, 7], b, seg=9); V, F = ell(V[-1], np.full(3, 9 * U), sub=2); m.tint(k, f"ruffk{i}", (V, F), worn(V), b, surface="metal")


# ==== its flame ====================================================================================================================
STATES = {"Open": (62, 168, "#F4862A", "#FFC23E", 0.0), "Shut": (44, 48, "#D9621C", "#F79A2E", 0.0), "Squeeze": (38, 150, "#F4862A", "#FFC23E", 0.8), "Fierce": (82, 196, "#E4431C", "#FF9A2C", 0.0), "Smile": (70, 118, "#F4862A", "#FFC23E", 0.0)}


def add_flame(k, at, state):
    """The flame, full on both its sides: orange, a yellow heart, a white core, and a wisp come loose from its point."""
    w, h, col, core, lean = STATES[state]; put = lambda L, a, b, up: np.array([at(512 + (p + lean * q * q) * a, 556 - up - q * b, 0) for p, q in L])
    for n, L, a, b, up, c, d, g in (("fire", fe.TONGUES[state], w, h, 0, col, 13, "#FF9A40"), ("heart", fe.HEART, w * 0.64, h * 0.6, 3, core, 21, "#FFD060"), ("white", fe.HEART, w * 0.36, h * 0.34, 5, "#FFF6C8", 27, "#FFF0A0")):
        o = spline([(x, y, 0) for x, y in L], per=3, closed=True)[:, :2]; Q = put(o, a, b, up); z = at(512 + lean * 0.09 * a, 556 - up - 0.3 * b, 0); V, F = c_.pillow(Q, z, TOWARD * d * U, rings=4); m.tint(k, n, (V, F), flat(c, len(V)), "body", glow=g)
    if state in ("Open", "Fierce"):
        Q = np.array([at(x, y, 0) for x, y in spline([(541, 366, 0), (557, 380, 0), (556, 400, 0), (541, 414, 0), (536, 398, 0), (545, 384, 0)], per=4, closed=True)[:, :2]]); V, F = c_.pillow(Q, at(547, 394, 0), TOWARD * 8 * U, rings=2); m.tint(k, "wisp", (V, F), flat(col, len(V)), "body", glow="#FF9A40")


def felinarel(src, out):
    k = Kit(src, coat="metal"); at = AT; add_lantern(k, at); add_ears(k, at); add_tail(k, at); add_leg(k, at); u_.build(k, None); c_.eye_states(k, lambda s: add_flame(k, at, s)); k.export(out)


if __name__ == "__main__":
    felinarel(*args())
