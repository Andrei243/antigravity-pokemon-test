# Racut, the little crayfish (Carpathia No. 10153, Water), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/racut.py -- <the export's Racut.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10153-Racut.jpg) and its brief (CP-dex-3b-river-and-caves-more, "153.
# Racut: a river crayfish"): a small olive-brown crayfish with two claws it can hardly lift, one flung up over its back and
# one held out before it, dark green at the wrist and dark red to their tips; a head shield that runs out to a spike between
# two black eyes on stalks, two orange feelers like feathers, folded mouthparts like a beard; thin bent legs, and a jointed
# tail that curls down and under to its fan. The pebble it stands on is scenery and is left out: it stands on the ground.
#
# The frame of the crayfish is here; racoroi.py takes it through sibling("racut"):
#   sweep    a solid along a line of the picture, its breadth in the picture's plane and its depth its own at every place
#   rings    a tail (or a back) of lapped plates along a line, each stepping over the next
#   teeth    the knobs along a claw's finger, for sweep: a palm runs on into one finger, and the other closes on it
#   leg      a jointed leg
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

s_ = sibling("melcut")
u_, m, mix, flat, noise, c_ = s_.u_, s_.m, s_.mix, s_.flat, s_.noise, s_.c_
TOWARD, RIGHT, UP, Place, brush, stamp = s_.TOWARD, s_.RIGHT, s_.UP, s_.Place, s_.brush, s_.stamp
ACROSS = np.array([1.0, 0, 0])                                                       # the body's own side: it faces -Y


# ==== the crayfish's frame =========================================================================================================
def pairs(w):
    return np.array([(x, x) if np.ndim(x) == 0 else x for x in w], float)


def sweep(k, name, at, pts, wide, deep, tone, bone, n=36, ring=22, sq=2.2, face=TOWARD, bump=None, share=None, surface="shell", round_=(1, 1), P=None, glow=None):
    """
    A solid along pts (px, py, t of the picture, smooth): wide, half its breadth across the line at each (one number, or the
    left and the right of the way it goes), deep, half its depth along face. tone(u, c, s): colours by how far along it
    (0 to 1), across it (-1 its left, 1 its right) and toward face; bump(u, c) swells its edge; round_: how full its ends are.
    """
    X = np.array(at.line(pts) if P is None else P, float); g = len(X); q = np.linspace(0, g - 1, n); per = 24; S = spline(X, per=per); P = np.stack([np.interp(q * per, np.arange(len(S)), S[:, i]) for i in range(3)], 1)
    W = spline([(a, b, d) for (a, b), d in zip(pairs(wide), deep)], per=per); W = np.maximum(np.stack([np.interp(q * per, np.arange(len(W)), W[:, i]) for i in range(3)], 1), 0.8) * at.U; f = np.array(face, float)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(T, f); A /= np.linalg.norm(A, axis=1, keepdims=True); D = np.cross(A, T); th = np.linspace(0, 2 * math.pi, ring, endpoint=False); c, s = np.cos(th), np.sin(th); e = 2 / sq; C, Z = np.sign(c) * np.abs(c) ** e, np.sign(s) * np.abs(s) ** e; u = q / (g - 1)
    R, K = [], []
    def row(i, off, z):
        b = 1.0 if bump is None else 1 + bump(np.full(ring, u[i]), c); w = np.where(c < 0, W[i, 0], W[i, 1]); R.append(P[i] + T[i] * off + (C * w * z * b)[:, None] * A[i] + (Z * W[i, 2] * z)[:, None] * D[i]); K.append(tone(np.full(ring, u[i]), c, s))
    r0, r1 = W[0].min() * round_[0], W[-1].min() * round_[1]; row(0, -r0 * 0.8, 0.45); row(0, -r0 * 0.45, 0.8)
    for i in range(n):
        row(i, 0, 1)
    row(-1, r1 * 0.45, 0.8); row(-1, r1 * 0.8, 0.45); r = len(R); V = np.vstack(R + [[P[0] - T[0] * r0 * 0.95], [P[-1] + T[-1] * r1 * 0.95]]); K = np.vstack(K + [K[0].mean(0)[None], K[-1].mean(0)[None]])
    F = [[i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j] for i in range(r - 1) for j in range(ring)] + [[r * ring, (j + 1) % ring, j] for j in range(ring)] + [[r * ring + 1, (r - 1) * ring + j, (r - 1) * ring + (j + 1) % ring] for j in range(ring)]
    m.tint(k, name, outward((V, F)), K, bone, share=share, surface=surface, **({"glow": glow} if glow else {})); return P, A, D, W


def rings(k, name, at, pts, high, wide, count, tone, bone, low=0.55, lap=0.35, flare=(0.92, 1.08), sq=2.2, face=ACROSS, ring=30, share=None, surface="shell", first=0.0, angle=None, steps=6, lip=0.3):
    """
    Lapped plates over a line that runs from the body to the tail's end, their backs to the left of the way it goes: high and
    wide, half as thick and half as broad at each of pts; low: how far they go under the line, a share of high. tone(i, v, c,
    s): colours by plate, how far along it, over its back (1) and round to its side. angle(c, s) reshapes their section.
    """
    X = np.array(at.line(pts), float); S = spline(X, per=30); H = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, len(high)), high) * at.U; B = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, len(wide)), wide) * at.U; T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = np.array(face, float); N = np.cross(f, T); N /= np.linalg.norm(N, axis=1, keepdims=True); N = -N if N[0] @ UP < 0 else N; L = np.cross(T, N); L = -L if L[0] @ f < 0 else L
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]); th = np.linspace(0, 2 * math.pi, ring, endpoint=False); c, s = np.cos(th), np.sin(th); e = 2 / sq; Cc, Ss = np.sign(c) * np.abs(c) ** e, np.sign(s) * np.abs(s) ** e; out = []
    if angle is not None:
        Cc, Ss = angle(c, s)
    pick = lambda A, z: np.array([np.interp(z, d, A[:, i]) for i in range(3)])
    for i in range(count):
        a, b = d[-1] * (i + first) / count, d[-1] * min((i + 1 + lap) / count, 1.0); V, K = [], []
        for v in [*np.linspace(0, 1, steps), 1.02]:
            z = a + (b - a) * min(v, 1.0); p, t, n_, l = pick(S, z), unit(*pick(T, z)), unit(*pick(N, z)), unit(*pick(L, z)); q = (flare[0] + (flare[1] - flare[0]) * min(v, 1) ** 1.3) * (1.0 if v <= 1 else 1 - lip); h, w = np.interp(z, d, H) * q, np.interp(z, d, B) * q
            V.append(p + (np.where(Cc > 0, h, h * low) * Cc)[:, None] * n_ + (w * Ss)[:, None] * l); K.append(tone(i, np.full(ring, min(v, 1)), c, s))
        R = len(V); K = np.vstack(K + [K[0].mean(0)[None], K[-1].mean(0)[None]]); V = np.vstack(V + [V[0].mean(0)[None], V[-1].mean(0)[None]])
        F = [[r * ring + j, r * ring + (j + 1) % ring, (r + 1) * ring + (j + 1) % ring, (r + 1) * ring + j] for r in range(R - 1) for j in range(ring)] + [[R * ring, (j + 1) % ring, j] for j in range(ring)] + [[R * ring + 1, (R - 1) * ring + j, (R - 1) * ring + (j + 1) % ring] for j in range(ring)]
        m.tint(k, f"{name}{i}", outward((V, F)), K, bone, share=share, surface=surface); out.append((V, F))
    at_ = lambda z, h=1.0, side=0.0: pick(S, z * d[-1]) + unit(*pick(N, z * d[-1])) * np.interp(z * d[-1], d, H) * h + unit(*pick(L, z * d[-1])) * np.interp(z * d[-1], d, B) * side; return out, at_


def teeth(start, end, n, tall, side):
    """The knobs along one edge of a claw's finger."""
    def f(u, c):
        z = np.clip((u - start) / (end - start), 0, 1); return tall * np.abs(np.sin(z * n * math.pi)) ** 0.8 * (np.sign(side) * c > 0.55) * (z > 0) * (z < 1) * (1 - 0.4 * z)
    return f


def leg(k, name, at, pts, r, tones, bone, flat_=0.8, sq=2.2, share=None):
    """A jointed leg: a segment between each two of pts, thickest toward its upper joint, a knuckle at each bend, a claw last."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        last = i == len(pts) - 2; A, B = np.array(a, float), np.array(b, float); w = [r[i], (r[i] * 0.62 + r[i + 1] * 0.5), r[i + 1]] if not last else [r[i], r[i] * 0.72, 1.4]
        def tone(u, c, s, i=i, last=last):
            C = flat(tones[0], len(u)); C = mix(C, tones[1], smoothstep(0.3, 0.0, u) * 0.7); return mix(C, tones[1], smoothstep(0.45, 0.95, u)) if last else C
        sweep(k, f"{name}{i}", at, [A, A * 0.5 + B * 0.5 + np.array([0, -2, 0]), B], w, [x * flat_ for x in w], tone, bone, n=12, ring=12, sq=sq, share=share, round_=(0.9, 0.9 if not last else 1.5))


def feather(k, name, at, pts, r, barbs, long, colour, tip, bone, share=None, lean=0.6):
    """A feeler: a tapering stem with short barbs to one side or both."""
    P = np.array(at.line(pts)); S = spline(P, per=10); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rr = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, len(r)), r) * at.U; Q = [tube(S, rr, seg=8, per=1)]
    for i in range(barbs):
        q = 0.28 + 0.66 * i / max(barbs - 1, 1); j = int(q * (len(S) - 1)); a = unit(*np.cross(T[j], TOWARD))
        for z in (1, -1):
            d = unit(*(T[j] * lean + a * z)); L = long * at.U * (1.1 - 0.6 * q); Q.append(tube([S[j] - d * rr[j] * 0.3, S[j] + d * L * 0.6, S[j] + d * L + T[j] * L * 0.15], np.array([rr[j] * 0.75, rr[j] * 0.6, 0.6 * at.U]), seg=6, per=2))
    V, F = m.join(Q); e = np.linalg.norm(V - S[0], axis=1); m.tint(k, name, (V, F), mix(flat(colour, len(V)), tip, smoothstep(0.4, 1.0, e / e.max())), bone, share=share, surface="shell")


# ==== Racut ========================================================================================================================
OLIVE, OLIVELT, OLIVEDK, OLIVEDP, BROWN, BELLY = "#77653A", "#9C8751", "#56482B", "#352C1C", "#84623C", "#8F8156"
GREEN, GREENLT, RED, REDLT, REDDK, FEELER, FEELERDK, INK = "#46522F", "#64713F", "#70392C", "#8F5340", "#45231C", "#D2803F", "#A85A2C", "#120F0C"
AT = Place(590, 720, 0.00071)
U = AT.U
SPOT = noise(9, 0.5, 0.2)


def claw_tone(turn_, seed, back=1):
    """Green at the wrist and red to the tip, the one lapping into the other in blotches; back: which edge is the claw's back."""
    def f(u, c, s):
        e = u + 0.17 * SPOT(u * 2.2 + seed, c * 0.35 + s * 0.2); C = mix(flat(GREEN, len(u)), GREENLT, smoothstep(0.35, 0.95, c * back) * 0.6 * (1 - u)); C = mix(C, RED, smoothstep(turn_ - 0.03, turn_ + 0.03, e)); C = mix(C, REDLT, smoothstep(0.3, 0.95, c * back) * smoothstep(turn_, turn_ + 0.2, e) * 0.65); return mix(C, REDDK, smoothstep(0.3, 0.95, -c * back) * smoothstep(turn_, turn_ + 0.1, e) * 0.7)
    return f


def limb_tone(u, c, s):
    C = mix(flat(BROWN, len(u)), OLIVELT, smoothstep(0.2, 0.9, s) * 0.35); return mix(C, OLIVEDK, smoothstep(0.75, 1.0, np.abs(u - 0.5) * 2) * 0.6)


def racut(src, out):
    lifts = lambda bone: lambda P: {bone: np.full(len(P), 0.55), "body": np.full(len(P), 0.45)}                      # its claws are heavy: the body carries near half of every swing
    k = Kit(src, coat="shell")
    # the body under its plates, one soft mass
    k.add("trunk", tube(AT.line([(672, 566, -72), (610, 548, 5), (548, 528, 78), (494, 512, 138)]), np.array([54, 74, 74, 52]) * U, seg=24), OLIVE, "body"); k.add("face", ell(AT(480, 484, 158), (46 * U, 46 * U, 48 * U)), BROWN, "head")
    def shield(u, c, s):
        C = mix(flat(OLIVE, len(u)), OLIVELT, smoothstep(0.2, 0.95, c) * 0.85); C = mix(C, OLIVEDK, smoothstep(-0.1, -0.8, c) * 0.75); return mix(C, OLIVEDP, smoothstep(0.10, 0.0, u) * 0.8)
    def head_shield(u, c, s):
        # the groove across it, bowed toward the tail, and the ridge along each side of its spike
        C = shield(u, c, s); q = np.abs(u - 0.47 + 0.16 * np.abs(s) ** 1.5); C = mix(C, OLIVEDP, smoothstep(0.036, 0.016, q) * (c > -0.55) * 0.9); return mix(C, OLIVELT, smoothstep(0.055, 0.035, np.abs(np.abs(s) - 0.62)) * smoothstep(0.55, 0.62, u) * 0.8)
    # the back of the shell, then the head shield over it, that ends in the spike between the eyes
    sweep(k, "back", AT, [(700, 572, -96), (655, 545, -45), (600, 516, 20), (550, 498, 80)], [(66, 68), (80, 80), (82, 86), (70, 76)], [64, 78, 82, 72], shield, "body", face=ACROSS, n=26, ring=34)
    sweep(k, "shield", AT, [(612, 492, 16), (566, 474, 66), (516, 458, 118), (470, 446, 168), (424, 420, 216)], [(60, 66), (66, 80), (50, 66), (26, 36), (4, 4)], [77, 77, 62, 36, 5], head_shield, "head", face=ACROSS, n=84, ring=60)
    # the folded mouthparts, like a beard, and the breastplates between the claws
    beard = lambda u, c, s: mix(mix(flat("#9A7A4E", len(u)), "#B49462", smoothstep(0.2, 0.9, s) * 0.6), OLIVEDK, smoothstep(0.55, 1.0, np.abs(c)) * 0.6)
    for i, L in enumerate(([(486, 478, 204), (504, 512, 210), (490, 562, 206)], [(452, 480, 200), (440, 514, 206), (456, 556, 204)])):
        sweep(k, f"beard{i}", AT, L, [16, 23, 11], [14, 18, 9], beard, "head", n=18, ring=16)
    plate = lambda u, c, s: mix(flat(BELLY, len(u)), OLIVEDK, smoothstep(0.5, 1.0, np.abs(c)) * 0.7)
    sweep(k, "breastN", AT, [(602, 566, 128), (560, 584, 140), (516, 582, 152)], [30, 36, 20], [24, 30, 20], plate, "body", n=16, ring=16); sweep(k, "breastF", AT, [(456, 548, 112), (478, 576, 132), (510, 594, 138)], [24, 28, 18], [20, 26, 18], plate, "body", n=16, ring=16)
    # the tail: six lapped plates that curl down and under, and the fan
    def ringed(i, v, c, s):
        C = mix(flat(OLIVE if i % 2 else BROWN, len(v)), OLIVELT, smoothstep(0.2, 0.95, c) * 0.55); C = mix(C, OLIVEDK, smoothstep(0.35, -0.3, c) * 0.7); return mix(C, OLIVEDP, smoothstep(0.8, 0.98, v) * 0.8)
    rings(k, "tail", AT, [(662, 556, -58), (702, 570, -88), (734, 604, -106), (744, 648, -110), (722, 684, -100)], [70, 64, 55, 46, 36], [66, 64, 58, 50, 40], 6, ringed, "tail", low=0.5)
    for i, (x, y, t) in enumerate(((676, 604, -62), (694, 628, -84), (704, 652, -92))):
        V, F = tube(AT.line([(x, y, t), (x - 22, y + 8, t + 26), (x - 36, y + 22, t + 40)]), np.array([10, 9, 3]) * U, seg=8, per=3); m.tint(k, f"swim{i}", (V, F), flat(FEELERDK, len(V)), "tail", surface="shell")
    fan = lambda u, c, s: mix(mix(flat("#574D2C", len(u)), OLIVELT, smoothstep(0.1, 0.9, s) * 0.45), OLIVEDP, smoothstep(0.7, 1.0, np.abs(c)) * 0.8)
    for i, (a, b, w) in enumerate((((722, 690, -82), (640, 700, -30), 27), ((736, 692, -98), (704, 704, -8), 26), ((716, 690, -118), (628, 694, -98), 24))):
        A, B = np.array(a, float), np.array(b, float); sweep(k, f"fan{i}", AT, [A, A * 0.45 + B * 0.55, B], [12, w, w * 0.6], [9, 12, 8], fan, "tail", n=16, ring=16, face=unit(*(TOWARD * 0.6 + UP * 0.8)))
    # its legs, short of the ground's middle and bent
    near = [((590, 592, 96), (604, 636, 158), (556, 717, 196)), ((622, 598, 62), (646, 648, 112), (620, 717, 146)), ((650, 596, 22), (680, 652, 58), (676, 717, 82))]; far = [((520, 600, 84), (468, 622, 100), (456, 717, 128)), ((540, 606, 40), (496, 640, 34), (498, 717, 52)), ((566, 606, -4), (530, 642, -34), (540, 717, -36))]
    for i, L in enumerate(near):
        leg(k, f"legN{i}", AT, L, (14, 12, 9), (OLIVELT, OLIVEDK), "legR")
    for i, L in enumerate(far):
        leg(k, f"legF{i}", AT, L, (13, 11, 8), (OLIVE, OLIVEDK), "legL")
    # the claw flung up on its near side, and the one held out on the far
    over = lambda L: [(x, y, t - 78 * float(smoothstep(570, 470, y))) for x, y, t in L]                          # carried back over the body as it rises
    sweep(k, "armN0", AT, over([(576, 566, 150), (606, 536, 172), (640, 508, 180)]), [22, 27, 25], [22, 26, 24], limb_tone, "armR", share=lifts("armR"), n=16, ring=18); sweep(k, "armN1", AT, over([(634, 516, 180), (672, 480, 182), (706, 456, 178)]), [23, 33, 30], [22, 31, 28], limb_tone, "armR", share=lifts("armR"), n=16, ring=18); sweep(k, "wristN", AT, over([(698, 466, 178), (716, 440, 176), (718, 418, 174)]), [26, 36, 34], [26, 34, 32], limb_tone, "armR", share=lifts("armR"), n=14, ring=18)
    sweep(k, "clawN", AT, over([(712, 424, 172), (704, 362, 168), (690, 298, 164), (632, 236, 160), (546, 222, 156)]), [(34, 38), (72, 62), (44, 60), (26, 34), (3, 3)], [32, 48, 40, 26, 4], claw_tone(0.40, 0.0), "armR", share=lifts("armR"), n=54, ring=26, bump=teeth(0.55, 0.96, 4, 0.55, -1))
    sweep(k, "thumbN", AT, over([(652, 366, 176), (606, 352, 180), (566, 322, 176), (548, 274, 170)]), [(26, 24), (28, 31), (18, 21), (3, 3)], [26, 28, 18, 4], claw_tone(0.2, 0.6, back=-1), "armR", share=lifts("armR"), n=34, ring=20, bump=teeth(0.35, 0.96, 3, 0.45, 1))
    far_ = lambda L: [(426 + (x - 360) * 0.84, 520 + (y - 520) * 0.95, t - 6) for x, y, t in L]                                                       # held a little nearer the body than drawn, for the cell
    sweep(k, "armF0", AT, [(484, 568, 104), (462, 562, 124), (446, 550, 142)], [21, 26, 25], [21, 25, 24], limb_tone, "armL", share=lifts("armL"), n=16, ring=18); sweep(k, "armF1", AT, far_([(418, 548, 154), (386, 534, 172), (362, 524, 184)]), [25, 34, 32], [24, 32, 30], limb_tone, "armL", share=lifts("armL"), n=16, ring=18)
    sweep(k, "clawF", AT, far_([(360, 520, 186), (300, 504, 194), (244, 462, 200), (206, 402, 204), (202, 338, 206)]), [(40, 42), (52, 74), (50, 46), (32, 26), (3, 3)], [32, 48, 40, 26, 4], claw_tone(0.42, 1.3, back=-1), "armL", share=lifts("armL"), n=54, ring=26, bump=teeth(0.55, 0.96, 4, 0.55, 1))
    sweep(k, "thumbF", AT, far_([(318, 446, 200), (292, 396, 204), (260, 362, 206), (222, 350, 206)]), [(24, 26), (31, 29), (21, 19), (3, 3)], [26, 28, 18, 4], claw_tone(0.2, 2.1), "armL", share=lifts("armL"), n=34, ring=20, bump=teeth(0.35, 0.96, 3, 0.45, -1))
    # feelers, and the eyes on their stalks
    feather(k, "feelerN", AT, [(454, 448, 212), (420, 424, 232), (398, 384, 236), (394, 334, 232)], [7, 6, 4.6, 2.2], 6, 24, FEELER, FEELERDK, "head"); feather(k, "feelerF", AT, [(444, 454, 204), (396, 438, 226), (362, 408, 232), (338, 364, 230)], [7, 6, 4.6, 2.2], 6, 24, FEELER, FEELERDK, "head")
    E = [((520, 368, 164), (516, 420, 150), 1), ((436, 372, 164), (450, 424, 150), -1)]; balls = []
    for i, (e, r, s) in enumerate(E):
        k.add(f"stalk{i}", tube([AT(*r), AT(e[0], e[1] + 14, e[2])], np.array([13, 11]) * U, seg=14), OLIVEDK, "head"); c = AT(*e); V, F = ell((0, 0, 0), (21 * U, 21 * U, 21 * U)); k.add(f"ball{i}", outward((V + c, F)), INK, "head", fuse=False, surface="shell"); balls.append((c, 21 * U, TOWARD * 0.95 - RIGHT * 0.25, "head", s))

    def skin(P, C):
        px, py, t = AT.back(P); return mix(C, OLIVEDK, smoothstep(560, 610, py) * 0.5)
    m.build(k, skin, voxel=0.0036, smooth=3, band=0.005, wband=0.03)
    s_.globes(k, balls, bead_eye, OLIVE, INK, wide=72, line=0.17)
    k.export(out)


def bead_eye(u, v):
    """A black bead with a glint."""
    C = np.tile(srgb(INK), (len(u), 1)); C[((u + 0.24) / 0.32) ** 2 + ((v - 0.22) / 0.36) ** 2 < 1] = (1, 1, 1); C[((u - 0.1) / 0.62) ** 2 + ((v + 0.55) / 0.2) ** 2 < 1] = srgb("#4A4436"); return C


if __name__ == "__main__":
    racut(*args())
