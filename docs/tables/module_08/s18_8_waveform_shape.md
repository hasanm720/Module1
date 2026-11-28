# S18.8 — 100 s waveform-shape comparison

**Lab step:** lab-09, Stage 3, S18.8 "Compare the Measured Boundary Responses": "Did sinusoidal PWM produce a sinusoidal TEC temperature?" Compare the zero-centered and positive-only drives.

**Method:** raw PWM, no feedback, 100 s period. Common time fit (mean + drift + fundamental) over the last 3 complete cycles. Residual amplitude = half the peak-to-peak of (TEC − fit) over the same cycles.

| 100 s waveform-shape trial | Run link | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---|---|---|
| Zero-centered PWM (S18.3), u = 0 + 50 sin ωt | [angstrom_raw_s18_3_zero_100_20261116_110514.csv](../../../data/module_08/angstrom_raw_s18_3_zero_100_20261116_110514.csv) | 4.24 | 0.54 |
| Positive-only PWM (S18.4), u = 34 + 30 sin ωt | [angstrom_raw_s18_4_positive_100_20261118_101610.csv](../../../data/module_08/angstrom_raw_s18_4_positive_100_20261118_101610.csv) | 3.53 | 0.07 |

Residual / fundamental: 13 % (zero-centered) vs 2 % (positive-only).

**Code:** [s18_8_comparison.py](../../../code/module8/s18_8_comparison.py). **Figure:** [s18_8_waveform_shape.png](../../figures/module_08/s18_8_waveform_shape.png)
