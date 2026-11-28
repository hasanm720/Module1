# S18.8 Compare the Measured Boundary Responses

**Lab step:** lab-09, Stage 3, S18.8 "Compare the Measured Boundary Responses".

- Tables: [s18_8_waveform_shape.md](../../tables/module_08/s18_8_waveform_shape.md), [s18_8_tracking.md](../../tables/module_08/s18_8_tracking.md). Figures: [s18_8_waveform_shape.png](../../figures/module_08/s18_8_waveform_shape.png), [s18_8_tracking.png](../../figures/module_08/s18_8_tracking.png). Code: [s18_8_comparison.py](../../../code/module8/s18_8_comparison.py).
- Stop rule met: every method has ≥ 3 settled cycles (all fits use the last 3 complete cycles).

**Q1. Did sinusoidal PWM produce a sinusoidal TEC temperature?**
- Positive-only: yes. Residual 0.07 °C on a 3.53 °C fundamental (2 %), with no visible harmonic.
- Zero-centered: mostly, but distorted. Residual 0.54 °C on 4.24 °C (13 %), repeating twice per cycle.
- Why: crossing zero switches the TEC between heating (χh = 0.53 °C/PWM) and cooling (χc = 0.19 °C/PWM), so the two half-cycles respond differently. Staying on the heating branch keeps one χh all cycle, so the response stays linear and sinusoidal.

**Q2. How closely did the TEC follow the requested temperature?** (criteria: |mean error| ≤ 1 °C, ratio 0.90–1.10, |lag| ≤ 20°)
- Feedforward: fails. Ratio 0.23, lag 71°, mean +1.5 °C. It is limited by the TEC's thermal lag (one-lump low-pass), which the steady-state calibration ignores.
- P only (Kp 16): fails. Mean droop −1.9 °C and ratio 0.79, because P needs a nonzero error to supply any power.
- PI: integral action removed the mean error (−1.9 → 0.00 °C) and raised the ratio (0.79 → 0.95), but the lag stayed at 25° with Kp 16. That is why tuning was needed: raising Kp to 25 cut the lag to 17° and the RMS to 3.35 °C.
- Before/after trials ([s18_7_trial_log.md](../../tables/module_08/s18_7_trial_log.md)): initial PI 16/0.5 (lag 25.3°, fails) → selected PI 25/0.5 (lag 17.2°, meets).
- Other periods, same gains, no retuning: 200 s ratio 0.989, lag 9.8°; 300 s ratio 1.002, lag 6.5°. Selected gains Kp 25, Ki 0.5 at 100, 200 and 300 s.
- Limiting factor: the remaining 17° lag at 100 s comes from the TEC's thermal lag plus finite Kp. PWM saturated only during start-up, so the drive limit was not the issue.
