# Decisions

## Sample studies generated at runtime
Context: the brief asked for committed sample CSVs. Decision: `cardsort sample` generates them from `random.Random(seed).random()` only. Consequence: output is deterministic, but the files are not committed.

## Intranet sample and HTML reports deferred
Context: P1 items. Decision: not implemented in v0.1.0. Consequence: only bookstore (open) and recipes (closed) exist; formats are text, md, json, csv.

## Verification
Tests were run with pytest in a sandbox. The independent check script, ruff, mypy and coverage were not run, and CI has not yet been observed.

## Closed sort with a card absent from expected.csv
Decision: a mismatch between the sort's cards and expected.csv is a data error.
