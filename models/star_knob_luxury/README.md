<!-- Made by `python -m catalog update`; change model.py instead. -->
# Star knob, Luxury

The star knob with round edges beside the grips and around the top.

The rest is the same as the standard star knob.

| SolidCraft | MitCAD |
| --- | --- |
| ![SolidCraft](solidcraft.png) | ![MitCAD](mitcad.png) |

| | Solids | Volume (mm³) | Size (mm) |
| --- | --- | --- | --- |
| Expected | 1 | 41,629.368 | 54 x 49.769 x 35 |
| SolidCraft | 1 | 41,629.299 | 54 x 49.77 x 35 |
| MitCAD | 1 | 41,629.299 | 54 x 49.77 x 35 |

**Where the expected values come from.** Measured in the CBPF catalog on the same knob, made separately with CadQuery 2.8.0. SolidCraft and MitCAD both measure 0.07 mm³ less, and agree with each other. The CBPF catalog accepted that difference, with a limit of 0.1 mm³ for this variant.

- Model: [model.py](model.py)
- Design: [tutorial on YouTube](https://www.youtube.com/watch?v=4-Mcu9bwIks), and the Luxury variant of `star_knob` in the CBPF catalog
- Measured with CBF [`fc049ed`](https://github.com/brainboxemb/lib.py.cad.cbf/tree/fc049ede2f86d5f870a438a54875f78bd44b6e1b)

## Waits for CBF

- A circular pattern for the six grips and the round edges beside them. Now a loop.
- One model with a choice of finish. Now this file repeats the standard star knob.

## Not here yet

- The technical drawing.
