"""Turn the 1-5 story tracker (top right of slides 2-10) into little dinosaurs.

    /opt/anaconda3/envs/phys39a/bin/python code/module8/F1/dino_tracker.py [deck.pptx] [--out new.pptx]

The numbered circles become dinosaurs standing on the track line: grey for the other parts, in colour (and a
little bigger) for the part the slide belongs to. Which part is current is read from the old circle's fill
(accent1 = current). The labels under them stay. Running it again re-places the dinosaurs.
Refuses to edit the deck in place while PowerPoint has it open.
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
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Circle, Polygon

REPO = Path(__file__).resolve().parents[3]
DECK = REPO/'docs/assessments/F1_Chen_Hasan_slides.pptx'
EMU = 914400
GREY = dict(body='#BCC5CC', belly=None, plates='#A5B0B8')
COLOUR = dict(body='#2E8B57', belly='#8FD19E', plates='#E66101')
W, H = 0.44, 0.25          # dinosaur size in inches (current one is scaled by BIG)
BIG = 1.2
GROUND = 0.70              # feet and track line sit at this height (in)
XLIM, YLIM = (-2, 102), (4, 63)


def draw(body, belly, plates):
    """One dinosaur, facing right, as (svg bytes, png bytes)."""
    fig = plt.figure(figsize=(1.0, 0.66))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(*XLIM); ax.set_ylim(*YLIM); ax.axis('off')
    for x, y, s in [(22, 38, 7), (33, 44, 9), (45, 48, 10), (57, 48, 9), (67, 46, 7)]:     # back plates
        ax.add_patch(Polygon([(x - .6*s, y - 4), (x, y + s), (x + .6*s, y - 4)], fc=plates, ec='none'))
    C, L = MPath.CURVE4, MPath.LINETO
    pts = [((0, 26), MPath.MOVETO),
           ((12, 30), C), ((22, 40), C), ((38, 44), C),      # tail -> back
           ((52, 48), C), ((64, 48), C), ((72, 44), C),      # back -> neck
           ((76, 50), C), ((78, 58), C), ((84, 60), C),      # neck -> head
           ((92, 62), C), ((100, 58), C), ((100, 52), C),    # head -> snout
           ((100, 47), C), ((94, 45), C), ((86, 46), C),     # jaw
           ((82, 46), C), ((80, 40), C), ((78, 34), C),      # throat -> chest
           ((77, 28), C), ((74, 22), C), ((72, 20), C),      # chest
           ((72, 6), L), ((64, 6), L), ((64, 18), L),        # front leg
           ((46, 18), L), ((46, 6), L), ((38, 6), L), ((38, 18), L),   # back leg
           ((30, 20), C), ((16, 22), C), ((0, 26), C)]       # tail underside
    ax.add_patch(PathPatch(MPath([p for p, _ in pts], [c for _, c in pts]), fc=body, ec='none'))
    ax.add_patch(Polygon([(73, 32), (83, 29), (82, 26), (74, 28)], fc=body, ec='none'))   # little arm
    if belly:
        ax.add_patch(PathPatch(MPath([(48, 20), (58, 30), (70, 30), (74, 22), (66, 20)], [1, C, C, C, L]),
                               fc=belly, ec='none'))
    ax.add_patch(Circle((89, 55), 2.6, fc='white', ec='none'))
    ax.add_patch(Circle((89.8, 55), 1.3, fc='#1F2A33', ec='none'))
    out = {}
    for fmt in ('svg', 'png'):
        buf = io.BytesIO(); fig.savefig(buf, format=fmt, transparent=True, dpi=400); out[fmt] = buf.getvalue()
    plt.close(fig)
    return out['svg'], out['png']


def pic(sid, name, rid_png, rid_svg, x, y, w, h):
    return (f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="{name}" descr="dinosaur story marker"/>'
            f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid_png}"><a:extLst><a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}">'
            f'<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" '
            f'r:embed="{rid_svg}"/></a:ext></a:extLst></a:blip><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{int(x*EMU)}" y="{int(y*EMU)}"/><a:ext cx="{int(w*EMU)}" cy="{int(h*EMU)}"/>'
            f'</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('deck', nargs='?', default=str(DECK))
    ap.add_argument('--out')
    a = ap.parse_args()
    deck = Path(a.deck)
    if deck.with_name('~$' + deck.name).exists() and not a.out:
        sys.exit(f'{deck.name} is open in PowerPoint. Save and close it first.')
    with zipfile.ZipFile(deck) as z:
        order = z.namelist(); files = {n: z.read(n) for n in order}

    grey_svg, grey_png = draw(**GREY)
    col_svg, col_png = draw(**COLOUR)
    files.update({'ppt/media/dino_grey.svg': grey_svg, 'ppt/media/dino_grey.png': grey_png,
                  'ppt/media/dino_colour.svg': col_svg, 'ppt/media/dino_colour.png': col_png})
    ct = files['[Content_Types].xml'].decode()
    if 'Extension="svg"' not in ct:
        ct = ct.replace('<Default Extension="png"', '<Default Extension="svg" ContentType="image/svg+xml"/>'
                        '<Default Extension="png"', 1)
    files['[Content_Types].xml'] = ct.encode()
    feet = (6 - YLIM[0])/(YLIM[1] - YLIM[0])     # fraction of image height below the feet

    for part in sorted(n for n in files if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)):
        xml = files[part].decode()
        if 'name="story step 1"' not in xml and 'name="story dino 1"' not in xml:
            continue
        rel_part = part.replace('slides/', 'slides/_rels/') + '.rels'
        rels = files[rel_part].decode()

        # Find each step's centre and whether it is the current one (old circle or earlier dinosaur).
        steps = {}
        for sp in re.findall(r'<p:sp>.*?</p:sp>', xml, re.S):
            m = re.search(r'name="story step (\d)"', sp)
            if m:
                ox, oy, cx, cy = map(int, re.search(r'<a:off x="(\d+)" y="(\d+)"/><a:ext cx="(\d+)" cy="(\d+)"', sp).groups())
                steps[int(m.group(1))] = ((ox + cx/2)/EMU, 'accent1' in sp, (ox, oy))
                xml = xml.replace(sp, '')
        for old in re.findall(r'<p:pic><p:nvPicPr><p:cNvPr id="\d+" name="story dino[^"]*".*?</p:pic>', xml, re.S):
            n = int(re.search(r'story dino (\d)', old).group(1))
            ox, oy, cx, cy = map(int, re.search(r'<a:off x="(\d+)" y="(\d+)"/><a:ext cx="(\d+)" cy="(\d+)"', old).groups())
            steps.setdefault(n, ((ox + cx/2)/EMU, 'current' in old, None))
            xml = xml.replace(old, '')
        # Drop the number labels that sat on top of the circles.
        for _, _, off in steps.values():
            if off:
                xml = re.sub(rf'<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="Text \d+"/>(?:(?!</p:sp>).)*?'
                             rf'<a:off x="{off[0]}" y="{off[1]}"/>.*?</p:sp>', '', xml, count=1, flags=re.S)
        # Move the track line down so the dinosaurs stand on it.
        xml = re.sub(r'(name="story track"/>.*?<a:off x="\d+" y=")\d+(")', rf'\g<1>{int(GROUND*EMU)}\2', xml,
                     count=1, flags=re.S)

        rels = re.sub(r'<Relationship Id="rId\d+"[^>]*Target="\.\./media/dino_[^"]+"/>', '', rels)
        rid = max(int(i) for i in re.findall(r'Id="rId(\d+)"', rels)) + 1
        rids = {}
        for key in ('grey.png', 'grey.svg', 'colour.png', 'colour.svg'):
            rids[key] = f'rId{rid}'; rid += 1
            rels = rels.replace('</Relationships>', f'<Relationship Id="{rids[key]}" Type="http://schemas.openxml'
                                f'formats.org/officeDocument/2006/relationships/image" Target="../media/dino_{key}"/>'
                                '</Relationships>')
        sid = max(int(i) for i in re.findall(r'<p:cNvPr id="(\d+)"', xml)) + 1
        pics = []
        for n, (cx, current, _) in sorted(steps.items()):
            s = BIG if current else 1.0
            w, h = W*s, H*s
            kind = 'colour' if current else 'grey'
            pics.append(pic(sid, f'story dino {n}' + (' current' if current else ''), rids[kind + '.png'],
                            rids[kind + '.svg'], cx - w/2, GROUND - h*(1 - feet), w, h))
            sid += 1
        # Insert right after the track line so the line stays behind the dinosaurs and labels stay on top.
        xml = re.sub(r'(<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="story track"/>.*?</p:sp>)',
                     lambda m: m.group(1) + ''.join(pics), xml, count=1, flags=re.S)
        files[part] = xml.encode(); files[rel_part] = rels.encode()
        cur = [n for n, v in steps.items() if v[1]]
        print(f'  {part.split("/")[-1]}: 5 dinosaurs, current part {cur}')

    out = Path(a.out) if a.out else deck
    with tempfile.NamedTemporaryFile(suffix='.pptx', delete=False, dir=out.parent) as tmp:
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
            for n in [n for n in order if n in files] + [n for n in files if n not in order]:
                z.writestr(n, files[n])
    shutil.move(tmp.name, out)
    print(f'wrote {out}')


if __name__ == '__main__':
    main()
