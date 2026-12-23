# Stupara (Carpathia No. 10036), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stupara.py -- <the export's Stupara.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10036-Stupara.jpg) and its brief (CP-dex-1b, "36. Stupara: the hive
# queen"): a bee queen whose belly is a skep, the old round village hive of coiled straw, with its small door and honey
# running from its lower coils. Above it a slim furred waist banded gold and amber, a deep collar of cream fur drawn to a
# point on the breast, a small proud face with long-lashed brown eyes, a crown of pale wax, two curled feelers; six slender
# dark arms, the first pair folded at the breast, the second held low, the third laid down over the hive; three pairs of
# wide veined wings; two workers in attendance.
#
# Laid out on its picture by chirpet.py's Page.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

ch = sibling("chirpet")
Page, Frame, mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.Page, ch.Frame, ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

FUR, FURD, AMBER, RUFF, RUFFD, ARM, ARMD, ARML = "#F6CC5E", "#DDA23E", "#D9851F", "#F5EAD0", "#D9C39A", "#5A3A27", "#3A2317", "#7A553A"
STRAW, STRAWD, STRAWL, SEAM, DOOR, HONEY, HONEYL, HONEYD = "#DFAE4C", "#B57F2E", "#F4D27A", "#7A4E1E", "#2E1A10", "#F5A41F", "#FFD978", "#C9750F"
WAX, WAXD, GEM, WING, VEIN, LEAD, IRIS, IRISL, INK = "#FBE6C4", "#DDB98E", "#C98F55", "#EAE4D5", "#7A6656", "#6B5547", "#4E2A1A", "#8A5535", "#26130C"
HIVE = (((497, 486), (590, 880)), [(0.0, 70), (0.08, 104), (0.2, 142), (0.34, 170), (0.48, 184), (0.6, 186), (0.72, 176), (0.84, 146), (0.93, 108), (1.0, 62)])     # its line, and half its width along it
COILS = 9


class Hive:
    """The skep: nine coils of straw about a leaning line; where(px, py) gives how far behind the picture its near face lies."""

    def __init__(self, g):
        self.g = g; self.a, self.b = np.array(HIVE[0][0], float), np.array(HIVE[0][1], float); self.D = (self.b - self.a) / np.linalg.norm(self.b - self.a); self.L = np.linalg.norm(self.b - self.a)
        q = spline([(t, r, 0) for t, r in HIVE[1]], n=121); self.t, self.r = q[:, 0], q[:, 1]; self.d = 34

    def on(self, x, y):
        q = np.stack([np.asarray(x, float), np.asarray(y, float)], -1) - self.a; t = q @ self.D / self.L; return t, q @ np.array((self.D[1], -self.D[0]))

    def where(self, x, y, lift=0.0, back=False):
        t, s = self.on(x, y); R = np.interp(t, self.t, self.r) + lift; e = np.sqrt(np.maximum(R * R - s * s, (0.12 * R) ** 2)) * 0.96; return self.d + (e if back else -e)

    def build(self):
        g = self.g; n = COILS * 9 + 1; t = np.linspace(0, 1, n); f = (t * COILS) % 1; r = np.interp(t, self.t, self.r) * (0.952 + 0.062 * np.sin(np.pi * f) ** 0.55); P = self.a + self.D * (t * self.L)[:, None]; A = np.array((self.D[1], -self.D[0]))
        nv = 140; th = np.linspace(0, 2 * math.pi, nv, endpoint=False); O = np.array([g.at(x, y, self.d) for x, y in P]); X = R_ * A[0] - np.array((0, 0, 1.0)) * A[1]
        V = (O[:, None] + g.U * r[:, None, None] * (np.cos(th)[None, :, None] * X + np.sin(th)[None, :, None] * 0.96 * B_)).reshape(-1, 3); V = np.vstack([V, O[0], O[-1]])
        F = [[i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j] for i in range(n - 1) for j in range(nv)] + [[n * nv, (j + 1) % nv, j] for j in range(nv)] + [[n * nv + 1, (n - 1) * nv + j, (n - 1) * nv + (j + 1) % nv] for j in range(nv)]
        tt, a = np.repeat(t, nv), np.tile(th, n); i = np.minimum((tt * COILS).astype(int), COILS - 1); u = tt * COILS - i; c = tone(STRAW, n * nv); R = np.interp(tt, self.t, self.r)
        c = mix(c, STRAWL, 0.75 * smoothstep(0.62, 0.3, u) * smoothstep(0.02, 0.22, u)); c = mix(c, STRAWD, 0.7 * smoothstep(0.55, 0.92, u)); turns = np.round(np.interp(i / COILS, self.t, self.r) * 2 * math.pi / 52)
        w = np.abs(((a / (2 * math.pi) * turns + 0.42 * u + 0.37 * i) % 1) - 0.5); c = mix(c, STRAWD, 0.85 * inside(w - 0.075, 0.05) * smoothstep(0.08, 0.2, u) * smoothstep(0.95, 0.8, u)); c = mix(c, SEAM, inside(np.minimum(u, 1 - u) - 0.055, 0.05))     # the withy that binds each coil, slantwise
        x, y, d = g.on(V[:-2]); near = d < self.d

        for P_ in POOLS:                                                       # the honey that has run over the coils, before and behind
            m = within(x, y, P_, 2.2); c = mix(c, HONEY, m); c = mix(c, HONEYL, m * 0.9 * within(x, y + 0.0, [(p, q + 7) for p, q in P_], 2.0) * smoothstep(0.5, 0.2, u))
        tint(g.k, "hive", outward((V, F)), np.vstack([c, c[:1], c[-1:]]), "body", surface="skin")
        for n_, O_, c_, l in (("sill", [(444, 786), (445, 750), (457, 728), (479, 720), (499, 731), (511, 756), (514, 788)], STRAWD, 5), ("door", [(453, 780), (454, 753), (464, 737), (479, 730), (493, 740), (502, 760), (505, 782)], DOOR, 9)):
            g.vane(n_, O_, ((445, 756), (513, 758)), lambda x, y, l=l: self.where(x, y, l), lambda x, y, e, c_=c_: tone(c_, len(x)), "body", nu=24, nv=16, thick=9, fit=False, surface="shell")


POOLS = ([(380, 742), (420, 760), (470, 786), (452, 800), (428, 792), (414, 806), (396, 792), (384, 778)], [(560, 806), (610, 792), (660, 770), (704, 742), (738, 704), (744, 742), (722, 782), (690, 800), (660, 798), (634, 822), (606, 830), (580, 818)],
         [(556, 862), (600, 860), (650, 846), (668, 852), (642, 872), (600, 882), (570, 880)])
DRIPS = (((414, 786), 74, 11, False), ((391, 768), 30, 8, False), ((612, 816), 44, 11, False), ((704, 782), 84, 12, False), ((628, 868), 78, 13, False), ((576, 872), 32, 9, False), ((512, 806), 58, 11, True), ((664, 782), 70, 11, True), ((590, 858), 60, 11, True))


def honey(g, h):
    for i, ((x, y), L, w, back) in enumerate(DRIPS):
        d = h.where(x, y, 1.0, back); s = 1 if back else -1; q = [(x, y - 12, d - s * 3, w * 0.9), (x, y + L * 0.2, h.where(x, min(y + L * 0.2, 868), 4, back), w * 0.74), (x, y + L * 0.55, h.where(x, min(y + L * 0.5, 868), 6, back), w * 0.6), (x, y + L * 0.84, h.where(x, min(y + L * 0.6, 868), 7, back), w * 1.0), (x, y + L, h.where(x, min(y + L * 0.6, 868), 7, back), w * 0.72)]
        def look(j, V, x=x, y=y, L=L, w=w):
            a, b, _ = g.on(V); c = mix(tone(HONEY, len(V)), HONEYD, 0.6 * smoothstep(0.1, 0.8, (a - x) / w)); return mix(c, HONEYL, inside(np.hypot((a - x + w * 0.4) / (w * 0.3), (b - y - L * 0.8) / (w * 0.9)) - 1, 0.3))
        g.rod(f"drip{i}", q, look, "body", seg=12, per=5, soft=2, surface="glass")


def tuft(g, name, x, y, d, a, L, w, colour, bone):
    """A point of fur one with the skin: its root at the picture's x, y, its way a degrees up from the picture's right."""
    a = math.radians(a); u, v = math.cos(a), -math.sin(a); g.rod(name, [(x - u * L * 0.35, y - v * L * 0.35, d, w), (x + u * L * 0.25, y + v * L * 0.25, d, w * 0.85), (x + u * L * 0.7, y + v * L * 0.7 + 1, d, w * 0.45), (x + u * L, y + v * L + 3, d, w * 0.12)], colour, bone, seg=8, per=3, fuse=True)


WINGS = (("R1", [(570, 344), (600, 302), (660, 246), (740, 192), (820, 162), (888, 156), (915, 176), (912, 216), (880, 264), (820, 304), (750, 328), (680, 346), (620, 364), (582, 376)], ((568, 360), (914, 170)), 20, -0.16, 0.85,
          ([(580, 352), (680, 290), (790, 226), (908, 190)], [(640, 316), (730, 296), (820, 290), (868, 268)], [(730, 262), (760, 240), (800, 172)], [(730, 262), (762, 292), (770, 320)], [(820, 212), (846, 246), (880, 250)]), [(572, 342), (600, 300), (660, 245), (740, 191), (820, 161)]),
         ("R2", [(568, 386), (640, 355), (720, 336), (800, 328), (832, 336), (825, 361), (790, 388), (740, 405), (680, 415), (610, 411)], ((566, 394), (832, 340)), 26, -0.08, 0.7, ([(580, 392), (680, 372), (826, 346)], [(650, 380), (720, 386), (770, 394)]), [(570, 385), (640, 355), (720, 336), (800, 329)]),
         ("R3", [(562, 404), (620, 411), (690, 419), (760, 436), (793, 456), (780, 479), (740, 490), (690, 491), (640, 476), (596, 446)], ((560, 408), (792, 462)), 32, -0.02, 0.6, ([(574, 412), (680, 440), (786, 462)], [(640, 432), (690, 462), (724, 488)]), [(564, 404), (620, 411), (690, 419), (760, 436)]),
         ("L1", [(398, 344), (360, 286), (310, 220), (255, 176), (205, 158), (184, 171), (187, 216), (205, 262), (240, 300), (290, 323), (345, 342), (388, 366)], ((400, 358), (186, 164)), 34, 0.36, 0.85, ([(390, 344), (320, 270), (250, 220), (190, 190)], [(330, 280), (290, 290), (232, 282)], [(268, 234), (262, 210), (276, 196)]), [(396, 342), (360, 286), (310, 220), (255, 176)]),
         ("L2", [(394, 368), (350, 345), (300, 325), (255, 317), (233, 326), (240, 351), (270, 381), (310, 399), (350, 404), (388, 404)], ((396, 388), (234, 324)), 38, 0.36, 0.7, ([(388, 386), (310, 358), (238, 334)], [(330, 366), (300, 384), (280, 382)]), [(392, 367), (350, 345), (300, 325), (255, 317)]),
         ("L3", [(396, 404), (350, 405), (300, 408), (264, 421), (262, 441), (285, 461), (325, 468), (356, 456), (390, 426)], ((398, 414), (262, 432)), 42, 0.36, 0.6, ([(390, 414), (320, 432), (268, 436)],), [(394, 404), (350, 405), (300, 408), (264, 421)]))
SLEEK = [(-1.0, -0.86), (-1.0, -0.3), (-0.78, 0.34), (-0.34, 0.78), (0.2, 0.98), (0.75, 0.86), (1.62, 0.9), (1.14, 0.34), (1.04, -0.1), (0.78, -0.6), (0.3, -0.92), (-0.36, -1.0)]


def gaze(u, v):
    """The queen's eye: brown, darker above, a heavy lash that runs out past its corner, one clear glint."""
    c = mix(tone(IRIS, len(u)), IRISL, smoothstep(-0.05, -0.7, v) * inside(np.hypot(u, v) - 0.86, 0.08)); c[(v > 0.6 - 0.35 * u * u) | (u > 0.98)] = srgb(INK); c[np.hypot(u, v) > 0.98] = srgb(INK); c[np.hypot(u + 0.14, (v - 0.24)) < 0.27] = srgb("#FFFFFF"); return c


def stupara(src, out):
    k = Kit(src, coat="fur"); U = 0.00121; g = Page(k, U, 500, 1050); V = 5.4 * U; F = Frame(k, g.at(477, 296, -26), 84 * U, yaw=10, pitch=0)
    # ---- the head, the waist and the collar, one furred skin whose points stand only at its outline
    F.add("head", ell((0, 0.02, 0.06), (0.98, 0.94, 0.86), sub=5), FUR); F.add("chin", ell((0, -0.2, -0.32), (0.74, 0.7, 0.56)), FUR)
    for i, (x, y, a) in enumerate(((536, 320, -46), (548, 300, -34), (402, 330, 232))):        # the cheeks' fur, three broad points lying down
        tuft(g, f"headtuft{i}", x - 14 * math.cos(math.radians(a)), y + 14 * math.sin(math.radians(a)), -24, a, 38, 22, FUR, "head")
    g.barrel("waist", [(486, 366, 6, 62, 66, 66), (482, 406, 10, 72, 78, 78), (482, 446, 14, 66, 73, 73), (486, 486, 20, 56, 62, 62), (493, 524, 28, 60, 68, 68)], FUR, "body", ref=tuple(R_))
    for i, (x, y, a) in enumerate(((554, 424, -40), (548, 456, -48), (545, 500, -30), (548, 528, -44), (412, 440, 222), (420, 480, 230), (424, 520, 224), (440, 540, 250), (470, 550, 262), (500, 552, 275), (528, 546, 292))):
        tuft(g, f"waisttuft{i}", x - 10 * math.cos(math.radians(a)), y + 10 * math.sin(math.radians(a)), -20 if i > 7 else 12, a, 28, 14, FUR, "body")
    th = np.linspace(0, 2 * math.pi, 17); P = np.array([(482 + 72 * math.cos(t) + 4, 374 - 14 * math.cos(t) + 9 * (1 - math.sin(t)), 6 + 58 * math.sin(t)) for t in th]); w = np.array([33 for t in th])
    k.add("ruff", outward(tube([g.at(*p) for p in P], w * U, seg=16, per=3)), RUFF, "body"); g.rod("ruffpoint", [(474, 384, -58, 32), (454, 408, -76, 23), (446, 428, -80, 8)], RUFF, "body", seg=12, fuse=True)
    for i, (x, y, d, a, L) in enumerate(((582, 346, 0, 34, 34), (592, 370, 0, 0, 32), (588, 392, -4, -28, 32), (562, 404, -30, -44, 28), (534, 408, -50, -54, 26), (504, 412, -66, -60, 27), (478, 418, -74, -66, 24), (424, 412, -60, 236, 26), (398, 398, -34, 214, 30), (386, 374, -10, 184, 30), (392, 350, 0, 152, 30))):
        tuft(g, f"rufftuft{i}", x - 12 * math.cos(math.radians(a)), y + 12 * math.sin(math.radians(a)), d, a, L, 17, RUFF, "body")
    # ---- the face
    F.patch((-0.02, -0.95, -0.27), (-0.02, -1, -0.1), (0.1, 0.06), lambda u, v: np.where((np.abs(v - (np.abs(u) * 0.9 - 0.45)) < 0.34)[:, None], srgb(ARMD), srgb(FUR)), eps=0.003, rings=8, segs=36)
    F.patch((0.02, -0.92, -0.47), (0.02, -1, -0.24), (0.27, 0.1), lambda u, v: np.where(((np.abs(v - (0.9 * (u - 0.05) ** 2 - 0.5)) < 0.3) & (np.abs(u) < 0.9))[:, None], srgb(ARMD), srgb(FUR)), eps=0.003, rings=12, segs=48)
    F.patch((0.4, -0.85, 0.5), (0.4, -0.85, 0.45), (0.13, 0.05), "#B9822F", both=True, up=(0.3, 0, 1), eps=0.003)
    # ---- the crown of wax and the feelers
    n = 121; W = np.array([[math.cos(2 * math.pi * i / 120), math.sin(2 * math.pi * i / 120)] for i in range(n)]); Q = Frame(k, g.at(468, 238, -24), 41 * U, yaw=10, pitch=6)
    peaks = np.radians((-90, -18, 54, 126, 198)); high = (2.35, 1.5, 1.5, 1.5, 1.5)
    def ring(u, v):
        a = 2 * math.pi * u; h = np.zeros_like(a)
        for p, z in zip(peaks, high):
            e = np.abs((a - p + math.pi) % (2 * math.pi) - math.pi) / (math.pi / 5); h = np.maximum(h, (0.62 + (z - 0.62) * np.clip(1 - e, 0, 1) ** 1.35))
        z = v * h; r = 0.94 + 0.14 * z; return np.stack([np.cos(a) * r, np.sin(a) * r, z - 0.05], -1)
    shp = outward(sheet(ring, n, 9, 0.12)); z = np.asarray(shp[0])[:, 2]; T = mix(tone(WAX, len(z)), WAXD, 0.7 * inside(np.abs(z - 0.22) - 0.05, 0.05)); tint(k, "crown", (np.asarray(shp[0]) * Q.g @ Q.M.T + Q.c, shp[1]), T, "head", surface="shell")
    for i, (p, z) in enumerate(zip(peaks, high)):
        r = 0.94 + 0.14 * z; Q.add(f"ball{i}", ell((math.cos(p) * r, math.sin(p) * r, z - 0.03), (0.17, 0.17, 0.21), sub=2), WAX, fuse=False, surface="shell")
    Q.add("gem", ell((0, -1.08, 0.55), (0.15, 0.09, 0.24), sub=2), GEM, fuse=False, surface="glass"); Q.add("floor", ell((0, 0, -0.05), (0.9, 0.9, 0.22), sub=3), FURD, fuse=False)
    fe = lambda j, P_: mix(tone(ARM, len(P_)), ARML, 0.5 * inside(np.abs(j - 3) - 0.12, 0.1))
    g.rod("feelerR", [(500, 246, -26, 6.5), (514, 214, -28, 7), (524, 182, -28, 8), (528, 158, -28, 8.5), (520, 130, -30, 9.5), (506, 114, -34, 10.5), (490, 112, -38, 11), (479, 124, -42, 11.5), (478, 142, -44, 11)], fe, "head", per=5, soft=2, seg=11)
    g.rod("feelerL", [(424, 244, -30, 6.5), (409, 212, -28, 7), (394, 182, -26, 8), (380, 162, -26, 8.5), (356, 146, -28, 9.5), (334, 144, -30, 10.5), (316, 153, -32, 11), (306, 170, -34, 11.5), (304, 184, -34, 11)], fe, "head", per=5, soft=2, seg=11)
    # ---- the hive and its honey
    h = Hive(g); h.build(); honey(g, h)
    # ---- six slender arms; the first pair gives most of itself to the breast, so that no clip lays a hand across the face
    coat = lambda j, P_: mix(tone(ARM, len(P_)), ARMD, 0.9 * inside(np.minimum(np.abs(j - 3), np.abs(j - 6)) - 0.16, 0.1))
    def arm(tag, S_, E, H, r, bone=None, own=0.35, fingers=()):
        a, b, c = (np.array(q, float) for q in (S_, E, H)); J = [(*(a + (b - a) * t), r * q) for t, q in ((0, 0.8), (0.4, 1.12), (0.75, 1.0))] + [(*(b + (c - b) * t), r * q) for t, q in ((0, 0.82), (0.35, 1.05), (0.75, 0.8))] + [(*c, r * 0.62)]
        s = (lambda P_: {bone: np.full(len(P_), own), "body": np.full(len(P_), 1 - own)}) if bone else None; g.rod(f"arm{tag}", J, coat, "body", seg=11, per=5, share=s)
        for i, f in enumerate(fingers):
            f = np.array(f, float); g.rod(f"finger{tag}{i}", [(*(c + (c - f) * 0.1), r * 0.55), (*(c + (f - c) * 0.6), r * 0.5), (*f, r * 0.26)], ARM, "body", seg=7, per=3, share=s)
    arm("R1", (536, 414, -66), (520, 498, -106), (454, 464, -122), 14, "armR", fingers=((436, 462, -124), (426, 472, -122), (424, 486, -118)))
    arm("L1", (404, 420, -30), (372, 490, -86), (384, 422, -112), 14, "armL", fingers=((402, 396, -118), (416, 396, -118), (418, 404, -118)))
    arm("R2", (550, 446, -40), (602, 500, -112), (540, 574, -186), 12.5, fingers=((524, 592, -194), (526, 606, -192), (538, 602, -192)))
    arm("L2", (416, 482, -36), (376, 520, -110), (306, 552, -120), 12.5, fingers=((288, 566, -122), (288, 580, -122), (300, 584, -122)))
    def leg(tag, S_, K, E, H, r):
        a, b, c, e = (np.array(q, float) for q in (S_, K, E, H)); J = [(*(a + (b - a) * t), r * q) for t, q in ((0, 0.8), (0.4, 1.05), (0.75, 0.95))] + [(*(b + (c - b) * t), r * q) for t, q in ((0, 0.9), (0.4, 1.2), (0.75, 0.9))] + [(*c, r * 0.72), (*(c + (e - c) * 0.5), r * 0.85), (*e, r * 0.3)]
        g.rod(f"leg{tag}", J, coat, "body", seg=11, per=5)
    leg("R", (556, 540, -78), (568, 626, -160), (640, 746, -166), (674, 790, -150), 14); leg("L", (424, 538, -84), (358, 606, -150), (336, 730, -120), (314, 784, -116), 14)
    # ---- the wings
    for tag, O, ax, d0, sl, own, vs, lead in WINGS:
        base = ch.veins(WING, VEIN, vs, wide=5.0, rim=4.4, soft=2.6); l = curve(lead); at = np.array(ax[0], float); bone = f"wing{tag[0]}"
        g.vane(f"wing{tag}", O, ax, lambda x, y, at=at, d0=d0, sl=sl: d0 + sl * np.hypot(x - at[0], y - at[1]), lambda x, y, e, base=base, l=l: mix(base(x, y, e), LEAD, inside(line_far(np.stack([x, y], 1), l) - 8, 2.2)), bone, nu=88 if tag == "R1" else 58, nv=42 if tag == "R1" else 26, thick=4,
               share=lambda P_, bone=bone, own=own: {bone: np.full(len(P_), own), "body": np.full(len(P_), 1 - own)})
    # ---- two workers in attendance
    for i, (x, y, d, s) in enumerate(((212, 500, 60, 1), (786, 574, -30, -1))):
        def coat2(j, V_, x=x, s=s):
            a = (g.on(V_)[0] - x) * s; return mix(tone("#F0A92C", len(V_)), ARMD, inside(np.abs(np.abs(a - 1) - 9) - 4, 1.2))
        g.rod(f"worker{i}", [(x - 22 * s, y + 5, d, 9), (x - 8 * s, y, d, 14), (x + 8 * s, y - 2, d, 15), (x + 24 * s, y + 4, d, 7)], coat2, "body", seg=12, per=6, soft=2, surface="fur")
        for q, (u, v) in enumerate(((-14, -40), (16, -40))):
            k.add(f"workerwing{i}{q}", ell(g.at(x + u * 0.62 * s, y + v * 0.62, d + 5 - 10 * q), (9 * U, 4 * U, 17 * U), rot=(0, 24 if u * s > 0 else -24, 31.5), sub=2), WING, "body", fuse=False, surface="glass")

    def skin(P_, C0):
        x, y, d = g.on(P_); q = F.back(P_); c = np.array(C0); is_ruff = c[:, 2] > 0.35; hd = (q[:, 2] > -0.98) & (np.linalg.norm(q * (0.95, 1, 1.05), axis=1) < 1.38) & ~is_ruff; b = ~hd & ~is_ruff; wave = 3.5 * np.abs(((x + 0.6 * d) / 15) % 2 - 1)
        for y0, y1 in ((424, 452), (482, 510)):
            c = mix(c, AMBER, b * smoothstep(y0 - 3, y0 + 3, y + 0.06 * (x - 480) + wave) * smoothstep(y1 + 3, y1 - 3, y + 0.06 * (x - 480) - wave))
        c = mix(c, FURD, b * 0.5 * smoothstep(524, 548, y)); c = mix(c, FURD, hd * 0.75 * smoothstep(0.55, 1.0, q[:, 0]) * (q[:, 1] > -0.4)); c = mix(c, FURD, hd * 0.6 * smoothstep(-0.6, -0.95, q[:, 2]))
        c = mix(c, "#FBE08A", hd * 0.6 * inside(np.hypot(q[:, 0] / 0.4, (q[:, 2] - 0.55) / 0.22) - 1, 0.3) * (q[:, 1] < 0)); return mix(c, RUFFD, is_ruff * 0.75 * smoothstep(396, 432, y + 0.18 * (x - 480)))
    build(k, skin, voxel=V, smooth=2, band=0.004, wband=0.03)
    ch.eyes(k, F, (0.5, -0.86, 0.0), (0.5, -0.88, 0.02), (0.28, 0.255), SLEEK, gaze, FUR, INK, lift=0.0042, line=0.17, shut=1.05); k.export(out)


if __name__ == "__main__":
    stupara(*args())
