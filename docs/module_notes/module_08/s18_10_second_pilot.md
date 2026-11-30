# S18.10 Select And Test A Second Usable Frequency

**Lab step:** [lab-09, Stage 4, S18.10](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) "Select And Test A Second Usable Frequency": "retain at least five complete settled cycles with measurable amplitude and phase at three or more rod sensors." In progress Nov 30.

## Runs

- **Attempt 1:** [angstrom_raw_s18_10_pilot_200_20261130_114453.csv](../../../data/module_08/angstrom_raw_s18_10_pilot_200_20261130_114453.csv). PI 25 / 0.5, 40 ± 16 °C, 200 s, Hold on, started 11:44:58. **Ended by the 2 s heartbeat timeout at 1884 s:** the Mac went into idle sleep at 12:15:03 (on battery), the GUI stopped sending heartbeats, and the board set the output to zero, as the safety rule requires. It had settled (cycle 6) but only 2 of 5 cycles were retained, so it is not usable.
- Also at launch the previous S18.9 GUI window still held the port; it was closed within seconds, and the attempt-1 record has no gaps.
- **Attempt 2:** [angstrom_raw_s18_10_pilot_200_run2_20261130_122014.csv](../../../data/module_08/angstrom_raw_s18_10_pilot_200_run2_20261130_122014.csv), same settings, started 12:20:19 under `caffeinate`. **Also ended by the heartbeat timeout after ≈ 1 min:** the Mac was in maintenance sleep on battery (lid closed or screen locked), which `caffeinate` cannot block. Not usable.
- **Requirement for the next attempt:** Mac on the charger, lid open and awake for the whole run.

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
