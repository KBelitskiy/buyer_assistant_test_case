# Stage 5 Error Analysis

Дата: 2026-05-22.

## Starting Point

Stage 4 targeted metrics showed three main defects:

- `products_contradict_answer` was overused for incomplete or generic answer text.
- Good category matches could be underrated, especially `case_002`.
- Exact-query pollution could be scored too generously, especially `case_005`.

## Prompt Iterations

### Iteration 1

Changes:

- Require `products_contradict_answer` only when answer explicitly promises a property that products violate.
- Do not penalize missing answer details when products cover the request.
- Push exact-query pollution toward `35` or lower.
- Protect broad/category good matches from unnecessary completeness penalties.

Targeted output: `outputs/stage5_targeted_predictions.jsonl`.

Result:

- Score metrics improved on the 15-case targeted slice.
- `case_005` moved to `35` with `exact_query_polluted`.
- `case_019`, `case_045`, `case_068`, `case_073` were scored `95`.
- `products_contradict_answer` was still overused in `case_002`, `case_004`, and `case_014`.

### Iterations 2-4

Changes:

- Explicitly forbid `products_contradict_answer` when evidence is only "answer did not mention X" or "answer is incomplete".
- Clarify that answer listing the same bad products is not an answer/product contradiction.
- Clarify that budget, age, allergy, diet, religion, and hard constraints should prefer `violates_hard_constraint` or `unsafe_or_diet_risk`.
- Clarify that `exact_query_polluted` applies only to exact product requests or narrow product categories.
- Clarify that "не плавленые сыры" excludes processed cheese; soft cheese and mozzarella are not errors by themselves.
- Clarify that younger-age child products can be safe but not ideal for older-child requests, usually `partial_but_useful`.

Final verification output: `outputs/stage5_v4_check_predictions.jsonl`.

Result on the 4-case verification slice:

- `case_002`: fixed to `95`, `good_match`.
- `case_004`: fixed to `82`, no `products_contradict_answer`.
- `case_014`: score still too high versus gold `15`, but main hard-constraint code is now present.
- `case_037`: still overrated as `95` versus gold `72`.

## Remaining Errors

- The judge can still add a secondary unrelated code, for example `exact_query_polluted` on a budget case.
- The judge still overrates safe but not ideal child-product matches for older-child requests.
- Exact-match quality on small slices is sensitive to score-anchor calibration, especially `35` versus `15` and `95` versus `72`.

## Next Step

Do not run another broad prompt iteration immediately. The next useful move is either:

- a final 108-case candidate run if budget allows, or
- one very small child/partial-specific slice if we decide `case_037`-style errors are worth another prompt-only iteration.

