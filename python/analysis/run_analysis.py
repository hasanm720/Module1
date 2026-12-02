"""Reproduce the Module 8 Angstrom analysis from the raw data, in order.

    /opt/anaconda3/envs/phys39a/bin/python python/analysis/run_analysis.py [--from STEP]

Steps (each one is an existing script in code/module8/, run unchanged):
  1. production   stage5_production.py            retained 5-cycle interval and per-sensor fit at 100-500 s
  2. spatial      stage6_spatial_fits.py          q, q', kappa, nu, mean-profile mL; finite-tip check (Monte Carlo, ~5 min)
  3. lengths      stage6_characteristic_lengths.py  kappa/nu across periods, reference pair, 1/m 1/q 1/q' plot
  4. histories    stage6_temperature_histories.py  300 s theory traces, measured overlay, numerical TEC-rod model
Inputs: the raw CSVs listed in data/module_08/run_description.md (checksums there).
Outputs: data/module_08/stage6_spatial_fits_results.json and the stage5_/stage6_ figures in docs/figures/module_08/.
Use --from to restart at a later step (e.g. --from lengths reuses the saved step-2 results).
"""
import argparse
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT/'code/module8'
STEPS = [
    ('production', 'stage5_production.py'),
    ('spatial', 'stage6_spatial_fits.py'),
    ('lengths', 'stage6_characteristic_lengths.py'),
    ('histories', 'stage6_temperature_histories.py'),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--from', dest='start', choices=[s for s, _ in STEPS], default='production')
    args = parser.parse_args()
    names = [s for s, _ in STEPS]
    for name, script in STEPS[names.index(args.start):]:
        print(f'\n===== {name}: code/module8/{script} =====', flush=True)
        t0 = time.time()
        result = subprocess.run([sys.executable, str(CODE/script)], cwd=ROOT)
        if result.returncode != 0:
            sys.exit(f'{script} failed (exit {result.returncode}); stopping.')
        print(f'----- {name} done in {time.time() - t0:.0f} s', flush=True)
    print('\nAll steps finished. Results: data/module_08/stage6_spatial_fits_results.json; '
          'figures: docs/figures/module_08/stage5_*.png, stage6_*.png')


if __name__ == '__main__':
    main()
