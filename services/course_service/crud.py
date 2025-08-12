# microservices/course-service/crud.py

from sqlalchemy.orm import Session
from . import models
from . import schemas
from uuid import UUID


def get_course(db: Session, course_id: UUID):
    return (
        db.query(models.Course).filter(models.Course.id == course_id).first()
    )


def create_course(db: Session, course: schemas.CourseCreate):
    db_course = models.Course(**course.dict())
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course
