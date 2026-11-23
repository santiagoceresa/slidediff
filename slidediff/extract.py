"""Step 1: read a PDF with PyMuPDF.

For every page we keep the text lines with their vertical position (the next step
needs the position to find headers and footers) and a small RGB render of the page.
Nothing is thrown away here; deciding what is header/footer is clean.py's job.
"""

import pymupdf

RENDER_WIDTH = 200  # pixels; small enough to compare quickly, big enough to see a figure change


def extract_pages(path):
    """Return one dict per page: {"lines": [(y, text), ...], "image", "width", "height"}.

    y is the vertical centre of the line as a fraction of the page height
    (0 = top edge, 1 = bottom edge).
    """
    pages = []
    with pymupdf.open(path) as document:
        for page in document:
            image, width, height = render(page)
            pages.append({"lines": read_lines(page), "image": image, "width": width, "height": height})
    return pages


def read_lines(page):
    """Group the words of a page into lines, in reading order."""
    lines = []
    previous_key = None
    # Each word is (x0, y0, x1, y1, text, block_no, line_no, word_no).
    for x0, y0, x1, y1, text, block_no, line_no, word_no in page.get_text("words", sort=True):
        key = (block_no, line_no)
        if key == previous_key:
            y, line_text = lines[-1]
            lines[-1] = (y, line_text + " " + text)
        else:
            y = (y0 + y1) / 2 / page.rect.height
            lines.append((y, text))
        previous_key = key
    return lines


def render(page):
    """Render the page RENDER_WIDTH pixels wide as RGB bytes (3 bytes per pixel, no alpha)."""
    zoom = RENDER_WIDTH / page.rect.width
    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False, colorspace=pymupdf.csRGB)
    return pixmap.samples, pixmap.width, pixmap.height
