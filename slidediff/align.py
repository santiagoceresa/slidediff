"""Step 3: decide which old page corresponds to which new page.

Pages cannot simply be compared by number: one inserted slide shifts every later
page. We use the Needleman-Wunsch algorithm (the classic sequence alignment from
biology) on the two lists of pages. It finds the order-preserving matching with the
highest total score, where matching two pages scores (similarity - 0.5) and leaving
a page unmatched (an insertion or removal) scores 0.

Similarity is only used to decide which pages correspond. Whether a matched pair
actually changed is decided later, in classify.py.
"""

from collections import Counter

from slidediff.classify import images_look_different
from slidediff.model import PagePair, words

SIMILARITY_CUT = 0.5  # pages less similar than this are never matched by text alone
REWRITTEN_CUT = 0.1   # ...unless they sit at the same spot and are at least this similar


def similarity(old_counts, new_counts, old_page, new_page):
    """Jaccard similarity of the two pages' word multisets, between 0 and 1."""
    shared = sum((old_counts & new_counts).values())
    total = sum((old_counts | new_counts).values())
    if total == 0:
        # Neither page has any words (e.g. a full-page picture): compare the renders.
        # shortcut: each such comparison loops over all pixels (~15 ms), fine for a few
        # picture-only pages, slow for a deck made only of pictures (out of scope: no OCR).
        if images_look_different(old_page, new_page):
            return 0.0
        return 1.0
    return shared / total


def align(old_pages, new_pages):
    """Return the list of PagePairs, in document order, covering every page once."""
    n = len(old_pages)
    m = len(new_pages)

    # Count each page's words once, not once per comparison.
    old_counts = []
    for page in old_pages:
        old_counts.append(Counter(words(page.body)))
    new_counts = []
    for page in new_pages:
        new_counts.append(Counter(words(page.body)))

    # match_score[i][j]: score for matching old page i+1 with new page j+1, None if not allowed.
    match_score = []
    for i in range(n):
        row = []
        for j in range(m):
            score = similarity(old_counts[i], new_counts[j], old_pages[i], new_pages[j]) - SIMILARITY_CUT
            if score > 0:
                row.append(score)
            else:
                row.append(None)
        match_score.append(row)

    # Fill the table: best[i][j] is the best total score for the first i old pages
    # and the first j new pages. Leaving a page unmatched costs nothing (gap = 0).
    best = []
    for i in range(n + 1):
        best.append([0.0] * (m + 1))
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            options = [best[i - 1][j], best[i][j - 1]]  # removal, insertion
            if match_score[i - 1][j - 1] is not None:
                options.append(best[i - 1][j - 1] + match_score[i - 1][j - 1])
            best[i][j] = max(options)

    # Trace back from the bottom-right corner to see which choices gave the best score.
    # Several choices can give the same score (typically two identical slides in a
    # row, one of which was deleted). We always try them in the same order, so the
    # output is the same for the same input: insertion, then removal, then match.
    # Walking backwards, this means that of two identical slides the LATER one is
    # reported as the inserted/removed copy, and that a removal comes before an
    # insertion in the final list.
    pairs = []
    i = n
    j = m
    while i > 0 or j > 0:
        if j > 0 and best[i][j] == best[i][j - 1]:
            pairs.append(PagePair(old=None, new=j))
            j -= 1
        elif i > 0 and best[i][j] == best[i - 1][j]:
            pairs.append(PagePair(old=i, new=None))
            i -= 1
        else:
            pairs.append(PagePair(old=i, new=j))
            i -= 1
            j -= 1
    pairs.reverse()

    pairs = find_moves(pairs, old_pages, new_pages)
    return pair_rewritten(pairs, old_pages, new_pages)


def find_moves(pairs, old_pages, new_pages):
    """Join a removed page and an inserted page into one 'moved' pair.

    Only when both have exactly the same, non-empty body text, and no other
    unmatched page has that text: a near-duplicate slide must not look like a move.
    """
    removed_by_text = {}   # body text -> old page numbers of removed pages with that text
    inserted_by_text = {}  # body text -> new page numbers of inserted pages with that text
    for pair in pairs:
        if pair.new is None:
            text = " ".join(words(old_pages[pair.old - 1].body))
            removed_by_text.setdefault(text, []).append(pair.old)
        elif pair.old is None:
            text = " ".join(words(new_pages[pair.new - 1].body))
            inserted_by_text.setdefault(text, []).append(pair.new)

    moved_from = {}  # new page number -> old page number it was moved from
    for text, old_numbers in removed_by_text.items():
        new_numbers = inserted_by_text.get(text, [])
        if text != "" and len(old_numbers) == 1 and len(new_numbers) == 1:
            moved_from[new_numbers[0]] = old_numbers[0]

    result = []
    for pair in pairs:
        if pair.new is None and pair.old in moved_from.values():
            continue  # this removal is reported as part of the move below
        if pair.old is None and pair.new in moved_from:
            # The moved pair takes the place of the insertion (new document order).
            result.append(PagePair(old=moved_from[pair.new], new=pair.new, moved=True))
        else:
            result.append(pair)
    return result


def pair_rewritten(pairs, old_pages, new_pages):
    """Join a lone removal that is directly followed by a lone insertion.

    A slide that was rewritten heavily shares too few words with its old version to
    be matched by similarity alone. But if exactly one page disappeared and exactly
    one appeared at the same spot, between pages that did match (or at either end
    of the document), position is extra evidence, and a much lower similarity
    (REWRITTEN_CUT) is enough. Below it the two pages have nearly nothing in common:
    one slide was replaced by another.
    """
    def is_gap(pair):
        return pair is not None and (pair.old is None or pair.new is None)

    result = []
    k = 0
    while k < len(pairs):
        before = pairs[k - 1] if k > 0 else None
        current = pairs[k]
        following = pairs[k + 1] if k + 1 < len(pairs) else None
        after = pairs[k + 2] if k + 2 < len(pairs) else None
        lone_swap = (current.new is None and following is not None and following.old is None
                     and not is_gap(before) and not is_gap(after))
        if lone_swap:
            old_page = old_pages[current.old - 1]
            new_page = new_pages[following.new - 1]
            how_similar = similarity(Counter(words(old_page.body)), Counter(words(new_page.body)),
                                     old_page, new_page)
            lone_swap = how_similar >= REWRITTEN_CUT
        if lone_swap:
            result.append(PagePair(old=current.old, new=following.new))
            k += 2
        else:
            result.append(current)
            k += 1
    return result
