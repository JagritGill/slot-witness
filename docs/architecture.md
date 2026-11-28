# Architecture and tradeoffs

`input.py` bounds local loading and validates exact JSON-shaped data. `core.py`
has a deterministic integer flow solver and the public `audit` function.
`report.py` formats text; `__main__.py` handles the CLI and gate. Tests include a
separate brute assignment/subset oracle. No third-party runtime packages.

## Model and solver

Create source -> request edges of capacity one, permitted request -> resource
edges of capacity one, and resource -> sink edges of the declared capacity.
Integer flows correspond to assignments: each request occupies at most one slot
and no resource exceeds capacity. A breadth-first residual path adds one unit;
reverse edges allow earlier choices to be reassigned. Continue until no path
reaches the sink. This is the established augmenting-path max-flow method, not a
new algorithm. IDs and options are sorted before vertex numbering. Determinism
does not imply lexicographic optimality, fairness or preference satisfaction.

With unmatched requests, the final unsuccessful search visits all nodes reachable
from the source. Let S be its request nodes and N(S) all their allowed resources.
Every resource in N(S) is reached: an unused edge reaches it directly; if the
request's edge to it is used, that resource is how this matched request was reached.
Every such resource is saturated, since otherwise the sink would be reachable.
All requests assigned to those resources are reached through reverse edges.
Thus |S| - sum(capacity of N(S)) equals the total unmatched count and is positive.
The emitted lists and capacity sum let a reader check the shortage directly.
No witness is returned when all requests fit. Empty options and zero capacities
work with the same argument; no special position-based fallback exists.

This witness proves a shortage for the supplied model, not for real infrastructure.
It need not be minimal by inclusion, size or number of resources. The displayed
unmatched IDs are only the losers in one maximum assignment; they are not all
requests that could be left out of another equally good assignment.

## Probes, bounds and costs

For each resource, rebuild the same network with that resource's capacity plus
one, allowing all assignments to change. Gain is the revised maximum minus the
base maximum and is 0 or 1. Each probe is independent. Combining probes requires
recomputation; this report does not solve a minimum-cost repair problem. A probe
of an input capacity of 1,000,000,000 reports the derived 1,000,000,001 internally;
the input schema's maximum remains unchanged.

N <= 24 requests, R <= 24 resources and V=N+R+2 <= 50 vertices. A dense residual
matrix simplifies inspection. At most N augmentations plus a final search scan
O(V squared) entries each. Base plus R probes take
O((R+1)(N+1)V squared) time and O(V squared + N + R + E) space, including the
report and at most E=576 compatibility edges. Large capacities are integers, not
expanded slot objects. These are algorithmic bounds, not measured benchmarks.

## Input and output boundaries

The public API validates builtin JSON-shaped dictionaries/lists and returns fresh
data. The CLI reads a bounded trusted local regular file and never follows a
final-component symlink. Parent symlinks/concurrent replacement are outside the
threat model. Parser errors do not echo raw snapshot contents. Output IDs are
restricted printable ASCII, but their meaning and compatibility can be sensitive.
Users are responsible for sharing synthetic or otherwise permitted inputs.

Tests independently enumerate assignments and all request subsets; they do not
use residual flow to compute their expected optimum or shortage. A separate
example runner exercises the installed interpreter's module entry point. Release
checks are conservative heuristics and an allowlist, not a proof of provenance or
absence of secrets. [README](../README.md) documents supported commands and limits;
[related work](related-work.md) credits established concepts.
