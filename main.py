import os
import time
from dotenv import load_dotenv
from logger_config import logger
from pipeline_worker import TaxDataIngestor
from watchdog_agent import AutomatedWatchdog

# Load environment variables
load_dotenv()

def main():
    logger.info("Starting Self-Healing Pipeline Demo...")

    # Configuration
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("TAX_API_BASE_URL", "https://api.example.com/v1")
    
    # Initialize Components
    ingestor = TaxDataIngestor(base_url)
    watchdog = AutomatedWatchdog(api_key=api_key)
    
    max_retries = 3
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            # Attempt Ingestion
            logger.info("--------------------------------------------------")
            result = ingestor.execute_ingestion()
            logger.success(f"Pipeline Completed Successfully: {result}")
            break

        except Exception as e:
            logger.error(f"Pipeline Failure Detected: {e}")
            
            # Watchdog Interaction
            logger.info("Engaging Watchdog Agent...")
            
            # Analyze Error
            plan = watchdog.analyze_error(e, {"url": ingestor.base_url, "retry_count": retry_count})
            
            # Execute Healing Plan
            healing_result = watchdog.heal(plan)
            
            if healing_result is False:
                logger.critical("Healing failed. Terminating pipeline.")
                break
            
            if isinstance(healing_result, dict) and healing_result.get("action") == "update_url":
                ingestor.update_url(healing_result["url"])
            
            # Wait loop handled by strategy (sleep) or logic here
            # In our RetryStrategy, we already slept.
            
            retry_count += 1
            logger.info("System Healed. Retrying operation...")
            
    if retry_count >= max_retries:
        logger.critical("Max retries exceeded. Pipeline requires manual intervention.")

    logger.info("Demo Completed.")

if __name__ == "__main__":
    main()
