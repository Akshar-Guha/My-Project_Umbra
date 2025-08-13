"""
Assessment MCP Server for Umbra Educational Platform
Manages quizzes, assessments, and AI-powered content generation.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from src.mcp.base_server import BaseMCPServer, MCPResource, MCPTool, MCPResourceType
from src.data_engineering.db_utils import get_db
from src.services.llm_service import LLMService
from src.api.v1.schemas import LLMQuery
import logging

logger = logging.getLogger(__name__)


class AssessmentServer(BaseMCPServer):
    """
    MCP server for assessment and quiz management.
    Provides AI-powered quiz generation and assessment tools.
    """

    def __init__(self):
        super().__init__("assessment", "1.0.0")
        self.db_session: Optional[Session] = None
        self.llm_service: Optional[LLMService] = None

    async def _load_resources(self) -> None:
        """Load assessment resources."""
        try:
            # Get database session
            db_gen = get_db()
            self.db_session = next(db_gen)

            # Initialize LLM service
            self.llm_service = LLMService()

            # Load assessment resources
            await self._load_quiz_resources()
            await self._load_assessment_templates()

        except Exception as e:
            logger.error(f"Failed to load assessment resources: {e}", exc_info=True)
            raise

    async def _load_quiz_resources(self) -> None:
        """Load quiz and assessment resources."""
        try:
            # Dynamic quiz generation resource
            quiz_resource = MCPResource(
                uri="assessment://quiz/generator",
                name="AI Quiz Generator",
                description="AI-powered quiz generation for any course content",
                mime_type="application/json",
                resource_type=MCPResourceType.ASSESSMENT,
                metadata={"assessment_type": "quiz_generation", "ai_powered": True},
                last_modified=datetime.utcnow(),
            )
            self.add_resource(quiz_resource)

            logger.info("Loaded quiz generation resources")

        except Exception as e:
            logger.error(f"Failed to load quiz resources: {e}", exc_info=True)

    async def _load_assessment_templates(self) -> None:
        """Load assessment template resources."""
        try:
            templates = [
                {
                    "uri": "assessment://template/multiple_choice",
                    "name": "Multiple Choice Assessment",
                    "description": "Standard multiple choice question template",
                },
                {
                    "uri": "assessment://template/coding_challenge",
                    "name": "Coding Challenge Assessment",
                    "description": "Programming exercise template",
                },
                {
                    "uri": "assessment://template/essay",
                    "name": "Essay Assessment",
                    "description": "Long-form written response template",
                },
            ]

            for template in templates:
                resource = MCPResource(
                    uri=template["uri"],
                    name=template["name"],
                    description=template["description"],
                    mime_type="application/json",
                    resource_type=MCPResourceType.ASSESSMENT,
                    metadata={
                        "assessment_type": "template",
                        "template_name": template["name"],
                    },
                    last_modified=datetime.utcnow(),
                )
                self.add_resource(resource)

            logger.info(f"Loaded {len(templates)} assessment templates")

        except Exception as e:
            logger.error(f"Failed to load assessment templates: {e}", exc_info=True)

    async def _register_tools(self) -> None:
        """Register assessment tools."""

        # AI quiz generation tool
        quiz_tool = MCPTool(
            name="generate_quiz",
            description="Generate AI-powered quiz questions for course content",
            input_schema={
                "type": "object",
                "properties": {
                    "course_content": {
                        "type": "string",
                        "description": "Course content to generate quiz from",
                    },
                    "question_count": {
                        "type": "integer",
                        "default": 5,
                        "minimum": 1,
                        "maximum": 20,
                    },
                    "difficulty": {
                        "type": "string",
                        "enum": ["easy", "medium", "hard"],
                        "default": "medium",
                    },
                    "question_types": {
                        "type": "array",
                        "items": {"type": "string"},
                        "default": ["multiple_choice"],
                    },
                },
                "required": ["course_content"],
            },
        )
        self.add_tool(quiz_tool)

        # Assessment evaluation tool
        eval_tool = MCPTool(
            name="evaluate_assessment",
            description="Evaluate user responses to assessment questions",
            input_schema={
                "type": "object",
                "properties": {
                    "questions": {
                        "type": "array",
                        "description": "Assessment questions",
                    },
                    "user_responses": {
                        "type": "array",
                        "description": "User's responses",
                    },
                    "provide_feedback": {"type": "boolean", "default": True},
                },
                "required": ["questions", "user_responses"],
            },
        )
        self.add_tool(eval_tool)

    async def _fetch_resource_content(self, uri: str) -> Any:
        """Fetch assessment resource content."""
        try:
            if uri == "assessment://quiz/generator":
                return {
                    "generator_info": {
                        "name": "AI Quiz Generator",
                        "capabilities": [
                            "multiple_choice",
                            "true_false",
                            "short_answer",
                        ],
                        "max_questions": 20,
                        "supported_difficulties": ["easy", "medium", "hard"],
                    }
                }
            elif uri.startswith("assessment://template/"):
                template_type = uri.split("/")[-1]
                return await self._get_assessment_template(template_type)

            return None

        except Exception as e:
            logger.error(
                f"Failed to fetch assessment content for {uri}: {e}", exc_info=True
            )
            return None

    async def _execute_tool_implementation(
        self, name: str, arguments: Dict[str, Any]
    ) -> Any:
        """Execute assessment tool implementations."""
        try:
            if name == "generate_quiz":
                return await self._generate_quiz(arguments)
            elif name == "evaluate_assessment":
                return await self._evaluate_assessment(arguments)
            else:
                raise ValueError(f"Unknown tool: {name}")

        except Exception as e:
            logger.error(
                f"Assessment tool execution failed for {name}: {e}", exc_info=True
            )
            raise

    async def _generate_quiz(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Generate AI-powered quiz questions."""
        course_content = arguments["course_content"]
        question_count = arguments.get("question_count", 5)
        difficulty = arguments.get("difficulty", "medium")
        question_types = arguments.get("question_types", ["multiple_choice"])

        try:
            # Create LLM query for quiz generation
            quiz_prompt = f"""
            Generate {question_count} {difficulty} difficulty quiz questions based on the following course content:
            
            {course_content}
            
            Requirements:
            - Question types: {', '.join(question_types)}
            - Difficulty level: {difficulty}
            - Include correct answers and explanations
            - Format as JSON with questions array
            
            Each question should have:
            - question: the question text
            - type: question type (multiple_choice, true_false, short_answer)
            - options: array of options (for multiple choice)
            - correct_answer: the correct answer
            - explanation: brief explanation of the correct answer
            """

            llm_query = LLMQuery(
                messages=[{"role": "user", "content": quiz_prompt}],
                context_type="quiz_generation",
                user_id=None,
            )

            # Generate quiz using LLM
            response = await self.llm_service.generate_content(llm_query)

            return {
                "quiz_id": f"quiz_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                "course_content_length": len(course_content),
                "question_count": question_count,
                "difficulty": difficulty,
                "generated_content": response.generated_content,
                "generated_at": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            logger.error(f"Failed to generate quiz: {e}", exc_info=True)
            raise

    async def _evaluate_assessment(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate user responses to assessment questions."""
        questions = arguments["questions"]
        user_responses = arguments["user_responses"]
        provide_feedback = arguments.get("provide_feedback", True)

        try:
            if len(questions) != len(user_responses):
                raise ValueError("Number of questions and responses must match")

            evaluation_results = []
            total_score = 0

            for i, (question, response) in enumerate(zip(questions, user_responses)):
                # Simple evaluation logic (can be enhanced with AI)
                correct = False
                if question.get("type") == "multiple_choice":
                    correct = (
                        response.lower() == question.get("correct_answer", "").lower()
                    )
                elif question.get("type") == "true_false":
                    correct = (
                        response.lower() == question.get("correct_answer", "").lower()
                    )
                else:  # short_answer or other types
                    # Use AI for evaluation of open-ended questions
                    if provide_feedback:
                        correct = await self._evaluate_open_response(question, response)
                    else:
                        correct = False  # Requires manual grading

                score = 1 if correct else 0
                total_score += score

                result = {
                    "question_number": i + 1,
                    "user_response": response,
                    "correct": correct,
                    "score": score,
                }

                if provide_feedback:
                    result["correct_answer"] = question.get("correct_answer")
                    result["explanation"] = question.get("explanation")

                evaluation_results.append(result)

            percentage_score = (total_score / len(questions)) * 100

            return {
                "assessment_results": {
                    "total_questions": len(questions),
                    "correct_answers": total_score,
                    "percentage_score": round(percentage_score, 2),
                    "grade": self._calculate_grade(percentage_score),
                    "detailed_results": evaluation_results,
                },
                "evaluated_at": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            logger.error(f"Failed to evaluate assessment: {e}", exc_info=True)
            raise

    async def _evaluate_open_response(
        self, question: Dict[str, Any], response: str
    ) -> bool:
        """Use AI to evaluate open-ended responses."""
        try:
            evaluation_prompt = f"""
            Evaluate if the following response correctly answers the question:
            
            Question: {question.get('question', '')}
            Correct Answer: {question.get('correct_answer', '')}
            User Response: {response}
            
            Respond with only 'CORRECT' or 'INCORRECT' based on whether the user's response demonstrates understanding of the correct answer.
            """

            llm_query = LLMQuery(
                messages=[{"role": "user", "content": evaluation_prompt}],
                context_type="assessment_evaluation",
                user_id=None,
            )

            ai_response = await self.llm_service.generate_content(llm_query)
            return "CORRECT" in ai_response.generated_content.upper()

        except Exception as e:
            logger.error(f"Failed to evaluate open response: {e}", exc_info=True)
            return False

    def _calculate_grade(self, percentage: float) -> str:
        """Calculate letter grade from percentage."""
        if percentage >= 90:
            return "A"
        elif percentage >= 80:
            return "B"
        elif percentage >= 70:
            return "C"
        elif percentage >= 60:
            return "D"
        else:
            return "F"

    async def _get_assessment_template(self, template_type: str) -> Dict[str, Any]:
        """Get assessment template content."""
        templates = {
            "multiple_choice": {
                "template": {
                    "question": "Sample question text",
                    "type": "multiple_choice",
                    "options": ["Option A", "Option B", "Option C", "Option D"],
                    "correct_answer": "Option A",
                    "explanation": "Explanation of correct answer",
                }
            },
            "coding_challenge": {
                "template": {
                    "question": "Write a function that...",
                    "type": "coding_challenge",
                    "language": "python",
                    "starter_code": "def solution():\n    pass",
                    "test_cases": [],
                    "explanation": "Expected solution approach",
                }
            },
            "essay": {
                "template": {
                    "question": "Discuss the following topic...",
                    "type": "essay",
                    "min_words": 200,
                    "max_words": 500,
                    "rubric": ["Content", "Organization", "Grammar"],
                    "explanation": "Grading criteria",
                }
            },
        }

        return templates.get(template_type, {"error": "Template not found"})
