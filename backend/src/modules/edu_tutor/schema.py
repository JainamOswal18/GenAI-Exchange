"""
Pydantic models for educational tutorials.
"""

from pydantic import BaseModel
from typing import List, Dict, Any
from enum import Enum


class TutorialType(str, Enum):
    """Types of educational tutorials."""
    clickbait = "clickbait"
    emotional_manipulation = "emotional_manipulation"
    deepfakes = "deepfakes"
    source_verification = "source_verification"
    fact_checking = "fact_checking"
    logical_fallacies = "logical_fallacies"
    confirmation_bias = "confirmation_bias"
    misinformation_tactics = "misinformation_tactics"


class TutorialLevel(str, Enum):
    """Tutorial difficulty levels."""
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class Tutorial(BaseModel):
    """Model for educational tutorial."""
    title: str
    type: TutorialType
    level: TutorialLevel
    content: str
    key_points: List[str]
    examples: List[str]
    warning_signs: List[str]
    tips: List[str]
    related_content: List[str]


class SourceEvidence(BaseModel):
    """Model for source evidence used in tutorial generation."""
    title: str
    url: str
    excerpt: str
    credibility_score: float
    source_type: str
