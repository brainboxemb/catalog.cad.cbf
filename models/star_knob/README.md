<!-- Made by `python -m catalog update`; change model.py instead. -->
# Star knob

A hand knob with six grips, a round top and a blind hole underneath.

| SolidCraft | MitCAD |
| --- | --- |
| ![SolidCraft](solidcraft.png) | ![MitCAD](mitcad.png) |

| | Solids | Volume (mm³) | Size (mm) |
| --- | --- | --- | --- |
| Expected | 1 | 41,762.778 | 54 x 50.282 x 35 |
| SolidCraft | 1 | 41,762.778 | 54 x 50.282 x 35 |
| MitCAD | 1 | 41,762.778 | 54 x 50.282 x 35 |

**Where the expected values come from.** Calculated in the CBPF catalog, apart from any CAD program: two cylinders and the cap of a sphere, minus the six grips (integrated numerically), the hole and the chamfer, plus the fillet.

- Model: [model.py](model.py)
- Design: [tutorial on YouTube](https://www.youtube.com/watch?v=4-Mcu9bwIks), and `star_knob` in the CBPF catalog
- Measured with CBF [`fc049ed`](https://github.com/brainboxemb/lib.py.cad.cbf/tree/fc049ede2f86d5f870a438a54875f78bd44b6e1b)

## Waits for CBF

- A circular pattern for the six grips. Now a loop calculates where each one is.

## Not here yet

- The technical drawing.
