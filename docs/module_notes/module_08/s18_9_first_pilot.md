# S18.9 Settle, Fit, And Improve The First Pilot Run

**Lab step:** [lab-09, Stage 4, S18.9](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) "Settle, Fit, And Improve The First Pilot Run": "Five cycles are the minimum retained after the team's quantitative settling criterion has been satisfied." Done Nov 30.

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1 | Pilot at 100 s with the best usable Stage 3 method | ✅ PI, K_p 25, K_i 0.5 (S18.7 selected) |
| 2 | Numerical tolerances for Δmean, Δamplitude, Δ(unwrapped) phase between successive cycles, justified by measured noise | ✅ Table 1 (set from this run's measured scatter, see note) |
| 3 | Inspect residuals for drift | ✅ Fig. 1 bottom; drift compared with a later window |
| 4 | Apply the test to the rod boundary and the retained sensors before choosing the fit interval | ✅ all six channels tested |
| 5–7 | Don't call it settled from elapsed time; judge from T1 and the test | ✅ |
| 8 | Per sensor: mean, amplitude, phase, uncertainty, residuals | ✅ Table 2, Fig. 1–2 |
| 10–22 | Optimize the waveform with the decision rules | ✅ see "Optimize the waveform" |
| 23 | Exclude the transient, raw file unchanged, justify the interval | ✅ |
| 24 | ≥ 5 complete settled periods | ✅ cycles 13–17 |
| 25 | Plot data and fitted sinusoid for every sensor | ✅ Fig. 2 top |
| 26 | Amplitude vs position, log scale | ✅ Fig. 2 |
| 27 | Unwrapped phase vs position | ✅ Fig. 2 |
| 28 | ≥ 3 rod sensors with measurable amplitude and phase | ✅ T1–T4 (T6 marginal) |
| Save | Fit interval and settling comparisons (S18.10 save list) | ✅ here; experiment plan comes with S18.10 |

## Run

- [angstrom_raw_s18_9_pilot_100_20261130_101535.csv](../../../data/module_08/angstrom_raw_s18_9_pilot_100_20261130_101535.csv) (+ `.events.txt`). PI, K_p 25 PWM/°C, K_i 0.5 PWM/(°C·s), r 2.83, T_set = 40 + 16 sin(2πt/100 s), Hold on. Started 10:15:41, stopped by the operator at 11:38:47 (83.1 min, 49 complete cycles).
- Room before the run: all six sensors 23.0–23.5 °C (idle record, [angstrom_raw_s18_9_pilot_100_20261130_101150.csv](../../../data/module_08/angstrom_raw_s18_9_pilot_100_20261130_101150.csv); first launch, never started).
- Safety: peak TEC 55.5 °C (< 60), peak rod base T1 43.6 °C (< 56). PWM hit ±255 for 15 samples, all in start-up; none in the retained cycles.

## Settling test

**First try (strict, noise-only tolerances):** the cycle-to-cycle test of `settling.py` (|Δmean| ≤ 0.10 °C, |ΔB|/B ≤ 5 %, |Δφ| ≤ 0.05 rad, or 3× white-noise fit uncertainty). It **never settled** in 83 min. The rod sensors wobble 0.05–0.2 °C per cycle, apparently from the room (all sensors shift together at cycles 22, 31, 37–40). For T4 (B = 0.22 °C) a 5 % limit is only 0.01 °C.

**Test used (team decision, Nov 30):** the same cycle-to-cycle comparison, with each channel's tolerance set from its **measured** cycle-to-cycle scatter:
- Calibration window: cycles 25–49 (the second half of the run, well after start-up).
- Tolerance = 3 × robust sd (1.4826 × median absolute deviation) of the changes, never below the original fixed limits.
- All six channels tested. Settled after 2 consecutive passes; the next 5 cycles retained, each must pass.
- Note: these tolerances were chosen **after** seeing this run, because the noise-only tolerances were about 10× tighter than the real room-driven scatter.

**Table 1** — measured scatter and tolerances:

| Channel | median B (°C) | sd Δmean (°C) | sd ΔB/B | sd Δφ (rad) | tol mean (°C) | tol ΔB/B | tol Δφ (rad) |
|---|---|---|---|---|---|---|---|
| TEC | 15.25 | 0.008 | 0.001 | 0.001 | 0.10 | 0.05 | 0.05 |
| T1 | 5.78 | 0.060 | 0.007 | 0.006 | 0.18 | 0.05 | 0.05 |
| T2 | 1.96 | 0.064 | 0.017 | 0.024 | 0.19 | 0.05 | 0.07 |
| T3 | 0.64 | 0.089 | 0.037 | 0.041 | 0.27 | 0.11 | 0.12 |
| T4 | 0.22 | 0.089 | 0.149 | 0.132 | 0.27 | 0.45 | 0.40 |
| T6 | 0.09 | 0.122 | 0.446 | 0.537 | 0.37 | 1.34 | 1.61 |

**Result:** worst change / tolerance first drops below 1 at cycle 9, fails once more at cycle 10, then passes every cycle from 11 to 21. Later failures (cycles 22, 31–33, 38–40) line up with the whole-rod shifts. **Settled after cycle 12; retained cycles 13–17 (t = 1200–1700 s, 20–28 min).** The first 12 cycles (start-up transient) are excluded. The raw file is unchanged.

- Fixed in `settling.py` (Nov 30): once 5 cycles were retained, a later failing cycle used to wipe the retained set. It now stops at 5 retained cycles.

**Fig. 1** — whole run with the retained window, cycle-to-cycle test, residuals of the retained fit:

![S18.9 pilot](../../figures/module_08/s18_9_pilot_100s.png)

**Drift check:** every sensor still warms slowly in the retained window (+0.005 TEC to +0.039 °C/min T6). The latest qualifying window (cycles 44–48, 72–80 min) drifts at the **same** rate (+0.006 to +0.038 °C/min) with the same amplitudes (T1 5.80 vs 5.77, T3 0.655 vs 0.666, T4 0.221 vs 0.233 °C). So the drift is a steady slow trend, likely the room, not leftover start-up, and the fit's linear term absorbs it. Residuals of T3–T6 show a slow ±0.1 °C wander on top.

## Fit of the retained interval

**Table 2** — common time fit (mean + drift + fundamental), cycles 13–17, 734 records. Lag is unwrapped along the rod. u(B), u(φ) are white-noise fit uncertainties.

| Sensor | x (mm) | Mean (°C) | Drift (°C/min) | Amplitude B (°C) | u(B) (°C) | Lag behind TEC (°) | u(φ) (°) | Residual sd (°C) | Measurable |
|---|---|---|---|---|---|---|---|---|---|
| TEC | — | 40.00 | +0.0054 | 15.072 | 0.011 | 0.0 | 0.04 | 0.207 | yes |
| T1 | 0.0 | 37.35 | +0.0123 | 5.774 | 0.005 | 41.2 | 0.05 | 0.096 | yes |
| T2 | 50.3 | 34.80 | +0.0224 | 1.972 | 0.002 | 99.3 | 0.06 | 0.038 | yes |
| T3 | 101.0 | 32.79 | +0.0308 | 0.666 | 0.002 | 160.7 | 0.18 | 0.039 | yes |
| T4 | 150.3 | 31.70 | +0.0386 | 0.233 | 0.002 | 219.0 | 0.55 | 0.043 | yes |
| T6 | 200.9 | 30.79 | +0.0387 | 0.073 | 0.003 | 282.4 | 1.96 | 0.048 | marginal |

- **Measurable** = B ≥ 10 u(B) and u(φ) ≤ 5°. All five pass, but T6's slow residual wander (≈ 0.1 °C) is larger than its 0.073 °C swing (Fig. 2), so T6 is treated as **marginal**. **T1–T4 are solidly measurable (4 ≥ 3 required).**

**Fig. 2** — data and fitted sinusoid for every sensor; amplitude vs position (log); unwrapped phase vs position:

![S18.9 fits](../../figures/module_08/s18_9_pilot_100s_fits.png)

## Optimize the waveform (decision rules)

- **Tracking:** 40 ± 16 °C at 100 s was tracked cleanly: TEC amplitude 15.07 °C (ratio 0.94), mean 40.00 °C, no clipping or saturation after start-up, T1 peak 43.6 °C (well under 56 °C). So **no need to lower T_b to 10 °C or retune**.
- **B_far ≈ B₁/e rule:** B/B₁ = 0.34 at T2 (ln −1.07, ≈ 1/e), 0.115 at T3 (ln −2.16), 0.040 at T4, 0.013 at T6. The 1/e point is near T2 (≈ 50 mm); farther sensors are much smaller than the target.
- **Phase rule (0.5–2 rad from T1):** T2 1.01 rad, T3 2.08 rad, T4 3.10 rad, T6 4.21 rad. Within or at the edge of the target up to T3.
- **Conclusion:** at 100 s the decay length is short (≈ 47 mm), so the far sensors get small. The page's rule is to try a **longer period** next, not a shorter one, which is exactly S18.10 (200 s). Sensor positions stay unchanged (team decision). T_a and T_b stay at 40 and 16 °C.

Code: [s18_9_pilot_analysis.py](../../../code/module8/s18_9_pilot_analysis.py), [settling.py](../../../code/module8/settling.py)
