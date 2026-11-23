# slidediff — plan (v2, after review)

Course project (Software Engineering, Bocconi). Two students must be able to read,
learn and explain every line. Simplicity is a hard requirement: plain functions,
no classes beyond two small dataclasses, no frameworks, no clever one-liners.

## What it does

`python -m slidediff old.pdf new.pdf -o report.html` (add `--json` to print the page pairs as JSON)

Takes two versions of a lecture PDF and writes one self-contained HTML report that
starts with a short change list, always in physical page numbers:

- 3 pages inserted after page 12
- page 18: text changed ("variance" -> "standard deviation")
- page 21: same text, but the page looks different (possible figure/formula change)
- page 26: only the header/footer changed
- pages 30-31 removed
- page 7 moved to page 15

Text-based PDFs only. No OCR, no GUI, no web app, no config file.

## Stack

- Python 3.10+, one runtime dependency: PyMuPDF.
- Standard library for the rest (`difflib`, `collections.Counter`, `html`, `argparse`, `json`, `base64`).
- Dev only: pytest, `typst` (pip package, to compile sample decks).
- Virtualenv already exists at `.venv` (use `.venv/bin/python`, `.venv/bin/pytest`).

## Data model (`slidediff/model.py`)

```python
@dataclass
class Page:
    number: int          # 1-based physical page number
    body: list[str]      # text lines, reading order, header/footer lines removed
    margin: list[str]    # the header/footer lines that were removed (raw text)
    image: bytes         # small RGB render of the body region only (see extract)
    width: int; height: int   # of that render, in pixels

@dataclass
class PagePair:
    old: int | None      # page number in old PDF, None = inserted
    new: int | None      # page number in new PDF, None = removed
    text_changed: bool = False
    margin_changed: bool = False   # header/footer text differs
    looks_different: bool = False  # render differs
    moved: bool = False
    diff: list = ...     # word-level diff ops for the report, empty if no text change
```

Public entry point in `slidediff/__init__.py`:
`compare(old_path, new_path) -> tuple[list[Page], list[Page], list[PagePair]]`.
Pairs are in document order and cover every page of both files exactly once.

## Pipeline (one small file each)

1. `extract.py` — PyMuPDF. Per page: text lines with vertical position
   (`page.get_text("words", sort=True)` grouped into lines), and a render about
   200 px wide, RGB. Nothing is thrown away here.
2. `clean.py` — header/footer detection per document. A line is margin text if it
   lies in the top or bottom 12% of the page AND its normalised form (each digit run
   replaced by `#`) occurs on at least half of the pages AND on at least 3 pages.
   Margin lines move from `body` to `margin`; they are still compared (raw text),
   only reported under a separate flag. The render is cropped to the middle 76% so a
   footer date never triggers "looks different".
3. `align.py` — hand-written Needleman-Wunsch over the two page lists.
   Similarity = Jaccard on word multisets (`Counter`) of `body`; two pages with no
   words are similar only if their renders match. Match score = similarity - 0.5,
   a match is allowed only if that score is > 0, gap = 0. Ties are broken in a fixed
   order so output is deterministic: of two identical pages the later one is the
   one reported as inserted/removed.
   Similarity is used ONLY to decide which pages correspond, never to decide whether
   something changed.
   After alignment: a removed page and an inserted page are relabelled `moved` only
   if their body text is exactly equal, non-empty, and that text is unique among the
   unmatched pages. Then a lone removal directly followed by a lone insertion,
   between matched pages, is joined into one pair if their similarity is at least
   0.1 (a slide rewritten too heavily to match by similarity alone; added after
   measuring, see docs/hurdles.md).
4. `classify.py` — for each matched pair set the flags independently:
   `text_changed` (ordered word lists differ after collapsing whitespace only — no
   case folding), `margin_changed`, `looks_different` (fraction of pixels whose
   colour differs by more than a tolerance exceeds a threshold; both constants named
   at the top of the file and chosen by the sweep in `tools/evaluate.py`).
   Word-level diff with `difflib.SequenceMatcher`.
5. `report.py` — if the text changed on more than half of the matched pages (a
   flowing document whose text was pushed down), show one diff of the whole text
   instead of one per page (added after measuring). Otherwise group neighbouring pairs into the summary sentences above, then one
   detail block per changed page: inline word diff (`<ins>`/`<del>`), and
   side-by-side page images (base64) when `looks_different`. Every piece of
   extracted text and every filename goes through `html.escape`. One string template.
6. `__main__.py` — argparse CLI.

## Decisions taken after review (and why)

- Animation builds are NOT collapsed. "Words of page i are a subset of page i+1"
  also matches unrelated exercise pages, and collapsing hides changes made to an
  intermediate step. Consecutive insertions are grouped in the summary instead.
- Header/footer lines are kept and compared, not deleted, so a real change near the
  bottom of a page is never silently dropped.
- No "cosmetic vs substantive" verdict: the tool states what kind of thing changed
  and lets the student judge.
- Moves need exact, unique text equality; a 0.9 similarity cannot tell a moved slide
  from a near-duplicate one.

## Proof that it works

No real old/new lecture pairs exist, so:

- `samples/<name>/` — hand-written decks, each as `v1` and a `v2` edited "as a
  professor would", compiled to `v1.pdf`/`v2.pdf`, plus `expected.json` written by
  hand from the edit, not from tool output. Format: list of
  `{"old": 12, "new": 13, "labels": ["text"]}` for every non-identical pair, labels
  from `inserted, removed, moved, text, margin, visual`.
  Three Typst slide decks (formulas, footer date, page numbers, animation builds, a
  diagram) and one exercise sheet made with a different exporter (HTML printed by
  headless Chrome) where an added paragraph reflows the following pages.
- `tools/mutate.py` — applies seeded random known edits to a PDF with PyMuPDF
  (delete page, insert page, move page, duplicate page, change footer date, replace a
  word) and saves the ground truth in the same `expected.json` format.
- `tools/evaluate.py` — runs slidediff on samples and mutated pairs, prints
  precision/recall per label (hand-edited and mutated reported separately), the
  same numbers for the naive "page N vs page N" baseline, and a sweep of the
  render tolerance/threshold.

pytest: unit tests on tiny hand-made inputs for clean / align / classify, one
end-to-end test per sample.

## Hurdle log

`docs/hurdles.md`: every real surprise met during the build, with the exact input,
what happened, what was done. Only things that actually happened; it feeds the report.

## Skipped

OCR, scanned PDFs, paragraph-level alignment across reflowed pages, moved blocks
inside a page, table diffing, packaging.
