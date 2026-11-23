"""slidediff: compare two versions of a lecture PDF page by page.

The pipeline is extract -> clean -> align -> classify; report.py turns the result
into HTML. compare() runs the first four steps.
"""

from slidediff.align import align
from slidediff.classify import classify_pairs, labels
from slidediff.clean import clean_pages
from slidediff.extract import extract_pages


def compare(old_path, new_path):
    """Return (old_pages, new_pages, pairs) for two PDF files."""
    old_pages = clean_pages(extract_pages(old_path))
    new_pages = clean_pages(extract_pages(new_path))
    pairs = align(old_pages, new_pages)
    classify_pairs(pairs, old_pages, new_pages)
    return old_pages, new_pages, pairs


__all__ = ["compare", "labels"]
