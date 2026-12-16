# Final Word layout for the EMSE manuscript, applied after export from the Claude Doc:
# Times New Roman 10 pt, A4 with 2.5 cm margins, justified body text, automatic page numbers,
# figures centred at the 119 mm column width, references flush left with no indent,
# tables kept together, Fig. 1 as editable Word shapes.
import sys, copy
from docx import Document
from docx.shared import Mm, Pt, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from ref_style import restyle, fix_tables
import shapes_fig1

def page_number_footer(section):
    p = section.footer.paragraphs[0] if section.footer.paragraphs else section.footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for child in list(p._p):
        if child.tag != qn("w:pPr"): p._p.remove(child)  # drop any exported page counter
    run = p.add_run(); run.font.name = "Times New Roman"; run.font.size = Pt(10)
    for kind, text in (("begin", None), (None, " PAGE "), ("separate", None), (None, "1"), ("end", None)):
        if kind:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), kind); run._r.append(fc)
        elif text.strip() == "PAGE":
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = text; run._r.append(it)
        else:
            t = OxmlElement("w:t"); t.text = text; run._r.append(t)

def keep_urls_whole(p):
    """Use Word non-breaking hyphens inside DOI/URL text so a link never splits at a hyphen."""
    import re
    for r in p.runs:
        t = r._r.find(qn("w:t"))
        if t is None or not re.search(r"http|\d{4}-\d{4}-\d{4}-\d{3}[\dX]", t.text or ""):
            continue
        text = t.text; parts = []; pos = 0
        for m in re.finditer(r"https?://\S+|\d{4}-\d{4}-\d{4}-\d{3}[\dX]", text):
            parts.append(("t", text[pos:m.start()]))
            for k, seg in enumerate(m.group(0).split("-")):
                if k: parts.append(("h", None))
                parts.append(("t", seg))
            pos = m.end()
        parts.append(("t", text[pos:]))
        r._r.remove(t)
        for kind, val in parts:
            if kind == "h":
                r._r.append(OxmlElement("w:noBreakHyphen"))
            elif val:
                e = OxmlElement("w:t"); e.set(qn("xml:space"), "preserve"); e.text = val; r._r.append(e)

def layout(path):
    d = Document(path)
    for s in d.sections:
        s.page_width, s.page_height = Mm(210), Mm(297)
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Mm(25)
        page_number_footer(s)
    in_refs = False
    for p in d.paragraphs:
        style = p.style.name if p.style is not None else ""
        text = p.text.strip()
        has_pic = bool(p._p.xpath(".//pic:pic")) or bool(p._p.xpath(".//*[local-name()='wgp']"))
        if style.startswith("Heading") or style == "Title":
            in_refs = (text == "References")
            p.paragraph_format.keep_with_next = True
            continue
        if has_pic:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            for ext in p._p.xpath(".//wp:extent"):
                cx, cy = int(ext.get("cx")), int(ext.get("cy"))
                target = int(Mm(119))
                if cx != target and not p._p.xpath(".//*[local-name()='wgp']"):
                    ext.set("cx", str(target)); ext.set("cy", str(int(cy * target / cx)))
                    for x in p._p.xpath(".//a:ext"):
                        x.set("cx", str(target)); x.set("cy", str(int(cy * target / cx)))
            continue
        if not text:
            continue
        if "ORCID" in text:
            keep_urls_whole(p)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            continue
        if in_refs:
            keep_urls_whole(p)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf = p.paragraph_format; pf.left_indent = Mm(0); pf.first_line_indent = Mm(0); pf.space_after = Pt(4)
            continue
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    d.save(path)

if __name__ == "__main__":
    args = sys.argv[1:]
    text_only = "--text-only" in args
    for f in [a for a in args if not a.startswith("--")]:
        restyle(f); fix_tables(f)
        if not text_only:
            shapes_fig1.apply(f)
            import shapes_method; shapes_method.apply(f)
        layout(f)
        print("finalized", f)
