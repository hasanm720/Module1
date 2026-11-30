# S18.4 — Simulation table: zero-centered vs positive-only PWM (100 s drive)

**Lab step:** lab-09, Stage 2, S18.4: "Simulate both 100 s drives using the applied u_a and u_b from the experimental table. Use the same measured room temperature, susceptibilities, and thermal time constant for both simulations."

**Model:** one-lump TEC (the course simulator's lumped mode), room = start = 22 °C, χh = 0.5311 and χc = 0.1878 °C/PWM (Module 4), τ = 91.69 s (Module 6), the same for both runs. Values are the **browser simulator's** "Settled response" and residual readouts (run to ≈ 1350 s, Nov 30); our Python reproduction gave 3.07 / 0.31 and 2.72 / 0.01 (its positive-only residual still held start-up decay).

| 100 s drive | u_a (PWM) | u_b (PWM) | Fundamental amplitude (°C) | Residual amplitude (°C) |
|---|---|---|---|---|
| Zero-centered | 0 | 50 | 3.074 | 0.313 |
| Positive-only | 34 | 30 | 2.725 | 0.000 |

**Simulator data:** [zero CSV](../../../data/module_08/s18_4_simulator/s18_4_sim_zero_ua0_ub50_100s.csv), [positive CSV](../../../data/module_08/s18_4_simulator/s18_4_sim_positive_ua34_ub30_100s.csv); screenshots [zero settled](../../../data/module_08/s18_4_simulator/s18_4_sim_zero_ua0_ub50_settled.png), [positive settled](../../../data/module_08/s18_4_simulator/s18_4_sim_positive_ua34_ub30_settled.png).
**Figure:** [s18_4_simulation.png](../../../docs/figures/module_08/s18_4_simulation.png)
