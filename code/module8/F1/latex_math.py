"""Replace the typed math on F1 slides 4, 5 and 8 with LaTeX-typeset equations.

    /opt/anaconda3/envs/phys39a/bin/python code/module8/F1/latex_math.py [deck.pptx] [--out new.pptx]

No TeX is installed, so the equations are typeset by matplotlib's mathtext with the Computer Modern
(LaTeX) fonts. Each one is saved as an SVG (sharp at any size) with a PNG fallback and placed on the
slide as a picture whose alt text is the LaTeX source.

Works on the team's edited deck: only the listed text boxes change, and only if they still hold the
text they had when this script was written (an edited box is skipped with a warning). Running it again
replaces the equation pictures it made before. Refuses to run while PowerPoint has the deck open.
"""
import argparse
import io
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[3]
DECK = REPO/'docs/assessments/F1_Chen_Hasan_slides.pptx'
EMU = 914400                     # per inch
INK, RED = '#1F2A33', '#C0392B'  # theme tx1 and accent1

plt.rcParams.update({'mathtext.fontset': 'cm', 'font.family': 'serif', 'svg.fonttype': 'path'})

# One equation: key, LaTeX, size (pt), colour, x (in), y (in), anchor.
# anchor 'lt' = (x, y) is the top-left corner; 'ct' = top-centre; 'cc' = centre; 'lc' = left, middle.
def eq(key, tex, size, x, y, anchor='lt', color=INK):
    return dict(key=key, tex=tex, size=size, x=x, y=y, anchor=anchor, color=color)

# For each slide: text-box edits, then the equations to place.
#   'match'  : text the box must still contain, else it is skipped
#   'drop'   : paragraph numbers (0-based) to delete
#   'clear'  : True -> keep one empty paragraph (the box keeps its fill and place)
#   'runs'   : {paragraph: number of leading runs to keep}
#   'box'    : new (x, y, w, h) in inches;  'algn' / 'anchor' : new alignment
#   'marL'   : {paragraph: left margin in inches};  'lnPts' : {paragraph: exact line height in pt}
SLIDES = {
    4: dict(boxes={
        'Text 24': dict(match='side loss', runs={0: 1}, box=(1.0, 1.75, 2.3, 0.4), algn='r'),
        'Text 25': dict(match='heat in', drop=[1]),
        'Text 26': dict(match='heat out', drop=[1]),
        'Text 27': dict(match='stored', runs={0: 1}, box=(1.0, 4.6, 2.15, 0.4), algn='r'),
        'Text 29': dict(match="Fourier's law", drop=[1]),
        'Text 32': dict(match='∂θ/∂t', clear=True),
        'Text 33': dict(match='thermal diffusivity', drop_bold=True, marL={0: 1.75, 1: 1.75},
                        lnPts={0: 40, 1: 40}),
    }, eqs=[
        eq('s4_side_loss', r'$hP\,dx\,(T - T_\infty)$', 15, 3.38, 1.95, 'lc'),
        eq('s4_heat_in', r'$-kA\,\left.\dfrac{\partial T}{\partial x}\right|_{x}$', 14, 1.9, 4.07, 'ct'),
        eq('s4_heat_out', r'$-kA\,\left.\dfrac{\partial T}{\partial x}\right|_{x+dx}$', 14, 5.05, 4.07, 'ct'),
        eq('s4_stored', r'$\rho c A\,dx\,\dfrac{\partial T}{\partial t}$', 15, 3.23, 4.8, 'lc'),
        eq('s4_rod_equation', r'$\rho c A\,\dfrac{\partial T}{\partial t} = kA\,\dfrac{\partial^2 T}{\partial x^2}'
                              r' - hP\,(T - T_\infty)$', 20, 6.75, 2.02),
        eq('s4_heat_equation', r'$\dfrac{\partial \theta}{\partial t} = \kappa\,\dfrac{\partial^2 \theta}'
                               r'{\partial x^2} - \nu\,\theta$', 25, 9.775, 3.775, 'cc'),
        eq('s4_kappa', r'$\kappa = \dfrac{k}{\rho c}$', 17, 6.75, 4.73, 'lc'),
        eq('s4_nu', r'$\nu = \dfrac{hP}{\rho c A} = \dfrac{4h}{\rho c\,d}$', 17, 6.75, 5.29, 'lc'),
    ]),
    5: dict(boxes={
        'Text 17': dict(match='Boundary', drop=[1]),
        'Text 18': dict(match='Settled solution', drop=[1, 2], box=(0.6, 2.45, 5.6, 0.3)),
        'Text 19': dict(match='finite-rod profile', drop=[1], box=(0.6, 3.92, 5.6, 0.3)),
        'Text 21': dict(match='Measure the two slopes', drop=[0], anchor='b', box=(0.8, 5.0, 5.2, 1.18)),
    }, eqs=[
        eq('s5_boundary', r'$T(0,t) = a_0 + B_0\,\cos(\omega t + \varphi_0)$', 19, 0.6, 1.93),
        eq('s5_wave', r'$B_0\,e^{-qx}\,\cos(\omega t - q^{\prime}x + \varphi_0)$', 19, 0.6, 2.76),
        eq('s5_q', r'$\mathrm{with}\quad q + i\,q^{\prime} = \sqrt{\dfrac{\nu + i\omega}{\kappa}}$', 18, 0.6, 3.14),
        eq('s5_mean', r'$\dfrac{\cosh[m(L - x)]}{\cosh(mL)},\qquad m^2 = \dfrac{\nu}{\kappa}$', 16, 0.6, 4.2),
        eq('s5_key', r'$q^2 - q^{\prime 2} = \dfrac{\nu}{\kappa}\qquad\mathrm{and}\qquad 2\,q\,q^{\prime}'
                     r' = \dfrac{\omega}{\kappa}$', 21, 0.8, 5.13, color=RED),
    ]),
    8: dict(boxes={
        'Text 18': dict(match='measured', drop=[1, 2], anchor='t', box=(0.68, 2.78, 2.14, 0.3)),
        'Text 20': dict(match='κ = ω', clear=True),
        'Text 22': dict(match='ν = κ', clear=True),
        'Text 24': dict(match='k = κρc', clear=True),
        'Text 26': dict(match='h = νρc', clear=True),
    }, eqs=[
        eq('s8_q', r'$q,\ q^{\prime}$', 22, 1.75, 3.12, 'ct'),
        eq('s8_omega', r'$\omega = 2\pi/\tau$', 19, 1.75, 3.55, 'ct'),
        eq('s8_kappa', r'$\kappa = \dfrac{\omega}{2\,q\,q^{\prime}}$', 20, 4.725, 2.225, 'cc'),
        eq('s8_nu', r'$\nu = \kappa\,(q^2 - q^{\prime 2})$', 20, 4.725, 4.325, 'cc'),
        eq('s8_k', r'$k = \kappa\rho c$', 22, 7.325, 2.225, 'cc', RED),
        eq('s8_h', r'$h = \dfrac{\nu\rho c\,d}{4}$', 22, 7.325, 4.325, 'cc', RED),
    ]),
}

SVG_EXT = '{96DAC541-7B7A-43D3-8B79-37D633B846F1}'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
IMG_REL = R_NS + '/image'


def render(e):
    """Typeset one equation; return (svg bytes, png bytes, width in, height in)."""
    fig = plt.figure(figsize=(0.01, 0.01), dpi=72)
    fig.text(0, 0, e['tex'], fontsize=e['size'], color=e['color'])
    out = {}
    for fmt, dpi in (('svg', 72), ('png', 600)):
        buf = io.BytesIO()
        fig.savefig(buf, format=fmt, dpi=dpi, transparent=True, bbox_inches='tight', pad_inches=0.02)
        out[fmt] = buf.getvalue()
    plt.close(fig)
    svg = out['svg'].decode()
    w = float(re.search(r'width="([\d.]+)pt"', svg).group(1))/72
    h = float(re.search(r'height="([\d.]+)pt"', svg).group(1))/72
    return out['svg'], out['png'], w, h


def place(e, w, h):
    x, y = e['x'], e['y']
    if e['anchor'][0] == 'c':
        x -= w/2
    if e['anchor'][1] == 'c':
        y -= h/2
    return x, y


def paragraphs(sp):
    return re.findall(r'<a:p>.*?</a:p>', sp, re.S)


def edit_box(sp, ed):
    body_paras = paragraphs(sp)
    paras = list(body_paras)
    if ed.get('clear'):
        p = paras[0]
        paras = [re.sub(r'<a:r>.*?</a:r>', '', p, flags=re.S)]
    for i, n in ed.get('runs', {}).items():
        runs = re.findall(r'<a:r>.*?</a:r>', paras[i], re.S)
        keep = runs[:n]
        keep[-1] = keep[-1].replace('<a:t>side loss  </a:t>', '<a:t>side loss</a:t>').replace(
            '<a:t>stored  </a:t>', '<a:t>stored</a:t>')
        head = paras[i].split('<a:r>', 1)[0]
        tail = paras[i][paras[i].rfind('</a:r>') + len('</a:r>'):]
        paras[i] = head + ''.join(keep) + tail
    if ed.get('drop_bold'):
        paras = [re.sub(r'<a:r><a:rPr[^>]*b="1".*?</a:r>', '', p, flags=re.S) for p in paras]
        paras = [p.replace('<a:t>   ', '<a:t>') for p in paras]
    for i, inches in ed.get('marL', {}).items():
        paras[i] = re.sub(r'marL="\d+"', f'marL="{int(inches*EMU)}"', paras[i], count=1)
    for i, pts in ed.get('lnPts', {}).items():
        paras[i] = re.sub(r'(<a:pPr[^>]*>)', rf'\1<a:lnSpc><a:spcPts val="{pts*100}"/></a:lnSpc>', paras[i], count=1)
        paras[i] = re.sub(r'<a:spcAft>.*?</a:spcAft>', '', paras[i], flags=re.S)
    for i in sorted(ed.get('drop', []), reverse=True):
        del paras[i]
    if ed.get('algn'):
        paras = [re.sub(r'algn="\w+"', f'algn="{ed["algn"]}"', p) for p in paras]
    start = sp.index(body_paras[0])
    end = sp.rindex(body_paras[-1]) + len(body_paras[-1])
    sp = sp[:start] + ''.join(paras) + sp[end:]
    if ed.get('anchor'):
        sp = re.sub(r'anchor="\w+"', f'anchor="{ed["anchor"]}"', sp, count=1)
    if ed.get('box'):
        x, y, w, h = (int(v*EMU) for v in ed['box'])
        sp = re.sub(r'<a:off x="\d+" y="\d+"/><a:ext cx="\d+" cy="\d+"/>',
                    f'<a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/>', sp, count=1)
    return sp


def pic_xml(sid, e, rid_png, rid_svg, x, y, w, h):
    tex = e['tex'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
    return (f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="LaTeX {e["key"]}" descr="{tex}"/>'
            f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid_png}"><a:extLst><a:ext uri="{SVG_EXT}">'
            f'<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" '
            f'r:embed="{rid_svg}"/></a:ext></a:extLst></a:blip><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{int(x*EMU)}" y="{int(y*EMU)}"/><a:ext cx="{int(w*EMU)}" cy="{int(h*EMU)}"/>'
            f'</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')


def slide_paths(files):
    """slide number in show order -> part name, from presentation.xml and its rels."""
    pres = files['ppt/presentation.xml'].decode()
    rels = files['ppt/_rels/presentation.xml.rels'].decode()
    target = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', rels))
    target.update({k: v for v, k in re.findall(r'Target="([^"]+)"[^>]*Id="(rId\d+)"', rels)})
    ids = re.findall(r'<p:sldId [^>]*r:id="(rId\d+)"', pres)
    return {n: 'ppt/' + target[r].lstrip('/').replace('ppt/', '') for n, r in enumerate(ids, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('deck', nargs='?', default=str(DECK))
    ap.add_argument('--out', help='write here instead of editing the deck in place')
    a = ap.parse_args()
    deck = Path(a.deck)
    lock = deck.with_name('~$' + deck.name)
    if lock.exists() and not a.out:
        sys.exit(f'{deck.name} is open in PowerPoint ({lock.name} exists). Save and close it first.')

    with zipfile.ZipFile(deck) as z:
        order = z.namelist()
        files = {n: z.read(n) for n in order}
    paths = slide_paths(files)
    ctypes = files['[Content_Types].xml'].decode()
    if 'Extension="svg"' not in ctypes:
        ctypes = ctypes.replace('<Default Extension="png"', '<Default Extension="svg" ContentType="image/svg+xml"/>'
                                '<Default Extension="png"', 1)
    files['[Content_Types].xml'] = ctypes.encode()

    for num, spec in SLIDES.items():
        part = paths[num]
        rel_part = part.replace('slides/', 'slides/_rels/') + '.rels'
        xml = files[part].decode()
        rels = files[rel_part].decode()

        # Remove equation pictures from an earlier run of this script, and their media.
        for old in re.findall(r'<p:pic><p:nvPicPr><p:cNvPr id="\d+" name="LaTeX [^"]*".*?</p:pic>', xml, re.S):
            for rid in re.findall(r'r:embed="(rId\d+)"', old):
                m = re.search(rf'<Relationship Id="{rid}"[^>]*Target="\.\./media/([^"]+)"/>', rels)
                if m:
                    files.pop('ppt/media/' + m.group(1), None)
                    rels = rels.replace(m.group(0), '')
            xml = xml.replace(old, '')

        for name, ed in spec['boxes'].items():
            m = re.search(rf'<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="{name}"/>.*?</p:sp>', xml, re.S)
            text = ''.join(re.findall(r'<a:t>([^<]*)</a:t>', m.group(0))) if m else ''
            if not m or ed['match'] not in text:
                print(f'  slide {num} {name}: not found or already converted, left as is')
                continue
            xml = xml.replace(m.group(0), edit_box(m.group(0), ed))

        next_id = max(int(i) for i in re.findall(r'<p:cNvPr id="(\d+)"', xml)) + 1
        next_rid = max(int(i) for i in re.findall(r'Id="rId(\d+)"', rels)) + 1
        pics = []
        for e in spec['eqs']:
            svg, png, w, h = render(e)
            x, y = place(e, w, h)
            rid_png, rid_svg = f'rId{next_rid}', f'rId{next_rid + 1}'
            next_rid += 2
            for rid, ext, data in ((rid_png, 'png', png), (rid_svg, 'svg', svg)):
                files[f'ppt/media/latex_{e["key"]}.{ext}'] = data
                rels = rels.replace('</Relationships>', f'<Relationship Id="{rid}" Type="{IMG_REL}" '
                                    f'Target="../media/latex_{e["key"]}.{ext}"/></Relationships>')
            pics.append(pic_xml(next_id, e, rid_png, rid_svg, x, y, w, h))
            next_id += 1
            print(f'  slide {num} {e["key"]}: {w:.2f} x {h:.2f} in at ({x:.2f}, {y:.2f})')
        xml = xml.replace('</p:spTree>', ''.join(pics) + '</p:spTree>')
        files[part] = xml.encode()
        files[rel_part] = rels.encode()

    out = Path(a.out) if a.out else deck
    with tempfile.NamedTemporaryFile(suffix='.pptx', delete=False, dir=out.parent) as tmp:
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
            names = [n for n in order if n in files] + [n for n in files if n not in order]
            for n in names:
                z.writestr(n, files[n])
    shutil.move(tmp.name, out)
    print(f'wrote {out}')


if __name__ == '__main__':
    main()
