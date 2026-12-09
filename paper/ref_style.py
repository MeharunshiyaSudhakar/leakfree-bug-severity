# build a reference docx with Times New Roman 10pt for pandoc and restyle exported docx
import sys
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
def restyle(path, size=10):
    d=Document(path)
    for st in d.styles:
        try:
            f=st.font
        except Exception:
            continue
        if f is None: continue
        f.name="Times New Roman"
        rpr=st.element.get_or_add_rPr()
        rf=rpr.find(qn('w:rFonts'))
        if rf is None:
            rf=rpr.makeelement(qn('w:rFonts'),{}); rpr.append(rf)
        for a in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'): rf.set(qn(a),"Times New Roman")
        for t in ('w:asciiTheme','w:hAnsiTheme','w:cstheme','w:eastAsiaTheme'):
            if rf.get(qn(t)) is not None: del rf.attrib[qn(t)]
        if st.name in ("Normal","Body Text","First Paragraph","Compact","Table","Bibliography") or st.name.startswith("List"):
            f.size=Pt(size)
    # direct run fonts
    for p in d.paragraphs:
        for r in p.runs:
            r.font.name="Times New Roman"
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    for r in p.runs:
                        r.font.name="Times New Roman"; r.font.size=Pt(9)
    d.save(path)
if __name__=="__main__":
    for p in sys.argv[1:]: restyle(p)

def fix_tables(path):
    """Keep each table on one page where possible, repeat header rows, never split a row."""
    from docx.oxml import OxmlElement
    d=Document(path)
    body=d.element.body
    for t in d.tables:
        rows=t.rows
        for i,row in enumerate(rows):
            trPr=row._tr.get_or_add_trPr()
            if trPr.find(qn('w:cantSplit')) is None:
                trPr.append(OxmlElement('w:cantSplit'))
            if i==0 and trPr.find(qn('w:tblHeader')) is None:
                trPr.append(OxmlElement('w:tblHeader'))
            if i < len(rows)-1:
                for c in row.cells:
                    for p in c.paragraphs:
                        p.paragraph_format.keep_with_next=True
        # caption paragraph just before the table keeps with it
        prev=t._tbl.getprevious()
        while prev is not None and prev.tag!=qn('w:p'):
            prev=prev.getprevious()
        if prev is not None:
            from docx.text.paragraph import Paragraph
            Paragraph(prev,None).paragraph_format.keep_with_next=True
    d.save(path)
