"""Command line: python -m slidediff old.pdf new.pdf [-o report.html] [--json]"""

import argparse
import json
import sys

from slidediff import compare, labels
from slidediff.report import make_report

DEFAULT_REPORT = "report.html"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="slidediff", description="Compare two versions of a lecture PDF.")
    parser.add_argument("old_pdf")
    parser.add_argument("new_pdf")
    parser.add_argument("-o", "--output", help=f"HTML report to write (default: {DEFAULT_REPORT}, "
                                                "or no report when --json is given)")
    parser.add_argument("--json", action="store_true", help="print the changed page pairs as JSON")
    args = parser.parse_args(argv)

    try:
        old_pages, new_pages, pairs = compare(args.old_pdf, args.new_pdf)
    except RuntimeError as error:
        # PyMuPDF reports a missing or broken file as a RuntimeError subclass
        # (even its FileNotFoundError is not Python's built-in one).
        print(f"slidediff: {error}", file=sys.stderr)
        return 1

    output = args.output
    if output is None and not args.json:
        output = DEFAULT_REPORT
    if output is not None:
        with open(output, "w", encoding="utf-8") as file:
            file.write(make_report(args.old_pdf, args.new_pdf, old_pages, new_pages, pairs))

    if args.json:
        changed = []
        for pair in pairs:
            if labels(pair):
                changed.append({"old": pair.old, "new": pair.new, "labels": labels(pair)})
        print(json.dumps(changed, indent=2))
    else:
        print(f"Report written to {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
