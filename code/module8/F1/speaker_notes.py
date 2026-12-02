"""Write the F1 speaker notes into the edited deck, leaving every slide untouched.

    /opt/anaconda3/bin/python code/module8/F1/speaker_notes.py [docs/assessments/F1_Chen_Hasan_slides.pptx]

Replaces only the text of each slide's notes (the notes body placeholder). Refuses to run while the deck is open
in PowerPoint (lock file ~$<name> present), so PowerPoint cannot later save over the new notes.
Each note: the story beat, what to say, what to point at, the bridge to the next slide, and likely questions.
"""
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

DECK = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs/assessments/F1_Chen_Hasan_slides.pptx')

# One entry per slide, in slide order. Lines starting with '# ' are bold headings; '' is a blank line.
NOTES = [
    # 1 Title
    """# KYLE · 0:20 · The question
- We're Kyle and Muhammad. Our question: how well does this aluminium rod conduct heat (k), and how much heat does it lose to the air (h)?
- Our idea: make the temperature at one end go up and down, and watch that wave travel along the rod.
- Point at the picture: this is real data. Each colour is a sensor further from the heated end. The wave gets smaller and arrives later as it moves down the rod.
- How much smaller and how much later is exactly what tells us k and h. That's the whole talk.

# BRIDGE
"To do that, we first needed a temperature wave we could actually trust."
""",
    # 2 Apparatus
    """# KYLE · 1:15 · Part 1 · Building a boundary we control and a rod we can see
- Start with the rod (bottom of the diagram): one end sits on a TEC, which can heat or cool, with a heat sink behind it. The far end is just open to the air; we model it as insulated.
- Five thermistors go along the rod: T1 at x = 0 up to T6 at 201 mm. A sixth sits in the TEC.
- Signal chain, top to bottom: the Python GUI sends the requested temperature and a heartbeat; the Arduino runs the PI loop and reads all six thermistors; the H-bridge sends 12 V either way to heat or cool the TEC.
- Right column: why we trust the numbers. Each reading is averaged 1000 times, the sensors agree to 0.45 °C in a common bath, every record is saved unchanged, and the safety limits cut power on their own.

# POINT AT
The rod with the coloured sensors, then the chain from the GUI down to the TEC.

# BRIDGE
"Hardware isn't enough, though. The TEC also has to follow the wave we ask for."

# IF ASKED
- Why a heartbeat? If the laptop freezes or sleeps, the Arduino turns the TEC off within 2 s. It actually happened during our runs, and the power cut off as designed.
- Why the 2.83 factor? Our TEC cools 2.83× more weakly than it heats, so we scale up cooling commands to make the response symmetric.
""",
    # 3 Control
    """# KYLE · 1:10 · Part 1 · Controlling the boundary
- We ask for 40 ± 16 °C with a 100 s period: the dashed line.
- Left, feedforward: we precompute the power from a steady-state calibration and send it with no measurement. The TEC reaches only 23 % of the swing, about 20 s late. It responds slowly and nothing corrects it.
- Middle, P only: feedback helps, but proportional control needs an error to push heat, so it sags 1.9 °C and reaches 79 %.
- Right, PI: the integral term removes the sag, and raising Kp to 25 cut the lag to 17°. That passes all three criteria, and the same gains worked at 200 and 300 s.
- Bottom line, the key idea: the rod still doesn't feel the setpoint. Heat crosses the TEC-rod joint and 17 mm of rod first, which halves the swing (16 °C at the TEC, 8.7 °C at T1). So our analysis starts from what T1 measures.

# BRIDGE
"So now a known wave enters the rod at T1. What should the rod do with it? That's the model."

# IF ASKED
- Why not use the setpoint as the boundary? The joint shrinks and delays the wave. Starting from the measured T1 takes the controller and the contact out of the analysis.
""",
    # 4 Model: energy balance
    """# KYLE · 1:00 · Part 2 · From physics to an equation
- Take one thin slice of rod, dx. Energy must balance: what the slice stores = heat conducted in − heat conducted out − heat lost from its side.
- Conduction is Fourier's law: heat flows down the temperature gradient, −kA ∂T/∂x. The side loss is convection: h × perimeter × (T − T∞).
- Put them together and divide by ρcA. We get one equation with just two rod numbers: κ, how fast heat spreads, and ν, how fast it leaks out.
- Assumptions (bottom): the rod is thin enough to be one-dimensional (Biot number about 10⁻⁴), the properties are constant, and the tip is treated as insulated.

# POINT AT
The slice: in-arrow, out-arrow, side-loss arrows. Then the boxed equation.

# BRIDGE
"So what does this equation predict when one end goes up and down?"

# IF ASKED
- Why is 1-D fine? The Biot number hd/(4k) is far below 0.1, so each cross-section has a single temperature.
- Why an insulated tip? The end face is about 1 % of the heat-losing surface; in A4 we found a convecting tip changes the result by about 1 %.
""",
    # 5 Model: wave
    """# KYLE · 0:50 · Part 2 · The prediction we will test
- Feed the measured T1 sinusoid in at x = 0. Once it settles, the answer is a wave travelling down the rod whose size shrinks as e^(−qx) and whose timing slips by q′x.
- Plot (the model at 300 s): T6 swings about 15× less than T1 and peaks about 2 minutes later.
- The important part is the red box: q and q′ aren't free. The rod's κ and ν fix them: q² − q′² = ν/κ and 2qq′ = ω/κ.
- So if we measure those two slopes, we get both rod properties.

# HAND-OFF
"So the plan is simple: measure q and q′. Muhammad will show how we did that."

# IF ASKED
- Why does the wave lag? Heat needs time to diffuse, so points further in respond later.
- Why do longer periods reach further? A slow wave gives heat more time to spread before the end reverses.
""",
    # 6 Per-sensor fits
    """# MUHAMMAD · 0:50 · Part 3 · Measuring the wave at each sensor
- We ran five periods: 100, 200, 300, 400 and 500 s.
- Each run starts with a warm-up. We use data only after every channel stops changing from cycle to cycle (within 6× its measured noise), then keep the next 5 cycles.
- For each sensor we fit a mean, a slow drift and one sinusoid. That gives one amplitude, B, and one phase, φ.
- Plot (300 s run): dots are data, lines are fits, and they lie on top of each other. B falls from 8.67 °C at T1 to 0.68 °C at T6, and T6 peaks 2 minutes later, just as the model predicted.

# BRIDGE
"So each run gives five amplitudes and five phases. Next: how they become q and q′."

# IF ASKED
- Why the 6× noise rule? Room air made the rod sensors wobble about 10× more than the electronic noise. A noise-only rule never passed, so we set the limit from the scatter we measured.
- Why the drift term? The rod was still warming slowly, and the drift term keeps that out of B.
""",
    # 7 Spatial fits
    """# MUHAMMAD · 1:00 · Part 3 · Two slopes
- Left: amplitude on a log scale against position gives straight lines. That's the e^(−qx) decay the model predicted, with slope −q.
- Right: phase lag against position is also straight, with slope q′.
- Each colour is one period: short periods (dark) shrink faster and lag more, again as predicted.
- Open circles are sensors near the tip, where the end bends the wave by more than 5 %. We leave them out of the slopes.
- Table: q and q′ for every period. The uncertainties include the ±0.5 mm sensor positions.

# BRIDGE
"That's two slopes per period, and the model already told us how to turn two slopes into two properties."

# IF ASKED
- Why drop sensors? The simple formula assumes nothing reflects from the end. We calculated the tip effect at each sensor and used only those where it was small.
- Is the phase unwrapping ambiguous? No. Neighbouring sensors differ by at most 1.06 rad, well under π.
""",
    # 8 k and h
    """# MUHAMMAD · 1:00 · Part 4 · The payoff
- Follow the arrows: from q, q′ and the drive frequency ω we get κ = ω/(2qq′) and ν = κ(q² − q′²).
- Multiply by the aluminium's density and specific heat: k = κρc, and h = νρc·d/4 (d/4 is the area-to-perimeter ratio).
- Table: k is 159 to 168 at every period from 200 to 500 s. The 100 s run is higher; the next slide explains why.
- Combining 200 to 500 s: k = 166 ± 6 W/(m·K) and h = 19.3 ± 1.5 W/(m²·K). The uncertainties come from Monte Carlo over q, q′, ρ, c and d.

# BRIDGE
"Are these believable? We check k and h separately, and the answers are different."

# IF ASKED
- Where do ρ and c come from? Handbook values for 6061-T6 (MatWeb), with 1 % and 2 % uncertainty.
""",
    # 9 k credible
    """# MUHAMMAD · 0:55 · Part 5 · k passes every check
- 166 ± 6 sits right inside the accepted 6061-T6 range of 150 to 170, and we didn't tune anything to get there.
- It's the same at every period from 200 to 500 s.
- Strongest test (plot): give the model only the measured T1, and it predicts T3 and T6. The dashed lines sit on the data: sizes within 1 to 13 %, timing within 0.03 rad.
- The 1-D assumption holds. The 100 s run is the one outlier: its wave dies out within 47 mm, so half a millimetre of sensor-position error matters most there.

# BRIDGE
"h is a different story."

# IF ASKED
- Why is k robust? κ depends on the product qq′, which barely changes when the tip bends the slopes a little.
""",
    # 10 h limited
    """# MUHAMMAD · 0:55 · Part 5 · The limitation, and why
- The bars: still air plus radiation should give about 6.5 to 11. The steady temperature profile gives 12.8. Our wave value, 19.3, is too high.
- Why (right side): ν uses q² − q′², a small difference of two big numbers, so a few percent of tip effect in the slopes moves h by 20 to 30 %.
- When we refit the wave with the finite-rod model, h drops to 12 to 16 and k barely moves.
- The wave also only samples the warm end near the TEC and heat sink, where losses are probably larger.
- So we report h as an effective upper estimate. We understand where the excess comes from.

# BRIDGE
"So what did we learn, and what would we do next?"
""",
    # 11 Conclusion
    """# MUHAMMAD · 0:25 · Back to the question
- How fast heat spreads: k = 166 ± 6 W/(m·K). Credible, and inside the 6061-T6 range.
- How much leaks out: h is clearly there, but 19.3 is an upper estimate; the finite-rod fit says 12 to 16.
- Next: use the finite-rod model as the main fit, take one steady run with room temperature measured right beside the rod, and fix the 0.2 °C jumps shared by all channels.
- "Thank you, we're happy to take questions." Stop at 10:00.
""",
]


def para(line):
    if not line.strip():
        return '<a:p><a:endParaRPr lang="en-US" dirty="0"/></a:p>'
    bold = line.startswith('# ')
    text = line[2:] if bold else line
    rpr = '<a:rPr lang="en-US" b="1" dirty="0"/>' if bold else '<a:rPr lang="en-US" dirty="0"/>'
    return f'<a:p><a:r>{rpr}<a:t>{escape(text)}</a:t></a:r></a:p>'


def main():
    lock = DECK.with_name('~$' + DECK.name)
    if lock.exists():
        sys.exit(f'{DECK.name} is open in PowerPoint ({lock.name} exists). Save and close it first.')
    z = zipfile.ZipFile(DECK)
    pres = z.read('ppt/presentation.xml').decode()
    rels = z.read('ppt/_rels/presentation.xml.rels').decode()
    rid_target = {}
    for m in re.finditer(r'<Relationship [^>]*>', rels):
        tag = m.group(0)
        rid_target[re.search(r'Id="([^"]+)"', tag).group(1)] = re.search(r'Target="([^"]+)"', tag).group(1)
    order = re.findall(r'<p:sldId [^>]*r:id="([^"]+)"', pres)
    if len(order) != len(NOTES):
        sys.exit(f'deck has {len(order)} slides but {len(NOTES)} notes are written; update NOTES first')
    new = {}
    for rid, note in zip(order, NOTES):
        slide = 'ppt/' + rid_target[rid]
        srels = z.read(slide.replace('slides/', 'slides/_rels/') + '.rels').decode()
        name = 'ppt/notesSlides/' + re.search(r'Target="\.\./notesSlides/(notesSlide\d+\.xml)"', srels).group(1)
        xml = z.read(name).decode()
        body = re.search(r'(<p:sp><p:nvSpPr><p:cNvPr [^>]*/>(?:(?!</p:sp>).)*?<p:ph type="body"(?:(?!</p:sp>).)*?<p:txBody>)'
                         r'((?:(?!</p:sp>).)*?)(</p:txBody></p:sp>)', xml, re.S)
        inner = body.group(2)
        head = re.match(r'(<a:bodyPr[^>]*/>|<a:bodyPr.*?</a:bodyPr>)?\s*(<a:lstStyle/>|<a:lstStyle>.*?</a:lstStyle>)?', inner, re.S).group(0)
        paras = ''.join(para(line) for line in note.strip('\n').split('\n'))
        new[name] = xml[:body.start(2)] + head + paras + xml[body.end(2):]
    tmp = DECK.with_suffix('.tmp.pptx')
    with zipfile.ZipFile(DECK) as src, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = new[item.filename].encode() if item.filename in new else src.read(item.filename)
            dst.writestr(item, data)
    tmp.replace(DECK)
    print(f'wrote notes for {len(new)} slides into {DECK}')


if __name__ == '__main__':
    main()
