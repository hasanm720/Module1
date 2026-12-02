# S18.6 Apply The Feedforward Command

**Lab step:** [lab-09, Stage 3, S18.6](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) "Apply The Feedforward Command". Done Nov 18.

## Checklist

| # | Page asks | Status |
|---|---|---|
| 1 | Apply the S18.5 command, no P or I feedback | ✅ |
| 2 | Plot TEC and T_set on one axis; compare means, amplitudes; phase lag | ✅ Fig. 1 |
| 3 | Inspect rod-base T1 waveform | ✅ |
| 4 | Record revised settings if needed | ✅ none needed |
| 5–6 | Common time fit; calculated vs applied PWM; **table** | ✅ Table 1 |
| 7 | Question: match to predicted mean and amplitude; remaining lag | ✅ |

## Run

u = 33.9 + 30.1 sin(ωt), 100 s, 10 cycles, no feedback, ended DONE. Rod started ≈ 24 °C. [angstrom_raw_s18_6_feedforward_100_20261118_110221.csv](../../../../data/module_08/angstrom_raw_s18_6_feedforward_100_20261118_110221.csv)

**Fig. 1** — TEC, T_set and T1 on one axis, with applied PWM:

![S18.6 feedforward response](../../../figures/module_08/s18_6_feedforward_response.png)

**Table 1** ([s18_6_feedforward.md](../../../tables/module_08/s18_6_feedforward.md)); common time fit, last 3 complete cycles (t = 700–1000 s):

| 100 s case | u_a (PWM) | u_b (PWM) | Mean TEC temperature (°C) | Oscillation amplitude (°C) | Phase lag relative to setpoint (°) |
|---|---|---|---|---|---|
| S18.5 steady-state prediction | 33.9 | 30.1 | 40.00 | 16.00 | 0 |
| S18.6 measured response | 33.9 | 30.1 | 41.49 | 3.67 | 71.4 |

Calculated and applied PWM agree (33.89/30.13 calculated, 33.9/30.1 fitted from the log).

## Results

- **Mean:** 41.49 vs 40.00 °C (1.5 °C high; still drifting +0.04 °C/min; χh is only approximately linear here).
- **Amplitude:** 3.67 vs 16.00 °C, only **23 %**. The steady-state calibration ignores thermal lag; at 100 s the TEC cannot follow (low-pass, as in S18.3).
- **Phase lag:** **71.4°** (≈ 20 s).
- **T1 (rod base):** mean 37.97 °C, amplitude 1.36 °C, lag 113°; sinusoidal but smaller and later still. TEC residual 0.48 °C is inflated by short noise bursts on the TEC thermistor (≈ 400 s, 950–1000 s); T1 residual 0.15 °C.

**Answer:** the mean is close (within 1.5 °C), but the amplitude is far too small and ≈ 71° of lag remains. Feedforward alone cannot produce the requested boundary at 100 s, which motivates feedback in S18.7.

Code: [s18_5_6_feedforward.py](../../../../code/module8/s18_5_6_feedforward.py) `--s18-6`
