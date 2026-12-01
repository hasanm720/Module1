"""Lab-09 Stage 6, part B: characteristic-length plot (1/m, 1/q, 1/q' vs forcing period).

    python code/module8/stage6_characteristic_lengths.py

Input: data/module_08/stage6_spatial_fits_results.json (part A).
Step 1 points: 1/m from the finite insulated-tip MEAN profile fit (independent of the oscillation),
1/q and 1/q' from the semi-infinite amplitude and phase fits on the sensors the finite-tip check supports.
Step 2: compare kappa and nu across the five periods (weighted mean, chi^2, the period that departs most),
choose one reference pair, and evaluate on a fine grid of periods 100-500 s:
    m = sqrt(nu/kappa),  q + i q' = sqrt((nu + i w)/kappa)  (root with positive real part).
The band shows the reference pair's uncertainty (Monte Carlo), using the larger of the weighted-mean
uncertainty and the period-to-period scatter.
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[2]
RES = REPO/'data/module_08/stage6_spatial_fits_results.json'
RNG = np.random.default_rng(39)


def wmean(v, u):
    w = 1/np.asarray(u)**2
    m = float((w*v).sum()/w.sum())
    chi2 = float((w*(np.asarray(v) - m)**2).sum())
    return m, float(1/math.sqrt(w.sum())), chi2


def lengths(kappa, nu, w):
    s = np.sqrt((nu + 1j*w)/kappa)
    s = np.where(s.real < 0, -s, s)
    return np.full_like(s.real, 1/math.sqrt(nu/kappa)), 1/s.real, 1/s.imag


def main():
    d = json.loads(RES.read_text())
    P = d['periods']
    L = d['L_m']
    per = np.array([p['period'] for p in P])
    kap, ukap = np.array([p['kappa'] for p in P]), np.array([p['ukappa'] for p in P])
    nu, unu = np.array([p['nu'] for p in P]), np.array([p['unu'] for p in P])

    print('Step 2: kappa and nu across periods')
    for label, v, u in (('kappa (1e-5 m²/s)', kap*1e5, ukap*1e5), ('nu (1e-3 1/s)', nu*1e3, unu*1e3)):
        m, um, chi2 = wmean(v, u)
        pulls = (v - m)/u
        worst = int(np.argmax(np.abs(pulls)))
        print(f'  {label}: values {np.round(v, 3)}; weighted mean {m:.3f} ± {um:.3f}; chi² = {chi2:.1f} for 4 dof; '
              f'largest departure {per[worst]} s at {pulls[worst]:+.1f} σ')
    keep = per != 100
    km, ukm, kchi = wmean(kap[keep], ukap[keep])
    nm, unm, nchi = wmean(nu[keep], unu[keep])
    # Reference uncertainty: larger of the weighted-mean error and the scatter of the kept periods.
    uk_ref = max(ukm, float(np.std(kap[keep], ddof=1)))
    un_ref = max(unm, float(np.std(nu[keep], ddof=1)))
    print(f'  Without 100 s: kappa {km*1e5:.3f} ± {ukm*1e5:.3f} (chi² {kchi:.1f}, 3 dof), '
          f'nu {nm*1e3:.3f} ± {unm*1e3:.3f} (chi² {nchi:.1f}, 3 dof)')
    print(f'  Reference pair: kappa = ({km*1e5:.2f} ± {uk_ref*1e5:.2f})e-5 m²/s, nu = ({nm*1e3:.2f} ± {un_ref*1e3:.2f})e-3 1/s '
          f'(uncertainty = max(weighted-mean error, period scatter))')
    print(f'  => 1/m = {1000/math.sqrt(nm/km):.1f} mm from the reference pair')

    tau = np.linspace(100, 500, 401)
    w = 2*math.pi/tau
    lm, lq, lqp = lengths(km, nm, w)
    samples = [lengths(km + RNG.normal(0, uk_ref), max(nm + RNG.normal(0, un_ref), 1e-6), w) for _ in range(2000)]
    band = [np.percentile([s[i] for s in samples], [16, 84], axis=0) for i in range(3)]

    fig, ax = plt.subplots(figsize=(10, 6))
    cols = ('#7b1fa2', '#1565c0', '#2e7d32')
    names = ('1/m (mean decay length)', '1/q (amplitude decay length)', "1/q′ (phase length)")
    for curve, b, col, name in zip((lm, lq, lqp), band, cols, names):
        ax.plot(tau, 1000*curve, color=col, lw=2, label=f'theory: {name}')
        ax.fill_between(tau, 1000*b[0], 1000*b[1], color=col, alpha=.18, lw=0)
    pts = (
        ([1/p['m'] for p in P], [p['um']/p['m']**2 for p in P], 's', 'fit: 1/m from finite-tip mean profile'),
        ([1/p['q'] for p in P], [p['uq']/p['q']**2 for p in P], 'o', 'fit: 1/q from ln B vs x'),
        ([1/p['qp'] for p in P], [p['uqp']/p['qp']**2 for p in P], '^', "fit: 1/q′ from phase vs x"),
    )
    for (y, uy, mk, name), col in zip(pts, cols):
        ax.errorbar(per, 1000*np.array(y), yerr=1000*np.array(uy), fmt=mk, color=col, mec='k', ms=8, capsize=4,
                    label=name)
    ax.axhline(1000*L, color='#b00020', ls='--', lw=1.2, label=f'measured analysis length L = {1000*L:.1f} mm')
    ax.set_xticks([100, 200, 300, 400, 500]); ax.set_xlim(90, 510)
    ax.set_xlabel('forcing period τ (s)'); ax.set_ylabel('characteristic length (mm)')
    ax.set_title(f'Characteristic lengths: theory from κ = {km*1e5:.2f}×10⁻⁵ m²/s, ν = {nm*1e3:.2f}×10⁻³ s⁻¹ '
                 f'(mean of 200–500 s); bands = ±1σ of (κ, ν)', fontsize=10)
    ax.grid(alpha=.3); ax.legend(fontsize=8, loc='center right'); ax.set_ylim(0, 300)
    fig.tight_layout()
    out = REPO/'docs/figures/module_08/stage6_characteristic_lengths.png'
    fig.savefig(out, dpi=140)
    print(f'Figure: {out}')
    print('\nPoints (mm): ' + '; '.join(f'{p["period"]} s: 1/m {1000/p["m"]:.0f}, 1/q {1000/p["q"]:.1f}, 1/q′ {1000/p["qp"]:.1f}'
                                     for p in P))
    for t in (100, 300, 500):
        a, b, c = lengths(km, nm, 2*math.pi/t)
        print(f'Theory at {t} s: 1/m {1000*a:.0f} mm, 1/q {1000*b:.1f} mm, 1/q′ {1000*c:.1f} mm')


if __name__ == '__main__':
    main()
