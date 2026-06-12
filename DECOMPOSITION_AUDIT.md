# Hanzi Decomposition Audit

This branch focuses only on decomposition behavior: glyph placeholders, radical
resolution, graphical decomposition, and lookup noise.

## Findings

- `radical_decomposition()` and `graphical_decomposition()` only recursed into
  components with exactly two children. One-child aliases and source
  pseudo-glyphs could therefore leak into final output even when the data file
  had enough information to resolve them.
- CJK stroke components in the U+31C0..U+31EF block were emitted as terminal
  graphical/radical pieces, but `get_radical_meaning()` treated them as unknown.
- `get_characters_with_component()` printed the full component index on every
  call.
- `decompose_many()` only accepted the basic CJK block, so known extension
  components such as U+20087 could not be decomposed through that API.

## Fixes

- Radical and graphical decomposition now recurse through known decomposition
  rows regardless of child count, with a cycle guard.
- Radical decomposition stops on radicals and CJK stroke components; graphical
  decomposition continues until terminal graphical pieces.
- Known pseudo-glyph placeholders now resolve out of radical/graphical output.
  For example:
  - `是` radical output is now `[日, 一, 止]` instead of ending at `龰`.
  - `爱` radical output is now `[爫, 冖, 十, 又]`.
  - `橄` radical output no longer contains `No glyph available`.
- CJK stroke meanings are generated from Unicode names, e.g. `㇒` is
  `stroke p`.
- Component lookup no longer writes to stdout.
- `decompose_many()` accepts CJK extension/compatibility ideograph ranges.

## Current Audit Result

Checked 12,041 frequency-list characters after the fix:

- `radical` outputs containing `No glyph available`: 0
- radical components without a meaning: 49 unique components, all one-off
  Private Use Area rows; these are left unchanged rather than inventing data
- `once` outputs containing `No glyph available`: 855

The remaining `once` placeholders are intentional for now. `once` mirrors the
source file's first split, and some first-split components are unencoded
pseudo-glyphs. The deeper `radical` and `graphical` outputs now resolve those
placeholders whenever the source data provides a real decomposition.
