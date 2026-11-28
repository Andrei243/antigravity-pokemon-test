# Bronzor-Carpathia (plan 46's Carpathian Bronzor, the Dacian disc) on the skeleton and clips of the game's own export
# of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bronzorcarpathia.py -- <the export's Bronzor-Carpathia.glb> <out.glb>
#
# Bronzor's own body, copied from bronzor.py (which builds as it is read, so it can't be imported): the same disc,
# rim, low domed boss, six round knobs, back leaves and eye places. What the form changes, from its picture and brief
# (docs/plans/decisions/CP-dex-5-forms.md, "269. Carpathian Bronzor"): weathered green-patinated bronze in place of
# the teal, mottled with copper rust and paler verdigris; the face carved with a sun: a ring of rays round the boss's
# edge pointing out to the rim, a second ring on the boss, short rays round a larger central knob, every groove filled
# with pale stone dust; two small gold eyes either side of the knob. The back carries the rays round between the
# leaves. The picture's three rings of hairline rays are cut to two bold rings and six short rays.
#
# The palette and the marks are module-level helpers, so that Bronzong-Carpathia takes them through
# sibling("bronzorcarpathia") and the two read as one family; the build is under __main__.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, eye_look, args

# --- the line's palette: sampled from the two pictures --------------------------------------------------------------
PATINA, PATINA_LIGHT, PATINA_DARK = "#52957F", "#79B59B", "#3F7A67"   # the bronze's green, its pale verdigris, its shade
LINE = "#2A4F43"                                                       # carved lines, rims
RUST = "#A56A45"                                                       # copper showing through
DUST = "#BDB89A"                                                       # stone dust in the grooves
STONE, STONE_DARK = "#5E625E", "#45494A"                               # andesite (Bronzong's lip, ends, knobs)
GOLD, GOLD_SHADE, GOLD_RIM, GOLD_GLINT = "#F0C232", "#C8901E", "#2A2A1E", "#FFF4C8"
E_ = 0.0025                                                            # a crisp paint's edge


def mottle(P, scale=1.0):
    """A fixed noise of sines over the surface (no random numbers: the same bytes every build), about -4..4."""
    x, y, z = P[:, 0] * scale, P[:, 1] * scale, P[:, 2] * scale
    return (np.sin(23 * x + 1.7) + np.sin(29 * z + 0.4) + np.sin(17 * (x + z) + 2.1 + 9 * y)
            + np.sin(31 * (x - 0.6 * z) + 0.8 + 11 * y))


def weathered(k, where, scale=1.0, keep_off=None):
    """Copper rust in blotches and paler verdigris in others over the surface where(P) holds; keep_off(P) is 1 where
    nothing may be laid (under the eyes, whose lid colour must match the paint beneath them)."""
    def m(sign, level):
        def f(P):
            n = mottle(P, scale) * sign
            v = inside(level - n, 0.15) * where(P)
            return v if keep_off is None else v * (1 - keep_off(P))
        return f
    k.paint(m(1, 1.95), RUST)
    k.paint(m(-1, 2.1), PATINA_LIGHT)


def spike(across, along, length, halfw, e=E_):
    """A ray tapering to its tip: along runs 0 at its base to 1 at its tip, across is the distance from its axis."""
    t = along
    return (inside(np.abs(across) - halfw * np.clip(1 - t, 0, 1), e)
            * inside(np.abs(t - 0.5) * length - length / 2, e))


def ray_ring(rad, ang, r0, r1, n, halfw, phase=0.0, skip=()):
    """A ring of n rays pointing outward from radius r0 to r1 in a plane (rad, ang the points' polar place); rays
    within 1 degree of an angle in skip are left out."""
    step = 2 * math.pi / n
    kk = np.round((ang - phase) / step)
    d = ang - phase - kk * step
    m = spike(d * rad, (rad - r0) / (r1 - r0), abs(r1 - r0), halfw)
    for a in skip:
        ka = round((math.radians(a) - phase) / step)
        m = m * (1 - (np.mod(kk - ka, n) == 0))
    return m


def gold_eye(round_=False):
    """The line's gold eye: a dark outline, a deeper gold below, a glint; Bronzor's keeps a short slit of ochre."""
    G, GS, GR, GG = srgb(GOLD), srgb(GOLD_SHADE), srgb(GOLD_RIM), srgb(GOLD_GLINT)
    def eye(u, v):
        c = np.tile(G, (len(u), 1))
        c[(v < -0.25) & (u * u + v * v > 0.25)] = GS
        if not round_:
            c[((u + 0.05) / 0.12) ** 2 + ((v + 0.05) / 0.42) ** 2 < 1] = srgb("#8A5E12")
        c[u * u + v * v > 0.74] = GR
        c[((u - 0.3) / 0.15) ** 2 + ((v - 0.4) / 0.15) ** 2 < 1] = GG
        return c
    return eye


def bronzor(src, out):
    k = Kit(src, coat="metal")

    RIM, FACE, BOSS, KNOB = PATINA, PATINA_DARK, "#4A8773", "#53917B"
    C = np.array([0.0, 0.0, 0.378])            # the disc's middle, on the body bone (Bronzor's)
    RD = 0.25                                  # the disc's radius

    def disc(V):
        V = V.copy()
        V[:, 1] = np.sign(V[:, 1]) * np.abs(V[:, 1]) ** 0.55
        return V

    # The disc and its rim (Bronzor's)
    k.add("disc", ell(C, (RD, 0.048, RD), deform=disc), RIM, "body")
    th = np.linspace(0, 2 * math.pi, 73)
    th = np.concatenate([th, th[1:4]])
    rr = 0.24 + 0 * th
    ring = np.stack([rr * np.cos(th), np.full_like(th, -0.012), rr * np.sin(th)], axis=1) + C
    k.add("rim", tube(ring, np.full(len(ring), 0.036), seg=14, per=3), RIM, "body")

    # The boss, low and domed (Bronzor's), and the sun's knob in its middle, larger than Bronzor's nose
    k.add("boss", ell(C + (0, -0.026, 0), (0.17, 0.042, 0.17)), BOSS, "body")
    k.add("knob", ell(C + (0, -0.074, 0), (0.054, 0.05, 0.054)), BOSS, "body")

    def rad(P):
        return np.sqrt((P[:, 0] - C[0]) ** 2 + (P[:, 2] - C[2]) ** 2)

    def ang(P):
        return np.arctan2(P[:, 2] - C[2], P[:, 0] - C[0])

    front = lambda P: P[:, 1] < -0.03
    back = lambda P: P[:, 1] > 0.03

    # under the eyes: nothing laid there but the face's own colour
    EYES = [C + np.array([s * 0.104, -0.06, 0.004]) for s in (1, -1)]
    def eyezone(P):
        m = np.zeros(len(P))
        for e in EYES:
            d = np.sqrt(((P[:, 0] - e[0]) / 0.05) ** 2 + ((P[:, 2] - e[2]) / 0.066) ** 2)
            m = np.maximum(m, inside(d - 1, 0.05))
        return m * front(P)

    # the face inside the rim darker; the boss its own shade
    k.paint(lambda P: inside(rad(P) - 0.2, E_) * front(P), FACE)
    k.paint(lambda P: inside(rad(P) - 0.168, E_) * (P[:, 1] < -0.04), BOSS)
    # the patina, weathered all over the disc and rim, front and back (not under the eyes)
    weathered(k, lambda P: np.ones(len(P)), scale=1.7,
              keep_off=lambda P: np.maximum(eyezone(P), inside(rad(P) - 0.08, 0.01) * back(P)))
    # the sun: outer rays from the boss's edge to the rim, inner rays on the boss, short rays round the knob
    k.paint(lambda P: ray_ring(rad(P), ang(P), 0.168, 0.232, 16, 0.017) * front(P), DUST)
    k.paint(lambda P: ray_ring(rad(P), ang(P), 0.11, 0.163, 12, 0.0145, skip=(0, 180)) * (P[:, 1] < -0.04), DUST)
    k.paint(lambda P: ray_ring(rad(P), ang(P), 0.06, 0.092, 8, 0.011, phase=math.radians(45), skip=(0, 180))
            * (P[:, 1] < -0.04), DUST)
    # the carved circles, dust in a groove: the boss's edge and the line round the knob's rays
    k.paint(lambda P: inside(np.abs(rad(P) - 0.168) - 0.004, E_) * (P[:, 1] < -0.035), DUST)
    k.paint(lambda P: inside(np.abs(rad(P) - 0.108) - 0.0035, E_) * (P[:, 1] < -0.04) * (1 - eyezone(P)), DUST)
    # a dark groove where the face meets the rim
    k.paint(lambda P: inside(np.abs(rad(P) - 0.203) - 0.003, E_) * front(P), LINE)

    # The back (Bronzor's middle disc and six leaves), with the sun's rays carried round between the leaves
    k.add("backmid", ell(C + (0, 0.046, 0), (0.052, 0.02, 0.052)), PATINA_DARK, "body")
    for i in range(6):
        a = math.radians(60 * i)
        d = np.array([math.cos(a), 0, math.sin(a)])
        m = C + d * 0.125 + (0, 0.044, 0)
        k.add(f"backleaf{i}", ell(m, (0.066, 0.02, 0.026), rot=(0, -math.degrees(a), 0),
                                  deform=lambda V: V * (1 - 0.55 * np.clip(np.abs(V[:, :1]), 0, 1) ** 2)),
              PATINA_DARK, "body")
    k.paint(lambda P: ray_ring(rad(P), ang(P), 0.15, 0.22, 6, 0.017, phase=math.radians(30)) * back(P), DUST)
    k.paint(lambda P: inside(np.abs(rad(P) - 0.2) - 0.0035, E_) * (P[:, 1] > 0.035), LINE)

    # The six knobs on the rim (Bronzor's), loose and crisp, in the bronze's green
    for i in range(6):
        a = math.radians(90 + 60 * i)
        p = C + 0.272 * np.array([math.cos(a), 0, math.sin(a)]) + (0, -0.004, 0)
        k.add(f"knob{i}", ell(p, (0.05, 0.05, 0.05)), KNOB, "body", fuse=False, surface="metal")

    # The eyes: small gold ovals, upright, a dark outline and a short ochre slit, either side of the knob
    LID, INK = srgb(BOSS), srgb(DUST)
    def eyes(state):
        for s in (1, -1):
            e = C + np.array([s * 0.104, -0.06, 0.004])
            n = unit(s * 0.18, -1, 0)
            look = eye_look(state, gold_eye(), LID, INK, line=0.16)
            lk = look if s > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
            k.decal(e, n, (0.033, 0.05), lk, eps=0.003, rings=20, segs=56)

    k.build(voxel=0.005, smooth=3)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    bronzor(*args())
