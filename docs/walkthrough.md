# Code walkthrough

File by file: what each function does and why it is written that way. The order is
the order in which the code runs.

The whole program is this function, in `slidediff/__init__.py`:

```python
def compare(old_path, new_path):
    old_pages = clean_pages(extract_pages(old_path))
    new_pages = clean_pages(extract_pages(new_path))
    pairs = align(old_pages, new_pages)
    classify_pairs(pairs, old_pages, new_pages)
    return old_pages, new_pages, pairs
```

Four steps, one file each. `report.py` then turns the result into HTML. Each step
takes plain data and returns plain data, so each can be tested alone.

## model.py: the two records

- `Page`: one page after reading and cleaning. `number` (1-based), `body` (text
  lines without header/footer), `margin` (the header/footer lines), `image` with
  `width` and `height` (a small RGB picture of the body area).
- `PagePair`: which old page corresponds to which new page, and what changed.
  `old` or `new` is `None` when the page was inserted or removed. The flags
  `text_changed`, `margin_changed`, `looks_different`, `moved` are independent.
  `diff` holds the word-level differences.
- `words(lines)`: joins lines and splits on whitespace, so line breaks and spacing
  never count as a change.

Why dataclasses and no other classes: the data has no behaviour of its own. Two
records and plain functions are easier to read than an object hierarchy.

Why `PagePair` stores page numbers and not `Page` objects: the pair must also be
printable as JSON, and a number is what the reader of the report needs.

## extract.py: read the PDF

- `extract_pages(path)`: opens the PDF with PyMuPDF and returns one dict per page.
- `read_lines(page)`: PyMuPDF gives single words with coordinates. We group words
  that share a block and a line number into one text line, and keep the vertical
  position as a fraction of the page height (0 = top, 1 = bottom). `clean.py` needs
  that position.
- `render(page)`: draws the page 200 pixels wide as RGB bytes.

Why keep a picture at all: a figure can change while every word stays the same.

Why 200 pixels (`RENDER_WIDTH`): the picture is only compared, never shown, so it
should be small and fast. 200 is enough to see a moved line in a plot.

## clean.py: set header and footer aside

Slides repeat a header or footer on every page (course name, date, "7 / 40"). If
those lines stayed in the body, a new date would look like a text change on every
page, and page numbers would make all pages look different after an insertion.

- `normalise(line)`: replaces every run of digits with `#`, so "page 7" and
  "page 8" become the same pattern.
- `in_margin_band(y)`: true in the top or bottom 12% of the page (`MARGIN_BAND`).
- `find_margin_patterns(raw_pages)`: a line is header/footer if it is in that band
  and its pattern appears on at least half of the pages (`MIN_SHARE_OF_PAGES`) and
  on at least 3 pages (`MIN_PAGES`). It also returns the heights at which those
  lines sit.
- `rounded(y)`: rounds a height to two decimals, so tiny layout differences do not
  matter.
- `clean_pages(raw_pages)`: moves margin lines from `body` to `margin`. A line at a
  known footer height is margin even if its wording is unique: that catches a footer
  reworded on one page only.
- `crop_to_body(image, width, height)`: cuts the two margin bands off the picture,
  so a new footer date never makes a page "look different".

Why both conditions (position and repetition): position alone would catch slide
titles; repetition alone would catch a sentence that happens to recur in the body.

Why the lines are kept and not deleted: a change in the footer is still a change.
It is reported under its own flag instead of being dropped.

## align.py: which old page is which new page

This is the core. Comparing page N with page N fails as soon as one slide is
inserted, because every later page shifts.

- `similarity(...)`: Jaccard similarity on word *multisets* (`collections.Counter`):
  shared word occurrences divided by all word occurrences. "The variance measures
  the spread" against "The deviation measures the spread" shares 4 of 6, so 0.67.
  Two pages without any words are compared by their pictures instead.
- `align(old_pages, new_pages)`: Needleman-Wunsch.
  1. Count each page's words once.
  2. `match_score[i][j] = similarity - 0.5` (`SIMILARITY_CUT`), allowed only if it
     is positive. Leaving a page unmatched scores 0.
  3. Fill the table: `best[i][j]` is the best total score for the first `i` old
     pages and the first `j` new pages. Each cell takes the maximum of three
     options: removal (`best[i-1][j]`), insertion (`best[i][j-1]`), match
     (`best[i-1][j-1] + match_score`).
  4. Trace back from the bottom-right corner to recover the choices.
- `find_moves(...)`: a removed page and an inserted page with exactly the same,
  non-empty text become one "moved" pair, but only if that text is unique among the
  unmatched pages. A near-duplicate must not look like a move.
- `pair_rewritten(...)`: one removal directly followed by one insertion, between
  pages that did match, is treated as the same slide rewritten, if the two share at
  least 0.1 similarity (`REWRITTEN_CUT`). Position is extra evidence when the text
  alone is not enough.

Why Needleman-Wunsch and not a greedy "best match for each page": greedy decides
page by page and can cross matches or steal a partner from a later page. Dynamic
programming optimises the alignment of the whole document and keeps the page order.

Why word multisets and not sets: a slide that says "data" five times is different
from one that says it once.

Why subtract 0.5: with a gap score of 0, a match must be worth more than leaving
both pages unmatched. Two unrelated slides share a few common words; 0.5 keeps them
from being paired.

Why the trace-back checks insertion, then removal, then match: when two answers
score the same (two identical slides, one deleted) the output must still be
deterministic. This order reports the later copy as the removed one.

Cost: the table has `n x m` cells, so time and memory are O(n·m) for `n` old and
`m` new pages. A 200 x 200 comparison takes about 0.2 seconds.

Similarity only decides which pages correspond. It never decides whether something
changed: that is the next step.

## classify.py: what changed inside a pair

- `classify_pairs(...)`: for every matched pair sets three flags independently.
  - `text_changed`: the ordered word lists differ. Case is not ignored, because `x`
    and `X` are different symbols in a formula.
  - `margin_changed`: the header/footer words differ.
  - `looks_different`: the pictures differ.
- `images_look_different(old, new)`: counts pixels where some colour channel
  differs by more than 40 (`PIXEL_TOLERANCE`). The page looks different if more
  than 0.02% of the pixels changed (`CHANGED_PIXEL_FRACTION`).
- `word_diff(old_words, new_words)`: `difflib.SequenceMatcher` on the two word
  lists, returned as (tag, old text, new text).
- `labels(pair)`: turns the flags into the labels used by `--json` and by the
  evaluation: `inserted`, `removed`, `moved`, `text`, `margin`, `visual`.

Why `visual` is reported only when the text is unchanged: editing one word shifts
the rest of its line, so nearly every text edit changes the pixels too. Saying
"looks different" next to every text change would be noise.

Why 0.02%: our first guess was 0.5%. When the mutator drew thin lines on pages the
tool found 0 of 78. A sweep (`tools/evaluate.py`) showed that 0.02% finds all of
them with no false alarm, because a page nobody edited renders to exactly the same
pixels.

Three different comparisons, three different tools: Jaccard to match pages,
`SequenceMatcher` to show which words changed, pixel counting for pictures.

## report.py: the HTML report

- `make_report(...)`: builds the page: summary list first, then one block per
  changed page. Everything that comes from a PDF goes through `html.escape`.
- `footer_changed_everywhere(...)`: if the header/footer changed on more than half
  of the matched pages, it is said once, not once per page.
- `text_shifted_across_pages(...)`, `whole_document_diff(...)`,
  `reflow_sentences(...)`: on an exercise sheet one added paragraph pushes every
  later line down, and every later page "changes". When the text changed on more
  than half of the pages (and at least three), the report shows one diff of the
  whole text instead.
- `identical_page_notes(...)`, `same_text_pages(...)`: when a removed, inserted or
  moved page has a twin with the same text, the report says it could be either.
- `summary_sentences(...)`, `run_kind(...)`, `continues_run(...)`,
  `describe_run(...)`, `number_range(...)`: neighbouring insertions, removals and
  footer-only changes are grouped into one sentence ("3 pages inserted after old
  page 12").
- `describe_pair(...)`, `page_name(...)`, `first_text_change(...)`, `shorten(...)`:
  the sentence for one page, such as `page 15 (now 18): text changed (...)`.
- `detail_block(...)`, `diff_html(...)`, `image_html(...)`: the detail section:
  the word diff with `<del>` and `<ins>`, and pictures of both pages when the page
  looks different. Pictures are embedded as base64, so the report is one file.

## __main__.py: the command line

`main(argv)` parses the arguments with `argparse`, calls `compare`, writes the
report and, with `--json`, prints the changed pairs. PyMuPDF raises a `RuntimeError`
subclass for a missing or broken file; it is caught and printed as one line.

## tools/: how we know it works

- `mutate.py`: makes a randomly edited copy of a PDF (delete, insert or move a
  page, delete a word, draw a line) and writes down what it did.
- `evaluate.py`: runs slidediff and the naive "page N against page N" method on
  hand-edited samples, a held-out deck and 120 mutated PDFs, and counts hits, false
  alarms and misses per label. It also sweeps the thresholds.
- `reflow_poc.py`: the measurement behind the whole-text view (547 words marked
  page by page, 71 with one diff).

Tests (`tests/`, 40 of them) cover each step on tiny hand-made inputs, plus an
end-to-end run that builds two PDFs and checks the result.

## Questions we expect

**Why not use an existing diff tool?** Text diffs work on lines of one file. Here
the unit is a page, pages move, and a picture can change without any text.

**Why PyMuPDF?** It gives words with coordinates and renders pages, both needed,
in one dependency.

**What is the complexity?** O(n·m) cells in the alignment table; each similarity
costs the size of the two pages' vocabularies.

**How were the thresholds chosen?** 0.5 and 12% were first guesses that the
evaluation did not contradict; `tools/evaluate.py` prints a sweep of the similarity
cut. The pixel threshold was changed after a measured failure. 0.1 rests on three
slides, and we say so.

**How do you know the results are not tuned to your own samples?** Three levels of
evidence: our own samples (used for tuning), one deck written without access to the
tool and run once on frozen code (11 of 11 edits), and 15 real revisions from
public course repositories (13 agree with the professor's commit message).

**Where does it fail?** Scanned PDFs (no OCR); two identical slides; a slide
rewritten almost completely; and a PDF rebuilt with another font encoding, where
the same visible text extracts as different characters (`docs/real-pairs.md`).
