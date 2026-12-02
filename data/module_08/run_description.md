# Run description (lab-10 C6: "raw data and an immutable description of the run")

Every raw file below is the unmodified log written by the GUI (opened with `'x'` mode, never edited). The SHA-256 checksum identifies the exact committed bytes; recompute with `shasum -a 256 <file>`. Exclusions and fit intervals are applied only in analysis code.

## Common settings (Module 8 production runs, Nov 30, 2026)

| Item | Value |
|---|---|
| Apparatus | 6061-T6 aluminium rod, d = 12.705 ± 0.025 mm, overall 300 ± 2 mm, analysis length L = 283.2 ± 2 mm (T1 hole → tip); TEC on one end, H-bridge D9 heat / D10 cool |
| Sensor map | TEC (A1); T1 A5 x = 0; T2 A4 50.30; T3 A3 100.96; T4 A2 150.32; T6 A0 200.95 mm (±0.5), x from T1, T1 hole 16.78 mm from the TEC end. Source: [module_07_rod_instrument.md](../../docs/module_notes/module_07_rod_instrument.md) at commit `4a9c152`; common bath spread 0.45 °C; no correction coefficients |
| Control | PI on the TEC thermistor on the Arduino, K_p 25 PWM/°C, K_i 0.5 PWM/(°C·s), cooling × r = 2.83, limit ±255, T_set = 40 + 16 sin(2πt/τ), Hold on |
| Firmware | `code/module8/module_08_angstrom_controller/` at commit `4694aee` (uploaded Nov 16; unchanged since) |
| GUI | `code/module8/module_08_angstrom_gui.py` at `c9cb6eb` for the 100–400 s runs; at `76062d9` (heartbeat every 0.25 s, logged) for the 500 s run |
| Record | one line every 0.68 s, 18 fields `time_ms … signed_pwm`; each channel averaged over 1000 readings |
| Safety | output zero at start-up; 60 °C TEC shutdown; 56 °C rod-base stop; 2 s command timeout |
| Room | 23.0–23.5 °C (all six sensors idle at 10:11, before the first run); used as T∞ = 23.25 ± 0.25 °C |

## Production runs

| Period (s) | Raw file | SHA-256 (CSV) | SHA-256 (events) | Start → end (local) | How it ended | Retained cycles (analysis interval) |
|---|---|---|---|---|---|---|
| 100 | [angstrom_raw_s18_9_pilot_100_20261130_101535.csv](angstrom_raw_s18_9_pilot_100_20261130_101535.csv) | `4e5cfa7ca0e493991134fd7dd6a503a15a05e3b260f0818c3d76024165cef2f9` | `1b53f434b012dce17689c8caf29da1e2ea67a262a63442e29c25479d9c1050d2` | 10:15:41 → 11:38:47 | operator STOP | 8–12 (700–1200 s) |
| 200 | [angstrom_raw_s18_10_pilot_200_run3_20261130_124304.csv](angstrom_raw_s18_10_pilot_200_run3_20261130_124304.csv) | `e5bd242cdd4dd29f22e0037d01fd5090af8390ecbd2f8e29e7b0be37fae72aea` | `7755e524de6d1169c825ee4d7f47488e531591f7b63702fbe375940eff1ada6f` | 12:43:09 → 13:23:16 | operator STOP | 6–10 (1000–2000 s) |
| 300 | [angstrom_raw_stage5_production_300_20261130_132906.csv](angstrom_raw_stage5_production_300_20261130_132906.csv) | `8bc3f151bcf21f843936094408652d333d310054ac9129e601f13bd64fe6cd5a` | `0597a4ab3ae644adcd14593d6ab76ea0804ef71fb2a050fffabd13e759e8cbda` | 13:29:11 → 14:28:10 | operator STOP | 5–9 (1200–2700 s) |
| 400 | [angstrom_raw_stage5_production_400_20261130_142849.csv](angstrom_raw_stage5_production_400_20261130_142849.csv) | `cb41a90c5185d4a9670a6313d29eb03b18bba0b33132e102d33cd47197e2b83d` | `f773f97da3737e2d6ef6674a271be1a60c0ca3c3a2b651eff787d396e90aff28` | 14:28:55 → 15:20:37 | 2 s heartbeat TIMEOUT (output zeroed by firmware) | 3–7 (800–2800 s), chosen by hand |
| 500 | [angstrom_raw_stage5_production_500_20261130_153414.csv](angstrom_raw_stage5_production_500_20261130_153414.csv) | `6fce6062efb0bcc52e71c2244c6bc2233be6a65ca09ce2a256cca33ea13c9072` | `0fb9f123d20f9062fa797cc57f35ed8bcf4eda5e5e50c8bb73bb7f499c7edd23` | 15:34:20 → 17:04:01 | operator STOP | 4–8 (1500–4000 s) |

Retained intervals are selected by [stage5_production.py](../../code/module8/stage5_production.py) (settling rule from S18.9–S18.10). Unused attempts (S18.10 attempts 1–2, 400 s rerun) are kept in this folder with their logs; see [stage5_production.md](../../docs/module_notes/module_08/part1/stage5_production.md).

## Stationary run (Module 7, used for the stationary m² comparison)

| Item | Value |
|---|---|
| Raw file | [rod_raw_main_step_20to45_20261102_113833.csv](../module_07/rod_raw_main_step_20to45_20261102_113833.csv) |
| SHA-256 | `154677ae8ef6bca339a54c672f6459b3276dce81b36496bcf9af3337e0c8f45a` |
| Date | Nov 2, 2026, started 11:38 |
| Settings | PI (K_p 16, K_i 0.5) on the TEC: 20 °C for 90 s, then 45 °C; stopped early with the instructor's OK |
| Code | `code/module7/` at commit `cc05d14` |
| Analysis interval | last 120 s (t = 975–1095 s), [stationary_fit.py](../../code/module7/stationary_fit.py); write-up in [module_07_rod_instrument.md](../../docs/module_notes/module_07_rod_instrument.md) §8 |
| Caveat | far sensors still rising 0.13–0.17 °C/min (late transient, not fully stationary) |
