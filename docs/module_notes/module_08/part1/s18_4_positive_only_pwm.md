# S18.4 Apply Positive-Only Sinusoidal PWM

**Lab step:** [lab-09, Stage 2, S18.4](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) "Apply Positive-Only Sinusoidal PWM". Done Nov 18.

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1 | Use the settled 100 s zero-centered S18.3 run as baseline | ✅ |
| 2 | Same period; u_a for mean ≈ 40 °C with PWM positive; record any u_b change | ✅ u_b 50 → 30 (recorded) |
| 3 | Verify PWM positive and unclipped | ✅ +4 to +64 |
| 4–5 | Nearly sinusoidal? Aligned TEC/PWM plot; common time fit | ✅ Fig. 1 |
| 6 | Experiment **table** | ✅ Table 1 |
| 7–8 | Simulate both drives, same parameters; **table** | ✅ Table 2, Fig. 2 |
| 9 | More sinusoidal? Residuals from both tables; remaining distortion | ✅ |
| Save | Raw records, u_a, u_b, period, room T, plots, tables | ✅ / ⚠️ no written prediction before the run |

## Experiment

- Run: u = 34 + 30 sin(ωt), 100 s, 8 cycles, ended DONE: [angstrom_raw_s18_4_positive_100_20261118_101610.csv](../../../../data/module_08/angstrom_raw_s18_4_positive_100_20261118_101610.csv). Baseline: [angstrom_raw_s18_3_zero_100_20261116_110514.csv](../../../../data/module_08/angstrom_raw_s18_3_zero_100_20261116_110514.csv).
- **u_b changed 50 → 30:** with PWM positive and u_b = 50 the mean would be ≈ 49 °C, not ≈ 40 °C. Measured mean **40.27 °C**.
- PWM stayed +4 to +64: positive and unclipped. Room 22 °C (S18.3); ≈ 23 °C from idle sensors on Nov 18.

**Fig. 1** — TEC and signed PWM, aligned, both runs (shaded = fitted cycles):

![S18.4 experiment](../../../figures/module_08/s18_4_experiment.png)

**Table 1** — experiment ([s18_4_experiment.md](../../../tables/module_08/s18_4_experiment.md)); common time fit, last 3 complete cycles:

| 100 s drive | u_a (PWM) | u_b (PWM) | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---|---|---|---|
| Zero-centered | 0 | 50 | 4.24 | 0.54 |
| Positive-only | 34 | 30 | 3.53 | 0.07 |

## Simulation

One-lump model, room = start = 22 °C, χh = 0.5311, χc = 0.1878 (Module 4), τ = 91.69 s (Module 6), same for both runs.

**Table 2** — simulation ([s18_4_simulation.md](../../../tables/module_08/s18_4_simulation.md)):

| 100 s drive | u_a (PWM) | u_b (PWM) | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---|---|---|---|
| Zero-centered | 0 | 50 | 3.074 | 0.313 |
| Positive-only | 34 | 30 | 2.725 | 0.000 |

Values from the browser simulator (Nov 30): CSVs [zero](../../../../data/module_08/s18_4_simulator/s18_4_sim_zero_ua0_ub50_100s.csv), [positive](../../../../data/module_08/s18_4_simulator/s18_4_sim_positive_ua34_ub30_100s.csv). Our Python reproduction agrees (3.07 / 0.31, 2.72 / 0.01).

**Fig. 2a** — browser simulator, zero-centered, one settled cycle:

![zero](../../../../data/module_08/s18_4_simulator/s18_4_sim_zero_ua0_ub50_settled.png)

**Fig. 2b** — browser simulator, positive-only, one settled cycle:

![positive](../../../../data/module_08/s18_4_simulator/s18_4_sim_positive_ua34_ub30_settled.png)

**Fig. 2c** — our reproduction, settled PWM, temperature and residual:

![S18.4 simulation](../../../figures/module_08/s18_4_simulation.png)

## Compare experiment and simulation

- **More sinusoidal? Yes.** Measured residual 0.54 → 0.07 °C (13 % → 2 % of the fundamental); model 0.313 → 0.000 °C (10 % → 0 %). Heating only means one χh all cycle, so the 2ω distortion disappears.
- **Remaining distortion:** measured 0.07 °C vs model 0.000 °C. The model omits the rod, χh's nonlinearity (local slopes 0.49–0.56) and sensor noise; the run was still drifting +0.08 °C/min.
- Per PWM count, heating only gives a larger swing (0.118 vs 0.085 °C/count) because χh > χc.

Code: [s18_4_analysis.py](../../../../code/module8/s18_4_analysis.py)
