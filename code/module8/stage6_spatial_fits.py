"""Lab-09 Stage 6, part A: spatial fits at each of the five production periods.

    python code/module8/stage6_spatial_fits.py

Input: the Stage 5 production record (stage5_production.production_fits): a_i, B_i, phi_i of every rod
sensor from the common time fit of the 5 retained cycles. x is measured from T1 (x = 0).
Per period:
  1. Finite-tip check (page): H_finite/H_semi = (1 + exp(-2s(L-x))) / (1 + exp(-2sL)), s = q + i q'.
     Its modulus - 1 is the amplitude correction and its argument the phase correction at each sensor.
     A sensor is supported for the semi-infinite fit when both are within 5 % and 0.05 rad (the team's
     settling tolerances); the check is iterated with q, q' refitted on the supported sensors (>= 3).
  2. Semi-infinite fits on the supported sensors: ln B = ln B0 - q x and phi = phi0 - q' x (unwrapped lag
     behind the TEC, so lag = -phi rises with x). Least squares; uncertainty from the residual scatter
     (standard error) combined with +-0.5 mm sensor positions by Monte Carlo.
  3. Angstrom: kappa = w / (2 q q'), nu = kappa (q^2 - q'^2), m_A = sqrt(q^2 - q'^2).
  4. Mean profile: a_i - T_inf = (a0 - T_inf) cosh[mu (1 - xi)] / cosh(mu), xi = x/L, all five sensors.
     mu by 1-D search with (a0 - T_inf) by linear least squares; m = mu / L. Uncertainty by Monte Carlo over
     the fit residual scatter, T_inf (+-0.25 °C), L (+-2 mm) and positions (+-0.5 mm).
Writes docs/figures/module_08/stage6_spatial_fits.png and prints the results.
"""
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
from stage5_production import production_fits, ALL, TAG

REPO = HERE.parents[1]
ROD = ALL[1:]
X = np.array([0, 50.30, 100.96, 150.32, 200.95])/1000   # m, from T1; +-0.5 mm
UX = 0.0005
L, UL = 0.2832, 0.002                                    # m, T1 to tip (Module 7)
T_INF, UT_INF = 23.25, 0.25                              # °C, room (Stage 5)
AMP_TOL, PHASE_TOL = 0.05, 0.05
MODULE7_M = (4.4, 1.2)                                   # m^-1, Module 7 full-length finite fit
N_MC = 4000
RNG = np.random.default_rng(39)


def line_fit(x, y):
    """Least squares y = c0 + c1 x; returns c0, c1, standard error of c1, residuals."""
    A = np.column_stack([np.ones_like(x), x])
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    r = y - A @ c
    dof = len(x) - 2
    s2 = (r @ r)/dof if dof > 0 else 0.0
    cov = s2*np.linalg.inv(A.T @ A)
    return c[0], c[1], math.sqrt(cov[1, 1]), r


def tip_correction(q, qp, x):
    s = q + 1j*qp
    ratio = (1 + np.exp(-2*s*(L - x)))/(1 + np.exp(-2*s*L))
    return np.abs(ratio) - 1, np.angle(ratio)


def mean_profile(x, a, t_inf, length):
    """Best (mu, theta0, residuals) for a - t_inf = theta0 cosh(mu(1 - x/L))/cosh(mu)."""
    xi = x/length
    best = None
    for mu in np.linspace(0.05, 6, 1200):
        f = np.cosh(mu*(1 - xi))/np.cosh(mu)
        th = f @ (a - t_inf)/(f @ f)
        r = a - t_inf - th*f
        sse = r @ r
        if best is None or sse < best[0]:
            best = (sse, mu, th, r)
    lo, hi = best[1] - 0.01, best[1] + 0.01          # refine
    for mu in np.linspace(lo, hi, 401):
        f = np.cosh(mu*(1 - xi))/np.cosh(mu)
        th = f @ (a - t_inf)/(f @ f)
        r = a - t_inf - th*f
        if r @ r < best[0]:
            best = (r @ r, mu, th, r)
    return best[1], best[2], best[3]


def period_fit(rec):
    period = rec['period']
    w = 2*math.pi/period
    B = np.array([rec['res'][c]['B'] for c in ROD])
    lag = np.array([rec['res'][c]['lag'] for c in ROD])     # rad behind TEC, rises with x
    a = np.array([rec['res'][c]['mean'] for c in ROD])
    used = np.ones(5, bool)
    for _ in range(5):                                     # finite-tip check, iterated
        _, slope_b, _, _ = line_fit(X[used], np.log(B[used]))
        _, slope_p, _, _ = line_fit(X[used], lag[used])
        q, qp = -slope_b, slope_p
        damp, dphi = tip_correction(q, qp, X)
        ok = (np.abs(damp) <= AMP_TOL) & (np.abs(dphi) <= PHASE_TOL)
        new = ok.copy()
        k = int(np.argmin(new)) if not new.all() else 5
        new = np.arange(5) < max(k, 3)                     # contiguous from T1, at least 3 sensors
        if (new == used).all():
            break
        used = new
    c0b, sb, seb, rb = line_fit(X[used], np.log(B[used]))
    c0p, sp, sep, rp = line_fit(X[used], lag[used])
    q, qp = -sb, sp
    # Monte Carlo: slope standard errors + position errors.
    qs, qps = [], []
    for _ in range(N_MC):
        xx = X[used] + RNG.normal(0, UX, used.sum())
        _, s1, _, _ = line_fit(xx, np.log(B[used]))
        _, s2, _, _ = line_fit(xx, lag[used])
        qs.append(-s1 + RNG.normal(0, seb)); qps.append(s2 + RNG.normal(0, sep))
    qs, qps = np.array(qs), np.array(qps)
    kap_s = w/(2*qs*qps); nu_s = kap_s*(qs**2 - qps**2)
    mA_s = np.sqrt(np.clip(qs**2 - qps**2, 0, None))
    kap, nu, mA = w/(2*q*qp), w/(2*q*qp)*(q**2 - qp**2), math.sqrt(max(q**2 - qp**2, 0))
    # Mean profile.
    mu, th0, rm = mean_profile(X, a, T_INF, L)
    sd_m = math.sqrt((rm @ rm)/3)
    mus, ms = [], []
    for _ in range(N_MC):
        ll = L + RNG.normal(0, UL)
        mu_k, _, _ = mean_profile(X + RNG.normal(0, UX, 5), a + RNG.normal(0, sd_m, 5),
                                  T_INF + RNG.normal(0, UT_INF), ll)
        mus.append(mu_k); ms.append(mu_k/ll)
    damp, dphi = tip_correction(q, qp, X)
    return dict(period=period, w=w, used=used, q=q, uq=qs.std(), qp=qp, uqp=qps.std(), mA=mA, umA=mA_s.std(),
                kappa=kap, ukappa=kap_s.std(), nu=nu, unu=nu_s.std(), B=B, lag=lag, a=a, c0b=c0b, c0p=c0p,
                rb=rb, rp=rp, mu=mu, umu=float(np.std(mus)), m=mu/L, um=float(np.std(ms)), th0=th0, rm=rm,
                damp=damp, dphi=dphi, uB=np.array([rec['res'][c]['uB'] for c in ROD]),
                ulag=np.array([rec['res'][c]['ulag'] for c in ROD]))


def main():
    recs = production_fits()
    fits = [period_fit(r) for r in recs]

    print('Finite-tip check: amplitude correction |H_fin/H_semi| - 1 (%) / phase correction (rad) per sensor')
    print('| Period (s) | ' + ' | '.join(TAG[c] for c in ROD) + ' | Sensors used |')
    print('|---|' + '---|'*6)
    for f in fits:
        cells = [f'{100*f["damp"][i]:+.1f} / {f["dphi"][i]:+.3f}' for i in range(5)]
        print(f'| {f["period"]} | ' + ' | '.join(cells) + f' | {", ".join(TAG[c] for c, u in zip(ROD, f["used"]) if u)} |')

    print('\n| Period (s) | q (m⁻¹) | q\' (m⁻¹) | m = √(q²−q\'²) (m⁻¹) | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) | μ = mL | m from mean (m⁻¹) |')
    print('|---|---|---|---|---|---|---|---|')
    for f in fits:
        print(f'| {f["period"]} | {f["q"]:.2f} ± {f["uq"]:.2f} | {f["qp"]:.2f} ± {f["uqp"]:.2f} | {f["mA"]:.2f} ± {f["umA"]:.2f} | '
              f'{1e5*f["kappa"]:.3f} ± {1e5*f["ukappa"]:.3f} | {1e3*f["nu"]:.2f} ± {1e3*f["unu"]:.2f} | '
              f'{f["mu"]:.2f} ± {f["umu"]:.2f} | {f["m"]:.2f} ± {f["um"]:.2f} |')
    print(f'Module 7 full-length mean fit: m = {MODULE7_M[0]} ± {MODULE7_M[1]} m⁻¹')
    print('\nResiduals (ln B, rad, °C) per period:')
    for f in fits:
        print(f'  {f["period"]} s: ln B {np.array2string(f["rb"], precision=4)}, phase {np.array2string(f["rp"], precision=4)}, '
              f'mean {np.array2string(f["rm"], precision=3)}')

    # Figure: ln B, phase and mean excess vs x for every period.
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))
    colors = plt.cm.viridis(np.linspace(0, .9, len(fits)))
    xf = np.linspace(0, L, 200)
    for f, col in zip(fits, colors):
        u = f['used']
        lab = f'{f["period"]} s'
        for ax, y, uy, line in ((axes[0], f['B'], f['uB'], np.exp(f['c0b'] - f['q']*xf)),
                                (axes[1], f['lag'], f['ulag'], f['c0p'] + f['qp']*xf)):
            ax.errorbar(1000*X[u], y[u], yerr=uy[u], fmt='o', color=col, capsize=3, label=lab)
            ax.errorbar(1000*X[~u], y[~u], yerr=uy[~u], fmt='o', mfc='white', color=col, capsize=3)
            ax.plot(1000*xf[xf <= X[u][-1] + 1e-9], line[xf <= X[u][-1] + 1e-9], '-', color=col, lw=1.2)
            ax.plot(1000*xf[xf > X[u][-1]], line[xf > X[u][-1]], ':', color=col, lw=1)
        axes[2].plot(1000*X, f['a'] - T_INF, 'o', color=col, label=f'{lab}: mL = {f["mu"]:.2f} ± {f["umu"]:.2f}')
        axes[2].plot(1000*xf, f['th0']*np.cosh(f['mu']*(1 - xf/L))/np.cosh(f['mu']), '-', color=col, lw=1.2)
    axes[0].set_yscale('log'); axes[0].set_ylabel('amplitude B (°C, log scale)')
    axes[0].set_title('B(x) = B₀ e^(−qx)  (open = excluded by finite-tip check)', fontsize=10)
    axes[1].set_ylabel('unwrapped phase lag behind TEC (rad)'); axes[1].set_title("phase lag = −φ(x) = −φ₀ + q′x", fontsize=10)
    axes[2].set_ylabel('mean excess a − T∞ (°C)'); axes[2].set_title('finite insulated-tip mean profile', fontsize=10)
    for ax in axes:
        ax.set_xlabel('x from T1 (mm)'); ax.grid(alpha=.3, which='both'); ax.axvline(1000*L, color='#b00020', ls='--', lw=1)
        ax.legend(fontsize=8)
    axes[2].text(1000*L, axes[2].get_ylim()[1]*0.95, ' tip (L)', color='#b00020', fontsize=8)
    fig.suptitle('Stage 6 spatial fits at the five production periods (T∞ = 23.25 °C, L = 283.2 mm)')
    fig.tight_layout()
    out = REPO/'docs/figures/module_08/stage6_spatial_fits.png'
    fig.savefig(out, dpi=140)
    print(f'Figure: {out}')
    keep = ('period', 'q', 'uq', 'qp', 'uqp', 'mA', 'umA', 'kappa', 'ukappa', 'nu', 'unu', 'mu', 'umu', 'm', 'um', 'th0')
    res = [{**{k: float(f[k]) for k in keep}, 'used': [TAG[c] for c, u in zip(ROD, f['used']) if u],
            'a': f['a'].tolist(), 'B': f['B'].tolist(), 'lag': f['lag'].tolist(), 'c0b': float(f['c0b']),
            'c0p': float(f['c0p'])} for f in fits]
    path = REPO/'data/module_08/stage6_spatial_fits_results.json'
    path.write_text(json.dumps({'L_m': L, 'uL_m': UL, 'T_inf_C': T_INF, 'uT_inf_C': UT_INF, 'x_m': X.tolist(),
                                'periods': res}, indent=1))
    print(f'Results: {path}')
    return fits


if __name__ == '__main__':
    main()
