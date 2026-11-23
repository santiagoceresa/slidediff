"""Make a fake "revised" version of a PDF and write down exactly what was changed.

We have no real old/new lecture pairs with a known answer, so we create them:
take a PDF, apply a few random edits, and save the list of edits in the same
format as samples/*/expected.json. tools/evaluate.py then checks whether
slidediff finds those edits.

Usage: python tools/mutate.py old.pdf new.pdf truth.json --seed 1 [--edits 4] [--footer]
"""
import argparse
import json
import random

import pymupdf

MARGIN = 0.12  # same band slidediff treats as header/footer
FILLER = "This extra slide was added by the mutator and exists in no other version".split()


def delete_one_word(page, rng, in_footer, well_defined=True):
    """Erase one word from the page. Returns True if the page text really changed."""
    top = page.rect.height * MARGIN
    bottom = page.rect.height * (1 - MARGIN)
    candidates = []
    for x0, y0, x1, y1, word, *_ in page.get_text("words"):
        is_footer = y0 >= bottom
        is_body = y0 >= top and y1 <= bottom
        if len(word) >= 4 and (is_footer if in_footer else is_body):
            candidates.append(pymupdf.Rect(x0, y0, x1, y1))
    # Never delete the only word of a slide: an emptied slide and "slide removed,
    # blank page added" would be the same thing, so there would be no right answer.
    if not candidates or (well_defined and len(candidates) < 2 and not in_footer):
        return False
    before = page.get_text()
    # A real footer edit is the same on every page, so there we always take the last word.
    page.add_redact_annot(candidates[-1] if in_footer else rng.choice(candidates))
    # images=0, graphics=0: remove the word only, leave drawings under it alone
    page.apply_redactions(images=0, graphics=0)
    return page.get_text() != before


def draw_stroke(page, rng):
    """Draw one straight line of random length in the body of the page, like an edited figure."""
    width, height = page.rect.width, page.rect.height
    x = rng.uniform(0.1, 0.6) * width
    y = rng.uniform(0.3, 0.7) * height
    length = rng.uniform(0.03, 0.3) * width
    page.draw_line((x, y), (x + length, y + length / 3), color=(0.8, 0, 0), width=2)


def mutate(old_path, new_path, seed, edits, footer, well_defined=True):
    rng = random.Random(seed)
    old = pymupdf.open(old_path)

    # One slot per page of the new file. "old" is where the page came from.
    slots = [{"old": n + 1, "labels": set()} for n in range(len(old))]
    removed = []

    # Two pages with the same text cannot be told apart, so "which of them was
    # deleted or moved" has no right answer. We leave such pages alone.
    texts = [page.get_text() for page in old]
    unique = {n + 1 for n, text in enumerate(texts) if texts.count(text) == 1 or not well_defined}
    shortest_jump = 3 if well_defined else 2

    def untouched():
        return [i for i, s in enumerate(slots) if s["old"] in unique and not s["labels"]]

    for _ in range(edits):
        kind = rng.choice(["delete", "insert", "move", "word", "figure"])
        free = untouched()
        if kind == "insert":
            slots.insert(rng.randint(0, len(slots)), {"old": None, "labels": {"inserted"}})
        elif not free:
            continue
        elif kind == "delete":
            removed.append(slots.pop(rng.choice(free))["old"])
        elif kind == "word":
            slots[rng.choice(free)]["labels"].add("text")
        elif kind == "figure":
            slots[rng.choice(free)]["labels"].add("visual")
        elif kind == "move":
            i = rng.choice(free)
            # Jump over at least three pages. Swapping two neighbours could equally be
            # described as the other page moving, so it would have no right answer.
            targets = [j for j in range(len(slots)) if abs(j - i) >= shortest_jump]
            if targets:
                slot = slots.pop(i)
                slot["labels"].add("moved")
                slots.insert(rng.choice(targets), slot)

    # Build the new file page by page from the slots.
    new = pymupdf.open()
    for slot in slots:
        if slot["old"]:
            new.insert_pdf(old, from_page=slot["old"] - 1, to_page=slot["old"] - 1)
        else:
            page = new.new_page(width=old[0].rect.width, height=old[0].rect.height)
            words = rng.sample(FILLER, 8) + [str(rng.randint(1000, 9999))]
            page.insert_text((72, 100), " ".join(words), fontsize=20)
        page = new[-1]
        if "text" in slot["labels"] and not delete_one_word(page, rng, False, well_defined):
            slot["labels"].discard("text")  # nothing to delete on this page
        if "visual" in slot["labels"]:
            draw_stroke(page, rng)
        if footer and slot["old"] and delete_one_word(page, rng, True, well_defined):
            slot["labels"].add("margin")
    new.save(new_path)

    truth = []
    for number, slot in enumerate(slots, start=1):
        if slot["labels"]:
            truth.append({"old": slot["old"], "new": number, "labels": sorted(slot["labels"])})
    for number in removed:
        truth.append({"old": number, "new": None, "labels": ["removed"]})
    return truth


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("old")
    parser.add_argument("new")
    parser.add_argument("truth")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--edits", type=int, default=4)
    parser.add_argument("--footer", action="store_true", help="also change the footer on every page")
    args = parser.parse_args()
    truth = mutate(args.old, args.new, args.seed, args.edits, args.footer)
    with open(args.truth, "w") as f:
        json.dump(truth, f, indent=1)
