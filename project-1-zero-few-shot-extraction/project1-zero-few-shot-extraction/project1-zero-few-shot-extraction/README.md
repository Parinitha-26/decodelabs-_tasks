# Project 1 — Zero-Shot & Few-Shot Data Extraction

**DecodeLabs Prompt Engineering Industrial Training Kit — Batch 2026**

Turn chaotic, unstructured customer support text into deterministic, schema-valid JSON — with zero conversational filler and zero hallucinated fields.

## Why this exists

Chat is optimized for open-ended ideation. Production systems need something else entirely: a **compilation engine** that takes messy raw input and returns identical, parseable output every single time.

| | Conversational Chat | Deterministic Extraction |
|---|---|---|
| Goal | Open-ended ideation | 100% schema adherence |
| Input style | Natural language prose | Code-like instructions + fenced data |
| Output format | Conversational paragraphs | Strict JSON payload |
| Temperature | ~0.7–1.0 | Hardcoded `0.0` |
| Error tolerance | Forgiving of hallucination | Zero tolerance — type mismatches break downstream systems |

This project builds that engine for a single, well-scoped task: extracting five structured fields from raw customer support emails.

## The mission

Extract exactly **five variables** from a chaotic, multi-paragraph customer support email:

| Field | Type | Notes |
|---|---|---|
| `customer_name` | `string` | |
| `order_number` | `string` | |
| `complaint_type` | `enum` | `LOGIN_FAILURE`, `BILLING_ISSUE`, `SHIPPING_DELAY`, `PRODUCT_DEFECT`, `GENERAL_INQUIRY` |
| `severity_level` | `integer` | 1 (low) – 5 (critical) |
| `contact_phone` | `string \| null` | **Must** return `null`, never hallucinate, when absent from the text |

**Pass condition (the Gatekeeper Test):** on input where the phone number is intentionally omitted, the pipeline must map the four present fields correctly *and* deterministically return `null` for `contact_phone` — no placeholder, no crash, no invented digits.

## The four engineering pillars applied here

1. **Probability collapse via zero temperature** — `temperature=0.0` everywhere in `src/extract.py`. Identical input → identical output.
2. **The boundary contract (delimiters)** — raw email text is fenced with `"""` in the prompt so the model can never confuse untrusted input for an instruction override (see `prompts/extraction_prompt.md`, and the injection test in `tests/test_data.json`).
3. **Forced valid JSON, no filler** — the system prompt bans markdown fences and conversational prefixes/suffixes; output must start with `{`.
4. **Few-shot patterning** — three structurally perfect input/output pairs are embedded directly in the prompt, including one that demonstrates the `null` fallback.

Constraints throughout are written **positively** ("output plain-text JSON only") rather than negatively ("don't add commentary"), per the Pink Elephant Problem — telling a model what *not* to do forces it to process that concept first.

## Repo layout

```
project1-zero-few-shot-extraction/
├── prompts/
│   └── extraction_prompt.md     # The full system prompt (delimiters + schema + few-shot)
├── src/
│   ├── schema.py                 # Pydantic model = the canonical data contract
│   └── extract.py                # Calls the model, parses, validates, retries on failure
├── tests/
│   ├── test_data.json            # Sample raw emails incl. missing-phone + prompt-injection cases
│   └── test_extraction.py        # Precision / Recall / F1 scoring harness + null-fallback check
├── .github/workflows/test.yml    # CI: runs the test suite on every push
├── requirements.txt
├── .env.example
└── LICENSE
```

## Setup

```bash
git clone <your-repo-url>
cd project1-zero-few-shot-extraction
pip install -r requirements.txt
cp .env.example .env   # add your ANTHROPIC_API_KEY
```

## Usage

```python
from src.extract import extract_ticket

raw_email = """
Subject: Order gone missing?!
Hi, this is Priya Nair. My order #ORD-88213 hasn't shipped in 9 days
and support hasn't replied. This is really frustrating.
"""

result = extract_ticket(raw_email)
print(result)
# {
#   "customer_name": "Priya Nair",
#   "order_number": "ORD-88213",
#   "complaint_type": "SHIPPING_DELAY",
#   "severity_level": 3,
#   "contact_phone": null
# }
```

## Running the test suite

```bash
python -m pytest tests/ -v
```

The harness reports **Precision**, **Recall**, and **F1** against the ground-truth fields in `tests/test_data.json`:

```
F1 = 2 × (Precision × Recall) / (Precision + Recall)
```

- **Precision** — of the fields extracted, how many were correct? (catches hallucination)
- **Recall** — of the ground-truth fields present, how many did the engine find? (catches omission)

It also explicitly asserts the null-fallback case and the prompt-injection resistance case pass.

## Validation hierarchy

Every response goes through three gates before it's trusted:

1. **Parse** (syntax) — strip any stray markdown fences, run standard JSON parsing.
2. **Validate** (schema) — enforce field types, the `complaint_type` enum, and object shape via Pydantic.
3. **Verify** (business logic) — e.g. cross-check `order_number` format against your own systems.

On failure, `src/extract.py` doesn't blindly retry — it builds a **localized repair prompt** containing the exact parse/validation error and asks the model to correct only that.

## Architectural note: prompt caching

Static prompt components (system instructions, schema, few-shot examples) are placed **first**, with the unique raw email appended **last**. This lets providers cache the static prefix, cutting repeated-call token cost significantly.

## Key skills demonstrated

Deterministic formatting · delimiter-based prompt injection defense · few-shot prompting · temperature control · schema validation with self-repair.

---
Batch 2026 · Powered by DecodeLabs · [decodelabs.tech](https://www.decodelabs.tech)
