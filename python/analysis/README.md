# Reproducing the Module 8 (Angstrom) result

These steps rerun the final thermal-transport analysis (lab-10 F1/C6) from the raw data and reproduce every reported number and figure: q, q′, κ, ν, aluminium k and side-loss h.

No hardware is needed. Nothing writes to the raw CSVs.

## 1. Environment

- Python 3 with numpy, matplotlib, reportlab and Pillow. The team used the conda environment `phys39a`: `/opt/anaconda3/envs/phys39a/bin/python`.
- Run every command from the repository root.

```sh
PY=/opt/anaconda3/envs/phys39a/bin/python   # or any python with the packages above
```

## 2. Check the raw data

The raw runs used, one per period (τ = 100, 200, 300, 400, 500 s), and their SHA-256 checksums are listed in [data/module_08/run_description.md](../../data/module_08/run_description.md).

To check a file:

```sh
shasum -a 256 data/module_08/angstrom_raw_stage5_production_300_20261130_132906.csv
```

## 3. Run the analysis (one command)

```sh
$PY python/analysis/run_analysis.py
```

This runs four scripts in `code/module8/`, unchanged and in order:

| Step | Script | Produces |
|---|---|---|
| 1 production | `stage5_production.py` | retained 5-cycle interval and per-sensor fit (B, φ) for each period |
| 2 spatial | `stage6_spatial_fits.py` | q, q′, κ, ν per period; finite-tip check; Monte Carlo uncertainties → `data/module_08/stage6_spatial_fits_results.json` |
| 3 lengths | `stage6_characteristic_lengths.py` | κ and ν across periods; 1/m, 1/q, 1/q′ |
| 4 histories | `stage6_temperature_histories.py` | 300 s model traces and measured-vs-modelled overlay |

- Step 2 takes the longest, a few minutes.
- The Monte Carlo uses a fixed random seed, so a rerun gives identical numbers.
- To restart part-way through, use `--from spatial`, `--from lengths` or `--from histories`.

## 4. Final values and checks

```sh
$PY code/module8/lab10_parameter_table.py   # k and h with uncertainties -> docs/tables/module_08/lab10_s1_parameter_table.md
$PY code/module8/lab10_checks.py            # accepted-value, Biot, finite-length and residual checks -> docs/figures/module_08/lab10_residuals_300s.png
```

## 5. What you should get

| Quantity | Value |
|---|---|
| κ (200–500 s weighted mean) | (6.88 ± 0.18) × 10⁻⁵ m²/s |
| ν | (2.51 ± 0.19) × 10⁻³ s⁻¹ |
| k = κρc | 166 ± 6 W/(m·K) |
| h = νρc·d/4 | 19.3 ± 1.5 W/(m²·K) (upper estimate) |
| q, q′ at 300 s | 13.09 ± 0.10 and 11.77 ± 0.15 m⁻¹ |
| Transverse Biot number hd/(4k) | 3.7 × 10⁻⁴ |

The full per-period table is in [lab10_s1_parameter_table.md](../../docs/tables/module_08/lab10_s1_parameter_table.md).

## 6. Rebuild the documents (optional)

```sh
$PY code/module8/F1/build_f1.py --commit <hash>        # write-up md + F1_Chen_Hasan_writeup.pdf
$PY code/module8/F1/slides_figures.py                  # slide figures
$PY code/module8/F1/build_parameter_sheet.py           # parameter sheet
```

The write-up is [docs/assessments/final_thermal_transport_analysis.md](../../docs/assessments/final_thermal_transport_analysis.md). Step-by-step lab notes are in [docs/module_notes/module_08/](../../docs/module_notes/module_08/).
