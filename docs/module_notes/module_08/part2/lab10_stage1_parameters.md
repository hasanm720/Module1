# Lab-10 Stage 1 Parameter Table And Uncertainty

**Lab step:** [lab-10, Stage 1](https://sethfraden.github.io/Phys39F26-course/labs/lab-10/): "Create one table containing every input, fitted quantity, derived result, unit, uncertainty, and source." Done Dec 1.

## Checklist

| Page asks | Status |
|---|---|
| One table: every input, fitted and derived quantity, with unit, uncertainty, source | ✅ [lab10_s1_parameter_table.md](../../../tables/module_08/lab10_s1_parameter_table.md) |
| Rows: period and ω; sensor positions; d, A, P; q, q′; κ, ν; ρ, c; final k and h | ✅ all present (per period and final) |
| Uncertainty by analytic, bootstrap or Monte Carlo propagation | ✅ Monte Carlo, 200 000 draws |
| Include sensor-position uncertainty | ✅ ±0.5 mm, inside the q, q′ uncertainties |
| Check units and dimensions before inserting numbers | ✅ dimension line in the table file |

## Result

| | 100 s | 200 s | 300 s | 400 s | 500 s | **Final (200–500 s)** |
|---|---|---|---|---|---|---|
| k (W/(m·K)) | 179 ± 5 | 168 ± 4 | 164 ± 4 | 159 ± 6 | 167 ± 5 | **166 ± 6** |
| h (W/(m²·K)) | 30.6 ± 8.1 | 20.7 ± 2.6 | 17.2 ± 2.5 | 19.1 ± 3.3 | 19.7 ± 1.8 | **19.3 ± 1.5** |

- 100 s is listed but not combined (κ 3.5σ high, Stage 6 part B).
- ρ = 2700 kg/m³ and c = 896 J/(kg·K) from MatWeb (Aluminum 6061-T6); their 1 % and 2 % uncertainties are assumed.

Code: [lab10_parameter_table.py](../../../../code/module8/lab10_parameter_table.py)
