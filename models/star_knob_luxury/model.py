"""The star knob with round edges beside the grips and around the top.

The rest is the same as the standard star knob.

---
title: Star knob, Luxury
source: >-
  [tutorial on YouTube](https://www.youtube.com/watch?v=4-Mcu9bwIks),
  and the Luxury variant of `star_knob` in the CBPF catalog
expected:
  solids: 1
  volume: 41629.36791299992
  volume_limit: 0.1
  minimum: [-27, -24.88461676080757, 0]
  maximum: [27, 24.88461676080758, 35]
  reason: >-
    Measured in the CBPF catalog on the same knob, made separately with CadQuery 2.8.0.
    SolidCraft and MitCAD both measure 0.07 mm³ less, and agree with each other. The
    CBPF catalog accepted that difference, with a limit of 0.1 mm³ for this variant.
waits_for_cbf:
  - A circular pattern for the six grips and the round edges beside them. Now a loop.
  - One model with a choice of finish. Now this file repeats the standard star knob.
not_here_yet:
  - The technical drawing.
"""

from math import cos, radians, sin, sqrt

from cbf import Anchor, Axis, Cylinder, Edges, Outline, Plane, Sketch

height, rim_height = 35, 16
head, stem = 27, 14  # radius
crown = 130  # radius of the round top


def drop(x):
    """Return how far the crown is below its middle."""
    return crown - sqrt(crown**2 - x**2)


shoulder_height = height - drop(head) - rim_height

with Sketch(Plane.XZ) as profile:
    (
        Outline(0, 0)
        .right(stem, name="base")
        .up(shoulder_height, name="stem")
        .right(head - stem, name="shoulder")
        .up(rim_height, name="rim")
        .arc_to(0, height, through=(head / 2, height - drop(head / 2)), name="crown")
        .close()
    )

knob = profile.revolve(Axis.Y)
rim, top = knob.face("rim"), knob.face("crown")
under_head = Edges.between(knob.face("stem"), knob.face("shoulder"))
foot = Edges.between(knob.face("base"), knob.face("stem"))

model = knob
beside_grips = []
for angle in range(30, 390, 60):
    x, y = 39 * cos(radians(angle)), 39 * sin(radians(angle))
    grip = Cylinder(r=17, h=40, anchor=Anchor.BOTTOM).at(x, y)
    model -= grip
    beside_grips.append(Edges.between(rim, grip.side))

# The upright edges go first, so that the edge of the top runs on smoothly.
model = model.fillet(2, *beside_grips).fillet(2, Edges.around(top))
model = model.fillet(2, under_head).chamfer(1, foot)

model -= Cylinder(d=10, h=20, anchor=Anchor.BOTTOM)
