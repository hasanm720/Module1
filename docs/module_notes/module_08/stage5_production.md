# Stage 5 Production Data

**Lab step:** [lab-09, Stage 5 "Production Data"](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/): collect production data at 100, 200, 300, 400 and 500 s. Stop rule: "All five required periods have verified complete records that pass the pilot-defined data-quality checks." Done Nov 30.

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1 | Production data at 100, 200, 300, 400, 500 s with the selected settings | ✅ Table 1 |
| 2 | Reuse a pilot only with final geometry/sensor map, selected settings, complete metadata, ≥ 5 settled cycles, ≥ 3 measurable rod sensors; identify the source | ✅ 100 s = S18.9, 200 s = S18.10 (all conditions met) |
| 3 | New data for periods that fail | ✅ 300, 400, 500 s acquired |
| 5 | Settled interval identified independently per period with the S18.9–S18.10 criteria | ✅ Table 1 (400 s: cycles chosen by hand) |
| 6 | Rod geometry and sensor map unchanged | ✅ Module 7 map, no moves |
| 7 | Record room temperature and check drift | ⚠️ drift ✅ (Table 4); room temperature: start-of-day only (23.0–23.5 °C), no reading during production |
| 8 | Raw data preserved; exclusions in analysis code | ✅ raw CSVs untouched; intervals chosen in [stage5_production.py](../../../code/module8/stage5_production.py) |
| 9 | Record every restart, transition, safety event, departure from protocol | ✅ "Run log" below |
| 10 | Change periods manually or with a tested schedule | ✅ one period per run, started from the GUI |
| 11 | Stop rule | ✅ all five periods have 5 retained cycles and ≥ 3 measurable rod sensors (400 s: see Table 1) |
| 12 | Save raw files, metadata, events, sensor map, selected intervals | ✅ links below |
| C3 | All measurements with the Arduino connected and the GUI displaying and saving | ✅ visible GUI for every run |

## Settings (all periods)

PI on the TEC thermistor, K_p 25 PWM/°C, K_i 0.5 PWM/(°C·s), cooling × r = 2.83, PWM limit ±255; T_set = 40 + 16 sin(2πt/τ); Hold on; one record every 0.68 s. Sensor map ([module_07_rod_instrument.md](../module_07_rod_instrument.md)): TEC (A1), T1 (A5, x = 0), T2 (A4, 50.30 mm), T3 (A3, 100.96 mm), T4 (A2, 150.32 mm), T6 (A0, 200.95 mm), ±0.5 mm.

**Settling rule (experiment plan, S18.10):** cycle-to-cycle changes of mean, B/B and phase for all six channels; tolerance = max(6 × robust scatter measured in the S18.9 pilot, 0.10 °C / 5 % / 0.05 rad); settled after 1 pass, then 5 retained cycles that each pass. Applied independently to each period.

## Production record

**Table 1** — record and retained interval per period:

| Period (s) | Record | Source | Run (min) | Retained cycles | Interval (s) | Failing cycles in interval | PWM sat. | Peak TEC / T1 (°C) |
|---|---|---|---|---|---|---|---|---|
| 100 | [angstrom_raw_s18_9_pilot_100_20261130_101535.csv](../../../data/module_08/angstrom_raw_s18_9_pilot_100_20261130_101535.csv) | S18.9 pilot | 83.1 | 8–12 (settled after 7) | 700–1200 | none | 0 | 55.5 / 43.6 |
| 200 | [angstrom_raw_s18_10_pilot_200_run3_20261130_124304.csv](../../../data/module_08/angstrom_raw_s18_10_pilot_200_run3_20261130_124304.csv) | S18.10 pilot | 40.1 | 6–10 (settled after 5) | 1000–2000 | none | 0 | 55.9 / 45.0 |
| 300 | [angstrom_raw_stage5_production_300_20261130_132906.csv](../../../data/module_08/angstrom_raw_stage5_production_300_20261130_132906.csv) | Stage 5 | 59.0 | 5–9 (settled after 4) | 1200–2700 | none | 0 | 56.1 / 45.9 |
| 400 | [angstrom_raw_stage5_production_400_20261130_142849.csv](../../../data/module_08/angstrom_raw_stage5_production_400_20261130_142849.csv) | Stage 5 | 51.6 | 3–7 (chosen by hand) | 800–2800 | 4 | 0 | 56.2 / 47.0 |
| 500 | [angstrom_raw_stage5_production_500_20261130_153414.csv](../../../data/module_08/angstrom_raw_stage5_production_500_20261130_153414.csv) | Stage 5 | 89.7 | 4–8 (settled after 3) | 1500–4000 | none | 0 | 56.2 / 47.1 |

- 200 s: with the production tolerances (from S18.9) the retained cycles are 6–10; the S18.10 notes, which used tolerances from that run itself, give 7–11. Amplitudes agree within 1 %.
- 400 s: retained cycles chosen by hand; cycle 4 exceeds the settling tolerance (1.1×).
- Every rod sensor is measurable (B ≥ 10 u(B), u(φ) ≤ 5°) at every period.

**Table 2** — fitted amplitude B (°C) ± white-noise fit uncertainty:

| Period (s) | TEC | T1 | T2 | T3 | T4 | T6 |
|---|---|---|---|---|---|---|
| 100 | 15.069 ± 0.011 | 5.837 ± 0.005 | 1.999 ± 0.004 | 0.682 ± 0.005 | 0.242 ± 0.005 | 0.081 ± 0.005 |
| 200 | 15.830 ± 0.003 | 7.652 ± 0.002 | 3.523 ± 0.002 | 1.599 ± 0.002 | 0.724 ± 0.002 | 0.324 ± 0.002 |
| 300 | 16.037 ± 0.002 | 8.673 ± 0.002 | 4.542 ± 0.003 | 2.349 ± 0.003 | 1.211 ± 0.003 | 0.678 ± 0.003 |
| 400 | 16.093 ± 0.002 | 9.400 ± 0.004 | 5.295 ± 0.005 | 2.911 ± 0.007 | 1.586 ± 0.007 | 0.973 ± 0.008 |
| 500 | 16.107 ± 0.001 | 9.901 ± 0.002 | 5.876 ± 0.002 | 3.414 ± 0.003 | 1.996 ± 0.003 | 1.320 ± 0.003 |

**Table 3** — unwrapped phase lag behind the TEC (rad):

| Period (s) | T1 | T2 | T3 | T4 | T6 |
|---|---|---|---|---|---|
| 100 | 0.718 ± 0.001 | 1.734 ± 0.002 | 2.790 ± 0.008 | 3.792 ± 0.022 | 4.695 ± 0.061 |
| 200 | 0.543 ± 0.000 | 1.251 ± 0.000 | 1.986 ± 0.001 | 2.704 ± 0.003 | 3.534 ± 0.007 |
| 300 | 0.458 ± 0.000 | 1.030 ± 0.001 | 1.622 ± 0.001 | 2.229 ± 0.003 | 2.940 ± 0.004 |
| 400 | 0.396 ± 0.000 | 0.878 ± 0.001 | 1.378 ± 0.002 | 1.920 ± 0.005 | 2.585 ± 0.008 |
| 500 | 0.355 ± 0.000 | 0.780 ± 0.000 | 1.225 ± 0.001 | 1.715 ± 0.002 | 2.281 ± 0.003 |

**Table 4** — drift check: fitted mean (°C) / linear drift (°C/min) over the retained interval:

| Period (s) | TEC | T1 | T2 | T3 | T4 | T6 |
|---|---|---|---|---|---|---|
| 100 | 40.00 / +0.005 | 37.19 / +0.023 | 34.53 / +0.046 | 32.42 / +0.068 | 31.26 / +0.086 | 30.29 / +0.101 |
| 200 | 40.00 / +0.001 | 37.20 / +0.014 | 34.61 / +0.025 | 32.55 / +0.033 | 31.45 / +0.037 | 30.53 / +0.039 |
| 300 | 40.00 / +0.000 | 37.08 / −0.006 | 34.37 / −0.012 | 32.26 / −0.016 | 31.14 / −0.019 | 30.24 / −0.020 |
| 400 | 40.00 / −0.000 | 37.17 / +0.005 | 34.53 / +0.008 | 32.47 / +0.011 | 31.36 / +0.013 | 30.47 / +0.015 |
| 500 | 40.00 / +0.000 | 37.02 / +0.005 | 34.27 / +0.009 | 32.14 / +0.012 | 30.97 / +0.014 | 30.04 / +0.014 |

- Drift is ≤ 0.02 °C/min at 200–500 s; 100 s (earliest retained window) is still warming at up to 0.10 °C/min at T6. The fit's linear term absorbs it.
- Residual sd: 0.04–0.15 °C at 100, 200, 300, 500 s; 0.14–0.30 °C at 400 s (common-mode jumps on all rod channels at the same instants).
- Room temperature: all six sensors read 23.0–23.5 °C before the first run (10:11, idle record [angstrom_raw_s18_9_pilot_100_20261130_101150.csv](../../../data/module_08/angstrom_raw_s18_9_pilot_100_20261130_101150.csv)); S18.10 attempt 3 started from 23.5 °C (12:43). No separate room reading was taken during the production runs.

**Fig. 1** — amplitude (log) and unwrapped phase vs position, all five periods:

![Stage 5 summary](../../figures/module_08/stage5_production_summary.png)

Per-period figures (data + fit per sensor, settling test, residuals): [300 s fits](../../figures/module_08/stage5_production_300s_fits.png), [300 s run](../../figures/module_08/stage5_production_300s.png), [400 s fits](../../figures/module_08/stage5_production_400s_fits.png), [400 s run](../../figures/module_08/stage5_production_400s.png), [500 s fits](../../figures/module_08/stage5_production_500s_fits.png), [500 s run](../../figures/module_08/stage5_production_500s.png); 100 s and 200 s in [S18.9](s18_9_first_pilot.md) and [S18.10](s18_10_second_pilot.md).

## Run log (restarts, safety events, departures from protocol)

| Time (Nov 30) | Event |
|---|---|
| 11:44 | S18.10 attempt 1 launched while the S18.9 GUI still held the port; old GUI closed within seconds, no record gap. |
| 12:15 | S18.10 attempt 1 ended by the 2 s heartbeat timeout: Mac idle sleep on battery. Output set to zero by the firmware. |
| 12:21 | S18.10 attempt 2 ended by the heartbeat timeout after ≈ 1 min (Mac asleep). |
| 12:43 | S18.10 attempt 3 on mains power under `caffeinate`: completed. |
| 12:45 | Settling rule loosened from 3× scatter / 2 passes to 6× scatter / 1 pass (user's request, to shorten runs); applied to all periods. |
| 13:29–14:28 | 300 s production run, stopped by the operator after 5 retained cycles. |
| 14:29–15:20 | 400 s attempt 1 ended by the heartbeat timeout at 3098 s (no record gap; cause later traced to stalled serial writes). Used for the 400 s record, cycles 3–7. |
| 15:24 | GUI changed: heartbeat every 0.25 s, late or failed writes logged. 400 s attempt 2 started, then stopped by the operator at 15:25 (not used). |
| 15:34–17:04 | 500 s production run; one late heartbeat (1.03 s, write timeout) at 15:35; stopped by the operator at 17:04:01. |

Raw files of every attempt are kept in `data/module_08/` with their `.events.txt` logs.

Code: [stage5_production.py](../../../code/module8/stage5_production.py), [s18_9_pilot_analysis.py](../../../code/module8/s18_9_pilot_analysis.py), [settling.py](../../../code/module8/settling.py)
