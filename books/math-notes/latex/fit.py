"""Shrink the displays that run far into the margin.

Reads the pdflatex log, finds overfull lines wider than LIMIT pt, wraps the display that holds each one
in an adjustbox (max width = line width), and rewrites the .tex in place. Run after a full compile;
then compile again. Repeat until it reports nothing to fix.
"""
import re, sys, pathlib

LIMIT = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
tex_p, log_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
text = tex_p.read_text()
log = log_p.read_text(errors="replace")

targets = sorted({int(m.group(2)) for m in re.finditer(
    r"Overfull \\hbox \(([0-9.]+)pt too wide\) [a-z ]*?lines? (\d+)", log) if float(m.group(1)) > LIMIT})

lines = text.split("\n")
starts = [0]
for l in lines:
    starts.append(starts[-1] + len(l) + 1)

PAIRS = [(r"\[", r"\]"), (r"\begin{align*}", r"\end{align*}"), (r"\begin{equation*}", r"\end{equation*}")]

def enclosing(ln):
    a, b = starts[ln - 1], starts[ln]
    best = None
    for op, cl in PAIRS:
        i = text.rfind(op, max(0, a - 6000), b)
        while i != -1:
            if op == r"\[" and i > 0 and text[i - 1] == "\\":
                i = text.rfind(op, max(0, a - 6000), i)
                continue
            j = text.find(cl, i + len(op))
            while op == r"\[" and j != -1 and text[j - 1] == "\\":
                j = text.find(cl, j + 1)
            if j != -1 and j + len(cl) >= a and text[i:j].count(op) == 1:
                if best is None or i < best[0]:
                    best = (i, j + len(cl), op, cl)
                break
            i = text.rfind(op, max(0, a - 6000), i)
    return best

spans = {}
for ln in targets:
    e = enclosing(ln)
    if not e:
        print(f"  line {ln}: no display found, left as is")
        continue
    i, j, op, cl = e
    inner = text[i + len(op): j - len(cl)]
    if "\\label" in inner or "\\tag" in inner or "\\intertext" in inner or "adjustbox" in inner:
        print(f"  line {ln}: display has label/tag/intertext, left as is")
        continue
    spans[(i, j)] = (op, inner)

for (i, j), (op, inner) in sorted(spans.items(), reverse=True):
    body = inner.strip()
    if op == r"\begin{align*}":
        body = r"\begin{aligned}" + body + r"\end{aligned}"
    elif op == r"\begin{equation*}":
        pass
    new = ("\\begin{center}\\begin{adjustbox}{max width=\\linewidth}$\\displaystyle " + body +
           "$\\end{adjustbox}\\end{center}")
    text = text[:i] + new + text[j:]

tex_p.write_text(text)
print(f"wrapped {len(spans)} displays (overfull > {LIMIT}pt at {len(targets)} log lines)")
