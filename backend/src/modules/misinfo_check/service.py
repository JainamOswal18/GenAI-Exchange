"""
Service layer for misinformation validation.
"""

import json
import logging
from typing import List
from .schema import MisinfoCheckResponse, Highlight, SourceEvidence, SourceType
from .chains import MisinfoChain
from agent1 import get_medical_validation

logger = logging.getLogger(__name__)

# Initialize the MisinfoChain
misinfo_chain = MisinfoChain()


async def validate_misinfo(content: str, source: SourceType) -> MisinfoCheckResponse:
    """
    Validate content for misinformation.
    
    Args:
        content: Text content to validate
        source: Source platform type
        
    Returns:
        MisinfoCheckResponse with validation results
    """
    try:
        logger.info(f"Processing misinformation check for {source.value} source")
        logger.info(f"Content length: {len(content)}")
        
        # Use the new MisinfoChain for processing
        result = misinfo_chain.process_content(content, source.value)
        
        logger.info(f"MisinfoChain processing completed with {len(result.highlights)} highlights")
        return result
        
    except Exception as e:
        logger.error(f"Error in misinformation validation: {str(e)}")
        return MisinfoCheckResponse(
            highlights=[],
            sources=[],
            confidence=0.0,
            summary=f"Error during validation: {str(e)}"
        )
