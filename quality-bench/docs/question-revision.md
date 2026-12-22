# Harder question revision

The fixed samples were rebuilt from the recorded runs of all complete, non-speech
models (15-16 LLM runs per text benchmark; the `qwen3-tts` run and partial runs
were ignored). Questions where every eligible model was correct were removed;
questions with at least one wrong answer were kept unchanged.

Replacement items were downloaded from the official benchmark sources and chosen
with deterministic heuristics that prefer less obvious, longer or multi-step
questions. The original blind/truth file formats and sample sizes are preserved.

| Bench | Removed (all models correct) | Kept mixed | Replacement source and selection |
|---|---:|---:|---|
| MMLU | 142 | 55 | `cais/mmlu` test: longer questions, similar-length choices, penalised uniquely-long correct choices |
| GSM8K | 83 | 17 | `openai/gsm8k` test: longest solutions / most reasoning steps |
| HellaSwag | 115 | 85 | `Rowan/hellaswag` validation: longer context and endings |
| ARC-Challenge | 177 | 23 | `allenai/ai2_arc` ARC-Challenge test: longer questions and choices |
| MATH | 66 | 34 | `dim/competition_math` train: Level 4-5, longest problems/solutions |
| WinoGrande | 104 | 96 | `allenai/winogrande` `winogrande_l` train: longer sentences and options |
| BBH | 50 | 50 | `lukaemon/bbh`: replaced easy `web_of_lies` items with harder subtasks (`logical_deduction_*`, `tracking_shuffled_objects_*`, `multistep_arithmetic_two`, `word_sorting`, `dyck_languages`, `object_counting`) |
| HumanEval | 26 | 4 | `openai/openai_humaneval` test: unused tasks with longer prompts and tests |
| Polyglot | 11 | 57 | same Aider Polyglot repository: replaced easy tasks with 11 harder Java exercises (`java_word-search`, `java_forth`, `java_custom-set`, `java_rational-numbers`, `java_house`, `java_twelve-days`, `java_food-chain`, `java_bowling`, `java_pov`, `java_bank-account`, `java_mazy-mice`) |
| ClassEval | 31 | 23 | official ClassEval source had only 3 runnable unused tasks (`ClassEval_28`, `ClassEval_31`, `ClassEval_35`); the other 28 all-correct tasks were hardened in place by removing class descriptions, method docstrings and doctest hints from the task prompt and skeleton |
| Terminal | 46 | 4 | local generated benchmark has no online answer key; each all-correct task was replaced by a new two-subtask task built from `terminal_sandboxes_hard` with a comma-separated combined answer |
| Terminal-hard | 34 | 16 | local generated benchmark; each all-correct task was replaced by a new three-subtask task built from `terminal_sandboxes_hard` with a comma-separated combined answer |

## Notes

- Polyglot Java grading uses JUnit 5 and AssertJ jars vendored under
  `vendor/polyglot/`; `codebench.py` compiles Java task sources and hidden tests
  and runs them with the JUnit console launcher.
- ClassEval task `ClassEval_31` uses `assertAlmostEqual` for the published
  floating-point correlation value; its reference solution and hidden test pass.
- The three replaced ClassEval ids (`ClassEval_1`, `ClassEval_3`, `ClassEval_6`)
  were removed from `code_tasks/classeval/`; their replacements are present with
  their official tests.
- Old run artifacts in `runs/` and `results/` were left untouched so the history
  remains inspectable; rescoring old runs against the revised questions is not
  expected to match the previous ids.


## Harder benchmark set with 16 categories

The 200-question knowledge/commonsense benches were reduced to 100 questions
each by dropping items both completed reference runs answered correctly and
identically (plus the two invalid MMLU items). Four new 100-question benchmarks
from public datasets replace the removed questions; the full run stays at 1420
questions but now uses 16 categories/containers:

| New bench | Source | Format |
|---|---|---|
| MMLU-Pro | `TIGER-Lab/MMLU-Pro` test | 10-choice A-J |
| SuperGPQA | `m-a-p/SuperGPQA` train, hard split | 10-choice A-J |
| GPQA Diamond | `hendrydong/gpqa_diamond_mc` test | 4-choice A-D |
| AIME | `MathArena/aime_2026`, `aime_2025`, `Maxwell-Jia/AIME_2024`, 10 from `AXCXEPT/AIME_1983_2023` | integer answer |
