#!/usr/bin/env python3
"""
Error-safe startup wrapper for notification-service.
This ensures that any startup errors are logged before the container exits.
"""

import sys
import traceback
import logging
from datetime import datetime

# Configure basic logging to ensure we can capture startup errors
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("/tmp/notification-service.log", mode="a"),
    ],
)

logger = logging.getLogger("notification-service-startup")


def main():
    """Main startup function with comprehensive error handling."""
    try:
        logger.info("=== Notification Service Starting ===")
        logger.info(f"Python version: {sys.version}")
        logger.info(f"Working directory: {sys.path}")

        # Try to import and run the actual service
        logger.info("Attempting to import listener module...")

        try:
            import listener

            logger.info("Listener module imported successfully")

            # Check if listener has a main function
            if hasattr(listener, "main"):
                logger.info("Starting listener.main()...")
                listener.main()
            elif hasattr(listener, "run"):
                logger.info("Starting listener.run()...")
                listener.run()
            else:
                logger.error("No main() or run() function found in listener module")
                sys.exit(1)

        except ImportError as e:
            logger.error(f"Failed to import listener module: {e}")
            logger.error("Attempting to run main.py instead...")

            try:
                import main

                logger.info("Main module imported successfully")
                if hasattr(main, "main"):
                    main.main()
                else:
                    logger.error("No main() function found in main module")
                    sys.exit(1)
            except ImportError as e2:
                logger.error(f"Failed to import main module: {e2}")
                logger.error("No valid entry point found")
                sys.exit(1)

    except Exception as e:
        logger.error("=== CRITICAL ERROR DURING STARTUP ===")
        logger.error(f"Error: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error("Full traceback:")
        logger.error(traceback.format_exc())
        logger.error("=== END ERROR DETAILS ===")
        sys.exit(1)


if __name__ == "__main__":
    main()
