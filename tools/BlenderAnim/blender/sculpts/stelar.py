# Stelar sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stelar.py -- <the export's Stelar.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10227-Stelar.jpg) and brief (CP-dex-4b-towns-more.md,
# "227. Stelar: a carollers' star"): Steluta grown into the great star the carollers carry. Its layers are Steluta's
# (a crimson pentagram in front, five silver points between, ten small points at the back) with every crimson point
# edged in gold (a gold point a size larger behind each), an inner gold-edged crimson star round the window and a
# gold bead at each front tip. The window is larger and burns deep: golden in the middle, orange at its edge, a
# faceted line of darker orange round it, its rim glowing gold. Its face sings: the eyes shut in happy arcs (the
# picture's; the old sculptor's closed eyes too), the mouth open, dark red with a pink tongue. Under the star a pole
# wound with gold and crimson in a spiral, ribbon tied round its top with tails of crimson, white and gold, a crimson
# tie lower down with a silver charm; streamers of crimson, white and gold hang from the side points and the lower
# points have tassels. Drawn spinning with its streamers flying and sparks and flames round it: the streamers hang at
# rest, the sparks are dropped.
# Grown from Steluta through sibling("steluta"): its points, window, ribbons, tassels and stick.
#
# Skeleton: root, body (0, 0, 1.05), ribbons (0, 0, 0.826), streamerL (-0.504, 0, 1.05), streamerR (0.504, 0, 1.05).
# The star, the pole and the tassels on body, the tie's tails on ribbons, each side's streamers on its streamer bone.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, eye_look, args, sibling, hull

st = sibling("steluta")

GOLD, GOLD_DK = "#D8A640", "#A87A28"
RED, SILVER, PAPER, RED_DK = st.RED, st.SILVER, st.PAPER, st.RED_DK
CANDLE, CANDLE_MID, CANDLE_EDGE, FACET = "#FFE7A0", "#FFC65A", "#F2902A", "#D8741E"
RIM, RIM_GLOW = "#F0C050", "#F0A020"
INK, MOUTH, TONGUE = "#4A2214", "#6A1A1E", "#EC7A80"

CZ = 1.08
HUB = dict(R=0.178, D=0.05, Y=-0.03)
FRONT = dict(L=0.44, w=0.105, r0=0.11, hf=0.065, hb=0.045, y=-0.01)
INNER = dict(L=0.27, w=0.07, r0=0.1, hf=0.05, hb=0.03, y=-0.02)
MID = dict(L=0.37, w=0.09, r0=0.11, hf=0.055, hb=0.04, y=0.014)
BACK = dict(L=0.31, w=0.06, r0=0.11, hf=0.04, hb=0.035, y=0.036)
EYE = dict(x=0.066, dz=0.022, half=(0.036, 0.03))
MOUTH_AT = dict(dz=-0.06, half=(0.036, 0.032))


def edged(k, name, c, ang, spec, col, edge, grow=0.032):
    """A crimson point with a gold point a size larger just behind it, which shows as its gold edge."""
    tip = st.point(k, name, c, ang, col=col, **spec)
    g = dict(spec); g["y"] = spec["y"] + 0.007; g["hf"] = spec["hf"] * 0.8; g["hb"] = spec["hb"] * 0.45
    st.point(k, name + "gold", c, ang, col=edge, grow=grow, **g)
    return tip


def arc_eye(state, lid, ink):
    """Eyes always shut in song: Open and Smile happy arcs, the others from eye_look, Fierce a slanted line."""
    def happy(u, v):
        c = np.tile(lid, (len(u), 1))
        c[(np.abs(u) < 0.86) & (np.abs(v - (-0.38 + 0.78 * (1 - u * u))) < 0.24)] = ink
        return c
    if state in ("Open", "Smile"):
        return happy
    if state == "Fierce":
        def fierce(u, v):
            c = np.tile(lid, (len(u), 1))
            c[(np.abs(u) < 0.86) & (np.abs(v - (-0.05 + 0.42 * u)) < 0.22)] = ink
            return c
        return fierce
    return eye_look(state, happy, lid, ink, line=0.22)


def singing(ground):
    """The open mouth: dark red, a pink tongue in its lower half."""
    m, t = srgb(MOUTH), srgb(TONGUE)
    def look(u, v):
        c = np.tile(m, (len(u), 1))
        c[(u / 0.62) ** 2 + ((v + 0.62) / 0.5) ** 2 < 1] = t
        return c
    return look


def streamer(k, name, at, cols, lengths, bone, side):
    """Ribbons hanging from a point's tip, waving a little outward, a gold tassel at each end."""
    at = np.array(at, float)
    n = unit(0.35, -0.94, 0)
    for j, (col, L) in enumerate(zip(cols, lengths)):
        dx = side * (0.02 + 0.035 * j)
        a = at + [side * 0.01 * j, -0.004 * j, -0.01]
        pts = [a, a + [dx * 0.6, 0, -L * 0.3], a + [dx * 0.3 + side * 0.03, -0.006, -L * 0.62], a + [dx + side * 0.01, -0.004, -L]]
        k.add(f"{name}{j}", st.strip(pts, 0.024, n), col, bone, fuse=False, surface="cloth")
        end = pts[-1]
        k.add(f"{name}{j}knot", ell(end + [0, 0, -0.012], (0.016, 0.016, 0.016), sub=3), GOLD, bone, fuse=False, surface="cloth")
        k.add(f"{name}{j}tassel", hull([end + [0, 0, -0.02], end + [0.022, 0, -0.07], end + [-0.022, 0, -0.07],
                                        end + [0, 0.012, -0.07], end + [0, -0.012, -0.07]]), GOLD, bone, fuse=False, surface="cloth")


def stelar(src, dest):
    k = Kit(src, coat="cloth")
    c = (0, 0, CZ)

    # The window, deeper and golder than Steluta's, a facet line round its middle
    hc = st.window(k, c, HUB, RIM, RIM_GLOW, CANDLE, CANDLE_MID, CANDLE_EDGE, RED_DK, rim_w=0.024)
    front = lambda P: inside(P[:, 1] - HUB["Y"], 0.003)
    k.paint(lambda P: front(P) * inside(st.hub_q(P, hc, HUB["R"]) - 0.5, 0.02), CANDLE, on=["hub"])
    k.paint(lambda P: front(P) * inside(np.abs(st.hub_q(P, hc, HUB["R"]) - 0.7) - 0.03, 0.006), FACET, on=["hub"])
    front_y = HUB["Y"] - HUB["D"]

    # The points: the pentagram edged in gold with gold beads at its tips, an inner edged star, silver, the back
    tips = {}
    for i in range(5):
        a = 90 + 72 * i
        tips[a % 360] = edged(k, f"front{i}", c, a, FRONT, RED, GOLD)
        edged(k, f"inner{i}", c, a + 36, INNER, RED, GOLD, grow=0.022)
        st.point(k, f"mid{i}", c, a + 36, col=SILVER, **MID)
        k.add(f"bead{i}", ell(tips[a % 360] + np.array([0, -0.004, 0]), (0.02, 0.02, 0.02), sub=3), GOLD, "body", fuse=False,
              surface="cloth")
    for i in range(10):
        st.point(k, f"back{i}", c, 108 + 36 * i, col=[GOLD, SILVER, RED][i % 3], **BACK)

    # The pole: a thick crooked staff wound with gold and crimson; ribbon round its top, a crimson tie lower down
    st.stick(k, CZ - 0.11, 0.173, 0.034, 0.36)
    zt, zb = 0.82, 0.3
    def helix(phase):
        def m(P):
            a = np.arctan2(P[:, 1] - 0.004, P[:, 0])
            w = np.sin((a - phase - P[:, 2] * 22.0) / 2)
            return inside(np.abs(w) - 0.28, 0.03) * inside(P[:, 2] - zt, 0.004) * inside(zb - P[:, 2], 0.004)
        return m
    k.paint(helix(0.0), GOLD, on=["stick"])
    k.paint(helix(math.pi), RED, on=["stick"])
    st.tie(k, 0.88, 0.034, [GOLD, PAPER, RED], RED)
    k.add("lowtie", st.ring_band((0, 0.004, 0.5), (0, 0, 1), 0.039, 0.03, thick=0.01), RED, "body", fuse=False, surface="cloth")
    # A silver charm hanging against the pole's front from the low tie
    k.add("charm", hull([(-0.018, -0.036, 0.49), (-0.042, -0.042, 0.445), (-0.018, -0.044, 0.4), (0.006, -0.042, 0.445),
                         (-0.018, -0.056, 0.445), (-0.018, -0.03, 0.445)]), SILVER, "body", fuse=False, surface="metal")
    n = unit(0.35, -0.94, 0)
    for i, (dx, col, L, sway) in enumerate([(-0.03, RED, 0.24, -0.06), (-0.014, PAPER, 0.28, -0.025),
                                            (0.002, GOLD, 0.22, 0.0), (0.017, RED, 0.26, 0.03), (0.031, PAPER, 0.23, 0.065)]):
        top = np.array([dx, -0.045, 0.855])
        pts = [top, top + [sway * 0.4, -0.006, -L * 0.45], top + [sway, -0.002, -L]]
        k.add(f"tail{i}", st.strip(pts, 0.023, n), col, "ribbons", fuse=False, surface="cloth")

    # Tassels at the two lower points, streamers from the two side points
    for ang in (234, 306):
        st.tassel(k, f"tassel{ang}", tips[ang], 0.022, [RED, PAPER, GOLD], "body", knot_col=GOLD, hang=0.11)
    streamer(k, "streamR", tips[18], [RED, PAPER, GOLD], [0.42, 0.5, 0.36], "streamerR", 1)
    streamer(k, "streamL", tips[162], [GOLD, PAPER, RED], [0.38, 0.5, 0.42], "streamerL", -1)

    k.decal((0, front_y, CZ + MOUTH_AT["dz"]), (0, -1, 0.05), MOUTH_AT["half"], singing(srgb(CANDLE)),
            outline=st.polygon([(1, 0.55), (0.6, 1), (-0.6, 1), (-1, 0.55), (-0.78, -0.35), (-0.36, -0.92),
                                (0.36, -0.92), (0.78, -0.35)]), eps=0.0025, rings=18, segs=64)

    k.build(voxel=0.0055, smooth=3, band=0.008, wband=0.04)
    st.board(k.ob)

    def eyes(state):
        for s in (1, -1):
            f = arc_eye(state, srgb(CANDLE), srgb(INK))
            lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal((s * EYE["x"], front_y, CZ + EYE["dz"]), unit(s * 0.1, -1, 0.04), EYE["half"], lk,
                    eps=0.0025, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(dest)


if __name__ == "__main__":
    stelar(*args())
