# Fig. 2 (experimental methodology): research question -> what is compared -> evidence, drawn as editable
# Word shapes (rectangles with text boxes and arrows, black outline on white, Arial 8-9 pt), 119 mm wide.
# Replaces the placeholder picture whose description starts "Experimental methodology".
# Usage: python3 shapes_method.py EMSE_manuscript.docx
import sys
from xml.sax.saxutils import escape
import shapes_fig1

EMU_MM = 36000
W_MM = 119.0
FONT = "Arial"
_id = [300]

def nid():
    _id[0] += 1
    return _id[0]

def run(text, size, bold=False):
    b = "<w:b/><w:bCs/>" if bold else ""
    return (f'<w:r><w:rPr><w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}"/>{b}'
            f'<w:color w:val="000000"/><w:sz w:val="{size*2}"/><w:szCs w:val="{size*2}"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r>')

def para(text, size, bold=False, after=0, align="center"):
    return (f'<w:p><w:pPr><w:spacing w:before="0" w:after="{after}" w:line="240" w:lineRule="auto"/>'
            f'<w:jc w:val="{align}"/></w:pPr>{run(text, size, bold)}</w:p>')

def box(x, y, w, h, lines, anchor="ctr", border=True):
    ox, oy, ex, ey = (int(v * EMU_MM) for v in (x, y, w, h))
    i = nid()
    body = "".join(para(t, sz, b, after=20 if k == 0 and len(lines) > 1 else 0) for k, (t, sz, b) in enumerate(lines))
    line = ('<a:ln w="9525"><a:solidFill><a:srgbClr val="000000"/></a:solidFill><a:prstDash val="solid"/></a:ln>'
            if border else '<a:ln><a:noFill/></a:ln>')
    fill = '<a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>' if border else '<a:noFill/>'
    return (f'<wps:wsp><wps:cNvPr id="{i}" name="Box {i}"/><wps:cNvSpPr txBox="1"/>'
            f'<wps:spPr><a:xfrm><a:off x="{ox}" y="{oy}"/><a:ext cx="{ex}" cy="{ey}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{fill}{line}</wps:spPr>'
            f'<wps:txbx><w:txbxContent>{body}</w:txbxContent></wps:txbx>'
            f'<wps:bodyPr rot="0" vert="horz" wrap="square" lIns="36000" tIns="36000" rIns="36000" bIns="36000" anchor="{anchor}" anchorCtr="0"><a:noAutofit/></wps:bodyPr></wps:wsp>')

def arrow(x1, y1, x2, y2):
    """straight arrow from (x1, y1) to (x2, y2) in mm; horizontal or vertical."""
    ox, oy = int(min(x1, x2) * EMU_MM), int(min(y1, y2) * EMU_MM)
    ex, ey = int(abs(x2 - x1) * EMU_MM), int(abs(y2 - y1) * EMU_MM)
    flip = ' flipH="1"' if x2 < x1 else ""
    flip += ' flipV="1"' if y2 < y1 else ""
    i = nid()
    return (f'<wps:wsp><wps:cNvPr id="{i}" name="Arrow {i}"/><wps:cNvCnPr/>'
            f'<wps:spPr><a:xfrm{flip}><a:off x="{ox}" y="{oy}"/><a:ext cx="{ex}" cy="{ey}"/></a:xfrm>'
            f'<a:prstGeom prst="straightConnector1"><a:avLst/></a:prstGeom>'
            f'<a:ln w="9525"><a:solidFill><a:srgbClr val="000000"/></a:solidFill><a:prstDash val="solid"/>'
            f'<a:tailEnd type="triangle" w="med" len="med"/></a:ln></wps:spPr><wps:bodyPr/></wps:wsp>')

H, B = 9, 8
L, R = 0.5, W_MM - 0.5
C1x, C1w = L, 27.0
C2x, C2w = 32.0, 41.5
C3x, C3w = 78.0, R - 78.0
ROW_H, ROW_GAP = 17.0, 2.5

ROWS = [
    ([("RQ1", B, True), ("Random vs", B, False), ("temporal split", B, False)],
     [("Random split (3 seeds), with", B, False), ("duplicates kept or removed,", B, False), ("vs temporal split;", B, False), ("nUr, nUc, oUc and nbc", B, False)],
     [("Macro-F1 difference,", B, False), ("random minus temporal", B, False), ("(Table 4, Fig. 3)", B, False)]),
    ([("RQ2", B, True), ("Threshold", B, False), ("calibration", B, False)],
     [("Raw vs calibrated decision", B, False), ("thresholds for the four", B, False), ("linear variants", B, False)],
     [("Paired bootstrap; Wilcoxon", B, False), ("over 8 LOPO folds; rolling", B, False), ("origin; per-class recall and", B, False), ("confusion matrices (Fig. 5)", B, False)]),
    ([("RQ3", B, True), ("Ordinal vs", B, False), ("nominal", B, False)],
     [("Calibrated ordinal vs", B, False), ("nominal models, with and", B, False), ("without class weights", B, False)],
     [("Macro-F1 and QWK; paired", B, False), ("bootstrap; Wilcoxon over", B, False), ("LOPO folds (Table 6)", B, False)]),
    ([("RQ4", B, True), ("Transformers vs", B, False), ("linear models", B, False)],
     [("Three DistilRoBERTa variants,", B, False), ("three seeds each, vs oUc", B, False), ("and nUr", B, False)],
     [("Paired bootstrap (B = 2,000)", B, False), ("with Holm correction", B, False), ("(Table 7, Fig. 6)", B, False)]),
]

shapes, arrows = [], []
y = 0.5
shapes.append(box(L, y, R - L, 10.5, [("Input", H, True), ("Deduplicated, leak-free splits and trained models from the LeakFree-Sev pipeline (Fig. 1)", B, False)]))
y += 10.5 + 2.0
for (x, w, t) in ((C1x, C1w, "Question"), (C2x, C2w, "What is compared"), (C3x, C3w, "Evidence and tests")):
    shapes.append(box(x, y, w, 5.5, [(t, H, True)], border=False))
y += 5.5 + 0.5
for c1, c2, c3 in ROWS:
    shapes.append(box(C1x, y, C1w, ROW_H, c1))
    shapes.append(box(C2x, y, C2w, ROW_H, c2))
    shapes.append(box(C3x, y, C3w, ROW_H, c3))
    mid = y + ROW_H / 2
    arrows.append(arrow(C1x + C1w, mid, C2x, mid))
    arrows.append(arrow(C2x + C2w, mid, C3x, mid))
    y += ROW_H + ROW_GAP
y -= ROW_GAP
arrows.append(arrow(W_MM / 2 + 6, y, W_MM / 2 + 6, y + 6))
y += 6
shapes.append(box(L, y, R - L, 10.5, [("Output", H, True), ("Size of each evaluation choice's effect, ranked (Table 8)", B, False)]))
y += 10.5
H_MM = y + 0.5
CX, CY = int(W_MM * EMU_MM), int(H_MM * EMU_MM)

group = (f'<wpg:wgp><wpg:cNvGrpSpPr/><wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{CX}" cy="{CY}"/>'
         f'<a:chOff x="0" y="0"/><a:chExt cx="{CX}" cy="{CY}"/></a:xfrm></wpg:grpSpPr>{"".join(shapes + arrows)}</wpg:wgp>')
drawing = (f'<mc:AlternateContent><mc:Choice Requires="wpg"><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
           f'<wp:extent cx="{CX}" cy="{CY}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
           f'<wp:docPr id="9002" name="Fig2 experimental methodology" descr="Experimental methodology: research questions, comparisons and evidence"/>'
           f'<wp:cNvGraphicFramePr/><a:graphic><a:graphicData uri="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup">'
           f'{group}</a:graphicData></a:graphic></wp:inline></w:drawing></mc:Choice></mc:AlternateContent>')

def apply(path):
    shapes_fig1.apply(path, descr="Experimental methodology", drawing_xml=drawing, label="Methodology figure")

if __name__ == "__main__":
    print("height mm:", round(H_MM, 1))
    for p in sys.argv[1:]:
        apply(p)
