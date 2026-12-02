# S18.5 Specify The Setpoint And Construct Feedforward

**Lab step:** [lab-09, Stage 3, S18.5](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) "Specify The Setpoint And Construct Feedforward". Done Nov 18.

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1–2 | T_set = T_a + T_b sin(ωt); first trial 40 + 16 sin, τ = 100 s | ✅ |
| 3 | u_a = (T_a − T_room)/χh, u_b = T_b/χh with measured χh and room T | ✅ |
| 4 | Prediction: mean T_room + χh·u_a, amplitude χh·u_b | ✅ |
| 5 | Plot u(t) before applying; heating branch and in range | ✅ Fig. 1 |
| 6 | Revise if unsafe (56 °C rod-base limit first) | ✅ not needed |
| Save | Module 4 slopes and their ratio; feedforward settings; applied PWM | ✅ |

## Setpoint and inputs

- T_set(t) = 40 + 16 sin(2πt/100 s), ω = 0.0628 rad/s; range 24–56 °C.
- **Module 4 slopes:** χh = 0.5311 °C/PWM, χc = 0.1878 °C/PWM, ratio r = χh/χc = **2.83**. Room T = 22 °C (S18.3).

## Feedforward command

- **u_a = (40 − 22)/0.5311 = 33.89 PWM**
- **u_b = 16/0.5311 = 30.13 PWM**
- u(t) = 33.89 + 30.13 sin(ωt) runs **+3.77 to +64.02 PWM**: heating branch (u > 0) and well within ±255. No safety revision needed.
- **Prediction:** mean 22 + 0.5311 × 33.89 = **40.00 °C**, amplitude 0.5311 × 30.13 = **16.00 °C**.
- Applied PWM: logged in the S18.6 run, [angstrom_raw_s18_6_feedforward_100_20261118_110221.csv](../../../../data/module_08/angstrom_raw_s18_6_feedforward_100_20261118_110221.csv) (fitted u = 33.9 + 30.1 sin ωt).

**Fig. 1** — T_set(t) and u(t), plotted before applying:

![S18.5 feedforward command](../../../figures/module_08/s18_5_feedforward_command.png)

Code: [s18_5_6_feedforward.py](../../../../code/module8/s18_5_6_feedforward.py) `--feedforward`
