"""Merge Anthony's Overleaf projects into one book .tex (Letter, B&W, Lulu paperback)."""
import re, pathlib, sys

import os
# SRC: folder with the fetched Overleaf sources (see GROUPS for file names); OUT: this folder
SRC = pathlib.Path(os.environ.get("MATHBOOK_SRC", "src"))
OUT = pathlib.Path(__file__).resolve().parent

# (key, file, part title, short running title, chapter title for text before the first \part)
GROUPS = [
    ("Study Notes", [
        ("group", "group.tex", "Group Theory", "Group Theory", "Group Theory"),
        ("ring", "ring.tex", "Ring Theory and Commutative Algebra", "Ring Theory", None),
        ("module", "module.tex", "Module Theory", "Module Theory", "Modules"),
        ("field", "field.tex", "Polynomial Rings and Field Theory", "Field Theory", None),
        ("category", "category.tex", "Categories for the Working Mathematician", "Category Theory", None),
        ("topology", "topology/main.tex", "Topology", "Topology", None),
        ("folland", "folland.tex", "Measure Theory and Real Analysis", "Real Analysis", None),
        ("cellular", "cellular.tex", "Cellular Automata and Groups", "Cellular Automata", "The Game of Life"),
    ]),
    ("Research", [
        ("mobact", "mobact/main_old.tex",
         "M\\\"obius Action on Polynomial Root Distributions: Fixed Points and Iterative Stability",
         "M\\\"obius Action on Polynomials", "M\\\"obius Action on Polynomial Root Distributions"),
    ]),
    ("Works in Progress", [
        ("mobius", "mobius.tex", "Linear Fractional Transformations and M\\\"obius Transformed Polynomials",
         "Linear Fractional Transformations", None),
        ("formal", "formal.tex", "Formal Matrices", "Formal Matrices", None),
    ]),
]
SUBTITLES = {  # source line under each part title
    "ring": "after Dummit and Foote", "module": "after Dummit and Foote", "field": "after Dummit and Foote",
    "category": "after Mac Lane", "topology": "after Munkres and Hatcher", "folland": "after Folland",
    "mobact": "with B.~Russo, Farmingdale State College",
}

def strip_comment(line):
    # position of the first unescaped %
    m = re.search(r"(?<!\\)%", line)
    return line if not m else line[:m.start()]

def body_of(key, path):
    text = path.read_text()
    if key == "topology":
        text = re.sub(r"\\input\{(\w+)\}",
                      lambda m: (SRC / "topology" / f"{m.group(1)}.tex").read_text(), text)
    body = text.split("\\begin{document}", 1)[1].rsplit("\\end{document}", 1)[0]
    return body

REF = re.compile(r"\\(label|ref|eqref|pageref|autoref|cref|Cref|nameref)\{")

def transform(key, body, fallback):
    out, seen_part, pre_content = [], False, False
    lines = body.split("\n")
    # drop \part headings with nothing under them before the next \part (placeholders)
    keep = [True] * len(lines)
    part_idx = [i for i, l in enumerate(lines) if re.match(r"\s*\\part\b", strip_comment(l))]
    for a, b in zip(part_idx, part_idx[1:] + [len(lines)]):
        if all(not strip_comment(l).strip() or re.fullmatch(r"\s*\\(newpage|clearpage)\s*", strip_comment(l))
               for l in lines[a + 1:b]):
            keep[a] = False
            print(f"  {key}: dropped empty heading {lines[a].strip()[:70]}")
    for i, line in enumerate(lines):
        if not keep[i]:
            continue
        code = strip_comment(line)
        if re.search(r"\\(maketitle|tableofcontents|printindex|bibliography|bibliographystyle)\b", code):
            line = re.sub(r"\\(maketitle|tableofcontents|printindex)\b", "", line)
            line = re.sub(r"\\bibliography(style)?\{[^}]*\}", "", line)
            code = strip_comment(line)
        if re.match(r"\s*\\part\b", code):
            line = re.sub(r"\\part\b", r"\\chapter", line, count=1)
            seen_part = True
        elif not seen_part and code.strip() and not re.fullmatch(r"\s*\\(newpage|clearpage)\s*", code):
            if not pre_content:
                out.append(f"\\chapter{{{fallback}}}")
                pre_content = True
        line = REF.sub(lambda m: f"\\{m.group(1)}{{{key}:", line)
        out.append(line)
    if pre_content and fallback is None:
        sys.exit(f"{key} has text before its first \\part but no fallback chapter title")
    return "\n".join(out)

MOBACT_FIGURE = r"""\begin{figure}[H]
\centering
\begin{tikzpicture}[scale=1.1]
  \draw[->] (-3,0) -- (2.4,0) node[right] {$\operatorname{Re}$};
  \draw[->] (0,-1.8) -- (0,1.8) node[above] {$\operatorname{Im}$};
  \draw[dashed] (0,0) circle (1);
  \foreach \x/\y in {1/1, 0.5/0.5} \fill (\x,\y) circle (2.2pt);
  \foreach \x/\y in {-2/-1, -2/1} \draw[thick] (\x-0.08,\y-0.08) rectangle (\x+0.08,\y+0.08);
  \node[right] at (1.05,1) {$1+i$};
  \node[below right] at (0.5,0.5) {$\tfrac12+\tfrac i2$};
  \node[left] at (-2.1,1) {$-2+i$};
  \node[left] at (-2.1,-1) {$-2-i$};
\end{tikzpicture}
\caption{Roots of $p$ (filled dots), symmetric about the unit circle, and roots of $T_2^C(p)$ (squares), symmetric about the real axis.}
\end{figure}"""


FIXES = [  # (old, new): break the few displays that run far into the margin at this text width
    (r"\[\mu(E\cap G^c \cap F^c) + \mu(E\cap G^c\cap F) + \mu( G\cap E^c \cap F^c) + \mu( G\cap E^c\cap F)\leq \mu(E\cap F^c)+\mu( F\cap G^c)+ \mu(G\cap F^c) +  \mu( F\cap E^c) \]",
     r"\begin{multline*}\mu(E\cap G^c \cap F^c) + \mu(E\cap G^c\cap F) + \mu( G\cap E^c \cap F^c) + \mu( G\cap E^c\cap F)\\ \leq \mu(E\cap F^c)+\mu( F\cap G^c)+ \mu(G\cap F^c) +  \mu( F\cap E^c)\end{multline*}"),
    (r"    &= (r(rr_1+\Phi(m_1\otimes m_2))+ \Phi(m\otimes r_1m_2+m_1r_2), r(r_1m_2+m_1r_2)+m(rr_1+\Phi(m_1\otimes m_2)))",
     r"    &= (r(rr_1+\Phi(m_1\otimes m_2))+ \Phi(m\otimes r_1m_2+m_1r_2),\\ &\qquad r(r_1m_2+m_1r_2)+m(rr_1+\Phi(m_1\otimes m_2)))"),
    (r"    &= ((rr_1+\Phi(m\otimes m_1))r_2 + \Phi(rm_1+mr_1\otimes m_2), (rr_1+\Phi(m\otimes m_1)m_2+(rm_1+mr_1)r_2)",
     r"    &= ((rr_1+\Phi(m\otimes m_1))r_2 + \Phi(rm_1+mr_1\otimes m_2),\\ &\qquad (rr_1+\Phi(m\otimes m_1)m_2+(rm_1+mr_1)r_2)"),
    (r"         \{x\in X\mid |f_n(x)+g_n(x) -(f(x)-g(x)|\geq \epsilon\}&\subseteq \{x\in X\mid (|f_n(x)-f(x)|+|g_n(x)-g(x)|)\geq \epsilon\}\\",
     r"         &\{x\in X\mid |f_n(x)+g_n(x) -(f(x)-g(x)|\geq \epsilon\}\\ &\qquad\subseteq \{x\in X\mid (|f_n(x)-f(x)|+|g_n(x)-g(x)|)\geq \epsilon\}\\"),
    (r"         &= \{x\in X\mid |f_n(x)-f(x)|\geq \epsilon\} \cup \{x\in X\mid |g_n(x)-g(x)|\geq \epsilon\}",
     r"         &\qquad= \{x\in X\mid |f_n(x)-f(x)|\geq \epsilon\} \cup \{x\in X\mid |g_n(x)-g(x)|\geq \epsilon\}"),
]

VOLUMES = [
    dict(file="Collected Mathematical Notes - Volume I.tex", volume="Volume I", subtitle="Study Notes",
         inner="1.25in", groups=["Study Notes"], notes=False),
    dict(file="Collected Mathematical Notes - Volume II.tex", volume="Volume II", subtitle="Research Notebook",
         inner="1.15in", groups=["Research", "Works in Progress"], notes=True),
]


def main():
    base = (OUT / "base.tex").read_text().replace("%GEOMETRY%", "", 1)
    for vol in VOLUMES:
        layout = (OUT / "layout.tex").read_text().replace("%INNER%", vol["inner"])
        preamble = ("\\PassOptionsToPackage{gray}{xcolor}\n" + base + "\n" + (OUT / "extras.tex").read_text()
                    + "\n" + layout + "\n" + ((OUT / "notes.tex").read_text() if vol["notes"] else ""))
        fm = (OUT / "frontmatter.tex").read_text().replace("%VOLUME%", vol["volume"]).replace("%SUBTITLE%", vol["subtitle"])
        fm = fm.replace("%AFTERMAIN%", "\\makenotesform\\interleavetrue" if vol["notes"] else "")
        parts = [preamble, r"\begin{document}", fm]
        for group, projects in GROUPS:
            if group not in vol["groups"]:
                continue
            parts.append(f"\\bookdivision{{{group}}}")
            for key, f, title, short, fallback in projects:
                print(key)
                body = transform(key, body_of(key, SRC / f), fallback)
                if key == "mobact":
                    body = re.sub(r"\\begin\{figure\}\[H\]\s*\\centering\s*\\includegraphics\[[^]]*\]\{untitled1\.png\}\s*\\caption\{Caption\}\s*\\end\{figure\}",
                                  lambda m: MOBACT_FIGURE, body)
                    body = body.replace("Figure 1 shows the roots of $p$ in red and the roots of $T_2^C(p(z))$ in blue.",
                                        "Figure~\\ref{mobact:fig:cayley} shows the roots of $p$ and the roots of $T_2^C(p(z))$.")
                    body = body.replace("(squares), symmetric about the real axis.}", "(squares), symmetric about the real axis.}\\label{mobact:fig:cayley}")
                    body = re.sub(r"\$(\\cite\{[^}]*\})\$", r"\1", body)
                    body += "\n\\renewcommand{\\bibsection}{\\section*{References}}\n" + (OUT / "mobact.bbl").read_text()
                sub = SUBTITLES.get(key, "")
                parts.append(f"\\bookpart[{short}]{{{title}}}{{{sub}}}")
                parts.append(f"\\begingroup\n{body}\n\\endgroup")
        parts.append(r"\end{document}")
        text = "\n".join(parts)
        for old, new in FIXES:
            if text.count(old) == 1:
                text = text.replace(old, new)
        (OUT / vol["file"]).write_text(text)


if __name__ == "__main__":
    main()
