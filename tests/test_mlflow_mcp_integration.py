"""
Test MLflow MCP integration in the Educational Content Server.
Validates that MLflow model management works correctly through MCP tools.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from src.mcp.educational_content_server import EducationalContentServer


class TestMLflowMCPIntegration:
    """Test MLflow integration through MCP tools."""

    @pytest.fixture
    async def mcp_server(self):
        """Create a test MCP server instance with patched resource loading."""
        # Patch the logging setup to prevent the ValueError
        with patch("src.core.logging_config.setup_logging") as mock_logging, patch(
            "src.mcp.educational_content_server.EducationalContentServer._load_resources",
            new_callable=AsyncMock,
        ) as mock_load_resources:

            # Mock the logger
            mock_logger = Mock()
            mock_logging.return_value = mock_logger
            # Mock database session
            mock_db_session = Mock()

            # Mock recommendation model
            mock_model = Mock()
            mock_model.train = Mock()
            mock_model.recommend = Mock(
                return_value=[
                    {"course_id": 1, "title": "Python Basics", "score": 0.95},
                    {"course_id": 2, "title": "Data Science", "score": 0.87},
                ]
            )
            mock_model.evaluate_model = Mock(
                return_value={"accuracy": 0.85, "precision": 0.82, "recall": 0.88}
            )
            mock_model.load_model = Mock()

            # Create server instance
            server = EducationalContentServer()
            server.db_session = mock_db_session
            server.recommendation_model = mock_model

            # Initialize the server. _load_resources is patched and won't run.
            # _register_tools will run, which is what we want.
            await server.initialize()
            yield server

    @pytest.mark.asyncio
    async def test_mlflow_train_action(self, mcp_server):
        """Test MLflow model training through MCP tool."""
        arguments = {"action": "train", "model_name": "CourseRecommendationModel"}

        result = await mcp_server._manage_mlflow_model(arguments)

        assert result["status"] == "success"
        assert "trained successfully" in result["message"]
        assert "trained_at" in result
        mcp_server.recommendation_model.train.assert_called_once()

    @pytest.mark.asyncio
    async def test_mlflow_predict_action(self, mcp_server):
        """Test MLflow model prediction through MCP tool."""
        arguments = {
            "action": "predict",
            "model_name": "CourseRecommendationModel",
            "user_id": 123,
        }

        result = await mcp_server._manage_mlflow_model(arguments)

        assert result["status"] == "success"
        assert result["user_id"] == 123
        assert "recommendations" in result
        assert len(result["recommendations"]) == 2
        assert result["recommendations"][0]["title"] == "Python Basics"
        mcp_server.recommendation_model.recommend.assert_called_once()

    @pytest.mark.asyncio
    async def test_mlflow_predict_without_user_id(self, mcp_server):
        """Test MLflow prediction fails without user_id."""
        arguments = {"action": "predict", "model_name": "CourseRecommendationModel"}

        result = await mcp_server._manage_mlflow_model(arguments)

        assert result["status"] == "error"
        assert "user_id required" in result["message"]

    @pytest.mark.asyncio
    async def test_mlflow_evaluate_action(self, mcp_server):
        """Test MLflow model evaluation through MCP tool."""
        arguments = {
            "action": "evaluate",
            "model_name": "CourseRecommendationModel",
            "course_ids": [1, 2, 3],
        }

        result = await mcp_server._manage_mlflow_model(arguments)

        assert result["status"] == "success"
        assert result["model_name"] == "CourseRecommendationModel"
        assert "evaluation" in result
        assert result["evaluation"]["accuracy"] == 0.85
        mcp_server.recommendation_model.evaluate_model.assert_called_once()

    @pytest.mark.asyncio
    async def test_mlflow_deploy_action(self, mcp_server):
        """Test MLflow model deployment through MCP tool."""
        arguments = {"action": "deploy", "model_name": "CourseRecommendationModel"}

        result = await mcp_server._manage_mlflow_model(arguments)

        assert result["status"] == "success"
        assert "loaded from MLflow successfully" in result["message"]
        assert "deployed_at" in result
        mcp_server.recommendation_model.load_model.assert_called_once()

    @pytest.mark.asyncio
    async def test_mlflow_unknown_action(self, mcp_server):
        """Test MLflow tool with unknown action."""
        arguments = {
            "action": "unknown_action",
            "model_name": "CourseRecommendationModel",
        }

        result = await mcp_server._manage_mlflow_model(arguments)

        assert result["status"] == "error"
        assert "Unknown action" in result["message"]

    @pytest.mark.asyncio
    async def test_mlflow_tool_execution_through_mcp(self, mcp_server):
        """Test MLflow tool execution through the main MCP interface."""
        arguments = {"action": "train", "model_name": "CourseRecommendationModel"}

        # Test through the main tool execution interface
        result = await mcp_server._execute_tool_implementation(
            "manage_mlflow_model", arguments
        )

        assert result["status"] == "success"
        assert "trained successfully" in result["message"]

    @pytest.mark.asyncio
    async def test_mlflow_tool_listed_in_available_tools(self, mcp_server):
        """Test that MLflow tool is properly registered."""
        tools = await mcp_server.list_tools()
        tool_names = [tool["name"] for tool in tools]

        assert "manage_mlflow_model" in tool_names

        # Find the MLflow tool and check its schema
        mlflow_tool = next(
            tool for tool in tools if tool["name"] == "manage_mlflow_model"
        )
        assert "action" in mlflow_tool["input_schema"]["properties"]
        assert "model_name" in mlflow_tool["input_schema"]["properties"]
        assert mlflow_tool["input_schema"]["properties"]["action"]["enum"] == [
            "train",
            "predict",
            "evaluate",
            "deploy",
        ]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
