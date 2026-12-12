# Convert the finished EMSE manuscript (.docx) into an Information and Software Technology (Elsevier) submission:
# numbered citations in order of appearance, Elsevier reference list, IST structured-abstract headings,
# Elsevier title block, declarations before the reference list, tables without vertical rules or shading.
import re, sys, copy
from docx import Document
from docx.shared import Pt, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

SRC, OUT = sys.argv[1], sys.argv[2]
d = Document(SRC)
body = d.element.body

NAMES = {  # in-text form -> key
    "Acharya and Ginde": "Acharya", "Adel et al.": "Adel", "Dervişoğlu et al.": "Dervisoglu",
    "Gottumukkala et al.": "Gottumukkala", "Hazra et al.": "Hazra", "Kanatov et al.": "Kanatov",
    "Kapoor and Narayanan": "Kapoor", "Laiq and Dobslaw": "Laiq", "Lamkanfi et al.": "Lamkanfi",
    "Long et al.": "Long", "Lyu et al.": "Lyu", "Mashhadi et al.": "Mashhadi", "Nice": "Nice",
    "Ouatiti et al.": "Ouatiti", "Shi et al.": "Shi", "Silva De Oliveira": "Silva"}
NAME_RE = "|".join(re.escape(n) for n in sorted(NAMES, key=len, reverse=True))
ITEM = re.compile(rf"^\s*({NAME_RE}),? ((?:19|20)\d\d)\s*$")
NARR = re.compile(rf"({NAME_RE}) \(((?:19|20)\d\d)\)")
BARE = re.compile(rf"({NAME_RE}),? ((?:19|20)\d\d)\b")
PAREN = re.compile(r"\(([^()]*?(?:19|20)\d\d[^()]*?)\)")

REFS = {
 "Acharya": "J. Acharya, G. Ginde, BugsRepo: a comprehensive curated dataset of bug reports, comments and contributors information from Bugzilla, in: Proc. 29th Int. Conf. Eval. Assess. Softw. Eng. (EASE 2025), Istanbul, 2025. Preprint: https://doi.org/10.48550/arXiv.2504.18806.",
 "Adel": "R. Adel, F. Youness, A. Kolkila, A. Al-Marakeby, N.M. Nagdy, Integrating AI and knowledge systems to automate bug reporting in software testing, Discov. Appl. Sci. 8 (2026) 519. https://doi.org/10.1007/s42452-026-08624-y.",
 "Dervisoglu": "H. Dervişoğlu, R. Halepmollası, E. Eyvaz, Privacy-preserving methods for bug severity prediction, in: Proc. 29th Int. Conf. Eval. Assess. Softw. Eng. (EASE 2025), ACM, 2025, pp. 822–825. https://doi.org/10.1145/3756681.3757011.",
 "Gottumukkala": "D.P. Gottumukkala, P.V.G.D.P. Reddy, S.K. Rao, Topic modeling-based prediction of software defects and root cause using BERTopic, and multioutput classifier, Sci. Rep. 15 (2025) 25428. https://doi.org/10.1038/s41598-025-11458-0.",
 "Hazra": "R. Hazra, A. Dwivedi, A. Mukherjee, Is this bug severe? A text-cum-graph based model for bug severity prediction, in: Mach. Learn. Knowl. Discov. Databases (ECML PKDD 2022), Springer, Cham, 2022, pp. 236–252. https://doi.org/10.1007/978-3-031-26422-1_15.",
 "Kanatov": "A. Kanatov, T. Bayan, A. Boranbayev, Bug severity classification with fine-tuned open LLMs: a paired comparison with TF-IDF and CodeBERT baselines on Eclipse reports, arXiv preprint arXiv:2610.34127, 2026. https://doi.org/10.48550/arXiv.2610.34127.",
 "Kapoor": "S. Kapoor, A. Narayanan, Leakage and the reproducibility crisis in machine-learning-based science, Patterns 4 (2023) 100804. https://doi.org/10.1016/j.patter.2023.100804.",
 "Laiq": "M. Laiq, F. Dobslaw, Automatic techniques for issue report classification: a systematic mapping study, Autom. Softw. Eng. 33 (2026) 72. https://doi.org/10.1007/s10515-026-00616-x.",
 "Lamkanfi": "A. Lamkanfi, J. Pérez, S. Demeyer, The Eclipse and Mozilla defect tracking dataset: a genuine dataset for mining bug information, in: Proc. 10th Work. Conf. Min. Softw. Repos. (MSR 2013), IEEE, 2013, pp. 203–206. https://doi.org/10.1109/MSR.2013.6624028.",
 "Long": "G. Long, J. Gong, H. Fang, T. Chen, Learning software bug reports: a systematic literature review, ACM Trans. Softw. Eng. Methodol. (2025). https://doi.org/10.1145/3750040.",
 "Lyu": "Y. Lyu, H. Li, M. Sayagh, Z.M. Jiang, A.E. Hassan, An empirical study of the impact of data splitting decisions on the performance of AIOps solutions, ACM Trans. Softw. Eng. Methodol. 30 (2021) 1–38. https://doi.org/10.1145/3447876.",
 "Mashhadi": "E. Mashhadi, H. Ahmadvand, H. Hemmati, Method-level bug severity prediction using source code metrics and LLMs, in: Proc. 34th IEEE Int. Symp. Softw. Reliab. Eng. (ISSRE 2023), IEEE, 2023, pp. 635–646. Preprint: https://doi.org/10.48550/arXiv.2309.03044.",
 "Nice": "N.T. Nice, Bug severity prediction in software projects using supervised machine learning models, MSc thesis, Daffodil International University, 2026. Preprint: https://doi.org/10.48550/arXiv.2603.00004.",
 "Ouatiti": "Y.E. Ouatiti, M. Sayagh, N. Kerzazi, B. Adams, A.E. Hassan, The impact of concept drift and data leakage on log level prediction models, Empir. Softw. Eng. 29 (2024). https://doi.org/10.1007/s10664-024-10518-9.",
 "Shi": "X. Shi, W. Cao, S. Raschka, Deep neural networks for rank-consistent ordinal regression based on conditional probabilities, Pattern Anal. Appl. 26 (2023) 941–955. https://doi.org/10.1007/s10044-023-01181-9.",
 "Silva": "A.S. Silva De Oliveira, Predictive power of large language models in bug severity detection: an explorative study, Master's thesis, Polytechnique Montréal, 2024. https://publications.polymtl.ca/58326/.",
}

def body_paragraphs():
    for el in body.iterchildren():
        if el.tag == qn("w:p"):
            yield Paragraph(el, d._body)
        elif el.tag == qn("w:tbl"):
            for p_el in el.iter(qn("w:p")):
                yield Paragraph(p_el, d._body)

def heading_text(p):
    s = p.style.name if p.style is not None else ""
    return p.text.strip() if s.startswith("Heading") else None

# ---- 1. find the main text range (stop at the reference list) and order of first citation
order = []
def note(key):
    if key not in order: order.append(key)

def scan(text):
    for m in re.finditer(rf"({NAME_RE}),? \(?((?:19|20)\d\d)", text):
        note(NAMES[m.group(1)])

stop = False
main_pars = []
for p in body_paragraphs():
    if heading_text(p) == "References":
        break
    main_pars.append(p)
for p in main_pars:
    scan(p.text)
assert set(order) == set(REFS), (set(REFS) - set(order), set(order) - set(REFS))
num = {k: i + 1 for i, k in enumerate(order)}

def bracket(keys):
    ns = sorted({num[k] for k in keys})
    out, i = [], 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1: j += 1
        out.append(f"{ns[i]}–{ns[j]}" if j - i >= 2 else ",".join(str(x) for x in ns[i:j + 1]))
        i = j + 1
    return "[" + ",".join(out) + "]"

def convert(text):
    def paren(m):
        items = [s for s in m.group(1).split(";")]
        keys, rest = [], []
        for it in items:
            mm = ITEM.match(it)
            if mm: keys.append(NAMES[mm.group(1)])
            else: rest.append(it.strip())
        if not keys: return m.group(0)
        s = bracket(keys)
        if rest: s += " (" + "; ".join(rest) + ")"
        return s
    text = PAREN.sub(paren, text)
    text = NARR.sub(lambda m: f"{m.group(1)} {bracket([NAMES[m.group(1)]])}", text)
    text = BARE.sub(lambda m: f"{m.group(1)} {bracket([NAMES[m.group(1)]])}", text)
    return text

for p in main_pars:
    for r in p.runs:
        if r.text and re.search(r"(19|20)\d\d", r.text):
            new = convert(r.text)
            if new != r.text: r.text = new
    # a citation split across runs: convert the paragraph text and rebuild in its first run
    if re.search(rf"({NAME_RE}),? \(?(19|20)\d\d", p.text):
        full = convert(p.text)
        if p.runs:
            p.runs[0].text = full
            for r in p.runs[1:]: r.text = ""
leftover = [p.text for p in main_pars if re.search(rf"({NAME_RE}),? \(?(19|20)\d\d", p.text)]
assert not leftover, leftover

# ---- 2. title block in Elsevier form
pars = d.paragraphs
def set_runs(p, pieces):
    for r in list(p.runs): r._r.getparent().remove(r._r)
    for text, sup, bold in pieces:
        run = p.add_run(text); run.bold = bold; run.font.superscript = sup; run.font.name = "Times New Roman"
author_p = next(p for p in pars if p.text.startswith("Meharunshiya S"))
set_runs(author_p, [("Meharunshiya S", False, True), ("a", True, False), (", Mohamed Abyaz M", False, True), ("a", True, False),
                    (", Pravin K S", False, True), ("a", True, False), (", P. A. Selvaraj", False, True), ("a,*", True, False)])
aff_p = next(p for p in pars if p.text.startswith("¹ Department"))
set_runs(aff_p, [("a", True, False), (" Department of Computer Science and Design, Kongu Engineering College, Perundurai, Erode 638060, Tamil Nadu, India", False, False)])
cor_p = next(p for p in pars if p.text.startswith("* Corresponding author"))
set_runs(cor_p, [("*", False, False), (" Corresponding author: Dr. P. A. Selvaraj, Associate Professor. E-mail address: kpsraj2001@kongu.ac.in", False, False)])

# ---- 3. abstract headings and keywords
for p in pars:
    if p.runs and p.runs[0].bold:
        lead = p.runs[0].text
        for a, b in (("Objective", "Objectives"), ("Method", "Methods"), ("Conclusions", "Conclusion")):
            if lead.strip() == a: p.runs[0].text = lead.replace(a, b)
    if p.text.startswith("Keywords"):
        kw = p.text.split("Keywords", 1)[1].strip().split(" · ")
        set_runs(p, [("Keywords: ", False, True), ("; ".join(k.strip() for k in kw), False, False)])

# ---- 4. remove Sec 3.5 (IST wants the AI declaration as a section before the references)
for i, p in enumerate(pars):
    if heading_text(p) == "3.5 Use of AI tools":
        nxt = pars[i + 1]
        p._p.getparent().remove(p._p); nxt._p.getparent().remove(nxt._p)
        break

# ---- 5. replace "Statements and Declarations" ... up to References with Elsevier end sections; new reference list
pars = d.paragraphs
i_st = next(i for i, p in enumerate(pars) if heading_text(p) == "Statements and Declarations")
i_ref = next(i for i, p in enumerate(pars) if heading_text(p) == "References")
heading2 = pars[i_st]
normal_tpl = pars[i_st + 1]
for p in pars[i_st:i_ref]:
    p._p.getparent().remove(p._p)
ref_head = d.paragraphs[[i for i, p in enumerate(d.paragraphs) if heading_text(p) == "References"][0]]
# delete old reference entries
started = False
for p in list(d.paragraphs):
    if p._p is ref_head._p: started = True; continue
    if started: p._p.getparent().remove(p._p)

def add_before(anchor, text, heading=False, bold_lead=None):
    new = copy.deepcopy(heading2._p if heading else normal_tpl._p)
    anchor._p.addprevious(new)
    para = Paragraph(new, anchor._parent)
    for r in list(para.runs): r._r.getparent().remove(r._r)
    if bold_lead:
        r = para.add_run(bold_lead); r.bold = True
    para.add_run(text)
    return para

END = [
 ("CRediT authorship contribution statement", "Meharunshiya S: Conceptualization, Methodology, Software, Investigation, Formal analysis, Writing – original draft. Mohamed Abyaz M: Data curation, Validation, Writing – review & editing. Pravin K S: Data curation, Validation, Writing – review & editing. P. A. Selvaraj: Supervision, Writing – review & editing."),
 ("Declaration of competing interest", "The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper."),
 ("Funding", "This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors."),
 ("Declaration of generative AI and AI-assisted technologies in the manuscript preparation process", "During the preparation of this work the authors used Claude (Anthropic) to help draft and edit the manuscript text. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article."),
]
for h, t in END:
    add_before(ref_head, "", heading=True).add_run(h)
    add_before(ref_head, t)
for k in order:
    p = copy.deepcopy(normal_tpl._p)
    body.find(qn("w:sectPr")).addprevious(p)
    para = Paragraph(p, d._body)
    for r in list(para.runs): r._r.getparent().remove(r._r)
    para.add_run(f"[{num[k]}] {REFS[k]}")

# remove empty runs left in headings created from the template
for p in d.paragraphs:
    if p.style.name.startswith("Heading"):
        for r in p.runs:
            if r.text == "" and len(p.runs) > 1: r._r.getparent().remove(r._r)

# ---- 6. captions: Elsevier "Fig. 1." with a closing full stop
for p in d.paragraphs:
    t = p.text
    if re.match(r"^Fig\. \d+ ", t) and p.runs:
        # first run(s) hold "Fig. N" in bold
        bold_runs = [r for r in p.runs if r.bold]
        if bold_runs: bold_runs[-1].text = bold_runs[-1].text.rstrip() + "."
        if not t.rstrip().endswith("."): p.runs[-1].text = p.runs[-1].text.rstrip() + "."

# ---- 7. tables: horizontal rules only, no vertical rules, no shading
def border(tag, val="single", sz="8"):
    e = OxmlElement(f"w:{tag}"); e.set(qn("w:val"), val)
    if val != "nil": e.set(qn("w:sz"), sz); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000")
    return e
for t in d.tables:
    tblPr = t._tbl.tblPr
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None: tblPr.remove(old)
    b = OxmlElement("w:tblBorders")
    for tag, val in (("top", "single"), ("left", "nil"), ("bottom", "single"), ("right", "nil"), ("insideH", "nil"), ("insideV", "nil")):
        b.append(border(tag, val))
    after = [tblPr.find(qn(t)) for t in ("w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription")]
    after = [e for e in after if e is not None]
    if after: after[0].addprevious(b)
    else: tblPr.append(b)
    for ri, row in enumerate(t.rows):
        for c in row.cells:
            tcPr = c._tc.get_or_add_tcPr()
            for tag in ("w:tcBorders", "w:shd"):
                e = tcPr.find(qn(tag))
                if e is not None: tcPr.remove(e)
            if ri == 0:
                tb = OxmlElement("w:tcBorders"); tb.append(border("bottom", "single", "6")); tcPr.append(tb)
d.save(OUT)
print("citations numbered:", len(order)); print(" ".join(f"{num[k]}={k}" for k in order))
