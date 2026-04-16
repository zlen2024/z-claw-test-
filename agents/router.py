import os
import json
from zhipuai import ZhipuAI
from utils.logger import log_event, logger

client = ZhipuAI(api_key=os.getenv("ZHIPUAI_API_KEY", "mock_key"))

router_system_prompt = """
You are the central routing agent. Your job is to analyze unstructured input text and determine the intent.
Respond with ONLY a JSON object containing the routing decision.
The JSON must have a single key "route" with one of the following values: "einvois", "hr", or "unknown".
- "einvois": Use this if the text is about an invoice, transaction, buying, selling, or LHDN.
- "hr": Use this if the text is about salary, payroll, EPF, EIS, or an employee.
- "unknown": Use this if it matches neither.
Do not include any markdown formatting like ```json or explanations.
"""

def route_request(text: str) -> str:
    log_event("router_input", {"input": text})
    try:
        response = client.chat.completions.create(
            model="glm-4-air", # Represents GLM-4.5-Air intent
            messages=[
                {"role": "system", "content": router_system_prompt},
                {"role": "user", "content": text}
            ]
        )
        content = response.choices[0].message.content.strip()
        log_event("router_output", {"output": content})

        # Try to parse to ensure it's valid JSON
        try:
            route_data = json.loads(content)
            return route_data.get("route", "unknown")
        except json.JSONDecodeError:
            # Fallback parsing
            if "einvois" in content.lower():
                return "einvois"
            elif "hr" in content.lower():
                return "hr"
            else:
                return "unknown"

    except Exception as e:
        logger.error(f"Router error: {e}")
        log_event("router_error", {"error": str(e)})
        return "unknown"
