# Question and scoring audit

Audit of benchmark items and scorer edge cases where most or all tested models
were marked wrong. Changes are limited to demonstrably wrong keys, ambiguous
items with a documented accepted alternative, and scorer equivalence rules.

## Scoring fixes

- **MATH infinity/union notation** (`score.py`): normalize `infinity`, `infty`,
  `inf`, `oo`, `∞` to `inf`, and `\cup`, `∪`, `union`, `U` between intervals
  to `∪`. Fixes correct answers such as `[1, infinity)` vs `[1,\infty)` and
  `(-infinity, -2) U (-1, 0) U (1, infinity)` vs the LaTeX truth string.
- **MATH embedded choices** (`score.py`): when a MATH problem contains its own
  `(A) … (E)` options, a single-letter answer is mapped to its option text
  before equivalence checking (for example `2182` option `A = 29`, `3091`
  option `C = 2320`).
- **Accepted alternatives** (`score.py`, `webapp/store.py`): truth items may
  carry `"accept": [...]` for additional defensible answers. Both the CLI
  scorer and web per-question/curve views honor them.
- **Verification** (`verify.py`): now reuses the same scoring functions as
  `score.py` instead of its old substring comparison.

## Corrected truth keys

| Bench | ID | Old | New | Reason |
|---|---:|---:|---:|---|
| MMLU | 1286 | 1 (Phallic) | 0 (Anal) | Cleanliness/order fixation is the Anal stage in Freud's theory. |
| MMLU | 2999 | 1 | 2 | `S(s) + O2(g) -> SO2(g)` combustion goes to completion; equal gas moles on both sides does not imply `Q ~ 1`. |
| MMLU | 239 | 3 | 0 | Option D literally reads "A and D" (self-referential/malformed); only A is true. |
| ARC | 190 | C (scatterplot) | D (stem and leaf) | One-variable speed data; stem-and-leaf shows individual values in most detail. |
| WinoGrande | 1957 | 1 (Joel) | 2 (Leslie) | Teacher was not sympathetic to Leslie because Leslie was well-prepared. |
| WinoGrande | 2480 | 2 (Jeffrey) | 1 (Lawrence) | Lawrence had the dog-walking chores tied to mixing soap and water. |

## Ambiguous items with accepted alternatives

| Bench | ID | Official | Also accepted | Reason |
|---|---:|---:|---:|---|
| MMLU | 13770 | 0 (MERS) | 1 (SARS) | Both are emergent coronaviruses; "thousands of deaths" is inaccurate for both historical outbreaks. |
| MMLU | 5464 | 3 (None) | 1 (two-sample t-test) | If treated as random samples, a two-sample t-test is standard; wording does not make the population/sample distinction clear. |
| MMLU | 13410 | 3 | 1, 2 | 1980s inequality has multiple standard explanations; wording does not isolate one. |
| MMLU | 13892 | 2 (Trench) | 3 (Badr) | Early-battle/conversion wording is historically ambiguous; Badr is the commonly cited answer. |
| MMLU | 9225 | 2 | 3 | Packing a knife for a school trip is not unambiguously morally wrong under the prompt's standard. |
| WinoGrande | 1375 | 2 (Craig) | 1 (Jason) | "Pain in their neck" + "dentist" is malformed/ambiguous; Jason is the pain-associated referent. |
| WinoGrande | 3393 | 2 (pruner) | 1 (brush) | Either the pruner is too wide for the brush or the brush opening is too narrow; wording is ambiguous. |

## Items left unchanged

HellaSwag majority-wrong items are grounded in video continuations and are not
changed by consensus; they reflect model errors rather than malformed labels.
Other isolated MMLU/ARC items with a defensible official key were left as-is.
