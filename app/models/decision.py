from pydantic import BaseModel, Field
from enum import Enum
from typing import Dict

class RiskLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

class AgenticDecisionLedger(BaseModel):
    risk_level: RiskLevel = Field(..., description="Calculated risk level (Low/Medium/High)")
    critical_action: str = Field(..., description="One specific critical action recommendation, e.g. 'Advance Harvest by 48 Hours'")
    agent_reasoning: Dict[str, str] = Field(default_factory=dict, description="Reasoning from the Sensory, Risk, and Market agents")
