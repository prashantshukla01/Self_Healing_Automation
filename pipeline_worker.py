import requests
import time
from logger_config import logger

class TaxDataIngestor:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.request_count = 0
        # Internal state to manage simulation of failure
        self._simulate_failure = True 

    def execute_ingestion(self, endpoint: str = "/tax-data", headers: dict = None):
        """
        Simulates an API call.
        Intentionally fails with 429 on the first few attempts to demonstrate self-healing.
        """
        self.request_count += 1
        url = f"{self.base_url}{endpoint}"
        
        logger.info(f"Attempting ingestion Request #{self.request_count} to {url}")

        # Simulation Logic:
        # Fail on the 1st attempt to trigger Watchdog
        if self._simulate_failure and self.request_count == 1:
            logger.warning("Simulating 429 Rate Limit Error...")
            # Create a mock response object
            mock_response = requests.Response()
            mock_response.status_code = 429
            mock_response.headers = {'Retry-After': '2'}
            mock_response._content = b'{"error": "Too Many Requests"}'
            
            error = requests.exceptions.HTTPError("429 Client Error: Too Many Requests")
            error.response = mock_response
            error.request = requests.Request('GET', url, headers=headers).prepare()
            
            # Disable failure for next time to show healing
            self._simulate_failure = False 
            raise error

        # Simulate Success
        logger.info("API Call Successful. Data Ingested.")
        return {"status": "success", "records_processed": 100}

    def update_url(self, new_url: str):
        self.base_url = new_url
        logger.info(f"Ingestor URL updated to: {self.base_url}")
