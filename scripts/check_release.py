"""Finite release inventory, local link, syntax and heuristic sensitive-text checks."""

import ast
from pathlib import Path
import re
import stat
from urllib.parse import unquote, urlsplit

FILES = frozenset("""
.github/workflows/verify.yml .gitignore AGENTS.md LICENSE NOTICE.md README.md
docs/architecture.md docs/related-work.md
examples/before.json examples/after.json examples/reroute.json examples/empty.json
slot_witness/__init__.py slot_witness/__main__.py slot_witness/core.py
slot_witness/input.py slot_witness/report.py
scripts/check_examples.py scripts/check_release.py
tests/test_core.py tests/test_cli.py tests/test_release.py
""".split())
PATTERNS = [r"AKIA[A-Z0-9]{16}", r"gh[pousr]_[A-Za-z0-9]{30,}",
            r"github_pat_[A-Za-z0-9_]{20,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
            r"/(?:Users|home)/[A-Za-z0-9_.-]+/"]


def check(root):
    root = Path(root).resolve()
    found = set()
    for path in root.rglob("*"):
        relative = path.relative_to(root).as_posix()
        if relative == ".git" or relative.startswith(".git/"):
            continue
        if path.is_symlink():
            raise ValueError("symlink in release")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError("nonregular release entry")
        found.add(relative)
    if found != FILES:
        raise ValueError(f"inventory mismatch: missing={sorted(FILES-found)}, extra={sorted(found-FILES)}")
    links = syntax = 0
    for name in sorted(FILES):
        path = root / name
        info = path.stat()
        if stat.S_IMODE(info.st_mode) != 0o644 or info.st_size > 65536:
            raise ValueError(f"unexpected size/mode: {name}")
        text = path.read_text(encoding="utf-8")
        if any((ord(c) < 32 and c not in "\n\t") or ord(c) == 127 for c in text):
            raise ValueError(f"control character: {name}")
        if any(re.search(pattern, text) for pattern in PATTERNS):
            raise ValueError(f"sensitive-text pattern: {name}")
        if name.endswith(".py"):
            ast.parse(text, filename=name)
            syntax += 1
        if name.endswith(".md"):
            for target in re.findall(r"\[[^\]]+\]\(([^\s)]+)\)", text):
                parts = urlsplit(target)
                if parts.scheme or parts.netloc or not parts.path:
                    continue
                linked = (path.parent / unquote(parts.path)).resolve()
                if not linked.is_relative_to(root) or not linked.is_file():
                    raise ValueError(f"broken/outside local link: {name}")
                links += 1
    return {"files": len(found), "local_links": links, "python_syntax_files": syntax}


if __name__ == "__main__":
    print(check(Path(__file__).resolve().parents[1]))
