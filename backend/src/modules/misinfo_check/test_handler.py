"""
Unit tests for misinformation check handler.
"""

import pytest
from fastapi.testclient import TestClient
from fastapi import FastAPI
from .handler import router
from .schema import SourceType


# Create test app
app = FastAPI()
app.include_router(router)
client = TestClient(app)


class TestMisinfoCheckHandler:
    """Test class for misinformation check handler."""
    
    def test_valid_request_returns_200(self):
        """Test that a valid request returns HTTP 200."""
        payload = {
            "content": "This is sample content to check for misinformation.",
            "source": "browser"
        }
        
        response = client.post("/misinfo-check", json=payload)
        assert response.status_code == 200
        
        # Verify response structure
        data = response.json()
        assert "highlights" in data
        assert "sources" in data
        assert "confidence" in data
        assert "summary" in data
        assert "tutorials" in data
        assert isinstance(data["highlights"], list)
        assert isinstance(data["sources"], list)
        assert isinstance(data["confidence"], (int, float))
        assert isinstance(data["summary"], str)
        assert isinstance(data["tutorials"], list)
    
    def test_invalid_source_returns_422(self):
        """Test that invalid source enum returns HTTP 422."""
        payload = {
            "content": "Sample content",
            "source": "invalid_source"
        }
        
        response = client.post("/misinfo-check", json=payload)
        assert response.status_code == 422
    
    def test_missing_content_returns_422(self):
        """Test that missing content field returns HTTP 422."""
        payload = {
            "source": "browser"
        }
        
        response = client.post("/misinfo-check", json=payload)
        assert response.status_code == 422
    
    def test_empty_content_returns_400(self):
        """Test that empty content returns HTTP 400."""
        payload = {
            "content": "",
            "source": "browser"
        }
        
        response = client.post("/misinfo-check", json=payload)
        assert response.status_code == 400
        assert "Content cannot be empty" in response.json()["detail"]
    
    def test_whitespace_content_returns_400(self):
        """Test that whitespace-only content returns HTTP 400."""
        payload = {
            "content": "   \n\t  ",
            "source": "browser"
        }
        
        response = client.post("/misinfo-check", json=payload)
        assert response.status_code == 400
        assert "Content cannot be empty" in response.json()["detail"]
    
    def test_response_schema_compliance(self):
        """Test that response matches MisinfoCheckResponse schema."""
        payload = {
            "content": "Sample content for schema validation test.",
            "source": "mobile"
        }
        
        response = client.post("/misinfo-check", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        
        # Test highlights structure
        for highlight in data["highlights"]:
            assert "incorrect_text" in highlight
            assert "correct_text" in highlight
            assert isinstance(highlight["incorrect_text"], str)
            assert isinstance(highlight["correct_text"], str)
        
        # Test sources structure
        for source in data["sources"]:
            assert "title" in source
            assert "url" in source
            assert "excerpt" in source
            assert "credibility_score" in source
            assert "source_type" in source
            assert isinstance(source["title"], str)
            assert isinstance(source["url"], str)
            assert isinstance(source["excerpt"], str)
            assert isinstance(source["credibility_score"], (int, float))
            assert isinstance(source["source_type"], str)
            assert 0.0 <= source["credibility_score"] <= 1.0
    
    def test_all_source_types_accepted(self):
        """Test that all source types are accepted."""
        content = "Test content for all source types."
        
        for source_type in ["browser", "mobile", "whatsapp"]:
            payload = {
                "content": content,
                "source": source_type
            }
            
            response = client.post("/misinfo-check", json=payload)
            assert response.status_code == 200
    
    def test_confidence_range(self):
        """Test that confidence is between 0.0 and 1.0."""
        payload = {
            "content": "Test content for confidence validation.",
            "source": "browser"
        }
        
        response = client.post("/misinfo-check", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        confidence = data["confidence"]
        assert 0.0 <= confidence <= 1.0


if __name__ == "__main__":
    # Run tests if file is executed directly
    pytest.main([__file__, "-v"])
