"""Recompile every sample PDF from its sources.

Run from anywhere: .venv/bin/python samples/build.py
Typst decks use the `typst` pip package; the exercise sheet uses headless Chrome.
"""
import pathlib
import subprocess
import sys

import typst

HERE = pathlib.Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

for deck in ("probability", "algorithms", "regression"):
    for v in ("v1", "v2"):
        typst.compile(str(HERE / deck / f"{v}.typ"), output=str(HERE / deck / f"{v}.pdf"))
        print("typst", deck, v)

for v in ("v1", "v2"):
    src = HERE / "exercises" / f"{v}.html"
    subprocess.run(
        [CHROME, "--headless", "--no-pdf-header-footer",
         f"--print-to-pdf={HERE / 'exercises' / (v + '.pdf')}", src.as_uri()],
        check=True, capture_output=True,
    )
    print("chrome exercises", v)
sys.exit(0)
