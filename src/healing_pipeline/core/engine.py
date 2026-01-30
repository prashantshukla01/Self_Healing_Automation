from ..utils.logging import logger
from .worker import TaxDataIngestor
from .agent import AutomatedWatchdog
from ..config import settings

class PipelineEngine:
    def __init__(self, url: str = None, retries: int = None):
        self.base_url = url or settings.TAX_API_BASE_URL
        self.max_retries = retries if retries is not None else settings.MAX_RETRIES
        self.ingestor = TaxDataIngestor(self.base_url)
        self.watchdog = AutomatedWatchdog()
        
    def run(self):
        logger.info(f"Starting Pipeline Engine | Max Retries: {self.max_retries}")
        retry_count = 0
        
        while retry_count < self.max_retries:
            try:
                result = self.ingestor.execute_ingestion()
                logger.success(f"Pipeline Completed: {result}")
                return True

            except Exception as e:
                logger.error(f"Pipeline Failure: {e}")
                logger.info("Engaging Watchdog...")
                
                plan = self.watchdog.analyze_error(e, {"url": self.ingestor.base_url, "retry_count": retry_count})
                healing_result = self.watchdog.heal(plan)
                
                if healing_result is False:
                    logger.critical("Healing failed. Terminating.")
                    return False
                
                if isinstance(healing_result, dict) and healing_result.get("action") == "update_url":
                    self.ingestor.update_url(healing_result["url"])
                
                retry_count += 1
                logger.info(f"System Healed. Retrying ({retry_count}/{self.max_retries})...")
                
        logger.critical("Max retries exceeded.")
        return False
