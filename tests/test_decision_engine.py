import pytest
import httpx
from app.services.decision_engine import generate_decision

@pytest.mark.asyncio
async def test_markdown_json_stripper(respx_mock):
    """
    Test that the backend can parse AI responses even if wrapped in Markdown code fences.
    """
    mocked_content = '''```json
{
  "risk_level": "High",
  "critical_action": "Advance Harvest by 48 Hours",
  "agent_reasoning": {
    "sensory": "High temp detected."
  }
}
```'''
    respx_mock.post("https://api.z.ai/v1/chat/completions").mock(return_value=httpx.Response(200, json={
        "choices": [{"message": {"content": mocked_content}}]
    }))

    result = await generate_decision({"temp": 45})
    assert result.risk_level == "High"
    assert result.critical_action == "Advance Harvest by 48 Hours"

@pytest.mark.asyncio
async def test_external_api_failure_degradation(respx_mock):
    """
    Test that an external API failure degrades gracefully to deterministic defaults.
    """
    respx_mock.post("https://api.z.ai/v1/chat/completions").mock(return_value=httpx.Response(500))

    result = await generate_decision({"temp": 45})
    
    # Verify deterministic defaults
    assert result.risk_level == "Medium"
    assert "service unavailable" in result.critical_action
    assert "Fallback triggered due to API error" in result.agent_reasoning["system"]
