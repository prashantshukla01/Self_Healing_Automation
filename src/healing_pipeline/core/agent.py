import json
from ..utils.logging import logger
from .strategies import StrategyFactory
from ..config import settings

MOCK_LLM_RESPONSE = {
    "error_category": "Rate Limit Exceeded",
    "recovery_action": "RETRY",
    "wait_seconds": 2,
    "rationale": "We hit a 429 error. Standard protocol is to wait and retry."
}

class AutomatedWatchdog:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.OPENAI_API_KEY
        if not self.api_key:
            logger.info("Watchdog starting in MOCK MODE (No API Key provided)")

    def analyze_error(self, error: Exception, context: dict) -> dict:
        error_msg = str(error)
        logger.info(f"Watchdog activated. Analyzing error: {error_msg}")
        
        # Real LLM call would go here
        # For this demo, using mock response
        
        plan_json = MOCK_LLM_RESPONSE
        logger.info(f"Watchdog Plan: {plan_json}")
        return plan_json

    def heal(self, plan: dict, execution_context: dict = None):
        if execution_context is None:
            execution_context = {}
            
        action = plan.get('recovery_action')
        strategy = StrategyFactory.get_strategy(action)
        
        strategy_context = {
            **execution_context, 
            "wait_seconds": plan.get('wait_seconds', 0),
            "rationale": plan.get('rationale'),
            "failover_url": settings.TAX_API_FAILOVER_URL
        }
        
        return strategy.execute(strategy_context)
