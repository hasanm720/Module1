"""Lab-09 S18.9: settle, fit and judge the first pilot run (100 s).

    python code/module8/s18_9_pilot_analysis.py RUN.csv

Settling test (team decision Nov 30, after the first pilot): cycle-to-cycle comparison as in settling.py,
but with tolerances taken from the MEASURED cycle-to-cycle scatter, because the white-noise tolerances
(about 0.01 °C) were ~10x tighter than the room-driven wobble of the rod sensors.
  1. Fit every complete 100 s cycle (mean, B, phase) for every channel.
  2. Calibration window = the second half of the run's cycles (well after start-up).
     For each channel, the robust sd (1.4826 x median absolute deviation) of the cycle-to-cycle changes
     in mean, B/B and phase over that window.
  3. Tolerance = 6 x that sd, but never below the original fixed limits (0.10 °C, 5 %, 0.05 rad).
     (Loosened Nov 30 from 3x and 2 passes to shorten runs; see the S18.10 notes.)
  4. Every channel (TEC and all five rod sensors) is tested, each with its own tolerance. Settled after 1
     passing comparison; the next 5 cycles are retained and must each pass.
Then: fit the retained interval (mean, drift, B, phase lag behind the TEC) for every sensor, check the
residuals for drift, and count rod sensors with measurable amplitude and phase.
"""
import argparse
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
import settling as st
from fit_sinusoids import fit_channel

REPO = HERE.parents[1]
ALL = ['TEC_C', 'T1_C', 'T2_C', 'T3_C', 'T4_C', 'T5_C']
TAG = dict(zip(ALL, ['TEC', 'T1', 'T2', 'T3', 'T4', 'T6']))
X_MM = dict(zip(ALL[1:], [0, 50.30, 100.96, 150.32, 200.95]))
COLORS = dict(zip(ALL, ['k', '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']))
K, PASSES = 6.0, 1


def changes(cycles, c):
    a, b = cycles[:-1], cycles[1:]
    dm = np.array([y['mean'][c] - x['mean'][c] for x, y in zip(a, b)])
    db = np.array([(y['B'][c] - x['B'][c])/x['B'][c] for x, y in zip(a, b)])
    dp = np.array([(y['phi'][c] - x['phi'][c] + math.pi) % (2*math.pi) - math.pi for x, y in zip(a, b)])
    return dm, db, dp


def robust_sd(x):
    return 1.4826*np.median(np.abs(x - np.median(x)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--cycles', help='Override the retained cycles, e.g. 3-7 (1-based), when the operator chooses the interval')
    parser.add_argument('--tol-from', type=Path, help='Take the tolerances from this (pilot) run instead, e.g. the S18.9 CSV (production plan)')
    parser.add_argument('--name', default='s18_9_pilot', help='figure name prefix and title, e.g. s18_10_pilot')
    args = parser.parse_args()

    STEP = 'Stage 5 production' if args.name.startswith('stage5') else args.name.split('_pilot')[0].upper().replace('_', '.') + ' pilot'
    rows = [r for r in csv.DictReader(open(args.csv)) if r['run_state'] == 'RUN']
    t_abs = np.array([float(r['time_ms'])/1000 for r in rows])
    t = t_abs - t_abs[0]
    period = float(rows[0]['period_s'])
    temps = {c: np.array([float(r[c]) for r in rows]) for c in ALL}
    pwm = np.array([int(r['signed_pwm']) for r in rows])
    cycles = st.cycle_fits(t, temps, 0.0, period, ALL)
    n = len(cycles)
    print(f'{args.csv.name}: {t[-1]/60:.1f} min of RUN, {n} complete {period:g} s cycles')

    # Tolerances from the measured scatter over the second half of the run (or of the --tol-from run).
    cal_cycles, cal_name = cycles, args.csv.name
    if args.tol_from:
        rr = [r for r in csv.DictReader(open(args.tol_from)) if r['run_state'] == 'RUN']
        tt = np.array([float(r['time_ms'])/1000 for r in rr]); tt -= tt[0]
        cal_cycles = st.cycle_fits(tt, {c: np.array([float(r[c]) for r in rr]) for c in ALL}, 0.0,
                                   float(rr[0]['period_s']), ALL)
        cal_name = args.tol_from.name
    nc = len(cal_cycles)
    cal = cal_cycles[nc//2:]
    tol = {}
    print(f'\nCalibration window: {cal_name}, cycles {nc//2 + 1}–{nc} ({len(cal) - 1} comparisons). '
          f'Tolerance = max({K:g} x robust sd, fixed limit)')
    print('| Channel | median B (°C) | sd Δmean (°C) | sd ΔB/B | sd Δφ (rad) | tol mean (°C) | tol ΔB/B | tol Δφ (rad) |')
    print('|---|---|---|---|---|---|---|---|')
    medB = {c: float(np.median([x['B'][c] for x in cal])) for c in ALL}
    gate = list(ALL)
    for c in ALL:
        dm, db, dp = changes(cal, c)
        s = (robust_sd(dm), robust_sd(db), robust_sd(dp))
        tol[c] = (max(st.MEAN_TOL_C, K*s[0]), max(st.AMP_TOL, K*s[1]), max(st.PHASE_TOL_RAD, K*s[2]))
        print(f'| {TAG[c]} | {medB[c]:.2f} | {s[0]:.3f} | {s[1]:.3f} | {s[2]:.3f} | {tol[c][0]:.2f} | {tol[c][1]:.2f} | '
              f'{tol[c][2]:.2f} |')

    results, settled_at, kept = st.settling_status(cycles, gate, tol, PASSES)
    every = [(i, *st.compare(cycles[i - 1], cycles[i], gate, tol)) for i in range(1, n)]
    print('\nCycle-to-cycle test, every cycle (worst change / tolerance; * = fail):')
    print('  ' + ' '.join(f'{i + 1}:{w["ratio"]:.1f}{"" if p else "*"}' for i, p, w in every))
    # Latest window that would also qualify (2 passes + 5 retained), for the drift comparison.
    later = None
    for j in range(len(every) - 6, -1, -1):
        if all(p for _, p, _ in every[j:j + 6]):
            later = (every[j + 1][0], every[j + 5][0])   # retained cycle indices (0-based)
            break
    if args.cycles:
        a, b = (int(x) for x in args.cycles.split('-'))
        print(f'Settling test result: settled_at {settled_at}, retained {len(kept)}. '
              f'OPERATOR OVERRIDE: fitting cycles {a}–{b}.')
        bad = [i + 1 for i, p, _ in every if a <= i + 1 <= b and not p]
        print(f'  Cycles in the override interval that FAIL the cycle-to-cycle test: {bad or "none"}')
        kept = list(range(a - 1, b)); settled_at = a - 1
    elif settled_at is None or len(kept) < st.RETAIN_CYCLES:
        print(f'NOT SETTLED with 5 retained cycles (settled_at {settled_at}, retained {len(kept)}).')
        return
    first, last = cycles[kept[0]], cycles[kept[-1]]
    print(f'Settled after cycle {settled_at}; retained cycles {kept[0] + 1}–{kept[-1] + 1}: '
          f't = {first["start"]:.0f}–{last["end"]:.0f} s')

    # Fit of the retained interval.
    m = (t > first['start']) & (t <= last['end'])
    w = 2*math.pi/period
    fits = {c: fit_channel(t[m], temps[c][m], w) for c in ALL}   # mean, drift, B, phi, sd
    n_m = int(m.sum())
    print(f'\nRetained-interval fit ({n_m} records, {kept[-1] - kept[0] + 1} cycles):')
    print('| Sensor | x (mm) | Mean (°C) | Drift (°C/min) | Amplitude B (°C) | u(B) (°C) | Lag behind TEC (°) | u(φ) (°) | Residual sd (°C) | Measurable |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    phi_tec = fits['TEC_C'][3]
    measurable = []
    lag_prev = 0.0
    res = {}
    for c in ALL:
        mean, drift, B, phi, sd = fits[c]
        uB = sd*math.sqrt(2/n_m)
        uphi = uB/B
        lag = math.degrees((phi_tec - phi) % (2*math.pi))
        while lag < lag_prev - 1e-9:      # unwrap along the rod
            lag += 360
        lag_prev = lag
        ok = B >= 10*uB and math.degrees(uphi) <= 5
        if c != 'TEC_C' and ok:
            measurable.append(TAG[c])
        res[c] = (mean, drift*60, B, uB, lag, math.degrees(uphi), sd, ok)
        x = '—' if c == 'TEC_C' else f'{X_MM[c]:.1f}'
        print(f'| {TAG[c]} | {x} | {mean:.2f} | {drift*60:+.4f} | {B:.3f} | {uB:.4f} | {lag:.1f} | {math.degrees(uphi):.2f} | '
              f'{sd:.3f} | {"yes" if ok else "no"} |')
    print(f'\nRod sensors with measurable amplitude and phase (B >= 10 u(B), u(φ) <= 5°): {", ".join(measurable)} '
          f'({len(measurable)}; page needs >= 3)')
    print(f'PWM saturation in retained interval: {int((np.abs(pwm[m]) >= 255).sum())} samples')
    phi_tec_l = 0.0
    if later and later[0] != kept[0]:
        ml = (t > cycles[later[0]]['start']) & (t <= cycles[later[1]]['end'])
        print(f'\nLatest qualifying window, cycles {later[0] + 1}–{later[1] + 1} '
              f'(t = {cycles[later[0]]["start"]:.0f}–{cycles[later[1]]["end"]:.0f} s), for comparison:')
        for c in ALL:
            mean, drift, B, phi, sd = fit_channel(t[ml], temps[c][ml], w)
            lag = math.degrees((phi_tec_l - phi) % (2*math.pi)) if c != 'TEC_C' else 0.0
            print(f'  {TAG[c]}: mean {mean:.2f}, drift {drift*60:+.4f} °C/min, B {B:.3f}, residual sd {sd:.3f}')

    # Decision-rule numbers (page: B_far ~ B_1/e, unwrapped phase T1 -> far of 0.5-2 rad).
    rod = ALL[1:]
    b1 = res['T1_C'][2]
    print('\nDecision rules relative to T1:')
    for c in rod[1:]:
        print(f'  T1 -> {TAG[c]}: B/B1 = {res[c][2]/b1:.3f} (ln = {math.log(res[c][2]/b1):+.2f}; target -1), '
              f'phase lag = {math.radians(res[c][4] - res["T1_C"][4]):.2f} rad (target 0.5–2)')

    # Figure 2: data + fitted sinusoid for every sensor, ln B vs x, unwrapped phase vs x.
    fig2 = plt.figure(figsize=(13, 10))
    gs2 = fig2.add_gridspec(4, 3, height_ratios=[1, 1, 1, 1.25])
    for k, c in enumerate(ALL):
        ax = fig2.add_subplot(gs2[k//3, k % 3])
        mean, drift, B, phi, sd = fits[c]
        tc = t[m] - t[m].mean()
        ax.plot(t[m]/60, temps[c][m], '.', color=COLORS[c], ms=1.5, label='data')
        ax.plot(t[m]/60, mean + drift*tc + B*np.cos(w*t[m] + phi), color='#ff9800', lw=1.2, label='fit')
        x = 'TEC' if c == 'TEC_C' else f'{TAG[c]}, x = {X_MM[c]:.1f} mm'
        ax.set_title(f'{x}: B = {B:.3f} ± {res[c][3]:.3f} °C, lag {res[c][4]:.0f}°', fontsize=9)
        ax.grid(alpha=.3); ax.set_ylabel('°C', fontsize=8); ax.tick_params(labelsize=8)
        if k >= 3: ax.set_xlabel('time since start (min)', fontsize=8)
        if k == 0: ax.legend(fontsize=7, markerscale=4)
    xs = np.array([X_MM[c] for c in rod]); Bs = np.array([res[c][2] for c in rod]); uBs = np.array([res[c][3] for c in rod])
    lags = np.radians([res[c][4] for c in rod]); uph = np.radians([res[c][5] for c in rod])
    ax = fig2.add_subplot(gs2[2:, 0:2])
    ax.errorbar(xs, Bs, yerr=uBs, fmt='o', color='k', capsize=3)
    ax.axhline(b1/math.e, color='#b00020', ls='--', lw=1, label='B₁/e (planning target)')
    ax.set_yscale('log'); ax.set_xlabel('x from T1 (mm)'); ax.set_ylabel('amplitude B (°C, log scale)')
    ax.set_title('Amplitude vs position', fontsize=10); ax.grid(alpha=.3, which='both'); ax.legend(fontsize=8)
    for xi, bi, c in zip(xs, Bs, rod): ax.annotate(TAG[c], (xi, bi), textcoords='offset points', xytext=(6, 4), fontsize=8)
    ax = fig2.add_subplot(gs2[2:, 2])
    ax.errorbar(xs, lags, yerr=uph, fmt='o', color='k', capsize=3)
    ax.axhspan(lags[0] + 0.5, lags[0] + 2.0, color='#a5d6a7', alpha=.4, lw=0, label='T1 + 0.5–2 rad (planning target)')
    ax.set_xlabel('x from T1 (mm)'); ax.set_ylabel('unwrapped phase lag behind TEC (rad)')
    ax.set_title('Unwrapped phase vs position', fontsize=10); ax.grid(alpha=.3); ax.legend(fontsize=8)
    for xi, li, c in zip(xs, lags, rod): ax.annotate(TAG[c], (xi, li), textcoords='offset points', xytext=(6, -10), fontsize=8)
    fig2.suptitle(f'{STEP}, {period:g} s: common time fit of retained cycles {kept[0] + 1}–{kept[-1] + 1} '
                  f'(t = {first["start"]:.0f}–{last["end"]:.0f} s)', fontsize=12)
    fig2.tight_layout()
    out2 = REPO/f'docs/figures/module_08/{args.name}_{period:g}s_fits.png'
    fig2.savefig(out2, dpi=130)
    print(f'Figure: {out2}')

    # Figure: full run, per-cycle test, residuals in the retained window.
    fig = plt.figure(figsize=(13, 10))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.3, 1, 1])
    ax = fig.add_subplot(gs[0, :])
    for c in ALL:
        ax.plot(t/60, temps[c], color=COLORS[c], lw=1, label=TAG[c])
    ax.axvspan(first['start']/60, last['end']/60, color='#ffd54f', alpha=.3, lw=0, label='retained 5 cycles')
    ax.set_xlabel('time since start (min)'); ax.set_ylabel('°C'); ax.grid(alpha=.3); ax.legend(ncol=7, fontsize=8)
    ax.set_title(f'{STEP}, {period:g} s, PI Kp 25 Ki 0.5, 40 ± 16 °C: settled after cycle {settled_at}, '
                 f'retained cycles {kept[0] + 1}–{kept[-1] + 1}' + (' (operator-chosen)' if args.cycles else ''))
    ax = fig.add_subplot(gs[1, :])
    ax.plot([i + 1 for i, _, _ in every], [wst['ratio'] for _, _, wst in every], 'o-', color='k', ms=3)
    ax.axhline(1, color='#b00020', ls='--', lw=1, label='tolerance')
    ax.axvspan(kept[0] + 0.5, kept[-1] + 1.5, color='#ffd54f', alpha=.3, lw=0)
    ax.axvspan(n//2 + 0.5, n + 0.5, color='#90caf9', alpha=.15, lw=0, label='calibration window')
    ax.set_yscale('log'); ax.set_xlabel('cycle'); ax.set_ylabel('worst change / tolerance')
    ax.set_title(f'Cycle-to-cycle test on {", ".join(TAG[c] for c in gate)} (pass ≤ 1)'); ax.grid(alpha=.3, which='both')
    ax.legend(fontsize=8)
    for k, chans in enumerate((['TEC_C', 'T1_C', 'T2_C'], ['T3_C', 'T4_C', 'T5_C'])):
        ax = fig.add_subplot(gs[2, k])
        for c in chans:
            mean, drift, B, phi, sd = fits[c]
            tc = t[m] - t[m].mean()
            model = mean + drift*tc + B*np.cos(w*t[m] + phi)
            ax.plot(t[m]/60, temps[c][m] - model, color=COLORS[c], lw=.8, label=f'{TAG[c]} (sd {sd:.3f})')
        ax.axhline(0, color='#888', lw=.8); ax.grid(alpha=.3); ax.legend(fontsize=8)
        ax.set_xlabel('time since start (min)'); ax.set_ylabel('residual (°C)')
        ax.set_title('Residuals of the retained-interval fit (drift check)', fontsize=10)
    fig.tight_layout()
    out = REPO/f'docs/figures/module_08/{args.name}_{period:g}s.png'
    fig.savefig(out, dpi=130)
    print(f'Figure: {out}')


if __name__ == '__main__':
    main()
