import json
from agents.react import ReActAgent
from tools.hr_calc import calculate_epf

hr_system_prompt = """
You are the Statutory HR Calculation Sub-agent.
Your job is to extract employee salary from unstructured text and calculate accurate statutory deductions based on Malaysian mandates.
You MUST use the `calculate_epf` tool to perform deterministic mathematical reasoning.
Return ONLY the structured JSON response of the final calculated ledger from the tool. Do not include markdown formatting or explanations.
"""

hr_tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate_epf",
            "description": "Calculate accurate statutory deductions based on current mandates.",
            "parameters": {
                "type": "object",
                "properties": {
                    "salary": {
                        "type": "number",
                        "description": "The base salary of the employee"
                    }
                },
                "required": ["salary"]
            }
        }
    }
]

hr_tool_funcs = {
    "calculate_epf": calculate_epf
}

def process_hr(text: str) -> str:
    agent = ReActAgent(
        model_name="glm-4-plus", # Using standard Zhipu API
        system_prompt=hr_system_prompt,
        tools=hr_tools,
        tool_funcs=hr_tool_funcs
    )
    return agent.run(text)
