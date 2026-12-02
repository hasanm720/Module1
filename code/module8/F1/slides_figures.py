"""Figures for the F1 slides, drawn at the size they are placed on the slide (so font sizes are true points).

    /opt/anaconda3/envs/phys39a/bin/python code/module8/F1/slides_figures.py

Same data and numbers as the write-up (frozen commit 8b6774e): the S18.7/S18.8 tracking runs, the 300 s production
run, data/module_08/stage6_spatial_fits_results.json and the final kappa, nu of lab10_parameter_table.py.
Writes docs/figures/module_08/slides/*.png.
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
CODE = HERE.parent
sys.path.insert(0, str(CODE))
from fit_sinusoids import fit_channel
from s18_8_comparison import TRACK, DATA, tracking
from lab10_checks import load_run, KAP, NU
from stage6_spatial_fits import X, L, T_INF

REPO = CODE.parents[1]
OUT = REPO/'docs/figures/module_08/slides'
RUN300 = DATA/'angstrom_raw_stage5_production_300_20261130_132906.csv'
ROD = ['T1_C', 'T2_C', 'T3_C', 'T4_C', 'T5_C']
TAGS = ['T1', 'T2', 'T3', 'T4', 'T6']
SENSOR = ['#B2182B', '#E66101', '#B8860B', '#1B7F8C', '#2C3E80']      # warm (base) -> cool (tip)
BRIGHT = ['#FF5A4E', '#FF9F43', '#FFD166', '#4FD1C5', '#7FB2FF']      # same order, for the dark title slide
INK, MUTED, SETPT = '#1F2A33', '#5C6B73', '#8A949C'
WIN = (1200.0, 2700.0)          # 300 s retained cycles 5-9
SHOW = (2100.0, 2700.0)         # two cycles shown on slides
PERIOD = 300.0
W = 2*math.pi/PERIOD

plt.rcParams.update({
    'font.size': 14, 'axes.titlesize': 15, 'axes.labelsize': 14, 'xtick.labelsize': 13, 'ytick.labelsize': 13,
    'legend.fontsize': 12, 'lines.linewidth': 2.2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.edgecolor': MUTED, 'axes.labelcolor': INK, 'xtick.color': MUTED, 'ytick.color': MUTED,
    'text.color': INK, 'axes.titlecolor': INK, 'axes.grid': True, 'grid.alpha': 0.25, 'savefig.dpi': 220,
})


def run300():
    t, temps = load_run(RUN300)
    m = (t > WIN[0]) & (t <= WIN[1])
    fits = {c: fit_channel(t[m], temps[c][m], W) for c in ROD}     # mean, drift, B, phi, sd
    s = np.sqrt((NU + 1j*W)/KAP)
    H = np.cosh(s*(L - X))/np.cosh(s*L)
    a0, _, B0, phi0, _ = fits['T1_C']
    lm = math.sqrt(KAP/NU)
    mean_th = T_INF + (a0 - T_INF)*np.cosh((L - X)/lm)/math.cosh(L/lm)
    return t, temps, m, fits, H, a0, B0, phi0, mean_th


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT/name
    fig.savefig(path, transparent=name.startswith('hero'), facecolor='none' if name.startswith('hero') else 'white')
    plt.close(fig)
    print(path)


def hero(t, temps):
    fig = plt.figure(figsize=(6.2, 4.6))
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    k = (t > 1980) & (t <= SHOW[1])
    for c, col in zip(ROD, BRIGHT):
        ax.plot(t[k] - t[k][0], temps[c][k], color=col, lw=4, solid_capstyle='round')
    save(fig, 'hero_wave_300s.png')


def tracking_fig():
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 3.3), sharey=True)
    titles = ['Feedforward only', r'P only ($K_p$ = 16)', r'PI ($K_p$ = 25, $K_i$ = 0.5)']
    for ax, (name, file), title in zip(axes, TRACK.items(), titles):
        s = tracking(DATA/file)
        m = s['m']; tt = s['t'][m] - s['t'][m][0]
        ax.plot(tt, s['sp'][m], '--', color=SETPT, lw=2.2, label='requested 40 ± 16 °C')
        ax.plot(tt, s['tec'][m], color=INK, lw=2.4, label='measured TEC')
        ax.set_title(title, loc='left', fontweight='bold')
        ax.set_xlabel('time (s)'); ax.set_xlim(0, 300); ax.set_ylim(14, 60); ax.set_yticks([20, 30, 40, 50, 60])
    axes[0].set_ylabel('temperature (°C)')
    axes[0].legend(['requested', 'measured TEC'], loc='lower center', ncol=2, frameon=False,
                   fontsize=12, handlelength=1.6, columnspacing=0.9, borderaxespad=0.15)
    fig.tight_layout(pad=0.4)
    save(fig, 'tracking_100s.png')


def wave_theory(t, temps, H, B0, phi0, mean_th):
    fig, ax = plt.subplots(figsize=(6.4, 4.7))
    tt = np.linspace(SHOW[0], SHOW[1], 1200)
    curves = []
    for i, (col, tag) in enumerate(zip(SENSOR, TAGS)):
        y = mean_th[i] + B0*abs(H[i])*np.cos(W*tt + phi0 + np.angle(H[i]))
        curves.append(y)
        ax.plot(tt - tt[0], y, color=col, lw=2.6, label=f'{tag} · {1000*X[i]:.0f} mm')
    # Delay of the T6 peak behind the T1 peak, inside the first cycle.
    first = tt - tt[0] < 300
    p1 = (tt - tt[0])[first][np.argmax(curves[0][first])]
    lag6 = (-np.angle(H[4]) % (2*math.pi))/W
    p6 = p1 + lag6
    y_arrow = 49.0
    for p, col in ((p1, SENSOR[0]), (p6, SENSOR[4])):
        ax.vlines(p, 19.5, y_arrow, color=col, ls=':', lw=1.4)
    ax.annotate('', xy=(p6, y_arrow), xytext=(p1, y_arrow), arrowprops=dict(arrowstyle='<->', color=INK, lw=1.6))
    ax.text((p1 + p6)/2, y_arrow + 0.6, f'delay q′x/ω ≈ {lag6:.0f} s', ha='center', va='bottom', fontsize=13)
    ax.text(612, 23.0, 'swing shrinks\nas $e^{-qx}$', fontsize=13, color=MUTED, va='center')
    ax.legend(loc='upper right', frameon=False, fontsize=12, handlelength=1.4, borderaxespad=0.2)
    ax.set_xlim(0, 770); ax.set_ylim(19.5, 52)
    ax.set_xlabel('time (s)'); ax.set_ylabel('temperature (°C)')
    ax.set_title('Model at τ = 300 s, measured T1 as the boundary', loc='left', fontsize=14)
    fig.tight_layout(pad=0.4)
    save(fig, 'wave_theory_300s.png')


def sensor_fits(t, temps, fits):
    fig, ax = plt.subplots(figsize=(7.7, 5.0))
    k = (t > SHOW[0]) & (t <= SHOW[1])
    tmean = t[(t > WIN[0]) & (t <= WIN[1])].mean()
    for c, col, tag in zip(ROD, SENSOR, TAGS):
        mean, drift, B, phi, _ = fits[c]
        tt = t[k]
        ax.plot(tt[::4] - SHOW[0], temps[c][k][::4], 'o', color=col, ms=2.6, alpha=0.45, mew=0)
        model = mean + drift*(tt - tmean) + B*np.cos(W*tt + phi)
        ax.plot(tt - SHOW[0], model, color=col, lw=2.4, label=f'{tag}  B = {B:.2f} °C')
    ax.legend(loc='upper right', frameon=False, fontsize=13, handlelength=1.2, borderaxespad=0.2)
    ax.set_title(r'dots: measured  ·  lines: fit $a + d\,t + B\cos(\omega t + \varphi)$', loc='left', fontsize=13)
    ax.set_xlim(0, 790); ax.set_ylim(26, 49)
    ax.set_xlabel('time (s), 300 s run'); ax.set_ylabel('temperature (°C)')
    fig.tight_layout(pad=0.4)
    save(fig, 'sensor_fits_300s.png')


def spatial():
    d = json.loads((REPO/'data/module_08/stage6_spatial_fits_results.json').read_text())
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.0, 4.7))
    cols = plt.cm.viridis(np.linspace(0, 0.88, len(d['periods'])))
    xmm = 1000*np.array(d['x_m'])
    xf = np.linspace(0, 205, 200)
    for p, col in zip(d['periods'], cols):
        used = np.array([tag in p['used'] for tag in TAGS])
        B, lag = np.array(p['B']), np.array(p['lag'])
        xu = xmm[used].max()
        for ax, y, line in ((a1, B, np.exp(p['c0b'] - p['q']*xf/1000)), (a2, lag, p['c0p'] + p['qp']*xf/1000)):
            ax.plot(xmm[used], y[used], 'o', color=col, ms=7, label=f'{p["period"]:.0f} s')
            ax.plot(xmm[~used], y[~used], 'o', mfc='white', color=col, ms=7, mew=1.8)
            ax.plot(xf[xf <= xu], line[xf <= xu], color=col, lw=2)
            ax.plot(xf[xf >= xu], line[xf >= xu], ':', color=col, lw=1.6)
    a1.set_yscale('log'); a1.set_ylabel('amplitude B (°C, log)')
    a1.set_title('Amplitude: slope = −q', loc='left', fontweight='bold')
    a2.set_ylabel('phase lag behind TEC (rad)')
    a2.set_title('Phase: slope = q′', loc='left', fontweight='bold')
    for ax in (a1, a2):
        ax.set_xlabel('x from T1 (mm)'); ax.set_xticks([0, 50, 100, 150, 200])
    a1.legend(frameon=False, fontsize=11, loc='lower left', title='period', title_fontsize=11)
    fig.tight_layout(pad=0.4)
    save(fig, 'spatial_fits.png')


def overlay(t, temps, fits, H, B0, phi0):
    fig, axes = plt.subplots(3, 1, figsize=(7.3, 4.9), sharex=True)
    k = (t > SHOW[0]) & (t <= SHOW[1])
    tmean = t[(t > WIN[0]) & (t <= WIN[1])].mean()
    for ax, i in zip(axes, (0, 2, 4)):
        c = ROD[i]
        mean, drift, B, phi, _ = fits[c]
        tt = t[k]
        meas = temps[c][k] - (mean + drift*(tt - tmean))
        model = B0*abs(H[i])*np.cos(W*tt + phi0 + np.angle(H[i]))
        ax.plot(tt - SHOW[0], meas, color=SENSOR[i], lw=2.4, label='measured')
        ax.plot(tt - SHOW[0], model, '--', color=INK, lw=1.8, label='model')
        role = 'boundary (input)' if i == 0 else f'measured B {B:.2f} · model {B0*abs(H[i]):.2f} °C'
        ax.set_title(f'{TAGS[i]} · {1000*X[i]:.0f} mm — {role}', loc='left', fontsize=13, pad=3)
        lim = 1.25*max(np.abs(meas).max(), np.abs(model).max())
        ax.set_ylim(-lim, lim); ax.set_ylabel('°C', fontsize=12)
    axes[0].legend(loc='lower right', bbox_to_anchor=(1.0, 0.97), frameon=False, fontsize=12, ncol=2)
    axes[-1].set_xlabel('time (s), 300 s run — oscillating part (mean removed)')
    fig.tight_layout(pad=0.3, h_pad=0.6)
    save(fig, 'overlay_300s.png')


def main():
    t, temps, m, fits, H, a0, B0, phi0, mean_th = run300()
    hero(t, temps)
    tracking_fig()
    wave_theory(t, temps, H, B0, phi0, mean_th)
    sensor_fits(t, temps, fits)
    spatial()
    overlay(t, temps, fits, H, B0, phi0)


if __name__ == '__main__':
    main()
