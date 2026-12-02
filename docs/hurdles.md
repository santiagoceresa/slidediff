# Hurdle log

Real surprises met while building slidediff, with the exact input, what happened,
and what was done. Nothing here is hypothetical.

## PyMuPDF's FileNotFoundError is not Python's FileNotFoundError

- Input: `pymupdf.open("nope.pdf")` (PyMuPDF 2.1, MuPDF 1.28.6).
- What happened: it raises `pymupdf.FileNotFoundError`, whose class hierarchy is
  `RuntimeError -> Exception`; it is *not* the built-in `FileNotFoundError`
  (an `OSError`). A broken file (`bad.pdf` containing the text "not a pdf") raises
  `pymupdf.FileDataError`, also a `RuntimeError` subclass.
- What we did: the CLI catches `RuntimeError` around `compare()` and prints
  `slidediff: <message>` with exit code 1. Test: `test_command_line_missing_file`.

## A text edit almost always also makes the page "look different"

- Input: one 400 x 300 pt page, text at 11 pt, rendered 200 px wide and cropped to
  200 x 114 = 22800 px. Changing "The variance measures spread around the mean" to
  "The standard deviation measures spread around the mean".
- What happened: 242 pixels changed (1.06%), above the 0.5% threshold, so the pair
  got `["text", "visual"]` instead of the `["text"]` the end-to-end test expected.
  Even "variance" -> "Variance" changed 211 px (0.93%), because the wider capital
  letter shifts the rest of the line. Adding a final period changed 1 px. At 24 pt
  the same two edits changed 775 px (3.4%) and 924 px (4.05%).
- What we did: kept our design rule that the three flags are set independently and
  changed the test expectation to `["text", "visual"]`. Consequence: no choice of
  the tolerance/threshold can separate "text changed" from "figure changed" on a
  page whose text changed, so hand-written `expected.json` files must either list
  `visual` next to most `text` edits, or the evaluation will count it as a false
  positive. The report words it as "the page also looks different".

## A one-word edit on a very short slide is not matched

- Input: old page "The variance measures spread", new page "The standard deviation
  measures spread" (footer lines removed as margin).
- What happened: Jaccard similarity = 3 shared words / 6 words in the union = 0.5
  exactly, so the match score 0.5 - 0.5 = 0 is not > 0. The report said
  "page 2 removed" and "1 page inserted after old page 2" instead of
  "page 2: text changed".
- What we did: nothing; this is our design rule (a match must score > 0). Slides with
  only a title and a few words are where this happens.

## Summary merged two removals that were not neighbours

- Input: old pages 4, 5, 6 with old page 5 moved to new page 3 and the footer page
  number changing on old pages 4 and 6.
- What happened: after the move is joined into one pair, the header/footer-only
  pairs for old pages 4 and 6 were next to each other in the list, and the summary
  said "old pages 4-6 (now 7-8): only the header/footer changed", although page 5
  was not part of it.
- What we did: a run in the summary now continues only if the page numbers also
  continue (`continues_run` in report.py). Tests in `tests/test_report.py`.

## Words past the page edge are not extracted

- Input: a generated 400 pt wide page whose fourth line grew by three words, so its
  last word "w325" started at x = 403.
- What happened: `page.get_text("words")` clips to the page rectangle by default, so
  "w325" disappeared from the new page and the diff showed it as deleted. With
  `clip=pymupdf.INFINITE_RECT()` it is returned.
- What we did: nothing; text outside the page is invisible to a reader, so not
  reporting it is the behaviour we want. Worth knowing when building test PDFs.

## Rewritten slides fall below the 0.5 similarity cut

- Input: first run on the hand-made samples (the samples were still being built at the time). `samples/algorithms` page 24 ("Dynamic programming:
  the idea ..." rewritten as "The core of dynamic programming ...") has similarity
  0.14; `samples/regression` page 15 ("Outliers and leverage ...", two bullets
  reworded) has similarity 0.281.
- What happened: both came out as one removed plus one inserted page, while
  `expected.json` says `text` (and `visual`) on the same page number.
- What we did: nothing in code yet; this is the SIMILARITY_CUT rule from our design
  working as specified. It is the evaluation's job to show how often this happens.

## Two old pages with identical text: the tie-break picks the first

- Input: `samples/regression/v1.pdf` pages 10 and 11 have exactly the same body text
  ("Example: house prices ..."); v2 keeps one copy as page 11.
- What happened: both alignments have the same score, and the fixed tie-break (in
  document order a removal comes first) reported old page 10 as removed and matched
  old 11 to new 11. `expected.json` says old page 11 was removed.
- What we did: nothing; from the text alone the two answers are equally right.

## samples/: building the test data

- Typst formula extraction (PyMuPDF `page.get_text()`). Input `$ P(A^c) = 1 - P(A) $` extracts as `𝑃(𝐴𝑐) = 1 −𝑃(𝐴)`: letters become Unicode math italic (U+1D443 ...), the exponent `c` is flattened into `𝐴𝑐`, spacing around the minus is uneven. `$ P(B_j | A) = (P(A|B_j)P(B_j)) / (sum ...) $` extracts as `𝑃(𝐵𝑗| 𝐴) =\n𝑃(𝐴| 𝐵𝑗)𝑃(𝐵𝑗)\n∑𝑛\n𝑖=1 𝑃(𝐴| 𝐵𝑖)𝑃(𝐵𝑖)`: fraction numerator and denominator are on separate lines, sum limits split out. A sign change shows as `... + (𝐸[𝑋])2` vs `... −(𝐸[𝑋])2`.
- Typst footer text comes last in `get_text()` of each page: `Probability and Statistics – Bocconi University\n14 October 2026\n11 / 25\n`. Typst turns `--` in the source into an en dash, so the text has `–` not `--`. Footer cells (left/center/right grid) come out one per line, not on one line.
- Page count shifted unexpectedly: regression v2 compiled to 22 pages instead of the planned 21. The "Outliers and leverage" slide with a 6.2 cm plot plus 3 bullets overflowed, and the third bullet ("Report the fit with and without the point.") landed on its own page 16. Fixed by cutting the slide to 2 bullets; v2 is now 21.
- Exercise sheet: at 12pt with 2.2 cm margins, headless Chrome printed only 3 A4 pages (v1 and v2). Raised to 15pt, line-height 1.65, 2.5 cm margins to get 5 pages. In v1, page 1 ends exactly at the first paragraph of Exercise 2 ("... daily output."), so the added paragraph in v2 starts page 2 and page 1 stays identical; only pages 2-5 change.
- Build slides: each reveal step is a full page with the same title, so consecutive build pages share most text (`Breadth-first search` pages 15-19, each adding one bullet). Footers have no page number in the algorithms and regression decks on purpose, otherwise a moved or shifted slide could not stay byte-identical.

## After the first evaluation run: what the numbers changed

These entries follow up on the ones above, once `tools/evaluate.py` existed.

- "visual" next to every text edit. Resolved in `labels()`: `visual` is reported
  only when the text is unchanged. The flag itself is still set, so the report still
  shows the two page pictures. In `samples/probability` the typo fix on page 9
  ("indepedent" -> "independent") trips the pixel check, while the sign change in the
  variance formula on page 15 (`+ (𝐸[𝑋])2` -> `−(𝐸[𝑋])2`) does not: a one-glyph
  formula edit is invisible to the render comparison at 200 px and is only caught
  because the glyph is also text.
- Rewritten slides. First evaluation on the four hand-edited samples: 41 hits,
  5 false alarms, 3 misses. Lowering SIMILARITY_CUT does not fix it (0.2 gives
  42 / 3 / 2; page 24 of `algorithms` has similarity 0.14). Added `pair_rewritten`
  in align.py: one removal directly followed by one insertion, between matched
  pages, is treated as the same slide. Hand-edited samples went to 44 / 0 / 0.
  The price shows on the mutated pairs: when the mutator deletes a page and inserts
  an unrelated one at the same spot, slidediff now says "text changed" (5 insertions
  and 5 removals missed out of 120 and 109).
- Identical neighbouring pages. The trace-back order was changed to insertion,
  removal, match, so that of two identical pages the later one is the copy reported
  as removed. It is a convention, not knowledge: 3 of the 13 mutated pairs that are
  not fully correct are `samples/regression` pages 10/11, where the mutator moved or
  edited one copy and slidediff picked the other.
- The mutator was wrong before the tool was. First mutated run: `text` precision
  0.07 (1220 false alarms) and 57 of 65 moves missed. Cause: the mutator deleted a
  *random* footer word on each page, so no footer line repeated on half of the pages
  of the new file any more, `clean.py` stopped recognising it as footer, and it was
  compared as body text. A real footer edit is the same on every page; the mutator
  now deletes the same word everywhere (text precision 0.94, 55 of 65 moves found).
  The weakness is real though: a footer that changes on one page only is reported
  as `text` plus `margin`.
- Small documents are ambiguous. 10 of the 13 imperfect mutated pairs are the 5-page
  exercise sheet with 5 random edits: e.g. seed 2 removes pages 1, 2 and 4 and moves
  page 5 to the front; "page 3 moved" and "page 5 moved" describe the same two
  remaining pages equally well, and slidediff picks the other one.
- Flowing text. `samples/exercises`: one paragraph added on page 2 and `370` changed
  to `380` on page 5. Page by page, slidediff reports text changes on pages 2-5 and
  marks 547 words; a single diff over all 1157 words of the document marks 71 (the
  paragraph and the number). On the `algorithms` slide deck it is the other way
  round: 63 words page by page, 165 with the whole-document diff, because a moved
  slide counts as deleted here and inserted there (`tools/reflow_poc.py`).
- Report noise. With the footer date changed, the first report for
  `samples/probability` had 7 summary lines and 25 detail blocks that said the same
  thing. A header/footer change on more than half of the matched pages is now one
  sentence; the summary went to 4 lines.
- A code review found a wrong sentence: old `[A,B,C,D]`, new `[A,X,Y,D]`
  gave "2 pages inserted after old page 3" although pages 2-3 were removed. The
  insertion is now placed after the last old page that still has a partner.

## After the second evaluation run (figure edits, footer gap, held-out deck)

The counts in the section above (67 of 80, 5 cases) are from before these changes;
the current ones are in `docs/evaluation-output.txt`.

- The "looks different" check had only ever been tested on one slide. We added a
  figure edit to the mutator (one straight line, 3% to 30% of the page width, 2 pt
  thick, drawn in the body). With the threshold at 0.5% of the pixels slidediff found
  0 of 78 in the first run; the hand-made regression line had passed only because
  moving a line changes two long lines at once. The sweep over hand-edited plus
  mutated pairs: 0.5% finds 1 of 98, 0.1% finds 58, 0.02% finds 98, and no setting
  gave a single false alarm, because a page that was not edited renders to exactly
  the same pixels. CHANGED_PIXEL_FRACTION is now 0.0002.
- Footer reworded on a single page. `clean.py` now also remembers the heights at
  which header/footer lines sit; a line at one of those heights is margin even if its
  wording appears once (`test_footer_reworded_on_one_page_is_still_margin`).
- Held-out deck (`samples/heldout`, 42 pages on capital budgeting, printed from HTML
  by Chrome, written and edited without access to the tool).
  It was run once and nothing was adjusted afterwards. Of its 11 edits, 9 are
  reported as expected: the date in 40 footers and on the title slide, a moved slide,
  three corrected numbers, a redrawn chart with unchanged labels, one removed slide,
  one added reveal step. The two misses are one event: the professor dropped a quote slide (old page 7)
  and put a new example at the same place (new page 7); slidediff reports "page 7:
  text changed". That is the position rule from `pair_rewritten` doing what we
  feared it would.
- Mutated pairs now: 93 of 100 fully correct (five documents x 20 seeds). The 7
  others: 5 on the five-page exercise sheet and 2 on `samples/regression` with its
  two identical pages; 3 of the 7 are the same "removed + inserted at one spot read
  as rewritten" case, 4 are a different but equally valid choice of which page moved.
- Not fixed, on purpose. Titles like "Exercise 1" ... "Exercise 9" in the top band of
  at least half of the pages are taken for a header, because with digits masked they
  look like "page 1" ... "page 9". Masking digits only in footers would fix that but
  would turn a page number printed at the top into a text change on every page after
  an insertion, which is worse. And with duplicates (`A A B` -> `A B A`) the tool
  names one of the two identical pages as the moved one; either answer is right.

## Third round: closing what the second round left open

The counts in the two sections above are history; current ones are in
`docs/evaluation-output.txt`.

- Replaced or rewritten? The first held-out deck's miss (quote slide dropped, example
  slide put in its place, reported as "page 7: text changed") has similarity 0.032.
  The two slides we really rewrote have 0.14 and 0.281. `pair_rewritten` now joins a
  lone removal and insertion only if their similarity is at least 0.1
  (REWRITTEN_CUT). That number rests on three slides. Because the first held-out
  deck was used for it, it now counts as one of the samples we adjusted on.
- Second held-out deck (`samples/heldout2`, 36 pages on operating systems, 4:3,
  Chrome, 12 edits, same rules: its author could not read the tool). Run once with
  the code frozen. slidediff disagreed with the answer key on one entry: the key
  said "Thrashing" moved from page 29 to 30. Printing both PDFs showed that the
  slide already came right after "Effective access time" in v1; the author's edit
  11 had changed nothing. The other 11 edits were all reported as expected: a
  reworded slide, a typo, corrected numbers, a figure redrawn with the same labels,
  one slide replaced by a different one (removed + inserted, the case that failed
  before), two insertions, two removals, a header renamed on some pages only.
  expected.json was corrected and the correction is noted in its `edits.md`.
- Benchmark questions that had no right answer. The 7 imperfect mutated pairs of
  the second round were all cases where the mutator's "truth" was one of two equally
  good descriptions. The mutator now (a) leaves pages alone whose text also appears
  on another page, (b) moves a page past at least three others, never a neighbour
  swap, (c) never deletes the only word of a slide; and the evaluation makes about
  one edit per six pages instead of five edits on any document. Result: 120 of 120
  mutated pairs fully correct; the naive method gets 12 of 120 (pairs whose edits
  happened to add or remove no page).
- Exercise sheets. The whole-text diff from `tools/reflow_poc.py` is now in the
  report: when the text changed on more than half of the matched pages (and at least
  three), the report shows one diff of the whole text, with long unchanged stretches
  cut, instead of one diff per page. `examples/exercises.html` went from four
  "page N: text changed" lines to two changes: the added paragraph and 370 -> 380.
  None of the five slide decks triggers it.

## Last round

- Identical pages: the report now adds a note ("old page 11 has the same text as old
  page 10; it could be either of them that was removed") instead of naming one copy
  as if it knew. `examples/regression.html` shows it.
- The strict benchmark and the unfiltered one are both printed. Unfiltered means the
  mutator's first rules (five edits per document, identical pages and neighbour
  swaps allowed, a slide's only word may be deleted): slidediff 114 of 120 fully
  correct, naive 0 of 120. Strict: 120 of 120 and 12 of 120.
- Numbered titles on every page ("Exercise 1" ...) stay classified as header. A test
  (`test_numbered_titles_on_every_page_count_as_header_but_are_still_compared`)
  pins down that a changed title is still reported, as a header change.

## Real pairs, at last

- We had assumed no real old/new lecture PDFs could be had. They can: course
  repositories on GitHub that commit their slide PDFs keep every re-upload, with the
  professor's commit message as a description of the change. Fifteen such pairs from
  three courses are in `docs/real-pairs.md`. Thirteen agree with the commit message (for "add
  missing minus sign on pg 9" slidediff says page 11, printed "Page 9":
  "0.41" -> "−0.41"), one changed only the footer, one fails.
- The failure is new: two LaTeX builds of the same notes with different font
  encodings. "Differences" extracts as "Di↵erences" and `∀⟨x, y⟩∈D` as
  `8 hx, yi 2 D` in the newer file, so 78 differences are listed for a one-word fix.
  None of our own samples could have shown this, because we built each pair with one
  tool on one machine.
- Two of the eight commits changed far more than their message says (8 pages added
  at the front for "upd ci definition on pg 43"; all footnote references rewritten
  for "fix date typo in header").
- One zsh trap while fetching them: a shell variable named `path` replaces `PATH`,
  and the next command was `command not found: head`.
