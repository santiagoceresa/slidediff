"""Build two tiny PDFs with PyMuPDF, then run compare() and the command line on them."""

import json
import os
import subprocess
import sys

import pymupdf

from slidediff import compare, labels

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OLD_SLIDES = [
    "Welcome: why a < b & c matters",
    "The variance measures spread around the mean",
    "Example with dice and coins",
    "The normal distribution and its bell curve",
    "Summary of the lecture and homework",
]


def write_pdf(path, slides, picture_on_page=None):
    document = pymupdf.open()
    for number, text in enumerate(slides, start=1):
        page = document.new_page(width=400, height=300)
        page.insert_text((30, 140), text)
        page.insert_text((30, 290), f"Statistics 101 - page {number}")  # footer
        if number == picture_on_page:
            page.draw_rect(pymupdf.Rect(250, 160, 350, 220), color=(0, 0, 1), fill=(0, 0, 1))
    document.save(path)


def make_pdfs(tmp_path):
    new_slides = list(OLD_SLIDES)
    new_slides[1] = "The standard deviation measures spread around the mean"
    new_slides.insert(3, "A brand new slide with an extra exercise")
    old_path = str(tmp_path / "old.pdf")
    new_path = str(tmp_path / "new.pdf")
    write_pdf(old_path, OLD_SLIDES)
    write_pdf(new_path, new_slides, picture_on_page=6)
    return old_path, new_path


EXPECTED = [
    # The render differs too, but "visual" is only reported when the text is unchanged.
    {"old": 2, "new": 2, "labels": ["text"]},
    {"old": None, "new": 4, "labels": ["inserted"]},
    {"old": 4, "new": 5, "labels": ["margin"]},  # the page number in the footer changed
    {"old": 5, "new": 6, "labels": ["margin", "visual"]},
]


def test_compare(tmp_path):
    old_path, new_path = make_pdfs(tmp_path)
    old_pages, new_pages, pairs = compare(old_path, new_path)
    assert len(old_pages) == 5
    assert len(new_pages) == 6
    assert old_pages[0].margin == ["Statistics 101 - page 1"]
    changed = []
    for pair in pairs:
        if labels(pair):
            changed.append({"old": pair.old, "new": pair.new, "labels": labels(pair)})
    assert changed == EXPECTED


def test_command_line(tmp_path):
    old_path, new_path = make_pdfs(tmp_path)
    report_path = tmp_path / "report.html"
    result = subprocess.run(
        [sys.executable, "-m", "slidediff", old_path, new_path, "-o", str(report_path), "--json"],
        cwd=PROJECT_ROOT, capture_output=True, text=True, check=True,
    )
    assert json.loads(result.stdout) == EXPECTED
    report = report_path.read_text(encoding="utf-8")
    assert "1 page inserted after old page 3 (new page 4)" in report
    assert "<del>variance</del> <ins>standard deviation</ins>" in report
    assert "data:image/png;base64," in report


def test_command_line_reports_no_changes(tmp_path):
    old_path, new_path = make_pdfs(tmp_path)
    report_path = tmp_path / "same.html"
    subprocess.run([sys.executable, "-m", "slidediff", old_path, old_path, "-o", str(report_path)],
                   cwd=PROJECT_ROOT, check=True)
    report = report_path.read_text(encoding="utf-8")
    assert "No changes" in report


def test_command_line_missing_file(tmp_path):
    result = subprocess.run([sys.executable, "-m", "slidediff", "nope.pdf", "nope2.pdf", "--json"],
                            cwd=PROJECT_ROOT, capture_output=True, text=True)
    assert result.returncode == 1
    assert "slidediff:" in result.stderr
