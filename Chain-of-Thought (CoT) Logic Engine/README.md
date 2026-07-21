# 🧠 CoT Logic Engine

**Prompt Engineering Project 2 — DecodeLabs Industrial Training Kit (Batch 2026)**

A production-style **Chain-of-Thought (CoT) prompt architecture** that forces an LLM out of fast, intuitive ("System 1") pattern-matching and into slow, deliberate, auditable ("System 2") reasoning — without hallucinating or skipping steps.

This isn't a "let's think step by step" one-liner. It's a **scaffolded reasoning system**: a strict 4-phase pipeline, an XML-enforced output contract, and a mandatory self-correction checkpoint — stress-tested against classic logic traps (Cognitive Reflection Test questions, irrelevant-context distractors) that reliably break naive LLM prompting.

---

## 📐 Why this exists

Standard LLM generation is a single, unbroken forward pass: fast, cheap, and prone to defaulting to the most *probable* answer rather than the *correct* one. Ask a plain LLM the classic widget question —

> "If it takes 5 machines 5 minutes to make 5 widgets, how long does it take 100 machines to make 100 widgets?"

— and it will often confidently answer **100 minutes** (pattern-matching the "5→100" scaling instead of reasoning about per-unit rate). The correct answer is **5 minutes**.

The CoT Logic Engine exists to catch and prevent exactly this kind of intuitive, "System 1" failure by **architecting** the reasoning process instead of just requesting it.

| Dimension | System 1 (Standard Prompt) | System 2 (CoT Logic Engine) |
|---|---|---|
| Execution style | Single, unbroken forward pass | Interleaved deliberation + verification |
| Speed / latency | Extremely fast | Higher latency (deliberate pause, by design) |
| Token cost | Low (output only) | Higher (reasoning tokens = scratchpad) |
| Susceptibility to logic traps | Severe (defaults to heuristics) | Low (forces algorithmic computation) |
| Best use case | Linguistic conversion, translation | Complex multi-step analytical problems |

---

## 🏗️ Architecture

```
Input
  │
  ▼
System 2 Attention Filter   ← strips irrelevant/distractor context
  │
  ▼
┌─────────────── <reasoning> ─────────────────┐
│  1. Extract Variables   (no calculation)     │
│  2. Formulate Equation  (map to algebra)      │
│  3. Calculate           (show all work)       │
│  4. Self-Refine Checkpoint (audit for drift)  │
└───────────────────────────────────────────────┘
  │
  ▼
<final_answer>  ← strict, isolated, gatekept output
```

### Module 1 — Scaffolded Reasoning
Replaces the vague "think step by step" instruction with a **rigid 4-phase pipeline**: Extract → Formulate → Calculate → Final Answer. Each phase is walled off so the model can't skip ahead to a guessed answer.

### Module 2 — The Inner Critic (Self-Correction)
Solves the **self-verification dilemma**: a model asked to "double check" a fresh answer tends to rubber-stamp its own mistake (confirmatory bias). Instead of a generic recheck, the engine forces a **procedural consistency check** — re-deriving each intermediate step and comparing against the original trace, not just re-reading the conclusion.

### Module 3 — The Crucible (Stress Testing)
The prompt is validated against **Cognitive Reflection Test (CRT)** questions — problems specifically engineered to trigger a fast, intuitive, *wrong* answer. See [`test_cases.md`](test_cases.md).

### The XML Contract
```xml
<reasoning>
... full step-by-step trace ...
</reasoning>
<final_answer>
... isolated, verified answer only ...
</final_answer>
```
No text is permitted outside these two blocks. This isn't cosmetic — it's what makes the output **machine-parseable** and makes "final answer without work" or "work without a clean answer" both structurally impossible.

---

## 📂 Repo contents

```
cot-logic-engine/
├── README.md              ← you are here
├── prompt_template.md      ← the full production system prompt
├── test_cases.md           ← logic-trap test suite (CRT + distractor-context)
├── examples/
│   ├── widgets_example.md      ← walkthrough: the 100-machines trap
│   ├── bat_and_ball_example.md ← walkthrough: the classic $1.10 trap
│   └── distractor_context_example.md ← walkthrough: irrelevant-info trap
└── LICENSE
```

---

## 🚀 Quick start

1. Copy the full contents of [`prompt_template.md`](prompt_template.md) into your system prompt (or the top of a single-turn prompt).
2. Append your problem statement.
3. Parse the model's response for the `<final_answer>` block — everything in `<reasoning>` is your audit trail, not meant for end users.

```python
import re

response_text = model_response  # raw LLM output

final_answer = re.search(r"<final_answer>(.*?)</final_answer>", response_text, re.S)
reasoning     = re.search(r"<reasoning>(.*?)</reasoning>", response_text, re.S)

print(final_answer.group(1).strip())
```

---

## 🧪 Validation results

See [`test_cases.md`](test_cases.md) for the full CRT battery and pass/fail criteria. In short: the engine is designed to convert "System 1 catastrophic failure" (e.g. answering 100 minutes, or 10 cents) into "System 2 victory" (5 minutes, 5 cents) by forcing explicit rate/variable extraction *before* any arithmetic is allowed to happen.

---

## 🎓 Key skills demonstrated

- Chain-of-Thought prompt scaffolding
- Algorithmic / structured reasoning design
- Hallucination reduction via output-contract enforcement
- Self-correction / self-refine loop design
- Adversarial prompt testing against known LLM failure modes

---

*Built as part of the DecodeLabs Prompt Engineering Industrial Training Kit — Batch 2026.*
