import pytest
import pytest_asyncio
from unittest.mock import MagicMock, AsyncMock

from src.data_collection.data_ingestion import (
    ingest_course_data_batch,
    validate_scraped_data,
)
from src.mcp.base_server import MCPServerManager
from src.mcp.educational_content_server import EducationalContentServer

# Mark all tests in this module as asyncio
pytestmark = pytest.mark.asyncio


@pytest.fixture
def sample_valid_course_data():
    return {
        "title": "Test Course",
        "description": "A test description.",
        "url": "https://test.com/course",
    }


@pytest.fixture
def sample_invalid_course_data():
    return {"title": "", "url": ""}  # Missing title and URL


@pytest_asyncio.fixture
async def mock_server_manager():
    """Fixture for a mocked MCPServerManager with a mocked EducationalContentServer."""
    # Mock the EducationalContentServer
    mock_content_server = MagicMock(spec=EducationalContentServer)
    # The tool execution is an async function
    mock_content_server.execute_tool = AsyncMock()

    # Mock the MCPServerManager
    server_manager = MagicMock(spec=MCPServerManager)
    server_manager.get_server.return_value = mock_content_server

    return server_manager, mock_content_server


def test_validate_scraped_data_valid(sample_valid_course_data):
    assert validate_scraped_data(sample_valid_course_data) is True


def test_validate_scraped_data_invalid(sample_invalid_course_data):
    assert validate_scraped_data(sample_invalid_course_data) is False


async def test_ingest_course_data_batch_new_course(
    mock_server_manager, sample_valid_course_data
):
    server_manager, mock_content_server = mock_server_manager

    # Simulate a successful tool execution
    mock_content_server.execute_tool.return_value = {
        "status": "success",
        "course_id": 1,
        "title": "Test Course",
    }

    await ingest_course_data_batch([sample_valid_course_data], server_manager)

    # Verify that get_server was called to get the content server
    server_manager.get_server.assert_called_once_with("educational_content")

    # Verify that execute_tool was called with the correct arguments
    mock_content_server.execute_tool.assert_awaited_once_with(
        "add_course", arguments=sample_valid_course_data
    )


async def test_ingest_course_data_batch_invalid_data_skipped(
    mock_server_manager, sample_invalid_course_data
):
    server_manager, mock_content_server = mock_server_manager

    await ingest_course_data_batch([sample_invalid_course_data], server_manager)

    # Verify that execute_tool was NOT called for invalid data
    mock_content_server.execute_tool.assert_not_awaited()


async def test_ingest_course_data_batch_mixed_data(
    mock_server_manager, sample_valid_course_data, sample_invalid_course_data
):
    server_manager, mock_content_server = mock_server_manager

    # Simulate a successful tool execution
    mock_content_server.execute_tool.return_value = {
        "status": "success",
        "course_id": 1,
        "title": "Test Course",
    }

    mixed_data = [sample_valid_course_data, sample_invalid_course_data]
    await ingest_course_data_batch(mixed_data, server_manager)

    # Verify that execute_tool was called once with the valid data
    mock_content_server.execute_tool.assert_awaited_once_with(
        "add_course", arguments=sample_valid_course_data
    )


async def test_ingest_course_data_batch_server_not_found(
    mock_server_manager, sample_valid_course_data
):
    server_manager, mock_content_server = mock_server_manager

    # Simulate the server not being found
    server_manager.get_server.return_value = None

    await ingest_course_data_batch([sample_valid_course_data], server_manager)

    # Verify execute_tool was not called
    mock_content_server.execute_tool.assert_not_awaited()
