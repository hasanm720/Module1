# Thermal Conductivity and Heat Loss of an Aluminium Rod from Periodic Heating

Kyle Chen and Muhammad Hasan · PHYS 39a, Module 8 (F1 final write-up) · December 1, 2026. All data, code and figures: repository hasanm720/Module1, branch mainv2, frozen commit [8b6774e](https://github.com/hasanm720/Module1/blob/8b6774e89bf146cfb68a2f5e1a04ffdd14be081e/.); the slides cite the same commit.

> **Answer.** **We measured the rod's thermal conductivity k = 166 ± 6 W/(m·K), in the accepted 6061-T6 range (150–170), and an effective side heat-transfer coefficient h = 19.3 ± 1.5 W/(m²·K).** k is robust: the same value comes out at 200–500 s and under every systematic check. h is not: it is 2–3× the expected still-air value, and most of the excess comes from analysing the oscillation with a semi-infinite rod model; a finite-rod fit gives h ≈ 12–16 W/(m²·K).

## 1. The experiment: a controlled, measured boundary

> **Answer.** **A PI-controlled thermoelectric element (TEC) drives one end of the rod sinusoidally, and six thermistors record the TEC and five points along the rod.** Because the first rod sensor (T1, x = 0) is measured, it — not the requested setpoint — is the boundary condition for the analysis.

**Hardware.** A 6061-T6 aluminium rod (d = 12.705 ± 0.025 mm, analysis length L = 283.2 ± 2 mm from T1 to the free, insulated-tip end) is clamped to a TEC driven by an IBT-2 H-bridge (D9 heat, D10 cool) from a 12 V supply. Six 100 kΩ NTC thermistors (B = 3950) in 100 kΩ dividers read the TEC and the rod at x = 0, 50.30, 100.96, 150.32 and 200.95 mm (±0.5 mm); a common-bath test gave a 0.45 °C spread (pass, no corrections).

**Software and control.** An Arduino Uno averages 1000 readings per channel, runs the PI loop on the TEC thermistor (K_p = 25 PWM/°C, K_i = 0.5 PWM/(°C·s), cooling commands × 2.83 to match the measured heating and cooling slopes, anti-windup) and prints one 18-field record every 0.68 s. A Python GUI sends the setpoint T_set = 40 + 16 sin(2πt/τ), plots all six channels live, saves every record unmodified, and sends a heartbeat; the firmware zeroes the output on a 2 s timeout, at 60 °C on the TEC or 56 °C at the rod base. Tuning (Module 8 Part I) showed why PI is needed: feedforward alone reached 23 % of the requested swing with a 71° lag, and P-only control drooped 1.9 °C; PI met |mean error| ≤ 1 °C, amplitude ratio 0.90–1.10 and lag ≤ 20° at 100, 200 and 300 s.

**Runs.** Five settled records at τ = 100, 200, 300, 400 and 500 s (Nov 30). For each, a cycle-to-cycle settling test on all six channels selected five retained cycles. Files, SHA-256 checksums, start/stop times, code versions and intervals: [data/module_08/run_description.md](https://github.com/hasanm720/Module1/blob/8b6774e89bf146cfb68a2f5e1a04ffdd14be081e/data/module_08/run_description.md).

![Figure 1 — The boundary and two downstream sensors at 300 s (cycles 5–9, t = 1200–2700 s): requested setpoint, measured T1/T3/T6, the analytical rod model driven by the measured T1, and a numerical TEC + rod model. The TEC–rod contact attenuates and delays T1 relative to the setpoint, which is why the measured T1 is used as the boundary.](../figures/module_08/stage6_experiment_theory_simulation_300s.png)

*Figure 1 — The boundary and two downstream sensors at 300 s (cycles 5–9, t = 1200–2700 s): requested setpoint, measured T1/T3/T6, the analytical rod model driven by the measured T1, and a numerical TEC + rod model. The TEC–rod contact attenuates and delays T1 relative to the setpoint, which is why the measured T1 is used as the boundary.*

## 2. The model: energy conservation plus Fourier's law

> **Answer.** **A thin rod that conducts along its length and loses heat from its sides obeys a heat equation with a loss term, and a sinusoidal base temperature produces a temperature wave that decays and lags along the rod.** The decay rate q and lag rate q′ are what we measure.

For a slice of length dx, the rate of change of stored energy equals the conducted heat in minus out (Fourier's law, −kA ∂T/∂x) minus convection from the side, hPdx(T − T∞). With θ = T − T∞, A = πd²/4 and P = πd:

$$
\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta,\qquad \kappa=\frac{k}{\rho c},\qquad \nu=\frac{hP}{\rho cA}=\frac{4h}{\rho c\,d}
$$

With the base at x = 0 oscillating and the tip insulated, the settled solution is a steady mean profile plus a damped wave. Near the base, where the tip is far away compared with the decay length,

$$
T(x,t)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)}+B_0e^{-qx}\cos(\omega t-q^\prime x+\phi_0)
$$

with m² = ν/κ for the mean and q + iq′ = √((ν + iω)/κ) for the wave. The model assumes a one-dimensional rod (checked with the transverse Biot number), constant k, ρ, c and h, and uniform T∞.

## 3. From the data to q and q′

> **Answer.** **Fitting each sensor's settled record with a sinusoid gives its amplitude and phase; the slope of ln(amplitude) versus position is −q, and the slope of the phase lag versus position is q′.** Both slopes are straight lines at every period, as the model predicts.

Each sensor's five retained cycles are fitted with T = a + d·t + B cos(ωt + φ) (mean, linear drift, fundamental). ln B and the unwrapped lag behind the TEC are then fitted against x. A finite-tip check keeps only sensors whose predicted tip correction is below 5 % in amplitude and 0.05 rad in phase (T1–T3 always; T4 up to 400 s; T6 only at 100 s). Uncertainties combine the slope standard errors with ±0.5 mm positions by Monte Carlo.

| Period | Sensors used | q (m⁻¹) | q′ (m⁻¹) |
| --- | --- | --- | --- |
| 100 s | T1, T2, T3, T4, T6 | 21.25 ± 0.08 | 19.95 ± 0.32 |
| 200 s | T1, T2, T3, T4 | 15.68 ± 0.12 | 14.39 ± 0.10 |
| 300 s | T1, T2, T3, T4 | 13.09 ± 0.10 | 11.77 ± 0.15 |
| 400 s | T1, T2, T3, T4 | 11.83 ± 0.15 | 10.11 ± 0.23 |
| 500 s | T1, T2, T3 | 10.55 ± 0.12 | 8.61 ± 0.12 |

![Figure 2 — Spatial fits at the five periods: amplitude (log scale) and unwrapped phase lag vs position with the semi-infinite fits (open symbols excluded by the finite-tip check), and the mean profile with the finite insulated-tip fit. Retained cycles: 100 s 8–12, 200 s 6–10, 300 s 5–9, 400 s 3–7, 500 s 4–8.](../figures/module_08/stage6_spatial_fits.png)

*Figure 2 — Spatial fits at the five periods: amplitude (log scale) and unwrapped phase lag vs position with the semi-infinite fits (open symbols excluded by the finite-tip check), and the mean profile with the finite insulated-tip fit. Retained cycles: 100 s 8–12, 200 s 6–10, 300 s 5–9, 400 s 3–7, 500 s 4–8.*

## 4. From q and q′ to k and h

> **Answer.** **Substituting the wave into the heat equation gives κ = ω/(2qq′) and ν = κ(q² − q′²); multiplying by ρc gives k = κρc and h = νρc·d/4.** Combining 200–500 s: k = 166 ± 6 W/(m·K), h = 19.3 ± 1.5 W/(m²·K).

Matching the real and imaginary parts of s² = (ν + iω)/κ gives q² − q′² = ν/κ and 2qq′ = ω/κ. With ρ = 2700 kg/m³ and c = 896 J/(kg·K) (MatWeb, 6061-T6; 1 % and 2 % assumed uncertainty), Monte Carlo propagation (200 000 draws of q, q′, ρ, c, d) gives:

| Period | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) | k (W/(m·K)) | h (W/(m²·K)) |
| --- | --- | --- | --- | --- |
| 100 s | 7.41 ± 0.13 | 3.98 ± 1.00 | 179 ± 5 | 30.6 ± 8.1 |
| 200 s | 6.96 ± 0.08 | 2.69 ± 0.27 | 168 ± 4 | 20.7 ± 2.6 |
| 300 s | 6.80 ± 0.11 | 2.23 ± 0.30 | 164 ± 4 | 17.2 ± 2.5 |
| 400 s | 6.56 ± 0.18 | 2.48 ± 0.41 | 159 ± 6 | 19.1 ± 3.3 |
| 500 s | 6.92 ± 0.14 | 2.56 ± 0.20 | 167 ± 5 | 19.7 ± 1.8 |
| Final (200–500 s) | 6.88 ± 0.18 | 2.51 ± 0.19 | 166 ± 6 | 19.3 ± 1.5 |

The final values are the weighted mean of 200–500 s, with uncertainty set by the larger of the weighted-mean error and the period-to-period scatter. 100 s is left out: its κ is 3.5σ above the others, and with the shortest decay length (47 mm) it is the most sensitive to position errors and to the weakest far-sensor signals. Full table with every input and source: [docs/tables/module_08/lab10_s1_parameter_table.md](https://github.com/hasanm720/Module1/blob/8b6774e89bf146cfb68a2f5e1a04ffdd14be081e/docs/tables/module_08/lab10_s1_parameter_table.md).

![Figure 3 — Characteristic lengths vs period. Curves from the final (κ, ν); points from the fits. The oscillation lengths 1/q and 1/q′ follow one (κ, ν) at all five periods; the independently fitted mean length 1/m lies above the curve (Section 5).](../figures/module_08/stage6_characteristic_lengths.png)

*Figure 3 — Characteristic lengths vs period. Curves from the final (κ, ν); points from the fits. The oscillation lengths 1/q and 1/q′ follow one (κ, ν) at all five periods; the independently fitted mean length 1/m lies above the curve (Section 5).*

## 5. Are the results credible?

> **Answer.** **k is credible; h is only an effective upper estimate.** k agrees with the accepted 6061-T6 range, is consistent across 200–500 s, and moves by at most 5 % under every systematic test. h depends on the small difference q² − q′², which the semi-infinite model inflates, so its true value is probably 12–16 W/(m²·K).

**Checks that support the model.** k = 166 ± 6 W/(m·K) lies inside the accepted 150–170 W/(m·K) (MatWeb 167, −0.2σ); nothing was tuned to obtain it. The transverse Biot number hd/(4k) = 3.7 × 10⁻⁴ ≪ 0.1, so each cross section is isothermal. Phase steps between neighbouring sensors are 0.4–1.1 rad (< π), so unwrapping is unambiguous. The base waveform is clean (2nd harmonic 0.5 % at 300 s). With the measured T1 as boundary, the model reproduces the downstream amplitudes within 1–13 % and phases within 0.03 rad (Figure 4).

**What limits h.** (1) Natural convection from a 12.7 mm horizontal cylinder at a mean excess of ≈ 10 K (Churchill–Chu) plus radiation predicts 6.5–11 W/(m²·K), well below 19.3. (2) The stationary mean profile gives m = 4.91 ± 0.10 m⁻¹, so m² = 24 m⁻² against ν/κ = 36.5 m⁻² from the wave (4σ apart); the stationary h is 12.8. (3) Re-fitting the wave with the finite insulated-tip model on all five sensors changes κ by ≤ 5 % but lowers ν by 20–30 %, to h ≈ 12–16 W/(m²·K): the semi-infinite assumption biases h high. (4) The wave samples mostly the first ≈ 100 mm next to the warm TEC and heat sink, where side losses are likely larger than average. Smaller effects (sensor-position scale, a 0.15 °C T3 offset, T∞ ± 0.5 °C, settling window, ρc) are each ≤ 3.5 % and are quantified in [docs/module_notes/module_08/part2/lab10_stage3_systematics.md](https://github.com/hasanm720/Module1/blob/8b6774e89bf146cfb68a2f5e1a04ffdd14be081e/docs/module_notes/module_08/part2/lab10_stage3_systematics.md).

![Figure 4 — Measured minus modelled temperature at the five rod sensors, 300 s (t = 1200–2700 s). Top: the downstream offset (+0.6 to +1.5 °C) is the mean-profile mismatch. Bottom: with means removed, 0.09–0.18 °C RMS with no leftover oscillation; the simultaneous 0.2 °C steps on all channels are electrical.](../figures/module_08/lab10_residuals_300s.png)

*Figure 4 — Measured minus modelled temperature at the five rod sensors, 300 s (t = 1200–2700 s). Top: the downstream offset (+0.6 to +1.5 °C) is the mean-profile mismatch. Bottom: with means removed, 0.09–0.18 °C RMS with no leftover oscillation; the simultaneous 0.2 °C steps on all channels are electrical.*

**What we would do next.** Use the finite insulated-tip model as the primary spatial fit for both q, q′ and the mean, and take one long steady (non-oscillating) run at 40 °C with T∞ measured beside the rod, so that h from the steady profile and from the wave can be compared with the same model. Fixing the common-mode electrical steps (shared ground or 5 V reference) would cut the residual scatter.

## Reproducibility and AI assistance

Rerun every result from the raw files with one command, **/opt/anaconda3/envs/phys39a/bin/python python/analysis/run_analysis.py** (about 3 min; identical output, fixed random seed), then code/module8/lab10_parameter_table.py and code/module8/lab10_checks.py. Raw data and checksums: [data/module_08/run_description.md](https://github.com/hasanm720/Module1/blob/8b6774e89bf146cfb68a2f5e1a04ffdd14be081e/data/module_08/run_description.md). Step-by-step notes: [docs/module_notes/module_08](https://github.com/hasanm720/Module1/blob/8b6774e89bf146cfb68a2f5e1a04ffdd14be081e/docs/module_notes/module_08). This document: [code/module8/F1/build_f1.py](https://github.com/hasanm720/Module1/blob/8b6774e89bf146cfb68a2f5e1a04ffdd14be081e/code/module8/F1/build_f1.py).

**AI assistance.** Claude (Anthropic) was used to write and test analysis, GUI and firmware code, to run and monitor the acquisition, and to draft notes and this document from our data; we checked the results and are responsible for the interpretation. Record: [docs/assessments/ai_assistance_record.md](https://github.com/hasanm720/Module1/blob/8b6774e89bf146cfb68a2f5e1a04ffdd14be081e/docs/assessments/ai_assistance_record.md).

