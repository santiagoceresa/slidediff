from slidediff.model import PagePair
from slidediff.report import summary_sentences


def test_neighbouring_insertions_are_one_sentence():
    pairs = [PagePair(1, 1), PagePair(None, 2), PagePair(None, 3), PagePair(None, 4), PagePair(2, 5)]
    assert summary_sentences(pairs) == ["3 pages inserted after old page 1 (new pages 2-4)"]


def test_removals_split_by_a_moved_page_are_not_one_range():
    # Old page 5 moved away, so the removals of pages 4 and 6 end up next to each other.
    pairs = [PagePair(5, 1, moved=True), PagePair(4, None), PagePair(6, None)]
    assert summary_sentences(pairs) == ["page 5 moved to page 1", "page 4 removed", "page 6 removed"]


def test_header_footer_only_changes_are_grouped():
    pairs = [PagePair(None, 1), PagePair(1, 2, margin_changed=True), PagePair(2, 3, margin_changed=True)]
    assert summary_sentences(pairs)[1] == "pages 1-2 (now 2-3): only the header/footer changed"


def test_insertion_is_placed_after_the_last_page_that_stayed():
    # old pages 2-3 were replaced by two new pages: they come after old page 1, not 3
    pairs = [PagePair(1, 1), PagePair(2, None), PagePair(3, None),
             PagePair(None, 2), PagePair(None, 3), PagePair(4, 4)]
    assert summary_sentences(pairs) == [
        "pages 2-3 removed", "2 pages inserted after old page 1 (new pages 2-3)"]


def test_text_shifted_across_pages_needs_most_pages_to_change():
    from slidediff.report import text_shifted_across_pages
    shifted = [PagePair(1, 1), PagePair(2, 2, text_changed=True),
               PagePair(3, 3, text_changed=True), PagePair(4, 4, text_changed=True)]
    assert text_shifted_across_pages(shifted)
    one_edit = [PagePair(1, 1), PagePair(2, 2, text_changed=True), PagePair(3, 3), PagePair(4, 4)]
    assert not text_shifted_across_pages(one_edit)


def test_reflow_summary_lists_the_pages_and_the_changes():
    from slidediff.report import reflow_sentences
    pairs = [PagePair(1, 1, text_changed=True), PagePair(2, 2), PagePair(3, 3, text_changed=True)]
    sentences = reflow_sentences(pairs, [("equal", "a", "a"), ("replace", "370.", "380.")])
    assert "2 pages (1, 3)" in sentences[0]
    assert sentences[1:] == ['  - "370." -> "380."']


def test_note_when_the_removed_page_has_an_identical_twin():
    from slidediff.model import Page
    from slidediff.report import identical_page_notes
    old = [Page(1, ["intro"], [], b"", 0, 0), Page(2, ["same"], [], b"", 0, 0), Page(3, ["same"], [], b"", 0, 0)]
    new = [Page(1, ["intro"], [], b"", 0, 0), Page(2, ["same"], [], b"", 0, 0)]
    pairs = [PagePair(1, 1), PagePair(2, 2), PagePair(3, None)]
    assert identical_page_notes(pairs, old, new) == [
        "note: old page 3 has the same text as old page 2; it could be either of them that was removed"]
