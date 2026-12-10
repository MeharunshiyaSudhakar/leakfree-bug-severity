# Replace the Fig. 1 picture in the manuscript .docx with an editable Word drawing:
# grouped rectangles with text boxes and arrow connectors, black outline on white, Times New Roman.
# Usage: python3 shapes_fig1.py EMSE_manuscript.docx
import re, sys, zipfile, shutil, os, tempfile
from xml.sax.saxutils import escape

W_IN, H_IN = 6.0, 7.1
EMU = 914400
CX, CY = int(W_IN * EMU), int(H_IN * EMU)
UX, UY = 100.0, 124.0          # drawing units (same layout as make_arch.py)
sx, sy = CX / UX, CY / UY
_id = [100]

def nid():
    _id[0] += 1
    return _id[0]

def run(text, size, bold=False):
    b = "<w:b/><w:bCs/>" if bold else ""
    return (f'<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>{b}'
            f'<w:color w:val="000000"/><w:sz w:val="{size*2}"/><w:szCs w:val="{size*2}"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r>')

def para(text, size, bold=False, after=0):
    return (f'<w:p><w:pPr><w:spacing w:before="0" w:after="{after}" w:line="240" w:lineRule="auto"/>'
            f'<w:jc w:val="center"/></w:pPr>{run(text, size, bold)}</w:p>')

def box(x, y, w, h, lines, anchor="ctr", lw=12700):
    """x, y = bottom-left in drawing units (y up), like matplotlib."""
    ox, oy = int(x * sx), int((UY - y - h) * sy)
    ex, ey = int(w * sx), int(h * sy)
    i = nid()
    body = "".join(para(t, sz, b, after=40 if k == 0 and len(lines) > 1 else 0)
                   for k, (t, sz, b) in enumerate(lines))
    return (f'<wps:wsp><wps:cNvPr id="{i}" name="Box {i}"/><wps:cNvSpPr txBox="1"/>'
            f'<wps:spPr><a:xfrm><a:off x="{ox}" y="{oy}"/><a:ext cx="{ex}" cy="{ey}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>'
            f'<a:ln w="{lw}"><a:solidFill><a:srgbClr val="000000"/></a:solidFill><a:prstDash val="solid"/></a:ln></wps:spPr>'
            f'<wps:txbx><w:txbxContent>{body}</w:txbxContent></wps:txbx>'
            f'<wps:bodyPr rot="0" vert="horz" wrap="square" lIns="45720" tIns="45720" rIns="45720" bIns="45720" anchor="{anchor}" anchorCtr="0"><a:noAutofit/></wps:bodyPr></wps:wsp>')

def arrow(x, y1, y2):
    """vertical arrow at x from y1 (top) down to y2, drawing units."""
    ox, oy = int(x * sx), int((UY - y1) * sy)
    ey = int((y1 - y2) * sy)
    i = nid()
    return (f'<wps:wsp><wps:cNvPr id="{i}" name="Arrow {i}"/><wps:cNvCnPr/>'
            f'<wps:spPr><a:xfrm><a:off x="{ox}" y="{oy}"/><a:ext cx="0" cy="{ey}"/></a:xfrm>'
            f'<a:prstGeom prst="straightConnector1"><a:avLst/></a:prstGeom>'
            f'<a:ln w="12700"><a:solidFill><a:srgbClr val="000000"/></a:solidFill><a:prstDash val="solid"/>'
            f'<a:tailEnd type="triangle" w="med" len="med"/></a:ln></wps:spPr><wps:bodyPr/></wps:wsp>')

H, B = 9, 8   # heading and body font sizes (pt)
shapes = []
# outer stage frames first (drawn underneath), title anchored at top
shapes.append(box(2, 103, 96, 20, [("1. Data collection", H, True)], anchor="t"))
shapes.append(box(2, 53, 96, 26, [("3. Leak-free splitting", H, True),
              ("Leakage assertions: no text shared across splits; no later report in training", B, False)], anchor="t"))
shapes.append(box(2, 27, 96, 21, [("4. Model training (training set only)", H, True)], anchor="t"))
# inner and single boxes
shapes.append(box(5, 105, 43, 12.5, [("MSR 2013", B, True), ("210,116 Eclipse and Mozilla report titles", B, False), ("filed up to 2012", B, False)]))
shapes.append(box(52, 105, 43, 12.5, [("BugsRepo + Bugzilla REST API", B, True), ("71,607 Mozilla reports with descriptions", B, False), ("filed 2021–2024", B, False)]))
shapes.append(box(2, 84, 96, 14, [("2. Pre-processing and deduplication", H, True),
              ("Severity mapped to an ordinal scale: low < medium < high", B, False),
              ("Text lower-cased and normalised; exact duplicates removed before any split", B, False)]))
shapes.append(box(4, 55, 29.5, 13.5, [("Temporal split", B, True), ("70 / 10 / 20 by filing time", B, False), ("Used by: all models", B, False)]))
shapes.append(box(35.25, 55, 29.5, 13.5, [("Robustness splits", B, True), ("Rolling origin (4 windows)", B, False), ("Leave-one-product-out (8)", B, False), ("Used by: linear models", B, False)]))
shapes.append(box(66.5, 55, 29.5, 13.5, [("Random-split contrast", B, True), ("With and without duplicates", B, False), ("3 seeds (RQ1)", B, False), ("Used by: linear models", B, False)]))
shapes.append(box(5, 29, 43, 13, [("Linear models", B, True), ("TF-IDF word 1–2-grams + linear SVM", B, False), ("Nominal or ordinal; with or without class weights", B, False)]))
shapes.append(box(52, 29, 43, 13, [("Transformer models", B, True), ("Fine-tuned DistilRoBERTa", B, False), ("joint_ord, nominal_sev, single_sev (3 seeds)", B, False)]))
shapes.append(box(2, 15, 96, 8.5, [("5. Threshold calibration", H, True),
              ("Class offsets (nominal) or two cut-points (ordinal) tuned for Macro-F1 on the validation set", B, False)]))
shapes.append(box(2, 0.5, 96, 10.5, [("6. Evaluation on the test set (scored once)", H, True),
              ("Macro-F1, QWK, MAE, per-class recall; paired bootstrap, Wilcoxon and Holm correction → RQ1–RQ4", B, False)]))
for y1, y2 in [(103, 98), (84, 79), (53, 48), (27, 23.5), (15, 11)]:
    shapes.append(arrow(50, y1, y2))

group = (f'<wpg:wgp><wpg:cNvGrpSpPr/><wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{CX}" cy="{CY}"/>'
         f'<a:chOff x="0" y="0"/><a:chExt cx="{CX}" cy="{CY}"/></a:xfrm></wpg:grpSpPr>{"".join(shapes)}</wpg:wgp>')
drawing = (f'<mc:AlternateContent><mc:Choice Requires="wpg"><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
           f'<wp:extent cx="{CX}" cy="{CY}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
           f'<wp:docPr id="9001" name="Fig1 LeakFree-Sev architecture" descr="Architecture of the proposed LeakFree-Sev framework"/>'
           f'<wp:cNvGraphicFramePr/><a:graphic><a:graphicData uri="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup">'
           f'{group}</a:graphicData></a:graphic></wp:inline></w:drawing></mc:Choice></mc:AlternateContent>')

NS = {"wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
      "wpg": "http://schemas.microsoft.com/office/word/2010/wordprocessingGroup",
      "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
      "w14": "http://schemas.microsoft.com/office/word/2010/wordml"}

def apply(path):
    tmp = tempfile.mkdtemp()
    with zipfile.ZipFile(path) as z:
        names = z.namelist(); data = {n: z.read(n) for n in names}
    doc = data["word/document.xml"].decode("utf-8")
    m = re.search(r'<w:drawing>(?:(?!</w:drawing>).)*?descr="Architecture of the proposed(?:(?!</w:drawing>).)*?</w:drawing>', doc, re.S)
    if not m:
        sys.exit("Fig. 1 picture not found (already converted?)")
    rid = re.search(r'r:embed="([^"]+)"', m.group(0)).group(1)
    doc = doc[:m.start()] + drawing + doc[m.end():]
    root_end = doc.index(">", doc.index("<w:document"))
    root = doc[:root_end]
    add = "".join(f' xmlns:{p}="{u}"' for p, u in NS.items() if f'xmlns:{p}=' not in root)
    if "mc:Ignorable" not in root:
        add += ' mc:Ignorable="w14 wp14"'
        if 'xmlns:wp14=' not in root:
            add += ' xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing"'
    doc = root + add + doc[root_end:]
    data["word/document.xml"] = doc.encode("utf-8")
    # schema order fix in two exported styles (pBdr and shd must come before spacing/ind)
    st = data["word/styles.xml"].decode("utf-8")
    st = re.sub(r'<w:pPr>(<w:ind [^>]*/>)(<w:pBdr>.*?</w:pBdr>)</w:pPr>', r'<w:pPr>\2\1</w:pPr>', st)
    st = re.sub(r'<w:pPr>(<w:spacing [^>]*/><w:contextualSpacing/>)(<w:shd [^>]*/>)</w:pPr>', r'<w:pPr>\2\1</w:pPr>', st)
    data["word/styles.xml"] = st.encode("utf-8")
    # drop the now-unused picture and its relationship
    rels = data["word/_rels/document.xml.rels"].decode("utf-8")
    rm = re.search(rf'<Relationship [^>]*Id="{rid}"[^>]*/>', rels)
    if rm and f'r:embed="{rid}"' not in doc:
        target = re.search(r'Target="([^"]+)"', rm.group(0)).group(1)
        rels = rels.replace(rm.group(0), "")
        data["word/_rels/document.xml.rels"] = rels.encode("utf-8")
        data.pop("word/" + target.lstrip("/").replace("word/", ""), None)
    out = os.path.join(tmp, "out.docx")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            if n in data:
                z.writestr(n, data[n])
    shutil.move(out, path)
    print("Fig. 1 converted to Word shapes:", len(shapes), "shapes")

if __name__ == "__main__":
    for p in sys.argv[1:]:
        apply(p)
