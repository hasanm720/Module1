# A5 — S18 Evidence, Boundary-Control Analysis, and Angstrom Theory

Kyle Chen · PHYS 39a · team data with Muhammad Hasan · November 30, 2026. Analysis code and data: repository hasanm720/Module1, branch mainv2, commit [8370a04](https://github.com/hasanm720/Module1/blob/8370a04ff318fdb59c2be9e36d9ea67067628be4/.).

## Part 1 — Evidence that the S18 procedure was followed

**S18 record:** the team evidence table, one row per step S18.1–S18.10 with the result, links and departures from the procedure: [docs/tables/module_08/s18_evidence_table.md](https://github.com/hasanm720/Module1/blob/8370a04ff318fdb59c2be9e36d9ea67067628be4/docs/tables/module_08/s18_evidence_table.md). Each step also has its own write-up in [docs/module_notes/module_08](https://github.com/hasanm720/Module1/blob/8370a04ff318fdb59c2be9e36d9ea67067628be4/docs/module_notes/module_08).

**Data and code:** raw six-channel records in [data/module_08](https://github.com/hasanm720/Module1/blob/8370a04ff318fdb59c2be9e36d9ea67067628be4/data/module_08); analysis in [code/module8](https://github.com/hasanm720/Module1/blob/8370a04ff318fdb59c2be9e36d9ea67067628be4/code/module8) at commit 8370a04. **Figure sources:** each caption names its run and interval. All records were taken with the Arduino connected and the Python GUI displaying and saving every record.

## Part 2 — Question 1: What made the measured TEC temperature track the setpoint, and why?

> **Answer.** **Tuned PI feedback made the TEC track the setpoint.** Open-loop drive (raw PWM or feedforward) cannot track because the TEC responds slowly, so its swing shrinks and lags. Feedback measures the error and pushes harder; the integral term removes the steady offset that P-only control leaves; and raising K_p cuts the remaining lag. With K_p = 25 PWM/°C and K_i = 0.5 PWM/(°C·s), the TEC met all our criteria at 100, 200 and 300 s.

**Raw sinusoidal PWM gives a sinusoid, not the requested one.** Zero-centered PWM (u = 50 sin ωt, S18.3) produced a nearly sinusoidal TEC temperature, but with a mean 5.4–5.8 °C above room even though the PWM averaged zero, and a residual repeating twice per cycle (0.54 °C on a 4.24 °C fundamental at 100 s). Heating and cooling have different susceptibilities (χh = 0.53, χc = 0.19 °C/PWM), so the two half-cycles respond differently. Staying on the heating branch (u = 34 + 30 sin ωt, S18.4) cut the residual to 0.07 °C (2 %). A clean sinusoid is therefore necessary but not sufficient: the waveform must also have the requested mean, amplitude and phase.

**Static feedforward and P-only fall short.** Feedforward from the steady calibration (u_a = 33.9, u_b = 30.1 PWM, S18.5–S18.6) got the mean close (+1.5 °C) but only 23 % of the amplitude and a 71° lag: the TEC is a low-pass element (τ ≈ 50–90 s from S18.3 and Module 6), which a steady-state calibration ignores. P-only control (K_p = 16 PWM/°C) needs a standing error to supply the heating power, so it drooped 1.9 °C and reached only 79 % of the amplitude. **Integral action** removed the mean error (−1.9 → 0.00 °C) and raised the amplitude ratio to 0.95, but at the same K_p it added lag (22° → 25°). Raising K_p to 25 cut the lag to 17°, which is why the PI gains had to be tuned. The focused simulation (coupled TEC + rod model, same gains) shows the same pattern: the I term removed a −2.7 °C error and raised the ratio 0.79 → 0.90 while the lag grew 13° → 16°; raising K_p brought it back to 11°.

**Acceptance criteria** (set before the tuning runs): |mean error| ≤ 1 °C, amplitude ratio 0.90–1.10, |phase lag| ≤ 20°, over at least three settled cycles. The selected PI met them at 100, 200 and 300 s with no retuning; PWM saturated only during start-up. Tracking improves with period because the TEC lag is a smaller fraction of a longer cycle.

| Period | Method | K_p (PWM/°C) | K_i (PWM/(°C·s)) | Mean error (°C) | Ratio | Lag (°) | RMS (°C) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 100 s | Feedforward | — | — | +1.49 | 0.230 | 71.4 | 10.89 |
| 100 s | P only | 16 | 0 | −1.90 | 0.791 | 22.2 | 4.92 |
| 100 s | Initial PI | 16 | 0.5 | 0.00 | 0.950 | 25.3 | 4.88 |
| 100 s | Selected PI | 25 | 0.5 | 0.00 | 0.944 | 17.2 | 3.35 |
| 200 s | PI (initial = selected) | 25 | 0.5 | 0.00 | 0.989 | 9.8 | 1.93 |
| 300 s | PI (initial = selected) | 25 | 0.5 | 0.00 | 1.002 | 6.5 | 1.28 |

![Figure 1 — Boundary control at 100 s, T_set = 40 + 16 sin ωt, last three settled cycles: feedforward (S18.6, t = 700–1000 s), P only and selected PI (S18.7, t = 400–700 s and 500–800 s). Runs and full trial log: docs/tables/module_08/s18_8_tracking.md and s18_7_trial_log.md.](../figures/module_08/s18_8_tracking.png)

*Figure 1 — Boundary control at 100 s, T_set = 40 + 16 sin ωt, last three settled cycles: feedforward (S18.6, t = 700–1000 s), P only and selected PI (S18.7, t = 400–700 s and 500–800 s). Runs and full trial log: docs/tables/module_08/s18_8_tracking.md and s18_7_trial_log.md.*

**Why T1 is the boundary condition.** The rod equation needs the temperature of the rod itself at x = 0. The setpoint is only a request, and the TEC thermistor is embedded in the TEC, separated from the rod by the TEC–rod contact. At 300 s the TEC swings 16.0 °C but T1 only 8.7 °C, lagging it by 0.46 rad. The Angstrom analysis therefore starts from the measured T1 waveform.

## Part 3 — Question 2: What do the characteristic lengths mean in T(x,t)?

> **Answer.** **Each length is how far along the rod one part of the temperature changes by a set amount:** ℓ_mean = 1/m is where the average excess temperature falls by e, ℓ_amp = 1/q is where the oscillation swing falls by e, and ℓ_phase = 1/q′ is the distance for one radian of delay. ℓ_mean depends only on heat loss vs conduction, so it is the same at every period (≈ 165 mm); ℓ_amp and ℓ_phase grow with the period (47 → 95 mm and 48 → 116 mm from 100 to 500 s) because slower oscillations reach farther.

With θ = T − T∞, the rod obeys ∂θ/∂t = κ ∂²θ/∂x² − νθ. With the measured T1 waveform as the boundary at x = 0 and an insulated tip at x = L = 283 mm, the settled solution used to interpret the data is

$$
T(x,t)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)}+B_0\,e^{-qx}\cos(\omega t-q^\prime x+\phi_0)
$$

with m = √(ν/κ) and q + iq′ = √((ν + iω)/κ). The mean uses the finite insulated-tip form because mL ≈ 1.4; the oscillation uses the semi-infinite form wherever the finite-tip check shows a correction below 5 % and 0.05 rad (the finite-tip form cosh[s(L−x)]/cosh(sL) is used near the tip). The second term controls the mean excess temperature, e^(−qx) the oscillation amplitude, and q′x the phase. ℓ_mean = 1/m is the distance over which the mean excess falls by e; ℓ_amp = 1/q over which the swing falls by e; ℓ_phase = 1/q′ the distance per radian of lag, i.e. a delay Δt = Δφ/ω. Because the mean is steady, ℓ_mean contains no ω and is the same at every period; ℓ_amp and ℓ_phase grow with the period (Figure 2).

![Figure 2 — Characteristic lengths vs forcing period. Curves from one measured pair κ = (6.87 ± 0.18) × 10⁻⁵ m²/s, ν = (2.52 ± 0.20) × 10⁻³ s⁻¹ (weighted mean of the 200–500 s fits); bands ±1σ. Points: 1/q, 1/q′ from the spatial fits and 1/m from the independent mean-profile fit, at the five production periods (retained intervals: docs/module_notes/module_08/stage5_production.md).](../figures/module_08/stage6_characteristic_lengths.png)

*Figure 2 — Characteristic lengths vs forcing period. Curves from one measured pair κ = (6.87 ± 0.18) × 10⁻⁵ m²/s, ν = (2.52 ± 0.20) × 10⁻³ s⁻¹ (weighted mean of the 200–500 s fits); bands ±1σ. Points: 1/q, 1/q′ from the spatial fits and 1/m from the independent mean-profile fit, at the five production periods (retained intervals: docs/module_notes/module_08/stage5_production.md).*

**Signal quality and sensor placement.** At 100 s, ℓ_amp = 47 mm: the swing falls from 5.8 °C at T1 to 0.08 °C at T6 (200 mm), close to the noise, while the lag exceeds 4 rad. At 500 s, ℓ_amp = 95 mm, so all sensors see a usable swing, but the far sensors now feel the insulated tip. A one-radian lag is resolvable inside the 0–201 mm sensor span at every period (ℓ_phase = 48–116 mm). Short periods resolve phase but lose the far sensors; long periods keep amplitude but bring in the tip. In the 300 s histories of Question 4 (ℓ_amp = 76 mm, ℓ_phase = 86 mm), the swing drops from 8.7 °C at T1 to 2.3 °C at T3 (101 mm) and the peak arrives 56 s later.

## Question 3: How do the measurements determine diffusivity and heat loss?

> **Answer.** **How fast the swing shrinks (q) and how fast the phase lags (q′) along the rod give κ and ν directly:** κ = ω/(2qq′) and ν = κ(q² − q′²). Our rod gives κ = (6.87 ± 0.18) × 10⁻⁵ m²/s, the same at 200–500 s and matching aluminium, and ν = (2.52 ± 0.20) × 10⁻³ s⁻¹. κ is well determined; ν is not, because the steady mean profile implies about 1.5× less heat loss than the oscillation does.

For each period and sensor, a common time fit over five settled cycles gives the mean aᵢ, amplitude Bᵢ and phase φᵢ. A straight-line fit of ln Bᵢ vs x gives −q, and of the unwrapped phase lag vs x gives q′. Substituting the settled solution into the rod equation gives q² − q′² = ν/κ and 2qq′ = ω/κ, so

$$
\kappa=\frac{\omega}{2qq^\prime},\qquad \nu=\kappa\,(q^2-q^{\prime 2})
$$

| Period | Sensors | q (m⁻¹) | q′ (m⁻¹) | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) | m, mean profile (m⁻¹) |
| --- | --- | --- | --- | --- | --- | --- |
| 100 s | T1, T2, T3, T4, T6 | 21.25 ± 0.08 | 19.95 ± 0.32 | 7.41 ± 0.13 | 3.98 ± 1.00 | 4.93 ± 0.09 |
| 200 s | T1, T2, T3, T4 | 15.68 ± 0.12 | 14.39 ± 0.10 | 6.96 ± 0.08 | 2.69 ± 0.27 | 4.79 ± 0.10 |
| 300 s | T1, T2, T3, T4 | 13.09 ± 0.10 | 11.77 ± 0.15 | 6.80 ± 0.11 | 2.23 ± 0.30 | 4.96 ± 0.11 |
| 400 s | T1, T2, T3, T4 | 11.83 ± 0.15 | 10.11 ± 0.23 | 6.56 ± 0.18 | 2.48 ± 0.41 | 4.84 ± 0.10 |
| 500 s | T1, T2, T3 | 10.55 ± 0.12 | 8.61 ± 0.12 | 6.92 ± 0.14 | 2.56 ± 0.20 | 5.06 ± 0.11 |

**Consistency across periods.** κ at 200–500 s agrees within uncertainty (χ² = 4.7 for 3 degrees of freedom) and matches 6061 aluminium, k/(ρc) = 6.9 × 10⁻⁵ m²/s. **100 s departs most**: κ is 3.5σ high, beyond its uncertainty. Its decay length (47 mm) is shortest, so it is most sensitive to the ±0.5 mm sensor positions and the weakest far-sensor signals; ν at 100 s is only 1.4σ high.

**Retained sensors and validity checks.** The finite-tip check keeps T1–T3 at every period and T4 up to 400 s; T6 is dropped from 200 s on (phase correction up to 0.17 rad) and T4 at 500 s. The transverse Biot number hd/(4k) = 1.9 × 10⁻⁴ ≪ 0.1, so each cross section is isothermal and the 1-D model holds. Residuals are ≤ 1 % in ln B and ≤ 0.05 rad in phase. The mean profile fits the finite insulated-tip model with mL = 1.36–1.43 (m = 4.8–5.1 m⁻¹), consistent with the Module 7 full-length result 4.4 ± 1.2 m⁻¹, apart from a repeatable −0.15 °C residual at T3 that points to a small sensor offset.

![Figure 3 — Spatial fits at the five production periods: amplitude (log scale) and unwrapped phase lag vs position with the semi-infinite fits (open symbols excluded by the finite-tip check), and the mean excess with the finite insulated-tip fit. T∞ = 23.25 °C, L = 283.2 mm. Retained intervals: 100 s cycles 8–12, 200 s 6–10, 300 s 5–9, 400 s 3–7, 500 s 4–8.](../figures/module_08/stage6_spatial_fits.png)

*Figure 3 — Spatial fits at the five production periods: amplitude (log scale) and unwrapped phase lag vs position with the semi-infinite fits (open symbols excluded by the finite-tip check), and the mean excess with the finite insulated-tip fit. T∞ = 23.25 °C, L = 283.2 mm. Retained intervals: 100 s cycles 8–12, 200 s 6–10, 300 s 5–9, 400 s 3–7, 500 s 4–8.*

**Most important limitation.** One constant heat-loss rate does not describe both the mean and the oscillation: √(q² − q′²) = 5.7–6.2 m⁻¹ (200–500 s) from the oscillation vs m = 4.8–5.1 m⁻¹ from the mean profile, i.e. ν from the oscillation is about 1.5× larger (Figure 2, 1/m points above the curve). Because ν comes from the small difference q² − q′², it is far less certain than κ.

## Question 4: How well do theory, experiment and simulation agree?

> **Answer.** **They agree on how heat moves through the rod, but not on the boundary or the mean.** Starting from the measured T1, theory and simulation both reproduce the downstream decay and delay (amplitudes within 1–13 %, phases within 0.03 rad). The simulation over-predicts the rod-base swing by 43 % because it controls the rod end directly, and theory under-predicts the downstream mean by up to 1.6 °C, the same heat-loss mismatch as in Question 3.

![Figure 4 — Settled 300 s production run (cycles 5–9, t = 1200–2700 s): measured T1, T3, T6; analytical prediction using the measured T1 boundary and the reference (κ, ν); and the numerical TEC + rod model (course simulator, measured geometry and sensor positions, our PI gains in % duty). Aligned by the requested-setpoint phase.](../figures/module_08/stage6_experiment_theory_simulation_300s.png)

*Figure 4 — Settled 300 s production run (cycles 5–9, t = 1200–2700 s): measured T1, T3, T6; analytical prediction using the measured T1 boundary and the reference (κ, ν); and the numerical TEC + rod model (course simulator, measured geometry and sensor positions, our PI gains in % duty). Aligned by the requested-setpoint phase.*

**Agreement — heat transport in the rod.** Given the measured T1, the analytical prediction matches the downstream amplitudes within 1–13 % and the lags within 0.03 rad at every sensor (T3: 2.30 vs 2.35 °C, 1.166 vs 1.164 rad). Relative to its own rod base, the numerical model also matches: T6/T1 amplitude 0.077 vs 0.078 measured, and T1 → T6 phase 2.49 vs 2.48 rad.

**Discrepancy — the boundary, not the rod.** The numerical model's rod base swings 12.4 °C instead of 8.7 °C and lags the setpoint 0.30 rad instead of 0.57 rad. Its controller holds the rod end through an almost ideal contact, while ours holds the embedded TEC thermistor; the real TEC–rod contact attenuates and delays T1. That is a control/contact difference, since the rod transport after T1 agrees. A second discrepancy is in the mean: measured downstream means are 0.65–1.56 °C above the analytical curve, the heat-loss mismatch of Question 3.

**Inputs.** Measured: geometry, sensor positions, T∞, T1 boundary (a₀, B₀, φ₀). Fitted: κ and ν from the 200–500 s spatial fits, which include this 300 s run, so the analytical comparison is a consistency check, not an independent test. Assumed: the numerical model uses handbook aluminium properties and h = 10 W/m²K with no fitting, so it is an independent test.

## Conclusion

> **Answer.** **Heat spreads along the rod by diffusion at a rate we measured well (κ ≈ 6.9 × 10⁻⁵ m²/s, aluminium), while heat lost to the air is clearly present but its size is uncertain to about a factor of 1.5.**

Heat moves along the rod by diffusion with κ = (6.87 ± 0.18) × 10⁻⁵ m²/s, consistent across 200–500 s and with aluminium, and the measured decay and delay of the oscillation follow the predicted e^(−qx) and q′x laws at all five periods. Heat loss to the air is clearly present (mL ≈ 1.4), but its size is uncertain: the oscillation implies ν ≈ 2.5 × 10⁻³ s⁻¹, the mean profile about 1.5× less. The conclusion is limited by ν's sensitivity to q² − q′², the T∞ and T3-offset uncertainty, and the 100 s outlier. **Next measurement:** a common-bath recalibration at about 35 °C to remove sensor offsets, followed by a steady (non-oscillating) 40 °C run with T∞ measured next to the rod, to test whether one h describes both the steady and the oscillating losses.

Build: [code/module8/A5/build_a5.py](https://github.com/hasanm720/Module1/blob/8370a04ff318fdb59c2be9e36d9ea67067628be4/code/module8/A5/build_a5.py). Full derivations, per-period figures and diagnostics are linked from the step files; they are not repeated here.

