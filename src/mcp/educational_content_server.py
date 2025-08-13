"""
Enhanced Educational Content MCP Server for Umbra Educational Platform

Manages course content, learning materials, and educational resources with advanced capabilities.
"""

import asyncio
from typing import Any, Dict, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from src.mcp.base_server import (
    BaseMCPServer, 
    MCPResource, 
    MCPTool, 
    MCPResourceType
)
from src.data_engineering.db_utils import get_db
from src.data_engineering.database_models import Course, LearningProgress, User
from src.model_development.recommendation.recommendation_model import RecommendationModel
import logging

logger = logging.getLogger(__name__)

class EducationalContentServer(BaseMCPServer):
    """
    Enhanced MCP server for educational content management.
    Provides advanced access to courses, learning materials, and personalized recommendations.
    """

    def __init__(self):
        super().__init__("educational_content", "2.0.0")
        self.db_session: Optional[Session] = None
        self.recommendation_model: Optional[RecommendationModel] = None

    async def _load_resources(self) -> None:
        """
        Enhanced resource loading with comprehensive error handling and logging.
        """
        try:
            # Get database session
            db_gen = get_db()
            self.db_session = next(db_gen)

            # Initialize recommendation model
            self.recommendation_model = RecommendationModel()
            await asyncio.get_event_loop().run_in_executor(
                None, self.recommendation_model.load_model, self.db_session
            )

            # Load resources with enhanced tracking
            await self._load_course_resources()
            await self._load_learning_path_resources()
            await self._load_user_progress_resources()

            logger.info(f"Successfully loaded resources for {self.name}")

        except Exception as e:
            logger.error(f"Failed to load educational content resources: {e}", exc_info=True)
            raise

    async def _load_course_resources(self) -> None:
        """Load course resources from the database."""
        try:
            courses = self.db_session.query(Course).all()

            for course in courses:
                resource = MCPResource(
                    uri=f"course://{course.id}",
                    name=f"Course: {course.title}",
                    description=course.description or "Educational course content",
                    mime_type="application/json",
                    resource_type=MCPResourceType.COURSE,
                    metadata={
                        "course_id": course.id,
                        "title": course.title,
                        "category": course.category,
                        "difficulty_level": course.difficulty_level,
                        "duration": course.duration,
                        "prerequisites": course.prerequisites,
                        "learning_outcomes": course.learning_outcomes,
                    },
                    last_modified=course.created_at or datetime.utcnow(),
                )
                self.add_resource(resource)

            logger.info(f"Loaded {len(courses)} course resources")

        except Exception as e:
            logger.error(f"Failed to load course resources: {e}", exc_info=True)

    async def _load_learning_path_resources(self) -> None:
        """Load personalized learning path resources."""
        try:
            # Get unique users with learning progress
            users_with_progress = (
                self.db_session.query(User).join(LearningProgress).distinct().all()
            )

            for user in users_with_progress:
                resource = MCPResource(
                    uri=f"learning_path://{user.id}",
                    name=f"Learning Path: {user.user_identifier}",
                    description=f"Personalized learning path for {user.user_identifier}",
                    mime_type="application/json",
                    resource_type=MCPResourceType.LEARNING_PATH,
                    metadata={
                        "user_id": user.id,
                        "user_identifier": user.user_identifier,
                        "learning_goals": user.learning_goals,
                        "current_skill_level": user.current_skill_level,
                        "preferred_learning_style": user.preferred_learning_style,
                        "career_field": user.career_field,
                    },
                    last_modified=user.last_login or datetime.utcnow(),
                )
                self.add_resource(resource)

            logger.info(f"Loaded {len(users_with_progress)} learning path resources")

        except Exception as e:
            logger.error(f"Failed to load learning path resources: {e}", exc_info=True)

    async def _load_user_progress_resources(self) -> None:
        """Load user progress tracking resources."""
        try:
            progress_records = self.db_session.query(LearningProgress).all()

            for progress in progress_records:
                resource = MCPResource(
                    uri=f"progress://{progress.user_id}/{progress.course_id}",
                    name=f"Progress: User {progress.user_id} - Course {progress.course_id}",
                    description=f"Learning progress tracking for user {progress.user_id}",
                    mime_type="application/json",
                    resource_type=MCPResourceType.USER_PROGRESS,
                    metadata={
                        "user_id": progress.user_id,
                        "course_id": progress.course_id,
                        "completion_percentage": progress.completion_percentage,
                        "status": progress.status,
                        "time_spent": progress.time_spent,
                        "last_accessed": (
                            progress.last_accessed.isoformat()
                            if progress.last_accessed
                            else None
                        ),
                    },
                    last_modified=progress.last_accessed or datetime.utcnow(),
                )
                self.add_resource(resource)

            logger.info(f"Loaded {len(progress_records)} user progress resources")

        except Exception as e:
            logger.error(f"Failed to load user progress resources: {e}", exc_info=True)

    async def _register_tools(self) -> None:
        """
        Register advanced educational content tools with comprehensive input schemas.
        """
        # Course recommendation tool with detailed input validation
        recommendation_tool = MCPTool(
            name="get_course_recommendations",
            description="Get personalized course recommendations for a user",
            input_schema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "User ID for recommendations"
                    },
                    "limit": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 20,
                        "default": 5,
                        "description": "Number of recommendations"
                    },
                    "category": {
                        "type": "string",
                        "description": "Optional category filter"
                    }
                },
                "required": ["user_id"]
            },
            output_schema={
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "course_id": {"type": "integer"},
                        "title": {"type": "string"},
                        "category": {"type": "string"}
                    }
                }
            }
        )
        self.add_tool(recommendation_tool)

        # Learning path generation tool
        learning_path_tool = MCPTool(
            name="generate_learning_path",
            description="Generate a personalized learning path for a user",
            input_schema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "integer", "description": "User ID"},
                    "learning_goals": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Learning objectives",
                    },
                    "skill_level": {
                        "type": "string",
                        "enum": ["beginner", "intermediate", "advanced"],
                        "description": "Current skill level",
                    },
                    "time_commitment": {
                        "type": "string",
                        "description": "Available time for learning",
                    },
                },
                "required": ["user_id"],
            },
        )
        self.add_tool(learning_path_tool)

        # Progress tracking tool
        progress_tool = MCPTool(
            name="update_learning_progress",
            description="Update user's learning progress for a course",
            input_schema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "integer", "description": "User ID"},
                    "course_id": {"type": "integer", "description": "Course ID"},
                    "completion_percentage": {
                        "type": "number",
                        "minimum": 0,
                        "maximum": 100,
                    },
                    "time_spent": {
                        "type": "number",
                        "description": "Time spent in minutes",
                    },
                    "status": {
                        "type": "string",
                        "enum": ["not_started", "in_progress", "completed"],
                    },
                },
                "required": ["user_id", "course_id", "completion_percentage"],
            },
        )
        self.add_tool(progress_tool)

        # Search courses tool
        search_tool = MCPTool(
            name="search_courses",
            description="Search for courses based on various criteria",
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "category": {"type": "string", "description": "Course category"},
                    "difficulty": {
                        "type": "string",
                        "enum": ["beginner", "intermediate", "advanced"],
                    },
                    "price_range": {
                        "type": "object",
                        "properties": {
                            "min": {"type": "number"},
                            "max": {"type": "number"},
                        },
                    },
                    "limit": {
                        "type": "integer",
                        "default": 10,
                        "minimum": 1,
                        "maximum": 100,
                    },
                },
                "required": [],
            },
        )
        self.add_tool(search_tool)

        # MLflow model management tool
        mlflow_tool = MCPTool(
            name="manage_mlflow_model",
            description="Manage MLflow models for course recommendations",
            input_schema={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["train", "predict", "evaluate", "deploy"],
                        "description": "Action to perform",
                    },
                    "model_name": {
                        "type": "string",
                        "description": "Name of the MLflow model",
                    },
                    "user_id": {
                        "type": "integer",
                        "description": "User ID for personalized predictions",
                    },
                    "course_ids": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "description": "List of course IDs for training or evaluation",
                    },
                    "features": {
                        "type": "object",
                        "description": "Features for prediction (optional)",
                    },
                },
                "required": ["action", "model_name"],
            },
        )
        self.add_tool(mlflow_tool)

        # Tool to add a new course
        add_course_tool = MCPTool(
            name="add_course",
            description="Add a new course to the platform",
            input_schema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the course"},
                    "description": {
                        "type": "string",
                        "description": "Detailed description of the course",
                    },
                    "url": {
                        "type": "string",
                        "format": "uri",
                        "description": "URL for the course content",
                    },
                    "instructor": {
                        "type": "string",
                        "description": "Instructor's name",
                    },
                    "price": {"type": "number", "description": "Price of the course"},
                    "currency": {
                        "type": "string",
                        "description": "Currency of the price (e.g., USD)",
                    },
                    "category": {
                        "type": "string",
                        "description": "Category of the course",
                    },
                    "platform": {
                        "type": "string",
                        "description": "Platform hosting the course",
                    },
                    "difficulty_level": {
                        "type": "string",
                        "enum": ["beginner", "intermediate", "advanced"],
                    },
                    "created_by_user_id": {
                        "type": "integer",
                        "description": "ID of the user creating the course",
                    },
                },
                "required": ["title", "description"],
            },
        )
        self.add_tool(add_course_tool)

    async def _fetch_resource_content(self, uri: str) -> Any:
        """Fetch the actual content of an educational resource."""
        try:
            if uri.startswith("course://"):
                course_id = int(uri.split("//")[1])
                course = (
                    self.db_session.query(Course).filter(Course.id == course_id).first()
                )
                if course:
                    return {
                        "id": course.id,
                        "title": course.title,
                        "description": course.description,
                        "content": course.content,
                        "category": course.category,
                        "difficulty_level": course.difficulty_level,
                        "duration": course.duration,
                        "prerequisites": course.prerequisites,
                        "learning_outcomes": course.learning_outcomes,
                        "created_at": (
                            course.created_at.isoformat() if course.created_at else None
                        ),
                    }

            elif uri.startswith("learning_path://"):
                user_id = int(uri.split("//")[1])
                return await self._generate_learning_path_content(user_id)

            elif uri.startswith("progress://"):
                parts = uri.split("//")[1].split("/")
                user_id, course_id = int(parts[0]), int(parts[1])
                progress = (
                    self.db_session.query(LearningProgress)
                    .filter(
                        LearningProgress.user_id == user_id,
                        LearningProgress.course_id == course_id,
                    )
                    .first()
                )
                if progress:
                    return {
                        "user_id": progress.user_id,
                        "course_id": progress.course_id,
                        "completion_percentage": progress.completion_percentage,
                        "status": progress.status,
                        "time_spent": progress.time_spent,
                        "last_accessed": (
                            progress.last_accessed.isoformat()
                            if progress.last_accessed
                            else None
                        ),
                        "started_at": (
                            progress.started_at.isoformat()
                            if progress.started_at
                            else None
                        ),
                    }

            return None

        except Exception as e:
            logger.error(
                f"Failed to fetch resource content for {uri}: {e}", exc_info=True
            )
            return None

    async def _execute_tool_implementation(
        self, 
        name: str, 
        arguments: Dict[str, Any]
    ) -> Any:
        """
        Execute tool with comprehensive error handling and logging.
        
        Args:
            name (str): Name of the tool to execute
            arguments (Dict[str, Any]): Arguments for the tool
        
        Returns:
            Any: Result of tool execution
        """
        try:
            if name == "get_course_recommendations":
                return await self._get_course_recommendations(arguments)
            elif name == "generate_learning_path":
                return await self._generate_learning_path(arguments)
            elif name == "update_learning_progress":
                return await self._update_learning_progress(arguments)
            elif name == "search_courses":
                return await self._search_courses(arguments)
            elif name == "add_course":
                return await self._add_course(arguments)
            elif name == "manage_mlflow_model":
                return await self._manage_mlflow_model(arguments)
            else:
                raise ValueError(f"Unknown tool: {name}")
        
        except Exception as e:
            logger.error(f"Tool execution failed for {name}: {e}", exc_info=True)
            raise

    async def _get_course_recommendations(
        self, arguments: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Get personalized course recommendations with advanced filtering.
        
        Args:
            arguments (Dict[str, Any]): Recommendation parameters
        
        Returns:
            List[Dict[str, Any]]: List of recommended courses
        """
        user_id = arguments["user_id"]
        limit = arguments.get("limit", 5)
        category = arguments.get("category")

        try:
            # Use recommendation model with more sophisticated logic
            recommendations = await asyncio.get_event_loop().run_in_executor(
                None, self.recommendation_model.recommend, user_id, limit
            )

            # Advanced filtering
            if category:
                recommendations = [
                    r for r in recommendations 
                    if r.get("category", "").lower() == category.lower()
                ]

            return recommendations[:limit]

        except Exception as e:
            logger.error(
                f"Failed to get recommendations for user {user_id}: {e}", 
                exc_info=True
            )
            return []

    async def _generate_learning_path(
        self, arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate a personalized learning path."""
        user_id = arguments["user_id"]
        learning_goals = arguments.get("learning_goals", [])
        skill_level = arguments.get("skill_level", "beginner")

        try:
            # Get user information
            user = self.db_session.query(User).filter(User.id == user_id).first()
            if not user:
                raise ValueError(f"User {user_id} not found")

            # Get recommendations based on user profile
            recommendations = await self._get_course_recommendations(
                {"user_id": user_id, "limit": 10}
            )

            # Create structured learning path
            learning_path = {
                "user_id": user_id,
                "skill_level": skill_level,
                "learning_goals": learning_goals,
                "recommended_courses": recommendations,
                "estimated_duration": sum(
                    r.get("duration", 0) for r in recommendations
                ),
                "generated_at": datetime.utcnow().isoformat(),
            }

            return learning_path

        except Exception as e:
            logger.error(
                f"Failed to generate learning path for user {user_id}: {e}",
                exc_info=True,
            )
            raise

    async def _generate_learning_path_content(self, user_id: int) -> Dict[str, Any]:
        """Generate learning path content for a user."""
        return await self._generate_learning_path({"user_id": user_id})

    async def _update_learning_progress(
        self, arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update user's learning progress."""
        user_id = arguments["user_id"]
        course_id = arguments["course_id"]
        completion_percentage = arguments["completion_percentage"]
        time_spent = arguments.get("time_spent", 0)
        status = arguments.get("status", "in_progress")

        try:
            # Find existing progress record
            progress = (
                self.db_session.query(LearningProgress)
                .filter(
                    LearningProgress.user_id == user_id,
                    LearningProgress.course_id == course_id,
                )
                .first()
            )

            if progress:
                # Update existing record
                progress.completion_percentage = completion_percentage
                progress.time_spent = time_spent
                progress.status = status
                progress.last_accessed = datetime.utcnow()
            else:
                # Create new progress record
                progress = LearningProgress(
                    user_id=user_id,
                    course_id=course_id,
                    completion_percentage=completion_percentage,
                    time_spent=time_spent,
                    status=status,
                    started_at=datetime.utcnow(),
                    last_accessed=datetime.utcnow(),
                )
                self.db_session.add(progress)

            self.db_session.commit()

            return {
                "user_id": user_id,
                "course_id": course_id,
                "completion_percentage": completion_percentage,
                "status": status,
                "updated_at": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            self.db_session.rollback()
            logger.error(
                f"Failed to update progress for user {user_id}, course {course_id}: {e}",
                exc_info=True,
            )
            raise

    async def _add_course(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new course to the database."""
        try:
            new_course = Course(**arguments)
            self.db_session.add(new_course)
            self.db_session.commit()
            self.db_session.refresh(new_course)

            # Add a resource for the new course
            resource = MCPResource(
                uri=f"course://{new_course.id}",
                name=f"Course: {new_course.title}",
                description=new_course.description or "Educational course content",
                mime_type="application/json",
                resource_type=MCPResourceType.COURSE,
                metadata={
                    "course_id": new_course.id,
                    "title": new_course.title,
                    "category": new_course.category,
                    "difficulty_level": new_course.difficulty_level,
                },
                last_modified=new_course.creation_date or datetime.utcnow(),
            )
            self.add_resource(resource)

            logger.info(
                f"Successfully added new course: {new_course.title} (ID: {new_course.id})"
            )

            return {
                "status": "success",
                "course_id": new_course.id,
                "title": new_course.title,
            }

        except Exception as e:
            self.db_session.rollback()
            logger.error(f"Failed to add new course: {e}", exc_info=True)
            raise

    async def _search_courses(self, arguments: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search for courses based on criteria."""
        query = arguments.get("query", "")
        category = arguments.get("category")
        difficulty_level = arguments.get("difficulty_level")
        limit = arguments.get("limit", 10)

        try:
            # Build query
            db_query = self.db_session.query(Course)

            if query:
                db_query = db_query.filter(
                    Course.title.ilike(f"%{query}%")
                    | Course.description.ilike(f"%{query}%")
                )

            if category:
                db_query = db_query.filter(Course.category == category)

            if difficulty_level:
                db_query = db_query.filter(Course.difficulty_level == difficulty_level)

            courses = db_query.limit(limit).all()

            return [
                {
                    "id": course.id,
                    "title": course.title,
                    "description": course.description,
                    "category": course.category,
                    "difficulty_level": course.difficulty_level,
                    "duration": course.duration,
                }
                for course in courses
            ]

        except Exception as e:
            logger.error(f"Failed to search courses: {e}", exc_info=True)
            return []

    async def _manage_mlflow_model(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Manage MLflow models for course recommendations."""
        action = arguments["action"]
        model_name = arguments["model_name"]
        user_id = arguments.get("user_id")
        course_ids = arguments.get("course_ids", [])
        features = arguments.get("features", {})

        try:
            if action == "train":
                # Train the recommendation model
                await asyncio.get_event_loop().run_in_executor(
                    None, self.recommendation_model.train, self.db_session
                )
                return {
                    "status": "success",
                    "message": f"Model {model_name} trained successfully",
                    "trained_at": datetime.utcnow().isoformat(),
                }

            elif action == "predict":
                # Make predictions using the model
                if user_id:
                    recommendations = await asyncio.get_event_loop().run_in_executor(
                        None, self.recommendation_model.recommend, user_id, 10
                    )
                    return {
                        "status": "success",
                        "user_id": user_id,
                        "recommendations": recommendations,
                        "predicted_at": datetime.utcnow().isoformat(),
                    }
                else:
                    return {
                        "status": "error",
                        "message": "user_id required for predictions",
                    }

            elif action == "evaluate":
                # Evaluate model performance
                evaluation_results = await asyncio.get_event_loop().run_in_executor(
                    None, self.recommendation_model.evaluate_model, self.db_session
                )
                return {
                    "status": "success",
                    "model_name": model_name,
                    "evaluation": evaluation_results,
                    "evaluated_at": datetime.utcnow().isoformat(),
                }

            elif action == "deploy":
                # Deploy the model (load from MLflow)
                await asyncio.get_event_loop().run_in_executor(
                    None, self.recommendation_model.load_model, self.db_session
                )
                return {
                    "status": "success",
                    "model_name": model_name,
                    "message": "Model loaded from MLflow successfully",
                    "deployed_at": datetime.utcnow().isoformat(),
                }

            else:
                return {"status": "error", "message": f"Unknown action: {action}"}

        except Exception as e:
            logger.error(f"Failed to manage MLflow model: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}

# Optional: Create and register the server
def create_educational_content_server() -> EducationalContentServer:
    """
    Factory method to create and configure the Educational Content Server.
    
    Returns:
        EducationalContentServer: Configured server instance
    """
    server = EducationalContentServer()
    return server
