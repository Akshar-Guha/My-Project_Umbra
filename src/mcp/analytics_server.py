"""
Analytics MCP Server for Umbra Educational Platform
Provides real-time analytics, performance metrics, and learning insights.
"""

import asyncio
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from src.mcp.base_server import BaseMCPServer, MCPResource, MCPTool, MCPResourceType
from src.data_engineering.db_utils import get_db
from src.data_engineering.database_models import Course, LearningProgress, User
import logging

logger = logging.getLogger(__name__)


class AnalyticsServer(BaseMCPServer):
    """
    MCP server for educational analytics and insights.
    Provides real-time learning analytics, performance metrics, and user engagement data.
    """

    def __init__(self):
        super().__init__("analytics", "1.0.0")
        self.db_session: Optional[Session] = None

    async def _load_resources(self) -> None:
        """Load analytics resources."""
        try:
            # Get database session
            db_gen = get_db()
            self.db_session = next(db_gen)

            # Load analytics resources
            await self._load_user_analytics_resources()
            await self._load_course_analytics_resources()
            await self._load_platform_analytics_resources()

        except Exception as e:
            logger.error(f"Failed to load analytics resources: {e}", exc_info=True)
            raise

    async def _load_user_analytics_resources(self) -> None:
        """Load user-specific analytics resources."""
        try:
            users = self.db_session.query(User).all()

            for user in users:
                resource = MCPResource(
                    uri=f"analytics://user/{user.id}",
                    name=f"User Analytics: {user.user_identifier}",
                    description=f"Learning analytics and performance metrics for {user.user_identifier}",
                    mime_type="application/json",
                    resource_type=MCPResourceType.ANALYTICS,
                    metadata={
                        "user_id": user.id,
                        "user_identifier": user.user_identifier,
                        "analytics_type": "user_performance",
                    },
                    last_modified=datetime.utcnow(),
                )
                self.add_resource(resource)

            logger.info(f"Loaded {len(users)} user analytics resources")

        except Exception as e:
            logger.error(f"Failed to load user analytics resources: {e}", exc_info=True)

    async def _load_course_analytics_resources(self) -> None:
        """Load course-specific analytics resources."""
        try:
            courses = self.db_session.query(Course).all()

            for course in courses:
                resource = MCPResource(
                    uri=f"analytics://course/{course.id}",
                    name=f"Course Analytics: {course.title}",
                    description=f"Engagement and completion analytics for {course.title}",
                    mime_type="application/json",
                    resource_type=MCPResourceType.ANALYTICS,
                    metadata={
                        "course_id": course.id,
                        "course_title": course.title,
                        "analytics_type": "course_performance",
                    },
                    last_modified=datetime.utcnow(),
                )
                self.add_resource(resource)

            logger.info(f"Loaded {len(courses)} course analytics resources")

        except Exception as e:
            logger.error(
                f"Failed to load course analytics resources: {e}", exc_info=True
            )

    async def _load_platform_analytics_resources(self) -> None:
        """Load platform-wide analytics resources."""
        try:
            # Platform overview analytics
            platform_resource = MCPResource(
                uri="analytics://platform/overview",
                name="Platform Analytics Overview",
                description="Overall platform performance and engagement metrics",
                mime_type="application/json",
                resource_type=MCPResourceType.ANALYTICS,
                metadata={"analytics_type": "platform_overview"},
                last_modified=datetime.utcnow(),
            )
            self.add_resource(platform_resource)

            # Learning trends analytics
            trends_resource = MCPResource(
                uri="analytics://platform/trends",
                name="Learning Trends Analytics",
                description="Learning patterns and trend analysis across the platform",
                mime_type="application/json",
                resource_type=MCPResourceType.ANALYTICS,
                metadata={"analytics_type": "learning_trends"},
                last_modified=datetime.utcnow(),
            )
            self.add_resource(trends_resource)

            logger.info("Loaded platform analytics resources")

        except Exception as e:
            logger.error(
                f"Failed to load platform analytics resources: {e}", exc_info=True
            )

    async def _register_tools(self) -> None:
        """Register analytics tools."""

        # User performance analytics tool
        user_performance_tool = MCPTool(
            name="get_user_performance",
            description="Get comprehensive performance analytics for a user",
            input_schema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "integer", "description": "User ID"},
                    "time_period": {
                        "type": "string",
                        "enum": ["week", "month", "quarter", "year"],
                        "default": "month",
                    },
                    "include_predictions": {"type": "boolean", "default": False},
                },
                "required": ["user_id"],
            },
        )
        self.add_tool(user_performance_tool)

        # Course engagement analytics tool
        course_analytics_tool = MCPTool(
            name="get_course_analytics",
            description="Get engagement and completion analytics for a course",
            input_schema={
                "type": "object",
                "properties": {
                    "course_id": {"type": "integer", "description": "Course ID"},
                    "time_period": {
                        "type": "string",
                        "enum": ["week", "month", "quarter", "year"],
                        "default": "month",
                    },
                },
                "required": ["course_id"],
            },
        )
        self.add_tool(course_analytics_tool)

        # Platform overview tool
        platform_overview_tool = MCPTool(
            name="get_platform_overview",
            description="Get overall platform performance metrics",
            input_schema={
                "type": "object",
                "properties": {
                    "time_period": {
                        "type": "string",
                        "enum": ["week", "month", "quarter", "year"],
                        "default": "month",
                    }
                },
            },
        )
        self.add_tool(platform_overview_tool)

        # Learning trends analysis tool
        trends_tool = MCPTool(
            name="analyze_learning_trends",
            description="Analyze learning patterns and trends",
            input_schema={
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Course category to analyze",
                    },
                    "time_period": {
                        "type": "string",
                        "enum": ["week", "month", "quarter", "year"],
                        "default": "month",
                    },
                    "trend_type": {
                        "type": "string",
                        "enum": ["completion", "engagement", "difficulty"],
                        "default": "completion",
                    },
                },
            },
        )
        self.add_tool(trends_tool)

        # Personalization insights tool
        personalization_tool = MCPTool(
            name="get_personalization_insights",
            description="Get insights for improving personalization",
            input_schema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "User ID for personalized insights",
                    },
                    "recommendation_count": {"type": "integer", "default": 5},
                },
            },
        )
        self.add_tool(personalization_tool)

    async def _fetch_resource_content(self, uri: str) -> Any:
        """Fetch analytics resource content."""
        try:
            if uri.startswith("analytics://user/"):
                user_id = int(uri.split("/")[-1])
                return await self._get_user_analytics_content(user_id)

            elif uri.startswith("analytics://course/"):
                course_id = int(uri.split("/")[-1])
                return await self._get_course_analytics_content(course_id)

            elif uri == "analytics://platform/overview":
                return await self._get_platform_overview_content()

            elif uri == "analytics://platform/trends":
                return await self._get_learning_trends_content()

            return None

        except Exception as e:
            logger.error(
                f"Failed to fetch analytics content for {uri}: {e}", exc_info=True
            )
            return None

    async def _execute_tool_implementation(
        self, name: str, arguments: Dict[str, Any]
    ) -> Any:
        """Execute analytics tool implementations."""
        try:
            if name == "get_user_performance":
                return await self._get_user_performance(arguments)
            elif name == "get_course_analytics":
                return await self._get_course_analytics(arguments)
            elif name == "get_platform_overview":
                return await self._get_platform_overview(arguments)
            elif name == "analyze_learning_trends":
                return await self._analyze_learning_trends(arguments)
            elif name == "get_personalization_insights":
                return await self._get_personalization_insights(arguments)
            else:
                raise ValueError(f"Unknown tool: {name}")

        except Exception as e:
            logger.error(
                f"Analytics tool execution failed for {name}: {e}", exc_info=True
            )
            raise

    async def _get_user_analytics_content(self, user_id: int) -> Dict[str, Any]:
        """Get comprehensive user analytics content."""
        return await self._get_user_performance(
            {"user_id": user_id, "time_period": "month"}
        )

    async def _get_course_analytics_content(self, course_id: int) -> Dict[str, Any]:
        """Get course analytics content."""
        return await self._get_course_analytics(
            {"course_id": course_id, "time_period": "month"}
        )

    async def _get_platform_overview_content(self) -> Dict[str, Any]:
        """Get platform overview content."""
        return await self._get_platform_overview({"time_period": "month"})

    async def _get_learning_trends_content(self) -> Dict[str, Any]:
        """Get learning trends content."""
        return await self._analyze_learning_trends({"time_period": "month"})

    async def _get_user_performance(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Get comprehensive user performance analytics."""
        user_id = arguments["user_id"]
        time_period = arguments.get("time_period", "month")
        include_predictions = arguments.get("include_predictions", False)

        try:
            # Calculate time range
            end_date = datetime.utcnow()
            if time_period == "week":
                start_date = end_date - timedelta(weeks=1)
            elif time_period == "month":
                start_date = end_date - timedelta(days=30)
            elif time_period == "quarter":
                start_date = end_date - timedelta(days=90)
            else:  # year
                start_date = end_date - timedelta(days=365)

            # Get user information
            user = self.db_session.query(User).filter(User.id == user_id).first()
            if not user:
                raise ValueError(f"User {user_id} not found")

            # Get learning progress data
            progress_data = (
                self.db_session.query(LearningProgress)
                .filter(
                    and_(
                        LearningProgress.user_id == user_id,
                        LearningProgress.last_accessed >= start_date,
                    )
                )
                .all()
            )

            # Calculate metrics
            total_courses = len(progress_data)
            completed_courses = len(
                [p for p in progress_data if p.status == "completed"]
            )
            in_progress_courses = len(
                [p for p in progress_data if p.status == "in_progress"]
            )
            total_time_spent = sum(p.time_spent or 0 for p in progress_data)
            avg_completion = sum(
                p.completion_percentage or 0 for p in progress_data
            ) / max(1, total_courses)

            # Learning velocity (courses completed per week)
            weeks_in_period = (end_date - start_date).days / 7
            learning_velocity = completed_courses / max(1, weeks_in_period)

            # Engagement score (based on time spent and progress)
            engagement_score = min(
                100, (total_time_spent / max(1, total_courses)) / 60 * 10
            )  # Normalize to 0-100

            analytics = {
                "user_id": user_id,
                "user_identifier": user.user_identifier,
                "time_period": time_period,
                "period_start": start_date.isoformat(),
                "period_end": end_date.isoformat(),
                "metrics": {
                    "total_courses_accessed": total_courses,
                    "completed_courses": completed_courses,
                    "in_progress_courses": in_progress_courses,
                    "total_time_spent_minutes": total_time_spent,
                    "average_completion_percentage": round(avg_completion, 2),
                    "learning_velocity_per_week": round(learning_velocity, 2),
                    "engagement_score": round(engagement_score, 2),
                },
                "learning_profile": {
                    "current_skill_level": user.current_skill_level,
                    "preferred_learning_style": user.preferred_learning_style,
                    "career_field": user.career_field,
                    "learning_goals": user.learning_goals,
                },
                "generated_at": datetime.utcnow().isoformat(),
            }

            # Add predictions if requested
            if include_predictions:
                analytics["predictions"] = await self._generate_user_predictions(
                    user_id, progress_data
                )

            return analytics

        except Exception as e:
            logger.error(
                f"Failed to get user performance for {user_id}: {e}", exc_info=True
            )
            raise

    async def _get_course_analytics(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Get course engagement and completion analytics."""
        course_id = arguments["course_id"]
        time_period = arguments.get("time_period", "month")

        try:
            # Calculate time range
            end_date = datetime.utcnow()
            if time_period == "week":
                start_date = end_date - timedelta(weeks=1)
            elif time_period == "month":
                start_date = end_date - timedelta(days=30)
            elif time_period == "quarter":
                start_date = end_date - timedelta(days=90)
            else:  # year
                start_date = end_date - timedelta(days=365)

            # Get course information
            course = (
                self.db_session.query(Course).filter(Course.id == course_id).first()
            )
            if not course:
                raise ValueError(f"Course {course_id} not found")

            # Get progress data for this course
            progress_data = (
                self.db_session.query(LearningProgress)
                .filter(
                    and_(
                        LearningProgress.course_id == course_id,
                        LearningProgress.last_accessed >= start_date,
                    )
                )
                .all()
            )

            # Calculate metrics
            total_enrollments = len(progress_data)
            completed_count = len([p for p in progress_data if p.status == "completed"])
            in_progress_count = len(
                [p for p in progress_data if p.status == "in_progress"]
            )
            completion_rate = (completed_count / max(1, total_enrollments)) * 100
            avg_completion_percentage = sum(
                p.completion_percentage or 0 for p in progress_data
            ) / max(1, total_enrollments)
            avg_time_spent = sum(p.time_spent or 0 for p in progress_data) / max(
                1, total_enrollments
            )

            # Difficulty assessment based on completion rates and time
            if completion_rate > 80:
                difficulty_assessment = "Easy"
            elif completion_rate > 60:
                difficulty_assessment = "Moderate"
            elif completion_rate > 40:
                difficulty_assessment = "Challenging"
            else:
                difficulty_assessment = "Difficult"

            return {
                "course_id": course_id,
                "course_title": course.title,
                "course_category": course.category,
                "time_period": time_period,
                "period_start": start_date.isoformat(),
                "period_end": end_date.isoformat(),
                "metrics": {
                    "total_enrollments": total_enrollments,
                    "completed_enrollments": completed_count,
                    "in_progress_enrollments": in_progress_count,
                    "completion_rate_percentage": round(completion_rate, 2),
                    "average_completion_percentage": round(
                        avg_completion_percentage, 2
                    ),
                    "average_time_spent_minutes": round(avg_time_spent, 2),
                    "difficulty_assessment": difficulty_assessment,
                },
                "generated_at": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            logger.error(
                f"Failed to get course analytics for {course_id}: {e}", exc_info=True
            )
            raise

    async def _get_platform_overview(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Get overall platform performance metrics."""
        time_period = arguments.get("time_period", "month")

        try:
            # Calculate time range
            end_date = datetime.utcnow()
            if time_period == "week":
                start_date = end_date - timedelta(weeks=1)
            elif time_period == "month":
                start_date = end_date - timedelta(days=30)
            elif time_period == "quarter":
                start_date = end_date - timedelta(days=90)
            else:  # year
                start_date = end_date - timedelta(days=365)

            # Get platform-wide metrics
            total_users = self.db_session.query(User).count()
            total_courses = self.db_session.query(Course).count()

            active_users = (
                self.db_session.query(User)
                .filter(User.last_login >= start_date)
                .count()
            )

            total_progress_records = (
                self.db_session.query(LearningProgress)
                .filter(LearningProgress.last_accessed >= start_date)
                .count()
            )

            completed_courses_count = (
                self.db_session.query(LearningProgress)
                .filter(
                    and_(
                        LearningProgress.status == "completed",
                        LearningProgress.last_accessed >= start_date,
                    )
                )
                .count()
            )

            # Calculate engagement metrics
            user_engagement_rate = (active_users / max(1, total_users)) * 100
            course_completion_rate = (
                completed_courses_count / max(1, total_progress_records)
            ) * 100

            # Get category distribution
            category_stats = (
                self.db_session.query(
                    Course.category, func.count(Course.id).label("count")
                )
                .group_by(Course.category)
                .all()
            )

            return {
                "platform_overview": {
                    "time_period": time_period,
                    "period_start": start_date.isoformat(),
                    "period_end": end_date.isoformat(),
                    "user_metrics": {
                        "total_users": total_users,
                        "active_users": active_users,
                        "user_engagement_rate": round(user_engagement_rate, 2),
                    },
                    "course_metrics": {
                        "total_courses": total_courses,
                        "total_enrollments": total_progress_records,
                        "completed_courses": completed_courses_count,
                        "completion_rate": round(course_completion_rate, 2),
                    },
                    "category_distribution": [
                        {"category": cat, "count": count}
                        for cat, count in category_stats
                    ],
                },
                "generated_at": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            logger.error(f"Failed to get platform overview: {e}", exc_info=True)
            raise

    async def _analyze_learning_trends(
        self, arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze learning patterns and trends."""
        category = arguments.get("category")
        time_period = arguments.get("time_period", "month")
        trend_type = arguments.get("trend_type", "completion")

        try:
            # Calculate time range
            end_date = datetime.utcnow()
            if time_period == "week":
                start_date = end_date - timedelta(weeks=1)
                interval_days = 1  # Daily data points
            elif time_period == "month":
                start_date = end_date - timedelta(days=30)
                interval_days = 7  # Weekly data points
            elif time_period == "quarter":
                start_date = end_date - timedelta(days=90)
                interval_days = 14  # Bi-weekly data points
            else:  # year
                start_date = end_date - timedelta(days=365)
                interval_days = 30  # Monthly data points

            # Build base query
            query = self.db_session.query(LearningProgress).join(Course)

            if category:
                query = query.filter(Course.category == category)

            query = query.filter(LearningProgress.last_accessed >= start_date)

            progress_data = query.all()

            # Generate trend data points
            trend_data = []
            current_date = start_date

            while current_date <= end_date:
                next_date = current_date + timedelta(days=interval_days)

                period_data = [
                    p
                    for p in progress_data
                    if current_date <= p.last_accessed < next_date
                ]

                if trend_type == "completion":
                    value = len([p for p in period_data if p.status == "completed"])
                elif trend_type == "engagement":
                    value = len(period_data)
                else:  # difficulty
                    if period_data:
                        value = sum(
                            p.completion_percentage or 0 for p in period_data
                        ) / len(period_data)
                    else:
                        value = 0

                trend_data.append({"date": current_date.isoformat(), "value": value})

                current_date = next_date

            return {
                "trend_analysis": {
                    "category": category or "all",
                    "trend_type": trend_type,
                    "time_period": time_period,
                    "period_start": start_date.isoformat(),
                    "period_end": end_date.isoformat(),
                    "data_points": trend_data,
                    "total_records": len(progress_data),
                },
                "generated_at": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            logger.error(f"Failed to analyze learning trends: {e}", exc_info=True)
            raise

    async def _get_personalization_insights(
        self, arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get insights for improving personalization."""
        user_id = arguments.get("user_id")
        recommendation_count = arguments.get("recommendation_count", 5)

        try:
            if user_id:
                # User-specific insights
                user = self.db_session.query(User).filter(User.id == user_id).first()
                if not user:
                    raise ValueError(f"User {user_id} not found")

                # Get user's learning patterns
                user_progress = (
                    self.db_session.query(LearningProgress)
                    .filter(LearningProgress.user_id == user_id)
                    .all()
                )

                # Analyze preferences
                preferred_categories = {}
                completion_by_difficulty = {}

                for progress in user_progress:
                    course = (
                        self.db_session.query(Course)
                        .filter(Course.id == progress.course_id)
                        .first()
                    )
                    if course:
                        # Category preferences
                        if course.category not in preferred_categories:
                            preferred_categories[course.category] = []
                        preferred_categories[course.category].append(
                            progress.completion_percentage or 0
                        )

                        # Difficulty performance
                        if course.difficulty_level not in completion_by_difficulty:
                            completion_by_difficulty[course.difficulty_level] = []
                        completion_by_difficulty[course.difficulty_level].append(
                            progress.completion_percentage or 0
                        )

                # Calculate averages
                category_performance = {
                    cat: sum(scores) / len(scores)
                    for cat, scores in preferred_categories.items()
                }

                difficulty_performance = {
                    diff: sum(scores) / len(scores)
                    for diff, scores in completion_by_difficulty.items()
                }

                return {
                    "personalization_insights": {
                        "user_id": user_id,
                        "learning_profile": {
                            "current_skill_level": user.current_skill_level,
                            "preferred_learning_style": user.preferred_learning_style,
                            "career_field": user.career_field,
                        },
                        "performance_analysis": {
                            "category_performance": category_performance,
                            "difficulty_performance": difficulty_performance,
                            "total_courses_attempted": len(user_progress),
                        },
                        "recommendations": {
                            "optimal_difficulty": (
                                max(difficulty_performance.items(), key=lambda x: x[1])[
                                    0
                                ]
                                if difficulty_performance
                                else "intermediate"
                            ),
                            "preferred_categories": sorted(
                                category_performance.items(),
                                key=lambda x: x[1],
                                reverse=True,
                            )[:3],
                        },
                    },
                    "generated_at": datetime.utcnow().isoformat(),
                }
            else:
                # Platform-wide personalization insights
                return await self._get_platform_personalization_insights()

        except Exception as e:
            logger.error(f"Failed to get personalization insights: {e}", exc_info=True)
            raise

    async def _get_platform_personalization_insights(self) -> Dict[str, Any]:
        """Get platform-wide personalization insights."""
        try:
            # Analyze overall learning patterns
            all_progress = self.db_session.query(LearningProgress).join(Course).all()

            # Category popularity
            category_stats = {}
            difficulty_stats = {}

            for progress in all_progress:
                course = (
                    self.db_session.query(Course)
                    .filter(Course.id == progress.course_id)
                    .first()
                )
                if course:
                    # Category analysis
                    if course.category not in category_stats:
                        category_stats[course.category] = {
                            "count": 0,
                            "avg_completion": 0,
                            "completions": [],
                        }
                    category_stats[course.category]["count"] += 1
                    category_stats[course.category]["completions"].append(
                        progress.completion_percentage or 0
                    )

                    # Difficulty analysis
                    if course.difficulty_level not in difficulty_stats:
                        difficulty_stats[course.difficulty_level] = {
                            "count": 0,
                            "avg_completion": 0,
                            "completions": [],
                        }
                    difficulty_stats[course.difficulty_level]["count"] += 1
                    difficulty_stats[course.difficulty_level]["completions"].append(
                        progress.completion_percentage or 0
                    )

            # Calculate averages
            for category in category_stats:
                completions = category_stats[category]["completions"]
                category_stats[category]["avg_completion"] = sum(completions) / len(
                    completions
                )

            for difficulty in difficulty_stats:
                completions = difficulty_stats[difficulty]["completions"]
                difficulty_stats[difficulty]["avg_completion"] = sum(completions) / len(
                    completions
                )

            return {
                "platform_personalization_insights": {
                    "category_analysis": category_stats,
                    "difficulty_analysis": difficulty_stats,
                    "total_learning_records": len(all_progress),
                    "recommendations": {
                        "most_engaging_categories": sorted(
                            category_stats.items(),
                            key=lambda x: x[1]["avg_completion"],
                            reverse=True,
                        )[:3],
                        "optimal_difficulty_progression": sorted(
                            difficulty_stats.items(),
                            key=lambda x: x[1]["avg_completion"],
                            reverse=True,
                        ),
                    },
                },
                "generated_at": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            logger.error(
                f"Failed to get platform personalization insights: {e}", exc_info=True
            )
            raise

    async def _generate_user_predictions(
        self, user_id: int, progress_data: List
    ) -> Dict[str, Any]:
        """Generate predictive insights for user performance."""
        try:
            if not progress_data:
                return {"message": "Insufficient data for predictions"}

            # Simple prediction based on current trends
            recent_completions = [
                p.completion_percentage or 0 for p in progress_data[-5:]
            ]  # Last 5 courses
            avg_recent_completion = sum(recent_completions) / len(recent_completions)

            # Predict next course success probability
            if avg_recent_completion > 80:
                success_probability = "High (85-95%)"
                recommended_difficulty = (
                    "intermediate" if avg_recent_completion > 90 else "current"
                )
            elif avg_recent_completion > 60:
                success_probability = "Medium (65-80%)"
                recommended_difficulty = "current"
            else:
                success_probability = "Low (40-65%)"
                recommended_difficulty = "easier"

            # Estimate time to complete next course
            avg_time_per_course = sum(p.time_spent or 0 for p in progress_data) / len(
                progress_data
            )
            estimated_completion_time = f"{int(avg_time_per_course)} minutes"

            return {
                "next_course_success_probability": success_probability,
                "recommended_difficulty_adjustment": recommended_difficulty,
                "estimated_completion_time": estimated_completion_time,
                "confidence_level": "Medium" if len(progress_data) >= 3 else "Low",
            }

        except Exception as e:
            logger.error(
                f"Failed to generate predictions for user {user_id}: {e}", exc_info=True
            )
            return {"error": "Failed to generate predictions"}
