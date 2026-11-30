# Focused control simulation — P only vs PI (100 s, coupled model)

**Lab step:** lab-09, "Focused Control Simulation For The S19 Analysis", Step 2 "Measure what improves": a compact table of gains, mean tracking error, measured-to-requested amplitude ratio, phase shift, RMS tracking error and any PWM saturation.

**Settings:** coupled TEC + rod model (course six-sensor simulator, ported to Python), aluminum, d = 12.7 mm, L = 300 mm, ambient 22 °C. T_set = 40 + 16 sin(2πt/100 s). PID senses rod-base **T0**; output in % duty (1 % = 2.55 PWM counts); gains in brackets are our experimental units. 3000 s per run; common time fit of T0 over the last 3 complete cycles (settled: per-cycle changes < 0.001 °C, < 0.01 %, < 0.001 rad). **Team criteria:** |mean error| ≤ 1 °C, ratio 0.90–1.10, |lag| ≤ 20°.

| Run | K_p (%/°C) [PWM/°C] | K_i (%/(°C·s)) [PWM/(°C·s)] | Mean tracking error (°C) | Amplitude ratio (fitted / requested) | Phase shift (°) | RMS tracking error (°C) | PWM saturation | Meets criteria |
|---|---|---|---|---|---|---|---|---|
| P only | 6.27 [16] | 0 [0] | −2.71 | 0.794 | 12.7 | 4.22 | start-up only (0–3 s) | no |
| PI (initial) | 6.27 [16] | 0.196 [0.5] | 0.00 | 0.897 | 16.1 | 3.22 | start-up only (0–3 s) | no (ratio) |
| PI (revised K_p) | 9.80 [25] | 0.196 [0.5] | 0.00 | 0.910 | 10.5 | 2.23 | start-up only (0–5 s) | yes |

**Code:** [s19_focused_control_sim.py](../../../code/module8/s19_focused_control_sim.py), model [coupled_tec_rod_model.py](../../../code/module8/coupled_tec_rod_model.py). **Figure:** [s19_focused_control_sim.png](../../figures/module_08/s19_focused_control_sim.png)
