"""Build A5 (S18 evidence, boundary-control analysis and Angstrom theory); no hardware I/O.

    /opt/anaconda3/envs/phys39a/bin/python code/module8/A5/build_a5.py [--commit HASH]

Writes docs/assessments/a5_angstrom_derivation_plan.md and docs/assessments/A5_Chen.pdf.
All numbers come from the Module 8 step files and analysis outputs; A5 adds no new measurements or
simulations. Dependencies: numpy, matplotlib, reportlab, Pillow (same as A4).
"""
from pathlib import Path
import argparse
import json
import re
import subprocess
import tempfile
import xml.sax.saxutils as xml

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
                                PageBreak, HRFlowable, KeepTogether)
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

# DejaVu Sans (bundled with matplotlib) has ℓ, superscript minus and digits, which Helvetica lacks.
_FONTS = Path(matplotlib.get_data_path())/'fonts/ttf'
for name, file in (('DejaVu', 'DejaVuSans.ttf'), ('DejaVu-Bold', 'DejaVuSans-Bold.ttf'),
                   ('DejaVu-Oblique', 'DejaVuSans-Oblique.ttf'), ('DejaVu-BoldOblique', 'DejaVuSans-BoldOblique.ttf')):
    pdfmetrics.registerFont(TTFont(name, str(_FONTS/file)))
for bold, italic, name in ((0, 0, 'DejaVu'), (1, 0, 'DejaVu-Bold'), (0, 1, 'DejaVu-Oblique'), (1, 1, 'DejaVu-BoldOblique')):
    addMapping('DejaVu', bold, italic, name)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'docs/assessments'
FIG = ROOT/'docs/figures/module_08'
REPO_URL = 'https://github.com/hasanm720/Module1/blob'
DATE = 'November 30, 2026'

STYLES = {
    'body': ParagraphStyle('body', fontName='DejaVu', fontSize=9.5, leading=13.5, spaceAfter=8),
    'title': ParagraphStyle('title', fontName='DejaVu', fontSize=18, leading=23, spaceAfter=6),
    'heading': ParagraphStyle('heading', fontName='DejaVu', fontSize=14, leading=18, spaceBefore=4, spaceAfter=7),
    'sub': ParagraphStyle('sub', fontName='DejaVu-Bold', fontSize=10, leading=14, spaceBefore=7, spaceAfter=5),
    'caption': ParagraphStyle('caption', fontName='DejaVu-Oblique', fontSize=8.5, leading=11.5, spaceAfter=12),
    'table': ParagraphStyle('table', fontName='DejaVu', fontSize=8.5, leading=11),
    'answer': ParagraphStyle('answer', fontName='DejaVu', fontSize=10, leading=14.5, spaceAfter=10,
                             backColor='#eef4fb', borderPadding=6, leftIndent=6, rightIndent=6, spaceBefore=4),
}
WIDTH = 511
blocks = []


def add(kind, value, extra=None): blocks.append((kind, value, extra))
def p(text): add('p', text)
def h(text): add('h', text)
def sub(text): add('sub', text)
def eq(latex): add('eq', latex)
def table(head, rows, widths=None): add('table', (head, rows), widths)
def figure(path, caption): add('figure', path, caption)
def answer(text): add('answer', text)


def prepare_report(commit):
    short = commit[:7]

    def link(path, label=None):
        return f'<link href="{REPO_URL}/{commit}/{path}" color="blue">{label or path}</link>'

    d = json.loads((ROOT/'data/module_08/stage6_spatial_fits_results.json').read_text())
    P = d['periods']

    add('title', 'A5 — S18 Evidence, Boundary-Control Analysis, and Angstrom Theory')
    p(f'Kyle Chen · PHYS 39a · team data with Muhammad Hasan · {DATE}. Analysis code and data: repository '
      f'hasanm720/Module1, branch mainv2, commit {link(".", short)}.')

    h('Part 1 — Evidence that the S18 procedure was followed')
    p(f'<b>S18 record:</b> the team evidence table, one row per step S18.1–S18.10 with the result, links and '
      f'departures from the procedure: {link("docs/tables/module_08/s18_evidence_table.md")}. Each step also has '
      f'its own write-up in {link("docs/module_notes/module_08")}.')
    p(f'<b>Data and code:</b> raw six-channel records in {link("data/module_08")}; analysis in '
      f'{link("code/module8")} at commit {short}. <b>Figure sources:</b> each caption names its run and interval. '
      'All records were taken with the Arduino connected and the Python GUI displaying and saving every record.')

    h('Part 2 — Question 1: What made the measured TEC temperature track the setpoint, and why?')
    answer('<b>Tuned PI feedback made the TEC track the setpoint.</b> Open-loop drive (raw PWM or feedforward) cannot '
           'track because the TEC responds slowly, so its swing shrinks and lags. Feedback measures the error and '
           'pushes harder; the integral term removes the steady offset that P-only control leaves; and raising K_p '
           'cuts the remaining lag. With K_p = 25 PWM/°C and K_i = 0.5 PWM/(°C·s), the TEC met all our criteria at '
           '100, 200 and 300 s.')
    p('<b>Raw sinusoidal PWM gives a sinusoid, not the requested one.</b> Zero-centered PWM (u = 50 sin ωt, S18.3) '
      'produced a nearly sinusoidal TEC temperature, but with a mean 5.4–5.8 °C above room even though the PWM '
      'averaged zero, and a residual repeating twice per cycle (0.54 °C on a 4.24 °C fundamental at 100 s). Heating '
      'and cooling have different susceptibilities (χh = 0.53, χc = 0.19 °C/PWM), so the two half-cycles respond '
      'differently. Staying on the heating branch (u = 34 + 30 sin ωt, S18.4) cut the residual to 0.07 °C (2 %). '
      'A clean sinusoid is therefore necessary but not sufficient: the waveform must also have the requested mean, '
      'amplitude and phase.')
    p('<b>Static feedforward and P-only fall short.</b> Feedforward from the steady calibration (u_a = 33.9, '
      'u_b = 30.1 PWM, S18.5–S18.6) got the mean close (+1.5 °C) but only 23 % of the amplitude and a 71° lag: '
      'the TEC is a low-pass element (τ ≈ 50–90 s from S18.3 and Module 6), which a steady-state calibration ignores. P-only control '
      '(K_p = 16 PWM/°C) needs a standing error to supply the heating power, so it drooped 1.9 °C and reached only '
      '79 % of the amplitude. <b>Integral action</b> removed the mean error (−1.9 → 0.00 °C) and raised the '
      'amplitude ratio to 0.95, but at the same K_p it added lag (22° → 25°). Raising K_p to 25 cut the lag to '
      '17°, which is why the PI gains had to be tuned. The focused simulation (coupled TEC + rod model, same '
      'gains) shows the same pattern: the I term removed a −2.7 °C error and raised the ratio 0.79 → 0.90 while the '
      'lag grew 13° → 16°; raising K_p brought it back to 11°.')
    p('<b>Acceptance criteria</b> (set before the tuning runs): |mean error| ≤ 1 °C, amplitude ratio 0.90–1.10, '
      '|phase lag| ≤ 20°, over at least three settled cycles. The selected PI met them at 100, 200 and 300 s with '
      'no retuning; PWM saturated only during start-up. Tracking improves with period because the TEC lag is a '
      'smaller fraction of a longer cycle.')
    table(['Period', 'Method', 'K_p (PWM/°C)', 'K_i (PWM/(°C·s))', 'Mean error (°C)', 'Ratio', 'Lag (°)',
           'RMS (°C)'],
          [['100 s', 'Feedforward', '—', '—', '+1.49', '0.230', '71.4', '10.89'],
           ['100 s', 'P only', '16', '0', '−1.90', '0.791', '22.2', '4.92'],
           ['100 s', 'Initial PI', '16', '0.5', '0.00', '0.950', '25.3', '4.88'],
           ['100 s', 'Selected PI', '25', '0.5', '0.00', '0.944', '17.2', '3.35'],
           ['200 s', 'PI (initial = selected)', '25', '0.5', '0.00', '0.989', '9.8', '1.93'],
           ['300 s', 'PI (initial = selected)', '25', '0.5', '0.00', '1.002', '6.5', '1.28']],
          [6, 13, 8, 9, 8, 6, 6, 6])
    figure(FIG/'s18_8_tracking.png',
           'Figure 1 — Boundary control at 100 s, T_set = 40 + 16 sin ωt, last three settled cycles: feedforward '
           '(S18.6, t = 700–1000 s), P only and selected PI (S18.7, t = 400–700 s and 500–800 s). Runs and full trial '
           'log: docs/tables/module_08/s18_8_tracking.md and s18_7_trial_log.md.')
    p('<b>Why T1 is the boundary condition.</b> The rod equation needs the temperature of the rod itself at x = 0. '
      'The setpoint is only a request, and the TEC thermistor is embedded in the TEC, separated from the rod by the '
      'TEC–rod contact. At 300 s the TEC swings 16.0 °C but T1 only 8.7 °C, lagging it by 0.46 rad. The Angstrom '
      'analysis therefore starts from the measured T1 waveform.')

    h('Part 3 — Question 2: What do the characteristic lengths mean in T(x,t)?')
    answer('<b>Each length is how far along the rod one part of the temperature changes by a set amount:</b> '
           'ℓ_mean = 1/m is where the average excess temperature falls by e, ℓ_amp = 1/q is where the oscillation '
           'swing falls by e, and ℓ_phase = 1/q′ is the distance for one radian of delay. ℓ_mean depends only on '
           'heat loss vs conduction, so it is the same at every period (≈ 165 mm); ℓ_amp and ℓ_phase grow with the '
           'period (47 → 95 mm and 48 → 116 mm from 100 to 500 s) because slower oscillations reach farther.')
    p('With θ = T − T∞, the rod obeys ∂θ/∂t = κ ∂²θ/∂x² − νθ. With the measured T1 waveform as the boundary at '
      'x = 0 and an insulated tip at x = L = 283 mm, the settled solution used to interpret the data is')
    eq(r'T(x,t)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)}+B_0\,e^{-qx}\cos(\omega t-q^\prime x+\phi_0)')
    p('with m = √(ν/κ) and q + iq′ = √((ν + iω)/κ). The mean uses the finite insulated-tip form because mL ≈ 1.4; '
      'the oscillation uses the semi-infinite form wherever the finite-tip check shows a correction below 5 % and '
      '0.05 rad (the finite-tip form cosh[s(L−x)]/cosh(sL) is used near the tip). The second term controls the '
      'mean excess temperature, e^(−qx) the oscillation amplitude, and q′x the phase. ℓ_mean = 1/m is the distance '
      'over which the mean excess falls by e; ℓ_amp = 1/q over which the swing falls by e; ℓ_phase = 1/q′ the '
      'distance per radian of lag, i.e. a delay Δt = Δφ/ω. Because the mean is steady, ℓ_mean contains no ω and is '
      'the same at every period; ℓ_amp and ℓ_phase grow with the period (Figure 2).')
    figure(FIG/'stage6_characteristic_lengths.png',
           'Figure 2 — Characteristic lengths vs forcing period. Curves from one measured pair κ = (6.87 ± 0.18) × 10⁻⁵ '
           'm²/s, ν = (2.52 ± 0.20) × 10⁻³ s⁻¹ (weighted mean of the 200–500 s fits); bands ±1σ. Points: 1/q, 1/q′ from '
           'the spatial fits and 1/m from the independent mean-profile fit, at the five production periods (retained '
           'intervals: docs/module_notes/module_08/stage5_production.md).')
    p('<b>Signal quality and sensor placement.</b> At 100 s, ℓ_amp = 47 mm: the swing falls from 5.8 °C at T1 to '
      '0.08 °C at T6 (200 mm), close to the noise, while the lag exceeds 4 rad. At 500 s, ℓ_amp = 95 mm, so all '
      'sensors see a usable swing, but the far sensors now feel the insulated tip. A one-radian lag is resolvable '
      'inside the 0–201 mm sensor span at every period (ℓ_phase = 48–116 mm). Short periods resolve phase but '
      'lose the far sensors; long periods keep amplitude but bring in the tip. In the 300 s histories of Question 4 '
      '(ℓ_amp = 76 mm, ℓ_phase = 86 mm), the swing drops from 8.7 °C at T1 to 2.3 °C at T3 (101 mm) and the peak '
      'arrives 56 s later.')

    h('Question 3: How do the measurements determine diffusivity and heat loss?')
    answer('<b>How fast the swing shrinks (q) and how fast the phase lags (q′) along the rod give κ and ν '
           'directly:</b> κ = ω/(2qq′) and ν = κ(q² − q′²). Our rod gives κ = (6.87 ± 0.18) × 10⁻⁵ m²/s, the same '
           'at 200–500 s and matching aluminium, and ν = (2.52 ± 0.20) × 10⁻³ s⁻¹. κ is well determined; ν is not, '
           'because the steady mean profile implies about 1.5× less heat loss than the oscillation does.')
    p('For each period and sensor, a common time fit over five settled cycles gives the mean aᵢ, amplitude Bᵢ and '
      'phase φᵢ. A straight-line fit of ln Bᵢ vs x gives −q, and of the unwrapped phase lag vs x gives q′. '
      'Substituting the settled solution into the rod equation gives q² − q′² = ν/κ and 2qq′ = ω/κ, so')
    eq(r'\kappa=\frac{\omega}{2qq^\prime},\qquad \nu=\kappa\,(q^2-q^{\prime 2})')
    rows = []
    for x in P:
        rows.append([f'{x["period"]:.0f} s', ', '.join(x['used']), f'{x["q"]:.2f} ± {x["uq"]:.2f}',
                     f'{x["qp"]:.2f} ± {x["uqp"]:.2f}', f'{1e5*x["kappa"]:.2f} ± {1e5*x["ukappa"]:.2f}',
                     f'{1e3*x["nu"]:.2f} ± {1e3*x["unu"]:.2f}', f'{x["m"]:.2f} ± {x["um"]:.2f}'])
    table(['Period', 'Sensors', 'q (m⁻¹)', 'q′ (m⁻¹)', 'κ (10⁻⁵ m²/s)', 'ν (10⁻³ s⁻¹)', 'm, mean profile (m⁻¹)'],
          rows, [6, 10, 9, 9, 10, 9, 10])
    p('<b>Consistency across periods.</b> κ at 200–500 s agrees within uncertainty (χ² = 4.7 for 3 degrees of '
      'freedom) and matches 6061 aluminium, k/(ρc) = 6.9 × 10⁻⁵ m²/s. <b>100 s departs most</b>: κ is 3.5σ high, '
      'beyond its uncertainty. Its decay length (47 mm) is shortest, so it is most sensitive to the ±0.5 mm sensor '
      'positions and the weakest far-sensor signals; ν at 100 s is only 1.4σ high.')
    p('<b>Retained sensors and validity checks.</b> The finite-tip check keeps T1–T3 at every period and T4 up to '
      '400 s; T6 is dropped from 200 s on (phase correction up to 0.17 rad) and T4 at 500 s. The transverse Biot '
      'number hd/(4k) = 1.9 × 10⁻⁴ ≪ 0.1, so each cross section is isothermal and the 1-D model holds. Residuals '
      'are ≤ 1 % in ln B and ≤ 0.05 rad in phase. The mean profile fits the finite insulated-tip model with '
      'mL = 1.36–1.43 (m = 4.8–5.1 m⁻¹), consistent with the Module 7 full-length result 4.4 ± 1.2 m⁻¹, apart from a '
      'repeatable −0.15 °C residual at T3 that points to a small sensor offset.')
    figure(FIG/'stage6_spatial_fits.png',
           'Figure 3 — Spatial fits at the five production periods: amplitude (log scale) and unwrapped phase lag vs '
           'position with the semi-infinite fits (open symbols excluded by the finite-tip check), and the mean '
           'excess with the finite insulated-tip fit. T∞ = 23.25 °C, L = 283.2 mm. Retained intervals: 100 s '
           'cycles 8–12, 200 s 6–10, 300 s 5–9, 400 s 3–7, 500 s 4–8.')
    p('<b>Most important limitation.</b> One constant heat-loss rate does not describe both the mean and the '
      'oscillation: √(q² − q′²) = 5.7–6.2 m⁻¹ (200–500 s) from the oscillation vs m = 4.8–5.1 m⁻¹ from the mean '
      'profile, i.e. ν from the oscillation is about 1.5× larger (Figure 2, 1/m points above the curve). Because '
      'ν comes from the small difference q² − q′², it is far less certain than κ.')

    h('Question 4: How well do theory, experiment and simulation agree?')
    answer('<b>They agree on how heat moves through the rod, but not on the boundary or the mean.</b> Starting '
           'from the measured T1, theory and simulation both reproduce the downstream decay and delay (amplitudes '
           'within 1–13 %, phases within 0.03 rad). The simulation over-predicts the rod-base swing by 43 % because '
           'it controls the rod end directly, and theory under-predicts the downstream mean by up to 1.6 °C, the '
           'same heat-loss mismatch as in Question 3.')
    figure(FIG/'stage6_experiment_theory_simulation_300s.png',
           'Figure 4 — Settled 300 s production run (cycles 5–9, t = 1200–2700 s): measured T1, T3, T6; analytical '
           'prediction using the measured T1 boundary and the reference (κ, ν); and the numerical TEC + rod model '
           '(course simulator, measured geometry and sensor positions, our PI gains in % duty). Aligned by the '
           'requested-setpoint phase.')
    p('<b>Agreement — heat transport in the rod.</b> Given the measured T1, the analytical prediction matches the '
      'downstream amplitudes within 1–13 % and the lags within 0.03 rad at every sensor (T3: 2.30 vs 2.35 °C, '
      '1.166 vs 1.164 rad). Relative to its own rod base, the numerical model also matches: T6/T1 amplitude 0.077 '
      'vs 0.078 measured, and T1 → T6 phase 2.49 vs 2.48 rad.')
    p('<b>Discrepancy — the boundary, not the rod.</b> The numerical model\'s rod base swings 12.4 °C instead of '
      '8.7 °C and lags the setpoint 0.30 rad instead of 0.57 rad. Its controller holds the rod end through an almost '
      'ideal contact, while ours holds the embedded TEC thermistor; the real TEC–rod contact attenuates and delays '
      'T1. That is a control/contact difference, since the rod transport after T1 agrees. A second discrepancy is in '
      'the mean: measured downstream means are 0.65–1.56 °C above the analytical curve, the heat-loss mismatch of '
      'Question 3.')
    p('<b>Inputs.</b> Measured: geometry, sensor positions, T∞, T1 boundary (a₀, B₀, φ₀). Fitted: κ and ν from the '
      '200–500 s spatial fits, which include this 300 s run, so the analytical comparison is a consistency check, '
      'not an independent test. Assumed: the numerical model uses handbook aluminium properties and h = 10 W/m²K '
      'with no fitting, so it is an independent test.')

    h('Conclusion')
    answer('<b>Heat spreads along the rod by diffusion at a rate we measured well (κ ≈ 6.9 × 10⁻⁵ m²/s, '
           'aluminium), while heat lost to the air is clearly present but its size is uncertain to about a factor '
           'of 1.5.</b>')
    p('Heat moves along the rod by diffusion with κ = (6.87 ± 0.18) × 10⁻⁵ m²/s, consistent across 200–500 s and '
      'with aluminium, and the measured decay and delay of the oscillation follow the predicted e^(−qx) and q′x laws '
      'at all five periods. Heat loss to the air is clearly present (mL ≈ 1.4), but its size is uncertain: the '
      'oscillation implies ν ≈ 2.5 × 10⁻³ s⁻¹, the mean profile about 1.5× less. The conclusion is limited by '
      'ν\'s sensitivity to q² − q′², the T∞ and T3-offset uncertainty, and the 100 s outlier. <b>Next measurement:</b> '
      'a common-bath recalibration at about 35 °C to remove sensor offsets, followed by a steady (non-oscillating) '
      '40 °C run with T∞ measured next to the rod, to test whether one h describes both the steady and the '
      'oscillating losses.')
    p(f'Build: {link("code/module8/A5/build_a5.py")}. Full derivations, per-period figures and diagnostics are '
      f'linked from the step files; they are not repeated here.')


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs); self.states = []
    def showPage(self):
        self.states.append(dict(self.__dict__)); self._startPage()
    def save(self):
        count = len(self.states)
        for state in self.states:
            self.__dict__.update(state)
            self.setFont('DejaVu', 6)
            self.drawString(42, 824, 'A5_Chen · a5_angstrom_derivation_plan.md')
            self.drawRightString(553, 824, '2026-11-30')
            self.drawCentredString(297.5, 23, f'{self._pageNumber} / {count}')
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)


def plain(text):
    text = re.sub(r'<link href="([^"]+)"[^>]*>(.*?)</link>', r'[\2](\1)', text)
    for a, b in (('<br/>', '\n'), ('<b>', '**'), ('</b>', '**'), ('<i>', '*'), ('</i>', '*'),
                 ('<super>', '^'), ('</super>', ''), ('<sub>', '_'), ('</sub>', '')):
        text = text.replace(a, b)
    return text.replace('&gt;', '>').replace('&lt;', '<').replace('&amp;', '&')


def render():
    temp = Path(tempfile.mkdtemp(prefix='phys39-a5-equations-'))
    story, markdown, n = [], [], 0
    for kind, value, extra in blocks:
        if kind == 'answer':
            story.append(Paragraph('<b>Answer.</b> ' + value, STYLES['answer']))
            markdown.append('> **Answer.** ' + plain(value) + '\n')
            continue
        if kind in ('title', 'h', 'sub', 'p'):
            style = STYLES[{'title': 'title', 'h': 'heading', 'sub': 'sub', 'p': 'body'}[kind]]
            if kind == 'h':
                story.append(HRFlowable(width='100%', thickness=.6, color=colors.grey, spaceBefore=3, spaceAfter=6))
            story.append(Paragraph(value, style))
            markdown.append({'title': '# ', 'h': '## ', 'sub': '### ', 'p': ''}[kind] + plain(value) + '\n')
        elif kind == 'eq':
            n += 1; path = temp/f'eq{n}.png'
            fig = plt.figure(figsize=(7.1, .5)); fig.text(.5, .5, '$' + value + '$', ha='center', va='center', fontsize=11)
            fig.savefig(path, dpi=200, bbox_inches='tight', pad_inches=.04); plt.close(fig)
            with PILImage.open(path) as im: w, hp = im.size
            dw = min(WIDTH, w*72/200); img = Image(str(path), width=dw, height=dw*hp/w); img.hAlign = 'CENTER'
            story.extend([img, Spacer(1, 6)])
            markdown.append('$$\n' + value + '\n$$\n')
        elif kind == 'table':
            head, rows = value
            widths = extra or [1]*len(head)
            widths = [w*WIDTH/sum(widths) for w in widths]
            cells = [[Paragraph(xml.escape(str(c)), STYLES['table']) for c in row] for row in [head] + rows]
            tab = Table(cells, colWidths=widths, repeatRows=1, hAlign='LEFT')
            tab.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#eeeeee')),
                                     ('LINEBELOW', (0, 0), (-1, 0), .6, colors.grey),
                                     ('LINEBELOW', (0, 1), (-1, -1), .25, colors.lightgrey),
                                     ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 3),
                                     ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]))
            story.extend([tab, Spacer(1, 8)])
            markdown.extend(['| ' + ' | '.join(head) + ' |', '| ' + ' | '.join(['---']*len(head)) + ' |'])
            markdown.extend('| ' + ' | '.join(map(str, row)) + ' |' for row in rows)
            markdown.append('')
        elif kind == 'figure':
            with PILImage.open(value) as im: w, hp = im.size
            height = min(WIDTH*hp/w, 560)
            img = Image(str(value), width=height*w/hp, height=height)
            story.append(KeepTogether([img, Spacer(1, 3), Paragraph(extra, STYLES['caption'])]))
            markdown.append(f'![{plain(extra)}](../figures/module_08/{value.name})\n\n*{plain(extra)}*\n')
        elif kind == 'page':
            story.append(PageBreak())
    OUT.mkdir(parents=True, exist_ok=True)
    pdf, md = OUT/'A5_Chen.pdf', OUT/'a5_angstrom_derivation_plan.md'
    doc = SimpleDocTemplate(str(pdf), pagesize=(595, 842), leftMargin=42, rightMargin=42, topMargin=40,
                            bottomMargin=40, title='A5 — S18 Evidence, Boundary-Control Analysis, and Angstrom Theory',
                            author='Kyle Chen')
    doc.build(story, canvasmaker=NumberedCanvas)
    md.write_text('\n'.join(markdown) + '\n')
    print(f'PDF: {pdf}\nMarkdown: {md}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--commit', help='Git commit to cite (default: current HEAD)')
    args = parser.parse_args()
    commit = args.commit or subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True,
                                           text=True, check=True).stdout.strip()
    prepare_report(commit)
    render()
