from slidediff.clean import clean_pages, normalise

WHITE_4x10 = b"\xff" * (4 * 10 * 3)  # a 4 x 10 pixel white RGB image


def raw_page(lines):
    return {"lines": lines, "image": WHITE_4x10, "width": 4, "height": 10}


def test_normalise_replaces_digit_runs():
    assert normalise("  Slide 12 of 40 ") == "Slide # of #"


def test_repeated_footer_with_page_numbers_goes_to_margin():
    raw = []
    for number in range(1, 5):
        raw.append(raw_page([(0.5, f"content {number}"), (0.95, f"Statistics - page {number}")]))
    pages = clean_pages(raw)
    assert pages[2].body == ["content 3"]
    assert pages[2].margin == ["Statistics - page 3"]
    assert pages[2].number == 3


def test_repeated_line_in_the_middle_of_the_page_stays_in_body():
    raw = []
    for number in range(4):
        raw.append(raw_page([(0.5, "Definition")]))
    assert clean_pages(raw)[0].body == ["Definition"]


def test_footer_on_too_few_pages_stays_in_body():
    # On 2 of 6 pages: fewer than half of the pages.
    raw = []
    for number in range(6):
        if number < 2:
            raw.append(raw_page([(0.95, "draft")]))
        else:
            raw.append(raw_page([(0.5, "text")]))
    assert clean_pages(raw)[0].body == ["draft"]


def test_two_page_document_has_no_margin():
    # Every page has the footer, but 2 pages are fewer than the minimum of 3.
    raw = [raw_page([(0.95, "footer")]), raw_page([(0.95, "footer")])]
    assert clean_pages(raw)[0].margin == []


def test_render_is_cropped_to_the_middle():
    page = clean_pages([raw_page([])])[0]
    # keeps rows int(0.12 * 10) = 1 up to, not including, int(0.88 * 10) = 8
    assert page.height == 7
    assert page.width == 4
    assert len(page.image) == 4 * 7 * 3


def test_footer_reworded_on_one_page_is_still_margin():
    from slidediff.clean import clean_pages
    raw_pages = []
    for number in range(1, 7):
        footer = "Course name" if number != 4 else "Course name (corrected)"
        raw_pages.append({"lines": [(0.5, f"body of slide {number}"), (0.95, footer)],
                          "image": bytes(12), "width": 2, "height": 2})
    pages = clean_pages(raw_pages)
    assert pages[3].margin == ["Course name (corrected)"]
    assert pages[3].body == ["body of slide 4"]


def test_numbered_titles_on_every_page_count_as_header_but_are_still_compared():
    # "Exercise 1", "Exercise 2", ... at the top of every page look like "page 1",
    # "page 2", ... and are treated the same way. The change is not lost: header
    # lines are compared too, and a different title shows up as margin_changed.
    from slidediff.classify import classify_pairs
    from slidediff.clean import clean_pages
    from slidediff.model import PagePair

    def sheet(titles):
        raw = []
        for number, title in enumerate(titles, start=1):
            raw.append({"lines": [(0.05, title), (0.5, f"task text {number}")],
                        "image": bytes(12), "width": 2, "height": 2})
        return clean_pages(raw)

    old = sheet(["Exercise 1", "Exercise 2", "Exercise 3", "Exercise 4"])
    new = sheet(["Exercise 1", "Exercise 2", "Exercise 7", "Exercise 4"])
    assert old[2].margin == ["Exercise 3"]
    pairs = [PagePair(3, 3)]
    classify_pairs(pairs, old, new)
    assert pairs[0].margin_changed and not pairs[0].text_changed
