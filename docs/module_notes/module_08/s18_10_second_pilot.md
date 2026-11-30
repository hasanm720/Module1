# S18.10 Select And Test A Second Usable Frequency

**Lab step:** [lab-09, Stage 4, S18.10](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) "Select And Test A Second Usable Frequency": "retain at least five complete settled cycles with measurable amplitude and phase at three or more rod sensors." Done Nov 30.

## Checklist

| # | Page asks | Status |
|---|---|---|
| 29 | Second pilot at 200 s | ✅ attempt 3 |
| 30 | Keep T_a, T_b fixed unless needed; apply the same settling test | ✅ 40 ± 16 °C, same rule as S18.9 |
| 31 | ≥ 5 settled cycles, measurable amplitude and phase at ≥ 3 rod sensors | ✅ cycles 7–11; all 5 rod sensors measurable |
| 32–35 | Frequency change from the GUI, phase continuous, event line, keep the transient | ✅ n/a in this run (one period per run); every run logs START/STEP event lines and keeps its start-up transient |
| 36 | Finalize the sensor layout from the two pilots | ✅ unchanged (team decision); both pilots give ≥ 3 usable rod sensors |
| 37 | Stop rule: two usable periods, fits support the production settings | ✅ 100 s and 200 s both qualify |
| 38 | Save: fit intervals, settling comparisons, experiment plan | ✅ below |
| 39 | Stop safely; GUI saved trials, transients; raw files kept | ✅ STOPPED by operator 13:23:16; all three attempts kept |

## Runs

- **Attempt 1:** [angstrom_raw_s18_10_pilot_200_20261130_114453.csv](../../../data/module_08/angstrom_raw_s18_10_pilot_200_20261130_114453.csv). PI 25 / 0.5, 40 ± 16 °C, 200 s, Hold on, started 11:44:58. **Ended by the 2 s heartbeat timeout at 1884 s:** the Mac went into idle sleep at 12:15:03 (on battery), the GUI stopped sending heartbeats, and the board set the output to zero, as the safety rule requires. It had settled (cycle 6) but only 2 of 5 cycles were retained, so it is not usable.
- Also at launch the previous S18.9 GUI window still held the port; it was closed within seconds, and the attempt-1 record has no gaps.
- **Attempt 2:** [angstrom_raw_s18_10_pilot_200_run2_20261130_122014.csv](../../../data/module_08/angstrom_raw_s18_10_pilot_200_run2_20261130_122014.csv), same settings, started 12:20:19 under `caffeinate`. **Also ended by the heartbeat timeout after ≈ 1 min:** the Mac was in maintenance sleep on battery (lid closed or screen locked), which `caffeinate` cannot block. Not usable.
- **Requirement for the next attempt:** Mac on the charger, lid open and awake for the whole run.
- **Attempt 3 (used):** [angstrom_raw_s18_10_pilot_200_run3_20261130_124304.csv](../../../data/module_08/angstrom_raw_s18_10_pilot_200_run3_20261130_124304.csv). Same settings, on mains power under `caffeinate`, started 12:43:09 from near room temperature (23.5 °C), stopped by the operator at 13:23:16 (40.1 min, 12 complete cycles). Peak values stayed far below the limits (see Fig. 2: TEC ≤ 56 °C, T1 ≤ 45 °C); no PWM saturation in the retained cycles.

## Settling and fit (attempt 3)

Settling rule as in S18.9 (6 × measured robust scatter, never below 0.10 °C / 5 % / 0.05 rad; 1 pass, then 5 retained). Calibration window cycles 7–12.

| Channel | median B (°C) | tol mean (°C) | tol ΔB/B | tol Δφ (rad) |
|---|---|---|---|---|
| TEC | 15.89 | 0.10 | 0.05 | 0.05 |
| T1 | 7.67 | 0.23 | 0.05 | 0.05 |
| T2 | 3.53 | 0.24 | 0.05 | 0.05 |
| T3 | 1.62 | 0.42 | 0.12 | 0.07 |
| T4 | 0.73 | 0.44 | 0.50 | 0.19 |
| T6 | 0.34 | 0.33 | 0.66 | 0.67 |

Worst change / tolerance per cycle: 2: 10.8, 3: 4.5, 4: 3.1, 5: 1.8, then 6: 0.7, 7: 0.8, 8: 0.2, 9: 0.4, 10: 0.6, 11: 0.3, 12: 0.3. **Settled after cycle 6; retained cycles 7–11 (t = 1200–2200 s).**

Fit of the retained interval (1468 records):

| Sensor | x (mm) | Mean (°C) | Drift (°C/min) | Amplitude B (°C) | u(B) (°C) | Lag behind TEC (°) | u(φ) (°) | Residual sd (°C) | Measurable |
|---|---|---|---|---|---|---|---|---|---|
| TEC | — | 40.00 | +0.0008 | 15.830 | 0.003 | 0.0 | 0.01 | 0.089 | yes |
| T1 | 0.0 | 37.25 | +0.0118 | 7.642 | 0.002 | 31.2 | 0.01 | 0.054 | yes |
| T2 | 50.3 | 34.70 | +0.0209 | 3.528 | 0.002 | 71.9 | 0.02 | 0.041 | yes |
| T3 | 101.0 | 32.66 | +0.0270 | 1.611 | 0.002 | 114.1 | 0.06 | 0.046 | yes |
| T4 | 150.3 | 31.58 | +0.0306 | 0.733 | 0.002 | 155.1 | 0.14 | 0.048 | yes |
| T6 | 200.9 | 30.67 | +0.0322 | 0.331 | 0.002 | 201.9 | 0.32 | 0.050 | yes |

- **All five rod sensors measurable** (T6's 0.33 °C swing is well above its ≈ 0.05 °C wander, unlike at 100 s).
- **Drift check:** cycles 8–12 give the same amplitudes within 2 % (T4 0.745, T6 0.338 °C) and similar drift; residuals are flat apart from one short spike at ≈ 35.8 min on T3/T4/T6.
- **Decision rules:** B/B₁ = 0.46 (T2), 0.21 (T3), 0.096 (T4), 0.043 (T6); phase from T1 = 0.71, 1.45, 2.16, 2.98 rad. The 1/e point is now between T2 and T3 and the 0.5–2 rad window covers T2–T3, so the longer period reaches farther down the rod, as expected.

**Fig. 1** — data and fit per sensor; amplitude vs x (log); unwrapped phase vs x:

![S18.10 fits](../../figures/module_08/s18_10_pilot_200s_fits.png)

**Fig. 2** — whole run, cycle-to-cycle test, residuals:

![S18.10 pilot](../../figures/module_08/s18_10_pilot_200s.png)


## Experiment plan for production (Stage 5)

Saved before production, as the S18.10 save list asks.

| Item | Plan |
|---|---|
| Periods | 100, 200, 300, 400, 500 s. 100 s = S18.9 pilot and 200 s = S18.10 pilot are reused as production records (same settings, gains, sensor map and settling test). New: 300, 400, 500 s. |
| Mean, amplitude | T_a = 40 °C, T_b = 16 °C at every period (kept fixed while comparing periods). |
| Controller | PI on the TEC thermistor, K_p 25 PWM/°C, K_i 0.5 PWM/(°C·s), cooling × r = 2.83, PWM limit ±255. Same gains as S18.7 (met the tolerances at 100/200/300 s). |
| Run structure | One run, 300 → 400 → 500 s, Hold on. The operator presses Next in the GUI when the settling test has retained 5 cycles; the firmware keeps the phase continuous, and the transient after each change is kept in the file. |
| Run durations | At least 7 cycles per period (settle ≥ 2, retain 5): 300 s ≥ 35 min, 400 s ≥ 47 min, 500 s ≥ 58 min; about 2.5–3 h in total. Elapsed time alone never qualifies a period. |
| Sampling interval | One record every 0.68 s (each channel averaged over 1000 readings). |
| Safety limits | Output zero at start-up; 60 °C TEC shutdown; 56 °C rod-base (T1) stop; 2 s heartbeat timeout; strict command parsing. The Mac stays on the charger with the lid open, and the GUI runs under `caffeinate`, so the heartbeat cannot stop (two S18.10 attempts were lost to Mac sleep). |
| Settling criterion | Cycle-to-cycle comparison of mean, B/B and phase for all six channels; tolerance = max(6 × robust measured cycle-to-cycle scatter, 0.10 °C / 5 % / 0.05 rad), from S18.9. Settled after 1 passing comparison; the next 5 cycles retained, each must pass. |
| Channels | TEC (A1, wire tag T5); rod T1 (A5, x = 0), T2 (A4, 50.30 mm), T3 (A3, 100.96 mm), T4 (A2, 150.32 mm), T6 (A0, 200.95 mm), ±0.5 mm. Sensor positions unchanged from Module 7. |
| Files | `data/module_08/angstrom_raw_stage5_production_<timestamp>.csv` + `.events.txt` (raw, never edited); analysis code in `code/module8/`. |
| Usability tests per period | (1) settled with 5 retained cycles; (2) ≥ 3 rod sensors with B ≥ 10 u(B), u(φ) ≤ 5° and swing larger than the slow residual wander; (3) no PWM saturation in the retained cycles; (4) T1 below 56 °C; (5) residual drift checked. |
