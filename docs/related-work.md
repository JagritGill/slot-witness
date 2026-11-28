# Related work and provenance

Researched November 28, 2026 before implementation. Queries included `github
bipartite matching Hall deficiency witness capacity assignment CLI`, `online
bipartite matching visualizer Hall theorem capacity bottleneck allocation tool`,
`"Hall witness" "capacity" assignment tool`, `github bipartite matching resource
capacity sensitivity bottleneck checker`, and `"slot-witness" matching`.
The local portfolio catalog and public personal repository names were also checked.

## Substantial overlap

- [logicaffeine-proof matching documentation](https://docs.rs/logicaffeine-proof/latest/logicaffeine_proof/matching/index.html)
  is the closest mathematical comparator: it documents capacitated assignment,
  Hall shortage certificates, and certificate verification. Its documented
  capacity reduction expands slots into copies. These capabilities are established,
  not inventions here. Our bounded tool directly represents integer capacities
  and reports the exact marginal benefit of adding one slot to each resource.
- [NR Tech Studio's matching visualizer](https://nrtechstudio.com/tools/bipartite-matching-visualizer/)
  documents maximum matching, augmenting paths and Hall witnesses for unit
  matching. Its primary-page search excerpts were available; a direct page fetch
  returned HTTP 403. That limits this comparison. We share the explanatory
  witness idea and focus on capacity decisions and a command-line gate.
- [Matching Algorithm Visualiser](https://matchingalgorithmvisualiser.github.io/)
  by Yasser Oozeer supports capacity settings, many-to-many matching and animated
  graph exploration. Capacity-aware matching is already available there. Our
  deliverable is a fixed-snapshot JSON/text decision report, not an animation.
- [Tom Alexander's hopcroft-karp](https://github.com/Tom-Alexander/hopcroft-karp)
  provides maximum bipartite matching as a JavaScript library. We overlap on
  assignment cardinality but package a small Python CLI with explicit capacities,
  a shortage witness, per-resource probes and exit-code gates.
- [NetworkX maximum_flow](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.flow.maximum_flow.html)
  supplies general capacity-network solvers. Standard residual flow and minimum-cut
  reasoning underpin our independently written implementation. NetworkX can model
  this problem; it is not a dependency of this project.

## Deliberate scope and evidence

The practical question is which resource's extra compatible slot would help.
Four requests and four nominal slots need not fit: three requests may share only
two ARM slots while the fourth uses an x86 slot. The checked-in before/after
examples and tests show that another x86 slot gains nothing, while an ARM slot
raises the maximum assignment from three to four. We report one witness and one
deterministic maximum assignment, not all alternatives or a cheapest repair plan.

This is an independently implemented small workflow around established matching,
Hall and max-flow ideas. No claim of a globally unique idea, algorithm or feature
combination is made. Comparisons describe the pages read, not exhaustive feature
audits or benchmarks. The tools above were not installed or run. Search results
also surfaced source excerpts and algorithm descriptions; no comparator code,
tests, fixtures, prose or assets were copied, translated or vendored. New code,
synthetic fixtures and brute-force oracle tests were written for this project
with AI assistance. Routine release-check conventions and previously verified
CI pins follow the personal portfolio workflow; see [NOTICE](../NOTICE.md).
