"""Lab-09 Stage 5: production record for the five periods (100, 200, 300, 400, 500 s).

    python code/module8/stage5_production.py

One qualifying record per period (the 100 s and 200 s pilots are reused, as the page allows). The settled
interval is found independently for each period with the S18.9 rule from the experiment plan:
cycle-to-cycle changes in mean, B/B and phase for all six channels, tolerance = max(6 x robust scatter
measured in the S18.9 pilot's second half, 0.10 °C / 5 % / 0.05 rad); settled after 1 pass, then 5 retained
cycles that each pass. 400 s uses operator-chosen cycles 3-7 (see the notes).
Per period: common time fit (mean + drift + fundamental) of every channel over the retained cycles;
amplitude B, phase lag behind the TEC (unwrapped along the rod), white-noise uncertainties, residual sd.
Writes one summary figure (ln B and phase vs x for all periods) and prints the record.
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
import settling as st
from fit_sinusoids import fit_channel

REPO = HERE.parents[1]
DATA = REPO/'data/module_08'
ALL = ['TEC_C', 'T1_C', 'T2_C', 'T3_C', 'T4_C', 'T5_C']
TAG = dict(zip(ALL, ['TEC', 'T1', 'T2', 'T3', 'T4', 'T6']))
X_MM = dict(zip(ALL[1:], [0, 50.30, 100.96, 150.32, 200.95]))
K = 6.0
TOL_SOURCE = 'angstrom_raw_s18_9_pilot_100_20261130_101535.csv'
RECORDS = [  # period, file, source, operator-chosen cycles (1-based) or None
    (100, 'angstrom_raw_s18_9_pilot_100_20261130_101535.csv', 'S18.9 pilot (reused)', None),
    (200, 'angstrom_raw_s18_10_pilot_200_run3_20261130_124304.csv', 'S18.10 pilot (reused)', None),
    (300, 'angstrom_raw_stage5_production_300_20261130_132906.csv', 'Stage 5', None),
    (400, 'angstrom_raw_stage5_production_400_20261130_142849.csv', 'Stage 5', (3, 7)),
    (500, 'angstrom_raw_stage5_production_500_20261130_153414.csv', 'Stage 5', None),
]


def load(name):
    rows = [r for r in csv.DictReader(open(DATA/name)) if r['run_state'] == 'RUN']
    t = np.array([float(r['time_ms'])/1000 for r in rows]); t -= t[0]
    temps = {c: np.array([float(r[c]) for r in rows]) for c in ALL}
    pwm = np.array([int(r['signed_pwm']) for r in rows])
    return float(rows[0]['period_s']), t, temps, pwm


def tolerances():
    period, t, temps, _ = load(TOL_SOURCE)
    cyc = st.cycle_fits(t, temps, 0.0, period, ALL)
    cal = cyc[len(cyc)//2:]
    tol = {}
    for c in ALL:
        a, b = cal[:-1], cal[1:]
        ch = [np.array(v) for v in (
            [y['mean'][c] - x['mean'][c] for x, y in zip(a, b)],
            [(y['B'][c] - x['B'][c])/x['B'][c] for x, y in zip(a, b)],
            [(y['phi'][c] - x['phi'][c] + math.pi) % (2*math.pi) - math.pi for x, y in zip(a, b)])]
        sd = [1.4826*np.median(np.abs(v - np.median(v))) for v in ch]
        tol[c] = (max(st.MEAN_TOL_C, K*sd[0]), max(st.AMP_TOL, K*sd[1]), max(st.PHASE_TOL_RAD, K*sd[2]))
    return tol


def production_fits():
    """Return one dict per period: retained interval and per-channel fit (mean, drift, B, uB, lag, ulag, sd)."""
    tol = tolerances()
    out = []
    for period, name, source, override in RECORDS:
        p, t, temps, pwm = load(name)
        assert p == period, (name, p)
        cyc = st.cycle_fits(t, temps, 0.0, period, ALL)
        _, settled_at, kept = st.settling_status(cyc, ALL, tol, 1)
        every = [st.compare(cyc[i - 1], cyc[i], ALL, tol) for i in range(1, len(cyc))]
        if override:
            kept = list(range(override[0] - 1, override[1]))
        assert len(kept) == 5, (name, kept)
        fails = [i + 1 for i in kept if i >= 1 and not every[i - 1][0]]
        a, b = cyc[kept[0]], cyc[kept[-1]]
        m = (t > a['start']) & (t <= b['end'])
        w = 2*math.pi/period
        n = int(m.sum())
        fits = {c: fit_channel(t[m], temps[c][m], w) for c in ALL}
        res, prev = {}, 0.0
        for c in ALL:
            mean, drift, B, phi, sd = fits[c]
            uB = sd*math.sqrt(2/n)
            lag = math.radians(math.degrees((fits['TEC_C'][3] - phi) % (2*math.pi)))
            while lag < prev - 1e-9:
                lag += 2*math.pi
            prev = lag
            res[c] = dict(mean=mean, drift=drift*60, B=B, uB=uB, lag=lag, ulag=uB/B, sd=sd,
                          ok=B >= 10*uB and math.degrees(uB/B) <= 5)
        out.append(dict(period=period, name=name, source=source, override=override, settled=settled_at,
                        kept=kept, fails=fails, t0=a['start'], t1=b['end'], n=n, res=res,
                        sat=int((np.abs(pwm[m]) >= 255).sum()), t1max=float(temps['T1_C'].max()),
                        tecmax=float(temps['TEC_C'].max()), runmin=t[-1]/60, ncyc=len(cyc)))
    return out


def main():
    out = production_fits()

    print('| Period (s) | Record | Source | Run (min) | Retained cycles | Interval (s) | Fails in interval | PWM sat. | Peak TEC / T1 (°C) |')
    print('|---|---|---|---|---|---|---|---|---|')
    for r in out:
        cyc = f'{r["kept"][0] + 1}–{r["kept"][-1] + 1}' + (' (operator-chosen)' if r['override'] else f' (settled after {r["settled"]})')
        print(f'| {r["period"]} | {r["name"]} | {r["source"]} | {r["runmin"]:.1f} | {cyc} | {r["t0"]:.0f}–{r["t1"]:.0f} | '
              f'{r["fails"] or "none"} | {r["sat"]} | {r["tecmax"]:.1f} / {r["t1max"]:.1f} |')
    print('\n| Period (s) | ' + ' | '.join(f'{TAG[c]} B (°C)' for c in ALL) + ' |')
    print('|---|' + '---|'*len(ALL))
    for r in out:
        print(f'| {r["period"]} | ' + ' | '.join(f'{r["res"][c]["B"]:.3f} ± {r["res"][c]["uB"]:.3f}' for c in ALL) + ' |')
    print('\n| Period (s) | ' + ' | '.join(f'{TAG[c]} lag (rad)' for c in ALL[1:]) + ' |')
    print('|---|' + '---|'*(len(ALL) - 1))
    for r in out:
        print(f'| {r["period"]} | ' + ' | '.join(f'{r["res"][c]["lag"]:.3f} ± {r["res"][c]["ulag"]:.3f}' for c in ALL[1:]) + ' |')
    print('\n| Period (s) | ' + ' | '.join(f'{TAG[c]} mean (°C) / drift (°C/min)' for c in ALL) + ' |')
    print('|---|' + '---|'*len(ALL))
    for r in out:
        print(f'| {r["period"]} | ' + ' | '.join(f'{r["res"][c]["mean"]:.2f} / {r["res"][c]["drift"]:+.3f}' for c in ALL) + ' |')
    print('\nResidual sd (°C): ' + '; '.join(f'{r["period"]} s: ' + ', '.join(f'{TAG[c]} {r["res"][c]["sd"]:.3f}' for c in ALL) for r in out))
    print('Measurable rod sensors: ' + '; '.join(f'{r["period"]} s: ' + ', '.join(TAG[c] for c in ALL[1:] if r['res'][c]['ok']) for r in out))

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5))
    colors = plt.cm.viridis(np.linspace(0, .9, len(out)))
    for r, col in zip(out, colors):
        x = np.array([X_MM[c] for c in ALL[1:]])
        B = np.array([r['res'][c]['B'] for c in ALL[1:]])
        lag = np.array([r['res'][c]['lag'] for c in ALL[1:]])
        label = f'{r["period"]} s' + (' (cycles chosen by hand)' if r['override'] else '')
        a1.errorbar(x, B, yerr=[r['res'][c]['uB'] for c in ALL[1:]], fmt='o-', color=col, capsize=3, label=label)
        a2.errorbar(x, lag, yerr=[r['res'][c]['ulag'] for c in ALL[1:]], fmt='o-', color=col, capsize=3, label=label)
    a1.set_yscale('log'); a1.set_xlabel('x from T1 (mm)'); a1.set_ylabel('amplitude B (°C, log scale)')
    a1.set_title('Amplitude vs position'); a1.grid(alpha=.3, which='both'); a1.legend(fontsize=8)
    a2.set_xlabel('x from T1 (mm)'); a2.set_ylabel('unwrapped phase lag behind TEC (rad)')
    a2.set_title('Phase vs position'); a2.grid(alpha=.3); a2.legend(fontsize=8)
    fig.suptitle('Stage 5 production record: retained 5-cycle fits at 100–500 s (PI 40 ± 16 °C)')
    fig.tight_layout()
    path = REPO/'docs/figures/module_08/stage5_production_summary.png'
    fig.savefig(path, dpi=140)
    print(f'Figure: {path}')


if __name__ == '__main__':
    main()
