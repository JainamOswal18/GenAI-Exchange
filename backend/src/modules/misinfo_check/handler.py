"""
FastAPI handler for misinformation check endpoint.
"""

from fastapi import APIRouter, HTTPException
import logging
from .schema import MisinfoCheckRequest, MisinfoCheckResponse
from .service import validate_misinfo

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/misinfo-check", response_model=MisinfoCheckResponse)
async def check_misinformation(request: MisinfoCheckRequest):
    """
    Check content for misinformation.
    
    Args:
        request: MisinfoCheckRequest containing content and source
        
    Returns:
        MisinfoCheckResponse with validation results
        
    Raises:
        HTTPException: On validation errors or internal server errors
    """
    try:
        logger.info(f"Received misinformation check request from {request.source.value}")
        logger.info(f"Content length: {len(request.content)}")
        
        if not request.content or not request.content.strip():
            raise HTTPException(status_code=400, detail="Content cannot be empty")
        
        result = await validate_misinfo(request.content, request.source)
        
        logger.info("Misinformation check completed successfully")
        return result
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        logger.error(f"Error in misinformation check handler: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
