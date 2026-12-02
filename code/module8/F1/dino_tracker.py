"""Turn the 1-5 story tracker (top right of slides 2-10) into a dinosaur growing up.

    /opt/anaconda3/envs/phys39a/bin/python code/module8/F1/dino_tracker.py [deck.pptx] [--out new.pptx]

Setup = egg, Model = hatching egg, q/q' = baby, k/h = juvenile, Check = adult. The stage for the slide's
own part is in colour; the others are grey. The tracker is widened a little and the labels stay underneath.
Which part is current is read from the old circle's fill (accent1), or from an earlier run's picture names,
so running it again just re-places the pictures. Refuses to edit the deck in place while PowerPoint has it open.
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
from matplotlib.patches import PathPatch, Circle, Polygon, Ellipse
from matplotlib.transforms import Affine2D

REPO = Path(__file__).resolve().parents[3]
DECK = REPO/'docs/assessments/F1_Chen_Hasan_slides.pptx'
EMU = 914400

# Layout (inches). Drawing units: one step = 100 units apart.
CENTRES = [10.36, 10.915, 11.47, 12.025, 12.58]
UNIT = 0.0063               # inches per drawing unit
GROUND = 0.70               # feet and track line
LABEL_W, LABEL_Y = 0.6, 0.76
CANVAS = (-56, 56, -3, 70)  # x0, x1, y0, y1 of each picture, in drawing units around the step centre

GREY = dict(body='#BCC5CC', belly=None, plates='#A5B0B8', shell='#D5DBE0', spots='#BCC5CC')
COLOUR = dict(body='#2E8B57', belly='#8FD19E', plates='#E66101', shell='#F5D88A', spots='#2E8B57')
C4, LN = MPath.CURVE4, MPath.LINETO


def dino(ax, s, c, eye=2.6, plates_n=5):
    """Dinosaur facing right, feet on y = 0, centred on x = 0, scaled by s."""
    T = Affine2D().translate(-50, -6).scale(s) + ax.transData
    for x, y, k in [(22, 38, 7), (33, 44, 9), (45, 48, 10), (57, 48, 9), (67, 46, 7)][5 - plates_n:]:
        ax.add_patch(Polygon([(x - .6*k, y - 4), (x, y + k), (x + .6*k, y - 4)], fc=c['plates'], ec='none', transform=T))
    pts = [((0, 26), 1), ((12, 30), C4), ((22, 40), C4), ((38, 44), C4), ((52, 48), C4), ((64, 48), C4),
           ((72, 44), C4), ((76, 50), C4), ((78, 58), C4), ((84, 60), C4), ((92, 62), C4), ((100, 58), C4),
           ((100, 52), C4), ((100, 47), C4), ((94, 45), C4), ((86, 46), C4), ((82, 46), C4), ((80, 40), C4),
           ((78, 34), C4), ((77, 28), C4), ((74, 22), C4), ((72, 20), C4), ((72, 6), LN), ((64, 6), LN),
           ((64, 18), LN), ((46, 18), LN), ((46, 6), LN), ((38, 6), LN), ((38, 18), LN), ((30, 20), C4),
           ((16, 22), C4), ((0, 26), C4)]
    ax.add_patch(PathPatch(MPath([p for p, _ in pts], [k for _, k in pts]), fc=c['body'], ec='none', transform=T))
    ax.add_patch(Polygon([(73, 32), (83, 29), (82, 26), (74, 28)], fc=c['body'], ec='none', transform=T))
    if c['belly']:
        ax.add_patch(PathPatch(MPath([(48, 20), (58, 30), (70, 30), (74, 22), (66, 20)], [1, C4, C4, C4, LN]),
                               fc=c['belly'], ec='none', transform=T))
    ax.add_patch(Circle((89, 55), eye, fc='white', ec='none', transform=T))
    ax.add_patch(Circle((89.8, 55), eye/2, fc='#1F2A33', ec='none', transform=T))


def egg(ax, s, c, hatching=False):
    """Egg sitting on y = 0; when hatching, a baby's head pokes out of the top."""
    T = Affine2D().scale(s) + ax.transData
    if hatching:
        ax.add_patch(Ellipse((4, 50), 26, 20, fc=c['body'], ec='none', transform=T))
        ax.add_patch(Ellipse((-3, 40), 14, 22, fc=c['body'], ec='none', transform=T))
        ax.add_patch(Circle((8, 52), 3.2, fc='white', ec='none', transform=T))
        ax.add_patch(Circle((8.8, 52), 1.6, fc='#1F2A33', ec='none', transform=T))
    ax.add_patch(Ellipse((0, 24), 36, 46, fc=c['shell'], ec='none', transform=T))
    if hatching:
        ax.add_patch(Polygon([(-18, 34), (-12, 44), (-6, 36), (0, 45), (6, 36), (12, 44), (18, 34), (18, 30),
                              (-18, 30)], fc=c['shell'], ec='none', transform=T))
    for x, y, r in [(-7, 30, 3.5), (6, 16, 3), (8, 34, 2.4), (-5, 12, 2.2)]:
        ax.add_patch(Circle((x, y), r, fc=c['spots'], ec='none', transform=T))


STAGES = [lambda ax, c: egg(ax, .78, c),
          lambda ax, c: egg(ax, .78, c, hatching=True),
          lambda ax, c: dino(ax, .68, c, eye=4.0, plates_n=2),
          lambda ax, c: dino(ax, .78, c, eye=3.2, plates_n=4),
          lambda ax, c: dino(ax, .98, c)]


def render(stage, colours):
    x0, x1, y0, y1 = CANVAS
    fig = plt.figure(figsize=((x1 - x0)*UNIT, (y1 - y0)*UNIT))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.axis('off')
    STAGES[stage](ax, colours)
    out = {}
    for fmt in ('svg', 'png'):
        buf = io.BytesIO(); fig.savefig(buf, format=fmt, transparent=True, dpi=600); out[fmt] = buf.getvalue()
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


def set_xfrm(sp, x, y, w, h):
    return re.sub(r'<a:off x="-?\d+" y="-?\d+"/><a:ext cx="\d+" cy="\d+"/>',
                  f'<a:off x="{int(x*EMU)}" y="{int(y*EMU)}"/><a:ext cx="{int(w*EMU)}" cy="{int(h*EMU)}"/>',
                  sp, count=1)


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

    media = {}
    for stage in range(5):
        for kind, colours in (('grey', GREY), ('colour', COLOUR)):
            svg, png = render(stage, colours)
            media[f'dino_{stage + 1}_{kind}.svg'] = svg
            media[f'dino_{stage + 1}_{kind}.png'] = png
    for n in [n for n in files if re.match(r'ppt/media/dino_', n)]:
        del files[n]
    files.update({'ppt/media/' + k: v for k, v in media.items()})
    ct = files['[Content_Types].xml'].decode()
    if 'Extension="svg"' not in ct:
        ct = ct.replace('<Default Extension="png"', '<Default Extension="svg" ContentType="image/svg+xml"/>'
                        '<Default Extension="png"', 1)
    files['[Content_Types].xml'] = ct.encode()
    x0, x1, y0, y1 = CANVAS
    w, h = (x1 - x0)*UNIT, (y1 - y0)*UNIT

    for part in sorted(n for n in files if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)):
        xml = files[part].decode()
        if 'name="story track"' not in xml:
            continue
        rel_part = part.replace('slides/', 'slides/_rels/') + '.rels'
        rels = files[rel_part].decode()

        current = None
        for sp in re.findall(r'<p:sp>.*?</p:sp>', xml, re.S):          # old numbered circles
            m = re.search(r'name="story step (\d)"', sp)
            if m:
                if 'accent1' in sp:
                    current = int(m.group(1))
                off = re.search(r'<a:off x="(\d+)" y="(\d+)"/>', sp).groups()
                xml = xml.replace(sp, '')
                # the number sitting on top of the circle has the same position
                xml = re.sub(rf'<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="Text \d+"/>(?:(?!</p:sp>).)*?'
                             rf'<a:off x="{off[0]}" y="{off[1]}"/>.*?</p:sp>', '', xml, count=1, flags=re.S)
        for old in re.findall(r'<p:pic><p:nvPicPr><p:cNvPr id="\d+" name="story dino[^"]*".*?</p:pic>', xml, re.S):
            if 'current' in old:                                         # pictures from an earlier run
                current = int(re.search(r'story dino (\d)', old).group(1))
            xml = xml.replace(old, '')
        if current is None:
            print(f'  {part}: could not tell the current part, skipped'); continue

        # Labels: the five small text boxes in the tracker row, left to right.
        labels = []
        for sp in re.findall(r'<p:sp>.*?</p:sp>', xml, re.S):
            text = ''.join(re.findall(r'<a:t>([^<]*)</a:t>', sp))
            if text in ('Setup', 'Model', 'q, q′', 'k, h', 'Check') and 'sz="1000"' in sp:
                labels.append((int(re.search(r'<a:off x="(\d+)"', sp).group(1)), sp))
        for (_, sp), cx in zip(sorted(labels), CENTRES):
            xml = xml.replace(sp, set_xfrm(sp, cx - LABEL_W/2, LABEL_Y, LABEL_W, 0.22))
        xml = re.sub(r'(<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="story track"/>.*?</p:sp>)',
                     lambda m: set_xfrm(m.group(1), CENTRES[0], GROUND, CENTRES[-1] - CENTRES[0], 0),
                     xml, count=1, flags=re.S)

        rels = re.sub(r'<Relationship Id="rId\d+"[^>]*Target="\.\./media/dino_[^"]+"/>', '', rels)
        rid = max(int(i) for i in re.findall(r'Id="rId(\d+)"', rels)) + 1
        sid = max(int(i) for i in re.findall(r'<p:cNvPr id="(\d+)"', xml)) + 1
        pics = []
        for n, cx in enumerate(CENTRES, 1):
            kind = 'colour' if n == current else 'grey'
            ids = []
            for ext in ('png', 'svg'):
                rels = rels.replace('</Relationships>', f'<Relationship Id="rId{rid}" Type="http://schemas.openxml'
                                    f'formats.org/officeDocument/2006/relationships/image" '
                                    f'Target="../media/dino_{n}_{kind}.{ext}"/></Relationships>')
                ids.append(f'rId{rid}'); rid += 1
            pics.append(pic(sid, f'story dino {n}' + (' current' if n == current else ''), *ids,
                            cx - w/2, GROUND - y1*UNIT, w, h))
            sid += 1
        # right after the track line: line behind the dinosaurs, labels on top
        xml = re.sub(r'(<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="story track"/>.*?</p:sp>)',
                     lambda m: m.group(1) + ''.join(pics), xml, count=1, flags=re.S)
        files[part] = xml.encode(); files[rel_part] = rels.encode()
        print(f'  {part.split("/")[-1]}: current part {current}')

    used = set()
    for n, v in files.items():
        if n.endswith('.rels'):
            used.update(re.findall(r'media/(dino_[^"]+)"', v.decode()))
    for k in media:
        if k not in used:
            del files['ppt/media/' + k]
    out = Path(a.out) if a.out else deck
    with tempfile.NamedTemporaryFile(suffix='.pptx', delete=False, dir=out.parent) as tmp:
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
            for n in [n for n in order if n in files] + [n for n in files if n not in order]:
                z.writestr(n, files[n])
    shutil.move(tmp.name, out)
    print(f'wrote {out}')


if __name__ == '__main__':
    main()
