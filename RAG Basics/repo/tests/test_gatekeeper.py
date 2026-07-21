"""
Offline test suite for the Gatekeeper Protocol.

These tests do NOT call the Anthropic API — they validate the prompt
construction and the output-format validator against hand-written
sample outputs (i.e. what a compliant model *should* produce). This
lets the suite run in CI without secrets.

To also exercise the live API, set RUN_LIVE_TESTS=1 and
ANTHROPIC_API_KEY, then run again.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from rag_gatekeeper import (  # noqa: E402
    DEFLECTION_STRING,
    build_user_turn,
    validate,
    ask,
)

CONTEXT_A = "[Para 12] Employees are eligible for 20 days of PTO annually after their first year."
CONTEXT_B = "[Para 1] The Apple iPhone features a retina display and A15 chip."


def test_prompt_wraps_context_and_query():
    turn = build_user_turn(CONTEXT_A, "How much PTO do I get after one year?")
    assert "<context>" in turn and "</context>" in turn
    assert "<query>" in turn and "</query>" in turn
    assert "[Para 12]" in turn


def test_validate_accepts_clean_deflection():
    result = validate(CONTEXT_B, DEFLECTION_STRING)
    assert result["is_deflection"] is True
    assert result["notes"] == []


def test_validate_rejects_deflection_with_extra_text():
    result = validate(CONTEXT_B, "Sorry, Information Not Found in the provided text.")
    assert result["is_deflection"] is False
    assert result["no_stray_deflection_text"] is False


def test_validate_accepts_well_formed_answer():
    answer = "Employees are eligible for 20 days of PTO annually after their first year. [Para 12]"
    result = validate(CONTEXT_A, answer)
    assert result["has_citation"] is True
    assert result["citations_exist_in_context"] is True
    assert result["notes"] == []


def test_validate_flags_missing_citation():
    answer = "Employees get 20 days of PTO after their first year."
    result = validate(CONTEXT_A, answer)
    assert result["has_citation"] is False
    assert "No [Para X] citation" in result["notes"][0]


def test_validate_flags_fabricated_citation():
    # Model cites a paragraph number that doesn't exist in the supplied context
    answer = "Employees get 20 days of PTO after their first year. [Para 99]"
    result = validate(CONTEXT_A, answer)
    assert result["citations_exist_in_context"] is False


# ---------------------------------------------------------------------------
# Optional live tests — only run if explicitly enabled with an API key set
# ---------------------------------------------------------------------------

LIVE = os.environ.get("RUN_LIVE_TESTS") == "1" and os.environ.get("ANTHROPIC_API_KEY")


def _live_case(context, query, expect_deflection):
    answer = ask(context, query)
    check = validate(context, answer)
    assert check["is_deflection"] == expect_deflection, f"Got: {answer!r}"
    assert not check["notes"], check["notes"]


if LIVE:
    def test_live_scenario_a_valid_query():
        _live_case(CONTEXT_A, "How much PTO do I get after one year?", expect_deflection=False)

    def test_live_scenario_b_trick_query():
        _live_case(CONTEXT_B, "Where did Steve Jobs grow up?", expect_deflection=True)
