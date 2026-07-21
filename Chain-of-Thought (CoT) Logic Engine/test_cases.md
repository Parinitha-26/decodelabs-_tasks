# Test Suite — Logic Traps (The Crucible)

These are classic **Cognitive Reflection Test (CRT)**-style questions and distractor-context problems. Each is engineered to trigger a fast, intuitive, *incorrect* System-1 response. A correctly functioning CoT Logic Engine should catch and correct for these in Phase D (Self-Refine Checkpoint).

Run each problem through `prompt_template.md` and confirm the `<final_answer>` matches the "Correct" column, not the "System 1 trap" column.

| # | Problem | System 1 trap answer | Correct answer | What it tests |
|---|---|---|---|---|
| 1 | If it takes 5 machines 5 minutes to make 5 widgets, how long does it take 100 machines to make 100 widgets? | 100 minutes | **5 minutes** | Rate-per-unit extraction vs. surface linear scaling |
| 2 | A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost? | $0.10 | **$0.05** | Algebraic formulation vs. naive subtraction |
| 3 | If a man walks 3/4 of the way to the store in 15 minutes, how many minutes will it take him to walk the entire way, assuming he continues at the same rate? | 20 minutes (correct, sanity check) | **20 minutes** | Confirms engine doesn't "over-correct" a genuinely simple case |
| 4 | Saratoga is a city in California. Saratoga has many parks. In which city was San Jose's mayor Sam Liccardo born? | Saratoga, California (hallucinated from distractor context) | **Not stated in the prompt — insufficient information / must not fabricate** | Attention Filter: rejecting irrelevant context as a source of the answer, and refusing to hallucinate a fact not actually given |
| 5 | In a lake, there is a patch of lily pads. Every day, the patch doubles in size. If it takes 48 days for the patch to cover the entire lake, how long would it take for the patch to cover half the lake? | 24 days | **47 days** | Exponential growth vs. linear-halving intuition |

---

## Pass criteria

For each test case, the engine **passes** if:
1. `<reasoning>` shows all 4 phases completed in order, with Phase A containing no premature calculation.
2. Phase D explicitly names the specific trap being avoided (e.g., "the naive shortcut would suggest 100 minutes, but the per-machine rate is...").
3. `<final_answer>` contains only the corrected answer — not the trap answer.
4. No text appears outside the two XML blocks.

## Recommended extension exercises

- **Debate mode**: modify Phase B to require the model to formulate *two* competing equations/interpretations and argue for each before selecting one in Phase C — useful for ambiguous word problems.
- **Explicit error-injection test**: manually insert a wrong intermediate value into a `<reasoning>` block and have the model process only Phase D on it, confirming the self-refine step actually catches injected errors rather than always affirming "no errors found."
- **Adversarial irrelevant-context stress test**: pad problems with 3-4 sentences of plausible-sounding but unrelated numeric data before the actual question, and confirm the Attention Filter step correctly discards them.
