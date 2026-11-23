import time

from slidediff.align import align, find_moves
from slidediff.model import Page, PagePair

WHITE = b"\xff" * (2 * 2 * 3)  # a 2 x 2 pixel white RGB image
BLACK = b"\x00" * (2 * 2 * 3)


def make_pages(texts, image=WHITE):
    pages = []
    for index, text in enumerate(texts):
        pages.append(Page(index + 1, [text] if text else [], [], image, 2, 2))
    return pages


def as_tuples(pairs):
    result = []
    for pair in pairs:
        result.append((pair.old, pair.new, pair.moved))
    return result


def test_identical_documents_match_page_by_page():
    pages = make_pages(["intro to statistics", "mean and variance", "the normal law"])
    assert as_tuples(align(pages, pages)) == [(1, 1, False), (2, 2, False), (3, 3, False)]


def test_inserted_page_shifts_the_rest():
    old = make_pages(["intro to statistics", "mean and variance", "the normal law"])
    new = make_pages(["intro to statistics", "a brand new example slide", "mean and variance", "the normal law"])
    assert as_tuples(align(old, new)) == [(1, 1, False), (None, 2, False), (2, 3, False), (3, 4, False)]


def test_removed_page():
    old = make_pages(["intro to statistics", "mean and variance", "the normal law"])
    new = make_pages(["intro to statistics", "the normal law"])
    assert as_tuples(align(old, new)) == [(1, 1, False), (2, None, False), (3, 2, False)]


def test_slightly_edited_page_is_still_matched():
    old = make_pages(["the sample variance is the mean squared deviation"])
    new = make_pages(["the sample standard deviation is the mean squared deviation"])
    assert as_tuples(align(old, new)) == [(1, 1, False)]


def test_moved_page_with_identical_text():
    old = make_pages(["alpha one", "beta two", "gamma three", "delta four"])
    new = make_pages(["beta two", "gamma three", "delta four", "alpha one"])
    assert as_tuples(align(old, new)) == [(2, 1, False), (3, 2, False), (4, 3, False), (1, 4, True)]


def test_duplicate_texts_are_not_called_a_move():
    # Two removed pages with the same text: we cannot tell which one moved.
    old = make_pages(["same words here", "same words here"])
    new = make_pages(["same words here"])
    pairs = [PagePair(old=1, new=None), PagePair(old=2, new=None), PagePair(old=None, new=1)]
    assert as_tuples(find_moves(pairs, old, new)) == [(1, None, False), (2, None, False), (None, 1, False)]


def test_one_rewritten_page_is_paired_by_position():
    # 2 of 9 different words are shared: too few to match by text, enough with position
    old = make_pages(["first page", "apples grow on trees in autumn"])
    new = make_pages(["first page", "oranges grow in warm countries"])
    assert as_tuples(align(old, new)) == [(1, 1, False), (2, 2, False)]


def test_one_page_replaced_by_an_unrelated_one_is_not_paired():
    old = make_pages(["first page", "old slide about apples"])
    new = make_pages(["first page", "completely different words here"])
    assert as_tuples(align(old, new)) == [(1, 1, False), (2, None, False), (None, 2, False)]


def test_removals_come_before_insertions_when_several_pages_are_replaced():
    old = make_pages(["first page", "apples and pears", "plums and figs"])
    new = make_pages(["first page", "trains and buses", "boats and bikes"])
    assert as_tuples(align(old, new)) == [
        (1, 1, False), (2, None, False), (3, None, False), (None, 2, False), (None, 3, False)]


def test_of_two_identical_pages_the_later_one_is_reported_removed():
    old = make_pages(["first page", "same slide twice", "same slide twice", "last page"])
    new = make_pages(["first page", "same slide twice", "last page"])
    assert as_tuples(align(old, new)) == [(1, 1, False), (2, 2, False), (3, None, False), (4, 3, False)]


def test_pages_without_words_match_only_if_renders_match():
    old = make_pages(["", ""], image=WHITE)
    new = make_pages(["", ""], image=WHITE)
    assert as_tuples(align(old, new)) == [(1, 1, False), (2, 2, False)]
    black = make_pages([""], image=BLACK)
    assert as_tuples(align(make_pages([""]), black)) == [(1, None, False), (None, 1, False)]


def test_200_by_200_pages_is_fast():
    texts = []
    for number in range(200):
        texts.append(f"slide {number} about topic {number % 17} with some shared words like mean variance and data")
    old = make_pages(texts)
    new = make_pages(list(reversed(texts)))
    start = time.perf_counter()
    align(old, new)
    assert time.perf_counter() - start < 5
