# S18.8 — 100 s tracking comparison

**Lab step:** lab-09, Stage 3, S18.8 "Compare the Measured Boundary Responses": "How closely did the TEC follow the requested temperature?"

**Settings:** 100 s period, T_set = 40 + 16 sin(ωt). Fit over the last 3 complete (settled) cycles. Mean error = fitted mean − 40 °C; ratio = fitted TEC amplitude / 16 °C; lag = TEC behind setpoint; RMS of T_TEC − T_set over the same cycles. Feedforward logged no setpoint, so T_set is rebuilt from its PWM (same phase).

**Criteria (team):** |mean error| ≤ 1 °C, amplitude ratio 0.90–1.10, |phase lag| ≤ 20°.

| 100 s tracking trial | Run link | Mean error (°C) | Fitted / requested amplitude | Phase lag relative to setpoint (°) | RMS tracking error (°C) |
|---|---|---|---|---|---|
| Feedforward (S18.6), u = 33.9 + 30.1 sin ωt | [angstrom_raw_s18_6_feedforward_100_20261118_110221.csv](../../../data/module_08/angstrom_raw_s18_6_feedforward_100_20261118_110221.csv) | +1.49 | 0.230 | 71.4 | 10.89 |
| P only (S18.7), Kp 16 | [angstrom_raw_s18_7_100_P_20261123_100206.csv](../../../data/module_08/angstrom_raw_s18_7_100_P_20261123_100206.csv) | −1.90 | 0.791 | 22.2 | 4.92 |
| Selected PI (S18.7), Kp 25, Ki 0.5 | [angstrom_raw_s18_7_100_PI2_20261123_103545.csv](../../../data/module_08/angstrom_raw_s18_7_100_PI2_20261123_103545.csv) | 0.00 | 0.944 | 17.2 | 3.35 |

Only the selected PI meets all three criteria.

**Code:** [s18_8_comparison.py](../../../code/module8/s18_8_comparison.py). **Figure:** [s18_8_tracking.png](../../figures/module_08/s18_8_tracking.png)
