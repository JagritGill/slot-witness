# Working on slot-witness

Purpose: explain whether one more compatible resource slot improves a finite
assignment. Read [README](README.md), [architecture](docs/architecture.md) and
[research](docs/related-work.md) before changing semantics.

File map: `slot_witness/input.py` is validation/loading; `core.py` is residual
flow, witness and probes; `report.py` and `__main__.py` are presentation/CLI.
`examples/` is synthetic. `tests/` includes independent enumeration and actual
subprocess regressions. `scripts/` checks examples and release inventory.

Verified from the checkout on Python 3.13.5 and 3.15.0, with no install:

```sh
python3 -B -m slot_witness examples/before.json
python3 -B -m slot_witness examples/after.json --max-unmatched 0
python3 -B -m slot_witness examples/before.json --json
python3 -B -m unittest discover -s tests -v
python3 -B scripts/check_examples.py
python3 -B scripts/check_release.py
git diff --check
```

All commands above expect exit 0. The before fixture with `--max-unmatched 0`
expects exit 1, with its report intact. Invalid input expects 2 and no stdout.
No static checker/full linter is configured; syntax parsing and diff checks are
not type checks. CI should be reported only for its observed exact commit.

Invariants: each request uses at most one allowed slot; resource use is bounded;
matched + unmatched = requested; witness deficiency equals unmatched count;
one-slot gain is 0 or 1. Sort IDs/options, preserve input, reject duplicates and
unknown references. Keep capacity numeric without slot expansion. A witness is
not necessarily minimal; a chosen unmatched ID is not an inevitable loser.

Test semantic changes against independent assignment/subset enumeration, not just
the solver itself. Add real CLI regressions for parsing/gate changes. Preserve
bounded files/models, synthetic fixtures and the release allowlist. Register any
intentional new release file and run the negative-control release tests.

Keep work local and within the owned task; inspect status before editing and do
not overwrite unrelated changes. No network runtime, task execution, hardware,
paid tools, private inputs, CodeRabbit or external reviewers. Do not change
credentials/settings or bypass CI/approval. Publication needs applicable owner
authorization for the exact reviewed scope. Handoff with commit, dirty state,
commands/results, known limits and exact observed CI status. Keep local workflow
metadata and access/approval records outside the release.
