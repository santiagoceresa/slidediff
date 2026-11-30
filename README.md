# slidediff

Tells you what changed between two versions of a lecture PDF, in sentences:

    header/footer changed on 25 of 25 pages (first difference on page 1: "14" -> "28")
    page 9: text changed ("indepedent" -> "independent")
    3 pages inserted after old page 12 (new pages 13-15)
    page 15 (now 18): text changed ("+ (𝐸[𝑋])2" -> "−(𝐸[𝑋])2")

Text-based PDFs only (no scans, no OCR).

## Setup

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt        # PyMuPDF, the only runtime dependency
    .venv/bin/pip install -r requirements-dev.txt    # + pytest and typst, for tests and samples

## Use

    .venv/bin/python -m slidediff old.pdf new.pdf -o report.html
    .venv/bin/python -m slidediff old.pdf new.pdf --json      # machine-readable change list

Open `report.html` in a browser. Ready-made reports for the samples are in `examples/`.

## How it is organised

    slidediff/extract.py    read text lines and a small picture of every page (PyMuPDF)
    slidediff/clean.py      set header/footer lines aside
    slidediff/align.py      decide which old page is which new page (Needleman-Wunsch)
    slidediff/classify.py   for each matched pair: text / header-footer / looks different
    slidediff/report.py     the HTML report
    slidediff/model.py      the two record types, Page and PagePair
    tests/                  pytest unit tests and an end-to-end test
    samples/                old/new pairs with the expected change list: four written by us,
                            heldout and heldout2 written without looking at the tool
    tools/mutate.py         makes a randomly edited copy of a PDF and records the edits
    tools/evaluate.py       scores slidediff and "page N vs page N" against the known edits
    tools/reflow_poc.py     experiment: page-by-page diff vs one diff over the whole document
    docs/hurdles.md         log of what went wrong while building, with the real values
    docs/evaluation-output.txt   last output of tools/evaluate.py
    docs/real-pairs.md      results on eight real revisions from a public course repository
    demo.sh                 live demo: compare a sample pair, or edit a deck at random and find the edits
    docs/walkthrough.md     every file and function: what it does and why
    docs/diagrams/          architecture and alignment flowcharts, UML class, sequence and activity
                            diagrams as SVG; make_diagrams.py redraws them
    slidediff-presentation.pptx           short talk, editable (9 slides + 2 backup)
    slidediff-presentation-portfolio.pptx the full talk (14 slides + 6 backup); also as .pdf, and
                                          .html is its source (slides are pictures in the .pptx)

## Check it

    .venv/bin/pytest -q
    .venv/bin/python tools/evaluate.py
    .venv/bin/python samples/build.py      # rebuild the sample PDFs from their sources

## Known limits

- No OCR: a scanned PDF has no text, so only "looks different" can fire.
- Flowing documents (exercise sheets): when text added early pushes everything down,
  the report switches to one diff of the whole text. Page numbers of the individual
  changes are then not given.
- A slide rewritten so heavily that less than a tenth of its words survive is
  reported as one slide removed and one inserted.
- Two identical slides: nothing in the files says which copy was removed or moved.
  The report adds a note saying it could be either.
- Numbered titles in the top 12% of most pages ("Exercise 1", "Exercise 2", ...) are
  treated as a header. A changed title is still reported, as a header change.
- A PDF rebuilt with a different font encoding extracts the same visible text as
  different characters, and is reported as changed all over (`docs/real-pairs.md`, pair g).
