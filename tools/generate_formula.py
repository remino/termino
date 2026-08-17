#!/usr/bin/env python3
"""Render the Termino Homebrew formula Mustache template for a release."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from release_sha256 import sha256_for_url


def main() -> None:
    if len(sys.argv) != 6:
        raise SystemExit("usage: generate_formula.py TEMPLATE OUTPUT VERSION [SHA256] RELEASE_TARBALL_URL")

    template_path = Path(sys.argv[1])
    output = sys.argv[2]
    version = sys.argv[3]
    sha256 = sys.argv[4].lower()
    archive_url = sys.argv[5]
    if not sha256:
        print(f"Calculating SHA256 for {archive_url}", file=sys.stderr)
        sha256 = sha256_for_url(archive_url)
    if not re.fullmatch(r"[0-9a-f]{64}", sha256):
        raise SystemExit("SHA256 must be a 64-character hexadecimal digest")

    context = {
        "formula_class": "Termino",
        "version": version,
        "sha256": sha256,
    }
    formula = template_path.read_text(encoding="utf-8")
    for key, value in context.items():
        formula = formula.replace("{{" + key + "}}", value)
    if "{{" in formula or "}}" in formula:
        raise SystemExit("unresolved Mustache placeholder in formula template")

    if output:
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(formula, encoding="utf-8")
    else:
        print(formula, end="")


if __name__ == "__main__":
    main()
