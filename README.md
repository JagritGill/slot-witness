# slot-witness

**Which resource needs one more slot?** Use a small compatibility snapshot to
check whether extra capacity would actually let another request fit.

Suppose three checks require ARM slots and one requires x86. You have two ARM
slots and two x86 slots: four slots for four checks, but only three checks fit.
Adding an x86 slot changes nothing. Adding an ARM slot lets all four fit.
slot-witness explains the shortage and tests each resource's extra slot before
you change capacity. It never runs checks, reserves resources or contacts a service.

## Try the decision

Python 3.13+ on macOS or Linux; no packages or installation required. Run from
this checkout. Locally verified on Python 3.13.5 and 3.15.0.

```sh
python3 -B -m slot_witness examples/before.json
```

```text
Assigned: 3/4
Nominal slots: 4
Unmatched: arm_unit
Shortage: 3 requests, 2 compatible slots, deficit 1
  Requests: arm_api, arm_cli, arm_unit
  Resources: arm
+1 arm: 4 assigned (gain 1)
+1 x86: 3 assigned (gain 0)
```

The unmatched name comes from one deterministic maximum assignment; it does not
mean that particular check must lose. The shortage applies to the group.

```sh
python3 -B -m slot_witness examples/after.json --max-unmatched 0
python3 -B -m slot_witness examples/before.json --json
python3 -B -m slot_witness examples/reroute.json --json
python3 -B -m slot_witness examples/empty.json --json
python3 -B -m slot_witness --help
```

The after example has three ARM slots and assigns 4/4; its gate exits 0.
The reroute example moves a flexible request from r1 to r2 so an r1-only request
can fit. JSON includes the complete assignment, one shortage witness, unmatched
IDs, requests with no positive-capacity option, and each independent +1 probe.

## Input and exit codes

Each request consumes one slot on at most one permitted resource. Root keys and
entry fields are exact; no extra fields, coercion or duplicate JSON keys.

```json
{
  "resources": [{"id": "arm", "capacity": 2}],
  "requests": [{"id": "check", "options": ["arm"]}]
}
```

- At most 24 resources and 24 requests. Either list may be empty. Capacities are
  integers 0..1,000,000,000; booleans and floats are rejected.
- IDs are 1..32 ASCII letters, digits, `_` or `-`, starting with a letter. IDs are
  unique within each side; the two namespaces may share names.
- Options are distinct declared resource IDs; empty options are allowed and
  explain an unassignable request. Zero-capacity resources remain in the witness.
- Local input must be a stable regular file, at most 65,536 bytes, strict UTF-8
  without BOM. Final-component symlinks, directories and FIFOs are rejected.
  Trusted parent paths are assumed; this is not a sandbox against concurrent
  path replacement. The loader reads at most 65,537 bytes, including a size probe.
- JSON non-finite constants, oversized integer parser failures and excessive
  nesting are invalid. Interpreter security limits are not changed.

Exit **0** means a valid report and any supplied gate passed; it does **not**
alone mean all requests fit. Exit **1** means `unmatched_count > --max-unmatched N`
(inclusive allowance, N=0..24), with the full report still on stdout. Exit **2**
means invalid input/arguments, with stderr and no report.

```sh
python3 -B -m slot_witness examples/before.json --max-unmatched 0
# Expected exit 1: one request remains unmatched.
python3 -B -m slot_witness examples/before.json --max-unmatched 1
# Expected exit 0: the one-request allowance is met.
```

API (also validates input and leaves it unchanged):

```python
from slot_witness import audit
report = audit({"resources": [{"id": "r", "capacity": 1}],
                "requests": [{"id": "q", "options": ["r"]}]})
assert report["matched"] == 1 and report["all_fit"]
```

## Checks and design

```sh
python3 -B -m unittest discover -s tests -v
python3 -B scripts/check_examples.py
python3 -B scripts/check_release.py
git diff --check
```

Tests compare 765 exhaustive small models with direct assignment enumeration
(2,295 base/probe optimizations) and every request-subset shortage, plus 150
seeded models. CLI regressions cover gates, invalid files/JSON and resource
bounds. Example checks execute eight CLI cases and verify this output and API.
The release check validates the explicit file list, local links, Python syntax,
permissions and heuristic sensitive-text patterns. It is not a privacy guarantee.
No static type checker or full linter is configured; syntax parsing is not typing.
CI uses standard public runners, Python 3.13/3.15 and pinned actions.

An independently written integer residual-flow solver computes a maximum
assignment. Residual reachability yields a capacitated Hall shortage witness.
The solver repeats once per resource after adding exactly one slot, with full
reassignment allowed. [Architecture](docs/architecture.md) explains the proof,
complexity and tradeoffs; [AGENTS](AGENTS.md) gives contributor boundaries.

## Limits and credit

This is a finite snapshot, not a scheduler or capacity purchase recommendation.
All requests have equal value and unit demand. No durations, priorities, costs,
preferences, uncertain availability or multi-resource bundles are modeled.
One witness may combine separate shortages; it is not the smallest explanation.
One-step probe gains are not additive; recompute after combined changes.
The input limit is a deliberate small-model boundary.
Output contains supplied IDs and relationships: it is not anonymous.

Matching, capacity constraints and Hall witnesses already exist in other tools.
The focus here is the specific extra-slot decision, an inspectable report and a
CLI gate. [Related work](docs/related-work.md) records substantial overlaps and
comparison limits. Original code/examples/tests were created with AI assistance;
see [NOTICE](NOTICE.md) for dependencies and provenance. [MIT license](LICENSE).
