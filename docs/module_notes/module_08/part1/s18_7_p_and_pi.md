# S18.7 Repeat With P And PI Control

**Lab step:** [lab-09, Stage 3, S18.7](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) "Repeat With P And PI Control". Done Nov 23.

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1–2 | P only, then PI at the same K_p (only K_i changed) | ✅ |
| 3–4 | Tune toward 16 °C amplitude, zero lag, mean 40 °C; stop when tolerances met | ✅ met at all periods |
| 5 | Check saturation and unsafe transients | ✅ |
| 6 | Test 100, 200, 300 s; previous gains first; record retuning | ✅ no retuning needed |
| 7 | Keep unsuccessful trials | ✅ |
| 8–9 | Per gain pair: gains + units, sample interval, mean, ratio, lag, RMS, saturation; **trial log table** | ✅ Table 1 |

## Settings

- T_set = 40 + 16 sin(2πt/τ). Control law as on the page, no feedforward term: u = K_p·e (+ K_i∫e dt), e = T_set − T_TEC. Negative commands × r = χh/χc = 2.83, then clamp ±255; anti-windup in PI.
- **Units:** K_p in PWM counts per °C; K_i in PWM counts per (°C·s).
- **Tolerances (team, reported in S18.8):** |mean − 40| ≤ 1 °C, amplitude ratio 0.90–1.10, |phase lag| ≤ 20°.
- Fit: common time fit over the last 3 complete cycles; ratio = fitted amplitude / 16 °C; lag behind the setpoint; RMS of T_TEC − T_set over the same interval.
- Runs: 100 s × 8 cycles, 200 s × 6, 300 s × 6, all ended DONE.

**Table 1** — trial log ([s18_7_trial_log.md](../../../tables/module_08/s18_7_trial_log.md)):

| Period (s) | Trial | K_p | K_i | Sample interval (s) | Mean TEC (°C) | Amplitude ratio (fitted / requested) | Phase lag (°) | RMS tracking error (°C) | PWM saturation | Run link and notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 100 | P only | 16 | 0 | 0.68 | 38.10 | 0.791 | 22.2 | 4.92 | yes: 5 samples, all start-up, 0–3 s | [angstrom_raw_s18_7_100_P_20261123_100206.csv](../../../../data/module_08/angstrom_raw_s18_7_100_P_20261123_100206.csv); misses tolerances |
| 100 | Initial PI | 16 | 0.5 | 0.68 | 40.00 | 0.950 | 25.3 | 4.88 | yes: 2 samples, all start-up, 1–2 s | [angstrom_raw_s18_7_100_PI1_20261123_102111.csv](../../../../data/module_08/angstrom_raw_s18_7_100_PI1_20261123_102111.csv); misses tolerances (lag); same K_p as P only |
| 100 | PI tuning trial | 25 | 0.5 | 0.68 | 40.00 | 0.944 | 17.2 | 3.35 | yes: 6 samples, all start-up, 0–3 s | [angstrom_raw_s18_7_100_PI2_20261123_103545.csv](../../../../data/module_08/angstrom_raw_s18_7_100_PI2_20261123_103545.csv); meets; **selected for 100 s**; K_p 16 → 25 to cut the lag |
| 200 | PI with selected 100 s gains | 25 | 0.5 | 0.68 | 40.00 | 0.989 | 9.8 | 1.93 | no | [angstrom_raw_s18_7_200_PI_20261123_104956.csv](../../../../data/module_08/angstrom_raw_s18_7_200_PI_20261123_104956.csv); meets; **selected for 200 s**; no retuning |
| 300 | PI with selected 200 s gains | 25 | 0.5 | 0.68 | 40.00 | 1.002 | 6.5 | 1.28 | yes: 2 samples, all start-up, ≈ 1 s | [angstrom_raw_s18_7_300_PI_20261123_111056.csv](../../../../data/module_08/angstrom_raw_s18_7_300_PI_20261123_111056.csv); meets; **selected for 300 s**; no retuning |

The "retuning if needed" rows at 200 and 300 s were not needed: the previous gains already met every tolerance.

**Fig. 1** — TEC vs setpoint, last 2 cycles of each trial:

![S18.7 trials](../../../figures/module_08/s18_7_trials.png)

## Results

- **P → PI, same K_p:** integral action removed the mean droop (38.1 → 40.0 °C) and raised the ratio (0.79 → 0.95); the lag did not improve (22° → 25°).
- **K_p 16 → 25:** lag 25° → 17°, RMS 4.9 → 3.4 °C, ratio unchanged.
- Longer periods track better with the same gains: lag 17° → 10° → 6.5°.
- **Safety:** PWM hit ±255 only during start-up (≤ 6 samples, first 3 s), never in settled cycles. Peak TEC 56.5 °C (< 60 °C shutdown); peak rod base T1 46.5 °C (< 56 °C limit). No safety stops.

Code: [s18_7_analysis.py](../../../../code/module8/s18_7_analysis.py)
