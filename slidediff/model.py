"""The two data types shared by every step of the pipeline.

A Page is one page of a PDF after extraction and cleaning; a PagePair says which
old page corresponds to which new page and what changed between them.
"""

from dataclasses import dataclass, field


@dataclass
class Page:
    number: int          # 1-based physical page number
    body: list[str]      # text lines in reading order, header/footer lines removed
    margin: list[str]    # the header/footer lines that were removed (raw text)
    image: bytes         # small RGB render of the body region only, 3 bytes per pixel
    width: int           # width of that render in pixels
    height: int          # height of that render in pixels


@dataclass
class PagePair:
    old: int | None      # page number in the old PDF, None = inserted page
    new: int | None      # page number in the new PDF, None = removed page
    text_changed: bool = False
    margin_changed: bool = False   # header/footer text differs
    looks_different: bool = False  # the renders differ
    moved: bool = False
    # (tag, old_text, new_text) tuples from difflib, empty if the text did not change
    diff: list = field(default_factory=list)


def words(lines):
    """Split text lines into one list of words, so spacing and line breaks do not count."""
    return " ".join(lines).split()
