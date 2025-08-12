# Umbra Platform Environment Setup Script
#
# This script automates the creation of a virtual environment and the installation
# of all necessary dependencies for the project.
#
# Usage: Open PowerShell, navigate to the project root, and run:
# .\setup.ps1

# --- Configuration ---
$VenvName = ".venv"
$RequirementsFile = "requirements.txt"
$PythonExecutable = "python.exe" # Assumes python.exe is in the system PATH

# --- Main Script ---

# Function for colored output
function Write-Host-Color($Message, $Color) {
    Write-Host $Message -ForegroundColor $Color
}

Write-Host-Color "--- Starting Umbra Platform Environment Setup ---" "Cyan"

# 1. Check if requirements.txt exists
if (-not (Test-Path $RequirementsFile)) {
    Write-Host-Color "ERROR: '$RequirementsFile' not found. Cannot proceed." "Red"
    exit 1
}

# 2. Create a Python virtual environment
if (Test-Path $VenvName) {
    Write-Host-Color "Found existing virtual environment. Removing it to ensure a clean setup..." "Yellow"
    Remove-Item -Recurse -Force $VenvName
}

Write-Host-Color "Creating a new Python virtual environment in './$VenvName'..." "Yellow"
& $PythonExecutable -m venv $VenvName
if ($LASTEXITCODE -ne 0) {
    Write-Host-Color "ERROR: Failed to create virtual environment." "Red"
    exit 1
}
Write-Host-Color "Virtual environment created successfully." "Green"

# 3. Install dependencies into the virtual environment
Write-Host-Color "Installing dependencies from '$RequirementsFile'... (This may take several minutes)" "Yellow"
$PipPath = Join-Path -Path ".\$VenvName" -ChildPath "Scripts\pip.exe"

# Upgrade pip first
& $PipPath install --upgrade pip

# Install requirements
& $PipPath install -r $RequirementsFile

if ($LASTEXITCODE -ne 0) {
    Write-Host-Color "ERROR: Failed to install dependencies." "Red"
    Write-Host-Color "Please check the output above for errors." "Red"
    exit 1
}

Write-Host-Color "--- Environment Setup Complete! ---" "Cyan"
Write-Host-Color "To activate the environment, run:" "White"
Write-Host-Color ".\$VenvName\Scripts\Activate.ps1" "White"
