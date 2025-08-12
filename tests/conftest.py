import sys
import os

# Add the project root directory to the Python path
# This ensures that the 'src' module can be found by pytest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
