"""
Enhanced MCP (Model Context Protocol) Base Server Implementation

Provides a robust, scalable foundation for educational platform servers.
"""

import asyncio
import json
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum
import jsonschema
import time
import uuid

# Enhanced logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MCPResourceType(Enum):
    """Enhanced resource types for the educational platform."""
    COURSE = "course"
    USER_PROGRESS = "user_progress"
    ASSESSMENT = "assessment"
    RECOMMENDATION = "recommendation"
    ANALYTICS = "analytics"
    LEARNING_PATH = "learning_path"

class MCPToolExecutionError(Exception):
    """Custom exception for MCP tool execution errors."""
    def __init__(self, tool_name: str, server_name: str, original_error: Exception):
        self.tool_name = tool_name
        self.server_name = server_name
        self.original_error = original_error
        super().__init__(f"Error executing tool {tool_name} on server {server_name}: {original_error}")

@dataclass
class MCPResource:
    """Enhanced resource representation with versioning and metadata."""
    uri: str
    name: str
    description: str
    mime_type: str
    resource_type: MCPResourceType
    metadata: Dict[str, Any]
    last_modified: datetime
    version: str = str(uuid.uuid4())  # Add versioning
    tags: List[str] = None
    dependencies: List[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert resource to dictionary with enhanced serialization."""
        base_dict = asdict(self)
        base_dict['last_modified'] = self.last_modified.isoformat()
        base_dict['resource_type'] = self.resource_type.value
        return base_dict

@dataclass
class MCPTool:
    """Enhanced tool representation with input validation."""
    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Optional[Dict[str, Any]] = None

    def validate_input(self, arguments: Dict[str, Any]) -> None:
        """
        Validate input arguments against the defined JSON schema.
        
        Args:
            arguments (Dict[str, Any]): Input arguments to validate
        
        Raises:
            jsonschema.ValidationError: If input does not match schema
        """
        try:
            jsonschema.validate(instance=arguments, schema=self.input_schema)
        except jsonschema.ValidationError as e:
            raise ValueError(f"Invalid input for tool {self.name}: {e}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert tool to dictionary format."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
            "output_schema": self.output_schema
        }

class BaseMCPServer(ABC):
    """
    Enhanced base class for MCP servers with advanced management capabilities.
    """

    def __init__(self, name: str, version: str = "1.0.0"):
        self.name = name
        self.version = version
        self.resources: Dict[str, MCPResource] = {}
        self.tools: Dict[str, MCPTool] = {}
        self.logger = logging.getLogger(f"{__name__}.{name}")
        
        # Performance tracking
        self.performance_metrics = {
            "tool_executions": {},
            "resource_loads": {}
        }

    async def initialize(self) -> Dict[str, Any]:
        """
        Enhanced initialization with detailed tracking and error handling.
        
        Returns:
            Dict[str, Any]: Initialization details and performance metrics
        """
        start_time = time.time()
        self.logger.info(f"Initializing MCP server: {self.name} v{self.version}")
        
        try:
            await self._load_resources()
            await self._register_tools()
            
            end_time = time.time()
            initialization_time = end_time - start_time
            
            return {
                "status": "success",
                "server_name": self.name,
                "version": self.version,
                "resources_count": len(self.resources),
                "tools_count": len(self.tools),
                "initialization_time": initialization_time,
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            self.logger.error(f"Initialization failed for {self.name}: {e}", exc_info=True)
            raise

    @abstractmethod
    async def _load_resources(self) -> None:
        """Load available resources. Must be implemented by subclasses."""
        pass

    @abstractmethod
    async def _register_tools(self) -> None:
        """Register available tools. Must be implemented by subclasses."""
        pass

    def add_resource(self, resource: MCPResource) -> None:
        """
        Add a resource with performance tracking and validation.
        
        Args:
            resource (MCPResource): Resource to add
        """
        start_time = time.time()
        self.resources[resource.uri] = resource
        end_time = time.time()
        
        self.performance_metrics['resource_loads'][resource.uri] = {
            'timestamp': datetime.utcnow().isoformat(),
            'load_time': end_time - start_time
        }
        
        self.logger.debug(f"Added resource: {resource.uri}")

    def add_tool(self, tool: MCPTool) -> None:
        """
        Add a tool with validation.
        
        Args:
            tool (MCPTool): Tool to add
        """
        self.tools[tool.name] = tool
        self.logger.debug(f"Added tool: {tool.name}")

    async def execute_tool(
        self, 
        tool_name: str, 
        arguments: Dict[str, Any]
    ) -> Any:
        """
        Execute a tool with comprehensive validation and error handling.
        
        Args:
            tool_name (str): Name of the tool to execute
            arguments (Dict[str, Any]): Arguments for the tool
        
        Returns:
            Any: Result of the tool execution
        
        Raises:
            ValueError: If tool is not found or arguments are invalid
            MCPToolExecutionError: If tool execution fails
        """
        start_time = time.time()
        
        # Validate tool existence
        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not found in server '{self.name}'")
        
        tool = self.tools[tool_name]
        
        try:
            # Validate input arguments
            tool.validate_input(arguments)
            
            # Execute tool implementation
            result = await self._execute_tool_implementation(tool_name, arguments)
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            # Track performance metrics
            self.performance_metrics['tool_executions'][tool_name] = {
                'last_execution': datetime.utcnow().isoformat(),
                'execution_time': execution_time
            }
            
            return result
        
        except jsonschema.ValidationError as ve:
            self.logger.error(f"Input validation failed for tool {tool_name}: {ve}")
            raise ValueError(f"Invalid input for tool {tool_name}: {ve}")
        
        except Exception as e:
            self.logger.error(f"Tool execution failed: {e}", exc_info=True)
            raise MCPToolExecutionError(tool_name, self.name, e)

    @abstractmethod
    async def _execute_tool_implementation(
        self, 
        name: str, 
        arguments: Dict[str, Any]
    ) -> Any:
        """
        Abstract method to implement tool-specific execution logic.
        
        Args:
            name (str): Name of the tool
            arguments (Dict[str, Any]): Tool arguments
        
        Returns:
            Any: Result of tool execution
        """
        pass

    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Retrieve performance metrics for the server.
        
        Returns:
            Dict[str, Any]: Performance metrics
        """
        return {
            "server_name": self.name,
            "resources": len(self.resources),
            "tools": len(self.tools),
            "tool_executions": self.performance_metrics['tool_executions'],
            "resource_loads": self.performance_metrics['resource_loads']
        }

class MCPServerManager:
    """
    Enhanced server manager with advanced registration and initialization.
    """

    def __init__(self):
        self.servers: Dict[str, BaseMCPServer] = {}
        self.logger = logging.getLogger(__name__)

    def register_server(self, server: BaseMCPServer) -> None:
        """
        Register an MCP server with validation.
        
        Args:
            server (BaseMCPServer): Server to register
        
        Raises:
            ValueError: If a server with the same name already exists
        """
        if server.name in self.servers:
            raise ValueError(f"Server '{server.name}' already registered")
        
        self.servers[server.name] = server
        self.logger.info(f"Registered MCP server: {server.name}")

    async def initialize_all(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize all registered servers with comprehensive tracking.
        
        Returns:
            Dict[str, Dict[str, Any]]: Initialization results for each server
        """
        initialization_results = {}
        
        for name, server in self.servers.items():
            try:
                result = await server.initialize()
                initialization_results[name] = result
            except Exception as e:
                self.logger.error(f"Failed to initialize server {name}: {e}")
                initialization_results[name] = {
                    "status": "failed",
                    "error": str(e)
                }
        
        return initialization_results

    async def execute_tool(
        self, 
        server_name: str, 
        tool_name: str, 
        arguments: Dict[str, Any]
    ) -> Any:
        """
        Execute a tool on a specific server.
        
        Args:
            server_name (str): Name of the server
            tool_name (str): Name of the tool
            arguments (Dict[str, Any]): Tool arguments
        
        Returns:
            Any: Result of tool execution
        
        Raises:
            ValueError: If server or tool is not found
        """
        if server_name not in self.servers:
            raise ValueError(f"Server '{server_name}' not found")
        
        server = self.servers[server_name]
        return await server.execute_tool(tool_name, arguments)

    def get_all_performance_metrics(self) -> Dict[str, Dict[str, Any]]:
        """
        Retrieve performance metrics for all servers.
        
        Returns:
            Dict[str, Dict[str, Any]]: Performance metrics for each server
        """
        return {
            name: server.get_performance_metrics()
            for name, server in self.servers.items()
        }

# Global MCP manager instance
mcp_manager = MCPServerManager()
