#!/usr/bin/env python3
"""Build the Termino FIGlet fonts from the editable glyph master text file."""

from pathlib import Path

ROOT = Path(__file__).parents[1]
MASTER = ROOT / "src" / "glyphs.txt"
DESTINATIONS = {
    "termino": ROOT / "termino.flf",
    "termino-raster": ROOT / "termino-raster.flf",
    "termino-tabular": ROOT / "termino-tabular.flf",
    "termino-mono": ROOT / "termino-mono.flf",
}
END = "@"
RASTER_HEIGHT = 8
FONT_HEIGHT = RASTER_HEIGHT // 2
LETTER_GAP = 2
WORD_GAP = 4
TABULAR_DIGITS = frozenset("0123456789")
PIXEL_TO_BLOCK = {
    (" ", " "): " ",
    ("#", " "): "▀",
    (" ", "#"): "▄",
    ("#", "#"): "█",
}


def read_glyphs() -> dict[str, tuple[str, ...]]:
    """Read a character label followed by eight `#`/space raster rows."""
    glyphs: dict[str, tuple[str, ...]] = {}
    lines = MASTER.read_text(encoding="utf-8").splitlines()
    index = 0
    while index < len(lines):
        label = lines[index]
        line_number = index + 1
        index += 1
        if not label or label.startswith("#"):
            continue
        character = decode_label(label, line_number)
        if index + RASTER_HEIGHT > len(lines):
            raise ValueError(f"Glyph {label!r} on line {line_number} is missing rows")
        rows = tuple(lines[index:index + RASTER_HEIGHT])
        index += RASTER_HEIGHT
        if any(set(row) - {"#", " "} for row in rows):
            raise ValueError(f"Glyph {label!r} on line {line_number} may contain only # and spaces")
        if character in glyphs:
            raise ValueError(f"Duplicate glyph {character!r} on line {line_number}")
        glyphs[character] = rows

    if not glyphs:
        raise ValueError("glyphs.txt contains no glyphs")
    return glyphs


def decode_label(label: str, line_number: int) -> str:
    """Allow readable labels for space and punctuation, e.g. `[space]`, `[#]`."""
    if label == "[space]":
        return " "
    if label.startswith("[") and label.endswith("]") and len(label) == 3:
        return label[1]
    if len(label) == 1:
        return label
    raise ValueError(f"Expected a one-character label on line {line_number}: {label!r}")


def encode_glyph(rows: tuple[str, ...]) -> tuple[str, ...]:
    """Collapse each two-row raster slice into terminal block characters."""
    width = max(map(len, rows))
    padded = tuple(row.ljust(width) for row in rows)
    return tuple(
        "".join(PIXEL_TO_BLOCK[(top, bottom)] for top, bottom in zip(padded[index], padded[index + 1]))
        for index in range(0, RASTER_HEIGHT, 2)
    )


def render_font(glyphs: dict[str, tuple[str, ...]], *, variant: str) -> str:
    """Render the standard, raster, tabular-numeral, or monospaced font variant."""
    encoded_glyphs = (
        glyphs if variant == "termino-raster" else
        {character: encode_glyph(rows) for character, rows in glyphs.items()}
    )
    font_height = RASTER_HEIGHT if variant == "termino-raster" else FONT_HEIGHT
    digit_width = max(max(map(len, encoded_glyphs[digit])) for digit in TABULAR_DIGITS)
    mono_width = max(max(map(len, glyph)) for glyph in encoded_glyphs.values())
    variant_note = {
        "termino": ".",
        "termino-raster": " (source raster).",
        "termino-tabular": " (tabular numerals).",
        "termino-mono": " (monospaced).",
    }[variant]
    lines = [
        f"flf2a$ {font_height} 2 20 -1 2",
        "Termino — a FIGlet font inspired by the RÉMINO wordmark.",
        "Generated from glyphs.txt by tools/build_figlet_font.py" + variant_note,
    ]
    for codepoint in range(32, 127):
        character = chr(codepoint)
        glyph = encoded_glyphs[character]
        if variant == "termino-tabular" and character in TABULAR_DIGITS:
            glyph = tuple(row.center(digit_width) for row in glyph)
        elif variant == "termino-mono":
            glyph = tuple(row.center(mono_width) for row in glyph)
        # The wordmark uses two-column inter-letter gaps. A word gets a wider
        # dedicated advance without relying on trailing spaces in glyphs.txt.
        advance = mono_width + LETTER_GAP if variant == "termino-mono" else (
            WORD_GAP if character == " " else max(map(len, glyph)) + LETTER_GAP
        )
        lines.extend(f"{row.ljust(advance)}{END}" for row in glyph)
    lines[-1] += END
    return "\n".join(lines) + "\n"


def main() -> None:
    glyphs = read_glyphs()
    expected = {chr(codepoint) for codepoint in range(32, 127)}
    missing = expected - glyphs.keys()
    if missing:
        raise ValueError(f"glyphs.txt is missing: {''.join(sorted(missing))!r}")

    for name, destination in DESTINATIONS.items():
        destination.write_text(render_font(glyphs, variant=name), encoding="utf-8")


if __name__ == "__main__":
    main()
