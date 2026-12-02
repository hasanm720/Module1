# S18.8 Compare The Measured Boundary Responses

**Lab step:** [lab-09, Stage 3, S18.8](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) "Compare The Measured Boundary Responses". Done Nov 28 (analysis of existing runs).

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1 | State the settings above the tables | ✅ |
| 2 | **Table 1:** 100 s waveform shape (zero-centered, positive-only) | ✅ |
| 3 | **Table 2:** 100 s tracking (feedforward, P only, selected PI) | ✅ |
| 4 | Residual = TEC − fitted sinusoid; residual amplitude = ½ peak-to-peak; mean error = measured − requested mean | ✅ |
| 5 | Link the saved PWM traces; for 200/300 s cite initial and selected PI rows and what changed | ✅ |
| 6 | Q1: sinusoidal PWM → sinusoidal TEC? effect of heating branch | ✅ Fig. 1 |
| 7 | Q2: tracking vs criteria stated in advance; limits of feedforward/P; what I improved; why tuning; safety limits | ✅ Fig. 2 |
| 8 | Stop rule: ≥ 3 settled cycles per method | ✅ every fit uses the last 3 complete cycles |

## Settings

- Period 100 s for all five runs. Fits: mean + drift + fundamental over the last 3 complete cycles.
- Waveform runs: raw PWM, no feedback. S18.3 u = 0 + 50 sin ωt; S18.4 u = 34 + 30 sin ωt.
- Tracking runs: T_set = 40 + 16 sin ωt. Feedforward u = 33.9 + 30.1 sin ωt; P only K_p 16; selected PI K_p 25, K_i 0.5 PWM/(°C·s).
- **Criteria (team, set Nov 18 before the S18.7 runs):** |mean error| ≤ 1 °C, amplitude ratio 0.90–1.10, |phase lag| ≤ 20°.
- PWM traces: the `signed_pwm` column of each linked run CSV.

## Q1. Did sinusoidal PWM produce a sinusoidal TEC temperature?

**Table 1** — waveform shape ([s18_8_waveform_shape.md](../../../tables/module_08/s18_8_waveform_shape.md)):

| 100 s waveform-shape trial | Run link | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---|---|---|
| Zero-centered PWM (S18.3) | [angstrom_raw_s18_3_zero_100_20261116_110514.csv](../../../../data/module_08/angstrom_raw_s18_3_zero_100_20261116_110514.csv) | 4.24 | 0.54 |
| Positive-only PWM (S18.4) | [angstrom_raw_s18_4_positive_100_20261118_101610.csv](../../../../data/module_08/angstrom_raw_s18_4_positive_100_20261118_101610.csv) | 3.53 | 0.07 |

**Fig. 1** — TEC, PWM and residual for both drives:

![S18.8 waveform shape](../../../figures/module_08/s18_8_waveform_shape.png)

- **Positive-only: yes.** Residual 0.07 °C on 3.53 °C (2 %), no visible harmonic.
- **Zero-centered: mostly, but distorted.** Residual 0.54 °C on 4.24 °C (13 %), repeating twice per cycle.
- **Why:** crossing zero switches between heating (χh = 0.53 °C/PWM) and cooling (χc = 0.19 °C/PWM), so the half-cycles respond differently. Staying on the heating branch keeps one χh all cycle, so the response stays linear and sinusoidal.

## Q2. How closely did the TEC follow the requested temperature?

**Table 2** — tracking ([s18_8_tracking.md](../../../tables/module_08/s18_8_tracking.md)):

| 100 s tracking trial | Run link | Mean error (°C) | Fitted / requested amplitude | Phase lag relative to setpoint (°) | RMS tracking error (°C) |
|---|---|---|---|---|---|
| Feedforward (S18.6) | [angstrom_raw_s18_6_feedforward_100_20261118_110221.csv](../../../../data/module_08/angstrom_raw_s18_6_feedforward_100_20261118_110221.csv) | +1.49 | 0.230 | 71.4 | 10.89 |
| P only (S18.7) | [angstrom_raw_s18_7_100_P_20261123_100206.csv](../../../../data/module_08/angstrom_raw_s18_7_100_P_20261123_100206.csv) | −1.90 | 0.791 | 22.2 | 4.92 |
| Selected PI (S18.7) | [angstrom_raw_s18_7_100_PI2_20261123_103545.csv](../../../../data/module_08/angstrom_raw_s18_7_100_PI2_20261123_103545.csv) | 0.00 | 0.944 | 17.2 | 3.35 |

**Fig. 2** — TEC vs setpoint, last 3 settled cycles:

![S18.8 tracking](../../../figures/module_08/s18_8_tracking.png)

- **Only the selected PI meets all three criteria.**
- **Feedforward fails** (ratio 0.23, lag 71°, mean +1.5 °C): limited by the TEC's thermal lag, which the steady-state calibration ignores.
- **P only fails** (mean −1.9 °C, ratio 0.79): P needs a nonzero error to supply power, so it droops.
- **Integral action** removed the mean error (−1.9 → 0.00 °C) and raised the ratio (0.79 → 0.95), but at K_p 16 the lag stayed 25°. **That is why tuning was needed:** K_p 16 → 25 cut the lag to 17° and RMS to 3.35 °C.
- **200 and 300 s** ([S18.7 trial log](../../../tables/module_08/s18_7_trial_log.md)): the initial PI there was the selected 100 s gains (K_p 25, K_i 0.5) and it was also the selected row, with nothing changed: 200 s ratio 0.989, lag 9.8°; 300 s ratio 1.002, lag 6.5°. At 100 s: initial PI 16/0.5 (lag 25.3°, fails) → selected 25/0.5 (lag 17.2°, meets).
- **Limiting factor:** the remaining 17° lag at 100 s comes from thermal lag plus finite K_p. No safety limit blocked the target: PWM saturated only in start-up, TEC peaked at 56.5 °C (< 60), rod base at 46.5 °C (< 56).

Code: [s18_8_comparison.py](../../../../code/module8/s18_8_comparison.py)
