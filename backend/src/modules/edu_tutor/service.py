"""
Educational tutorial generation service.
"""

import logging
import json
from typing import List, Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from .schema import Tutorial, TutorialType, TutorialLevel, SourceEvidence

logger = logging.getLogger(__name__)

# Lazy initialization of Gemini model for tutorial generation
tutorial_model = None


def _get_tutorial_model():
    """Get or initialize the tutorial model."""
    global tutorial_model
    if tutorial_model is None:
        tutorial_model = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0.3,  # Slightly higher temperature for more creative tutorials
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            convert_system_message_to_human=True
        )
    return tutorial_model


def generate_tutorials(content: str, evidence: List[Dict[str, Any]]) -> List[Tutorial]:
    """
    Generate educational tutorials based on content and evidence.
    
    Args:
        content: The content that was analyzed for misinformation
        evidence: List of source evidence dictionaries
        
    Returns:
        List of Tutorial objects with educational content
    """
    try:
        logger.info("Starting tutorial generation")
        
        # Analyze content to determine which tutorial types are most relevant
        relevant_tutorial_types = _analyze_content_for_tutorial_types(content, evidence)
        
        tutorials = []
        
        # Generate tutorials for each relevant type
        for tutorial_type in relevant_tutorial_types[:3]:  # Limit to 3 most relevant
            tutorial = _generate_tutorial_for_type(content, evidence, tutorial_type)
            if tutorial:
                tutorials.append(tutorial)
        
        logger.info(f"Generated {len(tutorials)} tutorials")
        return tutorials
        
    except Exception as e:
        logger.error(f"Error generating tutorials: {str(e)}")
        return []


def _analyze_content_for_tutorial_types(content: str, evidence: List[Dict[str, Any]]) -> List[TutorialType]:
    """
    Analyze content to determine which tutorial types are most relevant.
    
    Args:
        content: Content to analyze
        evidence: Source evidence
        
    Returns:
        List of relevant tutorial types, ordered by relevance
    """
    try:
        # Create analysis prompt
        prompt = f"""
        Analyze the following content and determine which educational topics would be most helpful 
        for someone who encountered this type of misinformation.
        
        Content: {content[:1000]}...
        
        Available tutorial types:
        - clickbait: Identifying sensational headlines and clickbait tactics
        - emotional_manipulation: Recognizing emotional manipulation in content
        - deepfakes: Understanding AI-generated content and deepfakes
        - source_verification: How to verify sources and check credentials
        - fact_checking: Step-by-step fact-checking techniques
        - logical_fallacies: Common logical fallacies in arguments
        - confirmation_bias: Understanding and overcoming confirmation bias
        - misinformation_tactics: General misinformation spreading tactics
        
        Based on the content, rank the top 3-5 most relevant tutorial types that would help someone 
        identify and avoid this type of misinformation in the future.
        
        Respond with a JSON array of tutorial type names in order of relevance:
        ["type1", "type2", "type3"]
        """
        
        response = _get_tutorial_model().invoke(prompt)
        result_text = response.content if hasattr(response, 'content') else str(response)
        
        # Clean and parse JSON
        result_text = _clean_json_response(result_text)
        
        try:
            tutorial_type_names = json.loads(result_text)
            
            # Convert to TutorialType enums
            tutorial_types = []
            for name in tutorial_type_names:
                try:
                    tutorial_types.append(TutorialType(name))
                except ValueError:
                    logger.warning(f"Invalid tutorial type: {name}")
                    continue
            
            return tutorial_types
            
        except json.JSONDecodeError:
            logger.error("Failed to parse tutorial types from AI response")
            # Fallback to default types
            return [TutorialType.fact_checking, TutorialType.source_verification, TutorialType.misinformation_tactics]
            
    except Exception as e:
        logger.error(f"Error analyzing content for tutorial types: {str(e)}")
        # Fallback to default types
        return [TutorialType.fact_checking, TutorialType.source_verification, TutorialType.misinformation_tactics]


def _generate_tutorial_for_type(content: str, evidence: List[Dict[str, Any]], tutorial_type: TutorialType) -> Tutorial:
    """
    Generate a specific tutorial for a given type.
    
    Args:
        content: Original content
        evidence: Source evidence
        tutorial_type: Type of tutorial to generate
        
    Returns:
        Tutorial object or None if generation fails
    """
    try:
        # Create tutorial-specific prompt
        tutorial_prompts = {
            TutorialType.clickbait: _get_clickbait_prompt(),
            TutorialType.emotional_manipulation: _get_emotional_manipulation_prompt(),
            TutorialType.deepfakes: _get_deepfakes_prompt(),
            TutorialType.source_verification: _get_source_verification_prompt(),
            TutorialType.fact_checking: _get_fact_checking_prompt(),
            TutorialType.logical_fallacies: _get_logical_fallacies_prompt(),
            TutorialType.confirmation_bias: _get_confirmation_bias_prompt(),
            TutorialType.misinformation_tactics: _get_misinformation_tactics_prompt()
        }
        
        base_prompt = tutorial_prompts.get(tutorial_type, tutorial_prompts[TutorialType.fact_checking])
        
        # Add context from the analyzed content
        context_prompt = f"""
        Context: The user encountered content that contained misinformation. Here's a sample:
        "{content[:500]}..."
        
        Evidence sources available:
        {_format_evidence_for_prompt(evidence)}
        
        {base_prompt}
        
        Make the tutorial relevant to the type of misinformation they encountered.
        
        Respond with a JSON object in this exact format:
        {{
            "title": "Tutorial title",
            "content": "Main tutorial content (2-3 paragraphs)",
            "key_points": ["Point 1", "Point 2", "Point 3"],
            "examples": ["Example 1", "Example 2"],
            "warning_signs": ["Sign 1", "Sign 2", "Sign 3"],
            "tips": ["Tip 1", "Tip 2", "Tip 3"],
            "related_content": ["Related topic 1", "Related topic 2"]
        }}
        """
        
        response = _get_tutorial_model().invoke(context_prompt)
        result_text = response.content if hasattr(response, 'content') else str(response)
        
        # Clean and parse JSON
        result_text = _clean_json_response(result_text)
        
        try:
            tutorial_data = json.loads(result_text)
            
            # Determine tutorial level based on content complexity
            level = _determine_tutorial_level(tutorial_type, content)
            
            return Tutorial(
                title=tutorial_data.get("title", f"Understanding {tutorial_type.value.replace('_', ' ').title()}"),
                type=tutorial_type,
                level=level,
                content=tutorial_data.get("content", "Educational content about misinformation detection."),
                key_points=tutorial_data.get("key_points", []),
                examples=tutorial_data.get("examples", []),
                warning_signs=tutorial_data.get("warning_signs", []),
                tips=tutorial_data.get("tips", []),
                related_content=tutorial_data.get("related_content", [])
            )
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse tutorial JSON for {tutorial_type}: {str(e)}")
            return None
            
    except Exception as e:
        logger.error(f"Error generating tutorial for {tutorial_type}: {str(e)}")
        return None


def _determine_tutorial_level(tutorial_type: TutorialType, content: str) -> TutorialLevel:
    """Determine appropriate tutorial level based on type and content complexity."""
    # Simple heuristics for tutorial level
    beginner_types = [TutorialType.clickbait, TutorialType.source_verification]
    advanced_types = [TutorialType.deepfakes, TutorialType.logical_fallacies]
    
    if tutorial_type in beginner_types:
        return TutorialLevel.beginner
    elif tutorial_type in advanced_types:
        return TutorialLevel.advanced
    else:
        return TutorialLevel.intermediate


def _format_evidence_for_prompt(evidence: List[Dict[str, Any]]) -> str:
    """Format evidence for use in prompts."""
    if not evidence:
        return "No specific evidence sources available."
    
    formatted = []
    for item in evidence[:3]:  # Limit to 3 sources
        formatted.append(f"- {item.get('title', 'Unknown')}: {item.get('source_type', 'unknown')} source (credibility: {item.get('credibility_score', 0.0):.1f})")
    
    return "\n".join(formatted)


def _clean_json_response(response: str) -> str:
    """Clean JSON response from AI model."""
    response = response.strip()
    
    # Remove markdown code blocks
    if response.startswith("```json"):
        response = response[7:].strip()
    elif response.startswith("```"):
        response = response[3:].strip()
    
    if response.endswith("```"):
        response = response[:-3].strip()
    
    return response


# Tutorial prompt templates
def _get_clickbait_prompt() -> str:
    return """
    Create an educational tutorial about identifying clickbait and sensational headlines.
    Focus on: headline analysis, emotional triggers, exaggerated claims, and verification techniques.
    Include practical examples and warning signs that help users spot clickbait tactics.
    """


def _get_emotional_manipulation_prompt() -> str:
    return """
    Create an educational tutorial about recognizing emotional manipulation in content.
    Focus on: fear-mongering, outrage generation, false urgency, and emotional appeals over facts.
    Include techniques for emotional awareness and rational evaluation of content.
    """


def _get_deepfakes_prompt() -> str:
    return """
    Create an educational tutorial about identifying AI-generated content and deepfakes.
    Focus on: visual artifacts, audio inconsistencies, verification tools, and emerging technologies.
    Include practical steps for detecting manipulated media.
    """


def _get_source_verification_prompt() -> str:
    return """
    Create an educational tutorial about verifying sources and checking credentials.
    Focus on: author credentials, publication reputation, cross-referencing, and fact-checking websites.
    Include step-by-step verification processes and reliable source identification.
    """


def _get_fact_checking_prompt() -> str:
    return """
    Create an educational tutorial about systematic fact-checking techniques.
    Focus on: claim isolation, evidence gathering, source comparison, and logical reasoning.
    Include practical fact-checking workflows and common verification mistakes to avoid.
    """


def _get_logical_fallacies_prompt() -> str:
    return """
    Create an educational tutorial about identifying common logical fallacies in arguments.
    Focus on: ad hominem attacks, straw man arguments, false dichotomies, and appeal to authority.
    Include examples of fallacious reasoning and techniques for logical analysis.
    """


def _get_confirmation_bias_prompt() -> str:
    return """
    Create an educational tutorial about understanding and overcoming confirmation bias.
    Focus on: selective attention, echo chambers, motivated reasoning, and diverse perspectives.
    Include strategies for objective information evaluation and bias recognition.
    """


def _get_misinformation_tactics_prompt() -> str:
    return """
    Create an educational tutorial about general misinformation spreading tactics.
    Focus on: repetition effects, social proof manipulation, authority impersonation, and viral mechanics.
    Include defensive strategies and critical thinking techniques.
    """
