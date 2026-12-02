# Focused Control Simulation For The S19 Analysis

**Lab step:** [lab-09, "Focused Control Simulation For The S19 Analysis"](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/): "use the six-sensor simulator to test what integral action improves in your measured control response." Done Nov 30.

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1 | 100 s; measured rod geometry; closest experimental setpoint and parameters | ✅ d 12.7 mm, L 300 mm, aluminum, 40 ± 16 °C, our gains |
| 1 | P only and PI at the same K_p, only K_i changed | ✅ K_p 6.27 %/°C both |
| 1 | ≥ 3 complete settled cycles; common time fit | ✅ 30 cycles run, last 3 fitted, settled check passes |
| 2 | One comparison plot | ✅ Fig. 1 |
| 2 | Compact table: gains, mean error, amplitude ratio, phase, RMS, saturation | ✅ Table 1 |
| 2 | Which errors integral action improves; does amplitude or phase still fall short | ✅ |
| 2 | If PI tracks poorly, one targeted adjustment; keep initial and revised | ✅ K_p 6.27 → 9.80, both kept |
| 3 | Simulator's feedback sensor and output units; convert gains | ✅ |
| 3 | Use as evidence for A5 Question 1; reuse for Stage 6 if settings match | ✅ comparison below / Stage 6 note |
| — | Model checked against the browser simulator | ⚠️ not yet (see "How it was run") |

## How it was run

- **Model:** the simulator's coupled TEC + rod mode, ported line by line to Python from its page JavaScript ([coupled_tec_rod_model.py](../../../../code/module8/coupled_tec_rod_model.py)). It includes Peltier, Joule, internal conduction, heat sink, contact conductance, the rod (explicit finite differences, 100 nodes, h = 10 W/m²K), and a 2 s lag on each thermistor. PID runs every 0.1 s on T0. Physics step 0.01 s.
- **Settings:** aluminum 6061 (our rod is 6061-T6), d = 12.7 mm (simulator step 0.1 mm; measured 12.705), L = 300 mm (overall length), ambient 22 °C, T_set = 40 + 16 sin(2πt/100 s). D term off.
- **Gains:** our S18.7 experimental gains converted to % duty: K_p 16 PWM/°C → 6.27 %/°C; K_i 0.5 → 0.196 %/(°C·s).
- 3000 s per run (30 cycles). Settled: over the last 4 cycles T0's per-cycle mean, amplitude and phase change by < 0.001 °C, < 0.01 % and < 0.001 rad, far inside our tolerances (0.10 °C, 5 %, 0.05 rad).
- ⚠️ Unlike S18.3, the port has not yet been checked against the browser app. Quick check: Coupled mode, Ta 40, Tb 16, period 100, P 6.27, I unchecked, D unchecked; after ~1000 s T0 should swing **24.6 to 50.0 °C**.

## Step 2: what integral action improves

**Table 1** ([s19_focused_control_sim.md](../../../tables/module_08/s19_focused_control_sim.md)); T0 vs setpoint, last 3 settled cycles; criteria |mean error| ≤ 1 °C, ratio 0.90–1.10, |lag| ≤ 20°:

| Run | K_p (%/°C) [PWM/°C] | K_i (%/(°C·s)) [PWM/(°C·s)] | Mean tracking error (°C) | Amplitude ratio (fitted / requested) | Phase shift (°) | RMS tracking error (°C) | PWM saturation | Meets criteria |
|---|---|---|---|---|---|---|---|---|
| P only | 6.27 [16] | 0 [0] | −2.71 | 0.794 | 12.7 | 4.22 | start-up only (0–3 s) | no |
| PI (initial) | 6.27 [16] | 0.196 [0.5] | 0.00 | 0.897 | 16.1 | 3.22 | start-up only (0–3 s) | no (ratio) |
| PI (revised K_p) | 9.80 [25] | 0.196 [0.5] | 0.00 | 0.910 | 10.5 | 2.23 | start-up only (0–5 s) | yes |

**Fig. 1** — setpoint, T0 (feedback) and TEC plate, with duty:

![Focused control simulation](../../../figures/module_08/s19_focused_control_sim.png)

- **Integral action fixes the mean:** −2.71 → 0.00 °C. P only needs a steady error to hold the 18 °C rise above ambient; the integral supplies that power instead.
- **It also raises the amplitude** (0.79 → 0.90) and cuts RMS (4.2 → 3.2 °C).
- **Still short:** the amplitude ratio (0.897, just under 0.90), and the phase lag got slightly **worse** (12.7° → 16.1°), because the integral adds its own lag.
- **One targeted adjustment:** K_p 6.27 → 9.80 %/°C (our selected experimental K_p 25 PWM/°C). Lag 16.1° → 10.5°, ratio 0.91, RMS 2.2 °C: meets all criteria. Duty never saturates after start-up (settled range −14 to +51 %).

## Step 3: connect the simulation to the experiment

- **Feedback sensor:** simulator = rod-base thermistor **T0 (x = 0)**; experiment = the **embedded TEC thermistor** (wire tag T5, pin A1).
- **Controller output units:** simulator = % duty (−100…100); experiment = PWM counts (−255…255). Conversion: K[PWM] = 2.55 × K[%]. Our 16 / 0.5 / 25 PWM gains = 6.27 / 0.196 / 9.80 % gains.
- Other differences: our firmware multiplies cooling commands by r = 2.83 (the simulator has no compensation; its TEC physics sets the asymmetry); our controller updates every 0.68 s vs 0.1 s.

**Simulation vs measurement at the same gains (evidence for A5 Question 1):**

| Gains [PWM] | Mean error, sim / exp (°C) | Ratio, sim / exp | Lag, sim / exp (°) |
|---|---|---|---|
| P only, K_p 16 | −2.71 / −1.90 | 0.794 / 0.791 | 12.7 / 22.2 |
| PI 16 / 0.5 | 0.00 / 0.00 | 0.897 / 0.950 | 16.1 / 25.3 |
| PI 25 / 0.5 | 0.00 / 0.00 | 0.910 / 0.944 | 10.5 / 17.2 |

Experimental values from the [S18.7 trial log](../../../tables/module_08/s18_7_trial_log.md). The pattern matches: integral action removes the mean error and raises the amplitude but adds lag, and raising K_p removes that lag. The measured lags are ≈ 7–9° larger, consistent with our slower 0.68 s update and the TEC thermistor's own lag.

**Stage 6 reuse:** the settings match only partly. The period and setpoint match, but the simulator's sensors sit at 0, 36, 84, 144, 216 and 285 mm, while ours are at 0, 50.3, 101.0, 150.3 and 201.0 mm from T1. So this run can be reused for Stage 6 only if sensor positions don't matter there; otherwise rerun the port with our positions.

Code: [s19_focused_control_sim.py](../../../../code/module8/s19_focused_control_sim.py)
