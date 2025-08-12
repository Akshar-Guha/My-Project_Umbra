from fastapi import APIRouter, Depends, HTTPException, status
from src.api.v1.schemas import LLMQuery, LLMResponse
from src.services.llm_service import LLMService
import logging
from src.utils.logging_utils import log_api_request

logger = logging.getLogger(__name__)

router = APIRouter()


# Dependency to get a new LLMService instance for each request
def get_llm_service():
    return LLMService()


@router.post(
    "/generate",
    summary="Generate content using LLM",
    response_model=LLMResponse,
    tags=["LLM"],
)
@log_api_request
async def generate_llm_content(
    query: LLMQuery,
    llm_service: LLMService = Depends(get_llm_service),
):
    """
    Generates content using the configured Large Language Model based on the provided query and context.

    - **query**: An LLMQuery object containing the user's question and various context information.
    """
    logger.info(
        "Received request for LLM content generation.",
        extra={"user_question_len": len(query.user_question)},
    )

    try:
        response = await llm_service.generate_content(query)
        logger.info(
            "Successfully generated LLM content.", extra={"model_id": response.model_id}
        )
        return response
    except ValueError as e:
        logger.error(f"Validation error for LLM query: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"Error generating LLM content: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate content from LLM.",
        )
