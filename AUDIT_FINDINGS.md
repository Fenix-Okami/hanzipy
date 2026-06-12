# Hanzipy Audit Findings

Audit date: 2026-06-12

Scope: dictionary definitions, pinyin/pronunciation data, radical decomposition
consistency, and the test/development setup.

## Summary

This branch now records the audit findings and applies the concrete fixes that
could be made without inventing new source data. The PyTest/dev setup fix is
already published separately on branch `codex/add-pytest-dev-setup` and draft
PR #1.

Implemented in this branch:

- Parse all CEDICT rows instead of skipping the first 30 lines.
- Index every CEDICT entry under both simplified and traditional lookup keys.
- Accept CJK Extension and Compatibility Ideograph ranges in Hanzi validation.
- Load `irregular_phonetics.txt` during dictionary initialization.
- Resolve one-component decomposition aliases in radical and graphical
  decomposition.
- Treat Unicode CJK stroke code points as terminal components with generated
  stroke meanings.
- Remove noisy component-index debug output.
- Repair spreadsheet-converted `1-Jun`/`4-Jun` pinyin values in
  `chinese_charfreq_simpl_trad.csv`.
- Add regression tests for the fixed cases.

Remaining source-data questions:

- Some frequency-file pronunciations intentionally disagree with exact
  CC-CEDICT lookup. These need a source-of-truth decision rather than a blind
  code change.
- The character-frequency CSV still contains one-off Private Use Area and CJK
  Compatibility rows without decomposition/meaning data. This branch does not
  fabricate meanings for those rows.

## Findings

### CEDICT entries are skipped during dictionary load

`hanzipy/dictionary.py` sets `CCEDICT_STARTING_LINE = 30` and starts parsing
`hanzipy/data/cedict_ts.u8` from that offset. The bundled CEDICT file starts
with real entries on line 1, not comments.

Observed impact:

- 30 raw CEDICT entries are absent from the loaded dictionary.
- 18 of those skipped entries contain CJK content.
- Examples include entries such as `2019\u51a0\u72c0\u75c5\u6bd2\u75c5`
  and `B\u7ad9`.

Recommended fix:

- Parse all non-comment, non-empty CEDICT lines instead of relying on a fixed
  starting line.

### Traditional/simplified lookup maps are incomplete

The dictionary loader updates only one lookup map in some duplicate/variant
branches. As a result, entries can exist in the raw CEDICT file but fail when
looked up by their traditional spelling.

Observed impact:

- 1,287 loaded CEDICT entries were not retrievable by their traditional key.
- 27 loaded CEDICT entries were not retrievable by their simplified key.
- Example: the raw file contains `\u5f8c \u540e [hou4]`, but
  `definition_lookup("\u5f8c")` fails while `definition_lookup("\u540e")`
  succeeds.

Recommended fix:

- Build simplified and traditional dictionaries independently for every parsed
  CEDICT entry.
- Add tests for simplified-only, traditional-only, and variant pairs.

### CJK validation excludes characters present in bundled data

Input validation currently checks only the basic CJK range `\u4e00-\u9fff`.
The bundled dictionary/decomposition data includes CJK Extension A/B characters.

Observed impact:

- Some entries present in the data are rejected as `NotAHanziCharacter` before
  lookup.
- Example: a CEDICT Extension A entry such as U+3A66 is rejected by the current
  regex.

Recommended fix:

- Replace the basic-block-only regex with a helper that accepts the CJK ranges
  represented by the bundled data.

### Irregular phonetic data is never loaded

`hanzipy/data/irregular_phonetics.txt` exists and `get_pinyin()` checks
`self.irregular_phonetics`, but `load_irregular_phonetics()` is not called from
`HanziDictionary.__init__()`.

Observed impact:

- The file contains 206 entries.
- Before manual loading, 181 entries were not returned by `get_pinyin()`.
- This reduces phonetic regularity coverage for components not found in
  CC-CEDICT.

Recommended fix:

- Call `load_irregular_phonetics()` during dictionary initialization.
- Add regression tests for component-only pronunciations such as U+9FB0.

### Radical decomposition stops too early for one-component aliases

`radical_decomposition()` and `graphical_decomposition()` recurse only when a
decomposition row has exactly two components. Some one-component aliases map to
smaller radical-level pieces, but the algorithm stops before resolving them.

Observed impact:

- Across 12,041 frequency-list characters, 2,861 radical-level output
  components were not present in `radical_with_meanings.json`.
- Example chain: U+662F references U+9FB0, and U+9FB0 maps to U+6B62, but
  U+9FB0 is returned as a radical-level component even though it has no radical
  meaning entry.

Recommended fix:

- Recurse through decomposable one-component aliases unless they are true
  terminal components.
- Add tests asserting every non-placeholder radical output has a radical
  meaning.

### Frequency pinyin sources disagree with dictionary pinyin

`leiden_freq_variants_removed.txt` has no obvious spreadsheet date conversion,
but it contains readings not covered by exact CC-CEDICT lookup.

Observed impact:

- 275 frequency rows listed pinyin readings not covered by exact dictionary
  lookup even when tone numbers were ignored.
- Examples include `\u8fd9` listing `zhe4/zhei4` while dictionary lookup
  returns only `zhe4`.

Recommended fix:

- Decide whether the frequency file or CEDICT should be authoritative for
  alternate readings.
- Add a reconciliation test or an allowlist for intentional source differences.

### Character frequency CSV contains spreadsheet-style pinyin corruption

`hanzipy/data/chinese_charfreq_simpl_trad.csv` contains pinyin values that look
auto-converted by spreadsheet software.

Observed impact:

- 31 rows contain month-style values such as `1-Jun` or `4-Jun`.
- Example: U+519B has `1-Jun` where `jun1` is expected.
- This file is currently used by the decomposer to choose characters to index,
  so the corruption has lower runtime impact than if it powered public pinyin
  APIs.

Recommended fix:

- Restore the affected pinyin cells from a clean source.
- Add a data validation test rejecting month-abbreviation patterns in pinyin
  columns.

## Fixes Already Published

Branch `codex/add-pytest-dev-setup` / PR #1 contains:

- PyTest pinned to the repo's existing tested version, `pytest==6.2.5`.
- A `test` optional dependency alias.
- README instructions for local dev installation and test execution.
- A Windows UTF-8 test-read fix for `radical_with_meanings.json`.

Validation for that branch:

- `python -m pip install -e ".[dev]"`
- `PYTHONIOENCODING=utf-8 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -B -m pytest -q`
  reported 17 passed, with only sandbox cache-write warnings.
