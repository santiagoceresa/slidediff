"""Proof of concept: what if we ignored pages for documents made of flowing text?

On an exercise sheet, one added paragraph pushes every later line down, so every
later page "changes" although nothing in it was edited. This script compares the
page-by-page word diff that slidediff shows with a single diff over all the words
of the document, and counts how many words each one marks as changed.

Usage: python tools/reflow_poc.py old.pdf new.pdf     (run from the project root)
"""
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from slidediff import compare  # noqa: E402
from slidediff.classify import word_diff  # noqa: E402
from slidediff.model import words  # noqa: E402


def changed_words(diff):
    """Number of words marked deleted plus number of words marked inserted."""
    count = 0
    for tag, old_text, new_text in diff:
        if tag != "equal":
            count += len(old_text.split()) + len(new_text.split())
    return count


old_pages, new_pages, pairs = compare(sys.argv[1], sys.argv[2])

per_page = sum(changed_words(pair.diff) for pair in pairs)

old_words = [word for page in old_pages for word in words(page.body)]
new_words = [word for page in new_pages for word in words(page.body)]
start = time.perf_counter()
whole_document = word_diff(old_words, new_words)
seconds = time.perf_counter() - start

print(f"pages with a text change:          {sum(pair.text_changed for pair in pairs)}")
print(f"words marked, page by page:        {per_page}")
print(f"words marked, whole document diff: {changed_words(whole_document)}"
      f"  ({len(old_words)} words, {seconds:.2f} s)")
for tag, old_text, new_text in whole_document:
    if tag != "equal":
        print(f"  {tag}: {old_text[:60]!r} -> {new_text[:60]!r}")
