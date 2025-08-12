# VS Code Workspace Setup for Umbra Microservices

This document provides a corrected VS Code Workspace (`.code-workspace`) configuration tailored for our Docker-based microservices architecture.

## Why the Old Configuration Was Incorrect

The previous configuration was designed for a single, monolithic application. Our project uses a microservices pattern, where each service is a separate application running in its own Docker container. This new configuration is built around Docker Compose, which is the correct way to manage, run, and debug our platform.

## How to Use This File

1.  Create a new file in the root of the project named `umbra-platform.code-workspace`.
2.  Copy the JSON content below and paste it into that file.
3.  Close your current VS Code window and open the `umbra-platform.code-workspace` file instead (`File > Open Workspace from File...`).
4.  You will now have access to all the tasks and debug configurations defined here.

---

## Corrected `umbra-platform.code-workspace` Content

```json
{
  "folders": [
    {
      "name": "🏠 Umbra Platform (Root)",
      "path": "."
    }
  ],
  "settings": {
    "python.defaultInterpreterPath": "./venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "files.associations": {
      "*.py": "python",
      "*.yml": "yaml",
      "Dockerfile*": "dockerfile",
      "*.env*": "dotenv"
    },
    "editor.formatOnSave": true
  },
  "extensions": [
    "ms-python.python",
    "ms-python.flake8",
    "ms-python.black-formatter",
    "ms-vscode.docker",
    "redhat.vscode-yaml"
  ],
  "tasks": [
    {
      "label": "🚀 Platform: Start All Services",
      "type": "shell",
      "command": "docker-compose up -d --build",
      "group": {
        "kind": "build",
        "isDefault": true
      },
      "problemMatcher": []
    },
    {
      "label": "🛑 Platform: Stop All Services",
      "type": "shell",
      "command": "docker-compose down",
      "group": "build"
    },
    {
      "label": "🧪 Platform: Run Integration Tests",
      "type": "shell",
      "command": "python test_api_gateway.py",
      "problemMatcher": []
    },
    {
      "label": "📜 Logs: API Gateway",
      "type": "shell",
      "command": "docker-compose logs -f api-gateway"
    },
    {
      "label": "📜 Logs: User Service",
      "type": "shell",
      "command": "docker-compose logs -f user-service"
    }
  ],
  "launch": [
    {
      "name": "🐛 Python: Debug API Gateway (Docker)",
      "type": "python",
      "request": "attach",
      "port": 5678,
      "host": "localhost",
      "pathMappings": [
        {
          "localRoot": "${workspaceFolder}/microservices/api-gateway",
          "remoteRoot": "/app"
        }
      ],
      "preLaunchTask": "🚀 Platform: Start All Services"
    }
  ]
}
```

---

## ⚠️ **Important Note on Debugging**

To enable debugging for a microservice (like the `API Gateway` example above), you need to make two small changes:

1.  **Install `debugpy`:** Add `debugpy` to the service's `requirements.txt` file.

2.  **Modify `docker-compose.yml`:**
    *   **Expose the debug port:** Add `"5678:5678"` to the `ports` section of the service.
    *   **Change the command:** Modify the `command` to start the application with the debugger attached.

    **Example for `api-gateway` in `docker-compose.yml`:**
    ```yaml
    services:
      api-gateway:
        # ... other settings
        ports:
          - "8000:8000"
          - "5678:5678"  # <-- Expose debug port
        command: ["python", "-m", "debugpy", "--listen", "0.0.0.0:5678", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"] # <-- Command to start with debugger
    ```
