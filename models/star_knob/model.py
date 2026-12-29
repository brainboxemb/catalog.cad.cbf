"""A hand knob with six grips, a round top and a blind hole underneath.

---
title: Star knob
source: >-
  [tutorial on YouTube](https://www.youtube.com/watch?v=4-Mcu9bwIks),
  and `star_knob` in the CBPF catalog
expected:
  solids: 1
  volume: 41762.77783307838
  minimum: [-27, -25.141025641025642, 0]
  maximum: [27, 25.141025641025642, 35]
  reason: >-
    Calculated in the CBPF catalog, apart from any CAD program: two cylinders and the
    cap of a sphere, minus the six grips (integrated numerically), the hole and the
    chamfer, plus the fillet.
waits_for_cbf:
  - A circular pattern for the six grips. Now a loop calculates where each one is.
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
        .up(rim_height)
        .arc_to(0, height, through=(head / 2, height - drop(head / 2)))
        .close()
    )

knob = profile.revolve(Axis.Y)
under_head = Edges.between(knob.face("stem"), knob.face("shoulder"))
foot = Edges.between(knob.face("base"), knob.face("stem"))
model = knob.fillet(2, under_head).chamfer(1, foot)

for angle in range(30, 390, 60):
    x, y = 39 * cos(radians(angle)), 39 * sin(radians(angle))
    model -= Cylinder(r=17, h=40, anchor=Anchor.BOTTOM).at(x, y)

model -= Cylinder(d=10, h=20, anchor=Anchor.BOTTOM)
