"""Lab-10 Stages 2-3: physical and model checks, and systematic-error estimates.

    python code/module8/lab10_checks.py

Inputs: data/module_08/stage6_spatial_fits_results.json (per-period q, q', a_i, B_i, lags), the final kappa, nu, k, h
(lab10_parameter_table.py) and the raw production files. Prints every number used in the Stage 2 and Stage 3 notes
and writes docs/figures/module_08/lab10_residuals_300s.png (measured - model traces at the five rod sensors).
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
from stage6_spatial_fits import mean_profile, tip_correction, line_fit, X, L, T_INF

REPO = HERE.parents[1]
D = 12.705e-3
RHO, C = 2700.0, 896.0
KAP, UKAP = 6.88e-5, 0.18e-5          # final (lab10_parameter_table.md)
NU, UNU = 2.51e-3, 0.19e-3
K_FINAL, UK = 166.0, 6.0
H_FINAL, UH = 19.3, 1.5
K_ACCEPTED = (150.0, 170.0)           # 6061-T6 literature range used since Module 7 (MatWeb: 167)
SIGMA = 5.670e-8
RUN300 = REPO/'data/module_08/angstrom_raw_stage5_production_300_20261130_132906.csv'
ROD = ['T1_C', 'T2_C', 'T3_C', 'T4_C', 'T5_C']
TAGS = ['T1', 'T2', 'T3', 'T4', 'T6']


def natural_convection_h(dT, d=D, T_inf=T_INF):
    """Churchill-Chu, horizontal cylinder, air at the film temperature."""
    Tf = T_inf + dT/2 + 273.15
    k_air = 0.0241 + 7.6e-5*(Tf - 273.15)          # W/(m K)
    nu_air = 1.32e-5 + 9.0e-8*(Tf - 273.15)        # m^2/s
    alpha = nu_air/0.71
    ra = 9.81*(1/Tf)*dT*d**3/(nu_air*alpha)
    nu_d = (0.60 + 0.387*ra**(1/6)/(1 + (0.559/0.71)**(9/16))**(8/27))**2
    return nu_d*k_air/d, ra


def finite_tip_fit(B, lag, q0, qp0):
    """Fit z_i = Z0 cosh(s(L - x_i))/cosh(sL), s = q + i q', to all five sensors (grid search, Z0 by LS)."""
    z = B*np.exp(-1j*lag)
    best = None
    for q in np.linspace(0.8*q0, 1.2*q0, 161):
        for qp in np.linspace(0.8*qp0, 1.2*qp0, 161):
            s = q + 1j*qp
            f = np.cosh(s*(L - X))/np.cosh(s*L)
            z0 = (f.conj() @ z)/(f.conj() @ f)
            r = np.abs(z - z0*f)/B                     # relative misfit (log-like weighting)
            e = r @ r
            if best is None or e < best[0]:
                best = (e, q, qp)
    return best[1], best[2]


def kappa_nu(q, qp, period):
    w = 2*math.pi/period
    kap = w/(2*q*qp)
    return kap, kap*(q*q - qp*qp)


def load_run(path):
    rows = [r for r in csv.DictReader(open(path)) if r['run_state'] == 'RUN']
    t = np.array([float(r['time_ms'])/1000 for r in rows]); t -= t[0]
    return t, {c: np.array([float(r[c]) for r in rows]) for c in ROD + ['TEC_C']}


def window_fit(t, temps, period, t0, t1):
    m = (t > t0) & (t <= t1)
    w = 2*math.pi/period
    fits = {c: fit_channel(t[m], temps[c][m], w) for c in ROD}
    B = np.array([fits[c][2] for c in ROD])
    lag = np.unwrap(np.array([(fits['T1_C'][3] - fits[c][3]) for c in ROD]))
    return B, lag, fits, m


def main():
    d = json.loads((REPO/'data/module_08/stage6_spatial_fits_results.json').read_text())
    P = {p['period']: p for p in d['periods']}

    print('=== Stage 2 ===')
    lo, hi = K_ACCEPTED
    print(f'(1) k = {K_FINAL:.0f} ± {UK:.0f} W/(m K) vs accepted 6061-T6 {lo:.0f}-{hi:.0f} (MatWeb 167): '
          f'{"inside" if lo <= K_FINAL <= hi else "outside"}; (k - 167)/u = {(K_FINAL - 167)/UK:+.1f}')
    print('    per period k: see lab10_s1_parameter_table.md (100 s: 179 ± 5, 3σ above 167)')

    mean_excess = np.mean([np.mean(np.array(p['a']) - T_INF) for p in d['periods']])
    print(f'(2) mean rod excess over the five sensors ≈ {mean_excess:.1f} K')
    for dT in (6.5, mean_excess, 14.0):
        hc, ra = natural_convection_h(dT)
        print(f'    natural convection (Churchill-Chu, horizontal, ΔT = {dT:.1f} K): Ra = {ra:.0f}, h_c = {hc:.1f} W/(m² K)')
    Tm = T_INF + mean_excess + 273.15
    for eps in (0.05, 0.1, 0.8):
        print(f'    radiation h_r = 4εσT³ with ε = {eps}: {4*eps*SIGMA*Tm**3:.2f} W/(m² K)')
    hc_mid = natural_convection_h(mean_excess)[0]
    print(f'    expected total (bare Al, ε ≈ 0.05-0.1): {hc_mid + 4*0.05*SIGMA*Tm**3:.1f}-{hc_mid + 4*0.1*SIGMA*Tm**3:.1f}; '
          f'oxidised/painted (ε ≈ 0.8): {hc_mid + 4*0.8*SIGMA*Tm**3:.1f}')
    print(f'    measured h = {H_FINAL} ± {UH}; ratio to bare-Al expectation ≈ {H_FINAL/(hc_mid + 4*0.07*SIGMA*Tm**3):.1f}')

    m_per = ((NU/KAP)**0.5, 0.5*(NU/KAP)**0.5*math.hypot(UNU/NU, UKAP/KAP))
    m_mean = [p['m'] for p in d['periods']]; um_mean = [p['um'] for p in d['periods']]
    w = 1/np.array(um_mean)**2
    mm = float((w*np.array(m_mean)).sum()/w.sum()); umm = max(1/math.sqrt(w.sum()), float(np.std(m_mean, ddof=1)))
    print(f'(3) periodic: m² = ν/κ = {NU/KAP:.1f} ± {2*m_per[0]*m_per[1]:.1f} m⁻² (m = {m_per[0]:.2f} ± {m_per[1]:.2f} m⁻¹)')
    print(f'    stationary, Module 8 mean profiles: m = {mm:.2f} ± {umm:.2f} m⁻¹ → m² = {mm**2:.1f} ± {2*mm*umm:.1f} m⁻²')
    print(f'    stationary, Module 7 full-length fit: m = 4.4 ± 1.2 m⁻¹ → m² = {4.4**2:.1f} ± {2*4.4*1.2:.1f} m⁻²')
    print(f'    periodic / Module 8 stationary m² ratio = {(NU/KAP)/mm**2:.2f}; difference = '
          f'{(NU/KAP - mm**2)/math.hypot(2*m_per[0]*m_per[1], 2*mm*umm):.1f} σ')
    h_stat = KAP*mm**2*RHO*C*D/4
    print(f'    h implied by the stationary m: κ m² ρ c d/4 = {h_stat:.1f} W/(m² K)')

    print('(7) final parameters:')
    for label, m in (('periodic m = √(ν/κ)', m_per[0]), ('stationary m (mean profiles)', mm)):
        th_f = np.cosh(m*(L - X))/np.cosh(m*L); th_i = np.exp(-m*X)
        eps_t = np.abs(th_f - th_i)/th_f
        print(f'    {label}: m = {m:.2f} m⁻¹, mL = {m*L:.2f}, 1/m = {1000/m:.0f} mm; mean-profile finite-length error ε_T at '
              + ', '.join(f'{t} {100*e:.0f} %' for t, e in zip(TAGS, eps_t)) + f'; tip {100*(1/math.cosh(m*L) - math.exp(-m*L))*math.cosh(m*L):.0f} %')
    print('    oscillation finite-tip correction with the final (κ, ν) (amplitude % / phase rad):')
    for tau in (100, 200, 300, 400, 500):
        s = np.sqrt((NU + 1j*2*math.pi/tau)/KAP)
        da, dp = tip_correction(s.real, s.imag, X)
        print(f'      {tau} s: qL = {s.real*L:.2f}; ' + ', '.join(f'{t} {100*a:+.1f}/{p:+.3f}' for t, a, p in zip(TAGS, da, dp)))
    bi = H_FINAL*D/(4*K_FINAL)
    print(f'    transverse Biot hd/(4k) = {bi:.2e} (with h = {H_FINAL}, k = {K_FINAL}); with stationary h {h_stat:.1f}: {h_stat*D/(4*K_FINAL):.2e}')

    print('\n=== Stage 3 ===')
    # 1. Sensor positions: a common scale error s multiplies all x by (1 + s).
    s = 0.5/200.95
    print(f'(1) positions: random ±0.5 mm already in u(q), u(q′). A scale error of 0.5 mm over 201 mm (s = {100*s:.2f} %) '
          f'gives κ × {(1 + s)**2:.4f} and leaves ν unchanged (q² − q′² ∝ (1 + s)⁻², κ ∝ (1 + s)²).')
    # 2. Thermistor offsets: refit the 300 s mean profile with T3 corrected by +0.15 °C.
    p3 = P[300]
    a = np.array(p3['a'])
    mu0, _, r0 = mean_profile(X, a, T_INF, L)
    a_c = a.copy(); a_c[2] += 0.15
    mu1, _, r1 = mean_profile(X, a_c, T_INF, L)
    print(f'(2) T3 offset: mean residual at T3 = {r0[2]:+.3f} °C at 300 s. Correcting T3 by +0.15 °C: m {mu0/L:.2f} → {mu1/L:.2f} m⁻¹ '
          f'(RMS residual {np.sqrt(np.mean(r0**2)):.3f} → {np.sqrt(np.mean(r1**2)):.3f} °C). Constant offsets do not change B or φ.')
    # 3. Room temperature.
    for dT in (-0.5, 0.5):
        mu_t, _, _ = mean_profile(X, a, T_INF + dT, L)
        print(f'(3) T∞ {T_INF + dT:.2f} °C: m = {mu_t/L:.2f} m⁻¹ (vs {mu0/L:.2f} at {T_INF})')
    t, temps = load_run(RUN300)
    drift = np.polyfit(t[(t > 1200) & (t <= 2700)], temps['T5_C'][(t > 1200) & (t <= 2700)], 1)[0]*60
    print(f'    300 s far-end (T6) drift over the retained cycles: {drift:+.3f} °C/min')
    # 4. Finite length: finite-tip fit with all five sensors vs semi-infinite on the supported ones.
    print('(4) finite length: κ, ν from semi-infinite (supported sensors) vs finite-tip fit (all five sensors):')
    for tau in (100, 200, 300, 400, 500):
        p = P[tau]
        q_f, qp_f = finite_tip_fit(np.array(p['B']), np.array(p['lag']) - p['lag'][0], p['q'], p['qp'])
        k1, n1 = kappa_nu(p['q'], p['qp'], tau); k2, n2 = kappa_nu(q_f, qp_f, tau)
        print(f'    {tau} s: semi κ {k1*1e5:.2f}, ν {n1*1e3:.2f} | finite κ {k2*1e5:.2f}, ν {n2*1e3:.2f} (×1e-5 m²/s, ×1e-3 s⁻¹)')
    # 6. Base waveform: harmonics of T1 in the 300 s retained window.
    m = (t > 1200) & (t <= 2700)
    w = 2*math.pi/300
    A = np.column_stack([np.ones(m.sum()), t[m] - t[m].mean()] + [f(n*w*t[m]) for n in (1, 2, 3) for f in (np.cos, np.sin)])
    c, *_ = np.linalg.lstsq(A, temps['T1_C'][m], rcond=None)
    amps = [math.hypot(c[2 + 2*i], c[3 + 2*i]) for i in range(3)]
    print(f'(6) T1 at 300 s: fundamental {amps[0]:.2f} °C, 2nd harmonic {amps[1]:.3f} ({100*amps[1]/amps[0]:.1f} %), '
          f'3rd {amps[2]:.3f} ({100*amps[2]/amps[0]:.1f} %)')
    # 7. Too few settled periods: 300 s with a later 5-cycle window.
    for t0, t1 in ((1200, 2700), (1800, 3300)):
        B, lag, _, _ = window_fit(t, temps, 300, t0, t1)
        use = slice(0, 4)
        _, sb, _, _ = line_fit(X[use], np.log(B[use])); _, sp, _, _ = line_fit(X[use], lag[use])
        k_, n_ = kappa_nu(-sb, sp, 300)
        print(f'(7) 300 s cycles {t0//300 + 1}–{t1//300}: q {-sb:.2f}, q′ {sp:.2f}, κ {k_*1e5:.2f}, ν {n_*1e3:.2f}')
    # 8. Phase unwrapping: largest step between neighbouring sensors.
    for tau in (100, 300, 500):
        steps = np.diff(P[tau]['lag'])
        print(f'(8) {tau} s: neighbouring-sensor phase steps {np.round(steps, 2)} rad (max {steps.max():.2f} < π)')
    print('(9) properties: u(ρc)/ρc = 2.2 % (assumed 1 % ρ, 2 % c) → k ± 2.2 %; c of Al rises ≈ 0.05 %/K, '
          'so 24–56 °C changes ρc by ≈ 1.5 %; k of 6061 changes by a few % over the same range.')

    # Residual figure for Stage 2 item 6 (300 s, analytical model with measured T1 boundary).
    s = np.sqrt((NU + 1j*w)/KAP)
    B, lag, fits, mm_ = window_fit(t, temps, 300, 1200, 2700)
    a0, _, B0, phi0, _ = fits['T1_C']
    H = np.cosh(s*(L - X))/np.cosh(s*L)
    lm = math.sqrt(KAP/NU)
    mean_th = T_INF + (a0 - T_INF)*np.cosh((L - X)/lm)/math.cosh(L/lm)
    tt = t[mm_]
    fig, axes = plt.subplots(2, 1, figsize=(12, 7.5), sharex=True)
    cols = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    for i, cname in enumerate(ROD):
        model = mean_th[i] + B0*abs(H[i])*np.cos(w*tt + phi0 + np.angle(H[i]))
        res = temps[cname][mm_] - model
        res_osc = res - res.mean()
        axes[0].plot((tt - tt[0])/60, res, color=cols[i], lw=1.1, label=f'{TAGS[i]} (mean {res.mean():+.2f} °C)')
        axes[1].plot((tt - tt[0])/60, res_osc, color=cols[i], lw=1.1, label=f'{TAGS[i]} (RMS {np.sqrt(np.mean(res_osc**2)):.2f} °C)')
    axes[0].set_title('measured − model (final κ, ν; boundary = measured T1): offset = mean-profile mismatch', fontsize=10)
    axes[1].set_title('same residuals with each sensor\'s mean removed: oscillation misfit', fontsize=10)
    for ax in axes:
        ax.axhline(0, color='#888', lw=.8); ax.grid(alpha=.3); ax.set_ylabel('residual (°C)'); ax.legend(fontsize=8, ncol=5)
    axes[1].set_xlabel('time within the retained interval (min); 300 s run, t = 1200–2700 s')
    fig.suptitle('Lab-10 Stage 2: residuals of measured vs modelled traces at the five rod sensors (300 s)')
    fig.tight_layout()
    out = REPO/'docs/figures/module_08/lab10_residuals_300s.png'
    fig.savefig(out, dpi=140)
    print(f'Figure: {out}')


if __name__ == '__main__':
    main()
