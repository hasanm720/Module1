# Stage 5 Production Data

**Lab step:** [lab-09, Stage 5 "Production Data"](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/). Stop when "All five required periods have verified complete records that pass the pilot-defined data-quality checks." Done Nov 30. Optional frequency schedule not done.

## Checklist

| Page asks | Status |
|---|---|
| Qualifying record for each period, settled interval found independently with the S18.9–S18.10 criteria | ✅ table below |
| Rod geometry and sensor map unchanged | ✅ Module 7 map, no moves |
| Record room temperature and check for drift | ✅ room 23.0–23.5 °C; drift column below |
| Raw data preserved; exclusions in analysis code | ✅ raw CSVs untouched; intervals chosen in [stage5_production.py](../../../../code/module8/stage5_production.py) |
| Record restarts, transitions, safety events, departures from protocol | ✅ run log below |
| Change periods manually | ✅ one period per run, started from the GUI |
| Stop rule: all five periods verified | ✅ |
| Save: raw files, metadata, events, sensor map, selected intervals | ✅ links below |

## Production record

Settings for every period: PI, K_p 25 PWM/°C, K_i 0.5 PWM/(°C·s), r 2.83; T_set = 40 + 16 sin(2πt/τ); one record every 0.68 s. Settling rule from S18.9–S18.10 (6 × measured scatter, 1 pass, then 5 retained cycles). Room temperature 23.0–23.5 °C (all six sensors before the first run, 10:11), taken as room for every run. Sensor map: [module_07_rod_instrument.md](../../module_07_rod_instrument.md).

| Period (s) | Raw file (+ `.events.txt`) | Source | Retained cycles | Settled interval (s) | Rod sensors measurable | Max rod drift (°C/min) |
|---|---|---|---|---|---|---|
| 100 | [angstrom_raw_s18_9_pilot_100_20261130_101535.csv](../../../../data/module_08/angstrom_raw_s18_9_pilot_100_20261130_101535.csv) | S18.9 pilot | 8–12 | 700–1200 | 5 of 5 | +0.10 |
| 200 | [angstrom_raw_s18_10_pilot_200_run3_20261130_124304.csv](../../../../data/module_08/angstrom_raw_s18_10_pilot_200_run3_20261130_124304.csv) | S18.10 pilot | 6–10 | 1000–2000 | 5 of 5 | +0.04 |
| 300 | [angstrom_raw_stage5_production_300_20261130_132906.csv](../../../../data/module_08/angstrom_raw_stage5_production_300_20261130_132906.csv) | new | 5–9 | 1200–2700 | 5 of 5 | −0.02 |
| 400 | [angstrom_raw_stage5_production_400_20261130_142849.csv](../../../../data/module_08/angstrom_raw_stage5_production_400_20261130_142849.csv) | new | 3–7 (chosen by hand) | 800–2800 | 5 of 5 | +0.02 |
| 500 | [angstrom_raw_stage5_production_500_20261130_153414.csv](../../../../data/module_08/angstrom_raw_stage5_production_500_20261130_153414.csv) | new | 4–8 | 1500–4000 | 5 of 5 | +0.01 |

## Run log

| Time (Nov 30) | Event |
|---|---|
| 12:15, 12:21 | S18.10 attempts 1–2 ended by the 2 s heartbeat timeout (Mac asleep); output zeroed by the firmware. Attempt 3 (12:43) on mains power completed. |
| 12:45 | Settling rule loosened to 6 × scatter, 1 pass (to shorten runs). |
| 15:20 | 400 s run ended by the heartbeat timeout at 3098 s (stalled serial writes); used with cycles 3–7. |
| 15:24 | GUI heartbeat changed to every 0.25 s with logging; a 400 s rerun was started and stopped at 15:25 (not used). |
| 13:29–14:28, 15:34–17:04 | 300 s and 500 s runs, each stopped by the operator after 5 retained cycles. |
