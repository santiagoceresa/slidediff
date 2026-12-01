<h1 align="center">slidediff</h1>

<p align="center">
  <b>Two versions of a lecture PDF in. One short list of what to reread out.</b>
</p>

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-blue">
  <img alt="One dependency: PyMuPDF" src="https://img.shields.io/badge/dependency-PyMuPDF-blue">
  <img alt="40 tests" src="https://img.shields.io/badge/tests-40-brightgreen">
  <img alt="About 850 lines of code" src="https://img.shields.io/badge/code-about%20850%20lines-lightgrey">
</p>

<p align="center">
  <img src="docs/slides/01-what-changed.png" width="100%"
       alt="Title slide: slidediff says what changed between two versions of a lecture PDF">
</p>

Professors re-upload slides after small edits and keep the same file name. slidediff
compares the old PDF with the new one and says what changed, in sentences:

    header/footer changed on 25 of 25 pages (first difference on page 1: "14" -> "28")
    page 9: text changed ("indepedent" -> "independent")
    3 pages inserted after old page 12 (new pages 13-15)
    page 15 (now 18): text changed ("+ (𝐸[𝑋])2" -> "−(𝐸[𝑋])2")

Below that list, the HTML report shows each change word by word.

<p align="center">
  <img src="docs/slides/b1-report.png" width="100%"
       alt="The report: a summary of four sentences, then the word diff of page 9">
</p>

Text-based PDFs only (no scans, no OCR).

## Why not compare page 5 with page 5?

One inserted slide shifts every later page, so every later page is compared with the
wrong one. On 120 randomly edited PDFs, the page-number method raised 1965 false
"text changed" reports against 37 correct ones.

<p align="center">
  <img src="docs/slides/02-page-numbers-break.png" width="100%"
       alt="Old and new version side by side: after the inserted page 13, pages 14 and 15 are wrong pairs">
</p>

## Quick start

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt        # PyMuPDF, the only runtime dependency
    .venv/bin/pip install -r requirements-dev.txt    # + pytest and typst, for tests and samples

    .venv/bin/python -m slidediff old.pdf new.pdf -o report.html
    .venv/bin/python -m slidediff old.pdf new.pdf --json      # machine-readable change list

Open `report.html` in a browser. Ready-made reports for the samples are in
[`examples/`](examples).

A live demo is included:

    ./demo.sh         # compare the two versions of the probability deck and open the report
    ./demo.sh 42      # edit the algorithms deck at random (seed 42), then let slidediff find the edits

## How it works

<p align="center">
  <img src="docs/slides/04-pipeline.png" width="100%"
       alt="Pipeline: old.pdf and new.pdf go through extract, clean, align, classify and report">
</p>

| Step | File | Job |
|---|---|---|
| 1 | [`slidediff/extract.py`](slidediff/extract.py) | read text lines and a small picture of every page (PyMuPDF) |
| 2 | [`slidediff/clean.py`](slidediff/clean.py) | set header/footer lines aside |
| 3 | [`slidediff/align.py`](slidediff/align.py) | decide which old page is which new page (Needleman-Wunsch) |
| 4 | [`slidediff/classify.py`](slidediff/classify.py) | for each matched pair: text / header-footer / looks different |
| 5 | [`slidediff/report.py`](slidediff/report.py) | the HTML report |

[`slidediff/model.py`](slidediff/model.py) holds the two record types, `Page` and
`PagePair`. The whole program is the five-line function `compare()` in
[`slidediff/__init__.py`](slidediff/__init__.py).

### Match slides before comparing them

Pages are matched with Needleman-Wunsch, the sequence alignment used for DNA, with the
Jaccard similarity of the two pages' words as the score. A diagonal step is the same
slide in both versions. A sideways step is an inserted slide.

<p align="center">
  <img src="docs/slides/07-alignment.png" width="49%"
       alt="Alignment grid: the path runs diagonally and takes one sideways step at the inserted page">
  <img src="docs/slides/08-align-flowchart.png" width="49%"
       alt="Flowchart of align.py, from counting words to the list of page pairs">
</p>

### Then three independent checks

For every matched pair: do the words differ, does the header or footer differ, do
the pixels differ? The third check catches a figure that changed while the text
stayed the same.

<p align="center">
  <img src="docs/slides/b4-classification.png" width="49%"
       alt="Activity diagram of classify.py: inserted, removed, or three checks that set three flags">
  <img src="docs/slides/10-same-words-different-picture.png" width="49%"
       alt="Two plots with identical text: only the fitted line moved">
</p>

Every file and function is explained in [`docs/walkthrough.md`](docs/walkthrough.md).
The diagrams are in [`docs/diagrams/`](docs/diagrams) as SVG.

## Does it work?

<p align="center">
  <img src="docs/slides/11-evidence.png" width="100%"
       alt="Three levels of evidence: 120 of 120, 11 of 11, 13 of 15">
</p>

| Test | slidediff | page N vs page N |
|---|---|---|
| 120 randomly edited PDFs, the edits are known | 120 of 120 lists fully correct | 12 of 120 |
| The same, with ambiguous edits left in | 114 of 120 | 0 of 120 |
| A 36-page deck written without access to the tool | all 11 edits found | |
| 15 real re-uploads from three public courses | agrees with the professor's commit message in 13 | |

We wrote the random editor ourselves, so the first row is the weakest evidence of the
three. Of the 15 real revisions, one changed only the footer and one fails: the notes
were rebuilt with another font encoding, the pages look the same, and the tool lists
78 differences for a one-word fix.

<p align="center">
  <img src="docs/slides/12-real-revision.png" width="49%"
       alt="The commit message says: add missing minus sign on pg 9. slidediff reported 0.41 becoming -0.41">
  <img src="docs/slides/13-failure.png" width="49%"
       alt="The failure: the word Differences extracts as different characters after a font change">
</p>

Read more:

- [`REPORT.md`](REPORT.md): the short report
- [`docs/real-pairs.md`](docs/real-pairs.md): all 15 real revisions, with their commits
- [`docs/hurdles.md`](docs/hurdles.md): what went wrong while building, with the real values
- [`docs/evaluation-output.txt`](docs/evaluation-output.txt): the last output of `tools/evaluate.py`

Check it yourself:

    .venv/bin/pytest -q
    .venv/bin/python tools/evaluate.py
    .venv/bin/python samples/build.py      # rebuild the sample PDFs from their sources

## Known limits

<p align="center">
  <img src="docs/slides/14-limits.png" width="100%"
       alt="Closing slide: needs extractable text, two identical slides, an extreme rewrite">
</p>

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

## What is where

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
    docs/real-pairs.md      results on 15 real revisions from three public course repositories
    demo.sh                 live demo: compare a sample pair, or edit a deck at random and find the edits
    docs/walkthrough.md     every file and function: what it does and why
    docs/diagrams/          architecture and alignment flowcharts, UML class, sequence and activity
                            diagrams as SVG; make_diagrams.py redraws them
    docs/slides/            pictures of slides from the talk, used in this README
    slidediff-presentation.pptx           short talk, editable (9 slides + 2 backup)
    slidediff-presentation-portfolio.pptx the full talk (14 slides + 6 backup); also as .pdf, and
                                          .html is its source (slides are pictures in the .pptx)
