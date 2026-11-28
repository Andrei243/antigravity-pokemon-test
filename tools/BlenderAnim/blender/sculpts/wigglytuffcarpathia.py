# Wigglytuff-Carpathia (plan 46's Carpathian form, the village choir), grown from Wigglytuff's script (wigglytuff.py,
# imported: its egg, ears and their lining, arms, feet, mouth and eyes, on Jigglypuff's frame) and from the line's
# Carpathian forms (jigglypuffcarpathia.py and igglybuffcarpathia.py, imported: the fleece, the twisted cord, the
# tassels, the wrapped sheets and the board check):
#   blender --background --factory-startup --python sculpts/wigglytuffcarpathia.py -- <Wigglytuff-Carpathia.glb> <out.glb>
# From its picture: pale gold fleece in soft lumps over the crown and under the vest (the face smooth), a paler cream
# muzzle and chest; the curl a twisted red-and-white cord wound on the brow; the long ears lined near-black, each
# with a short red-and-white braid hanging from its outer edge near the tip and ending in a tassel; a sleeveless
# sheepskin vest open at the front, cream with a red embroidered border down its fronts and round its hem, a cuff of
# fleece where each arm comes out; pinkish skin on the arms and feet; the eyes a white ring round a red-brown iris
# (where Wigglytuff's is teal) and a small open mouth. The ribbons of light round it are its song: left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, inside, smoothstep, unit, sibling, args

w = sibling("wigglytuff")
jc = sibling("jigglypuffcarpathia")
jm = w.j                      # Wigglytuff's copy of Jigglypuff's frame, its C and R already Wigglytuff's
ic = jc.ic
C, R = w.C, w.R

FLEECE = "#EAD29A"
MUZZLE = "#FAF2DE"
LINING = "#2B2427"
SKIN = "#F2CBC2"
VEST, VESTRED = "#F7F1E3", "#C2303A"
RED, CORDWHITE = jc.RED, jc.CORDWHITE

# The eyes: Wigglytuff's white ring and dark rim, the iris red-brown (read by jigglypuff.eye at call time)
jm.CIR = srgb("#B9472C")
jm.CPU = srgb("#5E1E14")

VEST_BOTTOM = 0.1
VEST_GAP = 0.4                 # half the front opening, in radians round the body from the front


def vest_top(th):
    """Level with the arms' tops at the front edges, rising to a low collar at the back."""
    return 0.296 + 0.07 * (1 - math.cos(th)) / 2


def fleecy(V):
    """Wigglytuff's egg with lumps of fleece over the crown and below the vest; smooth on the face and under it."""
    V = w.egg(V)
    U = V / np.linalg.norm(V, axis=1, keepdims=True)
    th = np.arctan2(U[:, 1], U[:, 0]); ph = np.arccos(np.clip(U[:, 2], -1, 1))
    bump = np.abs(np.sin(9 * th) * np.sin(7 * ph))
    z = U[:, 2]
    worn = inside(z - 0.42, 0.08) * inside(-0.8 - z, 0.06)                      # the vest's band (and its edges)
    face = smoothstep(0.15, 0.45, -U[:, 1]) * inside(z - 0.8, 0.08)
    quiet = np.maximum(worn, face)
    return V * (1 + 0.04 * bump * (1 - quiet))[:, None]


def add_vest(k, tree, lift=0.011, thick=0.012):
    """The sheepskin vest: open at the front, its fronts and hem bordered in red, laid round the body by rays."""
    sweep = 2 * math.pi - 2 * VEST_GAP
    uw, vh = 0.15 / sweep, 0.12

    def piece(u0, u1, v0, v1):
        def where(u, v):
            uu = u0 + (u1 - u0) * u
            vv = v0 + (v1 - v0) * v
            th = VEST_GAP + sweep * uu
            z = VEST_BOTTOM + (vest_top(th) - VEST_BOTTOM) * vv
            return (0.0, 0.0, z), (math.sin(th), -math.cos(th), 0.0)
        return where

    def sh(where, nu, nv, t=thick, l=lift):
        return ic.outward(ic.sheet(ic.wrapped(tree, where, l), nu, nv, t))

    k.add("vest", sh(piece(uw, 1 - uw, vh, 1.0), 80, 10), VEST, "body", fuse=False, surface="leather")
    k.add("vestfrontR", sh(piece(0.0, uw, 0.0, 1.0), 4, 12, thick * 1.1, lift + 0.0005), VESTRED, "body", fuse=False,
          surface="leather")
    k.add("vestfrontL", sh(piece(1 - uw, 1.0, 0.0, 1.0), 4, 12, thick * 1.1, lift + 0.0005), VESTRED, "body",
          fuse=False, surface="leather")
    k.add("vesthem", sh(piece(uw, 1 - uw, 0.0, vh), 80, 3, thick * 1.1, lift + 0.0005), VESTRED, "body", fuse=False,
          surface="leather")


ARM_ROOT, ARM_TIP = np.array([0.17, -0.05, 0.29]), np.array([0.262, -0.095, 0.262])


def add_cuffs(k):
    """A cuff of fleece round each arm where it comes out of the vest."""
    d = unit(*(ARM_TIP - ARM_ROOT))
    a = np.cross(d, (0, 0, 1.0))
    a /= np.linalg.norm(a); b = np.cross(d, a)
    at = ARM_ROOT + (ARM_TIP - ARM_ROOT) * 0.28
    for i in range(9):
        t = 2 * math.pi * i / 9
        c = at + 0.047 * (math.cos(t) * a + math.sin(t) * b)
        k.add(f"cuff{i}", ell(c, (0.024, 0.024, 0.024)), FLEECE, "arm{s}", mirror=True)


def add_ear_braids(k):
    """A short red-and-white braid from each ear's outer edge near its tip, ending in a tassel."""
    base, tip = w.EAR_BASE, w.EAR_TIP
    d = unit(*(tip - base))
    out_ = unit(d[2], 0.0, -d[0])
    p = base + (tip - base) * 0.72
    e = p + out_ * 0.056 + np.array([0, 0.004, 0])
    pts = [e, e + np.array([0.012, 0.0, -0.035]), e + np.array([0.016, 0.0, -0.068])]
    ic.cord(k, "braid", pts, 0.013, "ear{s}", (RED, CORDWHITE), pitch=4.5, mirror=True)
    ic.tassel(k, "eartassel", pts[-1] + np.array([0.002, 0, -0.006]), (0.08, 0.0, -1.0), 0.06, 0.012, "ear{s}",
              (CORDWHITE, RED), n=6, spread=0.35, mirror=True)


def add_muzzle(k):
    """The paler cream of the muzzle and chest: round the mouth and down the front the vest leaves open."""
    def mask(P):
        e = np.sqrt((P[:, 0] / 0.125) ** 2 + ((P[:, 2] - 0.195) / 0.135) ** 2)
        return inside(e - 1, 0.01) * inside(P[:, 1] + 0.05, 0.01)
    k.paint(mask, MUZZLE, on=["body"])


if __name__ == "__main__":
    src, out = args()
    k = Kit(src, coat="fur")
    smooth = ell(C, R, deform=w.egg, sub=5)
    tree = ic.caster(smooth)
    k.add("body", ell(C, R, deform=fleecy, sub=5), FLEECE, "body")
    jm.add_ears(k, base=w.EAR_BASE, tip=w.EAR_TIP, radii=w.EAR_R, inset=0.66, lining=LINING, color=FLEECE)
    jc.add_cord(k, jm=jm, at=(0.0, 0.84), radius=0.064, turns=1.2, tassel_len=None, rc=0.018,
                lead=[(0.0, 0.16, 0.5), (0.0, 0.08, C[2] + R[2]), (0.0, 0.0, C[2] + R[2])])
    jm.add_arms(k, root=tuple(ARM_ROOT), tip=tuple(ARM_TIP), radii=(0.052, 0.044, 0.032), color=SKIN)
    add_cuffs(k)
    jm.add_feet(k, at=(0.1, -0.055, 0.026), r=(0.055, 0.078, 0.03), turn=15, color=SKIN,
                leg=((0.1, -0.02, 0.1), (0.1, -0.04, 0.045)), leg_r=(0.056, 0.05))
    add_vest(k, tree)
    add_ear_braids(k)
    add_muzzle(k)
    jm.add_mouth(k, z=w.MOUTH_Z, half=(0.032, 0.024), look=jc.open_mouth(MUZZLE))
    ob = k.build(voxel=0.0058, band=0.008)
    ic.board(ob, "Wigglytuff-Carpathia")
    k.eye_states(lambda s: jm.lay_eyes(k, s, half=w.EYE_HALF, x=w.EYE_X, z=w.EYE_Z, lid=FLEECE))
    k.export(out)
