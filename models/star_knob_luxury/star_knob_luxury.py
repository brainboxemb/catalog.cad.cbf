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
not_here_yet:
  - The technical drawing.
"""

import star_knob

model = star_knob.StarKnob(luxury=True)
