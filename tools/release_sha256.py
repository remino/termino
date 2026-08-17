#!/usr/bin/env python3
"""Print the SHA-256 digest for a release archive URL."""

from __future__ import annotations

import hashlib
import sys
import urllib.error
import urllib.request


def sha256_for_url(url: str) -> str:
    """Return the SHA-256 digest for the content downloaded from *url*."""
    digest = hashlib.sha256()
    try:
        with urllib.request.urlopen(url) as response:
            while chunk := response.read(1024 * 1024):
                digest.update(chunk)
    except urllib.error.URLError as error:
        raise SystemExit(f"could not download {url}: {error.reason}") from error

    return digest.hexdigest()


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} URL")

    print(sha256_for_url(sys.argv[1]))


if __name__ == "__main__":
    main()
