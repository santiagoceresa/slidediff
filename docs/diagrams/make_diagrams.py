"""Draw the five diagrams of slidediff as SVG files, next to this script.

Run:  python docs/diagrams/make_diagrams.py
No dependency: every diagram is laid out by hand on a 1848-pixel-wide canvas and
written as plain SVG, with right-angle connectors.
"""
import pathlib

OUT = pathlib.Path(__file__).parent
FONT = '"Portfolio Inter", Inter, "Helvetica Neue", Arial, sans-serif'
INK, PAPER, GROUND, MUTED = "#000000", "#ffffff", "#f8f8f8", "#575757"
SIZE = 22       # text size
LINE = 28       # distance between two text lines


class Drawing:
    def __init__(self, width, height):
        self.width, self.height, self.parts = width, height, []

    def text(self, x, y, lines, bold_first=False, colour=INK, size=SIZE, anchor="middle", bold=False):
        """Lines of text centred vertically on y."""
        top = y - (len(lines) - 1) * LINE / 2
        for i, line in enumerate(lines):
            weight = 700 if bold or (bold_first and i == 0) else 500
            self.parts.append(f'<text x="{x}" y="{top + i * LINE}" text-anchor="{anchor}" dominant-baseline="central" '
                              f'font-size="{size}" font-weight="{weight}" fill="{colour}">{line}</text>')

    def box(self, x, y, w, h, lines, kind="plain", bold_first=False):
        """A node. kind: plain, dark (the step that matters), pill (start/end), choice (a decision)."""
        fill, ink = (INK, PAPER) if kind == "dark" else (PAPER if kind == "choice" else GROUND, INK)
        if kind == "choice":
            self.parts.append(f'<polygon points="{x + w / 2},{y} {x + w},{y + h / 2} {x + w / 2},{y + h} {x},{y + h / 2}" '
                              f'fill="{fill}" stroke="{INK}" stroke-width="1.5"/>')
        else:
            radius = h / 2 if kind == "pill" else 0
            self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{INK}" stroke-width="1.5"/>')
        self.text(x + w / 2, y + h / 2, lines, bold_first, ink)
        return {"l": (x, y + h / 2), "r": (x + w, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h), "x": x, "y": y, "w": w, "h": h}

    def arrow(self, points, label=None, at=None, dashed=False, open_head=False):
        """A connector through the given points (keep consecutive points on one axis for right angles)."""
        path = " ".join(f"{x},{y}" for x, y in points)
        dash = ' stroke-dasharray="7 6"' if dashed else ""
        head = "open" if open_head else "solid"
        self.parts.append(f'<polyline points="{path}" fill="none" stroke="{INK}" stroke-width="1.5"{dash} marker-end="url(#{head})"/>')
        if label:
            x, y = at
            width = len(label) * SIZE * 0.56 + 16
            self.parts.append(f'<rect x="{x - width / 2}" y="{y - 15}" width="{width}" height="30" fill="{PAPER}"/>')
            self.text(x, y, [label], size=SIZE - 2)

    def save(self, name):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" width="{self.width}" height="{self.height}" font-family=\'{FONT}\'>\n'
                '<defs><marker id="solid" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>'
                '<marker id="open" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="11" markerHeight="11" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10" fill="none" stroke="{INK}" stroke-width="1.5"/></marker></defs>\n')
        (OUT / f"{name}.svg").write_text(head + "\n".join(self.parts) + "\n</svg>\n")


def architecture():
    """Flowchart: the pipeline and the data that moves through it."""
    d = Drawing(1848, 400)
    old = d.box(0, 96, 150, 56, ["old.pdf"])
    new = d.box(0, 208, 150, 56, ["new.pdf"])
    steps = [("extract.py", "text lines and a", "picture of each page"), ("clean.py", "header and footer", "set aside"),
             ("align.py", "which old page is", "which new page"), ("classify.py", "what changed", "in each pair"),
             ("report.py", "summary", "and details")]
    boxes = []
    for i, lines in enumerate(steps):
        boxes.append(d.box(206 + i * 282, 110, 236, 140, list(lines), "dark" if lines[0] == "align.py" else "plain", bold_first=True))
    first = boxes[0]
    d.arrow([old["r"], (178, 124), (178, 160), (first["x"], 160)])
    d.arrow([new["r"], (178, 236), (178, 200), (first["x"], 200)])
    for a, b in zip(boxes, boxes[1:]):
        d.arrow([a["r"], b["l"]])
    html = d.box(1648, 152, 200, 56, ["report.html"])
    d.arrow([boxes[4]["r"], html["l"]])
    json_box = d.box(1648, 316, 200, 56, ["JSON (--json)"])
    d.arrow([boxes[3]["b"], (boxes[3]["b"][0], 344), json_box["l"]])
    d.save("architecture")


def alignment():
    """Flowchart: what align.py does, in order."""
    d = Drawing(1848, 560)
    start = d.box(0, 62, 120, 56, ["Start"], "pill")
    count = d.box(180, 40, 280, 100, ["Count the words", "of every page"])
    jaccard = d.box(520, 40, 320, 100, ["Jaccard similarity", "for every pair of pages"])
    above = d.box(910, 10, 240, 160, ["Above 0.5?"], "choice")
    score = d.box(1290, 40, 300, 100, ["Match score =", "similarity − 0.5"])
    no = d.box(880, 250, 300, 80, ["No match allowed"])
    d.arrow([start["r"], count["l"]]); d.arrow([count["r"], jaccard["l"]]); d.arrow([jaccard["r"], above["l"]])
    d.arrow([above["r"], score["l"]], "Yes", (1220, 90))
    d.arrow([above["b"], no["t"]], "No", (1030, 210))
    table = d.box(0, 430, 340, 120, ["Fill the table:", "best of removal,", "insertion, match"], "dark")
    trace = d.box(420, 450, 280, 80, ["Trace back", "the best path"])
    moves = d.box(780, 450, 280, 80, ["Detect", "moved pages"])
    rewritten = d.box(1140, 450, 300, 80, ["Recover heavily", "rewritten pages"])
    end = d.box(1520, 462, 240, 56, ["PagePair list"], "pill")
    d.arrow([score["b"], (1440, 380), (170, 380), table["t"]])
    d.arrow([no["b"], (1030, 380)])
    d.arrow([table["r"], trace["l"]]); d.arrow([trace["r"], moves["l"]]); d.arrow([moves["r"], rewritten["l"]]); d.arrow([rewritten["r"], end["l"]])
    d.save("alignment")


def classes():
    """UML class diagram: the two dataclasses in model.py."""
    d = Drawing(1848, 520)

    def uml_class(x, name, fields):
        height = 70 + len(fields) * 46 + 24
        d.parts.append(f'<rect x="{x}" y="20" width="560" height="{height}" fill="{GROUND}" stroke="{INK}" stroke-width="1.5"/>')
        d.parts.append(f'<line x1="{x}" y1="90" x2="{x + 560}" y2="90" stroke="{INK}" stroke-width="1.5"/>')
        d.text(x + 280, 55, [name], bold=True, size=30)
        for i, field in enumerate(fields):
            d.text(x + 32, 128 + i * 46, [field], size=26, anchor="start")
        return {"l": (x, 20 + height / 2), "r": (x + 560, 20 + height / 2)}

    pair = uml_class(120, "PagePair", ["+ old: int | None", "+ new: int | None", "+ text_changed: bool", "+ margin_changed: bool",
                                       "+ looks_different: bool", "+ moved: bool", "+ diff: list"])
    page = uml_class(1168, "Page", ["+ number: int", "+ body: list[str]", "+ margin: list[str]", "+ image: bytes",
                                    "+ width: int", "+ height: int"])
    d.arrow([(680, 228), (1168, 228)], "refers to pages by number", (924, 196), dashed=True, open_head=True)
    d.save("classes")


def sequence():
    """UML sequence diagram: one run of the command line."""
    d = Drawing(1848, 830)
    names = ["User", "__main__.py", "compare()", "extract.py", "clean.py", "align.py", "classify.py", "report.py"]
    xs = [100 + i * 235 for i in range(len(names))]
    for x, name in zip(xs, names):
        d.box(x - 96, 0, 192, 52, [name], bold_first=True)
        d.parts.append(f'<line x1="{x}" y1="52" x2="{x}" y2="826" stroke="{MUTED}" stroke-width="1"/>')
    messages = [(0, 1, "slidediff old.pdf new.pdf", False), (1, 2, "compare(old, new)", False),
                (2, 3, "extract_pages(path)", False), (3, 2, "raw pages", True),
                (2, 4, "clean_pages(raw_pages)", False), (4, 2, "list of Page", True),
                (2, 5, "align(old_pages, new_pages)", False), (5, 2, "list of PagePair", True),
                (2, 6, "classify_pairs(pairs, pages)", False), (6, 2, "flags set on every pair", True),
                (2, 1, "pages and pairs", True), (1, 7, "make_report(...)", False), (7, 1, "HTML", True),
                (1, 0, "report.html or JSON", True)]
    ys = [106 + i * 51 for i in range(len(messages))]
    # frames first, so the arrows are drawn on top of them
    for first, last, left, right, label in [(2, 5, xs[2] - 40, xs[4] + 40, "loop: for each PDF"), (11, 12, xs[1] - 40, xs[7] + 40, "opt: HTML report wanted")]:
        top, bottom = ys[first] - 44, ys[last] + 16
        d.parts.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" fill="none" stroke="{MUTED}" stroke-width="1" stroke-dasharray="4 4"/>')
        d.text(right - 10, top + 14, [label], colour=MUTED, size=17, anchor="end")
    for (a, b, label, reply), y in zip(messages, ys):
        d.arrow([(xs[a], y), (xs[b], y)], dashed=reply, open_head=reply)
        width = len(label) * 10.6 + 14
        middle = (xs[a] + xs[b]) / 2
        d.parts.append(f'<rect x="{middle - width / 2}" y="{y - 30}" width="{width}" height="24" fill="{PAPER}"/>')
        d.text(middle, y - 18, [label], size=19)
    d.save("sequence")


def classification():
    """UML activity diagram: how classify.py labels one pair."""
    d = Drawing(1848, 800)
    start = d.box(80, 0, 140, 52, ["Start"], "pill")
    receive = d.box(20, 96, 260, 64, ["Receive PagePair"])
    old = d.box(10, 210, 280, 150, ["Old page exists?"], "choice")
    new = d.box(420, 210, 290, 150, ["New page exists?"], "choice")
    compare = d.box(1010, 250, 420, 70, ["Compare matched pages"], "dark")
    d.arrow([start["b"], receive["t"]]); d.arrow([receive["b"], old["t"]])
    d.arrow([old["r"], new["l"]], "Yes", (355, 285))
    d.arrow([new["r"], compare["l"]], "Yes", (860, 285))
    checks = [("Compare ordered words", "Set text_changed"), ("Compare header and footer", "Set margin_changed"), ("Compare RGB pixels", "Set looks_different")]
    flags = []
    for i, (check, flag) in enumerate(checks):
        x = 725 + i * 340
        c = d.box(x, 390, 310, 64, [check])
        f = d.box(x, 500, 310, 64, [flag])
        d.arrow([(c["t"][0], 355), c["t"]]); d.arrow([c["b"], f["t"]])
        flags.append(f)
    d.parts.append(f'<polyline points="880,355 1560,355" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    d.parts.append(f'<polyline points="1220,320 1220,355" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    combine = d.box(1070, 620, 300, 64, ["Combine flags"])
    d.parts.append(f'<polyline points="880,564 880,592 1560,592 1560,564" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    d.arrow([flags[1]["b"], combine["t"]])
    labels = d.box(960, 726, 520, 70, ["Change labels: visual only if text is unchanged"])
    d.arrow([combine["b"], labels["t"]])
    inserted = d.box(40, 560, 220, 64, ["Inserted"])
    removed = d.box(455, 560, 220, 64, ["Removed"])
    d.arrow([old["b"], inserted["t"]], "No", (150, 460))
    d.arrow([new["b"], removed["t"]], "No", (565, 460))
    end = d.box(290, 735, 140, 52, ["End"], "pill")
    d.arrow([inserted["b"], (150, 761), end["l"]])
    d.arrow([removed["b"], (565, 761), end["r"]])
    d.arrow([labels["l"], (720, 761), (720, 700), (360, 700), end["t"]])
    d.save("classification")


if __name__ == "__main__":
    for draw in (architecture, alignment, classes, sequence, classification):
        draw()
        print("wrote", draw.__name__ + ".svg")
