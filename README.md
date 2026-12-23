# bibtex-dedupe

Remove duplicate BibTeX entries — the same paper exported three times
under different keys. Duplicates are detected by citation key, DOI
(including `https://doi.org/...` forms), and normalized title. The
first copy is kept; every removal is reported with its reason.
Zero dependencies.

## Try it in 1 minute

```bash
git clone https://github.com/kangrian07-wq/bibtex-dedupe
cd bibtex-dedupe
python3 bibtex_dedupe.py examples/refs.bib
# stderr: removed smith2020b: same title as smith2020
python3 bibtex_dedupe.py refs.bib -o refs-clean.bib
python3 bibtex_dedupe.py refs.bib --check   # CI gate: exit 1 if duplicates
```

## Tests

```bash
python3 -m unittest -v
```
