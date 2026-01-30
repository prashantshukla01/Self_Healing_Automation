import sys
from loguru import logger

# Configure logger
logger.remove()  # Remove default handler

# Add console handler for info and above
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)

# Add file handler for all logs including debug
logger.add(
    "recovery.log",
    rotation="10 MB",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level="DEBUG"
)

def log_healed_incident(component: str, strategy: str, details: str):
    """Log a successfully healed incident."""
    logger.success(f"HEALED | Component: {component} | Strategy: {strategy} | Details: {details}")

def log_hard_failure(component: str, error: str):
    """Log a hard failure that could not be recovered."""
    logger.critical(f"HARD FAILURE | Component: {component} | Error: {error}")
