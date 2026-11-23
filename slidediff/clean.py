"""Step 2: separate header/footer lines from the body of each page.

Lecture slides repeat the same header/footer on every page (course name, date,
"page 7 of 40"). If we left those lines in the body, a new date in the footer would
look like a text change on every page. A line counts as header/footer when it sits
near the top or bottom edge AND (with digits ignored) it repeats on many pages of
the same document. Those lines are kept in Page.margin, so they are still compared.
"""

import re

from slidediff.model import Page

MARGIN_BAND = 0.12      # top and bottom 12% of the page height
MIN_SHARE_OF_PAGES = 0.5  # a margin line must appear on at least half of the pages...
MIN_PAGES = 3             # ...and on at least 3 pages


def normalise(line):
    """Replace every run of digits with '#', so "page 7" and "page 8" look the same."""
    return re.sub(r"\d+", "#", line.strip())


def in_margin_band(y):
    return y < MARGIN_BAND or y > 1 - MARGIN_BAND


def rounded(y):
    """The vertical position of a line, rounded so that tiny layout differences do not matter."""
    return round(y, 2)


def find_margin_patterns(raw_pages):
    """Return (patterns, heights): the normalised header/footer lines and where they sit."""
    pages_containing = {}  # normalised line -> number of pages it appears on
    for raw_page in raw_pages:
        seen_on_this_page = set()
        for y, text in raw_page["lines"]:
            if in_margin_band(y):
                seen_on_this_page.add(normalise(text))
        for pattern in seen_on_this_page:
            pages_containing[pattern] = pages_containing.get(pattern, 0) + 1

    patterns = set()
    for pattern, count in pages_containing.items():
        if count >= MIN_PAGES and count >= MIN_SHARE_OF_PAGES * len(raw_pages):
            patterns.add(pattern)

    # Remember at which heights those lines sit. If the footer of one single page is
    # reworded it no longer repeats, but it is still at the footer's height.
    heights = set()
    for raw_page in raw_pages:
        for y, text in raw_page["lines"]:
            if in_margin_band(y) and normalise(text) in patterns:
                heights.add(rounded(y))
    return patterns, heights


def crop_to_body(image, width, height):
    """Keep only the rows between the two margin bands of an RGB image."""
    first_row = int(height * MARGIN_BAND)
    last_row = int(height * (1 - MARGIN_BAND))
    row_bytes = width * 3
    return image[first_row * row_bytes:last_row * row_bytes], last_row - first_row


def clean_pages(raw_pages):
    """Turn the output of extract.extract_pages into a list of Page objects."""
    patterns, heights = find_margin_patterns(raw_pages)
    pages = []
    for index, raw_page in enumerate(raw_pages):
        body = []
        margin = []
        for y, text in raw_page["lines"]:
            if in_margin_band(y) and (normalise(text) in patterns or rounded(y) in heights):
                margin.append(text)
            else:
                body.append(text)
        image, height = crop_to_body(raw_page["image"], raw_page["width"], raw_page["height"])
        pages.append(Page(index + 1, body, margin, image, raw_page["width"], height))
    return pages
