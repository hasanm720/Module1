"""Lab-09 S18.8: compare the measured 100 s boundary responses.

    python code/module8/s18_8_comparison.py

Waveform shape (raw PWM): S18.3 zero-centered vs S18.4 positive-only, fundamental and residual amplitude
(residual = TEC minus its fitted mean + fundamental over the settled interval; half its peak-to-peak).
Tracking (T_set = 40 + 16 sin wt): S18.6 feedforward, S18.7 P only, S18.7 selected PI; mean error,
fitted/requested amplitude, phase lag behind the setpoint, RMS of T_TEC - T_set over the same interval.
For the feedforward run (PWM mode, no setpoint logged) T_set is rebuilt from the logged PWM, which shares
its phase. All fits use the last 3 complete cycles, as in S18.4, S18.6 and S18.7.
"""
import csv
import math
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from s18_4_analysis import load, fit_run
from s18_5_6_feedforward import feedforward, T_A, T_B

REPO = HERE.parents[1]
DATA = REPO/'data/module_08'
CYCLES = 3
WAVE = {'Zero-centered PWM (S18.3)': 'angstrom_raw_s18_3_zero_100_20261116_110514.csv',
        'Positive-only PWM (S18.4)': 'angstrom_raw_s18_4_positive_100_20261118_101610.csv'}
TRACK = {'Feedforward (S18.6)': 'angstrom_raw_s18_6_feedforward_100_20261118_110221.csv',
         'P only (S18.7)': 'angstrom_raw_s18_7_100_P_20261123_100206.csv',
         'Selected PI (S18.7)': 'angstrom_raw_s18_7_100_PI2_20261123_103545.csv'}


def link(name):
    return f'[{name}](../../../data/module_08/{name})'


def setpoint(path, pwm):
    """Logged setpoint, or for PWM-mode feedforward runs the setpoint rebuilt from the PWM."""
    rows = [r for r in csv.DictReader(open(path)) if r['run_state'] == 'RUN']
    sp = np.array([float(r['setpoint_C']) for r in rows])
    if np.all(np.isnan(sp)):
        u_a, u_b = feedforward()
        sp = T_A + T_B*(pwm - u_a)/u_b
    return sp


def residual(t, y, m, w):
    A = np.column_stack([np.ones(m.sum()), t[m] - t[m].mean(), np.cos(w*t[m]), np.sin(w*t[m])])
    c, *_ = np.linalg.lstsq(A, y[m], rcond=None)
    return y[m] - A @ c


def tracking(path):
    period, t, tec, pwm = load(path)
    sp = setpoint(path, pwm)
    f = fit_run(t, tec, pwm, period, CYCLES)
    m, w = f['m'], 2*math.pi/period
    phase = []
    for y in (sp, tec):
        A = np.column_stack([np.ones(m.sum()), t[m] - t[m].mean(), np.cos(w*t[m]), np.sin(w*t[m])])
        c, *_ = np.linalg.lstsq(A, y[m], rcond=None)
        phase.append(math.atan2(-c[3], c[2]))
    lag = (math.degrees(phase[0] - phase[1]) + 180) % 360 - 180
    return dict(t=t, tec=tec, sp=sp, m=m, mean_err=f['mean'] - T_A, ratio=f['amp']/T_B, lag=lag,
                rms=float(np.sqrt(np.mean((tec[m] - sp[m])**2))))


def main():
    shape = {}
    for name, file in WAVE.items():
        period, t, tec, pwm = load(DATA/file)
        f = fit_run(t, tec, pwm, period, CYCLES)
        shape[name] = dict(file=file, t=t, tec=tec, pwm=pwm, m=f['m'], amp=f['amp'], res=f['res'],
                           resid=residual(t, tec, f['m'], 2*math.pi/period), ua=f['ua'], ub=f['ub'])
    track = {name: dict(file=file, **tracking(DATA/file)) for name, file in TRACK.items()}

    print('| 100 s waveform-shape trial | Run link | Fundamental amplitude (°C) | Residual amplitude (°C) |')
    print('|---|---|---|---|')
    for name, s in shape.items():
        print(f'| {name} | {link(s["file"])} | {s["amp"]:.2f} | {s["res"]:.2f} |')
    print()
    print('| 100 s tracking trial | Run link | Mean error (°C) | Fitted / requested amplitude | '
          'Phase lag relative to setpoint (°) | RMS tracking error (°C) |')
    print('|---|---|---|---|---|---|')
    for name, s in track.items():
        print(f'| {name} | {link(s["file"])} | {round(s["mean_err"], 2) + 0.0:+.2f} | {s["ratio"]:.3f} | {s["lag"]:.1f} | {s["rms"]:.2f} |')

    # Waveform shape: TEC and PWM on aligned axes, plus the residual over the settled interval.
    fig, axes = plt.subplots(3, 2, figsize=(13, 8.5), sharex='col')
    for col, (name, s) in enumerate(shape.items()):
        axes[0, col].plot(s['t'], s['tec'], color='k', lw=1.6)
        axes[1, col].plot(s['t'], s['pwm'], color='#d62728', lw=1.3); axes[1, col].axhline(0, color='#888', lw=.8)
        axes[2, col].plot(s['t'][s['m']], s['resid'], color='#1f77b4', lw=1.3); axes[2, col].axhline(0, color='#888', lw=.8)
        for ax in axes[:2, col]:
            ax.axvspan(s['t'][s['m']][0], s['t'][s['m']][-1], color='#ffd54f', alpha=.25, lw=0)
        axes[0, col].set_title(f'{name}: u = {abs(round(s["ua"])):.0f} + {s["ub"]:.0f} sin ωt\n'
                               f'fundamental {s["amp"]:.2f} °C, residual {s["res"]:.2f} °C', fontsize=10)
        axes[2, col].set_xlabel('time since start (s)')
        for ax in axes[:, col]:
            ax.grid(alpha=.3)
    axes[0, 0].set_ylabel('TEC (°C)'); axes[1, 0].set_ylabel('PWM'); axes[2, 0].set_ylabel('residual (°C)')
    fig.suptitle('S18.8 waveform shape, 100 s raw PWM (shaded = settled fit interval; bottom = residual there)')
    fig.tight_layout()
    out1 = REPO/'docs/figures/module_08/s18_8_waveform_shape.png'
    fig.savefig(out1, dpi=140)

    # Tracking: TEC vs setpoint over the fitted cycles for feedforward, P and PI.
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True)
    for ax, (name, s) in zip(axes, track.items()):
        m = s['m']
        ax.plot(s['t'][m], s['sp'][m], '--', color='#7f7f7f', lw=2, label='setpoint')
        ax.plot(s['t'][m], s['tec'][m], color='k', lw=2, label='measured TEC')
        ax.set_title(f'{name}\nmean error {round(s["mean_err"], 2) + 0.0:+.2f} °C, ratio {s["ratio"]:.2f}, lag {s["lag"]:.0f}°, '
                     f'RMS {s["rms"]:.1f} °C', fontsize=10)
        ax.set_xlabel('time since start (s)'); ax.grid(alpha=.3)
    axes[0].set_ylabel('°C'); axes[0].legend(fontsize=8)
    fig.suptitle('S18.8 tracking at 100 s, T_set = 40 + 16 sin ωt (last 3 settled cycles)')
    fig.tight_layout()
    out2 = REPO/'docs/figures/module_08/s18_8_tracking.png'
    fig.savefig(out2, dpi=140)
    print(f'Figures: {out1}\n         {out2}')


if __name__ == '__main__':
    main()
