"""Exercise real entry points and pin the README's practical example."""

import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def call(args, code=0):
    result = subprocess.run([sys.executable, "-B", "-m", "slot_witness", *args],
                            cwd=ROOT, text=True, capture_output=True, timeout=10)
    assert result.returncode == code, (args, result.returncode, result.stderr)
    assert result.stderr == "", result.stderr
    return result.stdout


def main():
    text = call(["examples/before.json"])
    readme = (ROOT / "README.md").read_text()
    expected = re.search(r"```text\n(.*?)```", readme, re.S).group(1)
    assert text == expected
    before = json.loads(call(["examples/before.json", "--json"]))
    assert (before["matched"], before["unmatched_count"]) == (3, 1)
    assert [p["gain"] for p in before["capacity_probes"]] == [1, 0]
    assert call(["examples/before.json", "--max-unmatched", "0"], 1) == text
    assert call(["examples/before.json", "--max-unmatched", "1"]) == text
    assert "Assigned: 4/4" in call(["examples/after.json", "--max-unmatched", "0"])
    reroute = json.loads(call(["examples/reroute.json", "--json"]))
    assert reroute["assignment"] == [{"request": "a", "resource": "r2"},
                                      {"request": "b", "resource": "r1"}]
    empty = json.loads(call(["examples/empty.json", "--json"]))
    assert empty["all_fit"] and empty["shortage_witness"] is None
    assert "--max-unmatched" in call(["--help"])
    sys.path.insert(0, str(ROOT))
    code = re.search(r"```python\n(.*?)```", readme, re.S).group(1)
    exec(compile(code, "README API", "exec"), {})
    print("8 CLI cases, README text output and README API: passed")


if __name__ == "__main__":
    main()
