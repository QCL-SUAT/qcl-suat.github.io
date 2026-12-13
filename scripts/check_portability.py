#!/usr/bin/env python3
"""Cross-machine portability gate for the QCL-SUAT repository.

Scans all git-tracked source files for machine-coupled absolute paths,
hardcoded interpreter paths, or /tmp literals. Read-only: exits 0 when
clean, 1 with findings otherwise.

Usage (from any working directory):
    python3 scripts/check_portability.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TEXT_EXTS = {
    ".py", ".js", ".mjs", ".sh", ".html", ".md", ".yml", ".yaml",
    ".css", ".json", ".xml", ".txt", ".rb", "",
}
SKIP_FILES = {
    "Gemfile.lock",
    "package-lock.json",
}

# Each rule: (id, description, regex)
RULES: list[tuple[str, str, re.Pattern[str]]] = [
    ("user-home-unix", "Unix user home path", re.compile(r"(?:/Users/|/home/)[A-Za-z0-9._-]+")),
    ("user-home-win", "Windows drive/user path", re.compile(r"[A-Za-z]:\\(?:Users|Program Files)\\")),
    ("hardcoded-tmp", "Hardcoded /tmp path", re.compile(r"(?<![A-Za-z0-9_.-])/tmp(?:/|['\"\s]|$)")),
    ("homebrew-abs", "Hardcoded Homebrew prefix", re.compile(r"/opt/homebrew/")),
]

# Explicit allowlist: (repo-relative path, rule_id) -> reason
ALLOWLIST: dict[tuple[str, str], str] = {
    ("scripts/check_portability.py", "user-home-unix"): "Pattern definitions inside this gate itself",
    ("scripts/check_portability.py", "user-home-win"): "Pattern definitions inside this gate itself",
    ("scripts/check_portability.py", "hardcoded-tmp"): "Pattern definitions inside this gate itself",
    ("scripts/check_portability.py", "homebrew-abs"): "Pattern definitions inside this gate itself",
}


def tracked_files() -> list[Path]:
    proc = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z"],
        capture_output=True,
        check=True,
    )
    out: list[Path] = []
    for raw in proc.stdout.split(b"\0"):
        if not raw:
            continue
        rel_str = raw.decode("utf-8")
        p = ROOT / rel_str
        if p.name in SKIP_FILES or not p.is_file():
            continue
        if p.suffix.lower() not in TEXT_EXTS:
            continue
        out.append(p)
    return out


def main() -> int:
    files = tracked_files()
    findings: list[str] = []
    for p in files:
        rel_str = p.relative_to(ROOT).as_posix()
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for rule_id, desc, pat in RULES:
                if (rel_str, rule_id) in ALLOWLIST:
                    continue
                m = pat.search(line)
                if m:
                    findings.append(f"{rel_str}:{lineno} [{rule_id}] {desc}: {m.group(0)!r}")
    print(f"[portability] scanned {len(files)} tracked text files, {len(findings)} finding(s)")
    if findings:
        for f in findings:
            print(" -", f)
        return 1
    print("PORTABILITY OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
