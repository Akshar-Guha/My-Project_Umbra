from src.core.logging_config import setup_logging

logger = setup_logging()


def validate_scraped_data(data: dict) -> bool:
	"""Basic validation for scraped data. Lightweight and side-effect free.

	Avoids importing heavy MCP or LLM dependencies at import time.
	"""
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


