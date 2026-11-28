"""Integer residual-flow assignment and independently checkable shortages."""

from collections import deque

from .input import validate


def _solve(capacities, options):
    requests = list(options)
    resources = list(capacities)
    offset = 1 + len(requests)
    sink = offset + len(resources)
    size = sink + 1
    residual = [[0] * size for _ in range(size)]
    resource_vertex = {name: offset + i for i, name in enumerate(resources)}
    for i, name in enumerate(requests, 1):
        residual[0][i] = 1
        for choice in options[name]:
            residual[i][resource_vertex[choice]] = 1
    for name, capacity in capacities.items():
        residual[resource_vertex[name]][sink] = capacity

    matched = 0
    while True:
        parent = [-1] * size
        parent[0] = 0
        queue = deque([0])
        while queue and parent[sink] == -1:
            vertex = queue.popleft()
            for neighbor, remaining in enumerate(residual[vertex]):
                if remaining > 0 and parent[neighbor] == -1:
                    parent[neighbor] = vertex
                    queue.append(neighbor)
        if parent[sink] == -1:
            break
        # Every augmenting path starts at a unit request edge.
        vertex = sink
        while vertex != 0:
            previous = parent[vertex]
            residual[previous][vertex] -= 1
            residual[vertex][previous] += 1
            vertex = previous
        matched += 1

    assignments = []
    unmatched = []
    for i, name in enumerate(requests, 1):
        choices = [choice for choice in options[name]
                   if residual[resource_vertex[choice]][i] == 1]
        if choices:
            assignments.append({"request": name, "resource": choices[0]})
        else:
            unmatched.append(name)

    witness = None
    if unmatched:
        # The final unsuccessful BFS visits the whole residual source side.
        group = [name for i, name in enumerate(requests, 1) if parent[i] != -1]
        neighbors = sorted({choice for name in group for choice in options[name]})
        capacity = sum(capacities[choice] for choice in neighbors)
        witness = {"requests": group, "resources": neighbors,
                   "request_count": len(group), "capacity": capacity,
                   "shortage": len(group) - capacity}
    return matched, assignments, unmatched, witness


def audit(value):
    """Validate a JSON-shaped snapshot and return a deterministic schema-1 report.

    Each request consumes one whole slot on at most one allowed resource.
    Probe gains compare complete re-optimizations, not a frozen assignment.
    """
    capacities, options = validate(value)
    matched, assignment, unmatched, witness = _solve(capacities, options)
    probes = []
    for resource, capacity in capacities.items():
        changed = capacities.copy()
        changed[resource] += 1
        revised, _, _, _ = _solve(changed, options)
        probes.append({"resource": resource, "capacity": capacity,
                       "new_capacity": capacity + 1, "matched": revised,
                       "gain": revised - matched})
    return {"schema": 1, "requested": len(options), "matched": matched,
            "unmatched_count": len(unmatched), "all_fit": not unmatched,
            "nominal_capacity": sum(capacities.values()),
            "requests_without_usable_option": [name for name, choices in options.items()
                                                if not any(capacities[c] for c in choices)],
            "assignment": assignment, "unmatched": unmatched,
            "shortage_witness": witness, "capacity_probes": probes}
