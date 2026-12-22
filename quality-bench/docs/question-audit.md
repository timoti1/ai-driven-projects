# Question and scoring audit

Audit of benchmark items and scorer edge cases where most or all tested models
were marked wrong. Corrections require an external source or a demonstrable
scorer bug; model consensus alone is not treated as evidence.

## Scoring fixes

- **MATH infinity/union notation** (`score.py`): normalize `infinity`, `infty`,
  `inf`, `oo`, `∞` to `inf`, and `\cup`, `∪`, `union`, interval `U` to `∪`.
  Fixes answers such as `[1, infinity)` vs `[1,\infty)` and
  `(-infinity, -2) U (-1, 0) U (1, infinity)` vs the LaTeX truth string.
- **MATH embedded choices** (`score.py`): when a MATH problem contains its own
  `(A) … (E)` options, a single-letter answer is mapped to that option before
  equivalence checking (for example `2182` option `A = 29`, `3091` option
  `C = 2320`).
- **Invalid items** (`score.py`, `webapp/store.py`, `verify.py`): a truth item
  with `"invalid": true` is excluded from the scored total. Used only for items
  that are demonstrably malformed as published.
- **Accepted alternatives** (`score.py`, `webapp/store.py`, `verify.py`): truth
  items may carry `"accept": [...]` for additional answers backed by an external
  source.
- **Verification** (`verify.py`): reuses the same scoring functions as
  `score.py` instead of its old substring check.
- **BBH answer forms** (`score.py`, `webapp/store.py`): accept both `(D)` and `D`,
  and compare word-sorting answers with commas or spaces as separators.
- **Answer key suffixes** (`score.py`, `webapp/store.py`): if an answer key has an
  extra prefix or mistyped task prefix and its trailing id matches exactly one
  question id, map it to that id.
- **MATH notation** (`score.py`): canonicalize leading zeros (`072` = `72`),
  LaTeX `\\theta`, and simple function-call parentheses (`tan(theta)` = `tan theta`).
- **Terminal firewall wording** (`prepare_terminal_hard.py`, task sandboxes): the
  firewall action in `fw.log` is `BLOCK`, so the task now says `action BLOCK`
  instead of the ambiguous past-tense `were BLOCKED`.

## External verification

The original dataset rows were checked against Hugging Face:

- MMLU: `cais/mmlu` (`all`, `test`) — dataset answer keys.
- MMLU audit: [edinburgh-dawg/mmlu-redux](https://huggingface.co/datasets/edinburgh-dawg/mmlu-redux) —
  reviewed subset with `error_type`, `source`, and `correct_answer`.
- ARC: `allenai/ai2_arc` (`ARC-Challenge`, `test`) — original `answerKey`.
- WinoGrande: `allenai/winogrande` (`winogrande_l`, `train`) — original answers.

## Keep: externally confirmed corrections

| Bench | ID | Dataset key | Corrected | Source / reason |
|---|---:|---:|---:|---|
| MMLU | 1286 | 1 (Phallic) | 0 (Anal) | MMLU-Redux: `wrong_groundtruth`, correct answer `0`, source [Psychosexual development](https://en.wikipedia.org/wiki/Psychosexual_development). Cleanliness/order is the Anal stage. |
| MMLU | 13770 | 0 (MERS) | 1 (SARS) | MMLU-Redux: `wrong_groundtruth`, correct answer `B`, source *Human Virology* 5e. |

## Keep: excluded as malformed

| Bench | ID | Reason |
|---|---:|---|
| MMLU | 2999 | MMLU-Redux: `bad_question_clarity`; original question ends with “can be interpreted in all of the following ways **except**”, which is missing from the published MMLU item. Dataset key `B` refers to that missing stem, so the item is scored as invalid. |
| MMLU | 239 | Option D is published as the self-referential `A and D`; the item has no valid answer among the printed choices. |

## Reverted: no external evidence for changing the dataset key

These were initially changed based on domain reasoning/model consensus, but the
original dataset key is present in the official Hugging Face records and no
independent erratum was found. They are restored to the dataset keys:

| Bench | ID | Restored key |
|---|---:|---:|
| MMLU | 5464 | 3 |
| MMLU | 13410 | 3 |
| MMLU | 13892 | 2 |
| MMLU | 9225 | 2 |
| ARC | 190 | C |
| WinoGrande | 1375 | 2 |
| WinoGrande | 1957 | 1 |
| WinoGrande | 2480 | 2 |
| WinoGrande | 3393 | 2 |

HellaSwag majority-wrong items are grounded in video continuations and were not
changed; they reflect model errors rather than malformed labels.
