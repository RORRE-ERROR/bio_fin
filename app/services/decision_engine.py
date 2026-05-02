import httpx
import json
import logging
from typing import Dict, Any
from app.core.config import settings
from app.models.decision import AgenticDecisionLedger

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """
You are the central intelligence for an agricultural decision engine specializing in Durian farming.
You must act as a coordinated committee of three distinct agents:
1. Sensory_Agent: Analyzes environmental inputs (e.g. soil moisture, ambient temperature).
2. Risk_Agent: Evaluates immediate threats to the crop based on the sensory data.
3. Market_Agent: Recommends actions to maximize crop yield and market value based on risk.

You will be provided with cleaned statistical summaries of recent telemetry data (not raw data).
Based on this data, you must produce a single, unified decision.

You MUST respond strictly in valid JSON matching the following schema. Do not include any text outside the JSON.
{
  "risk_level": "Low" | "Medium" | "High",
  "critical_action": "String detailing the primary recommended action",
  "agent_reasoning": {
    "sensory": "Observation summary",
    "risk": "Risk assessment summary",
    "market": "Market outcome summary"
  }
}
"""

async def generate_decision(aggregations: Dict[str, Any]) -> AgenticDecisionLedger:
    """
    Sends aggregated telemetry data to the Z.AI GLM and returns a structured decision.
    """
    # If API key is not configured, we should return a fallback or raise an error.
    # For now, we will attempt the call. If the key is empty, it will likely fail.
    
    headers = {
        "Authorization": f"Bearer {settings.ZAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # We use a standard OpenAI-compatible payload structure as an assumption for the GLM.
    payload = {
        "model": settings.ZAI_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Here is the aggregated telemetry data summary:\n{json.dumps(aggregations, indent=2)}"}
        ],
        "temperature": 0.2, # Low temperature for more deterministic, structured output
        "response_format": {"type": "json_object"}
    }
    
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                settings.ZAI_BASE_URL,
                json=payload,
                headers=headers
            )
            response.raise_for_status()
            
            data = response.json()
            # Extract content assuming standard chat completion response structure
            content_str = data.get("choices", [{}])[0].get("message", {}).get("content", "{}")
            
            # Markdown JSON Stripper
            if content_str.startswith("```"):
                lines = content_str.strip().splitlines()
                if lines and lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].startswith("```"):
                    lines = lines[:-1]
                content_str = "\n".join(lines).strip()
            
            # Parse the JSON string from the model
            decision_json = json.loads(content_str)
            
            # Validate against Pydantic model
            ledger = AgenticDecisionLedger(**decision_json)
            return ledger
            
    except httpx.HTTPError as e:
        logger.error(f"HTTP Error communicating with Z.AI GLM: {e}")
        # Return a safe fallback decision if the API fails
        return AgenticDecisionLedger(
            risk_level="Medium",
            critical_action="Maintain current operations, Z.AI service unavailable",
            agent_reasoning={"system": f"Fallback triggered due to API error: {str(e)}"}
        )
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Z.AI GLM response as JSON: {e}")
        return AgenticDecisionLedger(
            risk_level="Medium",
            critical_action="Manual review required",
            agent_reasoning={"system": "Model returned invalid JSON format"}
        )
    except Exception as e:
        logger.error(f"Unexpected error in decision engine: {e}")
        raise e
