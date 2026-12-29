"""A hand knob with six grips, a round top and a blind hole underneath.

Other models can use the knob with `import star_knob`, as `star_knob.StarKnob(bore=12)`.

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
not_here_yet:
  - The technical drawing.
"""

from math import sqrt

from cbf import Anchor, Axis, Circular, Cylinder, Edges, Outline, Plane, Sketch, Solid


class StarKnob(Solid):
    """A star knob that stands on the origin."""

    height, rim_height = 35, 16
    head, stem = 27, 14  # radius
    crown = 130  # radius of the round top
    bore, depth = 10, 20
    grips = 6
    luxury = False  # round edges beside the grips and around the top

    def build(self):
        knob = self.outline().revolve(Axis.Y)
        rim, top = knob.face("rim"), knob.face("crown")
        under_head = Edges.between(knob.face("stem"), knob.face("shoulder"))
        foot = Edges.between(knob.face("base"), knob.face("stem"))

        grip = Cylinder(r=17, h=40, anchor=Anchor.BOTTOM).at(y=39)
        grips = grip.pattern(Circular(self.grips))
        bore = Cylinder(d=self.bore, h=self.depth, anchor=Anchor.BOTTOM)

        if self.luxury:
            # These go first, so that the edge of the top runs on smoothly.
            knob = (knob - grips).fillet(2, Edges.between(rim, grips.side))
            knob = knob.fillet(2, Edges.around(top))
        knob = knob.fillet(2, under_head).chamfer(1, foot)
        if not self.luxury:
            knob -= grips
        return knob - bore

    def outline(self):
        """Draw half of the knob, from the middle of the bottom to the top."""
        shoulder_height = self.height - self.drop(self.head) - self.rim_height
        half = self.head / 2
        with Sketch(Plane.XZ) as profile:
            (
                Outline(0, 0)
                .right(self.stem, name="base")
                .up(shoulder_height, name="stem")
                .right(self.head - self.stem, name="shoulder")
                .up(self.rim_height, name="rim")
                .arc_to(
                    *(0, self.height),
                    through=(half, self.height - self.drop(half)),
                    name="crown",
                )
                .close()
            )
        return profile

    def drop(self, x):
        """Return how far the crown is below its middle."""
        return self.crown - sqrt(self.crown**2 - x**2)


model = StarKnob()
