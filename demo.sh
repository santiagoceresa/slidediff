#!/bin/sh
# Live demo.
#   ./demo.sh         compare the two versions of the probability deck and open the report
#   ./demo.sh 42      edit the algorithms deck at random (seed 42), then let slidediff find the edits
cd "$(dirname "$0")" || exit 1
PY=.venv/bin/python

if [ -z "$1" ]; then
    OLD=samples/probability/v1.pdf
    NEW=samples/probability/v2.pdf
    echo "\$ python -m slidediff $OLD $NEW"
    $PY -m slidediff "$OLD" "$NEW" -o report.html && { [ -n "$NO_OPEN" ] || open report.html; }
else
    OLD=samples/algorithms/v1.pdf
    NEW=/tmp/slidediff-demo-new.pdf
    $PY tools/mutate.py "$OLD" "$NEW" /tmp/slidediff-demo-truth.json --seed "$1" --edits 4 || exit 1
    echo "What the mutator did (old page, new page, kind of edit):"
    $PY -c "import json; [print('  ', e['old'], '->', e['new'], ' '.join(e['labels'])) for e in json.load(open('/tmp/slidediff-demo-truth.json'))]"
    echo
    echo "\$ python -m slidediff $OLD $NEW"
    $PY -m slidediff "$OLD" "$NEW" -o report.html && { [ -n "$NO_OPEN" ] || open report.html; }
fi
