# A5 — Boundary Control, Thermal Diffusion, and Angstrom Model Validity

**Muhammad Hasan · PHYS 39a · team-shared measurements and analysis · December 3, 2026**  
Repository: [hasanm720/Module1, branch `mainv2`](https://github.com/hasanm720/Module1/tree/mainv2). Analysis-code checkpoint: [`3f5f927`](https://github.com/hasanm720/Module1/commit/3f5f927ed2993b75a4835ef6a0b38366da82217e). This synthesis reuses common raw data and existing Stage 6 results; no new measurement or simulation was performed for A5.

## Part 1 — Evidence that the S18 procedure was followed

The team’s completed [S18 evidence table](https://github.com/hasanm720/Module1/blob/mainv2/docs/tables/module_08/s18_evidence_table.md) has one row for each step S18.1–S18.10, with the principal result, evidence, and departures. It records the sensor verification and common-bath check (S18.1), live GUI/raw record procedure (S18.2), both raw-PWM modes (S18.3–S18.4), feedforward (S18.5–S18.6), P/PI trials (S18.7–S18.8), and pilot settling checks (S18.9–S18.10). Important departures: the existing Module 7 rod holes were used (about 50 mm sensor spacing); the S18.9 tolerance was set from measured scatter after the run because room noise prevented the initial noise-only settling rule; and two S18.10 attempts ended by the 2 s heartbeat timeout before the third attempt completed.

**Data and code.** Raw six-channel records and event logs are in [`data/module_08/`](https://github.com/hasanm720/Module1/tree/mainv2/data/module_08). Analysis is in [`code/module8/`](https://github.com/hasanm720/Module1/tree/mainv2/code/module8), including [`stage5_production.py`](https://github.com/hasanm720/Module1/blob/mainv2/code/module8/stage5_production.py), [`stage6_spatial_fits.py`](https://github.com/hasanm720/Module1/blob/mainv2/code/module8/stage6_spatial_fits.py), [`stage6_temperature_histories.py`](https://github.com/hasanm720/Module1/blob/mainv2/code/module8/stage6_temperature_histories.py), and [`s19_focused_control_sim.py`](https://github.com/hasanm720/Module1/blob/mainv2/code/module8/s19_focused_control_sim.py). The committed numeric fit output is [`stage6_spatial_fits_results.json`](https://github.com/hasanm720/Module1/blob/mainv2/data/module_08/stage6_spatial_fits_results.json). The analysis-code checkpoint used for the scientific values and fitted figures is `3f5f927ed2993b75a4835ef6a0b38366da82217e`; the example PDF cites an earlier A5 build checkpoint (8370a04).

**Production runs and retained intervals:** 100 s: S18.9 pilot, cycles 8–12, 700–1200 s; 200 s: S18.10 run 3, cycles 6–10, 1000–2000 s; 300 s: production, cycles 5–9, 1200–2700 s; 400 s: production, cycles 3–7, 800–2800 s (manually selected after heartbeat termination); 500 s: production, cycles 4–8, 1500–4000 s. Exact raw filenames and events are in [`stage5_production.md`](https://github.com/hasanm720/Module1/blob/mainv2/docs/module_notes/module_08/part1/stage5_production.md). Figure sources are the existing Stage 6 analysis outputs; redrawn panels below use the committed numerical fit results and link to the original stage figures.

## Part 2 — Question 1: What made the measured TEC temperature track the setpoint, and why?

**Tuned PI feedback was the only measured method that met all three pre-set criteria.** The requested waveform is \(T_{set}=40+16\sin(2\pi t/\tau)\): its mean is 40 °C, amplitude 16 °C, and phase is fixed relative to the time reference. A response can be sinusoidal but still fail to reproduce the requested mean, amplitude, and phase. The team criteria were \(|\bar T-40|\leq1\ ^\circ\mathrm C\), amplitude ratio 0.90–1.10, and absolute lag no more than 20°, over at least three settled cycles.

Zero-centered raw PWM, \(u=50\sin\omega t\), produced a near-sinusoidal TEC temperature but its mean sat 5.4–5.8 °C above room. At 100 s the fundamental amplitude was 4.24 °C and a twice-per-cycle residual was 0.54 °C. The different heating and cooling susceptibilities (\(\chi_h=0.53\) and \(\chi_c=0.19\ ^\circ\mathrm C/\mathrm{PWM}\)) explain this asymmetry. Keeping the command on the heating branch, \(u=34+30\sin\omega t\), reduced the residual to 0.07 °C (about 2% of the fundamental). The waveform shape improved, but neither raw-PWM method independently imposed the required mean, amplitude, and phase.

Static feedforward (\(u_a=33.89\), \(u_b=30.13\) PWM) gave +1.49 °C mean error, only 0.230 of the requested amplitude, a 71.4° lag, and 10.89 °C RMS error. A steady calibration does not compensate for the TEC’s low-pass response (observed time scale about 50–90 s), so the oscillation is attenuated and delayed. P-only control at \(K_p=16\) PWM/°C reduced the mean error but still gave −1.90 °C, an amplitude ratio of 0.791 and a 22.2° lag. Adding integral action (\(K_i=0.5\) PWM/(°C·s)) eliminated the mean offset and raised the ratio to 0.950, but increased lag to 25.3°. Raising \(K_p\) to 25 cut lag to 17.2° and made PI satisfy all criteria.

| Period | Method | \(K_p\) (PWM/°C) | \(K_i\) (PWM/(°C·s)) | Mean error (°C) | Amplitude ratio | Lag (°) | RMS (°C) |
|---|---|---:|---:|---:|---:|---:|---:|
| 100 s | Feedforward | — | — | +1.49 | 0.230 | 71.4 | 10.89 |
| 100 s | P only | 16 | 0 | −1.90 | 0.791 | 22.2 | 4.92 |
| 100 s | Initial PI | 16 | 0.5 | 0.00 | 0.950 | 25.3 | 4.88 |
| 100 s | Selected PI | 25 | 0.5 | 0.00 | 0.944 | 17.2 | 3.35 |
| 200 s | PI, same gains | 25 | 0.5 | 0.00 | 0.989 | 9.8 | 1.93 |
| 300 s | PI, same gains | 25 | 0.5 | 0.00 | 1.002 | 6.5 | 1.28 |

![Boundary control](../figures/module_08/s18_8_tracking.png)

*Figure 1. Boundary-control comparison at 100 s, based on the measured last-three-settled-cycle fit metrics. Feedforward is S18.6 (700–1000 s); P-only and selected PI are S18.7 (400–700 s and 500–800 s). Original measured traces: [`s18_8_tracking.png`](https://github.com/hasanm720/Module1/blob/mainv2/docs/figures/module_08/s18_8_tracking.png); records and trial log: [`s18_8_tracking.md`](https://github.com/hasanm720/Module1/blob/mainv2/docs/tables/module_08/s18_8_tracking.md) and [`s18_7_trial_log.md`](https://github.com/hasanm720/Module1/blob/mainv2/docs/tables/module_08/s18_7_trial_log.md).*

The selected gains \(K_p=25\), \(K_i=0.5\) were used at 200 and 300 s without retuning. Their lags decreased to 9.8° and 6.5°, while amplitude ratios approached unity. PWM saturation occurred only briefly during start-up; there was no sustained saturation in settled tracking. The focused Stage 3 coupled TEC–rod simulation supports the mechanism: integral action corrected P-only mean error from −2.71 to 0.00 °C and increased amplitude ratio from 0.794 to 0.897, but lag increased from 12.7° to 16.1°. Increasing proportional gain then improved the simulated lag to 10.5° and ratio to 0.910. This is a mechanism check, not a perfect duplicate of the experiment: the simulator feeds back on rod-base T0 and updates faster, while the experiment feeds back on the embedded TEC thermistor at 0.68 s intervals.

**Why measured T1 is the Angstrom boundary.** The rod equation needs the temperature of the rod itself at \(x=0\). The setpoint is only a request; the embedded TEC thermistor measures upstream of the TEC–rod contact. At 300 s, the embedded TEC swing was 16.0 °C but measured T1 swung only 8.7 °C and lagged the TEC measurement by 0.46 rad. The Angstrom analysis therefore uses the measured T1 waveform, not the setpoint or embedded TEC temperature.

## Part 3 — Question 2: What do the characteristic lengths mean in \(T(x,t)\)?

Let \(\theta=T-T_\infty\). The one-dimensional rod equation is

\[\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta.\]

The measured T1 waveform supplies the boundary condition at the base, and the tip at \(L=283.2\pm2\) mm is treated as insulated. The settled temperature is the sum of a finite-length steady mean profile and a periodic oscillation:

\[T(x,t)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)}+B_0e^{-qx}\cos(\omega t-q'x+\phi_0).\]

Here \(m=\sqrt{\nu/\kappa}\) and \(q+iq'=\sqrt{(\nu+i\omega)/\kappa}\). The mean uses the finite insulated-tip form because \(mL\simeq1.4\). The semi-infinite oscillation form is retained only where its finite-tip correction is below 5% in amplitude and 0.05 rad in phase; near the tip the finite-length factor \(\cosh[s(L-x)]/\cosh(sL)\) is needed.

The characteristic lengths describe different parts of the solution: \(\ell_{mean}=1/m\) is the distance for the mean excess above room to fall by a factor of \(e\); \(\ell_{amp}=1/q\) is the distance for oscillation amplitude to fall by \(e\); and \(\ell_{phase}=1/q'\) is the distance for one radian of phase delay. The mean length depends on the steady balance between conduction and heat loss, not forcing frequency, so it remains nearly constant. Amplitude and phase lengths depend on \(\omega\) and increase as period increases.

![Characteristic lengths](../figures/module_08/stage6_characteristic_lengths.png)

*Figure 2. Characteristic lengths over 100–500 s. Curves use the Stage 6 reference pair \(\kappa=(6.87\pm0.18)\times10^{-5}\ \mathrm{m^2/s}\), \(\nu=(2.52\pm0.20)\times10^{-3}\ \mathrm{s^{-1}}\) (weighted 200–500 s fits); points show fitted lengths from the five periods and the independent mean profile. Original Stage 6 plot: [`stage6_characteristic_lengths.png`](https://github.com/hasanm720/Module1/blob/mainv2/docs/figures/module_08/stage6_characteristic_lengths.png). See the [Stage 6 fit note](https://github.com/hasanm720/Module1/blob/mainv2/docs/module_notes/module_08/part1/stage6_spatial_fits.md) for derivation and finite-rod checks.*

From 100 to 500 s, fitted \(\ell_{amp}\) increases from about 47 to 95 mm and \(\ell_{phase}\) from about 50 to 116 mm. The mean-profile length is about 198–209 mm. At 100 s the oscillation decreases from 5.84 °C at T1 to 0.081 °C at T6 (about 201 mm), close to the noise floor. At 500 s all retained sensors have more usable amplitude, but the far sensors become more affected by the insulated-tip boundary. In the 300 s history, the swing decreases from 8.67 °C at T1 to 2.35 °C at T3 (101 mm), with a phase lag of 1.164 rad, or approximately 56 s.

## Question 3 — How do the measurements determine diffusivity and heat loss?

A common sinusoidal fit at each sensor gives the local mean \(a_i\), amplitude \(B_i\), and phase \(\phi_i\). The slope of \(\ln B_i\) versus position is \(-q\); the slope of unwrapped phase lag versus position is \(q'\). The diffusion equation gives \(2qq'=\omega/\kappa\) and \(q^2-q'^2=\nu/\kappa\), so

\[\kappa=\frac{\omega}{2qq'},\qquad \nu=\kappa(q^2-q'^2).\]

| Period | Sensors retained | \(q\) (m⁻¹) | \(q'\) (m⁻¹) | \(\kappa\) (10⁻⁵ m²/s) | \(\nu\) (10⁻³ s⁻¹) | Mean-fit \(m\) (m⁻¹) |
|---|---|---:|---:|---:|---:|---:|
| 100 s | T1, T2, T3, T4, T6 | 21.25 ± 0.08 | 19.95 ± 0.32 | 7.41 ± 0.13 | 3.98 ± 1.00 | 4.93 ± 0.09 |
| 200 s | T1–T4 | 15.68 ± 0.12 | 14.39 ± 0.10 | 6.96 ± 0.08 | 2.69 ± 0.27 | 4.79 ± 0.10 |
| 300 s | T1–T4 | 13.09 ± 0.10 | 11.77 ± 0.15 | 6.80 ± 0.11 | 2.23 ± 0.30 | 4.96 ± 0.11 |
| 400 s | T1–T4 | 11.83 ± 0.15 | 10.11 ± 0.23 | 6.56 ± 0.18 | 2.48 ± 0.41 | 4.84 ± 0.10 |
| 500 s | T1–T3 | 10.55 ± 0.12 | 8.61 ± 0.12 | 6.92 ± 0.14 | 2.56 ± 0.20 | 5.06 ± 0.11 |

![Spatial fits](../figures/module_08/stage6_spatial_fits.png)

*Figure 3. Spatial amplitude (log scale), phase lag, and mean-excess fits at the five production periods. Intervals: 100 s cycles 8–12; 200 s cycles 6–10; 300 s cycles 5–9; 400 s cycles 3–7; 500 s cycles 4–8. Original Stage 6 plot: [`stage6_spatial_fits.png`](https://github.com/hasanm720/Module1/blob/mainv2/docs/figures/module_08/stage6_spatial_fits.png). Fit uncertainties, residuals, exclusions and validity checks: [Stage 6 spatial-fit note](https://github.com/hasanm720/Module1/blob/mainv2/docs/module_notes/module_08/part1/stage6_spatial_fits.md).*

The 200–500 s diffusivity results agree (\(\chi^2=4.7\) for 3 degrees of freedom), with reference \(\kappa=(6.87\pm0.18)\times10^{-5}\ \mathrm{m^2/s}\), consistent with 6061 aluminium (about \(6.9\times10^{-5}\ \mathrm{m^2/s}\)). The 100 s value departs most, by 3.5 standard deviations, exceeding its reported uncertainty. Its short 47 mm amplitude length makes the fit sensitive to ±0.5 mm sensor-position uncertainty and the weak far-sensor signal. The oscillation-derived reference loss is \(\nu=(2.52\pm0.20)\times10^{-3}\ \mathrm{s^{-1}}\).

The finite-tip check retains T1–T3 at every period and T4 through 400 s; T6 is excluded from 200 s onward (phase correction up to 0.17 rad) and T4 is excluded at 500 s. Residuals are at most about 1% in \(\ln B\) and 0.05 rad in phase. The transverse Biot number \(Bi_\perp=hd/(4k)=1.9\times10^{-4}\ll0.1\) supports a cross-sectionally uniform temperature and the 1-D model. The mean profile uses the finite insulated-tip form, with \(mL=1.36–1.43\) and \(m=4.8–5.1\ \mathrm{m^{-1}}\), consistent with the Module 7 full-length result of \(4.4\pm1.2\ \mathrm{m^{-1}}\). A repeatable −0.12 to −0.16 °C residual at T3 suggests a small sensor offset.

The main limitation is that one constant heat-loss rate does not describe both the mean and oscillation. The oscillation implies \(\sqrt{q^2-q'^2}=5.7–6.2\ \mathrm{m^{-1}}\) for 200–500 s, while the mean gives \(m=4.8–5.1\ \mathrm{m^{-1}}\), so the oscillation-derived loss is about 1.5 times larger. Because \(\nu\) depends on the small difference \(q^2-q'^2\), it is much less robust than \(\kappa\).

## Question 4 — How well do theory, experiment, and simulation agree?

The matched comparison uses the settled 300 s production run, cycles 5–9 (1200–2700 s). Measured analytical inputs include geometry, sensor positions, ambient temperature \(T_\infty=23.25\pm0.25\ ^\circ\mathrm C\), and the T1 boundary waveform. The \(\kappa\) and \(\nu\) values were fitted from the 200–500 s spatial data, including this 300 s run; the analytical comparison is therefore a consistency check, not independent validation. The numerical TEC–rod simulation uses handbook aluminium properties and assumed \(h=10\ \mathrm{W/(m^2 K)}\), without fitting to this run, so it is an independent model comparison.

![Integrated temperature histories](../figures/module_08/stage6_experiment_theory_simulation_300s.png)

*Figure 4. Matched 300 s production run (cycles 5–9, t = 1200–2700 s): measured T1, T3 and T6, analytical prediction using measured T1 as the rod boundary, and the independent numerical TEC–rod model. Original integrated Stage 6 figure: [`stage6_experiment_theory_simulation_300s.png`](https://github.com/hasanm720/Module1/blob/mainv2/docs/figures/module_08/stage6_experiment_theory_simulation_300s.png).*

**Agreement — downstream heat transport.** Starting from measured T1, theory reproduces downstream decay and delay: at T3 the predicted/measured amplitudes are 2.30/2.35 °C and phases are 1.166/1.164 rad. Across retained downstream sensors, amplitudes agree within 1–13% and phases within 0.03 rad. Relative to its own rod base, the numerical model also matches transport ratios: T6/T1 amplitude ratio is 0.077 simulated versus 0.078 measured, and T1-to-T6 phase difference is 2.49 versus 2.48 rad.

**Discrepancy — boundary and mean.** The numerical model predicts a 12.4 °C rod-base swing rather than 8.7 °C measured and a 0.30 rad lag behind setpoint rather than 0.57 rad. The simulator controls the rod end through an almost ideal contact, while the experiment controls an embedded TEC thermistor; the real TEC–rod contact attenuates and delays T1. This is a control/contact difference, not a failure of the downstream rod transport model. The measured downstream means are also 0.65–1.56 °C above the analytical curve, consistent with the heat-loss mismatch from Question 3.

## Conclusion

The evidence supports diffusion along the aluminium rod, with \(\kappa\approx6.9\times10^{-5}\ \mathrm{m^2/s}\) consistently inferred over 200–500 s. The spatial decay of oscillation amplitude and increase in phase lag follow the predicted forms, and tuned PI feedback tracks the requested boundary at 100, 200 and 300 s without retuning after the 100 s gain selection. Heat loss is evident but less certain: mean and oscillatory profiles imply loss rates differing by about 1.5. The data therefore support the Angstrom diffusion model but do not yet establish that one constant heat-loss coefficient fully describes both the steady and periodic profiles. The most useful next step is common-bath sensor recalibration near 35 °C, followed by a steady 40 °C run with ambient temperature measured next to the rod, to distinguish sensor offset from temperature-dependent heat loss. This extension was not performed for A5.

## Supporting repository work

- [Team S18 evidence table](https://github.com/hasanm720/Module1/blob/mainv2/docs/tables/module_08/s18_evidence_table.md)
- [Stage 5 production log and exact intervals](https://github.com/hasanm720/Module1/blob/mainv2/docs/module_notes/module_08/part1/stage5_production.md)
- [Stage 6 fit note, algebra, uncertainties, residuals, finite-length and Biot checks](https://github.com/hasanm720/Module1/blob/mainv2/docs/module_notes/module_08/part1/stage6_spatial_fits.md)
- [Stage 6 result JSON](https://github.com/hasanm720/Module1/blob/mainv2/data/module_08/stage6_spatial_fits_results.json)
- [S18.7 PI trial log](https://github.com/hasanm720/Module1/blob/mainv2/docs/tables/module_08/s18_7_trial_log.md)
- [S18.8 boundary-control comparison](https://github.com/hasanm720/Module1/blob/mainv2/docs/tables/module_08/s18_8_tracking.md)
- [Focused PI-control simulation](https://github.com/hasanm720/Module1/blob/mainv2/docs/module_notes/module_08/part1/s19_focused_control_sim.md)