# Copyright (c) 2024 Umbra. All rights reserved.
import asyncio
import json
from typing import List, Dict

from src.mcp.base_server import MCPServerManager
from src.mcp.educational_content_server import EducationalContentServer
from src.mcp.analytics_server import AnalyticsServer
from src.mcp.assessment_server import AssessmentServer
from src.core.logging_config import setup_logging

# Setup logging
logger = setup_logging()


def validate_scraped_data(data: dict) -> bool:
    """Basic validation for scraped data. Expand this as needed."""
    if not isinstance(data, dict):
        logger.warning("Data is not a dictionary.")
        return False
    # Example validation: check for 'title' and 'url'
    if "title" not in data or not data["title"]:
        logger.warning("Data missing 'title' or title is empty.")
        return False
    if "url" not in data or not data["url"]:
        logger.warning("Data missing 'url' or url is empty.")
        return False
    return True


async def ingest_course_data_batch(
    course_data_list: List[Dict], server_manager: MCPServerManager
) -> None:
    """Ingests a list of scraped course data using the EducationalContentServer."""

    content_server = server_manager.get_server("educational_content")
    if not content_server:
        logger.error("EducationalContentServer not found. Aborting ingestion.")
        return

    ingestion_tasks = []
    for data in course_data_list:
        if not validate_scraped_data(data):
            logger.warning(f"Skipping invalid course data: {data.get('title')}")
            continue

        # Convert price to float if it's a string
        price = data.get("price")
        if isinstance(price, str):
            try:
                price_cleaned = price.replace("$", "").replace(",", "").strip()
                data["price"] = float(price_cleaned) if price_cleaned else 0.0
            except (ValueError, TypeError):
                logger.warning(f"Could not parse price '{price}'. Setting to 0.0.")
                data["price"] = 0.0

        task = content_server.execute_tool("add_course", arguments=data)
        ingestion_tasks.append(task)

    results = await asyncio.gather(*ingestion_tasks, return_exceptions=True)

    success_count = 0
    for res in results:
        if isinstance(res, Exception):
            logger.error(
                f"An error occurred during course ingestion: {res}", exc_info=True
            )
        elif res.get("status") == "success":
            success_count += 1
            logger.info(
                f"Successfully ingested course: {res.get('title')} (ID: {res.get('course_id')})"
            )
        else:
            logger.error(f"Failed to ingest course. Response: {res}")

    logger.info(
        f"Ingestion complete. Successfully ingested {success_count}/{len(course_data_list)} courses."
    )


async def main():
    """Main function to run the data ingestion process."""
    logger.info("--- Data Ingestion Module ---")

    # Initialize MCP Server Manager and servers
    server_manager = MCPServerManager()
    server_manager.register_server(EducationalContentServer())
    server_manager.register_server(AnalyticsServer())
    server_manager.register_server(AssessmentServer())

    try:
        logger.info("Initializing MCP servers for ingestion...")
        await server_manager.initialize_servers()
        logger.info("MCP servers initialized.")

        # Load sample data from a file or define it here
        # In a real scenario, this would come from a scraping process
        try:
            with open("src/data_collection/scraped_data.json", "r") as f:
                sample_course_data = json.load(f)
            logger.info(
                f"Loaded {len(sample_course_data)} courses from scraped_data.json"
            )
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.error(
                f"Could not load scraped data file: {e}. Using fallback sample data."
            )
            sample_course_data = []  # Or define a fallback list here

        if sample_course_data:
            logger.info(f"Starting ingestion of {len(sample_course_data)} courses...")
            await ingest_course_data_batch(sample_course_data, server_manager)
            logger.info("Data ingestion finished.")
        else:
            logger.info("No course data to ingest.")

    except Exception as e:
        logger.error(
            f"An error occurred during the ingestion process: {e}", exc_info=True
        )
    finally:
        await server_manager.shutdown_servers()
        logger.info("MCP servers shut down.")


if __name__ == "__main__":
    asyncio.run(main())
