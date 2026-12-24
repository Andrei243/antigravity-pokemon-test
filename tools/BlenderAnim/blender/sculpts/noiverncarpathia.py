# Noivern-Carpathia (plan 46's Carpathian form, the cave thunder) on the skeleton and clips of the game's own export of
# the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/noiverncarpathia.py -- <the export's Noivern-Carpathia.glb> <out.glb>
# Grown from Noivern's script (sibling("noivern_first")), whose wyvern it keeps whole: the same crouch, chest, ruff, wings,
# tail, the two dishes on the brow and the small eyes under them. What the form changes, from its picture
# (docs/art/reference/gemini/carpathia/11715-Carpathian-Noivern.jpg) and its brief (CP-dex-5-forms.md, 253):
# - dark brown for the black, an amber-brown belly, a dark brown ruff, bronze claws, amber eyes;
# - the dishes amber in dark brown rings, as Noibat-Carpathia's ears;
# - two wooden alphorn bells rising up and out from behind the dishes, the Sound type's instrument and the part seen
#   first: a flared wooden bell, its bore stepping down in amber and brown ridges, bound with two bark bands;
# - the wing membranes deep amber, the strip down their outer edges dark brown with a row of pale diamonds (the folk
#   pattern, simplified to one row), the panel against the body olive.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, lathe, ring_band, unit, srgb, args, sibling

# --- the form's colours, sampled from its picture ----------------------------------------------------------------
BROWN, BELLY, AMBER, OLIVE, RUFF, SNOUT = "#4A3127", "#A8652E", "#C9791F", "#8A7A4E", "#55392B", "#5C3A2A"
RING, DISHAMBER = "#38231A", "#D49A3E"
CLAW = "#A87A44"
FOLK, FOLKLIGHT = "#5A3822", "#E0AC62"
WOOD, BARK, BORE, BOREDARK = "#C08A55", "#3E271B", "#D8A048", "#7A4A22"
EYE = "#EC8C1C"

nv = sibling("noivern_first")
nv.BLACK, nv.PURPLE, nv.TEAL, nv.WHITE, nv.RED = BROWN, BELLY, DISHAMBER, RUFF, SNOUT
nv.RING, nv.CLAWRED = RING, CLAW

# the eye: noibat's slit_eye keeps its iris as a default frozen at import, so it is passed again
_slit = nv.nb.slit_eye
def slit_eye(rim=0.84, slit=0.2, iris=EYE, ink=nv.nb.EYEINK):
    return _slit(rim, slit, iris, ink)
nv.nb.slit_eye = slit_eye

# --- the alphorn bell ---------------------------------------------------------------------------------------------
HORN_BASE = np.array([0.056, -0.028, 0.498])    # behind the +X dish, inside the skull
HORN_D = unit(0.8, -0.06, 0.6)                 # up and out, a touch forward, its mouth toward the front camera
HL, HRT, HRM, WALL, DEPTH = 0.12, 0.017, 0.046, 0.006, 0.06


def hr(h):
    """The bell's outer radius at h along its axis: a straight pipe flaring at the mouth."""
    return HRT + (HRM - HRT) * np.clip(h / HL, 0, 1) ** 2.5


def bore(h):
    return hr(h) - WALL


def horn(k):
    c, d = HORN_BASE, HORN_D
    hs = np.linspace(0, HL, 12)
    prof = [(0, -0.012), (HRT, -0.012)] + [(hr(h), h) for h in hs] + [(bore(HL), HL)]
    prof += [(bore(h), h) for h in np.linspace(HL, HL - DEPTH, 6)[1:]] + [(0, HL - DEPTH)]
    k.add("horn", lathe(c, d, prof, seg=36), WOOD, "ear{s}", fuse=False, mirror=True, surface="leather")
    # the bore stepping down in ridges: rings of amber and brown, the last a disc
    step = DEPTH / 4.5
    for i, col in enumerate((BORE, BOREDARK, BORE, BOREDARK)):
        top = HL - 0.004 - i * step
        bot = top - step - 0.004
        rb = bore(HL) * (0.74 - 0.24 * i)
        if i == 3:
            ring = [(0, bot), (bore(bot) + 0.003, bot), (bore(top) + 0.003, top), (0, top)]
        else:
            ring = [(bore(top) + 0.003, top), (rb, top), (rb, bot), (bore(bot) + 0.003, bot), (bore(top) + 0.003, top)]
        k.add(f"hornbore{i}", lathe(c, d, ring, seg=36), col, "ear{s}", fuse=False, mirror=True, surface="leather")
    # two bands of bark binding the pipe
    for j, h in enumerate((0.026, 0.062)):
        k.add(f"hornband{j}", ring_band(c + d * h, d, hr(h) + 0.003, 0.013, thick=0.008), BARK, "ear{s}",
              fuse=False, mirror=True, surface="leather")


def folk(k):
    """A row of pale diamonds down the lower part of each wing's dark outer strip."""
    ex, ez, n = nv.wframe()
    for j, b in enumerate(np.arange(-0.2, 0.06, 0.033)):
        a = 0.141
        dia = [(a, b - 0.013), (a + 0.0105, b), (a, b + 0.013), (a - 0.0105, b)]
        nv.nb.wing_plate(k, f"wdiam{j}", "wing{s}", nv.W_ORIGIN, ex, ez, dia, 0.029, FOLKLIGHT)


def carpathian(k):
    """Laid on the kit before the body is meshed."""
    for p in k.parts:
        if p["name"].startswith("wing"):            # the membrane: amber, where Noivern's is black
            p["color"] = srgb(AMBER)
        elif p["name"].startswith("wpurple"):       # the outer strip: the folk band's dark ground
            p["color"] = srgb(FOLK)
        elif p["name"].startswith("wteal"):
            p["color"] = srgb(OLIVE)
    folk(k)
    horn(k)


_build, _laid = Kit.build, []
def build(self, *a, **kw):
    if not _laid:               # the first build is the body's; the eyes' five states build after it
        _laid.append(True)
        carpathian(self)
    return _build(self, *a, **kw)
Kit.build = build


if __name__ == "__main__":
    nv.noivern(*args())
