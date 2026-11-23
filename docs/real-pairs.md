# slidediff on real revised lecture PDFs

Real old/new pairs exist in public course repositories that keep their slide PDFs
under version control: every commit that replaces a PDF is a re-upload, and the
commit message is the professor's own description of what changed.

Sources: rows a-h `github.com/rasbt/stat479-machine-learning-fs19` (STAT 479,
UW-Madison, fall 2019); rows i-n `github.com/d2l-ai/berkeley-stat-157` (STAT 157, UC
Berkeley, spring 2019; i-k are homework sheets, l-n slides); row o
`github.com/rasbt/stat451-machine-learning-fs20`. The PDFs are not copied into this repository; each row gives the two commits,
so the pair can be downloaded from
`https://raw.githubusercontent.com/<owner>/<repository>/<commit>/<path>`.
These pairs were run once, after the tool was finished; nothing was adjusted on them.

| # | File | old -> new commit | Author's commit message | What slidediff reported | Verdict |
|---|------|-------------------|-------------------------|-------------------------|---------|
| a | `01_overview/01-ml-overview__slides.pdf` (63 pages) | `9223b8f844` -> `f0f735b4fb` | finally correct office hours | page 2: text changed ("Wed" -> "Mon") | matches |
| b | `06_trees/06-trees__slides.pdf` (45 pages) | `bceb589d5c` -> `744807a1f0` | typo fix in l06 | header/footer changed on 45 of 45 pages (slide number "!5" replaced by a name-and-course line); nothing else | footer only: body text and body pixels of all 45 pages are identical in the two files, so the commit changed nothing a reader of the slides would call a typo fix |
| c | same file, 45 -> 51 pages | `744807a1f0` -> `dc3109860a` | add additional tree drawing slides | 2 pages inserted after old page 19, 4 pages inserted after old page 21 | matches |
| d | `07_ensembles/07-ensembles__slides.pdf`, 93 -> 101 pages | `23a520a64b` -> `483481dd54` | upd gradient boosting sections | insertions, removals and text changes between old pages 46 and 72, plus one inserted page and a year on the title slide | consistent |
| e | `09_eval2-ci/09-eval2-ci__slides.pdf`, 60 -> 73 pages | `e4f464122d` -> `85d5035082` | upd ci definition on pg 43 | page 34 (now 42): "By definition, a" -> "A", and a footnote with "the more precise definition" added; also 8 pages inserted at the start and 5 after old page 37 | matches, and shows the commit did more than its message says |
| f | `06_trees/06-trees__notes.pdf` (18 pages) | `b6b21bcf84` -> `1a3edb71ec` | add missing minus sign on pg 9 | page 11 (printed "Page 9"): "0.41" -> "−0.41" | matches |
| g | same file | `1a3edb71ec` -> `6d1f0c5f20` | fix grain gain | text differs on 16 of 18 pages, 78 differences listed | fails: see below |
| h | `01_overview/01-ml-overview__notes.pdf` (23 pages) | `11d4404f7a` -> `8af7d35dd0` | fix date typo in header | dates "19" -> "20"; every footnote changed from a citation key ("1samuel1959some.") to a full reference; text added on later pages | matches, and again more changed than the message says |
| i | `homeworks/homework10.pdf` (7 pages) | `4b1eba8923` -> `2c6413c24e` | fix hw10 | page 1: text changed ("decoder" -> "encoder") | matches |
| j | `homeworks/homework2.pdf` (4 pages) | `b659e0bb72` -> `9ba51dce73` | slightly update hw2 | whole-text view: "29," -> "31,", a hint sentence added, a download URL changed, plus three symbol differences ("X" -> "∑", a "√" moved) | consistent; the symbol differences are extraction noise |
| k | `homeworks/homework9.pdf` (2 pages) | `53ec5b3013` -> `687be6edb4` | update time | page 1: "4/16/2019," -> "4/18/2019," and one more | matches |
| l | `slides/1_29/3-Gradient.pdf` (32 pages) | `0d8f46ab4a` -> `f61b0f1d81` | fix type in 3-gradients | page 15: text changed ("XT" -> "X") | matches |
| m | `slides/1_31/4-Linear-Methods.pdf`, 26 -> 18 pages | `0d8f46ab4a` -> `f3476a3478` | remove softmax from 1-31 | title loses "& Logistic", pages removed at the end, two pages inserted, six small text fixes ("$10K+" -> "$100K+", "salad" -> "sold") | consistent, and more changed than the message says |
| n | `slides/1_22/1-Logistics.pdf`, 43 -> 50 pages | `c1082557bc` -> `8d2385d4cb` | update 1-logistics slides | 7 pages inserted after old page 43 | consistent |
| o | `L02/02-knn__slides.pdf` (57 pages) | `63ed55425f` -> `37c2f5461b` | fixes the errors i found during recording | page 54: same text, looks different; page 56: text changed (removed "&") | consistent |

Run time for rows a-h: between 0.4 and 1.6 seconds per pair, for up to 101 pages.

Summary of the 15 pairs: 13 agree with the commit message (8 exactly, 5 as far as
the message can be checked), 1 changed only the footer, 1 fails.

## The failure (g)

The two versions of the notes were built by LaTeX with different font encodings. The
pages look the same, but the same characters come out of PyMuPDF differently:

    old: Differences          new: Di↵erences          (the "ff" ligature)
    old: ∀⟨x, y⟩∈D            new: 8 hx, yi 2 D
    old: ∩(Outlook?           new: \ (Outlook?

slidediff compares extracted text, so it lists 78 differences and the one real fix
is lost among them. The pixel check does not rescue this: on those pages 1 to 12 of
43,200 pixels differ, which overlaps with real edits (a changed sign in a formula
changes 4 pixels in our sample). Telling "same glyphs, different encoding" from
"different glyphs" would need the shapes of the characters, in other words OCR,
which is out of scope.

### A fix we tried for (g) and rejected

Idea: a page whose extracted text differs but whose picture does not is "the same
page, stored differently", so do not report it as a text change. Measured before
writing it:

- On pair g, 13 of the 16 pages with differing text do look the same, but pages 3, 7
  and 8 also look different by 9 to 12 pixels although only the encoding changed
  there, so the noise would not go away.
- On our held-out finance deck, pages 1 and 32 have real edits (a date, "3.0" ->
  "3.1" in a table) that change fewer pixels than the threshold. The rule would have
  called two real corrections "probably just the encoding".

A rule that hides real edits to tidy up one kind of noise is a bad trade, so the
tool keeps reporting what the extracted text says.
