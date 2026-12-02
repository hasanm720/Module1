"""Build the F1 final write-up (thermal conductivity and heat loss of the rod); no hardware I/O.

    /opt/anaconda3/envs/phys39a/bin/python code/module8/F1/build_f1.py [--commit HASH]

Writes docs/assessments/final_thermal_transport_analysis.md and docs/assessments/F1_Chen_Hasan_writeup.pdf.
Numbers come from the Module 8 analysis outputs (lab-09 Stages 5-6, lab-10 Stages 1-3). The default commit cited
is the current HEAD; build after committing the analysis, and cite the same commit in the slides.
Dependencies: numpy, matplotlib, reportlab, Pillow (same as A5).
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'docs/assessments'
FIG = ROOT/'docs/figures/module_08'
REPO_URL = 'https://github.com/hasanm720/Module1/blob'
DATE = 'December 1, 2026'

STYLES = {
    'body': ParagraphStyle('body', fontName='Helvetica', fontSize=10, leading=16, spaceAfter=9),
    'title': ParagraphStyle('title', fontName='Helvetica', fontSize=18, leading=23, spaceAfter=6),
    'heading': ParagraphStyle('heading', fontName='Helvetica', fontSize=14, leading=18, spaceBefore=4, spaceAfter=7),
    'sub': ParagraphStyle('sub', fontName='Helvetica-Bold', fontSize=10, leading=14, spaceBefore=7, spaceAfter=5),
    'caption': ParagraphStyle('caption', fontName='Helvetica-Oblique', fontSize=8.5, leading=13, spaceAfter=12),
    'table': ParagraphStyle('table', fontName='Helvetica', fontSize=8.5, leading=12.5),
    'answer': ParagraphStyle('answer', fontName='Helvetica', fontSize=10.5, leading=17, spaceAfter=10,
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

    add('title', 'Thermal Conductivity and Heat Loss of an Aluminium Rod from Periodic Heating')
    p(f'Kyle Chen and Muhammad Hasan · PHYS 39a, Module 8 (F1 final write-up) · {DATE}. All data, code and figures: '
      f'repository hasanm720/Module1, branch mainv2, frozen commit {link(".", short)}; the slides cite the same commit.')
    answer('<b>We measured the rod\'s thermal conductivity k = 166 ± 6 W/(m·K), in the accepted 6061-T6 range '
           '(150–170), and an effective side heat-transfer coefficient h = 19.3 ± 1.5 W/(m²·K).</b> k is robust: the '
           'same value comes out at 200–500 s and under every systematic check. h is not: it is 2–3× the expected '
           'still-air value, and most of the excess comes from analysing the oscillation with a semi-infinite rod '
           'model; a finite-rod fit gives h ≈ 12–16 W/(m²·K).')

    h('1. The experiment: a controlled, measured boundary')
    answer('<b>A PI-controlled thermoelectric element (TEC) drives one end of the rod sinusoidally, and six '
           'thermistors record the TEC and five points along the rod.</b> Because the first rod sensor (T1, x = 0) is '
           'measured, it — not the requested setpoint — is the boundary condition for the analysis.')
    p('<b>Hardware.</b> A 6061-T6 aluminium rod (d = 12.705 ± 0.025 mm, analysis length L = 283.2 ± 2 mm from T1 to the '
      'free, insulated-tip end) is clamped to a TEC driven by an IBT-2 H-bridge (D9 heat, D10 cool) from a 12 V '
      'supply. Six 100 kΩ NTC thermistors (B = 3950) in 100 kΩ dividers read the TEC and the rod at x = 0, 50.30, '
      '100.96, 150.32 and 200.95 mm (±0.5 mm); a common-bath test gave a 0.45 °C spread (pass, no corrections).')
    p('<b>Software and control.</b> An Arduino Uno averages 1000 readings per channel, runs the PI loop on the TEC '
      'thermistor (K_p = 25 PWM/°C, K_i = 0.5 PWM/(°C·s), cooling commands × 2.83 to match the measured heating and '
      'cooling slopes, anti-windup) and prints one 18-field record every 0.68 s. A Python GUI sends the setpoint '
      'T_set = 40 + 16 sin(2πt/τ), plots all six channels live, saves every record unmodified, and sends a heartbeat; '
      'the firmware zeroes the output on a 2 s timeout, at 60 °C on the TEC or 56 °C at the rod base. Tuning '
      '(Module 8 Part I) showed why PI is needed: feedforward alone reached 23 % of the requested swing with a 71° '
      'lag, and P-only control drooped 1.9 °C; PI met |mean error| ≤ 1 °C, amplitude ratio 0.90–1.10 and lag ≤ 20° '
      'at 100, 200 and 300 s.')
    p(f'<b>Runs.</b> Five settled records at τ = 100, 200, 300, 400 and 500 s (Nov 30). For each, a cycle-to-cycle '
      f'settling test on all six channels selected five retained cycles. Files, SHA-256 checksums, start/stop times, '
      f'code versions and intervals: {link("data/module_08/run_description.md")}.')
    figure(FIG/'stage6_experiment_theory_simulation_300s.png',
           'Figure 1 — The boundary and two downstream sensors at 300 s (cycles 5–9, t = 1200–2700 s): requested '
           'setpoint, measured T1/T3/T6, the analytical rod model driven by the measured T1, and a numerical TEC + rod '
           'model. The TEC–rod contact attenuates and delays T1 relative to the setpoint, which is why the measured T1 '
           'is used as the boundary.')

    h('2. The model: energy conservation plus Fourier\'s law')
    answer('<b>A thin rod that conducts along its length and loses heat from its sides obeys a heat equation with a '
           'loss term, and a sinusoidal base temperature produces a temperature wave that decays and lags along the '
           'rod.</b> The decay rate q and lag rate q′ are what we measure.')
    p('For a slice of length dx, the rate of change of stored energy equals the conducted heat in minus out (Fourier\'s '
      'law, −kA ∂T/∂x) minus convection from the side, hPdx(T − T∞). With θ = T − T∞, A = πd²/4 and P = πd:')
    eq(r'\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta,\qquad '
       r'\kappa=\frac{k}{\rho c},\qquad \nu=\frac{hP}{\rho cA}=\frac{4h}{\rho c\,d}')
    p('With the base at x = 0 oscillating and the tip insulated, the settled solution is a steady mean profile plus a '
      'damped wave. Near the base, where the tip is far away compared with the decay length,')
    eq(r'T(x,t)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)}+B_0e^{-qx}\cos(\omega t-q^\prime x+\phi_0)')
    p('with m² = ν/κ for the mean and q + iq′ = √((ν + iω)/κ) for the wave. The model assumes a one-dimensional rod '
      '(checked with the transverse Biot number), constant k, ρ, c and h, and uniform T∞.')

    h('3. From the data to q and q′')
    answer('<b>Fitting each sensor\'s settled record with a sinusoid gives its amplitude and phase; the slope of '
           'ln(amplitude) versus position is −q, and the slope of the phase lag versus position is q′.</b> Both slopes '
           'are straight lines at every period, as the model predicts.')
    p('Each sensor\'s five retained cycles are fitted with T = a + d·t + B cos(ωt + φ) (mean, linear drift, '
      'fundamental). ln B and the unwrapped lag behind the TEC are then fitted against x. A finite-tip check keeps only '
      'sensors whose predicted tip correction is below 5 % in amplitude and 0.05 rad in phase (T1–T3 always; T4 up to '
      '400 s; T6 only at 100 s). Uncertainties combine the slope standard errors with ±0.5 mm positions by Monte Carlo.')
    d = json.loads((ROOT/'data/module_08/stage6_spatial_fits_results.json').read_text())
    table(['Period', 'Sensors used', 'q (m⁻¹)', 'q′ (m⁻¹)'],
          [[f'{x["period"]:.0f} s', ', '.join(x['used']), f'{x["q"]:.2f} ± {x["uq"]:.2f}', f'{x["qp"]:.2f} ± {x["uqp"]:.2f}']
           for x in d['periods']], [6, 12, 9, 9])
    figure(FIG/'stage6_spatial_fits.png',
           'Figure 2 — Spatial fits at the five periods: amplitude (log scale) and unwrapped phase lag vs position with '
           'the semi-infinite fits (open symbols excluded by the finite-tip check), and the mean profile with the finite '
           'insulated-tip fit. Retained cycles: 100 s 8–12, 200 s 6–10, 300 s 5–9, 400 s 3–7, 500 s 4–8.')

    h('4. From q and q′ to k and h')
    answer('<b>Substituting the wave into the heat equation gives κ = ω/(2qq′) and ν = κ(q² − q′²); multiplying by ρc '
           'gives k = κρc and h = νρc·d/4.</b> Combining 200–500 s: k = 166 ± 6 W/(m·K), h = 19.3 ± 1.5 W/(m²·K).')
    p('Matching the real and imaginary parts of s² = (ν + iω)/κ gives q² − q′² = ν/κ and 2qq′ = ω/κ. With ρ = 2700 '
      'kg/m³ and c = 896 J/(kg·K) (MatWeb, 6061-T6; 1 % and 2 % assumed uncertainty), Monte Carlo propagation '
      '(200 000 draws of q, q′, ρ, c, d) gives:')
    table(['Period', 'κ (10⁻⁵ m²/s)', 'ν (10⁻³ s⁻¹)', 'k (W/(m·K))', 'h (W/(m²·K))'],
          [['100 s', '7.41 ± 0.13', '3.98 ± 1.00', '179 ± 5', '30.6 ± 8.1'],
           ['200 s', '6.96 ± 0.08', '2.69 ± 0.27', '168 ± 4', '20.7 ± 2.6'],
           ['300 s', '6.80 ± 0.11', '2.23 ± 0.30', '164 ± 4', '17.2 ± 2.5'],
           ['400 s', '6.56 ± 0.18', '2.48 ± 0.41', '159 ± 6', '19.1 ± 3.3'],
           ['500 s', '6.92 ± 0.14', '2.56 ± 0.20', '167 ± 5', '19.7 ± 1.8'],
           ['Final (200–500 s)', '6.88 ± 0.18', '2.51 ± 0.19', '166 ± 6', '19.3 ± 1.5']], [9, 9, 9, 8, 8])
    p('The final values are the weighted mean of 200–500 s, with uncertainty set by the larger of the weighted-mean '
      'error and the period-to-period scatter. 100 s is left out: its κ is 3.5σ above the others, and with the shortest '
      'decay length (47 mm) it is the most sensitive to position errors and to the weakest far-sensor signals. Full '
      f'table with every input and source: {link("docs/tables/module_08/lab10_s1_parameter_table.md")}.')
    figure(FIG/'stage6_characteristic_lengths.png',
           'Figure 3 — Characteristic lengths vs period. Curves from the final (κ, ν); points from the fits. The '
           'oscillation lengths 1/q and 1/q′ follow one (κ, ν) at all five periods; the independently fitted mean '
           'length 1/m lies above the curve (Section 5).')

    h('5. Are the results credible?')
    answer('<b>k is credible; h is only an effective upper estimate.</b> k agrees with the accepted 6061-T6 range, is '
           'consistent across 200–500 s, and moves by at most 5 % under every systematic test. h depends on the small '
           'difference q² − q′², which the semi-infinite model inflates, so its true value is probably 12–16 W/(m²·K).')
    p('<b>Checks that support the model.</b> k = 166 ± 6 W/(m·K) lies inside the accepted 150–170 W/(m·K) (MatWeb 167, '
      '−0.2σ); nothing was tuned to obtain it. The transverse Biot number hd/(4k) = 3.7 × 10⁻⁴ ≪ 0.1, so each cross '
      'section is isothermal. Phase steps between neighbouring sensors are 0.4–1.1 rad (< π), so unwrapping is '
      'unambiguous. The base waveform is clean (2nd harmonic 0.5 % at 300 s). With the measured T1 as boundary, the '
      'model reproduces the downstream amplitudes within 1–13 % and phases within 0.03 rad (Figure 4).')
    p('<b>What limits h.</b> (1) Natural convection from a 12.7 mm horizontal cylinder at a mean excess of ≈ 10 K '
      '(Churchill–Chu) plus radiation predicts 6.5–11 W/(m²·K), well below 19.3. (2) The stationary mean profile gives '
      'm = 4.91 ± 0.10 m⁻¹, so m² = 24 m⁻² against ν/κ = 36.5 m⁻² from the wave (4σ apart); the stationary h is 12.8. '
      '(3) Re-fitting the wave with the finite insulated-tip model on all five sensors changes κ by ≤ 5 % but lowers ν '
      'by 20–30 %, to h ≈ 12–16 W/(m²·K): the semi-infinite assumption biases h high. (4) The wave samples mostly the '
      'first ≈ 100 mm next to the warm TEC and heat sink, where side losses are likely larger than average. Smaller '
      'effects (sensor-position scale, a 0.15 °C T3 offset, T∞ ± 0.5 °C, settling window, ρc) are each ≤ 3.5 % and are '
      f'quantified in {link("docs/module_notes/module_08/part2/lab10_stage3_systematics.md")}.')
    figure(FIG/'lab10_residuals_300s.png',
           'Figure 4 — Measured minus modelled temperature at the five rod sensors, 300 s (t = 1200–2700 s). Top: the '
           'downstream offset (+0.6 to +1.5 °C) is the mean-profile mismatch. Bottom: with means removed, 0.09–0.18 °C '
           'RMS with no leftover oscillation; the simultaneous 0.2 °C steps on all channels are electrical.')
    p('<b>What we would do next.</b> Use the finite insulated-tip model as the primary spatial fit for both q, q′ and the '
      'mean, and take one long steady (non-oscillating) run at 40 °C with T∞ measured beside the rod, so that h from the '
      'steady profile and from the wave can be compared with the same model. Fixing the common-mode electrical steps '
      '(shared ground or 5 V reference) would cut the residual scatter.')

    h('Reproducibility and AI assistance')
    p(f'Rerun every result from the raw files with one command, '
      f'<b>/opt/anaconda3/envs/phys39a/bin/python python/analysis/run_analysis.py</b> (about 3 min; identical output, fixed '
      f'random seed), then code/module8/lab10_parameter_table.py and code/module8/lab10_checks.py. Raw data and '
      f'checksums: {link("data/module_08/run_description.md")}. Step-by-step notes: '
      f'{link("docs/module_notes/module_08")}. This document: {link("code/module8/F1/build_f1.py")}.')
    p(f'<b>AI assistance.</b> Claude (Anthropic) was used to write and test analysis, GUI and firmware code, to run '
      f'and monitor the acquisition, and to draft notes and this document from our data; we checked the results and '
      f'are responsible for the interpretation. Record: {link("docs/assessments/ai_assistance_record.md")}.')


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs); self.states = []
    def showPage(self):
        self.states.append(dict(self.__dict__)); self._startPage()
    def save(self):
        count = len(self.states)
        for state in self.states:
            self.__dict__.update(state)
            self.setFont('Helvetica', 6)
            self.drawString(42, 824, 'F1_Chen_Hasan_writeup · final_thermal_transport_analysis.md')
            self.drawRightString(553, 824, '2026-12-01')
            self.drawCentredString(297.5, 23, f'{self._pageNumber} / {count}')
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)


SUPER = str.maketrans('⁻⁰¹²³⁴⁵⁶⁷⁸⁹', '−0123456789')


def pdf_text(text):
    """PDF-only: ℓ as italic l, runs of Unicode superscripts as <super> (both missing from Helvetica)."""
    text = text.replace('ℓ', '<i>l</i>').replace('≪', '&lt;&lt;')
    text = text.replace('ᵢ', '<sub>i</sub>').replace('₀', '<sub>0</sub>')
    return re.sub('[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '<super>' + m.group(0).translate(SUPER) + '</super>', text)


def plain(text):
    text = re.sub(r'<link href="([^"]+)"[^>]*>(.*?)</link>', r'[\2](\1)', text)
    for a, b in (('<br/>', '\n'), ('<b>', '**'), ('</b>', '**'), ('<i>', '*'), ('</i>', '*'),
                 ('<super>', '^'), ('</super>', ''), ('<sub>', '_'), ('</sub>', '')):
        text = text.replace(a, b)
    return text.replace('&gt;', '>').replace('&lt;', '<').replace('&amp;', '&')


def render():
    temp = Path(tempfile.mkdtemp(prefix='phys39-f1-equations-'))
    story, markdown, n = [], [], 0
    for kind, value, extra in blocks:
        if kind == 'answer':
            story.append(Paragraph('<b>Answer.</b> ' + pdf_text(value), STYLES['answer']))
            markdown.append('> **Answer.** ' + plain(value) + '\n')
            continue
        if kind in ('title', 'h', 'sub', 'p'):
            style = STYLES[{'title': 'title', 'h': 'heading', 'sub': 'sub', 'p': 'body'}[kind]]
            if kind == 'h':
                story.append(HRFlowable(width='100%', thickness=.6, color=colors.grey, spaceBefore=3, spaceAfter=6))
            story.append(Paragraph(pdf_text(value), style))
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
            cells = [[Paragraph(pdf_text(xml.escape(str(c))), STYLES['table']) for c in row] for row in [head] + rows]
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
            story.append(KeepTogether([img, Spacer(1, 3), Paragraph(pdf_text(extra), STYLES['caption'])]))
            markdown.append(f'![{plain(extra)}](../figures/module_08/{value.name})\n\n*{plain(extra)}*\n')
        elif kind == 'page':
            story.append(PageBreak())
    OUT.mkdir(parents=True, exist_ok=True)
    pdf, md = OUT/'F1_Chen_Hasan_writeup.pdf', OUT/'final_thermal_transport_analysis.md'
    doc = SimpleDocTemplate(str(pdf), pagesize=(595, 842), leftMargin=42, rightMargin=42, topMargin=40,
                            bottomMargin=40, title='Thermal Conductivity and Heat Loss of an Aluminium Rod from Periodic Heating',
                            author='Kyle Chen, Muhammad Hasan')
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
