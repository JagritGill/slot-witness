"""Small deterministic report; IDs are explicit labels, not anonymized data."""


def render(report):
    lines = [f"Assigned: {report['matched']}/{report['requested']}",
             f"Nominal slots: {report['nominal_capacity']}",
             f"Unmatched: {', '.join(report['unmatched']) or '(none)'}"]
    witness = report["shortage_witness"]
    if witness:
        lines.append(f"Shortage: {witness['request_count']} requests, "
                     f"{witness['capacity']} compatible slots, "
                     f"deficit {witness['shortage']}")
        lines.append(f"  Requests: {', '.join(witness['requests'])}")
        lines.append(f"  Resources: {', '.join(witness['resources']) or '(none)'}")
    else:
        lines.append("Shortage: none")
    for probe in report["capacity_probes"]:
        lines.append(f"+1 {probe['resource']}: {probe['matched']} assigned "
                     f"(gain {probe['gain']})")
    return "\n".join(lines)
