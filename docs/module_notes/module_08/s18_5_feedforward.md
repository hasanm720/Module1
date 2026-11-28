# S18.5 Specify the Setpoint and Construct Feedforward

**Lab step:** lab-09, Stage 3, S18.5 "Specify the Setpoint and Construct Feedforward".

- Setpoint: T_set(t) = 40 + 16 sin(2πt / 100 s), requested range 24–56 °C (the 56 °C rod-base limit takes precedence).
- Inputs: χh = 0.5311 °C/PWM (Module 4), T_room = 22 °C (measured in S18.3).
- **u_a = (T_a − T_room)/χh = (40 − 22)/0.5311 = 33.89 PWM; u_b = T_b/χh = 16/0.5311 = 30.13 PWM.**
- u(t) = 33.89 + 30.13 sin(ωt) runs from **+3.77 to +64.02 PWM**: entirely on the heating branch (u > 0) and well within ±255.
- Steady-state calibration predicts a TEC mean of 40.00 °C and an oscillation amplitude of 16.00 °C.
- Figure (plotted before applying, as the page asks): [s18_5_feedforward_command.png](../../figures/module_08/s18_5_feedforward_command.png). Code: [s18_5_6_feedforward.py](../../../code/module8/s18_5_6_feedforward.py) `--feedforward`.
