from slidediff import labels
from slidediff.classify import classify_pairs, images_look_different
from slidediff.model import Page, PagePair

WIDTH = 20
HEIGHT = 10
WHITE = b"\xff" * (WIDTH * HEIGHT * 3)


def make_page(body, margin=(), image=WHITE):
    return Page(1, list(body), list(margin), image, WIDTH, HEIGHT)


def classify_one(old_page, new_page):
    pair = PagePair(old=1, new=1)
    classify_pairs([pair], [old_page], [new_page])
    return pair


def with_dark_pixels(count):
    """WHITE with the first `count` pixels painted black."""
    return b"\x00" * (count * 3) + WHITE[count * 3:]


def test_identical_pages_have_no_labels():
    pair = classify_one(make_page(["mean"]), make_page(["mean"]))
    assert labels(pair) == []
    assert pair.diff == []


def test_spacing_and_line_breaks_do_not_count_as_text_change():
    pair = classify_one(make_page(["the  mean", "of x"]), make_page(["the mean of", "x"]))
    assert pair.text_changed is False


def test_case_change_is_a_text_change():
    pair = classify_one(make_page(["Mean"]), make_page(["mean"]))
    assert labels(pair) == ["text"]


def test_word_diff_shows_the_replacement():
    pair = classify_one(make_page(["the variance of x"]), make_page(["the standard deviation of x"]))
    assert ("replace", "variance", "standard deviation") in pair.diff


def test_margin_change_only():
    pair = classify_one(make_page(["body"], ["Oct 2024"]), make_page(["body"], ["Nov 2024"]))
    assert labels(pair) == ["margin"]


def test_one_changed_pixel_on_a_tiny_page_looks_different():
    # 1 of 200 pixels = 0.5%, well above CHANGED_PIXEL_FRACTION
    assert images_look_different(make_page([]), make_page([], image=with_dark_pixels(1))) is True


def test_many_changed_pixels_look_different():
    pair = classify_one(make_page(["x"]), make_page(["x"], image=with_dark_pixels(20)))
    assert labels(pair) == ["visual"]


def test_small_colour_difference_is_within_tolerance():
    light_grey = b"\xf0" * (WIDTH * HEIGHT * 3)  # 255 - 240 = 15, below PIXEL_TOLERANCE
    assert images_look_different(make_page([]), make_page([], image=light_grey)) is False


def test_labels_for_unmatched_and_moved_pages():
    assert labels(PagePair(old=None, new=3)) == ["inserted"]
    assert labels(PagePair(old=3, new=None)) == ["removed"]
    assert labels(PagePair(old=3, new=7, moved=True, margin_changed=True)) == ["moved", "margin"]
