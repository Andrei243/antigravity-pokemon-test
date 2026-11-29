# Urshifu's Rapid Strike Style in its Gigantamax form, built by the Single Strike form's function
# (urshifusinglestrikegmax.py, imported as sibling) on its own export, with a style of its own:
#   blender --background --factory-startup --python sculpts/urshifurapidstrikegmax.py -- <Urshifu-Rapid-Strike-Gmax.glb> <out.glb>
#
# What the two pictures change from the Single Strike form: the robe's fur is water, not flame: deep blue everywhere
# the other is red, the flares off the hips a scalloped fan of rounded lobes (the art's great ruff round the raised
# knee), long blue tails of the robe flowing down the back and out to +X, wavy blue strands off the shoulders down the
# sides with their ends curling out; no streamer, but long blue hair streaming from the crown down the back and two
# locks beside it; the hood blue with tall pointed tufts standing up off the crown; blue lightning down the chest and
# blue claw stripes on the thighs, a blue band over each foot, yellow fists and claws; the raised fist on -X (the art
# raises the other arm and a knee: the knee stays down, on the skeleton's joints). Two wisps of red cloud.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

g = sibling("urshifusinglestrikegmax")

RAPID = dict(
    body="#EEEEF4", shoulder="#E6DDE8", streak="#2434B4", flare="#2C36C4", flare_dark="#1C2290",
    apron="#2430A8", hood="#2832AC", hood_dark="#141A6E", face="#A87A44", fist="#E2C850", claw="#E8D262",
    bead="#2C36C4", wrap=None, eye="#F6F2EA", brow="#121636",
    raised=-1, hair="flow", flare_kind="lobes", apron_kind="tails", toes="cuff", clouds=2,
    crown=[((0.045, 0.0, 0.115), (0.15, 0.1, 1), 0.13, 0.045, 0.02),
           ((-0.045, 0.0, 0.115), (-0.15, 0.1, 1), 0.13, 0.045, 0.02),
           ((0.0, 0.05, 0.12), (0.0, 0.5, 1), 0.08, 0.04, 0.018)],
)


if __name__ == "__main__":
    g.urshifu_gmax(*args(), RAPID)
