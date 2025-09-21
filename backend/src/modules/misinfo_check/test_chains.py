"""
Unit tests for MisinfoChain with mocked responses.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import json
from .chains import MisinfoChain
from .schema import MisinfoCheckResponse, Highlight, SourceEvidence


class TestMisinfoChain:
    """Test class for MisinfoChain."""
    
    def setup_method(self):
        """Set up test fixtures."""
        with patch.dict('os.environ', {
            'GOOGLE_CLOUD_PROJECT': 'test-project',
            'FACT_CHECK_API_KEY': 'test-key',
            'GOOGLE_API_KEY': 'test-gemini-key'
        }):
            self.chain = MisinfoChain()
    
    def test_init_with_vertex_ai(self):
        """Test MisinfoChain initialization with Vertex AI."""
        with patch.dict('os.environ', {
            'GOOGLE_CLOUD_PROJECT': 'test-project'
        }), patch('google.cloud.aiplatform.init'), \
           patch('src.modules.misinfo_check.chains.ChatVertexAI') as mock_vertex:
            
            mock_vertex.return_value = Mock()
            chain = MisinfoChain()
            assert chain.project_id == 'test-project'
            mock_vertex.assert_called_once()
    
    def test_init_fallback_to_gemini(self):
        """Test fallback to Gemini when Vertex AI fails."""
        with patch.dict('os.environ', {}, clear=True), \
           patch('langchain_google_genai.ChatGoogleGenerativeAI') as mock_gemini:
            
            mock_gemini.return_value = Mock()
            chain = MisinfoChain()
            mock_gemini.assert_called_once()
    
    @patch('src.modules.misinfo_check.chains.MisinfoChain._clean_json_response')
    def test_classify_misinformation_success(self, mock_clean):
        """Test successful misinformation classification."""
        # Mock the chat model response
        mock_response = Mock()
        mock_response.content = json.dumps({
            "summary": "Content contains false claims about vaccines",
            "misinformation_detected": True,
            "confidence_score": 0.85,
            "problematic_claims": [
                {
                    "claim": "Vaccines cause autism",
                    "reason": "This claim has been thoroughly debunked",
                    "correction": "Vaccines do not cause autism according to extensive research"
                }
            ]
        })
        
        self.chain.chat_model = Mock()
        self.chain.chat_model.invoke.return_value = mock_response
        mock_clean.return_value = mock_response.content
        
        result = self.chain.classify_misinformation("Vaccines cause autism")
        
        assert result["misinformation_detected"] is True
        assert result["confidence_score"] == 0.85
        assert len(result["problematic_claims"]) == 1
        assert "autism" in result["problematic_claims"][0]["claim"]
    
    def test_classify_misinformation_json_parse_error(self):
        """Test handling of JSON parse errors in classification."""
        # Mock the chat model to return invalid JSON
        mock_response = Mock()
        mock_response.content = "Invalid JSON response"
        
        self.chain.chat_model = Mock()
        self.chain.chat_model.invoke.return_value = mock_response
        
        result = self.chain.classify_misinformation("Test content")
        
        assert result["misinformation_detected"] is False
        assert result["confidence_score"] == 0.0
        assert "Error parsing" in result["summary"]
    
    def test_fact_check_with_medical_tools_success(self):
        """Test successful fact-check using medical tools."""
        # Mock medical tools
        mock_who_tool = Mock()
        mock_who_tool._run.return_value = "WHO information about vaccines: https://who.int/vaccines"
        
        mock_wikipedia_tool = Mock()
        mock_wikipedia_tool._run.return_value = "Wikipedia article on vaccines: https://en.wikipedia.org/wiki/Vaccine"
        
        self.chain.who_newsroom_tool = mock_who_tool
        self.chain.wikipedia_tool = mock_wikipedia_tool
        self.chain.who_data_tool = None
        self.chain.pubmed_tool = None
        self.chain.web_search_tool = None
        
        result = self.chain.fact_check_with_medical_tools("vaccines autism")
        
        assert len(result) >= 1
        assert any("WHO" in item["publisher"] for item in result)
        assert any("Wikipedia" in item["publisher"] for item in result)
        
        # Check result structure
        for item in result:
            assert "claim" in item
            assert "publisher" in item
            assert "title" in item
            assert "excerpt" in item
            assert "credibility_score" in item
            assert "source_type" in item
    
    def test_fact_check_with_medical_tools_no_tools(self):
        """Test fact-check when no medical tools are available."""
        self.chain.who_newsroom_tool = None
        self.chain.who_data_tool = None
        self.chain.wikipedia_tool = None
        self.chain.pubmed_tool = None
        self.chain.web_search_tool = None
        
        result = self.chain.fact_check_with_medical_tools("test query")
        
        assert result == []
    
    def test_generate_source_evidence_with_fact_checks(self):
        """Test source evidence generation with fact-check results."""
        classification_result = {
            "misinformation_detected": True,
            "problematic_claims": [{"claim": "Test claim"}]
        }
        
        fact_check_results = [
            {
                "title": "WHO Information: Test Claim",
                "url": "https://who.int/test",
                "excerpt": "Test claim about misinformation from WHO sources",
                "credibility_score": 0.95,
                "source_type": "government"
            }
        ]
        
        sources = self.chain.generate_source_evidence(classification_result, fact_check_results)
        
        assert len(sources) == 1
        assert sources[0].title == "WHO Information: Test Claim"
        assert sources[0].source_type == "government"
        assert sources[0].credibility_score == 0.95
    
    def test_generate_source_evidence_fallback(self):
        """Test source evidence generation with fallback when no fact-checks."""
        classification_result = {
            "misinformation_detected": True,
            "problematic_claims": [{"claim": "Test claim"}]
        }
        
        sources = self.chain.generate_source_evidence(classification_result, [])
        
        assert len(sources) == 1
        assert sources[0].title == "General Fact-Checking Reference"
        assert sources[0].source_type == "fact_check"
    
    def test_calculate_credibility_score(self):
        """Test credibility score calculation for different ratings."""
        test_cases = [
            ("True", 0.9),
            ("Mostly True", 0.75),
            ("Half True", 0.5),
            ("Mostly False", 0.25),
            ("False", 0.1),
            ("Unknown Rating", 0.6)
        ]
        
        for rating, expected_score in test_cases:
            score = self.chain._calculate_credibility_score(rating)
            assert score == expected_score
    
    def test_extract_key_claims_from_classification(self):
        """Test key claims extraction from classification results."""
        classification = {
            "problematic_claims": [
                {"claim": "Vaccines cause autism"},
                {"claim": "Earth is flat"}
            ]
        }
        
        claims = self.chain._extract_key_claims("Some content", classification)
        
        assert len(claims) == 2
        assert "Vaccines cause autism" in claims
        assert "Earth is flat" in claims
    
    def test_extract_key_claims_from_content(self):
        """Test key claims extraction from content when no classification claims."""
        content = "This is sentence one. This is sentence two with more content. Short."
        classification = {"problematic_claims": []}
        
        claims = self.chain._extract_key_claims(content, classification)
        
        # Should extract sentences longer than 20 characters
        assert len(claims) >= 1
        assert "This is sentence two with more content." in claims
    
    def test_generate_highlights(self):
        """Test highlights generation from classification."""
        classification = {
            "problematic_claims": [
                {
                    "claim": "Vaccines cause autism",
                    "correction": "Vaccines do not cause autism"
                },
                {
                    "claim": "Earth is flat",
                    "correction": "Earth is spherical"
                }
            ]
        }
        
        highlights = self.chain._generate_highlights(classification)
        
        assert len(highlights) == 2
        assert highlights[0].incorrect_text == "Vaccines cause autism"
        assert highlights[0].correct_text == "Vaccines do not cause autism"
    
    @patch.object(MisinfoChain, 'classify_misinformation')
    @patch.object(MisinfoChain, 'fact_check_with_medical_tools')
    def test_process_content_complete_pipeline(self, mock_fact_check, mock_classify):
        """Test complete content processing pipeline."""
        # Mock classification result
        mock_classify.return_value = {
            "summary": "Content contains misinformation",
            "misinformation_detected": True,
            "confidence_score": 0.8,
            "problematic_claims": [
                {
                    "claim": "Test false claim",
                    "correction": "Test correction"
                }
            ]
        }
        
        # Mock medical tools fact-check result
        mock_fact_check.return_value = [
            {
                "title": "WHO Medical Information",
                "url": "https://who.int/test",
                "excerpt": "Medical information from WHO",
                "credibility_score": 0.95,
                "source_type": "government"
            }
        ]
        
        result = self.chain.process_content("Test content with misinformation", "browser")
        
        assert isinstance(result, MisinfoCheckResponse)
        assert len(result.highlights) == 1
        assert len(result.sources) == 1
        assert result.confidence > 0
        assert "misinformation" in result.summary
        assert hasattr(result, 'tutorials')
        assert isinstance(result.tutorials, list)
        
        mock_classify.assert_called_once_with("Test content with misinformation")
        mock_fact_check.assert_called()
    
    def test_clean_json_response(self):
        """Test JSON response cleaning."""
        test_cases = [
            ('```json\n{"test": "value"}\n```', '{"test": "value"}'),
            ('```\n{"test": "value"}\n```', '{"test": "value"}'),
            ('{"test": "value"}', '{"test": "value"}'),
            ('  {"test": "value"}  ', '{"test": "value"}')
        ]
        
        for input_text, expected in test_cases:
            result = self.chain._clean_json_response(input_text)
            assert result == expected


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
