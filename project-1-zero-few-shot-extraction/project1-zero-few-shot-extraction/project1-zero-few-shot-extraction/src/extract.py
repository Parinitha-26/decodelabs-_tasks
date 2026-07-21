"""
Project 1: Zero-Shot & Few-Shot Data Extraction — extraction engine.

Compiles raw, unstructured customer support emails into schema-valid JSON
using a temperature-0, delimiter-fenced, few-shot prompt. See
prompts/extraction_prompt.md for the prompt itself and the reasoning behind
each piece of it.

Usage:
    from src.extract import extract_ticket
    result = extract_ticket(raw_email_text)   # -> dict matching SupportTicket
"""
import json
import os
import re
from pathlib import Path
from typing import Optional

from anthropic import Anthropic
from pydantic import ValidationError

from src.schema import SupportTicket

MODEL = "claude-sonnet-4-6"
MAX_REPAIR_ATTEMPTS = 2

_PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "extraction_prompt.md"


def _load_system_prompt() -> str:
    """Pull the fenced prompt block out of prompts/extraction_prompt.md."""
    text = _PROMPT_PATH.read_text()
    match = re.search(r"```\n(.*?)\n```", text, re.DOTALL)
    if not match:
        raise RuntimeError("Could not locate prompt block in extraction_prompt.md")
    return match.group(1)


_SYSTEM_TEMPLATE = _load_system_prompt()


def _build_prompt(raw_text: str) -> str:
    return _SYSTEM_TEMPLATE.replace("{RAW_USER_DATA}", raw_text)


def _strip_markdown_fences(text: str) -> str:
    """Defensive parse step: remove ```json ... ``` wrappers if the model adds them anyway."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    return text.strip()


def _call_model(client: Anthropic, prompt: str) -> str:
    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        temperature=0.0,  # Pillar 1: probability collapse. Identical input -> identical output.
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(block.text for block in response.content if block.type == "text")


def _repair_prompt(original_output: str, error: str) -> str:
    """A localized repair prompt — not a blind retry. Gives the model the exact failure."""
    return (
        "Your previous output failed validation.\n\n"
        f"Previous output:\n{original_output}\n\n"
        f"Validation error:\n{error}\n\n"
        "Return a corrected JSON object only, fixing this specific issue. "
        "Output plain-text JSON only, starting with { and ending with }."
    )


def extract_ticket(raw_text: str, api_key: Optional[str] = None) -> dict:
    """
    Extract a SupportTicket-shaped dict from a raw, unstructured support email.

    Raises ValidationError if the model's output cannot be made schema-valid
    within MAX_REPAIR_ATTEMPTS.
    """
    client = Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
    prompt = _build_prompt(raw_text)

    raw_output = _call_model(client, prompt)

    for attempt in range(MAX_REPAIR_ATTEMPTS + 1):
        try:
            parsed = json.loads(_strip_markdown_fences(raw_output))
            ticket = SupportTicket.model_validate(parsed)
            return ticket.model_dump()
        except (json.JSONDecodeError, ValidationError) as exc:
            if attempt == MAX_REPAIR_ATTEMPTS:
                raise
            repair = _repair_prompt(raw_output, str(exc))
            raw_output = _call_model(client, repair)

    raise RuntimeError("unreachable")  # pragma: no cover


if __name__ == "__main__":
    sample = """
    Subject: Order gone missing?!
    Hi, this is Priya Nair. My order #ORD-88213 hasn't shipped in 9 days
    and support hasn't replied. This is really frustrating.
    """
    print(json.dumps(extract_ticket(sample), indent=2))
