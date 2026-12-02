# Lab-10 Stage 2 Physical And Model Checks

**Lab step:** [lab-10, Stage 2 "Physical And Model Checks"](https://sethfraden.github.io/Phys39F26-course/labs/lab-10/). Done Dec 1. Code: [lab10_checks.py](../../../../code/module8/lab10_checks.py).

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1 | Compare k with an accepted 6061-T6 range; don't tune the model to force agreement | ✅ |
| 2 | Compare h with the expected natural/forced convection scale for the apparatus | ✅ |
| 3 | Compare m² from the stationary fit with ν/κ from the periodic fit | ✅ |
| 4 | Several periods: parameters independently, test consistency | ✅ |
| 5 | Reconstruct T(x,t) with the measured base temperature as the boundary | ✅ (Stage 6 part C) |
| 6 | Measured-vs-modelled traces and residuals at several positions | ✅ Fig. 1 + Stage 6 Fig. C |
| 7 | Recalculate mL, finite-length error, transverse Biot with the final parameters | ✅ |
| 8 | Two-stage per-sensor + spatial fits as primary; global fit optional | ✅ primary used; optional global fit not done |

## Results

1. **k vs accepted:** k = **166 ± 6 W/(m·K)**, inside the 6061-T6 range 150–170 W/(m·K) used since Module 7 (MatWeb 167; difference −0.2σ). No parameter was adjusted to get this. Per period 159–168 at 200–500 s; 100 s gives 179 ± 5 (≈ 2σ high, the same 100 s outlier as κ).
2. **h vs expected:** natural convection from a horizontal 12.7 mm cylinder (Churchill–Chu, mean rod excess ≈ 10 K, still air) gives h_c ≈ **6 W/(m²·K)** (5.7–6.7 for ΔT = 6.5–14 K); radiation adds 0.3–0.7 for bare aluminium (ε 0.05–0.1) or ≈ 5 if the surface is oxidised or dark (ε ≈ 0.8). Expected total **≈ 6.5–11 W/(m²·K)**. Measured h = **19.3 ± 1.5**, about 2–3× higher. The stationary profile implies h ≈ 12.8, closer to the expected scale (see 3 and Stage 3 item 4).
3. **m² stationary vs ν/κ:** periodic ν/κ = **36.5 ± 2.9 m⁻²** (m = 6.04 m⁻¹); Module 8 mean profiles m² = **24.1 ± 1.0 m⁻²** (m = 4.91); Module 7 full-length fit m² = 19.4 ± 10.6 m⁻². Periodic / stationary = 1.51, a **4σ** disagreement with Module 8; consistent with Module 7 only because of its large uncertainty. Stage 3 item 4 traces most of it to the finite tip.
4. **Consistency across periods:** κ agrees at 200–500 s (χ² = 4.7, 3 dof); 100 s departs by 3.5σ. ν agrees at all five periods within uncertainty (χ² = 3.5, 4 dof). Per-period k and h: [lab10_s1_parameter_table.md](../../../tables/module_08/lab10_s1_parameter_table.md).
5. **Reconstruction:** analytical T(x,t) at 300 s with the measured T1 as the boundary ([stage6_spatial_fits.md](../part1/stage6_spatial_fits.md) part C; numerical TEC–rod model in part D).
6. **Residuals (Fig. 1):** with each sensor's mean removed, the RMS misfit is 0.09–0.18 °C and shows no leftover oscillation, so amplitude and phase are modelled well. The remaining structure is (a) a constant offset growing downstream, +0.64 to +1.54 °C, which is the mean-profile mismatch, and (b) simultaneous 0.2 °C steps on all channels at about 10, 14, 17.5 and 21 min, an electrical common-mode effect (Stage 3 item 2).
7. **Final parameters:**

| Quantity | With periodic m = √(ν/κ) = 6.04 m⁻¹ | With stationary m = 4.91 m⁻¹ |
|---|---|---|
| mL | 1.71 | 1.39 |
| 1/m | 166 mm | 204 mm |
| Mean-profile finite-length error ε_T at T1, T2, T3, T4, T6 | 0, 3, 7, 14, 25 % | 0, 4, 9, 16, 27 % |
| Tip | 48 % | 47 % |

  - Oscillation finite-tip correction with the final (κ, ν): T1–T3 below 2.2 % / 0.01 rad at every period; T4 up to 4 % / 0.05 rad and T6 up to 5 % / 0.17 rad at 200–500 s (qL = 6.2 at 100 s down to 3.0 at 500 s). The mean must use the finite insulated-tip model; the oscillation is close to semi-infinite only for T1–T3.
  - Transverse Biot hd/(4k) = **3.7 × 10⁻⁴** (h = 19.3, k = 166); 2.4 × 10⁻⁴ with the stationary h. ≪ 0.1, so the rod is one-dimensional.
8. **Primary analysis:** two-stage (per-sensor common time fit → spatial fits). The optional global fit was not done.

**Fig. 1** — residuals of measured vs modelled traces at the five rod sensors, 300 s:

![residuals](../../../figures/module_08/lab10_residuals_300s.png)
