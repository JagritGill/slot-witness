import copy
import itertools
import json
from pathlib import Path
import random
import unittest

from slot_witness import InputError, audit

ROOT = Path(__file__).resolve().parents[1]


def model(capacities, options):
    return {"resources": [{"id": key, "capacity": value} for key, value in capacities.items()],
            "requests": [{"id": key, "options": list(value)} for key, value in options.items()]}


def brute(capacities, options):
    best = 0
    for placement in itertools.product(*[(None, *choices) for choices in options.values()]):
        if all(placement.count(resource) <= capacity for resource, capacity in capacities.items()):
            best = max(best, sum(choice is not None for choice in placement))
    return best


class CoreTests(unittest.TestCase):
    def check_model(self, capacities, options):
        result = audit(model(capacities, options))
        optimum = brute(capacities, options)
        self.assertEqual(result["matched"], optimum)
        assigned = {row["request"]: row["resource"] for row in result["assignment"]}
        self.assertEqual(len(assigned), optimum)
        self.assertEqual(sorted(set(options) - set(assigned)), result["unmatched"])
        self.assertEqual(result["unmatched_count"], len(options) - optimum)
        self.assertEqual(result["all_fit"], optimum == len(options))
        for request, resource in assigned.items():
            self.assertIn(resource, options[request])
        for resource, capacity in capacities.items():
            self.assertLessEqual(list(assigned.values()).count(resource), capacity)
        # Enumerate every request subset to independently check Hall deficiency.
        maximum_shortage = 0
        names = list(options)
        for mask in range(1 << len(names)):
            subset = [name for i, name in enumerate(names) if mask & (1 << i)]
            neighbors = {resource for name in subset for resource in options[name]}
            maximum_shortage = max(maximum_shortage,
                                   len(subset) - sum(capacities[r] for r in neighbors))
        self.assertEqual(maximum_shortage, len(options) - optimum)
        witness = result["shortage_witness"]
        if maximum_shortage:
            neighbors = sorted({r for name in witness["requests"] for r in options[name]})
            self.assertEqual(witness["resources"], neighbors)
            self.assertEqual(witness["request_count"], len(witness["requests"]))
            self.assertEqual(witness["capacity"], sum(capacities[r] for r in neighbors))
            self.assertEqual(witness["shortage"], maximum_shortage)
            self.assertEqual(witness["request_count"] - witness["capacity"], maximum_shortage)
        else:
            self.assertIsNone(witness)
        for probe in result["capacity_probes"]:
            changed = dict(capacities)
            changed[probe["resource"]] += 1
            self.assertEqual(probe["matched"], brute(changed, options))
            self.assertEqual(probe["gain"], probe["matched"] - optimum)
            self.assertIn(probe["gain"], (0, 1))
        return result

    def test_exhaustive_assignment_and_subset_oracles(self):
        checked = 0
        subsets = [[], ["a"], ["b"], ["a", "b"]]
        for n in range(4):
            for choices in itertools.product(subsets, repeat=n):
                for ca, cb in itertools.product(range(3), repeat=2):
                    self.check_model({"a": ca, "b": cb},
                                     {f"q{i}": choice for i, choice in enumerate(choices)})
                    checked += 1
        self.assertEqual(checked, 765)  # 2,295 base/probe brute optimizations.

    def test_seeded_larger_models(self):
        rng = random.Random(20261128)
        for _ in range(150):
            capacities = {f"r{i}": rng.randrange(4) for i in range(rng.randrange(5))}
            options = {f"q{i}": [r for r in capacities if rng.randrange(2)]
                       for i in range(rng.randrange(7))}
            self.check_model(capacities, options)

    def test_demo_decision_and_after(self):
        before = audit(json.loads((ROOT / "examples/before.json").read_text()))
        self.assertEqual((before["requested"], before["nominal_capacity"], before["matched"]), (4, 4, 3))
        self.assertEqual(before["requests_without_usable_option"], [])
        self.assertEqual(before["shortage_witness"]["resources"], ["arm"])
        self.assertEqual([p["gain"] for p in before["capacity_probes"]], [1, 0])
        self.assertTrue(audit(json.loads((ROOT / "examples/after.json").read_text()))["all_fit"])

    def test_augmenting_path_reassigns_earlier_request(self):
        result = self.check_model({"r1": 1, "r2": 1}, {"a": ["r1", "r2"], "b": ["r1"]})
        self.assertEqual(result["assignment"], [{"request": "a", "resource": "r2"},
                                                {"request": "b", "resource": "r1"}])

    def test_empty_and_unusable_choices(self):
        self.check_model({}, {})
        self.check_model({}, {"q": []})
        result = self.check_model({"r": 0}, {"q": ["r"], "z": []})
        self.assertEqual(result["requests_without_usable_option"], ["q", "z"])
        self.assertEqual(result["shortage_witness"]["resources"], ["r"])

    def test_order_independence_and_no_mutation(self):
        value = model({"b": 1, "a": 1}, {"z": ["b", "a"], "y": ["b", "a"], "x": ["b"]})
        saved = copy.deepcopy(value)
        first = audit(value)
        self.assertEqual(value, saved)
        value["resources"].reverse()
        value["requests"].reverse()
        for row in value["requests"]:
            row["options"].reverse()
        self.assertEqual(audit(value), first)

    def test_boundaries_and_large_capacities_without_slot_expansion(self):
        caps = {f"r{i}": 10**9 for i in range(24)}
        result = audit(model(caps, {f"q{i}": list(caps) for i in range(24)}))
        self.assertEqual(result["matched"], 24)
        self.assertEqual(result["nominal_capacity"], 24 * 10**9)
        self.assertEqual(result["capacity_probes"][0]["new_capacity"], 10**9 + 1)
        self.assertTrue(all(p["gain"] == 0 for p in result["capacity_probes"]))

    def test_invalid_models(self):
        base = model({"r": 1}, {"q": ["r"]})
        invalid = [None, [], {}, {**base, "extra": 1}]
        invalid += [model({"r": c}, {"q": ["r"]}) for c in (-1, True, 1.0, "1", 10**9 + 1)]
        invalid += [model({"r": 1}, {"q": choices}) for choices in (["missing"], ["r", "r"], [None])]
        invalid += [model({name: 1}, {}) for name in ("", "1a", "a/b", "a\n", "é", "x" * 33)]
        for section in ("resources", "requests"):
            value = copy.deepcopy(base)
            value[section] *= 2
            invalid.append(value)
            value = copy.deepcopy(base)
            value[section][0]["extra"] = 0
            invalid.append(value)
            invalid.append({**base, section: {}})
        invalid.append(model({f"r{i}": 1 for i in range(25)}, {}))
        invalid.append(model({}, {f"q{i}": [] for i in range(25)}))
        invalid.append({"resources": [], "requests": [{"id": "q", "options": "r"}]})
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(InputError):
                audit(value)

    def test_namespaces_are_separate(self):
        result = self.check_model({"same": 1}, {"same": ["same"]})
        self.assertTrue(result["all_fit"])
