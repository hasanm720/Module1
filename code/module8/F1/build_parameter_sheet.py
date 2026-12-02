"""Build the F1 parameter sheet: a handout that goes with the slides and explains every symbol.

    /opt/anaconda3/envs/phys39a/bin/python code/module8/F1/build_parameter_sheet.py

Writes docs/assessments/F1_Chen_Hasan_parameter_sheet.md and .pdf. Numbers are the same as the slides and the
write-up (lab-10 Stage 1 parameter table, frozen commit 82fafd4). No hardware I/O.
"""
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'docs/assessments/F1_Chen_Hasan_parameter_sheet'
TITLE = 'Parameter sheet: heat flow in an aluminium rod from a temperature wave'
BYLINE = 'Kyle Chen · Muhammad Hasan · PHYS 39a Module 8 (F1) · companion to the slides · data and code at commit 82fafd4'

BIG_PICTURE = [
    ('Question', 'How easily does heat flow along a 6061-T6 aluminium rod (conductivity <b>k</b>), and how fast '
                 'does it leak out of the rod\'s sides into the room (heat-transfer coefficient <b>h</b>)?'),
    ('Drive', 'A thermoelectric heater/cooler (TEC) on one end is held by PI feedback at 40 ± 16 °C, swinging '
              'sinusoidally with period τ (100–500 s).'),
    ('Observe', 'Five thermistors along the rod see the same wave, but it gets <b>smaller</b> (amplitude B) and '
                '<b>later</b> (phase φ) the farther it travels.'),
    ('Model', 'Energy conservation plus Fourier\'s law give a heat equation with side loss. Its wave solution '
              'shrinks as e<super>−qx</super> and lags by q′x.'),
    ('Measure', 'Plot ln B and the phase lag against position x. Both are straight lines; their slopes are q and q′.'),
    ('Result', 'q and q′ give κ and ν, then k and h: <b>k = 166 ± 6 W/(m·K)</b> (inside the 150–170 range for '
               '6061-T6) and <b>h = 19.3 ± 1.5 W/(m²·K)</b> (an upper estimate; a finite-rod fit gives 12–16).'),
]

CHAIN = 'period τ  →  ω = 2π/τ   ·   sensor fits  →  B, φ  →  slopes q, q′  →  κ, ν  →  k = κρc,  h = νρc·d/4'

# (symbol, name, what it means, value, unit)
SECTIONS = [
    ('1. The rod and the room', [
        ('x', 'position', 'distance along the rod, measured from sensor T1 (x = 0, next to the TEC)',
         'T1 0, T2 50.3, T3 101.0, T4 150.3, T6 201.0 (± 0.5)', 'mm'),
        ('L', 'rod length used', 'from T1 to the free tip; the tip is modelled as insulated', '283.2 ± 2', 'mm'),
        ('d', 'diameter', 'rod diameter (calipers)', '12.705 ± 0.025', 'mm'),
        ('A', 'cross-section', 'area heat flows through along the rod, πd²/4', '1.268 × 10⁻⁴', 'm²'),
        ('P', 'perimeter', 'distance round the rod, πd; side loss happens over P per unit length', '0.0399', 'm'),
        ('ρ', 'density', 'mass per volume of 6061-T6 (MatWeb)', '2700 ± 27', 'kg/m³'),
        ('c', 'specific heat', 'energy to warm 1 kg by 1 K (MatWeb)', '896 ± 18', 'J/(kg·K)'),
        ('T∞', 'room temperature', 'the air the rod loses heat to', '23.25 ± 0.25', '°C'),
    ]),
    ('2. Temperatures and the wave', [
        ('T(x, t)', 'rod temperature', 'temperature at position x and time t', '—', '°C'),
        ('θ', 'temperature rise', 'θ = T − T∞, how far above room the rod is', '—', 'K'),
        ('T_set', 'setpoint', 'what the TEC is told to follow: 40 + 16 sin ωt', '40 ± 16', '°C'),
        ('τ', 'period', 'time for one full heating-cooling cycle', '100, 200, 300, 400, 500', 's'),
        ('ω', 'angular frequency', 'ω = 2π/τ; how fast the wave cycles', '0.0628 (100 s) … 0.0126 (500 s)', 'rad/s'),
        ('a, d', 'fit mean and drift', 'each sensor is fitted with T = a + d·t + B cos(ωt + φ); a is the '
         'average, d·t a slow drift (this d is not the diameter)', 'per sensor', '°C, °C/s'),
        ('B', 'amplitude', 'half the peak-to-peak swing at one sensor', '300 s: 8.67 (T1) → 0.68 (T6)', '°C'),
        ('φ', 'phase', 'where in the cycle a sensor peaks; a bigger lag means it peaks later', '300 s: T6 peaks '
         '≈ 119 s after T1', 'rad'),
        ('a₀, B₀, φ₀', 'boundary values', 'mean, amplitude and phase measured at T1; they drive the model', '—',
         '°C, °C, rad'),
    ]),
    ('3. Wave numbers from the slopes', [
        ('q', 'decay rate', 'B falls as e^(−qx): slope of ln B against x (sign flipped)', '300 s: 13.09 ± 0.10', '1/m'),
        ('q′', 'phase rate', 'the lag grows as q′x: slope of phase lag against x', '300 s: 11.77 ± 0.15', '1/m'),
        ('1/q', 'decay length', 'distance over which the swing drops to 37 %', '47 (100 s) … 95 (500 s)', 'mm'),
        ('q′x/ω', 'travel time', 'how long the peak takes to reach position x', '≈ 2 min to T6 at 300 s', 's'),
        ('m', 'mean-profile rate', 'm = √(ν/κ); sets how the average temperature falls along the rod, '
         'cosh[m(L − x)]/cosh(mL)', '6.0 (1/m = 166 mm)', '1/m'),
    ]),
    ('4. What we solve for', [
        ('κ', 'thermal diffusivity', 'κ = k/(ρc) = ω/(2qq′); how fast a temperature change spreads along the rod',
         '(6.88 ± 0.18) × 10⁻⁵', 'm²/s'),
        ('ν', 'side-loss rate', 'ν = hP/(ρcA) = 4h/(ρcd) = κ(q² − q′²); fraction of excess heat lost per second '
         'through the sides', '(2.51 ± 0.19) × 10⁻³', '1/s'),
        ('k', 'thermal conductivity', 'k = κρc; heat flow per unit area per unit temperature gradient (Fourier: '
         'heat flow = −kA ∂T/∂x)', '166 ± 6', 'W/(m·K)'),
        ('h', 'heat-transfer coefficient', 'h = νρc·d/4; heat lost through the surface per unit area per kelvin '
         'above room (air convection plus radiation)', '19.3 ± 1.5 (upper estimate)', 'W/(m²·K)'),
        ('Bi', 'Biot number', 'hd/(4k): surface loss compared with conduction across the rod; ≪ 0.1 means each '
         'slice is one temperature, so a 1-D model is fine', '3.7 × 10⁻⁴', '—'),
    ]),
    ('5. The instrument and the controller', [
        ('u', 'PWM command', 'drive sent to the H-bridge; + heats (D9), − cools (D10)', '−255 … +255', 'PWM counts'),
        ('e', 'tracking error', 'e = T_set − T_TEC, what the controller tries to drive to zero', '—', '°C'),
        ('K_p', 'proportional gain', 'PWM added per degree of error', '25', 'PWM/°C'),
        ('K_i', 'integral gain', 'PWM added per degree-second of accumulated error; removes the steady offset '
         'that P alone leaves', '0.5', 'PWM/(°C·s)'),
        ('r', 'cooling multiplier', 'cooling is weaker than heating, so negative commands are scaled by '
         'r = χ_h/χ_c', '2.83', '—'),
        ('χ_h, χ_c', 'TEC gains', 'steady temperature rise per PWM count when heating / cooling', '0.531 / 0.188',
         '°C/PWM'),
        ('—', 'safety limits', 'output 0 at start-up; TEC cut-off; rod-base stop; heartbeat timeout',
         '60 °C; 56 °C; 2 s', ''),
    ]),
]

EQUATIONS = [
    ('Rod equation (per unit length)', 'ρcA ∂T/∂t = kA ∂²T/∂x² − hP (T − T∞)',
     'stored heat = heat conducted in − heat conducted out − heat lost through the sides'),
    ('Heat equation with side loss', '∂θ/∂t = κ ∂²θ/∂x² − νθ', 'the same, divided by ρcA, with θ = T − T∞'),
    ('Settled wave', 'θ = B₀ e^(−qx) cos(ωt − q′x + φ₀)', 'the swing shrinks as e^(−qx) and arrives later by q′x'),
    ('Wave numbers', 'q + iq′ = √((ν + iω)/κ)', 'which gives q² − q′² = ν/κ and 2qq′ = ω/κ'),
    ('Solve', 'κ = ω/(2qq′),   ν = κ(q² − q′²)', 'two measured slopes give the two unknowns'),
    ('Convert', 'k = κρc,   h = νρc·d/4', 'material properties turn κ and ν into k and h'),
]

NOTES = [
    'Final κ, ν, k and h are weighted means of the 200–500 s runs. The 100 s run is listed but left out: its κ '
    'is 3.5σ above the others (shortest decay length, most sensitive to sensor position).',
    'Uncertainties: slope standard errors plus ± 0.5 mm sensor positions, carried through by Monte Carlo '
    '(200 000 draws) with ρ (1 %) and c (2 %).',
    'Why h is an upper estimate: ν comes from a small difference of two big numbers (q² − q′²), so a 3–4 % tip '
    'correction to the slopes moves h by 20–30 %. A finite insulated-tip fit gives 12–16 W/(m²·K); expected '
    'natural convection plus radiation is 6.5–11.',
]

INK, MUTED, RED, PALE = '#1F2A33', '#5C6B73', '#C0392B', '#EEF2F5'
S = {
    'title': ParagraphStyle('t', fontName='Helvetica-Bold', fontSize=15, leading=19, textColor=INK, spaceAfter=3),
    'by': ParagraphStyle('b', fontName='Helvetica', fontSize=8.5, leading=11, textColor=MUTED, spaceAfter=10),
    'h': ParagraphStyle('h', fontName='Helvetica-Bold', fontSize=11, leading=14, textColor=RED, spaceBefore=6,
                        spaceAfter=4),
    'cell': ParagraphStyle('c', fontName='Helvetica', fontSize=8.2, leading=10, textColor=INK),
    'sym': ParagraphStyle('s', fontName='Helvetica-Bold', fontSize=9, leading=11, textColor=INK),
    'head': ParagraphStyle('hd', fontName='Helvetica-Bold', fontSize=8.3, leading=10.6, textColor='white'),
    'chain': ParagraphStyle('ch', fontName='Helvetica-Bold', fontSize=9, leading=12, textColor=INK, alignment=1,
                            backColor=PALE, borderPadding=6, spaceBefore=6, spaceAfter=6),
    'note': ParagraphStyle('n', fontName='Helvetica', fontSize=8.3, leading=11, textColor=INK, leftIndent=8,
                           bulletIndent=0, spaceAfter=2),
}
WIDTH = 540

SUPER = str.maketrans('⁻⁰¹²³⁴⁵⁶⁷⁸⁹', '-0123456789')


def pdf(text):
    """Helvetica lacks Unicode super/subscripts: draw them with <super>/<sub>; the e^(...) notation too."""
    text = re.sub(r'e\^\((.*?)\)', r'e<super>\1</super>', text)
    text = re.sub(r'([A-Za-zχ])_(\w+)', r'\1<sub>\2</sub>', text)
    text = text.replace('₀', '<sub>0</sub>').replace('≪', '&lt;&lt;')
    return re.sub('[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '<super>' + m.group(0).translate(SUPER) + '</super>', text)


def md(text):
    return re.sub(r'</?b>', '**', text).replace('<super>', '^').replace('</super>', '')


def grid(rows, widths, head):
    t = Table(rows, colWidths=[w*WIDTH/sum(widths) for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), INK), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), ['white', PALE]),
        ('LINEBELOW', (0, -1), (-1, -1), 0.6, RED),
        ('TOPPADDING', (0, 0), (-1, -1), 2.2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2),
        ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    return t


def build():
    story = [Paragraph(TITLE, S['title']), Paragraph(BYLINE, S['by']), Paragraph('The big picture', S['h'])]
    lines = [f'# {TITLE}', '', f'*{BYLINE}*', '', '## The big picture', '']
    rows = [[Paragraph(f'<b>{k}</b>', S['cell']), Paragraph(pdf(v), S['cell'])] for k, v in BIG_PICTURE]
    t = Table(rows, colWidths=[62, WIDTH - 62])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LINEBELOW', (0, 0), (-1, -2), 0.3, '#D5DCE1'),
                           ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                           ('LEFTPADDING', (0, 0), (-1, -1), 2)]))
    story += [t, Paragraph(CHAIN, S['chain'])]
    lines += [f'- **{k}:** {md(v)}' for k, v in BIG_PICTURE] + ['', f'**Chain:** {CHAIN}', '']

    head = ['Symbol', 'Name', 'What it means', 'Value (this experiment)', 'Unit']
    for name, items in SECTIONS:
        rows = [[Paragraph(h, S['head']) for h in head]]
        rows += [[Paragraph(pdf(sym), S['sym']), Paragraph(nm, S['cell']), Paragraph(pdf(mean), S['cell']),
                  Paragraph(pdf(val), S['cell']), Paragraph(pdf(unit), S['cell'])]
                 for sym, nm, mean, val, unit in items]
        story.append(KeepTogether([Paragraph(name, S['h']), grid(rows, [0.9, 1.4, 4.2, 2.3, 1.0], head)]))
        lines += [f'## {name}', '', '| ' + ' | '.join(head) + ' |', '|' + '---|'*len(head)]
        lines += [f'| {sym} | {nm} | {mean} | {val} | {unit} |' for sym, nm, mean, val, unit in items] + ['']

    rows = [[Paragraph(h, S['head']) for h in ('Step', 'Equation', 'In words')]]
    rows += [[Paragraph(a, S['cell']), Paragraph(pdf(b), S['sym']), Paragraph(pdf(c), S['cell'])]
             for a, b, c in EQUATIONS]
    story.append(KeepTogether([Paragraph('6. The equations, in order', S['h']), grid(rows, [2.0, 3.6, 4.2], None)]))
    lines += ['## 6. The equations, in order', '', '| Step | Equation | In words |', '|---|---|---|']
    lines += [f'| {a} | {b} | {c} |' for a, b, c in EQUATIONS] + ['']

    story.append(KeepTogether([Paragraph('Notes', S['h'])] +
                              [Paragraph(pdf(n), S['note'], bulletText='•') for n in NOTES]))
    lines += ['## Notes', ''] + [f'- {n}' for n in NOTES] + ['']

    OUT.with_suffix('.md').write_text('\n'.join(lines))
    SimpleDocTemplate(str(OUT.with_suffix('.pdf')), pagesize=(612, 792), leftMargin=36, rightMargin=36,
                      topMargin=34, bottomMargin=34, title='F1 parameter sheet',
                      author='Kyle Chen, Muhammad Hasan').build(story)
    print(OUT.with_suffix('.pdf'))


if __name__ == '__main__':
    build()
