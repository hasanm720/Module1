"""Lab-10 Stage 1: parameter table with uncertainty (inputs, fitted, derived: k and h).

    python code/module8/lab10_parameter_table.py

Inputs: data/module_08/stage6_spatial_fits_results.json (q, q' and their uncertainties, which already include the
+-0.5 mm sensor positions through Monte Carlo) and the rod geometry. Derived, by Monte Carlo (N = 200000):
    kappa = w/(2 q q'),  nu = kappa (q^2 - q'^2),  k = kappa rho c,  h = nu rho c A/P = nu rho c d/4.
Dimensions: [kappa] = s^-1 / m^-2 = m^2/s; [nu] = m^2/s * m^-2 = s^-1;
[k] = m^2/s * kg/m^3 * J/(kg K) = W/(m K); [h] = s^-1 * kg/m^3 * J/(kg K) * m = W/(m^2 K).
Per period, and for the final values from the reference pair (weighted mean of 200-500 s; 100 s departs by 3.5
sigma in kappa, Stage 6 part B), whose uncertainty is the larger of the weighted-mean error and the period scatter.
Writes docs/tables/module_08/lab10_s1_parameter_table.md.
"""
import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
RNG = np.random.default_rng(10)
N = 200_000
D, UD = 12.705e-3, 0.025e-3                 # m, calipers (Module 7)
RHO, URHO = 2700.0, 27.0                    # kg/m^3, MatWeb 6061-T6 (2.70 g/cc); +-1 % assumed
C, UC = 896.0, 18.0                         # J/(kg K), MatWeb 6061-T6 (0.896 J/(g K)); +-2 % assumed (alloy, 25-55 °C)
X_MM = [0, 50.30, 100.96, 150.32, 200.95]
KEEP = (200, 300, 400, 500)                 # periods combined for the final values


def stats(v):
    return float(np.mean(v)), float(np.std(v))


def wmean(v, u):
    w = 1/np.asarray(u)**2
    m = float((w*np.asarray(v)).sum()/w.sum())
    return m, max(float(1/math.sqrt(w.sum())), float(np.std(v, ddof=1)))


def main():
    d = json.loads((REPO/'data/module_08/stage6_spatial_fits_results.json').read_text())
    P = d['periods']
    rho = RNG.normal(RHO, URHO, N); c = RNG.normal(C, UC, N); dia = RNG.normal(D, UD, N)
    rows = []

    def row(item, kind, value, unit, unc, source):
        rows.append(f'| {item} | {kind} | {value} | {unit} | {unc} | {source} |')

    row('Rod diameter d', 'input', f'{D*1e3:.3f}', 'mm', f'± {UD*1e3:.3f}', 'calipers, Module 7 (module_07_rod_instrument.md)')
    A, P_ = math.pi*D**2/4, math.pi*D
    row('Cross-section A = πd²/4', 'derived', f'{A:.4e}', 'm²', f'± {2*UD/D*A:.1e}', 'from d')
    row('Perimeter P = πd', 'derived', f'{P_:.5f}', 'm', f'± {UD/D*P_:.1e}', 'from d')
    row('A/P = d/4', 'derived', f'{D/4*1e3:.4f}', 'mm', f'± {UD/4*1e3:.4f}', 'from d')
    row('Analysis length L (T1 hole → tip)', 'input', '283.2', 'mm', '± 2', 'Module 7')
    row('Sensor positions x (T1, T2, T3, T4, T6)', 'input', ', '.join(f'{x:g}' for x in X_MM), 'mm', '± 0.5 each',
        'calipers, Module 7; included in q, q′ by Monte Carlo')
    row('Room temperature T∞', 'input', '23.25', '°C', '± 0.25', 'six idle sensors, Nov 30 (run_description.md)')
    row('Density ρ', 'input', f'{RHO:.0f}', 'kg/m³', f'± {URHO:.0f} (1 %, assumed)', 'MatWeb, Aluminum 6061-T6: 2.70 g/cm³')
    row('Specific heat c', 'input', f'{C:.0f}', 'J/(kg·K)', f'± {UC:.0f} (2 %, assumed)', 'MatWeb, Aluminum 6061-T6: 0.896 J/(g·°C)')

    per = []
    for p in P:
        tau = p['period']; w = 2*math.pi/tau
        q = RNG.normal(p['q'], p['uq'], N); qp = RNG.normal(p['qp'], p['uqp'], N)
        kap = w/(2*q*qp); nu = kap*(q**2 - qp**2)
        k = kap*rho*c; h = nu*rho*c*dia/4
        per.append(dict(tau=tau, w=w, q=(p['q'], p['uq']), qp=(p['qp'], p['uqp']), kap=stats(kap), nu=stats(nu),
                        k=stats(k), h=stats(h), used=p['used']))
        tag = f'{tau:.0f} s'
        row(f'Period τ, angular frequency ω ({tag})', 'input', f'{tau:.0f} s; ω = {w:.5f}', 'rad/s', 'exact (firmware clock)',
            'Stage 5 production run (run_description.md)')
        row(f'q ({tag}; sensors {", ".join(p["used"])})', 'fitted', f'{p["q"]:.2f}', 'm⁻¹', f'± {p["uq"]:.2f}',
            'slope of ln B vs x, stage6_spatial_fits.py')
        row(f'q′ ({tag})', 'fitted', f'{p["qp"]:.2f}', 'm⁻¹', f'± {p["uqp"]:.2f}', 'slope of phase lag vs x, stage6_spatial_fits.py')
        row(f'κ = ω/(2qq′) ({tag})', 'derived', f'{per[-1]["kap"][0]*1e5:.2f} × 10⁻⁵', 'm²/s', f'± {per[-1]["kap"][1]*1e5:.2f} × 10⁻⁵', 'Monte Carlo')
        row(f'ν = κ(q² − q′²) ({tag})', 'derived', f'{per[-1]["nu"][0]*1e3:.2f} × 10⁻³', 's⁻¹', f'± {per[-1]["nu"][1]*1e3:.2f} × 10⁻³', 'Monte Carlo')
        row(f'k = κρc ({tag})', 'derived', f'{per[-1]["k"][0]:.0f}', 'W/(m·K)', f'± {per[-1]["k"][1]:.0f}', 'Monte Carlo')
        row(f'h = νρc·A/P ({tag})', 'derived', f'{per[-1]["h"][0]:.1f}', 'W/(m²·K)', f'± {per[-1]["h"][1]:.1f}', 'Monte Carlo')

    keep = [x for x in per if x['tau'] in KEEP]
    km, ukm = wmean([x['kap'][0] for x in keep], [x['kap'][1] for x in keep])
    nm, unm = wmean([x['nu'][0] for x in keep], [x['nu'][1] for x in keep])
    kap = RNG.normal(km, ukm, N); nu = RNG.normal(nm, unm, N)
    k, h = stats(kap*rho*c), stats(nu*rho*c*dia/4)
    row('**Final κ** (200–500 s)', 'derived', f'**{km*1e5:.2f} × 10⁻⁵**', 'm²/s', f'± {ukm*1e5:.2f} × 10⁻⁵',
        'weighted mean; uncertainty = max(weighted-mean error, period scatter)')
    row('**Final ν** (200–500 s)', 'derived', f'**{nm*1e3:.2f} × 10⁻³**', 's⁻¹', f'± {unm*1e3:.2f} × 10⁻³', 'same')
    row('**Final k = κρc**', 'derived', f'**{k[0]:.0f}**', 'W/(m·K)', f'± {k[1]:.0f}', 'Monte Carlo (κ, ρ, c)')
    row('**Final h = νρc·d/4**', 'derived', f'**{h[0]:.1f}**', 'W/(m²·K)', f'± {h[1]:.1f}', 'Monte Carlo (ν, ρ, c, d)')

    out = REPO/'docs/tables/module_08/lab10_s1_parameter_table.md'
    out.write_text('\n'.join([
        '# Lab-10 Stage 1 — parameter table',
        '',
        '**Lab step:** [lab-10, Stage 1 "Parameter Table And Uncertainty"](https://sethfraden.github.io/Phys39F26-course/labs/lab-10/): '
        '"Create one table containing every input, fitted quantity, derived result, unit, uncertainty, and source."',
        '',
        '**Formulas and dimensions:** κ = ω/(2qq′) [s⁻¹/m⁻² = m²/s]; ν = κ(q² − q′²) [s⁻¹]; k = κρc [m²/s · kg/m³ · J/(kg·K) = W/(m·K)]; '
        'h = νρc·A/P with A/P = d/4 [s⁻¹ · kg/m³ · J/(kg·K) · m = W/(m²·K)].',
        '',
        '**Uncertainty method:** Monte Carlo propagation (200 000 draws) of q, q′, ρ, c and d. The q and q′ uncertainties already include '
        'the ±0.5 mm sensor positions (Monte Carlo in stage6_spatial_fits.py) and the slope standard error. ρ and c uncertainties are assumed '
        '(1 % and 2 %, covering alloy and 25–55 °C variation). Final values combine 200–500 s; 100 s is listed but left out of the final '
        'values because its κ departs by 3.5σ (Stage 6 part B).',
        '',
        '| Item | Kind | Value | Unit | Uncertainty | Source |',
        '|---|---|---|---|---|---|',
        *rows,
        '',
        '**Code:** [lab10_parameter_table.py](../../../code/module8/lab10_parameter_table.py); inputs '
        '[stage6_spatial_fits_results.json](../../../data/module_08/stage6_spatial_fits_results.json), '
        '[run_description.md](../../../data/module_08/run_description.md).',
        '']))
    print('\n'.join(rows[-4:]))
    for x in per:
        print(f'{x["tau"]:.0f} s: k {x["k"][0]:.0f} ± {x["k"][1]:.0f}, h {x["h"][0]:.1f} ± {x["h"][1]:.1f}')
    print(f'Table: {out}')


if __name__ == '__main__':
    main()
