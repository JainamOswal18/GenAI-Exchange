"""
Misinformation detection chains using Vertex AI and existing medical tools.
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from google.cloud import aiplatform
from langchain_google_vertexai import ChatVertexAI
from .schema import Highlight, SourceEvidence, MisinfoCheckResponse

logger = logging.getLogger(__name__)


class MisinfoChain:
    """
    Chain for misinformation detection using Vertex AI and existing medical tools.
    """
    
    def __init__(self, project_id: Optional[str] = None, location: str = "us-central1"):
        """
        Initialize the MisinfoChain.
        
        Args:
            project_id: Google Cloud project ID
            location: Vertex AI location
        """
        self.project_id = project_id or os.getenv("GOOGLE_CLOUD_PROJECT")
        self.location = location
        
        # Initialize existing medical tools for fact-checking
        self._init_medical_tools()
        
        # Initialize chat model (prefer Gemini over Vertex AI for simplicity)
        try:
            # Always use Gemini model for now (more reliable setup)
            from langchain_google_genai import ChatGoogleGenerativeAI
            self.chat_model = ChatGoogleGenerativeAI(
                model="gemini-1.5-flash",
                temperature=0.2,
                google_api_key=os.getenv("GOOGLE_API_KEY"),
                convert_system_message_to_human=True
            )
            logger.info("Gemini chat model initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize chat model: {str(e)}")
            raise Exception(f"Cannot initialize AI model: {str(e)}")
    
    def _init_medical_tools(self):
        """Initialize existing medical tools for fact-checking."""
        try:
            # Import existing medical tools
            from agent1 import (
                WHONewsroomTool, WHODataTool, WikipediaMedicalTool, 
                MedicalWebSearchTool, PubMedSearchTool
            )
            
            self.who_newsroom_tool = WHONewsroomTool()
            self.who_data_tool = WHODataTool()
            self.wikipedia_tool = WikipediaMedicalTool()
            self.web_search_tool = MedicalWebSearchTool()
            self.pubmed_tool = PubMedSearchTool()
            
            logger.info("Medical tools initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize medical tools: {str(e)}")
            # Set tools to None if import fails
            self.who_newsroom_tool = None
            self.who_data_tool = None
            self.wikipedia_tool = None
            self.web_search_tool = None
            self.pubmed_tool = None
    
    def classify_misinformation(self, content: str) -> Dict[str, Any]:
        """
        Classify content for misinformation using Vertex AI.
        
        Args:
            content: Text content to classify
            
        Returns:
            Dictionary with classification results
        """
        try:
            prompt = f"""
            Analyze the following content for misinformation, false claims, or misleading statements.
            Focus on factual accuracy rather than medical-specific claims.
            
            Content: {content}
            
            Provide your analysis in JSON format with this structure:
            {{
              "summary": "Brief summary of the content's factual accuracy",
              "misinformation_detected": true/false,
              "confidence_score": 0.0-1.0,
              "problematic_claims": [
                {{
                  "claim": "specific false or misleading statement",
                  "reason": "why this claim is problematic",
                  "correction": "factually correct information"
                }}
              ]
            }}
            
            Only include claims in "problematic_claims" if they are actually false or misleading.
            Be precise and cite factual corrections where possible.
            """
            
            response = self.chat_model.invoke(prompt)
            content_text = response.content if hasattr(response, 'content') else str(response)
            
            # Clean and parse JSON response
            content_text = self._clean_json_response(content_text)
            
            try:
                result = json.loads(content_text)
                return result
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse classification result: {str(e)}")
                return {
                    "summary": "Error parsing classification result",
                    "misinformation_detected": False,
                    "confidence_score": 0.0,
                    "problematic_claims": []
                }
                
        except Exception as e:
            logger.error(f"Error in misinformation classification: {str(e)}")
            return {
                "summary": f"Error during classification: {str(e)}",
                "misinformation_detected": False,
                "confidence_score": 0.0,
                "problematic_claims": []
            }
    
    def fact_check_with_medical_tools(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Fact-check using existing medical tools instead of external API.
        
        Args:
            query: Query string to fact-check
            max_results: Maximum number of results to return
            
        Returns:
            List of fact-check results from medical tools
        """
        fact_check_results = []
        
        try:
            # Use existing medical tools for fact-checking
            tools_to_use = [
                ("WHO Newsroom", self.who_newsroom_tool),
                ("WHO Data", self.who_data_tool),
                ("Wikipedia", self.wikipedia_tool),
                ("PubMed", self.pubmed_tool),
                ("Medical Web Search", self.web_search_tool)
            ]
            
            for tool_name, tool in tools_to_use:
                if tool is None:
                    continue
                    
                try:
                    result = tool._run(query)
                    if result and not result.startswith("Error"):
                        # Extract useful information from tool result
                        fact_check_results.append({
                            "claim": query,
                            "publisher": tool_name,
                            "title": f"{tool_name} Information",
                            "excerpt": result[:300] + "..." if len(result) > 300 else result,
                            "url": self._extract_url_from_result(result),
                            "credibility_score": self._get_tool_credibility_score(tool_name),
                            "source_type": self._get_source_type(tool_name)
                        })
                        
                        if len(fact_check_results) >= max_results:
                            break
                            
                except Exception as e:
                    logger.warning(f"Error using {tool_name}: {str(e)}")
                    continue
            
            logger.info(f"Found {len(fact_check_results)} fact-check results using medical tools")
            return fact_check_results
            
        except Exception as e:
            logger.error(f"Error in medical tools fact-checking: {str(e)}")
            return []
    
    def _extract_url_from_result(self, result: str) -> str:
        """Extract URL from tool result if available."""
        import re
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, result)
        return urls[0] if urls else "https://example.com/source"
    
    def _get_tool_credibility_score(self, tool_name: str) -> float:
        """Get credibility score based on tool type."""
        credibility_scores = {
            "WHO Newsroom": 0.95,
            "WHO Data": 0.95,
            "PubMed": 0.90,
            "Wikipedia": 0.75,
            "Medical Web Search": 0.70
        }
        return credibility_scores.get(tool_name, 0.70)
    
    def _get_source_type(self, tool_name: str) -> str:
        """Get source type based on tool name."""
        source_types = {
            "WHO Newsroom": "government",
            "WHO Data": "government",
            "PubMed": "academic",
            "Wikipedia": "encyclopedia",
            "Medical Web Search": "web"
        }
        return source_types.get(tool_name, "web")
    
    def generate_source_evidence(self, classification_result: Dict[str, Any], 
                                fact_check_results: List[Dict[str, Any]]) -> List[SourceEvidence]:
        """
        Generate source evidence from classification and fact-check results.
        
        Args:
            classification_result: Result from misinformation classification
            fact_check_results: Results from fact-check API
            
        Returns:
            List of SourceEvidence objects
        """
        sources = []
        
        # Add medical tool sources
        for fact_check in fact_check_results:
            if fact_check.get("url") and fact_check.get("title"):
                sources.append(SourceEvidence(
                    title=fact_check["title"],
                    url=fact_check["url"],
                    excerpt=fact_check.get("excerpt", "")[:200] + "..." if len(fact_check.get("excerpt", "")) > 200 else fact_check.get("excerpt", ""),
                    credibility_score=fact_check.get("credibility_score", 0.7),
                    source_type=fact_check.get("source_type", "medical")
                ))
        
        # Add generic authoritative sources if no fact-check results
        if not sources and classification_result.get("misinformation_detected"):
            sources.append(SourceEvidence(
                title="General Fact-Checking Reference",
                url="https://www.snopes.com",
                excerpt="Cross-reference claims with authoritative fact-checking sources",
                credibility_score=0.85,
                source_type="fact_check"
            ))
        
        return sources[:5]  # Limit to 5 sources
    
    def process_content(self, content: str, source_type: str) -> MisinfoCheckResponse:
        """
        Process content through the complete misinformation detection pipeline.
        
        Args:
            content: Text content to analyze
            source_type: Source platform type
            
        Returns:
            MisinfoCheckResponse with complete analysis
        """
        try:
            logger.info(f"Processing content through MisinfoChain for {source_type}")
            
            # Step 1: Classify for misinformation
            classification = self.classify_misinformation(content)
            
            # Step 2: Extract key claims for fact-checking
            key_claims = self._extract_key_claims(content, classification)
            
            # Step 3: Fact-check key claims using medical tools
            all_fact_checks = []
            for claim in key_claims[:3]:  # Limit to 3 claims for performance
                fact_checks = self.fact_check_with_medical_tools(claim)
                all_fact_checks.extend(fact_checks)
            
            # Step 4: Generate highlights
            highlights = self._generate_highlights(classification)
            
            # Step 5: Generate source evidence
            sources = self.generate_source_evidence(classification, all_fact_checks)
            
            # Step 6: Generate educational tutorials
            tutorials = self._generate_tutorials(content, sources, classification)
            
            # Step 7: Calculate overall confidence
            confidence = classification.get("confidence_score", 0.0)
            if classification.get("misinformation_detected"):
                confidence = max(0.0, 1.0 - (len(highlights) * 0.15))
            
            return MisinfoCheckResponse(
                highlights=highlights,
                sources=sources,
                confidence=confidence,
                summary=classification.get("summary", "Content analysis completed"),
                tutorials=tutorials
            )
            
        except Exception as e:
            logger.error(f"Error in MisinfoChain processing: {str(e)}")
            return MisinfoCheckResponse(
                highlights=[],
                sources=[],
                confidence=0.0,
                summary=f"Error during analysis: {str(e)}",
                tutorials=[]
            )
    
    def _clean_json_response(self, response: str) -> str:
        """Clean JSON response from model output."""
        response = response.strip()
        
        # Remove markdown code block formatting
        if response.startswith("```json"):
            response = response[7:].strip()
        elif response.startswith("```"):
            response = response[3:].strip()
        
        if response.endswith("```"):
            response = response[:-3].strip()
        
        return response
    
    def _extract_key_claims(self, content: str, classification: Dict[str, Any]) -> List[str]:
        """Extract key claims for fact-checking."""
        claims = []
        
        # Extract from classification problematic claims
        for claim_info in classification.get("problematic_claims", []):
            claim = claim_info.get("claim", "").strip()
            if claim and len(claim) > 10:  # Avoid very short claims
                claims.append(claim)
        
        # If no specific claims, extract sentences from content
        if not claims:
            sentences = content.split('. ')
            claims = [s.strip() + '.' for s in sentences[:5] if len(s.strip()) > 20]
        
        return claims
    
    def _generate_highlights(self, classification: Dict[str, Any]) -> List[Highlight]:
        """Generate highlights from classification results."""
        highlights = []
        
        for claim_info in classification.get("problematic_claims", []):
            claim = claim_info.get("claim", "").strip()
            correction = claim_info.get("correction", "").strip()
            
            if claim and correction:
                highlights.append(Highlight(
                    incorrect_text=claim,
                    correct_text=correction
                ))
        
        return highlights
    
    def _generate_tutorials(self, content: str, sources: List[SourceEvidence], classification: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate educational tutorials based on content analysis."""
        try:
            # Import the tutorial generator
            from ..edu_tutor.service import generate_tutorials
            
            # Convert SourceEvidence objects to dicts for the tutorial generator
            evidence_dicts = []
            for source in sources:
                evidence_dicts.append({
                    "title": source.title,
                    "url": source.url,
                    "excerpt": source.excerpt,
                    "credibility_score": source.credibility_score,
                    "source_type": source.source_type
                })
            
            # Generate tutorials
            tutorials = generate_tutorials(content, evidence_dicts)
            
            # Convert Tutorial objects to dicts for the response
            tutorial_dicts = []
            for tutorial in tutorials:
                tutorial_dicts.append({
                    "title": tutorial.title,
                    "type": tutorial.type.value if hasattr(tutorial.type, 'value') else str(tutorial.type),
                    "level": tutorial.level.value if hasattr(tutorial.level, 'value') else str(tutorial.level),
                    "content": tutorial.content,
                    "key_points": tutorial.key_points,
                    "examples": tutorial.examples,
                    "warning_signs": tutorial.warning_signs,
                    "tips": tutorial.tips,
                    "related_content": tutorial.related_content
                })
            
            return tutorial_dicts
            
        except Exception as e:
            logger.error(f"Error generating tutorials: {str(e)}")
            # Return empty list if tutorial generation fails
            return []
    
    def _calculate_credibility_score(self, rating: str) -> float:
        """Calculate credibility score based on fact-check rating."""
        rating_lower = rating.lower()
        
        # Check more specific patterns first
        if "mostly true" in rating_lower or "mostly correct" in rating_lower:
            return 0.75
        elif "half true" in rating_lower or "mixed" in rating_lower or "partially" in rating_lower:
            return 0.5
        elif "mostly false" in rating_lower or "mostly incorrect" in rating_lower:
            return 0.25
        elif any(word in rating_lower for word in ["true", "correct", "accurate"]):
            return 0.9
        elif any(word in rating_lower for word in ["false", "incorrect", "pants on fire"]):
            return 0.1
        else:
            return 0.6  # Default moderate credibility
