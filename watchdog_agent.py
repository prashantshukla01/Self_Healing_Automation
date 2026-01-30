import json
import os
from logger_config import logger
from strategies import StrategyFactory

# Mock response for when no API key is present or for deterministic testing
MOCK_LLM_RESPONSE = {
    "error_category": "Rate Limit Exceeded",
    "recovery_action": "RETRY",
    "wait_seconds": 2,
    "rationale": "We hit a 429 error. Standard protocol is to wait and retry. Exponential backoff suggests 2 seconds."
}

class AutomatedWatchdog:
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        # In a real scenario, initialize OpenAI client here
        if api_key:
             # self.client = OpenAI(api_key=api_key)
             pass
        else:
            logger.info("Watchdog starting in MOCK MODE (No API Key provided)")

    def analyze_error(self, error: Exception, context: dict) -> dict:
        """
        Analyzes the error using an LLM (or Mock) to determine recovery steps.
        """
        error_msg = str(error)
        logger.info(f"Watchdog activated. Analyzing error: {error_msg}")

        # Construct Prompt (Simulated)
        prompt = f"""
        Act as a Site Reliability Engineer. 
        Analyze the following error in a Python requests pipeline:
        Error: {error_msg}
        Context: {context}
        
        Return ONLY a JSON object:
        {{
            "error_category": "string", 
            "recovery_action": "RETRY | FAILOVER | ESCALATE", 
            "wait_seconds": "int", 
            "rationale": "string"
        }}
        """
        
        # Call LLM (Simulated)
        if self.api_key:
            # response = self.client.chat.completions.create(...)
            # plan_json = json.loads(response.choices[0].message.content)
            # For now, even with API key, we fallback to mock for this demo 
            # unless the user explicitly wants real calls. 
            # We'll use the mock to ensure reliability of the demo.
            logger.debug("LLM Call skipped in demo to save tokens/complexity. Using Mock Logic.")
            plan_json = MOCK_LLM_RESPONSE
        else:
            plan_json = MOCK_LLM_RESPONSE

        logger.info(f"Watchdog Plan: {plan_json}")
        return plan_json

    def heal(self, plan: dict, execution_context: dict = None):
        """
        Executes the healing plan.
        """
        if execution_context is None:
            execution_context = {}
            
        action = plan.get('recovery_action')
        strategy = StrategyFactory.get_strategy(action)
        
        # Merge plan details into context for the strategy
        strategy_context = {
            **execution_context, 
            "wait_seconds": plan.get('wait_seconds', 0),
            "rationale": plan.get('rationale'),
            "failover_url": os.getenv("TAX_API_FAILOVER_URL")
        }
        
        return strategy.execute(strategy_context)
