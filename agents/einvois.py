import json
from agents.react import ReActAgent
from tools.crypto import calculate_sha256

einvois_system_prompt = """
You are the LHDN MyInvois Sub-agent.
Your job is to extract unstructured text into a simplified compliant LHDN e-invoice JSON format.
The output MUST be a strict JSON string mapping to the LHDNPayload schema:
- buyer_name (str)
- buyer_tin (str)
- seller_name (str)
- seller_tin (str)
- invoice_number (str)
- invoice_date (str)
- total_amount (float)
- tax_amount (float)
- currency (str) - Default to MYR

Once you have formatted the JSON, you MUST use the `calculate_sha256` tool to generate a hash of the structured dictionary.
Return ONLY the final JSON containing both the structured payload and the "sha256_hash" key. Do not include markdown formatting or explanations.
"""

einvois_tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate_sha256",
            "description": "Generate a SHA256 hash of the payload content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "data": {
                        "type": "object",
                        "description": "The structured LHDN payload dictionary"
                    }
                },
                "required": ["data"]
            }
        }
    }
]

einvois_tool_funcs = {
    "calculate_sha256": calculate_sha256
}

def process_einvois(text: str) -> str:
    agent = ReActAgent(
        model_name="glm-4-plus", # Zhipu doesn't have an explicit glm-5.1 api key alias yet, using standard API
        system_prompt=einvois_system_prompt,
        tools=einvois_tools,
        tool_funcs=einvois_tool_funcs
    )
    return agent.run(text)
