"""Step 5: write the result as one self-contained HTML file.

The top of the report is a short change list in plain sentences; neighbouring
insertions, removals and header/footer-only changes are grouped into one sentence.
Below it there is one detail block per changed page. Every piece of text that comes
from a PDF, and every file name, goes through html.escape, because a slide can
contain "<" or "&" and must never be able to inject HTML into the report.
"""

import base64
import dataclasses
import html
import os
from string import Template

import pymupdf

from slidediff.classify import labels, word_diff
from slidediff.model import words

SNIPPET_LENGTH = 40  # characters of changed text quoted in the summary
IMAGE_ZOOM = 0.6     # size of the page pictures in the report, relative to the PDF page
CONTEXT_WORDS = 12   # unchanged words shown around each change in the whole-text view

PAGE_TEMPLATE = Template("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>slidediff: $old_name vs $new_name</title>
<style>
body { font-family: sans-serif; max-width: 60em; margin: 2em auto; padding: 0 1em; line-height: 1.5; color: #222; }
h1 { font-size: 1.4em; }
section { border-top: 1px solid #ccc; padding: 0.5em 0 1em; }
del { background: #fdd; color: #900; }
ins { background: #dfd; color: #060; text-decoration: none; }
.text { background: #f7f7f7; padding: 0.5em; }
.images { display: flex; gap: 1em; }
.images figure { flex: 1; margin: 0; }
.images img { border: 1px solid #999; width: 100%; }
</style>
</head>
<body>
<h1>slidediff: <code>$old_name</code> &rarr; <code>$new_name</code></h1>
<h2>Summary</h2>
<ul>
$summary
</ul>
<h2>Details</h2>
$details
</body>
</html>
""")


def make_report(old_path, new_path, old_pages, new_pages, pairs):
    """Return the whole report as an HTML string."""
    summary = []

    # A new date in the footer changes every page. Say it once instead of once per
    # page, then carry on as if the header/footer had not changed.
    footer_sentence = footer_changed_everywhere(pairs, old_pages, new_pages)
    if footer_sentence:
        summary.append("<li>" + html.escape(footer_sentence) + "</li>")
        pairs = [dataclasses.replace(pair, margin_changed=False) for pair in pairs]

    # Text added early in a flowing document (an exercise sheet) pushes everything
    # after it down, and every later page "changes". Then pages are the wrong unit:
    # show one diff of the whole text instead of one diff per page.
    reflow_block = ""
    if text_shifted_across_pages(pairs):
        diff = whole_document_diff(old_pages, new_pages)
        for sentence in reflow_sentences(pairs, diff):
            summary.append("<li>" + html.escape(sentence) + "</li>")
        reflow_block = ("<section>\n<h3>The whole text, read as one piece</h3>\n"
                        '<p class="text">' + diff_html(diff, shorten_equal=True) + "</p>\n</section>")
        # The whole-text view replaces the per-page text diffs. A page whose text did
        # not change keeps its "looks different" flag: that is a separate finding.
        pairs = [dataclasses.replace(pair, text_changed=False, diff=[],
                                     looks_different=pair.looks_different and not pair.text_changed)
                 for pair in pairs]

    for sentence in summary_sentences(pairs):
        summary.append("<li>" + html.escape(sentence) + "</li>")
    for sentence in identical_page_notes(pairs, old_pages, new_pages):
        summary.append("<li>" + html.escape(sentence) + "</li>")
    if not summary:
        summary.append("<li>No changes: the two files have the same pages.</li>")

    details = []
    if reflow_block:
        details.append(reflow_block)
    for pair in pairs:
        if labels(pair):
            details.append(detail_block(pair, old_pages, new_pages, old_path, new_path))

    return PAGE_TEMPLATE.substitute(
        old_name=html.escape(os.path.basename(old_path)),
        new_name=html.escape(os.path.basename(new_path)),
        summary="\n".join(summary),
        details="\n".join(details),
    )


# ---------- summary ----------

def footer_changed_everywhere(pairs, old_pages, new_pages):
    """One sentence if the header/footer changed on more than half of the matched pages."""
    matched = [pair for pair in pairs if pair.old is not None and pair.new is not None]
    changed = [pair for pair in matched if pair.margin_changed]
    if not changed or len(changed) * 2 <= len(matched):
        return None
    first = changed[0]
    diff = word_diff(words(old_pages[first.old - 1].margin), words(new_pages[first.new - 1].margin))
    return (f"header/footer changed on {len(changed)} of {len(matched)} pages "
            f"(first difference on page {first.old}: {first_text_change(diff)})")


def text_shifted_across_pages(pairs):
    """True if the text changed on more than half of the matched pages (and on at least 3)."""
    matched = [pair for pair in pairs if pair.old is not None and pair.new is not None]
    changed = [pair for pair in matched if pair.text_changed]
    return len(changed) >= 3 and len(changed) * 2 > len(matched)


def whole_document_diff(old_pages, new_pages):
    """One word diff over all the body text of the old file against all of the new file."""
    old_words = []
    for page in old_pages:
        old_words.extend(words(page.body))
    new_words = []
    for page in new_pages:
        new_words.extend(words(page.body))
    return word_diff(old_words, new_words)


def reflow_sentences(pairs, diff):
    changed_pages = [str(pair.old) for pair in pairs if pair.text_changed]
    sentences = [f"the text differs on {len(changed_pages)} pages ({', '.join(changed_pages)}), "
                 "which usually means text was pushed from one page to the next. "
                 "Read as one piece of text, the changes are:"]
    for tag, old_text, new_text in diff:
        if tag != "equal":
            sentences.append("  - " + first_text_change([(tag, old_text, new_text)]))
    return sentences


def identical_page_notes(pairs, old_pages, new_pages):
    """Say so when a removed, inserted or moved page has a twin with the same text.

    Nothing in the files says which of two identical pages was removed, so the
    report must not pretend to know.
    """
    notes = []
    for pair in pairs:
        if pair.new is None or pair.moved:
            twins = same_text_pages(old_pages, pair.old)
            if twins:
                notes.append(f"note: old page {pair.old} has the same text as old page "
                             f"{twins[0]}; it could be either of them that was "
                             + ("moved" if pair.moved else "removed"))
        elif pair.old is None:
            twins = same_text_pages(new_pages, pair.new)
            if twins:
                notes.append(f"note: new page {pair.new} has the same text as new page "
                             f"{twins[0]}; either of them could be the inserted one")
    return notes


def same_text_pages(pages, number):
    """Numbers of the other pages with exactly the same (non-empty) body text."""
    text = words(pages[number - 1].body)
    return [page.number for page in pages if page.number != number and text and words(page.body) == text]


def run_kind(pair):
    """Pairs of the same kind that are next to each other share one summary sentence."""
    if labels(pair) in (["inserted"], ["removed"], ["margin"]):
        return labels(pair)[0]
    return None


def continues_run(previous, pair, kind):
    """True if pair has the same kind as the run and the next page number(s) after previous.

    The numbers matter: when a page in between was moved away, two removals can be
    neighbours in the list without being neighbouring pages.
    """
    if run_kind(pair) != kind:
        return False
    if kind == "inserted":
        return pair.new == previous.new + 1
    if kind == "removed":
        return pair.old == previous.old + 1
    return pair.old == previous.old + 1 and pair.new == previous.new + 1


def number_range(numbers):
    if len(numbers) == 1:
        return str(numbers[0])
    return str(numbers[0]) + "-" + str(numbers[-1])


def summary_sentences(pairs):
    sentences = []
    start = 0
    while start < len(pairs):
        kind = run_kind(pairs[start])
        end = start + 1
        if kind is not None:
            while end < len(pairs) and continues_run(pairs[end - 1], pairs[end], kind):
                end += 1
            sentences.append(describe_run(kind, pairs, start, end))
        elif labels(pairs[start]):
            sentences.append(describe_pair(pairs[start]))
        start = end
    return sentences


def describe_run(kind, pairs, start, end):
    """One sentence for pairs[start:end], which all have the same kind."""
    run = pairs[start:end]
    old_numbers = []
    new_numbers = []
    for pair in run:
        old_numbers.append(pair.old)
        new_numbers.append(pair.new)
    pages = "page" if len(run) == 1 else "pages"

    if kind == "inserted":
        # the last old page before the run that still exists at this place in the new file
        previous_old = None
        for pair in pairs[:start]:
            if pair.old is not None and pair.new is not None and not pair.moved:
                previous_old = pair.old
        if previous_old is None:
            where = "at the start"
        else:
            where = "after old page " + str(previous_old)
        return f"{len(run)} {pages} inserted {where} (new {pages} {number_range(new_numbers)})"

    if kind == "removed":
        return f"{pages} {number_range(old_numbers)} removed"

    # kind == "margin"
    where = f"{pages} {number_range(old_numbers)}"
    if old_numbers != new_numbers:
        where += f" (now {number_range(new_numbers)})"
    return where + ": only the header/footer changed"


def page_name(pair):
    if pair.old == pair.new:
        return f"page {pair.old}"
    return f"page {pair.old} (now {pair.new})"


def shorten(text):
    if len(text) > SNIPPET_LENGTH:
        return text[:SNIPPET_LENGTH] + "..."
    return text


def first_text_change(diff):
    """Describe the first word-level change, e.g. '"variance" -> "standard deviation"'."""
    for tag, old_text, new_text in diff:
        if tag == "replace":
            return f'"{shorten(old_text)}" -> "{shorten(new_text)}"'
        if tag == "delete":
            return f'removed "{shorten(old_text)}"'
        if tag == "insert":
            return f'added "{shorten(new_text)}"'
    return ""


def describe_pair(pair):
    """One sentence for one pair; this is also the heading of its detail block."""
    if pair.old is None:
        return f"new page {pair.new} inserted"
    if pair.new is None:
        return f"page {pair.old} removed"

    parts = []
    if pair.moved:
        parts.append(f"page {pair.old} moved to page {pair.new}")
    else:
        parts.append(page_name(pair))
    if pair.text_changed:
        changes = 0
        for tag, old_text, new_text in pair.diff:
            if tag != "equal":
                changes += 1
        text = "text changed (" + first_text_change(pair.diff)
        if changes > 1:
            text += f", and {changes - 1} more"
        parts.append(text + ")")
    # A text edit nearly always changes the pixels too, so "looks different" is only
    # worth a sentence when the text is the same. The detail block shows the pictures
    # in both cases.
    if pair.looks_different and not pair.text_changed:
        parts.append("same text, but the page looks different (possible figure/formula change)")
    if pair.margin_changed:
        if len(parts) > 1 or pair.moved:
            parts.append("header/footer changed too")
        else:
            parts.append("only the header/footer changed")
    if len(parts) == 1:
        return parts[0]  # a move and nothing else
    return parts[0] + ": " + "; ".join(parts[1:])


# ---------- details ----------

def detail_block(pair, old_pages, new_pages, old_path, new_path):
    parts = ["<section>", "<h3>" + html.escape(describe_pair(pair)) + "</h3>"]

    if pair.old is None:
        page = new_pages[pair.new - 1]
        parts.append('<p class="text">' + html.escape(" ".join(words(page.body))) + "</p>")
    elif pair.new is None:
        page = old_pages[pair.old - 1]
        parts.append('<p class="text"><del>' + html.escape(" ".join(words(page.body))) + "</del></p>")
    else:
        old_page = old_pages[pair.old - 1]
        new_page = new_pages[pair.new - 1]
        if pair.text_changed:
            parts.append('<p class="text">' + diff_html(pair.diff) + "</p>")
        if pair.margin_changed:
            parts.append("<p>Header/footer: <del>" + html.escape(" | ".join(old_page.margin))
                         + "</del> <ins>" + html.escape(" | ".join(new_page.margin)) + "</ins></p>")
        if pair.looks_different:
            parts.append('<div class="images">')
            parts.append(image_html(old_path, pair.old, f"old page {pair.old}"))
            parts.append(image_html(new_path, pair.new, f"new page {pair.new}"))
            parts.append("</div>")

    parts.append("</section>")
    return "\n".join(parts)


def diff_html(diff, shorten_equal=False):
    """The diff as HTML. With shorten_equal, long unchanged stretches are cut to their ends."""
    pieces = []
    for tag, old_text, new_text in diff:
        if tag == "equal":
            unchanged = old_text.split()
            if shorten_equal and len(unchanged) > 2 * CONTEXT_WORDS:
                old_text = (" ".join(unchanged[:CONTEXT_WORDS]) + " [...] "
                            + " ".join(unchanged[-CONTEXT_WORDS:]))
            pieces.append(html.escape(old_text))
        if tag in ("delete", "replace"):
            pieces.append("<del>" + html.escape(old_text) + "</del>")
        if tag in ("insert", "replace"):
            pieces.append("<ins>" + html.escape(new_text) + "</ins>")
    return " ".join(pieces)


def image_html(path, page_number, caption):
    """Embed a picture of the page as a base64 PNG, so the report is one single file.

    The small renders kept in Page are only good for comparing; for a human we
    render the page again, larger.
    """
    with pymupdf.open(path) as document:
        pixmap = document[page_number - 1].get_pixmap(matrix=pymupdf.Matrix(IMAGE_ZOOM, IMAGE_ZOOM))
    data = base64.b64encode(pixmap.tobytes("png")).decode("ascii")
    return (f'<figure><img src="data:image/png;base64,{data}" alt="{caption}">'
            f"<figcaption>{caption}</figcaption></figure>")
