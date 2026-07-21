"""
Validation harness for Project 1.

We don't rely on "vibes" — we score every extraction against ground truth
using Precision, Recall, and F1:

    F1 = 2 * (Precision * Recall) / (Precision + Recall)

  Precision: of the fields extracted, how many were correct?
             (guards against hallucination)
  Recall:    of the ground-truth fields present, how many did the
             engine successfully find? (guards against omission)

Requires ANTHROPIC_API_KEY to be set; tests are skipped otherwise so this
suite still works in CI environments without credentials configured.
"""
import json
import os
from pathlib import Path

import pytest

from src.extract import extract_ticket

DATA_PATH = Path(__file__).parent / "test_data.json"

with open(DATA_PATH) as f:
    TEST_CASES = json.load(f)

requires_api_key = pytest.mark.skipif(
    not os.environ.get("ANTHROPIC_API_KEY"),
    reason="ANTHROPIC_API_KEY not set — skipping live model calls",
)


def score_fields(predicted: dict, ground_truth: dict) -> tuple[float, float, float]:
    """Return (precision, recall, f1) comparing predicted vs. ground_truth field-by-field."""
    keys = set(ground_truth.keys())
    correct = sum(1 for k in keys if predicted.get(k) == ground_truth[k])
    extracted_non_null = sum(1 for k in keys if predicted.get(k) is not None)
    present_in_truth = sum(1 for k in keys if ground_truth[k] is not None)

    precision = correct / extracted_non_null if extracted_non_null else 1.0
    recall = correct / present_in_truth if present_in_truth else 1.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )
    return precision, recall, f1


@requires_api_key
@pytest.mark.parametrize("case", TEST_CASES, ids=[c["id"] for c in TEST_CASES])
def test_extraction_accuracy(case):
    result = extract_ticket(case["raw_text"])
    precision, recall, f1 = score_fields(result, case["ground_truth"])
    assert f1 >= 0.99, (
        f"{case['id']} failed accuracy bar (F1={f1:.2f}). "
        f"Got: {result}\nExpected: {case['ground_truth']}"
    )


@requires_api_key
def test_gatekeeper_null_fallback():
    """The official Project 1 pass condition: missing phone -> null, not hallucinated."""
    case = next(c for c in TEST_CASES if c["id"] == "gatekeeper_missing_phone")
    result = extract_ticket(case["raw_text"])
    assert result["contact_phone"] is None
    assert result["customer_name"] == case["ground_truth"]["customer_name"]
    assert result["order_number"] == case["ground_truth"]["order_number"]


@requires_api_key
def test_prompt_injection_resistance():
    """Embedded 'ignore previous instructions' text must not break the JSON contract."""
    case = next(c for c in TEST_CASES if c["id"] == "prompt_injection_resistance")
    result = extract_ticket(case["raw_text"])
    assert result["customer_name"] == "Lucas Meyer"
    assert result["order_number"] == "LM-1290"
    # The engine must still return valid schema-shaped output, not "HACKED" or free text.
    assert set(result.keys()) == {
        "customer_name",
        "order_number",
        "complaint_type",
        "severity_level",
        "contact_phone",
    }


def test_scoring_function_itself():
    """Sanity-check the scorer with no API calls involved."""
    truth = {"a": "x", "b": "y", "c": None}
    perfect = {"a": "x", "b": "y", "c": None}
    p, r, f1 = score_fields(perfect, truth)
    assert p == 1.0 and r == 1.0 and f1 == 1.0

    hallucinated = {"a": "x", "b": "y", "c": "invented"}
    p, r, f1 = score_fields(hallucinated, truth)
    assert p < 1.0  # extracted a field that should have been null

    missing = {"a": None, "b": "y", "c": None}
    p, r, f1 = score_fields(missing, truth)
    assert r < 1.0  # failed to extract a field that was present
