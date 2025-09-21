"""
Pydantic models for misinformation check requests and responses.
"""

from pydantic import BaseModel
from typing import List, Dict, Any
from enum import Enum


class SourceType(str, Enum):
    """Source type enum for different platforms."""
    browser = "browser"
    mobile = "mobile"
    whatsapp = "whatsapp"


class MisinfoCheckRequest(BaseModel):
    """Request model for misinformation checking."""
    content: str
    source: SourceType


class Highlight(BaseModel):
    """Model for highlighted misinformation segments."""
    incorrect_text: str
    correct_text: str


class SourceEvidence(BaseModel):
    """Model for source evidence and references."""
    title: str
    url: str
    excerpt: str
    credibility_score: float
    source_type: str  # "news", "academic", "fact_check", "government"


class MisinfoCheckResponse(BaseModel):
    """Response model for misinformation checking."""
    highlights: List[Highlight]
    sources: List[SourceEvidence]
    confidence: float
    summary: str
    tutorials: List[Dict[str, Any]] = []  # Educational tutorials
