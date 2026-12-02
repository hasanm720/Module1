# S18.3 Apply Zero-Centered Sinusoidal PWM

**Lab step:** [lab-09, Stage 2, S18.3](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) "Apply Zero-Centered Sinusoidal PWM". Done Nov 16 (bench) and Nov 18 (model, derivation, comparison).

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1 | Record room temperature; verify signed-PWM convention | ✅ room 22 °C; + = heat (TEC rises while PWM > 0, see figure) |
| 2 | u_a = 0, start near room, 300 s first, u_b = 50 | ✅ |
| 3 | Settled data at 300, 200, 100 s, PWM + all six temperatures | ✅ |
| 4 | Plot TEC and signed PWM on aligned axes; note asymmetry, lag, non-sine | ✅ Fig. 1 |
| 5–6 | Sine fit: mean, amplitude, phase vs PWM; **table** | ✅ Table 1 |
| 7–9 | One-lump simulation, six runs, residual amplitude; **table** | ✅ Table 2 |
| 10–11 | Aligned plots for both χ at one period; residual 2× per cycle? ≈ 0 when equal? | ✅ Fig. 2 |
| 12 | Questions: χc effect, period effect, boxed solution | ✅ |
| 13 | Check the derivation: substitute, T(0) = T_room, exponential term | ✅ |
| 14 | 300 s equal-χ: numerical vs analytical, start-up + settled cycle; save CSV | ✅ Fig. 3 / ⚠️ browser simulator CSV not saved (our RK4 reproduction used instead) |
| 15–18 | Compare simulation with measurements; 100 s overlay; what model reproduces / misses | ✅ Fig. 4, Table 3 |
| — | Prediction before the run | ⚠️ written after the runs (Nov 18) |

## Experiment (Nov 16)

- Room **22 °C**; all six sensors 22.0–22.3 °C at start. u = 0 + 50 sin(ωt), the page's initial u_b; it never approached the cutoff, so u_b stayed 50.
- Runs (all six temperatures + signed PWM logged):
  - 300 s, 6 cycles: [angstrom_raw_s18_3_zero_300_20261116_100920.csv](../../../../data/module_08/angstrom_raw_s18_3_zero_300_20261116_100920.csv)
  - 200 s, 6 cycles: [angstrom_raw_s18_3_zero_200_20261116_104018.csv](../../../../data/module_08/angstrom_raw_s18_3_zero_200_20261116_104018.csv)
  - 100 s, 8 cycles: [angstrom_raw_s18_3_zero_100_20261116_110514.csv](../../../../data/module_08/angstrom_raw_s18_3_zero_100_20261116_110514.csv)

**Fig. 1** — measured TEC and signed PWM, aligned:

![S18.3 zero-centered PWM](../../../figures/module_08/s18_3_zero_centered_pwm.png)

- Unequal excursions: tall narrow peaks, flat troughs (heating stronger than cooling).
- Phase lag grows as the period shortens; the wave departs from a sine most at 300 s.

**Table 1** — fitted values ([s18_3_fitted_values.md](../../../tables/module_08/s18_3_fitted_values.md)); sine fit over the last 3 complete cycles, lag = TEC behind PWM:

| Period (s) | (1) Mean minus room (°C) | (2) Amplitude (°C) | (3) Phase lag (°) |
|---|---|---|---|
| 100 | 5.81 | 4.24 | 71.4 |
| 200 | 5.56 | 7.07 | 59.3 |
| 300 | 5.43 | 9.07 | 50.4 |

- Mean ≈ 5.5 °C above room although PWM averages zero: χh > χc, so heating half-cycles win.
- Faster drive → smaller amplitude, larger lag (first-order low-pass). tan(lag)/ω gives τ ≈ 57 / 54 / 47 s.

Code: [s18_3_analysis.py](../../../../code/module8/s18_3_analysis.py)

## Simulate the time-varying temperature

Settings from the page: room = initial = 22 °C, τ = 80 s, χh = 0.46, u_a = 0, u_b = 50. The simulator's lumped mode was reproduced from its source (same equation, RK4 at 0.01 s, settled cycle after 5τ); the 300 s, χc = 0.46 row matches the browser simulator exactly (11.787 °C, 59.2°).

**Table 2** — simulation ([s18_3_simulation.md](../../../tables/module_08/s18_3_simulation.md)):

| Period (s) | χc (°C/PWM) | (1) Mean minus room (°C) | (2) Amplitude (°C) | (3) Phase lag (°) | (4) Residual amplitude (°C) |
|---|---|---|---|---|---|
| 100 | 0.23 | 3.660 | 3.366 | 78.8 | 0.240 |
| 100 | 0.46 | 0.005 | 4.488 | 78.7 | 0.003 |
| 200 | 0.23 | 3.661 | 6.377 | 68.3 | 0.473 |
| 200 | 0.46 | 0.002 | 8.503 | 68.3 | 0.002 |
| 300 | 0.23 | 3.661 | 8.840 | 59.2 | 0.695 |
| 300 | 0.46 | 0.000 | 11.787 | 59.2 | 0.000 |

**Fig. 2** — settled PWM, temperature and residual for both χ settings at 100 s:

![S18.3 one-lump model](../../../figures/module_08/s18_3_onelump_model.png)

- **Residual:** with χh ≠ χc it repeats **twice per PWM cycle** (2ω); with χh = χc it is ≈ 0 (≤ 0.003 °C).
- **Fixed period, χc halved:** mean rises by (u_b/2)(χh − χc)(2/π) = 3.66 °C; amplitude drops 25 %; lag unchanged; 2ω residual appears.
- **Fixed χc, longer period:** amplitude grows, lag shrinks; mean shift unchanged.
- **Boxed solution (equal χ):** A = χu_b/√(1 + (ωτ)²) and tan δ = ωτ give 4.488 / 8.503 / 11.787 °C and 78.7 / 68.3 / 59.2°, exactly the equal-χ rows; mean = room and no residual because the equation is linear.

Code: [s18_3_onelump_sim.py](../../../../code/module8/s18_3_onelump_sim.py)

## Check The Derivation

**Item 1 — substitute the solution and verify T(0) = T_room.** Let θ = T − T_room, r = ωτ. Equation: τ dθ/dt + θ = χu_b sin(ωt). Trial: θ = A sin(ωt − δ) + C e^(−t/τ), A = χu_b/√(1 + r²), tan δ = r, C = χu_b r/(1 + r²).

- τ dθ/dt = A r cos(ωt − δ) − C e^(−t/τ).
- Sum: A[sin(ωt − δ) + r cos(ωt − δ)] + (C − C)e^(−t/τ). Exponentials cancel.
- sin x + r cos x = √(1 + r²) sin(x + δ), so the sum is χu_b sin(ωt), the right side. ✓
- θ(0) = −A sin δ + C; A sin δ = χu_b r/(1 + r²) = C, so θ(0) = 0, i.e. **T(0) = T_room**. ✓
- **Exponential term:** the sinusoid alone would start at −A sin δ (below room); C e^(−t/τ) cancels that at t = 0 and decays with τ (< 1 % after 5τ). It only shapes start-up, which is why the settled readout waits 5τ.

**Item 2 — 300 s equal-χ run, numerical vs analytical.** χh = χc = 0.46, τ = 80 s, u_b = 50, T(0) = 22 °C. RK4 and the boxed solution agree to 2 × 10⁻¹³ °C over 0–1800 s. The exponential term starts at C = 10.1 °C and is gone by ≈ 400 s. The browser simulator's dashed overlay also matched (user screenshot, Nov 16).

**Fig. 3** — start-up and one settled cycle, same run:

![S18.3 derivation check](../../../figures/module_08/s18_3_derivation_check_300s.png)

## Compare The Simulation With Your Measurements

- **Fixed PWM amplitude, three periods:** the temperature amplitude was **not** the same: 9.07 / 7.07 / 4.24 °C at 300 / 200 / 100 s.
- **100 s model with our measured values:** χh = 0.5311, χc = 0.1878 (Module 4), τ = 91.69 s (Module 6), room 22 °C, initial 22.81 °C, u_b = 50, period 100 s.

**Fig. 4** — simulated vs measured TEC, common axis, with residuals:

![S18.3 model vs experiment](../../../figures/module_08/s18_3_model_vs_experiment_100s.png)

**Table 3** — settled comparison, 100 s (t = 600–700 s):

| | Mean − room (°C) | Fundamental amplitude (°C) | Lag behind PWM (°) | Residual amplitude (°C) |
|---|---|---|---|---|
| Measured | 5.92 | 4.23 | 69.9 | 0.45 |
| Model, τ = 91.69 s | 5.46 | 3.07 | 80.2 | 0.31 |
| Model, τ = 43 s (best lag match) | 5.46 | 6.24 | 69.7 | 0.66 |

- **Reproduced:** the upward mean shift (5.5 vs 5.9 °C) and the 2ω residual shape (two bumps per cycle, same phase).
- **Falls short:** with the measured τ the model is too slow (amplitude 27 % low, lag 10° too large). Matching the lag needs τ ≈ 43 s, but then the amplitude is 48 % too high, so **no single τ fits both**. The rod is a second heat path and time constant that the one-lump model leaves out. The measured residual is ≈ 45 % larger than the model's.

Code: [s18_3_model_vs_experiment.py](../../../../code/module8/s18_3_model_vs_experiment.py)

## Prediction (written Nov 18, after the runs)

At fixed PWM amplitude a longer period should give a larger swing and smaller lag, and unequal χ should shift the mean above room and distort the wave at 2ω. All of these appeared.
