"""A wall hook with a sloping support, two screw holes and a hole for the screwdriver.

The screwdriver goes through the support to reach the lower screw. How much the hook can
carry was not tested.

---
title: Wall hook
source: >-
  [tutorial on YouTube](https://www.youtube.com/watch?v=u6nD9K8C_T0),
  and `wall_hook` in the CBPF catalog
expected:
  solids: 1
  volume: 10142.262488640554
  minimum: [0, -7.5, 0]
  maximum: [32, 7.5, 57]
  reason: >-
    The size follows from the sizes in the model. The volume is the one of the STEP file
    that the CBPF catalog keeps as its reference. An older version of SolidCraft made
    that file, so this value was not calculated by hand.
waits_for_cbf:
  - A linear pattern for the two screw holes. Now a loop places each part of a hole.
not_here_yet:
  - The technical drawing.
"""

from math import sqrt

from cbf import Anchor, Axis, Cone, Cylinder, Edges, Outline, Plane, Sketch

height, thickness, rib = 57, 15, 6
bar = height - 25  # the height of the top of the bar
diagonal = rib * sqrt(2)  # the slope is as thick as a rib

with Sketch(Plane.XZ) as front:
    (
        Outline(0, 0)
        .right(rib)
        .line_to(32, 26)
        .up(16)
        .left(rib)
        .down(10)
        .left(20)
        .up(25)
        .left(rib)
        .close()
    )

with Sketch(Plane.XZ) as triangle:
    (
        Outline(rib, diagonal)
        .line_to(bar - diagonal, bar - rib, radius=2)
        .line_to(rib, bar - rib, radius=2)
        .close(radius=2)
    )

hook = front.extrude(thickness, centered=True)
hook = hook.fillet(2, Edges.along(hook))
window = triangle.extrude(thickness, centered=True)
access = Cylinder(d=8, h=26, axis=Axis.X, anchor=Anchor.LEFT).at(x=rib, z=17)

model = hook - window - access
model = model.chamfer(1.5, Edges.around(hook.top), Edges.around(hook.bottom))

screw = Cylinder(d=4.2, h=rib, axis=Axis.X, anchor=Anchor.LEFT)
sink = Cone(d=4.2, top_d=6.2, h=1, axis=Axis.X, anchor=Anchor.LEFT)
relief = Cone(d=4.8, top_d=4.2, h=0.3, axis=Axis.X, anchor=Anchor.LEFT)
for z in (17, 47):
    model -= screw.move(z=z) + sink.move(x=rib - 1, z=z) + relief.move(z=z)
