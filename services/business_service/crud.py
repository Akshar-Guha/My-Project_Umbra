# microservices/business-service/crud.py

from sqlalchemy.orm import Session
from . import models
from . import schemas
from uuid import UUID


def get_business(db: Session, business_id: UUID):
        return (
        db.query(models.Business).filter(models.Business.id == business_id).first()
    )


def create_business(db: Session, business: schemas.BusinessCreate):
    db_business = models.Business(**business.dict())
    db.add(db_business)
    db.commit()
    db.refresh(db_business)
    return db_business
