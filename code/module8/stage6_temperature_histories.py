"""Lab-09 Stage 6, parts C-D: temperature histories at 300 s (theory, measurement, numerical model).

    python code/module8/stage6_temperature_histories.py

Run: the settled 300 s production run (Stage 5), retained cycles 5-9 (t = 1200-2700 s).
Step 3 (theory only): at the five rod sensors,
    T(x,t) = T_inf + (a0 - T_inf) cosh[(L - x)/l_mean]/cosh(L/l_mean) + B0 |H(x)| cos(w t + phi0 + arg H(x)),
    H(x) = cosh[s(L - x)]/cosh(sL) / (cosh[sL]/cosh[sL]) relative to x = 0, s = q + i q' = 1/l_amp + i/l_phase.
  a0, B0, phi0 from the measured T1 fit (x = 0). l_mean, l_amp, l_phase from the reference pair
  (kappa, nu) of part B (mean of 200-500 s). The finite-tip form is used for every sensor (the part A check
  shows it matters at T6 and is negligible at T1-T3, where it equals the semi-infinite form).
Step 4: the measured temperatures from the same interval overlaid on the theory traces.
Step 5: the coupled TEC + rod numerical model (course simulator, Python port) at 300 s with the measured
  geometry: aluminium, d = 12.7 mm, rod 300 mm, sensors at 16.78 mm + x_i from the TEC end; PI on the
  simulator's rod-base sensor at the TEC end (x = -16.78 mm) with the experimental gains converted to % duty
  (K_p 25 -> 9.80 %/°C, K_i 0.5 -> 0.196 %/(°C s)); T_set = 40 + 16 sin(wt). Simulation and experiment are
  aligned by the phase of the requested setpoint.
"""
import csv
import json
import math
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fit_sinusoids import fit_channel
from coupled_tec_rod_model import simulate

REPO = HERE.parents[1]
RUN = REPO/'data/module_08/angstrom_raw_stage5_production_300_20261130_132906.csv'
T0_S, T1_S = 1200.0, 2700.0               # retained cycles 5-9 (Stage 5)
PERIOD = 300.0
ROD = ['T1_C', 'T2_C', 'T3_C', 'T4_C', 'T5_C']
TAGS = ['T1', 'T2', 'T3', 'T4', 'T6']
COLORS = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
T1_FROM_TEC_MM = 16.78
KAPPA, NU = 6.869e-5, 2.522e-3            # part B reference pair (200-500 s)


def main():
    d = json.loads((REPO/'data/module_08/stage6_spatial_fits_results.json').read_text())
    L, T_INF, X = d['L_m'], d['T_inf_C'], np.array(d['x_m'])
    w = 2*math.pi/PERIOD
    l_mean = math.sqrt(KAPPA/NU)
    s = np.sqrt((NU + 1j*w)/KAPPA)
    l_amp, l_phase = 1/s.real, 1/s.imag

    rows = [r for r in csv.DictReader(open(RUN)) if r['run_state'] == 'RUN']
    t = np.array([float(r['time_ms'])/1000 for r in rows]); t -= t[0]
    m = (t > T0_S) & (t <= T1_S)
    tt = t[m]
    meas = {c: np.array([float(r[c]) for r in rows])[m] for c in ROD + ['TEC_C', 'setpoint_C']}
    fits = {c: fit_channel(tt, meas[c], w) for c in ROD}   # mean, drift, B, phi, sd; T = a + B cos(w t + phi)
    a0, _, B0, phi0, _ = fits['T1_C']

    # Step 3: theory traces.
    H = np.cosh(s*(L - X))/np.cosh(s*L)
    mean_th = T_INF + (a0 - T_INF)*np.cosh((L - X)/l_mean)/math.cosh(L/l_mean)
    theory = {c: mean_th[i] + B0*abs(H[i])*np.cos(w*tt + phi0 + np.angle(H[i])) for i, c in enumerate(ROD)}

    print(f'300 s, retained cycles 5-9 (t = {T0_S:.0f}-{T1_S:.0f} s). Reference lengths: l_mean = {1000*l_mean:.1f} mm, '
          f'l_amp = {1000*l_amp:.1f} mm, l_phase = {1000*l_phase:.1f} mm')
    print('| Sensor | x (mm) | Mean theory / measured (°C) | Amplitude theory / measured (°C) | '
          'Lag behind T1 theory / measured (rad) | Time lag theory / measured (s) | RMS(meas − theory) (°C) |')
    print('|---|---|---|---|---|---|---|')
    for i, c in enumerate(ROD):
        mean_m, _, B_m, phi_m, _ = fits[c]
        lag_th = -np.angle(H[i])
        lag_m = (phi0 - phi_m) % (2*math.pi)
        rms = float(np.sqrt(np.mean((meas[c] - theory[c])**2)))
        print(f'| {TAGS[i]} | {1000*X[i]:.1f} | {mean_th[i]:.2f} / {mean_m:.2f} | {B0*abs(H[i]):.2f} / {B_m:.2f} | '
              f'{lag_th:.3f} / {lag_m:.3f} | {lag_th/w:.0f} / {lag_m/w:.0f} | {rms:.2f} |')

    # Step 5: numerical model at our sensor positions.
    sensor_mm = [0.0] + [T1_FROM_TEC_MM + 1000*x for x in X]      # sim T0 at the TEC end, then our five
    sim = simulate(PERIOD, 40, 16, 25*100/255, 0.5*100/255, 20*PERIOD, sensor_mm=sensor_mm)
    st, ssp = sim['t'], sim['sp']
    last = st > st[-1] - 5*PERIOD
    # Align by the setpoint phase: experimental setpoint = 40 + 16 sin(w t + psi).
    A = np.column_stack([np.ones_like(tt), np.sin(w*tt), np.cos(w*tt)])
    c, *_ = np.linalg.lstsq(A, meas['setpoint_C'], rcond=None)
    psi = math.atan2(c[2], c[1])
    t_sim = (tt + psi/w) % PERIOD + (st[-1] - PERIOD - (st[-1] % PERIOD))   # same setpoint phase, last cycle
    sim_at = {k: np.interp(t_sim, st, sim['T'][k + 1]) for k in range(5)}
    sim_sp = np.interp(t_sim, st, ssp)
    print(f'\nSetpoint alignment check: RMS(sim setpoint − measured setpoint) = '
          f'{np.sqrt(np.mean((sim_sp - meas["setpoint_C"])**2)):.3f} °C')
    print('| Sensor | Mean sim / measured (°C) | Amplitude sim / measured (°C) | Lag behind setpoint sim / measured (rad) |')
    print('|---|---|---|---|')
    phi_sp = math.atan2(-c[1], c[2])     # setpoint as cos(w t + phi_sp)
    for k, cname in enumerate(ROD):
        ms_, _, Bs, phs, _ = fit_channel(tt, sim_at[k], w)
        mm_, _, Bm, phm, _ = fits[cname]
        print(f'| {TAGS[k]} | {ms_:.2f} / {mm_:.2f} | {Bs:.2f} / {Bm:.2f} | {(phi_sp - phs) % (2*math.pi):.3f} / '
              f'{(phi_sp - phm) % (2*math.pi):.3f} |')
    mt, _, Bt, pht, _ = fit_channel(tt, meas['TEC_C'], w)
    print(f'Measured TEC: mean {mt:.2f}, amplitude {Bt:.2f}, lag behind setpoint {(phi_sp - pht) % (2*math.pi):.3f} rad; '
          f'sim PID sensor (TEC end): amplitude {fit_channel(tt, np.interp(t_sim, st, sim["T"][0]), w)[2]:.2f}')

    tm = (tt - tt[0])/60
    fig, axes = plt.subplots(2, 1, figsize=(12, 9), sharex=True)
    for i, c in enumerate(ROD):
        axes[0].plot(tm, theory[c], color=COLORS[i], lw=2, label=f'{TAGS[i]} (x = {1000*X[i]:.0f} mm)')
        axes[1].plot(tm, meas[c], color=COLORS[i], lw=1.2, alpha=.9, label=f'{TAGS[i]} measured')
        axes[1].plot(tm, theory[c], '--', color=COLORS[i], lw=1.6)
    axes[0].axhline(T_INF, color='#888', ls=':', lw=1)
    axes[0].set_title(f'Step 3, theory only: finite insulated-tip mean + finite-tip oscillation, '
                      f'ℓ_mean = {1000*l_mean:.0f} mm, ℓ_amp = {1000*l_amp:.0f} mm, ℓ_phase = {1000*l_phase:.0f} mm; '
                      f'a₀, B₀, φ₀ from measured T1', fontsize=10)
    axes[1].set_title('Step 4: measured (solid) over theory (dashed), same interval, aligned by T1', fontsize=10)
    for ax in axes:
        ax.set_ylabel('temperature (°C)'); ax.grid(alpha=.3); ax.legend(fontsize=8, ncol=5, loc='upper right')
    axes[1].set_xlabel('time within the retained interval (min); 300 s run, t = 1200–2700 s')
    fig.suptitle('Stage 6: temperature histories along the rod at 300 s')
    fig.tight_layout()
    out1 = REPO/'docs/figures/module_08/stage6_temperature_histories_300s.png'
    fig.savefig(out1, dpi=140)

    fig, axes = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
    for ax, k in zip(axes, (0, 2, 4)):
        ax.plot(tm, meas['setpoint_C'], ':', color='#777', lw=1.2, label='requested setpoint')
        ax.plot(tm, meas[ROD[k]], color=COLORS[k], lw=1.6, label=f'{TAGS[k]} measured')
        ax.plot(tm, theory[ROD[k]], '--', color='k', lw=1.4, label='analytical (boundary = measured T1)')
        ax.plot(tm, sim_at[k], '-', color='#e91e63', lw=1.4, alpha=.85, label='numerical TEC + rod model')
        ax.set_ylabel('°C'); ax.grid(alpha=.3); ax.legend(fontsize=8, ncol=4, loc='upper right')
        ax.set_title(f'{TAGS[k]}, {T1_FROM_TEC_MM + 1000*X[k]:.0f} mm from the TEC end', fontsize=10)
    axes[-1].set_xlabel('time within the retained interval (min); aligned by the requested-setpoint phase')
    fig.suptitle('Stage 6 step 5: experiment vs analytical vs numerical model, 300 s (rod base T1 and two downstream sensors)')
    fig.tight_layout()
    out2 = REPO/'docs/figures/module_08/stage6_experiment_theory_simulation_300s.png'
    fig.savefig(out2, dpi=140)
    print(f'Figures: {out1}\n         {out2}')


if __name__ == '__main__':
    main()
