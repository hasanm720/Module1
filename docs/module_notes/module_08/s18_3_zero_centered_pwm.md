# S18.3 Zero-Centered Sinusoidal PWM

**Lab step:** lab-09, Stage 2, S18.3 "Zero-Centered Sinusoidal PWM".

- Room temperature **22 °C** (user's measurement). All six sensors read 22.0–22.3 °C before the start.
- New sketch with `MODE PWM` uploaded and checked on the board. The board's port is now `/dev/cu.usbmodem1101`.
- **Run 1:** u_a = 0, u_b = 50, period 300 s, 8 cycles (2400 s). File: [angstrom_raw_s18_3_zero_300_20261116_100920.csv](../../../data/module_08/angstrom_raw_s18_3_zero_300_20261116_100920.csv).
- **Run 2:** 200 s, 6 cycles: [angstrom_raw_s18_3_zero_200_20261116_104018.csv](../../../data/module_08/angstrom_raw_s18_3_zero_200_20261116_104018.csv) (ended DONE).
- **Run 3:** 100 s, 8 cycles: [angstrom_raw_s18_3_zero_100_20261116_110514.csv](../../../data/module_08/angstrom_raw_s18_3_zero_100_20261116_110514.csv) (ended DONE).
- Run 1 (300 s) was shortened to 6 cycles; the TEC cycle was already repeating after cycle 3.

**S18.3 table** (room 22 °C; fit of the last 3 complete cycles; [s18_3_analysis.py](../../../code/module8/s18_3_analysis.py); figure [s18_3_zero_centered_pwm.png](../../../docs/figures/module_08/s18_3_zero_centered_pwm.png)):

| Period (s) | (1) Mean minus room (°C) | (2) Amplitude (°C) | (3) Phase lag behind PWM (°) | Residual amplitude (°C) |
|---|---|---|---|---|
| 300 | 5.43 | 9.07 | 50.4 | 1.19 |
| 200 | 5.56 | 7.07 | 59.3 | 0.93 |
| 100 | 5.81 | 4.24 | 71.4 | 0.54 |

- The mean sits about 5.5 °C above room even though the PWM averages zero. Heating is stronger than cooling (χh > χc), so the "absolute-value" term in the page's decomposition shifts the mean up.
- Faster drive gives a smaller amplitude and a larger lag, as the one-lump low-pass model predicts. tan(lag)/ω gives τ_th ≈ 57 s (300 s), 54 s (200 s), 47 s (100 s).
- The TEC waveform is lopsided: tall, narrow peaks and flat troughs. The residual is largest at 300 s.

**S18.3 one-lump model table** ([s18_3_onelump_sim.py](../../../code/module8/s18_3_onelump_sim.py)). The simulator's lumped mode was reproduced from its page source: same equation, RK4 at 0.01 s, settled-cycle readout after 5τ. Settings from the page: room = initial = 22 °C, τ = 80 s, χh = 0.46, u_a = 0, u_b = 50. The browser simulator itself was not clicked.

| Period (s) | χc | (1) Mean minus room (°C) | (2) Amplitude (°C) | (3) Phase lag (°) | (4) Residual amplitude (°C) |
|---|---|---|---|---|---|
| 100 | 0.23 | 3.660 | 3.366 | 78.8 | 0.240 |
| 100 | 0.46 | 0.005 | 4.488 | 78.7 | 0.003 |
| 200 | 0.23 | 3.661 | 6.377 | 68.3 | 0.473 |
| 200 | 0.46 | 0.002 | 8.503 | 68.3 | 0.002 |
| 300 | 0.23 | 3.661 | 8.840 | 59.2 | 0.695 |
| 300 | 0.46 | 0.000 | 11.787 | 59.2 | 0.000 |

- **Equal χ:** amplitude and lag match the analytical solution exactly (4.488/8.503/11.787 °C; 78.7/68.3/59.2°), and the residual is 0 as the page says it should be.
- **Fixed period, χc halved:** the mean rises by (u_b/2)(χh − χc)(2/π) = 3.66 °C, the amplitude drops by 25 %, the lag is unchanged, and a residual appears at 2ω (two bumps per PWM cycle).
- **Fixed χc, longer period:** larger amplitude and smaller lag; the mean shift is unchanged.
- **Against our measurement:** measured mean − room 5.4–5.8 °C, consistent with our χh − χc = 0.53 − 0.19 = 0.34 → 25 × 0.34 × 2/π ≈ 5.4 °C. Measured lags (50/59/71°) are about 8–9° smaller than the τ = 80 s model, which implies τ_th ≈ 50–57 s.
- Aligned plot of both χ settings at 100 s: [s18_3_onelump_model.png](../../../docs/figures/module_08/s18_3_onelump_model.png).

**S18.3 "Compare The Simulation With Your Measurements"** ([s18_3_model_vs_experiment.py](../../../code/module8/s18_3_model_vs_experiment.py); figure [s18_3_model_vs_experiment_100s.png](../../../docs/figures/module_08/s18_3_model_vs_experiment_100s.png))

- **Fixed PWM amplitude, three periods:** the temperature amplitude was **not** the same: 9.07 / 7.07 / 4.24 °C at 300 / 200 / 100 s.
- **100 s overlay** with our measured values: χh = 0.5311, χc = 0.1878 (Module 4), τ = 91.69 s (Module 6), room 22 °C, initial 22.81 °C, u_b = 50. Settled cycle t = 600–700 s.

| | Mean − room (°C) | Fundamental amplitude (°C) | Lag behind PWM (°) | Residual amplitude (°C) |
|---|---|---|---|---|
| Measured | 5.92 | 4.23 | 69.9 | 0.45 |
| Model, τ = 91.69 s | 5.46 | 3.07 | 80.2 | 0.31 |
| Model, τ = 43 s (best lag match, extra) | 5.46 | 6.24 | 69.7 | 0.66 |

- **Reproduced:** the upward mean shift (5.5 vs 5.9 °C) and the 2ω residual shape (two bumps per cycle, at the same phase).
- **Falls short:** with the measured τ the model is too slow (amplitude 27 % low, lag 10° too large). Matching the lag needs τ ≈ 43 s, but then the amplitude is 48 % too high. **No single τ fits both**, so the one-lump model is missing something; with the rod attached, heat also flows into the rod, which acts like an extra path and a second time constant. The measured residual is also about 45 % larger than the model's.

## Check The Derivation

**Item 1 — substitute the solution into Eq. (S18.3.1) and verify T(0) = T_room.**

Let θ = T − T_room and r = ωτ_th. Eq. (S18.3.1): τ_th dθ/dt + θ = χ u_b sin(ωt).
Trial solution: θ = A sin(ωt − δ) + C e^(−t/τ_th), with A = χ u_b / √(1 + r²), tan δ = r, and C = χ u_b r / (1 + r²).

- Derivative: τ_th dθ/dt = A r cos(ωt − δ) − C e^(−t/τ_th).
- Left side: τ_th dθ/dt + θ = A[sin(ωt − δ) + r cos(ωt − δ)] + (C − C) e^(−t/τ_th). The exponential terms cancel.
- Using tan δ = r: sin x + r cos x = √(1 + r²) sin(x + δ). With x = ωt − δ this gives A √(1 + r²) sin(ωt) = χ u_b sin(ωt), which is the right side. ✓
- At t = 0: θ(0) = A sin(−δ) + C = −A sin δ + C. Since sin δ = r/√(1 + r²), A sin δ = χ u_b r/(1 + r²) = C, so θ(0) = 0, i.e. **T(0) = T_room**. ✓
- **What the exponential contributes:** the steady sinusoid alone would start at −A sin δ, below room, rather than at room. The term C e^(−t/τ_th) supplies exactly that offset at t = 0, so the start matches the initial condition. It then decays with time constant τ_th (< 1 % after 5τ_th). It only shapes the start-up and leaves the settled wave unchanged, which is why the settled readout waits 5τ.

**Item 2 — equal-susceptibility 300 s run: numerical vs analytical overlay, start-up and one settled cycle.** Figure: [s18_3_derivation_check_300s.png](../../../docs/figures/module_08/s18_3_derivation_check_300s.png) (from [s18_3_onelump_sim.py](../../../code/module8/s18_3_onelump_sim.py)). Settings: χh = χc = 0.46, τ = 80 s, u_b = 50, T(0) = T_room = 22 °C. The numerical RK4 trace and the boxed solution agree to **2 × 10⁻¹³ °C** over 0–1800 s, which is computer rounding. The green curve shows the exponential term alone: it starts at C = 10.1 °C above room and is gone by about 400 s. The browser simulator's dashed overlay matched as well (user screenshot, Nov 16).

## prediction (written Nov 18, *after* the runs — not recorded beforehand as the page asks)

At fixed PWM amplitude, a longer period should give a larger TEC swing and a smaller phase lag (the low-pass response of a first-order system), and unequal heating and cooling should shift the mean above room and distort the wave at 2ω. Every one of these appeared in the measurement and the model.
