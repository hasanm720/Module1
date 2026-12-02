# Stage 6 Spatial Fits

**Lab step:** [lab-09, Stage 6 "Spatial Fits"](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/): compare experiment and theory. Stop when "you have compared the inferred parameters across all five required periods, inspected residuals and uncertainties, and stated where the finite-length and transverse-Biot checks support or limit the model." Done Nov 30. Optional global fit not done.

## Checklist

| Page asks | Status |
|---|---|
| Fit B(x) = B₀e^(−qx) and φ(x) = φ₀ − q′x at each period | ✅ Part A |
| Fit the mean aᵢ to the finite insulated-tip model, μ = mL, m = μ/L, uncertainties in μ and L | ✅ Part A |
| Compare m with Module 7 and with √(q² − q′²) | ✅ Part A |
| Finite-length check at every retained sensor; transverse Biot | ✅ Part A |
| Step 1: fitted 1/m, 1/q, 1/q′ with uncertainties | ✅ Part B |
| Step 2: κ, ν per period; the period that departs most; choose one pair; curves 100–500 s; ticks, L, bands | ✅ Part B |
| Step 3: theoretical traces at 300 s; interpret ℓ_mean, ℓ_amp, ℓ_phase, Δt = Δφ/ω | ✅ Part C |
| Step 4: measured overlay; one agreement, one discrepancy | ✅ Part C |
| Step 5: numerical TEC–rod model at 300 s; boundary vs rod-model errors; independent or fitted | ✅ Part D |
| Residuals, exclusions with justification | ✅ Parts A, C |
| Stop rule | ✅ end of page |
| Save: runnable analysis, fits, residuals, uncertainties, exclusions, plots and code | ✅ code links below |

**Inputs:** Stage 5 retained intervals ([stage5_production.md](stage5_production.md)); x from T1: 0, 50.30, 100.96, 150.32, 200.95 mm (±0.5); L = 283.2 ± 2 mm (T1 to tip); T∞ = 23.25 ± 0.25 °C.

## Part A — spatial fits per period

Code: [stage6_spatial_fits.py](../../../../code/module8/stage6_spatial_fits.py); results: [stage6_spatial_fits_results.json](../../../../data/module_08/stage6_spatial_fits_results.json).

| Period (s) | Sensors used | q (m⁻¹) | q′ (m⁻¹) | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) | √(q²−q′²) (m⁻¹) | mL (mean) | m from mean (m⁻¹) |
|---|---|---|---|---|---|---|---|---|
| 100 | T1–T6 | 21.25 ± 0.08 | 19.95 ± 0.32 | 7.41 ± 0.13 | 3.98 ± 1.00 | 7.3 ± 0.9 | 1.40 ± 0.03 | 4.93 ± 0.09 |
| 200 | T1–T4 | 15.68 ± 0.12 | 14.39 ± 0.10 | 6.96 ± 0.08 | 2.69 ± 0.27 | 6.2 ± 0.3 | 1.36 ± 0.03 | 4.79 ± 0.10 |
| 300 | T1–T4 | 13.09 ± 0.10 | 11.77 ± 0.15 | 6.80 ± 0.11 | 2.23 ± 0.30 | 5.7 ± 0.4 | 1.40 ± 0.03 | 4.96 ± 0.11 |
| 400 | T1–T4 | 11.83 ± 0.15 | 10.11 ± 0.23 | 6.57 ± 0.18 | 2.48 ± 0.41 | 6.2 ± 0.5 | 1.37 ± 0.03 | 4.84 ± 0.10 |
| 500 | T1–T3 | 10.55 ± 0.12 | 8.61 ± 0.12 | 6.92 ± 0.14 | 2.56 ± 0.20 | 6.1 ± 0.2 | 1.43 ± 0.03 | 5.06 ± 0.11 |

- Uncertainties: slope standard error from the residuals, combined by Monte Carlo with ±0.5 mm positions; mean fit also over T∞ (±0.25 °C) and L (±2 mm).
- **Module 7 comparison:** m from the mean profile, 4.8–5.1 m⁻¹, agrees with Module 7's full-length fit, 4.4 ± 1.2 m⁻¹. m from the oscillation, √(q² − q′²) = 5.7–7.3 m⁻¹, is higher.
- **Finite-tip check** (|H_fin/H_semi| − 1 and arg, tolerance 5 % / 0.05 rad): T1–T3 always pass. T6 fails from 200 s on (phase −0.06 to −0.17 rad); T4 fails at 500 s (−0.05 rad). Failing sensors are excluded from the q, q′ fits (open symbols); the limit of the semi-infinite interpretation moves toward the base as the period grows.
- **Transverse Biot:** Bi⊥ = hd/(4k) = 1.9 × 10⁻⁴ ≪ 0.1 ([A4](../../../assessments/a4_finite_length_biot.md)), so each cross section has one temperature: the 1-D model is supported.
- **Residuals:** ln B ≤ 0.011, phase ≤ 0.054 rad (largest at 100 s); the mean profile has a repeatable −0.12 to −0.16 °C residual at T3 at every period, consistent with a small T3 offset.

**Fig. A** — amplitude (log), phase lag and mean excess vs x, all periods:

![spatial fits](../../../figures/module_08/stage6_spatial_fits.png)

## Part B — characteristic lengths

Code: [stage6_characteristic_lengths.py](../../../../code/module8/stage6_characteristic_lengths.py).

- **κ across periods:** weighted mean 6.96 ± 0.05 (χ² = 19.6, 4 dof). **100 s departs most, +3.5σ**, beyond its uncertainty. Without it, 200–500 s agree (χ² = 4.7, 3 dof).
- **ν across periods:** 2.55 ± 0.13 (χ² = 3.5); 100 s is +1.4σ, within uncertainty.
- **Reference pair (200–500 s):** κ = (6.87 ± 0.18) × 10⁻⁵ m²/s, ν = (2.52 ± 0.20) × 10⁻³ s⁻¹ (uncertainty = larger of weighted-mean error and period scatter). 100 s is left out because its 47 mm decay length makes it most sensitive to the ±0.5 mm positions and the far sensors' noise. κ agrees with 6061 aluminium, k/(ρc) = 6.9 × 10⁻⁵ m²/s.
- **Agreement:** the fitted 1/q and 1/q′ lie on the curves at all five periods, so one (κ, ν) describes the oscillation from 100 to 500 s.
- **Disagreement:** the independently fitted mean length 1/m ≈ 198–209 mm is constant in period, as theory says, but larger than the (κ, ν) prediction 165 ± 7 mm. **The mean profile and the oscillation do not imply the same heat loss**; the oscillation sees about 1.5× more.

**Fig. B** — characteristic lengths vs period:

![characteristic lengths](../../../figures/module_08/stage6_characteristic_lengths.png)

## Part C — temperature histories at 300 s (steps 3–4)

Code: [stage6_temperature_histories.py](../../../../code/module8/stage6_temperature_histories.py). Run: [300 s production](../../../../data/module_08/angstrom_raw_stage5_production_300_20261130_132906.csv), cycles 5–9 (t = 1200–2700 s), settled. Theory: T(x,t) = T∞ + (a₀ − T∞) cosh[(L − x)/ℓ_mean]/cosh(L/ℓ_mean) + B₀|H(x)| cos(ωt + φ₀ + arg H), H = cosh[s(L − x)]/cosh(sL), with ℓ_mean = 165 mm, ℓ_amp = 76 mm, ℓ_phase = 86 mm from the reference pair and a₀, B₀, φ₀ from measured T1.

| Sensor | x (mm) | Mean theory / meas. (°C) | Amplitude theory / meas. (°C) | Lag behind T1 theory / meas. (rad) | Time lag theory / meas. (s) |
|---|---|---|---|---|---|
| T1 | 0 | 37.08 / 37.08 | 8.67 / 8.67 | 0 / 0 | 0 / 0 |
| T2 | 50.3 | 33.72 / 34.37 | 4.49 / 4.54 | 0.583 / 0.572 | 28 / 27 |
| T3 | 101.0 | 31.32 / 32.26 | 2.30 / 2.35 | 1.166 / 1.164 | 56 / 56 |
| T4 | 150.3 | 29.72 / 31.14 | 1.17 / 1.21 | 1.749 / 1.771 | 84 / 85 |
| T6 | 200.9 | 28.68 / 30.24 | 0.60 / 0.68 | 2.449 / 2.482 | 117 / 119 |

- **T1 vs T3 (101 mm):** the mean excess falls from 13.8 to 9.0 °C, the swing from 8.67 to 2.35 °C (÷ 3.7), and the peak arrives 56 s later.
- **Over each length:** the mean excess falls by about 1/e over ℓ_mean (slower near the insulated tip, the cosh form); the swing falls by 1/e over ℓ_amp = 76 mm; the phase lags 1 rad over ℓ_phase = 86 mm, i.e. Δt = Δφ/ω = 1 rad × 300 s/2π = 48 s.
- **Period dependence:** ℓ_mean = √(κ/ν) contains no ω, because the mean is a steady profile; ℓ_amp and ℓ_phase come from s² = (ν + iω)/κ, so they grow with the period (Part B). **A 1-rad lag is resolvable** inside the measured 0–201 mm at every period (ℓ_phase = 48–116 mm).
- **Agreement (step 4):** amplitude and phase follow theory at every sensor: lags within 0.03 rad, amplitudes within 1–13 %.
- **Meaningful discrepancy (step 4):** the measured mean is higher downstream than theory by 0.65 °C (T2) to 1.56 °C (T6). This is the Part B heat-loss mismatch: the (κ, ν) mean length 165 mm is shorter than the measured mean profile's ≈ 202 mm.

**Fig. C** — theory only (top) and measured over theory (bottom):

![temperature histories](../../../figures/module_08/stage6_temperature_histories_300s.png)

## Part D — numerical TEC–rod model (step 5)

Model: Python port of the course six-sensor simulator ([coupled_tec_rod_model.py](../../../../code/module8/coupled_tec_rod_model.py)): aluminium (k 167, ρ 2700, c 896), d = 12.7 mm, rod 300 mm, h = 10 W/m²K, sensors at our positions (16.78 mm + x from the TEC end), PI on the simulator's rod-end sensor with our gains converted to % duty (9.80 %/°C, 0.196 %/(°C·s)), T_set = 40 + 16 sin ωt, 20 cycles. Aligned with the experiment by the requested-setpoint phase.

| Sensor | Mean sim / meas. (°C) | Amplitude sim / meas. (°C) | Lag behind setpoint sim / meas. (rad) |
|---|---|---|---|
| T1 | 38.93 / 37.08 | 12.38 / 8.67 | 0.304 / 0.573 |
| T3 | 34.17 / 32.26 | 3.46 / 2.35 | 1.488 / 1.737 |
| T6 | 31.76 / 30.24 | 0.95 / 0.68 | 2.795 / 3.056 |

- **Reproduced (rod transport):** relative to T1, the model matches the measured decay and delay: T6/T1 amplitude 0.077 vs 0.078, T1 → T6 phase 2.49 vs 2.48 rad.
- **Discrepancy (boundary control):** the model's rod base swings 43 % more and lags the setpoint 0.27 rad less. The simulator's PI holds the rod end itself, through an almost ideal TEC–rod contact. Our PI holds the embedded TEC thermistor, so the real TEC–rod contact attenuates and delays T1. This is a boundary-control and contact difference, not a rod-model error: once the measured T1 is used as the boundary (analytical traces), the downstream waveforms agree.
- **Inputs:** the numerical model uses handbook material properties and an assumed h (not fitted), so it is an independent test. The analytical traces use κ, ν fitted from the 200–500 s data, which include this 300 s run, so they are a consistency check, not an independent test.

**Fig. D** — T1, T3, T6: measured, analytical and numerical, aligned by setpoint phase:

![experiment theory simulation](../../../figures/module_08/stage6_experiment_theory_simulation_300s.png)

## Conclusion (stop rule)

- **Compared across all five periods:** κ is consistent at 200–500 s (6.87 × 10⁻⁵ m²/s, aluminium); 100 s departs by 3.5σ. ν = 2.5 × 10⁻³ s⁻¹ from the oscillation vs about 1.5× less from the mean profile.
- **Residuals and uncertainties:** inspected (Parts A, C); fit uncertainties are small compared with the heat-loss mismatch.
- **Finite-length check:** supports the semi-infinite oscillation fits for T1–T3 at all periods and T4 up to 400 s; limits them at T6 from 200 s and T4 at 500 s. The mean must use the finite insulated-tip form (mL ≈ 1.4).
- **Transverse Biot:** 1.9 × 10⁻⁴, supports a 1-D rod.
- **Main model limitation:** a single constant ν (h) does not describe both the steady mean and the oscillation; possible causes are T∞ error, the T3 offset, and h varying with temperature.
