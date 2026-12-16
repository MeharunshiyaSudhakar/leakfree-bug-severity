# Export each Word-shapes figure in a .docx (found by its picture description) to a cropped vector PDF.
import re, sys, zipfile, subprocess, os, tempfile
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
from PIL import Image, ImageOps
src = sys.argv[1]
targets = [("Architecture of the proposed", "figures/Figure_1.pdf"), ("Experimental methodology", "figures/Figure_2.pdf")]
z = zipfile.ZipFile(src); data = {n: z.read(n) for n in z.namelist()}
doc = data["word/document.xml"].decode()
b0 = doc.index("<w:body>") + len("<w:body>"); b1 = doc.rindex("<w:sectPr")
sect = re.sub(r"<w:footerReference[^>]*/>", "", doc[b1:doc.index("</w:body>")])
for descr, out in targets:
    k = doc.index(f'descr="{descr}')
    a = doc.rindex("<mc:AlternateContent", 0, k)
    s = max(doc.rfind("<w:p>", 0, a), doc.rfind("<w:p ", 0, a))
    e = doc.index("</w:p>", doc.index("</mc:AlternateContent>", k)) + len("</w:p>")
    tmp = tempfile.mkdtemp(); dx = os.path.join(tmp, "f.docx")
    d2 = dict(data); d2["word/document.xml"] = (doc[:b0] + doc[s:e] + sect + doc[doc.index("</w:body>"):]).encode()
    with zipfile.ZipFile(dx, "w", zipfile.ZIP_DEFLATED) as o:
        for n, v in d2.items(): o.writestr(n, v)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, dx], capture_output=True)
    pdf = os.path.join(tmp, "f.pdf")
    subprocess.run(["pdftoppm", "-r", "72", "-png", "-f", "1", "-l", "1", pdf, os.path.join(tmp, "p")])
    png = [f for f in os.listdir(tmp) if f.startswith("p") and f.endswith(".png")][0]
    bb = ImageOps.invert(Image.open(os.path.join(tmp, png)).convert("L")).getbbox()
    r = PdfReader(pdf); p = r.pages[0]; H = float(p.mediabox.height)
    box = RectangleObject([bb[0] - 2, H - bb[3] - 2, bb[2] + 2, H - bb[1] + 2])
    p.mediabox = box; p.cropbox = box; p.trimbox = box
    w = PdfWriter(); w.add_page(p); w.write(out)
    print(out, "pts:", round(float(box.width)), "x", round(float(box.height)))
