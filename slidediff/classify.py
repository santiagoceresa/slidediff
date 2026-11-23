"""Step 4: decide what changed inside each pair of corresponding pages.

Three independent checks, each answering one question:
- text_changed: are the body words different (spacing ignored, case not ignored)?
- margin_changed: is the header/footer text different?
- looks_different: do the renders differ, e.g. because a figure or formula changed?
A pair can have any combination of these flags.
"""

import difflib

from slidediff.model import words

PIXEL_TOLERANCE = 40          # a pixel changed if some colour channel differs by more than this (0-255)
# The page looks different if more than 0.02% of its pixels changed (about 5 pixels).
# Unchanged pages render to exactly the same pixels, so this can be strict: the sweep
# in tools/evaluate.py found no false alarm at this value, and 0.5% missed thin lines.
CHANGED_PIXEL_FRACTION = 0.0002


def images_look_different(old_page, new_page):
    if old_page.image == new_page.image:
        return False
    if (old_page.width, old_page.height) != (new_page.width, new_page.height):
        return True
    changed_pixels = 0
    a = old_page.image
    b = new_page.image
    for i in range(0, len(a), 3):
        red = abs(a[i] - b[i])
        green = abs(a[i + 1] - b[i + 1])
        blue = abs(a[i + 2] - b[i + 2])
        if max(red, green, blue) > PIXEL_TOLERANCE:
            changed_pixels += 1
    total_pixels = old_page.width * old_page.height
    return changed_pixels > CHANGED_PIXEL_FRACTION * total_pixels


def word_diff(old_words, new_words):
    """Return the differences as (tag, old_text, new_text); tag is equal/replace/delete/insert."""
    matcher = difflib.SequenceMatcher(None, old_words, new_words, autojunk=False)
    diff = []
    for tag, old_start, old_end, new_start, new_end in matcher.get_opcodes():
        old_text = " ".join(old_words[old_start:old_end])
        new_text = " ".join(new_words[new_start:new_end])
        diff.append((tag, old_text, new_text))
    return diff


def classify_pairs(pairs, old_pages, new_pages):
    """Set the change flags on every pair that has both an old and a new page."""
    for pair in pairs:
        if pair.old is None or pair.new is None:
            continue
        old_page = old_pages[pair.old - 1]
        new_page = new_pages[pair.new - 1]
        old_words = words(old_page.body)
        new_words = words(new_page.body)
        pair.text_changed = old_words != new_words
        pair.margin_changed = words(old_page.margin) != words(new_page.margin)
        pair.looks_different = images_look_different(old_page, new_page)
        if pair.text_changed:
            pair.diff = word_diff(old_words, new_words)


def labels(pair):
    """The kinds of change of one pair, as used by --json and the evaluation script."""
    if pair.old is None:
        return ["inserted"]
    if pair.new is None:
        return ["removed"]
    result = []
    if pair.moved:
        result.append("moved")
    if pair.text_changed:
        result.append("text")
    if pair.margin_changed:
        result.append("margin")
    # Editing one word shifts the rest of its line, so a text change nearly always
    # changes the pixels too. "visual" is only news when the text stayed the same.
    if pair.looks_different and not pair.text_changed:
        result.append("visual")
    return result
