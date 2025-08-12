"""
MCP (Mission Control Platform) API endpoints for Umbra Educational Platform
Provides direct access to MCP server tools and resources.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Any, Dict, List
from pydantic import BaseModel
import logging

from src.mcp.base_server import mcp_manager
from src.api.v1.security import get_current_user
from src.api.v1.schemas import User
from src.utils.logging_utils import log_api_request

logger = logging.getLogger(__name__)

router = APIRouter()


class MCPToolRequest(BaseModel):
    """Request model for MCP tool execution."""

    server_name: str
    tool_name: str
    arguments: Dict[str, Any]


class MCPToolResponse(BaseModel):
    """Response model for MCP tool execution."""

    success: bool
    result: Any
    error: str = None


class MCPResourceResponse(BaseModel):
    """Response model for MCP resources."""

    uri: str
    name: str
    description: str
    mime_type: str
    resource_type: str
    metadata: Dict[str, Any]
    last_modified: str


@router.get(
    "/servers",
    summary="List available MCP servers",
    response_model=List[str],
    tags=["MCP"],
)
@log_api_request
async def list_mcp_servers(current_user: User = Depends(get_current_user)):
    """
    List all available MCP servers.

    Returns a list of server names that can be used for tool execution.
    """
    try:
        servers = list(mcp_manager.servers.keys())
        logger.info(
            f"Listed {len(servers)} MCP servers for user "
            f"{current_user.user_identifier}"
        )
        return servers
    except Exception as e:
        logger.error(f"Error listing MCP servers: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list MCP servers",
        )


@router.get(
    "/servers/{server_name}/tools",
    summary="List tools for a specific MCP server",
    response_model=List[Dict[str, Any]],
    tags=["MCP"],
)
@log_api_request
async def list_server_tools(
    server_name: str, current_user: User = Depends(get_current_user)
):
    """
    List all available tools for a specific MCP server.

    - **server_name**: Name of the MCP server
      (e.g., 'assessment', 'educational_content')
    """
    try:
        if server_name not in mcp_manager.servers:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"MCP server '{server_name}' not found",
            )

        server = mcp_manager.servers[server_name]
        tools = [tool.to_dict() for tool in server.tools.values()]

        logger.info(
            f"Listed {len(tools)} tools for server '{server_name}' "
            f"for user {current_user.user_identifier}"
        )
        return tools
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"Error listing tools for server '{server_name}': {e}", exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tools for server '{server_name}'",
        )


@router.get(
    "/servers/{server_name}/resources",
    summary="List resources for a specific MCP server",
    response_model=List[MCPResourceResponse],
    tags=["MCP"],
)
@log_api_request
async def list_server_resources(
    server_name: str, current_user: User = Depends(get_current_user)
):
    """
    List all available resources for a specific MCP server.

    - **server_name**: Name of the MCP server
      (e.g., 'assessment', 'educational_content')
    """
    try:
        if server_name not in mcp_manager.servers:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"MCP server '{server_name}' not found",
            )

        server = mcp_manager.servers[server_name]
        resources = [
            MCPResourceResponse(
                uri=resource.uri,
                name=resource.name,
                description=resource.description,
                mime_type=resource.mime_type,
                resource_type=resource.resource_type.value,
                metadata=resource.metadata,
                last_modified=resource.last_modified.isoformat(),
            )
            for resource in server.resources.values()
        ]

        logger.info(
            f"Listed {len(resources)} resources for server '{server_name}' "
            f"for user {current_user.user_identifier}"
        )
        return resources
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"Error listing resources for server '{server_name}': {e}", exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list resources for server '{server_name}'",
        )


@router.post(
    "/execute",
    summary="Execute an MCP tool",
    response_model=MCPToolResponse,
    tags=["MCP"],
)
@log_api_request
async def execute_mcp_tool(
    request: MCPToolRequest, current_user: User = Depends(get_current_user)
):
    """
    Execute a tool on a specific MCP server.

    - **server_name**: Name of the MCP server
      (e.g., 'assessment', 'educational_content')
    - **tool_name**: Name of the tool to execute
      (e.g., 'generate_quiz', 'evaluate_assessment')
    - **arguments**: Dictionary of arguments to pass to the tool
    """
    try:
        logger.info(
            f"Executing MCP tool '{request.tool_name}' on server "
            f"'{request.server_name}' for user {current_user.user_identifier}"
        )

        result = await mcp_manager.execute_tool(
            server_name=request.server_name,
            tool_name=request.tool_name,
            arguments=request.arguments,
        )

        logger.info(
            f"Successfully executed MCP tool '{request.tool_name}' "
            f"on server '{request.server_name}'"
        )
        return MCPToolResponse(success=True, result=result)

    except ValueError as e:
        logger.warning(f"Invalid request for MCP tool execution: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(
            f"Error executing MCP tool '{request.tool_name}' on server "
            f"'{request.server_name}': {e}",
            exc_info=True,
        )
        return MCPToolResponse(success=False, result=None, error=str(e))


# Convenience endpoints for common MCP operations


@router.post(
    "/assessment/generate-quiz",
    summary="Generate a quiz using AI",
    response_model=MCPToolResponse,
    tags=["MCP", "Assessment"],
)
@log_api_request
async def generate_quiz(
    course_content: str,
    question_count: int = 5,
    difficulty: str = "medium",
    question_types: List[str] = ["multiple_choice"],
    current_user: User = Depends(get_current_user),
):
    """
    Generate an AI-powered quiz for course content.

    - **course_content**: The course content to generate quiz questions from
    - **question_count**: Number of questions to generate (1-20, default: 5)
    - **difficulty**: Difficulty level (easy, medium, hard, default: medium)
    - **question_types**: Types of questions to generate
      (default: multiple_choice)
    """
    try:
        arguments = {
            "course_content": course_content,
            "question_count": question_count,
            "difficulty": difficulty,
            "question_types": question_types,
        }

        result = await mcp_manager.execute_tool(
            server_name="assessment", tool_name="generate_quiz", arguments=arguments
        )

        logger.info(
            f"Generated quiz with {question_count} questions for user "
            f"{current_user.user_identifier}"
        )
        return MCPToolResponse(success=True, result=result)

    except Exception as e:
        logger.error(f"Error generating quiz: {e}", exc_info=True)
        return MCPToolResponse(success=False, result=None, error=str(e))


@router.post(
    "/assessment/evaluate",
    summary="Evaluate assessment responses",
    response_model=MCPToolResponse,
    tags=["MCP", "Assessment"],
)
@log_api_request
async def evaluate_assessment(
    questions: List[Dict[str, Any]],
    responses: List[Dict[str, Any]],
    current_user: User = Depends(get_current_user),
):
    """
    Evaluate user responses to assessment questions.

    - **questions**: List of assessment questions
    - **responses**: List of user responses to evaluate
    """
    try:
        arguments = {"questions": questions, "responses": responses}

        result = await mcp_manager.execute_tool(
            server_name="assessment",
            tool_name="evaluate_assessment",
            arguments=arguments,
        )

        logger.info(
            f"Evaluated assessment responses for user "
            f"{current_user.user_identifier}"
        )
        return MCPToolResponse(success=True, result=result)

    except Exception as e:
        logger.error(f"Error evaluating assessment: {e}", exc_info=True)
        return MCPToolResponse(success=False, result=None, error=str(e))
