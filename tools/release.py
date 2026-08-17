#!/usr/bin/env python3
"""Create a Termino version, tag, and optional GitHub release."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).parents[1]
VERSION_FILE = ROOT / "VERSION"
GENERATED_FONTS = ("termino.flf", "termino-raster.flf", "termino-tabular.flf", "termino-mono.flf")
RELEASE_TYPES = ("initial", "major", "minor", "patch")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release_type", choices=RELEASE_TYPES)
    parser.add_argument("--github", action="store_true", help="push the tag and create a GitHub release")
    parser.add_argument(
        "--formula",
        type=Path,
        help="Homebrew formula output path after a GitHub release (defaults to stdout)",
    )
    return parser.parse_args()


def run(*command: str, capture_output: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=ROOT, check=True, text=True, capture_output=capture_output)


def output(*command: str) -> str:
    return run(*command, capture_output=True).stdout.strip()


def require_clean_worktree() -> None:
    if output("git", "status", "--porcelain"):
        raise SystemExit("release requires a clean Git worktree")


def require_commit() -> None:
    try:
        run("git", "rev-parse", "--verify", "HEAD")
    except subprocess.CalledProcessError as error:
        raise SystemExit("release requires at least one existing commit") from error


def read_version() -> tuple[int, int, int]:
    version = VERSION_FILE.read_text(encoding="utf-8").strip()
    match = re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version)
    if not match:
        raise SystemExit(f"VERSION must be a semantic version, got {version!r}")
    return tuple(map(int, match.groups()))


def version_for(release_type: str) -> str:
    major, minor, patch = read_version()
    if release_type == "major":
        major, minor, patch = major + 1, 0, 0
    elif release_type == "minor":
        minor, patch = minor + 1, 0
    elif release_type == "patch":
        patch += 1
    return f"{major}.{minor}.{patch}"


def require_new_tag(tag: str) -> None:
    if subprocess.run(("git", "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}"), cwd=ROOT).returncode == 0:
        raise SystemExit(f"tag already exists: {tag}")


def require_github_publishable() -> None:
    try:
        origin = output("git", "remote", "get-url", "origin")
    except subprocess.CalledProcessError as error:
        raise SystemExit("--github requires an origin Git remote") from error
    if not origin:
        raise SystemExit("--github requires an origin Git remote")
    if shutil.which("gh") is None:
        raise SystemExit("--github requires the GitHub CLI (gh)")


def verify() -> None:
    run("make", "build")
    run(sys.executable, "-m", "py_compile", "tools/build_figlet_font.py", "tools/generate_formula.py", "tools/release_sha256.py", "tools/release.py")
    run("git", "diff", "--check")


def create_local_release(version: str, release_type: str) -> str:
    tag = f"v{version}"
    require_new_tag(tag)
    verify()
    if release_type != "initial":
        VERSION_FILE.write_text(version + "\n", encoding="utf-8")
        run("git", "add", "VERSION", *GENERATED_FONTS)
        run("git", "commit", "-m", f"Release {tag}")
    run("git", "tag", "-a", tag, "-m", f"Termino {tag}")
    return tag


def publish_github(tag: str, version: str, formula: Path | None) -> None:
    run("git", "push", "origin", "HEAD")
    run("git", "push", "origin", tag)
    run("gh", "release", "create", tag, "--generate-notes")
    command = ["make", "formula", f"VERSION={version}"]
    if formula is not None:
        command.append(f"TAP_FORMULA={formula}")
    run(*command)


def main() -> None:
    args = parse_args()
    require_clean_worktree()
    require_commit()
    if args.github:
        require_github_publishable()

    version = version_for(args.release_type)
    tag = create_local_release(version, args.release_type)
    if args.github:
        publish_github(tag, version, args.formula)
    print(f"Released {tag}")


if __name__ == "__main__":
    main()
