from gnews_api.cleanup.config import load_config
from gnews_api.cleanup.reader import read_articles
from gnews_api.cleanup.writer import write_output
from gnews_api.logging_setup import setup_logging


def main() -> None:
    config = load_config()
    logger = setup_logging("gnews_cleanup", config.log_file)

    logger.info("=== GNews cleanup started ===")
    logger.info("Input: %s", config.input_file)
    logger.info("Output: %s", config.output_file)

    articles = read_articles(config, logger)
    write_output(config, logger, articles)

    logger.info("=== GNews cleanup complete ===")
