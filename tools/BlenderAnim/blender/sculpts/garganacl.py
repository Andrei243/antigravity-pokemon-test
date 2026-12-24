# Garganacl (No. 934) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/garganacl.py -- <the export's Garganacl.glb> <out.glb>
# From its two pictures: a ziggurat of salt that walks. Three steps of white slabs with a spire over them and a small
# brown face shut in the middle; columns of rock and salt in bands for legs and arms, the one hand reaching with
# fingers like cut blocks. All of it hard faces (hulls), but for the face, fused for its eyes. In the picture's pixels
# (512) on lugia.py's Board; its own axes stand a little to the viewer's right.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
SALT, SALTLT, SALTDK, LINE, ROCK, ROCKLT, ROCKDK, CLAY, CLAYLT, CLAYDK, INK = "#EDEDEF", "#F8F8FA", "#C6C6CC", "#A6A6AE", "#6A5448", "#846C5E", "#4A3A32", "#C08870", "#DEBAA8", "#9A6854", "#1C1614"
B = L_.Short(285, 508, 0.0017, 0.95); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])
F_, S_ = unit(*(N * 0.95 + E * 0.31)), unit(*(E * 0.95 - N * 0.31))


def garganacl(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k)
    def ring(p, w, h, ch=0.22):
        """The eight corners of a level slab's edge about p: half its breadth w, half its depth h, its corners cut."""
        c = ch * min(w, h); return [np.array(p) + (S_ * x + F_ * y) * Q for x, y in ((w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c), (-w + c, -h), (w - c, -h), (w, -h + c))]
    def block(n, a, e, wa, we, bone, cc=SALT, ch=0.12):
        b.add(n, hull(ring(a, *wa, ch) + ring(e, *we, ch), merge=1), cc, bone, fuse=False, surface="shell")
    def gem(n, p, r, bone):
        p = np.array(p); b.add(n, hull([p + v * r * Q for v in (E, -E, UP * 1.3, -UP * 1.3, N * 0.6, -N * 0.6)], merge=1), SALTLT, bone, fuse=False, surface="shell")
    # the steps, split in the middle by the face; bevels under and over each slab
    for i, (x0, x1, y0, y1, dp) in enumerate(((112, 240, 180, 246, 62), (278, 458, 180, 248, 62), (156, 246, 116, 180, 52), (288, 414, 116, 180, 52), (196, 256, 62, 116, 42), (302, 386, 58, 116, 42))):
        cx, w = (x0 + x1) / 2, (x1 - x0) / 2; d = -0.31 / 0.95 * (cx - 285) * Q * 0.9; block(f"step{i}", at(cx, y1, d), at(cx, y0 + 3, d), (w, dp), (w, dp), "body", SALT, 0.06); block(f"top{i}", at(cx, y0 + 3, d), at(cx, y0, d), (w, dp), (w - 4, dp - 4), "body", SALTLT, 0.06)
        if x0 > 285 or i in (0, 2, 4):                  # the chiselled frame on the face that looks at the split
            s = 1 if x0 < 285 else -1; c = np.array(at(cx, (y0 + y1) / 2, d)) + S_ * s * (w + 0.4) * Q; hh = (y1 - y0) / 2 - 9; ww = dp - 12
            for j, (a, e) in enumerate((((ww, hh), (-ww, hh)), ((-ww, hh), (-ww, -hh)), ((-ww, -hh), (ww, -hh)), ((ww, -hh), (ww, hh)))):
                b.add(f"frame{i}{j}", outward(tube([c + (F_ * a[0] + UP * a[1]) * Q, c + (F_ * e[0] + UP * e[1]) * Q], [1.3 * Q] * 2, seg=6, per=2)), LINE, "body", fuse=False, surface="shell")
    block("core", at(270, 246, -0.02), at(272, 60, -0.02), (30, 34), (24, 30), "body", SALTDK); block("spire", at(284, 126, 0.006), at(284, 2, 0.0), (25, 30), (15, 18), "body", SALT); block("spiretop", at(284, 2, 0.0), at(284, 0, 0.0), (15, 18), (12, 15), "body", SALTLT); block("groin", at(256, 242, 0.02), at(258, 288, 0.03), (32, 40), (15, 18), "body", SALT); block("belt", at(290, 246, -0.01), at(290, 262, -0.01), (62, 46), (50, 38), "body", SALTDK)
    # the face, in its steps of clay
    b.add("face", hull(ring(at(260, 208, 0.06), 33, 32) + ring(at(262, 138, 0.06), 25, 26), merge=1), CLAY, "head"); fc = lambda n, a, e, wa, we, cc: block(n, a, e, wa, we, "head", cc)
    fc("jaw", at(260, 206, 0.072), at(262, 190, 0.074), (32, 34), (29, 30), CLAY); fc("jaw2", at(259, 222, 0.058), at(260, 207, 0.066), (29, 28), (31, 32), ROCK); fc("jaw3", at(260, 248, 0.05), at(259, 223, 0.056), (30, 26), (28, 26), ROCKLT); fc("brow", at(262, 146, 0.074), at(264, 126, 0.07), (28, 30), (24, 25), CLAY); fc("brow2", at(272, 128, 0.062), at(280, 98, 0.05), (20, 24), (9, 14), CLAYDK); fc("nose", at(262, 184, 0.09), at(262, 164, 0.086), (9, 24), (6, 20), CLAY)
    for i, (x, y, r) in enumerate(((276, 190, 7),)):
        gem(f"gem{i}", np.array(at(x, y, 0.07)) + F_ * 31 * Q, r, "head")
    # a limb in bands: rock at the joint, clay, a pale seam, clay, salt
    def limb(t, bone, P, W, cols):
        P = [np.array(at(*p)) for p in P]
        for i in range(len(P) - 1):
            block(f"{t}{i}", P[i], P[i + 1], W[i], W[i + 1] if not isinstance(W[i + 1], list) else W[i + 1][0], bone, cols[i], 0.3)
    dL, dR = 0.05, 0.015
    for t, bn, X, d in (("legL", "legL", (232, 222, 206), dL), ("legR", "legR", (320, 319, 316), dR)):
        yb = 484 if t == "legL" else 496; x0, x1, x2 = X
        limb(t, bn, [(x0, 256, d), (x0 - 1, 290, d + 0.004), (x0 - 2, 300, d + 0.004), (x0 - 2, 318, d + 0.005), (x0 - 3, 326, d + 0.005), (x1 + 3, 350, d + 0.006)], [(28, 28), (32, 32), (35, 35), (35, 35), (31, 31), (30, 30)], [ROCK, ROCKDK, ROCKLT, ROCKDK, ROCK]); limb(t + "b", bn, [(x1 + 2, 350, d + 0.006), (x1 + 1, 364, d + 0.008), (x1, 374, d + 0.009), (x1 - 2, 388, d + 0.01), (x1 - 3, 402, d + 0.012), (x2, yb, d + 0.016)], [(30, 30), (33, 33), (33, 33), (34, 33), (34, 33), (38, 38)], [CLAY, CLAYLT, CLAY, CLAYLT, SALT]); gem(t + "g", np.array(at(x0 - 8, 296, d)) + F_ * 34 * Q, 7, bn); gem(t + "h", np.array(at(x1 - 2, 368, d)) + F_ * 33 * Q, 7, bn); gem(t + "i", np.array(at(x1 + 8, 400, d)) + F_ * 33 * Q, 6, bn)
    limb("armR", "armR", [(396, 250, -0.035), (396, 270, -0.03), (396, 282, -0.03), (398, 298, -0.026), (398, 308, -0.026)], [(28, 28), (33, 33), (36, 36), (36, 36), (34, 34)], [ROCK, ROCKLT, ROCKDK, ROCK]); limb("armRb", "armR", [(404, 308, -0.02), (412, 332, -0.014), (416, 352, -0.01), (420, 370, -0.006), (424, 400, 0.0), (427, 416, 0.0)], [(33, 33), (38, 37), (39, 38), (40, 39), (42, 40), (43, 41)], [CLAY, CLAY, CLAYLT, CLAY, CLAYLT])
    for i, (o, w, y1) in enumerate(((-28.5, 13, 494), (0, 13, 504), (28.5, 13, 500))):
        p = np.array(at(427, 416, 0.0)) + S_ * o * Q; block(f"fingR{i}", p, np.array(at(436, y1, 0.004)) + S_ * o * 1.08 * Q, (w, 40), (w + 1.5, 43), "armR", SALT, 0.12)
    for i, (x, y) in enumerate(((388, 274), (394, 366), (432, 392))):
        gem(f"gemR{i}", np.array(at(x, y, -0.02)) + F_ * (37 + 1.5 * i) * Q, 7, "armR")
    # the arm that reaches: its bands lie across it
    a, c = np.array(at(186, 254, 0.03)), np.array(at(116, 372, 0.12)); ax = unit(*(c - a)); u = unit(*np.cross(ax, N)); w = np.cross(u, ax); Ln = np.linalg.norm(c - a)
    def cut(t, r, h=None):
        h = h or r; p = a + ax * Ln * t; m = 0.3 * r; return [p + (u * x + w * y) * Q for x, y in ((r, h - m), (r - m, h), (-r + m, h), (-r, h - m), (-r, -h + m), (-r + m, -h), (r - m, -h), (r, -h + m))]
    for i, (t0, t1, r0, r1, cc) in enumerate(((-0.08, 0.1, 26, 33, ROCK), (0.1, 0.24, 35, 36, ROCKDK), (0.24, 0.4, 37, 42, CLAY), (0.4, 0.5, 43, 45, CLAYLT), (0.5, 0.64, 45, 47, CLAY), (0.64, 0.74, 48, 49, CLAYLT), (0.74, 1.04, 50, 50, SALT))):
        b.add(f"armL{i}", hull(cut(t0, r0) + cut(t1, r1), merge=1), cc, "armL", fuse=False, surface="shell")
    for i, (o, oy, s, dr) in enumerate(((26, 12, 19, 0.10), (-22, 14, 19, 0.02), (4, -14, 21, 0.0))):
        p0 = a + ax * Ln * 0.98 + (u * o + w * oy) * Q; dd = unit(*(ax + UP * -0.35 * (1 - i * 0.4) + N * 0.25 * (i == 1))); p1 = p0 + dd * 50 * Q; uu = unit(*np.cross(dd, N)); ww = np.cross(uu, dd); sq = lambda p, r: [p + (uu * x + ww * y) * Q for x, y in ((r, r), (-r, r), (-r, -r), (r, -r))]; b.add(f"fingL{i}", hull(sq(p0, s + 4) + sq(p1, s), merge=1), SALT, "armL", fuse=False, surface="shell"); V = sq(p1 + dd * 0.6 * Q, s - 5)
        for j in range(4):
            b.add(f"fingLf{i}{j}", outward(tube([V[j], V[(j + 1) % 4]], [1.3 * Q] * 2, seg=6, per=2)), LINE, "armL", fuse=False, surface="shell")
    for i, (t, x) in enumerate(((0.16, 6), (0.44, -14), (0.6, 12))):
        gem(f"gemL{i}", a + ax * Ln * t + u * x * Q + w * (37 + 16 * t) * Q * (1 if w @ N > 0 else -1), 7, "armL")
    b.build(voxel=0.0046, smooth=1, band=0.004, wband=0.03)
    EYE = [(-1.0, -0.8), (-1.0, 0.8), (1.0, 0.8), (1.0, -0.8)]
    def look(u_, v_):
        cc = np.tile(srgb("#F4B820"), (len(u_), 1)); cc[np.abs(u_) < 0.3] = srgb("#FFF6D8"); cc[(np.abs(v_) < 0.12) & (np.abs(u_) >= 0.3)] = srgb("#C8861A"); return cc
    f0 = np.array(at(262, 156, 0.06)); L_.eyes(b, k, B, [(f0 - S_ * 14 * Q, F_), (f0 + S_ * 14 * Q, F_)], (0.0215, 0.017), EYE, look, CLAY, rimwide=1.1, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    garganacl(*args())
