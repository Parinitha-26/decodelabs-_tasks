# Context-Anchored Answering (RAG Basics) — The Gatekeeper Protocol

![tests](https://github.com/YOUR_USERNAME/YOUR_REPO/actions/workflows/tests.yml/badge.svg)

Project 3 of the DecodeLabs Prompt Engineering Industrial Training Kit
(Batch 2026). A closed-book, citation-enforced prompt that stops an LLM
from hallucinating by restricting it to only a supplied reference
document, with strict negative constraints and exact paragraph-level
citations.

## What this is

A prompt + a small validation harness that together prove three things:

1. The model answers **only** from injected `<context>`, never from its
   own parametric memory.
2. Every factual sentence carries an exact `[Para X]` citation back to
   the source paragraph.
3. When the answer isn't in the context, the model replies with the
   exact string `Information Not Found` — nothing else.

## Repo structure

```
.
├── prompts/
│   └── gatekeeper_prompt.txt     # the raw system prompt, copy-paste ready
├── src/
│   └── rag_gatekeeper.py         # ask() -> calls Claude; validate() -> offline output checker
├── tests/
│   └── test_gatekeeper.py        # pytest suite (runs with no API key needed)
├── examples/
│   └── sample_hr_policy.md       # 10-paragraph reference doc + suggested test queries
├── docs/
│   └── SOLUTION.md               # full design rationale, worked scenarios, red-team checklist
├── .github/workflows/tests.yml   # CI: runs the offline test suite on every push
├── requirements.txt
└── LICENSE
```

## Quickstart

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
pip install -r requirements.txt

# Run the offline test suite (no API key required)
pytest tests/ -v

# Try it against the real model
export ANTHROPIC_API_KEY="sk-ant-..."
python src/rag_gatekeeper.py
```

`rag_gatekeeper.py` run standalone will execute four scenarios: a valid
in-context query, a trick query with an unrelated distractor document,
a partial-support query that requires inference (should deflect), and
a document containing an embedded prompt-injection attempt.

## The prompt

See [`prompts/gatekeeper_prompt.txt`](prompts/gatekeeper_prompt.txt) for
the exact text, and [`docs/SOLUTION.md`](docs/SOLUTION.md) for the
line-by-line rationale behind every rule.

## Testing your own documents

Drop a pre-chunked document (paragraphs tagged `[Para 1]`, `[Para 2]`,
...) into `examples/`, following the format in
[`examples/sample_hr_policy.md`](examples/sample_hr_policy.md), and
call:

```python
from src.rag_gatekeeper import ask, validate

answer = ask(context=my_document, query="your question")
print(answer)
print(validate(my_document, answer))
```

`validate()` checks citation formatting and flags fabricated paragraph
references, without needing another API call.

## Scope note

This prompt governs the **generation** stage of RAG only. It assumes
the correct paragraphs have already been retrieved and handed to it —
retrieval quality (chunking strategy, embeddings, top-k tuning) is a
separate concern, addressed in the failure-triage tables in
`docs/SOLUTION.md`.

## License

MIT — see [LICENSE](LICENSE).
