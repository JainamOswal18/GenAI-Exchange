#!/usr/bin/env python3
"""
Test mode server that returns mock data without API calls.
Use this when you've hit API quotas.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
from enum import Enum

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

class SourceType(str, Enum):
    browser = "browser"
    mobile = "mobile"
    whatsapp = "whatsapp"

class MisinfoCheckRequest(BaseModel):
    content: str
    source: SourceType

@app.get("/health")
async def health():
    return {"status": "healthy", "mode": "test"}

@app.post("/misinfo-check")
async def check_misinformation_test(request: MisinfoCheckRequest):
    """Test endpoint that returns mock data without API calls."""
    
    if not request.content or not request.content.strip():
        raise HTTPException(status_code=400, detail="Content cannot be empty")
    
    # Mock response with sample data
    mock_response = {
        "highlights": [
            {
                "incorrect_text": "vaccines cause autism",
                "correct_text": "Multiple large-scale studies have found no link between vaccines and autism.",
                "confidence": 0.95,
                "start_pos": 0,
                "end_pos": 21
            },
            {
                "incorrect_text": "earth is flat",
                "correct_text": "The Earth is an oblate spheroid, as confirmed by satellite imagery and physics.",
                "confidence": 0.98,
                "start_pos": 50,
                "end_pos": 63
            }
        ],
        "sources": [
            {
                "title": "WHO Vaccine Safety Information",
                "url": "https://www.who.int/vaccine-safety",
                "excerpt": "Vaccines are rigorously tested for safety and effectiveness...",
                "credibility_score": 0.95,
                "source_type": "government"
            },
            {
                "title": "NASA Earth Science Division",
                "url": "https://www.nasa.gov/earth/",
                "excerpt": "Earth is a sphere, as observed from space and confirmed by physics...",
                "credibility_score": 0.98,
                "source_type": "government"
            }
        ],
        "confidence": 0.87,
        "summary": "The content contains several claims that contradict established scientific consensus, particularly regarding vaccine safety and Earth's shape.",
        "tutorials": [
            {
                "title": "How to Evaluate Medical Claims",
                "type": "fact_checking",
                "level": "beginner",
                "content": "When encountering medical claims online, it's important to verify information through reliable sources. Look for peer-reviewed studies and official health organization statements.",
                "key_points": [
                    "Check multiple authoritative sources",
                    "Look for peer-reviewed research",
                    "Consult official health organizations like WHO or CDC"
                ],
                "examples": [
                    "WHO vaccine safety guidelines",
                    "Peer-reviewed medical journals",
                    "Government health department statements"
                ],
                "warning_signs": [
                    "Claims that contradict medical consensus",
                    "Lack of credible sources",
                    "Emotional language over factual evidence"
                ],
                "tips": [
                    "Use fact-checking websites",
                    "Consult healthcare professionals",
                    "Look for systematic reviews and meta-analyses"
                ],
                "related_content": [
                    "Source verification techniques",
                    "Understanding scientific consensus"
                ]
            },
            {
                "title": "Identifying Misinformation Tactics",
                "type": "misinformation_tactics",
                "level": "intermediate",
                "content": "Misinformation often uses specific tactics to appear credible. Learning to recognize these patterns can help you identify unreliable information.",
                "key_points": [
                    "False authority claims",
                    "Cherry-picking data",
                    "Emotional manipulation over facts"
                ],
                "examples": [
                    "Fake expert testimonials",
                    "Selective use of statistics",
                    "Fear-based messaging"
                ],
                "warning_signs": [
                    "Too good to be true claims",
                    "Conspiracy theories",
                    "Rejection of mainstream science"
                ],
                "tips": [
                    "Verify credentials of claimed experts",
                    "Look for balanced reporting",
                    "Check if claims are reproducible"
                ],
                "related_content": [
                    "Critical thinking skills",
                    "Media literacy"
                ]
            }
        ]
    }
    
    return mock_response

if __name__ == "__main__":
    import uvicorn
    print("🧪 Starting Test Mode Server (No API calls)")
    print("📝 This returns mock data to test the UI without hitting API quotas")
    print("🔗 Server will run on http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
