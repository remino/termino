# Termino

FIGlet block fonts.

2026 Rémino Rem <https://remino.net/>

<!-- mtoc-start -->

- [Inspiration](#inspiration)
- [Installation & Usage](#installation--usage)
- [Development](#development)
- [Releases](#releases)
- [Homebrew](#homebrew)
- [Licence](#licence)

<!-- mtoc-end -->

## Inspiration

The fonts were inspired by the
[Termina font family by Fort Foundry](https://fortfoundry.com/fonts/termina).
The latter is used in the original RÉMINO wordmark, then this FIGlet font was
made to render a
[terminal version of the logo](https://github.com/remino/rmnlogo).

## Installation & Usage

Install all font variants locally:

```sh
make install PREFIX="$HOME/.local"
```

Use the standard font for text:

```sh
figlet -d "$HOME/.local/share/figlet" -f termino "TERMINO"
```

Use `termino-raster` for the original eight-row `#` raster from `glyphs.txt`:

```sh
figlet -d "$HOME/.local/share/figlet" -f termino-raster "TERMINO"
```

Use `termino-tabular` when numbers need equal-width, centered cells:

```sh
figlet -d "$HOME/.local/share/figlet" -f termino-tabular "2026"
```

Use `termino-mono` when every character needs an equal-width, centered cell:

```sh
figlet -d "$HOME/.local/share/figlet" -f termino-mono "TERMINO"
```

`termino-clock` displays the 24-hour time, weekday, date/month, and year in a
single unpadded frame by default. Use `--live` for a centered, refreshing
terminal clock:

```sh
termino-clock
termino-clock --live --mono --no-seconds
```

See `man termino-clock` for clock options, configuration, controls, and exit
statuses.

`FONTDIR` overrides the destination when a different FIGlet font directory is
needed.

## Development

Each glyph in `src/glyphs.txt` has a character label followed by eight rows made
of `#` and spaces. The first and last rows are deliberately empty. The builder
combines every pair into a terminal block: `##` becomes `█`, `# ` becomes `▀`,
and ` #` becomes `▄`.

```sh
make build   # regenerate all Termino font variants
make view    # preview the printable ASCII character set
make watch   # rebuild and preview after src/glyphs.txt changes
```

## Releases

Create a local release commit and annotated tag from a clean worktree:

```sh
make release RELEASE_TYPE=patch
```

`RELEASE_TYPE` accepts `initial`, `major`, `minor`, or `patch`. The command
updates `VERSION` for the latter three types, rebuilds the fonts, then creates
the `v<version>` commit and tag. `initial` tags the existing committed source at
the current `VERSION` without creating an empty release commit.

To push the release, create its GitHub release, and generate the Homebrew
formula after GitHub publishes the tag archive:

```sh
make release RELEASE_TYPE=patch PUBLISH_GITHUB=1
```

The publishing path requires an `origin` remote and the GitHub CLI (`gh`).

## Homebrew

The formula uses `homebrew/termino.rb.mustache`, following the release-template
approach used by the other RÉMINO tools. After tagging and publishing a release,
generate the tap formula; its SHA-256 is calculated from the GitHub tag tarball:

```sh
make formula
```

The version comes from the `VERSION` file. Pass `VERSION=<version>` only when
you need to override it; `SHA256=<digest>` reuses a previously calculated
checksum, `RELEASE_TARBALL_URL` can point to a mirror, and `REVISION=<number>`
adds Homebrew's optional formula revision for a packaging-only update.

This prints the formula to standard output. Set `TAP_FORMULA` to write it to a
file instead:

```sh
make formula TAP_FORMULA=/path/to/Formula/termino.rb
```

Homebrew installs all font variants under the Termino keg. Pass its font
directory to FIGlet explicitly, for example:

```sh
figlet -d "$(brew --prefix termino)/share/figlet" -f termino "TERMINO"
```

Install the optional clock with `brew install termino --with-clock`.

## Licence

See `LICENSE.txt`.
