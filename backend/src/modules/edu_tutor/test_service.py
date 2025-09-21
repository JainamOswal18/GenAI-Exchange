"""
Unit tests for educational tutorial service.
"""

import pytest
from unittest.mock import Mock, patch
import json
from .service import generate_tutorials, _analyze_content_for_tutorial_types, _generate_tutorial_for_type
from .schema import Tutorial, TutorialType, TutorialLevel


class TestEducationalTutorialService:
    """Test class for educational tutorial service."""
    
    def test_generate_tutorials_success(self):
        """Test successful tutorial generation."""
        content = "Vaccines cause autism and are dangerous according to recent studies."
        evidence = [
            {
                "title": "WHO Vaccine Safety",
                "url": "https://who.int/vaccines",
                "excerpt": "Vaccines are safe and effective",
                "credibility_score": 0.95,
                "source_type": "government"
            }
        ]
        
        with patch('src.modules.edu_tutor.service._analyze_content_for_tutorial_types') as mock_analyze, \
             patch('src.modules.edu_tutor.service._generate_tutorial_for_type') as mock_generate:
            
            # Mock the analysis to return relevant tutorial types
            mock_analyze.return_value = [TutorialType.fact_checking, TutorialType.source_verification]
            
            # Mock tutorial generation
            mock_tutorial = Tutorial(
                title="How to Fact-Check Medical Claims",
                type=TutorialType.fact_checking,
                level=TutorialLevel.beginner,
                content="Learn to verify medical information systematically.",
                key_points=["Check multiple sources", "Look for peer review"],
                examples=["Example 1", "Example 2"],
                warning_signs=["Unsupported claims", "Emotional language"],
                tips=["Use fact-check websites", "Check author credentials"],
                related_content=["Source verification", "Logical reasoning"]
            )
            mock_generate.return_value = mock_tutorial
            
            tutorials = generate_tutorials(content, evidence)
            
            assert len(tutorials) >= 1
            mock_analyze.assert_called_once_with(content, evidence)
            assert mock_generate.call_count >= 1
    
    def test_generate_tutorials_empty_content(self):
        """Test tutorial generation with empty content."""
        tutorials = generate_tutorials("", [])
        
        # Should still generate some default tutorials
        assert isinstance(tutorials, list)
    
    def test_analyze_content_for_tutorial_types_success(self):
        """Test content analysis for tutorial type determination."""
        content = "SHOCKING: Scientists HIDE the truth about vaccines! Click to learn more!"
        evidence = []
        
        with patch('src.modules.edu_tutor.service._get_tutorial_model') as mock_get_model:
            # Mock AI response
            mock_response = Mock()
            mock_response.content = '["clickbait", "fact_checking", "emotional_manipulation"]'
            mock_model = Mock()
            mock_model.invoke.return_value = mock_response
            mock_get_model.return_value = mock_model
            
            tutorial_types = _analyze_content_for_tutorial_types(content, evidence)
            
            assert len(tutorial_types) >= 1
            assert TutorialType.clickbait in tutorial_types
            mock_model.invoke.assert_called_once()
    
    def test_analyze_content_fallback(self):
        """Test fallback behavior when AI analysis fails."""
        content = "Test content"
        evidence = []
        
        with patch('src.modules.edu_tutor.service._get_tutorial_model') as mock_get_model:
            # Mock AI failure
            mock_model = Mock()
            mock_model.invoke.side_effect = Exception("AI service unavailable")
            mock_get_model.return_value = mock_model
            
            tutorial_types = _analyze_content_for_tutorial_types(content, evidence)
            
            # Should return fallback tutorial types
            assert len(tutorial_types) >= 1
            assert TutorialType.fact_checking in tutorial_types
    
    def test_generate_tutorial_for_type_clickbait(self):
        """Test generating a clickbait tutorial."""
        content = "SHOCKING revelation about health!"
        evidence = []
        
        with patch('src.modules.edu_tutor.service._get_tutorial_model') as mock_get_model:
            # Mock AI response with proper tutorial JSON
            mock_response = Mock()
            mock_response.content = json.dumps({
                "title": "How to Spot Clickbait Headlines",
                "content": "Clickbait uses sensational language to grab attention...",
                "key_points": ["Look for emotional words", "Check for exaggeration"],
                "examples": ["SHOCKING truth revealed!", "Doctors hate this trick!"],
                "warning_signs": ["ALL CAPS", "Excessive punctuation"],
                "tips": ["Read beyond headlines", "Check source credibility"],
                "related_content": ["Source verification", "Media literacy"]
            })
            mock_model = Mock()
            mock_model.invoke.return_value = mock_response
            mock_get_model.return_value = mock_model
            
            tutorial = _generate_tutorial_for_type(content, evidence, TutorialType.clickbait)
            
            assert tutorial is not None
            assert tutorial.title == "How to Spot Clickbait Headlines"
            assert tutorial.type == TutorialType.clickbait
            assert tutorial.level == TutorialLevel.beginner  # Clickbait is beginner level
            assert len(tutorial.key_points) >= 1
            assert len(tutorial.warning_signs) >= 1
    
    def test_generate_tutorial_for_type_deepfakes(self):
        """Test generating a deepfakes tutorial."""
        content = "This video shows a politician saying something controversial."
        evidence = []
        
        with patch('src.modules.edu_tutor.service._get_tutorial_model') as mock_get_model:
            mock_response = Mock()
            mock_response.content = json.dumps({
                "title": "Identifying Deepfakes and AI-Generated Content",
                "content": "Deepfakes use AI to create realistic but fake videos...",
                "key_points": ["Look for visual artifacts", "Check for inconsistencies"],
                "examples": ["Unnatural eye movements", "Audio sync issues"],
                "warning_signs": ["Perfect lip sync", "Unusual lighting"],
                "tips": ["Use deepfake detection tools", "Verify with original sources"],
                "related_content": ["Video forensics", "AI technology"]
            })
            mock_model = Mock()
            mock_model.invoke.return_value = mock_response
            mock_get_model.return_value = mock_model
            
            tutorial = _generate_tutorial_for_type(content, evidence, TutorialType.deepfakes)
            
            assert tutorial is not None
            assert tutorial.type == TutorialType.deepfakes
            assert tutorial.level == TutorialLevel.advanced  # Deepfakes is advanced level
    
    def test_generate_tutorial_json_parse_error(self):
        """Test handling of JSON parse errors in tutorial generation."""
        content = "Test content"
        evidence = []
        
        with patch('src.modules.edu_tutor.service._get_tutorial_model') as mock_get_model:
            # Mock AI response with invalid JSON
            mock_response = Mock()
            mock_response.content = "Invalid JSON response from AI"
            mock_model = Mock()
            mock_model.invoke.return_value = mock_response
            mock_get_model.return_value = mock_model
            
            tutorial = _generate_tutorial_for_type(content, evidence, TutorialType.fact_checking)
            
            assert tutorial is None
    
    def test_tutorial_level_determination(self):
        """Test tutorial level determination logic."""
        from src.modules.edu_tutor.service import _determine_tutorial_level
        
        # Test beginner level
        level = _determine_tutorial_level(TutorialType.clickbait, "simple content")
        assert level == TutorialLevel.beginner
        
        # Test advanced level
        level = _determine_tutorial_level(TutorialType.deepfakes, "complex content")
        assert level == TutorialLevel.advanced
        
        # Test intermediate level (default)
        level = _determine_tutorial_level(TutorialType.emotional_manipulation, "content")
        assert level == TutorialLevel.intermediate
    
    def test_evidence_formatting(self):
        """Test evidence formatting for prompts."""
        from src.modules.edu_tutor.service import _format_evidence_for_prompt
        
        evidence = [
            {
                "title": "WHO Health Info",
                "source_type": "government",
                "credibility_score": 0.95
            },
            {
                "title": "Research Paper",
                "source_type": "academic",
                "credibility_score": 0.88
            }
        ]
        
        formatted = _format_evidence_for_prompt(evidence)
        
        assert "WHO Health Info" in formatted
        assert "government" in formatted
        assert "0.9" in formatted
    
    def test_json_response_cleaning(self):
        """Test JSON response cleaning utility."""
        from src.modules.edu_tutor.service import _clean_json_response
        
        test_cases = [
            ('```json\n{"key": "value"}\n```', '{"key": "value"}'),
            ('```\n{"key": "value"}\n```', '{"key": "value"}'),
            ('{"key": "value"}', '{"key": "value"}'),
            ('  {"key": "value"}  ', '{"key": "value"}')
        ]
        
        for input_text, expected in test_cases:
            result = _clean_json_response(input_text)
            assert result == expected


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
