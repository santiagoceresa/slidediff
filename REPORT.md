# slidediff: what changed in the slides the professor re-uploaded?

**What it is.** A command-line tool in Python (about 850 lines, one dependency:
PyMuPDF) for students. It takes the old and the new version of a lecture PDF and
writes one HTML page that opens with a change list in sentences: "3 pages inserted
after old page 12", "page 16 (now 17): text changed", "page 26 (now 27): same text,
but the page looks different". It needs PDFs with extractable text; there is no OCR.

**Parts.** Reading the PDF (text lines with their position, and a small picture of
each page); setting header and footer lines aside; deciding which old page is which
new page; describing each matched pair; the HTML report. Beside the tool: a mutator
that edits a PDF in known ways, and a script that scores the tool against those edits.

## What turned out to be interesting

**Comparing page N with page N is worse than we expected.** On 120 randomly edited
copies of our sample documents it produced the right change list 12 times, only when
no page happened to be added or removed, and raised 1965 false "text changed" reports
against 37 correct ones. The complete tool, which aligns the two page sequences
with Needleman-Wunsch, gets all 120.

**That 120 needed the benchmark fixed as much as the tool.** The first mutated run
had 1220 false text changes, because the mutator deleted a different footer word on
each page and the footer stopped repeating. Later the last failures were questions
without an answer: if slides 10 and 11 are identical,
which one was deleted? We stopped the mutator from asking them; with them left in,
the tool gets 114 of 120 and the naive method 0. The best case came from a deck
written and edited without access to the tool. The tool disagreed with its answer
key about one moved slide; we printed both PDFs, and the slide had never moved.

**Similar text is not the only evidence that two pages are the same slide.** A slide
we rewrote scores 0.14 out of 1 on our word-overlap measure against its old self
and came out as "page 24 removed, new page 24 inserted". Position fixed it: one page gone and one page new at the same
spot is one rewritten slide. Then the first deck we had not written ourselves
dropped a quote slide and put an unrelated example in its place, and the tool
called that a text change. Those two pages overlap by 0.03, so position now counts
only from 0.1 up. That number rests on three slides.

**We got "the page looks different" wrong twice.** We compare small pictures of the
pages to catch edited figures. Fixing the typo "indepedent" shifts the rest of the
line and trips the check, so it is only reported when the words are unchanged. When we taught the mutator to draw a
thin line on a page, the tool found 0 of 78: our threshold, 0.5% of the pixels, was
a guess. A sweep showed that 0.02% finds every case, and in our samples no setting
gave a false alarm, because a page nobody edited renders to exactly the same pixels.

**Pages are the wrong unit for exercise sheets.** We added one paragraph to an
exercise sheet and changed one number. Everything after the paragraph moves down,
so page by page the tool flagged pages 2 to 5 and marked 547 words. One diff over
all the words of the document marks 71: the paragraph and the number. On a slide
deck that single diff is worse (a moved slide counts twice), so the report switches to the whole-text view only
when the text changed on more than half of the matched pages.

**Real re-uploads exist, in git.** For most of the project we believed there were
no real old/new pairs to test on. Then we noticed that course repositories which
commit their slide PDFs keep every re-upload, with the professor's commit message
describing the change. On 15 revisions from three courses the tool agrees with the
message in 13: for "add missing minus sign on pg 9" it says `"0.41" -> "−0.41"`
on the page printed "Page 9", for "fix hw10", `"decoder" -> "encoder"`. Three times
it showed that the commit did far more than its message admits. One pair fails in
a way our own samples could not have shown: the notes were rebuilt by LaTeX with
another font encoding, the pages look the same, but "Differences" now extracts as
"Di↵erences". The tool lists 78 differences for a one-word fix (`docs/real-pairs.md`).

## What the numbers do not show

Five of our six own documents were used to adjust the tool; only the last, a
36-page deck with 11 real edits, was run once on frozen code (all 11 found). The
15 real pairs come from three courses published by two GitHub accounts. When one of two slides with identical
text disappears, the report says it could be either.
