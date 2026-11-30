"""Lab-09 "Focused Control Simulation For The S19 Analysis": P only vs PI in the coupled TEC + rod model.

    python code/module8/s19_focused_control_sim.py

Model: coupled_tec_rod_model.py (Python port of the course six-sensor simulator). 100 s period,
T_set = 40 + 16 sin(wt), aluminum rod d = 12.7 mm (simulator step 0.1 mm; measured 12.705), L = 300 mm
(overall rod length). The simulator's PID senses rod-base T0 and outputs % duty, so our experimental
gains (PWM counts) are converted with 1 % duty = 2.55 PWM counts.

Runs (same K_p, only K_i changes, then one targeted adjustment):
  P only        Kp 16 PWM/°C          -> 6.27 %/°C, Ki 0
  PI            Kp 16, Ki 0.5         -> 6.27 %/°C, 0.196 %/(°C s)
  PI, revised   Kp 25, Ki 0.5         -> 9.80 %/°C, 0.196 %/(°C s)   (our selected experimental gains)
Each run is 3000 s (30 cycles). Settled check: per-cycle fits of T0 over the last 4 cycles change by less
than the team tolerances (mean 0.10 °C, amplitude 5 %, phase 0.05 rad). Metrics from a common time fit
(mean + drift + fundamental) over the last 3 complete cycles, for T0 (feedback sensor) and the TEC plate.
"""
import math
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from coupled_tec_rod_model import simulate

REPO = HERE.parents[1]
PERIOD, TA, TB, DURATION, CYCLES = 100.0, 40.0, 16.0, 3000.0, 3
PCT_PER_PWM = 100/255
TOL_MEAN, TOL_RATIO, TOL_LAG = 1.0, (0.90, 1.10), 20.0     # team criteria (S18.7/S18.8)
RUNS = [('P only', 16, 0.0), ('PI', 16, 0.5), ('PI, revised Kp', 25, 0.5)]   # experimental units


def fit(t, y, w):
    A = np.column_stack([np.ones_like(t), t - t.mean(), np.cos(w*t), np.sin(w*t)])
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    return c[0], math.hypot(c[2], c[3]), math.atan2(-c[3], c[2])


def settled(t, y, w):
    """Largest change in per-cycle mean, relative amplitude and phase over the last 4 cycles."""
    n = int(round(t[-1]/PERIOD))
    f = [fit(t[m], y[m], w) for m in ((t > (k - 1)*PERIOD) & (t <= k*PERIOD) for k in range(n - 3, n + 1))]
    dm = max(abs(a[0] - b[0]) for a, b in zip(f, f[1:]))
    db = max(abs(a[1] - b[1])/b[1] for a, b in zip(f, f[1:]))
    dp = max(abs((a[2] - b[2] + math.pi) % (2*math.pi) - math.pi) for a, b in zip(f, f[1:]))
    return dm, db, dp, dm <= 0.10 and db <= 0.05 and dp <= 0.05


def analyse(name, kp_pwm, ki_pwm):
    kp, ki = kp_pwm*PCT_PER_PWM, ki_pwm*PCT_PER_PWM
    o = simulate(PERIOD, TA, TB, kp, ki, DURATION)
    t, sp, t0, tec, duty = o['t'], o['sp'], o['T'][0], o['tec'], o['duty']
    w = 2*math.pi/PERIOD
    m = (t > DURATION - CYCLES*PERIOD) & (t <= DURATION)
    _, _, phi_sp = fit(t[m], sp[m], w)
    res = dict(name=name, kp_pwm=kp_pwm, ki_pwm=ki_pwm, kp=kp, ki=ki, t=t, sp=sp, t0=t0, tec=tec, duty=duty, m=m,
               pos=o['positions_mm'], rod=o['T'])
    for key, y in (('t0', t0), ('tec', tec)):
        mean, amp, phi = fit(t[m], y[m], w)
        res[key + '_fit'] = dict(mean_err=mean - TA, ratio=amp/TB,
                                 lag=(math.degrees(phi_sp - phi) + 180) % 360 - 180,
                                 rms=float(np.sqrt(np.mean((y[m] - sp[m])**2))))
    sat = np.abs(duty) >= 100 - 1e-9
    res['sat_total'], res['sat_settled'] = int(sat.sum()), int((sat & m).sum())
    res['sat_when'] = f'{t[sat][0]:.0f}–{t[sat][-1]:.0f} s' if sat.any() else ''
    res['duty_range'] = (duty[m].min(), duty[m].max())
    res['settle'] = settled(t, t0, w)
    f = res['t0_fit']
    res['meets'] = abs(f['mean_err']) <= TOL_MEAN and TOL_RATIO[0] <= f['ratio'] <= TOL_RATIO[1] and abs(f['lag']) <= TOL_LAG
    return res


def main():
    runs = [analyse(*r) for r in RUNS]
    print('| Run | K_p (%/°C) [PWM/°C] | K_i (%/(°C·s)) [PWM/(°C·s)] | Mean tracking error (°C) | Amplitude ratio '
          '(fitted / requested) | Phase shift (°) | RMS tracking error (°C) | PWM saturation | Settled duty (%) |')
    print('|---|---|---|---|---|---|---|---|---|')
    for r in runs:
        f = r['t0_fit']
        sat = (f'yes: {r["sat_total"]} samples, {r["sat_when"]} (start-up only)' if r['sat_total'] and not r['sat_settled']
               else f'yes: {r["sat_total"]} samples incl. {r["sat_settled"]} settled' if r['sat_total'] else 'no')
        print(f'| {r["name"]} | {r["kp"]:.2f} [{r["kp_pwm"]:g}] | {r["ki"]:.3f} [{r["ki_pwm"]:g}] | '
              f'{round(f["mean_err"], 2) + 0.0:+.2f} | {f["ratio"]:.3f} | {f["lag"]:.1f} | {f["rms"]:.2f} | {sat} | '
              f'{r["duty_range"][0]:.0f} to {r["duty_range"][1]:.0f} |')
    print('\nSettled check on T0, last 4 cycles (max change): mean °C, amplitude fraction, phase rad, passes')
    for r in runs:
        dm, db, dp, ok = r['settle']
        print(f'  {r["name"]}: {dm:.4f}, {db:.4f}, {dp:.4f}, {ok}')
    print('\nTEC plate (not the feedback sensor), same interval: mean error, ratio, lag, RMS')
    for r in runs:
        f = r['tec_fit']
        print(f'  {r["name"]}: {f["mean_err"]:+.2f} °C, {f["ratio"]:.3f}, {f["lag"]:.1f}°, {f["rms"]:.2f} °C')
    print('\nMeets team criteria on T0:', {r['name']: r['meets'] for r in runs})

    fig, axes = plt.subplots(2, len(runs), figsize=(5*len(runs), 6.6), sharey='row', sharex=True,
                             height_ratios=[2.2, 1])
    for col, r in enumerate(runs):
        m = r['m']; f = r['t0_fit']
        ax = axes[0, col]
        ax.plot(r['t'][m], r['sp'][m], '--', color='#7f7f7f', lw=2, label='setpoint')
        ax.plot(r['t'][m], r['t0'][m], color='k', lw=2, label='T0 (rod base, feedback)')
        ax.plot(r['t'][m], r['tec'][m], color='#d62728', lw=1.2, alpha=.7, label='TEC plate')
        ax.set_title(f'{r["name"]}: Kp {r["kp"]:.2f} %/°C, Ki {r["ki"]:.3f} %/(°C·s)\n'
                     f'mean err {round(f["mean_err"], 2) + 0.0:+.2f} °C, ratio {f["ratio"]:.2f}, lag {f["lag"]:.0f}°, '
                     f'RMS {f["rms"]:.1f} °C', fontsize=10)
        ax.grid(alpha=.3)
        axes[1, col].plot(r['t'][m], r['duty'][m], color='#1f77b4', lw=1.4)
        axes[1, col].axhline(0, color='#888', lw=.8)
        axes[1, col].set_xlabel('simulated time (s)'); axes[1, col].grid(alpha=.3)
    axes[0, 0].set_ylabel('°C'); axes[0, 0].legend(fontsize=8, loc='lower left')
    axes[1, 0].set_ylabel('duty (%)')
    fig.suptitle('Focused control simulation (coupled TEC + rod model, PID on T0), 100 s, '
                 'T_set = 40 + 16 sin ωt: last 3 settled cycles', fontsize=12)
    fig.tight_layout()
    out = REPO/'docs/figures/module_08/s19_focused_control_sim.png'
    fig.savefig(out, dpi=140)
    print(f'Figure: {out}')


if __name__ == '__main__':
    main()
