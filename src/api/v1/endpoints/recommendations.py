from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import inspect

from src.data_engineering.db_utils import get_db
from src.model_development.recommendation.recommendation_model import (
    RecommendationModel,
)
from src.api.v1.schemas import Course
import logging
from src.utils.logging_utils import log_api_request

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize the recommendation model globally
# This ensures the model is loaded once when the application starts
# In a production setup, consider using a proper dependency injection
# framework or a dedicated model serving solution (e.g., MLflow Model Serving, FastAPI depends)
reco_model_instance = RecommendationModel()


# Dependency to get the recommendation model instance
def get_recommendation_model():
    return reco_model_instance


@router.on_event("startup")
async def startup_event():
    """
    Event handler for application startup.
    Loads the recommendation model and potentially retrains it.
    """
    logger.info("Recommendation service starting up...")
    # get_db() is a FastAPI dependency generator; use it properly without 'with'
    db_gen = get_db()
    db = next(db_gen)
    try:
        # Avoid blocking app startup if the courses table isn't ready yet
        try:
            engine = db.get_bind()
            if engine is not None and not inspect(engine).has_table("courses"):
                logger.warning(
                    "Skipping recommendations init: 'courses' table not found."
                )
                return
        except Exception:
            logger.warning(
                "Skipping recommendations init: unable to inspect DB for 'courses' table."
            )
            return

        reco_model_instance.load_model(db_session=db)
        reco_model_instance.retrain_model_if_needed(db_session=db)
        logger.info("Recommendation model loaded and ready.")
    finally:
        try:
            db.close()
        except Exception:
            pass


@router.get(
    "/{course_url:path}/recommendations",
    summary="Get Recommendations for a Course",
    response_model=List[Course],
    tags=["Recommendations"],
)
@log_api_request
async def get_course_recommendations(
    course_url: str,
    top_n: int = Query(5, ge=1, le=10),
    db: Session = Depends(get_db),
    reco_model: RecommendationModel = Depends(get_recommendation_model),
):
    """
    Retrieves a list of recommended courses based on a given course URL.

    - **course_url**: The URL of the reference course for which to find recommendations.
    - **top_n**: The number of top recommendations to return (default is 5, max is 10).
    """
    logger.info(f"Received request for recommendations for course: {course_url}")

    recommendations = reco_model.recommend_courses(course_url, db, top_n)

    if not recommendations:
        logger.warning(f"No recommendations found for course URL: {course_url}")
        raise HTTPException(
            status_code=404, detail="No recommendations found for this course."
        )

    # Convert the recommendation dictionaries to Course schemas
    # You might need to adjust this mapping based on your Course schema and what recommend_courses returns
    try:
        recommended_courses_schemas = [
            Course(
                title=rec.get("title"),
                description=rec.get("description"),
                url=rec.get("url"),
                instructor=None,  # Assuming these are not returned by recommend_courses for now
                price=None,
                currency=None,
                difficulty_level=None,
                category=None,
                platform=None,
            )
            for rec in recommendations
        ]
    except Exception as e:
        logger.error(
            f"Error converting recommendations to Course schema: {e}", exc_info=True
        )
        raise HTTPException(status_code=500, detail="Error processing recommendations.")

    logger.info(
        f"Successfully generated {len(recommended_courses_schemas)} recommendations for {course_url}"
    )
    return recommended_courses_schemas
