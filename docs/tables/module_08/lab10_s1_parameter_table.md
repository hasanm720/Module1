# Lab-10 Stage 1 — parameter table

**Lab step:** [lab-10, Stage 1 "Parameter Table And Uncertainty"](https://sethfraden.github.io/Phys39F26-course/labs/lab-10/): "Create one table containing every input, fitted quantity, derived result, unit, uncertainty, and source."

**Formulas and dimensions:** κ = ω/(2qq′) [s⁻¹/m⁻² = m²/s]; ν = κ(q² − q′²) [s⁻¹]; k = κρc [m²/s · kg/m³ · J/(kg·K) = W/(m·K)]; h = νρc·A/P with A/P = d/4 [s⁻¹ · kg/m³ · J/(kg·K) · m = W/(m²·K)].

**Uncertainty method:** Monte Carlo propagation (200 000 draws) of q, q′, ρ, c and d. The q and q′ uncertainties already include the ±0.5 mm sensor positions (Monte Carlo in stage6_spatial_fits.py) and the slope standard error. ρ and c uncertainties are assumed (1 % and 2 %, covering alloy and 25–55 °C variation). Final values combine 200–500 s; 100 s is listed but left out of the final values because its κ departs by 3.5σ (Stage 6 part B).

| Item | Kind | Value | Unit | Uncertainty | Source |
|---|---|---|---|---|---|
| Rod diameter d | input | 12.705 | mm | ± 0.025 | calipers, Module 7 (module_07_rod_instrument.md) |
| Cross-section A = πd²/4 | derived | 1.2678e-04 | m² | ± 5.0e-07 | from d |
| Perimeter P = πd | derived | 0.03991 | m | ± 7.9e-05 | from d |
| A/P = d/4 | derived | 3.1763 | mm | ± 0.0063 | from d |
| Analysis length L (T1 hole → tip) | input | 283.2 | mm | ± 2 | Module 7 |
| Sensor positions x (T1, T2, T3, T4, T6) | input | 0, 50.3, 100.96, 150.32, 200.95 | mm | ± 0.5 each | calipers, Module 7; included in q, q′ by Monte Carlo |
| Room temperature T∞ | input | 23.25 | °C | ± 0.25 | six idle sensors, Nov 30 (run_description.md) |
| Density ρ | input | 2700 | kg/m³ | ± 27 (1 %, assumed) | MatWeb, Aluminum 6061-T6: 2.70 g/cm³ |
| Specific heat c | input | 896 | J/(kg·K) | ± 18 (2 %, assumed) | MatWeb, Aluminum 6061-T6: 0.896 J/(g·°C) |
| Period τ, angular frequency ω (100 s) | input | 100 s; ω = 0.06283 | rad/s | exact (firmware clock) | Stage 5 production run (run_description.md) |
| q (100 s; sensors T1, T2, T3, T4, T6) | fitted | 21.25 | m⁻¹ | ± 0.08 | slope of ln B vs x, stage6_spatial_fits.py |
| q′ (100 s) | fitted | 19.95 | m⁻¹ | ± 0.32 | slope of phase lag vs x, stage6_spatial_fits.py |
| κ = ω/(2qq′) (100 s) | derived | 7.42 × 10⁻⁵ | m²/s | ± 0.12 × 10⁻⁵ | Monte Carlo |
| ν = κ(q² − q′²) (100 s) | derived | 3.99 × 10⁻³ | s⁻¹ | ± 1.05 × 10⁻³ | Monte Carlo |
| k = κρc (100 s) | derived | 179 | W/(m·K) | ± 5 | Monte Carlo |
| h = νρc·A/P (100 s) | derived | 30.6 | W/(m²·K) | ± 8.1 | Monte Carlo |
| Period τ, angular frequency ω (200 s) | input | 200 s; ω = 0.03142 | rad/s | exact (firmware clock) | Stage 5 production run (run_description.md) |
| q (200 s; sensors T1, T2, T3, T4) | fitted | 15.68 | m⁻¹ | ± 0.12 | slope of ln B vs x, stage6_spatial_fits.py |
| q′ (200 s) | fitted | 14.39 | m⁻¹ | ± 0.10 | slope of phase lag vs x, stage6_spatial_fits.py |
| κ = ω/(2qq′) (200 s) | derived | 6.96 × 10⁻⁵ | m²/s | ± 0.07 × 10⁻⁵ | Monte Carlo |
| ν = κ(q² − q′²) (200 s) | derived | 2.69 × 10⁻³ | s⁻¹ | ± 0.33 × 10⁻³ | Monte Carlo |
| k = κρc (200 s) | derived | 168 | W/(m·K) | ± 4 | Monte Carlo |
| h = νρc·A/P (200 s) | derived | 20.7 | W/(m²·K) | ± 2.6 | Monte Carlo |
| Period τ, angular frequency ω (300 s) | input | 300 s; ω = 0.02094 | rad/s | exact (firmware clock) | Stage 5 production run (run_description.md) |
| q (300 s; sensors T1, T2, T3, T4) | fitted | 13.09 | m⁻¹ | ± 0.10 | slope of ln B vs x, stage6_spatial_fits.py |
| q′ (300 s) | fitted | 11.77 | m⁻¹ | ± 0.15 | slope of phase lag vs x, stage6_spatial_fits.py |
| κ = ω/(2qq′) (300 s) | derived | 6.80 × 10⁻⁵ | m²/s | ± 0.10 × 10⁻⁵ | Monte Carlo |
| ν = κ(q² − q′²) (300 s) | derived | 2.23 × 10⁻³ | s⁻¹ | ± 0.32 × 10⁻³ | Monte Carlo |
| k = κρc (300 s) | derived | 164 | W/(m·K) | ± 4 | Monte Carlo |
| h = νρc·A/P (300 s) | derived | 17.2 | W/(m²·K) | ± 2.5 | Monte Carlo |
| Period τ, angular frequency ω (400 s) | input | 400 s; ω = 0.01571 | rad/s | exact (firmware clock) | Stage 5 production run (run_description.md) |
| q (400 s; sensors T1, T2, T3, T4) | fitted | 11.83 | m⁻¹ | ± 0.15 | slope of ln B vs x, stage6_spatial_fits.py |
| q′ (400 s) | fitted | 10.11 | m⁻¹ | ± 0.23 | slope of phase lag vs x, stage6_spatial_fits.py |
| κ = ω/(2qq′) (400 s) | derived | 6.57 × 10⁻⁵ | m²/s | ± 0.17 × 10⁻⁵ | Monte Carlo |
| ν = κ(q² − q′²) (400 s) | derived | 2.49 × 10⁻³ | s⁻¹ | ± 0.42 × 10⁻³ | Monte Carlo |
| k = κρc (400 s) | derived | 159 | W/(m·K) | ± 6 | Monte Carlo |
| h = νρc·A/P (400 s) | derived | 19.1 | W/(m²·K) | ± 3.3 | Monte Carlo |
| Period τ, angular frequency ω (500 s) | input | 500 s; ω = 0.01257 | rad/s | exact (firmware clock) | Stage 5 production run (run_description.md) |
| q (500 s; sensors T1, T2, T3) | fitted | 10.55 | m⁻¹ | ± 0.12 | slope of ln B vs x, stage6_spatial_fits.py |
| q′ (500 s) | fitted | 8.61 | m⁻¹ | ± 0.12 | slope of phase lag vs x, stage6_spatial_fits.py |
| κ = ω/(2qq′) (500 s) | derived | 6.92 × 10⁻⁵ | m²/s | ± 0.12 × 10⁻⁵ | Monte Carlo |
| ν = κ(q² − q′²) (500 s) | derived | 2.57 × 10⁻³ | s⁻¹ | ± 0.23 × 10⁻³ | Monte Carlo |
| k = κρc (500 s) | derived | 167 | W/(m·K) | ± 5 | Monte Carlo |
| h = νρc·A/P (500 s) | derived | 19.7 | W/(m²·K) | ± 1.8 | Monte Carlo |
| **Final κ** (200–500 s) | derived | **6.88 × 10⁻⁵** | m²/s | ± 0.18 × 10⁻⁵ | weighted mean; uncertainty = max(weighted-mean error, period scatter) |
| **Final ν** (200–500 s) | derived | **2.51 × 10⁻³** | s⁻¹ | ± 0.19 × 10⁻³ | same |
| **Final k = κρc** | derived | **166** | W/(m·K) | ± 6 | Monte Carlo (κ, ρ, c) |
| **Final h = νρc·d/4** | derived | **19.3** | W/(m²·K) | ± 1.5 | Monte Carlo (ν, ρ, c, d) |

**Code:** [lab10_parameter_table.py](../../../code/module8/lab10_parameter_table.py); inputs [stage6_spatial_fits_results.json](../../../data/module_08/stage6_spatial_fits_results.json), [run_description.md](../../../data/module_08/run_description.md).
