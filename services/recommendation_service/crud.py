# microservices/recommendation-service/crud.py

from sqlalchemy.orm import Session
from . import models, schemas
from uuid import UUID


def get_recommendations_for_user(db: Session, user_id: UUID):
    return (
        db.query(models.Recommendation)
        .filter(models.Recommendation.user_id == user_id)
        .all()
    )


def create_recommendation(db: Session, recommendation: schemas.RecommendationCreate):
    # Pydantic models with UUIDs need to be converted to strings for JSON serialization
    rec_data = recommendation.dict()
    rec_data["user_id"] = str(rec_data["user_id"])
    rec_data["recommended_course_ids"] = [
        str(uuid) for uuid in rec_data["recommended_course_ids"]
    ]

    db_rec = models.Recommendation(**rec_data)
    db.add(db_rec)
    db.commit()
    db.refresh(db_rec)
    return db_rec
