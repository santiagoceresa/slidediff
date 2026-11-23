"""Measure how well slidediff finds known changes.

Three kinds of test pairs, reported separately:
- hand-edited: samples/*/v1.pdf vs v2.pdf with a hand-written expected.json; the
               tool was adjusted after seeing these fail, so they are not independent
               (this includes samples/heldout, which was independent only until
               its one failure led to REWRITTEN_CUT)
- held-out:    samples/heldout2, written without access to the tool,
               run after the code was frozen and never used to adjust it
- mutated:     random edits made by tools/mutate.py, which records what it did

For each pair we compare the set of (old page, new page, label) that slidediff
reports with the expected set, and count hits, false alarms and misses per label.
The same is done for the naive method "compare page N with page N".

Usage: python tools/evaluate.py            (run from the project root)
"""
import importlib
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from mutate import mutate  # noqa: E402
from slidediff import labels  # noqa: E402
from slidediff.clean import clean_pages  # noqa: E402
from slidediff.extract import extract_pages  # noqa: E402
from slidediff.model import PagePair  # noqa: E402

# slidediff.align is also the name of a function, so fetch the modules explicitly
align_module = importlib.import_module("slidediff.align")
classify_module = importlib.import_module("slidediff.classify")

LABELS = ["inserted", "removed", "moved", "text", "margin", "visual"]
MUTATION_SEEDS = range(1, 21)

page_cache = {}  # path -> cleaned pages, so the sweeps do not re-read the PDFs


def load(path):
    if path not in page_cache:
        page_cache[path] = clean_pages(extract_pages(path))
    return page_cache[path]


def naive_align(old_pages, new_pages):
    """The baseline: page N corresponds to page N, extra pages are inserted/removed."""
    pairs = []
    for n in range(1, max(len(old_pages), len(new_pages)) + 1):
        pairs.append(PagePair(old=n if n <= len(old_pages) else None,
                              new=n if n <= len(new_pages) else None))
    return pairs


def found_changes(old_path, new_path, method):
    old_pages, new_pages = load(old_path), load(new_path)
    pairs = method(old_pages, new_pages)
    classify_module.classify_pairs(pairs, old_pages, new_pages)
    return {(p.old, p.new, label) for p in pairs for label in labels(p)}


def expected_changes(entries):
    changes = set()
    for entry in entries:
        for label in entry["labels"]:
            # same rule as slidediff.labels(): "visual" is implied by a text change
            if label == "visual" and "text" in entry["labels"]:
                continue
            changes.add((entry["old"], entry["new"], label))
    return changes


def score(test_pairs, method):
    """Return {label: [hits, false alarms, misses]} summed over all test pairs."""
    counts = {label: [0, 0, 0] for label in LABELS}
    for old_path, new_path, entries in test_pairs:
        found = found_changes(old_path, new_path, method)
        expected = expected_changes(entries)
        for change in found & expected:
            counts[change[2]][0] += 1
        for change in found - expected:
            counts[change[2]][1] += 1
        for change in expected - found:
            counts[change[2]][2] += 1
    return counts


def print_table(title, counts):
    # No "all labels" row: the footer edit touches every page, so hundreds of easy
    # "margin" hits would hide a missed insertion. "visual" means: looks different
    # although the text is the same.
    print(f"\n{title}")
    print(f"  {'label':9} {'hits':>5} {'false':>6} {'missed':>7} {'precision':>10} {'recall':>7}")
    for label in LABELS:
        hits, false, missed = counts[label]
        precision = f"{hits / (hits + false):.2f}" if hits + false else "-"
        recall = f"{hits / (hits + missed):.2f}" if hits + missed else "-"
        print(f"  {label:9} {hits:5} {false:6} {missed:7} {precision:>10} {recall:>7}")


def fully_correct(test_pairs, method):
    """How many test pairs get exactly the expected change list, nothing extra, nothing missing."""
    correct = 0
    for old_path, new_path, entries in test_pairs:
        if found_changes(old_path, new_path, method) == expected_changes(entries):
            correct += 1
    return f"{correct} of {len(test_pairs)} pairs fully correct"


def totals(counts):
    return [sum(c[k] for c in counts.values()) for k in range(3)]


def main():
    samples = sorted(p for p in (ROOT / "samples").iterdir() if (p / "expected.json").exists())
    cases = [(str(s / "v1.pdf"), str(s / "v2.pdf"), json.loads((s / "expected.json").read_text()))
             for s in samples]
    hand = [case for case, s in zip(cases, samples) if s.name != "heldout2"]
    held_out = [case for case, s in zip(cases, samples) if s.name == "heldout2"]

    with tempfile.TemporaryDirectory() as scratch:
        mutated = []
        for sample in samples:
            for seed in MUTATION_SEEDS:
                new_path = f"{scratch}/{sample.name}-{seed}.pdf"
                # the exercise sheet has no footer, so no footer edit there
                # about one edit per six pages: five edits on a five-page sheet would
                # be a different document, not a revision
                pages = len(load(str(sample / "v1.pdf")))
                truth = mutate(str(sample / "v1.pdf"), new_path, seed, edits=max(1, pages // 6),
                               footer=sample.name != "exercises")
                mutated.append((str(sample / "v1.pdf"), new_path, truth))

        for name, test_pairs in [("hand-edited samples", hand), ("held-out sample", held_out),
                                 ("mutated pairs", mutated)]:
            for method_name, method in [("slidediff", align_module.align), ("naive page N vs page N", naive_align)]:
                print_table(f"{name} - {method_name}: {fully_correct(test_pairs, method)}",
                            score(test_pairs, method))

        # The same benchmark without our rules for well-defined edits: five edits per
        # document, identical pages and neighbour swaps allowed. Some of these have
        # two equally right answers, so 100% is not reachable here by any tool.
        unfiltered = []
        for sample in samples:
            for seed in MUTATION_SEEDS:
                new_path = f"{scratch}/{sample.name}-{seed}-unfiltered.pdf"
                truth = mutate(str(sample / "v1.pdf"), new_path, seed, edits=5,
                               footer=sample.name != "exercises", well_defined=False)
                unfiltered.append((str(sample / "v1.pdf"), new_path, truth))
        print(f"\nmutated pairs, unfiltered (ambiguous edits allowed) - slidediff: "
              f"{fully_correct(unfiltered, align_module.align)}")
        print(f"mutated pairs, unfiltered (ambiguous edits allowed) - naive: "
              f"{fully_correct(unfiltered, naive_align)}")

        print("\nsweep of SIMILARITY_CUT (hits, false alarms, misses over all labels)")
        default_cut = align_module.SIMILARITY_CUT
        for cut in [0.2, 0.3, 0.4, 0.5, 0.6, 0.7]:
            align_module.SIMILARITY_CUT = cut
            print(f"  cut {cut}: hand {totals(score(hand, align_module.align))}"
                  f"  mutated {totals(score(mutated, align_module.align))}")
        align_module.SIMILARITY_CUT = default_cut

        print("\nsweep of the 'looks different' constants (visual label only, hand-edited + mutated)")
        default_tolerance = classify_module.PIXEL_TOLERANCE
        default_fraction = classify_module.CHANGED_PIXEL_FRACTION
        for tolerance in [10, 40, 80]:
            for fraction in [0.0002, 0.0005, 0.001, 0.002, 0.005, 0.01]:
                classify_module.PIXEL_TOLERANCE = tolerance
                classify_module.CHANGED_PIXEL_FRACTION = fraction
                hits, false, missed = score(hand + mutated, align_module.align)["visual"]
                print(f"  tolerance {tolerance:3} fraction {fraction:<6}: hits {hits} false {false} missed {missed}")
        classify_module.PIXEL_TOLERANCE = default_tolerance
        classify_module.CHANGED_PIXEL_FRACTION = default_fraction


if __name__ == "__main__":
    main()
