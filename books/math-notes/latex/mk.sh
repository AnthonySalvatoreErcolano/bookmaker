cd "$(dirname "$0")"
MATHBOOK_SRC=${MATHBOOK_SRC:-src} python3 build.py >/dev/null || exit 1
for V in "Volume I" "Volume II"; do
T="Collected Mathematical Notes - $V.tex"; L="out/Collected Mathematical Notes - $V.log"
comp() { for i in $(seq 1 $1); do pdflatex -interaction=nonstopmode -output-directory=out "$T" > "out/run-$V.txt" 2>&1; done; }
comp 1
for r in 1 2; do python3 fit.py "$T" "$L" 20; comp 1; done
comp 2
echo "== $V errors: $(grep -c '^!' "$L")"; grep -m8 -A3 '^!' "$L"
echo overfull: $(grep -c 'Overfull \\hbox' "$L"); grep 'Overfull \\hbox' "$L" | awk -F'[(p]' '{print $2+0}' | sort -rn | head -3 | tr '\n' ' '; echo
pdfinfo "out/Collected Mathematical Notes - $V.pdf" | grep -E 'Pages'
done
