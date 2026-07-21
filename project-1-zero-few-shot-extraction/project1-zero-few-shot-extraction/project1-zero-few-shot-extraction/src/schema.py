"""
Canonical data model for Project 1: Zero-Shot & Few-Shot Data Extraction.

This is the single source of truth for what a valid extraction looks like.
Keep this isolated from provider-specific API schemas (e.g. tool-calling
JSON schemas) — this file is the contract; provider schemas are just one
way of expressing it.
"""
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ComplaintType(str, Enum):
    LOGIN_FAILURE = "LOGIN_FAILURE"
    BILLING_ISSUE = "BILLING_ISSUE"
    SHIPPING_DELAY = "SHIPPING_DELAY"
    PRODUCT_DEFECT = "PRODUCT_DEFECT"
    GENERAL_INQUIRY = "GENERAL_INQUIRY"


class SupportTicket(BaseModel):
    customer_name: str
    order_number: str
    complaint_type: ComplaintType
    severity_level: int = Field(ge=1, le=5)
    contact_phone: Optional[str] = None

    @field_validator("customer_name", "order_number")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("field must not be blank")
        return v.strip()

    model_config = {
        "extra": "forbid",  # reject any field the model invents beyond the schema
    }
